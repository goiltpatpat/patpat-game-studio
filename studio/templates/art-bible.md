# Art Bible — <Game Title>

## 1. Visual Direction & Silhouette Rules
- **Style:** <e.g., High-contrast neo-arcade / stylized low-poly / crisp pixel>
- **Figure-Ground Separation:** Background stays low-saturation/low-contrast; player, hazards, and pickups use high-contrast silhouettes + distinct shapes (never color alone).

## 2. Color Palette & Accessibility
- **Background:** `#0F1420`
- **Primary Actor:** `#38BDF8` (Distinct silhouette + rim highlight)
- **Hazard:** `#F43F5E` (Sharp/angular shape + pulse)
- **Reward / Objective:** `#FACC15` (Warm glow + diamond/star icon)
- **Colorblind Check:** Verified readable under Protanopia, Deuteranopia, and Tritanopia.

## 3. Technical Budgets
- **Target Resolution:** `1280x720` (scales cleanly to `1280x800` Steam Deck & responsive web).
- **2D Atlases:** Power-of-two textures, `<= 2048x2048`, 2px padding.
- **3D Budgets (if 3D):** glTF 2.0 (`.glb`), documented triangle ceiling per hero/prop.
- **Zero Emoji Policy:** All game visuals are drawn, generated, or sourced with CC0/OFL provenance in `asset-manifest.json`.
