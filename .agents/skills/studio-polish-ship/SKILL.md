---
name: studio-polish-ship
description: Prepare multi-platform release builds and pass itch.io, Poki, CrazyGames, or Steam / Steam Deck Verified checklists.
---

# Studio Polish & Ship

## Owner
`studio-producer` + `qa-playtest-engineer`

## Procedure
1. Complete `studio/templates/release-checklist.md` for the target platform:
   - **itch.io:** <= 500 MB extracted, <= 200 MB single file, <= 1,000 files, clean ZIP root `index.html`.
   - **Poki:** Initial bundle `< 5 MB` recommended (`8 MB` max), `poki-sdk.js` lifecycle hooks wired.
   - **CrazyGames:** `<= 50 MB` desktop / `<= 20 MB` mobile initial, `<= 250 MB` total, `<= 1,500` files.
   - **Steam / Steam Deck:** Native controller + dynamic glyphs, On-Screen Keyboard API, `1280x800` legibility, **exclude machine graphics config from Steam Cloud sync**.
2. Confirm zero P0/P1 bugs and pass `python3 tools/studio_cli.py gate-check <slug> gold`.
