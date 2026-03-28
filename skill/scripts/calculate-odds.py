#!/usr/bin/env python3
"""Pot odds and expected value calculator for Texas Hold'em.

Usage:
    python calculate-odds.py --pot 200 --call 100 --outs 9
    python calculate-odds.py --pot 500 --call 150 --win-prob 35
"""

import argparse
import sys


def calculate_pot_odds(pot: int, call_amount: int) -> float:
    """Calculate pot odds as the percentage you need to win."""
    if call_amount <= 0:
        return 0.0
    return call_amount / (pot + call_amount) * 100


def outs_to_probability(outs: int, cards_to_come: int = 1) -> float:
    """Convert number of outs to win probability.

    Args:
        outs: Number of outs (cards that improve your hand)
        cards_to_come: 1 for next card only, 2 for turn+river
    """
    if cards_to_come == 1:
        # Probability of hitting on next card
        return (outs / 46) * 100  # 46 unknown cards after flop
    else:
        # Probability of hitting on turn OR river
        miss_turn = (46 - outs) / 46
        miss_river = (45 - outs) / 45
        return (1 - miss_turn * miss_river) * 100


def calculate_ev(pot: int, call_amount: int, win_probability: float) -> float:
    """Calculate expected value of calling.

    Positive EV = profitable call long-term.
    """
    win_prob = win_probability / 100
    return win_prob * pot - (1 - win_prob) * call_amount


def main():
    parser = argparse.ArgumentParser(description="Poker pot odds calculator")
    parser.add_argument("--pot", type=int, required=True, help="Current pot size")
    parser.add_argument("--call", type=int, required=True, help="Amount to call")
    parser.add_argument("--outs", type=int, default=0, help="Number of outs")
    parser.add_argument("--win-prob", type=float, default=0, help="Win probability %%")
    parser.add_argument("--cards-to-come", type=int, default=2, choices=[1, 2],
                        help="Cards to come (1=turn only, 2=turn+river)")
    args = parser.parse_args()

    pot_odds = calculate_pot_odds(args.pot, args.call)

    if args.outs > 0:
        win_prob = outs_to_probability(args.outs, args.cards_to_come)
    elif args.win_prob > 0:
        win_prob = args.win_prob
    else:
        print("Error: Provide either --outs or --win-prob", file=sys.stderr)
        sys.exit(1)

    ev = calculate_ev(args.pot, args.call, win_prob)

    print(f"Pot: ${args.pot}")
    print(f"Call: ${args.call}")
    print(f"Pot odds: {pot_odds:.1f}% (you need {pot_odds:.1f}% equity to call)")
    print(f"Win probability: {win_prob:.1f}%")
    print(f"Expected value: ${ev:.2f}")
    print()
    if win_prob > pot_odds:
        print(f"CALL is +EV (win prob {win_prob:.1f}% > pot odds {pot_odds:.1f}%)")
    else:
        print(f"FOLD is correct (win prob {win_prob:.1f}% < pot odds {pot_odds:.1f}%)")


if __name__ == "__main__":
    main()
