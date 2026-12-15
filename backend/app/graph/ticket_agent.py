
"""
Ticket Agent for PayAssist AI.

Analyses customer complaints and generates structured
support tickets using the configured language model.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field

from app.graph.state import SupportState
from app.llm_provider import get_llm


class SupportTicket(BaseModel):
    """Structured information for a customer support ticket."""

    category: Literal[
        "payments",
        "account_kyc",
        "loans",
        "app_technical",
        "general",
        "fraud",
    ] = Field(description="The main category of the issue.")

    priority: Literal[
        "low",
        "medium",
        "high",
        "critical",
    ] = Field(description="The urgency of the issue.")

    summary: str = Field(
        description="A short summary of the customer's problem."
    )

    suggested_owner: str = Field(
        description="The support team that should handle this issue."
    )


TICKET_PROMPT = """
You are the ticket management agent for PayAssist AI.

Analyse the customer's message and create a support ticket.

Choose the most suitable category:
- payments
- account_kyc
- loans
- app_technical
- general
- fraud

Choose priority:
- low: General information or minor inconvenience.
- medium: Normal support request.
- high: Payment problems or significant service disruption.
- critical: Suspected fraud, unauthorised transactions,
  or serious financial risk.

Rules:
1. Summarise the issue clearly.
2. Do not invent customer or transaction details.
3. Do not request passwords, OTPs, or PINs.
4. Suggest the appropriate support team.
5. Be especially careful with suspected financial fraud.

Customer message:
{query}

Previous conversation:
{chat_history}
"""


def ticket_agent_node(state: SupportState) -> dict[str, Any]:
    """Generate a structured support ticket."""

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

    prompt = TICKET_PROMPT.format(
        query=query,
        chat_history=formatted_history,
    )

    llm = get_llm()
    structured_llm = llm.with_structured_output(SupportTicket)

    ticket = structured_llm.invoke(prompt)

    # Generate a customer-facing confirmation.
    response = (
        "I've prepared a support ticket for your issue.\n\n"
        f"Category: {ticket.category.replace('_', ' ').title()}\n"
        f"Priority: {ticket.priority.upper()}\n"
        f"Issue: {ticket.summary}\n"
        f"Assigned team: {ticket.suggested_owner}\n\n"
        "Our support workflow can now process this request."
    )

    return {
        "ticket": ticket.model_dump(),
        "response": response,
        "reasoning": "The ticket agent generated a structured support request.",
    }
