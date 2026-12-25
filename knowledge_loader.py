"""Starter Knowledge Pack Loader (Business SOPs + KRICHVORA Product Docs).

Idempotently ingests curated Markdown/JSON docs into a target workspace_id so
documents never duplicate and never leak across workspaces.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
SOP_DIR = ROOT / "knowledge_packs" / "business_sops"
FREE_DATASETS_DIR = ROOT / "knowledge_packs" / "free_datasets"

PRODUCT_DOCS: list[tuple[str, str, Path]] = [
    ("KRICHVORA Brand Guidelines", "markdown", ROOT / "brand" / "BRAND_GUIDELINES.md"),
    ("KRICHVORA Legal Clearance Checklist", "policy", ROOT / "brand" / "LEGAL_CLEARANCE_CHECKLIST.md"),
    ("KRICHVORA Design Tokens", "json", ROOT / "brand" / "brand-tokens.json"),
    ("Project README & Architecture", "markdown", ROOT / "README.md"),
]

SOP_DOCS: list[tuple[str, str, str]] = [
    ("SOP: Client Onboarding", "policy", "client-onboarding-sop.md"),
    ("Policy: Approval & Governance", "policy", "approval-and-governance-policy.md"),
    ("SOP: Security & Access Control", "policy", "security-and-access-control-sop.md"),
    ("Playbook: Customer Support Escalation", "policy", "customer-support-escalation-playbook.md"),
]

FREE_DATASET_DOCS: list[tuple[str, str, str]] = [
    ("Dataset: GitLab Handbook Excerpt", "markdown", "gitlab-handbook-excerpt.md"),
    ("Dataset: Open-Source Framework Docs (FastAPI & LangGraph)", "markdown", "opensource-framework-docs.md"),
    ("Dataset: Wikipedia AI & Workflows Encyclopedia", "markdown", "wikipedia-ai-encyclopedia.md"),
    ("Dataset: Europe PMC Open-Access Research", "research", "europepmc-research-snapshot.md"),
    ("Dataset: Bitext Customer Support Intents Sample", "json", "customer-support-sample.json"),
    ("Dataset: World Bank Open Data (GDP Snapshot)", "json", "worldbank-macro-snapshot.json"),
    ("Dataset: SEC EDGAR Recent Filings (AAPL & MSFT)", "json", "sec-edgar-filings-snapshot.json"),
    ("Dataset: Hacker News Top Trends Snapshot", "markdown", "hackernews-top-trends.md"),
]


def _collect_pack_entries(pack: str) -> list[tuple[str, str, str]]:
    """Return list of (title, source_type, content)."""
    p = (pack or "all").lower().strip()
    entries: list[tuple[str, str, str]] = []

    if p in ("sops", "business_sops", "all"):
        for title, stype, filename in SOP_DOCS:
            fp = SOP_DIR / filename
            if fp.exists():
                entries.append((title, stype, fp.read_text(encoding="utf-8", errors="ignore")))

    if p in ("product_docs", "docs", "all"):
        for title, stype, fp in PRODUCT_DOCS:
            if fp.exists():
                entries.append((title, stype, fp.read_text(encoding="utf-8", errors="ignore")))

    if p in ("free_datasets", "datasets", "all"):
        for title, stype, filename in FREE_DATASET_DOCS:
            fp = FREE_DATASETS_DIR / filename
            if fp.exists():
                entries.append((title, stype, fp.read_text(encoding="utf-8", errors="ignore")))

    return entries


def load_pack_into_workspace(
    workspace_id: str,
    pack: str = "all",
    actor: str = "operator@krichvora.local",
    role: str = "owner",
) -> dict[str, Any]:
    """Idempotently ingest the selected starter pack into `workspace_id`."""
    from platform_db import add_knowledge_doc, list_knowledge_docs

    existing_titles = {d["title"] for d in list_knowledge_docs(workspace_id)}
    added: list[dict[str, Any]] = []
    skipped: list[str] = []

    for title, stype, content in _collect_pack_entries(pack):
        if title in existing_titles:
            skipped.append(title)
            continue
        if not content.strip():
            continue
        doc = add_knowledge_doc(workspace_id, title, content, stype, actor, role)
        added.append({"id": doc["id"], "title": doc["title"], "chunks": doc["chunk_count"]})
        existing_titles.add(title)

    return {
        "workspace_id": workspace_id,
        "pack": pack,
        "added_count": len(added),
        "skipped_count": len(skipped),
        "added": added,
        "skipped": skipped,
    }
