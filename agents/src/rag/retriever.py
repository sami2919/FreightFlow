from __future__ import annotations

from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

from ..config import config

DOCUMENTS_DIR = Path(__file__).parent / "documents"
CHROMA_DIR = Path(__file__).parent.parent.parent.parent / "data" / "chroma"


def get_embedding_fn() -> OpenAIEmbeddingFunction:
    return OpenAIEmbeddingFunction(
        api_key=config.openai_api_key,
        model_name="text-embedding-3-small",
    )


def get_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(
        name="freight_knowledge",
        embedding_function=get_embedding_fn(),
    )


def query_knowledge_base(query: str, n_results: int = 3) -> list[dict]:
    """Query the freight knowledge base and return relevant chunks."""
    collection = get_collection()
    results = collection.query(query_texts=[query], n_results=n_results)

    chunks = []
    for i, doc in enumerate(results["documents"][0]):
        chunks.append({
            "content": doc,
            "source": results["metadatas"][0][i].get("source", "unknown"),
            "section": results["metadatas"][0][i].get("section", ""),
        })
    return chunks
