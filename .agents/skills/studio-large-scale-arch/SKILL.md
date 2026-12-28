---
name: studio-large-scale-arch
description: Architect Open World (streaming cells, origin shifting, AI LOD, delta saves) and MMORPG (authoritative zones, AOI interest management, anti-dupe atomic economy, bot load soaking) games safely.
---

# Studio Large-Scale Architecture (Open World & MMORPG)

## Owner
`gameplay-engineer` + `studio-producer` + `qa-playtest-engineer`

## Scope Discipline Rule (Non-Negotiable)
Never build 50 zones or a full continent before proving the **1-Zone / 1-Chunk Vertical Slice**:
- **Open World Vertical Slice:** 2×2 streaming cells + Floating Origin shift test + persistent world-delta save + AI LOD transition + target FPS budget.
- **MMORPG Vertical Slice:** 1 Stateless Gateway + 1 Authoritative Zone Server + AOI Interest Management + Atomic Inventory/Trade transaction proof + **100+ headless soak bots** with zero crashes or item duplication.

## 1. Open World Engineering Blueprint
- **Recommended Engines:** **Unreal Engine 5** (World Partition, HLOD, Nanite/Lumen, Data Layers) · **Unity 6** (Addressables + DOTS/Entities) · **Godot 4** (Threaded `ResourceLoader` chunk streaming + VisibilityNotifier LODs).
- **Spatial Streaming & HLOD:** Partition the world into fixed grid cells (e.g., `256m–1024m`). Stream visual geometry, collision, and audio asynchronously; swap distant cells to Hierarchical LOD (HLOD) impostors.
- **Floating-Point Origin Shifting:** Shift world coordinates back near `(0, 0, 0)` whenever the player moves beyond `2–4 km` from origin to eliminate 32-bit float vertex jitter and physics instability.
- **World-State Delta Serialization:** Never serialize the entire static world. Persist only **diffs from base level state** (opened chests, defeated bosses, placed structures) keyed by deterministic entity IDs.
- **AI & Simulation LOD:** Full navmesh + behavior tree near the player; coarse statistical/abstract ticks for off-screen regions.

## 2. MMORPG & Authoritative Multiplayer Blueprint
- **Server-Authoritative Invariant:** The server owns movement validation, combat math, cooldowns, loot rolls, and inventory mutations. Clients send **intent**, never outcomes.
- **Network Topology:**
  - `Clients -> Edge/Gateway (Auth, Rate-Limit, Routing) -> Authoritative Zone/Instance Workers -> Persistent State Store (Postgres/Spanner + Redis/Cache)`
- **Area-of-Interest (AOI) Interest Management:** Partition each zone with a spatial hash / quadtree so a player only receives replication updates for entities within relevant radius (`O(k)` per player instead of `O(N^2)` broadcast collapse).
- **Client Experience:** Pair server authority with **Client-Side Prediction + Server Reconciliation** (local player) and **Entity Interpolation** (remote players, ~100ms render buffer).
- **Anti-Dupe Atomic Economy & Inventory (Critical):**
  - Every currency transfer, trade, auction, or loot pickup MUST execute inside a single **ACID transaction / Compare-And-Swap (CAS)** with an **immutable idempotency key** (`tx_id`).
  - Prove concurrency safety with overlapping duplicate-request tests before Alpha.
- **Automated Bot Load Soaking:** Before Beta, run headless bot swarms simulating **100–2,000 concurrent players** moving, fighting, trading, and crossing zone borders while asserting zero deadlocks, zero memory leaks, and stable tick rate (`>= 20–30 Hz` zone tick).
