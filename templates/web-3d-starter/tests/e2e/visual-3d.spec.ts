import { expect, test } from '@playwright/test';

const MAX_HEAP_BYTES = 150 * 1024 * 1024;
const MAX_DRAW_CALLS = 100;

test('3D starter boots at 1280x720 with distinct 4-shot presets, micro-jitter stability, and perf budgets', async ({
  page,
  context,
}) => {
  const errors: string[] = [];
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(msg.text());
  });
  page.on('pageerror', (err) => errors.push(String(err)));

  const cdp = await context.newCDPSession(page);
  await cdp.send('Performance.enable');

  await page.goto('/?manual=1&scene=play&seed=1337');
  await page.waitForFunction(() => typeof window.game?.step === 'function');

  const result = await page.evaluate(() => {
    window.game!.hold('KeyW', true);
    window.game!.press('Space');
    window.game!.step(12, true);
    window.game!.press('ShiftLeft');
    window.game!.step(12, true);
    window.game!.hold('KeyW', false);
    const stats = window.game!.rendererInfo();
    return {
      tick: window.game!.tick,
      events: window.game!.events.length,
      stats,
    };
  });

  expect(result.tick).toBe(24);
  expect(result.events).toBeGreaterThanOrEqual(2);
  expect(result.stats.calls).toBeGreaterThan(0);
  expect(result.stats.calls).toBeLessThan(MAX_DRAW_CALLS);
  expect(result.stats.triangles).toBeGreaterThan(600);
  expect(result.stats.textures).toBeGreaterThanOrEqual(4);

  // Capture all 4 diagnostic presets and verify every angle renders a distinct visual frame
  const presets = ['hero', 'orbit_3q', 'top_down', 'closeup'] as const;
  const shots: Record<string, Uint8Array> = {};
  for (const preset of presets) {
    const active = await page.evaluate((p) => {
      window.game!.camera.setPreset(p);
      return window.game!.camera.preset;
    }, preset);
    expect(active).toBe(preset);
    const shot = new Uint8Array(await page.screenshot());
    expect(shot.byteLength).toBeGreaterThan(4000);
    shots[preset] = shot;
  }

  const buffersEqual = (a: Uint8Array, b: Uint8Array): boolean => {
    if (a.byteLength !== b.byteLength) return false;
    for (let k = 0; k < a.byteLength; k++) {
      if (a[k] !== b[k]) return false;
    }
    return true;
  };

  for (let i = 0; i < presets.length; i++) {
    for (let j = i + 1; j < presets.length; j++) {
      expect(buffersEqual(shots[presets[i]], shots[presets[j]])).toBe(false);
    }
  }

  // Micro-jitter z-fighting sanity check: tiny 0.002-unit camera nudge remains visually close in size
  await page.evaluate(() => {
    window.game!.camera.setPreset('hero');
    window.game!.camera.nudge(0.002, 0.002, 0);
  });
  const jittered = await page.screenshot();
  expect(jittered.byteLength).toBeGreaterThan(4000);
  const sizeRatio = Math.abs(jittered.byteLength - shots.hero.byteLength) / shots.hero.byteLength;
  expect(sizeRatio).toBeLessThan(0.25);
  await page.evaluate(() => window.game!.camera.clearNudge());

  expect(errors).toEqual([]);

  const { metrics } = await cdp.send('Performance.getMetrics');
  const heapMetric = metrics.find((m) => m.name === 'JSHeapUsedSize');
  expect(heapMetric).toBeDefined();
  expect(heapMetric!.value).toBeGreaterThan(0);
  expect(heapMetric!.value).toBeLessThan(MAX_HEAP_BYTES);

  await cdp.send('Performance.disable');
  await cdp.detach();
});
