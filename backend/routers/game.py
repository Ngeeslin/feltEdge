"""Game WebSocket and strategy endpoints."""

import json
import time
import asyncio
from difflib import SequenceMatcher
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from backend.models.schemas import (
    GameState, MyTurnRequest, Card, Phase, PlayerAction, Recommendation
)
from backend.services.game_state import game_manager
from backend.services.transcript_parser import parse_transcript
from backend.services.player_profiler import profiler
from backend.services.strategy_agents import run_strategy_pipeline
from backend.models.database import save_hand

router = APIRouter(prefix="/api", tags=["game"])

# Connected WebSocket clients
_clients: set[WebSocket] = set()
_transcript_buffer: list[str] = []
_buffer_lock = asyncio.Lock()


def _get_player_names() -> list[str]:
    """Get current player names from game state."""
    return [p.name for p in game_manager.state.players]


def _fuzzy_match_player(name: str) -> str | None:
    """Match a heard name to an existing player. Returns exact name or None."""
    players = game_manager.state.players
    if not players:
        return None
    name_lower = name.lower()
    # Exact match first
    for p in players:
        if p.name.lower() == name_lower:
            return p.name
    # Fuzzy match — find best match above threshold
    best_name = None
    best_score = 0.0
    for p in players:
        score = SequenceMatcher(None, name_lower, p.name.lower()).ratio()
        if score > best_score:
            best_score = score
            best_name = p.name
    if best_score >= 0.6:
        print(f"[fuzzy] Matched '{name}' → '{best_name}' (score={best_score:.2f})")
        return best_name
    print(f"[fuzzy] No match for '{name}' (best={best_name}, score={best_score:.2f})")
    return None


async def _broadcast(message: dict):
    """Broadcast a message to all connected WebSocket clients."""
    dead = set()
    for ws in _clients:
        try:
            await ws.send_json(message)
        except Exception:
            dead.add(ws)
    _clients.difference_update(dead)


async def _apply_events(events: list[dict]):
    """Apply parsed events to the game state."""
    for event in events:
        event_type = event.get("type")

        if event_type == "action":
            try:
                action = PlayerAction(event["action"])
            except ValueError:
                continue
            # Match heard name to existing player; fall back to action_on player
            matched = _fuzzy_match_player(event.get("player", ""))
            if not matched:
                fallback = game_manager.get_action_on_player()
                if fallback:
                    matched = fallback.name
                    print(f"[action] No name match, attributed to action_on: '{matched}'")
                else:
                    continue
            game_manager.record_action(
                matched, action, event.get("amount"), source="voice"
            )
            profiler.record_action(
                matched, action, game_manager.state.phase.value, event.get("amount")
            )

        elif event_type == "phase":
            try:
                phase = Phase(event["phase"])
                game_manager.set_phase(phase)
                # Reset action to first player after dealer for post-flop streets
                if phase in (Phase.flop, Phase.turn, Phase.river):
                    game_manager.reset_action_for_street()
            except ValueError:
                pass

        elif event_type == "community_cards":
            cards = [Card(**c) for c in event.get("cards", [])]
            game_manager.add_community_cards(cards)

        elif event_type == "pot":
            game_manager.set_pot(event.get("amount", 0))

        elif event_type == "player_join":
            game_manager.add_player(event["name"], is_me=event.get("is_me", False))

        elif event_type == "player_remove":
            game_manager.remove_player(event["name"])

        elif event_type == "set_blinds":
            game_manager.set_blinds(event.get("small_blind", 5), event.get("big_blind", 10))

        elif event_type == "set_action_on":
            if "index" in event:
                game_manager.set_action_on(event["index"])
            elif "name" in event:
                game_manager.set_action_on_by_name(event["name"])

        elif event_type == "my_hand":
            cards = [Card(**c) for c in event.get("cards", [])]
            game_manager.set_my_hand(cards)

        elif event_type == "note":
            note_player = _fuzzy_match_player(event.get("player", ""))
            if note_player:
                profiler.add_note(note_player, event.get("note", ""))

        elif event_type == "dealer_move":
            game_manager.move_dealer()

        elif event_type == "deal":
            game_manager.deal()

        elif event_type == "new_hand":
            # Save previous hand
            if game_manager.state.phase != Phase.waiting:
                await save_hand({
                    "timestamp": time.time(),
                    "phase": game_manager.state.phase.value,
                    "community_cards": [c.model_dump() for c in game_manager.state.community_cards],
                    "pot": game_manager.state.pot,
                    "players": [p.model_dump() for p in game_manager.state.players],
                    "action_log": [a.model_dump() for a in game_manager.state.action_log],
                    "my_hand": [c.model_dump() for c in game_manager.state.my_hand],
                })
            game_manager.start_new_hand()

    await _broadcast({"type": "state_update", "state": game_manager.to_dict()})


