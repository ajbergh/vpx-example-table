import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

from scripts import pipeline


class PipelineTests(unittest.TestCase):
    def test_detects_unhydrated_lfs_pointer(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            (source / "image.png").write_bytes(
                b"version https://git-lfs.github.com/spec/v1\n"
                b"oid sha256:" + b"0" * 64 + b"\nsize 12\n"
            )
            self.assertEqual(pipeline.missing_lfs_payloads(source), ["image.png"])

    def test_distinguishes_legacy_receipt_producers(self):
        cases = (
            ("legacy_python_v1", "Legacy Python schema-v1 receipt"),
            ("legacy_mcp_v1", "Legacy MCP schema-v1 receipt"),
            ("provenance_ambiguous", "Ambiguous legacy receipt"),
        )
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "report.json"
            for issue, message in cases:
                with self.subTest(issue=issue):
                    report_path.write_text(json.dumps({
                        "check": {"provenance": {"issues": [issue]}}
                    }), encoding="utf-8")
                    self.assertIn(message, pipeline.legacy_receipt_issue(report_path))

    def test_check_failure_explains_stale_build(self):
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "report.json"
            report_path.write_text(json.dumps({
                "policy_outcome": "integrity_failure",
                "check": {
                    "status": "failed",
                    "build_state": "stale_build",
                    "checks": [{"code": "build_provenance", "status": "failed",
                                "summary": "Source changed after assembly"}],
                    "provenance": {"issues": ["source_changed"]},
                },
            }), encoding="utf-8")
            summary = pipeline.report_failure_summary(report_path)
            self.assertIn("build_state=stale_build", summary)
            self.assertIn("Source changed after assembly", summary)

    def test_reusable_workflow_uses_the_local_immutable_pin(self):
        settings = json.loads(pipeline.LOCAL_PIN.read_bytes())
        workflow = (pipeline.ROOT / ".github" / "workflows" / "validate.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            f"ajbergh/vpx-mcp/.github/workflows/vpx-table-ci.yml@{settings['workflow_revision']}",
            workflow,
        )
        self.assertIn(f'target: "{settings["target"]}"', workflow)

    def test_generated_reference_installs_the_consumer_pinned_bundle(self):
        settings = json.loads(pipeline.LOCAL_PIN.read_bytes())
        workflow = (pipeline.ROOT / ".github" / "workflows" / "validate.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "ref: 2afa35e63b1dcd10aa1b09f60cb91bac581b2893",
            workflow,
        )
        self.assertIn(
            "$consumer.workflow_revision -ne $starter.workflow_revision",
            workflow,
        )
        self.assertIn(
            "$consumer.release_workflow_revision -ne $starter.release_workflow_revision",
            workflow,
        )
        self.assertIn(f"workflow-$($consumer.workflow_revision)", workflow)
        self.assertNotIn("workflow-0a12ab0352c8eb27b233997a117214da40af8977", workflow)
        self.assertEqual(settings["workflow_revision"], settings["release_workflow_revision"])

    def test_approved_scope_is_bound_to_exact_event_revisions(self):
        workflow = (pipeline.ROOT / ".github" / "workflows" / "validate.yml").read_text(
            encoding="utf-8"
        )
        script = workflow.split("          # BEGIN_SCOPE_PY\n", 1)[1].split(
            "          # END_SCOPE_PY\n", 1
        )[0]
        script = textwrap.dedent(script)
        base, head, other = "a" * 40, "b" * 40, "c" * 40
        event = {"pull_request": {"base": {"sha": base}, "head": {"sha": head},
                                  "body": "<!-- vpx-review-scope\nsetting:unauthorized\n-->"},
                 "before": base, "after": head}
        approved = {"base_sha": base, "head_sha": head, "scope": ["setting:friction"]}
        cases = (
            ("pull_request", json.dumps(approved), base, head, ["setting:friction"], True),
            ("pull_request", "", base, head, [], True),
            ("pull_request", json.dumps({**approved, "base_sha": other}), base, head, [], True),
            ("pull_request", json.dumps({**approved, "head_sha": other}), base, head, [], True),
            ("push", json.dumps(approved), base, head, ["setting:friction"], True),
            ("workflow_dispatch", json.dumps(approved), base, head, ["setting:friction"], True),
            ("workflow_dispatch", json.dumps(approved), other, head, [], True),
            ("pull_request", "{", base, head, [], False),
            ("pull_request", json.dumps({**approved, "extra": True}), base, head, [], False),
            ("pull_request", json.dumps({**approved, "scope": ["invalid"]}), base, head, [], False),
            ("pull_request", json.dumps({**approved, "scope": ["setting:x", "setting:x"]}), base, head, [], False),
            ("pull_request", json.dumps({**approved, "scope": [f"setting:{i}" for i in range(513)]}), base, head, [], False),
            ("pull_request", json.dumps({**approved, "head_sha": "not-a-sha"}), base, head, [], False),
            ("unknown", json.dumps(approved), base, head, [], False),
        )
        with tempfile.TemporaryDirectory() as directory:
            event_path = Path(directory) / "event.json"
            output_path = Path(directory) / "output.txt"
            for event_name, scope, input_base, input_head, expected, success in cases:
                with self.subTest(event=event_name, scope=scope, input_base=input_base):
                    event_path.write_text(json.dumps(event), encoding="utf-8")
                    output_path.write_text("", encoding="utf-8")
                    env = {
                        **os.environ,
                        "GITHUB_EVENT_NAME": event_name,
                        "GITHUB_EVENT_PATH": str(event_path),
                        "GITHUB_OUTPUT": str(output_path),
                        "APPROVED_SCOPE": scope,
                        "INPUT_BASE_SHA": input_base,
                        "INPUT_HEAD_SHA": input_head,
                    }
                    result = subprocess.run(
                        [sys.executable, "-c", script], env=env, capture_output=True, text=True, timeout=30
                    )
                    self.assertEqual(result.returncode == 0, success, result.stderr)
                    if success:
                        output = output_path.read_text(encoding="utf-8").splitlines()
                        self.assertTrue(output[0].startswith("scope<<"))
                        self.assertEqual(output[-1], output[0].split("<<", 1)[1])
                        self.assertEqual(output[1:-1], expected)


if __name__ == "__main__":
    unittest.main()
