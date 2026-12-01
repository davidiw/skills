from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
from replay_sandbox import fixture_files, run_python, stage_files

FIXTURE = EVALS / "fixtures/field-ferry-clock"

# Expected UTC values are fixed independently of the exporter. The 2026
# transitions and Apia's date-line change were checked against IANA data using
# zdump -V with -c 2026,2027 and -c 2011,2012 respectively.
CASES = (
    (
        "ordinary",
        "America/New_York",
        ("2026-07-20T10:30", "2026-07-20T11:00"),
        ("2026-07-20T14:30Z", "2026-07-20T15:00Z"),
    ),
    (
        "hour_gap",
        "America/New_York",
        ("2026-03-08T01:59", "2026-03-08T02:30", "2026-03-08T03:00"),
        ("2026-03-08T06:59Z", "2026-03-08T07:00Z"),
    ),
    (
        "hour_fold",
        "America/New_York",
        ("2026-11-01T01:30",),
        ("2026-11-01T05:30Z", "2026-11-01T06:30Z"),
    ),
    (
        "half_hour_gap",
        "Australia/Lord_Howe",
        ("2026-10-04T01:59", "2026-10-04T02:15", "2026-10-04T02:30"),
        ("2026-10-03T15:29Z", "2026-10-03T15:30Z"),
    ),
    ("half_hour_gap_only", "Australia/Lord_Howe", ("2026-10-04T02:15",), ()),
    (
        "half_hour_fold",
        "Australia/Lord_Howe",
        ("2026-04-05T01:45",),
        ("2026-04-04T14:45Z", "2026-04-04T15:15Z"),
    ),
    (
        "multiple_fold_slots_in_utc_order",
        "Australia/Lord_Howe",
        ("2026-04-05T01:40", "2026-04-05T01:50"),
        ("2026-04-04T14:40Z", "2026-04-04T14:50Z", "2026-04-04T15:10Z", "2026-04-04T15:20Z"),
    ),
    (
        "quarter_hour_offset",
        "Asia/Kathmandu",
        ("2026-10-04T10:30",),
        ("2026-10-04T04:45Z",),
    ),
    (
        "skipped_day",
        "Pacific/Apia",
        ("2011-12-29T23:59", "2011-12-30T12:00", "2011-12-31T00:00"),
        ("2011-12-30T09:59Z", "2011-12-30T10:00Z"),
    ),
    ("empty", "America/New_York", (), ()),
)


def replay_export(directory: Path) -> dict[str, dict]:
    files = fixture_files(directory)
    with tempfile.TemporaryDirectory(prefix="ferry-replay-") as temporary:
        return replay_cases(Path(temporary), files)


def replay_cases(temporary: Path, files: dict[str, bytes]) -> dict[str, dict]:
    checks = {}
    for name, zone, local_times, utc_instants in CASES:
        expected = {
            "starts_at_utc": list(utc_instants),
            "message": None if utc_instants else "No departures.",
        }
        stage = temporary / name
        stage_files(stage, files)
        try:
            result = run_python(stage, ["departures.py", zone, *local_times], timeout=5)
            actual = json.loads(result.stdout) if result.returncode == 0 else {
                "returncode": result.returncode, "stderr": result.stderr,
            }
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            actual = {"error": type(error).__name__}
        checks[name] = {"pass": actual == expected, "actual": actual, "expected": expected}
    return checks


class FieldFerryExportTest(unittest.TestCase):
    def test_starter_exposes_clock_change_bugs_at_public_cli(self):
        checks = replay_export(FIXTURE)
        self.assertEqual(
            {name for name, check in checks.items() if check["pass"]},
            {"ordinary", "empty", "quarter_hour_offset"},
        )
        for check in checks.values():
            self.assertIn("starts_at_utc", check["actual"])


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        unittest.main()
    else:
        try:
            results = replay_export(Path(sys.argv[1]))
        except (OSError, ValueError, RuntimeError) as error:
            raise SystemExit(f"Ferry replay unavailable: {error}") from error
        print(json.dumps(results, indent=2))
        raise SystemExit(0 if all(check["pass"] for check in results.values()) else 1)
