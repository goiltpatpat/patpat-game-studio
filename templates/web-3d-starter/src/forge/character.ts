/**
 * Articulated hierarchical stylized 3D runner rig with deterministic procedural animation
 * (idle breathe, velocity stride-phase gait, arm counter-swing, acceleration pitch/banking,
 * jump tuck, dash lean, reactive twin scarf trail, and volume-preserving squash & stretch).
 * Ground pivot sits strictly at y = 0 (soles flush with supportY).
 */
import * as THREE from 'three';
import type { Sim3DState } from '../sim';
import type { DisposableRegistry } from './index';

export interface ArticulatedHeroRig {
  root: THREE.Group;
  hips: THREE.Group;
  torso: THREE.Group;
  head: THREE.Group;
  armL: THREE.Group;
  armR: THREE.Group;
  legL: THREE.Group;
  legR: THREE.Group;
  scarf: THREE.Mesh;
  bodyMat: THREE.MeshStandardMaterial;
  thrusterMat: THREE.MeshStandardMaterial;
}

export function createArticulatedHeroRig(registry: DisposableRegistry): ArticulatedHeroRig {
  const root = new THREE.Group();
  const hips = new THREE.Group();
  hips.position.y = 0.56;
  root.add(hips);

  const bodyMat = registry.track(
    new THREE.MeshStandardMaterial({
      color: '#38bdf8',
      emissive: '#0369a1',
      emissiveIntensity: 0.25,
      roughness: 0.30,
      metalness: 0.45,
    })
  );
  const armorMat = registry.track(
    new THREE.MeshStandardMaterial({
      color: '#1e293b',
      roughness: 0.48,
      metalness: 0.52,
    })
  );
  const accentMat = registry.track(
    new THREE.MeshStandardMaterial({
      color: '#a855f7',
      emissive: '#6d28d9',
      emissiveIntensity: 0.35,
      roughness: 0.28,
      metalness: 0.42,
    })
  );
  const visorMat = registry.track(
    new THREE.MeshStandardMaterial({
      color: '#fef08a',
      emissive: '#facc15',
      emissiveIntensity: 0.9,
      roughness: 0.16,
      metalness: 0.15,
    })
  );
  const thrusterMat = registry.track(
    new THREE.MeshStandardMaterial({
      color: '#7dd3fc',
      emissive: '#0ea5e9',
      emissiveIntensity: 0.6,
      roughness: 0.2,
    })
  );

  // Pelvis belt
  const pelvis = new THREE.Mesh(registry.track(new THREE.BoxGeometry(0.42, 0.16, 0.28)), armorMat);
  pelvis.castShadow = true;
  hips.add(pelvis);

  // Torso + chest plate + thruster backpack
  const torso = new THREE.Group();
  torso.position.y = 0.08;
  hips.add(torso);

  const chest = new THREE.Mesh(registry.track(new THREE.BoxGeometry(0.50, 0.42, 0.32)), bodyMat);
  chest.position.y = 0.21;
  chest.castShadow = true;
  torso.add(chest);

  const chestTrim = new THREE.Mesh(registry.track(new THREE.BoxGeometry(0.54, 0.12, 0.35)), armorMat);
  chestTrim.position.y = 0.36;
  chestTrim.castShadow = true;
  torso.add(chestTrim);

  const pack = new THREE.Mesh(registry.track(new THREE.BoxGeometry(0.30, 0.32, 0.18)), armorMat);
  pack.position.set(0, 0.24, -0.22);
  pack.castShadow = true;
  torso.add(pack);

  const nozzle = new THREE.Mesh(registry.track(new THREE.CylinderGeometry(0.08, 0.11, 0.12, 8)), thrusterMat);
  nozzle.position.set(0, 0.06, -0.24);
  torso.add(nozzle);

  // Reactive scarf ribbon trailing behind neck
  const scarfGeo = registry.track(new THREE.BoxGeometry(0.20, 0.06, 0.56));
  scarfGeo.translate(0, 0, -0.28);
  const scarf = new THREE.Mesh(scarfGeo, accentMat);
  scarf.position.set(0, 0.42, -0.14);
  scarf.castShadow = true;
  torso.add(scarf);

  // Head + visor + faceted crest (clear focal contrast)
  const head = new THREE.Group();
  head.position.y = 0.44;
  torso.add(head);

  const cranium = new THREE.Mesh(registry.track(new THREE.IcosahedronGeometry(0.26, 1)), bodyMat);
  cranium.position.y = 0.20;
  cranium.scale.set(1.05, 0.96, 1.0);
  cranium.castShadow = true;
  head.add(cranium);

  const visor = new THREE.Mesh(registry.track(new THREE.BoxGeometry(0.34, 0.11, 0.14)), visorMat);
  visor.position.set(0, 0.22, 0.20);
  head.add(visor);

  const crest = new THREE.Mesh(registry.track(new THREE.ConeGeometry(0.11, 0.28, 5)), accentMat);
  crest.position.set(0, 0.46, -0.02);
  crest.rotation.x = -0.25;
  crest.castShadow = true;
  head.add(crest);

  // Articulated Arms (shoulder pivot)
  const limbGeo = registry.track(new THREE.CapsuleGeometry(0.075, 0.24, 4, 8));
  const pauldronGeo = registry.track(new THREE.BoxGeometry(0.18, 0.14, 0.20));
  const buildArm = (side: -1 | 1): THREE.Group => {
    const g = new THREE.Group();
    g.position.set(side * 0.34, 0.36, 0);
    const pauldron = new THREE.Mesh(pauldronGeo, accentMat);
    pauldron.castShadow = true;
    g.add(pauldron);
    const arm = new THREE.Mesh(limbGeo, armorMat);
    arm.position.y = -0.20;
    arm.castShadow = true;
    g.add(arm);
    torso.add(g);
    return g;
  };
  const armL = buildArm(-1);
  const armR = buildArm(1);

  // Articulated Legs + grounded boots (soles rest strictly at y = 0)
  const legGeo = registry.track(new THREE.CapsuleGeometry(0.085, 0.24, 4, 8));
  const bootGeo = registry.track(new THREE.BoxGeometry(0.18, 0.12, 0.26));
  const buildLeg = (side: -1 | 1): THREE.Group => {
    const g = new THREE.Group();
    g.position.set(side * 0.15, -0.04, 0);
    const leg = new THREE.Mesh(legGeo, armorMat);
    leg.position.y = -0.22;
    leg.castShadow = true;
    g.add(leg);
    const boot = new THREE.Mesh(bootGeo, accentMat);
    boot.position.set(0, -0.46, 0.04);
    boot.castShadow = true;
    g.add(boot);
    hips.add(g);
    return g;
  };
  const legL = buildLeg(-1);
  const legR = buildLeg(1);

  return { root, hips, torso, head, armL, armR, legL, legR, scarf, bodyMat, thrusterMat };
}

