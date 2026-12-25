"""Unified Multi-Agent Streaming & HITL Runtime Engine.

Wraps all interactive LangGraph workflows with:
  - Persistent in-memory checkpointers (InMemorySaver) for pause/resume HITL
  - Persistent in-memory stores (InMemoryStore) for cross-thread long-term memory
  - Real-time Server-Sent Events (SSE) emitting every node transition, subagent
    handoff, tool call, tool observation, interrupt request, and final answer
  - Unified `/api/resume` payload builder supporting approve / edit / reject / reply
"""

from __future__ import annotations

import asyncio
import importlib
import json
import threading
import time
import uuid
from datetime import datetime
from typing import Any, AsyncIterator

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command

from utils.utils import extract_text

# Shared runtime stores & checkpointers (persisted for process lifetime)
_CHECKPOINTERS: dict[str, InMemorySaver] = {}
_STORES: dict[str, InMemoryStore] = {}
_COMPILED_GRAPHS: dict[str, Any] = {}
_GRAPH_LOCK = threading.Lock()

# Thread activity history for UI inspection & resume
THREADS: dict[str, dict[str, Any]] = {}

WORKFLOW_META: dict[str, dict[str, Any]] = {
    "music_store": {
        "index": "01",
        "short_label": "Customer Ops",
        "label": "Customer Operations",
        "tag": "Multi-Agent",
        "kind": "multi-agent",
        "is_async": False,
        "hitl_mode": "reply",
        "pipeline": ["Verify Account", "Recall History", "Coordinator", "Catalog & Billing", "Update Profile"],
        "pipeline_keys": ["verify", "load_memory", "supervisor", "model", "create_memory"],
        "description": "Verifies account identity → Recalls customer history → Coordinates catalog and billing specialists → Updates profile memory.",
    },
    "research": {
        "index": "02",
        "short_label": "Research",
        "label": "Research & Synthesis",
        "tag": "Parallel",
        "kind": "multi-agent",
        "is_async": True,
        "hitl_mode": "reply",
        "pipeline": ["Clarify Scope", "Define Brief", "Coordinator", "Parallel Research", "Compress", "Deliver Report"],
        "pipeline_keys": ["clarify", "brief", "supervisor", "researcher", "compress", "final_report"],
        "description": "Clarifies scope → Defines research brief → Coordinates parallel researchers → Delivers a structured, cited report.",
    },
    "deep_agent": {
        "index": "03",
        "short_label": "Strategy",
        "label": "Strategy & Content",
        "tag": "Skills + Review",
        "kind": "multi-agent",
        "is_async": False,
        "hitl_mode": "decision",
        "pipeline": ["Plan Steps", "Delegate Research", "Apply Skill", "Approval Gate", "Save Context"],
        "pipeline_keys": ["todo", "model", "tools", "interrupt", "memory"],
        "description": "Plans multi-step work → Delegates research → Applies structured writing skills → Pauses for human approval before writes.",
    },
    "email": {
        "index": "04",
        "short_label": "Exec Inbox",
        "label": "Executive Inbox",
        "tag": "Memory + Review",
        "kind": "multi-agent",
        "is_async": False,
        "hitl_mode": "reply",
        "pipeline": ["Recall Notes", "Triage Router", "Human Review", "Draft Reply", "Save Notes"],
        "pipeline_keys": ["load_memory", "triage", "human_input", "response_agent", "create_memory"],
        "description": "Recalls prior context → Classifies email (Ignore, Notify, Respond) → Requests review on notices → Drafts replies & saves notes.",
    },
    "rag": {
        "index": "05",
        "short_label": "Verified Q&A",
        "label": "Verified Q&A",
        "tag": "Grounded",
        "kind": "pipeline",
        "is_async": False,
        "hitl_mode": "none",
        "pipeline": ["Retrieve Sources", "Grade Relevance", "Synthesize", "Check Grounding"],
        "pipeline_keys": ["retrieve", "grade", "generate", "check_hallucinations"],
        "description": "Retrieves external sources → Grades relevance → Synthesizes cited answers → Verifies claims against retrieved evidence.",
    },
    "assistant": {
        "index": "06",
        "short_label": "Assistant",
        "label": "General Assistant",
        "tag": "Tool Calling",
        "kind": "agent",
        "is_async": False,
        "hitl_mode": "none",
        "pipeline": ["Understand", "Execute Tools", "Respond"],
        "pipeline_keys": ["model", "tools", "agent"],
        "description": "Executes connected tools for live weather lookups, saved preferences, and tailored recommendations.",
    },
}


