import { useState, useRef, useCallback } from "react";
import { GeminiLiveConnection } from "../services/geminiLive";

export function useWhisperMode(onWhisper: (text: string) => void) {
  const [whispering, setWhispering] = useState(false);
  const connectionRef = useRef<GeminiLiveConnection | null>(null);
  const bufferRef = useRef<string>("");

  const startWhisper = useCallback(() => {
    bufferRef.current = "";

    const connection = new GeminiLiveConnection({
      onTranscript: (text) => {
        bufferRef.current += " " + text;
      },
      onError: () => {},
      onClose: () => {},
    });
    connection.connect();
    connectionRef.current = connection;
    setWhispering(true);
  }, []);

  const stopWhisper = useCallback(() => {
    connectionRef.current?.disconnect();
    connectionRef.current = null;
    setWhispering(false);

    const text = bufferRef.current.trim();
    if (text) {
      onWhisper(text);
    }
  }, [onWhisper]);

  return { whispering, startWhisper, stopWhisper };
}
