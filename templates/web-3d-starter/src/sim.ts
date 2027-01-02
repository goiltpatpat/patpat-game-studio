/**
 * Pure, DOM-free and Three.js-free deterministic 3D simulation core.
 * Drives Vitest unit tests, 200-seed 3D collision/tunneling fuzzing, and the live 3D renderer.
 */
import { ForgivenessTimer, JuiceController } from './core/juice';
import { SeededRNG } from './core/rng';

export interface PlatformBox {
  id: string;
  x: number;
  y: number;
  z: number;
  hx: number;
  hy: number;
  hz: number;
}

export interface ShardEntity {
  id: number;
  x: number;
  y: number;
  z: number;
  collected: boolean;
}

export interface HazardEntity {
  id: number;
  baseX: number;
  baseZ: number;
  x: number;
  y: number;
  z: number;
  radius: number;
  phase: number;
}

export interface SimInput {
  moveX: number;
  moveZ: number;
  jumpPressed: boolean;
  dashPressed: boolean;
  resetPressed: boolean;
}

export interface SimEvent {
  type: 'jump' | 'land' | 'dash' | 'shard' | 'hit' | 'clear' | 'reset';
  tick: number;
  value?: number;
}

export interface Sim3DState {
  seed: number;
  tick: number;
  time: number;
  arenaHalfExtent: number;
  player: {
    x: number;
    y: number;
    z: number;
    vx: number;
    vy: number;
    vz: number;
    radius: number;
    halfHeight: number;
    grounded: boolean;
    facingYaw: number;
    stridePhase: number;
    supportY: number;
    dashCooldown: number;
    dashTimer: number;
    invulnTimer: number;
    squash: number;
    hp: number;
  };
  platforms: PlatformBox[];
  shards: ShardEntity[];
  hazards: HazardEntity[];
  score: number;
  collectedCount: number;
  won: boolean;
  events: SimEvent[];
}

const GRAVITY = -26;
const MOVE_SPEED = 8.5;
const DASH_SPEED = 19;
const DASH_DURATION = 0.14;
const DASH_COOLDOWN = 0.75;
const JUMP_VELOCITY = 11.4;
const PLAYER_RADIUS = 0.52;
const PLAYER_HALF_H = 0.65;
const ARENA_HALF = 11.5;
const MAX_SPEED = 24;
const SUBSTEPS = 4;

