## Summary
<!-- What changed and why? Keep PR descriptions concise and evidence-backed. -->

## Merge-Danger Callout
- **Door:** `two-way` <!-- or one-way -->
- **Blast Radius:** `<files/subsystems affected>`
- **Cleanup:** `none` <!-- or cleaned up / deferred -->
- **Residual Uncertainty:** `<any unrun check or known limitation>`

## Governance & Verification Checklist
- [ ] `python3 scripts/validate_plugin.py` & `python3 tools/studio_cli.py validate` pass (`exit 0`)
- [ ] `python3 scripts/stage_plugin.py --self-test` & `python3 scripts/stage_agent_plugin.py --self-test` pass (`exit 0`)
- [ ] `python3 -m unittest discover -s tests -v` passes (`exit 0`)
- [ ] 2D & 3D starter tests (`npx tsc --noEmit && npm test && npm run build`) pass (`exit 0`)
- [ ] Cold-context `studio-evaluator` verdict (for game milestones): `PASS` / `N/A`
- [ ] Visual QA evidence (`<project>/qa/evidence/`) inspected when UI/3D changed
- [ ] Zero unapproved or GPL runtime dependencies in `asset-manifest.json`
