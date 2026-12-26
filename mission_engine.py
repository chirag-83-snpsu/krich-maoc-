"""KRICHVORA — 9-Stage Mission Engine (Phase 2 Section 9, FR-03..FR-16, FR-21, FR-22).

Lifecycle:
  1. Mission input          — objective, deliverable format, workspace, agent selection
  2. Intent understanding   — goal, constraints, risk classification
  3. Planning               — ordered execution plan persisted in SQLite
  4. Agent & model select   — workspace model policy + builtin/custom agent selection
  5. Controlled execution   — checks authorized integrations, retrieves workspace-only
                              knowledge & web sources, executes with safe retries
  6. Verification           — checks completeness and source grounding
  7. Human approval         — pauses consequential or flagged actions for review
  8. Delivery               — persists final deliverable + cost/token telemetry
  9. Execution record       — full step trace, audit log, and .md/.txt/.json export
"""

from __future__ import annotations

import hashlib
import json
import re
import time
import uuid
from datetime import datetime
from typing import Any, AsyncIterator

from langchain_core.messages import HumanMessage, SystemMessage

from platform_db import (
    READY_MADE_AGENTS,
    get_custom_agent,
    get_mission,
    get_workspace,
    is_integration_connected,
    log_audit,
    save_mission,
    search_workspace_knowledge,
)
from utils.free_search import search_web_raw
from utils.models import build_model, get_active_provider_info
from utils.utils import extract_text

# Sensitive action keywords triggering Section 13 Human Oversight policy
_SENSITIVE_PATTERNS = re.compile(
    r"\b(send\s+email|email\s+client|publish|post\s+publicly|purchase|buy|pay|invoice\s+charge|"
    r"delete|remove\s+record|drop\s+table|grant\s+access|change\s+permission|refund|wire)\b",
    re.IGNORECASE,
)

# Rough per-1K-token cost table (free-tier defaults stay $0.00)
_MODEL_COST_PER_1K = {
    "gemini-2.5-flash": 0.0,
    "llama-3.3-70b-versatile": 0.0,
    "meta-llama/llama-3.3-70b-instruct:free": 0.0,
    "llama3.2": 0.0,
    "gpt-4.1-mini": 0.0008,
    "claude-haiku-4-5": 0.001,
}


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _sse(event: str, payload: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, default=str)}\n\n"


def _est_tokens(text: str) -> int:
    return max(1, int(len(text or "") / 4))


def _estimate_cost(model_name: str, total_tokens: int) -> float:
    rate = _MODEL_COST_PER_1K.get(model_name, 0.0)
    return round((total_tokens / 1000.0) * rate, 6)


def _detect_risk(objective: str, explicit_approval: bool, policy_requires: bool) -> dict[str, Any]:
    hits = _SENSITIVE_PATTERNS.findall(objective or "")
    sensitive = bool(hits)
    needs_approval = bool(explicit_approval or (sensitive and policy_requires))
    reason = ""
    if explicit_approval:
        reason = "Mission explicitly configured to require human review before delivery."
    elif sensitive and policy_requires:
        reason = f"Detected sensitive action ({', '.join(sorted(set(h.lower() for h in hits)))}); workspace policy requires human approval."
    return {"sensitive": sensitive, "triggers": sorted(set(h.lower() for h in hits)), "needs_approval": needs_approval, "reason": reason}


