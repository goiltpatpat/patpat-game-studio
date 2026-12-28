# Streamability & Clip-Engineering Checklist (The xQc Filter)

## 1. Pacing & Retention (Prototype Gate)
- [ ] **Time-to-Fun `<= 15s`:** Playable input reached within 15 seconds of launch (no unskippable logos/text walls).
- [ ] **Instant Restart `< 200ms`:** `R` key / retry button resets run state in memory cleanly.
- [ ] **3-Second Blink Test:** A viewer joining mid-stream understands the stakes, progress, and imminent danger within 3 seconds.

## 2. Clip Engineering & Social Hooks (Vertical Slice Gate)
- [ ] **Anticipation Peaks:** Escalating risk/reward or push-your-luck tension moments with proportional audio-visual payoff.
- [ ] **Chat-Backseating Dilemmas:** Discrete, high-contrast choices (e.g., 1-of-3 upgrades/gambles) with brief breathing room for chat banter.
- [ ] **Shareable Seed & Daily Rivalry:** Copyable alphanumeric seed code displayed on pause/run-end + deterministic UTC Daily Challenge seed (`YYYY-MM-DD`).

## 3. Streamer-Ready Technical & UI Ergonomics (Vertical Slice Gate)
- [ ] **Streamer Mode Toggle:** Mutes any non-original/licensed audio bus and masks lobby codes, invite links, IPs, and debug IDs without restart.
- [ ] **OBS Corner Webcam Safe Zones:** Zero critical HUD pinned to extreme bottom-left, bottom-right, or top-left corners; HUD margin inset supported.
- [ ] **9:16 Vertical-Clip Framing:** Core action stays center-weighted so a `9:16` (`1080x1920`) crop keeps gameplay and HUD inside `870x1360 px`.
- [ ] **Alt-Tab / Borderless Stability:** Zero crash, freeze, or stuck audio on focus loss.

## 4. Creator-First Demo & GTM (Pre-Ship Gate)
- [ ] Browser-playable itch.io WebGL validation build published before scaling content.
- [ ] Steam Demo targets **`>= 15-40 min` Median Playtime** before Steam Next Fest and stays live permanently.
- [ ] Trailer opens on raw gameplay within **`< 5s`** (`60-90s` total); demo ends on a clippable peak with clickable **Wishlist CTA**.
