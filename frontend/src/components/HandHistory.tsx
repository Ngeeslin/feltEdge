import type { ActionLogEntry } from "../types/game";

export default function HandHistory({
  actionLog,
}: {
  actionLog: ActionLogEntry[];
}) {
  const actions = actionLog ?? [];

  return (
    <div className="panel flex flex-col h-full">
      <div className="panel-header">
        <h3>Actions</h3>
      </div>
      <div className="flex-1 overflow-y-auto px-4 py-3 scroll-styled">
        {actions.length === 0 && (
          <p className="text-sm italic" style={{ color: 'var(--text-muted)' }}>
            No actions yet...
          </p>
        )}
        {actions.map((entry, i) => (
          <div key={i} className="flex items-center gap-2.5 py-1 animate-in">
            <span className="text-sm font-medium w-20 truncate" style={{ color: 'var(--blue)' }}>
              {entry.player}
            </span>
            <span className={`action-badge ${entry.action}`}>
              {entry.action}
            </span>
            {entry.amount != null && (
              <span className="font-mono text-xs" style={{ color: 'var(--gold)' }}>
                ${entry.amount}
              </span>
            )}
            <span className="text-xs ml-auto" style={{ color: 'var(--text-muted)', fontSize: 10 }}>
              {entry.source}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
