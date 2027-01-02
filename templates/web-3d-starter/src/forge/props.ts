/**
 * Stylized 3D arena deck, beveled platforms, corner energy pylons, multi-part shards,
 * articulated hazard sentinels, and instanced ambient motes (zero debug GridHelper).
 */
import * as THREE from 'three';
import type { Sim3DState } from '../sim';
import type { DisposableRegistry } from './index';
import { createProceduralPbrMaterial } from './pbr';

export interface ArenaPropsHandles {
  shardGroups: THREE.Group[];
  hazardGroups: THREE.Group[];
  motes: THREE.InstancedMesh;
  moteBase: Array<{ x: number; y: number; z: number; phase: number; speed: number }>;
}

export function buildStylizedArena(
  scene: THREE.Scene,
  initialState: Sim3DState,
  registry: DisposableRegistry
): ArenaPropsHandles {
  const span = initialState.arenaHalfExtent * 2;

  // 1. Weathered Tech-Deck Floor (60% low-chroma quiet ground with baked PBR grout & micro-roughness)
  const deckPbr = createProceduralPbrMaterial('tech-deck', {
    size: 128,
    seed: initialState.seed + 11,
    repeatX: 6,
    repeatY: 6,
    normalStrength: 2.2,
  });
  registry.track(deckPbr.material);
  deckPbr.textures.forEach((t) => registry.track(t));

  const floor = new THREE.Mesh(registry.track(new THREE.BoxGeometry(span, 0.9, span)), deckPbr.material);
  floor.position.y = -0.45;
  floor.receiveShadow = true;
  scene.add(floor);

  // Subtle metallic bevel curb + glowing energy perimeter rails + 4 landmark corner pylons
  const metalPbr = createProceduralPbrMaterial('brushed-metal', {
    size: 128,
    seed: initialState.seed + 29,
    repeatX: 4,
    repeatY: 1,
    tint: '#64748b',
  });
  registry.track(metalPbr.material);
  metalPbr.textures.forEach((t) => registry.track(t));

  const railEmissive = registry.track(
    new THREE.MeshStandardMaterial({
      color: '#38bdf8',
      emissive: '#0284c7',
      emissiveIntensity: 0.75,
      roughness: 0.25,
      metalness: 0.6,
    })
  );

  const curbNS = registry.track(new THREE.BoxGeometry(span + 0.5, 0.28, 0.34));
  const curbEW = registry.track(new THREE.BoxGeometry(0.34, 0.28, span + 0.5));
  for (const z of [-initialState.arenaHalfExtent, initialState.arenaHalfExtent]) {
    const c = new THREE.Mesh(curbNS, metalPbr.material);
    c.position.set(0, 0.14, z);
    c.receiveShadow = true;
    scene.add(c);
  }
  for (const x of [-initialState.arenaHalfExtent, initialState.arenaHalfExtent]) {
    const c = new THREE.Mesh(curbEW, metalPbr.material);
    c.position.set(x, 0.14, 0);
    c.receiveShadow = true;
    scene.add(c);
  }

  // 4 Corner Landmark Pylons ("weenies" anchoring spatial orientation)
  const pylonGeo = registry.track(new THREE.CylinderGeometry(0.28, 0.44, 2.4, 6));
  const pylonCapGeo = registry.track(new THREE.OctahedronGeometry(0.32, 0));
  const h = initialState.arenaHalfExtent;
  for (const [cx, cz] of [
    [-h, -h],
    [h, -h],
    [-h, h],
    [h, h],
  ]) {
    const p = new THREE.Mesh(pylonGeo, metalPbr.material);
    p.position.set(cx, 1.2, cz);
    p.castShadow = true;
    scene.add(p);
    const cap = new THREE.Mesh(pylonCapGeo, railEmissive);
    cap.position.set(cx, 2.65, cz);
    scene.add(cap);
  }

  // 2. Architectural Stone Elevated Platforms (30% mid-contrast structure with beveled cap & rim)
  const stonePbr = createProceduralPbrMaterial('architectural-stone', {
    size: 128,
    seed: initialState.seed + 53,
    repeatX: 2,
    repeatY: 2,
  });
  registry.track(stonePbr.material);
  stonePbr.textures.forEach((t) => registry.track(t));

  for (const box of initialState.platforms) {
    const base = new THREE.Mesh(
      registry.track(new THREE.BoxGeometry(box.hx * 2, box.hy * 2, box.hz * 2)),
      stonePbr.material
    );
    base.position.set(box.x, box.y, box.z);
    base.castShadow = true;
    base.receiveShadow = true;
    scene.add(base);

    const cap = new THREE.Mesh(
      registry.track(new THREE.BoxGeometry(box.hx * 2 + 0.14, 0.12, box.hz * 2 + 0.14)),
      metalPbr.material
    );
    cap.position.set(box.x, box.y + box.hy - 0.05, box.z);
    cap.castShadow = true;
    cap.receiveShadow = true;
    scene.add(cap);
  }

  // 3. Collectible Shards (10% focal gold crystal + orbiting halo ring)
  const crystalPbr = createProceduralPbrMaterial('crystal-facet', {
    size: 64,
    seed: initialState.seed + 79,
    tint: '#fde047',
  });
  crystalPbr.material.emissive = new THREE.Color('#ca8a04');
  crystalPbr.material.emissiveIntensity = 0.55;
  registry.track(crystalPbr.material);
  crystalPbr.textures.forEach((t) => registry.track(t));

  const shardGeo = registry.track(new THREE.OctahedronGeometry(0.40, 0));
  const haloGeo = registry.track(new THREE.TorusGeometry(0.56, 0.04, 6, 18));
  const shardGroups = initialState.shards.map((s) => {
    const g = new THREE.Group();
    g.position.set(s.x, s.y, s.z);
    const core = new THREE.Mesh(shardGeo, crystalPbr.material);
    core.scale.set(0.85, 1.35, 0.85);
    core.castShadow = true;
    g.add(core);
    const ring = new THREE.Mesh(haloGeo, railEmissive);
    ring.rotation.x = Math.PI * 0.35;
    g.add(ring);
    scene.add(g);
    return g;
  });

  // 4. Articulated Hazard Sentinels (sharp triangular silhouette + crimson emissive core)
  const hazardMat = registry.track(
    new THREE.MeshStandardMaterial({
      color: '#fb7185',
      emissive: '#e11d48',
      emissiveIntensity: 0.7,
      roughness: 0.25,
      metalness: 0.45,
      flatShading: true,
    })
  );
  const sentinelBaseGeo = registry.track(new THREE.CylinderGeometry(0.24, 0.50, 1.15, 6));
  const sentinelSpikeGeo = registry.track(new THREE.ConeGeometry(0.42, 0.65, 4));
  const hazardGroups = initialState.hazards.map((hz) => {
    const g = new THREE.Group();
    g.position.set(hz.x, hz.y, hz.z);
    const body = new THREE.Mesh(sentinelBaseGeo, metalPbr.material);
    body.castShadow = true;
    g.add(body);
    const spike = new THREE.Mesh(sentinelSpikeGeo, hazardMat);
    spike.position.y = 0.82;
    spike.castShadow = true;
    g.add(spike);
    scene.add(g);
    return g;
  });

  // 5. Single-Draw-Call Instanced Atmospheric Motes (depth cueing without GPU bloat)
  const moteCount = 36;
  const moteGeo = registry.track(new THREE.OctahedronGeometry(0.08, 0));
  const moteMat = registry.track(
    new THREE.MeshBasicMaterial({ color: '#7dd3fc', transparent: true, opacity: 0.55 })
  );
  const motes = registry.track(new THREE.InstancedMesh(moteGeo, moteMat, moteCount));
  const moteBase: Array<{ x: number; y: number; z: number; phase: number; speed: number }> = [];
  for (let i = 0; i < moteCount; i++) {
    const angle = (i / moteCount) * Math.PI * 2;
    const rad = 5 + (i % 7) * 1.4;
    moteBase.push({
      x: Math.cos(angle) * rad,
      y: 0.8 + (i % 5) * 0.85,
      z: Math.sin(angle) * rad,
      phase: i * 0.7,
      speed: 0.6 + (i % 4) * 0.25,
    });
  }
  scene.add(motes);

  return { shardGroups, hazardGroups, motes, moteBase };
}
