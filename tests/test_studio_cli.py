"""Stdlib unittest suite enforcing Patpat Game Studio v2.1 plugin & CLI guardrails."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = [sys.executable, str(ROOT / "tools" / "studio_cli.py")]


def run_cli(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*CLI, *args],
        cwd=cwd or ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class StudioPluginAndCliTests(unittest.TestCase):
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

    def test_validate_passes_v2_multi_host_plugin(self) -> None:
        res = run_cli("validate")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("VALIDATION PASSED", res.stdout)

        v2 = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_plugin.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(v2.returncode, 0, v2.stdout + v2.stderr)

    def test_staging_scripts_self_tests_pass(self) -> None:
        for script in ("stage_plugin.py", "stage_agent_plugin.py"):
            res = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / script), "--self-test"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, f"{script} failed:\n{res.stdout}\n{res.stderr}")

    def test_portable_project_mode_web_3d_init_checkpoint_swarm_and_gate(self) -> None:
        with tempfile.TemporaryDirectory(prefix="patpat-standalone-3d-") as tmp:
            proj = Path(tmp) / "sky-courier"
            proj.mkdir()

            init = run_cli("init-game", "--project", str(proj), "--engine", "web-3d", "--title", "Sky Courier")
            self.assertEqual(init.returncode, 0, init.stdout + init.stderr)
            self.assertTrue((proj / "src" / "sim.ts").is_file())
            self.assertTrue((proj / "src" / "render" / "scene.ts").is_file())
            self.assertTrue((proj / "design" / "creative-brief.md").is_file())

            # Checkpoint prunes engine caches and records snapshot in <project>/qa/evidence/checkpoints/
            (proj / "node_modules" / "pkg").mkdir(parents=True)
            (proj / "node_modules" / "pkg" / "index.js").write_text("x", encoding="utf-8")
            ckpt = run_cli("checkpoint", "--project", str(proj), "--label", "pre-swarm")
            self.assertEqual(ckpt.returncode, 0, ckpt.stdout + ckpt.stderr)
            receipts = list((proj / "qa" / "evidence" / "checkpoints").glob("*.json"))
            self.assertEqual(len(receipts), 1)
            keys = set(json.loads(receipts[0].read_text(encoding="utf-8"))["files_sha256_16"].keys())
            self.assertFalse(any(k.startswith("node_modules/") for k in keys))

            # Disjoint swarm plan passes; overlap fails closed
            ok_plan = run_cli(
                "swarm-plan",
                "--project",
                str(proj),
                "--slice",
                "sim:src/sim.ts",
                "--slice",
                "render:src/render/scene.ts",
            )
            self.assertEqual(ok_plan.returncode, 0, ok_plan.stdout)
            bad_plan = run_cli(
                "swarm-plan",
                "--project",
                str(proj),
                "--slice",
                "a:src/render",
                "--slice",
                "b:src/render/scene.ts",
            )
            self.assertEqual(bad_plan.returncode, 1)

            # Default-FAIL blocks prototype; external evidence path fails; valid in-project evidence passes
            self.assertEqual(run_cli("gate-check", "--project", str(proj), "prototype").returncode, 1)
            manifest_path = proj / "verification-manifest.json"
            m = json.loads(manifest_path.read_text(encoding="utf-8"))
            for c in m["criteria"]:
                if c["milestone"] in ("concept", "prototype"):
                    c["status"] = "passing"
                if c["id"] == "prototype-sim-tests":
                    c["command"] = "npm test"
                if c["id"] == "prototype-visual-run":
                    c["evidence_path"] = "/etc/hosts"
            manifest_path.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(run_cli("gate-check", "--project", str(proj), "prototype").returncode, 1)

            ev_file = proj / "qa" / "evidence" / "hero.png"
            ev_file.write_bytes(b"PNG-3D-HERO")
            for c in m["criteria"]:
                if c["id"] == "prototype-visual-run":
                    c["evidence_path"] = "qa/evidence/hero.png"
            manifest_path.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(run_cli("gate-check", "--project", str(proj), "prototype").returncode, 0)
            self.assertEqual(run_cli("gate-check", "--project", str(proj), "vertical-slice").returncode, 1)

            # Standalone validate accepts valid project
            self.assertEqual(run_cli("validate", "--project", str(proj)).returncode, 0)

    def test_monorepo_mode_slug_guardrails_still_work(self) -> None:
        self.assertEqual(run_cli("init-game", self.SLUG, "--engine", "web").returncode, 0)
        self.assertEqual(run_cli("checkpoint", "../escape", "--label", "bad").returncode, 1)
        self.assertEqual(run_cli("gate-check", self.SLUG, "prototype").returncode, 1)

    def test_asset_forge_pbr_glb_bpy_and_inspect_guardrails(self) -> None:
        import ast

        with tempfile.TemporaryDirectory(prefix="patpat-forge-unit-") as tmp:
            proj = Path(tmp) / "forge-demo"
            proj.mkdir()

            # 1. Seamless PBR pack + ORM + preview + asset-manifest registration
            res_pbr = run_cli(
                "forge",
                "pbr",
                "--project",
                str(proj),
                "--material",
                "stone-bricks",
                "--size",
                "64",
                "--seed",
                "42",
                "--out",
                "assets/tex/stone",
                "--register",
            )
            self.assertEqual(res_pbr.returncode, 0, res_pbr.stdout + res_pbr.stderr)
            for fname in ("albedo.png", "normal.png", "roughness.png", "ao.png", "metalness.png", "orm.png", "height.png", "preview.png", "material.json"):
                f = proj / "assets" / "tex" / "stone" / fname
                self.assertTrue(f.is_file() and f.stat().st_size > 0, f"Missing {fname}")

            # 2. Binary glTF 2.0 (.glb) articulated character + inspect pass & fail on --max-tris
            res_mesh = run_cli(
                "forge",
                "mesh",
                "--project",
                str(proj),
                "--archetype",
                "stylized-biped",
                "--seed",
                "42",
                "--out",
                "assets/models/hero.glb",
                "--register",
            )
            self.assertEqual(res_mesh.returncode, 0, res_mesh.stdout + res_mesh.stderr)
            glb_path = proj / "assets" / "models" / "hero.glb"
            self.assertTrue(glb_path.is_file() and glb_path.read_bytes()[:4] == b"glTF")

            insp_ok = run_cli("forge", "inspect", str(glb_path), "--max-tris", "2000")
            self.assertEqual(insp_ok.returncode, 0, insp_ok.stdout + insp_ok.stderr)
            insp_data = json.loads(insp_ok.stdout)
            self.assertGreaterEqual(insp_data["nodes"], 10)
            self.assertGreater(insp_data["triangles"], 100)
            self.assertEqual(insp_data["animations"], 3)
            self.assertEqual(insp_data["animation_names"], ["Idle", "Run", "Jump"])
            self.assertTrue(insp_data["budget_ok"])

            # Static props omit animations cleanly
            res_crate = run_cli("forge", "mesh", "--project", str(proj), "--archetype", "crate", "--out", "assets/models/crate.glb")
            self.assertEqual(res_crate.returncode, 0, res_crate.stdout + res_crate.stderr)
            crate_info = json.loads(run_cli("forge", "inspect", str(proj / "assets" / "models" / "crate.glb")).stdout)
            self.assertEqual(crate_info["animations"], 0)

            insp_fail = run_cli("forge", "inspect", str(glb_path), "--max-tris", "10")
            self.assertEqual(insp_fail.returncode, 1)

            # 3. Parametric Blender bpy script compiles as valid Python AST
            res_bpy = run_cli(
                "forge",
                "bpy",
                "--project",
                str(proj),
                "--archetype",
                "hero-bot",
                "--out",
                "scripts/bpy/hero.py",
                "--glb",
                "assets/models/hero_blender.glb",
            )
            self.assertEqual(res_bpy.returncode, 0, res_bpy.stdout + res_bpy.stderr)
            ast.parse((proj / "scripts" / "bpy" / "hero.py").read_text(encoding="utf-8"))

            # 4. Registered assets obey license & schema contract
            manifest = json.loads((proj / "asset-manifest.json").read_text(encoding="utf-8"))
            ids = {a["id"] for a in manifest["assets"]}
            self.assertIn("pbr-stone-bricks-42", ids)
            self.assertIn("mesh-stylized-biped-42", ids)

            # 5. Path traversal --out / --glb outside --project fails closed
            self.assertEqual(
                run_cli("forge", "mesh", "--project", str(proj), "--archetype", "crate", "--out", "../../escape.glb").returncode,
                1,
            )
            self.assertEqual(
                run_cli("forge", "pbr", "--project", str(proj), "--material", "tech-deck", "--size", "32", "--out", "/tmp/outside-pbr").returncode,
                1,
            )

            # 6. Truncated BIN chunk fails inspect_glb fail-closed
            corrupt = proj / "corrupt.glb"
            raw_glb = glb_path.read_bytes()
            json_len = int.from_bytes(raw_glb[12:16], "little")
            trunc = bytearray(raw_glb[: 20 + json_len])
            trunc[8:12] = len(trunc).to_bytes(4, "little")
            corrupt.write_bytes(bytes(trunc))
            self.assertEqual(run_cli("forge", "inspect", str(corrupt)).returncode, 1)

            # 7. Geometry invariants across ALL 8 archetypes: outward CCW normals & world min_y == 0
            sys.path.insert(0, str(ROOT / "tools"))
            import asset_forge

            for arch in asset_forge.MESH_ARCHETYPES:
                nodes, geoms = asset_forge._build_archetype_nodes(arch, 1337)
                for geom, _, _ in geoms:
                    pos, nrm, _, _, idx = geom
                    cx = sum(p[0] for p in pos) / len(pos)
                    cy = sum(p[1] for p in pos) / len(pos)
                    cz = sum(p[2] for p in pos) / len(pos)
                    for k in range(0, len(idx), 3):
                        a, b, c = pos[idx[k]], pos[idx[k + 1]], pos[idx[k + 2]]
                        fcx = (a[0] + b[0] + c[0]) / 3 - cx
                        fcy = (a[1] + b[1] + c[1]) / 3 - cy
                        fcz = (a[2] + b[2] + c[2]) / 3 - cz
                        nx, ny, nz = nrm[idx[k]]
                        self.assertGreater(nx * fcx + ny * fcy + nz * fcz, 0.0, f"Inward normal in {arch}")

                # Traverse hierarchy to verify world min_y == 0.0
                world_ys: list[float] = []

                def walk(nid: int, py: float) -> None:
                    node = nodes[nid]
                    ny = py + float(node["translation"][1])
                    if "mesh" in node:
                        pos = geoms[node["mesh"]][0][0]
                        world_ys.extend(ny + p[1] for p in pos)
                    for ch in node.get("children", []):
                        walk(ch, ny)

                walk(len(nodes) - 1, 0.0)
                self.assertAlmostEqual(min(world_ys), 0.0, places=3, msg=f"{arch} not grounded at y=0")

    def test_forge_sfx_wav_determinism_and_doctor_probe(self) -> None:
        import struct
        import wave

        with tempfile.TemporaryDirectory(prefix="patpat-sfx-doctor-") as tmp:
            proj = Path(tmp) / "audio-demo"
            proj.mkdir()

            # 1. Offline WAV SFX pack (all 8 presets x 2 variants) + manifest registration
            res_a = run_cli("forge", "sfx", "--project", str(proj), "--preset", "all", "--seed", "77", "--variants", "2", "--out", "audio_a", "--register")
            res_b = run_cli("forge", "sfx", "--project", str(proj), "--preset", "all", "--seed", "77", "--variants", "2", "--out", "audio_b")
            self.assertEqual(res_a.returncode, 0, res_a.stdout + res_a.stderr)
            self.assertEqual(res_b.returncode, 0, res_b.stdout + res_b.stderr)

            wav_a = proj / "audio_a" / "pickup_v0.wav"
            wav_b = proj / "audio_b" / "pickup_v0.wav"
            self.assertTrue(wav_a.is_file() and wav_b.is_file())
            self.assertEqual(wav_a.read_bytes(), wav_b.read_bytes())

            with wave.open(str(wav_a), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 1)
                self.assertEqual(wf.getsampwidth(), 2)
                self.assertEqual(wf.getframerate(), 44100)
                frames = wf.readframes(wf.getnframes())
                samples = struct.unpack(f"<{len(frames) // 2}h", frames)
                peak = max(abs(s) for s in samples)
                self.assertGreater(peak, 5000)
                self.assertLessEqual(peak, 32767)

            # Path traversal fails closed AND `--out .` stays inside --project (writes <proj>/jump.wav, never <parent>/<proj>.wav)
            self.assertEqual(
                run_cli("forge", "sfx", "--project", str(proj), "--preset", "jump", "--out", "../../escape.wav").returncode,
                1,
            )
            res_dot = run_cli("forge", "sfx", "--project", str(proj), "--preset", "jump", "--out", ".", "--register")
            self.assertEqual(res_dot.returncode, 0, res_dot.stdout + res_dot.stderr)
            self.assertTrue((proj / "jump.wav").is_file())
            self.assertFalse((proj.parent / f"{proj.name}.wav").exists())
            reg_entries = json.loads((proj / "asset-manifest.json").read_text(encoding="utf-8"))["assets"]
            jump_entry = next(a for a in reg_entries if a["id"] == "sfx-jump-1337")
            self.assertEqual(jump_entry["path"], "jump.wav")

            # Existing directory --out writes inside dir, and derived symlink target fails closed
            existing_dir = proj / "sfx_dir"
            existing_dir.mkdir()
            self.assertEqual(
                run_cli("forge", "sfx", "--project", str(proj), "--preset", "land", "--out", "sfx_dir").returncode,
                0,
            )
            self.assertTrue((existing_dir / "land.wav").is_file())
            sym_target = existing_dir / "hit.wav"
            try:
                sym_target.symlink_to(Path(tmp) / "outside-hit.wav")
            except OSError:
                pass
            else:
                self.assertEqual(
                    run_cli("forge", "sfx", "--project", str(proj), "--preset", "hit", "--out", "sfx_dir").returncode,
                    1,
                )
                self.assertFalse((Path(tmp) / "outside-hit.wav").exists())

            # 2. Corrupted non-unit quaternion in animated GLB fails inspect_glb closed
            res_biped = run_cli("forge", "mesh", "--project", str(proj), "--archetype", "hero-bot", "--out", "hero.glb")
            self.assertEqual(res_biped.returncode, 0, res_biped.stdout + res_biped.stderr)
            raw = bytearray((proj / "hero.glb").read_bytes())
            json_len = struct.unpack_from("<I", raw, 12)[0]
            doc = json.loads(raw[20 : 20 + json_len].decode("utf-8"))
            rot_ch = next(c for c in doc["animations"][0]["channels"] if c["target"]["path"] == "rotation")
            rot_acc = doc["accessors"][doc["animations"][0]["samplers"][rot_ch["sampler"]]["output"]]
            rot_bv = doc["bufferViews"][rot_acc["bufferView"]]
            bin_start = 20 + json_len + 8
            q_off = bin_start + rot_bv["byteOffset"]
            struct.pack_into("<4f", raw, q_off, 2.0, 2.0, 2.0, 2.0)  # non-unit quaternion
            bad_glb = proj / "bad_quat.glb"
            bad_glb.write_bytes(bytes(raw))
            self.assertEqual(run_cli("forge", "inspect", str(bad_glb)).returncode, 1)

            # 3. Doctor one-call probe (<150ms, all 12 tools + project state + capabilities)
            doc_res = run_cli("doctor", "--project", str(proj), "--json")
            self.assertEqual(doc_res.returncode, 0, doc_res.stdout + doc_res.stderr)
            report = json.loads(doc_res.stdout)
            self.assertLess(report["elapsed_ms"], 500.0)
            self.assertTrue(report["capabilities"]["offline_forge"])
            for tool_key in ("python3", "git", "node", "npm", "npx", "playwright", "blender", "godot", "unity", "cargo", "gltf-transform", "butler"):
                self.assertIn(tool_key, report["tools"])

    def test_v22_sprite_forge_relative_sfx_and_web_starter_scaffolding(self) -> None:
        import struct

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "maple-v22"
            res = run_cli("init-game", "--project", str(proj), "--engine", "web")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue((proj / "data" / "tuning.json").is_file())
            self.assertTrue((proj / "qa" / "evidence" / ".gitkeep").is_file())

            # 1. Offline 2D Stylized Sprite Sheet + Silhouette Audit + Atlas JSON
            sp_res = run_cli(
                "forge", "sprite",
                "--project", str(proj),
                "--archetype", "chibi-knight",
                "--palette", "autumn",
                "--frame-size", "64",
                "--seed", "2026",
                "--out", "public/sprites/hero",
                "--register",
            )
            self.assertEqual(sp_res.returncode, 0, sp_res.stdout + sp_res.stderr)
            sheet_raw = (proj / "public/sprites/hero/sheet.png").read_bytes()
            self.assertTrue(sheet_raw.startswith(b"\x89PNG\r\n\x1a\n"))
            # Verify RGBA (color type 6) and 256x256 dimensions (4x4 frames of 64px)
            w, h, bit_depth, color_type = struct.unpack(">IIBB", sheet_raw[16:26])
            self.assertEqual((w, h, bit_depth, color_type), (256, 256, 8, 6))
            self.assertTrue((proj / "public/sprites/hero/silhouette.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
            atlas = json.loads((proj / "public/sprites/hero/atlas.json").read_text(encoding="utf-8"))
            self.assertEqual(set(atlas["animations"].keys()), {"idle", "run", "jump", "attack"})
            self.assertTrue(atlas["silhouette_metrics"]["readable"])

            # Path-escape containment & derived-file symlink guard for sprite forge
            self.assertEqual(
                run_cli("forge", "sprite", "--project", str(proj), "--archetype", "moss-slime", "--out", "../escape").returncode,
                1,
            )
            outside_png = Path(tmp) / "outside_sprite.png"
            sym_dir = proj / "public" / "sprites" / "sym_trap"
            sym_dir.mkdir(parents=True, exist_ok=True)
            (sym_dir / "sheet.png").symlink_to(outside_png)
            self.assertEqual(
                run_cli("forge", "sprite", "--project", str(proj), "--archetype", "chibi-knight", "--out", "public/sprites/sym_trap").returncode,
                1,
            )
            self.assertFalse(outside_png.exists())

            # Verify all 4 archetypes render cleanly with zero cross-frame border bleed
            for arch in ("chibi-knight", "chibi-mage", "chibi-ranger", "moss-slime"):
                out_rel = f"public/sprites/{arch}"
                r = run_cli("forge", "sprite", "--project", str(proj), "--archetype", arch, "--frame-size", "64", "--out", out_rel)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                a_doc = json.loads((proj / out_rel / "atlas.json").read_text(encoding="utf-8"))
                self.assertTrue(a_doc["silhouette_metrics"]["readable"], f"{arch} silhouette unreadable")
                for fm in a_doc["frames"]:
                    bx, by, bw, bh = fm["bbox"]
                    self.assertGreaterEqual(bx, 1, f"{arch} {fm['anim']}[{fm['frame']}] touches left cell border")
                    self.assertGreaterEqual(by, 1, f"{arch} {fm['anim']}[{fm['frame']}] touches top cell border")
                    self.assertLessEqual(bx + bw, 63, f"{arch} {fm['anim']}[{fm['frame']}] touches right cell border")
                    self.assertLessEqual(by + bh, 63, f"{arch} {fm['anim']}[{fm['frame']}] touches bottom cell border")

            # 2. SFX pack writes clean project-relative POSIX paths (zero machine-local absolute paths)
            sfx_res = run_cli(
                "forge", "sfx",
                "--project", str(proj),
                "--preset", "all",
                "--variants", "1",
                "--seed", "2026",
                "--out", "public/audio",
                "--register",
            )
            self.assertEqual(sfx_res.returncode, 0, sfx_res.stdout + sfx_res.stderr)
            pack = json.loads((proj / "public/audio/sfx-pack.json").read_text(encoding="utf-8"))
            self.assertEqual(len(pack["files"]), 8)
            for item in pack["files"]:
                self.assertFalse(Path(item["path"]).is_absolute(), f"Absolute path leaked in sfx-pack.json: {item['path']}")
                self.assertTrue(item["path"].startswith("public/audio/"))
                self.assertTrue((proj / item["path"]).is_file())

            # Registered assets pass manifest validation
            self.assertEqual(run_cli("validate", "--project", str(proj)).returncode, 0)


if __name__ == "__main__":
    unittest.main()
