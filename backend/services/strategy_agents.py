"""DigitalOcean GenAI multi-agent strategy pipeline.

Orchestrates 4 sequential LLM calls via DO GenAI (OpenAI-compatible):
1. HandAnalyzer - evaluates hand strength
2. PotOdds - calculates odds and EV
3. OpponentProfiler - queries player tendencies
4. StrategyAdvisor - synthesizes final recommendation (powered by Shipables poker skill)
"""

import os
import re
import json
from pathlib import Path

from openai import AsyncOpenAI

from backend.services.pot_odds import format_odds_analysis, evaluate_hand
from backend.services.player_profiler import profiler
from backend.models.schemas import GameState, Recommendation

_client = AsyncOpenAI(
    base_url="https://inference.do-ai.run/v1/",
    api_key=os.environ.get("DO_API_KEY", ""),
)
_MODEL = os.environ.get("DO_MODEL", "llama3.3-70b-instruct")
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
SKILL_DIR = Path(__file__).parent.parent.parent / "skill"


def _load_prompt(name: str) -> str:
    path = PROMPTS_DIR / name
    if path.exists():
        return path.read_text()
    return ""


def _load_skill() -> str:
    """Load the Shipables poker skill for strategy context."""
    path = SKILL_DIR / "SKILL.md"
    if path.exists():
        return path.read_text()
    return ""


_POKER_SKILL = _load_skill()

# Load system prompts for each agent
_HAND_ANALYZER_PROMPT = _load_prompt("hand_analyzer.txt") or "Analyze the poker hand strength."
_POT_ODDS_PROMPT = _load_prompt("pot_odds_agent.txt") or "Calculate pot odds and expected value."
_OPPONENT_PROFILER_PROMPT = _load_prompt("opponent_profiler.txt") or "Analyze opponent tendencies."
_STRATEGY_ADVISOR_PROMPT = _load_prompt("strategy_advisor.txt") or "Provide a poker strategy recommendation."

# Inject Shipables poker skill into the strategy advisor
if _POKER_SKILL:
    _STRATEGY_ADVISOR_PROMPT += f"\n\n## Poker Skill Knowledge (via Shipables)\n\n{_POKER_SKILL}"


def _card_to_dict(card) -> dict:
    return {
        "rank": card.rank.value if hasattr(card.rank, "value") else card.rank,
        "suit": card.suit.value if hasattr(card.suit, "value") else card.suit,
    }


async def _chat(system_message: str, user_message: str) -> str:
    """Single LLM call to DO GenAI."""
    response = await _client.chat.completions.create(
        model=_MODEL,
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ],
        temperature=0.3,
    )
    return (response.choices[0].message.content or "").strip()


# --- Pipeline ---

async def strategy_flow(game_context: str) -> str:
    """Sequential multi-agent pipeline: analyze → odds → opponents → recommend."""
    # Step 1: Hand analysis
    hand_text = await _chat(_HAND_ANALYZER_PROMPT, game_context)

    # Step 2: Pot odds analysis
    odds_text = await _chat(
        _POT_ODDS_PROMPT,
        f"{game_context}\n\nHand Analysis:\n{hand_text}",
    )

    # Step 3: Opponent profiling
    opp_text = await _chat(
        _OPPONENT_PROFILER_PROMPT,
        f"{game_context}\n\nHand Analysis:\n{hand_text}\nOdds Analysis:\n{odds_text}",
    )

    # Step 4: Final strategy recommendation (with Shipables poker skill in system prompt)
    final_text = await _chat(
        _STRATEGY_ADVISOR_PROMPT,
        f"{game_context}\n\n"
        f"Hand Analysis:\n{hand_text}\n\n"
        f"Odds Analysis:\n{odds_text}\n\n"
        f"Opponent Analysis:\n{opp_text}\n\n"
        f"Based on all the above, what is your recommendation?",
    )

    return f"{hand_text}\n---\n{odds_text}\n---\n{opp_text}\n---\n{final_text}"


