import time
from backend.models.schemas import (
    GameState, Player, Card, Phase, PlayerAction, PlayerStatus, ActionLogEntry
)
from backend.services.pot_odds import estimate_hand_strength


class GameStateManager:
    """Manages the poker game state machine."""

    def __init__(self):
        self.state = GameState()
        self._subscribers: list = []

    def reset_hand(self):
        """Reset for a new hand (no blinds, no dealer move — use start_new_hand for full flow)."""
        self.state.phase = Phase.preflop
        self.state.community_cards = []
        self.state.pot = 0
        self.state.current_bet = 0
        self.state.my_hand = []
        self.state.action_log = []
        self.state.action_on_index = -1
        for p in self.state.players:
            if p.status != PlayerStatus.out:
                p.status = PlayerStatus.active
                p.current_bet = 0

    def start_new_hand(self):
        """Reset state and move dealer. Call deal() after to post blinds."""
        self.state.phase = Phase.preflop
        self.state.community_cards = []
        self.state.pot = 0
        self.state.current_bet = 0
        self.state.my_hand = []
        self.state.action_log = []
        self.state.action_on_index = -1
        for p in self.state.players:
            if p.status != PlayerStatus.out:
                p.status = PlayerStatus.active
                p.current_bet = 0
        # Move dealer
        if len(self.state.players) >= 2:
            self.state.dealer_index = (self.state.dealer_index + 1) % len(self.state.players)

    def deal(self):
        """Post blinds and set action to UTG. Call after start_new_hand()."""
        n = len(self.state.players)
        if n < 2:
            self.state.action_on_index = 0 if n == 1 else -1
            return

        def _next_active(start: int) -> int:
            for offset in range(1, n + 1):
                idx = (start + offset) % n
                if self.state.players[idx].status == PlayerStatus.active:
                    return idx
            return -1

        # Post small blind
        sb_idx = _next_active(self.state.dealer_index)
        if sb_idx >= 0:
            sb_player = self.state.players[sb_idx]
            sb_amt = min(self.state.small_blind, sb_player.chips)
            sb_player.chips -= sb_amt
            sb_player.current_bet = sb_amt
            self.state.pot += sb_amt
            self.state.action_log.append(ActionLogEntry(
                player=sb_player.name, action=PlayerAction.call,
                amount=sb_amt, timestamp=time.time(), source="auto",
            ))

        # Post big blind
        bb_idx = _next_active(sb_idx) if sb_idx >= 0 else _next_active(self.state.dealer_index)
        if bb_idx >= 0:
            bb_player = self.state.players[bb_idx]
            bb_amt = min(self.state.big_blind, bb_player.chips)
            bb_player.chips -= bb_amt
            bb_player.current_bet = bb_amt
            self.state.pot += bb_amt
            self.state.current_bet = bb_amt
            self.state.action_log.append(ActionLogEntry(
                player=bb_player.name, action=PlayerAction.call,
                amount=bb_amt, timestamp=time.time(), source="auto",
            ))

        # Action on UTG (player after BB)
        utg_idx = _next_active(bb_idx) if bb_idx >= 0 else 0
        self.state.action_on_index = utg_idx if utg_idx >= 0 else 0

    def reset_action_for_street(self):
        """Reset action to first active player after dealer (for flop/turn/river)."""
        if not self.state.players:
            return
        n = len(self.state.players)
        # Reset current bets for new street
        for p in self.state.players:
            p.current_bet = 0
        self.state.current_bet = 0
        # First active player after dealer
        for offset in range(1, n + 1):
            idx = (self.state.dealer_index + offset) % n
            if self.state.players[idx].status in (PlayerStatus.active, PlayerStatus.all_in):
                self.state.action_on_index = idx
                return

    def add_player(self, name: str, chips: int = 1000, is_me: bool = False):
        existing = next((p for p in self.state.players if p.name.lower() == name.lower()), None)
        if existing:
            return existing
        seat = len(self.state.players)
        player = Player(name=name, chips=chips, seat_index=seat, is_me=is_me)
        self.state.players.append(player)
        return player

    def remove_player(self, name: str):
        self.state.players = [p for p in self.state.players if p.name.lower() != name.lower()]

    def set_phase(self, phase: Phase):
        self.state.phase = phase

    def set_community_cards(self, cards: list[Card]):
        self.state.community_cards = cards

    def add_community_cards(self, cards: list[Card]):
        self.state.community_cards.extend(cards)

    def set_my_hand(self, cards: list[Card]):
        self.state.my_hand = cards

    def record_action(self, player_name: str, action: PlayerAction, amount: int | None = None, source: str = "voice"):
        player = next((p for p in self.state.players if p.name.lower() == player_name.lower()), None)
        if not player:
            return  # Only record actions for manually added players

        # Compute the actual chip cost for this action
        cost = 0

        if action == PlayerAction.fold:
            player.status = PlayerStatus.folded

        elif action == PlayerAction.check:
            pass  # No cost

        elif action == PlayerAction.call:
            # Call = match the current bet. Cost is the difference.
            cost = self.state.current_bet - player.current_bet
            cost = max(0, min(cost, player.chips))  # Can't bet more than you have

        elif action == PlayerAction.raise_:
            # Amount is the raise-to total. If no amount given, default to 2x current bet.
            raise_to = amount if amount else self.state.current_bet * 2
            cost = raise_to - player.current_bet
            cost = max(0, min(cost, player.chips))
            self.state.current_bet = player.current_bet + cost

        elif action == PlayerAction.all_in:
            cost = player.chips
            new_total = player.current_bet + cost
            if new_total > self.state.current_bet:
                self.state.current_bet = new_total
            player.status = PlayerStatus.all_in

        # Apply chip transfer
        if cost > 0:
            player.chips -= cost
            player.current_bet += cost
            self.state.pot += cost

        # Log the action with the actual cost
        entry = ActionLogEntry(
            player=player.name,
            action=action,
            amount=cost if cost > 0 else amount,
            timestamp=time.time(),
            source=source,
        )
        self.state.action_log.append(entry)

        # Advance action to next player
        for i, p in enumerate(self.state.players):
            if p.name.lower() == player_name.lower():
                self.state.action_on_index = i
                break
        self.advance_action()

    def set_blinds(self, small_blind: int, big_blind: int):
        self.state.small_blind = small_blind
        self.state.big_blind = big_blind

    def set_action_on(self, index: int):
        if 0 <= index < len(self.state.players):
            self.state.action_on_index = index

    def set_action_on_by_name(self, name: str):
        for i, p in enumerate(self.state.players):
            if p.name.lower() == name.lower():
                self.state.action_on_index = i
                return

    def advance_action(self):
        """Move action to the next active player."""
        if not self.state.players:
            return
        n = len(self.state.players)
        start = self.state.action_on_index
        for offset in range(1, n + 1):
            idx = (start + offset) % n
            if self.state.players[idx].status in (PlayerStatus.active, PlayerStatus.all_in):
                self.state.action_on_index = idx
                return

    def get_action_on_player(self) -> Player | None:
        idx = self.state.action_on_index
        if 0 <= idx < len(self.state.players):
            return self.state.players[idx]
        return None

    def set_pot(self, amount: int):
        self.state.pot = amount

    def move_dealer(self):
        if self.state.players:
            self.state.dealer_index = (self.state.dealer_index + 1) % len(self.state.players)

    def to_dict(self) -> dict:
        d = self.state.model_dump()
        # Compute live win odds if we have hole cards
        my_hand = [{"rank": c.rank.value, "suit": c.suit.value} for c in self.state.my_hand]
        community = [{"rank": c.rank.value, "suit": c.suit.value} for c in self.state.community_cards]
        num_active = sum(1 for p in self.state.players if p.status in (PlayerStatus.active, PlayerStatus.all_in) and not p.is_me)
        if my_hand:
            d["win_odds"] = round(estimate_hand_strength(my_hand, community, max(num_active, 1)) * 100, 1)
        else:
            d["win_odds"] = 0
        return d

    def get_context_summary(self) -> str:
        """Return a text summary for LLM context."""
        active = [p for p in self.state.players if p.status in (PlayerStatus.active, PlayerStatus.all_in)]
        my_hand_str = ", ".join(f"{c.rank.value}{c.suit.value[0]}" for c in self.state.my_hand) or "unknown"
        community_str = ", ".join(f"{c.rank.value}{c.suit.value[0]}" for c in self.state.community_cards) or "none"
        recent_actions = self.state.action_log[-10:]
        actions_str = "; ".join(
            f"{a.player} {a.action.value}" + (f" ${a.amount}" if a.amount else "")
            for a in recent_actions
        ) or "none"

        return f"""Phase: {self.state.phase.value}
My hand: {my_hand_str}
Community cards: {community_str}
Pot: ${self.state.pot}, Current bet: ${self.state.current_bet}
Active players: {', '.join(p.name for p in active)}
Recent actions: {actions_str}"""


# Singleton instance
game_manager = GameStateManager()
