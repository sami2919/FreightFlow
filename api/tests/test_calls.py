from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_create_call(client):
    resp = await client.post("/api/calls", json={
        "agent_type": "sales",
        "direction": "inbound",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["agent_type"] == "sales"
    assert data["status"] == "active"


@pytest.mark.asyncio
async def test_list_calls(client):
    await client.post("/api/calls", json={
        "agent_type": "sales",
        "direction": "inbound",
    })
    resp = await client.get("/api/calls")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_update_call(client):
    create_resp = await client.post("/api/calls", json={
        "agent_type": "sales",
        "direction": "inbound",
    })
    call_id = create_resp.json()["id"]

    resp = await client.patch(f"/api/calls/{call_id}", json={
        "status": "completed",
        "classification": "booked",
        "sentiment": "positive",
        "final_rate": 2.65,
    })
    assert resp.status_code == 200
    assert resp.json()["classification"] == "booked"
    assert resp.json()["final_rate"] == 2.65


@pytest.mark.asyncio
async def test_create_call_event(client):
    create_resp = await client.post("/api/calls", json={
        "agent_type": "sales",
        "direction": "inbound",
    })
    call_id = create_resp.json()["id"]

    resp = await client.post(f"/api/calls/{call_id}/events", json={
        "event_type": "transcript_chunk",
        "speaker": "carrier",
        "content": "Hi, I have MC number 123456",
    })
    assert resp.status_code == 201


@pytest.mark.asyncio
async def test_get_call_events(client):
    create_resp = await client.post("/api/calls", json={
        "agent_type": "sales",
        "direction": "inbound",
    })
    call_id = create_resp.json()["id"]

    await client.post(f"/api/calls/{call_id}/events", json={
        "event_type": "transcript_chunk",
        "speaker": "carrier",
        "content": "First message",
    })
    await client.post(f"/api/calls/{call_id}/events", json={
        "event_type": "transcript_chunk",
        "speaker": "agent",
        "content": "Second message",
    })

    resp = await client.get(f"/api/calls/{call_id}/events")
    assert resp.status_code == 200
    events = resp.json()
    assert len(events) == 2


@pytest.mark.asyncio
async def test_get_handoff(client):
    create_resp = await client.post("/api/calls", json={
        "agent_type": "sales",
        "direction": "inbound",
    })
    call_id = create_resp.json()["id"]

    await client.patch(f"/api/calls/{call_id}", json={
        "status": "completed",
        "classification": "booked",
        "final_rate": 2.65,
        "extracted_params": {"carrier_name": "Test Carrier", "mc_number": "123456"},
    })

    resp = await client.get(f"/api/handoff/{call_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert "call_id" in data
    assert "summary" in data
