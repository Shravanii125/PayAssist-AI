
"""
FAQ retrieval system for PayAssist AI.

Searches the persistent ChromaDB collection and returns
the most relevant FAQ documents with their answers.
"""

from pathlib import Path
from typing import Any

import chromadb


# Locate the PayAssist AI project root.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# ChromaDB storage location.
CHROMA_PATH = PROJECT_ROOT / "data" / "chroma_db"

# Collection created by build_index.py.
COLLECTION_NAME = "payassist_faqs"


def get_collection():
    """Connect to the existing ChromaDB FAQ collection."""

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    try:
        collection = client.get_collection(
            name=COLLECTION_NAME
        )

    except Exception as exc:
        raise RuntimeError(
            "FAQ collection not found. "
            "Run the FAQ indexing process first."
        ) from exc

    return collection


def retrieve(
    query: str,
    n_results: int = 3,
) -> list[dict[str, Any]]:
    """
    Retrieve relevant FAQs for a customer query.

    Args:
        query: Customer's question.
        n_results: Maximum number of results.

    Returns:
        FAQ results containing ID, question, answer,
        category, document, and distance.
    """

    query = query.strip()

    if not query:
        raise ValueError(
            "Search query cannot be empty."
        )

    if n_results < 1:
        raise ValueError(
            "n_results must be at least 1."
        )

    collection = get_collection()

    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(
            n_results,
            collection.count()
        ),
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    retrieved_faqs = []

    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for faq_id, document, metadata, distance in zip(
        ids,
        documents,
        metadatas,
        distances,
    ):

        # Extract the answer from the stored document.
        _, separator, answer = document.partition(
            "\nAnswer: "
        )

        retrieved_faqs.append(
            {
                "id": faq_id,
                "document": document,
                "category": metadata.get(
                    "category",
                    "general"
                ),
                "question": metadata.get(
                    "question",
                    ""
                ),
                "answer": (
                    answer.strip()
                    if separator
                    else ""
                ),
                "distance": float(distance),
            }
        )

    return retrieved_faqs
