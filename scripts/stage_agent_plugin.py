#!/usr/bin/env python3
"""Emit a portable Agent Plugins v1.1 (agent-plugins.org) artifact from Patpat Game Studio."""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
import uuid
from pathlib import Path

from stage_plugin import StageError, copy_entry, link_entry_kind, paths_overlap
from validate_plugin import validate_root

PORTABLE_ENTRIES = (
    "LICENSE",
    "README.md",
    "assets",
    "skills",
    "studio",
    "studio.yaml",
    "templates",
    "tools",
)


def build_agent_plugin_manifest(source: Path) -> dict:
    base = json.loads((source / "plugin.json").read_text(encoding="utf-8"))
    return {
        "$schema": "https://agent-plugins.org/schemas/1.1.0/plugin.schema.json",
        "name": base["name"],
        "version": base["version"],
        "description": base["description"],
        "author": base.get("author", {"name": "Patpat Game Studio maintainers"}),
        "homepage": base.get("homepage", "https://github.com/goiltpatpat/patpat-game-studio"),
        "repository": base.get("repository", "https://github.com/goiltpatpat/patpat-game-studio"),
        "license": "MIT",
        "skills": "./skills/",
    }


def stage_portable(source: Path, target: Path) -> Path:
    raw_target = target.expanduser()
    if link_entry_kind(raw_target):
        raise StageError(f"target must not be a symlink or reparse point: {raw_target}")
    if raw_target.exists():
        raise StageError(f"target already exists: {raw_target}")
    source = source.resolve()
    target = raw_target.resolve()
    if paths_overlap(source, target):
        raise StageError("target must not overlap source")
    if target.exists() or target.is_symlink():
        raise StageError(f"target already exists: {target}")
    errors = validate_root(source)
    if errors:
        raise StageError(f"source validation failed: {'; '.join(errors)}")

    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    tmp.mkdir()
    try:
        for rel in PORTABLE_ENTRIES:
            copy_entry(source / rel, tmp / rel)
        manifest = build_agent_plugin_manifest(source)
        (tmp / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        tmp.rename(target)
        return target
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


def run_self_test(source: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="patpat-game-studio-portable-test-") as directory:
        out = stage_portable(source, Path(directory) / "agent-plugin")
        manifest = json.loads((out / "plugin.json").read_text(encoding="utf-8"))
        if manifest.get("$schema") != "https://agent-plugins.org/schemas/1.1.0/plugin.schema.json":
            raise StageError("unexpected portable schema")
        if not (out / "skills" / "game-studio" / "SKILL.md").is_file():
            raise StageError("missing skills/game-studio/SKILL.md in portable bundle")
        if (out / ".claude-plugin").exists() or (out / "adapters").exists():
            raise StageError("host-specific adapters leaked into portable bundle")

        # Verify portable studio_cli.py works without scripts/
        import subprocess, sys

        for cmd in ("status", "validate"):
            res = subprocess.run(
                [sys.executable, str(out / "tools" / "studio_cli.py"), cmd],
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode != 0:
                raise StageError(f"portable studio_cli.py {cmd} failed: {res.stderr or res.stdout}")

        forge_proj = Path(directory) / "portable-forge"
        forge_proj.mkdir()
        res_mesh = subprocess.run(
            [sys.executable, str(out / "tools" / "asset_forge.py"), "mesh", "--project", str(forge_proj), "--archetype", "stylized-biped", "--out", "biped.glb"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res_mesh.returncode != 0:
            raise StageError(f"portable asset_forge.py mesh failed: {res_mesh.stderr or res_mesh.stdout}")
        res_sfx = subprocess.run(
            [sys.executable, str(out / "tools" / "asset_forge.py"), "sfx", "--project", str(forge_proj), "--preset", "pickup", "--out", "pickup.wav"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res_sfx.returncode != 0:
            raise StageError(f"portable asset_forge.py sfx failed: {res_sfx.stderr or res_sfx.stdout}")

        # Verify dangling symlink target is refused fail-closed
        dangling = Path(directory) / "dangling-portable-target"
        try:
            dangling.symlink_to(Path(directory) / "redirected-portable")
        except OSError:
            pass
        else:
            try:
                stage_portable(source, dangling)
            except StageError:
                pass
            else:
                raise StageError("stage_portable followed a dangling symlink target")
            if (Path(directory) / "redirected-portable").exists():
                raise StageError("stage_portable created redirected output through dangling symlink")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    if args.self_test:
        run_self_test(source)
        print("Portable Agent Plugins v1.1 staging self-test passed.")
        return 0
    if args.target is None:
        parser.error("--target is required unless --self-test is used")
    out = stage_portable(source, args.target.expanduser())
    print(f"Staged portable Agent Plugin into {out}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except StageError as exc:
        print(f"Portable staging failed: {exc}")
        raise SystemExit(1)
