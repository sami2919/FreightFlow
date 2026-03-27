from __future__ import annotations

import httpx
from langchain_core.tools import tool

from ..config import config


@tool
async def create_call(agent_type: str, direction: str, load_id: str | None = None) -> dict:
    """Create a new call record in the system."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{config.api_base_url}/api/calls",
            json={
                "agent_type": agent_type,
                "direction": direction,
                "load_id": load_id,
            },
        )
        resp.raise_for_status()
        return resp.json()


@tool
async def update_call(
    call_id: str,
    status: str | None = None,
    classification: str | None = None,
    sentiment: str | None = None,
    sentiment_reason: str | None = None,
    transcript: str | None = None,
    extracted_params: dict | None = None,
    negotiation_rounds: list[dict] | None = None,
    final_rate: float | None = None,
    duration_seconds: int | None = None,
    completed_at: str | None = None,
) -> dict:
    """Update a call record with classification, sentiment, transcript, etc."""
    payload = {
        k: v for k, v in {
            "status": status,
            "classification": classification,
            "sentiment": sentiment,
            "sentiment_reason": sentiment_reason,
            "transcript": transcript,
            "extracted_params": extracted_params,
            "negotiation_rounds": negotiation_rounds,
            "final_rate": final_rate,
            "duration_seconds": duration_seconds,
            "completed_at": completed_at,
        }.items() if v is not None
    }
    async with httpx.AsyncClient() as client:
        resp = await client.patch(
            f"{config.api_base_url}/api/calls/{call_id}",
            json=payload,
        )
        resp.raise_for_status()
        return resp.json()


@tool
async def log_call_event(
    call_id: str,
    event_type: str,
    content: str,
    speaker: str | None = None,
) -> dict:
    """Log a call event (transcript chunk, tool call, handoff, etc.)."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{config.api_base_url}/api/calls/{call_id}/events",
            json={
                "event_type": event_type,
                "speaker": speaker,
                "content": content,
            },
        )
        resp.raise_for_status()
        return resp.json()
