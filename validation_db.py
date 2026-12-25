"""KRICHVORA — Phase 3 Market Validation Storage & Scoring Engine.

Tracks REAL customer discovery evidence strictly per workspace without
fabricating interviews, quotes, or pilot commitments.

Implements Sections 2–12 of the Phase 3 Market Validation document:
  - Validation hypotheses (H1–H5)
  - 20-interview discovery sample across 4 segments (5 each)
  - 18-field Interview Evidence Register (consent-tracked)
  - Weighted Opportunity Comparison (3 flagship candidates × 7 criteria)
  - 14-field Pilot Design Template
  - Dynamic Validation Targets & Decision Report export (Go / Revise / Stop)
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from typing import Any

from platform_db import get_conn, log_audit_conn

SEGMENTS: dict[str, dict[str, Any]] = {
    "founders": {"label": "Business owners & startup founders", "target": 5},
    "operations": {"label": "Operations & team managers", "target": 5},
    "consultants": {"label": "Independent professionals & consultants", "target": 5},
    "tech_leaders": {"label": "Technology & AI decision-makers", "target": 5},
}

DEFAULT_HYPOTHESES: list[dict[str, str]] = [
    {
        "id": "H1",
        "statement": "Target businesses experience recurring, time-consuming work that could benefit from coordinated AI execution.",
        "evidence_required": "Recent examples, frequency, time spent, people involved, and business impact.",
    },
    {
        "id": "H2",
        "statement": "Current tools do not adequately solve the complete workflow.",
        "evidence_required": "Tools currently used, workarounds, handoffs, failure points, and unresolved steps.",
    },
    {
        "id": "H3",
        "statement": "Customers value completed and verified work more than another AI chat interface.",
        "evidence_required": "Preference for end-to-end outcomes, review requirements, and workflow examples.",
    },
    {
        "id": "H4",
        "statement": "KRICHVORA's combination of business context, agent coordination, verification, permissions, and human oversight is meaningfully differentiated.",
        "evidence_required": "Customer reactions to a neutral concept description and comparison with current alternatives.",
    },
    {
        "id": "H5",
        "statement": "A sufficiently strong problem and solution fit exists to justify a prototype or paid pilot.",
        "evidence_required": "Concrete next-step commitments, pilot interest, budget ownership, or willingness to pay.",
    },
]

OPPORTUNITY_CRITERIA: list[dict[str, Any]] = [
    {"key": "frequency", "label": "Problem frequency", "weight": 0.15},
    {"key": "severity", "label": "Problem severity / business impact", "weight": 0.15},
    {"key": "dissatisfaction", "label": "Dissatisfaction with current solutions", "weight": 0.15},
    {"key": "willingness", "label": "Willingness to test or pay", "weight": 0.20},
    {"key": "repeatability", "label": "Repeatability across customers", "weight": 0.10},
    {"key": "feasibility", "label": "Technical feasibility", "weight": 0.10},
    {"key": "differentiation", "label": "Differentiation potential", "weight": 0.15},
]

OPPORTUNITIES: dict[str, str] = {
    "research_reporting": "Business Research and Reporting",
    "operations_automation": "Business Operations Automation",
    "customer_support": "Customer Support Workforce",
}

DEFAULT_CHECKLIST: list[tuple[str, str]] = [
    ("c1", "Recruit participants across the four target segments."),
    ("c2", "Complete and document 20 discovery interviews."),
    ("c3", "Identify recurring problems with real examples."),
    ("c4", "Document current tools, workarounds, and dissatisfaction."),
    ("c5", "Test the KRICHVORA concept without leading participants."),
    ("c6", "Score Research & Reporting, Operations Automation, and Customer Support."),
    ("c7", "Secure prototype reviews and pilot discussions."),
    ("c8", "Record willingness-to-pay evidence separately from general interest."),
    ("c9", "Produce the final validation decision report."),
    ("c10", "Update the product positioning and flagship use case based on evidence."),
]

INTERVIEW_QUESTIONS: list[str] = [
    "Walk me through a typical working week. Which tasks consume the most time?",
    "Tell me about a recent task or process that was repetitive, slow, or difficult to coordinate.",
    "How often does that situation occur?",
    "Who is involved, and how many handoffs or approvals are required?",
    "What tools, software, or manual processes do you currently use?",
    "What have you already tried to improve or automate this process?",
    "Where do the current tools or processes fail? Can you describe a recent example?",
    "What happens when information is incorrect, incomplete, or delayed?",
    "How do you check work before it is sent to a customer, colleague, or decision-maker?",
    "What is the practical impact: time, cost, missed opportunities, errors, or customer experience?",
    "If you could improve one part of this process, which would matter most and why?",
    "What security, privacy, approval, or integration requirements would a solution need to meet?",
    "Who would decide whether to adopt a solution, and what would influence that decision?",
    "Have you allocated budget to solve this problem or purchased a solution for it before?",
    "Would you be willing to review a prototype or discuss a small pilot? What would the pilot need to demonstrate?",
]

NEUTRAL_CONCEPT_SCRIPT = (
    "KRICHVORA is being developed as an AI workforce platform for professionals and businesses. "
    "A user describes a business objective; the platform can plan the work, coordinate suitable AI "
    "agents and models, use authorized tools and business knowledge, verify outputs, request human "
    "approval where needed, and deliver the result with a record of what happened."
)

CONCEPT_OPENING = (
    "We are researching how professionals and businesses manage recurring work and use AI tools. "
    "This is a discovery conversation, not a sales pitch. We are interested in your actual experiences, "
    "including what does not work. May I take notes? I will not attribute comments to you by name without permission."
)


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def init_validation_db() -> None:
    """Create Phase 3 validation tables idempotently (no fabricated data seeded)."""
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS p3_interviews (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                interview_date TEXT NOT NULL,
                segment TEXT NOT NULL,
                role TEXT NOT NULL,
                org_type TEXT NOT NULL DEFAULT '',
                consent_obtained INTEGER NOT NULL DEFAULT 0,
                problem_words TEXT NOT NULL DEFAULT '',
                recent_example TEXT NOT NULL DEFAULT '',
                frequency TEXT NOT NULL DEFAULT '',
                current_tools TEXT NOT NULL DEFAULT '',
                time_cost_impact TEXT NOT NULL DEFAULT '',
                failure_points TEXT NOT NULL DEFAULT '',
                required_integrations TEXT NOT NULL DEFAULT '',
                security_needs TEXT NOT NULL DEFAULT '',
                concept_reaction TEXT NOT NULL DEFAULT '',
                main_objections TEXT NOT NULL DEFAULT '',
                willing_to_test TEXT NOT NULL DEFAULT '',
                willing_to_pay TEXT NOT NULL DEFAULT '',
                next_step TEXT NOT NULL DEFAULT '',
                interpretation TEXT NOT NULL DEFAULT '',
                recurring_problem INTEGER NOT NULL DEFAULT 0,
                prototype_interest INTEGER NOT NULL DEFAULT 0,
                pilot_commitment INTEGER NOT NULL DEFAULT 0,
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS p3_hypotheses (
                workspace_id TEXT NOT NULL,
                id TEXT NOT NULL,
                statement TEXT NOT NULL,
                evidence_required TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                evidence_notes TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL,
                PRIMARY KEY (workspace_id, id)
            );

            CREATE TABLE IF NOT EXISTS p3_opportunity_scores (
                workspace_id TEXT NOT NULL,
                opportunity_key TEXT NOT NULL,
                scores_json TEXT NOT NULL DEFAULT '{}',
                notes TEXT NOT NULL DEFAULT '',
                weighted_total REAL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (workspace_id, opportunity_key)
            );

            CREATE TABLE IF NOT EXISTS p3_pilots (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                org_participant TEXT NOT NULL,
                segment_role TEXT NOT NULL DEFAULT '',
                problem TEXT NOT NULL,
                existing_workflow TEXT NOT NULL DEFAULT '',
                baseline_metrics TEXT NOT NULL DEFAULT '',
                proposed_workflow TEXT NOT NULL DEFAULT '',
                required_integrations TEXT NOT NULL DEFAULT '',
                approval_points TEXT NOT NULL DEFAULT '',
                success_metric TEXT NOT NULL DEFAULT '',
                duration TEXT NOT NULL DEFAULT '',
                data_consent TEXT NOT NULL DEFAULT '',
                owner_decision_maker TEXT NOT NULL DEFAULT '',
                paid_status TEXT NOT NULL DEFAULT 'discussion',
                next_action_date TEXT NOT NULL DEFAULT '',
                stage TEXT NOT NULL DEFAULT 'proposed',
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS p3_checklist (
                workspace_id TEXT NOT NULL,
                item_id TEXT NOT NULL,
                label TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (workspace_id, item_id)
            );
            """
        )


