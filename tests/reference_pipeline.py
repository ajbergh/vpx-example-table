"""Rehearse generated fixtures with the pinned tools; never execute table scripts."""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PROJECT_PATH = "generated/example"
sys.path.insert(0, str(ROOT))
from scripts import pipeline


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(args, env=None, stdin=None):
    return subprocess.run(
        [str(arg) for arg in args], input=stdin, capture_output=True,
        env=env, timeout=600, check=False,
    )


def git(project, *args):
    env = os.environ.copy()
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
               GIT_ATTR_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
    result = command(["git", "-C", project, *args], env)
    require(result.returncode == 0, f"git {' '.join(args)}: {result.stderr.decode(errors='replace')}")
    return result.stdout.decode().strip()


def copy_project(source, checkout, template, candidate, game_data=None, project_path=PROJECT_PATH):
    checkout.mkdir(parents=True)
    destination = checkout / project_path
    destination.mkdir(parents=True)
    shutil.copyfile(source / "vpx-project.toml", destination / "vpx-project.toml")
    shutil.copytree(source / "src" / "table", destination / "src" / "table")
    if game_data is not None:
        (destination / "src" / "table" / "gamedata.json").write_bytes(game_data)
    if candidate:
        (destination / "fixture-note.txt").write_text("Generated candidate\n", encoding="utf-8")
    git(checkout, "init", "--quiet", f"--template={template}")
    git(checkout, "add", ".")
    git(checkout, "-c", "user.name=Generated fixture", "-c",
        "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
        "-c", f"core.hooksPath={template}", "commit", "--quiet", "-m", "Generated fixture")
    return git(checkout, "rev-parse", "HEAD")


def copy_workspace(source, checkout, template, change):
    checkout.mkdir(parents=True)
    for relative in (".", "fixtures/engineering-lab", "fixtures/generated-1080"):
        project_source = source if relative == "." else source / relative
        destination = checkout if relative == "." else checkout / relative
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(project_source / "vpx-project.toml", destination / "vpx-project.toml")
        shutil.copytree(project_source / "src" / "table", destination / "src" / "table")

    workflow = checkout / ".github" / "workflows" / "validate.yml"
    workflow.parent.mkdir(parents=True)
    workflow.write_text("name: Generated shared workflow\n", encoding="utf-8")
    if change == "lab-only":
        game_data = checkout / "fixtures" / "engineering-lab" / "src" / "table" / "gamedata.json"
        original = game_data.read_bytes()
        before, after = b'"friction": 0.075', b'"friction": 0.120'
        require(original.count(before) == 1, "Generated Lab friction is ambiguous")
        game_data.write_bytes(original.replace(before, after, 1))
    elif change == "shared":
        workflow.write_text("name: Generated shared workflow changed\n", encoding="utf-8")
    elif change != "baseline":
        raise ValueError(f"Unsupported generated workspace change: {change}")

    git(checkout, "init", "--quiet", f"--template={template}")
    git(checkout, "add", ".")
    git(checkout, "-c", "user.name=Generated fixture", "-c",
        "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
        "-c", f"core.hooksPath={template}", "commit", "--quiet", "-m", "Generated workspace fixture")
    return git(checkout, "rev-parse", "HEAD")


def project_inventory(helper, checkout, prefix):
    paths = helper._tree_paths(checkout)
    project_prefix = "" if prefix == "." else prefix + "/"
    manifest = f"{project_prefix}vpx-project.toml"
    source = f"{project_prefix}src/table/"
    return {
        path: digest
        for path, digest in paths.items()
        if path == manifest or path.startswith(source)
    }


