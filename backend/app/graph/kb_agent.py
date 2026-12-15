
"""
Knowledge Base Agent for PayAssist AI.

Retrieves relevant FAQs from ChromaDB and uses the LLM
to generate accurate, context-grounded customer responses.

Also supports listing all available FAQs directly.
"""

import json
import re
from pathlib import Path
from typing import Any

from langchain_core.prompts import ChatPromptTemplate

from app.graph.state import SupportState
from app.llm_provider import get_llm
from app.rag.retriever import retrieve


# Locate the project's FAQ data file.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
FAQ_FILE = PROJECT_ROOT / "data" / "faqs.json"


KB_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are the Knowledge Base support agent for PayAssist AI,
a digital payments customer support application.

Answer customer questions using the supplied FAQ context.

Rules:
1. Use the FAQ context as your primary source of information.
2. Never invent payment policies, timelines, or procedures.
3. If the context does not contain enough information,
   clearly say so.
4. Be polite, empathetic, and easy to understand.
5. Give practical steps when the FAQ provides them.
6. Never ask customers to share passwords, OTPs, PINs,
   or full card details.
7. Keep answers concise but helpful.

FAQ context:
{context}
            """,
        ),
        (
            "human",
            """
Previous conversation:
{chat_history}

Customer question:
{query}

Provide a helpful answer based on the FAQ context.
            """,
        ),
    ]
)


def is_faq_listing_request(query: str) -> bool:
    """Identify requests asking to see the available FAQ list."""

    normalized_query = query.lower().strip()

    # Remove punctuation and normalise whitespace.
    normalized_query = re.sub(
        r"[^a-z0-9\s]",
        " ",
        normalized_query,
    )
    normalized_query = " ".join(normalized_query.split())

    listing_phrases = [
        "all faq",
        "all the faq",
        "all available faq",
        "list faq",
        "list of faq",
        "list all faq",
        "show faq",
        "show all faq",
        "show me faq",
        "show me all faq",
        "available faq",
        "what faq",
        "what are the faq",
        "which faq",
        "which faqs",
        "faq questions",
        "faq you are aware of",
        "faqs you are aware of",
        "all questions you can answer",
        "questions you are aware of",
        "what can you help me with",
        "what topics can you help",
        "what topics do you support",
    ]

    return any(
        phrase in normalized_query
        for phrase in listing_phrases
    )


def load_all_faqs() -> list[dict[str, Any]]:
    """Load all FAQ entries from the project's JSON file."""

    if not FAQ_FILE.exists():
        raise FileNotFoundError(
            f"FAQ data file not found: {FAQ_FILE}"
        )

    with FAQ_FILE.open("r", encoding="utf-8") as file:
        faqs = json.load(file)

    if not isinstance(faqs, list):
        raise ValueError("FAQ data must be a JSON list.")

    return faqs


def format_all_faqs(faqs: list[dict[str, Any]]) -> str:
    """Format all FAQs into a readable customer-facing response."""

    category_names = {
        "account_kyc": "Account and KYC",
        "payments": "Payments",
        "loans": "Loans",
        "app_technical": "App Technical Issues",
        "general": "General",
    }

    grouped_faqs: dict[str, list[dict[str, Any]]] = {}

    for faq in faqs:
        category = faq.get("category", "general")
        grouped_faqs.setdefault(category, []).append(faq)

    lines = [
        f"Here are all **{len(faqs)} FAQs** currently available "
        "in the PayAssist AI knowledge base:\n"
    ]

    for category, category_faqs in grouped_faqs.items():
        category_title = category_names.get(
            category,
            category.replace("_", " ").title(),
        )

        lines.append(f"\n### {category_title}\n")

        for index, faq in enumerate(category_faqs, start=1):
            lines.append(f"{index}. {faq['question']}")

    lines.append(
        "\n\nYou can ask me any of these questions, "
        "and I'll help you using the available FAQ information."
    )

    return "\n".join(lines)


def kb_agent_node(state: SupportState) -> dict[str, Any]:
    """Retrieve FAQ information and generate a customer response."""

    query = state.get("query", "").strip()

    if not query:
        raise ValueError("The customer query cannot be empty.")

    # SPECIAL CASE: Customer requests the complete FAQ list.
    if is_faq_listing_request(query):
        all_faqs = load_all_faqs()

        answer = format_all_faqs(all_faqs)

        sources = [
            {
                "id": faq["id"],
                "question": faq["question"],
                "category": faq["category"],
            }
            for faq in all_faqs
        ]

        return {
            "response": answer,
            "kb_sources": sources,
            "reasoning": (
                f"Listed all {len(all_faqs)} FAQs directly "
                "from the knowledge base."
            ),
        }

    # NORMAL FAQ SEARCH: Retrieve the three most relevant documents.
    results = retrieve(query, n_results=3)

    relevant_results = [
        result
        for result in results
        if result.get("distance", 999) < 0.85
    ]

    # If no useful FAQ is available, request ticket creation.
    if not relevant_results:
        return {
            "route": "ticket",
            "reasoning": (
                "No sufficiently relevant FAQ was found. "
                "The request will be handled by the ticket agent."
            ),
            "kb_sources": [],
        }

    # Prepare FAQ context for the language model.
    context = "\n\n".join(
        (
            f"FAQ ID: {result['id']}\n"
            f"Category: {result['category']}\n"
            f"Question: {result['question']}\n"
            f"Answer: {result['answer']}"
        )
        for result in relevant_results
    )

    # Format recent conversation history.
    history = state.get("chat_history", [])[-10:]

    formatted_history = "\n".join(
        f"{message.get('role', 'user')}: "
        f"{message.get('content', '')}"
        for message in history
    )

    if not formatted_history:
        formatted_history = "No previous conversation."

    prompt = KB_PROMPT.format_messages(
        context=context,
        chat_history=formatted_history,
        query=query,
    )

    # Generate the final answer using the configured LLM.
    llm = get_llm()
    response = llm.invoke(prompt)

    answer = response.content

    if not isinstance(answer, str):
        answer = str(answer)

    # Preserve FAQ references for the frontend.
    sources = [
        {
            "id": result["id"],
            "question": result["question"],
            "category": result["category"],
            "distance": result["distance"],
        }
        for result in relevant_results
    ]

    return {
        "response": answer.strip(),
        "kb_sources": sources,
    }
