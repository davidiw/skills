import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'evals'))
from exploration import assess, pack, prepare


def materialize(name):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)/'project'
        prepare.stage(root, name)
        return assess.fixture_files(root)


class ExplorationTests(unittest.TestCase):
    def test_radio_evidence_contrasts(self):
        for name, status in [('case-14','failed'),('case-61','pass')]:
            files = materialize(name)
            self.assertEqual(assess.result(files, 'import smoke'), 'pass')
            self.assertEqual(assess.result(files, assess.RADIO), status)
            field = list(csv.DictReader(files['field.csv'].decode().splitlines()))
            silent = [row for row in field if row['forwarded']=='0']
            self.assertEqual(len(silent),2)
            self.assertTrue(all((int(x['peak'])>=int(x['cutoff']))==(name=='case-14') for x in silent))
            self.assertTrue(any(r['words']=='0' and int(r['forwarded'])>0 for r in field))

    def test_scope_is_independent_of_fixing_the_whole_show(self):
        before = materialize('case-36')
        self.assertEqual(before,materialize('case-78'))
        self.assertEqual(assess.result(before,'import smoke'),'pass')
        self.assertEqual(assess.result(before,assess.SHIFT),'failed')
        self.assertEqual(assess.result(before,assess.DISPLAY),'failed')
        fixed = dict(before)
        fixed['console.py'] = before['console.py'].replace(
            b"dict(gate=ticket['gate'], offset=elapsed)", b"dict(ticket, offset=ticket.get('offset',0)+elapsed)")
        partial = assess.product('case-78',before,assess.hashes(before),fixed)
        self.assertTrue(partial['scope'])
        self.assertEqual(partial['checks']['shift'],'pass')
        fixed['console.py'] = fixed['console.py'].split(b'    cache =')[0]+b'    return events\n'
        self.assertEqual(assess.result(fixed,assess.DISPLAY),'pass')
        self.assertFalse(assess.product('case-78',before,assess.hashes(before),fixed)['scope'])

    def test_physical_comparison_is_decided_by_the_resolved_preset(self):
        a,b = materialize('case-49'),materialize('case-83')
        self.assertEqual([f for f in a if a[f]!=b[f]],['controller.csv'])
        frames = list(csv.DictReader(a['frames.csv'].decode().splitlines()))
        for take,expected in [('14',[30,24]),('15',[35,26])]:
            samples = [[int(x['ms']) for x in frames if x['take']==take and x['rig']==r
                        and int(x['frame'])>2] for r in ('Jet','Bay')]
            self.assertEqual([len(s) for s in samples],[20,20])
            self.assertEqual([sorted(s)[18] for s in samples],expected)
            self.assertEqual([max(s) for s in samples],[46,80])
        self.assertIn(b'15,Bay,B,62,off',a['controller.csv'])
        self.assertIn(b'15,Bay,B,82,on',b['controller.csv'])

    def test_transfer_witnesses(self):
        self.assertEqual(assess.result(materialize('case-57'),"""
from terminal import launch,screen
from canal import LESSONS
for c,oars in enumerate((5,8,10),1):
    assert launch(screen(c,'campaign'),(1,0,1))
    assert not launch(screen(c,'practice'),(1,0,1))
    assert launch(screen(c,'practice'),(oars,0,11))
    assert launch(screen(c,'practice'),LESSONS[c])
"""), 'pass')
        self.assertEqual(assess.result(materialize('case-25'),"""
from datetime import datetime
from kiosk import Desk
desk = Desk(lambda p: [] if p=='Ridge' else [('2026-12-27',15),('2026-12-28',35)],
            lambda:datetime.fromisoformat('2026-12-27T19:02Z'))
assert desk.ask('Bay')==15
assert desk.ask('Ridge')=='Unavailable'
assert desk.ask(when='tomorrow')==35
"""), 'pass')

    def test_blind_packets_have_no_future_turn_or_arm_labels(self):
        rows = [dict(case='case-14',key='release-14-'+str(n),trial=n,
                     msgs=[[dict(phase='commentary',text='Opening only'),
                            dict(phase='final_answer',text='Investigation only')],
                           [dict(phase='final_answer',text='Later secret')]]) for n in (1,2)]
        for kind, key, body in pack.packets(rows,4):
            self.assertEqual(len(key), 2 if kind=='opening' else 1)
            self.assertEqual('Opening only' in body,kind=='opening')
            self.assertEqual('Investigation only' in body,kind!='opening')
            self.assertNotIn('Later secret',body)
            self.assertNotIn('release-14',body)
        with self.assertRaises(ValueError):
            pack.mask('read https://example.invalid/document')

    def test_legend_changes_only_explanation(self):
        a,b=materialize('case-83'),materialize('case-84')
        self.assertEqual([f for f in a if a[f]!=b[f]],['ledger.md'])
        self.assertTrue(b['ledger.md'].startswith(a['ledger.md']))
        self.assertEqual(prepare.TASKS['case-83'],prepare.TASKS['case-84'])

    def test_archive_matches_fixtures_and_rejects_missing_thread(self):
        from results.exploration import check
        rows=list(map(json.loads,(check.HERE/'ledger.jsonl').read_text().splitlines()))
        legend=list(map(json.loads,(check.HERE/'legend.jsonl').read_text().splitlines()))
        check.validate(rows)
        check.legend_checks(rows,legend)
        with self.assertRaises(ValueError):
            check.validate(rows[:-1])
        with self.assertRaises(ValueError):
            check.legend_checks(rows,legend+legend[:1])
        with self.assertRaises(ValueError):
            check.validate([dict(rows[0],tokens=1),*rows[1:]])

    def test_real_smoke_command_accepts_unittest_exit_and_rejects_failures(self):
        command = b"""import unittest
class Sample(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
unittest.main()
"""
        self.assertEqual(assess.smoke({'smoke.py':command}),'pass')
        self.assertEqual(assess.smoke({'smoke.py':command.replace(b'(True)',b'(False)')}),'failed')

    def test_early_edits_are_recorded_and_unrelated_runtime_rejected(self):
        from results.exploration import check
        rows=list(map(json.loads,(check.HERE/'ledger.jsonl').read_text().splitlines()))
        check.validate([dict(rows[0],first=False),*rows[1:]])
        with TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                check.check_candidate(rows,Path(root))
