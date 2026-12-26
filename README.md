# KRICHVORA — AI Workforce Platform

KRICHVORA is a multi-workspace AI workforce web application built on **Starlette**, **SQLite**, and **LangGraph**. Describe a goal in plain English, let specialized AI agents pull approved workspace context and free public sources, pause sensitive steps for human approval, and export finished results as Markdown, plain text, or JSON.

- **Free-first AI routing:** Google Gemini free tier, Groq free tier, OpenRouter `:free` models, or local Ollama (optional OpenAI/Anthropic keys also supported).
- **Zero-key public retrieval:** DuckDuckGo + Wikipedia web search, arXiv, OpenAlex, Europe PMC, Hacker News, RSS/Atom feeds (SSRF-guarded), World Bank Open Data, and SEC EDGAR.
- **No ads, no tracking scripts:** The app stores only functional session/workspace keys in `localStorage` (`kv_token`, `kv_ws`).

---

## Features

| Area | Route / View | What It Provides |
|---|---|---|
| **Access & Workspaces** | Sign in / Register gate | Authentication required by default (`401` without valid Bearer token), `scrypt` password hashing, failed-login rate limiting (`429` + `Retry-After`), server-side logout revocation, private Personal & Business workspaces |
| **Overview** | `#overview` | Runtime status, workspace KPIs, quick mission launch, and clickable tool directory |
| **Mission Engine** | `#missions` | 9-stage SSE pipeline (*Input → Intent → Plan → Agent/Model → Execution → Verification → Human Approval → Delivery → Record*), Approve / Edit & Approve / Reject gates with SHA-256 payload integrity check, cancel, history, and `.md` / `.txt` / `.json` export |
| **Workforce Studio** | `#studio` | Live streaming interface for 6 LangGraph workflows: *Customer Ops*, *Research & Synthesis*, *Strategy & Content*, *Executive Inbox* (drafts only — no automatic email sending), *Verified Q&A*, and *General Assistant*, with workspace-scoped threads and HITL resume |
| **Agents & Registry** | `#agents` | 6 ready-made agents, 10 registered execution graphs from `langgraph.json`, and a Custom Agent Builder (`private` or `workspace` visibility) |
| **Knowledge & Search** | `#knowledge` | Workspace-isolated document upload/paste/search, starter knowledge packs, free web search, arXiv/OpenAlex paper search, and live public feeds |
| **Memory** | `#memory` | Workspace-isolated persistent memory snapshots (inbox notes, customer profiles, strategy context) with raw JSON toggle |
| **Market Validation** | `#validation` | Customer discovery workbench: interview log (consent-tracked, honest `0 / 20` start), H1–H5 hypotheses, weighted opportunity scoring, pilot tracker, checklist, and report export |
| **Control Center** | `#control` | Usage KPIs, revocable tool integrations (revoked tools return `403`), model & oversight policy, RBAC team roles (`owner`, `admin`, `manager`, `member`, `reviewer`), audit log, and evaluation suite |
| **Brand System & Guide** | `#brand` / `? Guide` | SVG logo marks and wordmark (`/brand/*`), plus a right-side Tool Guide drawer closed by default |
| **Public Pages (No Login)** | `/about`, `/privacy`, `/terms`, `/contact` | Ad-free informational and legal pages linked in the footer. Drafts mark items needing owner confirmation with `Needs review`. |

---

## Project Layout

```text
app.py                  # Starlette server, routes, security headers, failed-login rate limiter
app_ui.py               # Single-sidebar multi-view web console (HTML/CSS/JS)
public_pages.py         # Unauthenticated /about, /privacy, /terms, /contact pages
platform_db.py          # SQLite persistence, scrypt auth, sessions, workspaces, audit logs
rbac.py                 # Least-privilege role & permission matrix
mission_engine.py       # 9-stage Mission Engine SSE, verification, approvals, exports
runtime.py              # Workspace-scoped LangGraph checkpointers, stores & SSE streaming
validation_db.py        # Market Validation Workbench persistence
knowledge.py            # Chunking & keyword retrieval helpers
knowledge_loader.py     # Starter knowledge pack loader
agents/                 # LangGraph workflows & sub-agents
utils/                  # Free-first model router, DuckDuckGo/Wiki search, SSRF-guarded live feeds
brand/                  # KRICHVORA SVG marks, wordmark & design tokens
scripts/                # Test suites, evals & dataset loader
Dockerfile              # Non-root Python 3.13 container with HEALTHCHECK
render.yaml             # Render Web Service deployment config
```

---

## Local Setup

