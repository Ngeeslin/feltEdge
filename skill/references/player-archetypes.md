# Player Archetypes — Deep Dive

## The Classification Grid

Players exist on two axes:
- **Loose ↔ Tight** (how many hands they play — measured by VPIP)
- **Passive ↔ Aggressive** (how they play those hands — measured by AF)

```
                PASSIVE (AF < 1.5)          AGGRESSIVE (AF > 2)
            ┌─────────────────────────┬──────────────────────────┐
  LOOSE     │   CALLING STATION       │   LAG / MANIAC           │
  (VPIP     │   "The ATM"             │   "The Tornado"          │
   >30%)    │   Calls everything,     │   Plays many hands,      │
            │   rarely raises.        │   raises constantly.     │
            │   EXPLOIT: Value bet    │   EXPLOIT: Trap, call    │
            │   thin. Never bluff.    │   down lighter.          │
            ├─────────────────────────┼──────────────────────────┤
  TIGHT     │   ROCK / NIT            │   TAG                    │
  (VPIP     │   "The Statue"          │   "The Shark"            │
   <25%)    │   Only plays premiums,  │   Selective but          │
            │   plays them passively. │   aggressive.            │
            │   EXPLOIT: Steal        │   EXPLOIT: Respect       │
            │   blinds. Fold to bets. │   raises. 3-bet light.   │
            └─────────────────────────┴──────────────────────────┘
```

## Detailed Profiles

### TAG (Tight-Aggressive) — The Shark
**Stats:** VPIP 15-25%, PFR 12-20%, AF 2-3.5
**Behavior:**
- Folds most hands preflop
- When they enter a pot, they usually raise
- C-bets the flop ~65% of the time
- Capable of bluffing but usually has goods
- Adjusts to table dynamics

**Tells:**
- Raises from early position = AA-JJ, AK, AQ
- Raises from late position = wider range but still solid
- 3-bets = QQ+, AK (value-heavy)
- Check-raises = very strong hand or semi-bluff

**Counter-strategy:**
- Don't pay off their big bets — fold medium-strength hands
- 3-bet them in position with a polarized range
- Float their c-bets in position on dry boards
- Steal their blinds — they fold too much

### LAG (Loose-Aggressive) — The Tornado
**Stats:** VPIP 28-45%, PFR 20-35%, AF 2.5-4
**Behavior:**
- Plays many hands and plays them aggressively
- Hard to put on a range because they play so many combos
- Bluffs frequently, especially on scary boards
- Applies maximum pressure on every street
- Creates huge pots

**Tells:**
- Their raises don't mean as much — wider range
- They barrel multiple streets as a bluff
- They exploit tight players mercilessly
- They can have anything when they bet

**Counter-strategy:**
- Tighten your opening range slightly
- Call down with medium-strength hands (top pair is often good)
- Check-raise for value more often
- Let them bluff into your strong hands
- Don't try to outbluff them — they'll re-bluff you

### Calling Station — The ATM
**Stats:** VPIP 35-60%, PFR 5-12%, AF 0.3-1.0
**Behavior:**
- Calls preflop with almost anything
- Calls flop and turn bets with marginal hands
- Rarely raises — even with strong hands
- Goes to showdown too often
- Chases draws at bad prices

**Tells:**
- A raise from a calling station = MONSTER (get out)
- They check-call 3 streets with middle pair
- They'll call your bluff every time
- They play fit-or-fold on the river sometimes

**Counter-strategy:**
- Value bet relentlessly (3 streets with top pair+)
- NEVER bluff (they call with anything)
- Bet larger than normal (they'll still call)
- Don't slowplay — just bet bet bet
- When they raise, seriously consider folding

### Nit / Rock — The Statue
**Stats:** VPIP 8-14%, PFR 6-12%, AF 1.0-2.5
**Behavior:**
- Only plays premium hands (top 10-12%)
- Folds to almost all aggression
- Tight in all positions
- Predictable and easy to play against
- Rarely bluffs

**Tells:**
- If they raise preflop: AA, KK, QQ, AK — that's almost their entire range
- If they 3-bet: AA or KK (maybe QQ)
- They fold to c-bets on boards that don't hit their range
- They're scared money — afraid to lose chips

**Counter-strategy:**
- Steal their blinds every orbit — they fold 85%+
- When they raise, fold everything except premiums
- Fold to their flop check-raises (they have it)
- Never pay off their big river bets

### Maniac — The Wild Card
**Stats:** VPIP 50%+, PFR 30%+, AF 3.5+
**Behavior:**
- Plays almost every hand
- Raises and re-raises constantly
- Makes huge overbet bluffs
- Creates chaos at the table
- Tilts other players

**Tells:**
- Their range is essentially random when they raise
- They size bets erratically
- They may shove with nothing
- They're on tilt or playing for thrills

**Counter-strategy:**
- Tighten up significantly
- Let them build the pot for you
- Call down with any strong hand (top pair+ is gold)
- Don't bluff them (they'll call or re-raise)
- Be patient — they'll give you their chips eventually

## Reading Speed

How quickly can you classify a player?

| Hands Observed | Confidence Level |
|---------------|-----------------|
| 5-10 | **Low** — you might see a trend but it could be variance |
| 10-20 | **Medium** — patterns emerge, early classification possible |
| 20-50 | **High** — reliable archetype assignment |
| 50-100 | **Very high** — detailed tendencies and street-by-street patterns |
| 100+ | **Expert** — full profile with situation-specific reads |

## Dynamic Profiling

Players change during a session. Watch for:
- **Tilt shifts:** TAG → LAG after a bad beat
- **Fatigue:** LAG → passive as energy fades
- **Stack-dependent:** Short stacks tighten up; big stacks loosen
- **Score-dependent:** Players in tournaments tighten near the bubble
- **Time-dependent:** Late at night → looser play from most players
