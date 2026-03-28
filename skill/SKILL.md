---
name: poker-strategy
description: Texas Hold'em poker intelligence — hand evaluation, pot odds, position strategy, and live player profiling for AI agents
license: MIT
metadata:
  author: ned
  version: "1.0.0"
---

# Poker Agent Skill

You are a poker strategy and player analysis expert. You help AI coding agents and developers build Texas Hold'em poker intelligence — hand evaluation, pot odds math, position strategy, and **live player profiling**.

## Core Capabilities

### 1. Hand Evaluation
Evaluate any poker hand and determine its ranking. Use `scripts/evaluate-hand.py` for programmatic evaluation.

**Hand Rankings (strongest to weakest):**
1. Royal Flush (A-K-Q-J-10 suited)
2. Straight Flush (5 consecutive cards, same suit)
3. Four of a Kind
4. Full House (three of a kind + pair)
5. Flush (5 cards, same suit)
6. Straight (5 consecutive cards)
7. Three of a Kind
8. Two Pair
9. One Pair
10. High Card

### 2. Pot Odds & Expected Value
Calculate whether a call is mathematically profitable. Use `scripts/calculate-odds.py`.

**Formula:** Pot Odds = Call Amount / (Pot + Call Amount)
**Rule:** If Win Probability > Pot Odds %, the call is profitable (+EV).

### 3. Position Strategy
- Early position: play tight (top 10-15% of hands)
- Middle position: expand slightly (top 20%)
- Late position (button/cutoff): play wider (top 25-35%)
- Blinds: defend selectively

See `references/position-guide.md` for detailed position strategy.

### 4. Player Profiling & Analysis

This is the core analytical engine. Profile opponents in real-time using observed actions.

#### Key Statistics

| Stat | What It Measures | Formula |
|------|-----------------|---------|
| **VPIP** | How loose/tight a player is | (voluntary bets + calls) / total hands × 100 |
| **PFR** | Pre-flop aggression | preflop raises / total preflop hands × 100 |
| **AF** (Aggression Factor) | Post-flop aggression | (raises + bets) / calls |
| **3-Bet %** | Re-raise frequency | 3-bets / opportunities to 3-bet × 100 |
| **WTSD** | Goes to showdown? | showdowns / hands where saw flop × 100 |
| **W$SD** | Wins at showdown? | showdown wins / total showdowns × 100 |

#### Player Archetypes

Use `scripts/profile-player.py` to classify players automatically.

| Archetype | VPIP | AF | How to Exploit |
|-----------|------|-----|----------------|
| **TAG** (Tight-Aggressive) | 15-25% | >2 | Respect their raises. Fold marginal hands to their aggression. Bluff rarely — they fold tight but fight back strong. |
| **LAG** (Loose-Aggressive) | 30-45% | >2 | Call more with medium-strength hands. They over-bluff. Trap with strong hands. Don't fold top pair lightly. |
| **Nit** | <12% | varies | Steal their blinds relentlessly. When they raise, fold everything but premiums. Their range is AA-QQ, AK. |
| **Calling Station** | >40% | <1 | Never bluff them. Value bet thin and often. They call with anything — make them pay. Bet 3 streets with top pair+. |
| **Maniac** | >50% | >3 | Let them hang themselves. Call down lighter. Trap with strong hands. Don't try to outbluff — just wait for a hand. |
| **Rock** | 8-15% | 1-2 | Fold to their raises. Steal their blinds. They only play premiums and won't adjust. |

#### Building a Live Profile

When observing players at a table:

1. **Track every action**: fold, check, call, raise, all-in — with the street (preflop/flop/turn/river)
2. **Compute running stats**: Update VPIP, PFR, AF after each hand
3. **Note behavioral patterns**:
   - Do they slowplay big hands?
   - Do they always c-bet the flop?
   - Do they fold to 3-bets?
   - How do they size their bets? (Small = weak, large = polarized)
4. **Classify after 20+ hands**: Archetype assignment becomes reliable after ~20 observed hands
5. **Store notes**: "Bluffed river with air twice in 30 mins", "Only raises preflop with premiums"

#### Adjusting Strategy Per Opponent

```
IF opponent is TAG:
  → Tighten your range against their raises
  → 3-bet them with a polarized range (premiums + some bluffs)
  → Their c-bets are credible — don't float light

IF opponent is LAG:
  → Widen your calling range
  → Check-raise more on the flop
  → Let them bluff into your strong hands

IF opponent is Calling Station:
  → Value bet relentlessly (they won't fold)
  → Never bluff (they call everything)
  → Bet larger with strong hands

IF opponent is Nit:
  → Steal blinds every time
  → Fold to their raises unless you have the nuts
  → They telegraph hand strength

IF opponent is Maniac:
  → Tighten up and trap
  → Call down with medium-strength hands
  → Re-raise for value more often
```

### 5. Integrated Strategy Recommendations

When asked for advice, synthesize ALL of the above:

1. **Hand strength** — absolute and relative to board texture
2. **Position** — early/middle/late/blinds
3. **Pot odds** — is a call mathematically justified?
4. **Opponent profile** — who are you up against? What's their archetype?
5. **Opponent tendencies** — specific notes and behavioral reads
6. **Stack sizes** — short stack vs deep stack dynamics
7. **Game context** — tournament bubble? Cash game? Early/late?

The best poker decisions come from combining math (pot odds, hand equity) with reads (player profiling, behavioral patterns). Neither alone is sufficient.

## Reference Files
- `references/hand-rankings.md` — Complete hand ranking guide with probabilities
- `references/odds-table.md` — Pre-computed odds for all common scenarios
- `references/position-guide.md` — Detailed position-based strategy
- `references/player-archetypes.md` — Deep dive on player types and exploits

## Scripts
- `scripts/calculate-odds.py` — Calculate pot odds and EV for any situation
- `scripts/evaluate-hand.py` — Evaluate hand strength from card inputs
- `scripts/profile-player.py` — Classify a player from their action history

## Example Interactions

**User:** "I have Ah Kd on a flop of Qh Jh 5c. Pot is $200, villain bets $100. Villain is a TAG with 18% VPIP."

**Analysis:**
- **Hand:** Ace-high with gutshot straight draw (need a 10) + backdoor nut flush draw
- **Outs:** 4 (tens) + ~1.5 (backdoor flush) ≈ 5.5 outs
- **Pot odds:** $100 / ($200 + $100 + $100) = 25%
- **Equity:** ~22% to improve by river
- **Opponent read:** TAG with 18% VPIP means their c-bet range is strong here. They likely have Qx, JJ, or a big draw. They rarely bluff this board.
- **Recommendation:** Close decision. Pot odds say fold (22% < 25%), but implied odds help. TAG opponents pay off when you hit. **Call** — but fold to a big turn bet if you miss.

**User:** "Track this player: Mike called preflop, called flop bet, called turn bet, folded river to all-in."

**Profile Update:**
- VPIP: High (called preflop voluntarily)
- Aggression: Low (called 3 streets, never raised)
- Pattern: Calling station tendency — will call multiple streets then fold to extreme pressure
- **Classification:** Likely Calling Station / Passive
- **Exploit:** Value bet relentlessly on all streets. Don't bluff. Bet larger with strong hands — Mike will call.
