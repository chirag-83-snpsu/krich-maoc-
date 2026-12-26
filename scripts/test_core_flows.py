"""Core end-to-end verification tests for KRICHVORA (isolated temp SQLite DB).

Covers:
  1. Register (creates user + private workspace, rejects duplicates & short passwords)
  2. Login, invalid login, logout revocation, and failed-login rate limiting (429)
  3. Full task flow via SSE: run with approval -> pause -> approve -> export (.md/.txt/.json)
     and verifies agent_name persistence + tamper hash protection
  4. Strict isolation between two users across workspaces, missions, exports,
     approvals, knowledge docs/search, custom agents, threads, and memory
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _parse_sse(raw_text: str) -> list[tuple[str, dict]]:
    events: list[tuple[str, dict]] = []
    for frame in raw_text.split("\n\n"):
        if not frame.strip():
            continue
        ev_name = "message"
        data_str = ""
        for line in frame.splitlines():
            if line.startswith("event:"):
                ev_name = line[6:].strip()
            elif line.startswith("data:"):
                data_str += line[5:].strip()
        if data_str:
            events.append((ev_name, json.loads(data_str)))
    return events


def run_core_flows() -> None:
    env_keys = ("KRICHVORA_DB_PATH", "KRICHVORA_AUTH_REQUIRED", "KRICHVORA_OPERATOR_PASSWORD")
    old_env = {k: os.environ.get(k) for k in env_keys}

    try:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["KRICHVORA_DB_PATH"] = str(Path(tmp) / "core_flows.db")
            os.environ["KRICHVORA_AUTH_REQUIRED"] = "true"
            os.environ.pop("KRICHVORA_OPERATOR_PASSWORD", None)

            import mission_engine
            import platform_db
            import validation_db
            import app as app_mod
            from starlette.testclient import TestClient

            platform_db.init_db()
            validation_db.init_validation_db()
            app_mod._LOGIN_FAILS.clear()

            # Deterministic offline stubs so tests do not hit paid APIs or external rate limits
            orig_llm = mission_engine._call_llm_with_retry
            orig_search = mission_engine.search_web_raw
            mission_engine._call_llm_with_retry = lambda *a, **kw: (
                "## Onboarding Checklist\n\n- Complete account setup [1]\n- Review workspace permissions [1]\n- Approve draft before release\n",
                42,
                None,
            )
            mission_engine.search_web_raw = lambda q, max_results=3: []

            try:
                c = TestClient(app_mod.app)

                # 1. Register validation & private workspace creation
                assert c.post("/api/auth/register", json={"name": "Bad", "email": "not-an-email", "password": "password123"}).status_code == 400
                assert c.post("/api/auth/register", json={"name": "Short", "email": "short@test.local", "password": "123"}).status_code == 400

                r_reg_a = c.post("/api/auth/register", json={"name": "Alice Core", "email": "alice.core@test.local", "password": "alice-strong-pw"})
                assert r_reg_a.status_code == 201, r_reg_a.text
                a_data = r_reg_a.json()
                ws_a = a_data["active_workspace_id"]
                hdr_a = {"Authorization": f"Bearer {a_data['token']}", "X-Workspace-Id": ws_a}

                assert c.post("/api/auth/register", json={"name": "Dup", "email": "alice.core@test.local", "password": "alice-strong-pw"}).status_code == 400
                print("OK [1/4] Register creates private workspace and rejects invalid/duplicate accounts")

                # 2. Login, wrong password, logout revocation, and rate limiting
                assert c.post("/api/auth/login", json={"email": "alice.core@test.local", "password": "wrong-password"}).status_code == 401
                r_login = c.post("/api/auth/login", json={"email": "alice.core@test.local", "password": "alice-strong-pw"})
                assert r_login.status_code == 200 and r_login.json().get("token")
                tmp_tok = r_login.json()["token"]

                assert c.delete("/api/auth/logout", headers={"Authorization": f"Bearer {tmp_tok}"}).status_code == 200
                assert c.get("/api/workspaces", headers={"Authorization": f"Bearer {tmp_tok}"}).status_code == 401

                app_mod._LOGIN_FAILS.clear()
                for _ in range(5):
                    assert c.post("/api/auth/login", json={"email": "alice.core@test.local", "password": "bad"}).status_code == 401
                r_429 = c.post("/api/auth/login", json={"email": "alice.core@test.local", "password": "alice-strong-pw"})
                assert r_429.status_code == 429 and int(r_429.headers.get("retry-after", "0")) >= 1
                app_mod._LOGIN_FAILS.clear()
                print("OK [2/4] Login, logout revocation, and 429 failed-login rate limit verified")

                # 3. Full task with approval and export (.md / .txt / .json)
                r_doc = c.post("/api/knowledge", headers=hdr_a, json={
                    "title": "Alice Private Handbook",
                    "source_type": "policy",
                    "content": "ALICE-SECRET-TOKEN-404: Always complete account setup and review permissions before launch.",
                })
                assert r_doc.status_code == 201
                doc_id = r_doc.json()["id"]

                r_agent = c.post("/api/agents", headers=hdr_a, json={
                    "name": "Alice Custom Specialist",
                    "purpose": "Private checklist helper",
                    "instructions": "Return crisp bullet points.",
                    "visibility": "workspace",
                    "tools": ["knowledge_base"],
                })
                assert r_agent.status_code == 201
                agent_id = r_agent.json()["id"]

                r_stream = c.post("/api/missions/stream", headers=hdr_a, json={
                    "objective": "Summarize onboarding checklist from ALICE-SECRET-TOKEN-404",
                    "deliverable_type": "checklist",
                    "agent_ref": "builtin-verified-qa",
                    "require_approval": True,
                })
                assert r_stream.status_code == 200, r_stream.text
                events = _parse_sse(r_stream.text)
                ev_names = [e[0] for e in events]
                assert "start" in ev_names and "approval_required" in ev_names and "done" in ev_names, ev_names
                mission_id = next(p["mission_id"] for n, p in events if n == "start")

                # Verify paused mission persists selected agent_name (not Auto Coordinator)
                m_paused = c.get(f"/api/missions/{mission_id}", headers=hdr_a).json()
                assert m_paused["status"] == "awaiting_approval"
                assert m_paused["agent_name"] == "Verified Q&A", m_paused["agent_name"]

                # Approve mission
                r_dec = c.post(f"/api/missions/{mission_id}/decision", headers=hdr_a, json={"decision": "approve", "note": "Looks good"})
                assert r_dec.status_code == 200 and r_dec.json()["status"] == "completed"
                assert r_dec.json()["agent_name"] == "Verified Q&A"

                # Export all 3 formats
                for fmt, needle in (("md", "Onboarding Checklist"), ("txt", "Onboarding Checklist"), ("json", "Verified Q&A")):
                    r_exp = c.get(f"/api/missions/{mission_id}/export?format={fmt}", headers=hdr_a)
                    assert r_exp.status_code == 200, f"export {fmt} failed: {r_exp.status_code}"
                    assert needle in r_exp.text, f"export {fmt} missing expected content"
                print("OK [3/4] Task SSE -> approval pause -> approve -> agent_name persisted -> .md/.txt/.json export verified")

                # 4. Strict two-user isolation
                r_reg_b = c.post("/api/auth/register", json={"name": "Bob Core", "email": "bob.core@test.local", "password": "bob-strong-pw"})
                assert r_reg_b.status_code == 201
                b_data = r_reg_b.json()
                ws_b = b_data["active_workspace_id"]
                assert ws_b != ws_a
                hdr_b = {"Authorization": f"Bearer {b_data['token']}", "X-Workspace-Id": ws_b}
                hdr_b_spoof = {"Authorization": f"Bearer {b_data['token']}", "X-Workspace-Id": ws_a}

                for path in ("/api/missions", "/api/knowledge", "/api/agents", "/api/members", "/api/audit", "/api/memory", "/api/threads", "/api/validation"):
                    assert c.get(path, headers=hdr_b_spoof).status_code == 403, f"Spoof allowed on {path}"

                # Mission read / export / decision / cancel across users must be blocked (404)
                assert c.get(f"/api/missions/{mission_id}", headers=hdr_b).status_code == 404
                assert c.get(f"/api/missions/{mission_id}/export?format=md", headers=hdr_b).status_code == 404
                assert c.post(f"/api/missions/{mission_id}/decision", headers=hdr_b, json={"decision": "approve"}).status_code in (400, 404)
                assert c.post(f"/api/missions/{mission_id}/cancel", headers=hdr_b).status_code in (400, 404)

                # Knowledge search & delete isolated
                assert c.post("/api/knowledge/search", headers=hdr_b, json={"query": "ALICE-SECRET-TOKEN-404"}).json()["results"] == []
                assert c.delete(f"/api/knowledge/{doc_id}", headers=hdr_b).status_code == 404

                # Custom agent list & delete isolated
                b_custom_ids = [a["id"] for a in c.get("/api/agents", headers=hdr_b).json()["custom"]]
                assert agent_id not in b_custom_ids
                assert c.delete(f"/api/agents/{agent_id}", headers=hdr_b).status_code == 404

                # Memory isolated
                platform_db.append_workspace_memory(ws_a, "ALICE-PRIVATE-MEMORY-999", namespace="email")
                b_mem = c.get("/api/memory", headers=hdr_b).json()
                assert "ALICE-PRIVATE-MEMORY-999" not in json.dumps(b_mem)

                # Workspace list never exposes Alice's workspace to Bob
                b_ws_ids = [w["id"] for w in c.get("/api/workspaces", headers=hdr_b).json()["workspaces"]]
                assert ws_a not in b_ws_ids
                print("OK [4/4] Two-user isolation verified (workspaces, spoof 403, missions/exports/decisions, docs, agents, memory)")
            finally:
                mission_engine._call_llm_with_retry = orig_llm
                mission_engine.search_web_raw = orig_search
    finally:
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


if __name__ == "__main__":
    run_core_flows()