def _select_agent(workspace_id: str, agent_ref: str, objective: str, actor_email: str | None = None) -> dict[str, Any]:
    """Resolve either a custom workspace agent, a ready-made agent, or auto-pick."""
    if agent_ref and agent_ref != "auto":
        custom = get_custom_agent(workspace_id, agent_ref, actor_email=actor_email)
        if custom:
            return {**custom, "selection_reason": "Selected custom workspace agent"}
        for b in READY_MADE_AGENTS:
            if b["id"] == agent_ref or b["workflow_id"] == agent_ref:
                return {**b, "instructions": f"Act as the {b['name']} specialist. {b['purpose']}", "knowledge_enabled": "knowledge_base" in b["tools"], "selection_reason": "Selected ready-made library agent"}

    # Auto selection based on objective intent
    ol = (objective or "").lower()
    if any(k in ol for k in ("email", "inbox", "reply", "triage", "meeting")):
        picked = READY_MADE_AGENTS[3]
    elif any(k in ol for k in ("invoice", "customer", "billing", "order", "catalog")):
        picked = READY_MADE_AGENTS[0]
    elif any(k in ol for k in ("linkedin", "twitter", "post", "content", "campaign", "strategy")):
        picked = READY_MADE_AGENTS[2]
    elif any(k in ol for k in ("verify", "check", "fact", "handbook", "policy", "document")):
        picked = READY_MADE_AGENTS[4]
    elif any(k in ol for k in ("weather", "temperature", "movie")):
        picked = READY_MADE_AGENTS[5]
    else:
        picked = READY_MADE_AGENTS[1]
    return {
        **picked,
        "instructions": f"Act as the {picked['name']} specialist. {picked['purpose']}",
        "knowledge_enabled": "knowledge_base" in picked["tools"] or True,
        "selection_reason": f"Auto-selected {picked['name']} based on mission objective",
    }


