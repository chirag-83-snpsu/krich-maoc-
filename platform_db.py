"""KRICHVORA — SQLite Persistence Layer (Phase 2 Platform Data Foundation).

Stores workspaces, users/sessions, members & RBAC roles, custom agents,
workspace-isolated knowledge documents & chunks, integrations/tool permissions,
missions & full execution records, and structured security audit logs.

All queries touching tenant data enforce strict `workspace_id` scoping.
Never logs or returns secret API keys.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from knowledge import chunk_text, rank_chunks
from rbac import is_valid_role

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DEFAULT_DB_PATH = DATA_DIR / "krichvora.db"

_DB_LOCK = threading.RLock()

# Built-in integration catalog (real permission gates checked before execution)
INTEGRATION_CATALOG: list[dict[str, Any]] = [
    {
        "key": "web_search",
        "name": "External Web Retrieval",
        "category": "Retrieval",
        "description": "Zero-key web & documentation search (Tavily when configured, DuckDuckGo & Wikipedia fallback).",
        "default_scopes": ["search:read"],
    },
    {
        "key": "knowledge_base",
        "name": "Workspace Knowledge Base",
        "category": "Knowledge",
        "description": "Read & cite documents ingested into the active workspace only.",
        "default_scopes": ["knowledge:read", "knowledge:cite"],
    },
    {
        "key": "weather_api",
        "name": "Live Weather Service (Open-Meteo)",
        "category": "External API",
        "description": "Fetch live meteorological data for requested coordinates.",
        "default_scopes": ["weather:read"],
    },
    {
        "key": "email_drafts",
        "name": "Executive Inbox Actions",
        "category": "Communications",
        "description": "Classify incoming messages and draft replies (external sending requires review policy).",
        "default_scopes": ["email:classify", "email:draft"],
    },
    {
        "key": "chinook_db",
        "name": "Customer & Billing Database",
        "category": "Business Data",
        "description": "Read-only SQL queries against the configured customer catalog and invoice store.",
        "default_scopes": ["customers:read", "invoices:read"],
    },
    {
        "key": "file_export",
        "name": "Deliverable Export",
        "category": "Output",
        "description": "Export completed mission deliverables as Markdown, plain text, or JSON.",
        "default_scopes": ["deliverable:export"],
    },
    {
        "key": "academic_research",
        "name": "arXiv & OpenAlex Research APIs",
        "category": "Research",
        "description": "Zero-key live search across open-access preprints (arXiv) and scholarly metadata (OpenAlex).",
        "default_scopes": ["papers:read", "citations:read"],
    },
    {
        "key": "live_feeds",
        "name": "Public Live Data Feeds",
        "category": "Live Data",
        "description": "Zero-key Europe PMC, Hacker News, RSS/Atom feeds, World Bank Open Data, and SEC EDGAR filings.",
        "default_scopes": ["feeds:read", "public_data:read"],
    },
]

# Ready-made agent library (FR-07)
READY_MADE_AGENTS: list[dict[str, Any]] = [
    {
        "id": "builtin-customer-ops",
        "name": "Customer Operations",
        "category": "Customer Support",
        "workflow_id": "music_store",
        "purpose": "Verify customer identity, recall history, and coordinate catalog and billing specialists.",
        "tools": ["chinook_db"],
        "require_approval": True,
        "status": "Available",
        "source": "builtin",
    },
    {
        "id": "builtin-research",
        "name": "Research & Synthesis",
        "category": "Research & Analysis",
        "workflow_id": "research",
        "purpose": "Clarify scope, create a research brief, run parallel searches, and deliver a cited report.",
        "tools": ["web_search", "knowledge_base"],
        "require_approval": False,
        "status": "Available",
        "source": "builtin",
    },
    {
        "id": "builtin-strategy",
        "name": "Strategy & Content",
        "category": "Content & Communications",
        "workflow_id": "deep_agent",
        "purpose": "Plan tasks, delegate research, apply structured writing skills, and pause for approval before writes.",
        "tools": ["web_search", "knowledge_base", "file_export"],
        "require_approval": True,
        "status": "Available",
        "source": "builtin",
    },
    {
        "id": "builtin-exec-inbox",
        "name": "Executive Inbox",
        "category": "Communications",
        "workflow_id": "email",
        "purpose": "Recall prior notes, triage emails into Ignore / Notify / Respond, and draft replies with review.",
        "tools": ["email_drafts"],
        "require_approval": True,
        "status": "Available",
        "source": "builtin",
    },
    {
        "id": "builtin-verified-qa",
        "name": "Verified Q&A",
        "category": "Knowledge Intelligence",
        "workflow_id": "rag",
        "purpose": "Retrieve approved knowledge and external sources, grade relevance, and verify claims against evidence.",
        "tools": ["knowledge_base", "web_search"],
        "require_approval": False,
        "status": "Available",
        "source": "builtin",
    },
    {
        "id": "builtin-assistant",
        "name": "General Assistant",
        "category": "Personal Productivity",
        "workflow_id": "assistant",
        "purpose": "Execute connected utility tools for live weather lookups and preference-aware recommendations.",
        "tools": ["weather_api"],
        "require_approval": False,
        "status": "Available",
        "source": "builtin",
    },
]


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _db_path() -> Path:
    custom = os.getenv("KRICHVORA_DB_PATH", "").strip()
    path = Path(custom) if custom else DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.scrypt(
        password.encode("utf-8"),
        salt=bytes.fromhex(salt_hex),
        n=2**14,
        r=8,
        p=1,
    )
    return dk.hex(), salt_hex


def verify_password(password: str, expected_hash: str, salt: str) -> bool:
    actual_hash, _ = hash_password(password, salt=salt)
    return hmac.compare_digest(actual_hash, expected_hash)


@contextmanager
def get_conn():
    with _DB_LOCK:
        conn = sqlite3.connect(str(_db_path()), timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


def init_db() -> None:
    """Create schema and idempotently seed default individual & business workspaces."""
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                active_workspace_id TEXT,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS workspaces (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('individual', 'business')),
                description TEXT NOT NULL DEFAULT '',
                model_policy_json TEXT NOT NULL,
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS members (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                user_id TEXT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT NOT NULL,
                UNIQUE(workspace_id, email),
                FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS custom_agents (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                name TEXT NOT NULL,
                purpose TEXT NOT NULL,
                instructions TEXT NOT NULL,
                model_policy TEXT NOT NULL DEFAULT 'auto',
                tools_json TEXT NOT NULL DEFAULT '[]',
                knowledge_enabled INTEGER NOT NULL DEFAULT 1,
                require_approval INTEGER NOT NULL DEFAULT 0,
                visibility TEXT NOT NULL DEFAULT 'workspace' CHECK(visibility IN ('private', 'workspace')),
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS knowledge_docs (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                title TEXT NOT NULL,
                source_type TEXT NOT NULL DEFAULT 'text',
                content TEXT NOT NULL,
                chunk_count INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'indexed',
                created_by TEXT NOT NULL,
                indexed_at TEXT NOT NULL,
                FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS knowledge_chunks (
                id TEXT PRIMARY KEY,
                doc_id TEXT NOT NULL,
                workspace_id TEXT NOT NULL,
                chunk_index INTEGER NOT NULL,
                text TEXT NOT NULL,
                FOREIGN KEY (doc_id) REFERENCES knowledge_docs(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS integrations (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                key TEXT NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('connected', 'revoked')),
                scopes_json TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT NOT NULL,
                UNIQUE(workspace_id, key),
                FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS missions (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                thread_id TEXT,
                title TEXT NOT NULL,
                objective TEXT NOT NULL,
                deliverable_type TEXT NOT NULL DEFAULT 'report',
                agent_ref TEXT NOT NULL DEFAULT 'auto',
                agent_name TEXT NOT NULL DEFAULT 'Auto Coordinator',
                workflow_id TEXT NOT NULL DEFAULT 'mission',
                status TEXT NOT NULL,
                plan_json TEXT NOT NULL DEFAULT '[]',
                steps_json TEXT NOT NULL DEFAULT '[]',
                sources_json TEXT NOT NULL DEFAULT '[]',
                verification_json TEXT NOT NULL DEFAULT '{}',
                pending_approval_json TEXT,
                output_text TEXT NOT NULL DEFAULT '',
                provider TEXT NOT NULL DEFAULT '',
                model TEXT NOT NULL DEFAULT '',
                est_tokens INTEGER NOT NULL DEFAULT 0,
                est_cost_usd REAL NOT NULL DEFAULT 0.0,
                duration_ms INTEGER NOT NULL DEFAULT 0,
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                actor TEXT NOT NULL,
                role TEXT NOT NULL,
                action TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                resource_id TEXT NOT NULL DEFAULT '',
                detail_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS workspace_memories (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                namespace TEXT NOT NULL DEFAULT 'email',
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS oauth_accounts (
                provider TEXT NOT NULL,
                provider_sub TEXT NOT NULL,
                user_id TEXT NOT NULL,
                provider_email TEXT NOT NULL,
                created_at TEXT NOT NULL,
                last_login_at TEXT NOT NULL,
                PRIMARY KEY (provider, provider_sub),
                UNIQUE (user_id, provider),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS oauth_states (
                state_hash TEXT PRIMARY KEY,
                nonce TEXT NOT NULL,
                code_verifier TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS oauth_pending_links (
                token_hash TEXT PRIMARY KEY,
                provider TEXT NOT NULL,
                provider_sub TEXT NOT NULL,
                provider_email TEXT NOT NULL,
                provider_name TEXT NOT NULL,
                target_user_id TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (target_user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS oauth_handoffs (
                token_hash TEXT PRIMARY KEY,
                session_token TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )

        # Idempotent default seed
        existing = conn.execute("SELECT COUNT(*) FROM workspaces").fetchone()[0]
        if existing == 0:
            now = _now()
            demo_user_id = "user-operator"
            operator_pw = os.getenv("KRICHVORA_OPERATOR_PASSWORD", "").strip() or secrets.token_urlsafe(32)
            pw_hash, salt = hash_password(operator_pw)
            conn.execute(
                "INSERT INTO users (id, email, name, password_hash, salt, created_at) VALUES (?,?,?,?,?,?)",
                (demo_user_id, "operator@krichvora.local", "Workspace Owner", pw_hash, salt, now),
            )

            default_policy = json.dumps(
                {
                    "primary_provider": "auto",
                    "primary_model": "",
                    "fallback_enabled": True,
                    "require_approval_for_external": True,
                }
            )

            # 1. Business Workspace (primary market)
            biz_id = "ws-business-default"
            conn.execute(
                "INSERT INTO workspaces (id, name, type, description, model_policy_json, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                (
                    biz_id,
                    "KRICHVORA Business Workspace",
                    "business",
                    "Shared team workspace with RBAC roles, knowledge policies, approvals, and audit records.",
                    default_policy,
                    demo_user_id,
                    now,
                ),
            )
            seed_members = [
                ("mem-biz-owner", biz_id, demo_user_id, "Workspace Owner", "operator@krichvora.local", "owner"),
                ("mem-biz-admin", biz_id, None, "Asha Nair", "admin@krichvora.local", "admin"),
                ("mem-biz-manager", biz_id, None, "Rohan Verma", "manager@krichvora.local", "manager"),
                ("mem-biz-member", biz_id, None, "Meera Rao", "member@krichvora.local", "member"),
                ("mem-biz-reviewer", biz_id, None, "Kabir Sen", "reviewer@krichvora.local", "reviewer"),
            ]
            for mid, wid, uid, name, email, role in seed_members:
                conn.execute(
                    "INSERT INTO members (id, workspace_id, user_id, name, email, role, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
                    (mid, wid, uid, name, email, role, "active", now),
                )
            _seed_integrations(conn, biz_id, now)

            # Seed sample business handbook (ONLY in business workspace to prove tenant isolation)
            handbook = (
                "# KRICHVORA Operating Handbook\n\n"
                "## Approval Policy\n"
                "All external emails, financial commitments, published social posts, and material record changes "
                "must pause for human review by a Manager, Administrator, Owner, or designated Reviewer.\n\n"
                "## Quality Standards\n"
                "Deliverables produced by KRICHVORA should cite verified sources, clearly distinguish completed actions "
                "from recommendations, and never claim zero errors or unrestricted autonomy.\n\n"
                "## Workspace Governance\n"
                "Each workspace isolates its knowledge documents, custom agents, integrations, and execution history. "
                "Data ingested into one workspace must never be retrieved inside another without explicit authorization.\n\n"
                "## Quarterly Priorities\n"
                "1. Deliver measurable time savings on repeatable research and client reporting workflows.\n"
                "2. Maintain full audit visibility across every mission, tool action, and approval decision.\n"
                "3. Keep model selection flexible so teams can adapt as provider pricing and capabilities evolve."
            )
            _insert_knowledge_doc(conn, biz_id, "KRICHVORA Operating Handbook", "markdown", handbook, "operator@krichvora.local", now)

            # Seed one sample custom agent in business workspace
            conn.execute(
                """INSERT INTO custom_agents
                   (id, workspace_id, name, purpose, instructions, model_policy, tools_json, knowledge_enabled, require_approval, visibility, created_by, created_at, updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    "agent-biz-brief",
                    biz_id,
                    "Executive Brief Analyst",
                    "Produces concise, citation-backed leadership briefs from approved workspace knowledge and web evidence.",
                    "Write clear, structured executive briefs with: 1) Summary, 2) Key Findings with inline citations, 3) Risks & Limitations, and 4) Recommended Next Actions. Be direct and avoid hype.",
                    "auto",
                    json.dumps(["knowledge_base", "web_search", "file_export"]),
                    1,
                    0,
                    "workspace",
                    "operator@krichvora.local",
                    now,
                    now,
                ),
            )

            # 2. Individual Workspace (secondary market)
            ind_id = "ws-personal-default"
            conn.execute(
                "INSERT INTO workspaces (id, name, type, description, model_policy_json, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                (
                    ind_id,
                    "Personal Workspace",
                    "individual",
                    "Private workspace for individual professionals—isolated agents, knowledge, and mission history.",
                    default_policy,
                    demo_user_id,
                    now,
                ),
            )
            conn.execute(
                "INSERT INTO members (id, workspace_id, user_id, name, email, role, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
                ("mem-ind-owner", ind_id, demo_user_id, "Workspace Owner", "operator@krichvora.local", "owner", "active", now),
            )
            _seed_integrations(conn, ind_id, now)

            log_audit_conn(
                conn,
                biz_id,
                "system",
                "owner",
                "workspace.initialized",
                "workspace",
                biz_id,
                {"note": "Seeded default business and individual workspaces with tenant isolation."},
                now,
            )

        # Rotate legacy default operator password if still present on an existing DB
        _LEGACY_OPERATOR_PW = "krichvora-local-operator"
        op_row = conn.execute(
            "SELECT id, password_hash, salt FROM users WHERE LOWER(email) = ?",
            ("operator@krichvora.local",),
        ).fetchone()
        if op_row and verify_password(_LEGACY_OPERATOR_PW, op_row["password_hash"], op_row["salt"]):
            env_pw = os.getenv("KRICHVORA_OPERATOR_PASSWORD", "").strip()
            replacement_pw = env_pw if (env_pw and env_pw != _LEGACY_OPERATOR_PW) else secrets.token_urlsafe(32)
            new_hash, new_salt = hash_password(replacement_pw)
            conn.execute(
                "UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
                (new_hash, new_salt, op_row["id"]),
            )
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (op_row["id"],))

        # Ensure any newly added integrations exist in pre-existing workspaces
        ws_rows = conn.execute("SELECT id FROM workspaces").fetchall()
        now = _now()
        for wr in ws_rows:
            _seed_integrations(conn, wr["id"], now)

    # Idempotently load Business SOPs & KRICHVORA Product Docs into the default Business Workspace
    if get_workspace("ws-business-default"):
        try:
            from knowledge_loader import load_pack_into_workspace

            load_pack_into_workspace("ws-business-default", pack="all", actor="system", role="owner")
        except Exception:
            pass


