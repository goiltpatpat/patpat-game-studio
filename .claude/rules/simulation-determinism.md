---
trigger: model_decision
description: Enforce decoupled fixed-timestep simulation, seeded PRNG, and window.game test hooks in game code.
---

# Simulation Determinism Rules

1. Decouple simulation (`update(dt, input)`) from rendering (`render(state)`).
2. Use a fixed timestep accumulator (`dt = 1/60`, clamp max frame delta at `0.25s`).
3. Never call unseeded `Math.random()` inside gameplay simulation; always use the injected seeded PRNG (`mulberry32`).
4. Expose `window.game` (`scene`, `state`, `press`, `hold`, `step`, `events`) and support `?manual=1&scene=<name>&seed=<n>` for Playwright E2E verification.
