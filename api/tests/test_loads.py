from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_list_loads(client):
    resp = await client.get("/api/loads")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 12  # seed data


@pytest.mark.asyncio
async def test_list_loads_filter_by_status(client):
    resp = await client.get("/api/loads", params={"status": "posted"})
    assert resp.status_code == 200
    data = resp.json()
    assert all(load["status"] == "posted" for load in data)
    assert len(data) == 8


@pytest.mark.asyncio
async def test_list_loads_filter_by_equipment(client):
    resp = await client.get("/api/loads", params={"equipment_type": "flatbed"})
    assert resp.status_code == 200
    data = resp.json()
    assert all(load["equipment_type"] == "flatbed" for load in data)


@pytest.mark.asyncio
async def test_get_load_detail(client):
    loads = (await client.get("/api/loads")).json()
    load_id = loads[0]["id"]
    resp = await client.get(f"/api/loads/{load_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == load_id
    assert "calls" in data
    assert "appointments" in data


@pytest.mark.asyncio
async def test_get_load_not_found(client):
    resp = await client.get("/api/loads/nonexistent")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_load_status(client):
    loads = (await client.get("/api/loads")).json()
    load_id = loads[0]["id"]
    resp = await client.patch(f"/api/loads/{load_id}", json={"status": "covered"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "covered"
