from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..db.client import get_db
from ..models.freight import Eval

router = APIRouter(prefix="/api/evals", tags=["evals"])


@router.get("")
async def list_evals(agent_type: str | None = None) -> list[Eval]:
    async with get_db() as db:
        if agent_type:
            cursor = await db.execute(
                """SELECT e.* FROM evals e
                JOIN calls c ON e.call_id = c.id
                WHERE c.agent_type = ?
                ORDER BY e.created_at DESC""",
                (agent_type,),
            )
        else:
            cursor = await db.execute("SELECT * FROM evals ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [Eval(**dict(row)) for row in rows]


@router.get("/analytics")
async def eval_analytics() -> dict:
    async with get_db() as db:
        cursor = await db.execute(
            """SELECT
                COUNT(*) as total,
                AVG(composite_score) as avg_score,
                AVG(data_accuracy) as avg_data_accuracy,
                AVG(task_completion) as avg_task_completion,
                AVG(negotiation_quality) as avg_negotiation_quality,
                AVG(communication) as avg_communication,
                AVG(autonomy) as avg_autonomy
            FROM evals"""
        )
        row = await cursor.fetchone()
        data = dict(row)
        return {
            "total_evals": data["total"],
            "avg_composite_score": round(data["avg_score"] or 0, 1),
            "dimensions": {
                "data_accuracy": round(data["avg_data_accuracy"] or 0, 1),
                "task_completion": round(data["avg_task_completion"] or 0, 1),
                "negotiation_quality": round(data["avg_negotiation_quality"] or 0, 1),
                "communication": round(data["avg_communication"] or 0, 1),
                "autonomy": round(data["avg_autonomy"] or 0, 1),
            },
        }


@router.get("/{call_id}")
async def get_eval(call_id: str) -> Eval:
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT * FROM evals WHERE call_id = ?", (call_id,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Eval not found")
        return Eval(**dict(row))
