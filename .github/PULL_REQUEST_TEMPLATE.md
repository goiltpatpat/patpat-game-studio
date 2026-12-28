## Objective
<!-- What does this PR change and why? -->

## Proof & Verification Receipts
- [ ] `python3 tools/studio_cli.py validate` exits `0` (Tri-Host mirrors, schemas & rules in sync)
- [ ] Headless tests / 200-seed fuzzer pass (`npm test` / `godot --headless` / `dotnet build`)
- [ ] Build succeeds cleanly (`npm run build`)

```text
<!-- Paste raw command exit receipts here -->
```

## Visual Proof (Run-and-Observe — Required for Player-Visible Changes)
- [ ] Launched at `1280x720` with zero console/page errors
- [ ] Retained screenshot inspected via `read_file` (`production/qa/evidence/<game>/<slug>.png`)
- [ ] Not applicable (non-visual / docs / tooling change)

## Cold-Context Review & Milestone Gate
- [ ] Cold-context `studio-evaluator` / `patpat-reviewer` verdict: `PASS` / `STRONG PASS`
- [ ] Milestone gate checked (`python3 tools/studio_cli.py gate-check <slug> <milestone>`) or N/A
