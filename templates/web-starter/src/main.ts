import tuning from '../data/tuning.json';
import { getLaunchParams } from './core/hook';
import { InputManager } from './core/input';
import { ForgivenessTimer, JuiceController } from './core/juice';
import { FixedLoop } from './core/loop';
import { SeededRNG } from './core/rng';
import { ProceduralAudio } from './core/sfx';
import { StreamerModeController } from './core/streamer';
import { createInitialState, stepSimulation } from './sim';

const canvas = document.getElementById('game-canvas') as HTMLCanvasElement;
const ctx = canvas.getContext('2d')!;
const { manual, scene, seed } = getLaunchParams();

const input = new InputManager();
const juice = new JuiceController(new SeededRNG(seed ^ 0x9e3779b9));
const audio = new ProceduralAudio(new SeededRNG(seed ^ 0x85ebca6b));
const streamer = new StreamerModeController(false, 24);
const coyote = new ForgivenessTimer(tuning.player.coyoteSeconds);
const jumpBuffer = new ForgivenessTimer(tuning.player.jumpBufferSeconds);
const state = createInitialState(scene, seed);

let toggleStreamerQueued = false;

function update(dt: number): void {
  if (toggleStreamerQueued) {
    toggleStreamerQueued = false;
    streamer.toggle();
  }
  const actions = input.poll();
  const { jumped } = stepSimulation(state, actions, dt, juice, coyote, jumpBuffer, loop.tickCount);
  if (jumped) {
    audio.play('jump');
  }
}

function render(): void {
  ctx.save();
  ctx.fillStyle = '#0F1420';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.translate(juice.shakeX, juice.shakeY);

  // Ground
  ctx.fillStyle = '#1E293B';
  ctx.fillRect(0, 564, canvas.width, 156);

  // Player (deliberate geometric silhouette — never emoji placeholder art)
  ctx.fillStyle = '#38BDF8';
  ctx.fillRect(state.player.x - 18, state.player.y - 24, 36, 48);

  // HUD (inset inside OBS webcam safe zone)
  const hud = streamer.getSafeHudRect(canvas.width, canvas.height);
  ctx.fillStyle = '#F8FAFC';
  ctx.font = '600 18px system-ui, sans-serif';
  const modeTag = streamer.enabled ? ' | STREAMER MODE' : '';
  ctx.fillText(
    `Patpat Studio | Scene: ${state.scene} | Seed: ${state.seedCode} | [R] Reset${modeTag}`,
    hud.x,
    hud.y + 16,
  );
  ctx.restore();
}

const loop = new FixedLoop(update, render, window.GAME_CLOCK);

window.addEventListener('keydown', (e) => {
  audio.unlock();
  if (e.code === 'F9') {
    toggleStreamerQueued = true;
    return;
  }
  input.onKeyDown(e.code);
});
window.addEventListener('keyup', (e) => input.onKeyUp(e.code));
window.addEventListener('pointerdown', () => audio.unlock(), { passive: true });
window.addEventListener('blur', () => input.clearKeys());

window.game = {
  get scene() { return state.scene; },
  get tick() { return loop.tickCount; },
  get state() { return state; },
  get events() { return state.events; },
  press(code: string) {
    if (code === 'F9') {
      toggleStreamerQueued = true;
      return;
    }
    input.onKeyDown(code);
    input.onKeyUp(code);
  },
  hold(code: string, on: boolean) {
    if (on) input.onKeyDown(code);
    else input.onKeyUp(code);
  },
  step(frames = 1, draw = true) { loop.step(frames, draw); },
};

render();
if (!manual) {
  loop.start();
}
