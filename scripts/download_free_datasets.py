"""Download & snapshot compact, license-clean excerpts of free public datasets.

Saves clean Markdown / JSON files into `knowledge_packs/free_datasets/` so the
repository stays small while giving KRICHVORA real, grounded data across:
  1. GitLab Handbook (Markdown, public)
  2. Open-source Framework Docs (FastAPI README / Apache-MIT)
  3. Wikipedia REST Summaries (CC BY-SA 4.0)
  4. Europe PMC Open-Access Research
  5. Bitext Customer Support Dataset Sample (Hugging Face datasets-server)
  6. World Bank Open Data (GDP & Population)
  7. SEC EDGAR Recent Public Filings (AAPL, MSFT)
  8. Hacker News Live Top Stories

Run:
  .venv\\Scripts\\python.exe scripts/download_free_datasets.py
"""

from __future__ import annotations

import json
import sys
import urllib.parse
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.live_sources import (
    fetch_hackernews_top,
    fetch_sec_edgar_filings,
    fetch_worldbank_indicator,
    search_europepmc,
)

OUT_DIR = ROOT / "knowledge_packs" / "free_datasets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "KRICHVORA-Dataset-Fetcher/1.0 (contact: research@krichvora.local)"}
STAMP = datetime.now().strftime("%Y-%m-%d")


def _safe_write(filename: str, content: str) -> int:
    path = OUT_DIR / filename
    path.write_text(content, encoding="utf-8")
    return len(content)


def fetch_gitlab_handbook() -> None:
    urls = [
        ("GitLab Handbook Usage Guide", "https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/main/content/handbook/about/handbook-usage.md"),
        ("GitLab Values", "https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/main/content/handbook/values/_index.md"),
    ]
    parts = [
        "# GitLab Handbook — Public Operating Practices Excerpt",
        f"Snapshot date: {STAMP} · Source: https://handbook.gitlab.com/ (Public Handbook, CC BY-SA 4.0)\n",
    ]
    for title, url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=12)
            if r.ok and len(r.text) > 100:
                excerpt = r.text.strip()[:3200]
                parts.append(f"## {title}\n**Source:** {url}\n\n{excerpt}\n")
        except Exception:
            pass
    if len(parts) > 2:
        n = _safe_write("gitlab-handbook-excerpt.md", "\n".join(parts))
        print(f"OK gitlab-handbook-excerpt.md ({n} chars)")
    else:
        print("SKIP gitlab-handbook-excerpt.md (unreachable)")


def fetch_framework_docs() -> None:
    sources = [
        ("FastAPI Official README (MIT)", "https://raw.githubusercontent.com/fastapi/fastapi/master/README.md"),
        ("LangGraph Official README (MIT)", "https://raw.githubusercontent.com/langchain-ai/langgraph/main/README.md"),
    ]
    parts = [
        "# Open-Source Framework Docs — Compact Reference",
        f"Snapshot date: {STAMP} · Licenses: MIT\n",
    ]
    for title, url in sources:
        try:
            r = requests.get(url, headers=HEADERS, timeout=12)
            if r.ok and len(r.text) > 100:
                parts.append(f"## {title}\n**Source:** {url}\n\n{r.text.strip()[:3000]}\n")
        except Exception:
            pass
    if len(parts) > 2:
        n = _safe_write("opensource-framework-docs.md", "\n".join(parts))
        print(f"OK opensource-framework-docs.md ({n} chars)")
    else:
        print("SKIP opensource-framework-docs.md (unreachable)")


def fetch_wikipedia_pack() -> None:
    topics = [
        "Artificial intelligence",
        "Intelligent agent",
        "Retrieval-augmented generation",
        "Workflow",
        "Multi-agent system",
    ]
    parts = [
        "# Wikipedia Encyclopedic Knowledge Pack (AI & Workflows)",
        f"Snapshot date: {STAMP} · License: CC BY-SA 4.0\n",
    ]
    count = 0
    for topic in topics:
        slug = urllib.parse.quote(topic.replace(" ", "_"))
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}"
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.ok:
                d = r.json()
                extract = (d.get("extract") or "").strip()
                page_url = ((d.get("content_urls") or {}).get("desktop") or {}).get("page", "")
                if extract:
                    parts.append(f"## {d.get('title', topic)}\n**Source:** {page_url}\n\n{extract}\n")
                    count += 1
        except Exception:
            pass
    if count:
        n = _safe_write("wikipedia-ai-encyclopedia.md", "\n".join(parts))
        print(f"OK wikipedia-ai-encyclopedia.md ({count} articles, {n} chars)")
    else:
        print("SKIP wikipedia-ai-encyclopedia.md")