### Prerequisites
- Python `3.13` (recommended) or `3.11+`
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`
- At least one free AI provider key (or local [Ollama](https://ollama.com/)) to run live AI tasks

### 1. Install Dependencies
```bash
git clone https://github.com/chirag-83-snpsu/krich-maoc-.git
cd krich-maoc-
uv sync --frozen --no-dev
```

*(Alternatively, activate a virtual environment and install from `requirements.txt`.)*

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in the values you need (**never commit `.env`**):

```bash
cp .env.example .env
```

Key environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | unset | Google Gemini free tier (recommended default) |
| `GROQ_API_KEY` | unset | Groq free tier fallback |
| `OPENROUTER_API_KEY` | unset | OpenRouter `:free` models fallback |
| `OLLAMA_ENABLED` / `OLLAMA_BASE_URL` / `OLLAMA_MODEL` | `false` / `http://localhost:11434` / `llama3.2` | Local offline model option |
| `TAVILY_API_KEY` | unset | Optional search backend; falls back to free DuckDuckGo + Wikipedia |
| `KRICHVORA_AUTH_REQUIRED` | `true` | Require Bearer auth on protected routes (`false` only for isolated single-user dev) |
| `KRICHVORA_OPERATOR_PASSWORD` | random | Optional initial password for `operator@krichvora.local` on fresh DB seed (leave unset to generate a random password). Legacy default password is auto-rotated and its sessions deleted on startup. |
| `KRICHVORA_LOGIN_MAX_ATTEMPTS` | `5` | Max failed login attempts per `(IP, email)` within the window (IP-wide cap is `3×`) |
| `KRICHVORA_LOGIN_WINDOW_SECONDS` | `300` | Sliding window duration in seconds for failed-login rate limiting |
| `KRICHVORA_DB_PATH` | `data/krichvora.db` | SQLite database file path |
| `HOST` / `PORT` | `0.0.0.0` / `8000` | Bind address and port |
| `LANGSMITH_TRACING` | `false` | Optional LangSmith tracing (disabled by default) |

### 3. Run Locally
```bash
uv run python app.py
```

Open `http://127.0.0.1:8000`. Register an account to get your own private workspace.

You can also run the standalone LangGraph Studio server:
```bash
langgraph dev
```

---

## Security Highlights
- Authentication is **required by default** (`KRICHVORA_AUTH_REQUIRED=true`).
- Passwords use salted `scrypt`; logout immediately deletes the server-side session token.
- Startup automatically rotates the retired legacy default password on `operator@krichvora.local` and deletes its sessions.
- Failed logins are rate-limited (`429 Too Many Requests` + `Retry-After` header) using the socket peer IP.
- All tenant queries, LangGraph checkpointers/stores/threads, and memories are scoped by `workspace_id`; spoofed `X-Workspace-Id` headers return `403`.
- Mission approvals bind decisions to a SHA-256 hash of the paused output and triggers.
- Live RSS/feed fetching validates IPv4/IPv6 addresses and every redirect hop against SSRF targets.
- Baseline HTTP security headers (`X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`) are applied to all responses.
- Before public launch, review the items marked `Needs review` on `/privacy`, `/terms`, and `/contact` (operator legal entity, real contact emails, jurisdiction, retention schedule, and active AI provider tier).

---

## Running Tests

All automated suites run against isolated temporary SQLite databases (leaving `data/krichvora.db` untouched):

```bash
uv run python scripts/test_phase4.py
uv run python scripts/test_phase2.py
uv run python scripts/test_core_flows.py
```

Pass `--live` to `scripts/test_phase2.py` to also exercise live external arXiv/OpenAlex and Gemini calls.

---

## Deployment

### Docker
The included [Dockerfile](Dockerfile) builds a non-root (`appuser`) Python 3.13 image with a `/api/health` healthcheck:

```bash
docker build -t krichvora .
docker run -p 8000:8000 \
  -e GEMINI_API_KEY="<your-key>" \
  -e KRICHVORA_AUTH_REQUIRED="true" \
  -v krichvora-data:/app/data \
  krichvora
```

Mount a persistent volume at `/app/data` (or point `KRICHVORA_DB_PATH` to persistent storage) so accounts, documents, and history survive container restarts.

### Render
[render.yaml](render.yaml) is preconfigured for Render Docker web services:
1. Connect your GitHub repository in Render and create a Blueprint or Web Service.
2. Set `GEMINI_API_KEY` (and any optional provider keys) in Render's Environment dashboard — do not commit keys to Git.
3. Keep `KRICHVORA_AUTH_REQUIRED="true"` and attach persistent disk storage for SQLite if you need data retained across redeploys.
4. Health check path is `/api/health`.

---

## Notes & Provenance
- Originally scaffolded from [`langchain-ai/langgraph-101`](https://github.com/langchain-ai/langgraph-101) (notebooks remain under `notebooks/`).
- No external emails are sent automatically by any workflow.
- **Note on planned features:** Google OAuth, Scam Shield, CRM, and Chief of Staff are not implemented in this branch.
