---
name: studio-visual-qa
description: Default-FAIL verification: deterministic sim + 200-seed/3D-tunneling fuzz + headless balance gym, Playwright 1280x720 4-Shot 3D Contact Sheet, 2-frame motion shimmer & z-fighting check, and renderer/texture/heap budgets.
disable-model-invocation: true
---

# Studio Visual QA — Default-FAIL Verification & 3D Run-and-Observe

A build pass is **never** proof a game plays or looks right. Every criterion starts `failing` in `verification-manifest.json` and flips to `passing` only with exit-code `0` checks plus visually inspected screenshots.

## Layer 1 — Headless Deterministic Simulation, Tunneling Fuzz & Balance Gym

1. **Determinism & Reset Replay:** Same seed + input stream (and post-hitstop `reset(seed)`) must produce bit-identical state hashes.
2. **200-Seed Invariant & 3D Tunneling Fuzzer (`tests/fuzz.test.ts`):** Hammer random/adversarial inputs across 200+ seeds asserting zero `NaN`/`Infinity`, zero arena/floor tunneling, accurate `supportY` grounding on platforms, and zero soft-locks.
3. **Headless Balance Gym (Roguelike / Economy / Escalation Games):** Run 100–200 fast headless seeded bot runs verifying non-flat difficulty escalation and fair win/fail pacing before manual feel tuning.

## Layer 2 — Playwright `1280x720` Run-and-Observe (Production-Bundle First)

Prefer inspecting the freshly built production bundle (`npm run build && npx vite preview`) at `/?manual=1&scene=play&seed=1337` so stale dev-server HMR caches (especially on WSL/NTFS) never mask edits. Use Vulkan/EGL GPU when available or deterministic SwiftShader (`--use-gl=angle --use-angle=swiftshader`) in CI.

### Mandatory 4-Shot 3D Diagnostic Contact Sheet
Drive `window.game.camera.setPreset(...)` into `<project>/qa/evidence/`:
1. **`hero.png`** — Live gameplay camera (framing, silhouette contrast, game-native HUD legibility).
2. **`orbit_3q.png`** — Elevated 3/4 orbit (60-30-10 depth hierarchy, shadows, scale, contact grounding).
3. **`top_down.png`** — Overhead view (arena readability, sightlines, nav clearance).
4. **`closeup.png`** — Hero/prop close-up (articulated rig, PBR normal/roughness breakup, zero clipping/floating).

### Solving 3D Blind Spots (Z-Fighting, Motion Shimmer & Anti-Plastic Budgets)
- **Micro-Jitter Z-Fighting & Camera-Pan Shimmer Check:** Nudge camera `0.002` units (`window.game.camera.nudge(0.002, 0.002, 0)`) and pan across textured floors to detect z-fighting flicker or sub-pixel procedural shader shimmer/crawling.
- **Hard Mechanical Budgets (`window.game.rendererInfo()` + CDP):**
  - Zero `console.error`, `pageerror`, or WebGL shader compile errors.
  - Draw calls `< 100`, `textures >= 4` (blocks untextured flat-plastic regressions), `triangles > 600`, and CDP `JSHeapUsedSize < 150 MB`.
  - Pairwise distinct screenshot buffers across all 4 camera presets.

### 5-Point Visual Craft Critique (`read_file` on Every Shot)
1. **Silhouette & Negative-Space Separation:** Instant figure-ground separation (`>= 20–30%` luminance delta); idle weapons/shields must project into clean negative space—never occluding eyes/expressions or disappearing inside the torso silhouette. Zero raw floating primitive blobs.
2. **PBR & Lighting:** Real texture/normal/roughness breakup + IBL reflections + directional shadows; **auto-FAIL debug `GridHelper` as floor art**.
3. **Contact Grounding:** Soft blob shadow anchored directly on `supportY` (floor *and* elevated platforms).
4. **Geometry & Motion Clarity:** Zero clipping, stretched UVs, z-fighting, or sub-pixel texture crawl.
5. **Anti-AI-UI-Slop HUD & Callout Spacing:** Sharp game-native plates legible at 50% downscale; stagger multi-hit damage numbers (`>= 1.2×` font height) and place dark contrast backing behind bright-sky callouts; zero SaaS-card clutter or overlapping text.
