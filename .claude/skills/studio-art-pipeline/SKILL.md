---
name: studio-art-pipeline
description: Direct visual craft via Art Bible, Nano Banana image generation, Blender MCP/CLI 3D assets, and verified CC0 kits.
---

# Studio Art Pipeline

## Owner
`tech-artist`

## Procedure
1. Create `games/<slug>/design/art-bible.md` from `studio/templates/art-bible.md` defining color palette, figure-ground luminance contrast, silhouette rules, and poly/texture budgets.
2. Source or generate assets using verified channels:
   - **2D Concept / Sprites / UI Art:** Antigravity `image-generator` (Nano Banana) + clean alpha/atlas packing.
   - **3D Models & Pre-Rendered Sprites:** `blender_blender` MCP or headless `blender --background ... --python export_assets.py` -> `.glb` (glTF 2.0).
   - **CC0 Kits:** Pick from `studio/assets-catalog.json` (`Kenney`, `Poly Haven`, `Quaternius`, `ambientCG`, `Google Fonts OFL`).
3. Log every asset in `games/<slug>/asset-manifest.json` with license, source, and byte/poly budget.
4. Reject GPL-tainted or unverified-license assets.
