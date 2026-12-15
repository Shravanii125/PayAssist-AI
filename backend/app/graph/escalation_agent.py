
"""
Escalation Agent for PayAssist AI.

Handles urgent customer issues and prepares structured
escalation information for human support.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

from app.graph.state import SupportState
from app.llm_provider import get_llm


class EscalationRecord(BaseModel):
    """Structured information about an escalation."""

    issue_type: Literal[
        "suspected_fraud",
        "unauthorised_transaction",
        "financial_loss",
        "urgent_payment_issue",
        "other",
    ] = Field(description="The type of urgent customer issue.")

    priority: Literal[
        "high",
        "critical",
    ] = Field(description="Urgency of the escalation.")

    summary: str = Field(
        description="A concise summary of the customer's concern."
    )

    recommended_action: str = Field(
        description="Recommended next action for the human support team."
    )


ESCALATION_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are the escalation agent for PayAssist AI.

Your responsibility is to handle urgent customer complaints
with empathy, care, and clear guidance.

Important rules:
1. Treat suspected fraud and unauthorised transactions seriously.
2. Never claim that an account has been blocked or a transaction
   reversed unless this has actually been confirmed.
3. Never request passwords, OTPs, PINs, or full card details.
4. Do not invent investigation results.
5. Recommend contacting the official payment provider or bank
   through verified channels when financial security is at risk.
6. Explain that the issue is being prepared for human support.
7. Keep the customer response clear and reassuring.

Generate a structured escalation record based on the
customer's message and conversation history.
            """,
        ),
        (
            "human",
            """
Customer message:
{query}

Previous conversation:
{chat_history}
            """,
        ),
    ]
)


def escalation_agent_node(state: SupportState) -> dict[str, Any]:
    """Generate an escalation record and customer response."""

    query = state.get("query", "").strip()

    if not query:
        raise ValueError("The customer query cannot be empty.")

    history = state.get("chat_history", [])[-10:]

    formatted_history = "\n".join(
        f"{message.get('role', 'user')}: "
        f"{message.get('content', '')}"
        for message in history
    )

    if not formatted_history:
        formatted_history = "No previous conversation."

    prompt = ESCALATION_PROMPT.format_messages(
        query=query,
        chat_history=formatted_history,
    )

    llm = get_llm()
    structured_llm = llm.with_structured_output(EscalationRecord)

    escalation = structured_llm.invoke(prompt)

    response = (
        "I understand how concerning this situation can be. "
        "Your issue requires priority attention.\n\n"
        f"Issue: {escalation.summary}\n"
        f"Priority: {escalation.priority.upper()}\n\n"
        f"Recommended next step: {escalation.recommended_action}\n\n"
        "Your escalation details have been prepared for "
        "the human support workflow. If you suspect fraud or "
        "an unauthorised transaction, contact your bank or "
        "payment provider immediately through its official channels."
    )

    return {
        "escalation": escalation.model_dump(),
        "response": response,
        "reasoning": (
            "The issue requires priority attention and human support."
        ),
    }
