"""Tests for the isolated Engineering Lab fixture, P6a release policy, and generated negative gates.

Verifies that:
- The minimal 1072 baseline (src/table) and isolated 1080 fixture (fixtures/generated-1080)
  remain preserved.
- fixtures/engineering-lab establishes an original, buildable VPX 1072 playfield fixture
  with clear credits/rights, standalone non-ROM VBScript, manual gameplay checklist, and
  isolated demonstration branch specifications.
- .github/workflows/release.yml pins the reviewed P6 reusable release workflow with
  publication disabled by default (publish: false).
- When trusted tools are installed under %LOCALAPPDATA%/VPXTableTools, runs clean build/check,
  compatibility completeness, missing-reference failure, merge-conflict refusal, wrong-base
  refusal, asset-optimization delta, and P6a dry-run release packaging & denial gates.
"""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib

from scripts import pipeline


ROOT = Path(__file__).resolve().parents[1]
LAB_ROOT = ROOT / "fixtures" / "engineering-lab"
LAB_SOURCE = LAB_ROOT / "src" / "table"


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_compact_png(path, width=256, height=512):
    """Create a smaller deterministic solid-color 256x512 RGB PNG for asset optimization tests."""
    row = b"\x00" + (b"\x12\x1a\x24" * width)
    idat = zlib.compress(row * height, level=9)

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def _copy_lab(dst):
    shutil.copytree(LAB_ROOT, dst, ignore=shutil.ignore_patterns("build"))


def _load_trusted_modules():
    settings = json.loads(pipeline.LOCAL_PIN.read_bytes())
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        return None
    tools_root = Path(local_app_data) / "VPXTableTools"
    ci_wf = tools_root / f"workflow-{settings['workflow_revision']}"
    rel_wf = tools_root / f"workflow-{settings['release_workflow_revision']}"
    ci_script = ci_wf / "scripts" / "vpx_table_ci.py"
    rel_script = rel_wf / "scripts" / "vpx_table_release.py"
    pins_file = ci_wf / "scripts" / "vpx-table-ci-pins.json"
    if not (ci_script.is_file() and rel_script.is_file() and pins_file.is_file()):
        return None
    pins = json.loads(pins_file.read_bytes())
    engine_root = tools_root / f"engine-{pins['engine']['revision']}"
    engine_bin = engine_root / "target" / "release" / "vpx-mcp.exe"
    vpxtool = tools_root / f"vpxtool-v{pins['vpxtool']['version']}" / "vpxtool.exe"
    smoke_path = engine_root / "tests" / "smoke.py"
    if not (engine_bin.is_file() and vpxtool.is_file() and smoke_path.is_file()):
        return None

    scripts_dir = str(rel_wf / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)

    spec_ci = importlib.util.spec_from_file_location("vpx_table_ci", ci_script)
    ci_mod = importlib.util.module_from_spec(spec_ci)
    sys.modules["vpx_table_ci"] = ci_mod
    spec_ci.loader.exec_module(ci_mod)

    spec_rel = importlib.util.spec_from_file_location("vpx_table_release", rel_script)
    rel_mod = importlib.util.module_from_spec(spec_rel)
    sys.modules["vpx_table_release"] = rel_mod
    spec_rel.loader.exec_module(rel_mod)

    spec_smoke = importlib.util.spec_from_file_location("vpx_mcp_smoke", smoke_path)
    smoke_mod = importlib.util.module_from_spec(spec_smoke)
    sys.modules["vpx_mcp_smoke"] = smoke_mod
    spec_smoke.loader.exec_module(smoke_mod)

    return ci_mod, rel_mod, smoke_mod, pins, engine_bin, vpxtool


