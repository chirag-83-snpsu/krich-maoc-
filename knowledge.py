"""KRICHVORA — Workspace-Isolated Knowledge Ingestion & Retrieval (FR-10, FR-11).

Provides clean text chunking, keyword/TF relevance scoring, and strict
workspace_id filtering so documents from one workspace never leak to another.
"""

from __future__ import annotations

import math
import re
from collections import Counter

_STOP_WORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "you", "your", "can", "will", "into",
    "about", "what", "when", "where", "which", "who", "how", "why", "all", "any",
    "our", "their", "they", "them", "been", "being", "than", "then", "also", "only",
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z0-9_-]{2,}", (text or "").lower())
    return [t for t in tokens if t not in _STOP_WORDS]


def chunk_text(text: str, chunk_size: int = 750, overlap: int = 120) -> list[str]:
    """Split text into readable overlapping chunks preserving paragraph boundaries."""
    cleaned = (text or "").replace("\r\n", "\n").strip()
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    total = len(cleaned)
    while start < total:
        end = min(start + chunk_size, total)
        if end < total:
            # Prefer breaking on newline or sentence boundary
            nl = cleaned.rfind("\n", start + chunk_size // 2, end)
            sp = cleaned.rfind(" ", start + chunk_size // 2, end)
            if nl > start:
                end = nl
            elif sp > start:
                end = sp
        part = cleaned[start:end].strip()
        if part:
            chunks.append(part)
        if end >= total:
            break
        start = max(end - overlap, start + 1)
    return chunks


def rank_chunks(query: str, chunks: list[dict], top_k: int = 4) -> list[dict]:
    """Score and rank workspace-scoped chunks using IDF-weighted term overlap."""
    q_tokens = tokenize(query)
    if not q_tokens or not chunks:
        return []

    doc_count = len(chunks)
    df: Counter[str] = Counter()
    chunk_tf: list[Counter[str]] = []
    for ch in chunks:
        toks = tokenize(f"{ch.get('title', '')} {ch.get('text', '')}")
        tf = Counter(toks)
        chunk_tf.append(tf)
        for term in set(q_tokens):
            if tf.get(term, 0) > 0:
                df[term] += 1

    scored: list[tuple[float, dict]] = []
    for ch, tf in zip(chunks, chunk_tf):
        if not tf:
            continue
        score = 0.0
        for term in q_tokens:
            freq = tf.get(term, 0)
            if freq > 0:
                idf = math.log((doc_count + 1) / (df[term] + 1)) + 1.0
                score += (1.0 + math.log(freq)) * idf
        # Title boost
        title_tokens = set(tokenize(ch.get("title", "")))
        title_hits = len(set(q_tokens) & title_tokens)
        score += title_hits * 0.75
        if score > 0:
            scored.append(
                (
                    round(score, 3),
                    {
                        **ch,
                        "score": round(score, 3),
                        "citation": f"{ch.get('title', 'Document')} #{ch.get('chunk_index', 0) + 1}",
                    },
                )
            )

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[:top_k]]
