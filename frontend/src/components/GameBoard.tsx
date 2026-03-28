import type { GameState, Card } from "../types/game";

const SUIT_SYMBOLS: Record<string, string> = {
  hearts: "\u2665",
  diamonds: "\u2666",
  clubs: "\u2663",
  spades: "\u2660",
};

function CardDisplay({ card }: { card: Card }) {
  const isRed = card.suit === "hearts" || card.suit === "diamonds";
  return (
    <div className={`playing-card ${isRed ? "red" : "black"}`}>
      <span className="rank">{card.rank}</span>
      <span className="suit-symbol">{SUIT_SYMBOLS[card.suit]}</span>
    </div>
  );
}

function EmptyCard() {
  return (
    <div className="card-slot">
      <span className="question">?</span>
    </div>
  );
}

export default function GameBoard({ gameState }: { gameState: GameState }) {
  const communityCards = gameState.communityCards || [];

  return (
    <div className="poker-table">
      {/* Phase */}
      <div className="absolute top-3 left-4">
        <span className="phase-badge">{gameState.phase}</span>
      </div>

      {/* Community cards */}
      <div className="flex justify-center gap-2.5 mb-5 mt-2">
        {Array.from({ length: 5 }).map((_, i) =>
          communityCards[i] ? (
            <CardDisplay key={i} card={communityCards[i]} />
          ) : (
            <EmptyCard key={i} />
          ),
        )}
      </div>

      {/* Pot */}
      <div className="text-center mb-4">
        <span className="pot-chip">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
            <circle cx="12" cy="12" r="10" />
            <path d="M12 6v12M6 12h12" />
          </svg>
          ${gameState.pot}
        </span>
        {gameState.currentBet > 0 && (
          <span className="ml-3 text-xs font-mono" style={{ color: 'var(--orange)' }}>
            Bet: ${gameState.currentBet}
          </span>
        )}
      </div>

      {/* Players */}
      <div className="flex flex-wrap justify-center gap-2.5">
        {gameState.players.map((player, i) => {
          const isDealer = i === gameState.dealerIndex;
          const isActionOn = i === gameState.actionOnIndex && player.status === 'active';
          // Compute position labels relative to dealer
          const n = gameState.players.length;
          const relPos = n >= 2 ? (i - gameState.dealerIndex + n) % n : -1;
          const posLabel = relPos === 1 ? 'SB' : relPos === 2 ? 'BB' : null;

          return (
            <div
              key={player.name}
              className={`player-seat ${player.isMe ? 'is-me' : ''} ${
                isDealer ? 'is-dealer' : ''
              } ${player.status === 'folded' ? 'folded' : ''} ${
                player.status === 'all-in' ? 'all-in' : ''
              } ${isActionOn ? 'action-on' : ''}`}
            >
              <div className="flex items-center gap-1.5">
                <span className="text-sm font-semibold truncate" style={{ color: 'var(--text-primary)' }}>
                  {player.name}
                </span>
                {player.isMe && (
                  <span className="text-xs" style={{ color: 'var(--gold)' }}>you</span>
                )}
                {isDealer && (
                  <span className="position-badge dealer">D</span>
                )}
                {posLabel && (
                  <span className={`position-badge ${posLabel.toLowerCase()}`}>{posLabel}</span>
                )}
              </div>
              <div className="font-mono text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                ${player.chips}
              </div>
              {player.currentBet > 0 && (
                <div className="font-mono text-xs" style={{ color: 'var(--orange)' }}>
                  ${player.currentBet}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* My hand */}
      {gameState.myHand && gameState.myHand.length > 0 && (
        <div className="mt-5 flex justify-center items-center gap-2.5">
          <span className="text-xs font-display italic" style={{ color: 'rgba(255,255,255,0.3)' }}>
            Your hand
          </span>
          {gameState.myHand.map((card, i) => (
            <CardDisplay key={i} card={card} />
          ))}
        </div>
      )}
    </div>
  );
}
