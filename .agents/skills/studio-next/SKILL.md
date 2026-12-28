---
name: studio-next
description: Inspect studio-state.json and verification-manifest.json to recommend the single highest-ROI next action.
---

# Studio Next

## Procedure
1. Run `python3 tools/studio_cli.py status`.
2. Inspect the active game's `studio-state.json` and `verification-manifest.json`.
3. Identify the earliest `failing` criterion blocking the current milestone gate.
4. Recommend the **single highest-ROI next skill** and exact command to run next.
