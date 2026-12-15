
"""
LLM provider configuration for PayAssist AI.

Supports:
1. Groq
2. OpenRouter

Provider credentials and model names are loaded from the project's
root .env file. API keys are never hardcoded in this module.
"""

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI


# Locate the PayAssist-AI project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from the root .env file.
load_dotenv(PROJECT_ROOT / ".env")


def get_llm(temperature: float = 0) -> Any:
    """
    Return the configured language model.

    Args:
        temperature: Controls response randomness.
                     0 gives more consistent responses.

    Returns:
        A configured LangChain chat model.

    Raises:
        ValueError: If the selected provider or its API key is missing.
    """

    provider = os.getenv("LLM_PROVIDER", "groq").strip().lower()

    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is missing. Add your Groq API key "
                "to the project's root .env file."
            )

        model = os.getenv(
            "GROQ_MODEL",
            "llama-3.3-70b-versatile"
        )

        return ChatGroq(
            model=model,
            api_key=api_key,
            temperature=temperature,
        )

    if provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENROUTER_API_KEY is missing. Add your OpenRouter API key "
                "to the project's root .env file."
            )

        model = os.getenv("OPENROUTER_MODEL")

        if not model:
            raise ValueError(
                "OPENROUTER_MODEL is missing. Add an OpenRouter model ID "
                "to the project's root .env file."
            )

        return ChatOpenAI(
            model=model,
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=temperature,
            default_headers={
                "X-Title": "PayAssist AI"
            },
        )

    raise ValueError(
        f"Unsupported LLM_PROVIDER: '{provider}'. "
        "Choose either 'groq' or 'openrouter'."
    )
