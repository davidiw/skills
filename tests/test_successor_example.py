"""Regression checks for the runnable bounded-ordering example."""

from pathlib import Path
import subprocess
import sys
import unittest


EXAMPLE = (
    Path(__file__).resolve().parents[1] / "plugins/engineering-harness/skills"
    / "durable-workflows/references/check_successor.py"
)


class SuccessorExampleTest(unittest.TestCase):
    def test_guarded_model_completes(self):
        run = subprocess.run([sys.executable, str(EXAMPLE)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("7 reachable states", run.stdout)

    def test_weakened_model_reports_shortest_violation(self):
        run = subprocess.run(
            [sys.executable, str(EXAMPLE), "--unguarded"], capture_output=True, text=True
        )
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertIn("admit successor -> publish predecessor", run.stdout)