def load_trusted_helper(path):
    spec = importlib.util.spec_from_file_location("trusted_vpx_table_ci", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


def review_project(
    engine, base, candidate, target, profile, directory,
    base_checkout, base_revision, candidate_checkout, candidate_revision, scope=(),
):
    json_path, markdown_path = directory / "review.json", directory / "review.md"
    args = [
        engine, "--table-review", "compare", "--base", base, "--candidate", candidate,
        "--base-checkout", base_checkout, "--base-revision", base_revision,
        "--candidate-checkout", candidate_checkout, "--candidate-revision", candidate_revision,
        "--target", target, "--profile-id", profile["id"],
        "--player-build", profile["player_build"], "--platform", profile["platform"],
        "--json", json_path, "--markdown", markdown_path,
    ]
    for token in scope:
        args.extend(["--scope", token])
    result = command(args)
    require(json_path.is_file(), f"Review failed: {result.stderr.decode(errors='replace')}")
    report = json.loads(json_path.read_bytes())
    require(result.returncode == report["exit_code"], "Review exit code disagrees with report")
    require(report["policy_outcome"] in {"review_ready", "review_required", "incomplete_evidence"},
            "Unexpected review policy outcome")
    require(markdown_path.is_file(), "Missing review Markdown")
    return report


def check_project(engine, project, target, directory, label, expected, checkout, revision):
    report_path = directory / f"{label}.json"
    result = command([
        engine, "--table-review", "check", "--project", project,
        "--checkout", checkout, "--revision", revision,
        "--target", target, "--json", report_path, "--markdown", directory / f"{label}.md",
    ])
    require(report_path.is_file(), f"Check failed without report: {result.stderr.decode(errors='replace')}")
    report = json.loads(report_path.read_bytes())
    require(result.returncode == report["exit_code"], "Check exit code disagrees with report")
    require(report["check"]["build_state"] == expected, f"Expected {expected}: {report['check']}")
    return report


def check_sidecar(engine, engine_root, table, directory):
    application, preferences = directory / "app", directory / "preferences"
    (application / "scripts").mkdir(parents=True)
    preferences.mkdir()
    tables = directory.parent / "deployment-tables"
    tables.mkdir()
    deployed_table = tables / table.name
    shutil.copyfile(table, deployed_table)
    require(digest(table) == digest(deployed_table), "Deployment differs from verified build")
    table = deployed_table
    env = {key: value for key, value in os.environ.items() if not key.startswith("VPX")}
    env["VPX_TABLES_ROOT"] = str(table.parent)
    env["VPX_PROJECTS_ROOT"] = str(directory / "base")
    env["VPX_TOOL_PROFILES"] = "project"
    env["VPX_SCRIPT_ROOTS"] = json.dumps({"app": str(application), "preferences": str(preferences)})
    request = {
        "schema_version": 1, "path": table.name, "limit": 40,
        "profiles": [{"id": "windows-7328", "platform": "windows", "player_build": 7328,
                      "application_root": "app", "preferences_root": "preferences"}],
    }
    original_hash = digest(table)
    smoke = load_trusted_helper(engine_root / "tests" / "smoke.py")
    client = smoke.Client(str(engine), env)
    deployment_request = {
        "path": PROJECT_PATH, "deployed_table": table.name, "profile": request["profiles"][0],
    }
    snapshots, deployments, scripts = [], [], []
    sidecar = table.with_suffix(".vbs")
    try:
        reply = client.request("initialize", {
            "protocolVersion": "2025-11-25", "capabilities": {},
            "clientInfo": {"name": "reference-deployment-test", "version": "1"},
        })
        require("result" in reply, "MCP initialization failed")
        client.send({"method": "notifications/initialized"})
        for data in (b'SaveValue "fixture","value",1\r\nSet p = CreateObject("WScript.Shell")\r\n',
                     b'Table1.FieldOfView = 3\r\nSaveValue "fixture","value",2\r\n',
                     b"Set p = CreateObject(dynamicClass)\r\n"):
            sidecar.write_bytes(data)
            deployment = client.call("vpx_project_deployment_status", deployment_request)
            require(deployment["status"] == "recorded", "Deployment identity was not recorded")
            if deployments:
                previous = client.call("vpx_project_deployment_status", {
                    **deployment_request, "expected_deployment_sha256": deployments[-1],
                })
                require(previous["status"] == "stale", "Changed sidecar did not invalidate deployment")
            verified = client.call("vpx_project_deployment_status", {
                **deployment_request, "expected_deployment_sha256": deployment["deployment_sha256"],
            })
            require(verified["status"] == "verified", "Current deployment identity did not verify")
            result = command([engine, "--analyze-compatibility"], env, json.dumps(request).encode())
            require(result.returncode in (0, 3), "Compatibility analysis failed")
            analysis = json.loads(result.stdout)["profiles"][0]
            require(analysis["scripts"]["coverage_complete"], "Script selection was incomplete")
            require(analysis["scripts"]["selected"]["identity"]["sha256"] == digest(sidecar),
                    "Selected script does not identify the sidecar")
            snapshots.append(analysis["snapshot"])
            deployments.append(deployment["deployment_sha256"])
            scripts.append(analysis["scripts"]["selected"]["identity"]["sha256"])
            require(digest(table) == original_hash, "Sidecar edit changed the VPX")
    finally:
        client.close()
    require(len(set(scripts)) == 3 and len(set(deployments)) == 3,
            "Sidecar edit did not change script and deployment identities")
    statuses = [{row["check_id"]: row["status"] for row in snap["checks"]} for snap in snapshots]
    require(statuses[0]["windows-com"] == "complete" and
            statuses[2]["windows-com"] == "incomplete", "Expected lost COM coverage")
    for candidate, expected in (
        (snapshots[1], {"camera": "new", "saved-values": "existing", "windows-com": "resolved"}),
        (snapshots[2], {"windows-com": "unassessed"}),
    ):
        result = command([engine, "--compare-compatibility-findings"], env,
                         json.dumps({"base": snapshots[0], "candidate": candidate}).encode())
        require(result.returncode == 0, "Finding comparison failed")
        findings = json.loads(result.stdout)["findings"]
        for check, status in expected.items():
            actual = [row["status"] for row in findings if row["check_id"] == check]
            require(actual == [status], f"{check} expected {status}: {actual}")
    sidecar.unlink()


def main():
    paths = pipeline.trusted_paths()
    pipeline.verify_trusted_tools(paths)
    workflow_root, engine_root, engine, helper_path = paths
    helper = load_trusted_helper(helper_path)
    pins = helper.load_pins(workflow_root / "scripts" / "vpx-table-ci-pins.json")
    require((ROOT / "src" / "table" / "version.txt").read_bytes() == b"1072",
            "The original layout changed")
    modern = ROOT / "fixtures" / "generated-1080" / "src" / "table"
    require((modern / "version.txt").read_bytes() == b"1080", "The generated layout changed")
    require(json.loads((modern / "gamedata.json").read_bytes())["friction"] == 0.075,
            "The independent 1080 friction control changed")
    with tempfile.TemporaryDirectory(prefix="vpx-reference-") as temp:
        root = Path(temp)
        template = root / "empty-git-template"
        template.mkdir()
        for label, source, target, layout, profile in (
            ("1072", ROOT, "10.9", 1072, {"id": "windows-7328", "player_build": 7328, "platform": "windows"}),
            ("1080", ROOT / "fixtures" / "generated-1080", "10.8", 1080,
             {"id": "windows-2051", "player_build": 2051, "platform": "windows"}),
        ):
            directory = root / label
            directory.mkdir()
            base_checkout, candidate_checkout = directory / "base", directory / "candidate"
            base_revision = copy_project(source, base_checkout, template, False)
            candidate_revision = copy_project(source, candidate_checkout, template, True)
            base, candidate = base_checkout / PROJECT_PATH, candidate_checkout / PROJECT_PATH
            helper.verify_checkout(base_checkout, base_revision, PROJECT_PATH)
            helper.verify_checkout(candidate_checkout, candidate_revision, PROJECT_PATH)
            try:
                helper.verify_checkout(base_checkout, "0" * 40, PROJECT_PATH)
            except helper.ValidationError as error:
                require("stale source checkout" in str(error), f"Unexpected wrong-base failure: {error}")
            else:
                raise AssertionError("Wrong base was accepted")
            report = review_project(
                engine, base, candidate, target, profile, directory,
                base_checkout, base_revision, candidate_checkout, candidate_revision,
            )
            require(report["base"]["revision"] == base_revision and
                    report["candidate"]["revision"] == candidate_revision, "Wrong receipt revisions")
            require(not report["setting_changes"], "Documentation-only control invented a setting change")
            for project, key, checkout, revision in (
                (base, "base", base_checkout, base_revision),
                (candidate, "candidate", candidate_checkout, candidate_revision),
            ):
                receipt = json.loads((project / "build" / "provenance.json").read_bytes())
                evidence = receipt["evidence"]
                require(receipt["schema_version"] == 2 and receipt["producer"] == "vpx-mcp",
                        "Unexpected receipt producer")
                require(evidence["toolchain"]["vpxtool"]["sha256"] == digest(engine),
                        "Build receipt did not identify the embedded VPXTool backend")
                require(evidence["project_path"] == PROJECT_PATH,
                        "Receipt did not preserve the nested project path")
                require(evidence["verification"]["native_vpx_format"] == layout,
                        "Unexpected native layout")
                output = project / evidence["output_path"]
                require(evidence["output"]["sha256"] == report[key]["output_sha256"] == digest(output),
                        "Output identity differs from receipt")
                check_project(
                    engine, project, target, directory, f"{key}-check", "verified",
                    checkout, revision,
                )
            revisions = helper.Revisions("pull_request", base_revision, candidate_revision, None,
                                         PROJECT_PATH, PROJECT_PATH, False, "refs/pull/1/merge")
            safe = helper.sanitize_report(report, revisions, pins, target, profile, "advisory", digest(engine))
            encoded = json.dumps(safe)
            require(str(root) not in encoded and "fixture-note.txt" not in encoded,
                    "Sanitized report exposed local paths or source names")
            if report["policy_outcome"] != "review_ready":
                require(not helper.should_publish_candidate("allow", False, report["policy_outcome"]),
                        "Incomplete evidence authorized a candidate")
            data = candidate / "src" / "table" / "gamedata.json"
            original = data.read_bytes()
            data.write_bytes(original + b" ")
            check_project(
                engine, candidate, target, directory, "stale", "stale_build",
                candidate_checkout, candidate_revision,
            )
            data.write_bytes(b"{invalid")
            check_project(
                engine, candidate, target, directory, "invalid", "invalid_source",
                candidate_checkout, candidate_revision,
            )
            data.write_bytes(original)
            check_project(
                engine, candidate, target, directory, "restored", "verified",
                candidate_checkout, candidate_revision,
            )
            if label == "1072":
                check_sidecar(engine, engine_root, base / "build" / "Example Table.vpx", directory)
            print(f"PASS: generated {label} builds, receipts, sanitized review and negative controls "
                  f"({report['policy_outcome']})")
        scope_dir = root / "declared-physics"
        scope_dir.mkdir()
        lab_source = ROOT / "fixtures" / "engineering-lab"
        baseline = (lab_source / "src" / "table" / "gamedata.json").read_bytes()
        before, after = b'"friction": 0.075', b'"friction": 0.120'
        require(baseline.count(before) == 1, "The generated friction control is ambiguous")
        base_checkout, candidate_checkout = scope_dir / "base", scope_dir / "candidate"
        base_revision = copy_project(
            lab_source, base_checkout, template, False, baseline,
            project_path="fixtures/engineering-lab",
        )
        candidate_revision = copy_project(
            lab_source, candidate_checkout, template, True, baseline.replace(before, after, 1),
            project_path="fixtures/engineering-lab",
        )
        base = base_checkout / "fixtures" / "engineering-lab"
        candidate = candidate_checkout / "fixtures" / "engineering-lab"
        report = review_project(
            engine, base, candidate, "10.9",
            {"id": "windows-7328", "player_build": 7328, "platform": "windows"},
            scope_dir, base_checkout, base_revision, candidate_checkout, candidate_revision,
            ("setting:friction",),
        )
        friction = [change for change in report["setting_changes"] if change["field"] == "friction"]
        require(len(friction) == 1 and friction[0]["classification"] == "in_scope" and
                abs(friction[0]["percent_change"] - 60) < 0.00002,
                "Declared friction scope or percentage was not preserved")
        require("setting:friction" not in report["scope_drift"], "Declared friction was scope drift")
        for scenario, expected in (
            ("lab-only", ["fixtures/engineering-lab"]),
            ("shared", [".", "fixtures/engineering-lab", "fixtures/generated-1080"]),
        ):
            base_checkout = root / f"workspace-{scenario}-base"
            candidate_checkout = root / f"workspace-{scenario}-candidate"
            base_revision = copy_workspace(ROOT, base_checkout, template, "baseline")
            candidate_revision = copy_workspace(ROOT, candidate_checkout, template, scenario)
            affected = helper.select_affected_projects(
                base_checkout, candidate_checkout, base_revision, candidate_revision
            )
            require(affected == expected, f"{scenario} change selected {affected}, expected {expected}")
            for control in (".", "fixtures/generated-1080"):
                require(
                    project_inventory(helper, base_checkout, control)
                    == project_inventory(helper, candidate_checkout, control),
                    f"{scenario} change modified the {control} control table",
                )
            if scenario == "lab-only":
                require(
                    project_inventory(helper, base_checkout, "fixtures/engineering-lab")
                    != project_inventory(helper, candidate_checkout, "fixtures/engineering-lab"),
                    "Lab-only change did not modify the Lab project",
                )
        print("PASS: Lab-only review reports the declared +60% friction change")
        print("PASS: Lab-only workspace change selected only Engineering Lab; root and 1080 controls stayed unchanged")
        print("PASS: shared workflow change selected all three projects; root and 1080 controls stayed unchanged")
    print("PASS: sidecar deployment drift and new, existing, resolved and unassessed findings")
    print("PASS: declared friction scope reports +60% without modifying tracked source")


if __name__ == "__main__":
    main()
