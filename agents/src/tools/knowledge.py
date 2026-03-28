from __future__ import annotations

from langchain_core.tools import tool

from ..rag.retriever import query_knowledge_base


@tool
def get_freight_knowledge(query: str) -> str:
    """Look up freight industry knowledge — FMCSA rules, carrier vetting
    criteria, market rate benchmarks, or warehouse procedures."""
    chunks = query_knowledge_base(query, n_results=3)
    if not chunks:
        return "No relevant knowledge found."
    return "\n\n---\n\n".join(
        f"[{c['source']}] {c['section']}\n{c['content']}" for c in chunks
    )
