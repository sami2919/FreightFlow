from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..db.client import get_db
from ..models.freight import EquipmentType, Load, LoadStatus, LoadUpdate

router = APIRouter(prefix="/api/loads", tags=["loads"])


@router.get("")
async def list_loads(
    status: LoadStatus | None = None,
    equipment_type: EquipmentType | None = None,
    origin_state: str | None = None,
    destination_state: str | None = None,
) -> list[Load]:
    async with get_db() as db:
        query = "SELECT * FROM loads WHERE 1=1"
        params: list[str] = []

        if status:
            query += " AND status = ?"
            params.append(status.value)
        if equipment_type:
            query += " AND equipment_type = ?"
            params.append(equipment_type.value)
        if origin_state:
            query += " AND origin_state = ?"
            params.append(origin_state)
        if destination_state:
            query += " AND destination_state = ?"
            params.append(destination_state)

        query += " ORDER BY pickup_datetime ASC"
        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        return [Load(**dict(row)) for row in rows]


@router.get("/{load_id}")
async def get_load(load_id: str) -> dict:
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM loads WHERE id = ?", (load_id,))
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Load not found")

        load = Load(**dict(row))

        # Related calls
        cursor = await db.execute(
            "SELECT * FROM calls WHERE load_id = ? ORDER BY created_at DESC",
            (load_id,),
        )
        call_rows = await cursor.fetchall()

        # Related appointments
        cursor = await db.execute(
            "SELECT * FROM appointments WHERE load_id = ? ORDER BY scheduled_at",
            (load_id,),
        )
        appt_rows = await cursor.fetchall()

        return {
            **load.model_dump(),
            "calls": [dict(row) for row in call_rows],
            "appointments": [dict(row) for row in appt_rows],
        }


@router.patch("/{load_id}")
async def update_load(load_id: str, update: LoadUpdate) -> Load:
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM loads WHERE id = ?", (load_id,))
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Load not found")

        updates = update.model_dump(exclude_none=True)
        if not updates:
            return Load(**dict(row))

        set_clauses = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values())
        values.append(load_id)

        await db.execute(
            f"UPDATE loads SET {set_clauses}, updated_at = datetime('now') WHERE id = ?",
            values,
        )
        await db.commit()

        cursor = await db.execute("SELECT * FROM loads WHERE id = ?", (load_id,))
        row = await cursor.fetchone()
        return Load(**dict(row))
