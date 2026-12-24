"""Free web search utility for LangGraph 101 agents.

Priority order:
1. Tavily Search (if TAVILY_API_KEY is set and non-placeholder)
2. DuckDuckGo HTML search (no API key required)
3. Wikipedia OpenSearch API fallback (no API key required)
"""

import os
import urllib.parse
import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool


def _has_real_key(name: str) -> bool:
    val = os.getenv(name, "").strip()
    return bool(val) and not val.startswith("<") and val.lower() != "none"


def search_web_raw(query: str, max_results: int = 4) -> list[dict]:
    """Return a list of dicts: {title, url, content, source}."""
    # 1. Optional Tavily
    if _has_real_key("TAVILY_API_KEY"):
        try:
            from tavily import TavilyClient

            client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
            resp = client.search(query, max_results=max_results, topic="general")
            results = []
            for item in resp.get("results", []):
                results.append(
                    {
                        "title": item.get("title", "Untitled"),
                        "url": item.get("url", ""),
                        "content": item.get("content", ""),
                        "source": "tavily",
                    }
                )
            if results:
                return results
        except Exception:
            pass

    # 2. Free DuckDuckGo HTML search (no key required)
    try:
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
            timeout=10,
        )
        if resp.ok:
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
                results.append(
                    {
                        "title": link.get_text(" ", strip=True),
                        "url": href,
                        "content": snippet.get_text(" ", strip=True) if snippet else "",
                        "source": "duckduckgo",
                    }
                )
            if results:
                return results
    except Exception:
        pass

    # 3. Free Wikipedia Search API fallback (no key required)
    try:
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
            timeout=10,
        )
        if resp.ok:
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

    Uses Tavily if TAVILY_API_KEY is configured, otherwise DuckDuckGo HTML
    search with Wikipedia API fallback (no API key required).

    Args:
        query: Search query to execute
    """
    return format_search_results(query, search_web_raw(query, max_results=4))
