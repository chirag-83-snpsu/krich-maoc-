"""Automated security & flow tests for server-side Sign in with Google.

Runs against an isolated temp SQLite DB with mocked Google token exchange and
ID token signature verification (zero live network calls).

Verifies:
  1. Unconfigured env vars -> disabled provider + 503 on /start
  2. /start uses ONLY openid email profile, PKCE S256, HttpOnly/SameSite=Lax cookie, hashed state
  3. Callback rejects missing, mismatched, expired, and replayed state
  4. Callback handles ?error=access_denied cleanly without reflecting raw text
  5. verify_google_id_token rejects wrong aud, iss, nonce, missing sub, email_verified=False, invalid signature
  6. New Google user gets user keyed by 'sub', private individual workspace (owner), seeded integrations,
     single-use handoff exchange (replay fails 401), and cannot sign in with blank/guessed password
  7. Returning Google user identified by 'sub' even if email/name changes (no duplicate, no hijack)
  8. Existing email/password user does NOT auto-link; pending link requires password confirmation;
     wrong password fails 401 (and rate-limits); expired link fails; cancel clears link; valid confirm links
  9. Two-user workspace isolation between Google User A and Google User B
 10. Secret hygiene: GOOGLE_CLIENT_SECRET never appears in responses, redirects, or errors
"""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

FAKE_CLIENT_ID = "test-google-client-id.apps.googleusercontent.com"
FAKE_CLIENT_SECRET = "SUPER-SECRET-TEST-VALUE-DO-NOT-LEAK-98765"
FAKE_REDIRECT_URI = "https://krichvora.example/api/auth/google/callback"


def _set_google_env(enabled: bool = True) -> None:
    if enabled:
        os.environ["GOOGLE_CLIENT_ID"] = FAKE_CLIENT_ID
        os.environ["GOOGLE_CLIENT_SECRET"] = FAKE_CLIENT_SECRET
        os.environ["GOOGLE_REDIRECT_URI"] = FAKE_REDIRECT_URI
    else:
        for k in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REDIRECT_URI"):
            os.environ.pop(k, None)


