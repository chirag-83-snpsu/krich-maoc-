"""Self-Corrective RAG Agent implementing the diagrams in `images/`:
- simple_rag.png
- grade_documents.png
- check_hallucinations.png

Flow:
  START -> retrieve_documents -> grade_documents
    -> (any relevant?)
         No  -> no_response -> END
         Yes -> generate_answer -> check_hallucinations
                  -> (hallucinated & retries left?)
                       Yes -> generate_answer (retry with strict grounding)
                       No  -> END
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from utils.free_search import search_web_raw
from utils.models import model


class RelevanceGrade(BaseModel):
    """Binary relevance score for a retrieved document."""

    is_relevant: bool = Field(
        description="True if the document helps answer the user's question, else False."
    )
    reason: str = Field(description="Brief one-sentence explanation.")


class HallucinationGrade(BaseModel):
    """Check whether the generated answer is grounded in retrieved documents."""

    is_grounded: bool = Field(
        description="True if every factual claim in the answer is supported by the documents."
    )
    feedback: str = Field(
        description="If not grounded, describe what needs to be fixed or removed."
    )


class CorrectiveRAGState(TypedDict, total=False):
    question: str
    documents: list[dict]
    relevant_documents: list[dict]
    answer: str
    is_grounded: bool
    hallucination_feedback: str
    retries: int
    max_retries: int
    status: str


def retrieve_documents(state: CorrectiveRAGState) -> dict:
    """Retrieve supporting documents using free DuckDuckGo / Wikipedia search."""
    question = state["question"]
    docs = search_web_raw(question, max_results=4)
    return {
        "documents": docs,
        "retries": state.get("retries", 0),
        "max_retries": state.get("max_retries", 2),
        "status": f"retrieved_{len(docs)}_docs",
    }


def grade_documents(state: CorrectiveRAGState) -> dict:
    """Grade each retrieved document for relevance to the question."""
    question = state["question"]
    docs = state.get("documents", [])
    if not docs:
        return {"relevant_documents": [], "status": "no_docs_found"}

    grader = model.with_structured_output(RelevanceGrade)
    relevant: list[dict] = []
    for doc in docs:
        prompt = (
            f"Question: {question}\n\n"
            f"Document title: {doc.get('title', '')}\n"
            f"Document content: {doc.get('content', '')}\n\n"
            "Is this document relevant to answering the question?"
        )
        try:
            verdict = grader.invoke([HumanMessage(content=prompt)])
            if verdict.is_relevant:
                relevant.append({**doc, "grade_reason": verdict.reason})
        except Exception:
            # Fail open on structured-output hiccups from smaller free models
            relevant.append({**doc, "grade_reason": "included_fallback"})

    return {
        "relevant_documents": relevant,
        "status": f"graded_{len(relevant)}_of_{len(docs)}_relevant",
    }


def route_after_grading(state: CorrectiveRAGState) -> Literal["generate_answer", "no_response"]:
    if state.get("relevant_documents"):
        return "generate_answer"
    return "no_response"


def no_response(state: CorrectiveRAGState) -> dict:
    return {
        "answer": (
            "I could not find relevant, reliable sources to answer this question. "
            "Try rephrasing your query or providing more context."
        ),
        "is_grounded": True,
        "hallucination_feedback": "No relevant documents retrieved; refused to fabricate an answer.",
        "status": "no_relevant_docs",
    }


def _to_text(content) -> str:
    """Normalize string or Gemini block-list message content to plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(parts).strip()
    return str(content)


def generate_answer(state: CorrectiveRAGState) -> dict:
    question = state["question"]
    docs = state.get("relevant_documents", [])
    feedback = state.get("hallucination_feedback", "")
    retries = state.get("retries", 0)

    context = "\n\n".join(
        f"[{i}] {d.get('title', 'Untitled')} ({d.get('url', '')})\n{d.get('content', '')}"
        for i, d in enumerate(docs, start=1)
    )
    sys_msg = (
        "You are a strictly grounded assistant. Answer the user's question using ONLY "
        "the provided sources. Cite sources inline as [1], [2], etc. Do NOT invent facts."
    )
    if feedback:
        sys_msg += f"\n\nPrevious draft failed hallucination check: {feedback}. Fix it strictly."

    resp = model.invoke(
        [
            SystemMessage(content=sys_msg),
            HumanMessage(content=f"Question: {question}\n\nSources:\n{context}"),
        ]
    )
    return {
        "answer": _to_text(resp.content),
        "retries": retries + (1 if feedback else 0),
        "status": "answer_generated",
    }


def check_hallucinations(state: CorrectiveRAGState) -> dict:
    docs = state.get("relevant_documents", [])
    answer = state.get("answer", "")
    context = "\n\n".join(
        f"[{i}] {d.get('title', '')}: {d.get('content', '')}"
        for i, d in enumerate(docs, start=1)
    )
    checker = model.with_structured_output(HallucinationGrade)
    try:
        verdict = checker.invoke(
            [
                HumanMessage(
                    content=(
                        f"Sources:\n{context}\n\n"
                        f"Proposed Answer:\n{answer}\n\n"
                        "Check whether every factual claim in the answer is supported by the sources."
                    )
                )
            ]
        )
        return {
            "is_grounded": verdict.is_grounded,
            "hallucination_feedback": "" if verdict.is_grounded else verdict.feedback,
            "status": "grounded" if verdict.is_grounded else "hallucination_detected",
        }
    except Exception:
        return {
            "is_grounded": True,
            "hallucination_feedback": "",
            "status": "grounded_fallback",
        }


def route_after_hallucination_check(
    state: CorrectiveRAGState,
) -> Literal["generate_answer", "__end__"]:
    if state.get("is_grounded", True):
        return END
    if state.get("retries", 0) < state.get("max_retries", 2):
        return "generate_answer"
    return END


builder = StateGraph(CorrectiveRAGState)
builder.add_node("retrieve_documents", retrieve_documents)
builder.add_node("grade_documents", grade_documents)
builder.add_node("no_response", no_response)
builder.add_node("generate_answer", generate_answer)
builder.add_node("check_hallucinations", check_hallucinations)

builder.add_edge(START, "retrieve_documents")
builder.add_edge("retrieve_documents", "grade_documents")
builder.add_conditional_edges(
    "grade_documents",
    route_after_grading,
    {"generate_answer": "generate_answer", "no_response": "no_response"},
)
builder.add_edge("no_response", END)
builder.add_edge("generate_answer", "check_hallucinations")
builder.add_conditional_edges(
    "check_hallucinations",
    route_after_hallucination_check,
    {"generate_answer": "generate_answer", END: END},
)

graph = builder.compile()
