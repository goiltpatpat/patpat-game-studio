import { getLaunchParams } from './core/hook';
import { InputManager } from './core/input';
import { FixedLoop } from './core/loop';
import { SeededRNG } from './core/rng';
import { pentatonicScale, ProceduralAudio } from './core/sfx';
import { StreamerModeController } from './core/streamer';
import { createScene3D } from './render/scene';
import { createSim3D, type SimInput } from './sim';

const canvas = document.getElementById('game-canvas') as HTMLCanvasElement;
const scoreEl = document.getElementById('hud-score') as HTMLElement;
const hpEl = document.getElementById('hud-hp') as HTMLElement;
const dashEl = document.getElementById('hud-dash') as HTMLElement;

const params = getLaunchParams();
const sim = createSim3D(params.seed);
const scene3d = createScene3D(canvas, sim.state);
const input = new InputManager();
const sfx = new ProceduralAudio(new SeededRNG(params.seed ^ 0x517cc1b7));
const streamer = new StreamerModeController();

const queuedPresses = new Set<string>();
const heldOverrides = new Set<string>();

function sampleInput(): SimInput {
  const action = input.poll();
  let moveX = action.moveX;
  let moveZ = action.moveY;
  if (heldOverrides.has('KeyA') || heldOverrides.has('ArrowLeft')) moveX = -1;
  else if (heldOverrides.has('KeyD') || heldOverrides.has('ArrowRight')) moveX = 1;
  if (heldOverrides.has('KeyW') || heldOverrides.has('ArrowUp')) moveZ = -1;
  else if (heldOverrides.has('KeyS') || heldOverrides.has('ArrowDown')) moveZ = 1;

  const jumpPressed = action.jumpPressed || queuedPresses.delete('Space');
  const dashPressed =
    action.attackPressed || queuedPresses.delete('ShiftLeft') || queuedPresses.delete('ShiftRight');
  const resetPressed = action.restartPressed || queuedPresses.delete('KeyR');

  return { moveX, moveZ, jumpPressed, dashPressed, resetPressed };
}

function renderFrame(): void {
  scene3d.syncAndRender(sim.state, sim.juice.shakeX, sim.juice.shakeY);
  scoreEl.textContent = sim.state.won
    ? `CLEARED · ${sim.state.score}`
    : `SHARDS ${sim.state.collectedCount}/${sim.state.shards.length} · ${sim.state.score}`;
  hpEl.textContent = `HP ${sim.state.player.hp}`;
  dashEl.textContent = sim.state.player.dashCooldown <= 0 ? 'DASH READY' : 'DASH CHARGING';
}

const loop = new FixedLoop(
  (dt) => {
    const events = sim.step(dt, sampleInput());
    for (const ev of events) {
      if (ev.type === 'jump') sfx.play('jump');
      else if (ev.type === 'dash') sfx.play('dash');
      else if (ev.type === 'land') sfx.play('land');
      else if (ev.type === 'shard') sfx.play('pickup', { pitchScale: pentatonicScale(sim.state.collectedCount - 1) });
      else if (ev.type === 'clear') sfx.play('clear');
      else if (ev.type === 'hit') sfx.play('hit');
    }
  },
  () => renderFrame()
);

window.game = {
  get scene() {
    return params.scene;
  },
  get tick() {
    return sim.state.tick;
  },
  get state() {
    return sim.state;
  },
  get events() {
    return sim.state.events;
  },
  camera: {
    get preset() {
      return scene3d.preset;
    },
    setPreset(preset) {
      scene3d.setPreset(preset);
      renderFrame();
    },
    nudge(dx, dy, dz) {
      scene3d.nudge(dx, dy, dz);
      renderFrame();
    },
    clearNudge() {
      scene3d.clearNudge();
      renderFrame();
    },
  },
  rendererInfo() {
    return scene3d.getRendererStats();
  },
  press(code: string) {
    queuedPresses.add(code);
  },
  hold(code: string, on: boolean) {
    if (on) heldOverrides.add(code);
    else heldOverrides.delete(code);
  },
  step(frames = 1, draw = true) {
    loop.step(frames, draw);
  },
};

window.addEventListener('resize', () => {
  scene3d.resize(window.innerWidth, window.innerHeight);
  renderFrame();
});

window.addEventListener('keydown', (e) => {
  sfx.unlock();
  if (e.code === 'F9') {
    streamer.toggle();
    document.body.dataset.streamer = String(streamer.enabled);
    return;
  }
  if (e.code === 'ShiftLeft' || e.code === 'ShiftRight') {
    queuedPresses.add(e.code);
  }
  input.onKeyDown(e.code);
});

window.addEventListener('keyup', (e) => input.onKeyUp(e.code));
window.addEventListener('blur', () => {
  input.clearKeys();
  heldOverrides.clear();
});
window.addEventListener('pointerdown', () => sfx.unlock(), { passive: true });

renderFrame();
if (!params.manual) {
  loop.start();
}
