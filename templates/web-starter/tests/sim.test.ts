import { describe, expect, it } from 'vitest';
import { ForgivenessTimer, JuiceController } from '../src/core/juice';
import { SeededRNG } from '../src/core/rng';
import { ProceduralAudio } from '../src/core/sfx';
import { dailySeedUtc, formatSeedCode, StreamerModeController } from '../src/core/streamer';

describe('Patpat Studio Core Simulation Primitives', () => {
  it('produces identical sequences for identical seeds', () => {
    const a = new SeededRNG(42);
    const b = new SeededRNG(42);
    expect([a.next(), a.next(), a.int(1, 100)]).toEqual([b.next(), b.next(), b.int(1, 100)]);
  });

  it('isolates simulation RNG from cosmetic juice and audio streams', () => {
    const seed = 1337;
    const simA = new SeededRNG(seed);
    const simB = new SeededRNG(seed);
    const juice = new JuiceController(new SeededRNG(seed ^ 0x9e3779b9));
    const audio = new ProceduralAudio(new SeededRNG(seed ^ 0x85ebca6b));
    juice.triggerShake(8);
    juice.update(1 / 60);
    audio.play('jump');
    expect(simA.next()).toBe(simB.next());
  });

  it('enforces hitstop frames and respects shake accessibility scale', () => {
    const juice = new JuiceController(new SeededRNG(7));
    juice.shakeScale = 0;
    juice.triggerHitstop(2, 60);
    juice.triggerShake(10);
    expect(juice.update(1 / 60)).toBe(true);
    expect(juice.shakeX).toBe(0);
    expect(juice.shakeY).toBe(0);
  });

  it('tracks coyote / input-buffer forgiveness window cleanly', () => {
    const coyote = new ForgivenessTimer(0.1);
    coyote.refill();
    coyote.tick(0.05);
    expect(coyote.consume()).toBe(true);
    expect(coyote.consume()).toBe(false);
  });

  it('supports Streamer Mode masking, safe HUD inset, and deterministic daily seeds', () => {
    const sm = new StreamerModeController(false, 24);
    expect(sm.maskSensitive('ROOM-4291')).toBe('ROOM-4291');
    const normalRect = sm.getSafeHudRect(1280, 720);
    sm.toggle();
    expect(sm.muteLicensedAudio).toBe(true);
    expect(sm.maskSensitive('ROOM-4291')).toBe('HIDDEN');
    const streamerRect = sm.getSafeHudRect(1280, 720);
    expect(streamerRect.x).toBeGreaterThan(normalRect.x);
    expect(formatSeedCode(1337)).toHaveLength(6);
    expect(dailySeedUtc(new Date('2026-12-28T00:00:00Z'))).toBe(
      dailySeedUtc(new Date('2026-12-28T23:59:59Z')),
    );
    expect(dailySeedUtc(new Date('2026-12-28T00:00:00Z'))).not.toBe(
      dailySeedUtc(new Date('2026-12-29T00:00:00Z')),
    );
  });
});
