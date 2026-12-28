---
name: studio-accessibility
description: Audit and implement Game Accessibility Guidelines Basic Tier controls, vision contrast, motion safety, and audio clarity.
---

# Studio Accessibility Audit

## Owner
`qa-playtest-engineer` + `tech-artist` + `audio-juice-engineer`

## Procedure
1. Verify all 4 pillars from `studio/templates/accessibility-checklist.md`:
   - **Motor:** Full key/button remapping, toggle-vs-hold options, no mandatory rapid mashing.
   - **Vision:** Color+shape/icon redundancy, colorblind-safe palettes (Protanopia/Deuteranopia/Tritanopia), legible scaled text.
   - **Motion:** Master toggle/slider for screenshake and camera motion, no un-gated strobing.
   - **Hearing:** Independent Master/SFX/Music/Voice sliders, Mono toggle, high-contrast subtitles with speaker IDs.
2. Confirm accessibility settings are reachable from the **main menu** and **first-boot onboarding**.
