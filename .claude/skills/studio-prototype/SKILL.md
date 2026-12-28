---
name: studio-prototype
description: Build a greybox playable-first prototype with deterministic simulation, window.game hook, and Run-and-Observe visual verification.
---

# Studio Prototype (Greybox Playable-First)

## Owner
`gameplay-engineer` + `qa-playtest-engineer`

## Procedure
1. Verify `design/one-page-design.md` exists (or create a rapid brief first).
2. Build **only** the core 30-second loop in greybox geometry — **no final art, no emoji placeholder art**.
3. Wire deterministic fixed timestep (`dt = 1/60`), seeded `mulberry32` PRNG, and `window.game` test hook (`?manual=1&scene=...&seed=...`, `press`, `hold`, `step`, `events`).
4. Run headless simulation tests (`npm test` / `godot --headless`).
5. Launch at `1280x720`, capture screenshot to `production/qa/evidence/<slug>/prototype-01.png`, inspect via `read_file`, and record raw receipt in `verification-manifest.json`.
6. Gate: `python3 tools/studio_cli.py gate-check <slug> prototype`.
