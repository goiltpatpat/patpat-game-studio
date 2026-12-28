---
name: studio-deep-research
description: Run multi-track creative and technical deep research to explore mechanics, worldbuilding, art/audio references, player psychology, and engine feasibility before synthesizing original game designs.
---

# Studio Deep Research (Creative & Technical Discovery Engine)

## Owner
`game-designer` + `tech-artist` + `gameplay-engineer` (orchestrated by `studio-producer`)

## Purpose
Equip **Patpat Game Studio** with a structured, multi-angle research & creative synthesis engine across **Google Antigravity**, **Claude Code**, and **OpenAI Codex**—turning raw curiosity, cultural inspiration, and technical questions into **original, grounded, high-craft game ideas and architectures**.

## Procedure

### 1. Orient & Decompose (3–5 Non-Overlapping Research Tracks)
Before designing a novel game or tackling an unfamiliar technical domain, split the inquiry into **3–5 orthogonal tracks** run in parallel (using `research` subagents on Antigravity, parallel Explore/subagents on Claude Code, or parallel `explorer` subagents on Codex):
1. **Core Loop & Genre Anatomy:** Dissect 3–5 category-defining benchmarks—extract why players stay hooked, what causes drop-off, and what untouched design space remains.
2. **Creative Worldbuilding, Aesthetics & Cultural Spark:** Research real-world history, folklore, architecture, lighting, typography, and soundscapes to craft an unmistakable visual & thematic identity (avoid generic tropes).
3. **Player Psychology, Feel & Streamability:** Identify the 3-second spectator hook, anticipation peaks, skill-ceiling vs. controlled-RNG balance, and shareable social/rivalry moments.
4. **Technical & Asset Feasibility:** Verify engine constraints, shader/netcode/streaming limits, CC0/procedural/Blender/Nano Banana asset pipelines, and realistic solo/small-team scope.

### 2. Primary-Source & Anti-Cloning Discipline
- Ground technical claims, benchmarks, and platform rules in **primary sources** (official docs, GDC postmortems, live code/repos)—mark unverified claims as `unknown` with the settling experiment.
- **Creative Transformation Rule (Zero Cloning):** Never copy an existing or unreleased game. Deconstruct mechanics into atomic primitives, then recombine with at least **2–3 original twists** (theme, verb twist, systemic interaction, or pacing shift) documented in an explicit **Originality Statement**.

### 3. Synthesize Into Actionable Studio Artifacts
Write the distilled findings to `games/<slug>/design/research-brief.md` (or the active artifact directory) containing:
- **2-Sentence Top-Line Synthesis**
- **3–5 Concrete Creative & Mechanical Puzzle Pieces** (with primary-source citations)
- **Originality & Anti-Cloning Transformation Table** (Inspiration -> Structural Principle -> Our Original Twist)
- **Concrete Scope / Risk Guardrails & Remaining Gaps**

### 4. Hand Off Directly Into Production
Feed the winning synthesis directly into `/studio-concept` (`design/one-page-design.md`) and `/studio-prototype` (15-minute playable greybox test).
