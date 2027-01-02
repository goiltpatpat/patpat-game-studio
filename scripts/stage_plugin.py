#!/usr/bin/env python3
"""Stage a clean, allowlisted Patpat Game Studio distribution for Antigravity,
Claude Code, OpenAI Codex, and Cursor without local games, caches, or loader warnings.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import stat
import tempfile
import uuid
from pathlib import Path

from validate_plugin import validate_root

PACKAGE_ENTRIES = (
    ".agents/plugins",
    ".claude-plugin",
    ".codex-plugin",
    ".cursor-plugin",
    "LICENSE",
    "README.md",
    "adapters",
    "agents",
    "assets",
    "plugin.json",
    "scripts",
    "skills",
    "studio",
    "studio.yaml",
    "templates",
    "tools",
)
IGNORED_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    "dist",
    "build",
    "test-results",
    "playwright-report",
    ".playwright",
    ".vite",
}


class StageError(RuntimeError):
    """Raised when a plugin distribution cannot be staged safely."""


def paths_overlap(source: Path, target: Path) -> bool:
    source = source.resolve()
    target = target.resolve()
    return target == source or source in target.parents or target in source.parents


def link_entry_kind(path: Path) -> str | None:
    try:
        metadata = path.lstat()
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise StageError(f"unable to inspect path: {exc}") from exc

    if stat.S_ISLNK(metadata.st_mode):
        return "symlink"
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)
    if os.name == "nt" and getattr(metadata, "st_file_attributes", 0) & reparse_flag:
        return "Windows reparse point"
    return None


def reject_link_entries(path: Path) -> None:
    kind = link_entry_kind(path)
    if kind:
        raise StageError(f"package source contains a {kind}: {path}")
    if not path.is_dir():
        return
    for directory, dirnames, filenames in os.walk(path, topdown=True):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_NAMES)
        current = Path(directory)
        for name in (*dirnames, *sorted(filenames)):
            if name in IGNORED_NAMES:
                continue
            candidate = current / name
            kind = link_entry_kind(candidate)
            if kind:
                raise StageError(f"package source contains a {kind}: {candidate}")


def copy_entry(source: Path, destination: Path) -> None:
    reject_link_entries(source)
    if source.is_dir():
        ignore = shutil.ignore_patterns(*IGNORED_NAMES, "*.pyc", "*.pyo", "package-lock.json")
        shutil.copytree(source, destination, ignore=ignore)
    elif source.is_file():
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    else:
        raise StageError(f"missing package entry: {source}")


def file_inventory(root: Path) -> dict[str, str]:
    inventory: dict[str, str] = {}
    for directory, dirnames, filenames in os.walk(root, topdown=True):
        dirnames[:] = sorted(dirnames)
        current = Path(directory)
        for name in sorted(filenames):
            path = current / name
            kind = link_entry_kind(path)
            if kind:
                raise StageError(f"staged artifact contains a {kind}: {path}")
            inventory[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return inventory


def stage(source: Path, target: Path) -> dict[str, str]:
    raw_target = target.expanduser()
    if link_entry_kind(raw_target):
        raise StageError(f"stage target must not be a symlink or reparse point: {raw_target}")
    if raw_target.exists():
        raise StageError(f"stage target already exists: {raw_target}")
    source = source.resolve()
    target = raw_target.resolve()
    if paths_overlap(source, target):
        raise StageError("stage target must not overlap the source repository")
    if target.exists() or target.is_symlink():
        raise StageError(f"stage target already exists: {target}")

    errors = validate_root(source)
    if errors:
        raise StageError(f"source validation failed: {'; '.join(errors)}")

    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    temporary.mkdir()
    try:
        for relative in PACKAGE_ENTRIES:
            copy_entry(source / relative, temporary / relative)
        # Ensure repo-only docs/workspaces never leak into installed plugin bundle
        for forbidden in ("AGENTS.md", "CLAUDE.md", "games", "prototypes", "production", ".git"):
            if (temporary / forbidden).exists():
                raise StageError(f"repo-only entry leaked into staged plugin: {forbidden}")
        staged_errors = validate_root(temporary)
        if staged_errors:
            raise StageError(f"staged validation failed: {'; '.join(staged_errors)}")
        inventory = file_inventory(temporary)
        os.replace(temporary, target)
        return inventory
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def run_self_test(source: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="patpat-game-studio-stage-test-") as directory:
        root = Path(directory)
        target = root / "dist"
        inventory = stage(source, target)
        if not inventory:
            raise StageError("empty staged inventory")
        if (target / "AGENTS.md").exists() or (target / "games").exists():
            raise StageError("forbidden repo-only file entered staged bundle")
        if inventory != file_inventory(target):
            raise StageError("inventory drifted after atomic rename")
        try:
            stage(source, target)
        except StageError:
            pass
        else:
            raise StageError("stage overwrote an existing target")

        # Verify staged studio_cli.py executes cleanly
        import subprocess, sys

        cli_check = subprocess.run(
            [sys.executable, str(target / "tools" / "studio_cli.py"), "status"],
            capture_output=True,
            text=True,
            check=False,
        )
        if cli_check.returncode != 0:
            raise StageError(f"staged studio_cli.py status failed: {cli_check.stderr or cli_check.stdout}")

        # Verify staged Asset Forge CLI works standalone inside temp project
        forge_proj = root / "forge-smoke"
        forge_proj.mkdir()
        for cmd in (
            [sys.executable, str(target / "tools" / "studio_cli.py"), "doctor", "--project", str(forge_proj), "--json"],
            [sys.executable, str(target / "tools" / "studio_cli.py"), "forge", "pbr", "--project", str(forge_proj), "--material", "tech-deck", "--size", "32", "--out", "tex"],
            [sys.executable, str(target / "tools" / "studio_cli.py"), "forge", "mesh", "--project", str(forge_proj), "--archetype", "hero-bot", "--out", "hero.glb"],
            [sys.executable, str(target / "tools" / "studio_cli.py"), "forge", "sfx", "--project", str(forge_proj), "--preset", "jump", "--out", "jump.wav"],
            [sys.executable, str(target / "tools" / "studio_cli.py"), "forge", "inspect", str(forge_proj / "hero.glb"), "--max-tris", "2000"],
        ):
            r = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if r.returncode != 0:
                raise StageError(f"staged forge command failed ({cmd}): {r.stderr or r.stdout}")

        # Verify dangling symlink target is refused fail-closed
        dangling = root / "dangling-target"
        try:
            dangling.symlink_to(root / "redirected-output")
        except OSError:
            pass
        else:
            try:
                stage(source, dangling)
            except StageError:
                pass
            else:
                raise StageError("stage followed a dangling symlink target")
            if (root / "redirected-output").exists():
                raise StageError("stage created redirected output through dangling symlink")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    if args.self_test:
        run_self_test(source)
        print("Patpat Game Studio staging self-test passed.")
        return 0
    if args.target is None:
        parser.error("--target is required unless --self-test is used")
    inventory = stage(source, args.target.expanduser())
    print(f"Staged {len(inventory)} files into {args.target.expanduser().resolve()}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except StageError as exc:
        print(f"Staging failed: {exc}")
        raise SystemExit(1)
