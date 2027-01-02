---
name: studio-game-craft
description: Crystallized Patpat game craft: Craft Lexicon activation, 15-second boot-to-verb (xQc/Alt-F4 filter), Kishōtenketsu level pacing, layered Game Feel/Juice, 2-tier procedural audio, anti-AI-UI-slop HUDs, and Accessibility.
disable-model-invocation: true
---

# Studio Game Craft — Kinesthetics, Viral Hook Science, Audio & Levels

Load `<plugin_root>/studio/craft-lexicon.md` for full numeric calibrations and master craft terms. Apply proportionally to genre—never force twitch timers onto cozy or turn-based games.

## 1. Design Clarity & Anti-Slop Hook Science

- Maintain `design/creative-brief.md` (`<plugin_root>/studio/templates/creative-brief.md`), locking in:
  - **15-Second Boot-to-Verb (xQc / Alt-F4 Filter):** Immediate kinetic/playable entry, zero unskippable splash screens, zero modal text-wall tutorial cages, `< 1s` frictionless restart.
  - **Core Tension / Risk-Reward Fork:** Engineered uncertainty (greed vs. extraction, escalating stakes) and **funny, readable failure** that makes players instantly think *"I can beat that next run."*
  - **One Authored Surprise / Systemic Toy:** At least one deliberate multi-purpose physics/rule collision or mischievous detail so the world feels human-authored, never AI-averaged.
- Keep **all** gameplay numbers in canonical `data/tuning.json` (zero scattered magic constants).

## 2. Kinesthetics & Layered Game Feel

- **Frame Anatomy (`Startup -> Active -> Recovery + Cancel Windows`):** Telegraph before impact; reward hit-confirm with cancel windows where appropriate.
- **Genre-Matched Forgiveness:** `80–120ms` coyote time + input buffering, `0.5g` apex hang-time + variable jump cut (`vy *= 0.45`), and grazing corner bonk forgiveness for platformers/action games.
- **Framerate-Independent Smoothing:** Always use `x = target + (x - target) * Math.exp(-lambda * dt)` (never `lerp(x, target, k * dt)`).
- **Micro-Juice:** `2–6` frame hitstop on heavy impacts (never on rapid DOT ticks), trauma-squared damped shake (`trauma² * maxOffset * accessibilityScale`), recoil, and volume-preserving squash-and-stretch (`sx = sz = 1 / sqrt(sy)`).

## 3. 2-Tier Procedural Audio & Psychoacoustics

- **Prototype:** `KilledByAPixel/ZzFX` + `ZzFXM` (MIT) or built-in `src/core/sfx.ts` with `±3–8%` pitch/timbre jitter, iOS-safe unlock (`audioSession = 'playback'`), and **pentatonic rising combo ladders** (`[0, 2, 4, 7, 9, 12]` semitones) on streaks.
- **Vertical Slice+:** `Tonejs/Tone.js` (MIT) transient/body/tail foley & beat-synced adaptive stems + `goldfire/howler.js` (MIT) 3D spatial CC0 audio + dynamic sidechain ducking (`3–8dB`, `10ms`/`250ms`) + `80–120Hz` HPF frequency carving.

## 4. Levels, PCG & Anti-AI-UI-Slop HUDs

- **Kishōtenketsu 4-Beat Pacing:** Safe intro (*Ki*) -> develop (*Shō*) -> subversive twist (*Ten*) -> climax (*Ketsu*) anchored by Macro/Meso/Micro sightline landmarks ("weenies") and spatial affordances.
- **Tooling:** `deepnight/ldtk` (MIT JSON 2D levels), `TrenchBroom` + `func-godot` (text `.map` 3D greybox), clean-room `mulberry32`-seeded WFC.
- **Game-Native HUD (Zero SaaS Slop):** Reject chunky rounded web cards, heavy drop shadows, and tiny hover tooltips. Use sharp/chamfered hairline plates, high-contrast typography legible at 50% stream downscale, color+shape redundancy, shake intensity toggle (`0–100%`), Thai/CJK `Intl.Segmenter` wrapping, and optional `F9` Streamer Mode.
