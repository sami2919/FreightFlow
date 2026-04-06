from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from src.db.client import DB_PATH, SCHEMA_PATH, SEED_PATH
from src.main import app

TEST_DB_PATH = Path(__file__).parent / "test.db"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def client():
    """Provide an async test client with a fresh database."""
    import src.db.client as db_module

    # Override DB path for tests
    original_path = db_module.DB_PATH
    db_module.DB_PATH = TEST_DB_PATH

    # Clean and recreate
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

    await db_module.init_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    # Cleanup
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    db_module.DB_PATH = original_path