export function createSim3D(seed = 1337): {
  state: Sim3DState;
  juice: JuiceController;
  rng: SeededRNG;
  step(dt: number, input: SimInput): SimEvent[];
  reset(nextSeed?: number): void;
} {
  let rng = new SeededRNG(seed);
  const juice = new JuiceController(new SeededRNG(seed ^ 0x9e3779b9));
  const coyote = new ForgivenessTimer(0.1);
  const jumpBuffer = new ForgivenessTimer(0.1);
  const state: Sim3DState = buildInitialState(seed, rng);

  function reset(nextSeed = state.seed): void {
    rng = new SeededRNG(nextSeed);
    juice.reset(new SeededRNG(nextSeed ^ 0x9e3779b9));
    coyote.reset();
    jumpBuffer.reset();
    const fresh = buildInitialState(nextSeed, rng);
    Object.assign(state, fresh);
    state.events.push({ type: 'reset', tick: 0 });
  }

  function step(dt: number, input: SimInput): SimEvent[] {
    const frameEvents: SimEvent[] = [];
    if (input.resetPressed) {
      reset(state.seed);
      return [{ type: 'reset', tick: state.tick }];
    }

    if (juice.update(dt)) {
      state.tick += 1;
      return frameEvents;
    }

    state.tick += 1;
    state.time += dt;
    const p = state.player;

    p.dashCooldown = Math.max(0, p.dashCooldown - dt);
    p.dashTimer = Math.max(0, p.dashTimer - dt);
    p.invulnTimer = Math.max(0, p.invulnTimer - dt);
    p.squash += (1 - p.squash) * (1 - Math.exp(-12 * dt));
    coyote.tick(dt);
    jumpBuffer.tick(dt);

    const rawLen = Math.hypot(input.moveX, input.moveZ);
    const dirX = rawLen > 0.001 ? input.moveX / rawLen : 0;
    const dirZ = rawLen > 0.001 ? input.moveZ / rawLen : 0;
    if (rawLen > 0.05) {
      p.facingYaw = Math.atan2(dirX, dirZ);
    }

    if (input.dashPressed && p.dashCooldown <= 0) {
      const fx = rawLen > 0.05 ? dirX : Math.sin(p.facingYaw);
      const fz = rawLen > 0.05 ? dirZ : Math.cos(p.facingYaw);
      p.vx = fx * DASH_SPEED;
      p.vz = fz * DASH_SPEED;
      p.dashTimer = DASH_DURATION;
      p.dashCooldown = DASH_COOLDOWN;
      p.squash = 1.28;
      juice.triggerShake(0.22);
      const ev: SimEvent = { type: 'dash', tick: state.tick };
      frameEvents.push(ev);
      state.events.push(ev);
    }

    if (p.dashTimer <= 0) {
      const targetVx = dirX * MOVE_SPEED;
      const targetVz = dirZ * MOVE_SPEED;
      const blend = 1 - Math.exp(-(p.grounded ? 16 : 7) * dt);
      p.vx += (targetVx - p.vx) * blend;
      p.vz += (targetVz - p.vz) * blend;
    }

    if (p.grounded) coyote.refill();
    if (input.jumpPressed) jumpBuffer.refill();

    if (jumpBuffer.active && coyote.active) {
      jumpBuffer.consume();
      coyote.consume();
      p.vy = JUMP_VELOCITY;
      p.grounded = false;
      p.squash = 1.32;
      const ev: SimEvent = { type: 'jump', tick: state.tick };
      frameEvents.push(ev);
      state.events.push(ev);
    }

    p.vy = Math.max(-MAX_SPEED, Math.min(MAX_SPEED, p.vy + GRAVITY * dt));
    p.vx = Math.max(-MAX_SPEED, Math.min(MAX_SPEED, p.vx));
    p.vz = Math.max(-MAX_SPEED, Math.min(MAX_SPEED, p.vz));

    const subDt = dt / SUBSTEPS;
    const wasGrounded = p.grounded;
    let landedThisFrame = false;

    for (let s = 0; s < SUBSTEPS; s++) {
      const prevBottom = p.y - p.halfHeight;
      p.x += p.vx * subDt;
      p.z += p.vz * subDt;
      p.y += p.vy * subDt;

      const limit = state.arenaHalfExtent - p.radius;
      if (p.x < -limit) {
        p.x = -limit;
        if (p.vx < 0) p.vx = 0;
      } else if (p.x > limit) {
        p.x = limit;
        if (p.vx > 0) p.vx = 0;
      }
      if (p.z < -limit) {
        p.z = -limit;
        if (p.vz < 0) p.vz = 0;
      } else if (p.z > limit) {
        p.z = limit;
        if (p.vz > 0) p.vz = 0;
      }

      p.grounded = false;
      if (p.y - p.halfHeight <= 0) {
        p.y = p.halfHeight;
        if (p.vy < -2 && !wasGrounded) landedThisFrame = true;
        if (p.vy < 0) p.vy = 0;
        p.grounded = true;
      }

      for (const box of state.platforms) {
        const overlapX = Math.abs(p.x - box.x) < box.hx + p.radius;
        const overlapZ = Math.abs(p.z - box.z) < box.hz + p.radius;
        if (!overlapX || !overlapZ) continue;

        const boxTop = box.y + box.hy;
        const boxBottom = box.y - box.hy;
        const playerBottom = p.y - p.halfHeight;
        const playerTop = p.y + p.halfHeight;

        // Resting contact on platform top keeps player grounded across all substeps
        if (Math.abs(playerBottom - boxTop) <= 1e-4 && p.vy <= 0) {
          p.y = boxTop + p.halfHeight;
          p.vy = 0;
          p.grounded = true;
          continue;
        }

        if (playerTop <= boxBottom || playerBottom >= boxTop) continue;

        if (prevBottom >= boxTop - 0.15 && p.vy <= 0) {
          p.y = boxTop + p.halfHeight;
          if (p.vy < -2 && !wasGrounded) landedThisFrame = true;
          p.vy = 0;
          p.grounded = true;
        } else {
          const penX = box.hx + p.radius - Math.abs(p.x - box.x);
          const penZ = box.hz + p.radius - Math.abs(p.z - box.z);
          if (penX < penZ) {
            p.x += p.x < box.x ? -penX : penX;
            p.vx = 0;
          } else {
            p.z += p.z < box.z ? -penZ : penZ;
            p.vz = 0;
          }
        }
      }
    }

    // Deterministic stride phase & exact supporting surface Y beneath player XZ
    const horizSpeed = Math.hypot(p.vx, p.vz);
    if (p.grounded && horizSpeed > 0.15) {
      p.stridePhase += horizSpeed * dt * 1.45;
    }
    let supportY = 0;
    for (const box of state.platforms) {
      const withinX = Math.abs(p.x - box.x) < box.hx + p.radius * 0.6;
      const withinZ = Math.abs(p.z - box.z) < box.hz + p.radius * 0.6;
      const boxTop = box.y + box.hy;
      if (withinX && withinZ && boxTop <= p.y - p.halfHeight + 0.08 && boxTop > supportY) {
        supportY = boxTop;
      }
    }
    p.supportY = supportY;

    if (landedThisFrame) {
      p.squash = 0.74;
      const ev: SimEvent = { type: 'land', tick: state.tick };
      frameEvents.push(ev);
      state.events.push(ev);
    }

    for (const h of state.hazards) {
      const angle = state.time * 1.45 + h.phase;
      h.x = h.baseX + Math.cos(angle) * 1.75;
      h.z = h.baseZ + Math.sin(angle) * 1.75;
      const dx = p.x - h.x;
      const dz = p.z - h.z;
      const dy = Math.abs(p.y - h.y);
      const hitDist = p.radius + h.radius;
      if (p.invulnTimer <= 0 && dy < 1.35 && dx * dx + dz * dz < hitDist * hitDist) {
        p.hp = Math.max(0, p.hp - 1);
        p.invulnTimer = 0.9;
        const knockLen = Math.hypot(dx, dz) || 1;
        p.vx = (dx / knockLen) * 10;
        p.vz = (dz / knockLen) * 10;
        p.vy = 6.2;
        juice.triggerHitstop(3);
        juice.triggerShake(0.45);
        const ev: SimEvent = { type: 'hit', tick: state.tick, value: p.hp };
        frameEvents.push(ev);
        state.events.push(ev);
        if (p.hp === 0) {
          reset(state.seed);
          return frameEvents;
        }
      }
    }

    for (const shard of state.shards) {
      if (shard.collected) continue;
      const dist = Math.hypot(p.x - shard.x, p.y - shard.y, p.z - shard.z);
      if (dist < p.radius + 0.78) {
        shard.collected = true;
        state.collectedCount += 1;
        state.score += 100;
        juice.triggerHitstop(2);
        juice.triggerShake(0.14);
        const ev: SimEvent = { type: 'shard', tick: state.tick, value: state.score };
        frameEvents.push(ev);
        state.events.push(ev);
        if (state.collectedCount >= state.shards.length && !state.won) {
          state.won = true;
          const clearEv: SimEvent = { type: 'clear', tick: state.tick, value: state.score };
          frameEvents.push(clearEv);
          state.events.push(clearEv);
        }
      }
    }

    return frameEvents;
  }

  return {
    state,
    juice,
    get rng() {
      return rng;
    },
    step,
    reset,
  };
}

