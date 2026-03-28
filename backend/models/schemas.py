from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional


class Suit(str, Enum):
    hearts = "hearts"
    diamonds = "diamonds"
    clubs = "clubs"
    spades = "spades"


class Rank(str, Enum):
    two = "2"
    three = "3"
    four = "4"
    five = "5"
    six = "6"
    seven = "7"
    eight = "8"
    nine = "9"
    ten = "10"
    jack = "J"
    queen = "Q"
    king = "K"
    ace = "A"


class Card(BaseModel):
    rank: Rank
    suit: Suit


class Phase(str, Enum):
    waiting = "waiting"
    preflop = "preflop"
    flop = "flop"
    turn = "turn"
    river = "river"
    showdown = "showdown"


class PlayerAction(str, Enum):
    fold = "fold"
    check = "check"
    call = "call"
    raise_ = "raise"
    all_in = "all-in"


class PlayerStatus(str, Enum):
    active = "active"
    folded = "folded"
    all_in = "all-in"
    out = "out"


class Player(BaseModel):
    name: str
    chips: int = 1000
    current_bet: int = 0
    status: PlayerStatus = PlayerStatus.active
    seat_index: int = 0
    is_me: bool = False


class ActionLogEntry(BaseModel):
    player: str
    action: PlayerAction
    amount: Optional[int] = None
    timestamp: float
    source: str = "voice"


class GameState(BaseModel):
    phase: Phase = Phase.waiting
    community_cards: list[Card] = Field(default_factory=list)
    pot: int = 0
    current_bet: int = 0
    dealer_index: int = 0
    small_blind: int = 5
    big_blind: int = 10
    action_on_index: int = -1  # -1 = not set
    players: list[Player] = Field(default_factory=list)
    my_hand: list[Card] = Field(default_factory=list)
    action_log: list[ActionLogEntry] = Field(default_factory=list)


class PlayerProfile(BaseModel):
    id: str = ""
    name: str
    style_tags: list[str] = Field(default_factory=list)
    vpip: float = 0.0
    pfr: float = 0.0
    aggression_factor: float = 0.0
    hands_observed: int = 0
    notes: list[str] = Field(default_factory=list)


class Recommendation(BaseModel):
    action: str  # fold, call, raise
    amount: Optional[int] = None
    confidence: float = 0.0
    pot_odds: float = 0.0
    win_probability: float = 0.0
    reasoning: str = ""
    agent_trace: dict = Field(default_factory=dict)


class TranscriptChunk(BaseModel):
    text: str
    is_whisper: bool = False
    timestamp: float = 0.0


class TokenResponse(BaseModel):
    token: str


class MyTurnRequest(BaseModel):
    game_state: Optional[GameState] = None
    question: Optional[str] = None
