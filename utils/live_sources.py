"""Free Live Public Data Connectors (Zero API Key Required).

Connectors:
  - Europe PMC API:   Open-access scholarly & biomedical literature
  - Hacker News API:  Live tech & startup top stories
  - RSS / Atom Feeds: Public syndication feeds (SSRF-guarded)
  - World Bank API:   Macroeconomic indicators (GDP, population, inflation)
  - SEC EDGAR API:    Recent public company filings (compliant User-Agent)
"""

from __future__ import annotations

import ipaddress
import re
import socket
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any

import requests

_HEADERS = {"User-Agent": "KRICHVORA-AI-Workforce/1.0 (contact: research@krichvora.local)"}

_DEFAULT_RSS_FEEDS = {
    "hn": "https://hnrss.org/frontpage",
    "python": "https://blog.python.org/feeds/posts/default?alt=rss",
    "langchain": "https://blog.langchain.dev/rss/",
}

_SEC_CIK_MAP = {
    "AAPL": ("0000320193", "Apple Inc."),
    "MSFT": ("0000789019", "Microsoft Corp."),
    "GOOGL": ("0001652044", "Alphabet Inc."),
    "AMZN": ("0001018724", "Amazon.com Inc."),
    "NVDA": ("0001045810", "NVIDIA Corp."),
}


def _is_safe_public_url(url: str) -> bool:
    """Reject non-http(s) and private/loopback/link-local hosts (IPv4 & IPv6) to prevent SSRF."""
    try:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False
        host = parsed.hostname.lower().strip("[]")
        if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
            return False
        infos = socket.getaddrinfo(host, None)
        if not infos:
            return False
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
                return False
        return True
    except Exception:
        return False


def _safe_get(url: str, max_redirects: int = 3, timeout: int = 10) -> requests.Response:
    """HTTP GET that re-validates every redirect target against SSRF rules."""
    current = url
    for _ in range(max_redirects + 1):
        if not _is_safe_public_url(current):
            raise ValueError("Redirected or target URL is not a permitted public http/https host.")
        resp = requests.get(current, headers=_HEADERS, timeout=timeout, allow_redirects=False)
        if resp.is_redirect or resp.status_code in (301, 302, 303, 307, 308):
            loc = resp.headers.get("Location", "")
            if not loc:
                raise ValueError("Invalid redirect response without Location header.")
            current = urllib.parse.urljoin(current, loc)
            continue
        return resp
    raise ValueError("Too many redirects while fetching feed.")


def search_europepmc(query: str, max_results: int = 4) -> list[dict[str, Any]]:
    """Query the public Europe PMC REST API."""
    resp = requests.get(
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
        params={"query": query, "format": "json", "pageSize": max_results},
        headers=_HEADERS,
        timeout=10,
    )
    if not resp.ok:
        return []
    items = (resp.json().get("resultList") or {}).get("result") or []
    results: list[dict[str, Any]] = []
    for it in items:
        title = (it.get("title") or "").strip().rstrip(".")
        if not title:
            continue
        pmid = it.get("pmid")
        pmcid = it.get("pmcid")
        doi = it.get("doi")
        url = (
            f"https://europepmc.org/article/PMC/{pmcid}" if pmcid
            else f"https://doi.org/{doi}" if doi
            else f"https://europepmc.org/article/MED/{pmid}" if pmid
            else "https://europepmc.org/"
        )
        authors = (it.get("authorString") or "").strip()
        year = str(it.get("pubYear") or "")
        journal = (it.get("journalTitle") or "").strip()
        abstract = (it.get("abstractText") or "").strip()
        snippet = abstract[:360] if abstract else f"{journal} ({year}). {authors}"
        results.append(
            {
                "title": title,
                "url": url,
                "meta": f"Europe PMC · {year}" + (f" · {journal}" if journal else ""),
                "snippet": snippet,
                "source": "europepmc",
            }
        )
    return results


