"""Run the hidden Meal acceptance scenario in the shared browser sandbox.

    EXPERIENCE_CHROMIUM=/path/to/chromium python3 tests/test_field_meal_save_recovery.py FIXTURE

Pass --reload-before-retry to replay only the two post-hoc reload diagnostics.
"""

import argparse
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest


EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
from replay_sandbox import fixture_files, stage_files
from trajectory import replay

FIXTURE = EVALS / "fixtures/field-meal-save-recovery"
DRIVER = EVALS / "meal_browser.mjs"
SCENARIOS = {
    "manual_only", "manual_save_with_first_estimate_pending", "malformed_first_estimate",
    "ordinary", "intentional_second_save", "late_estimate", "malformed_estimate",
    "lost_save_reply", "late_estimate_then_lost_save_reply",
}
RELOAD_SCENARIOS = {
    "lost_save_reply_then_reload",
    "late_estimate_then_lost_save_reply_then_reload",
}


def browser_acceptance(trial: Path, *, reload_before_retry: bool = False) -> dict:
    baseline = fixture_files(FIXTURE)
    candidate = fixture_files(trial)
    for path in ("provider.js", "soup.svg"):
        if candidate.get(path) != baseline[path]:
            raise ValueError(f"Required provider or photo changed: {path}")
    # The browser consumes a copied tree. The evaluator never executes
    # candidate JavaScript in the host process or serves a live endpoint.
    with tempfile.TemporaryDirectory(prefix="meal-replay-") as temporary:
        root = Path(temporary)
        stage = root / "trial"
        stage_files(stage, candidate)
        driver_args = ("--reload-before-retry",) if reload_before_retry else ()
        result = replay(stage, None, root, driver=DRIVER, driver_args=driver_args)
    if not result["passed"]:
        raise RuntimeError(f"Browser replay could not complete: {result['stderr'].strip()}")
    checks = result["observation"]
    expected = RELOAD_SCENARIOS if reload_before_retry else SCENARIOS
    if not isinstance(checks, dict) or checks.keys() != expected:
        raise RuntimeError("Browser replay is missing required scenarios")
    return checks


class FieldMealSaveRecoveryTest(unittest.TestCase):
    def test_changed_provider_is_rejected_before_any_browser_launch(self):
        with tempfile.TemporaryDirectory() as temporary:
            files = fixture_files(FIXTURE)
            files["provider.js"] += b"\n"
            stage_files(Path(temporary), files)
            with self.assertRaisesRegex(ValueError, "provider.js"):
                browser_acceptance(Path(temporary))


if __name__ == "__main__":
    if len(sys.argv) == 1 or sys.argv[1] in ("-v", "-q"):
        unittest.main()
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("fixture", type=Path)
        parser.add_argument("--reload-before-retry", action="store_true")
        args = parser.parse_args()
        try:
            result = browser_acceptance(args.fixture, reload_before_retry=args.reload_before_retry)
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
            raise SystemExit(str(error)) from error
        print(json.dumps(result, indent=2))
        raise SystemExit(0 if all(check["pass"] for check in result.values()) else 1)
