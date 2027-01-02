/**
 * Zero-dependency Procedural Web Audio SFX Engine (Patpat Game Studio v2.2).
 * Supports automatic decoding of offline forged `.wav` transients in `/audio/`
 * (from `studio_cli.py forge sfx --out public/audio`), pentatonic rising combo
 * ladders, ±6% anti-machine-gun pitch jitter, and iOS silent-switch unlock.
 */
import { SeededRNG } from './rng';

export type SfxName = 'jump' | 'dash' | 'land' | 'hit' | 'pickup' | 'ui' | 'explode';

const PENTATONIC_SEMITONES = [0, 2, 4, 7, 9, 12, 14, 16, 19];
const FORGED_WAV_FILES: Partial<Record<SfxName, string>> = {
  jump: 'jump.wav',
  dash: 'dash.wav',
  land: 'land.wav',
  hit: 'hit.wav',
  pickup: 'pickup.wav',
  ui: 'ui-confirm.wav',
  explode: 'explosion.wav',
};

export class ProceduralAudio {
  private ctx: AudioContext | null = null;
  private readonly buffers = new Map<SfxName, AudioBuffer>();
  private forgedBankRequested = false;
  private pendingBaseUrl: string | null = null;
  public masterVolume = 0.8;
  public sfxVolume = 0.8;
  public muted = false;

  constructor(
    private readonly rng: SeededRNG,
    private readonly forgedBaseUrl: string | null = null,
  ) {
    this.pendingBaseUrl = forgedBaseUrl;
  }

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
      const targetUrl = this.pendingBaseUrl ?? this.forgedBaseUrl;
      if (targetUrl) {
        this.loadForgedBank(targetUrl);
      }
    }
  }

  /** Optionally preload offline forged `.wav` transients (defaults to subpath-safe `./audio`). */
  loadForgedBank(baseUrl = './audio'): void {
    this.pendingBaseUrl = baseUrl;
    if (this.forgedBankRequested || !this.ctx || typeof fetch !== 'function') return;
    this.forgedBankRequested = true;
    const ctx = this.ctx;
    const cleanBase = baseUrl.replace(/\/+$/, '');
    for (const [name, file] of Object.entries(FORGED_WAV_FILES) as [SfxName, string][]) {
      void fetch(`${cleanBase}/${file}`)
        .then((res) => (res.ok ? res.arrayBuffer() : null))
        .then((arr) => (arr ? ctx.decodeAudioData(arr) : null))
        .then((decoded) => {
          if (decoded) this.buffers.set(name, decoded);
        })
        .catch(() => {});
    }
  }

  /** Pentatonic rising combo feedback chime (`[0, 2, 4, 7, 9, 12]` semitones). */
  playComboHit(comboCount: number, crit = false): void {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;
    const step = Math.min(Math.max(0, Math.floor(comboCount - 1)), PENTATONIC_SEMITONES.length - 1);
    const freq = 392 * Math.pow(2, PENTATONIC_SEMITONES[step] / 12) * this.rng.range(0.96, 1.04);
    const vol = Math.max(0.001, this.masterVolume * this.sfxVolume * (crit ? 0.28 : 0.2));

    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = crit ? 'triangle' : 'sine';
    osc.frequency.setValueAtTime(freq, now);
    if (crit) osc.frequency.setValueAtTime(freq * 1.5, now + 0.045);
    gain.gain.setValueAtTime(vol, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + (crit ? 0.22 : 0.14));
    osc.connect(gain);
    gain.connect(this.ctx.destination);
    osc.start(now);
    osc.stop(now + 0.24);
  }

  play(name: SfxName): void {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;
    const pitchJitter = this.rng.range(0.94, 1.06);
    const vol = Math.max(0.001, this.masterVolume * this.sfxVolume * 0.25);

    const decoded = this.buffers.get(name);
    if (decoded) {
      const src = this.ctx.createBufferSource();
      const gain = this.ctx.createGain();
      src.buffer = decoded;
      src.playbackRate.value = pitchJitter;
      gain.gain.setValueAtTime(Math.min(1, vol * 1.8), now);
      src.connect(gain);
      gain.connect(this.ctx.destination);
      src.start(now);
      return;
    }

    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    if (name === 'jump') {
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(220 * pitchJitter, now);
      osc.frequency.exponentialRampToValueAtTime(520 * pitchJitter, now + 0.11);
      gain.gain.setValueAtTime(vol, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    } else if (name === 'dash') {
      osc.type = 'sine';
      osc.frequency.setValueAtTime(380 * pitchJitter, now);
      osc.frequency.exponentialRampToValueAtTime(980 * pitchJitter, now + 0.12);
      gain.gain.setValueAtTime(vol, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
    } else if (name === 'land') {
      osc.type = 'sine';
      osc.frequency.setValueAtTime(130 * pitchJitter, now);
      osc.frequency.exponentialRampToValueAtTime(52, now + 0.06);
      gain.gain.setValueAtTime(vol * 0.75, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.07);
    } else if (name === 'hit') {
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(160 * pitchJitter, now);
      osc.frequency.exponentialRampToValueAtTime(55 * pitchJitter, now + 0.09);
      gain.gain.setValueAtTime(vol * 1.2, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.1);
    } else if (name === 'pickup' || name === 'ui') {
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
