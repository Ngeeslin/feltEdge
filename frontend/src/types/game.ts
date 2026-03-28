export type Suit = "hearts" | "diamonds" | "clubs" | "spades";
export type Rank = "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" | "10" | "J" | "Q" | "K" | "A";

export interface Card {
  rank: Rank;
  suit: Suit;
}

export type Phase = "waiting" | "preflop" | "flop" | "turn" | "river" | "showdown";
export type PlayerAction = "fold" | "check" | "call" | "raise" | "all-in";
export type PlayerStatus = "active" | "folded" | "all-in" | "out";

export interface Player {
  name: string;
  chips: number;
  currentBet: number;
  status: PlayerStatus;
  seatIndex: number;
  isMe: boolean;
}

export interface ActionLogEntry {
  player: string;
  action: PlayerAction;
  amount?: number;
  timestamp: number;
  source: "voice" | "manual" | "whisper";
}

export interface GameState {
  phase: Phase;
  communityCards: Card[];
  pot: number;
  currentBet: number;
  dealerIndex: number;
  smallBlind: number;
  bigBlind: number;
  actionOnIndex: number;
  winOdds: number;
  players: Player[];
  myHand: Card[];
  actionLog: ActionLogEntry[];
}

export interface PlayerProfile {
  id: string;
  name: string;
  styleTags: string[];
  vpip: number;       // Voluntarily Put $ In Pot %
  pfr: number;        // Pre-Flop Raise %
  aggressionFactor: number;
  handsObserved: number;
  notes: string[];
}

export interface Recommendation {
  action: "fold" | "call" | "raise";
  amount?: number;
  confidence: number;
  potOdds: number;
  winProbability: number;
  reasoning: string;
  agentTrace: {
    handAnalysis: string;
    potOddsAnalysis: string;
    opponentProfile: string;
    finalStrategy: string;
  };
}

export interface TranscriptEntry {
  text: string;
  timestamp: number;
  isWhisper: boolean;
  speaker?: string;
}
