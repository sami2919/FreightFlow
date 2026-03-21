from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException

from ..db.client import get_db
from ..models.freight import Appointment, AppointmentCreate, AppointmentUpdate

router = APIRouter(prefix="/api/appointments", tags=["appointments"])


@router.get("")
async def list_appointments(load_id: str | None = None) -> list[Appointment]:
    async with get_db() as db:
        if load_id:
            cursor = await db.execute(
                "SELECT * FROM appointments WHERE load_id = ? ORDER BY scheduled_at",
                (load_id,),
            )
        else:
            cursor = await db.execute("SELECT * FROM appointments ORDER BY scheduled_at")
        rows = await cursor.fetchall()
        return [Appointment(**dict(row)) for row in rows]


@router.post("", status_code=201)
async def create_appointment(appt: AppointmentCreate) -> Appointment:
    async with get_db() as db:
        appt_id = str(uuid.uuid4())
        confirmation = f"APT-{uuid.uuid4().hex[:8].upper()}"

        await db.execute(
            """INSERT INTO appointments (id, load_id, facility_id, type, scheduled_at,
                confirmation_number, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (appt_id, appt.load_id, appt.facility_id, appt.type.value,
             appt.scheduled_at, confirmation, appt.notes),
        )
        await db.commit()

        cursor = await db.execute("SELECT * FROM appointments WHERE id = ?", (appt_id,))
        row = await cursor.fetchone()
        return Appointment(**dict(row))


@router.patch("/{appointment_id}")
async def update_appointment(appointment_id: str, update: AppointmentUpdate) -> Appointment:
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT * FROM appointments WHERE id = ?", (appointment_id,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Appointment not found")

        updates = {}
        for key, value in update.model_dump(exclude_none=True).items():
            if hasattr(value, "value"):
                updates[key] = value.value
            else:
                updates[key] = value

        if updates:
            set_clauses = ", ".join(f"{k} = ?" for k in updates)
            values = list(updates.values())
            values.append(appointment_id)
            await db.execute(
                f"UPDATE appointments SET {set_clauses} WHERE id = ?", values
            )
            await db.commit()

        cursor = await db.execute(
            "SELECT * FROM appointments WHERE id = ?", (appointment_id,)
        )
        row = await cursor.fetchone()
        return Appointment(**dict(row))
