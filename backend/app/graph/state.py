
"""
Shared state definition for the PayAssist AI LangGraph workflow.

Every agent reads from and writes to this common state.
"""

from typing import Any, Literal, TypedDict


# Routes available to the supervisor.
AgentRoute = Literal[
    "kb",
    "ticket",
    "escalation",
    "chitchat",
]


class SupportState(TypedDict, total=False):
    """
    State passed between the supervisor and specialist agents.

    Attributes:
        query: Latest customer message.
        session_id: Unique conversation identifier.
        chat_history: Previous messages in the conversation.
        route: Agent selected by the supervisor.
        reasoning: Explanation for the routing decision.
        response: Final response returned to the customer.
        kb_sources: FAQ documents retrieved from ChromaDB.
        ticket: Generated support ticket information.
        escalation: Escalation record information.
        metadata: Additional execution details.
        error: Error message, if an operation fails.
    """

    query: str
    session_id: str

    chat_history: list[dict[str, str]]

    route: AgentRoute
    reasoning: str

    response: str

    kb_sources: list[dict[str, Any]]

    ticket: dict[str, Any]
    escalation: dict[str, Any]

    metadata: dict[str, Any]

    error: str