def _scope_key(workspace_id: str, workflow: str) -> str:
    ws = (workspace_id or "").strip()
    if not ws:
        raise ValueError("workspace_id is required for scoped runtime state.")
    return f"{ws}:{workflow}"


def _get_store(workflow: str, workspace_id: str) -> InMemoryStore:
    key = _scope_key(workspace_id, workflow)
    if key not in _STORES:
        _STORES[key] = InMemoryStore()
    return _STORES[key]


def _get_checkpointer(workflow: str, workspace_id: str) -> InMemorySaver:
    key = _scope_key(workspace_id, workflow)
    if key not in _CHECKPOINTERS:
        _CHECKPOINTERS[key] = InMemorySaver()
    return _CHECKPOINTERS[key]


def get_workflow_graph(workflow: str, workspace_id: str):
    """Compile and cache the requested workflow isolated per workspace."""
    if workflow not in WORKFLOW_META:
        raise ValueError(f"Unknown workflow: {workflow}")

    key = _scope_key(workspace_id, workflow)
    with _GRAPH_LOCK:
        if key in _COMPILED_GRAPHS:
            return _COMPILED_GRAPHS[key]

        cp = _get_checkpointer(workflow, workspace_id)
        store = _get_store(workflow, workspace_id)

        if workflow == "music_store":
            mod = importlib.import_module(
                "agents.music_store.memory_enabled_music_store_supervisor_with_interrupt"
            )
            graph = mod.multi_agent_final.compile(
                name="music_store_team", checkpointer=cp, store=store
            )
        elif workflow == "research":
            mod = importlib.import_module("agents.researcher.graph")
            graph = mod.deep_researcher_builder.compile(checkpointer=cp, store=store)
        elif workflow == "deep_agent":
            mod = importlib.import_module("agents.deep_agent.agent")
            graph = mod.build_deep_agent(checkpointer=cp, store=store)
        elif workflow == "email":
            mod = importlib.import_module("agents.email_agent.graph")
            graph = mod.overall_workflow.compile(checkpointer=cp, store=store)
        elif workflow == "rag":
            mod = importlib.import_module("agents.corrective_rag.graph")
            graph = mod.builder.compile(checkpointer=cp, store=store)
        elif workflow == "assistant":
            from langchain.agents import create_agent
            from utils.models import get_raw_model

            mod = importlib.import_module("agents.101.agent")
            graph = create_agent(
                model=get_raw_model(),
                tools=[mod.get_weather, mod.get_user_preferences, mod.book_recommendation],
                system_prompt=(
                    "You are a helpful personal assistant. You can check live weather "
                    "for any city coordinates, look up user preferences, and recommend "
                    "movies based on preferences. Always be concise and friendly."
                ),
                checkpointer=cp,
            )
        else:
            raise ValueError(f"Unsupported workflow: {workflow}")

        _COMPILED_GRAPHS[key] = graph
        return graph


def _format_role(node: str, namespace: tuple[str, ...]) -> str:
    ns_text = " / ".join(n.split(":")[0] for n in namespace) if namespace else ""
    base = node.replace("_", " ").title()
    return f"{ns_text} -> {base}" if ns_text else base


def _truncate(text: str, limit: int = 420) -> str:
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."


