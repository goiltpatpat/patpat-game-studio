---
name: studio-ship
description: Enforce Default-FAIL milestone gates (concept through gold), Zero-Sum scope cuts after Vertical Slice, multi-platform release checklists (itch.io, Poki, CrazyGames, Steam/Steam Deck), and structural postmortems.
disable-model-invocation: true
---

# Studio Ship — Gates, Scope Control, Release & Postmortem

## 1. Programmatic Milestone Gate Enforcement

Run the portable CLI against the active game workspace:
```bash
python3 <plugin_root>/tools/studio_cli.py gate-check --project . <concept|prototype|vertical-slice|alpha|beta|gold>
```
- **Concept -> Prototype:** Living Creative Brief / One-Page Design + deterministic sim tests + inspected `1280x720` visual proof.
- **Vertical Slice -> Gold:** Requires `cold_evaluator_passed: true` from an independent read-only `studio-evaluator` audit + fresh screenshots + passing tests.

## 2. Zero-Sum Scope Control (Post-Vertical Slice)

- **Blockout Lock (Prototype):** Lock spatial flow before final art detailing.
- **Feature Freeze (Alpha):** Adding any new feature requires cutting equal or greater weight into `studio-state.json` (`cut_list`) with explicit user alignment.
- **Content Lock (Beta):** Only bugfixes, tuning, accessibility, and performance optimization remain.
- **Kill / Pivot Honesty:** If a prototype repeatedly misses its fun/feel target after 2 focused iterations, recommend cutting or pivoting early instead of polishing a broken premise.

## 3. Platform Release Checklists & Automated Publishing

Consult `<plugin_root>/studio/templates/release-checklist.md` and `accessibility-checklist.md`:
- **itch.io / Steam / Godot CI:** Push incremental binary diffs via `itchio/butler` (`butler push dist/ user/game:html5 --userversion x.y.z`), Steam via `game-ci/steam-deploy` (SteamCMD), and Godot multi-platform exports via `abarichello/godot-ci`.
- **Web Portals (Poki / CrazyGames):** Relative asset paths (`base: './'`), `< 150 MB` heap, **CrazyGames** initial download `<= 50 MB` (`<= 20 MB` mobile homepage) / total `<= 250 MB` / `<= 1,500` files; **Poki** zero external CDN calls (bundle all fonts/WASM/assets locally); wire non-overlapping `gameplayStart()` / `gameplayStop()` + mute/pause during `commercialBreak()`.
- **Desktop / Steam Deck:** Gamepad glyph auto-switching, `1280x800` / `1280x720` crisp legible UI, safe save migrations (`v1->v2`), clean exit without orphaned processes.

## 4. Structural Postmortem

After shipping or killing a project, capture 3–5 concrete lessons into durable templates, tests, or tuning defaults—never bury them in unread prose.
