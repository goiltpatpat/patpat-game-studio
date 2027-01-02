/**
 * Stylized Three.js 3D renderer powered by Patpat Runtime Forge:
 * - Procedural seamless PBR textures + PMREMGenerator studio IBL (zero flat plastic / zero GridHelper)
 * - Articulated stylized character rig with deterministic velocity gait & squash-stretch
 * - Grounded soft radial contact shadow tracking exact supportY (floor + elevated platforms)
 * - 4-shot diagnostic camera rig + micro-jitter z-fighting nudge + live renderer.info telemetry
 */
import * as THREE from 'three';
import type { CameraPreset, RendererStats } from '../core/hook';
import {
  buildStylizedArena,
  createArticulatedHeroRig,
  createSoftShadowTexture,
  createStudioEnvironment,
  DisposableRegistry,
  updateArticulatedHeroRig,
} from '../forge';
import type { Sim3DState } from '../sim';

export interface Scene3DController {
  readonly preset: CameraPreset;
  setPreset(preset: CameraPreset): void;
  nudge(dx: number, dy: number, dz: number): void;
  clearNudge(): void;
  resize(width: number, height: number): void;
  syncAndRender(state: Sim3DState, shakeX: number, shakeY: number): void;
  getRendererStats(): RendererStats;
  dispose(): void;
}

