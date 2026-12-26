"""Server-side Google OAuth 2.0 / OpenID Connect helper for KRICHVORA.

Security properties:
  - Authorization Code flow with PKCE (S256)
  - Strictly limited to scopes: openid, email, profile
  - Cryptographically random state & nonce (state stored SHA-256 hashed, single-use)
  - Verifies Google ID token signature, iss, aud, exp, nonce, sub, and email_verified
  - Keeps client secret strictly in environment variables (never returned or logged)
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
import urllib.parse
from typing import Any

import httpx
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_SCOPES = "openid email profile"
VALID_ISSUERS = {"https://accounts.google.com", "accounts.google.com"}

STATE_COOKIE = "kv_oauth_state"
HANDOFF_COOKIE = "kv_oauth_handoff"
LINK_COOKIE = "kv_google_link"


def get_google_config() -> dict[str, str]:
    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    redirect_uri = os.getenv("GOOGLE_REDIRECT_URI", "").strip()
    return {
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
    }


def is_google_auth_enabled() -> bool:
    cfg = get_google_config()
    return bool(cfg["client_id"] and cfg["client_secret"])


def resolve_redirect_uri(request: Any) -> str:
    configured = get_google_config()["redirect_uri"]
    if configured:
        return configured
    # Local fallback only when GOOGLE_REDIRECT_URI is omitted
    base = str(request.base_url).rstrip("/")
    return f"{base}/api/auth/google/callback"


def is_https_request(request: Any) -> bool:
    redirect_uri = get_google_config()["redirect_uri"]
    if redirect_uri.lower().startswith("https://"):
        return True
    if getattr(request.url, "scheme", "") == "https":
        return True
    fwd_proto = (request.headers.get("x-forwarded-proto") or "").split(",")[0].strip().lower()
    return fwd_proto == "https"


def generate_pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(48)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def build_authorization_url(redirect_uri: str, state: str, nonce: str, code_challenge: str) -> str:
    cfg = get_google_config()
    if not cfg["client_id"] or not cfg["client_secret"]:
        raise RuntimeError("Google sign-in is not configured.")
    params = {
        "client_id": cfg["client_id"],
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": GOOGLE_SCOPES,
        "state": state,
        "nonce": nonce,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "prompt": "select_account",
    }
    return f"{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}"


def exchange_code_for_tokens(code: str, redirect_uri: str, code_verifier: str) -> dict[str, Any]:
    cfg = get_google_config()
    if not cfg["client_id"] or not cfg["client_secret"]:
        raise RuntimeError("Google sign-in is not configured.")
    resp = httpx.post(
        GOOGLE_TOKEN_URL,
        data={
            "code": code,
            "client_id": cfg["client_id"],
            "client_secret": cfg["client_secret"],
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
            "code_verifier": code_verifier,
        },
        headers={"Accept": "application/json"},
        timeout=10.0,
    )
    if resp.status_code != 200:
        raise ValueError("Google token exchange failed.")
    data = resp.json()
    if not isinstance(data, dict) or not data.get("id_token"):
        raise ValueError("Google token response did not include an ID token.")
    return data


def verify_google_id_token(raw_id_token: str, expected_nonce: str) -> dict[str, Any]:
    cfg = get_google_config()
    if not cfg["client_id"]:
        raise RuntimeError("Google sign-in is not configured.")
    if not raw_id_token:
        raise ValueError("Missing ID token.")

    req = google_requests.Request()
    claims = google_id_token.verify_oauth2_token(raw_id_token, req, audience=cfg["client_id"])

    if not isinstance(claims, dict):
        raise ValueError("Invalid ID token payload.")
    if claims.get("iss") not in VALID_ISSUERS:
        raise ValueError("Invalid ID token issuer.")
    if claims.get("aud") != cfg["client_id"]:
        raise ValueError("Invalid ID token audience.")
    token_nonce = str(claims.get("nonce") or "")
    if not expected_nonce or not hmac.compare_digest(token_nonce, expected_nonce):
        raise ValueError("Invalid ID token nonce.")
    sub = str(claims.get("sub") or "").strip()
    if not sub:
        raise ValueError("ID token missing subject identifier.")
    email = str(claims.get("email") or "").strip().lower()
    if not email or "@" not in email:
        raise ValueError("ID token missing email address.")
    if claims.get("email_verified") is not True:
        raise PermissionError("Google email address is not verified.")

    return {
        "sub": sub,
        "email": email,
        "name": str(claims.get("name") or "").strip() or email.split("@")[0],
    }
