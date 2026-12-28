/**
 * Privacy-Safe Playtest Telemetry (Patpat Game Studio):
 * - Ephemeral RAM-only sessionId (never persisted to disk -> zero cross-session GDPR tracking)
 * - Zero Math.random() usage: uses SeededRNG for deterministic/testable session tokens
 * - Network transmission is strictly opt-in (default false); zero-server local JSON export works offline
 */
import { SeededRNG } from './rng';

export interface TelemetryEvent {
  type: 'game_start' | 'stage_start' | 'stage_complete' | 'player_death' | 'run_end';
  elapsedMs: number;
  stageId: string;
  data?: Record<string, string | number | boolean>;
}

export class PlaytestTelemetry {
  public readonly sessionId: string;
  public optInNetwork = false;
  private readonly events: TelemetryEvent[] = [];

  constructor(
    private readonly buildVersion = '0.1.0',
    private readonly maxEvents = 500,
    seed = 1337,
    nonce = 0,
  ) {
    const tokenRng = new SeededRNG((seed ^ (nonce * 2654435761)) >>> 0);
    const suffix = tokenRng.int(0, 999999).toString(36).padStart(4, '0');
    this.sessionId = `sess_${(seed >>> 0).toString(36)}_${suffix}`;
  }

  record(event: TelemetryEvent): void {
    if (this.events.length >= this.maxEvents) {
      this.events.shift();
    }
    this.events.push(event);
  }

  recordDeath(stageId: string, x: number, y: number, cause: string, elapsedMs: number): void {
    this.record({
      type: 'player_death',
      stageId,
      elapsedMs,
      data: { x: Math.round(x), y: Math.round(y), cause },
    });
  }

  get count(): number {
    return this.events.length;
  }

  exportSessionReport(): string {
    return JSON.stringify(
      {
        schemaVersion: 1,
        buildVersion: this.buildVersion,
        sessionId: this.sessionId,
        eventCount: this.events.length,
        events: this.events,
      },
      null,
      2,
    );
  }
}
