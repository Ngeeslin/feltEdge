"""Player profile CRUD endpoints."""

from fastapi import APIRouter, HTTPException
from backend.models.schemas import PlayerProfile
from backend.services.player_profiler import profiler

router = APIRouter(prefix="/api/players", tags=["players"])


@router.get("/")
async def list_players():
    """List all player profiles."""
    return [p.model_dump() for p in profiler.profiles.values()]


@router.get("/{name}")
async def get_player(name: str):
    """Get a specific player profile."""
    key = name.lower()
    if key not in profiler.profiles:
        raise HTTPException(status_code=404, detail=f"Player '{name}' not found")
    return profiler.profiles[key].model_dump()


@router.post("/")
async def create_player(player: PlayerProfile):
    """Create or update a player profile."""
    existing = profiler.get_or_create(player.name)
    existing.style_tags = player.style_tags or existing.style_tags
    existing.notes = player.notes or existing.notes
    if player.vpip:
        existing.vpip = player.vpip
    if player.pfr:
        existing.pfr = player.pfr

    await profiler.save_all()
    return existing.model_dump()


@router.post("/{name}/note")
async def add_player_note(name: str, note: dict):
    """Add a note to a player profile."""
    text = note.get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="Note text required")

    profiler.add_note(name, text)
    await profiler.save_all()
    return {"status": "ok"}


@router.delete("/{name}")
async def delete_player(name: str):
    """Remove a player profile."""
    key = name.lower()
    if key in profiler.profiles:
        del profiler.profiles[key]
        return {"status": "deleted"}
    raise HTTPException(status_code=404, detail=f"Player '{name}' not found")
