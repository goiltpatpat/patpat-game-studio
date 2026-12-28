# Patpat Game Studio — Master Studio Contract

Welcome to **Patpat Game Studio**, an evidence-driven, AI-native game development studio engineered for Google Antigravity.

## Studio Philosophy (Non-Negotiable Invariants)

1. **Elastic Cabal Over Role-Play Bloat:** 8 permanent Core specialist roles (Supergiant / Valve Cabal model) + **unlimited Lead-spawned dynamic specialists** (ephemeral or promoted via `studio_cli.py add-agent`) + 20 on-demand composable skills. Zero persona fluff; every handoff uses typed manifests or disjoint-file contracts.
2. **Playable-First, Greybox-First:** Prove the core 30-second loop in greybox before investing in final art or audio. Every playable figure is drawn deliberately — **no emoji placeholder art**.
3. **Default-FAIL Deterministic Verification:** Features, levels, and milestones default to `failing` in `verification-manifest.json`. Prose claims never flip status — only executable checks (exit code `0`) plus retained visual proof flip status to `passing`.
4. **Run-and-Observe Visual Proof:** A build check is not a run. Every player-observable change must be launched at `1280x720`, captured as a screenshot in `production/qa/evidence/<game>/<slug>.png`, and inspected visually via `read_file`.
5. **Deterministic Core Simulation:** Decouple simulation (`dt = 1/60`, seeded `mulberry32` PRNG) from rendering, and expose `window.game` (`?manual=1&scene=<name>&seed=<n>`, `press`, `hold`, `step`, `events`) so both Vitest and Playwright drive gameplay deterministically.
6. **Engineered Game Feel & Accessibility:** Hit `<= 100ms` input continuity, include intent forgiveness (coyote time `0.1s`, input buffer `0.1s`), layer proportional juice (hitstop, damped screenshake, pitch-randomized SFX), and ship with accessibility defaults (shake toggle, color+shape redundancy, independent audio sliders, remappable controls).
7. **Hard Milestone Gates & Zero-Sum Scope:** Respect `Concept -> Prototype -> Vertical Slice -> Alpha (Feature Freeze) -> Beta (Content Lock) -> Gold`. After Vertical Slice, adding a feature requires cutting equal weight.

## Studio Layout

```text
/
├── AGENTS.md                   # Master studio contract (auto-discovered by Antigravity)
├── studio.yaml                 # Single source of truth for studio engine & rigor defaults
├── .agents/
│   ├── agents/                 # 8 Deep Specialist Cabal roles
│   ├── skills/                 # 20 On-Demand Composable Lifecycle Skills
│   └── rules/                  # 8 Always-on & scoped craft/engineering rules
├── studio/
│   ├── assets-catalog.json     # Verified CC0/OFL asset & procedural audio catalog
│   ├── schemas/                # JSON Schemas for state, verification, and assets
│   └── templates/              # One-Page Design, Art Bible, Accessibility & Release checklists
├── templates/
│   └── web-starter/            # Production TS+Vite starter (RNG, Loop, Hook, Juice, SFX, Playwright)
├── tools/
│   └── studio_cli.py           # Cross-platform Python 3 stdlib studio CLI & gate validator
├── games/                      # Active game projects (scaffolded via studio_cli.py)
├── prototypes/                 # Rapid throwaway greybox toys
└── production/
    └── qa/evidence/            # Retained Run-and-Observe screenshots & QA receipts
```

## Primary Commands (Skills & CLI)

