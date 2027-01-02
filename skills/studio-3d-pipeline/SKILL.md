---
name: studio-3d-pipeline
description: Elite 3D WebGPU/Three.js/TSL look-dev, closed-loop VIGA/BlenderGym inverse-graphics modeling, 4-stage AI 3D asset furnace, shader anti-shimmer rules, and commercial license firewall.
disable-model-invocation: true
---

# Studio 3D Pipeline — Closed-Loop 3D Craft & Look-Dev

Read `<plugin_root>/studio/craft-lexicon.md` (Sections 2–4) for exact lighting/material/character vocabulary and `<plugin_root>/studio/tech-stack-catalog.json` for verified MIT/Apache-2.0 libraries. For built-in offline PBR/GLB forging, load `../studio-asset-forge/SKILL.md`.

## 1. Web 3D & Shader Architecture

- **Primary Stack & Custom-Engine Freedom:** Default to `mrdoob/three.js` (`WebGPURenderer` + **TSL `NodeMaterial`**) and `boytchev/tsl-textures` (MIT) for zero-VRAM procedural PBR. Frontier models (Grok 5, Gemini, Claude, Codex) are equally free to write **bespoke raw WebGPU/WGSL/WebGL2 engines**, instanced geometry compilers, or **structured-data world synthesizers** (GeoJSON/DEM heightmaps/blueprints -> playable 3D worlds) whenever bypassing wrappers yields superior visual density or frame pacing.
- **Anti-Shimmer & Material Calibration Rules:**
  - Calibrate dielectric albedo to `sRGB 40–235` (never `#000000` / `#FFFFFF`), modulate roughness `±0.08–0.20` with toroidal noise, pack glTF maps as **ORM (`R=AO, G=Roughness, B=Metalness`)** + **OpenGL `+Y` Normal**.
  - Always attach `PMREMGenerator` IBL (`scene.environment`) + ACES/AgX Filmic tonemapping so metals and bevels never render as dead plastic.
  - Prevent **motion shimmer** during camera pans: enforce mip-safe pattern footprints, linear-mipmap filtering, and geometric specular AA on high-frequency normals.
  - Use `pmndrs/gltfjsx --types` on `.glb` assets so agents never hallucinate mesh or bone names.

## 2. Closed-Loop Inverse-Graphics (`VIGA` / `BlenderGym`)

Treat 3D modeling, lighting, and shaders as an iterative visual loop:
1. **Write:** Author procedural geometry/materials (`blender_blender` MCP, isolated `blender --background --python` scripts with `BEVEL` + `WEIGHTED_NORMAL`, or Three.js TSL).
2. **Render 4 Angles:** Capture `hero`, `orbit_3q`, `top_down`, and `closeup` (`render_viewport_to_path` / Playwright 4-shot rig).
3. **Audit (`read_file`):** Verify 60-30-10 value hierarchy, `>= 20–30%` figure-ground luminance separation, grounded contact shadows (zero floating meshes), and clean bevel specular highlights.
4. **Revise & Export:** Patch exact parameters until clean, then run `donmccurdy/glTF-Transform` (`dedup -> prune -> meshopt` + optional KTX2) and `studio_cli.py forge inspect <file.glb>`.

## 3. 4-Stage AI 3D Synthesis Furnace (Optional Tier 2)

1. **Concept:** `image-generator` (Nano Banana) clean-background orthographic sheet (A/T-pose for characters).
2. **Synthesis:** `microsoft/TRELLIS.2` (MIT, 24GB GPU), `wgsxm/PartCrafter` (MIT articulated multi-part), `stepfun-ai/Step1X-3D` (Apache-2.0), or hosted Meshy/Tripo/Rodin APIs.
3. **Blender + `glTF-Transform` Furnace:** Enforce meters scale, `+Y` up / `-Z` forward, ground pivot `(0,0,0)`, decimate to budget, pack ORM, compress with `meshoptimizer` (safe for skinned meshes).
4. **Auto-Rigging:** `VAST-AI-Research/UniRig` (MIT) -> retarget Mixamo/BVH clips -> verify with `forge inspect` -> log in `asset-manifest.json`.

## 4. Commercial License Firewall (Strict)

- **SAFE Authoring Tools (GPL tool != GPL output):** Blender, isolated `bpy` scripts, `makehumancommunity/mpfb2` (CC0 core assets; audit 3rd-party clothing; never vendor GPL code), TrenchBroom, Tiled, `ahujasid/mcp-for-blender`.
- **BLOCKED / RESTRICTED in Commercial Runtime:**
  - `patriciogonzalezvivo/lygia` (Prosperity/Patron — use Three.js TSL / `tsl-textures` instead).
  - `tidalcycles/strudel` (AGPL-3.0 — offline stem ideation ONLY).
  - `PabloMesquida/three-procedural-locomotion` bundled demo meshes (MIT code safe; demo models non-commercial).
  - `Tencent-Hunyuan/Hunyuan3D-2.1` & `Stability-AI/stable-point-aware-3d` (custom community licenses — require legal sign-off).
  - `princeton-vl/infinigen` (`infinigen_gpl` module excluded strictly).
