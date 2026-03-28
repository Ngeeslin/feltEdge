#!/usr/bin/env python3
"""Hand strength evaluator for Texas Hold'em.

Usage:
    python evaluate-hand.py "Ah Kh" "Qh Jh 5c"
    python evaluate-hand.py "Td Ts" "8d 8c 3s Kh 2d"
"""

import sys
from itertools import combinations
from collections import Counter

RANK_VALUES = {
    "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8,
    "9": 9, "T": 10, "J": 11, "Q": 12, "K": 13, "A": 14,
}

SUIT_MAP = {"h": "hearts", "d": "diamonds", "c": "clubs", "s": "spades"}
HAND_NAMES = {
    10: "Royal Flush", 9: "Straight Flush", 8: "Four of a Kind",
    7: "Full House", 6: "Flush", 5: "Straight", 4: "Three of a Kind",
    3: "Two Pair", 2: "One Pair", 1: "High Card",
}


def parse_cards(card_str: str) -> list[dict]:
    """Parse card string like 'Ah Kd Qc' into card dicts."""
    cards = []
    for token in card_str.strip().split():
        if len(token) < 2:
            continue
        rank = token[:-1].upper()
        suit_char = token[-1].lower()
        if rank == "10":
            rank = "T"
        if rank in RANK_VALUES and suit_char in SUIT_MAP:
            cards.append({"rank": rank, "suit": SUIT_MAP[suit_char]})
    return cards


def evaluate_five(cards: list[dict]) -> tuple[int, list[int]]:
    """Score a 5-card hand. Returns (rank, tiebreakers)."""
    values = sorted([RANK_VALUES[c["rank"]] for c in cards], reverse=True)
    suits = [c["suit"] for c in cards]
    is_flush = len(set(suits)) == 1

    unique_vals = sorted(set(values), reverse=True)
    is_straight = False
    straight_high = 0
    if len(unique_vals) == 5:
        if unique_vals[0] - unique_vals[4] == 4:
            is_straight = True
            straight_high = unique_vals[0]
        if unique_vals == [14, 5, 4, 3, 2]:
            is_straight = True
            straight_high = 5

    counts = Counter(values)
    groups = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

    if is_straight and is_flush:
        if straight_high == 14 and min(values) == 10:
            return (10, [14])
        return (9, [straight_high])
    if groups[0][1] == 4:
        return (8, [groups[0][0], groups[1][0]])
    if groups[0][1] == 3 and groups[1][1] == 2:
        return (7, [groups[0][0], groups[1][0]])
    if is_flush:
        return (6, values)
    if is_straight:
        return (5, [straight_high])
    if groups[0][1] == 3:
        return (4, [groups[0][0]] + sorted([g[0] for g in groups[1:]], reverse=True))
    if groups[0][1] == 2 and groups[1][1] == 2:
        return (3, sorted([groups[0][0], groups[1][0]], reverse=True) + [groups[2][0]])
    if groups[0][1] == 2:
        return (2, [groups[0][0]] + sorted([g[0] for g in groups[1:]], reverse=True))
    return (1, values)


def evaluate_hand(hole_cards: list[dict], community: list[dict]) -> tuple[int, str, list[int]]:
    """Find best 5-card hand from hole + community cards."""
    all_cards = hole_cards + community
    if len(all_cards) < 5:
        values = sorted([RANK_VALUES[c["rank"]] for c in all_cards], reverse=True)
        return (1, "High Card", values)

    best_rank = 0
    best_tb: list[int] = []
    for combo in combinations(all_cards, 5):
        rank, tb = evaluate_five(list(combo))
        if rank > best_rank or (rank == best_rank and tb > best_tb):
            best_rank = rank
            best_tb = tb

    return (best_rank, HAND_NAMES[best_rank], best_tb)


def main():
    if len(sys.argv) < 2:
        print("Usage: evaluate-hand.py 'Ah Kh' ['Qh Jh 5c']")
        sys.exit(1)

    hole_cards = parse_cards(sys.argv[1])
    community = parse_cards(sys.argv[2]) if len(sys.argv) > 2 else []

    if not hole_cards:
        print("Error: Could not parse hole cards")
        sys.exit(1)

    rank, name, tiebreakers = evaluate_hand(hole_cards, community)

    print(f"Hole cards: {sys.argv[1]}")
    if community:
        print(f"Community:  {sys.argv[2]}")
    print(f"Best hand:  {name} (rank {rank}/10)")
    print(f"Strength:   {'*' * rank}{'.' * (10 - rank)}")


if __name__ == "__main__":
    main()
