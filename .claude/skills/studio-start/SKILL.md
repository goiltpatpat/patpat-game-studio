---
name: studio-start
description: Initialize Patpat Game Studio settings or scaffold a new game project with studio_cli.py.
---

# Studio Start

## Procedure
1. Read `studio.yaml` and run `python3 tools/studio_cli.py status`.
2. If starting a new game, ask at most 3 high-leverage questions (genre/core verb, target engine: `web` [default] / `godot` / `unity` / `unreal`, target rigor: `minimal` / `standard` / `full`) with sensible defaults.
3. Run `python3 tools/studio_cli.py init-game <slug> --engine <engine>`.
4. Hand off to `/studio-concept` to author `design/one-page-design.md`.