async def run_strategy_pipeline(game_state: GameState, question: str | None = None) -> Recommendation:
    """Run the full DO GenAI multi-agent strategy pipeline."""

    my_hand = [_card_to_dict(c) for c in game_state.my_hand]
    community = [_card_to_dict(c) for c in game_state.community_cards]
    active_players = [p for p in game_state.players if p.status.value in ("active", "all-in")]
    num_opponents = max(len(active_players) - 1, 1)

    # Pre-compute odds for context
    call_amount = max(game_state.current_bet - (
        next((p.current_bet for p in game_state.players if p.is_me), 0)
    ), 0)
    odds_data = format_odds_analysis(game_state.pot, call_amount, my_hand, community, num_opponents)

    # Pre-compute hand evaluation
    all_cards = my_hand + community
    if len(all_cards) >= 2:
        score, hand_name, _ = evaluate_hand(all_cards)
    else:
        score, hand_name = 0, "Unknown"

    # Build player summaries
    player_summaries = profiler.get_all_summaries()

    # Build full context string for the pipeline
    game_context = f"""Texas Hold'em Situation:
Phase: {game_state.phase.value}
My hand: {json.dumps(my_hand)}
Community cards: {json.dumps(community)}
Current hand evaluation: {hand_name} (score: {score}/10)
Pot: ${game_state.pot}, Current bet: ${game_state.current_bet}, Call amount: ${call_amount}
Pot odds: {odds_data['pot_odds']}%, Win probability: {odds_data['win_probability']}%, EV: ${odds_data['expected_value']}
Active players: {', '.join(p.name for p in active_players if not p.is_me)}
Player profiles:
{player_summaries}
{f'User question: {question}' if question else 'What should I do?'}"""

    try:
        result = await strategy_flow(game_context)
        return _parse_recommendation(result, odds_data)
    except Exception as e:
        print(f"Strategy pipeline error: {e}")
        return _fallback_recommendation(odds_data, hand_name)


def _parse_recommendation(result: str, odds_data: dict) -> Recommendation:
    """Parse pipeline result into a Recommendation."""
    text = result or ""

    action = "call"
    amount = None
    confidence = 0.5

    # Look at the final strategy section (after last ---) for the recommendation
    sections = text.split("---")
    final = sections[-1].lower() if sections else text.lower()

    # Match explicit recommendation patterns first
    rec_match = re.search(r'(?:recommend|action|should|play)[:\s]*(fold|call|raise|check)', final)
    if rec_match:
        action = rec_match.group(1)
        confidence = 0.7
    elif "raise" in final:
        action = "raise"
        confidence = 0.7
    elif "call" in final:
        action = "call"
        confidence = 0.6
    elif "fold" in final:
        action = "fold"
        confidence = 0.6

    amount_match = re.search(r'raise.*?\$?(\d+)', text_lower)
    if amount_match:
        amount = int(amount_match.group(1))

    confidence_match = re.search(r'confidence[:\s]+(\d+)%?', text_lower)
    if confidence_match:
        confidence = int(confidence_match.group(1)) / 100

    agent_outputs = text.split("---") if "---" in text else [text]

    return Recommendation(
        action=action,
        amount=amount,
        confidence=confidence,
        pot_odds=odds_data.get("pot_odds", 0),
        win_probability=odds_data.get("win_probability", 0),
        reasoning=text[:500],
        agent_trace={
            "handAnalysis": agent_outputs[0].strip() if len(agent_outputs) > 0 else "",
            "potOddsAnalysis": agent_outputs[1].strip() if len(agent_outputs) > 1 else "",
            "opponentProfile": agent_outputs[2].strip() if len(agent_outputs) > 2 else "",
            "finalStrategy": agent_outputs[-1].strip() if agent_outputs else "",
        },
    )


def _fallback_recommendation(odds_data: dict, hand_name: str) -> Recommendation:
    """Simple fallback when pipeline fails."""
    should_call = odds_data.get("should_call", False)
    win_prob = odds_data.get("win_probability", 50)

    if win_prob > 65:
        action, confidence = "raise", 0.7
    elif win_prob > 35:
        action, confidence = "call", 0.6
    else:
        action, confidence = "fold", 0.5

    return Recommendation(
        action=action,
        confidence=confidence,
        pot_odds=odds_data.get("pot_odds", 0),
        win_probability=win_prob,
        reasoning=f"Hand: {hand_name}. {odds_data.get('summary', '')}. Recommendation: {action}.",
        agent_trace={
            "handAnalysis": f"Current hand: {hand_name}",
            "potOddsAnalysis": odds_data.get("summary", ""),
            "opponentProfile": "Fallback mode - no opponent analysis",
            "finalStrategy": f"Based on {win_prob}% win probability: {action}",
        },
    )
