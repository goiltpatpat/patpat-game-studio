<div align="center">

# PATPAT GAME STUDIO

**Evidence-Driven, AI-Native Game Development Studio**  
*Built for **Google Antigravity**, **Claude Code**, and **OpenAI Codex***

[![Studio CI](https://github.com/goiltpatpat/patpat-game-studio/actions/workflows/studio-ci.yml/badge.svg)](https://github.com/goiltpatpat/patpat-game-studio/actions/workflows/studio-ci.yml)
![Tri-Host Native](https://img.shields.io/badge/Tri--Host-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex-0ea5e9?style=flat)
![Architecture](https://img.shields.io/badge/Cabal-8%20Specialists%20%C2%B7%2020%20Skills%20%C2%B7%208%20Rules-8b5cf6?style=flat)
![CLI](https://img.shields.io/badge/Studio%20CLI-Python%203.11%2B%20stdlib-10b981?style=flat)
![Web Starter](https://img.shields.io/badge/Web%20Starter-TS%20%C2%B7%20Vite%20%C2%B7%20Vitest%20%C2%B7%20Playwright-f59e0b?style=flat)

<br />

> **Elastic Cabal Architecture (8 Core + Unlimited Dynamic Specialists)** · **Default-FAIL Deterministic QA** · **Unbounded Disjoint-File Swarming**  
> **Built-in Game Feel, Procedural Audio, Streamer Mode, Resilient Save/Input/Thai i18n, 200-Seed Fuzzer & Open World / MMORPG Blueprints**

</div>

---

## Why Patpat Game Studio?

Most AI game-studio templates drown models in 40–50 overlapping persona prompts and unchecked markdown checklists. Empirical research (*Anthropic: Building Effective Agents & Harness Design*, *UC Berkeley MAST*, *Chroma Context Rot*, *Pei et al. EMNLP*) proves that persona bloat degrades reasoning accuracy and triggers premature *"it works!"* claims.

**Patpat Game Studio** pairs elite indie studio craft (**Supergiant Games**, **Valve Cabal**, **Vlambeer**, ***Celeste***, **Stone Librande**, **xQc Filter / Streamer-First Design**) with **mechanical, fail-closed verification**:

| Pillar | What It Solves | How Patpat Enforces It |
| :--- | :--- | :--- |
| **Elastic Cabal (8 Core + Dynamic)** | Keeps base context lean while scaling to any genre/complexity | 8 permanent Core owners + Lead can dynamically spawn unlimited specialists (`add-agent` / ephemeral swarm) gated by `swarm-plan` |
| **Default-FAIL Verification** | Prevents prose-only *"looks good!"* hallucinations | Every criterion starts `failing`; only `exit 0` + `1280x720` visual proof + cold-context `studio-evaluator` flips status |
| **Disciplined Vibe-Swarm** | Captures 15-min prototype speed without Hour-3 collapse | `checkpoint` (streaming SHA-256) + `swarm-plan` (blocks overlapping slices fail-closed) + pure `src/sim.ts` |
| **Tri-Host Single Source of Truth** | Zero drift across AI coding tools & Windows/WSL | Canonical `.agents/` synced byte-for-byte to `.claude/` and `.codex/agents/*.toml` via `sync-hosts` |
| **Ship-Ready Craft Built In** | Closes Day-1 indie failure modes out of the box | Save/migration, KB+Gamepad+Touch input, Thai `Intl.Segmenter` i18n, Streamer Mode, iOS audio, 200-seed fuzzer |

---

## How the Studio Works

### 1. End-to-End Lifecycle & Default-FAIL Milestone Gates

```mermaid
flowchart LR
    A["1. Research & Concept<br/>/studio-deep-research<br/>/studio-concept"] --> G1{"gate-check concept"}
    G1 --> B["2. Greybox Prototype<br/>/studio-prototype"]
    B --> G2{"gate-check prototype"}
    G2 --> C["3. Vertical Slice<br/>/studio-grow<br/>/studio-vertical-slice"]
    C --> EV["Cold-Context<br/>studio-evaluator"]
    EV --> G3{"gate-check vertical-slice"}
    G3 --> D["4. Alpha<br/>Feature Freeze"]
    D --> E["5. Beta<br/>Content Lock"]
    E --> F["6. Gold & Ship<br/>/studio-polish-ship"]
```

### 2. Elastic Disjoint-File Swarm Workflow (8 Core + Dynamic Specialists)

```mermaid
flowchart TD
    BRIEF["Director Brief<br/>(Text, Sketch, or 5-15s Motion Video)"] --> PROD["studio-producer<br/>(Orchestrator)"]
    PROD --> GD["game-designer<br/>(One-Page Design + tuning.json)"]
    GD --> CKPT["CLI: checkpoint --label pre-swarm"]
    CKPT --> PLAN["CLI: swarm-plan (Fail-Closed Disjoint Check)"]

    PLAN --> ENG["gameplay-engineer<br/>(src/sim.ts & core)"]
    PLAN --> ART["tech-artist<br/>(Art Bible, Nano Banana, Blender, CC0)"]
    PLAN --> AUD["audio-juice-engineer<br/>(Hitstop, Shake, Procedural SFX)"]
    PLAN --> LVL["level-narrative-designer<br/>(Levels, Pacing, Thai/Global i18n)"]

    ENG & ART & AUD & LVL --> QA["qa-playtest-engineer<br/>(200-Seed Fuzz + Playwright 1280x720)"]
    QA --> EVAL["studio-evaluator<br/>(Read-Only Cold-Context Audit)"]
    EVAL -->|"PASS"| GATE["CLI: gate-check & Advance"]
```

### 3. Tri-Host Native Architecture (Single Source of Truth)

```mermaid
flowchart LR
    SSOT[".agents/ + AGENTS.md + studio.yaml<br/>(Single Source of Truth)"] --> CLI["tools/studio_cli.py<br/>sync-hosts & validate"]
    CLI --> AGY["Google Antigravity<br/>AGENTS.md · .agents/ · /swarm · Nano Banana · Blender MCP"]
    CLI --> CLD["Claude Code<br/>CLAUDE.md · .claude/agents · .claude/skills · .claude/rules"]
    CLI --> CDX["OpenAI Codex<br/>AGENTS.md · .agents/skills · .codex/agents/*.toml"]
```

---

## Quick Start (30 Seconds)

```bash
# 1. Clone & verify studio integrity across all 3 hosts
git clone https://github.com/goiltpatpat/patpat-game-studio.git
cd patpat-game-studio
python3 tools/studio_cli.py validate

# 2. Scaffold a new game project (web | godot | unity | unreal)
python3 tools/studio_cli.py init-game neon-drifter --engine web

# 3. Open in Antigravity, Claude Code, or OpenAI Codex and run:
#    /studio-deep-research <genre / world / mechanic spark>
#    /studio-concept <your game idea>
#    /studio-prototype
#    /studio-next
```

---

## The 8 Cabal Specialists

| Specialist | Domain | Core Responsibility |
| :--- | :--- | :--- |
| **`studio-producer`** | Production | Milestone pacing, Blockout Lock, Alpha Feature Freeze, Beta Content Lock, Zero-Sum Scope |
| **`game-designer`** | Design | Stone Librande One-Page Design, Core Loop, numeric Feel Invariants, xQc Filter, Kill Criteria |
| **`gameplay-engineer`** | Engineering | Pure `src/sim.ts`, fixed `1/60s` loop, `mulberry32` RNG, `window.game` hook, Co-op & Open World/MMO |
| **`tech-artist`** | Art & Shaders | Art Bible, figure-ground contrast, Nano Banana 2D, Blender MCP/CLI 3D, CC0 catalog, zero emoji art |
| **`audio-juice-engineer`** | Audio & Feel | Hitstop, damped screenshake (+ toggle), recoil, squash & stretch, iOS-safe procedural Web Audio SFX |
| **`level-narrative-designer`** | Content & i18n | Blockout-lock levels, 60s zero-wall onboarding, Thai/CJK `Intl.Segmenter` & localized string tables |
| **`qa-playtest-engineer`** | QA & Access | 200-seed headless monkey-fuzzer, Playwright SwiftShader `1280x720` Run-and-Observe, Accessibility audit |
| **`studio-evaluator`** | Independent Review | **Strict `read-only`** cold-context auditor (`Read/Glob/Grep` on Claude, `sandbox_mode="read-only"` on Codex) |

---

## 20 Composable Lifecycle Skills

| Phase | Skills |
| :--- | :--- |
| **Discovery & Concept** | `/studio-start` · `/studio-deep-research` · `/studio-concept` · `/studio-next` |
| **Build & Iterate** | `/studio-prototype` · `/studio-vibe-swarm` · `/studio-grow` · `/studio-vertical-slice` · `/studio-engine-setup` |
| **Craft & Scale** | `/studio-juice` · `/studio-art-pipeline` · `/studio-audio-pipeline` · `/studio-streamability` · `/studio-large-scale-arch` |
| **Verify & Ship** | `/studio-qa-verify` · `/studio-accessibility` · `/studio-gate-check` · `/studio-cut-scope` · `/studio-polish-ship` · `/studio-postmortem` |

---

## Production Web Starter Kit (`templates/web-starter/`)

Every `init-game <slug> --engine web` ships with **12 battle-tested, zero-dependency TypeScript modules** verified in CI:

| Module | What It Provides |
| :--- | :--- |
| `src/sim.ts` | Pure, DOM-free deterministic simulation shared by `main.ts`, `sim.test.ts`, and `fuzz.test.ts` |
| `src/core/rng.ts` | Deterministic `mulberry32` PRNG (`Math.random()` is banned by `studio_cli.py validate`) |
| `src/core/loop.ts` | Fixed `1/60s` accumulator, `0.25s` delta clamp, manual stepping, `visibilitychange` tab-pause reset |
| `src/core/hook.ts` | `window.game` Playwright test hook (`?manual=1&scene=<name>&seed=<n>`, `press`, `hold`, `step`, `events`) |
| `src/core/juice.ts` | Hitstop frames, damped screenshake (with accessibility intensity scale), coyote & input-buffer timers |
| `src/core/sfx.ts` | Procedural Web Audio SFX with pitch jitter, iOS 16.4+ `audioSession = 'playback'`, safe `interrupted` resume |
| `src/core/streamer.ts` | Runtime Streamer Mode (`F9`), DMCA-safe flag, privacy masking, OBS/9:16 safe HUD rect, UTC daily seeds |
| `src/core/save.ts` | `SafeStorage` (`SecurityError`/`QuotaExceededError` RAM fallback), FNV-1a checksum, dual-slot backup, `v1->v2` migrations |
| `src/core/input.ts` | Unified KB + Mouse + Gamepad API (scaled radial deadzone `0.15`, dynamic glyphs) + Touch + `clearKeys()` on blur |
| `src/core/i18n.ts` | Thai/CJK `Intl.Segmenter` (`word` wrap + `grapheme` typewriter reveal), parameterized strings, pseudo-localization |
| `src/core/telemetry.ts` | GDPR/ePrivacy-safe RAM-only ephemeral `sessionId`, opt-in default `false`, death-heatmap ring buffer, JSON export |
| `src/core/pool.ts` | Zero-allocation fixed-capacity `ObjectPool<T>` with O(1) acquire & swap-remove release (eliminates GC stutter) |

---

## Studio CLI (`tools/studio_cli.py`) & GitHub Actions CI

```bash
python3 tools/studio_cli.py sync-hosts                                        # Sync .agents/ -> .claude/ & .codex/agents/
python3 tools/studio_cli.py add-agent <name> --role "..." --domain ... --mandate "..."  # Add dynamic specialist & sync all 3 hosts
python3 tools/studio_cli.py validate                                          # Byte-for-byte mirror, schema, TOML & rule check
python3 tools/studio_cli.py status                                            # Live studio & active game milestone dashboard
python3 tools/studio_cli.py init-game <slug> --engine <web|godot|unity|unreal>
python3 tools/studio_cli.py checkpoint <slug> --label pre-swarm               # Streaming SHA-256 snapshot (prunes engine caches)
python3 tools/studio_cli.py swarm-plan <slug> --slice a:src/sim.ts --slice b:src/ui.ts
python3 tools/studio_cli.py gate-check <slug> <concept|prototype|vertical-slice|alpha|beta|gold>
```

**Automated GitHub Actions CI (`.github/workflows/studio-ci.yml`)** runs 4 jobs (3 core jobs on every push & PR + Conventional PR Title check on PRs):
1. **`pr-governance`** — Validates Conventional Commit PR titles (`feat:`, `fix:`, `ci:`, `docs:`, etc.)
2. **`studio-governance`** — `studio_cli.py validate` + stdlib CLI guardrail `unittest` suite
3. **`starter-kit-qa`** — `tsc --noEmit` + Vitest + 200-seed invariant fuzzer + Vite production build
4. **`starter-e2e-visual`** — Headless Chromium Playwright E2E (`tests/e2e/smoke.spec.ts`) at `1280x720` with SwiftShader WebGL + CDP `<150MB` heap check

---

## Supported Engine Tiers & Honest Readiness

| Tier | Engine / Stack | Primary Use | Readiness Today |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Turnkey)** | **Web 2D (TS + Vite + Canvas2D / Phaser / PixiJS)** | Arcade, roguelike, rapid web & itch.io/Poki/CrazyGames | **Turnkey Starter Included** (12 core modules, Vitest + 200-seed fuzz, Playwright CDP E2E) |
| **Tier 1 (Scaffold)** | **Godot 4.x (GDScript / C#)** | Cross-platform desktop, Steam Deck, 4P Co-op (`GodotSteam`) | **Architecture, Gates & CLI Scaffolding** (bring your `project.godot` + GUT/GdUnit4) |
| **Tier 2 (Scaffold)** | **Unity 6 (C# + `unity` CLI / `unity mcp`)** | Commercial 3D, mobile, console | **Architecture, Gates & CLI Scaffolding** (bring your Unity project + UTF) |
| **Tier 2 (AAA / Large Scale)** | **Unreal Engine 5 (C++ / Blueprints)** | Open World (World Partition/HLOD) & MMORPG | **Architecture, Gates & CLI Scaffolding** (`/studio-large-scale-arch`; bring your `.uproject`) |

---

## Repository Layout

```text
patpat-game-studio/
├── AGENTS.md                        # Master Studio Contract (Antigravity + OpenAI Codex)
├── CLAUDE.md                        # Claude Code Entry Point (@AGENTS.md + host bridge)
├── studio.yaml                      # Single source of truth for engine & rigor defaults
├── .github/workflows/studio-ci.yml  # 4-job GitHub Actions CI (PR Title, Governance, Starter QA, Playwright CDP E2E)
├── .agents/                         # Canonical Single Source of Truth (8 agents, 20 skills, 8 rules)
├── .claude/                         # Auto-synced Claude Code mirror (agents, skills, rules)
├── .codex/agents/                   # Auto-synced OpenAI Codex TOML subagents
├── studio/                          # CC0/OFL asset catalog, 3 JSON schemas, 5 studio templates
├── templates/web-starter/           # Turnkey TS+Vite starter kit (12 core modules + Fuzz + CDP E2E)
├── tests/                           # Stdlib unittest suite for tools/studio_cli.py guardrails
├── tools/studio_cli.py              # Zero-dependency Python 3.11+ Studio CLI & gate enforcer
├── games/                           # Active game projects scaffolded via studio_cli.py
├── prototypes/                      # 15-minute disposable greybox toys
└── production/qa/evidence/          # Retained 1280x720 Run-and-Observe screenshots & checkpoints
```
