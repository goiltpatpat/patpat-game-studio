"""Stdlib unittest suite enforcing Patpat Game Studio CLI guardrails."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = [sys.executable, str(ROOT / "tools" / "studio_cli.py")]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*CLI, *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class StudioCliGuardrailTests(unittest.TestCase):
    SLUG = "unit-smoke-game"

    def setUp(self) -> None:
        self._cleanup()

    def tearDown(self) -> None:
        self._cleanup()

    def _cleanup(self) -> None:
        for p in (
            ROOT / "games" / self.SLUG,
            ROOT / "production" / "qa" / "evidence" / self.SLUG,
        ):
            if p.exists():
                shutil.rmtree(p)

    def test_validate_passes_clean_studio(self) -> None:
        res = run_cli("validate")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("VALIDATION PASSED", res.stdout)

    def test_swarm_plan_enforces_disjoint_and_safe_paths(self) -> None:
        ok = run_cli(
            "swarm-plan",
            self.SLUG,
            "--slice",
            "physics:src/sim.ts,data/tuning.json",
            "--slice",
            "ui:src/main.ts",
            "--slice",
            "audio:src/core/sfx.ts",
            "--slice",
            "shader:src/render/shaders.ts",
            "--slice",
            "netcode:src/net/zone.ts",
            "--slice",
            "ai:src/ai/boss.ts",
        )
        self.assertEqual(ok.returncode, 0, ok.stdout)

        bad_cases = [
            ("--slice", "a:src/sim.ts", "--slice", "b:src/sim.ts"),
            ("--slice", "a:src/core", "--slice", "b:src/core/sfx.ts"),
            ("--slice", "a:src/HUD.ts", "--slice", "b:src/hud.ts"),
            ("--slice", "a:src//sim.ts", "--slice", "b:src/./sim.ts"),
            ("--slice", "a:src/core/*", "--slice", "b:src/main.ts"),
            ("--slice", "a:../escape.ts", "--slice", "b:src/main.ts"),
        ]
        for case in bad_cases:
            res = run_cli("swarm-plan", self.SLUG, *case)
            self.assertEqual(res.returncode, 1, f"Expected exit 1 for {case}, got {res.returncode}")

    def test_checkpoint_prunes_engine_caches_and_skips_dangling_symlinks(self) -> None:
        init = run_cli("init-game", self.SLUG, "--engine", "web", "--title", "Unit Smoke")
        self.assertEqual(init.returncode, 0, init.stdout)

        game_dir = ROOT / "games" / self.SLUG
        (game_dir / "Library").mkdir(parents=True, exist_ok=True)
        (game_dir / "Library" / "huge.bin").write_bytes(b"cache")
        (game_dir / "node_modules" / "pkg").mkdir(parents=True, exist_ok=True)
        (game_dir / "node_modules" / "pkg" / "index.js").write_text("x", encoding="utf-8")

        dangling = game_dir / "dangling-link"
        try:
            dangling.symlink_to(game_dir / "does-not-exist")
        except OSError:
            pass  # Ignore if OS disallows symlinks

        ckpt = run_cli("checkpoint", self.SLUG, "--label", "unit")
        self.assertEqual(ckpt.returncode, 0, ckpt.stdout + ckpt.stderr)

        receipts = sorted((ROOT / "production" / "qa" / "evidence" / self.SLUG / "checkpoints").glob("*.json"))
        self.assertEqual(len(receipts), 1)
        keys = set(json.loads(receipts[0].read_text(encoding="utf-8"))["files_sha256_16"].keys())
        self.assertFalse(any(k.startswith(("Library/", "node_modules/")) for k in keys))
        self.assertNotIn("dangling-link", keys)

        # Invalid slug traversal must fail closed
        bad_slug = run_cli("checkpoint", "../tools", "--label", "bad")
        self.assertEqual(bad_slug.returncode, 1)

    def test_gate_check_blocks_bypasses_and_passes_with_real_evidence(self) -> None:
        self.assertEqual(run_cli("init-game", self.SLUG, "--engine", "web").returncode, 0)
        # Default-FAIL must block
        self.assertEqual(run_cli("gate-check", self.SLUG, "prototype").returncode, 1)

        manifest_path = ROOT / "games" / self.SLUG / "verification-manifest.json"
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        for c in m["criteria"]:
            if c["milestone"] in ("concept", "prototype"):
                c["status"] = "passing"
            if c["id"] == "prototype-sim-tests":
                c["command"] = "npm test"
            if c["id"] == "prototype-visual-run":
                c["evidence_path"] = "/etc/hosts"
        manifest_path.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")

        # External evidence path bypass must fail
        self.assertEqual(run_cli("gate-check", self.SLUG, "prototype").returncode, 1)

        # Valid in-scope evidence must pass prototype
        ev_file = ROOT / "production" / "qa" / "evidence" / self.SLUG / "proto-01.png"
        ev_file.write_bytes(b"PNG-DATA")
        for c in m["criteria"]:
            if c["id"] == "prototype-visual-run":
                c["evidence_path"] = f"production/qa/evidence/{self.SLUG}/proto-01.png"
        manifest_path.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
        self.assertEqual(run_cli("gate-check", self.SLUG, "prototype").returncode, 0)

        # Vertical slice without cold_evaluator_passed must fail
        self.assertEqual(run_cli("gate-check", self.SLUG, "vertical-slice").returncode, 1)

        # Deleted milestone bypass on gold must fail
        m["criteria"] = [c for c in m["criteria"] if c["milestone"] == "concept"]
        m["cold_evaluator_passed"] = True
        manifest_path.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
        self.assertEqual(run_cli("gate-check", self.SLUG, "gold").returncode, 1)

    def test_add_agent_dynamic_specialist_syncs_all_three_hosts_and_validates(self) -> None:
        dyn_ro = "temp-shader-specialist"
        dyn_rw = "temp-netcode-specialist"
        created_agents = [dyn_ro, dyn_rw]
        try:
            # Invalid slug, duplicate core, newline injection, quote-only & empty fields must fail closed
            self.assertEqual(
                run_cli("add-agent", "../escape", "--role", "Bad", "--domain", "sec", "--mandate", "No").returncode,
                1,
            )
            self.assertEqual(
                run_cli("add-agent", "studio-producer", "--role", "Dup", "--domain", "prod", "--mandate", "Dup").returncode,
                1,
            )
            self.assertEqual(
                run_cli("add-agent", dyn_ro, "--role", "Line1\n---\nInject", "--domain", "sec", "--mandate", "No").returncode,
                1,
            )
            self.assertEqual(
                run_cli("add-agent", dyn_ro, "--role", '""', "--domain", "sec", "--mandate", "No").returncode,
                1,
            )
            self.assertEqual(
                run_cli("add-agent", dyn_ro, "--role", "   ", "--domain", "sec", "--mandate", "No").returncode,
                1,
            )

            # 1. Read-only dynamic specialist
            res_ro = run_cli(
                "add-agent",
                dyn_ro,
                "--role",
                "TSL Shader Specialist",
                "--domain",
                "shaders",
                "--mandate",
                "Author WebGPU/TSL shaders and audit frame budgets.",
                "--readonly",
            )
            self.assertEqual(res_ro.returncode, 0, res_ro.stdout + res_ro.stderr)
            claude_ro = (ROOT / ".claude" / "agents" / f"{dyn_ro}.md").read_text(encoding="utf-8")
            codex_ro = (ROOT / ".codex" / "agents" / f"{dyn_ro}.toml").read_text(encoding="utf-8")
            self.assertIn("tools:\n  - Read\n  - Glob\n  - Grep\n", claude_ro)
            self.assertIn('sandbox_mode = "read-only"', codex_ro)

            # Duplicate dynamic specialist must fail closed
            self.assertEqual(
                run_cli("add-agent", dyn_ro, "--role", "Dup", "--domain", "shaders", "--mandate", "Dup").returncode,
                1,
            )

            # 2. Default writable dynamic specialist
            res_rw = run_cli(
                "add-agent",
                dyn_rw,
                "--role",
                "Zone Netcode Architect",
                "--domain",
                "networking",
                "--mandate",
                "Implement authoritative zone replication and AOI.",
            )
            self.assertEqual(res_rw.returncode, 0, res_rw.stdout + res_rw.stderr)
            claude_rw = (ROOT / ".claude" / "agents" / f"{dyn_rw}.md").read_text(encoding="utf-8")
            codex_rw = (ROOT / ".codex" / "agents" / f"{dyn_rw}.toml").read_text(encoding="utf-8")
            self.assertNotIn("tools:\n", claude_rw)
            self.assertIn('sandbox_mode = "workspace-write"', codex_rw)

            self.assertEqual(run_cli("validate").returncode, 0)
        finally:
            for slug in created_agents:
                p = ROOT / ".agents" / "agents" / f"{slug}.md"
                if p.exists():
                    p.unlink()
            run_cli("sync-hosts")


if __name__ == "__main__":
    unittest.main()
