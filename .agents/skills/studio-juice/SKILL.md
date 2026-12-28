---
name: studio-juice
description: Engineer and tune the layered Game Feel & Juice Stack: hitstop, damped screenshake, forgiveness timers, recoil, and procedural SFX.
---

# Studio Juice (Game Feel Engineering)

## Owner
`audio-juice-engineer` + `gameplay-engineer`

## Procedure
1. Audit input responsiveness: state/hitbox changes must register on the **input frame** (`<= 100ms` end-to-end).
2. Wire forgiveness timers from `src/core/juice.ts`:
   - Coyote time (`0.1s` / 6 frames)
   - Input buffer (`0.1s` / 6 frames)
   - Variable jump cut (`0.2s`) where applicable
3. Layer proportional impact feedback (`Fire -> Hitstop -> Knockback + Damped Screenshake + Flash/Particles + Pitch-Randomized SFX`):
   - Light hit: `0-1` frames hitstop
   - Melee / standard impact: `2-5` frames hitstop
   - Heavy / kill blow: `4-8` frames hitstop
4. Verify the **Screen Shake Intensity / Disable** accessibility toggle works cleanly.
5. Capture before/after evidence and verify figure-ground readability is never obscured by particles.
