---
name: studio-gate-check
description: Programmatically verify milestone exit criteria and enforce cold-context evaluation for Vertical Slice through Gold.
---

# Studio Gate Check

## Owner
`studio-producer` + `studio-evaluator`

## Procedure
1. Run `python3 tools/studio_cli.py gate-check <slug> <milestone>`.
2. If the milestone is `vertical-slice`, `alpha`, `beta`, or `gold`, invoke cold-context `patpat-reviewer` (`studio-evaluator` contract) with the artifact-only packet (manifest, diff, raw test outputs, screenshots).
3. Fix any `blocker` or `high` findings and re-verify before advancing `current_milestone` in `studio-state.json`.
