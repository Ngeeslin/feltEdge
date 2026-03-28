import { useEffect, useRef } from "react";
import type { TranscriptEntry } from "../types/game";

export default function TranscriptFeed({
  transcripts,
}: {
  transcripts: TranscriptEntry[];
}) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [transcripts]);

  return (
    <div className="panel flex flex-col h-full">
      <div className="panel-header">
        <h3>Transcript</h3>
        <span className="text-xs font-mono" style={{ color: 'var(--text-muted)' }}>
          {transcripts.length} lines
        </span>
      </div>
      <div className="flex-1 overflow-y-auto p-4 scroll-styled">
        {transcripts.length === 0 && (
          <p className="text-sm italic" style={{ color: 'var(--text-muted)' }}>
            Click Listen to start capturing the table...
          </p>
        )}
        {transcripts.map((entry, i) => (
          <div key={i} className={`transcript-line ${entry.isWhisper ? 'whisper' : ''} animate-in`}>
            {entry.speaker && (
              <span className="transcript-speaker">{entry.speaker}: </span>
            )}
            {entry.isWhisper && (
              <span style={{ color: 'var(--gold-dim)', fontSize: 11 }}>[whisper] </span>
            )}
            {entry.text}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
