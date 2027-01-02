import { describe, expect, it } from 'vitest';
import { SeededRNG } from '../src/core/rng';
import { createSim3D } from '../src/sim';

describe('200-seed 3D collision & anti-tunneling invariant fuzzer', () => {
  it('never produces NaN, arena boundary escape, or floor tunneling across 200 seeds', () => {
    for (let seed = 1; seed <= 200; seed++) {
      const sim = createSim3D(seed);
      const rng = new SeededRNG(seed * 7919 + 17);

      for (let frame = 0; frame < 180; frame++) {
        sim.step(1 / 60, {
          moveX: rng.next() < 0.33 ? -1 : rng.next() < 0.66 ? 1 : 0,
          moveZ: rng.next() < 0.33 ? -1 : rng.next() < 0.66 ? 1 : 0,
          jumpPressed: rng.next() < 0.08,
          dashPressed: rng.next() < 0.06,
          resetPressed: false,
        });

        const p = sim.state.player;
        expect(Number.isFinite(p.x)).toBe(true);
        expect(Number.isFinite(p.y)).toBe(true);
        expect(Number.isFinite(p.z)).toBe(true);
        expect(Number.isFinite(p.vx)).toBe(true);
        expect(Number.isFinite(p.vy)).toBe(true);
        expect(Number.isFinite(p.vz)).toBe(true);

        const maxBound = sim.state.arenaHalfExtent - p.radius + 1e-4;
        expect(Math.abs(p.x)).toBeLessThanOrEqual(maxBound);
        expect(Math.abs(p.z)).toBeLessThanOrEqual(maxBound);
        expect(p.y).toBeGreaterThanOrEqual(p.halfHeight - 1e-4);
      }
    }
  });
});
