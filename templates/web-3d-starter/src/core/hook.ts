/**
 * Deterministic Playwright & 3D Visual QA test hook (window.game).
 * Exposes ?manual=1&scene=<name>&seed=<n>, 4-shot 3D diagnostic camera presets,
 * micro-jitter z-fighting nudge, and live renderer.info telemetry.
 */
import type { Clock } from './loop';

export type CameraPreset = 'hero' | 'orbit_3q' | 'top_down' | 'closeup';

export interface RendererStats {
  calls: number;
  triangles: number;
  geometries: number;
  textures: number;
}

export interface CameraHook {
  readonly preset: CameraPreset;
  setPreset(preset: CameraPreset): void;
  nudge(dx: number, dy: number, dz: number): void;
  clearNudge(): void;
}

export interface GameHook {
  readonly scene: string;
  readonly tick: number;
  readonly state: unknown;
  readonly events: unknown[];
  readonly camera: CameraHook;
  rendererInfo(): RendererStats;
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