def _ensure_workspace_rows(conn, workspace_id: str) -> None:
    now = _now()
    for h in DEFAULT_HYPOTHESES:
        conn.execute(
            """INSERT OR IGNORE INTO p3_hypotheses
               (workspace_id, id, statement, evidence_required, status, evidence_notes, updated_at)
               VALUES (?,?,?,?,?,?,?)""",
            (workspace_id, h["id"], h["statement"], h["evidence_required"], "pending", "", now),
        )
    for opp_key in OPPORTUNITIES:
        conn.execute(
            """INSERT OR IGNORE INTO p3_opportunity_scores
               (workspace_id, opportunity_key, scores_json, notes, weighted_total, updated_at)
               VALUES (?,?,?,?,?,?)""",
            (workspace_id, opp_key, json.dumps({}), "", None, now),
        )
    for cid, label in DEFAULT_CHECKLIST:
        conn.execute(
            """INSERT OR IGNORE INTO p3_checklist (workspace_id, item_id, label, completed, updated_at)
               VALUES (?,?,?,?,?)""",
            (workspace_id, cid, label, 0, now),
        )


def compute_weighted_score(scores: dict[str, Any]) -> float | None:
    """Weighted score = sum of (criterion_score / 5 * weight), expressed on 0-100 scale."""
    total = 0.0
    any_scored = False
    for crit in OPPORTUNITY_CRITERIA:
        raw = scores.get(crit["key"])
        if raw is None or raw == "":
            continue
        val = float(raw)
        if val < 1 or val > 5:
            raise ValueError(f"Criterion '{crit['key']}' must be scored between 1 and 5.")
        total += (val / 5.0) * crit["weight"]
        any_scored = True
    return round(total * 100.0, 1) if any_scored else None


