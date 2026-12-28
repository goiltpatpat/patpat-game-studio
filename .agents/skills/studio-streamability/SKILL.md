---
name: studio-streamability
description: Apply the xQc Filter, Clip-Engineering mechanics, Streamer Mode, OBS/9:16 safe-zone framing, shareable seeds, and creator-first demo/GTM standards.
---

# Studio Streamability & Clip-Engineering

## Owner
`game-designer` + `gameplay-engineer` + `tech-artist`

## When to Use
Run during **Concept**, **Vertical Slice**, and **Pre-Demo / Ship** to ensure the game passes the **xQc Filter** (instant retention, zero dead air, high spectator readability, and organic clippability).

## Procedure

### 1. The xQc Filter & 3-Second Blink Test
- Verify **Time-to-Fun `<= 15s`**: player reaches tactile gameplay within 15 seconds of launch (zero unskippable studio logos or modal text-wall tutorials).
- Verify **Instant Restart `< 200ms`**: `KeyR` / instant retry resets playable state in memory with zero scene reload or unskippable Game Over screen.
- Verify **3-Second Spectator Readability**: a viewer joining mid-stream understands *who is winning, what is at stake, and how close failure is* within 3 seconds (piggyback on universal primitives: gravity/height, poker, Russian roulette, overflow, countdown; keep stakes diegetic).

### 2. Clip-Engineering & Chat-Backseating Hooks
- **Anticipation Peaks:** Build escalating risk/reward decisions ("double down vs. cash out", near-misses, dramatic audio-visual wind-ups) without predatory monetization.
- **Constructive Chat Backseating:** Include discrete high-contrast choices (e.g., 1-of-3 cursed upgrades) with low-APM breathing room so streamers can banter with chat and blame chat when it explodes.
- **Shareable Seeds & Rivalry:** Expose a human-readable seed code (`formatSeedCode`), 1-click Copy Seed, and a UTC Daily Challenge seed (`dailySeedUtc`) so communities can race the exact same run.

### 3. Streamer-Ready Technical & UI Audit
- Wire `StreamerModeController` (`src/core/streamer.ts`):
  - **DMCA-Safe Audio:** Mute/swap any non-original licensed tracks while keeping procedural/CC0 audio active.
  - **Privacy Redaction:** Mask lobby codes, invite links, IPs, debug IDs, and opponent names via `maskSensitive()`.
- **OBS Webcam & 9:16 Vertical Safe Zones:**
  - Keep critical HUD inset via `getSafeHudRect()` so bottom-left, bottom-right, and top-left facecams never cover HP/score/timers.
  - Keep core action center-weighted in `16:9` so a `9:16` (`1080x1920`) TikTok/Shorts/Reels crop stays inside the `870x1360 px` universal safe box.

### 4. Creator-First Validation & GTM Funnel
- Ship a browser-playable WebGL build on itch.io first (~3x higher play-through rate than downloads).
- Validate Steam Demo **Median Playtime `>= 15-40 min`** before Steam Next Fest; leave the demo live permanently.
- Open trailers on raw high-impact gameplay within `< 5s` (`60-90s` total) and end demos on a clippable peak with a clickable **Wishlist CTA**.
