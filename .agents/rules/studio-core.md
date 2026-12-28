---
trigger: always_on
description: Core Patpat Game Studio invariants for verification, visual proof, and lean collaboration.
---

# Patpat Game Studio Core Rules

1. **Default-FAIL Verification:** Every feature and milestone criterion starts as `failing` in `verification-manifest.json`. Only an executed check (exit code `0`) and retained visual evidence can flip it to `passing`.
2. **Run-and-Observe:** Never declare a player-visible change verified from a compile or build check alone. Capture a `1280x720` screenshot and inspect it with `read_file`.
3. **Zero Emoji Placeholder Art:** Draw intentional geometric/procedural shapes in greybox and cohesive sprites/models in Vertical Slice+.
4. **Schema Handoffs:** Communicate across disciplines via `one-page-design.md`, `data/tuning.json`, `asset-manifest.json`, and `verification-manifest.json` — never unstructured prose dumps.
