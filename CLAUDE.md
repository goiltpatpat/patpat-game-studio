# Patpat Game Studio — Claude Code Entry Point

@AGENTS.md

## Claude Code Host Bridge (Single Source of Truth = `.agents/`)

This repository is **Tri-Host Native** across **Google Antigravity**, **Claude Code**, and **OpenAI Codex**.
- Canonical definitions live in `AGENTS.md`, `studio.yaml`, and `.agents/` (`8` Cabal specialists, `20` composable skills, `8` rules).
- Native Claude Code mirrors live in `.claude/agents/`, `.claude/skills/`, and `.claude/rules/` — **never edit `.claude/` directly**; edit `.agents/` and run:
  ```bash
  python3 tools/studio_cli.py sync-hosts
  python3 tools/studio_cli.py validate
  ```
- **Swarm & Parallel Subagents on Claude Code:** Before fanning out parallel subagents or Agent Teams, always run:
  ```bash
  python3 tools/studio_cli.py checkpoint <slug> --label pre-swarm
  python3 tools/studio_cli.py swarm-plan <slug> --slice <role>:<paths> --slice <role2>:<paths2>
  ```
- **Cold-Context Evaluation:** Delegate read-only milestone & diff audits to `.claude/agents/studio-evaluator.md` (restricted to read-only tools).
