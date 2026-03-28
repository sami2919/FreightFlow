from __future__ import annotations

import httpx
from langchain_core.tools import tool

from ..config import config


@tool
async def get_carrier_by_mc(mc_number: str) -> dict | None:
    """Look up a carrier by MC number. Returns None if not found."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{config.api_base_url}/api/carriers/mc/{mc_number}")
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()


@tool
async def create_carrier(
    mc_number: str,
    company_name: str,
    equipment_types: list[str] | None = None,
    contact_phone: str | None = None,
) -> dict:
    """Create or update a carrier record from verified FMCSA data."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{config.api_base_url}/api/carriers",
            json={
                "mc_number": mc_number,
                "company_name": company_name,
                "equipment_types": equipment_types or [],
                "contact_phone": contact_phone,
            },
        )
        resp.raise_for_status()
        return resp.json()
