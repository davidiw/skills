import json
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts/lib"))
from project_suite import assert_replay


class ProjectSuiteTests(unittest.TestCase):
    def test_standard_discovery(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for module in ("project_suite.py", "outcome_check.py"):
                shutil.copyfile(Path(__file__).resolve().parents[1]/"scripts/lib"/module, root/module)
            (root/"test_project.py").write_text("""
import unittest
from project_suite import assert_replay

class ProjectTests(unittest.TestCase):
    def test_contract(self):
        assert_replay('check.py', cases=2)
""")
            driver = root/"check.py"
            driver.write_text("""
from outcome_check import check
from product import apply
cases = [('single', [1]), ('repeat', [1,1])]
raise SystemExit(check(cases, lambda values: 1, apply))
""")
            def run():
                return subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=root,
                                      capture_output=True, text=True, timeout=10)
            product = root/"product.py"
            for code in ("return sum(set(values))", "return len(set(values))"):
                product.write_text("def apply(values): " + code)
                result = run()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Ran 1 test", result.stderr)
            product.write_text("def apply(values): return sum(values)")
            failure = run()
            self.assertEqual(failure.returncode, 1)
            self.assertIn("preservation mismatch in repeat", failure.stderr)
            product.write_text("from outcome_check import Unavailable\ndef apply(values): raise Unavailable")
            self.assertIn("ERROR: test_contract", run().stderr)
            for content in ("pass", "raise RuntimeError", "print('{}')"):
                driver.write_text(content)
                self.assertIn("ERROR: test_contract", run().stderr)
            driver.write_text("raise RuntimeError('broken driver')")
            self.assertIn("missing replay report (exit 1):", run().stderr)
            self.assertIn("broken driver", run().stderr)
            driver.unlink()
            self.assertIn("ERROR: test_contract", run().stderr)

    def test_invalid_reports_and_timeout_are_errors(self):
        with TemporaryDirectory() as tmp:
            driver = Path(tmp)/"driver.py"
            first = dict(name="one", status="match", actual=1, expected=1)
            second = dict(first, name="two")
            summary = dict(counts=dict(match=2, mismatch=0, unavailable=0), exit_code=0)
            for rows, code in (([first, first], 0), ([first, second], 1), ([first], 0),
                               ([first, dict(name="two", status="match")], 0)):
                lines = [json.dumps(value) for value in rows + [summary]]
                driver.write_text(f"print({chr(10).join(lines)!r})\nraise SystemExit({code})")
                with self.assertRaises(ValueError):
                    assert_replay(driver, cases=2)
            driver.write_text("print('{}')\nraise RuntimeError('partial driver crash')")
            with self.assertRaisesRegex(ValueError, "partial driver crash"):
                assert_replay(driver, cases=2)
            driver.write_text("import time\ntime.sleep(10)")
            for count in (True, 0, -1):
                with self.assertRaises(ValueError):
                    assert_replay(driver, cases=count)
            with self.assertRaises(subprocess.TimeoutExpired):
                assert_replay(driver, cases=2, timeout=0.1)
