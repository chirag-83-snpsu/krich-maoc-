"""Free Live Academic & Market Research Connector (arXiv + OpenAlex).

Zero API key required:
  - arXiv API:    https://export.arxiv.org/api/query   (Open-access preprints)
  - OpenAlex API: https://api.openalex.org/works       (Scholarly & market metadata)

Returns normalized records: {title, authors, year, url, snippet, source}
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any

import requests

_ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def _reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    if not inverted_index or not isinstance(inverted_index, dict):
        return ""
    positions: dict[int, str] = {}
    for word, idxs in inverted_index.items():
        if not isinstance(idxs, list):
            continue
        for idx in idxs:
            if isinstance(idx, int):
                positions[idx] = word
    if not positions:
        return ""
    return " ".join(positions[i] for i in sorted(positions))


def search_arxiv(query: str, max_results: int = 4) -> list[dict[str, Any]]:
    """Query the public arXiv Atom API (zero key required)."""
    resp = requests.get(
        "https://export.arxiv.org/api/query",
        params={
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": max_results,
            "sortBy": "relevance",
        },
        headers={"User-Agent": "KRICHVORA-Research-Agent/1.0"},
        timeout=10,
    )
    if not resp.ok:
        return []
    root = ET.fromstring(resp.text)
    results: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", _ATOM_NS):
        title = " ".join((entry.findtext("atom:title", "", _ATOM_NS) or "").split())
        summary = " ".join((entry.findtext("atom:summary", "", _ATOM_NS) or "").split())
        link = (entry.findtext("atom:id", "", _ATOM_NS) or "").strip()
        published = (entry.findtext("atom:published", "", _ATOM_NS) or "").strip()
        year = published[:4] if len(published) >= 4 else ""
        authors = [
            (a.findtext("atom:name", "", _ATOM_NS) or "").strip()
            for a in entry.findall("atom:author", _ATOM_NS)
        ]
        if title and link:
            results.append(
                {
                    "title": title,
                    "authors": [a for a in authors if a][:4],
                    "year": year,
                    "url": link,
                    "snippet": summary[:420],
                    "source": "arxiv",
                }
            )
    return results


def search_openalex(query: str, max_results: int = 4) -> list[dict[str, Any]]:
    """Query the public OpenAlex works API (zero key required)."""
    resp = requests.get(
        "https://api.openalex.org/works",
        params={
            "search": query,
            "per-page": max_results,
            "sort": "relevance_score:desc",
        },
        headers={"User-Agent": "KRICHVORA-Research-Agent/1.0 (mailto:research@krichvora.local)"},
        timeout=10,
    )
    if not resp.ok:
        return []
    data = resp.json()
    results: list[dict[str, Any]] = []
    for work in data.get("results", []):
        title = (work.get("title") or "").strip()
        if not title:
            continue
        url = work.get("doi") or (work.get("primary_location") or {}).get("landing_page_url") or work.get("id") or ""
        year = str(work.get("publication_year") or "")
        authors = [
            ((a.get("author") or {}).get("display_name") or "").strip()
            for a in (work.get("authorships") or [])[:4]
        ]
        abstract = _reconstruct_abstract(work.get("abstract_inverted_index"))
        cited = work.get("cited_by_count")
        snippet = abstract[:400] if abstract else f"Cited by {cited} works." if cited is not None else "OpenAlex scholarly record."
        results.append(
            {
                "title": title,
                "authors": [a for a in authors if a],
                "year": year,
                "url": url,
                "snippet": snippet,
                "cited_by": cited,
                "source": "openalex",
            }
        )
    return results


def search_papers(query: str, source: str = "all", max_results: int = 4) -> list[dict[str, Any]]:
    """Search arXiv, OpenAlex, or both, returning deduplicated structured records."""
    q = (query or "").strip()
    if not q:
        return []
    src = (source or "all").lower().strip()
    out: list[dict[str, Any]] = []
    if src in ("all", "arxiv"):
        try:
            out.extend(search_arxiv(q, max_results=max_results))
        except Exception:
            pass
    if src in ("all", "openalex"):
        try:
            out.extend(search_openalex(q, max_results=max_results))
        except Exception:
            pass

    # Deduplicate by normalized title
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for item in out:
        key = item["title"].lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique[: max_results * (2 if src == "all" else 1)]
