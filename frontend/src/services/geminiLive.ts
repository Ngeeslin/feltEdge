/**
 * Simple speech-to-text using the browser's built-in SpeechRecognition API.
 * Falls back gracefully — no Gemini Live API complexity needed for transcription.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
declare global {
  interface Window {
    SpeechRecognition: any;
    webkitSpeechRecognition: any;
  }
}

export interface GeminiLiveCallbacks {
  onTranscript: (text: string) => void;
  onError: (error: string) => void;
  onClose: () => void;
}

export class GeminiLiveConnection {
  private recognition: any = null;
  private callbacks: GeminiLiveCallbacks;
  private running = false;

  constructor(callbacks: GeminiLiveCallbacks) {
    this.callbacks = callbacks;
  }

  connect(_token?: string) {
    const SpeechRecognition =
      window.SpeechRecognition || (window as unknown as Record<string, unknown>).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      this.callbacks.onError("Speech recognition not supported in this browser");
      return;
    }

    this.recognition = new SpeechRecognition();
    this.recognition.continuous = true;
    this.recognition.interimResults = true;
    this.recognition.lang = "en-US";

    this.recognition.onresult = (event: any) => {
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i];
        if (result.isFinal) {
          const text = result[0].transcript.trim();
          if (text) {
            console.log("[speech] Final:", text);
            this.callbacks.onTranscript(text);
          }
        }
      }
    };

    this.recognition.onerror = (event: any) => {
      console.error("[speech] Error:", event.error);
      if (event.error !== "no-speech" && event.error !== "aborted") {
        this.callbacks.onError(`Speech error: ${event.error}`);
      }
    };

    this.recognition.onend = () => {
      // Auto-restart if still supposed to be running
      if (this.running) {
        try {
          this.recognition?.start();
        } catch {
          // Already started
        }
      } else {
        this.callbacks.onClose();
      }
    };

    this.running = true;
    this.recognition.start();
    console.log("[speech] Started listening");
  }

  // Not needed for browser speech recognition, but keep the interface
  sendAudio(_base64Pcm: string) {}

  disconnect() {
    this.running = false;
    this.recognition?.stop();
    this.recognition = null;
  }

  get connected(): boolean {
    return this.running;
  }
}
