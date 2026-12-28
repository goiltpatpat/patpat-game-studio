---
trigger: model_decision
description: Enforce CC0/OFL/original provenance tracking and asset budgets in asset-manifest.json.
---

# Asset & License Hygiene

1. Every external or generated asset must be registered in `asset-manifest.json` with `license`, `source`, and `budget_ok`.
2. Approved licenses: `CC0`, `SIL-OFL`, `MIT`, `Original-AI`, `Original-Blender`, `Original-Procedural`.
3. Never import GPL-licensed assets into closed-source games, and always verify individual KayKit/OpenGameArt pack licenses before shipping.
