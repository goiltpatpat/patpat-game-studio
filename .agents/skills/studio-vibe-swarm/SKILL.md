---
name: studio-vibe-swarm
description: Run high-velocity AI-native game prototyping with Multimodal Video/Motion Prompting, 15-minute disposable toys, Elastic Disjoint-File Swarming, and Fresh-Context Handoffs.
---

# Studio Vibe-Swarm (Disciplined AI-Native Game Dev)

## Owner
`studio-producer` + `gameplay-engineer` + `tech-artist`

## Philosophy
Combine the **14-minute playable-prototype velocity** of live AI vibe coding with **hard structural guardrails** that prevent the "Hour-3 Spaghetti Collapse", unmanaged swarm file collisions, and token burnouts.

## Procedure

### 1. Multimodal "Show, Don't Tell" Intake
When describing movement physics, dodge rolls, combat feel, or UI bugs in prose is ambiguous:
- Ask for or inspect a **5–15s video clip** (`read_file` with `VideoOptions`) or **annotated screenshot/sketch** (`ImageOptions`).
- Extract concrete numeric targets from the reference before editing:
  - Frame counts for **wind-up / active / recovery**
  - Trajectory arc, peak velocity, and easing curve
  - Visual contrast and camera response
- Encode those numbers in `data/tuning.json` so feel tuning stays data-driven.

### 2. The 15-Minute Disposable Toy Loop (Sunk-Cost Liberation)
- Build new experimental verbs inside `prototypes/<slug>/` first.
- Play-test immediately via Run-and-Observe (`1280x720`).
- If the core 30-second verb does not feel fun, **kill or reset the prototype ruthlessly** — never patch a broken core premise for hours.

### 3. Elastic Cabal & Unbounded Disjoint-File Swarming (Anti-Chaos Protocol)
There is **no artificial cap** on swarm size or specialist roles: whenever the Lead Agent (`studio-producer` or parent orchestrator) determines that specialized domain logic or parallel throughput will meaningfully improve quality or velocity, it may **dynamically design and spawn any specialist** (ephemerally via `define_subagent` / `invoke_subagent` / `/swarm` / Claude or Codex subagents, or persistently via `python3 tools/studio_cli.py add-agent <name> --role ... --domain ... --mandate ...`).

To keep large swarms 100% collision-free:
1. **Checkpoint First:** Commit or stash uncommitted working-tree changes in Git when rollback is needed, then run `python3 tools/studio_cli.py checkpoint <slug> --label pre-swarm` to record a SHA-256 file snapshot receipt (plus current `git HEAD` if present) under `production/qa/evidence/<slug>/checkpoints/`.
2. **Validate Disjoint Ownership (Any `N` Slices):** Run:
   ```bash
   python3 tools/studio_cli.py swarm-plan <slug> \
     --slice physics:src/core/physics.ts,data/tuning.json \
     --slice hud:src/ui/hud.ts \
     --slice audio:src/core/sfx.ts \
     --slice shader:src/render/shaders.ts
   ```
   If any two slices overlap (same file or parent/child directory), `swarm-plan` fails closed (`exit 1`). Do NOT spawn parallel writers until `swarm-plan` exits `0`.
3. **4-Field Specialist Contract & Immediate Merge:** Every dynamically spawned worker receives explicit `Role`, `Owned Files`, `Done Criteria`, and `Verification Check` (review/audit specialists remain strictly `read-only`). After workers return, run `npm test`, `npm run build`, and `python3 tools/studio_cli.py validate` before the next wave.

### 4. Fresh-Context / Cross-Session Handoff (Break Context Rot)
- If a bug or feel tweak fails **twice** in the same session, **stop patching in a polluted context**.
- Persist exact state into `studio-state.json` and `verification-manifest.json`, then dispatch a fresh-context worker or `studio-evaluator` (`patpat-reviewer`) with only the artifact packet.
