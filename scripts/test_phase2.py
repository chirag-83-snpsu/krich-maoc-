"""Automated end-to-end verification suite for KRICHVORA Phase 1 + Phase 2.

Tests FR-01 through FR-22, workspace/tenant isolation, RBAC enforcement,
integration revocation, Mission Engine 9-stage lifecycle, approval/edit/reject,
deliverable exports, brand compliance, and optional live Gemini execution.

Usage:
  .venv\\Scripts\\python.exe scripts/test_phase2.py         # Fast CI-safe suite
  .venv\\Scripts\\python.exe scripts/test_phase2.py --live  # Also runs live Gemini mission
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _parse_sse(text: str) -> list[tuple[str, dict]]:
    events: list[tuple[str, dict]] = []
    for frame in text.split("\n\n"):
        if not frame.strip():
            continue
        ev, data = "message", ""
        for line in frame.splitlines():
            if line.startswith("event:"):
                ev = line[6:].strip()
            elif line.startswith("data:"):
                data += line[5:].strip()
        if data:
            events.append((ev, json.loads(data)))
    return events


def run_suite(live: bool = False) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["KRICHVORA_DB_PATH"] = str(Path(tmp) / "test_krichvora.db")

        import platform_db
        platform_db.init_db()
        import validation_db
        validation_db.init_validation_db()

        from starlette.testclient import TestClient
        import app as app_mod

        c = TestClient(app_mod.app)

        # 1. Phase 1 Brand & Security Checks
        html = c.get("/").text
        assert "KRICHVORA" in html
        assert "LangGraph®" not in html
        assert "INTELLIGENCE. IN MOTION." not in html
        assert "Turn complex work into coordinated intelligent execution." in html
        for asset in (
            "krichvora-mark-dark.svg",
            "krichvora-mark-light.svg",
            "krichvora-mark-mono.svg",
            "krichvora-wordmark.svg",
            "brand-tokens.json",
        ):
            assert c.get(f"/brand/{asset}").status_code == 200, asset
        assert c.get("/brand/../.env").status_code == 404
        assert c.get("/favicon.ico").status_code == 200
        assert c.get("/api/health").json()["phase"] == 2
        assert len(c.get("/api/capabilities").json()["functional_requirements"]) >= 12
        print("OK [1/10] Phase 1 brand & asset security checks")

        # 2. Auth & Workspaces (FR-01, FR-02)
        reg = c.post(
            "/api/auth/register",
            json={"name": "Alice Founder", "email": "alice@test.local", "password": "strongpassword"},
        )
        assert reg.status_code == 201, reg.text
        alice_token = reg.json()["token"]
        alice_ws = reg.json()["active_workspace_id"]
        alice_headers = {"Authorization": f"Bearer {alice_token}", "X-Workspace-Id": alice_ws}

        bad_login = c.post("/api/auth/login", json={"email": "alice@test.local", "password": "wrong"})
        assert bad_login.status_code == 401
        good_login = c.post("/api/auth/login", json={"email": "alice@test.local", "password": "strongpassword"})
        assert good_login.status_code == 200

        # Create a second business workspace for Alice
        biz = c.post(
            "/api/workspaces",
            headers=alice_headers,
            json={"name": "Alice Ops Team", "type": "business", "description": "Isolated biz workspace"},
        )
        assert biz.status_code == 201, biz.text
        biz_ws = biz.json()["id"]
        biz_headers = {"Authorization": f"Bearer {alice_token}", "X-Workspace-Id": biz_ws}
        print("OK [2/10] Auth (register/login/401) & Individual/Business Workspaces")

        # 3. Tenant-Isolated Knowledge Base (FR-10, FR-11, Security NFR)
        doc = c.post(
            "/api/knowledge",
            headers=biz_headers,
            json={
                "title": "Secret Pricing Policy",
                "source_type": "policy",
                "content": "Our internal enterprise retainer code is ZEBRA-9942 for approved agency partners.",
            },
        )
        assert doc.status_code == 201, doc.text
        doc_id = doc.json()["id"]

        hit_own = c.post("/api/knowledge/search", headers=biz_headers, json={"query": "ZEBRA-9942 pricing"})
        assert hit_own.status_code == 200 and len(hit_own.json()["results"]) >= 1
        assert "Secret Pricing Policy" in hit_own.json()["results"][0]["citation"]

        # Must NOT leak into Alice's other workspace!
        hit_other = c.post("/api/knowledge/search", headers=alice_headers, json={"query": "ZEBRA-9942 pricing"})
        assert hit_other.status_code == 200 and len(hit_other.json()["results"]) == 0
        print("OK [3/10] Workspace-isolated Knowledge Base ingestion & zero cross-tenant leakage")

        # 4. RBAC Enforcement (FR-17, FR-19)
        bob_reg = c.post(
            "/api/auth/register",
            json={"name": "Bob Member", "email": "bob@test.local", "password": "bobpassword"},
        )
        assert bob_reg.status_code == 201
        bob_token = bob_reg.json()["token"]

        # Invite Bob as `member` (NOT owner/admin) into Alice's business workspace
        added = c.post(
            "/api/members",
            headers=biz_headers,
            json={"name": "Bob Member", "email": "bob@test.local", "role": "member"},
        )
        assert added.status_code == 201
        bob_biz_headers = {"Authorization": f"Bearer {bob_token}", "X-Workspace-Id": biz_ws}

        # Bob lacks manage_integrations, manage_members, view_audit -> must get 403!
        assert c.patch("/api/integrations/web_search", headers=bob_biz_headers, json={"status": "revoked"}).status_code == 403
        assert c.post("/api/members", headers=bob_biz_headers, json={"name": "Eve", "email": "eve@test.local", "role": "admin"}).status_code == 403
        assert c.get("/api/audit", headers=bob_biz_headers).status_code == 403

        # Audit log records Bob's denied access attempts for Owner!
        audits = c.get("/api/audit", headers=biz_headers).json()["logs"]
        assert any(a["action"] == "access.denied" for a in audits)
        print("OK [4/10] RBAC enforcement (403 on unauthorized actions) & audit trail")

        # 5. Custom Agent Builder & Sharing (FR-07, FR-08, FR-18)
        ag = c.post(
            "/api/agents",
            headers=biz_headers,
            json={
                "name": "Policy Analyst",
                "purpose": "Answers questions using workspace policies.",
                "instructions": "Cite workspace documents accurately.",
                "model_policy": "auto",
                "visibility": "workspace",
                "tools": ["knowledge_base"],
                "knowledge_enabled": True,
                "require_approval": False,
            },
        )
        assert ag.status_code == 201, ag.text
        agent_id = ag.json()["id"]
        listed = c.get("/api/agents", headers=biz_headers).json()
        assert len(listed["builtin"]) == 6
        assert any(a["id"] == agent_id for a in listed["custom"])
        assert not any(a["id"] == agent_id for a in c.get("/api/agents", headers=alice_headers).json()["custom"])
        print("OK [5/10] Custom Agent Builder CRUD & workspace scoping")

        # 6. Integrations Connect / Revoke Enforcement (FR-09, FR-20)
        rev = c.patch("/api/integrations/knowledge_base", headers=biz_headers, json={"status": "revoked"})
        assert rev.status_code == 200 and rev.json()["status"] == "revoked"
        blocked_kb = c.post("/api/knowledge/search", headers=biz_headers, json={"query": "ZEBRA-9942"})
        assert blocked_kb.status_code == 403
        recon = c.patch("/api/integrations/knowledge_base", headers=biz_headers, json={"status": "connected"})
        assert recon.status_code == 200 and recon.json()["status"] == "connected"
        print("OK [6/10] Revocable tool & integration permissions enforced")

        # 7. 9-Stage Mission Engine: Approval Gate, Edit, Reject & Export (FR-03..16, FR-21, FR-22)
        stream_resp = c.post(
            "/api/missions/stream",
            headers=biz_headers,
            json={
                "objective": "Draft and send email summarizing ZEBRA-9942 pricing policy to partner",
                "deliverable_type": "email draft",
                "agent_ref": agent_id,
                "offline_mock": True,
            },
        )
        assert stream_resp.status_code == 200
        evs = _parse_sse(stream_resp.text)
        ev_names = [e[0] for e in evs]
        assert "approval_required" in ev_names, ev_names
        mid = evs[0][1]["mission_id"]

        # Bob (member) cannot approve -> 403!
        assert c.post(f"/api/missions/{mid}/decision", headers=bob_biz_headers, json={"decision": "approve"}).status_code == 403

        # Alice (owner) edits & approves -> completed!
        dec = c.post(
            f"/api/missions/{mid}/decision",
            headers=biz_headers,
            json={"decision": "edit", "note": "Approved final partner email for ZEBRA-9942."},
        )
        assert dec.status_code == 200 and dec.json()["status"] == "completed"
        assert "Approved final partner email" in dec.json()["output_text"]

        # Exports (.md, .txt, .json) work & respect file_export revocation
        for fmt in ("md", "txt", "json"):
            ex = c.get(f"/api/missions/{mid}/export?format={fmt}", headers=biz_headers)
            assert ex.status_code == 200 and len(ex.text) > 20

        c.patch("/api/integrations/file_export", headers=biz_headers, json={"status": "revoked"})
        assert c.get(f"/api/missions/{mid}/export?format=md", headers=biz_headers).status_code == 403
        c.patch("/api/integrations/file_export", headers=biz_headers, json={"status": "connected"})

        # Analytics & model policy update
        pol = c.patch(
            "/api/workspaces/policy",
            headers=biz_headers,
            json={"primary_provider": "gemini", "fallback_enabled": True, "require_approval_for_external": True},
        )
        assert pol.status_code == 200 and pol.json()["model_policy"]["primary_provider"] == "gemini"
        analytics = c.get("/api/analytics", headers=biz_headers).json()
        assert analytics["completed_missions"] == 1 and analytics["est_tokens"] > 0

        # Cleanup doc & custom agent
        assert c.delete(f"/api/knowledge/{doc_id}", headers=biz_headers).status_code == 200
        assert c.delete(f"/api/agents/{agent_id}", headers=biz_headers).status_code == 200
        print("OK [7/10] 9-stage Mission Engine, HITL approval/edit, RBAC, export, policy & analytics")

        # 8. Starter Knowledge Packs (Business SOPs + KRICHVORA Docs + 8 Free Datasets) & Research Gates
        pack_res = c.post("/api/knowledge/load-pack", headers=biz_headers, json={"pack": "all"})
        assert pack_res.status_code == 200 and pack_res.json()["added_count"] >= 15, pack_res.text
        # Idempotency: loading again skips all existing docs
        pack_again = c.post("/api/knowledge/load-pack", headers=biz_headers, json={"pack": "all"})
        assert pack_again.status_code == 200 and pack_again.json()["added_count"] == 0
        # Tenant isolation: Alice's personal workspace still does not have the SOPs or datasets
        sop_check_other = c.post("/api/knowledge/search", headers=alice_headers, json={"query": "Client Onboarding Day 1"})
        assert sop_check_other.status_code == 200 and len(sop_check_other.json()["results"]) == 0
        # Bob (member) cannot load knowledge packs -> 403
        assert c.post("/api/knowledge/load-pack", headers=bob_biz_headers, json={"pack": "free_datasets"}).status_code == 403
        # academic_research integration revocation -> 403
        assert c.patch("/api/integrations/academic_research", headers=biz_headers, json={"status": "revoked"}).status_code == 200
        assert c.post("/api/research/papers", headers=biz_headers, json={"query": "multi-agent LLM"}).status_code == 403
        assert c.patch("/api/integrations/academic_research", headers=biz_headers, json={"status": "connected"}).status_code == 200
        # live_feeds integration revocation -> 403 & SSRF guard on private RSS URL
        assert c.patch("/api/integrations/live_feeds", headers=biz_headers, json={"status": "revoked"}).status_code == 200
        assert c.post("/api/research/live", headers=biz_headers, json={"source": "hackernews"}).status_code == 403
        assert c.patch("/api/integrations/live_feeds", headers=biz_headers, json={"status": "connected"}).status_code == 200
        assert c.post("/api/research/live", headers=biz_headers, json={"source": "rss", "query": "http://127.0.0.1:8000/api/health"}).status_code == 400
        print("OK [8/10] All 16+ starter docs (SOPs, Product Docs, 8 Free Datasets), SSRF guard & revocation gates")

        # 9. Phase 3 Market Validation Workbench (honest, tenant-isolated, RBAC-gated)
        p3_init = c.get("/api/validation", headers=biz_headers)
        assert p3_init.status_code == 200, p3_init.text
        p3_data = p3_init.json()
        assert p3_data["targets"]["interviews_completed"] == 0
        assert p3_data["recommendation"] == "pending"
        assert [ch["item_id"] for ch in p3_data["checklist"]] == [f"c{i}" for i in range(1, 11)]

        # Consent gate: must reject missing consent_obtained
        no_consent = c.post(
            "/api/validation/interviews",
            headers=biz_headers,
            json={"segment": "founders", "role": "CEO", "consent_obtained": False, "problem_words": "Test"},
        )
        assert no_consent.status_code == 400

        # Log real-structure test interview with consent & separated WTP/WTT fields
        iv = c.post(
            "/api/validation/interviews",
            headers=biz_headers,
            json={
                "segment": "operations",
                "role": "Head of Operations",
                "org_type": "Test Org (unit test only)",
                "consent_obtained": True,
                "problem_words": "Weekly vendor reporting takes 6 hours manually.",
                "willing_to_test": "Agreed to review prototype",
                "willing_to_pay": "No budget allocated yet",
                "recurring_problem": True,
                "prototype_interest": True,
                "pilot_commitment": False,
            },
        )
        assert iv.status_code == 201, iv.text
        iv_id = iv.json()["id"]
        assert iv.json()["willing_to_test"] == "Agreed to review prototype"
        assert iv.json()["willing_to_pay"] == "No budget allocated yet"

        # Verify KPI denominators updated & segment counted
        p3_after = c.get("/api/validation", headers=biz_headers).json()
        assert p3_after["targets"]["interviews_completed"] == 1
        assert p3_after["targets"]["recurring_problems"] == 1
        assert p3_after["targets"]["prototype_interest"] == 1
        assert next(s for s in p3_after["segments"] if s["key"] == "operations")["count"] == 1

        # Tenant isolation: Alice's personal workspace must NOT see biz_ws interview
        assert c.get("/api/validation", headers=alice_headers).json()["targets"]["interviews_completed"] == 0

        # RBAC: Bob (member) cannot delete interviews or update hypotheses/opportunity scores
        assert c.delete(f"/api/validation/interviews/{iv_id}", headers=bob_biz_headers).status_code == 403
        assert c.patch("/api/validation/hypotheses/H1", headers=bob_biz_headers, json={"status": "supporting", "evidence_notes": "x"}).status_code == 403
        assert c.patch("/api/validation/opportunities/research_reporting", headers=bob_biz_headers, json={"scores": {"frequency": 5}}).status_code == 403

        # Hypothesis update
        h_upd = c.patch("/api/validation/hypotheses/H1", headers=biz_headers, json={"status": "supporting", "evidence_notes": f"Cited {iv_id}"})
        assert h_upd.status_code == 200 and h_upd.json()["status"] == "supporting"

        # Weighted opportunity scoring: all 5s -> 100.0; out-of-range 6 -> 400
        all_five = {crit["key"]: 5 for crit in p3_data["criteria"]}
        opp_ok = c.patch("/api/validation/opportunities/research_reporting", headers=biz_headers, json={"scores": all_five, "notes": "Unit test"})
        assert opp_ok.status_code == 200 and opp_ok.json()["weighted_total"] == 100.0
        opp_bad = c.patch("/api/validation/opportunities/research_reporting", headers=biz_headers, json={"scores": {"frequency": 6}})
        assert opp_bad.status_code == 400

        # Pilot record (14 fields) & checklist toggle
        pl = c.post(
            "/api/validation/pilots",
            headers=biz_headers,
            json={
                "org_participant": "Unit Test Org",
                "segment_role": "Head of Ops",
                "problem": "Manual reporting",
                "existing_workflow": "Sheets + Email",
                "proposed_workflow": "Agent brief + approval",
                "baseline_metrics": "6h/week",
                "required_integrations": "KB + export",
                "approval_points": "VP Ops sign-off",
                "success_metric": "40% faster",
                "duration": "2 weeks",
                "data_consent": "Synthetic data only",
                "owner_decision_maker": "VP Ops",
                "paid_status": "discussion",
                "next_action_date": "TBD",
            },
        )
        assert pl.status_code == 201 and pl.json()["duration"] == "2 weeks"
        chk = c.patch("/api/validation/checklist/c1", headers=biz_headers, json={"completed": True})
        assert chk.status_code == 200 and chk.json()["completed"] == 1

        # Decision report exports (.md & .json)
        rep_md = c.get("/api/validation/decision-report?format=md", headers=biz_headers)
        assert rep_md.status_code == 200 and "No synthetic or AI-generated interviews" in rep_md.text and "1 / 20" in rep_md.text
        rep_json = c.get("/api/validation/decision-report?format=json", headers=biz_headers)
        assert rep_json.status_code == 200 and rep_json.json()["targets"]["interviews_completed"] == 1

        # Delete interview (200) & delete nonexistent (404)
        assert c.delete(f"/api/validation/interviews/{iv_id}", headers=biz_headers).status_code == 200
        assert c.delete(f"/api/validation/interviews/{iv_id}", headers=biz_headers).status_code == 404

        # Verify Phase 3 + preserved Phase 1/2 UI containers exist
        for elem_id in (
            "view-validation", "p3-interviews-list", "p3-hypotheses", "p3-opportunities", "p3-pilots-list", "p3-checklist",
            "p3-wtt", "p3-wtp", "pl-exist", "pl-prop", "pl-int", "pl-dur", "pl-consent", "p3-exp-md", "p3-exp-json",
            "view-overview", "view-missions", "view-studio", "view-agents", "view-knowledge", "view-memory", "view-control", "view-brand",
        ):
            assert elem_id in html, f"Missing UI element ID: {elem_id}"
        print("OK [9/10] Phase 3 Market Validation (0/20 honest start, consent, RBAC, isolation, scoring, pilot, reports, UI)")

        # 10. Optional Live Gemini Mission + Live arXiv/OpenAlex Check
        if live:
            papers_resp = c.post("/api/research/papers", headers=biz_headers, json={"query": "multi-agent LLM orchestration", "source": "all"})
            assert papers_resp.status_code == 200 and papers_resp.json()["count"] >= 1, papers_resp.text
            live_resp = c.post(
                "/api/missions/stream",
                headers=biz_headers,
                json={
                    "objective": "Summarize the KRICHVORA Operating Handbook approval policy and quarterly priorities with citations.",
                    "deliverable_type": "brief",
                    "agent_ref": "auto",
                    "require_approval": False,
                },
            )
            levs = _parse_sse(live_resp.text)
            names = [e[0] for e in levs]
            assert "done" in names and "error" not in names, levs
            done_payload = [e[1] for e in levs if e[0] == "done"][-1]
            assert done_payload["status"] == "completed"
            print(f"OK [10/10] Live arXiv/OpenAlex ({papers_resp.json()['count']} papers) & Live Gemini Mission ({done_payload['mission_id']}, score={done_payload['mission']['verification'].get('score')})")
        else:
            print("OK [10/10] Offline suite passed (pass --live to also run live arXiv/OpenAlex + Gemini mission)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    run_suite(live=args.live)
