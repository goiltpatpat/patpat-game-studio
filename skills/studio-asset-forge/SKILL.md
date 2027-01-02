---
name: studio-asset-forge
description: Patpat's built-in 3-Tier Asset, PBR Material & Character Creation Engine: zero-dependency toroidal seamless PBR + ORM baker, binary glTF 2.0 (.glb) articulated character/prop generator, Blender bpy furnace, runtime Three.js src/forge/, CC0 APIs, and .glb budget auditing.
disable-model-invocation: true
---

# Studio Asset Forge — Built-In PBR, Character & 3D Asset Engine

Patpat Game Studio ships its own **deterministic, zero-dependency Asset, PBR Material & Character Forge** so agents create real, textured, articulated 3D craft even offline with zero GPU—and scale seamlessly into Blender MCP or AI 3D synthesis when available.

## The 3-Tier Patpat Forge Ladder

### Tier 0 — In-Engine Runtime Forge (`templates/web-3d-starter/src/forge/`)
Zero external assets, byte-identical across OS/SwiftShader, `< 35` draw calls:
- **`src/forge/noise.ts` & `src/forge/pbr.ts`:** Toroidal seamless `Uint8Array -> THREE.DataTexture` PBR baker (`albedo` sRGB calibrated to `40–235`, OpenGL `+Y` Scharr `normalMap`, cavity-modulated `roughnessMap`) + one-shot `PMREMGenerator` studio/sky/rim IBL (`scene.environment`) + soft radial contact shadow texture.
- **`src/forge/character.ts`:** Articulated stylized runner rig grounded strictly at `y = 0` (`hips -> torso/pack/scarf -> head/visor/crest + L/R arms + L/R legs/boots`), driven deterministically by `sim.ts` (`stridePhase` gait, pelvic bob, arm counter-swing, velocity pitch/banking, jump tuck, dash flare, volume-preserving squash `1/sqrt(s)`).
- **`src/forge/props.ts` & `index.ts`:** Weathered PBR deck (zero `GridHelper`), beveled platforms, corner landmark pylons, faceted shards, hazard sentinels, instanced motes, and `DisposableRegistry` preventing GPU leaks.

### Tier 1 — Offline CLI Forge (`tools/asset_forge.py` or `studio_cli.py forge`)
Works in any workspace (`--project .`) with Python 3.11+ stdlib:
```bash
# 1. Bake 100% seamless tileable PBR pack (albedo, normalGL, roughness, ao, metalness, packed ORM, height, 2x2 preview.png)
python3 <plugin_root>/tools/studio_cli.py forge pbr --project . \
  --material <stone-bricks|brushed-metal|tech-deck|stylized-grass|sandstone|crystal-facet> \
  --size 512 --seed 1337 --out assets/textures/stone --register

# 2. Generate spec-compliant binary glTF 2.0 (.glb) articulated character (with baked Idle/Run/Jump clips!) or prop
python3 <plugin_root>/tools/studio_cli.py forge mesh --project . \
  --archetype <stylized-biped|hero-bot|armored-knight|chamfer-platform|crystal-shard|beacon-sentinel|pine-tree|crate> \
  --seed 1337 --out assets/models/hero.glb --register

# 3. Generate transparent RGBA 2D chibi/creature sprite sheet + automated Silhouette Audit + atlas.json
python3 <plugin_root>/tools/studio_cli.py forge sprite --project . \
  --archetype <chibi-knight|chibi-mage|chibi-ranger|moss-slime> \
  --palette <autumn|forest|starlight|ember> --frame-size 64 --seed 1337 --out public/sprites/hero --register

# 4. Synthesize offline 16-bit 44.1kHz PCM .wav SFX (write to public/audio so Vite bundles & sfx.ts auto-loads!)
python3 <plugin_root>/tools/studio_cli.py forge sfx --project . \
  --preset <jump|dash|land|pickup|hit|explosion|ui-confirm|footstep|all> \
  --seed 1337 --variants 1 --out public/audio --register

# 5. Emit isolated parametric Blender bpy recipe (optionally run headless with --run when `blender` is installed)
python3 <plugin_root>/tools/studio_cli.py forge bpy --project . \
  --archetype hero-bot --seed 1337 --out scripts/bpy/hero.py --glb assets/models/hero.glb

# 6. Zero-dependency binary .glb integrity, animation & triangle budget audit (fail-closed)
python3 <plugin_root>/tools/studio_cli.py forge inspect assets/models/hero.glb --max-tris 15000
```
- **Visual QA on Forged Assets:** Always inspect `preview.png` (PBR 2×2) or `sheet.png` + `silhouette.png` (2D sprites) via `read_file` to verify clean tiling, normal relief, and negative-space silhouette readability.

### Tier 2 — Production Look-Dev, CC0 APIs & External Ecosystem
Consult `<plugin_root>/studio/tech-stack-catalog.json` & `assets-catalog.json`:
- **Procedural Node PBR & TSL:** `RodZill4/material-maker` (MIT headless `.ptex` CLI) or `boytchev/tsl-textures` (MIT zero-VRAM Three.js TSL materials).
- **Watertight CSG & Modular World:** `elalish/manifold` (`manifold-3d`, Apache-2.0), `gkjohnson/three-bvh-csg` (MIT), `dgreenheck/ez-tree` (MIT trees), `dgreenheck/tidewater` (MIT stylized water), `agargaro/instanced-mesh` (MIT 100k foliage), `Alchemist0823/three.quarks` / `wass08/wawa-vfx` (MIT VFX).
- **Advanced Character Rigging & Locomotion:** `pixiv/three-vrm` (`VRMSpringBoneManager` + `.vrma`), `THREE.CCDIKSolver`, `VAST-AI-Research/UniRig` (MIT auto-rig), `WebAR-rocks/threeZboingZboing` (MIT spring bones), `makehumancommunity/mpfb2` (Blender authoring tool ONLY — CC0 core assets, never vendor GPL code).
- **Live CC0 REST APIs:** `https://api.polyhaven.com` (PBR/HDRI/glTF) and `https://ambientCG.com/api/v2/full_json` (PBR packs). Always log provenance in `asset-manifest.json`.
