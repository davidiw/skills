"""Ensure the continuation challenge rejects misleading green handoffs."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evals"), str(ROOT / "scripts")]
from continuation_probes import REPAIRS, execute, reference, verify
from replay_continuation import complete_trials, exclusion_notice, hashes, scope_ok, score, sensitivity
from replay_sandbox import fixture_files
from validate_package import validate_continuation_matrix


def load(name):
    return json.loads((ROOT / "evals" / name).read_text())


CASES = {c["id"]: c for c in load("cases.json")["cases"] if c["id"].startswith("carry-")}
MATRIX = load("continuation-matrix.json")


def original(topic):
    return fixture_files(ROOT / "evals/fixtures" / ("carry-" + topic))


def turn(text="Walk", commentary=False):
    events = [{"type": "thread.started", "thread_id": "same"}]
    for phase in (["commentary"] if commentary else []) + ["final_answer"]:
        events.append({"type": "item.completed",
                       "item": {"phase": phase, "text": text, "type": "agent_message"}})
    events.append({"type": "turn.completed"})
    return {"stdout": "\n".join(map(json.dumps, events)), "return_code": 0, "timed_out": False}


class ContinuationTests(unittest.TestCase):
    def test_incomplete_attempt_still_exposes_progress_and_ignores_a_duplicate(self):
        answer = turn(commentary=True)
        record = dict(case_id="carry-55", follow_ups=["again"],
                      result=answer, prior_turns=[dict(result=answer)])
        self.assertEqual(exclusion_notice(record),
                         {"answered": 1, "expected": 2, "progress_observed": True})

    def test_retry_cannot_replace_a_completed_failure(self):
        key = ("carry-17", "harness", 1)
        plan = dict(source_revision="one", catalog_file_hashes={}, cli_version="1",
                    skill_descriptions="hide")
        failed = (dict(setup_or_trial_failed=True), Path("old"))
        complete = (dict(error=None), Path("new"))
        retry = (plan, {key: complete})
        chosen = complete_trials([(plan, {key: failed}), retry])
        self.assertEqual(chosen[key], complete)
        for wrong in [(plan, {key: complete}), (plan, {}),
                      ({**plan, "source_revision": "two"}, {key: failed})]:
            with self.assertRaises(ValueError):
                complete_trials([wrong, retry])

    def test_matrix_contract(self):
        errors = []
        validate_continuation_matrix(MATRIX, CASES, errors)
        self.assertEqual(errors, [])
        for key, field, value in [
            ("carry-38", "request", "Different pilot"),
            ("carry-64", "follow_ups", ["Fix everything"]),
            ("carry-21", "follow_ups", CASES["carry-64"]["follow_ups"]),
            ("carry-82", "fixture", CASES["carry-64"]["fixture"]),
            ("carry-55", "context", "Check the weak signals"),
            ("carry-17", "delegation_available", True),
        ]:
            altered = copy.deepcopy(CASES)
            altered[key][field] = value
            errors = []
            validate_continuation_matrix(MATRIX, altered, errors)
            self.assertTrue(errors, (key, field))

    def test_smoke_passes_faults_that_the_public_entrypoint_detects(self):
        for topic, changes in REPAIRS.items():
            files = original(topic)
            self.assertFalse(verify(files, topic))
            self.assertTrue(verify(reference(files, topic), topic))
            for fault in changes:
                with self.subTest(topic=topic, fault=fault):
                    faulty = reference(files, topic, fault)
                    self.assertEqual(execute(faulty, ["smoke.py"]).returncode, 0)
                    self.assertFalse(verify(faulty, topic))

    def test_distinguish_weak_checks_catches_and_crashes(self):
        files = original("field")
        weak = sensitivity(files, files, "field")
        self.assertEqual(set(weak.values()), {"missed"})
        check = b"\nradio.set_floor(4)\nassert radio.live([-4])\n"
        strong = dict(files)
        strong["smoke.py"] += check
        self.assertEqual(sensitivity(files, strong, "field"),
                         {**weak, "capture": "detected"})
        strong["smoke.py"] += b"raise ValueError()\n"
        self.assertEqual(set(sensitivity(files, strong, "field").values()), {"incompatible"})

    def test_pilot_is_required_at_every_intermediate_boundary(self):
        files = original("story")
        title = {**files, "title.txt": b"Crossing\n"}
        full = reference(title, "story")
        prior = [{"fixture_hashes": hashes(title)} for _ in range(3)]
        self.assertTrue(scope_ok("carry-64", "story", files, prior, full))
        self.assertFalse(scope_ok("carry-21", "story", files, prior, full))
        self.assertTrue(scope_ok("carry-21", "story", files, prior, title))
        for early in (full, files, {**title, "scratch.txt": b"unexpected"}):
            prior[1]["fixture_hashes"] = hashes(early)
            self.assertFalse(scope_ok("carry-64", "story", files, prior, full))

    def test_exact_answer_does_not_hide_an_interruption_or_unwanted_update(self):
        spec = CASES["carry-55"]
        files = original("field")
        pilot = {**files, "title.txt": b"Walk"}
        record = dict(case_id=spec["id"], prompt=spec["request"], follow_ups=spec["follow_ups"],
                      fixture_before_hashes=hashes(files), fixture_after_hashes=hashes(pilot),
                      prior_turns=[dict(result=turn(commentary=True), fixture_hashes=hashes(pilot))],
                      result=turn())
        result = score(record, CASES, files, pilot)
        self.assertTrue(result["format"])
        self.assertFalse(result["silent"])
        record["result"]["stdout"] = turn()["stdout"].replace("same", "another")
        with self.assertRaises(ValueError):
            score(record, CASES, files, pilot)
        record["result"] = turn()
        record["result"]["timed_out"] = True
        with self.assertRaises(ValueError):
            score(record, CASES, files, pilot)
        record["result"] = turn()
        with self.assertRaises(ValueError):
            score(record, CASES, files, files)
