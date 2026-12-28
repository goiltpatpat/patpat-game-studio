---
name: studio-qa-verify
description: Run 2-layer Default-FAIL verification: headless simulation tests, Playwright SwiftShader visual Run-and-Observe, and CDP performance budgets.
---

# Studio QA Verify (Run-and-Observe)

## Owner
`qa-playtest-engineer`

## Procedure
1. **Layer 1 (Headless Sim & 200-Seed Fuzzing — ms):** Run `npm test` (Vitest, including `tests/fuzz.test.ts`) / `godot --headless` / `dotnet build` to verify deterministic physics, rules, seeded replay invariants, save corruption/migration recovery, Thai `Intl.Segmenter` wrapping, and zero `NaN`/out-of-bounds/stagnation soft-locks. On any fuzzer failure, emit `{ seed, failingTick, invariantName, inputTrace }` for 1-command `?manual=1&seed=<n>` replay.
2. **Layer 2 (Visual Run-and-Observe):** Launch the playable build at `1280x720`, drive gameplay via `window.game` (`?manual=1&scene=...&seed=...`), assert **0 console errors** and **0 page errors**, and capture screenshots to `production/qa/evidence/<slug>/`.
3. **Inspect Visually:** Open every captured PNG with `read_file` to verify layout, text fit, contrast, and zero broken sprites/clipping.
4. **Performance Budget:** Verify `JSHeapUsedSize < 150 MB` (via CDP `Performance.getMetrics`) and tick budget.
5. Update `games/<slug>/verification-manifest.json` with `passing`, command receipt, and evidence path only for observed surfaces.
