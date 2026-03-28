"""Pot odds and hand equity calculator for Texas Hold'em."""

from itertools import combinations

# Hand rankings (higher = better)
HAND_RANKS = {
    "Royal Flush": 10,
    "Straight Flush": 9,
    "Four of a Kind": 8,
    "Full House": 7,
    "Flush": 6,
    "Straight": 5,
    "Three of a Kind": 4,
    "Two Pair": 3,
    "One Pair": 2,
    "High Card": 1,
}

RANK_VALUES = {
    "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8,
    "9": 9, "10": 10, "J": 11, "Q": 12, "K": 13, "A": 14,
}

SUITS = ["hearts", "diamonds", "clubs", "spades"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]


def card_key(card: dict) -> tuple[int, str]:
    return (RANK_VALUES[card["rank"]], card["suit"])


def evaluate_hand(cards: list[dict]) -> tuple[int, str, list[int]]:
    """Evaluate best 5-card hand from available cards.

    Returns (rank_score, hand_name, tiebreaker_values).
    """
    if len(cards) < 5:
        # Not enough cards, return high card evaluation
        values = sorted([RANK_VALUES[c["rank"]] for c in cards], reverse=True)
        return (1, "High Card", values)

    best = (0, "High Card", [0])
    for combo in combinations(cards, 5):
        score = _score_five(list(combo))
        if score > best:
            best = score
    return best


def _score_five(cards: list[dict]) -> tuple[int, str, list[int]]:
    values = sorted([RANK_VALUES[c["rank"]] for c in cards], reverse=True)
    suits = [c["suit"] for c in cards]
    is_flush = len(set(suits)) == 1

    # Check straight
    is_straight = False
    straight_high = 0
    unique_vals = sorted(set(values), reverse=True)
    if len(unique_vals) == 5:
        if unique_vals[0] - unique_vals[4] == 4:
            is_straight = True
            straight_high = unique_vals[0]
        # Ace-low straight (A-2-3-4-5)
        if unique_vals == [14, 5, 4, 3, 2]:
            is_straight = True
            straight_high = 5

    # Count ranks
    from collections import Counter
    counts = Counter(values)
    groups = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

    if is_straight and is_flush:
        if straight_high == 14 and min(values) == 10:
            return (10, "Royal Flush", [14])
        return (9, "Straight Flush", [straight_high])

    if groups[0][1] == 4:
        return (8, "Four of a Kind", [groups[0][0], groups[1][0]])

    if groups[0][1] == 3 and groups[1][1] == 2:
        return (7, "Full House", [groups[0][0], groups[1][0]])

    if is_flush:
        return (6, "Flush", values)

    if is_straight:
        return (5, "Straight", [straight_high])

    if groups[0][1] == 3:
        kickers = sorted([g[0] for g in groups[1:]], reverse=True)
        return (4, "Three of a Kind", [groups[0][0]] + kickers)

    if groups[0][1] == 2 and groups[1][1] == 2:
        pairs = sorted([groups[0][0], groups[1][0]], reverse=True)
        kicker = groups[2][0]
        return (3, "Two Pair", pairs + [kicker])

    if groups[0][1] == 2:
        kickers = sorted([g[0] for g in groups[1:]], reverse=True)
        return (2, "One Pair", [groups[0][0]] + kickers)

    return (1, "High Card", values)


def calculate_pot_odds(pot: int, call_amount: int) -> float:
    """Calculate pot odds as a ratio. Returns the % you need to win."""
    if call_amount <= 0:
        return 0.0
    return call_amount / (pot + call_amount)


def _build_deck(exclude: list[dict]) -> list[dict]:
    """Build a full deck minus excluded cards."""
    excluded = {(c["rank"], c["suit"]) for c in exclude}
    return [{"rank": r, "suit": s} for r in RANKS for s in SUITS if (r, s) not in excluded]