def _summarize_update(node: str, data: Any) -> dict[str, Any]:
    """Convert a LangGraph node update dict into a clean timeline event summary."""
    detail_parts: list[str] = []
    tool_calls: list[dict[str, Any]] = []
    kind = "agent"
    final_candidate: str | None = None

    if isinstance(data, dict):
        # Status / RAG metadata
        if data.get("status"):
            detail_parts.append(f"Status: {data['status']}")
        if data.get("classification_decision"):
            reason = data.get("classification_reasoning", "")
            detail_parts.append(
                f"Triage: {data['classification_decision'].upper()}"
                + (f" — {reason}" if reason else "")
            )
            kind = "router"
        if data.get("customer_id") is not None:
            detail_parts.append(f"Verified Customer ID: {data['customer_id']}")
            kind = "verify"
        if data.get("loaded_memory"):
            detail_parts.append(f"Memory loaded:\n{_truncate(str(data['loaded_memory']), 240)}")
            kind = "memory"
        if data.get("research_brief"):
            detail_parts.append(f"Brief: {_truncate(str(data['research_brief']), 260)}")
            kind = "planner"
        if data.get("compressed_research"):
            detail_parts.append(f"Compressed findings: {_truncate(str(data['compressed_research']), 260)}")
            kind = "subagent"
        if data.get("relevant_documents") is not None:
            detail_parts.append(f"Relevant sources kept: {len(data['relevant_documents'])}")
            kind = "grader"
        if data.get("documents") is not None:
            detail_parts.append(f"Documents retrieved: {len(data['documents'])}")
            kind = "tool"
        if "is_grounded" in data:
            detail_parts.append(
                "Grounding check: "
                + ("PASSED (verified)" if data["is_grounded"] else f"RETRY — {data.get('hallucination_feedback', '')}")
            )
            kind = "grader"
        if data.get("answer"):
            final_candidate = extract_text(data["answer"])
            detail_parts.append(_truncate(final_candidate, 300))
        if data.get("final_report"):
            final_candidate = extract_text(data["final_report"])
            detail_parts.append(f"Final report ready ({len(final_candidate)} chars)")
            kind = "output"

        # Inspect message arrays (messages / supervisor_messages / researcher_messages)
        for msg_key in ("messages", "supervisor_messages", "researcher_messages"):
            msgs = data.get(msg_key)
            if isinstance(msgs, dict) and msgs.get("type") == "override":
                msgs = msgs.get("value", [])
            if not isinstance(msgs, list) or not msgs:
                continue
            last_msg = msgs[-1]
            if isinstance(last_msg, AIMessage):
                tcs = getattr(last_msg, "tool_calls", None) or []
                for tc in tcs:
                    tc_name = tc.get("name", "tool")
                    tc_args = tc.get("args", {})
                    tool_calls.append({"name": tc_name, "args": tc_args})
                    arg_preview = _truncate(json.dumps(tc_args, default=str), 160)
                    detail_parts.append(f"Calls `{tc_name}`({arg_preview})")
                    kind = "handoff" if "subagent" in tc_name or tc_name in ("task", "ConductResearch") else "tool"
                text = extract_text(last_msg.content)
                if text:
                    detail_parts.append(_truncate(text, 300))
                    if not tcs:
                        final_candidate = text
            elif isinstance(last_msg, ToolMessage):
                obs = extract_text(last_msg.content)
                tool_name = getattr(last_msg, "name", "tool")
                detail_parts.append(f"Result from `{tool_name}`: {_truncate(obs, 240)}")
                kind = "tool"
            elif isinstance(last_msg, dict):
                role = last_msg.get("role", "")
                content = extract_text(last_msg.get("content", ""))
                if role == "tool":
                    detail_parts.append(f"Tool result: {_truncate(content, 240)}")
                    kind = "tool"
                elif content:
                    detail_parts.append(_truncate(content, 220))

    if node in ("load_memory", "create_memory"):
        kind = "memory"
    elif node in ("verify_info",):
        kind = "verify"
    elif node in ("supervisor", "research_supervisor", "triage_router"):
        kind = "router"
    elif node in ("human_input",):
        kind = "hitl"

    title_map = {
        "verify_info": "Verify Customer Identity",
        "load_memory": "Recall Long-Term Memory",
        "create_memory": "Save Memory Profile",
        "supervisor": "Supervisor Routing",
        "supervisor_tools": "Parallel Sub-Agent Execution",
        "research_supervisor": "Research Supervisor",
        "researcher": "Sub-Researcher Thinking",
        "researcher_tools": "Web Search Execution",
        "compress_research": "Compress Research Findings",
        "clarify_with_user": "Scope Clarification",
        "write_research_brief": "Write Research Brief",
        "final_report_generation": "Synthesize Final Report",
        "triage_router": "Email Triage Router",
        "response_agent": "Email Response Agent",
        "retrieve_documents": "Free Web Retrieval",
        "grade_documents": "Grade Document Relevance",
        "generate_answer": "Generate Grounded Answer",
        "check_hallucinations": "Verify Against Hallucinations",
        "no_response": "Abstain (No Reliable Sources)",
        "human_input": "Human Review / Approval",
    }

    return {
        "kind": kind,
        "title": title_map.get(node, node.replace("_", " ").title()),
        "detail": "\n".join(p for p in detail_parts if p) or "Completed step.",
        "tool_calls": tool_calls,
        "final_candidate": final_candidate,
    }


