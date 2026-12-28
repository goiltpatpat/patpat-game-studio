---
name: studio-concept
description: Author a Stone Librande One-Page Design with core loop, numeric Game Feel invariants, and pre-committed Kill Criteria.
---

# Studio Concept (One-Page Design)

## Owner
`game-designer` + `studio-producer`

## Procedure
1. Copy `studio/templates/one-page-design.md` into `games/<slug>/design/one-page-design.md`.
2. Compress the game onto **one diagrammatic page**:
   - **Core Loop** centered (`Verb -> Challenge -> Feedback -> Reward`).
   - **3 Design Pillars** (max 3).
   - **Untouchable Feel Invariants** (`input_continuity <= 100ms`, `coyote_time`, `input_buffer`, hitstop tiers).
   - **Pre-Committed Kill Criteria** (falsifiable fail rules, e.g., unguided players fail to grasp core loop in 90s).
   - **Explicit Non-Goals (Deferred Scope)**.
3. Update `games/<slug>/studio-state.json` and `games/<slug>/verification-manifest.json`.
4. Gate: `python3 tools/studio_cli.py gate-check <slug> concept`.
