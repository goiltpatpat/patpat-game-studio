# One-Page Design — <Game Title>

> Stone Librande format: everything required to align Design, Engineering, Art, and Audio fits on **one page**.

## 1. High Concept & 3 Pillars
- **Hook:** <One sentence describing the fantasy and core verb>
- **Target Platform & Engine:** <Web 3D / Web 2D / Godot 4 / Unity 6 / Unreal Engine 5 / Bevy>
- **Pillars (Max 3):**
  1. `<Pillar 1>`
  2. `<Pillar 2>`
  3. `<Pillar 3>`

## 2. Core Loop (Center of the Game)
```text
[Act / Core Verb] -> [Immediate Challenge] -> [Layered Feedback / Juice] -> [Reward / Escalation] -> (repeat)
```

## 3. Untouchable Game Feel Invariants
- **Input Continuity:** `<= 100 ms` (state transition registers on input frame).
- **Forgiveness:** Coyote time = `100 ms` (6f @ 60Hz), Input buffer = `100 ms`.
- **Hitstop:** Light `0-1f` | Standard `2-5f` | Heavy/Kill `4-8f`.
- **Screenshake:** Damped decay only; user toggle/slider required.
- **Readability:** Player, hazards, and projectiles remain distinguishable during peak particles.

## 3B. Streamability & Clip-Engineering Hook (The xQc Filter)
- **Time-to-Fun:** `<= 15s` from launch to first playable verb (zero unskippable intros).
- **Instant Restart:** `< 200ms` (`KeyR` in-memory reset).
- **3-Second Blink Test:** <What makes stakes/progress unmistakable to a viewer joining mid-stream?>
- **Chat-Backseating Dilemma:** <High-contrast choice where viewers yell advice and blame/celebrate outcomes>
- **Rivalry / Seed Hook:** <Shareable seed code, daily challenge, or speedrun split>

## 3C. Multimodal Motion References & Originality Statement
- **Motion / Feel Reference Clip:** <Optional path to 5-15s gameplay/motion video or sketch for `read_file` analysis>
- **Originality Differentiation:** <What makes this original IP rather than a clone of an existing or unreleased indie title?>

## 4. Pre-Committed Kill / Pivot Criteria (Written Before Coding)
- **Kill/Pivot Trigger 1:** Unguided playtesters fail to grasp the core loop within 90 seconds.
- **Kill/Pivot Trigger 2:** Core loop is not fun in greybox before art polish.
- **Technical Trigger:** Simulation tick exceeds frame budget or heap exceeds `150 MB`.

## 5. Explicit Non-Goals (Deferred Scope)
- <Feature explicitly cut from Prototype & Vertical Slice>
