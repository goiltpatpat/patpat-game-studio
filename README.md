# Patpat Game Studio

> **An evidence-driven, AI-native game development studio for Google Antigravity, Claude Code & OpenAI Codex.**  
> Tri-Host Native (`AGENTS.md` · `CLAUDE.md` · `.codex/agents/`) · Lean 8-specialist "Cabal" architecture · 20 composable lifecycle skills (incl. `/studio-deep-research`) · Default-FAIL deterministic QA · Built-in Game Feel, Procedural Audio, Streamer Mode, Resilient Save/Input/Thai i18n/Telemetry & Open World/MMORPG Architecture.

## Why Patpat Game Studio?

Most AI game-studio templates drown models in 40–50 overlapping persona prompts and hundreds of markdown checklists. Research from Anthropic (*Building Effective Agents*, *Harness Design for Long-Running Apps*), UC Berkeley (MAST multi-agent failure taxonomy), Chroma (*Context Rot*), and Pei et al. (EMNLP) shows that persona bloat degrades accuracy and triggers premature "it works!" claims.

**Patpat Game Studio** takes the opposite approach — combining elite indie studio craft (Supergiant Games, Valve Cabal, Vlambeer, *Celeste*, Stone Librande) with mechanical verification:

- **8 Deep Specialists, Zero Fluff:** Producer, Game Designer, Gameplay Engineer, Tech Artist, Audio & Juice Engineer, Level & Narrative Designer, QA & Playtest Engineer, and Cold-Context Evaluator.
- **20 On-Demand Skills:** Loaded progressively across all 3 hosts (`studio-start`, `studio-deep-research`, `studio-concept`, `studio-prototype`, `studio-vibe-swarm`, `studio-streamability`, `studio-large-scale-arch`, through `studio-polish-ship`).
- **Built-in Production Starter Kit (`templates/web-starter/`):** Ships with deterministic `mulberry32` PRNG, fixed-timestep `1/60s` loop (`visibilitychange`-safe), `window.game` Playwright test hook, layered **Juice Engine**, iOS-resilient **Procedural Web Audio SFX**, **Streamer Mode**, **Resilient Save & Migration (`save.ts`)**, **Unified KB/Gamepad/Touch Input (`input.ts`)**, **Thai/CJK `Intl.Segmenter` i18n (`i18n.ts`)**, **GDPR-Safe Playtest Telemetry (`telemetry.ts`)**, and a **200-seed Headless Monkey-Fuzzer (`fuzz.test.ts`)**.
- **Antigravity-Native Asset & 3D Pipeline:** Integrates Nano Banana (`image-generator`), Blender MCP/CLI, and a curated **CC0/OFL Asset Catalog** (`studio/assets-catalog.json`).
- **Cross-Platform Python Studio CLI (`tools/studio_cli.py`):** Zero external dependencies (Python 3 stdlib). Validates studio integrity, scaffolds new games, and enforces Default-FAIL milestone gates.

## Quick Start (Antigravity · Claude Code · OpenAI Codex)

1. **Sync & validate all 3 hosts (`.agents/` -> `.claude/` & `.codex/agents/`):**
   ```bash
   python3 tools/studio_cli.py sync-hosts
   python3 tools/studio_cli.py validate
   ```
2. **Scaffold your first game:**
   ```bash
   python3 tools/studio_cli.py init-game neon-drifter --engine web
   ```
3. **Open this repo in Antigravity, Claude Code, or OpenAI Codex:**
   - Type `/studio-concept <your game idea>` to author a One-Page Design with Feel Invariants & Kill Criteria.
   - Type `/studio-prototype` to build a playable greybox build and visually verify it at `1280x720`.
   - Type `/studio-next` anytime to see the single highest-ROI next step.

## Cross-Host Compatibility (Single Source of Truth = `.agents/`)

| Host | Entry File | Skills | 8 Cabal Subagents | Swarm / Parallel Surface |
| :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity** | `AGENTS.md` | `.agents/skills/` | `.agents/agents/*.md` | `/swarm`, `invoke_subagent`, `run_workflow` |
| **Claude Code** | `CLAUDE.md` | `.claude/skills/` *(synced)* | `.claude/agents/*.md` & `.claude/rules/` *(synced)* | Custom Subagents / Agent Teams |
| **OpenAI Codex** | `AGENTS.md` | `.agents/skills/` | `.codex/agents/*.toml` *(synced)* | Parallel Subagents / Worktrees |

## Supported Engine Tiers & Honest Readiness

| Tier | Engine / Stack | Primary Use | Readiness Today |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Turnkey)** | **Web 2D (TS + Vite + Canvas2D / Phaser / PixiJS)** | Rapid prototypes, 2D web & itch.io/Poki/CrazyGames | **Turnkey Starter Included** (`templates/web-starter/` with `sim.ts`, Vitest + 200-seed fuzz, Playwright E2E, Save/Input/Thai i18n/Telemetry) |
| **Tier 1 (Scaffold)** | **Godot 4.x (GDScript / C#)** | Cross-platform desktop, Steam Deck, 4P Co-op (`GodotSteam`) | **Architecture, Gates & CLI Scaffolding** (bring your `project.godot` + GUT/GdUnit4) |
| **Tier 2 (Scaffold)** | **Unity 6 (C# + `unity` CLI / `unity mcp`)** | Commercial 3D, mobile, console | **Architecture, Gates & CLI Scaffolding** (bring your Unity project + UTF) |
| **Tier 2 (AAA / Large Scale)** | **Unreal Engine 5 (C++ / Blueprints)** | Open World (World Partition/HLOD) & MMORPG | **Architecture, Gates & CLI Scaffolding** (`/studio-large-scale-arch`; bring your `.uproject`) |

## Milestone Gates

Every game advances through 6 strict gates enforced by `tools/studio_cli.py gate-check`:
1. **Concept** — Stone Librande One-Page Design + Core Loop + Feel Invariants + Kill Criteria.
2. **Prototype** — Playable greybox core loop verified in browser/engine before any final art.
3. **Vertical Slice** — One ship-quality end-to-end slice proving art, audio, juice, UI, and pipeline.
4. **Alpha (Feature Freeze)** — Playable start-to-finish; zero new mechanics without Zero-Sum cut.
5. **Beta (Content Lock)** — All content/audio/localization integrated; 100% QA, balance & perf focus.
6. **Gold (Ship)** — Zero P0/P1 bugs, Accessibility Basic Tier passed, platform certification checklist green.