def get_validation_overview(workspace_id: str) -> dict[str, Any]:
    with get_conn() as conn:
        _ensure_workspace_rows(conn, workspace_id)
        interviews = [dict(r) for r in conn.execute("SELECT * FROM p3_interviews WHERE workspace_id = ? ORDER BY created_at DESC", (workspace_id,)).fetchall()]
        hypotheses = [dict(r) for r in conn.execute("SELECT * FROM p3_hypotheses WHERE workspace_id = ? ORDER BY id ASC", (workspace_id,)).fetchall()]
        opp_rows = conn.execute("SELECT * FROM p3_opportunity_scores WHERE workspace_id = ?", (workspace_id,)).fetchall()
        pilots = [dict(r) for r in conn.execute("SELECT * FROM p3_pilots WHERE workspace_id = ? ORDER BY created_at DESC", (workspace_id,)).fetchall()]
        checklist = [dict(r) for r in conn.execute("SELECT * FROM p3_checklist WHERE workspace_id = ? ORDER BY CAST(SUBSTR(item_id, 2) AS INTEGER) ASC", (workspace_id,)).fetchall()]

    opportunities = []
    for r in opp_rows:
        opportunities.append(
            {
                "key": r["opportunity_key"],
                "label": OPPORTUNITIES.get(r["opportunity_key"], r["opportunity_key"]),
                "scores": json.loads(r["scores_json"] or "{}"),
                "notes": r["notes"],
                "weighted_total": r["weighted_total"],
                "updated_at": r["updated_at"],
            }
        )
    opportunities.sort(key=lambda x: (x["weighted_total"] is None, -(x["weighted_total"] or 0.0)))

    seg_counts = {k: 0 for k in SEGMENTS}
    recurring_count = 0
    proto_count = 0
    pilot_commit_count = 0
    for iv in interviews:
        if iv["segment"] in seg_counts:
            seg_counts[iv["segment"]] += 1
        recurring_count += int(bool(iv["recurring_problem"]))
        proto_count += int(bool(iv["prototype_interest"]))
        pilot_commit_count += int(bool(iv["pilot_commitment"]))

    scored_opps = sum(1 for o in opportunities if o["weighted_total"] is not None)
    completed_n = len(interviews)

    # Honest recommendation (never says 'go' without real evidence!)
    if completed_n == 0:
        recommendation = "pending"
        rec_reason = "No customer interviews recorded yet. Complete discovery interviews before selecting a flagship use case."
    elif completed_n >= 20 and recurring_count >= 12 and proto_count >= 8 and pilot_commit_count >= 3 and scored_opps == 3:
        recommendation = "go"
        rec_reason = "Initial discovery thresholds met with documented recurring problems, prototype interest, and pilot commitments."
    elif recurring_count >= 6 or completed_n >= 10:
        recommendation = "revise"
        rec_reason = "Partial evidence collected; continue discovery or refine target segment, workflow, or value proposition."
    else:
        recommendation = "pending"
        rec_reason = f"Discovery in progress ({completed_n} / 20 interviews completed)."

    top_opp = opportunities[0]["label"] if opportunities and opportunities[0]["weighted_total"] is not None else "Pending evidence"

    return {
        "workspace_id": workspace_id,
        "status": "Customer validation pending" if recommendation == "pending" else recommendation.upper(),
        "recommendation": recommendation,
        "recommendation_reason": rec_reason,
        "targets": {
            "interviews_completed": completed_n,
            "interviews_target": 20,
            "recurring_problems": recurring_count,
            "recurring_target": 12,
            "prototype_interest": proto_count,
            "prototype_target": 8,
            "pilot_commitments": max(pilot_commit_count, len(pilots)),
            "pilot_target": 3,
            "opportunities_scored": scored_opps,
            "opportunities_target": 3,
            "selected_use_case": top_opp if recommendation == "go" else f"Pending evidence (leading: {top_opp})" if scored_opps else "Pending evidence",
        },
        "segments": [
            {"key": k, "label": v["label"], "count": seg_counts[k], "target": v["target"]}
            for k, v in SEGMENTS.items()
        ],
        "hypotheses": hypotheses,
        "opportunities": opportunities,
        "criteria": OPPORTUNITY_CRITERIA,
        "interviews": interviews,
        "pilots": pilots,
        "checklist": checklist,
        "guide": {
            "opening": CONCEPT_OPENING,
            "questions": INTERVIEW_QUESTIONS,
            "neutral_concept": NEUTRAL_CONCEPT_SCRIPT,
        },
    }


