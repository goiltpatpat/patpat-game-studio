---
name: studio-postmortem
description: Capture shipped or killed project lessons into structural guards, templates, and studio rules.
---

# Studio Postmortem

## Owner
`studio-producer`

## Procedure
1. Document **What Worked**, **What Failed**, and **Root Causes** in `games/<slug>/docs/postmortem.md`.
2. Encode recurring failure classes into mechanical guards (schema rule, `studio_cli.py` check, or starter-kit invariant) rather than prose-only reminders.
