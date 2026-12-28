import { expect, test } from '@playwright/test';

test('boots cleanly at 1280x720 with zero errors and responds to deterministic window.game input', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(msg.text());
  });
  page.on('pageerror', (err) => errors.push(String(err)));

  await page.goto('/?manual=1&scene=play&seed=1337');
  await page.waitForFunction(() => typeof window.game?.step === 'function');

  const initialTick = await page.evaluate(() => {
    window.game!.press('Space');
    window.game!.step(10, true);
    return {
      tick: window.game!.tick,
      events: window.game!.events.length,
    };
  });

  expect(initialTick.tick).toBe(10);
  expect(initialTick.events).toBeGreaterThanOrEqual(1);
  expect(errors).toEqual([]);
});