def _seed_integrations(conn: sqlite3.Connection, workspace_id: str, now: str) -> None:
    for item in INTEGRATION_CATALOG:
        conn.execute(
            """INSERT OR IGNORE INTO integrations
               (id, workspace_id, key, name, category, description, status, scopes_json, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                f"int-{uuid.uuid4().hex[:10]}",
                workspace_id,
                item["key"],
                item["name"],
                item["category"],
                item["description"],
                "connected",
                json.dumps(item["default_scopes"]),
                now,
            ),
        )


def _insert_knowledge_doc(
    conn: sqlite3.Connection,
    workspace_id: str,
    title: str,
    source_type: str,
    content: str,
    created_by: str,
    now: str,
) -> dict[str, Any]:
    doc_id = f"doc-{uuid.uuid4().hex[:10]}"
    chunks = chunk_text(content)
    conn.execute(
        """INSERT INTO knowledge_docs
           (id, workspace_id, title, source_type, content, chunk_count, status, created_by, indexed_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (doc_id, workspace_id, title, source_type, content, len(chunks), "indexed", created_by, now),
    )
    for idx, ch in enumerate(chunks):
        conn.execute(
            "INSERT INTO knowledge_chunks (id, doc_id, workspace_id, chunk_index, text) VALUES (?,?,?,?,?)",
            (f"chk-{uuid.uuid4().hex[:12]}", doc_id, workspace_id, idx, ch),
        )
    return {
        "id": doc_id,
        "workspace_id": workspace_id,
        "title": title,
        "source_type": source_type,
        "chunk_count": len(chunks),
        "status": "indexed",
        "created_by": created_by,
        "indexed_at": now,
    }


def log_audit_conn(
    conn: sqlite3.Connection,
    workspace_id: str,
    actor: str,
    role: str,
    action: str,
    resource_type: str,
    resource_id: str = "",
    detail: dict[str, Any] | None = None,
    created_at: str | None = None,
) -> None:
    conn.execute(
        """INSERT INTO audit_logs
           (id, workspace_id, actor, role, action, resource_type, resource_id, detail_json, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            f"aud-{uuid.uuid4().hex[:10]}",
            workspace_id,
            actor,
            role,
            action,
            resource_type,
            resource_id,
            json.dumps(detail or {}, default=str),
            created_at or _now(),
        ),
    )


def log_audit(
    workspace_id: str,
    actor: str,
    role: str,
    action: str,
    resource_type: str,
    resource_id: str = "",
    detail: dict[str, Any] | None = None,
) -> None:
    with get_conn() as conn:
        log_audit_conn(conn, workspace_id, actor, role, action, resource_type, resource_id, detail)


# ---------------------------------------------------------------------------
# Auth & Sessions
# ---------------------------------------------------------------------------

def register_user(email: str, name: str, password: str) -> dict[str, Any]:
    email_norm = email.strip().lower()
    if "@" not in email_norm or len(password) < 6:
        raise ValueError("Valid email and password (min 6 characters) are required.")
    now = _now()
    uid = f"user-{uuid.uuid4().hex[:10]}"
    pw_hash, salt = hash_password(password)
    with get_conn() as conn:
        exists = conn.execute("SELECT 1 FROM users WHERE email = ?", (email_norm,)).fetchone()
        if exists:
            raise ValueError("An account with this email already exists.")
        conn.execute(
            "INSERT INTO users (id, email, name, password_hash, salt, created_at) VALUES (?,?,?,?,?,?)",
            (uid, email_norm, name.strip() or email_norm.split("@")[0], pw_hash, salt, now),
        )
        # Auto-create a private individual workspace for the new user (FR-01)
        ws_id = f"ws-{uuid.uuid4().hex[:8]}"
        default_policy = json.dumps({"primary_provider": "auto", "primary_model": "", "fallback_enabled": True, "require_approval_for_external": True})
        conn.execute(
            "INSERT INTO workspaces (id, name, type, description, model_policy_json, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
            (ws_id, f"{name.strip() or email_norm.split('@')[0]}'s Workspace", "individual", "Private individual workspace.", default_policy, uid, now),
        )
        conn.execute(
            "INSERT INTO members (id, workspace_id, user_id, name, email, role, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (f"mem-{uuid.uuid4().hex[:10]}", ws_id, uid, name.strip() or email_norm, email_norm, "owner", "active", now),
        )
        _seed_integrations(conn, ws_id, now)
        token = secrets.token_urlsafe(32)
        expires = (datetime.now() + timedelta(days=7)).isoformat(timespec="seconds")
        conn.execute(
            "INSERT INTO sessions (token, user_id, active_workspace_id, expires_at, created_at) VALUES (?,?,?,?,?)",
            (token, uid, ws_id, expires, now),
        )
    return {"token": token, "user": {"id": uid, "email": email_norm, "name": name.strip()}, "active_workspace_id": ws_id}


def login_user(email: str, password: str) -> dict[str, Any]:
    email_norm = email.strip().lower()
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email_norm,)).fetchone()
        if not row or not row["password_hash"] or not row["salt"] or not verify_password(password, row["password_hash"], row["salt"]):
            raise ValueError("Invalid email or password.")
        ws_row = conn.execute(
            "SELECT workspace_id FROM members WHERE email = ? ORDER BY created_at ASC LIMIT 1",
            (email_norm,),
        ).fetchone()
        active_ws = ws_row["workspace_id"] if ws_row else "ws-business-default"
        token = secrets.token_urlsafe(32)
        expires = (datetime.now() + timedelta(days=7)).isoformat(timespec="seconds")
        conn.execute(
            "INSERT INTO sessions (token, user_id, active_workspace_id, expires_at, created_at) VALUES (?,?,?,?,?)",
            (token, row["id"], active_ws, expires, _now()),
        )
    return {
        "token": token,
        "user": {"id": row["id"], "email": row["email"], "name": row["name"]},
        "active_workspace_id": active_ws,
    }


def _sha256_hex(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _issue_session_conn(conn: sqlite3.Connection, user_id: str, user_email: str, user_name: str, preferred_ws: str = "") -> dict[str, Any]:
    active_ws = preferred_ws
    if not active_ws:
        ws_row = conn.execute(
            "SELECT workspace_id FROM members WHERE LOWER(email) = ? ORDER BY created_at ASC LIMIT 1",
            (user_email.lower().strip(),),
        ).fetchone()
        active_ws = ws_row["workspace_id"] if ws_row else ""
    now = _now()
    token = secrets.token_urlsafe(32)
    expires = (datetime.now() + timedelta(days=7)).isoformat(timespec="seconds")
    conn.execute(
        "INSERT INTO sessions (token, user_id, active_workspace_id, expires_at, created_at) VALUES (?,?,?,?,?)",
        (token, user_id, active_ws, expires, now),
    )
    return {
        "token": token,
        "user": {"id": user_id, "email": user_email, "name": user_name},
        "active_workspace_id": active_ws,
    }


def store_oauth_state(raw_state: str, nonce: str, code_verifier: str, ttl_seconds: int = 600) -> None:
    now = _now()
    expires = (datetime.now() + timedelta(seconds=ttl_seconds)).isoformat(timespec="seconds")
    state_hash = _sha256_hex(raw_state)
    with get_conn() as conn:
        conn.execute("DELETE FROM oauth_states WHERE expires_at <= ?", (now,))
        conn.execute(
            "INSERT INTO oauth_states (state_hash, nonce, code_verifier, expires_at, created_at) VALUES (?,?,?,?,?)",
            (state_hash, nonce, code_verifier, expires, now),
        )


def consume_oauth_state(raw_state: str) -> dict[str, str] | None:
    if not raw_state:
        return None
    now = _now()
    state_hash = _sha256_hex(raw_state)
    with get_conn() as conn:
        conn.execute("DELETE FROM oauth_states WHERE expires_at <= ?", (now,))
        row = conn.execute(
            "SELECT nonce, code_verifier, expires_at FROM oauth_states WHERE state_hash = ?",
            (state_hash,),
        ).fetchone()
        if not row:
            return None
        conn.execute("DELETE FROM oauth_states WHERE state_hash = ?", (state_hash,))
        if row["expires_at"] <= now:
            return None
        return {"nonce": row["nonce"], "code_verifier": row["code_verifier"]}


def create_oauth_handoff(session_token: str, ttl_seconds: int = 60) -> str:
    raw = secrets.token_urlsafe(32)
    now = _now()
    expires = (datetime.now() + timedelta(seconds=ttl_seconds)).isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute("DELETE FROM oauth_handoffs WHERE expires_at <= ?", (now,))
        conn.execute(
            "INSERT INTO oauth_handoffs (token_hash, session_token, expires_at, created_at) VALUES (?,?,?,?)",
            (_sha256_hex(raw), session_token, expires, now),
        )
    return raw


def consume_oauth_handoff(raw_token: str | None) -> dict[str, Any] | None:
    if not raw_token:
        return None
    now = _now()
    token_hash = _sha256_hex(raw_token)
    with get_conn() as conn:
        conn.execute("DELETE FROM oauth_handoffs WHERE expires_at <= ?", (now,))
        row = conn.execute(
            "SELECT session_token, expires_at FROM oauth_handoffs WHERE token_hash = ?",
            (token_hash,),
        ).fetchone()
        if not row:
            return None
        conn.execute("DELETE FROM oauth_handoffs WHERE token_hash = ?", (token_hash,))
        if row["expires_at"] <= now:
            return None
        sess = conn.execute(
            """SELECT s.token, s.active_workspace_id, s.expires_at, u.id, u.email, u.name
               FROM sessions s JOIN users u ON s.user_id = u.id WHERE s.token = ?""",
            (row["session_token"],),
        ).fetchone()
        if not sess or sess["expires_at"] <= now:
            return None
        return {
            "token": sess["token"],
            "user": {"id": sess["id"], "email": sess["email"], "name": sess["name"]},
            "active_workspace_id": sess["active_workspace_id"],
        }


def resolve_google_identity(sub: str, email: str, name: str) -> dict[str, Any]:
    """Identify user strictly by Google 'sub'; never auto-link existing email accounts.

    Returns:
      - {"status": "authenticated", "session": {...}, "is_new": bool}
      - {"status": "link_required", "link_token": str, "email": str, "name": str}
    """
    sub_clean = (sub or "").strip()
    email_norm = (email or "").strip().lower()
    display_name = (name or "").strip() or (email_norm.split("@")[0] if "@" in email_norm else "User")
    if not sub_clean or "@" not in email_norm:
        raise ValueError("Invalid Google identity claims.")

    now = _now()
    with get_conn() as conn:
        conn.execute("DELETE FROM oauth_pending_links WHERE expires_at <= ?", (now,))

        # 1. Returning Google user: look up SOLELY by (provider='google', provider_sub)
        linked = conn.execute(
            """SELECT u.id, u.email, u.name
               FROM oauth_accounts oa JOIN users u ON oa.user_id = u.id
               WHERE oa.provider = 'google' AND oa.provider_sub = ?""",
            (sub_clean,),
        ).fetchone()
        if linked:
            conn.execute(
                "UPDATE oauth_accounts SET provider_email = ?, last_login_at = ? WHERE provider = 'google' AND provider_sub = ?",
                (email_norm, now, sub_clean),
            )
            sess = _issue_session_conn(conn, linked["id"], linked["email"], linked["name"])
            return {"status": "authenticated", "session": sess, "is_new": False}

        # 2. Existing local account with same email: NEVER auto-link! Require confirmation.
        existing_user = conn.execute(
            "SELECT id, email, name FROM users WHERE LOWER(email) = ?",
            (email_norm,),
        ).fetchone()
        if existing_user:
            raw_link = secrets.token_urlsafe(32)
            expires = (datetime.now() + timedelta(seconds=600)).isoformat(timespec="seconds")
            conn.execute(
                """INSERT INTO oauth_pending_links
                   (token_hash, provider, provider_sub, provider_email, provider_name, target_user_id, expires_at, created_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (_sha256_hex(raw_link), "google", sub_clean, email_norm, display_name, existing_user["id"], expires, now),
            )
            return {"status": "link_required", "link_token": raw_link, "email": existing_user["email"], "name": display_name}

        # 3. Brand-new Google user: create user (no password) + private individual workspace
        uid = f"user-{uuid.uuid4().hex[:10]}"
        conn.execute(
            "INSERT INTO users (id, email, name, password_hash, salt, created_at) VALUES (?,?,?,?,?,?)",
            (uid, email_norm, display_name, "", "", now),
        )
        conn.execute(
            "INSERT INTO oauth_accounts (provider, provider_sub, user_id, provider_email, created_at, last_login_at) VALUES (?,?,?,?,?,?)",
            ("google", sub_clean, uid, email_norm, now, now),
        )
        ws_id = f"ws-{uuid.uuid4().hex[:8]}"
        default_policy = json.dumps({"primary_provider": "auto", "primary_model": "", "fallback_enabled": True, "require_approval_for_external": True})
        conn.execute(
            "INSERT INTO workspaces (id, name, type, description, model_policy_json, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
            (ws_id, f"{display_name}'s Workspace", "individual", "Private individual workspace.", default_policy, uid, now),
        )
        conn.execute(
            "INSERT INTO members (id, workspace_id, user_id, name, email, role, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (f"mem-{uuid.uuid4().hex[:10]}", ws_id, uid, display_name, email_norm, "owner", "active", now),
        )
        _seed_integrations(conn, ws_id, now)
        log_audit_conn(
            conn,
            ws_id,
            email_norm,
            "owner",
            "workspace.initialized",
            "workspace",
            ws_id,
            {"provider": "google"},
            now,
        )
        sess = _issue_session_conn(conn, uid, email_norm, display_name, preferred_ws=ws_id)
        return {"status": "authenticated", "session": sess, "is_new": True}


def get_pending_google_link(raw_token: str | None) -> dict[str, Any] | None:
    if not raw_token:
        return None
    now = _now()
    with get_conn() as conn:
        conn.execute("DELETE FROM oauth_pending_links WHERE expires_at <= ?", (now,))
        row = conn.execute(
            "SELECT provider_email, provider_name, expires_at FROM oauth_pending_links WHERE token_hash = ? AND provider = 'google'",
            (_sha256_hex(raw_token),),
        ).fetchone()
        if not row or row["expires_at"] <= now:
            return None
        return {"pending": True, "email": row["provider_email"], "name": row["provider_name"], "expires_at": row["expires_at"]}


def cancel_pending_google_link(raw_token: str | None) -> bool:
    if not raw_token:
        return False
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM oauth_pending_links WHERE token_hash = ?", (_sha256_hex(raw_token),))
        return cur.rowcount > 0


def confirm_google_link(raw_token: str | None, password: str) -> dict[str, Any]:
    """Verify existing account password, link Google 'sub', delete pending link, and issue session."""
    if not raw_token:
        raise ValueError("No pending Google account link found.")
    now = _now()
    token_hash = _sha256_hex(raw_token)
    with get_conn() as conn:
        conn.execute("DELETE FROM oauth_pending_links WHERE expires_at <= ?", (now,))
        link_row = conn.execute(
            "SELECT * FROM oauth_pending_links WHERE token_hash = ? AND provider = 'google'",
            (token_hash,),
        ).fetchone()
        if not link_row or link_row["expires_at"] <= now:
            raise ValueError("This link request expired. Please start Sign in with Google again.")

        user = conn.execute("SELECT * FROM users WHERE id = ?", (link_row["target_user_id"],)).fetchone()
        if not user or not user["password_hash"] or not user["salt"]:
            raise ValueError("Cannot verify this account with a password.")
        if not verify_password(password, user["password_hash"], user["salt"]):
            raise PermissionError("Incorrect password.")

        # Prevent stealing a Google sub already linked to another user
        already_sub = conn.execute(
            "SELECT user_id FROM oauth_accounts WHERE provider = 'google' AND provider_sub = ?",
            (link_row["provider_sub"],),
        ).fetchone()
        if already_sub and already_sub["user_id"] != user["id"]:
            conn.execute("DELETE FROM oauth_pending_links WHERE token_hash = ?", (token_hash,))
            raise ValueError("This Google account is already linked to a different user.")

        already_user = conn.execute(
            "SELECT provider_sub FROM oauth_accounts WHERE user_id = ? AND provider = 'google'",
            (user["id"],),
        ).fetchone()
        if already_user and already_user["provider_sub"] != link_row["provider_sub"]:
            conn.execute("DELETE FROM oauth_pending_links WHERE token_hash = ?", (token_hash,))
            raise ValueError("This account is already linked to a different Google account.")

        conn.execute(
            """INSERT OR REPLACE INTO oauth_accounts
               (provider, provider_sub, user_id, provider_email, created_at, last_login_at)
               VALUES ('google', ?, ?, ?, ?, ?)""",
            (link_row["provider_sub"], user["id"], link_row["provider_email"], now, now),
        )
        conn.execute("DELETE FROM oauth_pending_links WHERE token_hash = ?", (token_hash,))
        return _issue_session_conn(conn, user["id"], user["email"], user["name"])


def revoke_session(token: str | None) -> bool:
    """Delete a session token (logout)."""
    if not token:
        return False
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        return cur.rowcount > 0


def auth_required() -> bool:
    """Strict authentication enabled by default (opt out only with KRICHVORA_AUTH_REQUIRED=false)."""
    return os.getenv("KRICHVORA_AUTH_REQUIRED", "true").strip().lower() not in ("0", "false", "no")


def resolve_session(token: str | None) -> dict[str, Any]:
    """Return authenticated user if valid session token.

    When KRICHVORA_AUTH_REQUIRED=true, unauthenticated or expired requests return
    authenticated=False with user=None so protected routes enforce HTTP 401.
    Otherwise falls back to the local operator account for single-user dev.
    """
    if token:
        with get_conn() as conn:
            row = conn.execute(
                """SELECT s.token, s.active_workspace_id, s.expires_at, u.id, u.email, u.name
                   FROM sessions s JOIN users u ON s.user_id = u.id WHERE s.token = ?""",
                (token,),
            ).fetchone()
            if row and row["expires_at"] > _now():
                return {
                    "authenticated": True,
                    "user": {"id": row["id"], "email": row["email"], "name": row["name"]},
                    "active_workspace_id": row["active_workspace_id"],
                }
    if auth_required():
        return {"authenticated": False, "user": None, "active_workspace_id": None}
    return {
        "authenticated": False,
        "user": {"id": "user-operator", "email": "operator@krichvora.local", "name": "Workspace Owner"},
        "active_workspace_id": "ws-business-default",
    }


# ---------------------------------------------------------------------------
# Workspaces & Members (FR-01, FR-02, FR-17)
# ---------------------------------------------------------------------------

def list_workspaces(user_email: str | None = None) -> list[dict[str, Any]]:
    """Return only workspaces the given user is explicitly a member of."""
    if not user_email:
        return []
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT w.*, m.role AS my_role FROM workspaces w
               JOIN members m ON w.id = m.workspace_id
               WHERE LOWER(m.email) = ? ORDER BY w.created_at ASC""",
            (user_email.lower().strip(),),
        ).fetchall()
        result = []
        for r in rows:
            counts = {
                "members": conn.execute("SELECT COUNT(*) FROM members WHERE workspace_id = ?", (r["id"],)).fetchone()[0],
                "agents": conn.execute("SELECT COUNT(*) FROM custom_agents WHERE workspace_id = ?", (r["id"],)).fetchone()[0],
                "docs": conn.execute("SELECT COUNT(*) FROM knowledge_docs WHERE workspace_id = ?", (r["id"],)).fetchone()[0],
                "missions": conn.execute("SELECT COUNT(*) FROM missions WHERE workspace_id = ?", (r["id"],)).fetchone()[0],
            }
            result.append(
                {
                    "id": r["id"],
                    "name": r["name"],
                    "type": r["type"],
                    "description": r["description"],
                    "model_policy": json.loads(r["model_policy_json"]),
                    "my_role": r["my_role"],
                    "counts": counts,
                    "created_at": r["created_at"],
                }
            )
        return result


def get_workspace(workspace_id: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        r = conn.execute("SELECT * FROM workspaces WHERE id = ?", (workspace_id,)).fetchone()
        if not r:
            return None
        return {
            "id": r["id"],
            "name": r["name"],
            "type": r["type"],
            "description": r["description"],
            "model_policy": json.loads(r["model_policy_json"]),
            "created_by": r["created_by"],
            "created_at": r["created_at"],
        }


def create_workspace(name: str, ws_type: str, description: str, owner_email: str, owner_name: str, user_id: str) -> dict[str, Any]:
    if ws_type not in ("individual", "business"):
        raise ValueError("Workspace type must be 'individual' or 'business'.")
    ws_id = f"ws-{uuid.uuid4().hex[:8]}"
    now = _now()
    policy = {"primary_provider": "auto", "primary_model": "", "fallback_enabled": True, "require_approval_for_external": True}
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO workspaces (id, name, type, description, model_policy_json, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
            (ws_id, name.strip(), ws_type, description.strip(), json.dumps(policy), user_id, now),
        )
        conn.execute(
            "INSERT INTO members (id, workspace_id, user_id, name, email, role, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (f"mem-{uuid.uuid4().hex[:10]}", ws_id, user_id, owner_name, owner_email.lower(), "owner", "active", now),
        )
        _seed_integrations(conn, ws_id, now)
        log_audit_conn(conn, ws_id, owner_email, "owner", "workspace.created", "workspace", ws_id, {"name": name, "type": ws_type}, now)
    return get_workspace(ws_id) or {}


def update_model_policy(workspace_id: str, policy: dict[str, Any], actor: str, role: str) -> dict[str, Any]:
    allowed = {
        "primary_provider": str(policy.get("primary_provider", "auto")).lower().strip() or "auto",
        "primary_model": str(policy.get("primary_model", "")).strip(),
        "fallback_enabled": bool(policy.get("fallback_enabled", True)),
        "require_approval_for_external": bool(policy.get("require_approval_for_external", True)),
    }
    with get_conn() as conn:
        conn.execute(
            "UPDATE workspaces SET model_policy_json = ? WHERE id = ?",
            (json.dumps(allowed), workspace_id),
        )
        log_audit_conn(conn, workspace_id, actor, role, "policy.updated", "workspace", workspace_id, allowed)
    return allowed


def list_members(workspace_id: str) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, workspace_id, name, email, role, status, created_at FROM members WHERE workspace_id = ? ORDER BY created_at ASC",
            (workspace_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def add_member(workspace_id: str, name: str, email: str, role: str, actor: str, actor_role: str) -> dict[str, Any]:
    role_norm = role.lower().strip()
    if not is_valid_role(role_norm):
        raise ValueError(f"Invalid role: {role}")
    email_norm = email.strip().lower()
    if "@" not in email_norm:
        raise ValueError("Valid email address is required.")
    mid = f"mem-{uuid.uuid4().hex[:10]}"
    now = _now()
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO members (id, workspace_id, user_id, name, email, role, status, created_at)
               VALUES (?,?,?,?,?,?,?,?)
               ON CONFLICT(workspace_id, email) DO UPDATE SET name=excluded.name, role=excluded.role""",
            (mid, workspace_id, None, name.strip() or email_norm.split("@")[0], email_norm, role_norm, "active", now),
        )
        log_audit_conn(conn, workspace_id, actor, actor_role, "member.upserted", "member", email_norm, {"role": role_norm}, now)
        row = conn.execute("SELECT id, workspace_id, name, email, role, status, created_at FROM members WHERE workspace_id = ? AND email = ?", (workspace_id, email_norm)).fetchone()
        return dict(row)


def update_member_role(workspace_id: str, member_id: str, new_role: str, actor: str, actor_role: str) -> dict[str, Any]:
    role_norm = new_role.lower().strip()
    if not is_valid_role(role_norm):
        raise ValueError(f"Invalid role: {new_role}")
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE members SET role = ? WHERE id = ? AND workspace_id = ?",
            (role_norm, member_id, workspace_id),
        )
        if cur.rowcount == 0:
            raise ValueError("Member not found in this workspace.")
        log_audit_conn(conn, workspace_id, actor, actor_role, "member.role_updated", "member", member_id, {"role": role_norm})
        row = conn.execute("SELECT id, workspace_id, name, email, role, status, created_at FROM members WHERE id = ?", (member_id,)).fetchone()
        return dict(row)


