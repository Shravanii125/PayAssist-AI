
"""
Build the ChromaDB knowledge base for PayAssist AI.

Reads FAQs from data/faqs.json and stores searchable
question-and-answer documents in a persistent ChromaDB collection.
"""

import json
from pathlib import Path

import chromadb


# Locate the PayAssist-AI project root.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Source FAQ file.
FAQ_FILE = PROJECT_ROOT / "data" / "faqs.json"

# ChromaDB storage location.
CHROMA_PATH = PROJECT_ROOT / "data" / "chroma_db"

# Collection name.
COLLECTION_NAME = "payassist_faqs"


def build_faq_index() -> int:
    """Load FAQs and insert or update them in ChromaDB."""

    if not FAQ_FILE.exists():
        raise FileNotFoundError(f"FAQ file not found: {FAQ_FILE}")

    with FAQ_FILE.open("r", encoding="utf-8") as file:
        faqs = json.load(file)

    if not isinstance(faqs, list) or not faqs:
        raise ValueError("The FAQ file must contain a non-empty list.")

    required_fields = {"id", "category", "question", "answer"}

    ids = []
    documents = []
    metadatas = []

    for faq in faqs:
        missing = required_fields - faq.keys()

        if missing:
            raise ValueError(
                f"FAQ {faq.get('id', 'unknown')} is missing: {missing}"
            )

        # Combine the question and answer for better retrieval.
        document = (
            f"Question: {faq['question']}\n"
            f"Answer: {faq['answer']}"
        )

        ids.append(str(faq["id"]))
        documents.append(document)

        metadatas.append(
            {
                "category": str(faq["category"]),
                "question": str(faq["question"]),
            }
        )

    # Create persistent ChromaDB storage.
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    # Reuse the collection if it already exists.
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    # Upsert adds new FAQs and updates existing ones.
    # It does not delete the existing collection.
    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
    )

    print("PayAssist AI FAQ indexing completed.")
    print(f"FAQs processed: {len(faqs)}")
    print(f"Documents in collection: {collection.count()}")
    print(f"ChromaDB location: {CHROMA_PATH}")

    return collection.count()


if __name__ == "__main__":
    build_faq_index()
