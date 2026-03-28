#!/usr/bin/env python3
"""Player profiler — classify a poker player from their action history.

Usage:
    python profile-player.py --actions "call,call,fold,raise,call,fold,call,call,raise,fold"
    python profile-player.py --vpip 42 --pfr 8 --af 0.6 --hands 30
    python profile-player.py --actions "raise,raise,fold,raise,call,raise,fold,raise,raise,raise"
"""

import argparse
import sys
from collections import Counter


def classify_from_stats(vpip: float, pfr: float, af: float, hands: int) -> dict:
    """Classify a player archetype from their stats."""

    # Determine style tags
    tags = []
    if vpip > 40:
        tags.append("loose")
    elif vpip > 25:
        tags.append("moderate")
    elif vpip > 15:
        tags.append("tight")
    else:
        tags.append("very-tight")

    if af > 3:
        tags.append("very-aggressive")
    elif af > 2:
        tags.append("aggressive")
    elif af > 1:
        tags.append("moderate-aggression")
    else:
        tags.append("passive")

    # Classify archetype
    if vpip < 14:
        archetype = "Nit"
        exploit = "Steal their blinds. Fold when they raise."
    elif vpip < 25 and af > 2:
        archetype = "TAG (Tight-Aggressive)"
        exploit = "Respect their raises. 3-bet with polarized range. Float c-bets in position."
    elif vpip < 25 and af <= 2:
        archetype = "Rock"
        exploit = "Steal blinds. Fold to their aggression. Don't pay them off."
    elif vpip >= 25 and vpip < 45 and af > 2:
        archetype = "LAG (Loose-Aggressive)"
        exploit = "Call down lighter. Trap with strong hands. Don't try to outbluff."
    elif vpip >= 45 and af > 3:
        archetype = "Maniac"
        exploit = "Tighten up and trap. Call with medium-strength hands. Be patient."
    elif vpip >= 35 and af < 1.2:
        archetype = "Calling Station"
        exploit = "Value bet relentlessly. NEVER bluff. Bet bigger with strong hands."
    elif vpip >= 25 and af < 1.5:
        archetype = "Loose-Passive"
        exploit = "Value bet thin. Don't bluff. Isolate them preflop."
    else:
        archetype = "Unknown / Mixed"
        exploit = "Need more data to classify reliably."

    # Confidence based on hands
    if hands < 10:
        confidence = "Low"
    elif hands < 20:
        confidence = "Medium"
    elif hands < 50:
        confidence = "High"
    else:
        confidence = "Very High"

    return {
        "archetype": archetype,
        "tags": tags,
        "vpip": round(vpip, 1),
        "pfr": round(pfr, 1),
        "af": round(af, 2),
        "hands_observed": hands,
        "confidence": confidence,
        "exploit": exploit,
    }


def stats_from_actions(actions: list[str]) -> tuple[float, float, float, int]:
    """Compute VPIP, PFR, AF from a list of actions.

    Actions should be: fold, check, call, raise, all-in
    Assumes all actions are from the same player across multiple hands.
    For simplicity, treats each action as one "hand" for VPIP calculation.
    """
    total = len(actions)
    if total == 0:
        return 0, 0, 0, 0

    counts = Counter(actions)
    voluntary = counts.get("call", 0) + counts.get("raise", 0) + counts.get("all-in", 0)
    vpip = (voluntary / total) * 100

    # PFR approximation: treats raises as preflop raises (simplified)
    pfr = (counts.get("raise", 0) + counts.get("all-in", 0)) / total * 100

    # Aggression Factor
    aggressive_actions = counts.get("raise", 0) + counts.get("all-in", 0)
    passive_actions = counts.get("call", 0)
    af = aggressive_actions / max(passive_actions, 1)

    return vpip, pfr, af, total


def main():
    parser = argparse.ArgumentParser(description="Classify a poker player's archetype")
    parser.add_argument("--actions", type=str, help="Comma-separated list of actions (fold,call,raise,check,all-in)")
    parser.add_argument("--vpip", type=float, help="VPIP percentage")
    parser.add_argument("--pfr", type=float, help="PFR percentage")
    parser.add_argument("--af", type=float, help="Aggression factor")
    parser.add_argument("--hands", type=int, help="Number of hands observed")
    parser.add_argument("--name", type=str, default="Unknown", help="Player name")
    args = parser.parse_args()

    if args.actions:
        actions = [a.strip().lower() for a in args.actions.split(",")]
        vpip, pfr, af, hands = stats_from_actions(actions)
    elif args.vpip is not None and args.af is not None:
        vpip = args.vpip
        pfr = args.pfr or 0
        af = args.af
        hands = args.hands or 0
    else:
        print("Provide either --actions or --vpip/--pfr/--af/--hands", file=sys.stderr)
        sys.exit(1)

    result = classify_from_stats(vpip, pfr, af, hands)

    print(f"Player: {args.name}")
    print(f"Archetype: {result['archetype']}")
    print(f"Tags: {', '.join(result['tags'])}")
    print(f"VPIP: {result['vpip']}% | PFR: {result['pfr']}% | AF: {result['af']}")
    print(f"Hands observed: {result['hands_observed']}")
    print(f"Confidence: {result['confidence']}")
    print(f"Exploit: {result['exploit']}")


if __name__ == "__main__":
    main()