def remove_member(workspace_id: str, member_id: str, actor: str, actor_role: str) -> None:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM members WHERE id = ? AND workspace_id = ?", (member_id, workspace_id))
        if cur.rowcount == 0:
            raise ValueError("Member not found in this workspace.")
        log_audit_conn(conn, workspace_id, actor, actor_role, "member.removed", "member", member_id, {})


# ---------------------------------------------------------------------------
# Custom Agents (FR-07, FR-08, FR-18)
# ---------------------------------------------------------------------------

def list_custom_agents(workspace_id: str) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM custom_agents WHERE workspace_id = ? ORDER BY updated_at DESC",
            (workspace_id,),
        ).fetchall()
        return [_row_to_agent(r) for r in rows]


def get_custom_agent(workspace_id: str, agent_id: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        r = conn.execute(
            "SELECT * FROM custom_agents WHERE id = ? AND workspace_id = ?",
            (agent_id, workspace_id),
        ).fetchone()
        return _row_to_agent(r) if r else None


def _row_to_agent(r: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": r["id"],
        "workspace_id": r["workspace_id"],
        "name": r["name"],
        "purpose": r["purpose"],
        "instructions": r["instructions"],
        "model_policy": r["model_policy"],
        "tools": json.loads(r["tools_json"] or "[]"),
        "knowledge_enabled": bool(r["knowledge_enabled"]),
        "require_approval": bool(r["require_approval"]),
        "visibility": r["visibility"],
        "created_by": r["created_by"],
        "created_at": r["created_at"],
        "updated_at": r["updated_at"],
        "source": "custom",
    }


def create_custom_agent(workspace_id: str, payload: dict[str, Any], actor: str, role: str) -> dict[str, Any]:
    name = str(payload.get("name", "")).strip()
    purpose = str(payload.get("purpose", "")).strip()
    instructions = str(payload.get("instructions", "")).strip()
    if not name or not instructions:
        raise ValueError("Agent name and instructions are required.")
    visibility = "workspace" if payload.get("visibility") == "workspace" else "private"
    aid = f"agent-{uuid.uuid4().hex[:10]}"
    now = _now()
    tools = [str(t) for t in (payload.get("tools") or [])]
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO custom_agents
               (id, workspace_id, name, purpose, instructions, model_policy, tools_json, knowledge_enabled, require_approval, visibility, created_by, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                aid,
                workspace_id,
                name,
                purpose or name,
                instructions,
                str(payload.get("model_policy") or "auto"),
                json.dumps(tools),
                1 if payload.get("knowledge_enabled", True) else 0,
                1 if payload.get("require_approval", False) else 0,
                visibility,
                actor,
                now,
                now,
            ),
        )
        log_audit_conn(conn, workspace_id, actor, role, "agent.created", "agent", aid, {"name": name, "visibility": visibility}, now)
    return get_custom_agent(workspace_id, aid) or {}


