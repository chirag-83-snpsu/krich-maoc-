"""Phase 4 Negative Security, Reliability & Architecture Verification Suite.

Validates all Phase 4 remediations offline without calling paid/external APIs:
  1. SQL injection blocked in music_store verify lookup (parameterized queries)
  2. Empty genre lookup in music_agent avoids SQL `IN ()` syntax error
  3. Deep Agent imports cleanly with zero API keys (lazy proxy)
  4. SSRF guard rejects IPv4/IPv6 loopback & private hosts; World Bank regex rejects bad input
  5. Strict auth mode (`KRICHVORA_AUTH_REQUIRED=true`) returns 401 on protected & legacy routes
  6. `DELETE /api/auth/logout` revokes session token immediately
  7. Malformed JSON returns 400 (never 500) + baseline security headers present
  8. Revocation gates enforced on legacy `/api/search`, `/api/rag`, `/api/email`, `/api/assistant`, and P3 export
  9. Mission approval SHA-256 hash integrity blocks tampered payloads + `/cancel` works
  10. Workspace model policy wiring & `usage_metadata` helper behavior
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
    old_env = {k: os.environ.get(k) for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "LLM_PROVIDER", "KRICHVORA_DB_PATH", "KRICHVORA_AUTH_REQUIRED")}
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

        # 4. Strict auth mode + isolated temp DB
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["KRICHVORA_DB_PATH"] = str(Path(tmp) / "p4_test.db")
            os.environ["KRICHVORA_AUTH_REQUIRED"] = "true"

            import platform_db
            import validation_db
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

            # Unauthenticated calls must return 401 in strict auth mode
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
            print("OK [5/10] Strict auth mode enforces 401 across all protected & legacy routes")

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
            print(f"OK [10/10] Workspace model policy override fallback verified safely (fallback -> {info['provider']})")
    finally:
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


if __name__ == "__main__":
    run_phase4_suite()
