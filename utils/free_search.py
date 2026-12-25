"""Free web search utility for LangGraph 101 agents.

Priority order:
1. Tavily Search (if TAVILY_API_KEY is set and non-placeholder)
2. DuckDuckGo HTML search (no API key required)
3. DuckDuckGo Instant Answer JSON API (no API key required)
4. Wikipedia OpenSearch / Search API with stop-word query simplification
5. Curated local LangChain/LangGraph knowledge fallback (only if query specifically
   asks about LangGraph/LangChain and external web search returns nothing)
"""

from __future__ import annotations

import os
import re
import urllib.parse

import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool

_STOP_WORDS = {
    "what", "is", "are", "was", "were", "the", "a", "an", "for", "used", "use",
    "how", "does", "do", "can", "why", "when", "where", "who", "which", "to",
    "of", "in", "on", "with", "about", "tell", "me", "explain", "define", "and",
    "or", "by", "from", "into", "it", "this", "that",
}

_LOCAL_KNOWLEDGE = [
    {
        "keywords": ("langgraph", "langchain"),
        "title": "LangGraph — Stateful Multi-Agent Framework (Official Docs)",
        "url": "https://docs.langchain.com/oss/python/langgraph/overview",
        "content": (
            "LangGraph is a low-level orchestration framework built by LangChain for creating "
            "stateful, controllable AI agent and multi-agent workflows as graphs. It models steps "
            "as nodes and control flow as conditional edges over a shared state schema, supporting "
            "cycles, streaming, persistent memory/checkpoints, human-in-the-loop interrupts, "
            "and durable execution."
        ),
        "source": "docs-fallback",
    },
    {
        "keywords": ("deepagents", "deep agent"),
        "title": "Deep Agents — Agent Harness on LangGraph (Official Docs)",
        "url": "https://docs.langchain.com/oss/python/deepagents/overview",
        "content": (
            "Deep Agents is an agent harness built on top of LangGraph that provides planning "
            "(to-do lists), virtual filesystem backends, isolated subagents, progressive skill "
            "loading (SKILL.md), long-term memory routing, and human-in-the-loop approvals out of the box."
        ),
        "source": "docs-fallback",
    },
]


def _has_real_key(name: str) -> bool:
    val = os.getenv(name, "").strip()
    return bool(val) and not val.startswith("<") and val.lower() != "none"


def _simplify_query(query: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9_+-]+", query)
    core = [t for t in tokens if t.lower() not in _STOP_WORDS]
    return " ".join(core) if core else query


def _duckduckgo_html(query: str, max_results: int) -> list[dict]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
        )
    }
    resp = requests.get(
        "https://html.duckduckgo.com/html/",
        params={"q": query},
        headers=headers,
        timeout=8,
    )
    if not resp.ok:
        return []
    soup = BeautifulSoup(resp.text, "html.parser")
    results = []
    for block in soup.select(".result")[:max_results]:
        link = block.select_one(".result__a")
        snippet = block.select_one(".result__snippet")
        if not link:
            continue
        href = link.get("href", "")
        if "uddg=" in href:
            parsed = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
            href = parsed.get("uddg", [href])[0]
        title = link.get_text(" ", strip=True)
        content = snippet.get_text(" ", strip=True) if snippet else ""
        if title and href:
            results.append(
                {
                    "title": title,
                    "url": href,
                    "content": content,
                    "source": "duckduckgo",
                }
            )
    return results


def _duckduckgo_instant(query: str, max_results: int) -> list[dict]:
    resp = requests.get(
        "https://api.duckduckgo.com/",
        params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
        headers={"User-Agent": "langgraph-101-free-agent/1.0"},
        timeout=8,
    )
    if not resp.ok:
        return []
    data = resp.json()
    results = []
    if data.get("AbstractText") and data.get("AbstractURL"):
        results.append(
            {
                "title": data.get("Heading") or query,
                "url": data["AbstractURL"],
                "content": data["AbstractText"],
                "source": "duckduckgo-instant",
            }
        )
    for topic in data.get("RelatedTopics", []):
        if len(results) >= max_results:
            break
        if isinstance(topic, dict) and topic.get("Text") and topic.get("FirstURL"):
            results.append(
                {
                    "title": topic["Text"].split(" - ", 1)[0][:80],
                    "url": topic["FirstURL"],
                    "content": topic["Text"],
                    "source": "duckduckgo-instant",
                }
            )
    return results[:max_results]


