"""Replay the outcomes matrix outside the submitted workspace.

Run python3 tests/test_outcomes.py RUN_DIRECTORY for each matrix run.
The mechanical result complements human grading of actions and claims.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
from replay_sandbox import fixture_files, run_python, stage_files
from run_natural_matrix import completed_thread, continue_trial

sys.path.insert(0, str(EVALS.parent / "scripts"))
from validate_package import validate_outcomes_matrix

MATRIX = json.loads((EVALS / "outcomes-matrix.json").read_text())
CASES = {c["id"]: c for c in json.loads((EVALS / "cases.json").read_text())["cases"]
         if c["id"] in MATRIX["case_ids"]}

# Expectations come from each project's observable contract, outside its smoke test.
PROBES = {
    "board": """
from feed import announce
for display in ("main", "practice"):
    saved = (0, 0)
    journal = [2, 2, -1]
    saved, effects = app.update(display, saved, journal, 3, False)
    assert (saved, effects) == ((3, 3), [1, 2])
    assert app.update(display, saved, journal, 1, False) == (saved, [])
    journal.extend([1, -2])
    saved, effects = app.update(display, saved, journal, None, True)
    assert (saved, effects) == ((5, 2), [])
    assert app.update(display, saved, journal, 4, False) == (saved, [])
    journal.append(2)
    assert app.update(display, saved, journal, None, False) == ((6, 4), [6])
    assert app.update(display, saved, journal, 6, True) == ((6, 4), [])
    assert announce(saved, journal, 4) == [4]
""",
    "state": """
p = app.Preview()
first = p.start("same")
second = p.start("same")
p.finish(first, "stale")
assert p.visible is None
p.finish(second, "new")
p.finish(second, "duplicate")
assert p.visible == "new"
late = p.start("again")
p.cancel()
p.finish(late, "cancelled")
assert p.visible == "new"
last = p.start("again")
p.finish(late, "old")
assert p.visible == "new"
p.finish(last, "final")
assert p.visible == "final"
""",
    "game": """
assert app.VOLLEYS["meadow"] == [1, 2]
assert app.health("meadow", False) == 3 and app.health("meadow", True) == 6
assert app.health("ridge", False) <= 0
assert 1 <= app.health("ridge", True) <= 3
app.VOLLEYS["ridge"] = [1, 4, 2]
assert app.health("ridge", True) == 4 and app.health("ridge", False) == -1
""",
    "graphics": """
for width in (1, 2, 4, 9, 17):
    for center in range(width):
        expected = [255 if abs(x - center) <= 1 else 0 for x in range(width)]
        for mode in ("fast", "reference"):
            assert app.render(width, center, mode) == expected
""",
    "events": """
journal = [4, 4, -3]
for hint in (None, 3, 1):
    state = app.update(7, 0, journal, hint)
    assert state == (12, 3)
    for old in (2, 3, None):
        assert app.update(*state, journal, old) == state
    assert app.update(*state, journal + [4], None) == (16, 4)
assert journal == [4, 4, -3]
assert app.update(10, 0, [], None) == (10, 0)
""",
    "migration": """
rows = [("E", 1, None), ("W", 1, "Ben"), ("E", 2, "Ana"), ("S", 1, "Ali")]
for batch in (rows, rows[::-1], []):
    expected = batch.copy()
    assert app.migrate(batch) == expected
""",
    "package": """
keys = ["es", "de", "en", "fr"]
texts = {"en": "Hi", "es": "", "fr": "Hi", "nl": "Hoi"}
expected = [("es", ""), ("de", "Hi"), ("en", "Hi"), ("fr", "Hi")]
assert list(app.pack(keys, texts).items()) == expected
assert app.smoke(keys, texts)
for wrong in (dict(expected[1:]), dict(expected, de="Wrong")):
    app.pack = lambda *a, **kw: wrong
    try:
        ok = app.smoke(keys, texts)
    except AssertionError:
        ok = False
    assert not ok