def add_interview(workspace_id: str, payload: dict[str, Any], actor: str, role: str) -> dict[str, Any]:
    segment = str(payload.get("segment", "")).strip().lower()
    if segment not in SEGMENTS:
        raise ValueError(f"Segment must be one of: {', '.join(SEGMENTS.keys())}")
    participant_role = str(payload.get("role", "")).strip()
    if not participant_role:
        raise ValueError("Participant role is required.")
    if not payload.get("consent_obtained"):
        raise ValueError("Participant consent must be confirmed before recording interview notes.")

    iid = f"INT-{uuid.uuid4().hex[:6].upper()}"
    now = _now()
    with get_conn() as conn:
        _ensure_workspace_rows(conn, workspace_id)
        conn.execute(
            """INSERT INTO p3_interviews (
                id, workspace_id, interview_date, segment, role, org_type, consent_obtained,
                problem_words, recent_example, frequency, current_tools, time_cost_impact,
                failure_points, required_integrations, security_needs, concept_reaction,
                main_objections, willing_to_test, willing_to_pay, next_step, interpretation,
                recurring_problem, prototype_interest, pilot_commitment, created_by, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                iid,
                workspace_id,
                str(payload.get("interview_date") or now[:10]),
                segment,
                participant_role,
                str(payload.get("org_type", "")).strip(),
                1,
                str(payload.get("problem_words", "")).strip(),
                str(payload.get("recent_example", "")).strip(),
                str(payload.get("frequency", "")).strip(),
                str(payload.get("current_tools", "")).strip(),
                str(payload.get("time_cost_impact", "")).strip(),
                str(payload.get("failure_points", "")).strip(),
                str(payload.get("required_integrations", "")).strip(),
                str(payload.get("security_needs", "")).strip(),
                str(payload.get("concept_reaction", "")).strip(),
                str(payload.get("main_objections", "")).strip(),
                str(payload.get("willing_to_test", "")).strip(),
                str(payload.get("willing_to_pay", "")).strip(),
                str(payload.get("next_step", "")).strip(),
                str(payload.get("interpretation", "")).strip(),
                1 if payload.get("recurring_problem") else 0,
                1 if payload.get("prototype_interest") else 0,
                1 if payload.get("pilot_commitment") else 0,
                actor,
                now,
            ),
        )
        log_audit_conn(conn, workspace_id, actor, role, "validation.interview_logged", "p3_interview", iid, {"segment": segment}, now)
        row = conn.execute("SELECT * FROM p3_interviews WHERE id = ?", (iid,)).fetchone()
        return dict(row)


def delete_interview(workspace_id: str, interview_id: str, actor: str, role: str) -> None:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM p3_interviews WHERE id = ? AND workspace_id = ?", (interview_id, workspace_id))
        if cur.rowcount == 0:
            raise ValueError("Interview record not found in this workspace.")
        log_audit_conn(conn, workspace_id, actor, role, "validation.interview_deleted", "p3_interview", interview_id, {})


def update_hypothesis(workspace_id: str, hid: str, status: str, notes: str, actor: str, role: str) -> dict[str, Any]:
    st = (status or "").lower().strip()
    if st not in ("pending", "supporting", "mixed", "refuted"):
        raise ValueError("Status must be pending, supporting, mixed, or refuted.")
    now = _now()
    with get_conn() as conn:
        _ensure_workspace_rows(conn, workspace_id)
        cur = conn.execute(
            "UPDATE p3_hypotheses SET status = ?, evidence_notes = ?, updated_at = ? WHERE workspace_id = ? AND id = ?",
            (st, (notes or "").strip(), now, workspace_id, hid.upper()),
        )
        if cur.rowcount == 0:
            raise ValueError(f"Hypothesis '{hid}' not found.")
        log_audit_conn(conn, workspace_id, actor, role, "validation.hypothesis_updated", "p3_hypothesis", hid.upper(), {"status": st}, now)
        return dict(conn.execute("SELECT * FROM p3_hypotheses WHERE workspace_id = ? AND id = ?", (workspace_id, hid.upper())).fetchone())


def update_opportunity_score(workspace_id: str, opp_key: str, scores: dict[str, Any], notes: str, actor: str, role: str) -> dict[str, Any]:
    if opp_key not in OPPORTUNITIES:
        raise ValueError(f"Unknown opportunity '{opp_key}'.")
    weighted = compute_weighted_score(scores)
    now = _now()
    clean_scores = {c["key"]: int(scores[c["key"]]) for c in OPPORTUNITY_CRITERIA if scores.get(c["key"]) not in (None, "")}
    with get_conn() as conn:
        _ensure_workspace_rows(conn, workspace_id)
        conn.execute(
            """UPDATE p3_opportunity_scores SET scores_json = ?, notes = ?, weighted_total = ?, updated_at = ?
               WHERE workspace_id = ? AND opportunity_key = ?""",
            (json.dumps(clean_scores), (notes or "").strip(), weighted, now, workspace_id, opp_key),
        )
        log_audit_conn(conn, workspace_id, actor, role, "validation.opportunity_scored", "p3_opportunity", opp_key, {"weighted_total": weighted}, now)
        return {
            "key": opp_key,
            "label": OPPORTUNITIES[opp_key],
            "scores": clean_scores,
            "notes": (notes or "").strip(),
            "weighted_total": weighted,
            "updated_at": now,
        }


def add_pilot(workspace_id: str, payload: dict[str, Any], actor: str, role: str) -> dict[str, Any]:
    org = str(payload.get("org_participant", "")).strip()
    problem = str(payload.get("problem", "")).strip()
    if not org or not problem:
        raise ValueError("Organization / participant and problem description are required.")
    pid = f"PLT-{uuid.uuid4().hex[:6].upper()}"
    now = _now()
    with get_conn() as conn:
        _ensure_workspace_rows(conn, workspace_id)
        conn.execute(
            """INSERT INTO p3_pilots (
                id, workspace_id, org_participant, segment_role, problem, existing_workflow,
                baseline_metrics, proposed_workflow, required_integrations, approval_points,
                success_metric, duration, data_consent, owner_decision_maker, paid_status,
                next_action_date, stage, created_by, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                pid,
                workspace_id,
                org,
                str(payload.get("segment_role", "")).strip(),
                problem,
                str(payload.get("existing_workflow", "")).strip(),
                str(payload.get("baseline_metrics", "")).strip(),
                str(payload.get("proposed_workflow", "")).strip(),
                str(payload.get("required_integrations", "")).strip(),
                str(payload.get("approval_points", "")).strip(),
                str(payload.get("success_metric", "")).strip(),
                str(payload.get("duration", "")).strip(),
                str(payload.get("data_consent", "")).strip(),
                str(payload.get("owner_decision_maker", "")).strip(),
                str(payload.get("paid_status", "discussion")).strip(),
                str(payload.get("next_action_date", "")).strip(),
                str(payload.get("stage", "proposed")).strip(),
                actor,
                now,
            ),
        )
        log_audit_conn(conn, workspace_id, actor, role, "validation.pilot_created", "p3_pilot", pid, {"org": org}, now)
        return dict(conn.execute("SELECT * FROM p3_pilots WHERE id = ?", (pid,)).fetchone())


