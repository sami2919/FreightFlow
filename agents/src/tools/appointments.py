from __future__ import annotations

import httpx
from langchain_core.tools import tool

from ..config import config


@tool
async def check_availability(facility_id: str, date: str) -> list[str]:
    """Check available appointment slots at a facility for a given date.
    Returns list of available time slots (e.g., ['08:00', '10:00', '14:00']).
    """
    # For the POC, generate slots based on facility hours (6AM-6PM, 2hr blocks)
    slots = [f"{h:02d}:00" for h in range(6, 18, 2)]
    return slots


@tool
async def book_appointment(
    load_id: str,
    facility_id: str,
    appointment_type: str,
    scheduled_at: str,
    notes: str | None = None,
) -> dict:
    """Book a pickup or delivery appointment at a facility."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{config.api_base_url}/api/appointments",
            json={
                "load_id": load_id,
                "facility_id": facility_id,
                "type": appointment_type,
                "scheduled_at": scheduled_at,
                "notes": notes,
            },
        )
        resp.raise_for_status()
        return resp.json()
