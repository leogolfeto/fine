import EventSource from 'react-native-sse';

import { API_URL } from '../config/apiUrl';

const INACTIVITY_MS = 15_000;
const RECONNECT_MS = 5_000;

export type StatusStreamHandlers = {
  onConnected: () => void;
  onServerTime: (serverTime: Date) => void;
  onDisconnected: () => void;
};

type Timer = ReturnType<typeof setTimeout>;

// A react-native-sse não reabre a conexão após erro de rede (API fora do ar),
// por isso a reconexão com espera fixa é feita aqui (pollingInterval: 0 a desliga na lib).
export class StatusStream {
  private source: EventSource<'status'> | null = null;
  private inactivityTimer: Timer | undefined;
  private retryTimer: Timer | undefined;
  private stopped = false;

  constructor(private readonly handlers: StatusStreamHandlers) {}

  start(): void {
    this.connect();
  }

  stop(): void {
    this.stopped = true;
    this.clearTimers();
    this.closeSource();
  }

  reconnectNow(): void {
    if (!this.stopped) this.connect();
  }

  private connect(): void {
    this.clearTimers();
    this.closeSource();
    const source = new EventSource<'status'>(`${API_URL}/events/status`, { pollingInterval: 0 });
    source.addEventListener('open', () => this.markAlive());
    source.addEventListener('status', (event) => this.receive(event.data));
    source.addEventListener('error', () => this.fail());
    source.addEventListener('close', () => this.fail());
    this.source = source;
    this.armInactivity();
  }

  private receive(data: string | null): void {
    this.markAlive();
    const serverTime = data ? (JSON.parse(data) as { server_time?: string }).server_time : null;
    if (serverTime) this.handlers.onServerTime(new Date(serverTime));
  }

  private markAlive(): void {
    this.handlers.onConnected();
    this.armInactivity();
  }

  private armInactivity(): void {
    clearTimeout(this.inactivityTimer);
    this.inactivityTimer = setTimeout(() => this.fail(), INACTIVITY_MS);
  }

  private fail(): void {
    if (this.stopped) return;
    this.handlers.onDisconnected();
    this.clearTimers();
    this.closeSource();
    this.retryTimer = setTimeout(() => this.connect(), RECONNECT_MS);
  }

  private clearTimers(): void {
    clearTimeout(this.inactivityTimer);
    clearTimeout(this.retryTimer);
  }

  private closeSource(): void {
    this.source?.removeAllEventListeners();
    this.source?.close();
    this.source = null;
  }
}
