#!/usr/bin/env python3
"""Cross-host plugin contract validator for Patpat Game Studio v2.2.

Verifies lockstep version parity across Antigravity, Claude Code, OpenAI Codex,
and Cursor manifests, Agent Skills frontmatter compliance, Codex openai.yaml
policies, read-only evaluator adapters, zero always-on rule bloat, and asset integrity.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")

REQUIRED_MANIFESTS = (
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    ".cursor-plugin/plugin.json",
    ".cursor-plugin/marketplace.json",
)

ANTIGRAVITY_ALLOWED_TOP_LEVEL_KEYS = {
    "$schema",
    "name",
    "displayName",
    "description",
    "version",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

EXPECTED_SKILLS = {
    "game-studio",
    "patpat-game-studio",
    "studio-asset-forge",
    "studio-3d-pipeline",
    "studio-game-craft",
    "studio-engine-bridges",
    "studio-visual-qa",
    "studio-evaluate",
    "studio-ship",
}
ENTRY_SKILLS = {"game-studio", "patpat-game-studio"}
ENTRY_SKILL_MAX_BYTES = 6800
INTERNAL_SKILL_MAX_BYTES = 5200


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    fm: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


def validate_root(root: Path) -> list[str]:
    errors: list[str] = []
    root = root.resolve()

    # 1. Verify all multi-host plugin manifests exist and parse cleanly
    parsed: dict[str, dict] = {}
    for rel in REQUIRED_MANIFESTS:
        p = root / rel
        if not p.is_file():
            errors.append(f"Missing required plugin manifest: {rel}")
            continue
        try:
            parsed[rel] = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")

    # 2. Validate Antigravity root plugin.json strict field allowlist & logo
    agy = parsed.get("plugin.json")
    if agy is not None:
        unknown = sorted(set(agy.keys()) - ANTIGRAVITY_ALLOWED_TOP_LEVEL_KEYS)
        if unknown:
            errors.append(f"plugin.json contains unsupported top-level fields: {', '.join(unknown)}")
        logo = agy.get("logo")
        if not isinstance(logo, str) or not (root / logo).is_file():
            errors.append(f"plugin.json logo missing on disk: {logo!r}")
        prompts = agy.get("suggestedPrompts", [])
        if not isinstance(prompts, list) or len(prompts) != 3:
            errors.append("plugin.json should define exactly 3 suggestedPrompts")

    # 3. Verify lockstep name & version parity across all manifests
    versions: dict[str, str] = {}
    if agy:
        versions["plugin.json"] = str(agy.get("version", ""))
    if ".claude-plugin/plugin.json" in parsed:
        versions[".claude-plugin/plugin.json"] = str(parsed[".claude-plugin/plugin.json"].get("version", ""))
    if ".claude-plugin/marketplace.json" in parsed:
        plugins = parsed[".claude-plugin/marketplace.json"].get("plugins", [])
        if not plugins or not isinstance(plugins, list):
            errors.append(".claude-plugin/marketplace.json missing plugins[]")
        else:
            versions[".claude-plugin/marketplace.json"] = str(plugins[0].get("version", ""))
    if ".codex-plugin/plugin.json" in parsed:
        versions[".codex-plugin/plugin.json"] = str(parsed[".codex-plugin/plugin.json"].get("version", ""))
    if ".cursor-plugin/plugin.json" in parsed:
        versions[".cursor-plugin/plugin.json"] = str(parsed[".cursor-plugin/plugin.json"].get("version", ""))
    studio_yaml = root / "studio.yaml"
    if studio_yaml.is_file():
        m = re.search(r'^\s*version:\s*["\']?([0-9]+\.[0-9]+\.[0-9]+)["\']?', studio_yaml.read_text(encoding="utf-8"), re.M)
        versions["studio.yaml"] = m.group(1) if m else ""
    for starter_pkg in ("templates/web-starter/package.json", "templates/web-3d-starter/package.json"):
        sp = root / starter_pkg
        if sp.is_file():
            try:
                versions[starter_pkg] = str(json.loads(sp.read_text(encoding="utf-8")).get("version", ""))
            except json.JSONDecodeError:
                versions[starter_pkg] = ""

    distinct_versions = {v for v in versions.values() if v}
    if len(distinct_versions) != 1 or len(versions) < 8 or any(not v for v in versions.values()):
        errors.append(f"Version parity mismatch across manifests: {versions}")

    # 4. Zero always-on rule bloat check
    rules_dir = root / "rules"
    if rules_dir.exists() and any(rules_dir.iterdir()):
        errors.append("Plugin rules/ must remain empty to guarantee zero always-on ambient overhead")
    for legacy in (".agents/rules", ".agents/skills", ".agents/agents", ".claude/rules"):
        if (root / legacy).exists():
            errors.append(f"Legacy directory must not exist in v2.0 plugin layout: {legacy}")

    # 5. Canonical root skills/ contract check (agentskills.io + openai.yaml)
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        errors.append("Missing canonical root skills/ directory")
    else:
        found_skills = {p.parent.name for p in skills_dir.glob("*/SKILL.md")}
        missing_skills = sorted(EXPECTED_SKILLS - found_skills)
        if missing_skills:
            errors.append(f"Missing expected studio skill(s): {', '.join(missing_skills)}")
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            sname = skill_md.parent.name
            fm = parse_frontmatter(skill_md)
            if not SKILL_NAME_RE.fullmatch(sname):
                errors.append(f"Skill directory '{sname}' violates agentskills.io naming rules")
            if fm.get("name") != sname:
                errors.append(f"{skill_md.relative_to(root)} frontmatter name '{fm.get('name')}' != '{sname}'")
            desc = fm.get("description", "")
            if not desc or len(desc) > 1024:
                errors.append(f"{skill_md.relative_to(root)} missing/oversized description")
            if sname not in ENTRY_SKILLS and fm.get("disable-model-invocation") != "true":
                errors.append(f"Internal skill '{sname}' must set disable-model-invocation: true")
            raw_size = len(skill_md.read_text(encoding="utf-8").replace("\r\n", "\n").encode("utf-8"))
            max_bytes = ENTRY_SKILL_MAX_BYTES if sname in ENTRY_SKILLS else INTERNAL_SKILL_MAX_BYTES
            if raw_size > max_bytes:
                errors.append(f"Skill '{sname}' exceeds bloat ceiling ({raw_size} > {max_bytes} bytes)")
            openai_yaml = skill_md.parent / "agents" / "openai.yaml"
            if not openai_yaml.is_file():
                errors.append(f"Skill '{sname}' missing Codex metadata: {openai_yaml.relative_to(root)}")
            else:
                ytext = openai_yaml.read_text(encoding="utf-8")
                if "allow_implicit_invocation: false" not in ytext:
                    errors.append(f"{openai_yaml.relative_to(root)} must set allow_implicit_invocation: false")

    # 6. Native read-only evaluator + Claude/Cursor adapters
    required_agents = (
        "agents/studio-evaluator.md",
        "adapters/claude/agents/studio-evaluator.md",
        "adapters/cursor/agents/studio-evaluator.md",
    )
    for rel in required_agents:
        p = root / rel
        if not p.is_file():
            errors.append(f"Missing required evaluator agent adapter: {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        if rel == "agents/studio-evaluator.md" and "commandExecutionPolicy: sandbox" not in text:
            errors.append("agents/studio-evaluator.md must set commandExecutionPolicy: sandbox")
        if rel == "adapters/claude/agents/studio-evaluator.md" and "${CLAUDE_PLUGIN_ROOT}" not in text:
            errors.append("adapters/claude/agents/studio-evaluator.md must reference ${CLAUDE_PLUGIN_ROOT}")
        if rel == "adapters/cursor/agents/studio-evaluator.md" and "readonly: true" not in text:
            errors.append("adapters/cursor/agents/studio-evaluator.md must set readonly: true")

    # 7. Core plugin runtime payloads (portable CLI, catalogs, templates)
    for rel in (
        "tools/studio_cli.py",
        "tools/asset_forge.py",
        "studio/studio-brain.md",
        "studio/craft-lexicon.md",
        "studio/tech-stack-catalog.json",
        "studio/assets-catalog.json",
        "studio/templates/creative-brief.md",
        "templates/web-starter/src/sim.ts",
        "templates/web-3d-starter/src/sim.ts",
        "templates/web-3d-starter/src/render/scene.ts",
        "templates/web-3d-starter/src/forge/index.ts",
        "templates/web-3d-starter/src/forge/noise.ts",
        "templates/web-3d-starter/src/forge/pbr.ts",
        "templates/web-3d-starter/src/forge/character.ts",
        "templates/web-3d-starter/src/forge/props.ts",
    ):
        if not (root / rel).is_file():
            errors.append(f"Missing required studio payload: {rel}")

    return errors


def main() -> int:
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
    errors = validate_root(target)
    if errors:
        print("PLUGIN VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(f"PLUGIN VALIDATION PASSED: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