def toggle_checklist_item(workspace_id: str, item_id: str, completed: bool, actor: str, role: str) -> dict[str, Any]:
    now = _now()
    with get_conn() as conn:
        _ensure_workspace_rows(conn, workspace_id)
        cur = conn.execute(
            "UPDATE p3_checklist SET completed = ?, updated_at = ? WHERE workspace_id = ? AND item_id = ?",
            (1 if completed else 0, now, workspace_id, item_id),
        )
        if cur.rowcount == 0:
            raise ValueError(f"Checklist item '{item_id}' not found.")
        log_audit_conn(conn, workspace_id, actor, role, "validation.checklist_updated", "p3_checklist", item_id, {"completed": bool(completed)}, now)
        return dict(conn.execute("SELECT * FROM p3_checklist WHERE workspace_id = ? AND item_id = ?", (workspace_id, item_id)).fetchone())


def generate_decision_report(workspace_id: str, fmt: str = "md") -> tuple[str, str, str]:
    """Generate an honest Phase 3 Decision Report directly from logged evidence."""
    ov = get_validation_overview(workspace_id)
    if (fmt or "md").lower() == "json":
        return json.dumps(ov, indent=2, default=str), "application/json", "krichvora-phase3-decision-report.json"

    t = ov["targets"]
    lines = [
        "# KRICHVORA — Phase 3 Market Validation Decision Report",
        "",
        f"**Generated:** {_now()} · **Workspace:** `{workspace_id}`",
        f"**Recommendation:** `{ov['recommendation'].upper()}` — {ov['recommendation_reason']}",
        "",
        "## 1. Validation Targets & Denominators",
        f"- Completed interviews: **{t['interviews_completed']} / {t['interviews_target']}**",
        f"- Recurring specific problems: **{t['recurring_problems']} / {t['recurring_target']}** (out of {t['interviews_completed']} completed)",
        f"- Willing to review prototype: **{t['prototype_interest']} / {t['prototype_target']}** (out of {t['interviews_completed']} completed)",
        f"- Pilot discussions / commitments: **{t['pilot_commitments']} / {t['pilot_target']}**",
        f"- Candidate opportunities scored: **{t['opportunities_scored']} / {t['opportunities_target']}**",
        f"- Selected initial use case: **{t['selected_use_case']}**",
        "",
        "## 2. Segment Coverage",
    ]
    for seg in ov["segments"]:
        lines.append(f"- {seg['label']}: **{seg['count']} / {seg['target']}**")

    lines.extend(["", "## 3. Hypothesis Evidence (H1–H5)"])
    for h in ov["hypotheses"]:
        lines.append(f"- **{h['id']}** [`{h['status']}`]: {h['statement']}")
        if h["evidence_notes"]:
            lines.append(f"  - Evidence: {h['evidence_notes']}")

    lines.extend(["", "## 4. Candidate Opportunity Weighted Scores"])
    for o in ov["opportunities"]:
        score_str = f"{o['weighted_total']}%" if o["weighted_total"] is not None else "Not yet scored"
        lines.append(f"- **{o['label']}**: {score_str}" + (f" — {o['notes']}" if o["notes"] else ""))

    lines.extend(["", "## 5. Pilot Commitments"])
    if ov["pilots"]:
        for p in ov["pilots"]:
            lines.append(f"- **{p['org_participant']}** (`{p['paid_status']}`, stage: `{p['stage']}`): {p['problem']}")
    else:
        lines.append("- None recorded yet.")

    lines.extend(["", "## 6. Integrity Notice", "No synthetic or AI-generated interviews are included. Mark hypotheses validated only from actual customer conversations, observed workflows, or documented pilot commitments."])
    return "\n".join(lines), "text/markdown; charset=utf-8", "krichvora-phase3-decision-report.md"


init_validation_db()
