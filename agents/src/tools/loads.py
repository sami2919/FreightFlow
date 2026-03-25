from __future__ import annotations

import httpx
from langchain_core.tools import tool

from ..config import config


@tool
async def search_loads(
    origin_state: str | None = None,
    destination_state: str | None = None,
    equipment_type: str | None = None,
) -> list[dict]:
    """Search available loads by origin, destination, and equipment type."""
    params = {"status": "posted"}
    if origin_state:
        params["origin_state"] = origin_state
    if destination_state:
        params["destination_state"] = destination_state
    if equipment_type:
        params["equipment_type"] = equipment_type

    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{config.api_base_url}/api/loads", params=params)
        resp.raise_for_status()
        return resp.json()


@tool
async def get_load(load_id: str) -> dict:
    """Get detailed information about a specific load."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{config.api_base_url}/api/loads/{load_id}")
        resp.raise_for_status()
        return resp.json()


@tool
async def book_load(load_id: str, carrier_id: str, rate: float) -> dict:
    """Book a load by assigning a carrier and updating status to covered."""
    async with httpx.AsyncClient() as client:
        resp = await client.patch(
            f"{config.api_base_url}/api/loads/{load_id}",
            json={"status": "covered", "carrier_id": carrier_id},
        )
        resp.raise_for_status()
        return resp.json()
