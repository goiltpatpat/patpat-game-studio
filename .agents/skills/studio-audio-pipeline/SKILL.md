---
name: studio-audio-pipeline
description: Build zero-latency procedural Web Audio / ZzFX SFX, CC0 foley/music, pitch randomization, and accessible audio mixing.
---

# Studio Audio Pipeline

## Owner
`audio-juice-engineer`

## Procedure
1. Start with procedural Web Audio SFX (`src/core/sfx.ts`) so prototypes have instant tactile audio with zero external asset weight.
2. Add subtle pitch & volume randomization on repeated SFX (footsteps, hits, gunfire, pickups) to prevent repetition fatigue.
3. For Vertical Slice+, layer verified CC0 audio from `studio/assets-catalog.json` (`Freesound CC0`, `Kenney Audio`) and record provenance in `asset-manifest.json`.
4. Implement 4 independent audio buses (**Master, SFX, Music, Voice**) plus **Mono downmix** and automatic mute/resume on browser tab visibility changes.
