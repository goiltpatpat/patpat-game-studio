<div align="center">

<img src="assets/logo.png" alt="Patpat Game Studio Logo" width="112" height="112" />

# PATPAT GAME STUDIO v2.2

**Single-Command, Zero-Bloat AI Game Development Studio Plugin**  
*Built for **Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, and **Agent Skills (`agentskills.io`)***

[![Studio CI](https://github.com/goiltpatpat/patpat-game-studio/actions/workflows/studio-ci.yml/badge.svg)](https://github.com/goiltpatpat/patpat-game-studio/actions/workflows/studio-ci.yml)
![Multi-Host Plugin](https://img.shields.io/badge/Plugin-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor-0ea5e9?style=flat)
![Single Command](https://img.shields.io/badge/Entry-%2Fgame--studio%20%C2%B7%20Zero%20Always--On%20Bloat-8b5cf6?style=flat)
![3D + 2D Starters](https://img.shields.io/badge/Starters-Web%203D%20(Three.js)%20%2B%20Web%202D%20%2B%20Godot%2FUnity%2FUE5%2FBevy-10b981?style=flat)

<br />

> **One Slash Command (`/game-studio`)** · **Crystallized Craft Lexicon** · **Built-In Asset, PBR & Character Forge Engine**  
> **Freedom Inside, Hard Oracles Outside** · **4-Shot 3D Visual QA & Anti-Slop Cold Evaluator** · **Zero Always-On Context Overhead**

</div>

---

## Why Patpat Game Studio v2.2?

Empirical research (*Anthropic: Harness Design*, *OpenAI: Harness Engineering*, *VIGA / BlenderGym*, and 2024–2026 persona-bloat studies) proves two things:
1. **Heavy personas, always-on rules, and 20-command developer menus stifle creativity and degrade frontier reasoning.**
2. **Solo builders self-praise mediocre prototypes unless paired with ruthless external verification and cold-context visual inspection.**

**Patpat Game Studio v2.2** turns that insight into a **portable multi-host plugin** that works in **any folder or existing game repo**:

- **One Command (`/game-studio` or `/patpat-game-studio`):** Zero always-on rules. Invoke once and the studio probes your repo & tools (`blender_blender`, Nano Banana `image-generator`, `unity`, `godot`, `playwright`), collaborates with 0–3 high-leverage creative taste questions, dynamically assembles only the specialists needed, and builds a real playable 2D or 3D game.
- **Zero Creativity Suppression:** No forced platformer defaults on cozy sims, no 15-question forms, no persona fluff. A concise, user-editable `design/creative-brief.md` adapts live as you playtest and steer.
- **First-Class 3D Production Pipeline:** Ships a turnkey `templates/web-3d-starter/` (Three.js + decoupled deterministic 3D `sim.ts` + 200-seed tunneling fuzzer + **4-Shot 3D Diagnostic Camera Rig** + micro-jitter z-fighting check + `renderer.info` `<100` draw calls & `<150 MB` CDP heap budgets) plus verified 2025–2026 open-source 3D tooling & **License Firewall**.
- **Self-Contained Cold Evaluator:** Dedicated strictly read-only `studio-evaluator` adapters for Antigravity, Claude Code, and Cursor challenge visual craft, playability, and perf budgets before Vertical Slice through Gold.

---

## Install Everywhere (Multi-Host Plugin)

### Google Antigravity
```bash
python3 scripts/stage_plugin.py --target /tmp/patpat-game-studio-dist
agy plugin validate /tmp/patpat-game-studio-dist --strict
agy plugin install /tmp/patpat-game-studio-dist
rm -rf /tmp/patpat-game-studio-dist
```
Then open **any** empty folder or existing game repo and type:
```text
/game-studio Build a stylized 3D grappling-hook island courier game
```

### Claude Code
```bash
claude plugin marketplace add goiltpatpat/patpat-game-studio
claude plugin install patpat-game-studio@patpat-game-studio
```

### OpenAI Codex
```bash
codex plugin marketplace add goiltpatpat/patpat-game-studio
codex plugin add patpat-game-studio@patpat-game-studio
```
Invoke with `$game-studio` or `$patpat-game-studio`.

### Cursor & Universal Agent Skills (`agentskills.io`)
- **Cursor:** Import `goiltpatpat/patpat-game-studio` via Cursor Plugin Customize (`.cursor-plugin/marketplace.json`).
- **Any Agent Skills Host:**
  ```bash
  npx skills add goiltpatpat/patpat-game-studio
  ```
- **Portable Agent Plugins v1.1 (`agent-plugins.org`):**
  ```bash
  python3 scripts/stage_agent_plugin.py --target /tmp/patpat-game-studio-portable
  ```

---

## Lean Progressive-Disclosure Skill Architecture

Only `/game-studio` (and alias `/patpat-game-studio`) are user-facing triggers. All 7 domain playbooks carry `disable-model-invocation: true`, `allow_implicit_invocation: false`, and strict byte-size caps so they load **only on demand**:

| Skill | Role |
| :--- | :--- |
| **`/game-studio`** *(alias `/patpat-game-studio`)* | Single-command Creative Director: repo/tool probe, 4-Rule Anti-Slop Craft Bar, adaptive co-creation, dynamic disjoint-file specialist teams |
| `studio-asset-forge` *(on-demand)* | Patpat's built-in 3-Tier Asset, PBR Material & Character Forge Engine (seamless PBR + ORM baker, binary `.glb` characters/props, Blender `bpy`, runtime `src/forge/`, `.glb` auditor) |
| `studio-3d-pipeline` *(on-demand)* | Three.js WebGPU/TSL, `tsl-textures`, R3F/Drei/Postprocessing, VIGA/BlenderGym closed-loop 3D, `TRELLIS.2`/`PartCrafter`/`UniRig`, License Firewall |
| `studio-game-craft` *(on-demand)* | Crystallized `craft-lexicon.md`, 15-Second Boot-to-Verb (xQc/Alt-F4 filter), Kishōtenketsu pacing, Feel/Juice, Procedural Audio (`ZzFX`/`Tone.js`/`Howler`), Anti-AI-UI-Slop HUDs |
| `studio-engine-bridges` *(on-demand)* | Web 3D & 2D, Godot 4 (`Coding-Solo/godot-mcp`, `func-godot`, `gdUnit4`, `GodotSteam`), Unity 6 (Official CLI + `CoplayDev`/`IvanMurzak` MCP, `UniTask`/`R3`), UE5 (`chongdashu/unreal-mcp`), Bevy (`avian`), Co-op/Open World/MMO |
| `studio-visual-qa` *(on-demand)* | Default-FAIL 200-seed & 3D tunneling fuzzer + Playwright `1280x720` **4-Shot 3D Contact Sheet** (`hero`, `orbit_3q`, `top_down`, `closeup`) + micro-jitter z-fighting + `renderer.info`/CDP budgets |
| `studio-evaluate` *(on-demand)* | Strictly `read-only` cold-context Skeptical Evaluator (`agents/studio-evaluator.md` + Claude/Cursor adapters) |
| `studio-ship` *(on-demand)* | Programmatic milestone gates (`gate-check`), Zero-Sum scope cuts, itch.io/Poki/CrazyGames/Steam checklists, postmortems |

---

## Verified 2025–2026 3D & Game-Dev Ecosystem (`studio/tech-stack-catalog.json`)

| Domain | Verified Open-Source Puzzle Pieces |
| :--- | :--- |
| **Web 3D & Shaders** | `mrdoob/three.js` (WebGPU/TSL), `pmndrs/react-three-fiber`, `pmndrs/drei`, `pmndrs/postprocessing`, `gkjohnson/three-gpu-pathtracer`, `BabylonJS/Babylon.js`, `playcanvas/engine`, `software-mansion/TypeGPU`, `gkjohnson/three-mesh-bvh`, `isaac-mason/recast-navigation-js`, `takram-design-engineering/three-geospatial`, `pixiv/three-vrm` |
| **Deterministic Physics & ECS** | `dimforge/rapier` (`@dimforge/rapier3d-deterministic`), `jrouwe/JoltPhysics` + `JoltPhysics.js`, `pmndrs/koota`, `hmans/miniplex`, `NateTheGreatt/bitECS` |
| **3D Asset Furnace & AI 3D** | `donmccurdy/glTF-Transform`, `zeux/meshoptimizer`, `KhronosGroup/KTX-Software`, `pmndrs/gltfjsx`, Official Blender Lab MCP (`blender_blender`), `DLR-RM/BlenderProc`, `princeton-vl/infinigen` *(non-GPL core)*, `microsoft/TRELLIS.2` (MIT), `wgsxm/PartCrafter` (MIT), `stepfun-ai/Step1X-3D` (Apache-2.0), `VAST-AI-Research/UniRig` (MIT) |
| **Native Engines & Level Tools** | `godotengine/godot` + `Coding-Solo/godot-mcp` + `func-godot` + `TrenchBroom` + `GodotSteam` + `Gut`/`gdUnit4`; Unity 6 CLI + `CoplayDev/unity-mcp` + `IvanMurzak/Unity-MCP` + `Cysharp/UniTask`/`R3`; UE5 + `chongdashu/unreal-mcp`; `bevyengine/bevy` + `Jondolf/avian`; `deepnight/ldtk`; `mapeditor/tiled` |
| **Procedural Audio** | `KilledByAPixel/ZzFX` + `ZzFXM`, `Tonejs/Tone.js`, `goldfire/howler.js` |
| **License Firewall** | Explicitly separates safe GPL authoring tools (Blender, TrenchBroom, Tiled) from blocked/restricted runtime deps (`lygia` non-commercial, `strudel` AGPL-3.0, community-licensed model weights) |

---

## Portable Studio CLI (`tools/studio_cli.py`)

Works from any directory via `--project <path>` (zero coupling to the plugin install folder):

```bash
python3 tools/studio_cli.py init-game --project /path/to/my-game --engine web-3d
python3 tools/studio_cli.py forge pbr --project /path/to/my-game --material stone-bricks --size 512 --out assets/tex/stone --register
python3 tools/studio_cli.py forge mesh --project /path/to/my-game --archetype stylized-biped --out assets/models/hero.glb --register
python3 tools/studio_cli.py forge inspect /path/to/my-game/assets/models/hero.glb --max-tris 15000
python3 tools/studio_cli.py checkpoint --project /path/to/my-game --label pre-swarm
python3 tools/studio_cli.py swarm-plan --project /path/to/my-game --slice sim:src/sim.ts --slice forge:src/forge
python3 tools/studio_cli.py gate-check --project /path/to/my-game prototype
python3 tools/studio_cli.py validate
```
