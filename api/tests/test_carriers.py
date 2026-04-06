from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_list_carriers(client):
    resp = await client.get("/api/carriers")
    assert resp.status_code == 200
    assert len(resp.json()) == 8  # seed data


@pytest.mark.asyncio
async def test_get_carrier_by_mc(client):
    carriers = (await client.get("/api/carriers")).json()
    mc = carriers[0]["mc_number"]
    resp = await client.get(f"/api/carriers/mc/{mc}")
    assert resp.status_code == 200
    assert resp.json()["mc_number"] == mc


@pytest.mark.asyncio
async def test_get_carrier_not_found(client):
    resp = await client.get("/api/carriers/mc/999999")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_create_carrier(client):
    resp = await client.post("/api/carriers", json={
        "mc_number": "123456",
        "company_name": "Test Carrier LLC",
        "equipment_types": ["dry_van"],
    })
    assert resp.status_code == 201
    assert resp.json()["mc_number"] == "123456"


@pytest.mark.asyncio
async def test_upsert_carrier(client):
    # Create
    await client.post("/api/carriers", json={
        "mc_number": "654321",
        "company_name": "Original Name",
    })
    # Upsert with same MC
    resp = await client.post("/api/carriers", json={
        "mc_number": "654321",
        "company_name": "Updated Name",
    })
    assert resp.status_code == 201
    assert resp.json()["company_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_fmcsa_verify_format(client):
    resp = await client.get("/api/fmcsa/verify/123456")
    assert resp.status_code in (200, 502)
    if resp.status_code == 200:
        data = resp.json()
        assert "mc_number" in data
        assert "eligible" in data
