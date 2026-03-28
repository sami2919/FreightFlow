from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI

CLASSIFY_PROMPT = """Analyze this call transcript and extract:
1. classification: one of [failed_verification, declined, booked, negotiation, transferred, dropped]
2. sentiment: one of [positive, neutral, negative, frustrated]
3. sentiment_reason: brief explanation of why this sentiment
4. extracted_params: JSON object with any structured data mentioned (mc_number, carrier_name, load_id, origin, destination, equipment_type, rate, pickup_date, etc.)

Respond with a JSON object containing these 4 fields. Nothing else."""


async def classify_call(messages: list) -> dict:
    """Post-call classification and sentiment analysis."""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    transcript = "\n".join(
        f"{m.type}: {m.content}" for m in messages if hasattr(m, "content") and m.content
    )

    response = await llm.ainvoke([
        SystemMessage(content=CLASSIFY_PROMPT),
        HumanMessage(content=f"Transcript:\n{transcript}"),
    ])

    try:
        result = json.loads(response.content)
    except json.JSONDecodeError:
        result = {
            "classification": "dropped",
            "sentiment": "neutral",
            "sentiment_reason": "Could not parse classification",
            "extracted_params": {},
        }

    return {
        "classification": result.get("classification"),
        "sentiment": result.get("sentiment"),
        "sentiment_reason": result.get("sentiment_reason"),
        "extracted_params": result.get("extracted_params", {}),
    }
