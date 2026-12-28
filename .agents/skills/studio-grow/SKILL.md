---
name: studio-grow
description: Promote a proven greybox prototype into a structured Web (Phaser/PixiJS/Three.js), Godot 4, or Unity 6 production project.
---

# Studio Grow

## Owner
`gameplay-engineer` + `studio-producer`

## Procedure
1. Confirm the Prototype gate passed (`python3 tools/studio_cli.py gate-check <slug> prototype`).
2. Extract all magic numbers into `data/tuning.json` and level layouts into `data/levels/`.
3. Select the target runtime adapter:
   - **Web 2D:** Canvas2D / Phaser 4 / PixiJS v8 (TS + Vite)
   - **Web 3D:** Three.js r188+ (WebGPURenderer + TSL shaders) / R3F
   - **Native:** Godot 4.x (`.tscn` + GUT/GdUnit4) or Unity 6 (`unity` CLI + `unity mcp`)
4. Preserve the `window.game` deterministic hook and fixed-timestep core seam.
5. Re-run headless tests + Run-and-Observe screenshot verification.
