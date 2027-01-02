import { describe, expect, it } from 'vitest';
import { InputManager } from '../src/core/input';
import { createProceduralPbrMaterial } from '../src/forge/pbr';
import { createSim3D, type SimInput } from '../src/sim';

const IDLE: SimInput = {
  moveX: 0,
  moveZ: 0,
  jumpPressed: false,
  dashPressed: false,
  resetPressed: false,
};

describe('deterministic 3D simulation core', () => {
  it('reproduces bit-identical 3D trajectories across identical seeds', () => {
    const a = createSim3D(4242);
    const b = createSim3D(4242);
    for (let i = 0; i < 180; i++) {
      const inp: SimInput = {
        moveX: i % 40 < 20 ? 1 : -1,
        moveZ: -1,
        jumpPressed: i === 5 || i === 75,
        dashPressed: i === 25,
        resetPressed: false,
      };
      a.step(1 / 60, inp);
      b.step(1 / 60, inp);
    }
    expect(a.state.player).toEqual(b.state.player);
    expect(a.state.score).toBe(b.state.score);
    expect(a.state.tick).toBe(180);
  });

  it('supports jump, dash, and landing physics cleanly without falling through y=0', () => {
    const sim = createSim3D(1337);
    sim.step(1 / 60, { ...IDLE, jumpPressed: true, dashPressed: true, moveZ: -1 });
    expect(sim.state.player.grounded).toBe(false);
    expect(sim.state.player.vy).toBeGreaterThan(0);

    for (let i = 0; i < 90; i++) {
      sim.step(1 / 60, IDLE);
    }
    expect(sim.state.player.grounded).toBe(true);
    expect(sim.state.player.y).toBeGreaterThanOrEqual(sim.state.player.halfHeight);
  });

  it('remains grounded while standing on elevated platforms and can jump after >15 frames', () => {
    const sim = createSim3D(1337);
    const pad = sim.state.platforms[3]; // south-pad
    const padTop = pad.y + pad.hy;
    sim.state.player.x = pad.x;
    sim.state.player.z = pad.z;
    sim.state.player.y = padTop + sim.state.player.halfHeight;
    sim.state.player.vy = 0;
    sim.state.player.grounded = true;

    for (let i = 0; i < 20; i++) {
      sim.step(1 / 60, IDLE);
      expect(sim.state.player.grounded).toBe(true);
      expect(sim.state.player.y).toBeCloseTo(padTop + sim.state.player.halfHeight, 4);
      expect(sim.state.player.supportY).toBeCloseTo(padTop, 4);
    }

    const events = sim.step(1 / 60, { ...IDLE, jumpPressed: true });
    expect(events.some((e) => e.type === 'jump')).toBe(true);
    expect(sim.state.player.vy).toBeGreaterThan(0);
  });

  it('advances deterministic stridePhase while running on ground', () => {
    const sim = createSim3D(1337);
    expect(sim.state.player.stridePhase).toBe(0);
    for (let i = 0; i < 30; i++) {
      sim.step(1 / 60, { ...IDLE, moveZ: -1 });
    }
    expect(sim.state.player.stridePhase).toBeGreaterThan(2.0);
  });

  it('clears hitstop, shake, and forgiveness state on reset() for bit-identical replay', () => {
    const a = createSim3D(999);
    a.juice.triggerHitstop(5);
    a.juice.triggerShake(0.8);
    a.step(1 / 60, { ...IDLE, jumpPressed: true });
    a.reset(999);

    const b = createSim3D(999);
    for (let i = 0; i < 60; i++) {
      const inp: SimInput = { ...IDLE, moveX: 1, jumpPressed: i === 2 };
      a.step(1 / 60, inp);
      b.step(1 / 60, inp);
    }
    expect(a.state.player).toEqual(b.state.player);
    expect(a.juice.shakeX).toBe(b.juice.shakeX);
    expect(a.juice.shakeY).toBe(b.juice.shakeY);
    expect(a.rng.next()).toBe(b.rng.next());
  });

  it('maps ArrowUp to forward movement without triggering jump in 3D input', () => {
    const mgr = new InputManager();
    mgr.onKeyDown('ArrowUp');
    const action = mgr.poll([]);
    expect(action.moveY).toBe(-1);
    expect(action.jump).toBe(false);
    expect(action.jumpPressed).toBe(false);
  });

  it('generates OpenGL +Y tangent-space PBR DataTextures with flipY=true', () => {
    const pbr = createProceduralPbrMaterial('tech-deck', { size: 32, seed: 1337 });
    expect(pbr.textures).toHaveLength(3);
    for (const tex of pbr.textures) {
      expect(tex.flipY).toBe(true);
    }
    pbr.textures.forEach((t) => t.dispose());
    pbr.material.dispose();
  });
});