def delete_custom_agent(workspace_id: str, agent_id: str, actor: str, role: str) -> None:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM custom_agents WHERE id = ? AND workspace_id = ?", (agent_id, workspace_id))
        if cur.rowcount == 0:
            raise ValueError("Agent not found in this workspace.")
        log_audit_conn(conn, workspace_id, actor, role, "agent.deleted", "agent", agent_id, {})


# ---------------------------------------------------------------------------
# Knowledge Base (FR-10, FR-11, FR-18 — strict workspace_id isolation)
# ---------------------------------------------------------------------------

def list_knowledge_docs(workspace_id: str) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT id, workspace_id, title, source_type, chunk_count, status, created_by, indexed_at,
                      substr(content, 1, 200) AS preview
               FROM knowledge_docs WHERE workspace_id = ? ORDER BY indexed_at DESC""",
            (workspace_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def add_knowledge_doc(
    workspace_id: str,
    title: str,
    content: str,
    source_type: str,
    actor: str,
    role: str,
) -> dict[str, Any]:
    clean_title = title.strip()
    clean_content = content.strip()
    if not clean_title or not clean_content:
        raise ValueError("Document title and content are required.")
    now = _now()
    with get_conn() as conn:
        doc = _insert_knowledge_doc(conn, workspace_id, clean_title, source_type or "text", clean_content, actor, now)
        log_audit_conn(conn, workspace_id, actor, role, "knowledge.indexed", "knowledge_doc", doc["id"], {"title": clean_title, "chunks": doc["chunk_count"]}, now)
        return doc


def delete_knowledge_doc(workspace_id: str, doc_id: str, actor: str, role: str) -> None:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM knowledge_docs WHERE id = ? AND workspace_id = ?", (doc_id, workspace_id))
        if cur.rowcount == 0:
            raise ValueError("Document not found in this workspace.")
        log_audit_conn(conn, workspace_id, actor, role, "knowledge.deleted", "knowledge_doc", doc_id, {})


def search_workspace_knowledge(workspace_id: str, query: str, top_k: int = 4) -> list[dict[str, Any]]:
    """Retrieve relevant chunks strictly within workspace_id."""
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT c.id, c.doc_id, c.chunk_index, c.text, d.title, d.source_type, d.indexed_at
               FROM knowledge_chunks c
               JOIN knowledge_docs d ON c.doc_id = d.id
               WHERE c.workspace_id = ? AND d.workspace_id = ?""",
            (workspace_id, workspace_id),
        ).fetchall()
        chunks = [dict(r) for r in rows]
    return rank_chunks(query, chunks, top_k=top_k)


