# Multi-Platform Release Checklist

## Universal Gold Gate
- [ ] Zero P0/P1 crashes or progression blockers
- [ ] `python3 tools/studio_cli.py gate-check --project . gold` exits `0`
- [ ] Cold-context `studio-evaluator` review passed with 0 blocker/high findings
- [ ] Accessibility Basic Tier verified (`accessibility-checklist.md`)
- [ ] All assets registered in `asset-manifest.json` with verified non-GPL licenses
- [ ] Save system verified: versioned `schemaVersion` migration, corrupt-slot backup recovery, and zero `SecurityError`/`QuotaExceededError` crashes
- [ ] Telemetry verified GDPR/ePrivacy-safe: RAM-only ephemeral `sessionId` or local JSON export (opt-in network default `false`)
- [ ] Headless 200-seed monkey-fuzzer passes with zero `NaN`, out-of-bounds, or stagnation soft-locks

## Storefront AI Content Disclosure Compliance
- **Steam (Steamworks Content Survey):** Disclose all player-facing **Pre-Generated** AI assets (art, audio, dialogue, store marketing) and any **Live-Generated** runtime AI (with documented safety guardrails). Internal coding assistants are exempt; live-generated adult sexual content is strictly prohibited.
- **itch.io:** Apply mandatory generative AI disclosure tag in project dashboard whenever AI assets/audio/text are shipped.
- **Poki:** Retain tool, prompt, and iteration provenance in `asset-manifest.json`; verify **zero** AI watermarks, stray prompt strings, or unreviewed AI copy.
- **Google Play & Apple App Store (1.2 / 5.1.2):** For any live/dynamic AI feature, ship a mandatory **in-app report/flag UI** and explicit user data-transmission consent + Data Safety / Privacy Label disclosures.

## Web Targets
- **Web Resilience:** `webglcontextlost` calls `event.preventDefault()`, `visibilitychange` auto-pauses and resets `lastTime`, iOS Safari `audioSession = 'playback'` unlock works, and Settings exposes **Export/Import Save JSON**.
- **itch.io:** Extracted bundle `<= 500 MB`, single file `<= 200 MB`, `<= 1,000` files, `index.html` at ZIP root.
- **Poki:** Initial download `< 5 MB` recommended (`8 MB` max); `poki-sdk.js` (`init`, `gameLoadingFinished`, `gameplayStart`/`Stop`) wired; tab-blur mute verified.
- **CrazyGames:** Initial `<= 50 MB` desktop (`<= 20 MB` mobile homepage); total `<= 250 MB`, `<= 1,500` files.

## Steam & Steam Deck Verified
- [ ] Full native controller support + dynamic glyphs matching active input device
- [ ] Steamworks On-Screen Keyboard invoked on text input fields
- [ ] Legible at `1280x800` with playable default graphics settings
- [ ] Steam Cloud enabled and **machine-specific graphics/resolution config excluded** from cloud sync
