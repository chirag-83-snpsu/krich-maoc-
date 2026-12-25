"""Email Triage & Response Agent with Memory & HITL.

Implements the architecture shown in:
  - images/email_agent.png
  - images/email_agent_memory.png

Flow:
  START -> load_memory -> triage_router
    - ignore  -> END
    - notify  -> human_input (interrupt) -> response_agent -> create_memory -> END
    - respond -> response_agent -> create_memory -> END

Uses lazy model binding so imports succeed cleanly even before API keys are set.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field

from platform_db import append_workspace_memory, list_workspace_memories
from utils.models import model

load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env", override=False)


class RouterSchema(BaseModel):
    """Analyze the unread email and route it according to its content."""

    reasoning: str = Field(
        description="Step-by-step reasoning behind the classification."
    )
    classification: Literal["ignore", "respond", "notify"] = Field(
        description="The classification of an email: 'ignore' for irrelevant emails, "
        "'notify' for important information that doesn't need a response, "
        "'respond' for emails that need a reply",
    )


# --- Tools ---
@tool
def schedule_meeting(
    attendees: list[str],
    subject: str,
    duration_minutes: int,
    preferred_day: datetime,
    start_time: int,
) -> str:
    """Schedule a calendar meeting."""
    date_str = preferred_day.strftime("%A, %B %d, %Y")
    return (
        f"Meeting '{subject}' scheduled on {date_str} at {start_time} "
        f"for {duration_minutes} minutes with {len(attendees)} attendees"
    )


@tool
def check_calendar_availability(day: str) -> str:
    """Check calendar availability for a given day."""
    return f"Available times on {day}: 9:00 AM, 2:00 PM, 4:00 PM"


@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Write and send an email."""
    return f"Email sent to {to} with subject '{subject}' and content: {content}"


@tool
class Done(BaseModel):
    """E-mail has been sent."""

    done: bool


tools = [schedule_meeting, check_calendar_availability, write_email, Done]
tools_by_name = {t.name: t for t in tools}


# --- Workspace-scoped persistent memory (cross-thread, tenant-isolated) ---
def _resolve_ws(config: RunnableConfig | None) -> str:
    ws_id = ((config or {}).get("configurable") or {}).get("workspace_id")
    return str(ws_id).strip() if ws_id else "_standalone"


def _read_memories(workspace_id: str) -> list[str]:
    return list_workspace_memories(workspace_id, namespace="email", limit=25)


def _append_memory(workspace_id: str, note: str) -> None:
    append_workspace_memory(workspace_id, note, namespace="email", keep_last=25)


# --- State definitions ---
class StateInput(TypedDict):
    email_input: dict


class State(MessagesState):
    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]
    classification_reasoning: str
    loaded_memory: str
    human_feedback: str


# --- Response Agent Subgraph ---
action_instructions = """
< Role >
You are a top-notch executive assistant who cares about helping your executive perform as well as possible.
</ Role >

< Saved Memory & Preferences >
{memory}
</ Saved Memory & Preferences >

< Tools >
1. write_email(to, subject, content) - Send emails to specified recipients
2. schedule_meeting(attendees, subject, duration_minutes, preferred_day, start_time) - Schedule calendar meetings
3. check_calendar_availability(day) - Check available time slots for a given day
4. Done - E-mail has been sent
</ Tools >

< Instructions >
1. Carefully analyze the email content and purpose.
2. For meeting requests, use check_calendar_availability first, then schedule_meeting if committing.
3. Draft a concise, professional response using write_email. Today's date is {today}.
4. After sending the email, call the Done tool to indicate completion.
</ Instructions >
"""


def llm_call(state: State):
    llm_with_tools = model.bind_tools(tools)
    memory_text = state.get("loaded_memory") or "No prior preferences saved yet."
    system_prompt = action_instructions.format(
        today=datetime.now().strftime("%Y-%m-%d"),
        memory=memory_text,
    )
    return {
        "messages": [
            llm_with_tools.invoke(
                [{"role": "system", "content": system_prompt}] + state["messages"]
            )
        ]
    }


def tool_node(state: State):
    result = []
    for tool_call in state["messages"][-1].tool_calls:
        t = tools_by_name[tool_call["name"]]
        observation = t.invoke(tool_call["args"])
        result.append(
            {"role": "tool", "content": observation, "tool_call_id": tool_call["id"]}
        )
    return {"messages": result}


def should_continue(state: State) -> Literal["Action", "__end__"]:
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls:
            if tool_call["name"] == "Done":
                return END
        return "Action"
    return END


