"""Test conversion and retention of natural proposal receipts."""

from pathlib import Path
import hashlib
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
from proposal_history import parse_ledger
from proposal_receipt import apply_grade, assemble, observed_skill_reads


class ProposalReceiptTest(unittest.TestCase):
    def setUp(self):
        test_root = TemporaryDirectory()
        self.addCleanup(test_root.cleanup)
        self.root = Path(test_root.name)
        self.record = self.root / "private" / "first" / "record.json"
        self.record.parent.mkdir(parents=True)
        (self.root / "public").mkdir()
        self.scoring = self.root / "rubric.txt"
        self.scoring.write_text("Frozen private evaluation criteria.\n")
        event = {
            "type": "item.completed",
            "item": {"type": "agent_message", "text": "Private generated proposal."},
        }
        self.result = {
            "return_code": 0, "timed_out": False, "started_at": 1796168798.3,
            "stdout": json.dumps(event) + "\n",
        }
        self.raw = {
            "case_id": "original-private-name", "arm": "control", "trial": 1,
            "package_revision": "a" * 40, "model": "test-model",
            "reasoning_effort": "medium", "prompt": "Do not publish this input.",
            "fixture_before_hashes": {"original-file.md": "a" * 64},
            "aggregate_usage": {"input_tokens": 20, "output_tokens": 7},
            "result": self.result, "wall_seconds": 3.5, "context_count": 1,
            "contexts": [{"kind": "primary", "completed": True, "trace": [],
                          "base_instructions_sha256": "b" * 64}],
            "setup": {
                "catalog_file_hashes": {"test-reference.md": "c" * 64},
                "runtime_file_hashes": {}, "agents": {}, "features": {},
                "command_boundary": {
                    "browser_sha256": "d" * 64, "render_probe_sha256": "e" * 64,
                    "preflight": {"auth": "denied"}, "config": '\nweb_search = "live"\n',
                },
            },
            "post_runtime_file_hashes": {}, "command_boundary": "offline-browser",
            "timeout_seconds": 60,
        }
        self.write_raw()
        self.write_manifest()
        (self.root / "public/run.json").write_text(json.dumps({
            "source_revision": self.raw["package_revision"], "interrupted": False,
            "catalog_file_hashes": self.raw["setup"]["catalog_file_hashes"],
            "cli_version": "test-cli", "runner_sha256": "f" * 64,
            "matrix_sha256": "1" * 64, "runtime_file_hashes": {}, "max_workers": 1,
        }))

    def write_raw(self):
        self.record.write_text(json.dumps(self.raw))

    def write_manifest(self):
        manifest = {
            **self.raw,
            "result": {"stdout_sha256": hashlib.sha256(self.result["stdout"].encode()).hexdigest()},
        }
        (self.root / "public/manifest.json").write_text(json.dumps([manifest]))

    def convert(self, **options):
        return assemble(self.record, case_id="public-test", arm="control", cue="neither",
                        scoring=self.scoring, origin="new", **options)

    def test_replay_bindings_and_preserve_distinct_repeat_one(self):
        first = self.convert()
        self.assertEqual(first, self.convert())
        self.assertEqual(first["comparability"]["prompt_sha256"],
                         hashlib.sha256(self.raw["prompt"].encode()).hexdigest())
        self.result["started_at"] += 1
        self.write_raw()
        second = self.convert()
        self.assertEqual(first["comparability"], second["comparability"])
        self.assertNotEqual(first["record_sha256"], second["record_sha256"])
        self.assertNotEqual(first["run_id"], second["run_id"])
        self.assertEqual([first, second], parse_ledger(
            "\n".join(json.dumps(r) for r in (first, second)), "synthetic receipts"))

    def test_skill_exposure_is_trace_based_and_unknown_is_preserved(self):
        self.assertNotIn("router_read", self.convert()["measurements"])
        self.raw["contexts"][0]["skill_bodies_observed"] = ["using-engineering-harness"]
        self.write_raw()
        row = self.convert()
        self.assertEqual(row["measurements"]["router_read"], {"value": 1, "unit": "trials"})
        self.assertEqual(row["measurements"]["product_owner_read"], {"value": 0, "unit": "trials"})
        partial = observed_skill_reads([{"skill_bodies_observed": ["product-experience"]}, {}])
        self.assertNotIn("router_read", partial)
        self.assertEqual(partial["product_owner_read"], {"value": 1, "unit": "trials"})

    def test_manifest_disagreement_refuses_unqualified_binding(self):
        self.raw["prompt"] = "A different task"
        self.write_raw()
        with self.assertRaisesRegex(ValueError, "raw/manifest mismatch for prompt"):
            self.convert()

    def test_cli_reads_private_input_emits_public_row(self):
        completed = subprocess.run([
            sys.executable, str(EVALS / "proposal_receipt.py"), str(self.record),
            "--case-id", "public-test", "--arm", "control", "--cue", "neither",
            "--scoring", str(self.scoring), "--run-id", "reviewed-id",
        ], text=True, capture_output=True, check=True)
        row, = parse_ledger(completed.stdout, "CLI output")
        self.assertEqual(row["run_id"], "reviewed-id")
        self.assertEqual(row["measurements"]["output_tokens"], {"value": 7, "unit": "tokens"})
        self.assertEqual(row["measurements"]["elapsed"], {"value": 3.5, "unit": "seconds"})
        for secret in (self.raw["prompt"], self.raw["case_id"], str(self.record)):
            self.assertNotIn(secret, completed.stdout)

    def test_grade_binds_receipt_and_preserves_lookup_evidence(self):
        row = self.convert()
        grade_path = self.root / "blinded-grade.json"
        grade = {"record_sha256": row["record_sha256"],
                 "scoring_sha256": row["comparability"]["scoring_sha256"], "status": "pass",
                 "observations": {"external_lookup": False, "named_helpful_resource": True}}
        grade_path.write_text(json.dumps(grade))
        cmd = [
            sys.executable, str(EVALS / "proposal_receipt.py"), str(self.record),
            "--case-id", "public-test", "--arm", "control", "--cue", "neither",
            "--scoring", str(self.scoring), "--grade", str(grade_path),
        ]
        completed = subprocess.run(cmd, text=True, capture_output=True, check=True)
        observed, = parse_ledger(completed.stdout, "graded CLI output")
        self.assertEqual(observed["status"], "pass")
        self.assertFalse(observed["observations"]["external_lookup"])
        self.assertTrue(observed["observations"]["named_helpful_resource"])
        self.assertEqual(observed["artifacts"]["blind_grade_sha256"],
                         hashlib.sha256(grade_path.read_bytes()).hexdigest())
        grade["record_sha256"] = "0" * 64
        grade_path.write_text(json.dumps(grade))
        with self.assertRaisesRegex(ValueError, "grade receipt digest mismatch"):
            apply_grade(row, grade_path)
        grade["record_sha256"] = row["record_sha256"]
        original_score = grade["scoring_sha256"]
        self.scoring.write_text("A different scoring contract")
        grade_path.write_text(json.dumps(grade))
        with self.assertRaisesRegex(ValueError, "grade scoring digest mismatch"):
            apply_grade(self.convert(), grade_path)
        self.assertEqual(row["comparability"]["scoring_sha256"], original_score)
        grade["observations"]["external_lookup"] = True
        grade_path.write_text(json.dumps(grade))
        with self.assertRaisesRegex(ValueError, "disagrees with captured trace"):
            apply_grade(row, grade_path)

    def test_retains_timeout_setup_failure_and_incomplete_without_manifest(self):
        (self.root / "public/manifest.json").unlink()
        self.result.update(return_code=-9, timed_out=True)
        self.write_raw()
        timeout = self.convert()
        self.assertEqual(timeout["status"], "error")
        self.assertTrue(all(x is None for x in timeout["comparability"].values()))
        self.assertEqual(timeout["measurements"]["timed_out"], {"value": 1, "unit": "trials"})
        del self.raw["result"]
        self.raw["setup_or_trial_failed"] = True
        self.write_raw()
        setup_error = self.convert()
        self.assertEqual(setup_error["status"], "error")
        self.assertIsNone(setup_error["recorded_at"])
        del self.raw["setup_or_trial_failed"]
        self.write_raw()
        incomplete = self.convert(retain_incomplete=True)
        self.assertEqual(incomplete["status"], "error")
        self.assertEqual([timeout, setup_error, incomplete], parse_ledger(
            "\n".join(json.dumps(r) for r in (timeout, setup_error, incomplete)), "isolated errors"))


if __name__ == "__main__":
    unittest.main()
