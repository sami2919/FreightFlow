from __future__ import annotations

import aiosqlite
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "freightflow.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"
SEED_PATH = Path(__file__).parent / "seed.sql"


@asynccontextmanager
async def get_db() -> AsyncGenerator[aiosqlite.Connection]:
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA journal_mode=WAL")
    await db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
    finally:
        await db.close()


async def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with get_db() as db:
        schema = SCHEMA_PATH.read_text()
        await db.executescript(schema)

        # Check if already seeded
        cursor = await db.execute("SELECT COUNT(*) FROM loads")
        row = await cursor.fetchone()
        if row[0] == 0:
            seed = SEED_PATH.read_text()
            await db.executescript(seed)

        await db.commit()
