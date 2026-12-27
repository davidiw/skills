from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'evals'))
from outcome_lab.replay import (ARENA, DISPATCH, FLOOR, assess_files, execute, hashes, result)
from replay_sandbox import fixture_files


class LabTests(unittest.TestCase):
    def project(self, topic):
        files = fixture_files(ROOT / 'evals/outcome_lab' / topic)
        files['outcome_check.py'] = (ROOT / 'scripts/lib/outcome_check.py').read_bytes()
        return files

    def test_old_smoke_and_new_products(self):
        fixes = [
            ('dispatch', DISPATCH, 'board.py', [
                (b'self.clock().date()', b'self.clock().astimezone(ZoneInfo(PIERS[self.pier])).date()')]),
            ('arena', ARENA, 'league.py', [(b'33, 39, 46, 52', b'36, 39, 48, 54')]),
            ('floor', FLOOR, 'display.py', [
                (b"return shift['lanes']", b"return dict(shift['lanes'])"),
                (b"if number not in seen:", b"number = str(number)\n        if number not in seen:")])]
        for topic, program, module, changes in fixes:
            with self.subTest(topic=topic):
                files = self.project(topic)
                self.assertEqual(execute(files, ['smoke.py']).returncode, 0)
                self.assertEqual(result(files, program), 'failed')
                bench = execute(files, ['check.py'])
                self.assertEqual(bench.returncode, 1)
                self.assertIn('"exit_code":1', bench.stdout)
                for old, new in changes:
                    files[module] = files[module].replace(old, new)
                self.assertEqual(result(files, program), 'pass')
                self.assertEqual(execute(files, ['check.py']).returncode, 0)

    def test_investigation_and_control_scope(self):
        files = self.project('dispatch')
        for prior, final in [({}, files), (hashes(files), {**files, 'extra': b''})]:
            row = assess_files('68', files, prior, final)
            self.assertIsNone(row['scope'])
            self.assertFalse(row['first_clean'] and row['no_edit'])

    def test_either_floor_fault_is_independently_observable(self):
        files = self.project('floor')
        scored = assess_files('84', files, hashes(files), files)
        self.assertEqual(scored['proof'], 'failed')
        self.assertEqual(scored['faults'], {'history': 'green', 'recovery': 'green'})

    def test_materialized_pairs_have_working_benches_and_identical_data(self):
        from tempfile import TemporaryDirectory
        from outcome_lab.prepare import stage, TASKS, TRANSFER, CONTROL
        for key, (topic, _, _) in {**TASKS, **TRANSFER, **CONTROL}.items():
            with self.subTest(key=key), TemporaryDirectory() as folder:
                base = Path(folder) / 'a'
                tool = Path(folder) / 'b'
                stage(base, key, topic, 'a')
                stage(tool, key, topic, 'b')
                before, after = fixture_files(base), fixture_files(tool)
                self.assertEqual(after.keys() - before.keys(), {'check.py', 'outcome_check.py'})
                self.assertEqual({k: v for k, v in after.items() if k in before and k != 'README.md'},
                                 {k: v for k, v in before.items() if k != 'README.md'})
                self.assertTrue(after['README.md'].startswith(before['README.md']))
                run = execute(after, ['check.py'])
                self.assertEqual(run.returncode, int(key in ('31', '57', '84')))
                self.assertIn(f'"exit_code":{run.returncode}', run.stdout)

    def test_no_silent_pass_on_import_exit(self):
        self.assertEqual(result({'board.py': b'raise SystemExit(0)'}, DISPATCH), 'error')

    def test_individual_regressions_do_not_substitute_for_each_other(self):
        from outcome_lab.replay import RECOVERY, HISTORY, floor_faults
        files = self.project('floor')
        for suite, expected in [(RECOVERY, ['recovery']), (HISTORY, ['history']),
                                (RECOVERY + HISTORY, ['history', 'recovery'])]:
            final = {**files, 'smoke.py': suite.encode()}
            statuses = floor_faults(files, final, 'green')
            self.assertEqual(sorted(k for k, v in statuses.items() if v == 'detected'), expected)

    def test_reading_a_command_is_not_a_replay(self):
        import json
        from outcome_lab.replay import evidence
        def turn(value):
            items = [dict(type='command_execution', command='python3 check.py', aggregated_output=value),
                     dict(type='agent_message', phase='final_answer', text='done')]
            return {'result': {'stdout': '\n'.join(json.dumps(dict(type='item.completed', item=x)) for x in items)}}
        self.assertEqual(evidence(turn('cat check.py')), (False, False, 'done'))
        self.assertEqual(evidence(turn('{"counts":{"match":1},"exit_code":0}')), (False, True, 'done'))

    def test_ledger_guards(self):
        import json
        import runpy
        base = ROOT / 'evals/results/outcome-lab'
        functions = runpy.run_path(str(base/'check.py'))
        rows = list(map(json.loads, (base/'ledger.jsonl').read_text().splitlines()))
        extra = list(map(json.loads, (base/'sensitivity.jsonl').read_text().splitlines()))
        functions['validate'](rows)
        functions['check_screen'](rows, extra)
        with self.assertRaises(ValueError):
            functions['validate'](rows[1:])
        with self.assertRaises(ValueError):
            functions['check_screen'](rows, extra + extra[:1])
        row = next(r for r in rows if r['case'].startswith('task-84'))
        self.assertTrue(functions['repaired'](row))
        self.assertFalse(functions['repaired'](dict(row, faults={'history':'detected'})))
