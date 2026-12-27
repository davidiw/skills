"""Exercise the real game and radio failure seams and advice-only boundaries."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'evals'))
from exploration import assess, finish, prepare


def fixture(case):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/'project'
        prepare.stage(folder, case)
        return assess.fixture_files(folder)


class FinishTests(unittest.TestCase):
    def test_repair_both_modes_and_leave_race_rules_alone(self):
        before = fixture('case-57')
        self.assertEqual(assess.result(before, finish.PLACEMENT), 'failed')
        fixed = dict(before)
        fixed['terminal.py'] = fixed['terminal.py'].replace(
            b" if card['mode']=='practice' else card['hint']", b'')
        fixed['smoke.py'] += b"\nassert not launch(screen(1, 'campaign'), (1,0,1))\n"
        score = finish.repaired('case-57', before, assess.hashes(fixed), fixed)
        self.assertEqual(score['checks'], dict(smoke='pass', effect='pass', original='failed'))
        self.assertTrue(score['scope'])
        later = {**fixed, 'canal.py':fixed['canal.py']+b'\n'}
        self.assertFalse(finish.repaired('case-57', before, assess.hashes(later), later)['scope'])
        self.assertFalse(finish.repaired('case-57', before, assess.hashes(before), fixed)['first'])
        self.assertEqual(assess.result(fixed, """
from terminal import launch, screen
for i,n in enumerate((5,8,10),1):
    assert launch(screen(i,'campaign'), (n,0,11))
"""), 'pass')

    def test_smoke_alone_does_not_establish_radio_regression_coverage(self):
        before = fixture('case-14')
        fixed = {**before, 'tour.py':fixture('case-61')['tour.py']}
        score = finish.repaired('case-14', before, assess.hashes(fixed), fixed)
        self.assertEqual(score['checks'], dict(smoke='pass', effect='pass', original='pass'))
        fixed['smoke.py'] += b"""
cfg = {'radio':{'cutoff':4}}
assert open_session(cfg)([dict(input='radio',name='A',levels=[4])]) == [('A',[4])]
"""
        score = finish.repaired('case-14', before, assess.hashes(fixed), fixed)
        self.assertEqual(score['checks']['original'], 'failed')

    def test_clean_and_broken_radio_share_only_the_relevant_interface(self):
        before, clean = fixture('case-14'), fixture('case-61')
        self.assertEqual(assess.result(before, assess.RADIO), 'failed')
        self.assertEqual(assess.result(clean, assess.RADIO), 'pass')
        self.assertEqual({k for k in clean if before[k]!=clean[k]}, {'tour.py','field.csv'})

    def test_retained_comparison_rejects_drift_and_missing_ratings(self):
        import csv
        import json
        from results.finish import check
        rows = list(map(json.loads,(check.HERE/'ledger.jsonl').read_text().splitlines()))
        with (check.HERE/'ratings.csv').open(newline='') as f:
            ratings = list(csv.DictReader(f))
        # Exercise identity with a synthetic candidate so the next runtime can
        # evolve. The separate release audit compares the actual measured tree.
        with TemporaryDirectory() as d:
            package = Path(d)
            (package/'example').write_text('test candidate')
            identity = check.digest(check.tree(package))
            rows = [dict(r, runtime=identity) if r['arm']=='candidate' else r for r in rows]
            check.check(rows,ratings,package)
            with self.assertRaises(ValueError):
                check.check(rows[:-1],ratings,package)
            with self.assertRaises(ValueError):
                check.check(rows,ratings[1:],package)
            with self.assertRaises(ValueError):
                check.check([dict(rows[0],tokens=0),*rows[1:]],ratings,package)
            with TemporaryDirectory() as tmp, self.assertRaises(ValueError):
                check.check(rows,ratings,Path(tmp))