class EngineeringLabTests(unittest.TestCase):
    def test_baselines_preserved_and_engineering_lab_inventory_complete(self):
        self.assertEqual((ROOT / "src" / "table" / "version.txt").read_bytes(), b"1072")
        self.assertEqual(
            (ROOT / "fixtures" / "generated-1080" / "src" / "table" / "version.txt").read_bytes(),
            b"1080",
        )
        self.assertEqual(
            json.loads((ROOT / "fixtures" / "generated-1080" / "src" / "table" / "gamedata.json").read_bytes())["friction"],
            0.075,
        )

        self.assertEqual((LAB_SOURCE / "version.txt").read_bytes(), b"1072")
        gameitems = json.loads((LAB_SOURCE / "gameitems.json").read_bytes())
        names = {entry["file_name"] for entry in gameitems}
        required_items = {
            "Flipper.LeftFlipper.json",
            "Flipper.RightFlipper.json",
            "Bumper.BumperTopLeft.json",
            "Bumper.BumperTopRight.json",
            "Bumper.BumperBottom.json",
            "Wall.LeftSlingshot.json",
            "Wall.RightSlingshot.json",
            "Ramp.RampLeft.json",
            "Kicker.Drain.json",
            "Kicker.BallRelease.json",
            "Kicker.KickerScoop.json",
            "HitTarget.TargetLab1.json",
            "HitTarget.TargetLab2.json",
            "HitTarget.TargetLab3.json",
            "Spinner.SpinnerMain.json",
            "Gate.GateShooterExit.json",
            "Gate.GateLeftOrbit.json",
            "Light.GIUpperLeft.json",
            "Light.GIUpperRight.json",
            "Light.GIMidLeft.json",
            "Light.GIMidRight.json",
            "Light.GILowerLeft.json",
            "Light.GILowerRight.json",
            "Light.InsertBumperBonus.json",
            "Light.InsertRampLit.json",
            "Light.InsertScoopLit.json",
            "Light.InsertTarget1.json",
            "Light.InsertTarget2.json",
            "Light.InsertTarget3.json",
            "Light.InsertShootAgain.json",
            "Flasher.FlasherRamp.json",
            "Flasher.FlasherScoop.json",
            "Plunger.Plunger1.json",
            "Timer.ScoopTimer.json",
            "Timer.FlasherTimer.json",
            "TextBox.ScoreBox.json",
        }
        self.assertTrue(required_items.issubset(names), required_items - names)

        sounds = json.loads((LAB_SOURCE / "sounds.json").read_bytes())
        self.assertEqual(
            {s["name"] for s in sounds},
            {"fx_flipper", "fx_bumper", "fx_slingshot", "fx_target", "fx_spinner", "fx_drain", "fx_launch"},
        )
        images = json.loads((LAB_SOURCE / "images.json").read_bytes())
        self.assertEqual([img["name"] for img in images], ["PlayfieldLabGrid"])

        script_text = (LAB_SOURCE / "script.vbs").read_text(encoding="utf-8")
        self.assertIn("Option Explicit", script_text)
        for forbidden in ("CreateObject", "VPinMAME", "Controller", "SaveValue", "LoadValue"):
            self.assertNotIn(forbidden, script_text)

        # Verify playfield geometry clearances for a 50-VPU ball and shooter/drain alignment
        items_dir = LAB_SOURCE / "gameitems"
        self.assertIn("Wall.WallShooterBottom.json", names)
        self.assertIn("Wall.WallDrainBackstop.json", names)
        left_inlane_x = max(p["x"] for p in json.loads((items_dir / "Wall.WallLeftInlane.json").read_bytes())["Wall"]["drag_points"][:2])
        left_sling_x = min(p["x"] for p in json.loads((items_dir / "Wall.LeftSlingshot.json").read_bytes())["Wall"]["drag_points"])
        self.assertGreaterEqual(left_sling_x - left_inlane_x, 60.0)
        right_inlane_x = min(p["x"] for p in json.loads((items_dir / "Wall.WallRightInlane.json").read_bytes())["Wall"]["drag_points"][:2])
        right_sling_x = max(p["x"] for p in json.loads((items_dir / "Wall.RightSlingshot.json").read_bytes())["Wall"]["drag_points"])
        self.assertGreaterEqual(right_inlane_x - right_sling_x, 60.0)

        ball_release = json.loads((items_dir / "Kicker.BallRelease.json").read_bytes())["Kicker"]
        plunger = json.loads((items_dir / "Plunger.Plunger1.json").read_bytes())["Plunger"]
        self.assertLess(ball_release["center"]["y"], plunger["center"]["y"])
        drain = json.loads((items_dir / "Kicker.Drain.json").read_bytes())["Kicker"]
        self.assertGreaterEqual(drain["radius"], 60.0)

        ramp = json.loads((items_dir / "Ramp.RampLeft.json").read_bytes())["Ramp"]
        self.assertEqual(ramp["height_bottom"], 0.0)
        self.assertEqual(ramp["height_top"], 0.0)
        self.assertEqual(ramp["drag_points"][0]["z"], 0.0)
        self.assertEqual(ramp["drag_points"][-1]["z"], 0.0)
        self.assertGreater(max(p["z"] for p in ramp["drag_points"]), 50.0)

        self.assertEqual(pipeline.run_action("validate", project="fixtures/engineering-lab"), 0)

    def test_release_policy_and_documentation_contracts(self):
        settings = json.loads(pipeline.LOCAL_PIN.read_bytes())
        validate_wf = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn(
            f"ajbergh/vpx-mcp/.github/workflows/vpx-table-ci.yml@{settings['workflow_revision']}",
            validate_wf,
        )
        self.assertIn("project-path: fixtures/engineering-lab", validate_wf)
        release_wf = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        self.assertIn(
            f"ajbergh/vpx-mcp/.github/workflows/vpx-table-release.yml@{settings['release_workflow_revision']}",
            release_wf,
        )
        self.assertIn("project-path: fixtures/engineering-lab", release_wf)
        self.assertIn("default: false", release_wf)
        self.assertIn("inputs.publish == true", release_wf)
        self.assertNotIn("pull_request:", release_wf)

        rel_meta = json.loads((LAB_ROOT / "release" / "table-release.json").read_bytes())
        self.assertEqual(rel_meta["schema_version"], 1)
        self.assertTrue(rel_meta["rights"]["redistribution_authorized"])
        self.assertTrue(rel_meta["rights"]["third_party_cleared"])
        self.assertTrue(rel_meta["rights"]["roms_excluded"])
        self.assertEqual(rel_meta["manual_evidence"], [])

        playtest = (LAB_ROOT / "PLAYTEST.md").read_text(encoding="utf-8")
        self.assertIn("NOT YET PLAYTESTED", playtest)
        for section in ("Launch", "Controls", "Scoring", "Drain"):
            self.assertIn(section, playtest)

        demos = (LAB_ROOT / "DEMO_BRANCHES.md").read_text(encoding="utf-8")
        for branch in (
            "demo/lab-physics",
            "demo/lab-lighting",
            "demo/lab-script",
            "demo/lab-conflict",
            "demo/lab-missing-reference",
            "demo/lab-asset-optimization",
            "demo/lab-release-rehearsal",
        ):
            self.assertIn(branch, demos)

    def test_engineering_lab_build_negative_gates_and_dry_run_release(self):
        loaded = _load_trusted_modules()
        if loaded is None:
            self.skipTest("Run scripts/setup.ps1 first to install trusted P1/P6 workflow tools")
        table_ci, table_release, smoke_mod, pins, engine_bin, vpxtool = loaded
        engine_sha = table_ci.file_digest(engine_bin)

        with tempfile.TemporaryDirectory(prefix="vpx-elab-test-") as temp:
            tmp = Path(temp)
            remote = tmp / "origin.git"
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)

            repo = tmp / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "core.autocrlf", "false"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "ci@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Engineering Lab CI"], check=True)
            subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", str(remote)], check=True)

            shutil.copyfile(ROOT / ".gitignore", repo / ".gitignore")
            proj = repo / "fixtures" / "engineering-lab"
            _copy_lab(proj)
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "Engineering Lab baseline"], check=True)
            subprocess.run(["git", "-C", str(repo), "push", "-q", "-u", "origin", "main"], check=True)
            commit_sha = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()

            # 1. Wrong-base checkout refusal & reused tag refusal on clean repo
            with self.assertRaisesRegex(table_ci.ValidationError, "stale source checkout"):
                table_ci.verify_checkout(repo, "0" * 40, "fixtures/engineering-lab")
            with self.assertRaisesRegex(table_release.ReleaseError, "reused tag"):
                table_release.verify_merged_and_unused_tag(
                    repo, commit_sha, "main", "v0.1.0",
                    remote_tags={"v0.1.0"}, existing_releases=set(), check_remote=False,
                )

            # 2. Clean build and check with pinned P1 engine
            build_json, build_md = tmp / "build.json", tmp / "build.md"
            build_res = subprocess.run(
                [
                    str(engine_bin), "--table-review", "build",
                    "--project", str(proj), "--vpxtool", str(vpxtool), "--target", "10.9",
                    "--checkout", str(repo), "--revision", commit_sha,
                    "--json", str(build_json), "--markdown", str(build_md),
                ],
                capture_output=True, text=True, timeout=300,
            )
            self.assertEqual(build_res.returncode, 0, build_res.stderr)
            build_rep = json.loads(build_json.read_bytes())
            self.assertEqual(build_rep["check"]["status"], "passed")
            self.assertEqual(build_rep["check"]["build_state"], "verified")

            check_json, check_md = tmp / "check.json", tmp / "check.md"
            check_res = subprocess.run(
                [
                    str(engine_bin), "--table-review", "check",
                    "--project", str(proj), "--vpxtool", str(vpxtool), "--target", "10.9",
                    "--checkout", str(repo), "--revision", commit_sha,
                    "--json", str(check_json), "--markdown", str(check_md),
                ],
                capture_output=True, text=True, timeout=300,
            )
            self.assertEqual(check_res.returncode, 0, check_res.stderr)

            provenance_path = proj / "build" / "provenance.json"
            provenance = json.loads(provenance_path.read_bytes())
            evidence = provenance["evidence"]
            self.assertEqual(evidence["repository_sha"], commit_sha)
            self.assertEqual(evidence["project_path"], "fixtures/engineering-lab")
            self.assertEqual(evidence["git_revision"], commit_sha)
            candidate_vpx = proj / evidence["output_path"]
            output_sha = evidence["output"]["sha256"]

            # 3. Compatibility completeness on built table
            compat_env = {k: v for k, v in os.environ.items() if not k.startswith("VPX")}
            compat_env["VPX_TABLES_ROOT"] = str(candidate_vpx.parent)
            compat_res = subprocess.run(
                [str(engine_bin), "--analyze-compatibility"],
                input=json.dumps({
                    "schema_version": 1,
                    "path": candidate_vpx.name,
                    "profiles": [{
                        "id": "windows-7328",
                        "player_build": 7328,
                        "platform": "windows",
                        "application_root": None,
                        "preferences_root": None,
                    }],
                    "detectors": [],
                    "limit": 40,
                }).encode("utf-8"),
                capture_output=True, env=compat_env, timeout=120,
            )
            self.assertIn(compat_res.returncode, (0, 3), compat_res.stderr.decode())
            prof = json.loads(compat_res.stdout)["profiles"][0]
            checks_map = {c["check_id"]: c["status"] for c in prof["snapshot"]["checks"]}
            for required_check in (
                "wall-crossing", "gate-clearance", "kicker-surface",
                "negative-light", "playfield-audio", "short-timer",
            ):
                self.assertEqual(checks_map.get(required_check), "complete", required_check)
            finding_ids = {f["check_id"] for f in prof["snapshot"]["findings"]}
            self.assertNotIn("wall-crossing", finding_ids)
            self.assertNotIn("gate-clearance", finding_ids)

            # 4. Generated negative test: missing reference fails build reference_audit
            broken_proj = tmp / "broken-ref"
            _copy_lab(broken_proj)
            t1_path = broken_proj / "src" / "table" / "gameitems" / "HitTarget.TargetLab1.json"
            t1_obj = json.loads(t1_path.read_text(encoding="utf-8"))
            t1_obj["HitTarget"]["material"] = "NonexistentMat"
            t1_path.write_text(json.dumps(t1_obj, indent=2) + "\n", encoding="utf-8")
            bad_json, bad_md = tmp / "bad.json", tmp / "bad.md"
            bad_res = subprocess.run(
                [
                    str(engine_bin), "--table-review", "build",
                    "--project", str(broken_proj), "--vpxtool", str(vpxtool), "--target", "10.9",
                    "--json", str(bad_json), "--markdown", str(bad_md),
                ],
                capture_output=True, text=True, timeout=300,
            )
            self.assertNotEqual(bad_res.returncode, 0)
            bad_rep = json.loads(bad_json.read_bytes())
            ref_check = next(c for c in bad_rep["check"]["checks"] if c["code"] == "reference_audit")
            self.assertNotEqual(ref_check["status"], "pass")

            # 5. Generated negative test: intentional conflict refusal via vpx_merge_analyze
            conflict_tables = tmp / "conflict-tables"
            conflict_out = tmp / "conflict-out"
            conflict_tables.mkdir()
            conflict_out.mkdir()
            base_vpx = conflict_tables / "Base.vpx"
            shutil.copyfile(candidate_vpx, base_vpx)
            base_sha = _digest(base_vpx)
            mcp_env = {
                **os.environ,
                "VPX_TABLES_ROOT": str(conflict_tables),
                "VPX_OUTPUT_ROOT": str(conflict_out),
                "VPXTOOL_PATH": str(vpxtool),
                "VPX_TOOL_PROFILES": "full",
            }
            client = smoke_mod.Client(str(engine_bin), mcp_env)
            try:
                client.request("initialize", {
                    "protocolVersion": "2025-11-25",
                    "capabilities": {},
                    "clientInfo": {"name": "elab-conflict-test", "version": "1"},
                })
                client.send({"method": "notifications/initialized"})
                p_common = client.call("vpx_plan_table_property_edit", {"path": base_vpx.name, "edit": {
                    "expected_source_sha256": base_sha, "property": "elasticity",
                    "expected_value": 0.25, "new_value": 0.30,
                }})
                p_left = client.call("vpx_plan_table_property_edit", {"path": base_vpx.name, "edit": {
                    "expected_source_sha256": base_sha, "property": "friction",
                    "expected_value": 0.075, "new_value": 0.120,
                }})
                p_right = client.call("vpx_plan_table_property_edit", {"path": base_vpx.name, "edit": {
                    "expected_source_sha256": base_sha, "property": "friction",
                    "expected_value": 0.075, "new_value": 0.150,
                }})
                cs_left = client.call("vpx_changeset_create", {
                    "path": base_vpx.name, "description": "demo/lab-physics",
                    "plan": client.call("vpx_plan_batch", {"path": base_vpx.name, "operations": [
                        {"kind": "table_property", "plan": p_common},
                        {"kind": "table_property", "plan": p_left},
                    ]}),
                })
                cs_right = client.call("vpx_changeset_create", {
                    "path": base_vpx.name, "description": "demo/lab-conflict",
                    "plan": client.call("vpx_plan_batch", {"path": base_vpx.name, "operations": [
                        {"kind": "table_property", "plan": p_common},
                        {"kind": "table_property", "plan": p_right},
                    ]}),
                })
                merge = client.call("vpx_merge_analyze", {
                    "path": base_vpx.name,
                    "left_changeset": cs_left,
                    "right_changeset": cs_right,
                })
                self.assertEqual(merge["status"], "blocked")
                self.assertGreaterEqual(merge["conflict_count"], 1)
            finally:
                client.close()

            # 6. Generated asset optimization delta comparison
            base_cmp_proj = tmp / "base-asset"
            opt_proj = tmp / "opt-asset"
            _copy_lab(base_cmp_proj)
            _copy_lab(opt_proj)
            _make_compact_png(opt_proj / "src" / "table" / "images" / "PlayfieldLabGrid.png")
            cmp_json, cmp_md = tmp / "cmp.json", tmp / "cmp.md"
            cmp_res = subprocess.run(
                [
                    str(engine_bin), "--table-review", "compare",
                    "--base", str(base_cmp_proj), "--candidate", str(opt_proj),
                    "--vpxtool", str(vpxtool), "--target", "10.9",
                    "--profile-id", "windows-7328", "--player-build", "7328", "--platform", "windows",
                    "--scope", "asset:image:playfieldlabgrid",
                    "--json", str(cmp_json), "--markdown", str(cmp_md),
                ],
                capture_output=True, text=True, timeout=300,
            )
            self.assertIn(cmp_res.returncode, (0, 1, 3), cmp_res.stderr)
            cmp_rep = json.loads(cmp_json.read_bytes())
            self.assertEqual(cmp_rep["setting_changes"], [])
            self.assertTrue(
                all(obj["total_changed_fields"] == 0 and not obj["changes"] for obj in cmp_rep["object_fields"])
            )
            self.assertEqual(cmp_rep["scope_drift"], [])
            changed_assets = [
                row["match_name"]
                for page in cmp_rep["coverage_pages"]
                for row in page["named_assets"]["rows"]
                if row["status"] != "unchanged"
            ]
            self.assertEqual(changed_assets, ["playfieldlabgrid"])

            # 7. P6a dry-run release packaging and denial gates
            extracted_dir = tmp / "extracted-candidate"
            subprocess.run(
                [str(vpxtool), "extract", "-o", str(extracted_dir), str(candidate_vpx)],
                check=True, capture_output=True, timeout=120,
            )
            extracted_tree_sha = table_release.hash_extracted_tree(extracted_dir)
            loaded_meta, meta_sha, docs = table_release.load_release_metadata(
                proj, "release/table-release.json", "0.1.0", "10.9", commit_sha
            )
            dry_approval = table_release.evaluate_publication_approval(
                "deny", "", False, "0.1.0", commit_sha,
                evidence["source"]["sha256"], evidence["manifest_sha256"],
                evidence["embedded_script_sha256"], output_sha, extracted_tree_sha,
            )
            self.assertFalse(dry_approval["authorized"])
            self.assertEqual(dry_approval["mode"], "dry_run")

            with self.assertRaisesRegex(table_release.ReleaseError, "VPX_TABLE_RELEASE_POLICY"):
                table_release.evaluate_publication_approval(
                    "deny", "", True, "0.1.0", commit_sha,
                    evidence["source"]["sha256"], evidence["manifest_sha256"],
                    evidence["embedded_script_sha256"], output_sha, extracted_tree_sha,
                )

            rel_manifest = {
                "schema_version": 1,
                "release_version": "0.1.0",
                "tag": "v0.1.0",
                "commit": {"sha": commit_sha, "default_branch": "main", "merged_on_default_branch": True},
                "project": {"name": evidence["project_name"], "version": evidence["project_version"],
                            "target": "10.9", "path": "fixtures/engineering-lab"},
                "inputs": {
                    "manifest_sha256": evidence["manifest_sha256"],
                    "source_sha256": evidence["source"]["sha256"],
                    "source_file_count": evidence["source"]["file_count"],
                    "source_total_bytes": evidence["source"]["total_bytes"],
                    "embedded_script_sha256": evidence["embedded_script_sha256"],
                    "release_metadata_sha256": meta_sha,
                },
                "output": {
                    "filename": candidate_vpx.name,
                    "sha256": output_sha,
                    "bytes": evidence["output"]["bytes"],
                    "extracted_tree_sha256": extracted_tree_sha,
                    "build_receipt_sha256": table_ci.file_digest(provenance_path),
                },
                "toolchain": {
                    "engine_repository": pins["engine"]["repository"],
                    "engine_revision": pins["engine"]["revision"],
                    "engine_sha256": engine_sha,
                    "vpxtool_version": pins["vpxtool"]["version"],
                    "vpxtool_revision": pins["vpxtool"]["revision"],
                    "vpxtool_sha256": pins["vpxtool"]["windows_x64_executable_sha256"],
                    "rust_toolchain": pins["engine"]["rust_toolchain"],
                },
                "rules": {"catalog_sha256": pins["catalog_sha256"], "ruleset": prof["scripts"]["ruleset"]},
                "effective_script": {
                    "profile": {"id": "windows-7328", "player_build": 7328, "platform": "windows"},
                    "embedded_sha256": prof["scripts"]["embedded"]["sha256"],
                    "selected_sha256": None,
                    "origin": None,
                    "search_policy_sha256": prof["scripts"]["search_policy_sha256"],
                    "inventory_sha256": prof["scripts"]["inventory_sha256"],
                    "coverage_complete": prof["scripts"]["coverage_complete"],
                },
                "credits": loaded_meta["credits"],
                "rights": loaded_meta["rights"],
                "dependencies": loaded_meta["dependencies"],
                "compatibility": {
                    "counts": {"new": 0, "existing": len(prof["snapshot"]["findings"]), "resolved": 0, "unassessed": 0},
                    "rules_catalog_sha256": pins["catalog_sha256"],
                    "checks_with_gaps": sum(1 for c in prof["snapshot"]["checks"] if c["status"] != "complete"),
                    "complete": False,
                },
                "manual_evidence": loaded_meta["manual_evidence"],
                "known_limitations": loaded_meta["known_limitations"],
                "approval": dry_approval,
                "packaged_files": [],
            }
            dist_dir = tmp / "dist"
            archive_path, checksum_path = table_release.package_and_verify_release(
                dist_dir,
                "engineering-lab",
                candidate_vpx,
                provenance_path,
                {"schema_version": 1},
                {"schema_version": 1},
                rel_manifest,
                docs,
                vpxtool,
            )
            self.assertTrue(archive_path.is_file())
            self.assertTrue(checksum_path.is_file())
            with zipfile.ZipFile(archive_path, "r") as zf:
                members = set(zf.namelist())
                self.assertEqual(
                    members,
                    {
                        "candidate.vpx", "provenance.json", "compatibility.json",
                        "deployment.json", "CREDITS.md", "DISTRIBUTION.md",
                        "CHANGELOG.md", "PLAYTEST.md", "RELEASE_NOTES.md",
                        "release-manifest.json", "SHA256SUMS.txt",
                    },
                )


if __name__ == "__main__":
    unittest.main()
