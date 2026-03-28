"""Felt Edge - FastAPI Backend."""

import os
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import tokens, game, players
from backend.models.database import init_db
from backend.services.player_profiler import profiler


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await profiler.load_from_db()
    yield
    await profiler.save_all()


app = FastAPI(title="Felt Edge", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(tokens.router)
app.include_router(game.router)
app.include_router(players.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