def fetch_europepmc_pack() -> None:
    papers = search_europepmc("artificial intelligence workflow automation", max_results=5)
    if not papers:
        print("SKIP europepmc-research-snapshot.md")
        return
    parts = [
        "# Europe PMC Open-Access Research Snapshot",
        f"Snapshot date: {STAMP} · Query: artificial intelligence workflow automation\n",
    ]
    for p in papers:
        parts.append(f"## {p['title']}\n**Meta:** {p['meta']}\n**URL:** {p['url']}\n\n{p['snippet']}\n")
    n = _safe_write("europepmc-research-snapshot.md", "\n".join(parts))
    print(f"OK europepmc-research-snapshot.md ({len(papers)} papers, {n} chars)")


def fetch_customer_support_sample() -> None:
    url = "https://datasets-server.huggingface.co/rows"
    params = {
        "dataset": "bitext/Bitext-customer-support-llm-chatbot-training-dataset",
        "config": "default",
        "split": "train",
        "offset": 0,
        "length": 15,
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=12)
        if r.ok:
            rows = r.json().get("rows") or []
            cleaned = [
                {
                    "category": (rw.get("row") or {}).get("category", ""),
                    "intent": (rw.get("row") or {}).get("intent", ""),
                    "instruction": (rw.get("row") or {}).get("instruction", ""),
                    "response": ((rw.get("row") or {}).get("response", ""))[:360],
                }
                for rw in rows
            ]
            if cleaned:
                payload = {
                    "source": "bitext/Bitext-customer-support-llm-chatbot-training-dataset (Hugging Face sample)",
                    "snapshot_date": STAMP,
                    "row_count": len(cleaned),
                    "samples": cleaned,
                }
                n = _safe_write("customer-support-sample.json", json.dumps(payload, indent=2))
                print(f"OK customer-support-sample.json ({len(cleaned)} rows, {n} chars)")
                return
    except Exception:
        pass
    print("SKIP customer-support-sample.json")


def fetch_worldbank_pack() -> None:
    gdp_wld = fetch_worldbank_indicator("WLD", "NY.GDP.MKTP.CD", limit=3)
    gdp_ind = fetch_worldbank_indicator("IND", "NY.GDP.MKTP.CD", limit=3)
    gdp_usa = fetch_worldbank_indicator("USA", "NY.GDP.MKTP.CD", limit=3)
    items = gdp_wld + gdp_ind + gdp_usa
    if not items:
        print("SKIP worldbank-macro-snapshot.json")
        return
    payload = {
        "source": "World Bank Open Data API (Public Domain / CC BY 4.0)",
        "snapshot_date": STAMP,
        "records": items,
    }
    n = _safe_write("worldbank-macro-snapshot.json", json.dumps(payload, indent=2))
    print(f"OK worldbank-macro-snapshot.json ({len(items)} records, {n} chars)")


def fetch_sec_pack() -> None:
    aapl = fetch_sec_edgar_filings("AAPL", limit=3)
    msft = fetch_sec_edgar_filings("MSFT", limit=3)
    items = aapl + msft
    if not items:
        print("SKIP sec-edgar-filings-snapshot.json")
        return
    payload = {
        "source": "U.S. SEC EDGAR Submissions API (Public Domain)",
        "snapshot_date": STAMP,
        "records": items,
    }
    n = _safe_write("sec-edgar-filings-snapshot.json", json.dumps(payload, indent=2))
    print(f"OK sec-edgar-filings-snapshot.json ({len(items)} filings, {n} chars)")


def fetch_hn_pack() -> None:
    stories = fetch_hackernews_top(limit=8)
    if not stories:
        print("SKIP hackernews-top-trends.md")
        return
    parts = [
        "# Hacker News Top Tech & Startup Trends Snapshot",
        f"Snapshot date: {STAMP} · Source: https://news.ycombinator.com/\n",
    ]
    for s in stories:
        parts.append(f"- **[{s['title']}]({s['url']})** — {s['meta']}")
    n = _safe_write("hackernews-top-trends.md", "\n".join(parts))
    print(f"OK hackernews-top-trends.md ({len(stories)} stories, {n} chars)")


def main() -> None:
    fetch_gitlab_handbook()
    fetch_framework_docs()
    fetch_wikipedia_pack()
    fetch_europepmc_pack()
    fetch_customer_support_sample()
    fetch_worldbank_pack()
    fetch_sec_pack()
    fetch_hn_pack()


if __name__ == "__main__":
    main()