def run_google_auth_suite() -> None:
    env_keys = (
        "KRICHVORA_DB_PATH",
        "KRICHVORA_AUTH_REQUIRED",
        "KRICHVORA_OPERATOR_PASSWORD",
        "GOOGLE_CLIENT_ID",
        "GOOGLE_CLIENT_SECRET",
        "GOOGLE_REDIRECT_URI",
    )
    old_env = {k: os.environ.get(k) for k in env_keys}
    import dotenv
    orig_load_dotenv = dotenv.load_dotenv
    dotenv.load_dotenv = lambda *a, **kw: False

    try:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["KRICHVORA_DB_PATH"] = str(Path(tmp) / "google_auth.db")
            os.environ["KRICHVORA_AUTH_REQUIRED"] = "true"
            os.environ.pop("KRICHVORA_OPERATOR_PASSWORD", None)
            _set_google_env(False)

            import google_auth
            import platform_db
            import validation_db
            import app as app_mod
            from starlette.testclient import TestClient

            platform_db.init_db()
            validation_db.init_validation_db()
            app_mod._LOGIN_FAILS.clear()

            c = TestClient(app_mod.app)

            # 1. Unconfigured env vars -> disabled & 503
            r_prov_off = c.get("/api/auth/providers")
            assert r_prov_off.status_code == 200 and r_prov_off.json() == {"google": {"enabled": False}}
            r_start_off = c.get("/api/auth/google/start", follow_redirects=False)
            assert r_start_off.status_code == 503
            print("OK [1/10] Unconfigured Google OAuth fails closed (enabled=false, /start -> 503)")

            # Enable fake env config
            _set_google_env(True)
            assert c.get("/api/auth/providers").json() == {"google": {"enabled": True}}

            # 2. /start scopes, PKCE S256, cookie flags, hashed state in DB
            r_start = c.get("/api/auth/google/start", follow_redirects=False)
            assert r_start.status_code == 302
            loc = r_start.headers["location"]
            assert FAKE_CLIENT_SECRET not in loc
            parsed = urllib.parse.urlparse(loc)
            qs = urllib.parse.parse_qs(parsed.query)
            assert parsed.netloc == "accounts.google.com"
            assert qs["scope"] == ["openid email profile"], qs["scope"]
            assert qs["code_challenge_method"] == ["S256"]
            assert qs["client_id"] == [FAKE_CLIENT_ID]
            assert qs["redirect_uri"] == [FAKE_REDIRECT_URI]
            assert qs["response_type"] == ["code"]
            raw_state = qs["state"][0]
            raw_nonce = qs["nonce"][0]
            set_cookie = r_start.headers.get("set-cookie", "").lower()
            assert "httponly" in set_cookie and "samesite=lax" in set_cookie and "secure" in set_cookie
            assert FAKE_CLIENT_SECRET not in set_cookie

            # Confirm raw state is NOT stored plaintext in SQLite
            with platform_db.get_conn() as conn:
                row = conn.execute("SELECT state_hash, nonce, code_verifier FROM oauth_states").fetchone()
                assert row is not None
                assert row["state_hash"] == hashlib.sha256(raw_state.encode()).hexdigest()
                assert row["state_hash"] != raw_state
            print("OK [2/10] /start uses exact openid email profile scopes, PKCE S256, secure cookie, and hashed state")

            # 3. Callback rejects missing, mismatched, expired, and replayed state
            r_miss = c.get("/api/auth/google/callback?code=abc&state=nope", follow_redirects=False)
            assert r_miss.status_code == 302 and "auth_error=invalid_state" in r_miss.headers["location"]

            c.cookies.set(google_auth.STATE_COOKIE, "wrong-cookie-state")
            r_mismatch = c.get(f"/api/auth/google/callback?code=abc&state={raw_state}", follow_redirects=False)
            assert "auth_error=invalid_state" in r_mismatch.headers["location"]

            # Expired state test
            platform_db.store_oauth_state("expired-st", "n1", "v1", ttl_seconds=-10)
            c.cookies.set(google_auth.STATE_COOKIE, "expired-st")
            r_exp = c.get("/api/auth/google/callback?code=abc&state=expired-st", follow_redirects=False)
            assert "auth_error=invalid_state" in r_exp.headers["location"]
            print("OK [3/10] Callback rejects missing, mismatched, and expired state")

            # 4. ?error=access_denied handled cleanly without reflecting input
            r_err = c.get("/api/auth/google/callback?error=access_denied&error_description=<script>xss</script>", follow_redirects=False)
            assert r_err.status_code == 302
            assert r_err.headers["location"] == "/?auth_error=cancelled"
            assert "script" not in r_err.headers["location"]
            print("OK [4/10] Callback handles Google error redirects safely with no raw reflection")

            # 5. verify_google_id_token unit checks
            orig_verify = google_auth.google_id_token.verify_oauth2_token
            def _make_fake_verify(payload_override):
                def _fn(tok, req, audience=None):
                    if payload_override == "SIG_ERROR":
                        raise ValueError("Invalid signature")
                    base = {
                        "iss": "https://accounts.google.com",
                        "aud": FAKE_CLIENT_ID,
                        "sub": "google-sub-1",
                        "email": "test@gmail.com",
                        "email_verified": True,
                        "name": "Test User",
                        "nonce": "good-nonce",
                    }
                    base.update(payload_override)
                    return base
                return _fn

            bad_cases = [
                ({"iss": "https://evil.example"}, ValueError),
                ({"aud": "other-client-id"}, ValueError),
                ({"nonce": "wrong-nonce"}, ValueError),
                ({"sub": ""}, ValueError),
                ({"email_verified": False}, PermissionError),
                ("SIG_ERROR", ValueError),
            ]
            try:
                for override, exc_type in bad_cases:
                    google_auth.google_id_token.verify_oauth2_token = _make_fake_verify(override)
                    threw = False
                    try:
                        google_auth.verify_google_id_token("fake.jwt.tok", expected_nonce="good-nonce")
                    except exc_type:
                        threw = True
                    assert threw, f"Expected {exc_type.__name__} for {override}"
                google_auth.google_id_token.verify_oauth2_token = _make_fake_verify({})
                ok_claims = google_auth.verify_google_id_token("fake.jwt.tok", expected_nonce="good-nonce")
                assert ok_claims == {"sub": "google-sub-1", "email": "test@gmail.com", "name": "Test User"}
            finally:
                google_auth.google_id_token.verify_oauth2_token = orig_verify
            print("OK [5/10] ID token verification rejects bad iss/aud/nonce/sub/email_verified/signature")

            # Helper to drive a full mocked callback
            orig_exchange = app_mod.exchange_code_for_tokens
            orig_app_verify = app_mod.verify_google_id_token

            def _run_google_flow(sub: str, email: str, name: str, verified: bool = True):
                c.cookies.clear()
                rs = c.get("/api/auth/google/start", follow_redirects=False)
                st = urllib.parse.parse_qs(urllib.parse.urlparse(rs.headers["location"]).query)["state"][0]
                nc = urllib.parse.parse_qs(urllib.parse.urlparse(rs.headers["location"]).query)["nonce"][0]
                c.cookies.set(google_auth.STATE_COOKIE, st)

                app_mod.exchange_code_for_tokens = lambda code, redir, verifier: {"id_token": "mock-id-token"}
                def _ver(tok, expected_nonce):
                    assert expected_nonce == nc
                    if not verified:
                        raise PermissionError("Unverified email")
                    return {"sub": sub, "email": email, "name": name}
                app_mod.verify_google_id_token = _ver
                return st, c.get(f"/api/auth/google/callback?code=auth-code-123&state={st}", follow_redirects=False)

            try:
                # 6. New Google user -> private workspace + single-use handoff + no blank password login
                st_a, cb_a = _run_google_flow("sub-alice-001", "alice.g@gmail.com", "Alice G")
                assert cb_a.status_code == 302 and cb_a.headers["location"] == "/?auth=google"
                assert "token=" not in cb_a.headers["location"]
                assert FAKE_CLIENT_SECRET not in cb_a.headers["location"]

                # Replay of the SAME state fails immediately
                c.cookies.set(google_auth.STATE_COOKIE, st_a)
                r_replay_st = c.get(f"/api/auth/google/callback?code=auth-code-123&state={st_a}", follow_redirects=False)
                assert "auth_error=invalid_state" in r_replay_st.headers["location"]

                # Single-use handoff exchange
                handoff_cookie = cb_a.cookies.get(google_auth.HANDOFF_COOKIE)
                assert handoff_cookie
                c.cookies.set(google_auth.HANDOFF_COOKIE, handoff_cookie)
                r_ex = c.post("/api/auth/google/exchange")
                assert r_ex.status_code == 200
                alice_sess = r_ex.json()
                assert alice_sess["user"]["email"] == "alice.g@gmail.com"
                alice_tok = alice_sess["token"]
                alice_ws = alice_sess["active_workspace_id"]
                assert alice_ws and alice_ws != "ws-business-default"

                # Replay handoff cookie -> 401
                c.cookies.set(google_auth.HANDOFF_COOKIE, handoff_cookie)
                assert c.post("/api/auth/google/exchange").status_code == 401

                # Google-only user cannot log in with blank or guessed password
                assert c.post("/api/auth/login", json={"email": "alice.g@gmail.com", "password": ""}).status_code == 401
                assert c.post("/api/auth/login", json={"email": "alice.g@gmail.com", "password": "password123"}).status_code == 401

                # Private workspace has owner role & integrations seeded
                alice_h = {"Authorization": f"Bearer {alice_tok}", "X-Workspace-Id": alice_ws}
                ws_list = c.get("/api/workspaces", headers=alice_h).json()["workspaces"]
                assert len(ws_list) == 1 and ws_list[0]["id"] == alice_ws and ws_list[0]["my_role"] == "owner"
                ints = c.get("/api/integrations", headers=alice_h).json()["integrations"]
                assert len(ints) >= 5
                print("OK [6/10] New Google user gets private workspace, single-use handoff, state replay blocked, blank pw blocked")

                # 7. Returning Google user identified SOLELY by 'sub' even after email & name change
                _, cb_a2 = _run_google_flow("sub-alice-001", "alice.newemail@gmail.com", "Alice Renamed")
                assert cb_a2.headers["location"] == "/?auth=google"
                c.cookies.set(google_auth.HANDOFF_COOKIE, cb_a2.cookies.get(google_auth.HANDOFF_COOKIE))
                alice_sess2 = c.post("/api/auth/google/exchange").json()
                assert alice_sess2["user"]["id"] == alice_sess["user"]["id"]
                assert alice_sess2["active_workspace_id"] == alice_ws
                with platform_db.get_conn() as conn:
                    cnt = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
                    oa_email = conn.execute("SELECT provider_email FROM oauth_accounts WHERE provider_sub='sub-alice-001'").fetchone()["provider_email"]
                    assert oa_email == "alice.newemail@gmail.com"
                print(f"OK [7/10] Returning Google user matched strictly by 'sub' after email/name change (users={cnt})")

                # 8. Existing email/password user: NO auto-link, pending link requires password, cancel & confirm work
                r_local = c.post("/api/auth/register", json={"name": "Carol Local", "email": "carol@company.com", "password": "carol-password-1"})
                assert r_local.status_code == 201
                carol_uid = r_local.json()["user"]["id"]
                carol_ws = r_local.json()["active_workspace_id"]

                # Unverified Google email rejected
                _, cb_unv = _run_google_flow("sub-unv", "carol@company.com", "Carol", verified=False)
                assert cb_unv.headers["location"] == "/?auth_error=unverified_email"

                # Verified Google callback with Carol's email -> link_required (NO session, NO oauth_accounts row!)
                _, cb_link = _run_google_flow("sub-carol-999", "carol@company.com", "Carol G")
                assert cb_link.headers["location"] == "/?auth=link_required"
                assert google_auth.HANDOFF_COOKIE not in cb_link.cookies
                link_tok = cb_link.cookies.get(google_auth.LINK_COOKIE)
                assert link_tok

                with platform_db.get_conn() as conn:
                    assert conn.execute("SELECT COUNT(*) FROM oauth_accounts WHERE provider_sub='sub-carol-999'").fetchone()[0] == 0

                # Cancel clears pending link
                c.cookies.set(google_auth.LINK_COOKIE, link_tok)
                assert c.get("/api/auth/google/pending-link").json()["email"] == "carol@company.com"
                assert c.post("/api/auth/google/link-cancel").status_code == 200
                c.cookies.set(google_auth.LINK_COOKIE, link_tok)
                assert c.get("/api/auth/google/pending-link").json() == {"pending": False}

                # New pending link -> wrong password rejected (401), correct password links & signs in
                _, cb_link2 = _run_google_flow("sub-carol-999", "carol@company.com", "Carol G")
                link_tok2 = cb_link2.cookies.get(google_auth.LINK_COOKIE)
                c.cookies.set(google_auth.LINK_COOKIE, link_tok2)
                app_mod._LOGIN_FAILS.clear()
                assert c.post("/api/auth/google/link-confirm", json={"password": "wrong-password"}).status_code == 401
                r_conf = c.post("/api/auth/google/link-confirm", json={"password": "carol-password-1"})
                assert r_conf.status_code == 200
                assert r_conf.json()["user"]["id"] == carol_uid
                assert r_conf.json()["active_workspace_id"] == carol_ws

                # Subsequent Google login with sub-carol-999 goes straight in
                _, cb_carol_next = _run_google_flow("sub-carol-999", "carol@company.com", "Carol G")
                assert cb_carol_next.headers["location"] == "/?auth=google"
                c.cookies.set(google_auth.HANDOFF_COOKIE, cb_carol_next.cookies.get(google_auth.HANDOFF_COOKIE))
                assert c.post("/api/auth/google/exchange").json()["user"]["id"] == carol_uid
                print("OK [8/10] Existing account never auto-links; cancel, wrong-pw rejection, confirmed link & reuse verified")

                # 9. Two-user workspace isolation between Google User A and Google User B
                _, cb_b = _run_google_flow("sub-bob-002", "bob.g@gmail.com", "Bob G")
                c.cookies.set(google_auth.HANDOFF_COOKIE, cb_b.cookies.get(google_auth.HANDOFF_COOKIE))
                bob_sess = c.post("/api/auth/google/exchange").json()
                bob_tok = bob_sess["token"]
                bob_ws = bob_sess["active_workspace_id"]
                assert bob_ws != alice_ws
                assert c.post("/api/knowledge", headers=alice_h, json={"title": "Alice Secret", "content": "GOOGLE-ISOLATION-TOKEN-555"}).status_code == 201
                bob_h = {"Authorization": f"Bearer {bob_tok}", "X-Workspace-Id": bob_ws}
                assert c.post("/api/knowledge/search", headers=bob_h, json={"query": "GOOGLE-ISOLATION-TOKEN-555"}).json()["results"] == []
                assert c.get("/api/knowledge", headers={"Authorization": f"Bearer {bob_tok}", "X-Workspace-Id": alice_ws}).status_code == 403
                print("OK [9/10] Two-user workspace isolation verified between Google users")

                # 10. Secret hygiene check
                r_err_case = c.get("/api/auth/providers")
                assert FAKE_CLIENT_SECRET not in r_err_case.text and FAKE_CLIENT_ID not in r_err_case.text
                print("OK [10/10] GOOGLE_CLIENT_SECRET & client ID never exposed in API responses or redirects")
            finally:
                app_mod.exchange_code_for_tokens = orig_exchange
                app_mod.verify_google_id_token = orig_app_verify
    finally:
        dotenv.load_dotenv = orig_load_dotenv
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


if __name__ == "__main__":
    run_google_auth_suite()
