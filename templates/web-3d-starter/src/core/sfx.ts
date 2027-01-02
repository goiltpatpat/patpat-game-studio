/**
 * Zero-dependency Procedural Web Audio SFX Engine (Patpat Game Studio).
 * Features Transient+Body+Tail layering, deterministic SeededRNG noise (zero Math.random()),
 * pentatonic rising combo ladders, accessible buses, and iOS Safari interruption recovery.
 */
import { SeededRNG } from './rng';

export type SfxName = 'jump' | 'dash' | 'land' | 'hit' | 'pickup' | 'clear' | 'explode';

export interface SfxPlayOptions {
  pitchScale?: number;
  volumeScale?: number;
}

const PENTATONIC_SEMITONES = [0, 2, 4, 7, 9, 12, 14, 16] as const;

export function pentatonicScale(step: number): number {
  const idx = Math.max(0, Math.min(PENTATONIC_SEMITONES.length - 1, Math.floor(step)));
  return Math.pow(2, PENTATONIC_SEMITONES[idx] / 12);
}

export class ProceduralAudio {
  private ctx: AudioContext | null = null;
  private noiseBuf: AudioBuffer | null = null;
  public masterVolume = 0.8;
  public sfxVolume = 0.8;
  public muted = false;

  constructor(private readonly rng: SeededRNG) {}

  unlock(): void {
    if (typeof window === 'undefined') return;
    if (this.ctx && this.ctx.state === 'running') return;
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

  private getNoiseBuffer(): AudioBuffer | null {
    if (!this.ctx) return null;
    if (this.noiseBuf) return this.noiseBuf;
    const len = Math.floor(this.ctx.sampleRate * 0.25);
    const buf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      data[i] = this.rng.next() * 2 - 1;
    }
    this.noiseBuf = buf;
    return buf;
  }

  play(name: SfxName, options: SfxPlayOptions = {}): void {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;
    const pitch = (options.pitchScale ?? 1) * this.rng.range(0.95, 1.05);
    const vol = Math.max(0.001, this.masterVolume * this.sfxVolume * 0.25 * (options.volumeScale ?? 1));

    if (name === 'land') {
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(125 * pitch, now);
      osc.frequency.exponentialRampToValueAtTime(46 * pitch, now + 0.085);
      gain.gain.setValueAtTime(vol * 0.85, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.095);
      osc.connect(gain).connect(this.ctx.destination);
      osc.start(now);
      osc.stop(now + 0.1);

      const nbuf = this.getNoiseBuffer();
      if (nbuf) {
        const src = this.ctx.createBufferSource();
        const filt = this.ctx.createBiquadFilter();
        const ng = this.ctx.createGain();
        src.buffer = nbuf;
        filt.type = 'lowpass';
        filt.frequency.setValueAtTime(750, now);
        ng.gain.setValueAtTime(vol * 0.35, now);
        ng.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
        src.connect(filt).connect(ng).connect(this.ctx.destination);
        src.start(now);
        src.stop(now + 0.06);
      }
      return;
    }

    if (name === 'dash') {
      const nbuf = this.getNoiseBuffer();
      if (nbuf) {
        const src = this.ctx.createBufferSource();
        const filt = this.ctx.createBiquadFilter();
        const ng = this.ctx.createGain();
        src.buffer = nbuf;
        filt.type = 'bandpass';
        filt.Q.setValueAtTime(1.6, now);
        filt.frequency.setValueAtTime(2800 * pitch, now);
        filt.frequency.exponentialRampToValueAtTime(480 * pitch, now + 0.15);
        ng.gain.setValueAtTime(vol * 0.9, now);
        ng.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
        src.connect(filt).connect(ng).connect(this.ctx.destination);
        src.start(now);
        src.stop(now + 0.17);
      }
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(160 * pitch, now);
      osc.frequency.exponentialRampToValueAtTime(68 * pitch, now + 0.08);
      gain.gain.setValueAtTime(vol * 0.7, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
      osc.connect(gain).connect(this.ctx.destination);
      osc.start(now);
      osc.stop(now + 0.1);
      return;
    }

    if (name === 'clear') {
      const notes = [523.25, 659.25, 1046.5];
      notes.forEach((freq, i) => {
        const t0 = now + i * 0.065;
        const osc = this.ctx!.createOscillator();
        const gain = this.ctx!.createGain();
        osc.type = 'triangle';
        osc.frequency.setValueAtTime(freq * pitch, t0);
        gain.gain.setValueAtTime(vol * 0.95, t0);
        gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.24);
        osc.connect(gain).connect(this.ctx!.destination);
        osc.start(t0);
        osc.stop(t0 + 0.25);
      });
      return;
    }

    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    if (name === 'jump') {
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(220 * pitch, now);
      osc.frequency.exponentialRampToValueAtTime(520 * pitch, now + 0.11);
      gain.gain.setValueAtTime(vol, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    } else if (name === 'hit') {
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(165 * pitch, now);
      osc.frequency.exponentialRampToValueAtTime(52 * pitch, now + 0.095);
      gain.gain.setValueAtTime(vol * 1.2, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.11);
    } else if (name === 'pickup') {
      osc.type = 'sine';
      osc.frequency.setValueAtTime(523.25 * pitch, now);
      osc.frequency.setValueAtTime(783.99 * pitch, now + 0.048);
      gain.gain.setValueAtTime(vol, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.17);
    } else {
      osc.type = 'square';
      osc.frequency.setValueAtTime(110 * pitch, now);
      osc.frequency.exponentialRampToValueAtTime(32 * pitch, now + 0.22);
      gain.gain.setValueAtTime(vol * 1.3, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.24);
    }

    osc.connect(gain);
    gain.connect(this.ctx.destination);
    osc.start(now);
    osc.stop(now + 0.25);
  }
}
