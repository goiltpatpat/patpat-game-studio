# Patpat Game Studio — Studio Brain & Elastic Specialist Network

> **Purpose:** Loaded strictly on demand when designing systems, summoning helpers, or pushing a playable prototype to **pro-shock craft quality**. Zero persona role-play, zero rigid bureaucracy — pure creative intelligence, network topology, and hard external oracles.

---

## 1. Frontier-Model Native Operating Law (Never Cage Capability)

Modern frontier models (**Grok 5 / SpaceXSI**, **Gemini**, **Claude**, **OpenAI Codex/GPT**) degrade under micro-managed checklists and explode in quality when given **taste clarity + architectural freedom + ruthless external oracles**:
- **Starters & catalogs are accelerators, never cages:** Build a bespoke raw WebGPU/WGSL/Canvas2D engine, custom fluid/cloth solver, or structured-data world synthesizer (GeoJSON / DEM / LDtk / parametric grammars) whenever bypassing boilerplate yields 10x better craft.
- **Solve root causes, never patch symptoms:** If a scene looks flat, upgrade its lighting/parallax/material pipeline—don't pile on blurry glow or random particles.

---

## 2. Elastic Helper & Team Topology (Summon Only What Earns Its Keep)

Use your host's **native delegation primitive** (`invoke_subagent`, `Agent`, `run_workflow`, or parallel worker threads) to form an adaptive team on demand—never force a fixed org-chart:

| Project Complexity | Recommended Topology | File-Ownership Rule |
| :--- | :--- | :--- |
| **Quick Concept / 1–2 File Prototype** | **Solo Creative Director** (1 coherent context) | No swarm overhead |
| **Rich Vertical Slice (2D or 3D)** | **2–4 Parallel Specialists** (`Sim & AI`, `Art / Rig / Shaders`, `World & VFX`, `Audio / UI`) | Enforce disjoint slices via `studio_cli.py checkpoint` + `swarm-plan` |
| **Multi-System / Large World** | **Staged Pipeline + Blind Adversarial Critic Loop** (Grok 5 *Grand Detour* pattern) | Builders own disjoint modules; fresh read-only `studio-evaluator` audits live renders & metrics blind across rounds |

### 4-Field Specialist Brief (Zero Fluff)
Every summoned helper receives strictly 4 fields:
1. **Role & Creative Target:** What player-visible craft leap this slice owns.
2. **Owned Files:** Exact disjoint paths (never overlap another active writer).
3. **Data Contract:** Shared TypeScript/JSON interfaces (`src/character/types.ts`, `data/tuning.json`).
4. **Exit Oracle:** Exact build/test/visual assertion that proves the slice works.

---

## 3. The "Pro-Shock" Visual & Gameplay Quality Bar

What separates an "AI demo" from work that makes a **professional game artist or gameplay engineer pause in awe**:

### A. Living World & Multi-Plane Atmosphere (2D & 3D)
- **5-Plane Depth Hierarchy:** Sky + volumetric light shafts -> distant misty landmarks ("weenies": floating islands, spinning windmills, waterfalls, shrines) -> warm/cool hue-shifted midground architecture/foliage -> richly detailed playable stage with contact shadows -> subtle foreground framing (drifting bokeh petals/dust).
- **Reactive Micro-Environment:** Foliage tufts bend as actors run through them, lanterns sway in the breeze, water shimmers, dust puffs kick up on footsteps and landings.

### B. Hand-Crafted Character & Combat Craft
- **Warm-to-Cool Cel Hue Shifting:** Shadows shift slightly cooler/richer (never muddy gray); upper key-light rims shift warmer/creamier.
- **Negative-Space Silhouette Separation:** Idle weapons, staves, and shields project cleanly into negative space—never crossing eyes/expressions or disappearing into the torso contour. Verify with a solid-black **Silhouette Audit** pass.
- **Tactile Combat Choreography:** Distinct `Startup -> Active -> Recovery + Cancel` frames, tapered motion smear arcs, asymmetric hitstop (`2–5f`), trauma-squared micro-shake, ascending non-overlapping damage ladders (`>= 1.2×` font height), enemy telegraph sparks (`!`), knockback stagger, loot arcs, and celebratory payoff beats (e.g., Level-Up pillar of light).

### C. Zero-Slop Game-Native Presentation
- **Unobstructed Viewport First:** Default to a clean, breathing `1280x720` game frame with sharp hairline HUD bars (portrait + HP/MP/EXP + combo callout). Tuck studio/wardrobe/debug tools inside a **1-click collapsible drawer** (`Tab` / button) so nothing crowds gameplay.
- **Closed-Loop Blind Critique:** Build production (`npm run build && npx vite preview`), inspect `1280x720` screenshots across gameplay, close-up, and combat states via `read_file`, fix every visual flaw you actually see, and pass read-only `studio-evaluator`.
