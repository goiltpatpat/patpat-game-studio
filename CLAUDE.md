# Patpat Game Studio — Claude Code Entry Point

@AGENTS.md

## Claude Code Plugin Notes
- Native Claude Code manifests live in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
- Canonical skills live at repo root `skills/`; zero always-on `.claude/rules/` exist so non-game coding sessions incur zero overhead.
- The read-only cold evaluator adapter is wired via `./adapters/claude/agents/studio-evaluator.md` using `${CLAUDE_PLUGIN_ROOT}`.
