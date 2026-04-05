from __future__ import annotations

import re
from pathlib import Path

from .retriever import get_collection, DOCUMENTS_DIR


def chunk_markdown(text: str, source: str) -> list[dict]:
    """Split markdown by ## headers into chunks with metadata."""
    sections = re.split(r"(?=^## )", text, flags=re.MULTILINE)
    chunks = []

    for section in sections:
        section = section.strip()
        if not section:
            continue

        lines = section.split("\n")
        header = lines[0].lstrip("#").strip() if lines[0].startswith("#") else ""
        content = "\n".join(lines[1:]).strip() if len(lines) > 1 else section

        if len(content) < 50:
            continue

        chunks.append({
            "content": content,
            "metadata": {"source": source, "section": header},
        })

    return chunks


def ingest_documents() -> int:
    """Ingest all markdown documents into ChromaDB."""
    collection = get_collection()

    existing = collection.count()
    if existing > 0:
        all_ids = collection.get()["ids"]
        if all_ids:
            collection.delete(ids=all_ids)

    all_chunks: list[dict] = []
    for md_file in DOCUMENTS_DIR.glob("*.md"):
        text = md_file.read_text()
        chunks = chunk_markdown(text, source=md_file.stem)
        all_chunks.extend(chunks)

    if not all_chunks:
        return 0

    collection.add(
        documents=[c["content"] for c in all_chunks],
        metadatas=[c["metadata"] for c in all_chunks],
        ids=[f"chunk_{i}" for i in range(len(all_chunks))],
    )

    return len(all_chunks)


if __name__ == "__main__":
    count = ingest_documents()
    print(f"Ingested {count} chunks into ChromaDB")
