import type { GameState } from "../types/game";

export default function PotOdds({ gameState }: { gameState: GameState }) {
  const pot = gameState.pot;
  const bet = gameState.currentBet;
  const myBet = gameState.players.find((p) => p.isMe)?.currentBet || 0;
  const callAmount = Math.max(bet - myBet, 0);
  const potOdds = callAmount > 0 ? ((callAmount / (pot + callAmount)) * 100).toFixed(1) : "—";

  return (
    <div className="panel">
      <div className="panel-body">
        <div className="grid grid-cols-4 gap-3 text-center">
          <div>
            <div className="stat-value" style={{ color: 'var(--gold-bright)' }}>${pot}</div>
            <div className="stat-label">Pot</div>
          </div>
          <div>
            <div className="stat-value" style={{ color: 'var(--orange)' }}>${callAmount}</div>
            <div className="stat-label">To Call</div>
          </div>
          <div>
            <div className="stat-value" style={{ color: 'var(--blue)' }}>{potOdds}{potOdds !== "—" ? "%" : ""}</div>
            <div className="stat-label">Pot Odds</div>
          </div>
          <div>
            <div className="stat-value" style={{ color: gameState.winOdds > 0 ? 'var(--green)' : 'var(--text-muted)' }}>
              {gameState.winOdds > 0 ? `${gameState.winOdds}%` : "—"}
            </div>
            <div className="stat-label">Win Odds</div>
          </div>
        </div>
      </div>
    </div>
  );
}
