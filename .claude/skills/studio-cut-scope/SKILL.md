---
name: studio-cut-scope
description: Apply Zero-Sum scope control, evaluate Kill/Pivot criteria, and execute a clean cut-list to protect shipping quality.
---

# Studio Cut Scope

## Owner
`studio-producer` + `game-designer`

## Procedure
1. Compare current build against pre-committed **Kill Criteria** in `design/one-page-design.md`.
2. Choose explicitly: **Persevere**, **Pivot** (red-pen the One-Page Design), or **Kill**.
3. If past Vertical Slice, apply the **Zero-Sum Rule**: for any added feature, record an equal-weight cut in `studio-state.json` under `cut_list`.
4. Delete dead code/assets immediately so they cannot cause maintenance drag or Context Rot.
