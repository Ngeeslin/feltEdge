import { useCallback, useEffect, useState } from "react";
import GameBoard from "./components/GameBoard";
import MicControls from "./components/MicControls";
import HandHistory from "./components/HandHistory";
import PotOdds from "./components/PotOdds";
import PlayerTendencyChart from "./components/PlayerTendencyChart";
import PlayerManager from "./components/PlayerManager";
import StrategyPanel from "./components/StrategyPanel";
import { useGameState } from "./hooks/useGameState";
import { useAudioStream } from "./hooks/useAudioStream";
import { newHand, dealRound, getPlayers, triggerMyTurn } from "./services/backendApi";
import type { PlayerProfile } from "./types/game";

export default function App() {
  const { gameState, connected, sendTranscript, sendManualUpdate } = useGameState();
  const [players, setPlayers] = useState<PlayerProfile[]>([]);
  const [quickAdvice, setQuickAdvice] = useState<string | null>(null);
  const [adviceLoading, setAdviceLoading] = useState(false);

  const handleTranscript = useCallback(
    (text: string) => sendTranscript(text, false),
    [sendTranscript],
  );

  const { listening, error, startListening, stopListening } =
    useAudioStream(handleTranscript);

  useEffect(() => {
    const load = () => getPlayers().then(setPlayers).catch(() => {});
    load();
    const interval = setInterval(load, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleQuickAdvice = async () => {
    setAdviceLoading(true);
    setQuickAdvice(null);
    try {
      const raw = await triggerMyTurn(undefined, "Quick: what should I do?");
      const action = (raw.action ?? "call").toUpperCase();
      const confidence = Math.round((raw.confidence ?? 0.5) * 100);
      const amount = raw.amount ? ` $${raw.amount}` : "";
      setQuickAdvice(`${action}${amount} — ${confidence}%`);
    } catch {
      setQuickAdvice("Error getting advice");
    } finally {
      setAdviceLoading(false);
    }
  };

  // Build a profile chart for every game player (use backend data if available, else defaults)
  const mePlayer = gameState.players.find((p) => p.isMe);
  const profileMap = new Map(players.map((p) => [p.name.toLowerCase(), p]));
  const chartProfiles: PlayerProfile[] = gameState.players.map((gp) => {
    const existing = profileMap.get(gp.name.toLowerCase());
    if (existing) return existing;
    // Baseline profile so the chart has a visible shape
    return {
      id: gp.name,
      name: gp.name,
      styleTags: ["New"],
      vpip: 30,
      pfr: 15,
      aggressionFactor: 1.5,
      handsObserved: 0,
      notes: [],
    };
  });
  // Put "me" first
  chartProfiles.sort((a, b) =>
    (a.name.toLowerCase() === mePlayer?.name.toLowerCase() ? -1 : 0) -
    (b.name.toLowerCase() === mePlayer?.name.toLowerCase() ? -1 : 0)
  );

  return (
    <>
      <div className="app-bg" />
      <div className="min-h-screen p-5 max-w-[1800px] mx-auto">
        {/* ── Header ── */}
        <header className="flex items-center justify-between mb-5">
          <div className="flex items-center gap-4">
            <div>
              <h1 className="font-display text-2xl font-bold tracking-tight" style={{ color: 'var(--text-primary)' }}>
                Felt<span style={{ color: 'var(--gold)' }}>Edge</span>
              </h1>
              <div className="flex items-center gap-2 mt-0.5">
                <span className={`connection-dot ${connected ? 'connected' : 'disconnected'}`} />
                <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
                  {connected ? 'Live' : 'Offline'}
                </span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <MicControls
              listening={listening}
              onStartListening={startListening}
              onStopListening={stopListening}
              error={error}
            />
            <button
              onClick={handleQuickAdvice}
              disabled={adviceLoading}
              className="btn btn-gold"
              style={{ padding: '8px 16px', position: 'relative' }}
            >
              {adviceLoading ? "Thinking..." : "What should I do?"}
            </button>
            {quickAdvice && (
              <span
                className="font-mono text-sm font-bold animate-in"
                style={{ color: 'var(--green)', letterSpacing: '0.02em' }}
              >
                {quickAdvice}
              </span>
            )}
            <button onClick={() => dealRound()} className="btn btn-secondary" style={{ padding: '8px 16px' }}>
              Deal
            </button>
            <button onClick={() => newHand()} className="btn btn-secondary">
              New Hand
            </button>
          </div>
        </header>

        {/* ── Main 3-column layout ── */}
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_minmax(0,2fr)_1fr] gap-4" style={{ height: 'calc(100vh - 110px)' }}>
          {/* Left: Players + Action Feed */}
          <div className="flex flex-col gap-4 min-h-0">
            <PlayerManager
              players={gameState.players}
              actionOnIndex={gameState.actionOnIndex}
              dealerIndex={gameState.dealerIndex}
              smallBlind={gameState.smallBlind}
              bigBlind={gameState.bigBlind}
              sendManualUpdate={sendManualUpdate}
            />
            <div className="flex-1 min-h-0">
              <HandHistory actionLog={gameState.actionLog} />
            </div>
          </div>

          {/* Center: Table + Stats + Player Charts */}
          <div className="flex flex-col gap-4">
            <GameBoard gameState={gameState} />
            <PotOdds gameState={gameState} />
            {chartProfiles.length > 0 && (
              <div className="grid grid-cols-3 gap-3">
                {chartProfiles.slice(0, 6).map((p) => (
                  <PlayerTendencyChart key={p.id || p.name} player={p} />
                ))}
              </div>
            )}
          </div>

          {/* Right: Strategy Chat (assistant-ui) */}
          <div className="min-h-0">
            <StrategyPanel gameState={gameState} />
          </div>
        </div>
      </div>
    </>
  );
}
