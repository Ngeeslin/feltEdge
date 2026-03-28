import { useState, useRef, useCallback } from "react";
import { GeminiLiveConnection } from "../services/geminiLive";

export function useAudioStream(onTranscript: (text: string) => void) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const connectionRef = useRef<GeminiLiveConnection | null>(null);

  const startListening = useCallback(async () => {
    try {
      setError(null);
      const connection = new GeminiLiveConnection({
        onTranscript: (text) => onTranscript(text),
        onError: (err) => setError(err),
        onClose: () => setListening(false),
      });
      connection.connect();
      connectionRef.current = connection;
      setListening(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start");
      setListening(false);
    }
  }, [onTranscript]);

  const stopListening = useCallback(() => {
    connectionRef.current?.disconnect();
    connectionRef.current = null;
    setListening(false);
  }, []);

  return { listening, error, startListening, stopListening };
}
