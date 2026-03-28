"""Token endpoint — no longer needed (browser SpeechRecognition replaced Gemini Live)."""

from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["tokens"])


@router.get("/token")
async def get_token():
    """Legacy endpoint. Voice capture now uses browser SpeechRecognition."""
    return {"status": "ok", "message": "Voice capture uses browser SpeechRecognition; no token needed."}