export function updateArticulatedHeroRig(rig: ArticulatedHeroRig, state: Sim3DState): void {
  const p = state.player;
  const speed = Math.hypot(p.vx, p.vz);
  const speedNorm = Math.min(1, speed / 8.5);

  // Ground soles at p.y - p.halfHeight
  rig.root.position.set(p.x, p.y - p.halfHeight, p.z);
  rig.root.rotation.y = p.facingYaw;

  // Volume-preserving squash & stretch
  const invSqrt = 1 / Math.sqrt(Math.max(0.45, p.squash));
  rig.root.scale.set(invSqrt, p.squash, invSqrt);

  // Gait phase & idle breathe
  const phase = p.stridePhase;
  const strideSwing = p.grounded ? Math.sin(phase) * 0.82 * speedNorm : 0;
  const pelvicBob = p.grounded ? Math.abs(Math.sin(phase)) * 0.07 * speedNorm + Math.sin(state.time * 3.0) * 0.018 : 0;

  rig.hips.position.y = 0.56 + pelvicBob;
  rig.hips.rotation.y = p.grounded ? Math.sin(phase) * 0.10 * speedNorm : 0;

  // Forward acceleration pitch & dash lean
  const dashPitch = p.dashTimer > 0 ? 0.36 : 0;
  rig.torso.rotation.x = speedNorm * 0.20 + dashPitch;
  rig.torso.rotation.z = THREE.MathUtils.clamp(-p.vx * 0.025, -0.28, 0.28);

  if (p.grounded) {
    rig.legL.rotation.x = strideSwing;
    rig.legR.rotation.x = -strideSwing;
    rig.armL.rotation.x = -strideSwing * 0.85;
    rig.armR.rotation.x = strideSwing * 0.85;
  } else {
    // Expressive airborne jump tuck / fall reach
    const tuck = THREE.MathUtils.clamp(p.vy * 0.06, -0.45, 0.65);
    rig.legL.rotation.x = -0.35 - tuck * 0.4;
    rig.legR.rotation.x = 0.42 - tuck * 0.3;
    rig.armL.rotation.x = -0.65 - tuck * 0.4;
    rig.armR.rotation.x = -0.55 - tuck * 0.4;
  }

  // Reactive scarf flutter driven by speed and vertical velocity
  rig.scarf.rotation.x = -0.18 - speedNorm * 0.42 + THREE.MathUtils.clamp(p.vy * 0.04, -0.35, 0.45) + Math.sin(state.time * 9.0) * 0.08;
  rig.scarf.rotation.y = Math.sin(state.time * 6.5 + phase) * 0.12 * (0.3 + speedNorm);

  rig.bodyMat.emissiveIntensity = p.invulnTimer > 0 && Math.floor(state.tick / 4) % 2 === 0 ? 1.25 : 0.25;
  rig.thrusterMat.emissiveIntensity = p.dashTimer > 0 ? 2.4 : 0.55;
}
