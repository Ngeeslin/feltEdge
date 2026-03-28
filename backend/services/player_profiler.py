"""Track and analyze player tendencies."""

import uuid
from backend.models.schemas import PlayerProfile, PlayerAction
from backend.models.database import upsert_player, get_all_players


class PlayerProfiler:
    """Tracks player statistics and behavioral patterns."""

    def __init__(self):
        self.profiles: dict[str, PlayerProfile] = {}
        self._action_history: dict[str, list[dict]] = {}

    async def load_from_db(self):
        players = await get_all_players()
        for p in players:
            profile = PlayerProfile(**p)
            self.profiles[profile.name.lower()] = profile

    def get_or_create(self, name: str) -> PlayerProfile:
        key = name.lower()
        if key not in self.profiles:
            self.profiles[key] = PlayerProfile(
                id=str(uuid.uuid4()), name=name
            )
            self._action_history[key] = []
        return self.profiles[key]

    def record_action(self, player_name: str, action: PlayerAction, phase: str, amount: int | None = None):
        profile = self.get_or_create(player_name)
        key = player_name.lower()

        if key not in self._action_history:
            self._action_history[key] = []

        self._action_history[key].append({
            "action": action.value,
            "phase": phase,
            "amount": amount,
        })

        # Update stats
        actions = self._action_history[key]
        total = len(actions)
        if total == 0:
            return

        # VPIP: % of hands where player voluntarily put money in
        voluntary = sum(1 for a in actions if a["action"] in ("call", "raise", "all-in"))
        profile.vpip = round(voluntary / total * 100, 1)

        # PFR: % of preflop raises
        preflop_actions = [a for a in actions if a["phase"] == "preflop"]
        preflop_raises = sum(1 for a in preflop_actions if a["action"] in ("raise", "all-in"))
        profile.pfr = round(preflop_raises / max(len(preflop_actions), 1) * 100, 1)

        # Aggression factor: (raise + bet) / call
        raises = sum(1 for a in actions if a["action"] in ("raise", "all-in"))
        calls = sum(1 for a in actions if a["action"] == "call")
        profile.aggression_factor = round(raises / max(calls, 1), 2)

        profile.hands_observed = total

        # Update style tags
        profile.style_tags = self._compute_style_tags(profile)

    def _compute_style_tags(self, profile: PlayerProfile) -> list[str]:
        tags = []
        if profile.vpip > 40:
            tags.append("loose")
        elif profile.vpip < 20:
            tags.append("tight")
        else:
            tags.append("moderate")

        if profile.aggression_factor > 2:
            tags.append("aggressive")
        elif profile.aggression_factor < 0.8:
            tags.append("passive")

        if profile.pfr > 25:
            tags.append("raises-often")
        if profile.vpip > 50 and profile.aggression_factor > 2:
            tags.append("maniac")
        if profile.vpip < 15 and profile.aggression_factor > 2:
            tags.append("nit-aggro")

        return tags

    def add_note(self, player_name: str, note: str):
        profile = self.get_or_create(player_name)
        profile.notes.append(note)

    def get_profile_summary(self, player_name: str) -> str:
        key = player_name.lower()
        if key not in self.profiles:
            return f"No data on {player_name}."

        p = self.profiles[key]
        tags = ", ".join(p.style_tags) or "unknown style"
        notes = "; ".join(p.notes[-3:]) if p.notes else "no notes"
        return (
            f"{p.name}: {tags} | VPIP: {p.vpip}% | PFR: {p.pfr}% | "
            f"AF: {p.aggression_factor} | Hands: {p.hands_observed} | Notes: {notes}"
        )

    def get_all_summaries(self) -> str:
        if not self.profiles:
            return "No player data yet."
        return "\n".join(self.get_profile_summary(p.name) for p in self.profiles.values())

    async def save_all(self):
        for profile in self.profiles.values():
            await upsert_player(profile.model_dump())


# Singleton
profiler = PlayerProfiler()
