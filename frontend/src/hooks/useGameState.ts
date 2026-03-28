import { useState, useEffect, useRef, useCallback } from "react";
import type { GameState, TranscriptEntry } from "../types/game";
import { GameStateSync } from "../services/gameStateSync";

const DEFAULT_STATE: GameState = {
  phase: "waiting",
  communityCards: [],
  pot: 0,
  currentBet: 0,
  dealerIndex: 0,
  smallBlind: 5,
  bigBlind: 10,
  actionOnIndex: -1,
  winOdds: 0,
  players: [],
  myHand: [],
  actionLog: [],
};

/** Map snake_case backend state to camelCase frontend types. */
function mapState(raw: Record<string, unknown>): GameState {
  return {
    phase: (raw.phase as GameState["phase"]) ?? "waiting",
    communityCards: (raw.community_cards ?? raw.communityCards ?? []) as GameState["communityCards"],
    pot: (raw.pot as number) ?? 0,
    currentBet: ((raw.current_bet ?? raw.currentBet) as number) ?? 0,
    dealerIndex: ((raw.dealer_index ?? raw.dealerIndex) as number) ?? 0,
    smallBlind: ((raw.small_blind ?? raw.smallBlind) as number) ?? 5,
    bigBlind: ((raw.big_blind ?? raw.bigBlind) as number) ?? 10,
    actionOnIndex: ((raw.action_on_index ?? raw.actionOnIndex) as number) ?? -1,
    winOdds: ((raw.win_odds ?? raw.winOdds) as number) ?? 0,
    players: ((raw.players ?? []) as Record<string, unknown>[]).map((p) => ({
      name: (p.name as string) ?? "",
      chips: (p.chips as number) ?? 0,
      currentBet: ((p.current_bet ?? p.currentBet) as number) ?? 0,
      status: (p.status as string as GameState["players"][0]["status"]) ?? "active",
      seatIndex: ((p.seat_index ?? p.seatIndex) as number) ?? 0,
      isMe: ((p.is_me ?? p.isMe) as boolean) ?? false,
    })),
    myHand: (raw.my_hand ?? raw.myHand ?? []) as GameState["myHand"],
    actionLog: ((raw.action_log ?? raw.actionLog ?? []) as Record<string, unknown>[]).map((a) => ({
      player: (a.player as string) ?? "",
      action: (a.action as string as GameState["actionLog"][0]["action"]) ?? "check",
      amount: a.amount as number | undefined,
      timestamp: (a.timestamp as number) ?? 0,
      source: (a.source as string as GameState["actionLog"][0]["source"]) ?? "voice",
    })),
  };
}

export function useGameState() {
  const [gameState, setGameState] = useState<GameState>(DEFAULT_STATE);
  const [transcripts, setTranscripts] = useState<TranscriptEntry[]>([]);
  const [connected, setConnected] = useState(false);
  const syncRef = useRef<GameStateSync | null>(null);

  useEffect(() => {
    const sync = new GameStateSync({
      onStateUpdate: (state) => setGameState(mapState(state as unknown as Record<string, unknown>)),
      onTranscript: (entry) => setTranscripts((prev) => [...prev.slice(-100), entry]),
      onError: (err) => console.error("Game sync error:", err),
      onConnect: () => setConnected(true),
      onDisconnect: () => setConnected(false),
    });
    sync.connect();
    syncRef.current = sync;
    return () => sync.disconnect();
  }, []);

  const sendTranscript = useCallback((text: string, isWhisper = false) => {
    syncRef.current?.sendTranscript(text, isWhisper);
  }, []);

  const sendManualUpdate = useCallback((events: Record<string, unknown>[]) => {
    syncRef.current?.sendManualUpdate(events);
  }, []);

  return { gameState, transcripts, connected, sendTranscript, sendManualUpdate };
}