# ---------------------------------------------------------------------------
# Integrations & Tool Authorization (FR-09, FR-20)
# ---------------------------------------------------------------------------

def list_integrations(workspace_id: str) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM integrations WHERE workspace_id = ? ORDER BY category ASC, name ASC",
            (workspace_id,),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "workspace_id": r["workspace_id"],
                "key": r["key"],
                "name": r["name"],
                "category": r["category"],
                "description": r["description"],
                "status": r["status"],
                "scopes": json.loads(r["scopes_json"] or "[]"),
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]


def set_integration_status(workspace_id: str, key: str, status: str, actor: str, role: str) -> dict[str, Any]:
    if status not in ("connected", "revoked"):
        raise ValueError("Status must be 'connected' or 'revoked'.")
    now = _now()
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE integrations SET status = ?, updated_at = ? WHERE workspace_id = ? AND key = ?",
            (status, now, workspace_id, key),
        )
        if cur.rowcount == 0:
            raise ValueError(f"Integration '{key}' not found in this workspace.")
        log_audit_conn(conn, workspace_id, actor, role, f"integration.{status}", "integration", key, {}, now)
        row = conn.execute("SELECT * FROM integrations WHERE workspace_id = ? AND key = ?", (workspace_id, key)).fetchone()
        return {
            "id": row["id"],
            "workspace_id": row["workspace_id"],
            "key": row["key"],
            "name": row["name"],
            "category": row["category"],
            "description": row["description"],
            "status": row["status"],
            "scopes": json.loads(row["scopes_json"] or "[]"),
            "updated_at": row["updated_at"],
        }


