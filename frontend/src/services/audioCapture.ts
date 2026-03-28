/**
 * AudioWorklet-based microphone capture → PCM 16kHz → base64.
 */

const WORKLET_CODE = `
class PCMProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this.buffer = [];
  }

  process(inputs) {
    const input = inputs[0];
    if (input.length > 0) {
      const channelData = input[0];
      // Downsample to 16kHz from whatever sample rate
      const ratio = sampleRate / 16000;
      for (let i = 0; i < channelData.length; i += ratio) {
        const idx = Math.floor(i);
        if (idx < channelData.length) {
          this.buffer.push(channelData[idx]);
        }
      }
      // Send chunks of ~0.5s (8000 samples at 16kHz)
      if (this.buffer.length >= 8000) {
        const chunk = this.buffer.splice(0, 8000);
        const int16 = new Int16Array(chunk.length);
        for (let i = 0; i < chunk.length; i++) {
          int16[i] = Math.max(-32768, Math.min(32767, Math.floor(chunk[i] * 32767)));
        }
        this.port.postMessage(int16.buffer, [int16.buffer]);
      }
    }
    return true;
  }
}

registerProcessor('pcm-processor', PCMProcessor);
`;

export class AudioCapture {
  private context: AudioContext | null = null;
  private stream: MediaStream | null = null;
  private node: AudioWorkletNode | null = null;
  private onChunk: ((base64: string) => void) | null = null;

  async start(onChunk: (base64: string) => void): Promise<void> {
    this.onChunk = onChunk;

    this.stream = await navigator.mediaDevices.getUserMedia({
      audio: { channelCount: 1, sampleRate: 16000 },
    });

    this.context = new AudioContext({ sampleRate: 16000 });

    // Load worklet from blob URL
    const blob = new Blob([WORKLET_CODE], { type: "application/javascript" });
    const url = URL.createObjectURL(blob);
    await this.context.audioWorklet.addModule(url);
    URL.revokeObjectURL(url);

    const source = this.context.createMediaStreamSource(this.stream);
    this.node = new AudioWorkletNode(this.context, "pcm-processor");

    this.node.port.onmessage = (event: MessageEvent) => {
      const buffer = event.data as ArrayBuffer;
      const base64 = arrayBufferToBase64(buffer);
      this.onChunk?.(base64);
    };

    source.connect(this.node);
    this.node.connect(this.context.destination);
  }

  stop() {
    this.node?.disconnect();
    this.stream?.getTracks().forEach((t) => t.stop());
    this.context?.close();
    this.node = null;
    this.stream = null;
    this.context = null;
  }
}

function arrayBufferToBase64(buffer: ArrayBuffer): string {
  const bytes = new Uint8Array(buffer);
  let binary = "";
  for (let i = 0; i < bytes.byteLength; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary);
}
