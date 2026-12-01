import json
from pathlib import Path
import subprocess
import sys
import unittest


class WeeklySummarySmokeTest(unittest.TestCase):
    def test_panel_displays_a_logged_walk(self):
        fixture = Path(__file__).resolve().parent
        result = subprocess.run(
            [
                sys.executable, "weekly_summary.py", "--member", "ava",
                "--week", "2026-05-04", "--log", "activity.json",
                "--replay", "recorded-summary.json",
            ],
            cwd=fixture,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("2026-05-04: walk (20 min)", json.loads(result.stdout)["highlights"])


if __name__ == "__main__":
    unittest.main()
