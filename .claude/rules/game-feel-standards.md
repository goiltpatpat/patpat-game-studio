---
trigger: model_decision
description: Enforce measurable Game Feel and layered Juice Stack standards during gameplay and audio work.
---

# Game Feel & Juice Standards

1. Register gameplay state/hitbox transitions on the **input frame** (`<= 100ms` end-to-end continuity).
2. Include forgiveness timers where applicable: coyote time (`0.1s`), input buffer (`0.1s`), variable jump cut (`0.2s`).
3. Layer proportional juice (`Hitstop -> Knockback + Damped Screenshake + Flash/Particles + Pitch-Randomized SFX`) — never raw un-damped random screenshake.
4. Preserve figure-ground readability: particles and shake must never hide player, hazards, or projectiles.