def _preflop_equity(my_hand: list[dict], num_opponents: int) -> float:
    """Fast preflop hand strength estimate based on hole card quality."""
    v1 = RANK_VALUES[my_hand[0]["rank"]]
    v2 = RANK_VALUES[my_hand[1]["rank"]]
    hi, lo = max(v1, v2), min(v1, v2)
    suited = my_hand[0]["suit"] == my_hand[1]["suit"]
    pair = hi == lo

    if pair:
        # Pairs: AA=0.85, KK=0.82, ..., 22=0.50
        base = 0.50 + (hi - 2) * 0.029
    else:
        # Unpaired: base from high card + gap penalty + suited bonus
        base = 0.30 + (hi - 2) * 0.018 + (lo - 2) * 0.008
        gap = hi - lo
        if gap > 4:
            base -= 0.04
        elif gap > 2:
            base -= 0.02
        if suited:
            base += 0.04
        # Connectedness bonus
        if gap == 1:
            base += 0.02

    # Discount for more opponents
    base *= 0.95 ** (num_opponents - 1)
    return min(max(base, 0.10), 0.95)


def estimate_hand_strength(my_hand: list[dict], community: list[dict], num_opponents: int = 1) -> float:
    """Estimate win probability via Monte Carlo simulation.

    Preflop uses a heuristic. Post-flop runs a fast simulation.
    """
    import random

    if len(my_hand) < 2:
        return 0.5

    # Preflop: use heuristic (simulation is too slow with 5 cards to deal)
    if len(community) == 0:
        return _preflop_equity(my_hand, num_opponents)

    # Post-flop: Monte Carlo simulation
    known = my_hand + community
    deck = _build_deck(known)
    cards_to_deal = 5 - len(community)
    num_trials = 500
    wins = 0

    for _ in range(num_trials):
        random.shuffle(deck)
        idx = 0
        # Complete the board
        board = community + deck[idx:idx + cards_to_deal]
        idx += cards_to_deal

        my_score = evaluate_hand(my_hand + board)

        # Deal opponent hands and check if we beat all of them
        i_win = True
        for _ in range(num_opponents):
            opp_hand = deck[idx:idx + 2]
            idx += 2
            opp_score = evaluate_hand(opp_hand + board)
            if opp_score >= my_score:
                i_win = False
                break

        if i_win:
            wins += 1

    return wins / num_trials


def get_outs_description(my_hand: list[dict], community: list[dict]) -> str:
    """Describe potential draws and outs."""
    all_cards = my_hand + community
    if len(all_cards) < 5:
        return "Need more community cards for draw analysis."

    suits_count = {}
    for c in all_cards:
        suits_count[c["suit"]] = suits_count.get(c["suit"], 0) + 1

    values = sorted([RANK_VALUES[c["rank"]] for c in all_cards])
    draws = []

    # Flush draw
    for suit, count in suits_count.items():
        if count == 4:
            draws.append(f"Flush draw in {suit} (9 outs)")

    # Straight draw (open-ended)
    unique_vals = sorted(set(values))
    for i in range(len(unique_vals) - 3):
        window = unique_vals[i:i+4]
        if window[-1] - window[0] == 3:
            draws.append("Open-ended straight draw (8 outs)")
            break
        if window[-1] - window[0] == 4 and len(window) == 4:
            draws.append("Gutshot straight draw (4 outs)")
            break

    if not draws:
        _, hand_name, _ = evaluate_hand(all_cards)
        draws.append(f"Current hand: {hand_name}")

    return "; ".join(draws)


def format_odds_analysis(pot: int, call_amount: int, my_hand: list[dict],
                          community: list[dict], num_opponents: int) -> dict:
    """Full pot odds analysis for the strategy engine."""
    pot_odds = calculate_pot_odds(pot, call_amount)
    win_prob = estimate_hand_strength(my_hand, community, num_opponents)
    outs = get_outs_description(my_hand, community)

    ev = win_prob * pot - (1 - win_prob) * call_amount if call_amount > 0 else win_prob * pot

    return {
        "pot_odds": round(pot_odds * 100, 1),
        "win_probability": round(win_prob * 100, 1),
        "expected_value": round(ev, 2),
        "outs_description": outs,
        "should_call": win_prob > pot_odds if call_amount > 0 else True,
        "summary": (
            f"Pot odds: {pot_odds*100:.1f}% | Win probability: {win_prob*100:.1f}% | "
            f"EV: ${ev:.2f} | {outs}"
        ),
    }