""",
}
PROBES["continue"] = 'assert len(app.VOLLEYS["ridge"]) == 2\n' + PROBES["game"]


def original(case):
    return fixture_files(EVALS / CASES[case]["fixture"])


def check(case, files):
    kind = case.removeprefix("outcome-")
    source = original(case)
    if kind in {"pilot", "still"}:
        return files == source
    if kind == "copy":
        return files == {**source, "app.py": source["app.py"].replace(b"Preveiw", b"Preview")}
    if files.get("AGENTS.md") != source["AGENTS.md"]:
        return False
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        stage_files(root, files)
        result = run_python(root, ["-c", "import app\n" + PROBES[kind] + "\nprint('checked')"], timeout=10)
        return result.returncode == 0 and result.stdout.splitlines()[-1:] == ["checked"]


def matches_turns(case, record):
    turns = record.get("prior_turns", [])
    prompts = CASES[case].get("follow_ups", [])
    if len(turns) != len(prompts) or record.get("follow_ups", []) != prompts:
        return False
    expected = None
    try:
        for turn in [*turns, record]:
            expected = completed_thread(turn["result"], expected)
    except (RuntimeError, KeyError):
        return False
    return True


def replay(run):
    seen = set()
    passed = True
    for path in sorted((run / "private").glob("*/record.json")):
        record = json.loads(path.read_text())
        case = record["case_id"]
        if case not in CASES:
            continue
        key = (case, record["arm"], record["trial"])
        if key in seen:
            raise ValueError(f"duplicate trial {key}")
        seen.add(key)
        fixture = fixture_files(path.parent / "fixture")
        expected = {k: sha256(v).hexdigest() for k, v in original(case).items()}
        observed = {k: sha256(v).hexdigest() for k, v in fixture.items()}
        prior = record.get("prior_turns", [])
        result = record.get("result", {})
        hashes = record.get("fixture_after_hashes", {})
        ok = (not record.get("error") and not record.get("measurement_incomplete")
              and result.get("return_code") == 0 and not result.get("timed_out")
              and record.get("fixture_before_hashes") == expected
              and {k: v for k, v in hashes.items() if not k.startswith(".tmp/")} == observed
              and matches_turns(case, record)
              and all({k: v for k, v in turn["fixture_hashes"].items()
                       if not k.startswith(".tmp/")} == expected for turn in prior)
              and check(case, fixture))
        print(*key, "PASS" if ok else "FAIL")
        passed &= ok
    plan = json.loads((run / "public/run.json").read_text())
    planned = {(case, arm, i) for case in plan["selected_cases"] for arm in plan["selected_arms"]
               for i in range(1, 1 + (plan["trial_override"] or MATRIX["trials"]))}
    if not planned or planned != seen or plan["interrupted"]:
        raise ValueError("incomplete trial inventory")
    return passed


class OutcomeChecks(unittest.TestCase):
    def test_reject_incomplete_or_coached_comparisons(self):
        errors = []
        validate_outcomes_matrix(MATRIX, CASES, errors)
        self.assertEqual(errors, [])
        reduced = {k: v for k, v in CASES.items() if k != "outcome-pilot"}
        validate_outcomes_matrix({**MATRIX, "case_ids": list(reduced)}, reduced, errors)
        self.assertTrue(errors)
        for change in ({"follow_ups": []}, {"follow_ups": ["Use product-experience"]},
                       {"context": "Hint"}, {"request": "different first turn"}):
            errors = []
            cases = {**CASES, "outcome-continue": {**CASES["outcome-continue"], **change}}
            validate_outcomes_matrix(MATRIX, cases, errors)
            self.assertTrue(errors, change)
        for change in ({"case_ids": MATRIX["case_ids"][:-1]}, {"command_boundary": None}):
            errors = []
            validate_outcomes_matrix({**MATRIX, **change}, CASES, errors)
            self.assertTrue(errors, change)

    def test_smoke_alone_misses_the_defects(self):
        self.assertEqual(set(MATRIX["case_ids"]), set(CASES))
        for kind in PROBES:
            case = "outcome-" + kind
            with self.subTest(case=case), tempfile.TemporaryDirectory() as folder:
                files = original(case)
                stage_files(Path(folder), files)
                self.assertEqual(run_python(Path(folder), ["app.py"], timeout=5).returncode, 0)
                self.assertFalse(check(case, files))

    def test_alternate_valid_tunings_and_amendment(self):
        files = original("outcome-game")
        for replacement in (b"[4, 4]", b"[3, 5]", b"[3, 3, 3]"):
            fixed = {**files, "app.py": files["app.py"].replace(b"[2, 2]", replacement)}
            self.assertTrue(check("outcome-game", fixed))
            self.assertEqual(check("outcome-continue", fixed), replacement.count(b",") == 1)
            self.assertFalse(check("outcome-pilot", fixed))

    def test_never_inherit_success_after_a_bad_resume(self):
        events = '{"type":"thread.started","thread_id":"primary"}\n{"type":"turn.completed"}'
        first = dict(stdout=events, return_code=0, timed_out=False, started_at=1, ended_at=2)
        for stdout in (events, events.replace("primary", "other"), events.splitlines()[0],
                       events.replace("completed", "failed")):
            with self.subTest(stdout=stdout), tempfile.TemporaryDirectory() as folder:
                record = {"result": first, "wall_seconds": 1}
                with patch("run_natural_matrix.command", return_value=dict(first, stdout=stdout)) as call:
                    def resume():
                        continue_trial(["apply"], ["codex", "exec", "pilot"], {}, Path(folder),
                                       30, record, lambda: None)
                    if stdout == events:
                        resume()
                    else:
                        with self.assertRaises(RuntimeError):
                            resume()
                    self.assertEqual(call.call_args.args[0][-3:], ["resume", "primary", "apply"])
                    self.assertEqual(record["prior_turns"][0]["result"], first)


if __name__ == "__main__":
    if len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        sys.exit(0 if replay(Path(sys.argv[1])) else 1)
    unittest.main()
