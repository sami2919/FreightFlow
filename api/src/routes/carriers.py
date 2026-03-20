from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, HTTPException

from ..db.client import get_db
from ..models.freight import Carrier, CarrierCreate

router = APIRouter(prefix="/api/carriers", tags=["carriers"])


@router.get("")
async def list_carriers() -> list[Carrier]:
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM carriers ORDER BY company_name")
        rows = await cursor.fetchall()
        return [Carrier(**dict(row)) for row in rows]


@router.get("/mc/{mc_number}")
async def get_carrier_by_mc(mc_number: str) -> Carrier:
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT * FROM carriers WHERE mc_number = ?", (mc_number,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Carrier not found")
        return Carrier(**dict(row))


@router.post("", status_code=201)
async def create_or_update_carrier(carrier: CarrierCreate) -> Carrier:
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT id FROM carriers WHERE mc_number = ?", (carrier.mc_number,)
        )
        existing = await cursor.fetchone()

        carrier_id = existing["id"] if existing else str(uuid.uuid4())

        await db.execute(
            """INSERT INTO carriers (id, mc_number, dot_number, company_name,
                contact_name, contact_phone, contact_email, equipment_types,
                preferred_lanes, safety_rating, insurance_expiry, payment_terms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(mc_number) DO UPDATE SET
                company_name = excluded.company_name,
                dot_number = COALESCE(excluded.dot_number, carriers.dot_number),
                contact_name = COALESCE(excluded.contact_name, carriers.contact_name),
                contact_phone = COALESCE(excluded.contact_phone, carriers.contact_phone),
                contact_email = COALESCE(excluded.contact_email, carriers.contact_email),
                equipment_types = excluded.equipment_types,
                preferred_lanes = excluded.preferred_lanes,
                safety_rating = COALESCE(excluded.safety_rating, carriers.safety_rating),
                insurance_expiry = COALESCE(excluded.insurance_expiry, carriers.insurance_expiry),
                payment_terms = COALESCE(excluded.payment_terms, carriers.payment_terms)
            """,
            (
                carrier_id,
                carrier.mc_number,
                carrier.dot_number,
                carrier.company_name,
                carrier.contact_name,
                carrier.contact_phone,
                carrier.contact_email,
                json.dumps(carrier.equipment_types),
                json.dumps(carrier.preferred_lanes),
                carrier.safety_rating,
                carrier.insurance_expiry,
                carrier.payment_terms,
            ),
        )
        await db.commit()

        cursor = await db.execute(
            "SELECT * FROM carriers WHERE mc_number = ?", (carrier.mc_number,)
        )
        row = await cursor.fetchone()
        return Carrier(**dict(row))