def is_integration_connected(workspace_id: str, key: str) -> bool:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT status FROM integrations WHERE workspace_id = ? AND key = ?",
            (workspace_id, key),
        ).fetchone()
        return bool(row and row["status"] == "connected")


# ---------------------------------------------------------------------------
# Missions (FR-03..FR-16, FR-21, FR-22)
# ---------------------------------------------------------------------------

def save_mission(record: dict[str, Any]) -> dict[str, Any]:
    now = _now()
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO missions
               (id, workspace_id, thread_id, title, objective, deliverable_type, agent_ref, agent_name,
                workflow_id, status, plan_json, steps_json, sources_json, verification_json,
                pending_approval_json, output_text, provider, model, est_tokens, est_cost_usd,
                duration_ms, created_by, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(id) DO UPDATE SET
                 agent_name=excluded.agent_name,
                 workflow_id=excluded.workflow_id,
                 status=excluded.status,
                 plan_json=excluded.plan_json,
                 steps_json=excluded.steps_json,
                 sources_json=excluded.sources_json,
                 verification_json=excluded.verification_json,
                 pending_approval_json=excluded.pending_approval_json,
                 output_text=excluded.output_text,
                 provider=excluded.provider,
                 model=excluded.model,
                 est_tokens=excluded.est_tokens,
                 est_cost_usd=excluded.est_cost_usd,
                 duration_ms=excluded.duration_ms,
                 updated_at=excluded.updated_at""",
            (
                record["id"],
                record["workspace_id"],
                record.get("thread_id"),
                record.get("title", record["objective"][:64]),
                record["objective"],
                record.get("deliverable_type", "report"),
                record.get("agent_ref", "auto"),
                record.get("agent_name", "Auto Coordinator"),
                record.get("workflow_id", "mission"),
                record.get("status", "created"),
                json.dumps(record.get("plan", []), default=str),
                json.dumps(record.get("steps", []), default=str),
                json.dumps(record.get("sources", []), default=str),
                json.dumps(record.get("verification", {}), default=str),
                json.dumps(record["pending_approval"], default=str) if record.get("pending_approval") else None,
                record.get("output_text", ""),
                record.get("provider", ""),
                record.get("model", ""),
                int(record.get("est_tokens", 0)),
                float(record.get("est_cost_usd", 0.0)),
                int(record.get("duration_ms", 0)),
                record.get("created_by", "operator@krichvora.local"),
                record.get("created_at", now),
                now,
            ),
        )
    return get_mission(record["workspace_id"], record["id"]) or record


def _row_to_mission(r: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": r["id"],
        "workspace_id": r["workspace_id"],
        "thread_id": r["thread_id"],
        "title": r["title"],
        "objective": r["objective"],
        "deliverable_type": r["deliverable_type"],
        "agent_ref": r["agent_ref"],
        "agent_name": r["agent_name"],
        "workflow_id": r["workflow_id"],
        "status": r["status"],
        "plan": json.loads(r["plan_json"] or "[]"),
        "steps": json.loads(r["steps_json"] or "[]"),
        "sources": json.loads(r["sources_json"] or "[]"),
        "verification": json.loads(r["verification_json"] or "{}"),
        "pending_approval": json.loads(r["pending_approval_json"]) if r["pending_approval_json"] else None,
        "output_text": r["output_text"],
        "provider": r["provider"],
        "model": r["model"],
        "est_tokens": r["est_tokens"],
        "est_cost_usd": r["est_cost_usd"],
        "duration_ms": r["duration_ms"],
        "created_by": r["created_by"],
        "created_at": r["created_at"],
        "updated_at": r["updated_at"],
    }


def list_missions(workspace_id: str, limit: int = 30) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM missions WHERE workspace_id = ? ORDER BY updated_at DESC LIMIT ?",
            (workspace_id, limit),
        ).fetchall()
        return [_row_to_mission(r) for r in rows]


def get_mission(workspace_id: str, mission_id: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        r = conn.execute(
            "SELECT * FROM missions WHERE id = ? AND workspace_id = ?",
            (mission_id, workspace_id),
        ).fetchone()
        return _row_to_mission(r) if r else None


# ---------------------------------------------------------------------------
# Audit & Analytics (FR-19, FR-21)
# ---------------------------------------------------------------------------

def list_audit_logs(workspace_id: str, limit: int = 60) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM audit_logs WHERE workspace_id = ? ORDER BY created_at DESC LIMIT ?",
            (workspace_id, limit),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "workspace_id": r["workspace_id"],
                "actor": r["actor"],
                "role": r["role"],
                "action": r["action"],
                "resource_type": r["resource_type"],
                "resource_id": r["resource_id"],
                "detail": json.loads(r["detail_json"] or "{}"),
                "created_at": r["created_at"],
            }
            for r in rows
        ]


def get_workspace_analytics(workspace_id: str) -> dict[str, Any]:
    with get_conn() as conn:
        total_missions = conn.execute("SELECT COUNT(*) FROM missions WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
        completed = conn.execute("SELECT COUNT(*) FROM missions WHERE workspace_id = ? AND status = 'completed'", (workspace_id,)).fetchone()[0]
        awaiting = conn.execute("SELECT COUNT(*) FROM missions WHERE workspace_id = ? AND status = 'awaiting_approval'", (workspace_id,)).fetchone()[0]
        failed = conn.execute("SELECT COUNT(*) FROM missions WHERE workspace_id = ? AND status = 'failed'", (workspace_id,)).fetchone()[0]
        tokens = conn.execute("SELECT COALESCE(SUM(est_tokens), 0) FROM missions WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
        cost = conn.execute("SELECT COALESCE(SUM(est_cost_usd), 0.0) FROM missions WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
        avg_ms = conn.execute("SELECT COALESCE(AVG(duration_ms), 0) FROM missions WHERE workspace_id = ? AND duration_ms > 0", (workspace_id,)).fetchone()[0]
        docs = conn.execute("SELECT COUNT(*) FROM knowledge_docs WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
        custom_agents = conn.execute("SELECT COUNT(*) FROM custom_agents WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
        connected_ints = conn.execute("SELECT COUNT(*) FROM integrations WHERE workspace_id = ? AND status = 'connected'", (workspace_id,)).fetchone()[0]
        total_ints = conn.execute("SELECT COUNT(*) FROM integrations WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
        members = conn.execute("SELECT COUNT(*) FROM members WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
    return {
        "total_missions": total_missions,
        "completed_missions": completed,
        "awaiting_approval": awaiting,
        "failed_missions": failed,
        "est_tokens": int(tokens),
        "est_cost_usd": round(float(cost), 5),
        "avg_duration_ms": int(avg_ms),
        "knowledge_docs": docs,
        "custom_agents": custom_agents,
        "connected_integrations": connected_ints,
        "total_integrations": total_ints,
        "members": members,
    }


# ---------------------------------------------------------------------------
# Workspace-Scoped Memory (email / agent notes isolated per workspace_id)
# ---------------------------------------------------------------------------

def list_workspace_memories(workspace_id: str, namespace: str = "email", limit: int = 25) -> list[str]:
    """Return memory entries strictly scoped to `workspace_id` and `namespace`."""
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT content FROM workspace_memories
               WHERE workspace_id = ? AND namespace = ?
               ORDER BY rowid DESC LIMIT ?""",
            (workspace_id, namespace, limit),
        ).fetchall()
        return [str(r["content"]) for r in reversed(rows)]


def append_workspace_memory(workspace_id: str, content: str, namespace: str = "email", keep_last: int = 25) -> None:
    """Append a memory entry strictly scoped to `workspace_id` and trim oldest beyond `keep_last`."""
    clean = (content or "").strip()
    if not clean:
        return
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO workspace_memories (id, workspace_id, namespace, content, created_at) VALUES (?,?,?,?,?)",
            (f"wmem-{uuid.uuid4().hex[:12]}", workspace_id, namespace, clean, _now()),
        )
        conn.execute(
            """DELETE FROM workspace_memories
               WHERE workspace_id = ? AND namespace = ?
                 AND rowid NOT IN (
                     SELECT rowid FROM workspace_memories
                     WHERE workspace_id = ? AND namespace = ?
                     ORDER BY rowid DESC LIMIT ?
                 )""",
            (workspace_id, namespace, workspace_id, namespace, keep_last),
        )


# Initialize on import so schema and defaults always exist
init_db()