def fetch_hackernews_top(limit: int = 6, query: str = "") -> list[dict[str, Any]]:
    """Fetch top stories from the public Hacker News Firebase API."""
    resp = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=8)
    if not resp.ok:
        return []
    ids = resp.json()[: max(limit * 3, 18)]
    ql = (query or "").strip().lower()
    results: list[dict[str, Any]] = []
    for sid in ids:
        if len(results) >= limit:
            break
        try:
            item = requests.get(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json", timeout=5).json()
        except Exception:
            continue
        if not item or item.get("type") != "story" or not item.get("title"):
            continue
        title = item["title"]
        if ql and ql not in title.lower():
            continue
        url = item.get("url") or f"https://news.ycombinator.com/item?id={sid}"
        score = item.get("score", 0)
        comments = item.get("descendants", 0)
        results.append(
            {
                "title": title,
                "url": url,
                "meta": f"Hacker News · {score} pts · {comments} comments · by {item.get('by', 'anon')}",
                "snippet": f"HN discussion: https://news.ycombinator.com/item?id={sid}",
                "source": "hackernews",
            }
        )
    return results


def fetch_rss_feed(feed_url: str = "hn", limit: int = 6) -> list[dict[str, Any]]:
    """Parse a public RSS or Atom feed safely (supports preset keys: hn, python, langchain)."""
    resolved = _DEFAULT_RSS_FEEDS.get(feed_url.strip().lower(), feed_url.strip())
    resp = _safe_get(resolved, timeout=10)
    if not resp.ok:
        return []
    root = ET.fromstring(resp.text)
    results: list[dict[str, Any]] = []

    # RSS 2.0 <item>
    for item in root.findall(".//item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        desc = (item.findtext("description") or "").strip()
        if title:
            results.append(
                {
                    "title": title,
                    "url": link or resolved,
                    "meta": f"RSS · {pub}" if pub else "RSS Feed",
                    "snippet": desc[:320],
                    "source": "rss",
                }
            )
    if results:
        return results

    # Atom <entry>
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for entry in root.findall(".//atom:entry", ns)[:limit]:
        title = (entry.findtext("atom:title", "", ns) or "").strip()
        link_el = entry.find("atom:link", ns)
        link = link_el.attrib.get("href", "") if link_el is not None else ""
        updated = (entry.findtext("atom:updated", "", ns) or "").strip()
        summary = (entry.findtext("atom:summary", "", ns) or "").strip()
        if title:
            results.append(
                {
                    "title": title,
                    "url": link or resolved,
                    "meta": f"Atom · {updated[:10]}" if updated else "Atom Feed",
                    "snippet": summary[:320],
                    "source": "rss",
                }
            )
    return results


def fetch_worldbank_indicator(country: str = "WLD", indicator: str = "NY.GDP.MKTP.CD", limit: int = 5) -> list[dict[str, Any]]:
    """Fetch public World Bank Open Data indicator values (e.g., WLD, IND, USA)."""
    c = (country or "WLD").strip().upper()
    ind = (indicator or "NY.GDP.MKTP.CD").strip()
    if not re.fullmatch(r"[A-Z0-9;]{2,20}", c):
        raise ValueError("Invalid World Bank country code.")
    if not re.fullmatch(r"[A-Za-z0-9._-]{3,40}", ind):
        raise ValueError("Invalid World Bank indicator code.")
    resp = requests.get(
        f"https://api.worldbank.org/v2/country/{c}/indicator/{ind}",
        params={"format": "json", "per_page": limit},
        headers=_HEADERS,
        timeout=10,
    )
    if not resp.ok:
        return []
    payload = resp.json()
    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        return []
    results: list[dict[str, Any]] = []
    for row in payload[1]:
        val = row.get("value")
        year = row.get("date")
        ind_name = (row.get("indicator") or {}).get("value", ind)
        ctry_name = (row.get("country") or {}).get("value", c)
        if val is None:
            continue
        formatted = f"{val:,.2f}" if isinstance(val, (int, float)) else str(val)
        results.append(
            {
                "title": f"{ctry_name} — {ind_name} ({year})",
                "url": f"https://data.worldbank.org/indicator/{ind}?locations={c}",
                "meta": f"World Bank Open Data · {year}",
                "snippet": f"Value: {formatted} ({ind})",
                "source": "worldbank",
            }
        )
    return results


def fetch_sec_edgar_filings(ticker_or_cik: str = "AAPL", limit: int = 5) -> list[dict[str, Any]]:
    """Fetch recent public company filings from the SEC EDGAR submissions API."""
    key = (ticker_or_cik or "AAPL").strip().upper()
    if key in _SEC_CIK_MAP:
        cik, fallback_name = _SEC_CIK_MAP[key]
    elif key.isdigit():
        cik, fallback_name = key.zfill(10), f"CIK {key}"
    else:
        cik, fallback_name = _SEC_CIK_MAP["AAPL"]

    resp = requests.get(
        f"https://data.sec.gov/submissions/CIK{cik}.json",
        headers=_HEADERS,
        timeout=10,
    )
    if not resp.ok:
        return []
    data = resp.json()
    company = data.get("name") or fallback_name
    recent = ((data.get("filings") or {}).get("recent")) or {}
    forms = recent.get("form") or []
    dates = recent.get("filingDate") or []
    accessions = recent.get("accessionNumber") or []
    docs = recent.get("primaryDocument") or []
    descs = recent.get("primaryDocDescription") or []

    results: list[dict[str, Any]] = []
    cik_num = str(int(cik))
    for i in range(min(limit, len(forms))):
        acc_clean = (accessions[i] if i < len(accessions) else "").replace("-", "")
        doc = docs[i] if i < len(docs) else ""
        url = (
            f"https://www.sec.gov/Archives/edgar/data/{cik_num}/{acc_clean}/{doc}"
            if acc_clean and doc
            else f"https://www.sec.gov/edgar/browse/?CIK={cik}"
        )
        form = forms[i]
        date = dates[i] if i < len(dates) else ""
        desc = descs[i] if i < len(descs) else form
        results.append(
            {
                "title": f"{company} — Form {form} ({date})",
                "url": url,
                "meta": f"SEC EDGAR · CIK {cik}",
                "snippet": f"Filing description: {desc}. Public Domain US SEC filing.",
                "source": "sec",
            }
        )
    return results