async def _process_buffer():
    """Process accumulated transcript buffer."""
    async with _buffer_lock:
        if not _transcript_buffer:
            return
        text = " ".join(_transcript_buffer)
        _transcript_buffer.clear()

    if text.strip():
        action_player = game_manager.get_action_on_player()
        events = await parse_transcript(
            text, is_whisper=False,
            player_names=_get_player_names(),
            action_on_name=action_player.name if action_player else "",
        )
        if events:
            await _apply_events(events)


@router.websocket("/ws/game")
async def game_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time game state sync and transcript ingestion."""
    await websocket.accept()
    _clients.add(websocket)

    # Send current state on connect
    await websocket.send_json({
        "type": "state_update",
        "state": game_manager.to_dict(),
    })

    # Start buffer processing task
    processing = True

    async def buffer_processor():
        while processing:
            await asyncio.sleep(2.5)
            await _process_buffer()

    task = asyncio.create_task(buffer_processor())

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "transcript":
                text = data.get("text", "")
                is_whisper = data.get("is_whisper", False)

                # Broadcast transcript to other clients
                await _broadcast({
                    "type": "transcript",
                    "text": text,
                    "is_whisper": is_whisper,
                    "timestamp": time.time(),
                })

                if is_whisper:
                    # Process whispers immediately
                    action_player = game_manager.get_action_on_player()
                    events = await parse_transcript(
                        text, is_whisper=True,
                        player_names=_get_player_names(),
                        action_on_name=action_player.name if action_player else "",
                    )
                    if events:
                        await _apply_events(events)
                else:
                    async with _buffer_lock:
                        _transcript_buffer.append(text)

            elif msg_type == "manual_update":
                # Direct state modifications from UI
                events = data.get("events", [])
                if events:
                    await _apply_events(events)

    except WebSocketDisconnect:
        pass
    finally:
        processing = False
        task.cancel()
        _clients.discard(websocket)


@router.post("/game/my-turn")
async def my_turn(request: MyTurnRequest) -> dict:
    """Trigger the multi-agent strategy pipeline using server game state."""
    recommendation = await run_strategy_pipeline(game_manager.state, request.question)
    return recommendation.model_dump()


@router.get("/game/state")
async def get_state():
    """Get current game state."""
    return game_manager.to_dict()


@router.post("/game/reset")
async def reset_game():
    """Reset the game state for a new hand."""
    game_manager.reset_hand()
    await _broadcast({"type": "state_update", "state": game_manager.to_dict()})
    return {"status": "ok"}


@router.post("/game/new-hand")
async def new_hand():
    """Save previous hand, reset state, move dealer. Does NOT post blinds — use /deal."""
    if game_manager.state.phase != Phase.waiting:
        await save_hand({
            "timestamp": time.time(),
            "phase": game_manager.state.phase.value,
            "community_cards": [c.model_dump() for c in game_manager.state.community_cards],
            "pot": game_manager.state.pot,
            "players": [p.model_dump() for p in game_manager.state.players],
            "action_log": [a.model_dump() for a in game_manager.state.action_log],
            "my_hand": [c.model_dump() for c in game_manager.state.my_hand],
        })
    game_manager.start_new_hand()
    await _broadcast({"type": "state_update", "state": game_manager.to_dict()})
    return {"status": "ok"}


@router.post("/game/deal")
async def deal():
    """Post blinds and set action to UTG. Call after new-hand or at round start."""
    game_manager.deal()
    await _broadcast({"type": "state_update", "state": game_manager.to_dict()})
    return {"status": "ok"}
