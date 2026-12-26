"""KRICHVORA — AI Workforce Platform (Phase 1 Brand + Phase 2 Full Functionality).

Clean Starlette + Uvicorn backend exposing:
  - Phase 1 brand assets & compliance endpoints (`/brand/{filename}`, `/favicon.ico`)
  - Auth & multi-workspace isolation (`/api/auth/*`, `/api/workspaces/*`)
  - RBAC-protected team management (`/api/members/*`)
  - Ready-made library & Custom Agent Builder CRUD (`/api/agents/*`)
  - Workspace-isolated Knowledge Base ingestion & retrieval (`/api/knowledge/*`)
  - Integrations connect/revoke authorization (`/api/integrations/*`)
  - 9-stage Mission Engine SSE + approval + export (`/api/missions/*`)
  - Governance audit logs & usage/cost analytics (`/api/audit`, `/api/analytics`)
  - All 6 live LangGraph streaming workflows & HITL resume (`/api/stream/*`, `/api/resume`)
"""

from __future__ import annotations

import hmac
import importlib
import json
import os
import secrets
import threading
import time
from collections import deque
from pathlib import Path

import uvicorn
from langchain_core.messages import HumanMessage
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response, StreamingResponse
from starlette.routing import Route

from app_ui import INDEX_HTML
from google_auth import (
    HANDOFF_COOKIE,
    LINK_COOKIE,
    STATE_COOKIE,
    build_authorization_url,
    exchange_code_for_tokens,
    generate_pkce_pair,
    is_google_auth_enabled,
    is_https_request,
    resolve_redirect_uri,
    verify_google_id_token,
)
from knowledge_loader import load_pack_into_workspace
from public_pages import (
    render_about_faq_page,
    render_contact_page,
    render_privacy_page,
    render_terms_page,
)
from mission_engine import cancel_mission, export_mission_deliverable, resolve_mission_approval, stream_mission
from platform_db import (
    READY_MADE_AGENTS,
    add_knowledge_doc,
    add_member,
    cancel_pending_google_link,
    confirm_google_link,
    consume_oauth_handoff,
    consume_oauth_state,
    create_custom_agent,
    create_oauth_handoff,
    create_workspace,
    delete_custom_agent,
    delete_knowledge_doc,
    get_mission,
    get_pending_google_link,
    get_workspace,
    get_workspace_analytics,
    is_integration_connected,
    list_audit_logs,
    list_custom_agents,
    list_integrations,
    list_knowledge_docs,
    list_members,
    list_missions,
    list_workspaces,
    log_audit,
    login_user,
    register_user,
    remove_member,
    resolve_google_identity,
    resolve_session,
    revoke_session,
    search_workspace_knowledge,
    set_integration_status,
    store_oauth_state,
    update_member_role,
    update_model_policy,
)
from rbac import PERMISSIONS_MATRIX, ROLE_LABELS, has_permission
from runtime import (
    WORKFLOW_META,
    build_resume_command,
    get_memory_snapshot,
    get_thread,
    list_threads,
    stream_workflow,
)
from scripts.run_evals import run_evals
from utils.free_search import search_web_raw
from utils.live_sources import (
    fetch_hackernews_top,
    fetch_rss_feed,
    fetch_sec_edgar_filings,
    fetch_worldbank_indicator,
    search_europepmc,
)
from utils.research_sources import search_papers
from utils.models import get_active_provider_info
from utils.utils import extract_text
from validation_db import (
    add_interview,
    add_pilot,
    delete_interview,
    generate_decision_report,
    get_validation_overview,
    toggle_checklist_item,
    update_hypothesis,
    update_opportunity_score,
)

ROOT = Path(__file__).resolve().parent
BRAND_DIR = ROOT / "brand"
LANGGRAPH_JSON = ROOT / "langgraph.json"
EVAL_RESULTS_FILE = ROOT / "eval_results.json"

_ALLOWED_BRAND_FILES = {
    "krichvora-mark-dark.svg": "image/svg+xml",
    "krichvora-mark-light.svg": "image/svg+xml",
    "krichvora-mark-mono.svg": "image/svg+xml",
    "krichvora-wordmark.svg": "image/svg+xml",
    "brand-tokens.json": "application/json",
}


# ---------------------------------------------------------------------------
# Request Context & RBAC Helpers
# ---------------------------------------------------------------------------

def _get_ctx(request: Request) -> dict:
    auth_header = request.headers.get("authorization", "")
    token = auth_header[7:].strip() if auth_header.lower().startswith("bearer ") else None
    sess = resolve_session(token)
    user = sess["user"]
    if not user:
        return {
            "authenticated": False,
            "user": None,
            "token": token,
            "workspace_id": "",
            "workspace": None,
            "role": "",
        }

    explicit_ws = (
        request.headers.get("x-workspace-id")
        or request.query_params.get("workspace_id")
        or ""
    ).strip()
    ws_id = (explicit_ws or sess.get("active_workspace_id") or "").strip()

    workspaces = list_workspaces(user["email"])
    matched = next((w for w in workspaces if w["id"] == ws_id), None)
    if explicit_ws and not matched:
        return {
            "authenticated": sess["authenticated"],
            "user": user,
            "token": token,
            "workspace_id": "",
            "workspace": None,
            "role": "",
            "workspace_denied": True,
        }
    if not matched and workspaces:
        matched = workspaces[0]
        ws_id = matched["id"]

    role = (matched or {}).get("my_role", "")
    return {
        "authenticated": sess["authenticated"],
        "user": user,
        "token": token,
        "workspace_id": ws_id,
        "workspace": matched,
        "role": role,
        "workspace_denied": False,
    }


