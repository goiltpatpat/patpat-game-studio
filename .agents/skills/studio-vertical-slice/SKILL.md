---
name: studio-vertical-slice
description: Build one ship-quality end-to-end slice proving art, audio, juice, UI, and full production pipeline before scaling content.
---

# Studio Vertical Slice

## Owner
All Cabal specialists coordinated by `studio-producer`, audited by `studio-evaluator`

## Procedure
1. Enforce **Blockout Lock** on the single slice level/run before final art passes.
2. Integrate final-bar art (`/studio-art-pipeline`), procedural/CC0 audio (`/studio-audio-pipeline`), layered Juice Stack (`/studio-juice`), and UI/HUD.
3. Run 2-layer QA (`/studio-qa-verify`): zero console/page errors, memory budget green, `1280x720` visual evidence inspected.
4. Dispatch cold-context `studio-evaluator` (`patpat-reviewer`) with artifact-only packet.
5. Gate: `python3 tools/studio_cli.py gate-check <slug> vertical-slice`.
