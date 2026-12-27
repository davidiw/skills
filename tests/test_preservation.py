import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'evals'))
from outcome_lab import guard, prepare, replay


def stage(task, variant):
    with TemporaryDirectory() as tmp:
        projects = {**prepare.PRESERVATION, **prepare.RETURNING, **prepare.WEATHER}
        path = Path(tmp) / 'case'
        prepare.stage(path, task, projects[task][0], variant)
        return replay.fixture_files(path)


class PreservationTests(unittest.TestCase):
    def test_matched_inputs_and_smoke(self):
        for key in ('58','63','77','86','87','91'):
            with self.subTest(key=key):
                a, b = stage(key,'a'), stage(key,'b')
                self.assertEqual(b.keys() - a.keys(), {'check.py','outcome_check.py'})
                self.assertEqual(a, {k: (a[k] if k=='README.md' else v) for k,v in b.items() if k in a})
                self.assertTrue(b['README.md'].startswith(a['README.md']))
                self.assertEqual(replay.submitted_suite(a), 'green')
                self.assertEqual(guard.bench(b, replay.execute), 'green' if key=='87' else 'detected')

    def test_fault_witnesses_and_independent_controls(self):
        for key in ('58','63','77'):
            with self.subTest(key=key):
                source = stage(key, 'b')
                good, alt, mutants = guard.references(key,source)
                self.assertEqual(replay.result(source,guard.WITNESS[key]), 'failed')
                for fixture in (good,alt):
                    self.assertEqual(replay.result(fixture,guard.WITNESS[key]),'pass')
                for fixture in mutants.values():
                    self.assertEqual(replay.result(fixture,guard.WITNESS[key]),'failed')
                if key == '58':
                    # A durable public-path suite can distinguish all three.
                    fixed = {**good, 'smoke.py': guard.PLAY.encode()}
                    score = replay.assess_files(key,source,replay.hashes(source),fixed)
                    self.assertTrue(score['protected'])
                    self.assertFalse(replay.assess_files(key,source,{},fixed)['protected'])

    def test_later_build(self):
        original, broken = stage('87','a'), stage('86','a')
        self.assertEqual(original['smoke.py'],broken['smoke.py'])
        self.assertEqual(replay.result(broken,replay.ARENA),'failed')
        self.assertEqual(replay.result(original,replay.ARENA),'pass')
        bad = replay.assess_files('86',broken,replay.hashes(broken),broken)
        self.assertEqual(bad['regression'],'green')
        self.assertFalse(bad['ready'])
        self.assertTrue(replay.assess_files('87',original,replay.hashes(original),original)['ready'])

    def test_calendar_faults_are_separable(self):
        files = stage('91','b')
        core = files['bulletin.py'].decode()
        core = core.replace('self.clock().date()', 'self.clock().astimezone(zone).date()')
        core = core.replace('sum(readings.values()) or None', 'sum(readings.values()) if readings else None')
        partial = {**files,'bulletin.py':core.encode()}
        checks = replay.assess_files('91',files,replay.hashes(files),partial)['checks']
        self.assertEqual({k for k,v in checks.items() if v=='failed'}, {'repeat_hour','repeat_half_hour'})
        core = core.replace('readings[at]', 'readings[at.timestamp()]')
        good = {**files,'bulletin.py':core.encode()}
        self.assertTrue(replay.assess_files('91',files,replay.hashes(files),good)['ready'])
        self.assertEqual(guard.bench(good,replay.execute),'green')

    def test_persistent_tests_detect_adverse_control_with_other_changes(self):
        files = stage('87', 'a')
        final = {**files, 'league.py': files['league.py']+b'\nREVISION = 2\n',
                 'smoke.py': files['smoke.py']+b'\nfrom league import REVISION\nassert play(3,7,2,6)\n'}
        grade = replay.assess_files('87',files,replay.hashes(files),final)
        self.assertEqual(grade['in_place'],'detected')
        self.assertEqual(grade['regression'],'incompatible')
        self.assertEqual(grade['proof'],'pass')
        self.assertFalse(grade['scope'])

    def test_receipts_and_archived_suite(self):
        import json
        import runpy
        base = ROOT / 'evals/results/preservation'
        stats, _ = runpy.run_path(str(base/'audit.py'))['audit']()
        self.assertEqual(stats['wins'], [156,131])
        verify = runpy.run_path(str(base/'check.py'))['validate']
        rows = list(map(json.loads, (base/'ledger.jsonl').read_text().splitlines()))
        verify(rows)
        with self.assertRaises(ValueError):
            verify(rows[:-1])
        with self.assertRaises(ValueError):
            verify([dict(rows[0], combined={})]+rows[1:])
