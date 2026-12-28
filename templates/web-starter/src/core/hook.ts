/**
 * Deterministic Playwright & QA test hook (window.game).
 * Supports ?manual=1&scene=<name>&seed=<n> for reproducible Run-and-Observe checks.
 */
import type { Clock } from './loop';

export interface GameHook {
  readonly scene: string;
  readonly tick: number;
  readonly state: unknown;
  readonly events: unknown[];
  press(code: string): void;
  hold(code: string, on: boolean): void;
  step(frames?: number, draw?: boolean): void;
}

declare global {
  interface Window {
    game?: GameHook;
    GAME_CLOCK?: Clock;
  }
}

export function getLaunchParams(): { manual: boolean; scene: string; seed: number } {
  const params = new URLSearchParams(typeof location !== 'undefined' ? location.search : '');
  const manual = params.get('manual') === '1';
  const scene = params.get('scene') ?? 'play';
  const rawSeed = Number(params.get('seed'));
  const seed = Number.isFinite(rawSeed) && params.has('seed') ? rawSeed : 1337;
  return { manual, scene, seed };
}
