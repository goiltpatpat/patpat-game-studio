import { describe, expect, it } from 'vitest';
import { formatMessage, pseudoLocalize, revealGraphemes, wrapLocalizedText } from '../src/core/i18n';
import { detectGamepadFamily, InputManager, scaledRadialDeadzone } from '../src/core/input';
import { ForgivenessTimer, JuiceController } from '../src/core/juice';
import { FixedLoop } from '../src/core/loop';
import { SeededRNG } from '../src/core/rng';
import { SafeStorage, SaveManager, type StorageLike } from '../src/core/save';
import { PlaytestTelemetry } from '../src/core/telemetry';
import { createInitialState, stepSimulation } from '../src/sim';

function runSeededSim(seed: number): { x: number; y: number; vy: number; ticks: number } {
  const rng = new SeededRNG(seed);
  const input = new InputManager();
  const juice = new JuiceController(new SeededRNG(seed ^ 0x9e3779b9));
  const coyote = new ForgivenessTimer(0.1);
  const jumpBuffer = new ForgivenessTimer(0.1);
  const state = createInitialState('fuzz', seed);

  const loop = new FixedLoop(
    (dt) => {
      const actions = input.poll([]);
      stepSimulation(state, actions, dt, juice, coyote, jumpBuffer, loop.tickCount);
    },
    () => {},
  );

  for (let tick = 0; tick < 60; tick++) {
    const dir = rng.int(-1, 1);
    if (dir < 0) {
      input.onKeyDown('ArrowLeft');
      input.onKeyUp('ArrowRight');
    } else if (dir > 0) {
      input.onKeyDown('ArrowRight');
      input.onKeyUp('ArrowLeft');
    } else {
      input.onKeyUp('ArrowLeft');
      input.onKeyUp('ArrowRight');
    }
    if (rng.next() < 0.15) input.onKeyDown('Space');
    else input.onKeyUp('Space');
    loop.step(1, false);
    expect(
      Number.isFinite(state.player.x) &&
        Number.isFinite(state.player.y) &&
        Number.isFinite(state.player.vy),
      `NaN state at seed=${seed} tick=${tick}`,
    ).toBe(true);
    expect(state.player.x).toBeGreaterThanOrEqual(24);
    expect(state.player.x).toBeLessThanOrEqual(1256);
    expect(state.player.y).toBeLessThanOrEqual(540);
  }
  return { x: state.player.x, y: state.player.y, vy: state.player.vy, ticks: loop.tickCount };
}

describe('Patpat Studio Production Resilience & 200-Seed Fuzz Suite', () => {
  it('drives real src/sim.ts + FixedLoop + InputManager deterministically across 200 seeds', () => {
    for (let seed = 1; seed <= 200; seed++) {
      const a = runSeededSim(seed);
      expect(a.ticks).toBe(60);
    }
    expect(runSeededSim(1337)).toEqual(runSeededSim(1337));
  });

  it('survives throwing storage, QuotaExceededError, corrupt primary export, and v1->v2 migration', () => {
    const throwingBackend: StorageLike = {
      getItem: () => { throw new Error('SecurityError'); },
      setItem: () => { throw new Error('QuotaExceededError'); },
      removeItem: () => { throw new Error('SecurityError'); },
    };
    const safe = new SafeStorage(throwingBackend);
    expect(safe.persistent).toBe(false);

    const kv = new Map<string, string>();
    let failWrites = false;
    const quotaBackend: StorageLike = {
      getItem: (k) => kv.get(k) ?? null,
      setItem: (k, v) => {
        if (failWrites) throw new Error('QuotaExceededError');
        kv.set(k, v);
      },
      removeItem: (k) => { kv.delete(k); },
    };
    const quotaSafe = new SafeStorage(quotaBackend);
    expect(quotaSafe.persistent).toBe(true);
    quotaSafe.setItem('k', 'v1');
    failWrites = true;
    quotaSafe.setItem('k', 'v2');
    expect(quotaSafe.getItem('k')).toBe('v2');

    const v1Mgr = new SaveManager<{ gold: number }>('slot1', 1, {}, safe);
    v1Mgr.save({ gold: 50 }, 1000);
    v1Mgr.save({ gold: 75 }, 2000);
    safe.setItem('slot1:primary', '{"corrupt": true');

    const v2Mgr = new SaveManager<{ gold: number; rank: string }>(
      'slot1',
      2,
      { 1: (d) => ({ ...d, rank: 'novice' }) },
      safe,
    );
    const loaded = v2Mgr.load();
    expect(loaded?.recoveredFromBackup).toBe(true);
    expect(loaded?.data).toEqual({ gold: 50, rank: 'novice' });

    const exported = v2Mgr.exportJson();
    expect(exported).not.toBeNull();
    expect(v2Mgr.importJson(exported!)).toEqual({ gold: 50, rank: 'novice' });
  });

  it('supports radial deadzone, gamepad families, touch input, and clearKeys on blur', () => {
    expect(scaledRadialDeadzone(0.05, 0.05, 0.15)).toEqual({ x: 0, y: 0 });
    const diag = scaledRadialDeadzone(0.7, 0.7, 0.15);
    expect(Math.hypot(diag.x, diag.y)).toBeGreaterThan(0.9);
    expect(detectGamepadFamily('Sony DualSense Wireless Controller')).toBe('playstation');
    expect(detectGamepadFamily('Xbox Wireless Controller')).toBe('xbox');
    expect(detectGamepadFamily('Valve Steam Deck')).toBe('steamdeck');

    const input = new InputManager();
    input.onKeyDown('ArrowRight');
    input.clearKeys();
    expect(input.poll([]).moveX).toBe(0);

    input.setTouchState({ moveX: 0.8, jump: true });
    const act = input.poll([]);
    expect(act.moveX).toBe(0.8);
    expect(act.jumpPressed).toBe(true);
    expect(act.activeDevice).toBe('touch');
  });

  it('wraps Thai text via Intl.Segmenter and preserves grapheme clusters on reveal', () => {
    const thai = 'สวัสดีชาวเกมเมอร์ทดสอบการตัดบรรทัดภาษาไทย';
    const lines = wrapLocalizedText(thai, 12, (s) => s.length, 'th');
    expect(lines.length).toBeGreaterThan(1);
    expect(lines.join('')).toBe(thai);
    expect(revealGraphemes('ตี้ดี', 1, 'th')).toBe('ตี้');
    expect(formatMessage('Loot: {count}x {item}', { count: 3, item: 'Gem' })).toBe('Loot: 3x Gem');
    expect(pseudoLocalize('Play').length).toBeGreaterThan('Play'.length);
  });

  it('records deterministic GDPR-safe telemetry and exports JSON cleanly', () => {
    const tel = new PlaytestTelemetry('1.0.0', 2, 99, 1);
    expect(tel.optInNetwork).toBe(false);
    tel.record({ type: 'game_start', stageId: 'intro', elapsedMs: 0 });
    tel.recordDeath('level-1', 120.4, 340.6, 'spikes', 4500);
    tel.record({ type: 'run_end', stageId: 'level-1', elapsedMs: 9000 });
    expect(tel.count).toBe(2);
    const parsed = JSON.parse(tel.exportSessionReport());
    expect(parsed.eventCount).toBe(2);
    expect(parsed.sessionId).toMatch(/^sess_/);
  });
});
