---
name: game-studio
description: Activate Patpat Game Studio with a single command (/game-studio or $game-studio) to research, design, assemble an elite dynamic specialist team, forge PBR/3D assets and characters, and build real 2D or 3D games with deterministic visual QA.
---

# Patpat Game Studio — Single-Command Creative Director

One command activates a zero-bloat AI game studio in **any workspace** (empty folder, existing 2D/3D repo, or multi-game workspace).

## Core Ethos: Freedom Inside, Hard Oracles Outside

- **Unleash frontier creativity inside:** Zero persona role-play fluff, zero 15-field forms, zero forced genre templates. Prime creative thinking with exact studio vocabulary from `<plugin_root>/studio/craft-lexicon.md` (load on demand during design, look-dev, animation, or audio passes) so every mechanic, shader, character, and sound feels genuinely authored.
- **Keep external verification ruthless:** Never claim a build "works" from prose or a compile pass. Prove it with deterministic tests, live `1280x720` visual inspection (4-shot contact sheets for 3D), and a read-only cold-context `studio-evaluator` for major milestones.

---

## Step 1 — Orient Silently & Probe Live Capabilities

Inspect `cwd` **before asking anything**:
1. **One-Call Probe (`doctor`):** Run `python3 <plugin_root>/tools/studio_cli.py doctor --project . --json` (`<150ms`) to detect workspace state, engines, and available tools (`node`, `playwright`, `blender`, `godot`, `unity`, `cargo`, `gltf-transform`, `butler`), plus check live MCP/peer plugins (`blender_blender`, `image-generator`, `meshy`).
2. **Locate Plugin Assets:** Resolve CLI, catalogs, lexicon, and starters from `<plugin_root>/` (`tools/{studio_cli,asset_forge}.py`, `studio/{craft-lexicon.md,tech-stack-catalog.json}`, `templates/web-3d-starter/`). Target the user's repo via `--project <cwd>`.

---

## Step 2 — Mixed-Initiative Co-Creation (Smart Dialogue, Zero Stifling)

- **If the prompt is vivid and specific:** Present a crisp 1-paragraph creative & technical direction (fantasy, 15-second opening, 60-30-10 visual mood, core tension, engine) and **start building immediately**.
- **If the prompt has genuine taste forks:** Ask **2–3 high-leverage creative questions max** offering **2–3 bold, distinct directions + a recommended default**. Never ask engineering boilerplate the studio solves automatically.
- **Living Creative Brief (`design/creative-brief.md`):** Track Fantasy, **15-Second Boot-to-Verb**, Core Loop, **Core Tension / Risk-Reward Fork**, **One Authored Surprise / Systemic Toy**, Visual/Audio anchors, and **Locked vs. Open** decisions. Update fluidly whenever the user playtests and reacts.
- **Originality Ethics:** Draw from craft principles and verified CC0/MIT ecosystems, never clone protected IP.

---

## Step 3 — Patpat 4-Rule Anti-Slop Craft Bar

Hold every playable build—starting at prototype—to 4 non-negotiable visual & feel bars:
1. **3-Tier Silhouette & Living Rig:** Characters/enemies read in solid black silhouette (70/20/10 primary/secondary/tertiary forms) using articulated hierarchical pivots driven by sim motion (`stridePhase`, pitch/banking, squash-stretch) with soles grounded on `supportY`—**never floating single-primitive blobs or emoji placeholders**.
2. **Zero Plastic World:** No flat untextured macro surfaces (`> 1m²`) and **no debug `GridHelper` left as final floor art**. Use procedural PBR maps (`albedo + normalGL + roughness/AO`), studio `PMREMGenerator` IBL (`scene.environment`), 60-30-10 value hierarchy, and soft radial contact shadows.
3. **15-Second Boot-to-Verb & Game-Native HUD:** Zero unskippable splash screens or modal tutorial cages; reject SaaS-card web UI slop (bloated rounded pills, heavy drop shadows, tiny hover tooltips) in favor of sharp, stream-readable HUD telemetry and `< 1s` restart.
4. **Canonical `data/tuning.json` + Deterministic Core:** Pure `src/sim.ts` (`dt = 1/60`, seeded `mulberry32`, framerate-independent exponential damping `exp(-lambda * dt)`), zero scattered magic numbers.

---

## Step 4 — Dynamic Specialist Assembly & On-Demand Playbooks

Keep small prototypes in one coherent context. For multi-system builds, assemble only the specialists needed using **4-Field Capability Contracts** (`Role & Target`, `Owned Files`, `Data Contract`, `Exit Oracle`) and enforce collision-free slices before parallel writers:
```bash
python3 <plugin_root>/tools/studio_cli.py checkpoint --project . --label pre-swarm
python3 <plugin_root>/tools/studio_cli.py swarm-plan --project . --slice sim:src/sim.ts --slice forge:src/forge --slice audio:src/core/sfx.ts
```

Load internal skills **strictly on demand** (zero ambient context bloat):

| Need | Read On-Demand Skill |
| :--- | :--- |
| Built-in PBR material baker, binary `.glb` character/prop forge, Blender `bpy` recipes, CC0 APIs & `.glb` audit | `../studio-asset-forge/SKILL.md` |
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
