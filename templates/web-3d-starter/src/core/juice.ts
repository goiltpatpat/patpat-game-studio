/**
 * Layered Game Feel ("Juice") primitives:
 * - Hitstop (light 0-1f, melee 2-5f, heavy 4-8f)
 * - Damped Screenshake (with accessibility intensity scale 0..1)
 * - Intent Forgiveness Timers (Coyote Time 0.1s, Input Buffer 0.1s)
 */
import { SeededRNG } from './rng';

export class JuiceController {
  private hitstopTimer = 0;
  private shakeIntensity = 0;
  private shakeDecay = 18;
  public shakeX = 0;
  public shakeY = 0;
  /** Accessibility multiplier: 0 = disabled, 1 = full intensity. */
  public shakeScale = 1;

  constructor(private rng: SeededRNG) {}

  reset(rng?: SeededRNG): void {
    this.hitstopTimer = 0;
    this.shakeIntensity = 0;
    this.shakeX = 0;
    this.shakeY = 0;
    if (rng) this.rng = rng;
  }

  triggerHitstop(frames: number, fps = 60): void {
    this.hitstopTimer = Math.max(this.hitstopTimer, frames / fps);
  }

  triggerShake(intensityPx: number, decay = 18): void {
    this.shakeIntensity = Math.max(this.shakeIntensity, intensityPx);
    this.shakeDecay = decay;
  }

  /** Returns true when gameplay simulation should pause for hitstop. */
  update(dt: number): boolean {
    if (this.shakeIntensity > 0.05) {
      const scaled = this.shakeIntensity * Math.max(0, Math.min(1, this.shakeScale));
      this.shakeX = this.rng.range(-scaled, scaled);
      this.shakeY = this.rng.range(-scaled, scaled);
      this.shakeIntensity = Math.max(0, this.shakeIntensity * Math.exp(-this.shakeDecay * dt));
    } else {
      this.shakeIntensity = 0;
      this.shakeX = 0;
      this.shakeY = 0;
    }

    if (this.hitstopTimer > 0) {
      this.hitstopTimer = Math.max(0, this.hitstopTimer - dt);
      return true;
    }
    return false;
  }
}

export class ForgivenessTimer {
  private remaining = 0;

  constructor(private readonly windowSeconds = 0.1) {}

  refill(): void {
    this.remaining = this.windowSeconds;
  }

  reset(): void {
    this.remaining = 0;
  }

  tick(dt: number): void {
    if (this.remaining > 0) {
      this.remaining = Math.max(0, this.remaining - dt);
    }
  }

  consume(): boolean {
    if (this.remaining > 0) {
      this.remaining = 0;
      return true;
    }
    return false;
  }

  get active(): boolean {
    return this.remaining > 0;
  }
}
