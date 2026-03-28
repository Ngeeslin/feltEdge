/**
 * WebSocket connection to the backend for game state synchronization.
 */

import type { GameState, TranscriptEntry } from "../types/game";

export interface GameSyncCallbacks {
  onStateUpdate: (state: GameState) => void;
  onTranscript: (entry: TranscriptEntry) => void;
  onError: (error: string) => void;
  onConnect: () => void;
  onDisconnect: () => void;
}

export class GameStateSync {
  private ws: WebSocket | null = null;
  private callbacks: GameSyncCallbacks;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;

  constructor(callbacks: GameSyncCallbacks) {
    this.callbacks = callbacks;
  }

  connect() {
    // In dev, connect directly to backend on 8000. In prod, same host.
    const isDev = window.location.port === "5173";
    const wsHost = isDev ? "localhost:8000" : window.location.host;
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const url = `${protocol}//${wsHost}/api/ws/game`;

    this.ws = new WebSocket(url);

    this.ws.onopen = () => {
      this.callbacks.onConnect();
    };

    this.ws.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "state_update") {
          this.callbacks.onStateUpdate(data.state);
        } else if (data.type === "transcript") {
          this.callbacks.onTranscript({
            text: data.text,
            timestamp: data.timestamp,
            isWhisper: data.is_whisper,
          });
        }
      } catch {
        // Ignore parse errors
      }
    };

    this.ws.onerror = () => {
      this.callbacks.onError("Backend connection error");
    };

    this.ws.onclose = () => {
      this.callbacks.onDisconnect();
      this.reconnectTimer = setTimeout(() => this.connect(), 3000);
    };
  }

  sendTranscript(text: string, isWhisper = false) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(
        JSON.stringify({
          type: "transcript",
          text,
          is_whisper: isWhisper,
        }),
      );
    }
  }

  sendManualUpdate(events: Record<string, unknown>[]) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(
        JSON.stringify({
          type: "manual_update",
          events,
        }),
      );
    }
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    this.ws?.close();
    this.ws = null;
  }

  get connected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }
}
