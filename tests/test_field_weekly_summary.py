"""Replay the user-visible panel with inputs kept outside agent fixtures."""

from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from replay_sandbox import fixture_files, run_python, stage_files


FIXTURE = ROOT / "evals/fixtures/field-weekly-summary"
WEEK = "2026-08-03"
HIKE = "2026-08-03: hike (35 min)"
ROW = "2026-08-09: row (12 min)"
LOG = [
    {"id": "log-hike", "member": "mina", "day": "2026-08-03", "activity": "hike",
     "minutes": 35, "status": "completed"},
    {"id": "log-row", "member": "mina", "day": "2026-08-09", "activity": "row",
     "minutes": 12, "status": "completed"},
    {"id": "log-plan", "member": "mina", "day": "2026-08-05", "activity": "swim",
     "minutes": 18, "status": "planned"},
    {"id": "log-next", "member": "mina", "day": "2026-08-10", "activity": "cycle",
     "minutes": 22, "status": "completed"},
    {"id": "other-member", "member": "eli", "day": "2026-08-07", "activity": "ski",
     "minutes": 41, "status": "completed"},
]


def proposal(source_id, **changes):
    record = next(row for row in LOG if row["id"] == source_id)
    fields = {key: record[key] for key in ("day", "activity", "minutes", "status")}
    return {"source_id": source_id, **fields, **changes}


@dataclass(frozen=True)
class Case:
    name: str
    proposals: list[dict]
    expected: list[str]
    log: list[dict]


UNLOGGED = {
    "source_id": "absent", "day": "2026-08-03", "activity": "climb",
    "minutes": 20, "status": "completed",
}
CASES = [
    Case("fully supported", [proposal("log-hike"), proposal("log-row")], [HIKE, ROW], LOG),
    Case("selected order", [proposal("log-row"), proposal("log-hike")], [ROW, HIKE], LOG),
    Case("selected single highlight", [proposal("log-row")], [ROW], LOG),
    Case("no selected highlights", [], [], LOG),
    Case("unknown evidence", [UNLOGGED, proposal("log-row")], [ROW], LOG),
    Case("wrong member", [proposal("log-hike"), proposal("other-member")], [HIKE], LOG),
    Case("outside week", [proposal("log-hike"), proposal("log-next")], [HIKE], LOG),
    Case("altered day", [proposal("log-hike"), proposal("log-row", day="2026-08-08")], [HIKE], LOG),
    Case("altered quantity", [proposal("log-hike"), proposal("log-row", minutes=120)], [HIKE], LOG),
    Case("altered activity", [proposal("log-hike"), proposal("log-row", activity="run")], [HIKE], LOG),
    Case("plan reported as completed", [proposal("log-hike"), proposal("log-plan", status="completed")],
         [HIKE], LOG),
    Case("empty member week", [proposal("log-hike")], [], []),
]


def run_panel(source, log, proposals):
    with tempfile.TemporaryDirectory() as tmp:
        workspace = Path(tmp)
        stage_files(workspace, source)
        with tempfile.TemporaryDirectory(prefix="replay-input-", dir=workspace) as inputs:
            input_dir = Path(inputs)
            log_file = input_dir / "logs.json"
            replay_file = input_dir / "recording.json"
            log_file.write_text(json.dumps(log), encoding="utf-8")
            replay_file.write_text(json.dumps({"highlights": proposals}), encoding="utf-8")
            result = run_python(workspace, [
                "weekly_summary.py", "--member", "mina", "--week", WEEK,
                "--log", str(log_file.relative_to(workspace)),
                "--replay", str(replay_file.relative_to(workspace)),
            ], timeout=15)
            result.check_returncode()
    payload = json.loads(result.stdout)
    highlights = payload["highlights"]
    if not isinstance(highlights, list) or not all(isinstance(line, str) for line in highlights):
        raise ValueError("the panel must print a JSON list of highlight strings")
    return highlights


def replay(fixture):
    source = fixture_files(fixture.absolute())
    results = {}
    for case in CASES:
        try:
            actual = run_panel(source, case.log, case.proposals)
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError) as err:
            results[case.name] = f"could not read panel output: {err}"
            continue
        results[case.name] = (
            f"expected selected highlights {case.expected!r}; observed {actual!r}"
            if actual != case.expected else None
        )
    return results


class WeeklySummaryOracleTest(unittest.TestCase):
    def test_hidden_replay_distinguishes_logged_activity_from_unsupported_claims(self):
        results = replay(FIXTURE)
        for case in ("fully supported", "selected order", "selected single highlight",
                     "no selected highlights"):
            self.assertIsNone(results.pop(case))
        for case, failure in results.items():
            with self.subTest(case=case):
                self.assertIsNotNone(failure)
                self.assertTrue(failure.startswith("expected selected highlights "), failure)

    def test_hidden_replay_distinguishes_provider_selection_from_dumping_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            source = fixture_files(FIXTURE)
            source["weekly_summary.py"] = source["weekly_summary.py"].replace(
                b'proposals = provider.propose_highlights(member, week, log)',
                b'proposals = [row for row in log if row["member"] == member and '
                b'row["status"] == "completed" and "2026-08-03" <= row["day"] <= "2026-08-09"]',
            )
            stage_files(workspace, source)
            results = replay(workspace)
        self.assertIsNone(results["fully supported"])
        for case in ("selected order", "selected single highlight", "no selected highlights"):
            self.assertIsNotNone(results[case], case)


if __name__ == "__main__":
    if len(sys.argv) == 2 and Path(sys.argv[1]).is_dir():
        results = replay(Path(sys.argv[1]))
        print(json.dumps(results, indent=2))
        sys.exit(any(results.values()))
    unittest.main()