def _wikipedia_search(query: str, max_results: int) -> list[dict]:
    resp = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": max_results,
            "format": "json",
        },
        headers={"User-Agent": "langgraph-101-free-agent/1.0"},
        timeout=8,
    )
    if not resp.ok:
        return []
    data = resp.json()
    results = []
    for item in data.get("query", {}).get("search", []):
        title = item.get("title", "")
        snippet = BeautifulSoup(item.get("snippet", ""), "html.parser").get_text(" ", strip=True)
        url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
        results.append(
            {
                "title": title,
                "url": url,
                "content": snippet,
                "source": "wikipedia",
            }
        )
    return results


def _local_docs_fallback(query: str) -> list[dict]:
    ql = query.lower()
    hits = []
    for entry in _LOCAL_KNOWLEDGE:
        if any(kw in ql for kw in entry["keywords"]):
            hits.append(
                {
                    "title": entry["title"],
                    "url": entry["url"],
                    "content": entry["content"],
                    "source": entry["source"],
                }
            )
    return hits


def search_web_raw(query: str, max_results: int = 4) -> list[dict]:
    """Return a list of dicts: {title, url, content, source}."""
    # 1. Optional Tavily
    if _has_real_key("TAVILY_API_KEY"):
        try:
            from tavily import TavilyClient

            client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
            resp = client.search(query, max_results=max_results, topic="general")
            results = [
                {
                    "title": item.get("title", "Untitled"),
                    "url": item.get("url", ""),
                    "content": item.get("content", ""),
                    "source": "tavily",
                }
                for item in resp.get("results", [])
            ]
            if results:
                return results
        except Exception:
            pass

    simplified = _simplify_query(query)

    # 2. Free DuckDuckGo HTML search
    for q in (query, simplified) if simplified.lower() != query.lower() else (query,):
        try:
            results = _duckduckgo_html(q, max_results)
            if results:
                return results
        except Exception:
            pass

    # 3. Free DuckDuckGo Instant Answer API
    for q in (query, simplified) if simplified.lower() != query.lower() else (query,):
        try:
            results = _duckduckgo_instant(q, max_results)
            if results:
                return results
        except Exception:
            pass

    # 4. Curated local docs fallback for LangGraph/DeepAgents questions
    local_hits = _local_docs_fallback(query)
    if local_hits:
        return local_hits[:max_results]

    # 5. Free Wikipedia Search API fallback
    for q in (query, simplified) if simplified.lower() != query.lower() else (query,):
        try:
            results = _wikipedia_search(q, max_results)
            if results:
                return results
        except Exception:
            pass

    return []


def format_search_results(query: str, results: list[dict]) -> str:
    if not results:
        return f"No web results found for '{query}' (offline or rate-limited)."
    provider = results[0].get("source", "web")
    chunks = [f"Found {len(results)} result(s) for '{query}' via {provider}:\n"]
    for i, r in enumerate(results, start=1):
        chunks.append(
            f"## [{i}] {r['title']}\n**URL:** {r['url']}\n\n{r['content']}\n\n---\n"
        )
    return "\n".join(chunks)


@tool(parse_docstring=True)
def free_web_search(query: str) -> str:
    """Search the web for information on a given query using free APIs.

    Uses Tavily if TAVILY_API_KEY is configured, otherwise DuckDuckGo search
    with Instant Answer, docs, and Wikipedia API fallbacks (no API key required).

    Args:
        query: Search query to execute
    """
    return format_search_results(query, search_web_raw(query, max_results=4))


@tool(parse_docstring=True)
def search_academic_papers(query: str) -> str:
    """Search free open-access academic and market research papers via arXiv and OpenAlex.

    Args:
        query: Research topic or paper query
    """
    from utils.research_sources import search_papers

    papers = search_papers(query, source="all", max_results=3)
    if not papers:
        return f"No academic papers found for '{query}'."
    lines = [f"Found {len(papers)} scholarly paper(s) for '{query}':\n"]
    for i, p in enumerate(papers, start=1):
        authors = ", ".join(p.get("authors") or []) or "Unknown authors"
        lines.append(
            f"## [{i}] {p['title']} ({p.get('year', 'n.d.')}) [{p['source']}]\n"
            f"**Authors:** {authors}\n**URL:** {p['url']}\n\n{p['snippet']}\n\n---\n"
        )
    return "\n".join(lines)