function buildInitialState(seed: number, rng: SeededRNG): Sim3DState {
  const platforms: PlatformBox[] = [
    { id: 'north-ledge', x: 0, y: 0.55, z: -6.2, hx: 3.1, hy: 0.55, hz: 1.8 },
    { id: 'east-ledge', x: 6.4, y: 0.95, z: 1.4, hx: 2.1, hy: 0.95, hz: 2.4 },
    { id: 'west-ledge', x: -6.4, y: 0.75, z: 1.6, hx: 2.1, hy: 0.75, hz: 2.4 },
    { id: 'south-pad', x: 0, y: 0.35, z: 6.8, hx: 2.4, hy: 0.35, hz: 1.5 },
  ];

  const shards: ShardEntity[] = [
    { id: 0, x: 0, y: 2.15, z: -6.2, collected: false },
    { id: 1, x: 6.4, y: 2.85, z: 1.4, collected: false },
    { id: 2, x: -6.4, y: 2.55, z: 1.6, collected: false },
    { id: 3, x: 0, y: 1.65, z: 6.8, collected: false },
    { id: 4, x: (rng.next() - 0.5) * 4.5, y: 1.35, z: -1.8 + (rng.next() - 0.5) * 2, collected: false },
  ];

  const hazards: HazardEntity[] = [
    { id: 0, baseX: 3.2, baseZ: -2.4, x: 3.2, y: 0.9, z: -2.4, radius: 0.55, phase: rng.next() * Math.PI * 2 },
    { id: 1, baseX: -3.2, baseZ: 3.2, x: -3.2, y: 0.9, z: 3.2, radius: 0.55, phase: rng.next() * Math.PI * 2 },
  ];

  return {
    seed,
    tick: 0,
    time: 0,
    arenaHalfExtent: ARENA_HALF,
    player: {
      x: 0,
      y: PLAYER_HALF_H,
      z: 2.4,
      vx: 0,
      vy: 0,
      vz: 0,
      radius: PLAYER_RADIUS,
      halfHeight: PLAYER_HALF_H,
      grounded: true,
      facingYaw: Math.PI,
      stridePhase: 0,
      supportY: 0,
      dashCooldown: 0,
      dashTimer: 0,
      invulnTimer: 0,
      squash: 1,
      hp: 3,
    },
    platforms,
    shards,
    hazards,
    score: 0,
    collectedCount: 0,
    won: false,
    events: [],
  };
}