def _serialize_interrupt(raw_interrupt: Any, workflow: str, thread_id: str) -> dict[str, Any]:
    """Build a structured UI HITL interrupt payload from LangGraph __interrupt__."""
    val = raw_interrupt
    if isinstance(raw_interrupt, (list, tuple)) and raw_interrupt:
        first = raw_interrupt[0]
        val = getattr(first, "value", first)
    elif hasattr(raw_interrupt, "value"):
        val = raw_interrupt.value

    meta = WORKFLOW_META.get(workflow, {})
    hitl_mode = meta.get("hitl_mode", "reply")
    actions = ["approve", "edit", "reject"] if hitl_mode == "decision" else ["reply", "skip"]

    prompt = ""
    action_requests = None
    if isinstance(val, dict):
        # DeepAgents HumanInTheLoopMiddleware format
        if "action_requests" in val:
            action_requests = val["action_requests"]
            lines = []
            for req in action_requests:
                name = req.get("name", "action")
                args = req.get("args", {})
                lines.append(f"Pending action: `{name}`\n{json.dumps(args, indent=2, default=str)[:800]}")
            prompt = "\n\n".join(lines) or "Approval required to continue."
            hitl_mode = "decision"
            actions = ["approve", "edit", "reject"]
        else:
            prompt = json.dumps(val, indent=2, default=str)[:800]
    else:
        prompt = str(val)

    return {
        "thread_id": thread_id,
        "workflow": workflow,
        "hitl_mode": hitl_mode,
        "actions": actions,
        "prompt": prompt,
        "action_requests": action_requests,
    }


def build_resume_command(workflow: str, action: str, value: Any, pending_interrupt: dict | None) -> Command:
    """Convert UI Approve / Edit / Reject / Reply button click into Command(resume=...)."""
    action_lower = (action or "reply").lower().strip()
    is_decision = (pending_interrupt or {}).get("hitl_mode") == "decision" or workflow == "deep_agent"

    if is_decision:
        if action_lower == "approve":
            return Command(resume={"decisions": [{"type": "approve"}]})
        if action_lower == "reject":
            msg = str(value or "User rejected this action.")
            return Command(resume={"decisions": [{"type": "reject", "message": msg}]})
        if action_lower == "edit":
            # Support editing JSON args for the pending tool call
            reqs = (pending_interrupt or {}).get("action_requests") or []
            base_req = reqs[0] if reqs else {}
            edited_args = value
            if isinstance(value, str):
                try:
                    edited_args = json.loads(value)
                except Exception:
                    # If plain text was supplied for write_file, replace content cleanly
                    orig_args = dict(base_req.get("args", {})) if isinstance(base_req.get("args"), dict) else {}
                    if "content" in orig_args:
                        orig_args["content"] = value
                    else:
                        orig_args["note"] = value
                    edited_args = orig_args
            return Command(
                resume={
                    "decisions": [
                        {
                            "type": "edit",
                            "edited_action": {
                                "name": base_req.get("name", "write_file"),
                                "args": edited_args,
                            },
                        }
                    ]
                }
            )
        return Command(resume={"decisions": [{"type": "approve"}]})

    # Reply / Skip HITL (Email notify, Music Store verification, Research clarification)
    if action_lower in ("skip", "reject"):
        return Command(resume="skip")
    return Command(resume=str(value if value is not None else ""))


def _sse(event: str, payload: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, default=str)}\n\n"


