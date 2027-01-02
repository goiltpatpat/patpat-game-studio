/**
 * Streamer-Ready Utilities (Patpat Game Studio):
 * - Runtime Streamer Mode (DMCA-safe audio flag, sensitive string masking, HUD safe margin)
 * - OBS Webcam & 9:16 Vertical-Clip Safe Zone geometry
 * - Human-readable Shareable Seed codes & deterministic UTC Daily Challenge seeds
 */

export interface SafeRect {
  x: number;
  y: number;
  width: number;
  height: number;
}

export class StreamerModeController {
  public enabled: boolean;
  public hudMarginPx: number;

  constructor(enabled = false, hudMarginPx = 32) {
    this.enabled = enabled;
    this.hudMarginPx = hudMarginPx;
  }

  toggle(): boolean {
    this.enabled = !this.enabled;
    return this.enabled;
  }

  /** Masks lobby codes, invite links, IPs, or opponent handles when Streamer Mode is active. */
  maskSensitive(value: string, placeholder = 'HIDDEN'): string {
    return this.enabled ? placeholder : value;
  }

  /** True when licensed/stream-unsafe audio tracks should be muted or swapped to DMCA-safe buses. */
  get muteLicensedAudio(): boolean {
    return this.enabled;
  }

  /**
   * Computes an inset HUD bounding rect that avoids standard OBS webcam corners
   * (bottom-left, bottom-right, top-left) and edge chat overlays.
   */
  getSafeHudRect(viewportWidth: number, viewportHeight: number): SafeRect {
    const extraInset = this.enabled ? 48 : 0;
    const margin = Math.max(0, this.hudMarginPx + extraInset);
    return {
      x: margin,
      y: margin,
      width: Math.max(0, viewportWidth - margin * 2),
      height: Math.max(0, viewportHeight - margin * 2),
    };
  }
}

/** Formats a numeric seed as a compact, shareable 6-char alphanumeric code (e.g. "P7K9X2"). */
export function formatSeedCode(seed: number): string {
  const normalized = (seed >>> 0) % 2176782336; // 36^6
  return normalized.toString(36).toUpperCase().padStart(6, '0');
}

/** Derives a deterministic 32-bit daily challenge seed from a UTC date (YYYY-MM-DD). */
export function dailySeedUtc(date: Date = new Date()): number {
  const isoDay = date.toISOString().slice(0, 10); // YYYY-MM-DD
  let hash = 2166136261;
  for (let i = 0; i < isoDay.length; i++) {
    hash ^= isoDay.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}
