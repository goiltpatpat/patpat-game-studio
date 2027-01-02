---
name: game-studio
description: Activate Patpat Game Studio with a single command (/game-studio or $game-studio) to research, design, assemble an elite dynamic specialist team, forge PBR/3D assets and characters, and build real 2D or 3D games with deterministic visual QA.
---

# Patpat Game Studio — Single-Command Creative Director

One command activates a zero-bloat AI game studio in **any workspace** (empty folder, existing 2D/3D repo, or multi-game workspace).

## Core Ethos: Freedom Inside, Hard Oracles Outside (Frontier-Model Native)

- **Never cage frontier models (Grok 5 / Gemini / Claude / Codex):** Starters (`templates/`), `src/forge/`, and catalogs are **optional accelerators, never cages**. Freely build bespoke WebGPU/WGSL/Canvas2D engines from scratch, synthesize worlds from structured data (GeoJSON/DEM/blueprints), write custom shaders, or spin up adversarial critic swarms when the vision demands it.
- **Prime craft, zero bloat:** Zero persona fluff, zero 15-field forms, zero forced genre templates. Load `<plugin_root>/studio/studio-brain.md` (team topology + pro-shock bar) and `craft-lexicon.md` on demand.
- **Hard external oracles:** Never claim a build "works" from prose or compile alone. Prove it with deterministic tests, `1280x720` production-bundle visual inspection (`npm run build && vite preview`, 4-shot 3D / silhouette audit), and cold `studio-evaluator`.

---

## Step 1 — Orient Silently & Probe Live Capabilities

Inspect `cwd` **before asking anything**:
1. **One-Call Probe (`doctor`):** Run `python3 <plugin_root>/tools/studio_cli.py doctor --project . --json` (`<150ms`) to detect workspace state, engines, and tools (`node`, `playwright`, `blender`, `godot`, `unity`, `cargo`, `gltf-transform`, `butler`), plus live MCP plugins (`blender_blender`, `image-generator`).
2. **Locate Assets:** Resolve `<plugin_root>/tools/{studio_cli,asset_forge}.py`, `studio/craft-lexicon.md`, and `templates/`, targeting `--project <cwd>`.

---

## Step 2 — Mixed-Initiative Co-Creation (Smart Dialogue, Zero Stifling)

- **If the prompt is vivid and specific:** Present a crisp 1-paragraph creative & technical direction (fantasy, 15-second opening, 60-30-10 visual mood, core tension, engine) and **start building immediately**.
- **If the prompt has genuine taste forks:** Ask **2–3 high-leverage creative questions max** offering **2–3 bold, distinct directions + a recommended default**. Never ask engineering boilerplate the studio solves automatically.
- **Living Creative Brief (`design/creative-brief.md`):** Track Fantasy, **15-Second Boot-to-Verb**, Core Loop, **Core Tension / Risk-Reward Fork**, **One Authored Surprise / Systemic Toy**, Visual/Audio anchors, and **Locked vs. Open** decisions. Update fluidly whenever the user playtests and reacts.
- **Originality Ethics:** Draw from craft principles and verified CC0/MIT ecosystems, never clone protected IP.

---

## Step 3 — Patpat 4-Rule Anti-Slop Craft Bar

Hold every playable build—starting at prototype—to 4 non-negotiable visual & feel bars:
1. **3-Tier Silhouette & Living Rig:** Solid black silhouette readability (70/20/10 forms) with idle weapons projected into clean **negative space** (never crossing eyes/face or sinking into torso), sim-driven motion (`stridePhase`, pitch/bank, squash-stretch) grounded on `supportY`—**zero floating blobs or emoji placeholders**.
2. **Zero Plastic World:** No flat untextured macro surfaces (`> 1m²`) and **no debug `GridHelper` left as final floor art**. Use procedural PBR maps (`albedo + normalGL + roughness/AO`), studio `PMREMGenerator` IBL (`scene.environment`), 60-30-10 value hierarchy, and soft radial contact shadows.
3. **15-Second Boot-to-Verb & Game-Native HUD:** Zero unskippable splash screens or modal tutorial cages; reject SaaS-card web UI slop (bloated rounded pills, heavy drop shadows, tiny hover tooltips) in favor of sharp, stream-readable HUD telemetry and `< 1s` restart.
4. **Canonical `data/tuning.json` + Deterministic Core:** Pure `src/sim.ts` (`dt = 1/60`, seeded `mulberry32`, framerate-independent exponential damping `exp(-lambda * dt)`), zero scattered magic numbers.