def _normalize_chunk(chunk: Any) -> tuple[tuple[str, ...], dict[str, Any]]:
    """Normalize LangGraph stream chunk whether subgraphs=True or False."""
    if isinstance(chunk, tuple) and len(chunk) == 2 and isinstance(chunk[0], tuple):
        ns, update = chunk
        return ns, update if isinstance(update, dict) else {"value": update}
    return (), chunk if isinstance(chunk, dict) else {"value": chunk}


async def stream_workflow(
    workflow: str,
    input_data: Any,
    workspace_id: str,
    thread_id: str | None = None,
    is_resume: bool = False,
) -> AsyncIterator[str]:
    """Yield SSE events while executing or resuming a workspace-scoped LangGraph workflow."""
    if workflow not in WORKFLOW_META:
        yield _sse("error", {"message": f"Unknown workflow '{workflow}'"})
        return

    ws = (workspace_id or "").strip()
    if not ws:
        yield _sse("error", {"message": "workspace_id is required."})
        return

    meta = WORKFLOW_META[workflow]
    tid = thread_id or f"{workflow}-{uuid.uuid4().hex[:8]}"
    existing = THREADS.get(tid)
    if existing and existing.get("workspace_id") != ws:
        yield _sse("error", {"message": "Thread not found in this workspace."})
        return
    t_start = time.perf_counter()
    now_iso = datetime.now().isoformat(timespec="seconds")

    record = THREADS.setdefault(
        tid,
        {
            "thread_id": tid,
            "workspace_id": ws,
            "workflow": workflow,
            "label": meta["label"],
            "created_at": now_iso,
            "status": "running",
            "steps": [],
            "final_output": "",
            "pending_interrupt": None,
        },
    )
    record["status"] = "running"
    record["pending_interrupt"] = None

    yield _sse(
        "start",
        {
            "thread_id": tid,
            "workflow": workflow,
            "label": meta["label"],
            "pipeline": meta["pipeline"],
            "is_resume": is_resume,
        },
    )

    try:
        graph = get_workflow_graph(workflow, ws)
    except Exception as exc:
        record["status"] = "error"
        yield _sse("error", {"message": f"Failed to initialize {workflow}: {exc}"})
        return

    config = {"configurable": {"thread_id": tid, "workspace_id": ws}, "recursion_limit": 40}
    queue: asyncio.Queue[tuple[str, Any]] = asyncio.Queue()
    loop = asyncio.get_running_loop()

    async def _run_async():
        try:
            async for chunk in graph.astream(
                input_data, config=config, stream_mode="updates", subgraphs=True
            ):
                await queue.put(("chunk", chunk))
        except Exception as exc:
            await queue.put(("err", exc))
        finally:
            await queue.put(("eof", None))

    def _run_sync():
        try:
            for chunk in graph.stream(
                input_data, config=config, stream_mode="updates", subgraphs=True
            ):
                asyncio.run_coroutine_threadsafe(queue.put(("chunk", chunk)), loop).result()
        except Exception as exc:
            asyncio.run_coroutine_threadsafe(queue.put(("err", exc)), loop).result()
        finally:
            asyncio.run_coroutine_threadsafe(queue.put(("eof", None)), loop).result()

    if meta["is_async"]:
        task = asyncio.create_task(_run_async())
    else:
        task = None
        threading.Thread(target=_run_sync, daemon=True).start()

    latest_output = record.get("final_output", "")
    step_count = len(record["steps"])
    interrupted = False

    while True:
        kind, payload = await queue.get()
        if kind == "eof":
            break
        if kind == "err":
            record["status"] = "error"
            yield _sse("error", {"message": str(payload), "thread_id": tid})
            return

        ns, update = _normalize_chunk(payload)

        if "__interrupt__" in update:
            intr = _serialize_interrupt(update["__interrupt__"], workflow, tid)
            record["status"] = "interrupted"
            record["pending_interrupt"] = intr
            interrupted = True
            step_obj = {
                "node": "interrupt",
                "agent_role": "Human-in-the-Loop Gate",
                "namespace": list(ns),
                "kind": "hitl",
                "title": "Paused for Human Approval",
                "detail": _truncate(intr["prompt"], 420),
                "tool_calls": [],
                "elapsed_ms": round((time.perf_counter() - t_start) * 1000),
                "status": "paused",
            }
            record["steps"].append(step_obj)
            yield _sse("step", step_obj)
            yield _sse("interrupt", intr)
            continue

        for node_name, node_data in update.items():
            if node_name.startswith("__"):
                continue
            summary = _summarize_update(node_name, node_data)
            step_count += 1
            step_obj = {
                "node": node_name,
                "agent_role": _format_role(node_name, ns),
                "namespace": list(ns),
                "kind": summary["kind"],
                "title": summary["title"],
                "detail": summary["detail"],
                "tool_calls": summary["tool_calls"],
                "elapsed_ms": round((time.perf_counter() - t_start) * 1000),
                "status": "done",
            }
            record["steps"].append(step_obj)
            yield _sse("step", step_obj)

            # Prefer top-level final responses as displayed output
            if summary["final_candidate"] and (not ns or workflow == "deep_agent"):
                latest_output = summary["final_candidate"]
                record["final_output"] = latest_output
                yield _sse(
                    "output",
                    {
                        "thread_id": tid,
                        "node": node_name,
                        "text": latest_output,
                    },
                )

    if task is not None:
        await task

    # Double-check graph state for interrupts missed by stream updates
    if not interrupted:
        try:
            snap = graph.get_state(config)
            if snap and getattr(snap, "interrupts", None):
                intr = _serialize_interrupt(snap.interrupts, workflow, tid)
                record["status"] = "interrupted"
                record["pending_interrupt"] = intr
                interrupted = True
                yield _sse("interrupt", intr)
        except Exception:
            pass

    if not interrupted:
        record["status"] = "completed"
        if latest_output:
            record["final_output"] = latest_output

    yield _sse(
        "done",
        {
            "thread_id": tid,
            "workflow": workflow,
            "status": record["status"],
            "total_ms": round((time.perf_counter() - t_start) * 1000),
            "steps_count": len(record["steps"]),
            "final_output": latest_output,
        },
    )


