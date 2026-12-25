# Security and Access Control SOP

**Owner:** Platform Administration  
**Scope:** Workspaces, members, credentials, integrations, and knowledge sources.

## 1. Least-Privilege Access
- Assign the narrowest role required (`member` for daily execution, `reviewer` for approval duties, `manager` for team coordination, `admin` for settings and integrations, `owner` for billing and ownership).
- Review member rosters quarterly and remove inactive accounts promptly.

## 2. Tenant & Data Isolation
- Never combine two customers' documents inside one workspace.
- Verify workspace selection before uploading policies, contracts, or proprietary data.
- Revoke unused integrations immediately in **Control Center → Integrations**.

## 3. Secrets & Credentials Handling
- Store LLM provider API keys exclusively in environment variables (`.env` locally, secret manager in cloud hosting).
- Never paste API keys, tokens, or passwords into mission prompts, custom agent instructions, or knowledge documents.
- Rotate any credential immediately if accidentally exposed in logs, chat, or version control.

## 4. Incident Response
1. Revoke the affected integration or user role immediately.
2. Export the workspace **Audit Log** for review.
3. Rotate compromised credentials and document root cause and remediation steps.
