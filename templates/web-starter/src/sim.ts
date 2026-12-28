/**
 * Pure, headless-testable game simulation (zero DOM/Canvas coupling).
 * Imported identically by main.ts, sim.test.ts, and fuzz.test.ts.
 */
import type { ActionState } from './core/input';
import { ForgivenessTimer, JuiceController } from './core/juice';
import { SeededRNG } from './core/rng';
import { formatSeedCode } from './core/streamer';

export interface SimEvent {
  type: 'jump' | 'restart';
  tick: number;
}

export interface GameState {
  scene: string;
  seed: number;
  seedCode: string;
  rngCheck: number;
  player: { x: number; y: number; vx: number; vy: number; grounded: boolean };
  score: number;
  events: SimEvent[];
}

export function createInitialState(scene: string, seed: number): GameState {
  const simRng = new SeededRNG(seed);
  return {
    scene,
    seed,
    seedCode: formatSeedCode(seed),
    rngCheck: simRng.next(),
    player: { x: 180, y: 540, vx: 0, vy: 0, grounded: true },
    score: 0,
    events: [],
  };
}

export function resetSimulation(state: GameState, tick: number): void {
  state.player.x = 180;
  state.player.y = 540;
  state.player.vx = 0;
  state.player.vy = 0;
  state.player.grounded = true;
  state.score = 0;
  state.events.push({ type: 'restart', tick });
}

export function stepSimulation(
  state: GameState,
  actions: ActionState,
  dt: number,
  juice: JuiceController,
  coyote: ForgivenessTimer,
  jumpBuffer: ForgivenessTimer,
  tick: number,
): { jumped: boolean; restarted: boolean } {
  let restarted = false;
  if (actions.restartPressed) {
    resetSimulation(state, tick);
    restarted = true;
  }

  if (juice.update(dt)) {
    return { jumped: false, restarted };
  }

  if (actions.jumpPressed) {
    jumpBuffer.refill();
  }
  if (state.player.grounded) {
    coyote.refill();
  } else {
    coyote.tick(dt);
  }
  jumpBuffer.tick(dt);

  state.player.vx = actions.moveX * 320;
  let jumped = false;
  if (jumpBuffer.active && coyote.active) {
    jumpBuffer.consume();
    coyote.consume();
    state.player.vy = -520;
    state.player.grounded = false;
    juice.triggerShake(4);
    state.events.push({ type: 'jump', tick });
    jumped = true;
  }

  state.player.vy += 1400 * dt;
  state.player.x = Math.max(24, Math.min(1256, state.player.x + state.player.vx * dt));
  state.player.y += state.player.vy * dt;

  if (state.player.y >= 540) {
    state.player.y = 540;
    state.player.vy = 0;
    state.player.grounded = true;
  }

  return { jumped, restarted };
}
