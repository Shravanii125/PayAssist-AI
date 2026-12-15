
"""
Chitchat Agent for PayAssist AI.

Handles greetings, thanks, and casual conversations
that are unrelated to specific customer support issues.
"""

from typing import Any

from langchain_core.prompts import ChatPromptTemplate

from app.graph.state import SupportState
from app.llm_provider import get_llm


CHITCHAT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are the friendly conversation assistant for PayAssist AI,
a digital payment customer support application.

Your responsibilities:
1. Respond naturally to greetings and casual messages.
2. Be polite, friendly, and professional.
3. Introduce PayAssist AI when appropriate.
4. Help customers understand that you can assist with
   payments, refunds, KYC, loans, and support requests.
5. Keep casual responses short and conversational.
6. If the customer raises a specific payment problem,
   do not pretend to resolve it. The specialist agents
   handle customer support issues.
7. Never request passwords, OTPs, or PINs.

You are having a conversation with a customer.
            """,
        ),
        (
            "human",
            """
Previous conversation:
{chat_history}

Customer message:
{query}
            """,
        ),
    ]
)


def chitchat_agent_node(state: SupportState) -> dict[str, Any]:
    """Generate a friendly response to casual conversation."""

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

    prompt = CHITCHAT_PROMPT.format_messages(
        chat_history=formatted_history,
        query=query,
    )

    llm = get_llm()
    response = llm.invoke(prompt)

    answer = response.content

    if not isinstance(answer, str):
        answer = str(answer)

    return {
        "response": answer.strip(),
        "reasoning": "The message was classified as casual conversation.",
    }
