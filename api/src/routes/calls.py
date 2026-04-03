from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, HTTPException

from ..db.client import get_db
from ..models.freight import (
    Call, CallCreate, CallUpdate,
    CallEvent, CallEventCreate,
    AgentType, CallStatus, Classification, Sentiment,
)

router = APIRouter(prefix="/api/calls", tags=["calls"])


@router.get("")
async def list_calls(
    agent_type: AgentType | None = None,
    classification: Classification | None = None,
    sentiment: Sentiment | None = None,
    status: CallStatus | None = None,
) -> list[Call]:
    async with get_db() as db:
        query = "SELECT * FROM calls WHERE 1=1"
        params: list[str] = []

        if agent_type:
            query += " AND agent_type = ?"
            params.append(agent_type.value)
        if classification:
            query += " AND classification = ?"
            params.append(classification.value)
        if sentiment:
            query += " AND sentiment = ?"
            params.append(sentiment.value)
        if status:
            query += " AND status = ?"
            params.append(status.value)

        query += " ORDER BY created_at DESC"
        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        return [Call(**dict(row)) for row in rows]


@router.get("/{call_id}")
async def get_call(call_id: str) -> Call:
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM calls WHERE id = ?", (call_id,))
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Call not found")
        return Call(**dict(row))


@router.post("", status_code=201)
async def create_call(call: CallCreate) -> Call:
    async with get_db() as db:
        call_id = str(uuid.uuid4())
        await db.execute(
            """INSERT INTO calls (id, agent_type, direction, load_id, carrier_id)
            VALUES (?, ?, ?, ?, ?)""",
            (call_id, call.agent_type.value, call.direction.value,
             call.load_id, call.carrier_id),
        )
        await db.commit()

        cursor = await db.execute("SELECT * FROM calls WHERE id = ?", (call_id,))
        row = await cursor.fetchone()
        return Call(**dict(row))


@router.patch("/{call_id}")
async def update_call(call_id: str, update: CallUpdate) -> Call:
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM calls WHERE id = ?", (call_id,))
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Call not found")

        updates = {}
        for key, value in update.model_dump(exclude_none=True).items():
            if isinstance(value, (dict, list)):
                updates[key] = json.dumps(value)
            elif hasattr(value, "value"):
                updates[key] = value.value
            else:
                updates[key] = value

        if not updates:
            return Call(**dict(row))

        set_clauses = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values())
        values.append(call_id)

        await db.execute(f"UPDATE calls SET {set_clauses} WHERE id = ?", values)
        await db.commit()

        cursor = await db.execute("SELECT * FROM calls WHERE id = ?", (call_id,))
        row = await cursor.fetchone()
        return Call(**dict(row))


@router.get("/{call_id}/events")
async def get_call_events(call_id: str) -> list[CallEvent]:
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT * FROM call_events WHERE call_id = ? ORDER BY timestamp",
            (call_id,),
        )
        rows = await cursor.fetchall()
        return [CallEvent(**dict(row)) for row in rows]


@router.post("/{call_id}/events", status_code=201)
async def create_call_event(call_id: str, event: CallEventCreate) -> CallEvent:
    async with get_db() as db:
        cursor = await db.execute("SELECT id FROM calls WHERE id = ?", (call_id,))
        if not await cursor.fetchone():
            raise HTTPException(status_code=404, detail="Call not found")

        await db.execute(
            """INSERT INTO call_events (call_id, event_type, speaker, content)
            VALUES (?, ?, ?, ?)""",
            (call_id, event.event_type.value,
             event.speaker.value if event.speaker else None,
             event.content),
        )
        await db.commit()

        cursor = await db.execute(
            "SELECT * FROM call_events WHERE call_id = ? ORDER BY id DESC LIMIT 1",
            (call_id,),
        )
        row = await cursor.fetchone()
        return CallEvent(**dict(row))
