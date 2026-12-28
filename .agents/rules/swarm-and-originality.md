---
trigger: model_decision
description: Enforce disjoint-file parallel swarming, pre-swarm checkpoints, multimodal motion references, fresh-context resets, and strict IP originality / anti-cloning ethics.
---

# Swarm Discipline & Originality Rules

1. **Disjoint-File Swarming Only:** Never dispatch parallel writable subagents that touch overlapping files or parent/child directories. Always validate ownership with `python3 tools/studio_cli.py swarm-plan <slug> --slice ...` (must exit `0`) and run `checkpoint` before fanning out.
2. **Multimodal Motion & Feel First:** When tuning animations, physics arcs, or UI bugs, prefer inspecting a short video clip or screenshot (`read_file`) over guessing from vague prose.
3. **Break Loops via Fresh Context:** After 2 failed fix attempts on the same defect, stop iterating in a polluted context—persist state to manifests and hand off to a fresh-context specialist or `studio-evaluator`.
4. **Originality & Anti-Cloning Guard:** Study mechanics, pacing, and game feel *structurally* to build original IP. Never clone unreleased indie demos, rip copyrighted assets, or ship derivative copies of another developer's game.
