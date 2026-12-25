# KRICHVORA — Architecture Decision Records (ADRs)

Baseline register prepared during Phase 4 (2026-12-25). `Accepted (Baseline)` entries reflect approved, low-risk remediations already applied cleanly to the repository. `Proposed` entries require explicit hosting budget, Phase 3 customer evidence, or migration sign-off before execution.

| ADR | Title | Status | Summary Decision |
|---|---|---|---|
| ADR-0001 | Architecture style | **Accepted (Baseline)** | Retain modular monolith + plan separate async mission worker; reject premature microservices. |
| ADR-0002 | Backend framework | **Proposed** | Retain hardened Starlette short-term; evaluate incremental FastAPI adoption for native Pydantic/OpenAPI `/api/v1`. |
| ADR-0003 | Frontend architecture | **Proposed** | Keep single-page `app_ui.py` through Phase 4; evaluate extracting static CSS/JS or component framework in Phase 5. |
| ADR-0004 | Mission orchestration | **Accepted (Baseline)** | Retain LangGraph; add payload-hashed approvals, cancel endpoint, and plan durable checkpointer migration. |
| ADR-0005 | Background job queue | **Proposed** | Move long-running missions off inline HTTP requests onto a durable queue + separate worker once production hosting is selected. |
| ADR-0006 | Transactional database | **Proposed** | Keep SQLite for local dev/CI; migrate production persistence to PostgreSQL + Alembic with persistent backups. |
| ADR-0007 | Vector retrieval | **Proposed** | Keep lexical IDF ranker now; evaluate hybrid lexical + `pgvector` embeddings + PDF/DOCX parsing when dataset scale warrants. |
| ADR-0008 | Object/file storage | **Proposed** | Introduce S3-compatible object storage for uploads/deliverables prior to multi-customer production traffic. |
| ADR-0009 | Authentication & sessions | **Accepted (Baseline)** | Added `KRICHVORA_AUTH_REQUIRED=true` strict `401` mode (enabled in `render.yaml`) + `DELETE /api/auth/logout`; evaluate `HttpOnly` cookies / OIDC next. |
| ADR-0010 | Tenant & workspace isolation | **Accepted (Baseline)** | Strict `workspace_id` filtering enforced across P2/P3 tables; legacy routes gated by auth/RBAC; migrate `email_memory.json`/`THREADS` to workspace-scoped DB store next. |
| ADR-0011 | Model provider routing | **Accepted (Baseline)** | Wired workspace `model_policy` (`primary_provider`, `primary_model`), 60s timeout, and `usage_metadata` token capture in `utils/models.py` & `mission_engine.py`. |
| ADR-0012 | Agent registry & versioning | **Proposed** | Add immutable agent versions and publication lifecycle (`draft → published → archived`) in next backend iteration. |
| ADR-0013 | Tool permissions & approvals | **Accepted (Baseline)** | Parameterized SQL lookups in `music_store`, enforced revocation gates across legacy & P3 export routes, and bound Mission approvals to SHA-256 `approval_hash`. |
| ADR-0014 | Event delivery | **Accepted (Baseline)** | Retain SSE streaming for live Mission & Studio progress; add polling fallback once async worker queue lands. |
| ADR-0015 | Observability & evaluation | **Proposed** | Add structured JSON logging, OpenTelemetry trace IDs, and expanded live eval regression suite (beyond 4 examples). |
| ADR-0016 | Deployment & container hygiene | **Accepted (Baseline)** | Added `.dockerignore`, non-root `USER appuser`, and `HEALTHCHECK` in `Dockerfile`; staging env & persistent DB pending hosting setup. |
| ADR-0017 | Backup, retention & deletion | **Proposed** | Define RPO/RTO, scheduled backups, and GDPR-ready export/deletion once PostgreSQL hosting is provisioned. |
| ADR-0018 | Usage & cost accounting | **Accepted (Baseline)** | Capture provider `usage_metadata.total_tokens` when reported (fallback to estimate); add per-workspace quotas in future billing phase. |
