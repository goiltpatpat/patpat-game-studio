import { expect, test } from '@playwright/test';

const MAX_HEAP_BYTES = 150 * 1024 * 1024; // 150 MB budget from studio.yaml

test('boots cleanly at 1280x720 with zero errors, deterministic input, and <150MB JS heap', async ({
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

  const canvasBox = await page.locator('#game-canvas').boundingBox();
  expect(canvasBox).not.toBeNull();
  expect(canvasBox!.width).toBeGreaterThan(0);
  expect(canvasBox!.height).toBeGreaterThan(0);

  const result = await page.evaluate(() => {
    window.game!.press('Space');
    window.game!.step(10, true);
    return {
      tick: window.game!.tick,
      events: window.game!.events.length,
    };
  });

  expect(result.tick).toBe(10);
  expect(result.events).toBeGreaterThanOrEqual(1);
  expect(errors).toEqual([]);

  const { metrics } = await cdp.send('Performance.getMetrics');
  const heapMetric = metrics.find((m) => m.name === 'JSHeapUsedSize');
  expect(heapMetric).toBeDefined();
  expect(heapMetric!.value).toBeGreaterThan(0);
  expect(heapMetric!.value).toBeLessThan(MAX_HEAP_BYTES);

  await cdp.send('Performance.disable');
  await cdp.detach();
});
