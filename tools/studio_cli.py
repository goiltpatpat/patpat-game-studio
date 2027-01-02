#!/usr/bin/env python3
"""
Patpat Game Studio CLI v2.2 — Portable, zero-dependency Python 3.11+ CLI.

Cleanly separates PLUGIN_ROOT (read-only templates, schemas, catalogs) from
PROJECT_ROOT (--project <dir>, defaulting to standalone cwd or legacy games/<slug>).
Works identically whether run from the repository or from a global plugin install
on Antigravity, Claude Code, OpenAI Codex, or Cursor.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import posixpath
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def _validate_plugin_bundle(root: Path) -> list[str]:
    """Run full multi-host validator when available, or self-contained portable check."""
    validator_path = root / "scripts" / "validate_plugin.py"
    if validator_path.is_file():
        if str(validator_path.parent) not in sys.path:
            sys.path.insert(0, str(validator_path.parent))
        from validate_plugin import validate_root

        return list(validate_root(root))

    errors: list[str] = []
    manifest_path = root / "plugin.json"
    if not manifest_path.is_file():
        errors.append("Missing plugin.json")
    else:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if not manifest.get("name") or not manifest.get("version"):
                errors.append("plugin.json missing required 'name' or 'version'")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in plugin.json: {exc}")
    if not (root / "skills" / "game-studio" / "SKILL.md").is_file():
        errors.append("Missing skills/game-studio/SKILL.md")
    return errors

MILESTONES = ("concept", "prototype", "vertical-slice", "alpha", "beta", "gold")
COLD_EVALUATOR_MILESTONES = {"vertical-slice", "alpha", "beta", "gold"}
VALID_ENGINES = {"web-3d", "web", "godot", "unity", "unreal", "bevy"}
VALID_RIGORS = {"minimal", "standard", "full"}
APPROVED_LICENSES = {
    "CC0",
    "SIL-OFL",
    "MIT",
    "Apache-2.0",
    "BSD-3-Clause",
    "ISC",
    "Zlib",
    "Original-AI",
    "Original-Blender",
    "Original-Generated",
    "Original-Procedural",
}
CHECKPOINT_IGNORED_DIRS = {
    "node_modules",
    "dist",
    "build",
    "out",
    ".vite",
    "__pycache__",
    ".venv",
    ".git",
    ".godot",
    ".import",
    "Library",
    "Temp",
    "Obj",
    "Logs",
    "UserSettings",
    "Intermediate",
    "Saved",
    "Binaries",
    "DerivedDataCache",
    "target",
    "test-results",
    "playwright-report",
    ".playwright",
    "coverage",
}
CHECKPOINT_STAT_ONLY_BYTES = 10 * 1024 * 1024
SLUG_RE = re.compile(r"[a-z0-9][a-z0-9_-]{0,47}")


def _validate_slug(slug: str) -> str | None:
    cleaned = slug.strip().lower()
    return cleaned if SLUG_RE.fullmatch(cleaned) else None


def _resolve_target(
    slug_arg: str | None, project_arg: str | None
) -> tuple[str | None, Path | None, Path | None, str | None]:
    """Return (slug, game_dir, evidence_root, error)."""
    if project_arg:
        proj_dir = Path(project_arg).expanduser().resolve()
        slug = _validate_slug(slug_arg) if slug_arg else _validate_slug(proj_dir.name)
        if not slug:
            slug = "game-project"
        return slug, proj_dir, (proj_dir / "qa" / "evidence").resolve(), None

    if slug_arg:
        slug = _validate_slug(slug_arg)
        if not slug:
            return None, None, None, f"invalid game slug '{slug_arg}'"
        game_dir = (PLUGIN_ROOT / "games" / slug).resolve()
        ev_root = (PLUGIN_ROOT / "production" / "qa" / "evidence" / slug).resolve()
        return slug, game_dir, ev_root, None

    # Default to current working directory as standalone project
    cwd = Path.cwd().resolve()
    slug = _validate_slug(cwd.name) or "game-project"
    return slug, cwd, (cwd / "qa" / "evidence").resolve(), None


def _validate_game_manifests(game_dir: Path, errors: list[str]) -> None:
    slug = game_dir.name
    state_path = game_dir / "studio-state.json"
    if not state_path.is_file():
        errors.append(f"Game '{slug}' missing studio-state.json")
    else:
        try:
            st = json.loads(state_path.read_text(encoding="utf-8"))
            if st.get("schema_version") not in (1, 2):
                errors.append(f"Game '{slug}' studio-state.json schema_version must be 1 or 2")
            if st.get("engine") not in VALID_ENGINES:
                errors.append(f"Game '{slug}' studio-state.json invalid engine '{st.get('engine')}'")
            if st.get("rigor") not in VALID_RIGORS:
                errors.append(f"Game '{slug}' studio-state.json invalid rigor '{st.get('rigor')}'")
            if st.get("current_milestone") not in MILESTONES:
                errors.append(f"Game '{slug}' studio-state.json invalid milestone '{st.get('current_milestone')}'")
            if not isinstance(st.get("cut_list"), list):
                errors.append(f"Game '{slug}' studio-state.json missing list 'cut_list'")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {state_path}: {exc}")

    ver_path = game_dir / "verification-manifest.json"
    if not ver_path.is_file():
        errors.append(f"Game '{slug}' missing verification-manifest.json")
    else:
        try:
            vm = json.loads(ver_path.read_text(encoding="utf-8"))
            if vm.get("schema_version") not in (1, 2) or not isinstance(vm.get("criteria"), list):
                errors.append(f"Game '{slug}' verification-manifest.json missing schema_version/criteria")
            else:
                for c in vm["criteria"]:
                    if c.get("milestone") not in MILESTONES:
                        errors.append(f"Game '{slug}' criterion '{c.get('id')}' invalid milestone '{c.get('milestone')}'")
                    if c.get("status") not in {"failing", "passing"}:
                        errors.append(f"Game '{slug}' criterion '{c.get('id')}' invalid status '{c.get('status')}'")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {ver_path}: {exc}")

    asset_path = game_dir / "asset-manifest.json"
    if not asset_path.is_file():
        errors.append(f"Game '{slug}' missing asset-manifest.json")
    else:
        try:
            am = json.loads(asset_path.read_text(encoding="utf-8"))
            for asset in am.get("assets", []):
                if asset.get("license") not in APPROVED_LICENSES:
                    errors.append(
                        f"Game '{slug}' asset '{asset.get('id')}' has unapproved license '{asset.get('license')}'"
                    )
                if not isinstance(asset.get("budget_ok"), bool):
                    errors.append(f"Game '{slug}' asset '{asset.get('id')}' missing boolean 'budget_ok'")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {asset_path}: {exc}")


def cmd_validate(args: argparse.Namespace) -> int:
    errors: list[str] = _validate_plugin_bundle(PLUGIN_ROOT)

    # Ban unseeded Math.random() in both 2D and 3D starter simulation/core code
    for starter_name in ("web-starter", "web-3d-starter"):
        starter_src = PLUGIN_ROOT / "templates" / starter_name / "src"
        if not starter_src.is_dir():
            errors.append(f"Missing starter source dir: templates/{starter_name}/src")
            continue
        for ts_file in sorted(starter_src.rglob("*.ts")):
            for line in ts_file.read_text(encoding="utf-8").splitlines():
                stripped = line.lstrip()
                if stripped.startswith(("//", "/*", "*")):
                    continue
                if "Math.random(" in stripped:
                    errors.append(f"Unseeded Math.random() forbidden in {ts_file.relative_to(PLUGIN_ROOT)}")
                    break

    # Validate JSON files
    for json_rel in (
        "studio/tech-stack-catalog.json",
        "studio/assets-catalog.json",
        "studio/schemas/studio-state.schema.json",
        "studio/schemas/verification-manifest.schema.json",
        "studio/schemas/asset-manifest.schema.json",
        "templates/web-starter/package.json",
        "templates/web-3d-starter/package.json",
    ):
        p = PLUGIN_ROOT / json_rel
        if not p.is_file():
            errors.append(f"Missing required JSON file: {json_rel}")
        else:
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid JSON in {json_rel}: {exc}")

    # Validate target standalone project if passed, plus any monorepo games/
    if args.project:
        proj_dir = Path(args.project).expanduser().resolve()
        if proj_dir.is_dir():
            _validate_game_manifests(proj_dir, errors)
        else:
            errors.append(f"Project directory not found: {proj_dir}")

    games_dir = PLUGIN_ROOT / "games"
    if games_dir.is_dir():
        for game_dir in sorted(p for p in games_dir.iterdir() if p.is_dir()):
            _validate_game_manifests(game_dir, errors)

    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    skills_count = len(list((PLUGIN_ROOT / "skills").glob("*/SKILL.md")))
    print(
        f"VALIDATION PASSED: v2.2 multi-host plugin ({skills_count} skills, 4 host manifests, "
        "read-only evaluator adapters, 2D+3D starters, catalogs, and schemas verified)."
    )
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    skills = list((PLUGIN_ROOT / "skills").glob("*/SKILL.md"))
    print(f"Patpat Game Studio v2.2 | Entry: /game-studio | Skills: {len(skills)} | Plugin: {PLUGIN_ROOT}")

    targets: list[Path] = []
    if args.project:
        targets.append(Path(args.project).expanduser().resolve())
    else:
        cwd = Path.cwd().resolve()
        if (cwd / "studio-state.json").is_file():
            targets.append(cwd)
        games_dir = PLUGIN_ROOT / "games"
        if games_dir.is_dir():
            targets.extend(sorted(p for p in games_dir.iterdir() if p.is_dir()))

    if not targets:
        print("Active Games: none (run: /game-studio or studio_cli.py init-game --project . --engine web-3d)")
        return 0

    for g in targets:
        state_path = g / "studio-state.json"
        ver_path = g / "verification-manifest.json"
        state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
        ver = json.loads(ver_path.read_text(encoding="utf-8")) if ver_path.is_file() else {}
        criteria = ver.get("criteria", [])
        passing = sum(1 for c in criteria if c.get("status") == "passing")
        print(
            f"  - {g.name} ({state.get('engine', '?')}) | Milestone: {state.get('current_milestone', '?')} "
            f"| Criteria: {passing}/{len(criteria)} passing | Path: {g}"
        )
    return 0


def cmd_init_game(args: argparse.Namespace) -> int:
    if args.project:
        game_dir = Path(args.project).expanduser().resolve()
        slug = _validate_slug(args.slug) if args.slug else (_validate_slug(game_dir.name) or "game-project")
        ev_dir = game_dir / "qa" / "evidence"
        if (game_dir / "studio-state.json").exists():
            print(f"Game already initialized at: {game_dir}")
            return 1
    else:
        if not args.slug:
            print("Provide a game slug or --project <dir>.")
            return 1
        slug = _validate_slug(args.slug)
        if not slug:
            print(f"Invalid game slug '{args.slug}'. Use lowercase letters, digits, hyphens, or underscores.")
            return 1
        game_dir = PLUGIN_ROOT / "games" / slug
        ev_dir = PLUGIN_ROOT / "production" / "qa" / "evidence" / slug
        if game_dir.exists():
            print(f"Game directory already exists: {game_dir}")
            return 1

    title = args.title or slug.replace("-", " ").replace("_", " ").title()
    engine = args.engine

    (game_dir / "design").mkdir(parents=True, exist_ok=True)
    (game_dir / "data").mkdir(parents=True, exist_ok=True)
    ev_dir.mkdir(parents=True, exist_ok=True)
    gitkeep = ev_dir / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text("", encoding="utf-8")

    for tpl in ("creative-brief.md", "one-page-design.md", "art-bible.md"):
        src = PLUGIN_ROOT / "studio" / "templates" / tpl
        if src.is_file():
            dst = game_dir / "design" / tpl
            if not dst.exists():
                dst.write_text(src.read_text(encoding="utf-8").replace("<Game Title>", title), encoding="utf-8")

    if engine in ("web", "web-3d"):
        starter_dir = PLUGIN_ROOT / "templates" / ("web-3d-starter" if engine == "web-3d" else "web-starter")
        ignore = shutil.ignore_patterns("node_modules", "dist", "test-results", "playwright-report", ".vite")
        shutil.copytree(starter_dir, game_dir, dirs_exist_ok=True, ignore=ignore)

    studio_state = {
        "schema_version": 2,
        "slug": slug,
        "title": title,
        "engine": engine,
        "rigor": args.rigor,
        "current_milestone": "concept",
        "blockout_locked": False,
        "feature_frozen": False,
        "content_locked": False,
        "cut_list": [],
    }
    (game_dir / "studio-state.json").write_text(json.dumps(studio_state, indent=2) + "\n", encoding="utf-8")

    verification_manifest = {
        "schema_version": 2,
        "slug": slug,
        "cold_evaluator_passed": False,
        "criteria": [
            {
                "id": "concept-brief",
                "milestone": "concept",
                "description": "Living Creative Brief / One-Page Design completed with Core Loop and Visual/Audio Direction.",
                "status": "failing",
                "requires_visual_evidence": False,
                "evidence_path": None,
                "command": None,
            },
            {
                "id": "prototype-sim-tests",
                "milestone": "prototype",
                "description": "Deterministic fixed-timestep simulation and fuzz tests pass with exit code 0.",
                "status": "failing",
                "requires_visual_evidence": False,
                "evidence_path": None,
                "command": None,
            },
            {
                "id": "prototype-visual-run",
                "milestone": "prototype",
                "description": "Playable build launched at 1280x720 with zero console errors and inspected screenshot(s) in qa/evidence/.",
                "status": "failing",
                "requires_visual_evidence": True,
                "evidence_path": None,
                "command": None,
            },
            {
                "id": "vertical-slice-quality",
                "milestone": "vertical-slice",
                "description": "End-to-end slice meets Art Direction, Juice/Audio, Perf Budgets, and Cold Evaluator review.",
                "status": "failing",
                "requires_visual_evidence": True,
                "evidence_path": None,
                "command": None,
            },
            {
                "id": "alpha-feature-complete",
                "milestone": "alpha",
                "description": "Playable start-to-finish with Feature Freeze active.",
                "status": "failing",
                "requires_visual_evidence": True,
                "evidence_path": None,
                "command": None,
            },
            {
                "id": "beta-content-complete",
                "milestone": "beta",
                "description": "All content, audio, and Accessibility Basic Tier verified; Content Lock active.",
                "status": "failing",
                "requires_visual_evidence": True,
                "evidence_path": None,
                "command": None,
            },
            {
                "id": "gold-release-ready",
                "milestone": "gold",
                "description": "Zero P0/P1 bugs, platform release checklist complete, cold evaluator PASS.",
                "status": "failing",
                "requires_visual_evidence": True,
                "evidence_path": None,
                "command": None,
            },
        ],
    }
    (game_dir / "verification-manifest.json").write_text(
        json.dumps(verification_manifest, indent=2) + "\n", encoding="utf-8"
    )

    asset_manifest = {
        "schema_version": 2,
        "slug": slug,
        "assets": (
            [
                {
                    "id": "procedural-sfx-bank",
                    "path": "src/core/sfx.ts",
                    "type": "audio-sfx",
                    "license": "Original-Procedural",
                    "source": "Patpat Game Studio Procedural Web Audio",
                    "budget_ok": True,
                },
                *(
                    [
                        {
                            "id": "procedural-pbr-and-character-forge",
                            "path": "src/forge/index.ts",
                            "type": "pbr-and-character-forge",
                            "license": "Original-Procedural",
                            "source": "Patpat Game Studio Runtime Forge Engine",
                            "budget_ok": True,
                        }
                    ]
                    if engine == "web-3d"
                    else []
                ),
            ]
            if engine in ("web", "web-3d")
            else []
        ),
    }
    (game_dir / "asset-manifest.json").write_text(json.dumps(asset_manifest, indent=2) + "\n", encoding="utf-8")

    print(f"Initialized game '{slug}' ({engine}) at {game_dir}")
    return 0


def cmd_gate_check(args: argparse.Namespace) -> int:
    target = args.milestone
    if target not in MILESTONES:
        print(f"Unknown milestone '{target}'. Valid: {', '.join(MILESTONES)}")
        return 1

    slug, game_dir, expected_ev_root, err = _resolve_target(args.slug, args.project)
    if err or not game_dir or not expected_ev_root:
        print(f"GATE CHECK FAILED: {err}")
        return 1

    ver_path = game_dir / "verification-manifest.json"
    if not ver_path.is_file():
        print(f"Missing verification-manifest.json in {game_dir}")
        return 1

    manifest = json.loads(ver_path.read_text(encoding="utf-8"))
    target_idx = MILESTONES.index(target)
    required_milestones = list(MILESTONES[: target_idx + 1])
    required_set = set(required_milestones)

    failures: list[str] = []
    seen_milestones: set[str] = set()
    checked = 0
    base_for_rel = game_dir if args.project or not args.slug else PLUGIN_ROOT

    for c in manifest.get("criteria", []):
        m = c.get("milestone")
        if m not in required_set:
            continue
        seen_milestones.add(m)
        checked += 1
        cid = c.get("id", "<unnamed>")
        if c.get("status") != "passing":
            failures.append(f"[{m}] {cid}: status is '{c.get('status')}' (expected 'passing')")
            continue
        if c.get("requires_visual_evidence"):
            ev = c.get("evidence_path")
            if not ev or not isinstance(ev, str):
                failures.append(f"[{m}] {cid}: requires_visual_evidence=true but evidence_path is empty")
            else:
                ev_candidate = Path(ev).resolve() if Path(ev).is_absolute() else (base_for_rel / ev).resolve()
                if not ev_candidate.is_relative_to(expected_ev_root):
                    failures.append(
                        f"[{m}] {cid}: evidence_path '{ev}' must reside inside {expected_ev_root}"
                    )
                elif not ev_candidate.is_file() or ev_candidate.stat().st_size == 0:
                    failures.append(f"[{m}] {cid}: non-empty evidence file not found at '{ev}'")
        elif m != "concept" and not c.get("command"):
            failures.append(f"[{m}] {cid}: executable criterion missing 'command' receipt")

    for req_m in required_milestones:
        if req_m not in seen_milestones:
            failures.append(f"[{req_m}] missing required milestone criteria in verification-manifest.json")

    if target in COLD_EVALUATOR_MILESTONES and manifest.get("cold_evaluator_passed") is not True:
        failures.append(f"[{target}] cold_evaluator_passed must be true (run cold-context studio-evaluator review)")

    if failures:
        print(f"GATE CHECK FAILED ({slug} -> {target}):")
        for f in failures:
            print(f"  - {f}")
        return 1

    print(f"GATE CHECK PASSED ({slug} -> {target}): {checked}/{checked} criteria verified.")
    return 0


def _normalize_rel_path(raw: str) -> str | None:
    text = raw.strip().replace("\\", "/")
    if not text or text.startswith("/") or re.match(r"^[A-Za-z]:", text):
        return None
    if any(ch in text for ch in ("*", "?", "[", "]")):
        return None
    raw_parts = [p for p in text.split("/") if p]
    if ".." in raw_parts:
        return None
    norm = posixpath.normpath(text)
    if not norm or norm in (".", "..") or norm.startswith("/") or norm.startswith("../"):
        return None
    return norm


def _paths_overlap(a: str, b: str) -> bool:
    al = a.lower()
    bl = b.lower()
    if al == bl:
        return True
    return al.startswith(bl + "/") or bl.startswith(al + "/")


def cmd_swarm_plan(args: argparse.Namespace) -> int:
    slug, _, _, err = _resolve_target(args.slug, args.project)
    if err or not slug:
        print(f"SWARM PLAN FAILED: {err}")
        return 1

    slices: list[tuple[str, list[str]]] = []
    seen_roles: set[str] = set()

    for spec in args.slice:
        if ":" not in spec:
            print(f"SWARM PLAN FAILED: invalid slice '{spec}' (expected '<role>:<path1,path2>')")
            return 1
        role, raw_paths = spec.split(":", 1)
        role = role.strip()
        if not role or role in seen_roles:
            print(f"SWARM PLAN FAILED: empty or duplicate role '{role}'")
            return 1
        seen_roles.add(role)
        raw_items = [p.strip() for p in raw_paths.split(",") if p.strip()]
        if not raw_items:
            print(f"SWARM PLAN FAILED: role '{role}' has no target paths")
            return 1
        paths: list[str] = []
        for raw_p in raw_items:
            norm = _normalize_rel_path(raw_p)
            if norm is None:
                print(f"SWARM PLAN FAILED: role '{role}' has unsafe or glob path '{raw_p}'")
                return 1
            paths.append(norm)
        slices.append((role, paths))

    if len(slices) < 2:
        print("SWARM PLAN FAILED: provide at least 2 --slice entries to validate parallel ownership.")
        return 1

    conflicts: list[str] = []
    for i in range(len(slices)):
        role_a, paths_a = slices[i]
        for j in range(i + 1, len(slices)):
            role_b, paths_b = slices[j]
            for pa in paths_a:
                for pb in paths_b:
                    if _paths_overlap(pa, pb):
                        conflicts.append(f"{role_a} ('{pa}') <-> {role_b} ('{pb}')")

    if conflicts:
        print(f"SWARM PLAN FAILED ({slug}): overlapping file/directory ownership detected:")
        for c in conflicts:
            print(f"  - {c}")
        return 1

    total_paths = sum(len(p) for _, p in slices)
    print(f"SWARM PLAN PASSED ({slug}): {len(slices)} disjoint slices ({total_paths} paths) safe for parallel execution.")
    return 0


def cmd_checkpoint(args: argparse.Namespace) -> int:
    slug, game_dir, ev_root, err = _resolve_target(args.slug, args.project)
    if err or not game_dir or not ev_root:
        print(f"CHECKPOINT FAILED: {err}")
        return 1
    if not game_dir.is_dir():
        print(f"CHECKPOINT FAILED: game directory not found at {game_dir}")
        return 1

    label = re.sub(r"[^a-zA-Z0-9_-]+", "-", args.label).strip("-") or "manual"
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

    files_hash: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(game_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in CHECKPOINT_IGNORED_DIRS)
        base = Path(dirpath)
        for fname in sorted(filenames):
            fpath = base / fname
            if fpath.is_symlink() or not fpath.is_file():
                continue
            rel = fpath.relative_to(game_dir).as_posix()
            st = fpath.stat()
            if st.st_size > CHECKPOINT_STAT_ONLY_BYTES:
                files_hash[rel] = f"stat:{st.st_size}:{st.st_mtime_ns}"
            else:
                with fpath.open("rb") as fh:
                    files_hash[rel] = hashlib.file_digest(fh, "sha256").hexdigest()[:16]

    git_head = None
    res = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=game_dir,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode == 0:
        git_head = res.stdout.strip()

    ckpt_dir = ev_root / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = ckpt_dir / f"{ts}-{label}.json"
    receipt = {
        "schema_version": 2,
        "slug": slug,
        "label": label,
        "timestamp_utc": ts,
        "git_head": git_head,
        "file_count": len(files_hash),
        "files_sha256_16": files_hash,
    }
    ckpt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"CHECKPOINT SAVED ({slug}): {ckpt_path} ({len(files_hash)} files fingerprinted)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="studio_cli.py", description="Patpat Game Studio v2.2 Portable CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    pv = sub.add_parser("validate", help="Validate plugin manifests, starters, catalogs, and game manifests")
    pv.add_argument("--project", help="Optional standalone game directory to validate")
    pv.set_defaults(func=cmd_validate)

    ps = sub.add_parser("status", help="Show studio and active game status")
    ps.add_argument("--project", help="Optional standalone game directory")
    ps.set_defaults(func=cmd_status)

    pi = sub.add_parser("init-game", help="Scaffold a new 2D or 3D game project")
    pi.add_argument("slug", nargs="?", help="Game slug (optional when --project is set)")
    pi.add_argument("--project", help="Target standalone project directory (recommended in plugin mode)")
    pi.add_argument("--title", help="Display title")
    pi.add_argument("--engine", choices=sorted(VALID_ENGINES), default="web-3d")
    pi.add_argument("--rigor", choices=sorted(VALID_RIGORS), default="standard")
    pi.set_defaults(func=cmd_init_game)

    pg = sub.add_parser("gate-check", help="Programmatically enforce Default-FAIL milestone exit criteria")
    pg.add_argument("first", help="Milestone (with --project) or game slug (monorepo mode)")
    pg.add_argument("second", nargs="?", help="Milestone (monorepo mode)")
    pg.add_argument("--project", help="Standalone game project directory")
    pg.set_defaults(func=_dispatch_gate_check)

    psw = sub.add_parser("swarm-plan", help="Verify parallel worker file/dir slices are strictly disjoint")
    psw.add_argument("slug", nargs="?", help="Game slug (optional when --project is set)")
    psw.add_argument("--project", help="Standalone game project directory")
    psw.add_argument("--slice", action="append", required=True, help="Slice spec '<role>:<path1,path2>'")
    psw.set_defaults(func=cmd_swarm_plan)

    pc = sub.add_parser("checkpoint", help="Create a pre-swarm streaming SHA-256 snapshot receipt")
    pc.add_argument("slug", nargs="?", help="Game slug (optional when --project is set)")
    pc.add_argument("--project", help="Standalone game project directory")
    pc.add_argument("--label", default="pre-swarm", help="Checkpoint label")
    pc.set_defaults(func=cmd_checkpoint)

    pf = sub.add_parser("forge", help="Run Patpat Asset, PBR, 2D Sprite, Audio & Character Forge (pbr|mesh|sprite|sfx|bpy|inspect)")
    pf.add_argument("forge_args", nargs=argparse.REMAINDER, help="Arguments forwarded to tools/asset_forge.py")
    pf.set_defaults(func=cmd_forge)

    pd = sub.add_parser("doctor", help="Fast one-call probe of host tools, project state, and studio capabilities")
    pd.add_argument("--project", help="Target project directory (defaults to cwd)")
    pd.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON")
    pd.set_defaults(func=cmd_doctor)

    return p


def cmd_doctor(args: argparse.Namespace) -> int:
    t0 = time.perf_counter()
    proj = Path(args.project).expanduser().resolve() if args.project else Path.cwd().resolve()

    plugin_version = "2.2.0"
    pj = PLUGIN_ROOT / "plugin.json"
    if pj.is_file():
        try:
            plugin_version = str(json.loads(pj.read_text(encoding="utf-8")).get("version", plugin_version))
        except json.JSONDecodeError:
            pass

    pkg_text = ""
    pkg_json = proj / "package.json"
    if pkg_json.is_file():
        try:
            pkg_text = pkg_json.read_text(encoding="utf-8")
        except OSError:
            pass

    # Single-pass PATH lookup (avoids repeated WSL /mnt/c stat storms across 15 probes)
    wanted_names = {
        "python3", "python", "git", "node", "npm", "npx", "playwright",
        "blender", "godot", "godot4", "unity", "Unity", "unity-editor",
        "cargo", "gltf-transform", "butler",
    }
    wanted_with_exe = wanted_names | {f"{n}.exe" for n in wanted_names} | {f"{n}.cmd" for n in wanted_names}
    path_hits: dict[str, str] = {}
    for d in os.environ.get("PATH", "").split(os.pathsep):
        if not d:
            continue
        try:
            with os.scandir(d) as it:
                for entry in it:
                    ename = entry.name
                    if ename in wanted_with_exe:
                        stem = ename[:-4] if ename.lower().endswith((".exe", ".cmd")) else ename
                        if stem not in path_hits and entry.is_file():
                            path_hits[stem] = entry.path
        except OSError:
            continue

    def _bin_path(names: tuple[str, ...], local_rel: str | None = None, pkg_hint: tuple[str, ...] = ()) -> tuple[bool, str | None]:
        for name in names:
            found = path_hits.get(name)
            if found:
                return True, found
        if local_rel:
            for suffix in ("", ".cmd", ".exe"):
                cand = proj / f"{local_rel}{suffix}"
                if cand.is_file():
                    return True, str(cand)
        if pkg_hint and any(h in pkg_text for h in pkg_hint):
            return True, "package.json"
        return False, None

    probe_specs = (
        ("python3", ("python3", "python"), None, ()),
        ("git", ("git",), None, ()),
        ("node", ("node",), None, ()),
        ("npm", ("npm",), None, ()),
        ("npx", ("npx",), None, ()),
        ("playwright", ("playwright",), "node_modules/.bin/playwright", ('"@playwright/test"', '"playwright"')),
        ("blender", ("blender",), None, ()),
        ("godot", ("godot", "godot4"), None, ()),
        ("unity", ("unity", "Unity", "unity-editor"), None, ()),
        ("cargo", ("cargo",), None, ()),
        ("gltf-transform", ("gltf-transform",), "node_modules/.bin/gltf-transform", ('"@gltf-transform/cli"',)),
        ("butler", ("butler",), None, ()),
    )

    tools_info: dict[str, dict] = {}
    for key, names, local_rel, hint in probe_specs:
        avail, path = _bin_path(names, local_rel, hint)
        entry: dict = {"available": avail, "path": path}
        if key == "python3":
            entry["available"] = True
            entry["path"] = path or sys.executable
            entry["version"] = platform.python_version()
        tools_info[key] = entry

    detected_engines: list[str] = []
    if not proj.exists():
        proj_state = "missing"
    else:
        if (proj / "studio-state.json").is_file():
            proj_state = "patpat-game"
        elif (proj / "games").is_dir() and (proj / "plugin.json").is_file():
            proj_state = "multi-game"
        elif not any(proj.iterdir()):
            proj_state = "empty"
        else:
            proj_state = "existing-repo"

        if any(tok in pkg_text for tok in ('"three"', '"@react-three/fiber"', '"@babylonjs/core"', '"babylonjs"', '"playcanvas"')):
            detected_engines.append("web-3d")
        elif pkg_json.is_file() or (proj / "index.html").is_file():
            detected_engines.append("web")
        if (proj / "project.godot").is_file():
            detected_engines.append("godot")
        if (proj / "ProjectSettings" / "ProjectVersion.txt").is_file():
            detected_engines.append("unity")
        if any(proj.glob("*.uproject")):
            detected_engines.append("unreal")
        cargo_toml = proj / "Cargo.toml"
        if cargo_toml.is_file() and "bevy" in cargo_toml.read_text(encoding="utf-8", errors="ignore"):
            detected_engines.append("bevy")

    native_engines = [e for e in ("godot", "unity") if tools_info[e]["available"]]
    if tools_info["cargo"]["available"]:
        native_engines.append("bevy")

    report = {
        "schema_version": 1,
        "plugin": {"root": str(PLUGIN_ROOT), "version": plugin_version},
        "host": {"os": platform.system().lower(), "arch": platform.machine(), "python": platform.python_version()},
        "project": {
            "path": str(proj),
            "state": proj_state,
            "detected_engines": detected_engines,
            "git": (proj / ".git").exists(),
            "manifests": {
                "studio_state": (proj / "studio-state.json").is_file(),
                "verification_manifest": (proj / "verification-manifest.json").is_file(),
                "asset_manifest": (proj / "asset-manifest.json").is_file(),
            },
        },
        "tools": tools_info,
        "capabilities": {
            "offline_forge": (PLUGIN_ROOT / "tools" / "asset_forge.py").is_file(),
            "web_build": tools_info["node"]["available"] and tools_info["npm"]["available"],
            "visual_qa_playwright": tools_info["playwright"]["available"],
            "blender_headless": tools_info["blender"]["available"],
            "native_engines": native_engines,
            "asset_optimization": tools_info["gltf-transform"]["available"],
            "itch_publish": tools_info["butler"]["available"],
        },
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }

    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        avail_list = [k for k, v in tools_info.items() if v["available"]]
        miss_list = [k for k, v in tools_info.items() if not v["available"]]
        print(f"Patpat Game Studio Doctor v{plugin_version} ({report['host']['os']}/{report['host']['arch']}, {report['elapsed_ms']}ms)")
        print(f"  Project : {proj} [{proj_state}] engines={detected_engines or ['none']}")
        print(f"  Ready   : {', '.join(avail_list) or 'none'}")
        print(f"  Missing : {', '.join(miss_list) or 'none'}")
        print(f"  Forge   : offline PBR/GLB/Sprite/SFX={'ready' if report['capabilities']['offline_forge'] else 'missing'} | web_build={report['capabilities']['web_build']}")
    return 0


def cmd_forge(args: argparse.Namespace) -> int:
    tools_dir = PLUGIN_ROOT / "tools"
    if str(tools_dir) not in sys.path:
        sys.path.insert(0, str(tools_dir))
    import asset_forge

    return int(asset_forge.main(list(args.forge_args)))


def _dispatch_gate_check(args: argparse.Namespace) -> int:
    if args.second is None:
        args.slug = None
        args.milestone = args.first
    else:
        args.slug = args.first
        args.milestone = args.second
    return cmd_gate_check(args)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
