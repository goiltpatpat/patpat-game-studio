/**
 * Zero-dependency Procedural Web Audio SFX Engine (Patpat Game Studio).
 * Includes pitch/volume randomization, accessible volume buses, and iOS Safari silent-switch / interruption handling.
 */
import { SeededRNG } from './rng';

export type SfxName = 'jump' | 'hit' | 'pickup' | 'explode';

export class ProceduralAudio {
  private ctx: AudioContext | null = null;
  public masterVolume = 0.8;
  public sfxVolume = 0.8;
  public muted = false;

  constructor(private readonly rng: SeededRNG) {}

  unlock(): void {
    if (typeof window === 'undefined') return;
    if (this.ctx && this.ctx.state === 'running') return;
    // iOS 16.4+: bypass hardware silent switch by requesting 'playback' audio session
    if (typeof navigator !== 'undefined' && 'audioSession' in navigator) {
      try {
        (navigator as unknown as { audioSession: { type: string } }).audioSession.type = 'playback';
      } catch {
        // Ignore on browsers where audioSession is read-only
      }
    }
    if (!this.ctx) {
      const AudioCtx =
        window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      if (AudioCtx) {
        this.ctx = new AudioCtx();
        this.ctx.addEventListener?.('statechange', () => {
          const isVisible = typeof document === 'undefined' || !document.hidden;
          if (
            this.ctx &&
            !this.muted &&
            isVisible &&
            (this.ctx.state as string) === 'interrupted'
          ) {
            void this.ctx.resume().catch(() => {});
          }
        });
      }
    }
    if (this.ctx) {
      if (this.ctx.state === 'suspended' || (this.ctx.state as string) === 'interrupted') {
        void this.ctx.resume().catch(() => {});
      }
      // 1-sample silent buffer warm-up for iOS audio hardware unlock
      try {
        const buf = this.ctx.createBuffer(1, 1, 22050);
        const src = this.ctx.createBufferSource();
        src.buffer = buf;
        src.connect(this.ctx.destination);
        src.start(0);
      } catch {
        // Ignore if mocked or unavailable
      }
    }
  }

  play(name: SfxName): void {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    const pitchJitter = this.rng.range(0.92, 1.08);
    const vol = Math.max(0.001, this.masterVolume * this.sfxVolume * 0.25);

    if (name === 'jump') {
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(220 * pitchJitter, now);
      osc.frequency.exponentialRampToValueAtTime(520 * pitchJitter, now + 0.11);
      gain.gain.setValueAtTime(vol, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    } else if (name === 'hit') {
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(160 * pitchJitter, now);
      osc.frequency.exponentialRampToValueAtTime(55 * pitchJitter, now + 0.09);
      gain.gain.setValueAtTime(vol * 1.2, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.1);
    } else if (name === 'pickup') {
      osc.type = 'sine';
      osc.frequency.setValueAtTime(520 * pitchJitter, now);
      osc.frequency.setValueAtTime(780 * pitchJitter, now + 0.05);
      gain.gain.setValueAtTime(vol, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.15);
    } else {
      osc.type = 'square';
      osc.frequency.setValueAtTime(110 * pitchJitter, now);
      osc.frequency.exponentialRampToValueAtTime(32 * pitchJitter, now + 0.22);
      gain.gain.setValueAtTime(vol * 1.3, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.24);
    }

    osc.connect(gain);
    gain.connect(this.ctx.destination);
    osc.start(now);
    osc.stop(now + 0.25);
  }
}
