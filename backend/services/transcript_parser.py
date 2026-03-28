import os
import json
from openai import OpenAI

_client = OpenAI(
    base_url="https://inference.do-ai.run/v1/",
    api_key=os.environ.get("DO_API_KEY", ""),
)
_MODEL = os.environ.get("DO_MODEL", "llama3.3-70b-instruct")

PARSE_PROMPT_TEMPLATE = """You are a poker game transcript parser. Given a snippet of conversation from a Texas Hold'em poker table, extract structured game events.

The players at the table are: {player_names}
The action is currently on: {action_on_name}

IMPORTANT RULES:
- When you hear a name, match it to the closest player above. Speech recognition may mishear names (e.g. "Keon" → "Keyan", "Marc" → "Mark"). Always use the exact spelling from the player list.
- If someone says just "call", "fold", "raise", "check", "all in" WITHOUT a name, set "player" to "" (empty string). The system will attribute it to whoever has the action.
- When in doubt, EMIT the action. It's better to record an action than to miss one.
- Be very liberal with poker language:
  - "I'm in" / "I'll call" / "sure" / "yeah" = call
  - "I'm out" / "nah" / "no" / "pass" = fold
  - "bump it" / "make it X" / "raise" / "I raise" = raise
  - "all in" / "shove" / "I'm all in" = all-in
  - "check" / "tap" = check
- Do NOT invent new player names. If a name doesn't match anyone, set player to "".

Return a JSON array of events. Each event is one of:
- {{"type": "action", "player": "Name_or_empty", "action": "fold|check|call|raise|all-in", "amount": number_or_null}}
- {{"type": "phase", "phase": "preflop|flop|turn|river|showdown"}}
- {{"type": "community_cards", "cards": [{{"rank": "A", "suit": "hearts"}}, ...]}}
- {{"type": "pot", "amount": number}}
- {{"type": "my_hand", "cards": [{{"rank": "A", "suit": "hearts"}}, ...]}}
- {{"type": "note", "player": "Name", "note": "text about their behavior"}}
- {{"type": "dealer_move"}}
- {{"type": "new_hand"}}
- {{"type": "none"}} (if the text contains no game-relevant information)

Return ONLY valid JSON, no markdown fences.

Transcript: """

WHISPER_PROMPT_TEMPLATE = """You are parsing a whispered correction/command from the poker player using a voice assistant.
This is a direct instruction, not table talk. Extract the intent.

The players at the table are: {player_names}
The action is currently on: {action_on_name}
When referring to players, always use the exact spelling from this list.

- Setting hand: "my cards are ace of spades and king of hearts" → {{"type": "my_hand", "cards": [...]}}
- Player note: "jack is a bluffer" → {{"type": "note", "player": "Jack", "note": "tends to bluff"}}
- Correction: "actually the pot is 500" → {{"type": "pot", "amount": 500}}
- Any game action or state update from the general parser

Return ONLY a JSON array of events.

Whispered input: """


async def parse_transcript(
    text: str,
    is_whisper: bool = False,
    player_names: list[str] | None = None,
    action_on_name: str = "",
) -> list[dict]:
    """Parse transcript text into structured game events using Gemini."""
    if not text.strip():
        return []

    names_str = ", ".join(player_names) if player_names else "unknown (no players added yet)"
    template = WHISPER_PROMPT_TEMPLATE if is_whisper else PARSE_PROMPT_TEMPLATE
    prompt = template.format(player_names=names_str, action_on_name=action_on_name or "unknown") + text

    try:
        response = _client.chat.completions.create(
            model=_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
        )
        raw = (response.choices[0].message.content or "").strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
            if raw.endswith("```"):
                raw = raw[:-3]
        events = json.loads(raw)
        if isinstance(events, dict):
            events = [events]
        return events
    except Exception as e:
        print(f"Transcript parse error: {e}")
        return []