agent_builder = StateGraph(State)
agent_builder.add_node("agent", llm_call)
agent_builder.add_node("tools", tool_node)
agent_builder.add_edge(START, "agent")
agent_builder.add_conditional_edges(
    "agent",
    should_continue,
    {"Action": "tools", END: END},
)
agent_builder.add_edge("tools", "agent")
response_agent = agent_builder.compile()


# --- Memory & Triage Nodes ---
def load_memory(state: State, config: RunnableConfig) -> dict:
    ws_id = _resolve_ws(config)
    memories = _read_memories(ws_id)
    return {"loaded_memory": "\n".join(f"- {m}" for m in memories) if memories else ""}


def parse_email(email_input: dict) -> tuple[str, str, str, str]:
    return (
        email_input.get("author", "unknown@example.com"),
        email_input.get("to", "me@example.com"),
        email_input.get("subject", "(no subject)"),
        email_input.get("email_thread", ""),
    )


def format_email_markdown(subject: str, author: str, to: str, email_thread: str) -> str:
    return f"\n**Subject**: {subject}\n**From**: {author}\n**To**: {to}\n\n{email_thread}\n\n---\n"


triage_instructions = """
< Role >
Your role is to triage incoming emails based on the instructions below.
</ Role >

< Instructions >
Categorize each email into one of three categories:
1. ignore - Marketing newsletters, spam, promotional emails, irrelevant FYI threads
2. notify - Important updates that do NOT require an email reply (HR reminders, deployments, out-of-office)
3. respond - Direct questions, meeting requests, urgent bugs, manager/client requests
</ Instructions >
"""


def triage_router(state: State) -> Command[Literal["response_agent", "human_input", "__end__"]]:
    author, to, subject, email_thread = parse_email(state["email_input"])
    memory_note = state.get("loaded_memory", "")
    user_prompt = (
        f"From: {author}\nTo: {to}\nSubject: {subject}\n{email_thread}\n\n"
        f"User memory:\n{memory_note or 'None'}"
    )
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    llm_router = model.with_structured_output(RouterSchema)
    result = llm_router.invoke(
        [
            {"role": "system", "content": triage_instructions},
            {"role": "user", "content": user_prompt},
        ]
    )

    if result.classification == "respond":
        return Command(
            goto="response_agent",
            update={
                "classification_decision": "respond",
                "classification_reasoning": result.reasoning,
                "messages": [
                    {"role": "user", "content": f"Respond to the email: {email_markdown}"}
                ],
            },
        )
    if result.classification == "notify":
        return Command(
            goto="human_input",
            update={
                "classification_decision": "notify",
                "classification_reasoning": result.reasoning,
                "messages": [
                    {"role": "user", "content": f"Notification email: {email_markdown}"}
                ],
            },
        )
    return Command(
        goto=END,
        update={
            "classification_decision": "ignore",
            "classification_reasoning": result.reasoning,
        },
    )


def human_input(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Pause for human guidance on 'notify' emails (per email_agent_memory.png)."""
    subject = state["email_input"].get("subject", "(no subject)")
    feedback = interrupt(
        f"Email marked as NOTIFY: '{subject}'. Reply with instructions to respond, or 'skip' to close."
    )
    if str(feedback).strip().lower() in ("", "skip", "ignore", "ok", "done"):
        return Command(goto=END, update={"human_feedback": str(feedback)})
    return Command(
        goto="response_agent",
        update={
            "human_feedback": str(feedback),
            "messages": [{"role": "user", "content": f"Human instruction: {feedback}"}],
        },
    )


def create_memory(state: State, config: RunnableConfig) -> dict:
    """Persist a concise summary note strictly scoped to the active workspace."""
    ws_id = _resolve_ws(config)
    author, _, subject, _ = parse_email(state["email_input"])
    decision = state.get("classification_decision", "unknown")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    _append_memory(ws_id, f"[{timestamp}] ({decision}) Email from {author}: {subject}")
    return {"loaded_memory": "\n".join(f"- {m}" for m in _read_memories(ws_id))}


overall_workflow = (
    StateGraph(State, input_schema=StateInput)
    .add_node("load_memory", load_memory)
    .add_node("triage_router", triage_router)
    .add_node("human_input", human_input)
    .add_node("response_agent", response_agent)
    .add_node("create_memory", create_memory)
    .add_edge(START, "load_memory")
    .add_edge("load_memory", "triage_router")
    .add_edge("response_agent", "create_memory")
    .add_edge("create_memory", END)
)

graph = overall_workflow.compile()
