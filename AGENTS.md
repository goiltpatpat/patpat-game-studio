# Patpat Game Studio — Repository Routing Map

**Patpat Game Studio v2.2** is a cross-platform, zero-bloat AI game development plugin for **Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, **Grok / SpaceXSI**, and any **Agent Skills (`agentskills.io`)** host.

## Core Design Principle
- **Freedom Inside, Hard Oracles Outside:** Zero always-on rules or persona bloat; one explicit command (`/game-studio` or `/patpat-game-studio`) activates an adaptive creative director that forms dynamic specialist teams and enforces real simulation, 4-shot 3D visual QA, and read-only cold evaluation outside.

## Source-of-Truth Layout
- `plugin.json`, `.claude-plugin/`, `.codex-plugin/`, `.agents/plugins/marketplace.json`, `.cursor-plugin/` — Multi-host plugin manifests (keep `version` in lockstep).
- `skills/` — Canonical root skills (`game-studio` + `patpat-game-studio` entrypoints; 7 on-demand specialist skills with `disable-model-invocation: true`, byte-bloat ceilings, and `agents/openai.yaml`).
- `agents/studio-evaluator.md` + `adapters/{claude,cursor}/agents/studio-evaluator.md` — Strictly read-only cold-context evaluator (15s Alt-F4 & Anti-Slop audit).
- `studio/` — Crystallized `studio-brain.md` (elastic team topology + pro-shock quality bar), `craft-lexicon.md`, verified 2025–2026 `tech-stack-catalog.json` (with License Firewall), `assets-catalog.json`, schemas, and templates.
- `templates/web-3d-starter/` & `templates/web-starter/` — Turnkey 3D (Three.js + runtime `src/forge/` PBR/IBL/articulated character + 4-shot camera rig + tunneling fuzz) and 2D TS+Vite starters.
- `tools/` — Portable `studio_cli.py` (`PLUGIN_ROOT` vs `--project <dir>`, `doctor`, `forge`) and zero-dependency `asset_forge.py` (seamless PBR/ORM baker, animated `.glb` 3D character/prop forge, transparent RGBA 2D chibi sprite-sheet + silhouette audit forge, 16-bit `.wav` SFX synthesizer, Blender `bpy` recipes, `.glb` auditor).
- `scripts/` — `validate_plugin.py`, `stage_plugin.py`, `stage_agent_plugin.py`.

## Verification Commands
```bash
python3 scripts/validate_plugin.py
python3 tools/studio_cli.py validate
python3 scripts/stage_plugin.py --self-test && python3 scripts/stage_agent_plugin.py --self-test
python3 -m unittest discover -s tests -v
```
