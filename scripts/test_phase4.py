"""Phase 4 Negative Security, Reliability & Architecture Verification Suite.

Validates all Phase 4 remediations offline without calling paid/external APIs:
  1. SQL injection blocked in music_store verify lookup (parameterized queries)
  2. Empty genre lookup in music_agent avoids SQL `IN ()` syntax error
  3. Deep Agent imports cleanly with zero API keys (lazy proxy)
  4. SSRF guard rejects IPv4/IPv6 loopback & private hosts; World Bank regex rejects bad input
  5. Auth required BY DEFAULT (with KRICHVORA_AUTH_REQUIRED unset) returns 401
  6. Hardcoded operator password rejected; env-configured operator password honored & scoped
  7. Malformed JSON returns 400 + baseline security headers + revocation gates
  8. Approval SHA-256 hash integrity blocks tampered payloads + `/cancel` works
  9. `DELETE /api/auth/logout` revokes session token immediately
  10. Cross-user isolation: User B cannot read User A's workspaces, missions, docs, threads, memory, or resume A's threads
  11. RBAC owner hierarchy (admin cannot escalate/demote/remove owner; last owner protected) & private custom agent isolation
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def run_phase4_suite() -> None:
    # 1. Lazy import safety with zero API keys
    old_env = {k: os.environ.get(k) for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "LLM_PROVIDER", "KRICHVORA_DB_PATH", "KRICHVORA_AUTH_REQUIRED", "KRICHVORA_OPERATOR_PASSWORD")}
    try:
        for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "LLM_PROVIDER"):
            os.environ[k] = ""

        import agents.deep_agent.agent as deep_mod
        assert deep_mod.agent is not None
        print("OK [1/10] Deep Agent imports lazily with zero API keys")

        # 2. SQL injection & empty genre safety
        from agents.music_store.music_store_supervisor_with_interrupt import get_customer_id_from_identifier as gci1
        from agents.music_store.memory_enabled_music_store_supervisor_with_interrupt import get_customer_id_from_identifier as gci2
        from agents.music_store.music_agent import get_songs_by_genre

        for payload in ("' OR '1'='1", "+1' OR '1'='1", "a@b.com' OR '1'='1"):
            assert gci1(payload) is None, f"SQLi unexpected hit in gci1: {payload}"
            assert gci2(payload) is None, f"SQLi unexpected hit in gci2: {payload}"
        assert gci1("1") == 1 and gci2("1") == 1
        assert gci1("luisg@embraer.com.br") == 1
        empty_genre = get_songs_by_genre.invoke({"genre": "NONEXISTENT_XYZ_999"})
        assert "No songs found" in str(empty_genre), empty_genre
        print("OK [2/10] Parameterized SQLi protection & empty genre SQL fix verified")

        # 3. SSRF IPv4/IPv6 + World Bank regex validation
        from utils.live_sources import _is_safe_public_url, fetch_worldbank_indicator

        for bad_url in (
            "http://127.0.0.1:8000/api/health",
            "http://localhost/admin",
            "http://[::1]:8000/",
            "http://169.254.169.254/latest/meta-data/",
            "file:///etc/passwd",
        ):
            assert not _is_safe_public_url(bad_url), f"SSRF guard allowed: {bad_url}"
        try:
            fetch_worldbank_indicator("../../etc", "NY.GDP.MKTP.CD")
            raise AssertionError("Expected ValueError on invalid World Bank country")
        except ValueError:
            pass
        print("OK [3/10] SSRF IPv4/IPv6 guard & World Bank input validation verified")

        # 4. Auth required BY DEFAULT (KRICHVORA_AUTH_REQUIRED unset) + isolated temp DB
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["KRICHVORA_DB_PATH"] = str(Path(tmp) / "p4_test.db")
            os.environ.pop("KRICHVORA_AUTH_REQUIRED", None)
            os.environ.pop("KRICHVORA_OPERATOR_PASSWORD", None)

            import platform_db
            import validation_db
            import runtime
            platform_db.init_db()
            validation_db.init_validation_db()

            from starlette.testclient import TestClient
            import app as app_mod

            c = TestClient(app_mod.app)

            # Security headers & health phase field
            hr = c.get("/api/health")
            assert hr.status_code == 200 and hr.json()["architecture_phase"] == 4
            assert hr.headers.get("x-content-type-options") == "nosniff"
            assert hr.headers.get("x-frame-options") == "DENY"
            assert hr.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
            print("OK [4/10] Baseline HTTP security headers & health metadata verified")

            # Unauthenticated calls must return 401 BY DEFAULT (env var unset!)
            for method, path, body in (
                ("GET", "/api/workspaces", None),
                ("POST", "/api/workspaces", {"name": "Rogue", "type": "business"}),
                ("GET", "/api/members", None),
                ("GET", "/api/missions", None),
                ("GET", "/api/validation", None),
                ("GET", "/api/threads", None),
                ("GET", "/api/memory", None),
                ("POST", "/api/search", {"query": "test"}),
                ("POST", "/api/rag", {"question": "test"}),
                ("POST", "/api/email", {"subject": "test"}),
                ("POST", "/api/assistant", {"message": "hi"}),
                ("POST", "/api/stream/rag", {"question": "test"}),
                ("POST", "/api/evals", {"dry_run": True}),
            ):
                resp = c.get(path) if method == "GET" else c.post(path, json=body)
                assert resp.status_code == 401, f"Expected 401 on {method} {path}, got {resp.status_code}"

            # Hardcoded old operator password MUST fail login
            old_pw = c.post("/api/auth/login", json={"email": "operator@krichvora.local", "password": "krichvora-local-operator"})
            assert old_pw.status_code == 401, "Hardcoded operator password must NOT work!"
            print("OK [5/11] Auth required by default (401) & hardcoded operator password rejected")

            # Register, malformed JSON -> 400, logout invalidates session -> 401
            reg = c.post("/api/auth/register", json={"name": "Sec Tester", "email": "sec@test.local", "password": "strongpassword"})
            assert reg.status_code == 201
            tok = reg.json()["token"]
            ws_id = reg.json()["active_workspace_id"]
            headers = {"Authorization": f"Bearer {tok}", "X-Workspace-Id": ws_id}

            bad_json = c.post("/api/search", headers={**headers, "Content-Type": "application/json"}, content=b"{not-json")
            assert bad_json.status_code == 400
            assert c.get("/api/workspaces", headers=headers).status_code == 200
            print("OK [6/10] Authenticated access succeeds & malformed JSON returns 400 (not 500)")

            # Integration revocation on legacy & P3 export routes
            for int_key, method, path, body in (
                ("web_search", "POST", "/api/search", {"query": "test"}),
                ("web_search", "POST", "/api/rag", {"question": "test"}),
                ("email_drafts", "POST", "/api/email", {"subject": "test"}),
                ("weather_api", "POST", "/api/assistant", {"message": "hi"}),
                ("file_export", "GET", "/api/validation/decision-report?format=md", None),
            ):
                assert c.patch(f"/api/integrations/{int_key}", headers=headers, json={"status": "revoked"}).status_code == 200
                r = c.get(path, headers=headers) if method == "GET" else c.post(path, headers=headers, json=body)
                assert r.status_code == 403, f"Expected 403 when {int_key} revoked on {path}, got {r.status_code}"
                assert c.patch(f"/api/integrations/{int_key}", headers=headers, json={"status": "connected"}).status_code == 200
            print("OK [7/10] Revocation gates enforced on legacy endpoints & P3 decision report")

            # Approval SHA-256 hash integrity & mission cancellation
            sr = c.post(
                "/api/missions/stream",
                headers=headers,
                json={"objective": "Send email to client with Q4 summary", "offline_mock": True},
            )
            assert sr.status_code == 200 and "approval_hash" in sr.text
            import json
            mid = None
            for frame in sr.text.split("\n\n"):
                if "event: start" in frame:
                    for line in frame.splitlines():
                        if line.startswith("data:"):
                            mid = json.loads(line[5:].strip())["mission_id"]
            assert mid is not None

            # Tamper output_text directly in SQLite -> approve MUST fail integrity check (400)
            with platform_db.get_conn() as conn:
                conn.execute("UPDATE missions SET output_text = 'TAMPERED PAYLOAD' WHERE id = ?", (mid,))
            tampered = c.post(f"/api/missions/{mid}/decision", headers=headers, json={"decision": "approve"})
            assert tampered.status_code == 400 and "integrity" in tampered.json()["error"].lower()

            # Cancel mission cleanly
            cancelled = c.post(f"/api/missions/{mid}/cancel", headers=headers)
            assert cancelled.status_code == 200 and cancelled.json()["status"] == "cancelled"
            print("OK [8/10] Approval SHA-256 tamper protection & mission cancellation verified")

            # Logout invalidates token
            lo = c.delete("/api/auth/logout", headers=headers)
            assert lo.status_code == 200 and lo.json()["revoked"] is True
            assert c.get("/api/workspaces", headers=headers).status_code == 401
            print("OK [9/10] Session logout immediately revokes Bearer token")

            # Model policy preference detection falls back cleanly without crash (may detect local Ollama if running)
            from utils.models import detect_provider
            info = detect_provider(preferred_provider="groq", preferred_model="custom-test-model")
            assert info["provider"] != "groq" and info["provider"] in ("unconfigured", "ollama", "gemini", "openrouter", "openai", "anthropic")
            print(f"OK [10/11] Workspace model policy override fallback verified safely (fallback -> {info['provider']})")

            # 11. Cross-user isolation: Alice vs Bob (threads, memory, missions, docs, workspaces, HITL resume, operator scoping)
            alice_reg = c.post("/api/auth/register", json={"name": "Alice", "email": "alice-iso@test.local", "password": "alicepassword"})
            bob_reg = c.post("/api/auth/register", json={"name": "Bob", "email": "bob-iso@test.local", "password": "bobpassword"})
            assert alice_reg.status_code == 201 and bob_reg.status_code == 201
            alice_tok, alice_ws = alice_reg.json()["token"], alice_reg.json()["active_workspace_id"]
            bob_tok, bob_ws = bob_reg.json()["token"], bob_reg.json()["active_workspace_id"]
            alice_h = {"Authorization": f"Bearer {alice_tok}", "X-Workspace-Id": alice_ws}
            bob_h = {"Authorization": f"Bearer {bob_tok}", "X-Workspace-Id": bob_ws}
            bob_spoof_alice = {"Authorization": f"Bearer {bob_tok}", "X-Workspace-Id": alice_ws}

            # Alice creates a mission, a knowledge doc, a thread (paused), and entries in all 3 memory stores
            a_doc = c.post("/api/knowledge", headers=alice_h, json={"title": "Alice Secret", "content": "CONFIDENTIAL-ALICE-TOKEN-771"})
            assert a_doc.status_code == 201
            a_msn_sr = c.post("/api/missions/stream", headers=alice_h, json={"objective": "Alice private mission summary", "offline_mock": True})
            assert a_msn_sr.status_code == 200
            a_mid = next(json.loads(ln[5:].strip())["mission_id"] for fr in a_msn_sr.text.split("\n\n") if "event: start" in fr for ln in fr.splitlines() if ln.startswith("data:"))

            alice_tid = f"thread-alice-{alice_ws}"
            runtime.THREADS[alice_tid] = {
                "thread_id": alice_tid,
                "workspace_id": alice_ws,
                "workflow": "email",
                "label": "Alice Private Thread",
                "created_at": "2026-12-25T09:00:00",
                "status": "interrupted",
                "steps": [{"title": "secret", "detail": "ALICE-THREAD-SECRET"}],
                "final_output": "ALICE-PRIVATE-OUTPUT",
                "pending_interrupt": {"hitl_mode": "reply", "prompt": "Alice secret prompt"},
            }
            platform_db.append_workspace_memory(alice_ws, "ALICE-EMAIL-SECRET", namespace="email")
            runtime._get_store("music_store", alice_ws).put(("memory_profile", "1"), "user_memory", {"memory": {"customer_id": "1", "music_preferences": ["ALICE-SECRET-GENRE"]}})
            runtime._get_store("deep_agent", alice_ws).put(("notes",), "k1", {"note": "ALICE-STRATEGY-SECRET"})

            # Alice can read her own thread and all 3 memory entries
            assert c.get(f"/api/threads/{alice_tid}", headers=alice_h).status_code == 200
            a_mem = c.get("/api/memory", headers=alice_h).json()
            assert "ALICE-EMAIL-SECRET" in a_mem["email_memories"]
            assert "ALICE-SECRET-GENRE" in str(a_mem["music_profiles"])
            assert "ALICE-STRATEGY-SECRET" in str(a_mem["deep_agent_memories"])

            # Bob MUST NOT list Alice's workspace
            bob_ws_ids = [w["id"] for w in c.get("/api/workspaces", headers=bob_h).json()["workspaces"]]
            assert alice_ws not in bob_ws_ids

            # Bob spoofing Alice's X-Workspace-Id MUST get 403 across all read/write endpoints
            for path in ("/api/missions", "/api/knowledge", "/api/agents", "/api/validation", "/api/threads", "/api/memory", "/api/audit", "/api/members"):
                r = c.get(path, headers=bob_spoof_alice)
                assert r.status_code == 403, f"Expected 403 when Bob spoofs Alice ws on {path}, got {r.status_code}"

            # Bob using his OWN workspace cannot read Alice's mission, thread, resume her paused thread, or see her memories
            assert c.get(f"/api/missions/{a_mid}", headers=bob_h).status_code == 404
            assert c.get(f"/api/threads/{alice_tid}", headers=bob_h).status_code == 404
            assert alice_tid not in [t["thread_id"] for t in c.get("/api/threads", headers=bob_h).json()["threads"]]
            assert c.post("/api/resume", headers=bob_h, json={"thread_id": alice_tid, "action": "reply", "value": "hijack"}).status_code == 404
            b_mem = c.get("/api/memory", headers=bob_h).json()
            assert b_mem["email_memories"] == [] and b_mem["music_profiles"] == [] and b_mem["deep_agent_memories"] == []
            assert c.post("/api/knowledge/search", headers=bob_h, json={"query": "CONFIDENTIAL-ALICE-TOKEN-771"}).json()["results"] == []

            # Operator password read from env var works ONLY on a fresh DB, and operator cannot see Alice's/Bob's private workspaces
            with tempfile.TemporaryDirectory() as tmp2:
                os.environ["KRICHVORA_DB_PATH"] = str(Path(tmp2) / "op_test.db")
                os.environ["KRICHVORA_OPERATOR_PASSWORD"] = "EnvSecretTest!99"
                platform_db.init_db()
                # Create a private user in tmp2 DB
                u_reg = c.post("/api/auth/register", json={"name": "Private User", "email": "priv@test.local", "password": "privpassword"})
                priv_ws = u_reg.json()["active_workspace_id"]
                op_login = c.post("/api/auth/login", json={"email": "operator@krichvora.local", "password": "EnvSecretTest!99"})
                assert op_login.status_code == 200
                op_h = {"Authorization": f"Bearer {op_login.json()['token']}"}
                op_ws_ids = [w["id"] for w in c.get("/api/workspaces", headers=op_h).json()["workspaces"]]
                assert priv_ws not in op_ws_ids, "Operator must NOT see unrelated users' private workspaces!"
            print("OK [11/12] Cross-user isolation (workspaces, missions, docs, threads, HITL resume, all 3 memory stores, env operator pw)")

            # 12. RBAC owner hierarchy & private custom agent isolation
            shared_ws_resp = c.post(
                "/api/workspaces",
                headers=alice_h,
                json={"name": "Shared Security Team", "type": "business", "description": "RBAC & private agent test"},
            )
            assert shared_ws_resp.status_code == 201, shared_ws_resp.text
            shared_ws = shared_ws_resp.json()["id"]
            alice_sh = {"Authorization": f"Bearer {alice_tok}", "X-Workspace-Id": shared_ws}
            bob_sh = {"Authorization": f"Bearer {bob_tok}", "X-Workspace-Id": shared_ws}

            # Alice (owner) invites Bob as admin
            bob_mem = c.post(
                "/api/members",
                headers=alice_sh,
                json={"name": "Bob Admin", "email": "bob-iso@test.local", "role": "admin"},
            )
            assert bob_mem.status_code == 201, bob_mem.text
            bob_mem_id = bob_mem.json()["id"]
            members = c.get("/api/members", headers=alice_sh).json()["members"]
            alice_mem_id = next(m["id"] for m in members if m["email"] == "alice-iso@test.local")

            # Admin (Bob) CANNOT assign owner, demote owner via upsert/patch, or remove owner -> 403
            assert c.post("/api/members", headers=bob_sh, json={"name": "Bob Admin", "email": "bob-iso@test.local", "role": "owner"}).status_code == 403
            assert c.post("/api/members", headers=bob_sh, json={"name": "Eve", "email": "eve-iso@test.local", "role": "owner"}).status_code == 403
            assert c.post("/api/members", headers=bob_sh, json={"name": "Alice", "email": "alice-iso@test.local", "role": "member"}).status_code == 403
            assert c.patch(f"/api/members/{bob_mem_id}/role", headers=bob_sh, json={"role": "owner"}).status_code == 403
            assert c.patch(f"/api/members/{alice_mem_id}/role", headers=bob_sh, json={"role": "member"}).status_code == 403
            assert c.delete(f"/api/members/{alice_mem_id}", headers=bob_sh).status_code == 403

            # Owner (Alice) CANNOT demote or remove the LAST owner -> 400
            assert c.post("/api/members", headers=alice_sh, json={"name": "Alice", "email": "alice-iso@test.local", "role": "admin"}).status_code == 400
            assert c.patch(f"/api/members/{alice_mem_id}/role", headers=alice_sh, json={"role": "admin"}).status_code == 400
            assert c.delete(f"/api/members/{alice_mem_id}", headers=alice_sh).status_code == 400

            # Owner CAN promote Bob to co-owner and later demote Bob back to admin (2 owners -> 1 owner)
            assert c.patch(f"/api/members/{bob_mem_id}/role", headers=alice_sh, json={"role": "owner"}).status_code == 200
            assert c.patch(f"/api/members/{bob_mem_id}/role", headers=alice_sh, json={"role": "admin"}).status_code == 200

            # Private custom agent isolation (even from an admin in the same workspace)
            priv_ag = c.post(
                "/api/agents",
                headers=alice_sh,
                json={
                    "name": "Alice Private Strategist",
                    "purpose": "Private notes",
                    "instructions": "PRIVATE-SECRET-INSTRUCTIONS",
                    "visibility": "private",
                },
            )
            assert priv_ag.status_code == 201, priv_ag.text
            priv_ag_id = priv_ag.json()["id"]

            pub_ag = c.post(
                "/api/agents",
                headers=alice_sh,
                json={
                    "name": "Team Shared Analyst",
                    "purpose": "Shared helper",
                    "instructions": "Help the whole team.",
                    "visibility": "workspace",
                },
            )
            assert pub_ag.status_code == 201, pub_ag.text
            pub_ag_id = pub_ag.json()["id"]

            # Alice sees both; Bob (admin) sees only the workspace-shared agent
            alice_ids = [a["id"] for a in c.get("/api/agents", headers=alice_sh).json()["custom"]]
            bob_ids = [a["id"] for a in c.get("/api/agents", headers=bob_sh).json()["custom"]]
            assert priv_ag_id in alice_ids and pub_ag_id in alice_ids
            assert priv_ag_id not in bob_ids and pub_ag_id in bob_ids

            # Fail-closed direct helper calls without actor_email exclude private agents
            no_actor_ids = [a["id"] for a in platform_db.list_custom_agents(shared_ws)]
            assert priv_ag_id not in no_actor_ids and pub_ag_id in no_actor_ids
            assert platform_db.get_custom_agent(shared_ws, priv_ag_id) is None
            assert platform_db.get_custom_agent(shared_ws, priv_ag_id, actor_email="alice-iso@test.local") is not None

            # Bob cannot execute Alice's private agent or delete it (404)
            bob_msn = c.post(
                "/api/missions/stream",
                headers=bob_sh,
                json={"objective": "Summarize test data", "agent_ref": priv_ag_id, "offline_mock": True},
            )
            assert bob_msn.status_code == 200
            assert "Alice Private Strategist" not in bob_msn.text
            assert c.delete(f"/api/agents/{priv_ag_id}", headers=bob_sh).status_code == 404

            # Alice can still delete her own private agent
            assert c.delete(f"/api/agents/{priv_ag_id}", headers=alice_sh).status_code == 200
            print("OK [12/12] RBAC owner hierarchy, last-owner lockout guard & private custom agent isolation verified")
    finally:
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


if __name__ == "__main__":
    run_phase4_suite()
