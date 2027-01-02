---
name: studio-engine-bridges
description: Multi-engine setup, deterministic 3D/2D physics and ECS architecture, MCP/CLI engine bridges (Web 3D/2D, Godot 4, Unity 6, Unreal 5, Bevy), and Co-op/Open World/MMORPG scaling blueprints.
disable-model-invocation: true
---

# Studio Engine Bridges & Scalable Game Architecture

## 1. Deterministic Simulation Core (Non-Negotiable Seam)

Across every engine, isolate pure simulation from rendering/DOM:
- Fixed timestep (`dt = 1/60s`, clamped accumulator `<= 0.25s`), seeded PRNG (`mulberry32`, never unseeded `Math.random()`).
- Canonical `InputFrame` inputs -> deterministic `step(dt)` -> render layer interpolates transforms (`prev`/`curr` by `alpha`).
- Expose `window.game` (`?manual=1&scene=<name>&seed=<n>`, `press`, `hold`, `step`, `events`, `camera`, `rendererInfo`) on Web so Vitest and Playwright drive gameplay deterministically.

## 2. Engine Selection & Verified Bridge Matrix

### Tier 1 — Web 3D (`web-3d`, Default Turnkey)
- **Starter:** `<plugin_root>/templates/web-3d-starter/` (Three.js + decoupled `src/sim.ts` + 4-shot camera rig + tunneling fuzz + Playwright visual QA).
- **Physics & ECS Upgrades:** `@dimforge/rapier3d-deterministic` (`dimforge/rapier`, Apache-2.0, supports `world.takeSnapshot()`) or `jrouwe/JoltPhysics.js` (MIT) + `pmndrs/koota` (ISC) / `hmans/miniplex` (MIT) / `NateTheGreatt/bitECS` (MPL-2.0, consume unmodified).
- **Optional Live Inspection:** `@playcanvas/editor-mcp-server` (for PlayCanvas) or Chrome DevTools MCP (`chrome-devtools-plugin`).

### Tier 1 — Web 2D (`web`, Turnkey)
- **Starter:** `<plugin_root>/templates/web-starter/` (11 battle-tested zero-dep TS core modules: RNG, Loop, Hook, Juice, SFX, Streamer, Save/Migration, Input, Thai/CJK i18n, Telemetry, ObjectPool).
- **Scale Up:** Promote to Phaser 4 or PixiJS v8 when sprite batching, tilemaps (`deepnight/ldtk`), or lighting demand it.

### Tier 1 — Godot 4 (`godot`, Best Native 3D for AI Agents)
- **Why:** Human-readable `.tscn`/`.tres`, built-in Jolt 3D physics, fast headless CLI (`godot --headless --import --quit`).
- **Testing & Bridges:** `bitwes/Gut` (GDScript) or `MikeSchulze/gdUnit4` (GDScript + C# 3D scene tests), `Coding-Solo/godot-mcp` (MIT) for live Editor/console debug loop, `func-godot/func_godot_plugin` (MIT) for TrenchBroom `.map` levels, `GodotSteam/GodotSteam` (MIT) for zero-server Steam NAT co-op.

### Tier 2 — Unity 6 (`unity`)
- **Primary Bridge:** Official Unity CLI + `com.unity.pipeline` (`unity status`, `unity command`, `unity recompile`, `unity mcp`, Unity Test Framework).
- **Optional IDE MCPs:** `CoplayDev/unity-mcp` (MIT) or `IvanMurzak/Unity-MCP` (Apache-2.0, RQL query/mutate for huge hierarchies).
- **Code Primitives:** `Cysharp/UniTask` + `Cysharp/R3` (MIT) for zero-alloc async/reactive C#.

### Tier 2 — Unreal Engine 5 (`unreal`)
- **Bridges:** Native UE5 Python Editor Scripting + Unreal Automation Framework CLI (`-unattended -NullRHI`) + `chongdashu/unreal-mcp` (MIT).
- **Large Worlds:** World Partition, HLODs, Nanite/Lumen budgets, Data Layers.

### Tier 2 — Bevy Rust (`bevy`)
- **Stack:** `bevyengine/bevy` + `Jondolf/avian` physics (MIT/Apache-2.0). Headless `App::update()` makes deterministic Rust simulation tests first-class.

## 3. AI, Camera, Narrative, Multiplayer & Open World Blueprints

Consult `<plugin_root>/studio/tech-stack-catalog.json` for verified MIT/Apache-2.0 picks:
- **Game AI & Narrative:** `Mugen87/yuka` (steering/FSM), `nikkorn/mistreevous` (MDSL Behavior Trees), `statelyai/xstate`, `limbonaut/limboai` (Godot 4, exclude CC-BY demo assets), `inkle/ink` + `y-lohse/inkjs` (headless narrative tests), `godot_dialogue_manager` (avoid non-MIT Yarn Spinner Godot addon).
- **3D Cameras & Profiling:** `yomotsu/camera-controls` (`fitToBox` + `colliderMeshes`), `pmndrs/ecctrl` (R3F+Rapier spring-arm), `ramokz/phantom-camera` (Godot 4), `N8python/n8ao` (CC0 SSAO), Three.js built-in `CSMShadowNode`, `RenaudRohlinger/stats-gl`.
- **2–4P Co-op & Rooms:** `dmotz/trystero` (serverless P2P WebRTC), `colyseus/colyseus` (authoritative delta sync), `cloudflare/partyserver` (Durable Objects — replaces sunsetting PartyKit Cloud), `geckosio/geckos.io` (UDP-style WebRTC), `GodotSteam`, `cBournhonesque/lightyear` (Bevy rollback/prediction).
- **Open World & MMORPG:** Spatial cell streaming, floating origin shifting (prevent FP32 jitter >4km), AI LOD tiers, authoritative zones with AOI, atomic anti-dupe economy, and headless bot load-soak testing.