export function createScene3D(canvas: HTMLCanvasElement, initialState: Sim3DState): Scene3DController {
  const registry = new DisposableRegistry();

  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    powerPreference: 'high-performance',
    preserveDrawingBuffer: true,
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth || 1280, window.innerHeight || 720, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#0b1324');
  scene.fog = new THREE.FogExp2('#0b1324', 0.022);

  // One-shot PMREM studio IBL so metallic bevels and crystals reflect real light
  const envTarget = registry.track(createStudioEnvironment(renderer));
  scene.environment = envTarget.texture;

  const camera = new THREE.PerspectiveCamera(
    45,
    (window.innerWidth || 1280) / Math.max(1, window.innerHeight || 720),
    0.1,
    120
  );

  // 3-Point Stylized Lighting (warm directional key + cool sky/slate hemisphere + violet rim)
  const hemi = new THREE.HemisphereLight('#7dd3fc', '#1e293b', 0.85);
  scene.add(hemi);

  const keyLight = new THREE.DirectionalLight('#fff5e4', 2.3);
  keyLight.position.set(13, 21, 11);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(1024, 1024);
  keyLight.shadow.camera.near = 2;
  keyLight.shadow.camera.far = 52;
  keyLight.shadow.camera.left = -16;
  keyLight.shadow.camera.right = 16;
  keyLight.shadow.camera.top = 16;
  keyLight.shadow.camera.bottom = -16;
  keyLight.shadow.bias = -0.0005;
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight('#a855f7', 1.15);
  rimLight.position.set(-14, 11, -13);
  scene.add(rimLight);

  // Forged stylized arena, PBR deck, beveled platforms, shards, sentinels & motes
  const arena = buildStylizedArena(scene, initialState, registry);

  // Forged articulated hero rig
  const heroRig = createArticulatedHeroRig(registry);
  scene.add(heroRig.root);

  // Soft radial contact shadow projected directly onto exact supportY (floor or platform!)
  const shadowTex = registry.track(createSoftShadowTexture(64));
  const contactShadow = new THREE.Mesh(
    registry.track(new THREE.PlaneGeometry(1.35, 1.35)),
    registry.track(
      new THREE.MeshBasicMaterial({
        map: shadowTex,
        transparent: true,
        depthWrite: false,
      })
    )
  );
  contactShadow.rotation.x = -Math.PI / 2;
  contactShadow.position.y = 0.025;
  scene.add(contactShadow);

  const BASE_FOV = 45;
  const moteDummy = new THREE.Object3D();
  const camPos = new THREE.Vector3();
  const camTarget = new THREE.Vector3();
  const desiredPos = new THREE.Vector3();
  const desiredTarget = new THREE.Vector3();
  let currentFov = BASE_FOV;
  let lastSimTime = -1;
  let cameraInitialized = false;
  let currentPreset: CameraPreset = 'hero';
  const nudgeOffset = new THREE.Vector3(0, 0, 0);

  function updateCamera(state: Sim3DState, shakeX: number, shakeY: number): void {
    const p = state.player;
    const resetOrFirst = !cameraInitialized || state.time < lastSimTime;
    const simDt = resetOrFirst ? 0 : Math.min(0.1, Math.max(0, state.time - lastSimTime));
    lastSimTime = state.time;

    const leadX = THREE.MathUtils.clamp(p.vx * 0.22, -2.4, 2.4);
    const leadZ = THREE.MathUtils.clamp(p.vz * 0.18, -2.0, 2.0);
    desiredPos.set(p.x * 0.62 + leadX * 0.55, p.y * 0.72 + 8.0, p.z + 11.8 + leadZ * 0.35);
    desiredTarget.set(p.x * 0.72 + leadX, p.y * 0.55 + 0.45, p.z - 0.8 + leadZ);

    const horizSpeed = Math.hypot(p.vx, p.vz);
    const targetFov =
      BASE_FOV +
      (p.dashTimer > 0 ? 7.5 : 0) +
      THREE.MathUtils.clamp((horizSpeed - 6.0) * 0.45, 0, 2.5);

    if (resetOrFirst) {
      camPos.copy(desiredPos);
      camTarget.copy(desiredTarget);
      currentFov = BASE_FOV;
      cameraInitialized = true;
    } else if (simDt > 0) {
      camPos.lerp(desiredPos, 1 - Math.exp(-7.5 * simDt));
      camTarget.lerp(desiredTarget, 1 - Math.exp(-10.5 * simDt));
      const fovRate = targetFov > currentFov ? 18.0 : 8.5;
      currentFov += (targetFov - currentFov) * (1 - Math.exp(-fovRate * simDt));
    }

    const nextFov = currentPreset === 'hero' ? currentFov : BASE_FOV;
    if (Math.abs(camera.fov - nextFov) > 1e-4) {
      camera.fov = nextFov;
      camera.updateProjectionMatrix();
    }

    if (currentPreset === 'hero') {
      camera.position.set(camPos.x + shakeX, camPos.y + shakeY, camPos.z);
      camera.lookAt(camTarget);
    } else if (currentPreset === 'orbit_3q') {
      camera.position.set(15.5, 13.5, 15.5);
      camera.lookAt(0, 0.8, 0);
    } else if (currentPreset === 'top_down') {
      camera.position.set(0, 27, 0.01);
      camera.lookAt(0, 0, 0);
    } else {
      camera.position.set(p.x + 2.2, p.y + 1.15, p.z + 2.8);
      camera.lookAt(p.x, p.y + 0.15, p.z);
    }
    camera.position.add(nudgeOffset);
  }

  return {
    get preset() {
      return currentPreset;
    },
    setPreset(preset: CameraPreset) {
      currentPreset = preset;
    },
    nudge(dx: number, dy: number, dz: number) {
      nudgeOffset.set(dx, dy, dz);
    },
    clearNudge() {
      nudgeOffset.set(0, 0, 0);
    },
    resize(width: number, height: number) {
      const w = Math.max(1, width);
      const h = Math.max(1, height);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    },
    syncAndRender(state: Sim3DState, shakeX: number, shakeY: number) {
      updateArticulatedHeroRig(heroRig, state);

      const p = state.player;
      const altitude = Math.max(0, p.y - p.halfHeight - p.supportY);
      const shadowScale = Math.max(0.38, 1 - altitude * 0.16);
      contactShadow.position.set(p.x, p.supportY + 0.025, p.z);
      contactShadow.scale.set(shadowScale, shadowScale, 1);

      state.shards.forEach((s, idx) => {
        const g = arena.shardGroups[idx];
        if (!g) return;
        g.visible = !s.collected;
        g.position.set(s.x, s.y + Math.sin(state.time * 3.2 + idx) * 0.18, s.z);
        g.rotation.y = state.time * 2.1 + idx;
      });

      state.hazards.forEach((hz, idx) => {
        const g = arena.hazardGroups[idx];
        if (!g) return;
        g.position.set(hz.x, hz.y, hz.z);
        g.rotation.y = -state.time * 2.6 + idx;
      });

      for (let i = 0; i < arena.moteBase.length; i++) {
        const mb = arena.moteBase[i];
        moteDummy.position.set(
          mb.x,
          mb.y + Math.sin(state.time * mb.speed + mb.phase) * 0.35,
          mb.z
        );
        moteDummy.rotation.set(state.time + mb.phase, state.time * 0.7, 0);
        moteDummy.updateMatrix();
        arena.motes.setMatrixAt(i, moteDummy.matrix);
      }
      arena.motes.instanceMatrix.needsUpdate = true;

      updateCamera(state, shakeX, shakeY);
      renderer.render(scene, camera);
    },
    getRendererStats(): RendererStats {
      return {
        calls: renderer.info.render.calls,
        triangles: renderer.info.render.triangles,
        geometries: renderer.info.memory.geometries,
        textures: renderer.info.memory.textures,
      };
    },
    dispose() {
      registry.disposeAll();
      renderer.dispose();
    },
  };
}
