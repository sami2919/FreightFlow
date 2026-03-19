from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db.client import init_db
from .routes import appointments, calls, carriers, evals, fmcsa, handoff, loads
from .ws import transcripts


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    await init_db()
    yield


app = FastAPI(
    title="FreightFlow API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(appointments.router)
app.include_router(calls.router)
app.include_router(carriers.router)
app.include_router(evals.router)
app.include_router(fmcsa.router)
app.include_router(handoff.router)
app.include_router(loads.router)
app.include_router(transcripts.router)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
