from __future__ import annotations

import json

from fastapi import APIRouter, HTTPException

from ..db.client import get_db

router = APIRouter(prefix="/api/handoff", tags=["handoff"])


@router.get("/{call_id}")
async def get_handoff_summary(call_id: str) -> dict:
    """Generate structured handoff payload for sales rep."""
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM calls WHERE id = ?", (call_id,))
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Call not found")

        call = dict(row)
        extracted = json.loads(call.get("extracted_params") or "{}")
        rounds = json.loads(call.get("negotiation_rounds") or "[]")

        # Get load details if assigned
        load_info = None
        if call.get("load_id"):
            cursor = await db.execute(
                "SELECT * FROM loads WHERE id = ?", (call["load_id"],)
            )
            load_row = await cursor.fetchone()
            if load_row:
                load = dict(load_row)
                load_info = {
                    "load_id": load["id"],
                    "lane": f"{load['origin_city']}, {load['origin_state']} → {load['destination_city']}, {load['destination_state']}",
                    "equipment": load["equipment_type"],
                    "pickup": load["pickup_datetime"],
                    "delivery": load["delivery_datetime"],
                    "miles": load["miles"],
                    "weight": load.get("weight"),
                }

        summary_lines = [
            f"Carrier: {extracted.get('carrier_name', 'Unknown')} (MC# {extracted.get('mc_number', 'N/A')})",
            f"Outcome: {call.get('classification', 'pending')}",
        ]
        if load_info:
            summary_lines.append(f"Load: {load_info['load_id']} — {load_info['lane']}")
        if call.get("final_rate"):
            summary_lines.append(f"Agreed Rate: ${call['final_rate']:.2f}/mi")
        if rounds:
            summary_lines.append(f"Negotiation Rounds: {len(rounds)}")
        if call.get("sentiment"):
            summary_lines.append(f"Sentiment: {call['sentiment']}")

        return {
            "call_id": call_id,
            "summary": "\n".join(summary_lines),
            "carrier": {
                "name": extracted.get("carrier_name"),
                "mc_number": extracted.get("mc_number"),
            },
            "load": load_info,
            "pricing": {
                "final_rate": call.get("final_rate"),
                "negotiation_rounds": len(rounds),
            },
            "sentiment": call.get("sentiment"),
            "classification": call.get("classification"),
        }
