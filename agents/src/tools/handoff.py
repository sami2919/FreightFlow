from __future__ import annotations

import httpx
from langchain_core.tools import tool

from ..config import config


@tool
async def generate_handoff(call_id: str) -> dict:
    """Generate a structured handoff summary for the sales rep."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{config.api_base_url}/api/handoff/{call_id}")
        resp.raise_for_status()
        return resp.json()