- `/studio-start` — Initialize studio settings or start a new game project.
- `/studio-deep-research` — Run multi-track creative & technical deep research (mechanics, worldbuilding, aesthetics, feasibility) to spark original IP before concepting.
- `/studio-concept` — Author a Stone Librande One-Page Design with core loop, feel invariants & kill criteria.
- `/studio-prototype` — Build a greybox playable-first prototype with `window.game` hook and instant visual QA.
- `/studio-grow` — Promote a winning prototype into a structured Web (Phaser/PixiJS/Three.js), Godot 4, or Unity 6 project.
- `/studio-vertical-slice` — Build one ship-quality end-to-end slice proving full pipeline & quality bar.
- `/studio-juice` — Engineer & tune the layered Juice Stack (hitstop, damped screenshake, forgiveness, procedural SFX).
- `/studio-streamability` — Apply the xQc Filter, Clip-Engineering, Streamer Mode, OBS/9:16 safe zones, shareable seeds & creator-first GTM.
- `/studio-vibe-swarm` — Run multimodal video/motion prompting, 15-min disposable toy loops, disjoint-file swarming (`swarm-plan` + `checkpoint`), and fresh-context handoffs.
- `/studio-large-scale-arch` — Architect Open World (streaming cells, origin shifting, AI LOD) & MMORPG (authoritative zones, AOI, anti-dupe atomic economy, bot load soaking).
- `/studio-art-pipeline` — Direct art via Art Bible, Nano Banana (`image-generator`), Blender MCP/CLI, and CC0 kits.
- `/studio-audio-pipeline` — Build procedural Web Audio/ZzFX SFX, CC0 foley, and accessible audio mixing.
- `/studio-qa-verify` — Execute 2-layer Default-FAIL verification (headless sim + Playwright/SwiftShader visual evidence).
- `/studio-gate-check` — Enforce milestone gate exit criteria programmatically via `tools/studio_cli.py gate-check`.
- `/studio-next` — Read `studio-state.json` & `verification-manifest.json` and recommend the highest-ROI next move.

## Cross-Host Compatibility (Antigravity · Claude Code · OpenAI Codex)

`.agents/` + `AGENTS.md` is the **Single Source of Truth**. Run `python3 tools/studio_cli.py sync-hosts` after editing `.agents/` to keep all 3 hosts synchronized cleanly (no brittle Windows symlinks):

| Host | Root Entry | Skills | 8 Cabal Subagents | Parallel Swarm Surface |
| :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity** | `AGENTS.md` | `.agents/skills/` | `.agents/agents/*.md` | `/swarm`, `invoke_subagent`, `run_workflow` |
| **Claude Code** | `CLAUDE.md` (`@AGENTS.md`) | `.claude/skills/` *(synced)* | `.claude/agents/*.md` & `.claude/rules/` *(synced)* | Custom Subagents / Agent Teams |
| **OpenAI Codex** | `AGENTS.md` | `.agents/skills/` | `.codex/agents/*.toml` *(synced)* | Parallel Subagents / Worktrees |

### Active Studio Rules Index (`.agents/rules/` — Apply on All Hosts)

- `.agents/rules/studio-core.md` — Default-FAIL verification, Run-and-Observe visual proof, zero emoji art, schema handoffs.
- `.agents/rules/simulation-determinism.md` — Fixed `dt=1/60`, seeded `mulberry32`, `window.game` test hook.
- `.agents/rules/game-feel-standards.md` — `<= 100ms` continuity, coyote/input buffer, hitstop & damped screenshake.
- `.agents/rules/streamability-and-pacing.md` — `<= 15s` time-to-fun, `< 200ms` instant reset, OBS/9:16 safe zones, Streamer Mode.
- `.agents/rules/swarm-and-originality.md` — Disjoint-file swarming, checkpoints, multimodal video refs, anti-cloning ethics.
- `.agents/rules/asset-and-license-hygiene.md` — CC0/OFL/Original provenance & `budget_ok` in `asset-manifest.json`.
- `.agents/rules/accessibility-baseline.md` — Color+shape redundancy, shake toggle, independent audio sliders, remapping.
- `.agents/rules/milestone-gates.md` — Blockout Lock, Alpha Feature Freeze, Beta Content Lock, Zero-Sum scope.

### Studio CLI Quick Reference

```bash
python3 tools/studio_cli.py sync-hosts
python3 tools/studio_cli.py add-agent <slug> --role "<Role>" --domain <domain> --mandate "<Mission>"
python3 tools/studio_cli.py validate
python3 tools/studio_cli.py status
python3 tools/studio_cli.py init-game <game-slug> --engine web
python3 tools/studio_cli.py checkpoint <game-slug> --label pre-swarm
python3 tools/studio_cli.py swarm-plan <game-slug> --slice physics:src/core/physics.ts --slice ui:src/ui/hud.ts
python3 tools/studio_cli.py gate-check <game-slug> <prototype|vertical-slice|alpha|beta|gold>
```
