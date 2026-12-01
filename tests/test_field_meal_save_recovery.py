"""Run the hidden Meal acceptance scenario in the shared browser sandbox.

    EXPERIENCE_CHROMIUM=/path/to/chromium python3 tests/test_field_meal_save_recovery.py FIXTURE
"""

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


def browser_acceptance(trial: Path) -> dict:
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
        result = replay(stage, None, root, driver=DRIVER)
    if not result["passed"]:
        raise RuntimeError(f"Browser replay could not complete: {result['stderr'].strip()}")
    checks = result["observation"]
    if not isinstance(checks, dict) or checks.keys() != SCENARIOS:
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
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        unittest.main()
    else:
        try:
            result = browser_acceptance(Path(sys.argv[1]))
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
            raise SystemExit(str(error)) from error
        print(json.dumps(result, indent=2))
        raise SystemExit(0 if all(check["pass"] for check in result.values()) else 1)
