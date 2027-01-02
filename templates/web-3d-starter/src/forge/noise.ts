/**
 * Deterministic toroidal (100% seamless tileable) 2D procedural noise for PBR synthesis.
 * Uses pure integer bit-mixing — zero unseeded Math.random().
 */

export function clamp01(v: number): number {
  return v < 0 ? 0 : v > 1 ? 1 : v;
}

function smoothstep(t: number): number {
  return t * t * (3 - 2 * t);
}

export function hash2(ix: number, iy: number, seed: number): number {
  let h = Math.imul(ix, 374761393) + Math.imul(iy, 668265263) + Math.imul(seed, 1442695041);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h = (h ^ (h >>> 16)) >>> 0;
  return h / 4294967296;
}

export function periodicValueNoise(u: number, v: number, period: number, seed: number): number {
  const fu = (((u % 1) + 1) % 1) * period;
  const fv = (((v % 1) + 1) % 1) * period;
  const x0 = Math.floor(fu) % period;
  const y0 = Math.floor(fv) % period;
  const x1 = (x0 + 1) % period;
  const y1 = (y0 + 1) % period;
  const tx = smoothstep(fu - Math.floor(fu));
  const ty = smoothstep(fv - Math.floor(fv));

  const c00 = hash2(x0, y0, seed);
  const c10 = hash2(x1, y0, seed);
  const c01 = hash2(x0, y1, seed);
  const c11 = hash2(x1, y1, seed);
  const nx0 = c00 + (c10 - c00) * tx;
  const nx1 = c01 + (c11 - c01) * tx;
  return nx0 + (nx1 - nx0) * ty;
}

export function periodicFbm(u: number, v: number, basePeriod: number, seed: number, octaves = 4): number {
  let total = 0;
  let amp = 0.5;
  let norm = 0;
  let period = basePeriod;
  for (let o = 0; o < octaves; o++) {
    total += amp * periodicValueNoise(u, v, period, seed + o * 97);
    norm += amp;
    amp *= 0.5;
    period *= 2;
  }
  return norm > 0 ? total / norm : 0;
}

export function periodicWorley(u: number, v: number, period: number, seed: number): { d1: number; edge: number } {
  const fx = (((u % 1) + 1) % 1) * period;
  const fy = (((v % 1) + 1) % 1) * period;
  const cx = Math.floor(fx);
  const cy = Math.floor(fy);
  let d1 = 9;
  let d2 = 9;

  for (let dy = -1; dy <= 1; dy++) {
    for (let dx = -1; dx <= 1; dx++) {
      const gx = (((cx + dx) % period) + period) % period;
      const gy = (((cy + dy) % period) + period) % period;
      const px = cx + dx + hash2(gx, gy, seed + 11);
      const py = cy + dy + hash2(gx, gy, seed + 37);
      const dist = Math.hypot(fx - px, fy - py);
      if (dist < d1) {
        d2 = d1;
        d1 = dist;
      } else if (dist < d2) {
        d2 = dist;
      }
    }
  }
  return { d1: Math.min(1, d1), edge: Math.min(1, d2 - d1) };
}