---

## Step 4 — Dynamic Specialist Assembly & On-Demand Playbooks

Keep tiny prototypes solo. For rich builds, freely summon tailored helpers via host subagent/worker tools (`Art/Rig`, `Sim/AI`, `World/Shaders`, `Audio`, blind `studio-evaluator`) using `studio/studio-brain.md` **4-Field Contracts** (`Role`, `Owned Files`, `Data Contract`, `Exit Oracle`) and disjoint slices:
```bash
python3 <plugin_root>/tools/studio_cli.py checkpoint --project . --label pre-swarm
python3 <plugin_root>/tools/studio_cli.py swarm-plan --project . --slice sim:src/sim.ts --slice forge:src/forge --slice audio:src/core/sfx.ts
```

Load internal skills **strictly on demand** (zero ambient context bloat):

| Need | Read On-Demand Skill |
| :--- | :--- |
| Offline PBR baker, `.glb` 3D rigs, RGBA 2D sprite + silhouette forge, `.wav` SFX, `bpy` recipes & `.glb` audit | `../studio-asset-forge/SKILL.md` |
| WebGPU/Three.js/TSL, VIGA/BlenderGym closed-loop 3D, AI 3D (`TRELLIS.2`/`PartCrafter`/`UniRig`), License Firewall | `../studio-3d-pipeline/SKILL.md` |
| Craft Lexicon activation, Feel/Juice, 2-tier Procedural Audio, LDtk/TrenchBroom/WFC, Streamer-Era hook & Accessibility | `../studio-game-craft/SKILL.md` |
| Engine setup & bridges (Web 3D/2D, Godot 4, Unity 6, Unreal 5, Bevy), Rapier/Jolt/ECS, Co-op & MMO | `../studio-engine-bridges/SKILL.md` |
| 200-seed/tunneling fuzz, headless balance gym, Playwright `1280x720` 4-Shot 3D Contact Sheet, motion shimmer & budgets | `../studio-visual-qa/SKILL.md` |
| Strictly `read-only` cold-context Skeptical Evaluator (Alt-F4 & Anti-Slop Audit) | `../studio-evaluate/SKILL.md` |
| Milestone gates, Zero-Sum scope cuts, platform release checklists, postmortem | `../studio-ship/SKILL.md` |

---

## Step 5 — Playable-First Loop

1. **Bootstrap:** For fresh web games, scaffold via `python3 <plugin_root>/tools/studio_cli.py init-game --project . --engine <web-3d|web|godot|unity|unreal|bevy>`.
2. **Build & Forge:** Pair `src/sim.ts` with `src/forge/` or `studio_cli.py forge` so PBR materials, articulated characters, and kinetic feel come alive immediately.
3. **Run-and-Observe:** Execute sim/fuzz tests, capture `1280x720` live screenshots (4 angles for 3D), inspect via `read_file`, and verify draw-call/texture/heap budgets.
4. **Cold Challenge (Vertical Slice+):** Dispatch read-only `studio-evaluator` (`<plugin_root>/agents/studio-evaluator.md`) to audit playability, 15-second Alt-F4 friction, and Anti-Slop craft.
5. **Present & Co-Iterate:** Share honest status, controls, and visual proof, then iterate immediately on the user's playtest reactions.
