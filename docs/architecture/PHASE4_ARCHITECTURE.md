# KRICHVORA — Phase 4: Product & System Architecture

**Status:** Baseline Architecture Approved & Critical/High Security Hardening Applied (PostgreSQL/Queue/OIDC migrations staged as Proposed ADRs awaiting hosting & Phase 3 validation)  
**Product:** KRICHVORA — AI Workforce Platform  
**Repository Baseline:** `main` @ `f050a24` (+ Phase 4 hardening commit)

---

## 1. Workstreams 04.1–04.9 Summary

| Workstream | Status | Output |
|---|---|---|
| 04.1 Current System Audit | Completed (read-only) | Evidence-backed inventory of 54+ routes, 10 graphs, 6 workflows, SQLite/RAM storage, threats |
| 04.2 Target System Architecture | Baseline defined | Modular monolith + separately managed async mission worker |
| 04.3 AI Workforce Architecture | Hardened & documented | 9-stage Mission Engine, payload-hashed approvals, cancel state, workspace model policy |
| 04.4 Backend & API Architecture | Hardened & documented | Security headers, safe JSON parsing, `KRICHVORA_AUTH_REQUIRED`, logout, cancel, RBAC on legacy APIs |
| 04.5 Data Architecture | Target ERD documented | SQLite dev/CI baseline; PostgreSQL + Alembic + `pgvector` + S3-compatible object storage target |
| 04.6 Security & Governance | Critical/High fixes applied | SQLi fixed, SSRF redirect guard, `.dockerignore`, non-root Docker user, strict prod auth toggle |
| 04.7 Frontend & Integration | Boundaries defined | Single-page UI preserved; future connector contract & OAuth rules documented |
| 04.8 Infrastructure & Operations | Baseline hardened | `Dockerfile` non-root + `HEALTHCHECK`; `render.yaml` `KRICHVORA_AUTH_REQUIRED=true`; CI runs `test_phase4.py` |
| 04.9 ADRs & Migration Plan | Documented | `docs/architecture/ADR_REGISTER.md` (ADR-0001 through ADR-0018) |

---

## 2. Target Logical Architecture

```mermaid
flowchart TB
    U["Individual & Business Users"] --> FE["Single-Page Web Console (Phase 5 modularized assets option)"]
    FE --> EDGE["TLS, Rate Limit, Security Headers & API Boundary (/api/v1)"]
    EDGE --> ID["Strict AuthN + RBAC + Workspace Context"]
    ID --> MOD["Modular Monolith Domain Modules (workspaces, missions, agents, knowledge, approvals, audit)"]
    MOD --> ME["Mission Engine (Enqueue & Lifecycle State Machine)"]
    ME --> Q["Durable Job Queue (Target: Redis / Postgres queue)"]
    Q --> W["Async Mission Worker Process (LangGraph + durable checkpointer)"]
    W --> ROUTER["Provider-Independent Model Router (usage_metadata + fallback)"]
    W --> TOOLS["Capability-Gated Tool Gateway (allowlist + idempotency + approval hash)"]
    W --> RAG["Tenant-Isolated Hybrid Knowledge (lexical + pgvector target)"]
    MOD --> DB[("PostgreSQL + Alembic (Dev/CI: SQLite)")]
    W --> DB
    W --> OBJ[("Object Storage (uploads & deliverables)")]
    W --> OBS["Structured Telemetry (logs, metrics, traces, evals)"]
```

---

## 3. Target Mission Lifecycle State Machine

`Draft` → `Submitted` → `Validating` → `Planning` → (`Awaiting clarification` | `Queued` → `Running` → `Verifying` → (`Awaiting approval` → `Approved`/`Rejected`/`Cancelled`) → `Completed` | `Failed` | `Cancelled`)

- Every approval decision binds to a SHA-256 `approval_hash` of the exact output text and risk triggers.
- `cancel_mission()` transitions active/awaiting missions cleanly to `cancelled` and records an audit event.
- Provider tokens prefer real `usage_metadata.total_tokens` with character estimate fallback.

---

## 4. Target Data Architecture (Candidate Production ERD)

Core domain tables (currently implemented in SQLite via `platform_db.py` & `validation_db.py`, migrating to PostgreSQL via Alembic in a future approved phase):
- **Identity & Tenancy:** `users`, `sessions`, `organizations` (target), `workspaces`, `members` (RBAC roles: `owner`, `admin`, `manager`, `member`, `reviewer`).
- **Missions & Oversight:** `missions` (plan, steps, sources, verification, `pending_approval` with `approval_hash`, tokens, cost, latency), `approval_requests` (target normalized), `audit_logs` (target append-only trigger).
- **Agents & Knowledge:** `custom_agents` (target `agent_versions`), `knowledge_docs`, `knowledge_chunks` (target `embeddings` with `pgvector`).
- **Integrations:** `integrations` (`connected` | `revoked` enforced on *all* endpoints).
- **Phase 3 Validation:** `p3_interviews`, `p3_hypotheses`, `p3_opportunity_scores`, `p3_pilots`, `p3_checklist`.

---

## 5. Incremental Migration & Rollback Plan

1. **Completed now (Zero Breaking Changes):**
   - Critical/High security hardening (`.dockerignore`, non-root `Dockerfile`, `HEALTHCHECK`, `KRICHVORA_AUTH_REQUIRED=true` in `render.yaml`, SQLi parameterization, `deep_agent` lazy init, SSRF redirect validation, World Bank regex, `SecurityHeadersMiddleware`, safe JSON parsing, RBAC/revocation across legacy & P3 export endpoints, approval hash binding, mission cancel, session logout, workspace `model_policy` wiring, real `usage_metadata`).
   - Negative security & architecture test suite (`scripts/test_phase4.py`) wired into CI.
2. **Next approved infra steps (requires hosting decision & Phase 3 pilot signal):**
   - Introduce Alembic migrations + PostgreSQL repository layer (keeping SQLite for local dev/CI).
   - Replace `InMemorySaver`/`InMemoryStore`/`email_memory.json` with durable workspace-scoped PostgreSQL checkpointer & store.
   - Split mission execution onto a durable queue + separate worker process.
   - Add hybrid `pgvector` embeddings + server-side PDF/DOCX parsing + file size limits.
   - Add `/api/v1` versioned Pydantic/OpenAPI layer, CORS allowlist, and rate limiting.
   - Modularize `app_ui.py` assets during Phase 5 UI/UX design.

**Rollback:** Every Phase 4 change is backward-compatible (`KRICHVORA_AUTH_REQUIRED` defaults to `false` locally; SQLite schema unchanged; existing endpoints intact). Any commit can be reverted independently via `git revert`.

---

## 6. Operational Runbook Baseline

- **Model provider outage:** Set `LLM_PROVIDER` override or workspace `model_policy`; verify fallback provider keys exist in environment.
- **Revoked tool incident:** Toggle integration status to `revoked` in Control Center (`PATCH /api/integrations/{key}`); takes effect immediately (`403`).
- **Compromised session:** Call `DELETE /api/auth/logout` or purge rows in `sessions`; rotate secret keys in hosting environment (never commit `.env`).
- **Suspected stuck mission:** Call `POST /api/missions/{mission_id}/cancel` and inspect `audit_logs` for the mission ID.
