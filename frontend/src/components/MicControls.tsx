export default function MicControls({
  listening,
  onStartListening,
  onStopListening,
  error,
}: {
  listening: boolean;
  onStartListening: () => void;
  onStopListening: () => void;
  error: string | null;
}) {
  return (
    <div className="flex items-center gap-2.5">
      <button
        onClick={listening ? onStopListening : onStartListening}
        className={`btn ${listening ? 'btn-listen active' : 'btn-listen'}`}
      >
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
          <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
          <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
          <line x1="12" y1="19" x2="12" y2="22" />
        </svg>
        {listening ? 'Listening' : 'Listen'}
      </button>

      {error && (
        <span className="text-xs" style={{ color: 'var(--red)' }}>{error}</span>
      )}
    </div>
  );
}
