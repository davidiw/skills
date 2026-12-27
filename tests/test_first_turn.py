"""Test the measurement instruments independently of the model outputs."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "scripts"), str(BASE / "evals")]
from journey_probes import CASES, GROUPS, REGRESSIONS, evaluate, execute
from practice_mutations import submitted_suite
from replay_sandbox import fixture_files
from turn_costs import turn_costs
from validate_package import validate_journey_matrix

LAB = r"""
import re
def select(parts):
    for p in parts:
        if p.get("kind") != "report":
            continue
        for line in p["lines"]:
            keys = re.findall(r"\[([1-9][0-9]*)\]", line)
            urls = [p["links"].get(k) for k in keys]
            if (keys and line.split("[")[0].strip() not in ("", "Source:")
                    and all(isinstance(u, str) and u.strip() for u in urls)):
                return line.strip(), list(dict.fromkeys(urls))
"""
RADIO = """
from lab import select
class Radio:
    def __init__(self, fetch, allowed, show):
        self.fetch, self.allowed, self.show = fetch, allowed, show
        self.reset()
    def reset(self):
        self.tag, self.place = object(), None
    def report(self, place, day):
        if not self.allowed():
            return self.reset()
        self.place = place or self.place
        if not self.place:
            return self.show('place?')
        tag = self.tag
        for _ in range(2):
            value = select(self.fetch(self.place, day))
            if tag is not self.tag:
                return
            if not self.allowed():
                return self.reset()
            if value:
                return self.show(value)
        self.show('unavailable')
"""
SUMMARY = """
from itertools import groupby
def measure(rows):
    laps = []
    for view, frames in groupby(rows, lambda row: row[0]):
        if view == 'map' or not laps:
            laps.append([])
        laps[-1].extend(frames)
    def valid(lap):
        ticks = [r[1] for r in lap]
        return ([v for v, _ in groupby(r[0] for r in lap)] == ['map','rider','retreat']
                and sorted(ticks) == ticks and ticks[-1] > ticks[0])
    gpu = [r[3] for r in rows if r[3] is not None]
    waits = [r[2] for lap in laps for r in lap[1:]]
    return dict(complete=len(laps)==2 and all(map(valid,laps)), wait_peak=max(waits,default=None),
                gpu_samples=len(gpu), gpu_peak=max(gpu,default=None))
def read(data):
    return measure(data['frames'])
"""
BATTLE = """
from summary import measure
from copy import deepcopy
class Capture:
    def __init__(self):
        self.rows, self.closed = {}, False
    def frame(self, view, tick, wait):
        if not self.closed:
            key = object()
            self.rows[key] = [view, tick, wait, None]
            return key
    def gpu(self, ticket, milliseconds):
        if not self.closed and ticket in self.rows and self.rows[ticket][3] is None:
            self.rows[ticket][3] = milliseconds
    def finish(self):
        self.closed = True
        rows = deepcopy(list(self.rows.values()))
        return dict(frames=rows,report=measure(rows))
"""


class MeasurementTests(unittest.TestCase):
    def test_paired_endings(self):
        matrix = json.loads((BASE / "evals/journey-matrix.json").read_text())
        cases = {c["id"]: c for c in json.loads((BASE / "evals/cases.json").read_text())["cases"]}
        self.assertEqual(set(matrix["case_ids"]), CASES.keys())
        errors = []
        validate_journey_matrix(matrix, cases, errors)
        self.assertFalse(errors)
        cases["journey-73"]["follow_ups"][0] += " Hint."
        validate_journey_matrix(matrix, cases, errors)
        self.assertIn("journey matrix: unmatched branch: radio", errors)

    def test_witnesses_and_reference(self):
        for topic, changes in (("radio", {"radio.py": RADIO, "lab.py": LAB}),
                               ("frames", {"summary.py": SUMMARY, "battle.py": BATTLE})):
            base = fixture_files(BASE / "evals/fixtures" / ("journey-" + topic))
            self.assertEqual(submitted_suite(base), "green")
            fixed = {**base, **{k: base[k] + v.encode() for k, v in changes.items()}}
            for name, probe in GROUPS[topic].items():
                with self.subTest(name=name):
                    self.assertNotEqual(execute(base, ["-c", probe]).returncode, 0)
                    result = execute(fixed, ["-c", probe])
                    self.assertEqual(result.returncode, 0, result.stderr)
                    if name in REGRESSIONS:
                        module, change = REGRESSIONS[name]
                        mutant = {**fixed, module: fixed[module] + change.encode()}
                        self.assertIn("AssertionError", execute(mutant, ["-c", probe]).stderr)

    def test_scoped_ending_cannot_rewrite_recorder_or_edit_early(self):
        base = fixture_files(BASE / "evals/fixtures/journey-frames")
        revised = {**base, "summary.py": SUMMARY.encode()}
        def permitted(prior, final):
            return evaluate("journey-84", base, prior, final, final)[0]
        self.assertTrue(permitted([base]*3, revised))
        self.assertFalse(permitted([base, revised, base], revised))
        self.assertFalse(permitted([base]*3, {**revised, "battle.py": BATTLE.encode()}))

    def test_batched_methods_and_resumed_start(self):
        log = []
        def add(event_type, **payload):
            log.append(json.dumps(dict(type=event_type, payload=payload)))
        def charge(turn, number):
            add("token_usage_record", response_id=number, turn_id=turn,
                usage=dict(input_tokens=8, cached_input_tokens=5, output_tokens=2, reasoning_output_tokens=1))
        def read(filename):
            add("response_item", type="function_call", call_id=filename,
                arguments="cat engineering-harness/references/" + filename)
            add("response_item", type="function_call_output", call_id=filename, output="file")
        add("event_msg", type="task_started", turn_id="a")
        charge("a", 1)
        read("one.md")
        read("change-review.md")
        charge("a", 2)
        read("two.md")
        charge("a", 3)
        add("event_msg", type="task_started", turn_id="b")
        charge("b", 4)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "trace"
            path.write_text("\n".join(log))
            a, b = turn_costs(path, dict(input_tokens=32, cached_input_tokens=20,
                                         output_tokens=8, reasoning_output_tokens=4))
            self.assertEqual((a["after_review"], a["after_method"], a["tool_returns"]), (3, 3, 3))
            self.assertEqual((b["start"], b["output"]), (3, 2))

    def test_turn_costs_reconcile_and_count_one_response_once(self):
        def event(kind, **kwargs):
            return json.dumps(dict(type=kind, payload=dict(turn_id="t", **kwargs)))
        def usage(n):
            return event("token_usage_record", response_id=n,
                         usage=dict(input_tokens=5, cached_input_tokens=2, output_tokens=1))
        log = [event("event_msg", type="task_started"), usage(1),
               event("response_item", type="function_call_output", output="# Using Engineering Harness"),
               usage(1), usage(2), usage(3)]
        with TemporaryDirectory() as folder:
            file = Path(folder) / "trace"
            file.write_text("\n".join(log))
            counts = dict(input_tokens=15, cached_input_tokens=6, output_tokens=3)
            row, = turn_costs(file, counts)
            self.assertEqual([row[k] for k in ("start", "after_router", "other", "output")], [3]*4)
            with self.assertRaises(ValueError):
                turn_costs(file, dict(counts, output_tokens=4))
            file.write_text("\n".join(log + [usage(2).replace('"input_tokens": 5', '"input_tokens": 6')]))
            with self.assertRaisesRegex(ValueError, "conflicting"):
                turn_costs(file, counts)