def _require_auth(ctx: dict) -> JSONResponse | None:
    if not ctx.get("user"):
        return JSONResponse({"error": "Authentication required."}, status_code=401)
    if ctx.get("workspace_denied"):
        return JSONResponse({"error": "Access denied: you are not a member of the requested workspace."}, status_code=403)
    return None


def _require_perm(ctx: dict, permission: str) -> JSONResponse | None:
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    if has_permission(ctx["role"], permission):
        return None
    log_audit(
        ctx["workspace_id"],
        ctx["user"]["email"],
        ctx["role"],
        "access.denied",
        "permission",
        permission,
        {"required": permission},
    )
    return JSONResponse(
        {"error": f"Permission denied: role '{ctx['role']}' lacks '{permission}'."},
        status_code=403,
    )


async def _json_body(request: Request) -> tuple[dict | None, JSONResponse | None]:
    """Parse JSON safely, returning HTTP 400 instead of 500 on malformed payloads."""
    try:
        data = await request.json()
        if not isinstance(data, dict):
            return None, JSONResponse({"error": "JSON object body required."}, status_code=400)
        return data, None
    except Exception:
        return None, JSONResponse({"error": "Invalid JSON request body."}, status_code=400)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Apply baseline HTTP security headers to all responses (Phase 4 Section 9)."""

    async def dispatch(self, request: Request, call_next):
        resp = await call_next(request)
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        return resp


# ---------------------------------------------------------------------------
# Core & Brand Routes
# ---------------------------------------------------------------------------

async def favicon(request: Request) -> Response:
    icon = BRAND_DIR / "krichvora-mark-dark.svg"
    if icon.exists():
        return FileResponse(icon, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})
    return Response(status_code=204)


async def brand_asset(request: Request) -> Response:
    filename = request.path_params["filename"]
    media_type = _ALLOWED_BRAND_FILES.get(filename)
    if not media_type:
        return Response(status_code=404)
    target = BRAND_DIR / filename
    if not target.exists():
        return Response(status_code=404)
    return FileResponse(target, media_type=media_type, headers={"Cache-Control": "public, max-age=86400"})


async def index(request: Request) -> HTMLResponse:
    return HTMLResponse(INDEX_HTML)


async def page_privacy(request: Request) -> HTMLResponse:
    return HTMLResponse(render_privacy_page())


async def page_terms(request: Request) -> HTMLResponse:
    return HTMLResponse(render_terms_page())


async def page_contact(request: Request) -> HTMLResponse:
    return HTMLResponse(render_contact_page())


async def page_about(request: Request) -> HTMLResponse:
    return HTMLResponse(render_about_faq_page())


async def api_health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "brand": "KRICHVORA", "phase": 2, "architecture_phase": 4, "provider": get_active_provider_info()["provider"]})


async def api_status(request: Request) -> JSONResponse:
    graphs = {}
    if LANGGRAPH_JSON.exists():
        graphs = json.loads(LANGGRAPH_JSON.read_text(encoding="utf-8")).get("graphs", {})
    return JSONResponse(
        {
            "ok": True,
            "brand": "KRICHVORA",
            "category": "AI Workforce Platform",
            "phase": 2,
            "provider": get_active_provider_info(),
            "graphs": graphs,
            "workflows": WORKFLOW_META,
        }
    )


async def api_capabilities(request: Request) -> JSONResponse:
    return JSONResponse(
        {
            "brand": "KRICHVORA",
            "category": "AI Workforce Platform",
            "functional_requirements": [
                {"id": "FR-01/02", "area": "Individual & Business Workspaces", "status": "implemented"},
                {"id": "FR-03/04/05", "area": "Mission Engine Planning & Agent Execution", "status": "implemented"},
                {"id": "FR-06", "area": "Model Provider Routing & Workspace Policy", "status": "implemented"},
                {"id": "FR-07", "area": "Ready-Made Agent Library", "status": "implemented"},
                {"id": "FR-08/18", "area": "Custom Agent Builder & Workspace Sharing", "status": "implemented"},
                {"id": "FR-09/20", "area": "Integrations & Revocable Tool Authorization", "status": "implemented"},
                {"id": "FR-10/11", "area": "Workspace-Isolated Knowledge & Citations", "status": "implemented"},
                {"id": "FR-12/13/14", "area": "State Persistence, Retries & Output Verification", "status": "implemented"},
                {"id": "FR-15", "area": "Human Approval Checkpoints", "status": "implemented"},
                {"id": "FR-16", "area": "Mission History & Execution Trace", "status": "implemented"},
                {"id": "FR-17", "area": "RBAC Team & Role Management", "status": "implemented"},
                {"id": "FR-19", "area": "Audit & Security Records", "status": "implemented"},
                {"id": "FR-21", "area": "Usage, Token & Cost Visibility", "status": "implemented"},
                {"id": "FR-22", "area": "Deliverable Export (.md, .txt, .json)", "status": "implemented"},
            ],
            "roles": ROLE_LABELS,
            "permissions_matrix": {k: sorted(v) for k, v in PERMISSIONS_MATRIX.items()},
        }
    )


# ---------------------------------------------------------------------------
# Auth & Workspaces (FR-01, FR-02, FR-06)
# ---------------------------------------------------------------------------

async def api_auth_register(request: Request) -> JSONResponse:
    data, bad = await _json_body(request)
    if bad:
        return bad
    try:
        res = register_user(str(data.get("email", "")), str(data.get("name", "")), str(data.get("password", "")))
        return JSONResponse(res, status_code=201)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


# ---------------------------------------------------------------------------
# Failed-Login Rate Limiter (bounded in-memory sliding window)
# ---------------------------------------------------------------------------

_LOGIN_LOCK = threading.Lock()
_LOGIN_FAILS: dict[str, deque[float]] = {}
_LOGIN_MAX_KEYS = 4096


def _login_limits() -> tuple[int, int]:
    max_attempts = max(1, int(os.getenv("KRICHVORA_LOGIN_MAX_ATTEMPTS", "5")))
    window_seconds = max(10, int(os.getenv("KRICHVORA_LOGIN_WINDOW_SECONDS", "300")))
    return max_attempts, window_seconds


def _prune_bucket(bucket: deque[float], cutoff: float) -> None:
    while bucket and bucket[0] <= cutoff:
        bucket.popleft()


def _login_client_ip(request: Request) -> str:
    # Use socket peer address (not spoofable X-Forwarded-For header).
    return (request.client.host if request.client else "unknown").strip().lower()


def _check_login_rate_limit(ip: str, email_norm: str) -> int | None:
    """Return Retry-After seconds if blocked, else None."""
    max_attempts, window_s = _login_limits()
    ip_cap = max_attempts * 3
    now = time.monotonic()
    cutoff = now - window_s
    keys = [(f"pair:{ip}:{email_norm}", max_attempts), (f"ip:{ip}", ip_cap)]
    with _LOGIN_LOCK:
        for k, limit in keys:
            dq = _LOGIN_FAILS.get(k)
            if not dq:
                continue
            _prune_bucket(dq, cutoff)
            if not dq:
                _LOGIN_FAILS.pop(k, None)
                continue
            if len(dq) >= limit:
                return max(1, int(window_s - (now - dq[0])) + 1)
    return None


def _record_login_failure(ip: str, email_norm: str) -> None:
    _, window_s = _login_limits()
    now = time.monotonic()
    cutoff = now - window_s
    with _LOGIN_LOCK:
        if len(_LOGIN_FAILS) > _LOGIN_MAX_KEYS:
            stale = [k for k, dq in _LOGIN_FAILS.items() if not dq or dq[-1] <= cutoff]
            for k in stale:
                _LOGIN_FAILS.pop(k, None)
        for k in (f"pair:{ip}:{email_norm}", f"ip:{ip}"):
            dq = _LOGIN_FAILS.setdefault(k, deque())
            _prune_bucket(dq, cutoff)
            dq.append(now)


def _clear_login_failures(ip: str, email_norm: str) -> None:
    with _LOGIN_LOCK:
        _LOGIN_FAILS.pop(f"pair:{ip}:{email_norm}", None)


async def api_auth_login(request: Request) -> JSONResponse:
    data, bad = await _json_body(request)
    if bad:
        return bad
    email_raw = str(data.get("email", ""))
    email_norm = email_raw.strip().lower()
    client_ip = _login_client_ip(request)
    retry_after = _check_login_rate_limit(client_ip, email_norm)
    if retry_after is not None:
        return JSONResponse(
            {"error": "Too many failed sign-in attempts. Please wait a few minutes and try again."},
            status_code=429,
            headers={"Retry-After": str(retry_after)},
        )
    try:
        res = login_user(email_raw, str(data.get("password", "")))
        _clear_login_failures(client_ip, email_norm)
        return JSONResponse(res)
    except ValueError as exc:
        _record_login_failure(client_ip, email_norm)
        return JSONResponse({"error": str(exc)}, status_code=401)


async def api_auth_logout(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    revoked = revoke_session(ctx.get("token"))
    return JSONResponse({"ok": True, "revoked": revoked})


async def api_auth_providers(request: Request) -> JSONResponse:
    return JSONResponse({"google": {"enabled": is_google_auth_enabled()}})


def _oauth_error_redirect(code: str) -> RedirectResponse:
    resp = RedirectResponse(url=f"/?auth_error={code}", status_code=302)
    resp.delete_cookie(STATE_COOKIE, path="/")
    return resp


async def api_auth_google_start(request: Request) -> Response:
    if not is_google_auth_enabled():
        return JSONResponse({"error": "Sign in with Google is not configured on this server."}, status_code=503)
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    code_verifier, code_challenge = generate_pkce_pair()
    redirect_uri = resolve_redirect_uri(request)
    store_oauth_state(state, nonce, code_verifier, ttl_seconds=600)
    auth_url = build_authorization_url(redirect_uri, state, nonce, code_challenge)
    resp = RedirectResponse(url=auth_url, status_code=302)
    resp.set_cookie(
        STATE_COOKIE,
        state,
        max_age=600,
        httponly=True,
        samesite="lax",
        secure=is_https_request(request),
        path="/",
    )
    return resp


async def api_auth_google_callback(request: Request) -> RedirectResponse:
    if not is_google_auth_enabled():
        return _oauth_error_redirect("unavailable")
    if request.query_params.get("error"):
        return _oauth_error_redirect("cancelled")

    query_state = (request.query_params.get("state") or "").strip()
    cookie_state = (request.cookies.get(STATE_COOKIE) or "").strip()
    if not query_state or not cookie_state or not hmac.compare_digest(query_state, cookie_state):
        return _oauth_error_redirect("invalid_state")

    stored = consume_oauth_state(query_state)
    if not stored:
        return _oauth_error_redirect("invalid_state")

    code = (request.query_params.get("code") or "").strip()
    if not code:
        return _oauth_error_redirect("missing_code")

    redirect_uri = resolve_redirect_uri(request)
    secure_cookie = is_https_request(request)
    try:
        tokens = exchange_code_for_tokens(code, redirect_uri, stored["code_verifier"])
        claims = verify_google_id_token(tokens["id_token"], expected_nonce=stored["nonce"])
        outcome = resolve_google_identity(claims["sub"], claims["email"], claims["name"])
    except PermissionError:
        return _oauth_error_redirect("unverified_email")
    except Exception:
        return _oauth_error_redirect("google_failed")

    if outcome["status"] == "link_required":
        resp = RedirectResponse(url="/?auth=link_required", status_code=302)
        resp.delete_cookie(STATE_COOKIE, path="/")
        resp.set_cookie(
            LINK_COOKIE,
            outcome["link_token"],
            max_age=600,
            httponly=True,
            samesite="lax",
            secure=secure_cookie,
            path="/",
        )
        return resp

    handoff = create_oauth_handoff(outcome["session"]["token"], ttl_seconds=60)
    resp = RedirectResponse(url="/?auth=google", status_code=302)
    resp.delete_cookie(STATE_COOKIE, path="/")
    resp.set_cookie(
        HANDOFF_COOKIE,
        handoff,
        max_age=60,
        httponly=True,
        samesite="lax",
        secure=secure_cookie,
        path="/",
    )
    return resp


async def api_auth_google_exchange(request: Request) -> JSONResponse:
    raw = request.cookies.get(HANDOFF_COOKIE)
    sess = consume_oauth_handoff(raw)
    if not sess:
        resp = JSONResponse({"error": "Sign-in link expired or already used."}, status_code=401)
        resp.delete_cookie(HANDOFF_COOKIE, path="/")
        return resp
    resp = JSONResponse(sess)
    resp.delete_cookie(HANDOFF_COOKIE, path="/")
    return resp


async def api_auth_google_pending_link(request: Request) -> JSONResponse:
    info = get_pending_google_link(request.cookies.get(LINK_COOKIE))
    if not info:
        return JSONResponse({"pending": False})
    return JSONResponse(info)


async def api_auth_google_link_confirm(request: Request) -> JSONResponse:
    raw_link = request.cookies.get(LINK_COOKIE)
    pending = get_pending_google_link(raw_link)
    if not pending:
        resp = JSONResponse({"error": "No pending Google account link found."}, status_code=400)
        resp.delete_cookie(LINK_COOKIE, path="/")
        return resp
    data, bad = await _json_body(request)
    if bad:
        return bad
    email_norm = pending["email"].strip().lower()
    client_ip = _login_client_ip(request)
    retry_after = _check_login_rate_limit(client_ip, email_norm)
    if retry_after is not None:
        return JSONResponse(
            {"error": "Too many failed attempts. Please wait a few minutes and try again."},
            status_code=429,
            headers={"Retry-After": str(retry_after)},
        )
    try:
        sess = confirm_google_link(raw_link, str(data.get("password", "")))
        _clear_login_failures(client_ip, email_norm)
        resp = JSONResponse(sess)
        resp.delete_cookie(LINK_COOKIE, path="/")
        return resp
    except PermissionError as exc:
        _record_login_failure(client_ip, email_norm)
        return JSONResponse({"error": str(exc)}, status_code=401)
    except ValueError as exc:
        resp = JSONResponse({"error": str(exc)}, status_code=400)
        resp.delete_cookie(LINK_COOKIE, path="/")
        return resp


async def api_auth_google_link_cancel(request: Request) -> JSONResponse:
    cancelled = cancel_pending_google_link(request.cookies.get(LINK_COOKIE))
    resp = JSONResponse({"ok": True, "cancelled": cancelled})
    resp.delete_cookie(LINK_COOKIE, path="/")
    return resp


async def api_workspaces_list(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    if not ctx.get("user"):
        return JSONResponse({"error": "Authentication required."}, status_code=401)
    ws = list_workspaces(ctx["user"]["email"])
    return JSONResponse({"authenticated": ctx["authenticated"], "user": ctx["user"], "workspaces": ws})


async def api_workspaces_create(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    if not ctx.get("user"):
        return JSONResponse({"error": "Authentication required."}, status_code=401)
    data, bad = await _json_body(request)
    if bad:
        return bad
    name = str(data.get("name", "")).strip()
    if not name:
        return JSONResponse({"error": "Workspace name is required."}, status_code=400)
    try:
        ws = create_workspace(
            name=name,
            ws_type=str(data.get("type", "business")),
            description=str(data.get("description", "")),
            owner_email=ctx["user"]["email"],
            owner_name=ctx["user"]["name"],
            user_id=ctx["user"]["id"],
        )
        return JSONResponse(ws, status_code=201)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_workspace_policy(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_model_policy")
    if denied:
        return denied
    data = await request.json()
    policy = update_model_policy(ctx["workspace_id"], data, ctx["user"]["email"], ctx["role"])
    return JSONResponse({"workspace_id": ctx["workspace_id"], "model_policy": policy})


# ---------------------------------------------------------------------------
# Members & RBAC (FR-17)
# ---------------------------------------------------------------------------

async def api_members_list(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse({"workspace_id": ctx["workspace_id"], "members": list_members(ctx["workspace_id"])})


async def api_members_add(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_members")
    if denied:
        return denied
    data = await request.json()
    try:
        m = add_member(
            ctx["workspace_id"],
            str(data.get("name", "")),
            str(data.get("email", "")),
            str(data.get("role", "member")),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(m, status_code=201)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_member_role(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_members")
    if denied:
        return denied
    data = await request.json()
    try:
        m = update_member_role(
            ctx["workspace_id"],
            request.path_params["member_id"],
            str(data.get("role", "")),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(m)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_member_delete(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_members")
    if denied:
        return denied
    try:
        remove_member(ctx["workspace_id"], request.path_params["member_id"], ctx["user"]["email"], ctx["role"])
        return JSONResponse({"ok": True})
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=404)


# ---------------------------------------------------------------------------
# Agents Library & Custom Builder (FR-07, FR-08, FR-18)
# ---------------------------------------------------------------------------

async def api_agents_list(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse(
        {
            "workspace_id": ctx["workspace_id"],
            "builtin": READY_MADE_AGENTS,
            "custom": list_custom_agents(ctx["workspace_id"]),
        }
    )


async def api_agents_create(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "create_agent")
    if denied:
        return denied
    data = await request.json()
    if data.get("visibility") == "workspace":
        share_denied = _require_perm(ctx, "share_agent")
        if share_denied:
            return share_denied
    try:
        agent = create_custom_agent(ctx["workspace_id"], data, ctx["user"]["email"], ctx["role"])
        return JSONResponse(agent, status_code=201)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_agents_delete(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "delete_agent")
    if denied:
        return denied
    try:
        delete_custom_agent(ctx["workspace_id"], request.path_params["agent_id"], ctx["user"]["email"], ctx["role"])
        return JSONResponse({"ok": True})
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=404)


# ---------------------------------------------------------------------------
# Knowledge Base (FR-10, FR-11 — strict workspace_id isolation)
# ---------------------------------------------------------------------------

async def api_knowledge_list(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse({"workspace_id": ctx["workspace_id"], "docs": list_knowledge_docs(ctx["workspace_id"])})


async def api_knowledge_add(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_knowledge")
    if denied:
        return denied
    data = await request.json()
    try:
        doc = add_knowledge_doc(
            ctx["workspace_id"],
            str(data.get("title", "")),
            str(data.get("content", "")),
            str(data.get("source_type", "text")),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(doc, status_code=201)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_knowledge_delete(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_knowledge")
    if denied:
        return denied
    try:
        delete_knowledge_doc(ctx["workspace_id"], request.path_params["doc_id"], ctx["user"]["email"], ctx["role"])
        return JSONResponse({"ok": True})
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=404)


async def api_knowledge_search(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    if not is_integration_connected(ctx["workspace_id"], "knowledge_base"):
        return JSONResponse({"error": "Knowledge Base integration is revoked in this workspace."}, status_code=403)
    data = await request.json()
    query = str(data.get("query", "")).strip()
    if not query:
        return JSONResponse({"results": []})
    results = search_workspace_knowledge(ctx["workspace_id"], query, top_k=5)
    return JSONResponse({"workspace_id": ctx["workspace_id"], "query": query, "results": results})


async def api_knowledge_load_pack(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_knowledge")
    if denied:
        return denied
    data = await request.json()
    pack = str(data.get("pack", "all")).strip().lower()
    if pack not in ("sops", "business_sops", "product_docs", "docs", "free_datasets", "datasets", "all"):
        return JSONResponse({"error": "Pack must be 'sops', 'product_docs', 'free_datasets', or 'all'."}, status_code=400)
    res = load_pack_into_workspace(ctx["workspace_id"], pack=pack, actor=ctx["user"]["email"], role=ctx["role"])
    return JSONResponse(res)


async def api_research_live(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    if not is_integration_connected(ctx["workspace_id"], "live_feeds"):
        return JSONResponse({"error": "Public Live Data Feeds integration is revoked in this workspace."}, status_code=403)
    data = await request.json()
    source = str(data.get("source", "hackernews")).strip().lower()
    query = str(data.get("query", "")).strip()
    try:
        if source == "europepmc":
            results = search_europepmc(query or "artificial intelligence agents", max_results=5)
        elif source == "hackernews":
            results = fetch_hackernews_top(limit=6, query=query)
        elif source == "rss":
            results = fetch_rss_feed(query or "hn", limit=6)
        elif source == "worldbank":
            parts = (query or "WLD").split()
            country = parts[0] if parts else "WLD"
            indicator = parts[1] if len(parts) > 1 else "NY.GDP.MKTP.CD"
            results = fetch_worldbank_indicator(country, indicator, limit=5)
        elif source == "sec":
            results = fetch_sec_edgar_filings(query or "AAPL", limit=5)
        else:
            return JSONResponse({"error": "source must be europepmc, hackernews, rss, worldbank, or sec."}, status_code=400)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    log_audit(ctx["workspace_id"], ctx["user"]["email"], ctx["role"], "research.live_fetched", "live_feeds", source, {"query": query[:120], "count": len(results)})
    return JSONResponse({"source": source, "query": query, "count": len(results), "results": results})


async def api_research_papers(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    if not is_integration_connected(ctx["workspace_id"], "academic_research"):
        return JSONResponse({"error": "arXiv & OpenAlex Research integration is revoked in this workspace."}, status_code=403)
    data = await request.json()
    query = str(data.get("query", "")).strip()
    source = str(data.get("source", "all")).strip().lower()
    if not query:
        return JSONResponse({"error": "query is required"}, status_code=400)
    results = search_papers(query, source=source, max_results=4)
    log_audit(ctx["workspace_id"], ctx["user"]["email"], ctx["role"], "research.papers_searched", "academic_research", source, {"query": query[:120], "count": len(results)})
    return JSONResponse({"query": query, "source": source, "count": len(results), "results": results})


# ---------------------------------------------------------------------------
# Integrations & Tool Authorization (FR-09, FR-20)
# ---------------------------------------------------------------------------

async def api_integrations_list(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse({"workspace_id": ctx["workspace_id"], "integrations": list_integrations(ctx["workspace_id"])})


async def api_integration_update(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_integrations")
    if denied:
        return denied
    data = await request.json()
    try:
        item = set_integration_status(
            ctx["workspace_id"],
            request.path_params["key"],
            str(data.get("status", "")),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(item)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


# ---------------------------------------------------------------------------
# Mission Engine (FR-03..FR-16, FR-21, FR-22)
# ---------------------------------------------------------------------------

async def api_missions_list(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse({"workspace_id": ctx["workspace_id"], "missions": list_missions(ctx["workspace_id"])})


async def api_mission_detail(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    m = get_mission(ctx["workspace_id"], request.path_params["mission_id"])
    if not m:
        return JSONResponse({"error": "Mission not found in this workspace."}, status_code=404)
    return JSONResponse(m)


async def api_missions_stream(request: Request) -> StreamingResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        async def _denied():
            yield f"event: error\ndata: {json.dumps({'message': 'Permission denied: cannot run missions with current role.'})}\n\n"
        return StreamingResponse(_denied(), media_type="text/event-stream", status_code=403)

    data = await request.json()
    return StreamingResponse(
        stream_mission(
            workspace_id=ctx["workspace_id"],
            objective=str(data.get("objective", "")),
            deliverable_type=str(data.get("deliverable_type", "report")),
            agent_ref=str(data.get("agent_ref", "auto")),
            require_approval=bool(data.get("require_approval", False)),
            actor=ctx["user"]["email"],
            role=ctx["role"],
            offline_mock=bool(data.get("offline_mock", False)),
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


async def api_mission_decision(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "approve_mission")
    if denied:
        return denied
    data = await request.json()
    try:
        updated = resolve_mission_approval(
            ctx["workspace_id"],
            request.path_params["mission_id"],
            str(data.get("decision", "")),
            str(data.get("note", "")),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(updated)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_mission_cancel(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        return denied
    try:
        updated = cancel_mission(ctx["workspace_id"], request.path_params["mission_id"], ctx["user"]["email"], ctx["role"])
        return JSONResponse(updated)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_mission_export(request: Request) -> Response:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "export_deliverable")
    if denied:
        return denied
    if not is_integration_connected(ctx["workspace_id"], "file_export"):
        return JSONResponse({"error": "Deliverable Export integration is revoked in this workspace."}, status_code=403)
    m = get_mission(ctx["workspace_id"], request.path_params["mission_id"])
    if not m:
        return JSONResponse({"error": "Mission not found in this workspace."}, status_code=404)
    fmt = request.query_params.get("format", "md")
    content, media_type, filename = export_mission_deliverable(m, fmt=fmt)
    log_audit(ctx["workspace_id"], ctx["user"]["email"], ctx["role"], "mission.exported", "mission", m["id"], {"format": fmt})
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---------------------------------------------------------------------------
# Audit & Analytics (FR-19, FR-21)
# ---------------------------------------------------------------------------

async def api_audit(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "view_audit")
    if denied:
        return denied
    return JSONResponse({"workspace_id": ctx["workspace_id"], "logs": list_audit_logs(ctx["workspace_id"])})


async def api_analytics(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse(get_workspace_analytics(ctx["workspace_id"]))


# ---------------------------------------------------------------------------
# Phase 3 — Market Validation Register, Scoring & Decision Report
# ---------------------------------------------------------------------------

async def api_validation_overview(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse(get_validation_overview(ctx["workspace_id"]))


async def api_validation_add_interview(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        return denied
    data = await request.json()
    try:
        item = add_interview(ctx["workspace_id"], data, ctx["user"]["email"], ctx["role"])
        return JSONResponse(item, status_code=201)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_validation_delete_interview(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_knowledge")
    if denied:
        return denied
    try:
        delete_interview(ctx["workspace_id"], request.path_params["interview_id"], ctx["user"]["email"], ctx["role"])
        return JSONResponse({"ok": True})
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=404)


async def api_validation_update_hypothesis(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_knowledge")
    if denied:
        return denied
    data = await request.json()
    try:
        item = update_hypothesis(
            ctx["workspace_id"],
            request.path_params["hid"],
            str(data.get("status", "pending")),
            str(data.get("evidence_notes", "")),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(item)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_validation_update_opportunity(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_knowledge")
    if denied:
        return denied
    data = await request.json()
    try:
        item = update_opportunity_score(
            ctx["workspace_id"],
            request.path_params["opp_key"],
            data.get("scores") or {},
            str(data.get("notes", "")),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(item)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_validation_add_pilot(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        return denied
    data = await request.json()
    try:
        item = add_pilot(ctx["workspace_id"], data, ctx["user"]["email"], ctx["role"])
        return JSONResponse(item, status_code=201)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_validation_toggle_checklist(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        return denied
    data = await request.json()
    try:
        item = toggle_checklist_item(
            ctx["workspace_id"],
            request.path_params["item_id"],
            bool(data.get("completed", False)),
            ctx["user"]["email"],
            ctx["role"],
        )
        return JSONResponse(item)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_validation_decision_report(request: Request) -> Response:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "export_deliverable")
    if denied:
        return denied
    if not is_integration_connected(ctx["workspace_id"], "file_export"):
        return JSONResponse({"error": "Deliverable Export integration is revoked in this workspace."}, status_code=403)
    fmt = request.query_params.get("format", "md")
    content, media_type, filename = generate_decision_report(ctx["workspace_id"], fmt=fmt)
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---------------------------------------------------------------------------
# Workforce Studio Streaming & Legacy Endpoints (100% Backward Compatible)
# ---------------------------------------------------------------------------

async def api_workflows(request: Request) -> JSONResponse:
    return JSONResponse({"workflows": WORKFLOW_META})


async def api_evals_latest(request: Request) -> JSONResponse:
    if EVAL_RESULTS_FILE.exists():
        try:
            return JSONResponse(json.loads(EVAL_RESULTS_FILE.read_text(encoding="utf-8")))
        except Exception:
            pass
    return JSONResponse({"results": []})


async def api_stream(request: Request) -> StreamingResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        status = denied.status_code
        async def _denied():
            yield f"event: error\ndata: {json.dumps({'message': 'Authentication or permission required to run workflows.'})}\n\n"
        return StreamingResponse(_denied(), media_type="text/event-stream", status_code=status)

    workflow = request.path_params["workflow"]
    data, bad = await _json_body(request)
    if bad:
        async def _bad():
            yield f"event: error\ndata: {json.dumps({'message': 'Invalid JSON request body.'})}\n\n"
        return StreamingResponse(_bad(), media_type="text/event-stream", status_code=400)
    thread_id = data.get("thread_id") or None

    if workflow == "email":
        input_data = {"email_input": data.get("email_input") or data}
    elif workflow == "rag":
        question = str(data.get("question") or data.get("message") or "").strip()
        input_data = {"question": question}
    else:
        msg = str(data.get("message") or data.get("question") or "").strip()
        input_data = {"messages": [HumanMessage(content=msg)]}

    return StreamingResponse(
        stream_workflow(workflow, input_data, workspace_id=ctx["workspace_id"], thread_id=thread_id, is_resume=False),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


async def api_resume(request: Request) -> StreamingResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        async def _denied():
            yield f"event: error\ndata: {json.dumps({'message': 'Authentication or permission required to resume workflows.'})}\n\n"
        return StreamingResponse(_denied(), media_type="text/event-stream", status_code=denied.status_code)
    data, bad = await _json_body(request)
    if bad:
        async def _bad():
            yield f"event: error\ndata: {json.dumps({'message': 'Invalid JSON request body.'})}\n\n"
        return StreamingResponse(_bad(), media_type="text/event-stream", status_code=400)
    tid = str(data.get("thread_id", "")).strip()
    action = str(data.get("action", "reply"))
    value = data.get("value")

    record = get_thread(tid, ctx["workspace_id"])
    if not record:
        async def _err():
            yield f"event: error\ndata: {json.dumps({'message': f'Thread {tid} not found'})}\n\n"
        return StreamingResponse(_err(), media_type="text/event-stream", status_code=404)

    cmd = build_resume_command(record["workflow"], action, value, record.get("pending_interrupt"))
    return StreamingResponse(
        stream_workflow(record["workflow"], cmd, workspace_id=ctx["workspace_id"], thread_id=tid, is_resume=True),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


async def api_threads(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    return JSONResponse({"threads": list_threads(ctx["workspace_id"])})


async def api_thread_detail(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    tid = request.path_params["thread_id"]
    record = get_thread(tid, ctx["workspace_id"])
    if not record:
        return JSONResponse({"error": "thread not found"}, status_code=404)
    return JSONResponse(record)


async def api_search(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    if not is_integration_connected(ctx["workspace_id"], "web_search"):
        return JSONResponse({"error": "External Web Retrieval integration is revoked in this workspace."}, status_code=403)
    data, bad = await _json_body(request)
    if bad:
        return bad
    query = str(data.get("query", "")).strip()
    if not query:
        return JSONResponse({"error": "query is required"}, status_code=400)
    results = search_web_raw(query, max_results=4)
    return JSONResponse({"query": query, "count": len(results), "results": results})


async def api_rag(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        return denied
    if not is_integration_connected(ctx["workspace_id"], "web_search"):
        return JSONResponse({"error": "External Web Retrieval integration is revoked in this workspace."}, status_code=403)
    data, bad = await _json_body(request)
    if bad:
        return bad
    question = str(data.get("question", "")).strip()
    if not question:
        return JSONResponse({"error": "question is required"}, status_code=400)
    try:
        from agents.corrective_rag.graph import graph as rag_graph

        out = rag_graph.invoke({"question": question})
        return JSONResponse(
            {
                "status": out.get("status"),
                "is_grounded": out.get("is_grounded"),
                "answer": extract_text(out.get("answer")),
                "relevant_count": len(out.get("relevant_documents", [])),
            }
        )
    except Exception:
        return JSONResponse({"error": "RAG workflow execution failed."}, status_code=500)


async def api_email(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        return denied
    if not is_integration_connected(ctx["workspace_id"], "email_drafts"):
        return JSONResponse({"error": "Executive Inbox integration is revoked in this workspace."}, status_code=403)
    data, bad = await _json_body(request)
    if bad:
        return bad
    try:
        from agents.email_agent.graph import graph as email_graph

        out = email_graph.invoke({"email_input": data}, config={"configurable": {"workspace_id": ctx["workspace_id"]}})
        msgs = out.get("messages", [])
        last_msg = extract_text(getattr(msgs[-1], "content", msgs[-1])) if msgs else None
        return JSONResponse(
            {
                "classification": out.get("classification_decision"),
                "reasoning": out.get("classification_reasoning"),
                "last_message": last_msg,
            }
        )
    except Exception:
        return JSONResponse({"error": "Email triage workflow execution failed."}, status_code=500)


async def api_assistant(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "run_mission")
    if denied:
        return denied
    if not is_integration_connected(ctx["workspace_id"], "weather_api"):
        return JSONResponse({"error": "Live Weather Service integration is revoked in this workspace."}, status_code=403)
    data, bad = await _json_body(request)
    if bad:
        return bad
    message = str(data.get("message", "")).strip()
    if not message:
        return JSONResponse({"error": "message is required"}, status_code=400)
    try:
        assistant_agent = importlib.import_module("agents.101.agent").agent
        out = assistant_agent.invoke({"messages": [{"role": "user", "content": message}]})
        msgs = out.get("messages", [])
        last_msg = extract_text(getattr(msgs[-1], "content", msgs[-1])) if msgs else ""
        return JSONResponse({"response": last_msg})
    except Exception:
        return JSONResponse({"error": "Assistant workflow execution failed."}, status_code=500)


async def api_evals(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    denied = _require_perm(ctx, "manage_model_policy")
    if denied:
        return denied
    data, bad = await _json_body(request)
    if bad:
        return bad
    dry_run = bool(data.get("dry_run", True))
    return JSONResponse(run_evals(dry_run=dry_run))


async def api_memory(request: Request) -> JSONResponse:
    ctx = _get_ctx(request)
    unauth = _require_auth(ctx)
    if unauth:
        return unauth
    snap = get_memory_snapshot(ctx["workspace_id"])
    snap["memories"] = snap["email_memories"]
    return JSONResponse(snap)


app = Starlette(
    debug=False,
    middleware=[Middleware(SecurityHeadersMiddleware)],
    routes=[
        # UI & Brand
        Route("/", index),
        Route("/privacy", page_privacy),
        Route("/terms", page_terms),
        Route("/contact", page_contact),
        Route("/about", page_about),
        Route("/favicon.ico", favicon),
        Route("/brand/{filename}", brand_asset),
        # Health & Status
        Route("/api/health", api_health),
        Route("/api/status", api_status),
        Route("/api/capabilities", api_capabilities),
        # Auth & Workspaces (FR-01, FR-02, FR-06)
        Route("/api/auth/providers", api_auth_providers),
        Route("/api/auth/register", api_auth_register, methods=["POST"]),
        Route("/api/auth/login", api_auth_login, methods=["POST"]),
        Route("/api/auth/logout", api_auth_logout, methods=["DELETE"]),
        Route("/api/auth/google/start", api_auth_google_start),
        Route("/api/auth/google/callback", api_auth_google_callback),
        Route("/api/auth/google/exchange", api_auth_google_exchange, methods=["POST"]),
        Route("/api/auth/google/pending-link", api_auth_google_pending_link),
        Route("/api/auth/google/link-confirm", api_auth_google_link_confirm, methods=["POST"]),
        Route("/api/auth/google/link-cancel", api_auth_google_link_cancel, methods=["POST"]),
        Route("/api/workspaces", api_workspaces_list),
        Route("/api/workspaces", api_workspaces_create, methods=["POST"]),
        Route("/api/workspaces/policy", api_workspace_policy, methods=["PATCH"]),
        # Team & RBAC (FR-17)
        Route("/api/members", api_members_list),
        Route("/api/members", api_members_add, methods=["POST"]),
        Route("/api/members/{member_id}/role", api_member_role, methods=["PATCH"]),
        Route("/api/members/{member_id}", api_member_delete, methods=["DELETE"]),
        # Agents Library & Custom Builder (FR-07, FR-08, FR-18)
        Route("/api/agents", api_agents_list),
        Route("/api/agents", api_agents_create, methods=["POST"]),
        Route("/api/agents/{agent_id}", api_agents_delete, methods=["DELETE"]),
        # Knowledge Base (FR-10, FR-11)
        Route("/api/knowledge", api_knowledge_list),
        Route("/api/knowledge", api_knowledge_add, methods=["POST"]),
        Route("/api/knowledge/load-pack", api_knowledge_load_pack, methods=["POST"]),
        Route("/api/knowledge/search", api_knowledge_search, methods=["POST"]),
        Route("/api/knowledge/{doc_id}", api_knowledge_delete, methods=["DELETE"]),
        # Live Academic & Market Research (arXiv + OpenAlex + EuropePMC/HN/RSS/WorldBank/SEC)
        Route("/api/research/papers", api_research_papers, methods=["POST"]),
        Route("/api/research/live", api_research_live, methods=["POST"]),
        # Integrations (FR-09, FR-20)
        Route("/api/integrations", api_integrations_list),
        Route("/api/integrations/{key}", api_integration_update, methods=["PATCH"]),
        # Mission Engine (FR-03..FR-16, FR-21, FR-22)
        Route("/api/missions", api_missions_list),
        Route("/api/missions/stream", api_missions_stream, methods=["POST"]),
        Route("/api/missions/{mission_id}", api_mission_detail),
        Route("/api/missions/{mission_id}/decision", api_mission_decision, methods=["POST"]),
        Route("/api/missions/{mission_id}/cancel", api_mission_cancel, methods=["POST"]),
        Route("/api/missions/{mission_id}/export", api_mission_export),
        # Audit & Analytics (FR-19, FR-21)
        Route("/api/audit", api_audit),
        Route("/api/analytics", api_analytics),
        # Phase 3 — Market Validation
        Route("/api/validation", api_validation_overview),
        Route("/api/validation/interviews", api_validation_add_interview, methods=["POST"]),
        Route("/api/validation/interviews/{interview_id}", api_validation_delete_interview, methods=["DELETE"]),
        Route("/api/validation/hypotheses/{hid}", api_validation_update_hypothesis, methods=["PATCH"]),
        Route("/api/validation/opportunities/{opp_key}", api_validation_update_opportunity, methods=["PATCH"]),
        Route("/api/validation/pilots", api_validation_add_pilot, methods=["POST"]),
        Route("/api/validation/checklist/{item_id}", api_validation_toggle_checklist, methods=["PATCH"]),
        Route("/api/validation/decision-report", api_validation_decision_report),
        # Live LangGraph Studio Workflows & Legacy API
        Route("/api/workflows", api_workflows),
        Route("/api/evals/latest", api_evals_latest),
        Route("/api/stream/{workflow}", api_stream, methods=["POST"]),
        Route("/api/resume", api_resume, methods=["POST"]),
        Route("/api/threads", api_threads),
        Route("/api/threads/{thread_id}", api_thread_detail),
        Route("/api/search", api_search, methods=["POST"]),
        Route("/api/rag", api_rag, methods=["POST"]),
        Route("/api/email", api_email, methods=["POST"]),
        Route("/api/assistant", api_assistant, methods=["POST"]),
        Route("/api/evals", api_evals, methods=["POST"]),
        Route("/api/memory", api_memory),
    ],
)

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    info = get_active_provider_info()
    print(
        f"Starting KRICHVORA AI Workforce Platform (Phase 2) on http://{host}:{port} | "
        f"Model: {info['provider']} ({info['model']}) | Retrieval: {info['search_backend']}"
    )
    uvicorn.run(app, host=host, port=port)
