import type { CallEvent } from "./types";

type TranscriptHandler = (event: CallEvent) => void;

export class TranscriptSocket {
  private ws: WebSocket | null = null;
  private handlers: Set<TranscriptHandler> = new Set();
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;

  connect() {
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";
    this.ws = new WebSocket(`${wsUrl}/ws/transcripts`);

    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data) as CallEvent;
      this.handlers.forEach((handler) => handler(data));
    };

    this.ws.onclose = () => {
      this.reconnectTimer = setTimeout(() => this.connect(), 3000);
    };
  }

  subscribe(handler: TranscriptHandler) {
    this.handlers.add(handler);
    return () => {
      this.handlers.delete(handler);
    };
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    this.ws?.close();
  }
}
