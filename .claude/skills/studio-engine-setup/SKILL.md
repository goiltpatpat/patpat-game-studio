---
name: studio-engine-setup
description: Configure Tier 1 (Web TS+Vite, Godot 4) or Tier 2 (Unity 6, Unreal Engine 5) engine tooling, Co-op/MMO netcode tiers, headless CLI test runners, and build scripts.
---

# Studio Engine Setup

## Owner
`gameplay-engineer`

## Procedure
1. Check `studio.yaml` for the project's engine tier:
   - **Web (Tier 1):** `npm install`, `vitest`, `playwright` with SwiftShader Chromium flags (`--use-gl=angle --use-angle=swiftshader`).
   - **Godot 4 (Tier 1):** Verify `godot --version`, prime cache with `godot --headless --import --quit`, configure GUT (`-gexit`) or GdUnit4 (`--ignoreHeadlessMode`).
   - **Unity 6 (Tier 2):** Verify `unity` CLI / `unity mcp` and offline `dotnet build` against generated `.csproj`.
   - **Unreal Engine 5 (Tier 2 — Open World / AAA 3D):** Configure `Source/<Module>/`, World Partition, HLOD, and Unreal Automation Framework headless tests (pair with `/studio-large-scale-arch`).
2. **Multiplayer / Co-op Netcode Selection (Never default to STUN-only WebRTC P2P — 15–30% NAT failure rate):**
   - *Web Party / Jam:* **Playroom Kit** (zero backend)
   - *Web Turn-Based / Lobbies / Mid-Pace Co-op:* **PartyKit / Cloudflare Durable Objects** (serverless edge WebSockets)
   - *Web Fast Authoritative Action:* **Colyseus** (binary delta state sync)
   - *Steam 4-Player Co-op ("Friendslop"):* **Godot 4 (`MultiplayerSpawner` + `MultiplayerSynchronizer`) + `GodotSteam` (`SteamMultiplayerPeer`)** ($0 server bills, native Steam NAT relay)
   - *MMORPG / High-Concurrency:* Authoritative Zone Workers + AOI + ACID/CAS economy (`/studio-large-scale-arch`).
3. Pin exact dependency versions and confirm one smoke build + headless test exits `0`.
