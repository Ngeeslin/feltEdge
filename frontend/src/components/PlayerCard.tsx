import type { Player } from "../types/game";

export default function PlayerCard({
  player,
  isDealer,
}: {
  player: Player;
  isDealer: boolean;
}) {
  return (
    <div
      className={`player-seat ${player.isMe ? 'is-me' : ''} ${
        isDealer ? 'is-dealer' : ''
      } ${player.status === 'folded' ? 'folded' : ''} ${
        player.status === 'all-in' ? 'all-in' : ''
      }`}
    >
      <div className="text-sm font-semibold truncate" style={{ color: 'var(--text-primary)' }}>
        {player.name}
        {player.isMe && (
          <span className="ml-1 text-xs" style={{ color: 'var(--gold)' }}>you</span>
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
}
