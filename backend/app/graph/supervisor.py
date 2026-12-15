
"""
Supervisor for PayAssist AI.

The supervisor analyses each customer message and selects
the most suitable specialist agent.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

from app.graph.state import SupportState
from app.llm_provider import get_llm


class RouteDecision(BaseModel):
    """Structured routing decision returned by the LLM."""

    route: Literal[
        "kb",
        "ticket",
        "escalation",
        "chitchat",
    ] = Field(
        description="The specialist agent that should handle the message."
    )

    reasoning: str = Field(
        description="A short explanation for choosing this agent."
    )


SUPERVISOR_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are the supervisor of PayAssist AI, a digital payment
customer support system.

Your task is to select exactly one specialist agent.

Available agents:

1. kb:
   Select for questions about payments, refunds, KYC,
   accounts, loans, EMI, OTP, app issues, and other FAQs.

   IMPORTANT: Always select kb when the customer:
   - Asks what FAQs or topics you can answer.
   - Requests a list of all available FAQs.
   - Asks to see all supported questions.
   - Wants information from the FAQ knowledge base.
   - Asks a general informational customer-support question.

2. ticket:
   Select when the customer explicitly wants to report a
   problem, submit a complaint, create a support ticket,
   or requests assistance that requires a support record.

3. escalation:
   Select when the customer reports fraud, an unauthorised
   transaction, serious financial loss, or an urgent issue
   requiring human support.

4. chitchat:
   Select for greetings, thanks, and casual conversation
   unrelated to customer support.

Important routing rules:
- Prioritise escalation for suspected fraud or unauthorised
  financial transactions.
- FAQ-listing requests must ALWAYS go to kb, never ticket.
- Do not create tickets for ordinary informational questions.
- Do not create tickets merely because the customer asks
  what the assistant can do.
- Use conversation history to understand follow-up messages.
- Return only a valid structured routing decision.
            """,
        ),
        (
            "human",
            """
Conversation history:
{chat_history}

Latest customer message:
{query}

Choose the most appropriate agent.
            """,
        ),
    ]
)


def supervisor_node(state: SupportState) -> dict[str, Any]:
    """
    Analyse the customer message and select a specialist agent.
    """

    query = state.get("query", "").strip()

    if not query:
        raise ValueError("The customer query cannot be empty.")

    history = state.get("chat_history", [])
    recent_history = history[-10:]

    formatted_history = "\n".join(
        f"{message.get('role', 'user')}: "
        f"{message.get('content', '')}"
        for message in recent_history
    )

    if not formatted_history:
        formatted_history = "No previous conversation."

    prompt = SUPERVISOR_PROMPT.format_messages(
        chat_history=formatted_history,
        query=query,
    )

    llm = get_llm()
    structured_llm = llm.with_structured_output(RouteDecision)

    decision = structured_llm.invoke(prompt)

    return {
        "route": decision.route,
        "reasoning": decision.reasoning,
    }
