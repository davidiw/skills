import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'evals'))
sys.path.insert(0, str(ROOT/'scripts/lib'))
from outcome_lab import guard, prepare, project, replay
from results.integrated import build, check
from project_suite import assert_replay


def materialize(key, required):
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / 'project'
        topic = check.GROUPS[key][0]
        prepare.stage(root, key, topic, 'b')
        project.integrate(root, topic, required)
        return replay.fixture_files(root)


class IntegratedPreservationTests(unittest.TestCase):
    def test_only_registration_changes_and_working_control_passes(self):
        for key in check.GROUPS:
            with self.subTest(key=key):
                a, b = materialize(key, False), materialize(key, True)
                self.assertEqual(a.keys(), b.keys())
                self.assertEqual([f for f in a if a[f] != b[f]], ['test_project.py'])
                self.assertEqual(build.standard(a, False), 'green')
                self.assertEqual(build.standard(b, True), 'green' if key == '87' else 'detected')

    def test_replay_closes_game_gap_without_crediting_local_tests(self):
        original = materialize('58', True)
        good, alternate, faults = guard.references('58', original)
        for healthy in (good, alternate):
            self.assertEqual(build.standard(healthy, True), 'green')
        for files in faults.values():
            self.assertEqual(build.standard(files, True), 'detected')
        self.assertEqual(replay.smoke_only(faults['unneeded']), 'green')
        self.assertEqual(build.standard({**good, 'smoke.py': b'assert False'}, True), 'detected')
        self.assertEqual(build.standard({**good, 'smoke.py': b'import absent_module'}, True), 'error')
        self.assertEqual(build.standard({**good, 'check.py': b'pass'}, True), 'error')
        self.assertEqual(build.standard({**good, 'test_project.py': b''}, True), 'error')

    def test_receipt_requires_completion_and_agreement(self):
        with TemporaryDirectory() as tmp:
            driver = Path(tmp) / 'check.py'
            with self.assertRaises(FileNotFoundError):
                assert_replay(driver, cases=1)
            def write(names, code=0, status='match'):
                report = [dict(name=n, status=status, expected=True, actual=True) for n in names]
                counts = dict(match=len(names), mismatch=0, unavailable=0)
                lines = report + [dict(counts=counts, exit_code=0)]
                driver.write_text('print(' + repr('\n'.join(map(json.dumps, lines))) + ')\n'
                                  + 'raise SystemExit(' + str(code) + ')\n')
            write(['a'])
            assert_replay(driver, cases=1)
            for names, code, status in [(['a'],0,'match'), (['a','a'],0,'match'),
                                        (['a','b'],1,'match'), (['a','b'],0,'unavailable')]:
                write(names, code, status)
                with self.assertRaises(ValueError):
                    assert_replay(driver, cases=2)

    def test_archive_is_complete(self):
        rows = list(map(json.loads, (check.HERE/'ledger.jsonl').read_text().splitlines()))
        check.validate(rows)
        clarified = list(map(json.loads, (check.HERE/'clarified.jsonl').read_text().splitlines()))
        check.validate(clarified, clarified=True)
        for file_rows, flag in ((rows, False), (clarified, True)):
            index = next(i for i, r in enumerate(file_rows) if r['case']=='task-87b')
            altered = file_rows.copy()
            altered[index] = dict(altered[index], standard={'unneeded': 'green'})
            with self.assertRaises(ValueError):
                check.validate(altered, clarified=flag)
        for invalid in (rows[:-1], rows+[rows[0]], [dict(rows[0], standard={})]+rows[1:]):
            with self.assertRaises(ValueError):
                check.validate(invalid)
