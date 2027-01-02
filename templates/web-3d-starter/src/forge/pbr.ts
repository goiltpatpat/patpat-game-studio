/**
 * Runtime procedural seamless PBR texture baker (Uint8Array -> THREE.DataTexture)
 * + one-shot PMREMGenerator studio IBL so metallic bevels and stylized surfaces gleam cleanly.
 */
import * as THREE from 'three';
import { clamp01, hash2, periodicFbm, periodicWorley } from './noise';

export type PbrPreset = 'tech-deck' | 'architectural-stone' | 'brushed-metal' | 'crystal-facet';

export interface ForgedPbrMaterial {
  material: THREE.MeshStandardMaterial;
  textures: THREE.Texture[];
}

function configureTileTexture(tex: THREE.DataTexture, repeatX: number, repeatY: number, isColor: boolean): THREE.DataTexture {
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.flipY = true; // Align top-down row order with OpenGL +Y normal convention
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.generateMipmaps = true;
  tex.colorSpace = isColor ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  tex.needsUpdate = true;
  return tex;
}

export function createProceduralPbrMaterial(
  preset: PbrPreset,
  options: {
    size?: number;
    seed?: number;
    repeatX?: number;
    repeatY?: number;
    normalStrength?: number;
    tint?: string;
  } = {}
): ForgedPbrMaterial {
  const size = options.size ?? 128;
  const seed = options.seed ?? 1337;
  const repeatX = options.repeatX ?? 1;
  const repeatY = options.repeatY ?? 1;
  const normalStrength = options.normalStrength ?? 2.4;

  const n = size * size;
  const heights = new Float32Array(n);
  const roughVals = new Float32Array(n);
  const albedoData = new Uint8Array(n * 4);
  const normalData = new Uint8Array(n * 4);
  const roughData = new Uint8Array(n * 4);

  let baseMetalness = 0.15;

  for (let y = 0; y < size; y++) {
    const v = y / size;
    for (let x = 0; x < size; x++) {
      const u = x / size;
      const idx = y * size + x;
      const macro = periodicFbm(u, v, 4, seed, 4);
      const micro = periodicFbm(u, v, 16, seed + 409, 3);

      let h = 0.5;
      let r = 0.4;
      let g = 0.4;
      let b = 0.4;
      let rough = 0.72;

      if (preset === 'tech-deck') {
        baseMetalness = 0.24;
        const gx = (u * 2) % 1;
        const gy = (v * 2) % 1;
        const groove = gx < 0.035 || gx > 0.965 || gy < 0.035 || gy > 0.965;
        const accent = Math.abs(gx - 0.12) < 0.03 && Math.abs(gy - 0.12) < 0.03;
        h = groove ? 0.18 : accent ? 0.84 : 0.60 + 0.15 * macro + 0.06 * micro;
        if (groove) {
          r = 0.12; g = 0.17; b = 0.25; rough = 0.90;
        } else if (accent) {
          r = 0.34; g = 0.52; b = 0.68; rough = 0.36;
        } else {
          const base = 0.19 + 0.07 * macro;
          r = base * 0.86; g = base * 1.0; b = base * 1.24;
          rough = clamp01(0.76 + (micro - 0.5) * 0.16);
        }
      } else if (preset === 'architectural-stone') {
        baseMetalness = 0.12;
        const ry = Math.floor(v * 4);
        const us = (u + (ry % 2 ? 0.25 : 0)) % 1;
        const fx = (us * 2) % 1;
        const fy = (v * 4) % 1;
        const seam = fx < 0.04 || fx > 0.96 || fy < 0.06 || fy > 0.94;
        const blockHash = hash2(Math.floor(us * 2) % 2, ry % 4, seed + 73);
        h = seam ? 0.20 : 0.58 + 0.22 * macro + 0.08 * micro;
        const base = seam ? 0.18 : 0.28 + 0.10 * blockHash + 0.07 * macro;
        r = base * 0.88; g = base * 0.98; b = base * 1.14;
        rough = seam ? 0.92 : clamp01(0.68 + (micro - 0.5) * 0.18);
      } else if (preset === 'brushed-metal') {
        baseMetalness = 0.82;
        const streak = periodicFbm(u, v * 6, 8, seed + 19, 3);
        h = 0.56 + 0.22 * streak + 0.08 * micro;
        const val = 0.64 + 0.14 * streak;
        r = val * 0.90; g = val * 0.97; b = Math.min(0.95, val * 1.08);
        rough = clamp01(0.28 + (streak - 0.5) * 0.16);
      } else {
        // crystal-facet
        baseMetalness = 0.42;
        const { d1, edge } = periodicWorley(u, v, 6, seed + 101);
        const ridge = clamp01(1 - edge * 2.2);
        h = 0.28 + 0.55 * (1 - d1) + 0.14 * micro;
        r = clamp01(0.24 + 0.34 * ridge + 0.10 * macro);
        g = clamp01(0.62 + 0.22 * (1 - d1));
        b = clamp01(0.84 + 0.12 * ridge);
        rough = clamp01(0.20 + 0.18 * d1);
      }

      heights[idx] = clamp01(h);
      roughVals[idx] = rough;
      const p4 = idx * 4;
      albedoData[p4] = Math.round(clamp01(r) * 255);
      albedoData[p4 + 1] = Math.round(clamp01(g) * 255);
      albedoData[p4 + 2] = Math.round(clamp01(b) * 255);
      albedoData[p4 + 3] = 255;
    }
  }

  // Wrapped Scharr 3x3 OpenGL (+Y) Normal + cavity-modulated roughness
  for (let y = 0; y < size; y++) {
    const ym = (y - 1 + size) % size;
    const yp = (y + 1) % size;
    for (let x = 0; x < size; x++) {
      const xm = (x - 1 + size) % size;
      const xp = (x + 1) % size;
      const idx = y * size + x;
      const hc = heights[idx];
      const h00 = heights[ym * size + xm];
      const h10 = heights[ym * size + x];
      const h20 = heights[ym * size + xp];
      const h01 = heights[y * size + xm];
      const h21 = heights[y * size + xp];
      const h02 = heights[yp * size + xm];
      const h12 = heights[yp * size + x];
      const h22 = heights[yp * size + xp];

      const gx = (-3 * h00 + 3 * h20 - 10 * h01 + 10 * h21 - 3 * h02 + 3 * h22) / 32;
      const gy = (3 * h00 + 10 * h10 + 3 * h20 - 3 * h02 - 10 * h12 - 3 * h22) / 32;
      let nx = -gx * normalStrength;
      let ny = -gy * normalStrength;
      let nz = 1;
      const inv = 1 / Math.hypot(nx, ny, nz);
      nx *= inv; ny *= inv; nz *= inv;

      const avg = (h00 + h10 + h20 + h01 + h21 + h02 + h12 + h22) / 8;
      const cavity = Math.max(0, avg - hc);
      const roughByte = Math.round(clamp01(roughVals[idx] + cavity * 0.45) * 255);
      const aoMul = clamp01(1 - cavity * 1.4);

      const p4 = idx * 4;
      albedoData[p4] = Math.round(albedoData[p4] * aoMul);
      albedoData[p4 + 1] = Math.round(albedoData[p4 + 1] * aoMul);
      albedoData[p4 + 2] = Math.round(albedoData[p4 + 2] * aoMul);

      normalData[p4] = Math.round(clamp01(nx * 0.5 + 0.5) * 255);
      normalData[p4 + 1] = Math.round(clamp01(ny * 0.5 + 0.5) * 255);
      normalData[p4 + 2] = Math.round(clamp01(nz * 0.5 + 0.5) * 255);
      normalData[p4 + 3] = 255;

      roughData[p4] = roughByte;
      roughData[p4 + 1] = roughByte;
      roughData[p4 + 2] = roughByte;
      roughData[p4 + 3] = 255;
    }
  }

  const map = configureTileTexture(new THREE.DataTexture(albedoData, size, size, THREE.RGBAFormat), repeatX, repeatY, true);
  const normalMap = configureTileTexture(new THREE.DataTexture(normalData, size, size, THREE.RGBAFormat), repeatX, repeatY, false);
  const roughnessMap = configureTileTexture(new THREE.DataTexture(roughData, size, size, THREE.RGBAFormat), repeatX, repeatY, false);

  const material = new THREE.MeshStandardMaterial({
    color: options.tint ? new THREE.Color(options.tint) : new THREE.Color('#ffffff'),
    map,
    normalMap,
    normalScale: new THREE.Vector2(0.85, 0.85),
    roughnessMap,
    roughness: 1.0,
    metalness: baseMetalness,
  });

  return { material, textures: [map, normalMap, roughnessMap] };
}

