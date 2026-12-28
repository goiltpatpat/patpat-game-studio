/**
 * Fixed-timestep simulation loop (dt = 1/60s, clamped max delta = 0.25s).
 * Supports deterministic manual stepping (?manual=1) and visibilitychange tab-switch protection.
 */
export const FIXED_DT = 1 / 60;
const MAX_FRAME_DELTA = 0.25;

export interface Clock {
  now(): number; // seconds
}

export class FixedLoop {
  private accumulator = 0;
  private lastTime = 0;
  private rafId: number | null = null;
  private pausedForTab = false;
  public tickCount = 0;
  private readonly handleVisibility = () => {
    if (typeof document === 'undefined') return;
    if (document.hidden) {
      this.pausedForTab = true;
    } else {
      this.pausedForTab = false;
      this.lastTime = this.clock.now();
      this.accumulator = 0;
    }
  };

  constructor(
    private readonly onUpdate: (dt: number) => void,
    private readonly onRender: (alpha: number) => void,
    private readonly clock: Clock = { now: () => performance.now() / 1000 },
  ) {}

  start(): void {
    if (this.rafId !== null) return;
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', this.handleVisibility);
    }
    this.lastTime = this.clock.now();
    const frame = () => {
      if (!this.pausedForTab) {
        const now = this.clock.now();
        const delta = Math.min(Math.max(0, now - this.lastTime), MAX_FRAME_DELTA);
        this.lastTime = now;
        this.accumulator += delta;

        while (this.accumulator >= FIXED_DT) {
          this.onUpdate(FIXED_DT);
          this.tickCount += 1;
          this.accumulator -= FIXED_DT;
        }

        this.onRender(this.accumulator / FIXED_DT);
      }
      this.rafId = requestAnimationFrame(frame);
    };
    this.rafId = requestAnimationFrame(frame);
  }

  stop(): void {
    if (this.rafId !== null) {
      cancelAnimationFrame(this.rafId);
      this.rafId = null;
    }
    if (typeof document !== 'undefined') {
      document.removeEventListener('visibilitychange', this.handleVisibility);
    }
  }

  /** Deterministic manual stepping for Playwright & headless tests. */
  step(frames = 1, draw = true): void {
    for (let i = 0; i < frames; i++) {
      this.onUpdate(FIXED_DT);
      this.tickCount += 1;
    }
    if (draw) {
      this.onRender(1);
    }
  }
}