def _approval_payload_hash(output_text: str, triggers: list[str]) -> str:
    """Bind approval decisions to exact content & triggers (Phase 4 ADR-0013)."""
    digest = hashlib.sha256(
        json.dumps({"output_text": output_text, "triggers": sorted(triggers)}, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return digest[:16]


def _resolve_model_for_workspace(ws: dict[str, Any] | None, agent_policy: str = "auto"):
    """Honor workspace model policy (FR-06) with safe fallback to active free provider."""
    from utils.models import detect_provider

    ws_policy = (ws or {}).get("model_policy") or {}
    preferred = agent_policy if agent_policy and agent_policy != "auto" else ws_policy.get("primary_provider", "auto")
    preferred_model = ws_policy.get("primary_model") or None
    info = detect_provider(preferred_provider=preferred, preferred_model=preferred_model)
    note = f"Using active provider {info['provider']} ({info['model']})"
    if preferred and preferred != "auto" and preferred != info["provider"]:
        note = f"Requested '{preferred}' (unconfigured); fallback active -> {info['provider']} ({info['model']})"
    return info, note, preferred, preferred_model


def _call_llm_with_retry(
    messages: list,
    max_attempts: int = 2,
    preferred_provider: str | None = None,
    preferred_model: str | None = None,
) -> tuple[str, int | None, str | None]:
    """Invoke active LLM with timeout, workspace preference, bounded retry & token capture."""
    last_err = None
    for attempt in range(1, max_attempts + 1):
        try:
            m = build_model(
                temperature=0.2,
                preferred_provider=preferred_provider,
                preferred_model=preferred_model,
                timeout=60.0,
            )
            resp = m.invoke(messages)
            usage = getattr(resp, "usage_metadata", None) or {}
            total_tok = usage.get("total_tokens")
            if not isinstance(total_tok, int) or total_tok <= 0:
                total_tok = None
            return extract_text(resp.content), total_tok, None
        except Exception as exc:
            last_err = str(exc)
            if attempt < max_attempts:
                time.sleep(0.8)
    return "", None, last_err


def _verify_output(objective: str, output: str, sources: list[dict[str, Any]]) -> dict[str, Any]:
    """Evaluate deliverable quality, completeness, and grounding (FR-14)."""
    issues: list[str] = []
    checks: list[dict[str, Any]] = []

    has_substance = len((output or "").strip()) >= 80
    checks.append({"check": "Completeness", "passed": has_substance, "detail": f"{len(output.strip())} characters generated"})
    if not has_substance:
        issues.append("Output is shorter than expected for a complete deliverable.")

    # Objective keyword coverage
    obj_words = [w for w in re.findall(r"[a-zA-Z]{4,}", objective.lower()) if w not in {"with", "that", "this", "from", "about", "write", "create", "please"}]
    if obj_words:
        out_lc = (output or "").lower()
        hits = sum(1 for w in set(obj_words) if w in out_lc)
        ratio = round(hits / max(len(set(obj_words)), 1), 2)
        aligned = ratio >= 0.35
        checks.append({"check": "Objective alignment", "passed": aligned, "detail": f"{int(ratio * 100)}% key-term coverage"})
        if not aligned:
            issues.append("Deliverable does not cover enough key terms from the mission objective.")

    # Source grounding check
    if sources:
        has_citation = "[" in (output or "") and "]" in (output or "")
        checks.append({"check": "Source citations", "passed": has_citation, "detail": f"{len(sources)} source(s) attached; inline citations {'present' if has_citation else 'missing'}"})
        if not has_citation:
            issues.append("Attached sources are not cited inline.")
    else:
        checks.append({"check": "Source citations", "passed": True, "detail": "No external sources attached for this task"})

    passed_count = sum(1 for c in checks if c["passed"])
    score = round(passed_count / max(len(checks), 1), 2)
    return {"passed": len(issues) == 0, "score": score, "checks": checks, "issues": issues}


async def stream_mission(
    workspace_id: str,
    objective: str,
    deliverable_type: str = "report",
    agent_ref: str = "auto",
    require_approval: bool = False,
    actor: str = "operator@krichvora.local",
    role: str = "owner",
    offline_mock: bool = False,
) -> AsyncIterator[str]:
    """Execute the 9-stage Mission Engine lifecycle and stream SSE events live."""
    t0 = time.perf_counter()
    mission_id = f"msn-{uuid.uuid4().hex[:8]}"
    ws = get_workspace(workspace_id)
    if not ws:
        yield _sse("error", {"message": f"Workspace '{workspace_id}' not found."})
        return

    clean_obj = (objective or "").strip()
    if not clean_obj:
        yield _sse("error", {"message": "Mission objective is required."})
        return

    steps: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []

    def add_step(stage_num: int, stage: str, status: str, detail: str) -> dict[str, Any]:
        s = {
            "stage_num": stage_num,
            "stage": stage,
            "status": status,
            "detail": detail,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000),
        }
        steps.append(s)
        return s

    record: dict[str, Any] = {
        "id": mission_id,
        "workspace_id": workspace_id,
        "thread_id": mission_id,
        "title": clean_obj[:72],
        "objective": clean_obj,
        "deliverable_type": deliverable_type or "report",
        "agent_ref": agent_ref or "auto",
        "agent_name": "Auto Coordinator",
        "workflow_id": "mission",
        "status": "running",
        "plan": [],
        "steps": steps,
        "sources": sources,
        "verification": {},
        "pending_approval": None,
        "output_text": "",
        "provider": "",
        "model": "",
        "est_tokens": 0,
        "est_cost_usd": 0.0,
        "duration_ms": 0,
        "created_by": actor,
        "created_at": _now(),
    }
    save_mission(record)
    yield _sse("start", {"mission_id": mission_id, "workspace_id": workspace_id, "title": record["title"]})

    # Stage 1: Mission Input
    yield _sse("step", add_step(1, "Mission Input", "done", f"Objective received ({deliverable_type}). Workspace: {ws['name']}."))

    # Stage 2: Intent Understanding
    policy_req = bool((ws.get("model_policy") or {}).get("require_approval_for_external", True))
    risk = _detect_risk(clean_obj, require_approval, policy_req)
    yield _sse(
        "step",
        add_step(
            2,
            "Intent Understanding",
            "done",
            f"Deliverable: {deliverable_type} · Sensitive action: {'Yes' if risk['sensitive'] else 'No'}"
            + (f" ({', '.join(risk['triggers'])})" if risk["triggers"] else ""),
        ),
    )

    # Stage 3: Planning
    plan = [
        "Understand objective, constraints, and approval requirements",
        "Select suitable agent and workspace model policy",
        "Check authorized integrations before retrieving knowledge or external sources",
        "Generate structured deliverable with inline citations",
        "Verify output completeness, alignment, and source grounding",
    ]
    if risk["needs_approval"]:
        plan.append("Pause for explicit human approval before finalizing")
    else:
        plan.append("Finalize deliverable and record execution history")
    record["plan"] = plan
    yield _sse("step", add_step(3, "Planning", "done", "\n".join(f"{i+1}. {p}" for i, p in enumerate(plan))))

    # Stage 4: Agent & Model Selection
    agent = _select_agent(workspace_id, agent_ref, clean_obj, actor_email=actor)
    if agent.get("require_approval") and not risk["needs_approval"]:
        risk["needs_approval"] = True
        risk["reason"] = f"Agent '{agent['name']}' is configured to require human review before delivery."
    record["agent_name"] = agent["name"]
    record["workflow_id"] = agent.get("workflow_id", "custom")

    model_info, model_note, pref_prov, pref_model = _resolve_model_for_workspace(ws, str(agent.get("model_policy", "auto")))
    record["provider"] = model_info["provider"]
    record["model"] = model_info["model"]
    yield _sse(
        "step",
        add_step(
            4,
            "Agent & Model Selection",
            "done",
            f"Agent: {agent['name']} ({agent['selection_reason']})\nModel: {model_note}",
        ),
    )

    # Stage 5: Controlled Execution (FR-09 permission checks + workspace-only knowledge + web)
    kb_allowed = is_integration_connected(workspace_id, "knowledge_base")
    web_allowed = is_integration_connected(workspace_id, "web_search")
    exec_notes: list[str] = []

    if kb_allowed and agent.get("knowledge_enabled", True):
        kb_hits = search_workspace_knowledge(workspace_id, clean_obj, top_k=3)
        for h in kb_hits:
            sources.append(
                {
                    "type": "workspace_knowledge",
                    "title": h["citation"],
                    "url": "",
                    "snippet": h["text"][:280],
                    "score": h["score"],
                }
            )
        exec_notes.append(f"Workspace knowledge: authorized ({len(kb_hits)} chunk(s) retrieved)")
    else:
        exec_notes.append(
            "Workspace knowledge: blocked (integration revoked)" if not kb_allowed else "Workspace knowledge: disabled on agent"
        )

    if web_allowed and ("web_search" in (agent.get("tools") or ["web_search"]) or len(sources) == 0):
        web_hits = [] if offline_mock else search_web_raw(clean_obj, max_results=3)
        for w in web_hits:
            sources.append(
                {
                    "type": w.get("source", "web"),
                    "title": w.get("title", "Web source"),
                    "url": w.get("url", ""),
                    "snippet": (w.get("content") or "")[:280],
                }
            )
        exec_notes.append(f"Web retrieval: authorized ({len(web_hits)} result(s) retrieved)")
    elif not web_allowed:
        exec_notes.append("Web retrieval: blocked (integration revoked by workspace policy)")

    # Academic & market research connector (arXiv + OpenAlex, zero API key)
    acad_allowed = is_integration_connected(workspace_id, "academic_research")
    wants_papers = any(
        k in clean_obj.lower()
        for k in ("research", "paper", "study", "arxiv", "openalex", "academic", "citation", "literature", "market", "benchmark")
    ) or agent.get("workflow_id") == "research"
    if acad_allowed and wants_papers and not offline_mock:
        try:
            from utils.research_sources import search_papers

            papers = search_papers(clean_obj, source="all", max_results=2)
            for p in papers:
                authors_str = ", ".join(p.get("authors") or [])
                label = f"{p['title']} ({p.get('year', '')})".strip()
                sources.append(
                    {
                        "type": p["source"],
                        "title": label,
                        "url": p.get("url", ""),
                        "snippet": (f"Authors: {authors_str}. " if authors_str else "") + (p.get("snippet") or "")[:240],
                    }
                )
            exec_notes.append(f"arXiv/OpenAlex: authorized ({len(papers)} paper(s) retrieved)")
        except Exception:
            exec_notes.append("arXiv/OpenAlex: temporarily unavailable")
    elif not acad_allowed and wants_papers:
        exec_notes.append("arXiv/OpenAlex: blocked (integration revoked by workspace policy)")

    context_block = "\n\n".join(
        f"[{i}] {s['title']}" + (f" ({s['url']})" if s.get("url") else "") + f"\n{s['snippet']}"
        for i, s in enumerate(sources, start=1)
    ) or "No external sources were retrieved for this mission."

    sys_prompt = (
        f"You are {agent['name']} operating inside KRICHVORA (AI Workforce Platform).\n"
        f"Instructions: {agent.get('instructions', '')}\n"
        f"Deliverable format: {deliverable_type}.\n"
        "Rules: Be direct, accurate, and business-ready. Cite sources inline as [1], [2], etc. "
        "when using provided evidence. Clearly state any limitations or assumptions. Never claim zero errors."
    )
    user_prompt = f"Mission Objective:\n{clean_obj}\n\nAuthorized Evidence & Context:\n{context_block}"

    reported_tokens: int | None = None
    if offline_mock:
        cite_str = " [1]" if sources else ""
        output = (
            f"## {deliverable_type.title()} Deliverable\n\n"
            f"**Objective:** {clean_obj}\n\n"
            f"Draft produced in offline test mode using {agent['name']}.{cite_str}\n\n"
            "### Key Points\n"
            f"- Authorized sources checked: {len(sources)} source(s).\n"
            "- Execution permissions and tenant boundaries were enforced.\n"
        )
        err = None
    else:
        output, reported_tokens, err = _call_llm_with_retry(
            [SystemMessage(content=sys_prompt), HumanMessage(content=user_prompt)],
            max_attempts=2,
            preferred_provider=pref_prov,
            preferred_model=pref_model,
        )

    if err and not output:
        record["status"] = "failed"
        record["duration_ms"] = round((time.perf_counter() - t0) * 1000)
        yield _sse("step", add_step(5, "Controlled Execution", "error", f"Execution failed after retry: {err}"))
        save_mission(record)
        log_audit(workspace_id, actor, role, "mission.failed", "mission", mission_id, {"error": err[:200]})
        yield _sse("error", {"message": err, "mission_id": mission_id})
        return

    yield _sse("step", add_step(5, "Controlled Execution", "done", "\n".join(exec_notes)))

    # Stage 6: Verification (FR-14)
    verification = _verify_output(clean_obj, output, sources)
    if not verification["passed"] and not offline_mock:
        # One bounded self-correction retry (FR-13)
        fix_prompt = (
            f"{user_prompt}\n\nPrevious draft issues: {', '.join(verification['issues'])}. "
            "Revise the deliverable to address these issues completely and cite sources inline as [1], [2], etc."
        )
        retry_out, retry_tokens, retry_err = _call_llm_with_retry(
            [SystemMessage(content=sys_prompt), HumanMessage(content=fix_prompt)],
            max_attempts=1,
            preferred_provider=pref_prov,
            preferred_model=pref_model,
        )
        if retry_out and not retry_err:
            output = retry_out
            if retry_tokens:
                reported_tokens = (reported_tokens or 0) + retry_tokens
            verification = _verify_output(clean_obj, output, sources)
            verification["retried"] = True

    record["verification"] = verification
    record["output_text"] = output
    total_tokens = reported_tokens if reported_tokens else (_est_tokens(sys_prompt + user_prompt) + _est_tokens(output))
    record["est_tokens"] = total_tokens
    record["est_cost_usd"] = _estimate_cost(record["model"], total_tokens)
    yield _sse(
        "step",
        add_step(
            6,
            "Verification",
            "done" if verification["passed"] else "warn",
            f"Score: {int(verification['score'] * 100)}% · "
            + ("All checks passed." if verification["passed"] else f"Issues noted: {'; '.join(verification['issues'])}"),
        ),
    )

    # Stage 7: Human Approval Gate (FR-15 & Section 13)
    if risk["needs_approval"]:
        approval_payload = {
            "reason": risk["reason"],
            "triggers": risk["triggers"],
            "affected_workspace": ws["name"],
            "required_permission": "approve_mission",
            "approval_hash": _approval_payload_hash(output, risk["triggers"]),
            "proposed_output_preview": output[:500],
        }
        record["status"] = "awaiting_approval"
        record["pending_approval"] = approval_payload
        record["duration_ms"] = round((time.perf_counter() - t0) * 1000)
        yield _sse("step", add_step(7, "Human Approval", "paused", risk["reason"]))
        save_mission(record)
        log_audit(workspace_id, actor, role, "mission.awaiting_approval", "mission", mission_id, {"reason": risk["reason"]})
        yield _sse("output", {"mission_id": mission_id, "text": output, "sources": sources, "verification": verification})
        yield _sse("approval_required", {"mission_id": mission_id, **approval_payload})
        yield _sse("done", {"mission_id": mission_id, "status": "awaiting_approval", "mission": record})
        return

    # Stage 8 & 9: Delivery & Execution Record
    record["status"] = "completed"
    record["duration_ms"] = round((time.perf_counter() - t0) * 1000)
    yield _sse("step", add_step(8, "Delivery", "done", f"Deliverable ready ({len(output)} chars, ~{total_tokens} tokens, est. ${record['est_cost_usd']:.5f})."))
    yield _sse("step", add_step(9, "Execution Record", "done", f"Persisted mission {mission_id} with {len(sources)} source(s) and audit record."))
    save_mission(record)
    log_audit(workspace_id, actor, role, "mission.completed", "mission", mission_id, {"agent": agent["name"], "score": verification["score"], "tokens": total_tokens})
    yield _sse("output", {"mission_id": mission_id, "text": output, "sources": sources, "verification": verification})
    yield _sse("done", {"mission_id": mission_id, "status": "completed", "mission": record})


def resolve_mission_approval(
    workspace_id: str,
    mission_id: str,
    decision: str,
    note_or_content: str,
    actor: str,
    role: str,
) -> dict[str, Any]:
    """Approve, edit & approve, or reject a mission awaiting human review."""
    mission = get_mission(workspace_id, mission_id)
    if not mission:
        raise ValueError("Mission not found in this workspace.")
    if mission["status"] != "awaiting_approval":
        raise ValueError(f"Mission is not awaiting approval (current status: {mission['status']}).")

    dec = (decision or "").lower().strip()
    steps = list(mission.get("steps") or [])
    pending = mission.get("pending_approval") or {}
    expected_hash = pending.get("approval_hash")
    if dec == "approve" and expected_hash:
        actual_hash = _approval_payload_hash(mission.get("output_text", ""), list(pending.get("triggers") or []))
        if actual_hash != expected_hash:
            raise ValueError("Approval integrity check failed: mission payload changed after pause. Use 'edit' or re-run.")

    if dec == "approve":
        mission["status"] = "completed"
        steps.append({"stage_num": 7, "stage": "Human Approval", "status": "done", "detail": f"Approved by {actor} ({role}). {note_or_content}".strip(), "elapsed_ms": mission["duration_ms"]})
        steps.append({"stage_num": 8, "stage": "Delivery", "status": "done", "detail": "Deliverable released after human approval.", "elapsed_ms": mission["duration_ms"]})
    elif dec == "edit":
        if note_or_content.strip():
            mission["output_text"] = note_or_content.strip()
        mission["status"] = "completed"
        steps.append({"stage_num": 7, "stage": "Human Approval", "status": "done", "detail": f"Edited and approved by {actor} ({role}).", "elapsed_ms": mission["duration_ms"]})
        steps.append({"stage_num": 8, "stage": "Delivery", "status": "done", "detail": "Edited deliverable released.", "elapsed_ms": mission["duration_ms"]})
    elif dec == "reject":
        mission["status"] = "rejected"
        steps.append({"stage_num": 7, "stage": "Human Approval", "status": "error", "detail": f"Rejected by {actor} ({role}). Reason: {note_or_content or 'No reason provided.'}", "elapsed_ms": mission["duration_ms"]})
    else:
        raise ValueError("Decision must be 'approve', 'edit', or 'reject'.")

    mission["pending_approval"] = None
    mission["steps"] = steps
    saved = save_mission(mission)
    log_audit(workspace_id, actor, role, f"mission.{dec}", "mission", mission_id, {"note": note_or_content[:200]})
    return saved


def cancel_mission(workspace_id: str, mission_id: str, actor: str, role: str) -> dict[str, Any]:
    """Cancel a running, queued, or awaiting-approval mission safely (Phase 4 Section 6.2)."""
    mission = get_mission(workspace_id, mission_id)
    if not mission:
        raise ValueError("Mission not found in this workspace.")
    if mission["status"] in ("completed", "cancelled", "rejected", "failed"):
        raise ValueError(f"Mission cannot be cancelled from status '{mission['status']}'.")
    steps = list(mission.get("steps") or [])
    steps.append({"stage_num": 7, "stage": "Cancelled", "status": "error", "detail": f"Cancelled by {actor} ({role}).", "elapsed_ms": mission["duration_ms"]})
    mission["status"] = "cancelled"
    mission["pending_approval"] = None
    mission["steps"] = steps
    saved = save_mission(mission)
    log_audit(workspace_id, actor, role, "mission.cancelled", "mission", mission_id, {})
    return saved


def export_mission_deliverable(mission: dict[str, Any], fmt: str = "md") -> tuple[str, str, str]:
    """Return (content, media_type, filename) for FR-22 export."""
    mid = mission["id"]
    fmt_lc = (fmt or "md").lower().strip()
    if fmt_lc == "json":
        return json.dumps(mission, indent=2, default=str), "application/json", f"{mid}.json"
    if fmt_lc == "txt":
        lines = [
            f"KRICHVORA Mission Deliverable — {mission['title']}",
            f"Status: {mission['status']} | Agent: {mission['agent_name']} | Model: {mission['model']}",
            f"Created: {mission['created_at']}",
            "=" * 60,
            "",
            mission.get("output_text", ""),
        ]
        if mission.get("sources"):
            lines.extend(["", "Sources:"])
            for i, s in enumerate(mission["sources"], start=1):
                lines.append(f"[{i}] {s.get('title', '')} {s.get('url', '')}".strip())
        return "\n".join(lines), "text/plain; charset=utf-8", f"{mid}.txt"

    # Default: Markdown
    md = [
        f"# {mission['title']}",
        "",
        f"> **Mission ID:** `{mid}` · **Status:** `{mission['status']}` · **Agent:** {mission['agent_name']} · **Model:** `{mission['model']}`",
        "",
        mission.get("output_text", ""),
    ]
    if mission.get("sources"):
        md.extend(["", "## Sources"])
        for i, s in enumerate(mission["sources"], start=1):
            if s.get("url"):
                md.append(f"- [{i}] [{s.get('title', s['url'])}]({s['url']})")
            else:
                md.append(f"- [{i}] {s.get('title', 'Workspace document')}")
    return "\n".join(md), "text/markdown; charset=utf-8", f"{mid}.md"
