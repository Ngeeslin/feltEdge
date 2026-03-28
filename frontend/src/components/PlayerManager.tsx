import { useState } from "react";
import type { Player } from "../types/game";

const inputStyle = {
  background: "var(--noir-card)",
  border: "1px solid var(--noir-border)",
  color: "var(--text-primary)",
  fontFamily: "DM Sans, sans-serif",
  borderRadius: 8,
};

export default function PlayerManager({
  players,
  actionOnIndex,
  dealerIndex,
  smallBlind,
  bigBlind,
  sendManualUpdate,
}: {
  players: Player[];
  actionOnIndex: number;
  dealerIndex: number;
  smallBlind: number;
  bigBlind: number;
  sendManualUpdate: (events: Record<string, unknown>[]) => void;
}) {
  const [name, setName] = useState("");
  const [isMe, setIsMe] = useState(false);

  const addPlayer = () => {
    const trimmed = name.trim();
    if (!trimmed) return;
    sendManualUpdate([{ type: "player_join", name: trimmed, is_me: isMe }]);
    setName("");
    setIsMe(false);
  };

  const removePlayer = (playerName: string) => {
    sendManualUpdate([{ type: "player_remove", name: playerName }]);
  };

  const setActionOn = (index: number) => {
    sendManualUpdate([{ type: "set_action_on", index }]);
  };

  const setBlinds = (sb: number, bb: number) => {
    sendManualUpdate([{ type: "set_blinds", small_blind: sb, big_blind: bb }]);
  };

  return (
    <div className="panel">
      <div className="panel-header">
        <h3>Players</h3>
        <span className="text-xs" style={{ color: "var(--text-muted)" }}>
          {players.length} seated
        </span>
      </div>
      <div className="px-4 py-3">
        {/* Add player */}
        <div className="flex gap-2 mb-2">
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && addPlayer()}
            placeholder="Player name..."
            className="flex-1 px-3 py-2 rounded text-sm focus:outline-none"
            style={inputStyle}
          />
          <button onClick={addPlayer} className="btn btn-gold" style={{ padding: "8px 14px", fontSize: 12 }}>
            Add
          </button>
        </div>
        <label
          className="flex items-center gap-2 text-xs mb-3 cursor-pointer select-none"
          style={{ color: "var(--text-muted)" }}
        >
          <input
            type="checkbox"
            checked={isMe}
            onChange={(e) => setIsMe(e.target.checked)}
            style={{ accentColor: "var(--gold)" }}
          />
          This is me
        </label>

        {/* Blinds */}
        <div className="flex items-center gap-3 mb-3">
          <label className="flex items-center gap-1.5 text-xs" style={{ color: "var(--text-muted)" }}>
            SB
            <input
              type="number"
              value={smallBlind}
              onChange={(e) => setBlinds(Number(e.target.value) || 0, bigBlind)}
              className="px-2 py-1 rounded text-xs w-16 focus:outline-none"
              style={inputStyle}
              min={0}
            />
          </label>
          <label className="flex items-center gap-1.5 text-xs" style={{ color: "var(--text-muted)" }}>
            BB
            <input
              type="number"
              value={bigBlind}
              onChange={(e) => setBlinds(smallBlind, Number(e.target.value) || 0)}
              className="px-2 py-1 rounded text-xs w-16 focus:outline-none"
              style={inputStyle}
              min={0}
            />
          </label>
        </div>

        {/* Player pills */}
        <div className="flex flex-wrap gap-2">
          {players.map((p, i) => {
            const isActionOn = i === actionOnIndex;
            const n = players.length;
            const relPos = n >= 2 ? (i - dealerIndex + n) % n : -1;
            const posLabel = relPos === 0 ? "D" : relPos === 1 ? "SB" : relPos === 2 ? "BB" : null;
            return (
              <span
                key={p.name}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium cursor-pointer select-none"
                onClick={() => setActionOn(i)}
                title={isActionOn ? "Action is on this player" : "Click to set action on this player"}
                style={{
                  background: isActionOn
                    ? "rgba(76, 175, 80, 0.15)"
                    : p.isMe
                      ? "rgba(201, 168, 76, 0.15)"
                      : "var(--noir-card)",
                  border: `1px solid ${
                    isActionOn
                      ? "var(--green)"
                      : p.isMe
                        ? "var(--gold)"
                        : "var(--noir-border)"
                  }`,
                  color: isActionOn
                    ? "var(--green)"
                    : p.isMe
                      ? "var(--gold)"
                      : "var(--text-primary)",
                }}
              >
                {p.isMe && <span style={{ fontSize: 11 }}>&#9733;</span>}
                {isActionOn && <span style={{ fontSize: 9 }}>&#9654;</span>}
                {posLabel && (
                  <span
                    className="inline-flex items-center justify-center rounded-full"
                    style={{
                      width: 16, height: 16, fontSize: 8, fontWeight: 700, flexShrink: 0,
                      background: posLabel === "D" ? "var(--gold)" : posLabel === "SB" ? "var(--blue)" : "var(--orange)",
                      color: posLabel === "D" ? "var(--noir-bg)" : "#fff",
                    }}
                  >
                    {posLabel}
                  </span>
                )}
                {p.name}
                <button
                  onClick={(e) => { e.stopPropagation(); removePlayer(p.name); }}
                  className="ml-1 cursor-pointer"
                  style={{
                    background: "none",
                    border: "none",
                    color: "var(--text-muted)",
                    fontSize: 14,
                    lineHeight: 1,
                    padding: 0,
                  }}
                >
                  &times;
                </button>
              </span>
            );
          })}
        </div>
      </div>
    </div>
  );
}