/**
 * One-shot procedural studio sky/key/rim PMREM environment map for crisp metallic IBL.
 */
export function createStudioEnvironment(renderer: THREE.WebGLRenderer): THREE.WebGLRenderTarget {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color('#132038');

  const keyPanel = new THREE.Mesh(
    new THREE.PlaneGeometry(14, 10),
    new THREE.MeshBasicMaterial({ color: '#fff4e0', side: THREE.DoubleSide })
  );
  keyPanel.position.set(10, 12, 8);
  keyPanel.lookAt(0, 0, 0);
  envScene.add(keyPanel);

  const skyPanel = new THREE.Mesh(
    new THREE.PlaneGeometry(18, 12),
    new THREE.MeshBasicMaterial({ color: '#38bdf8', side: THREE.DoubleSide })
  );
  skyPanel.position.set(0, 14, -4);
  skyPanel.lookAt(0, 0, 0);
  envScene.add(skyPanel);

  const rimPanel = new THREE.Mesh(
    new THREE.PlaneGeometry(12, 8),
    new THREE.MeshBasicMaterial({ color: '#a855f7', side: THREE.DoubleSide })
  );
  rimPanel.position.set(-12, 6, -10);
  rimPanel.lookAt(0, 0, 0);
  envScene.add(rimPanel);

  const rt = pmrem.fromScene(envScene, 0.04);
  keyPanel.geometry.dispose();
  (keyPanel.material as THREE.Material).dispose();
  skyPanel.geometry.dispose();
  (skyPanel.material as THREE.Material).dispose();
  rimPanel.geometry.dispose();
  (rimPanel.material as THREE.Material).dispose();
  pmrem.dispose();
  return rt;
}

/** Soft radial falloff alpha DataTexture for grounded contact blob shadows. */
export function createSoftShadowTexture(size = 64): THREE.DataTexture {
  const data = new Uint8Array(size * size * 4);
  const half = (size - 1) * 0.5;
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const dx = (x - half) / half;
      const dy = (y - half) / half;
      const r = Math.hypot(dx, dy);
      const falloff = clamp01(1 - r);
      const alpha = Math.round(falloff * falloff * 185);
      const p4 = (y * size + x) * 4;
      data[p4] = 4;
      data[p4 + 1] = 8;
      data[p4 + 2] = 20;
      data[p4 + 3] = alpha;
    }
  }
  const tex = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}
