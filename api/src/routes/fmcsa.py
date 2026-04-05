from __future__ import annotations

from fastapi import APIRouter, HTTPException
import httpx

router = APIRouter(prefix="/api/fmcsa", tags=["fmcsa"])

FMCSA_BASE_URL = "https://mobile.fmcsa.dot.gov/qc/services/carriers"


@router.get("/verify/{mc_number}")
async def verify_carrier(mc_number: str) -> dict:
    """Verify carrier eligibility via FMCSA SAFER API."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{FMCSA_BASE_URL}/{mc_number}",
                params={"webKey": ""},
                headers={"Accept": "application/json"},
            )

            if resp.status_code == 404:
                return {
                    "mc_number": mc_number,
                    "eligible": False,
                    "reason": "MC number not found in FMCSA database",
                    "carrier_name": None,
                    "dot_number": None,
                    "status": "not_found",
                }

            if resp.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail=f"FMCSA API returned status {resp.status_code}",
                )

            data = resp.json()
            content = data.get("content", {})
            carrier = content.get("carrier", {})

            is_authorized = carrier.get("allowedToOperate", "N") == "Y"
            oos = carrier.get("oosDate")

            return {
                "mc_number": mc_number,
                "eligible": is_authorized and not oos,
                "reason": _build_reason(is_authorized, oos),
                "carrier_name": carrier.get("legalName"),
                "dot_number": carrier.get("dotNumber"),
                "status": "active" if is_authorized else "inactive",
                "physical_address": {
                    "city": carrier.get("phyCity"),
                    "state": carrier.get("phyState"),
                    "zip": carrier.get("phyZipcode"),
                },
            }

    except httpx.TimeoutException:
        raise HTTPException(status_code=502, detail="FMCSA API timeout")
    except httpx.RequestError as e:
        raise HTTPException(status_code=502, detail=f"FMCSA API error: {str(e)}")


def _build_reason(authorized: bool, oos_date: str | None) -> str:
    if oos_date:
        return f"Carrier out of service since {oos_date}"
    if not authorized:
        return "Carrier not authorized to operate"
    return "Carrier is active and authorized"
