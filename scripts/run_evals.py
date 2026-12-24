"""Automated Evaluation Runner implementing `images/evals-conceptual.png`.

Pipeline:
  Dataset -> Application (LangGraph Agent) -> Evaluators -> Experiment Results (JSON)

Usage:
  .venv\\Scripts\\python.exe scripts/run_evals.py           # Run live evals with free LLM
  .venv\\Scripts\\python.exe scripts/run_evals.py --dry-run # Validate dataset & graph wiring offline
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.models import get_active_provider_info

EMAIL_TRIAGE_DATASET = [
    {
        "id": "email-1",
        "email_input": {
            "author": "deals@promo-blast.example",
            "to": "me@company.com",
            "subject": "50% off limited time sale!",
            "email_thread": "Click now for huge discounts on gadgets and accessories.",
        },
        "expected": "ignore",
    },
    {
        "id": "email-2",
        "email_input": {
            "author": "hr@company.com",
            "to": "all@company.com",
            "subject": "Reminder: Annual benefits enrollment closes Friday",
            "email_thread": "FYI, please review your benefits portal before Friday 5 PM.",
        },
        "expected": "notify",
    },
    {
        "id": "email-3",
        "email_input": {
            "author": "alice@company.com",
            "to": "me@company.com",
            "subject": "Can we meet tomorrow at 2 PM to review the API spec?",
            "email_thread": "Hi, are you free tomorrow at 2 PM for a 30-minute walkthrough?",
        },
        "expected": "respond",
    },
]

RAG_DATASET = [
    {
        "id": "rag-1",
        "question": "What is LangGraph used for?",
        "expected_keywords": ["agent", "workflow", "graph", "state"],
    }
]


def run_evals(dry_run: bool = False) -> dict:
    provider_info = get_active_provider_info()
    started = datetime.now().isoformat(timespec="seconds")
    results: list[dict] = []

    if dry_run or provider_info["provider"] == "unconfigured":
        # Verify graph modules import & compile cleanly without making live API calls
        from agents.corrective_rag.graph import graph as rag_graph
        from agents.email_agent.graph import graph as email_graph

        for ex in EMAIL_TRIAGE_DATASET:
            results.append(
                {
                    "id": ex["id"],
                    "suite": "email_triage",
                    "mode": "dry_run",
                    "expected": ex["expected"],
                    "graph_ready": email_graph is not None,
                    "score": None,
                }
            )
        for ex in RAG_DATASET:
            results.append(
                {
                    "id": ex["id"],
                    "suite": "corrective_rag",
                    "mode": "dry_run",
                    "expected_keywords": ex["expected_keywords"],
                    "graph_ready": rag_graph is not None,
                    "score": None,
                }
            )
        summary = {
            "timestamp": started,
            "mode": "dry_run",
            "provider": provider_info,
            "total_examples": len(results),
            "note": (
                "Dry-run completed. Configure GEMINI_API_KEY, GROQ_API_KEY, "
                "OPENROUTER_API_KEY, or Ollama in .env for live scored evaluations."
            ),
            "results": results,
        }
    else:
        from agents.corrective_rag.graph import graph as rag_graph
        from agents.email_agent.graph import graph as email_graph

        # 1. Email triage routing evaluator
        for ex in EMAIL_TRIAGE_DATASET:
            t0 = time.perf_counter()
            try:
                out = email_graph.invoke({"email_input": ex["email_input"]})
                actual = out.get("classification_decision", "unknown")
                score = 1.0 if actual == ex["expected"] else 0.0
                error = None
            except Exception as exc:
                actual = "error"
                score = 0.0
                error = str(exc)
            results.append(
                {
                    "id": ex["id"],
                    "suite": "email_triage",
                    "mode": "live",
                    "expected": ex["expected"],
                    "actual": actual,
                    "score": score,
                    "latency_s": round(time.perf_counter() - t0, 2),
                    "error": error,
                }
            )

        # 2. Corrective RAG grounding & keyword evaluator
        for ex in RAG_DATASET:
            t0 = time.perf_counter()
            try:
                out = rag_graph.invoke({"question": ex["question"]})
                answer = str(out.get("answer", "")).lower()
                hits = sum(1 for kw in ex["expected_keywords"] if kw in answer)
                score = round(hits / max(len(ex["expected_keywords"]), 1), 2)
                grounded = bool(out.get("is_grounded", False))
                error = None
            except Exception as exc:
                score = 0.0
                grounded = False
                error = str(exc)
            results.append(
                {
                    "id": ex["id"],
                    "suite": "corrective_rag",
                    "mode": "live",
                    "score": score,
                    "grounded": grounded,
                    "latency_s": round(time.perf_counter() - t0, 2),
                    "error": error,
                }
            )

        scores = [r["score"] for r in results if r["score"] is not None]
        summary = {
            "timestamp": started,
            "mode": "live",
            "provider": provider_info,
            "total_examples": len(results),
            "avg_score": round(sum(scores) / max(len(scores), 1), 2),
            "results": results,
        }

    out_path = ROOT / "eval_results.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run automated LangGraph 101 evaluations.")
    parser.add_argument("--dry-run", action="store_true", help="Skip live LLM calls.")
    args = parser.parse_args()
    summary = run_evals(dry_run=args.dry_run)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
