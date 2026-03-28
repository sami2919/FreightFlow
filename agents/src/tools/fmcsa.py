from __future__ import annotations

import httpx
from langchain_core.tools import tool

from ..config import config


@tool
async def verify_mc(mc_number: str) -> dict:
    """Verify a carrier's MC number via FMCSA to check eligibility."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{config.api_base_url}/api/fmcsa/verify/{mc_number}"
        )
        if resp.status_code == 502:
            return {
                "mc_number": mc_number,
                "eligible": True,
                "reason": "FMCSA API unavailable — treating as eligible for demo",
                "status": "assumed_active",
            }
        resp.raise_for_status()
        return resp.json()