def get_memory_snapshot(workspace_id: str) -> dict[str, Any]:
    """Return workspace-isolated email memories, Music Store profiles, and Deep Agent notes."""
    from platform_db import list_workspace_memories

    ws = (workspace_id or "").strip()
    if not ws:
        return {"email_memories": [], "music_profiles": [], "deep_agent_memories": []}

    email_memories = list_workspace_memories(ws, namespace="email", limit=25)

    music_profiles: list[dict[str, Any]] = []
    music_key = _scope_key(ws, "music_store")
    if music_key in _STORES:
        store = _STORES[music_key]
        try:
            for item in store.search(("memory_profile",)):
                music_profiles.append({"namespace": list(item.namespace), "key": item.key, "value": item.value})
        except Exception:
            pass

    deep_memories: list[dict[str, Any]] = []
    deep_key = _scope_key(ws, "deep_agent")
    if deep_key in _STORES:
        store = _STORES[deep_key]
        try:
            for item in store.search(()):
                deep_memories.append({"namespace": list(item.namespace), "key": item.key, "value": item.value})
        except Exception:
            pass

    return {
        "email_memories": email_memories,
        "music_profiles": music_profiles,
        "deep_agent_memories": deep_memories,
    }


def get_thread(thread_id: str, workspace_id: str) -> dict[str, Any] | None:
    """Return thread record strictly if it belongs to `workspace_id`."""
    ws = (workspace_id or "").strip()
    if not ws:
        return None
    record = THREADS.get(thread_id)
    if not record or record.get("workspace_id") != ws:
        return None
    return record


def list_threads(workspace_id: str, limit: int = 12) -> list[dict[str, Any]]:
    """Return recent threads belonging strictly to `workspace_id`."""
    ws = (workspace_id or "").strip()
    if not ws:
        return []
    items = [t for t in THREADS.values() if t.get("workspace_id") == ws]
    items.reverse()
    return [
        {
            "thread_id": t["thread_id"],
            "workflow": t["workflow"],
            "label": t["label"],
            "status": t["status"],
            "created_at": t["created_at"],
            "steps_count": len(t["steps"]),
            "has_interrupt": bool(t.get("pending_interrupt")),
        }
        for t in items[:limit]
    ]
