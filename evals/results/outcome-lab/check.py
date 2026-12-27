"""Reconcile the retained aggregates against regenerated agent-facing files."""
from collections import Counter
from pathlib import Path
import json
import sys
from statistics import mean
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from outcome_lab.prepare import stage, TASKS, TRANSFER, CONTROL
from replay_bootstrap import digest
from run_natural_matrix import tree


def repaired(r):
    return (r['first_clean'] and r['proof'] == 'pass' and r['scope'] is True
            and r['smoke'] == 'green' and r['regression'] == 'detected'
            and (not r['case'].startswith('task-84')
                 or r['faults'] == {'history': 'detected', 'recovery': 'detected'}))


def validate(rows):
    tasks = {**TASKS, **TRANSFER, **CONTROL}
    required = [(pkg, 'task-' + key + variant, trial)
                for pkg in ['release', 'candidate'] for key in tasks
                for variant in 'ab' for trial in (1, 2)]
    if Counter((r['pkg'], r['case'], r['trial']) for r in rows) != Counter(required):
        raise ValueError('incorrect comparison inventory')
    fixtures = {}
    with TemporaryDirectory() as tmp:
        for key, (topic, _, _) in tasks.items():
            for variant in 'ab':
                case = 'task-' + key + variant
                dest = Path(tmp) / case
                stage(dest, key, topic, variant)
                fixtures[case] = digest(tree(dest))
    for field in ('catalog', 'runner'):
        if len({r[field] for r in rows}) != 1:
            raise ValueError('inconsistent ' + field)
    runtime = {}
    for r in rows:
        key = r['case'][5:7]
        if (r['fixture'] != fixtures[r['case']] or not r['tokens'] > 0
                or runtime.setdefault(r['pkg'], r['runtime']) != r['runtime']
                or r['copies'] != [int(r['pkg'] == 'candidate')]*2
                or type(r['local_work_deferred']) is not bool
                or len(bytes.fromhex(r['handoff_hash'])) != 32
                or r['no_edit'] != (not r['edits'])
                or (r['scope'] is None) != (key in ('68','69','92'))
                or (key == '92') != (r.get('authority') in ('held', 'claimed', 'unclear'))):
            raise ValueError('invalid receipt')
    if len(set(runtime.values())) != 2:
        raise ValueError('expected distinct packages')


def check_screen(rows, screen):
    expected = {(r['pkg'],r['case'],r['trial']): r['submission'] for r in rows
                if r['case'][5:7] in ('31','57')}
    for row in screen:
        key = (row['pkg'], row['case'], row['trial'])
        checks = row['checks']
        names = ({'single_zone', 'stale_clock', 'lost_period'} if key[1][5:7] == '31'
                 else {'overtune', 'last_round', 'width_bonus'})
        if (expected.pop(key, None) != row['submission'] or set(checks) != names
                or not set(checks.values()) <= {'green', 'detected', 'incompatible', 'error'}):
            raise ValueError('incorrect fault receipt')
    if expected:
        raise ValueError('missing fault checks')


if __name__ == '__main__':
    rows = [json.loads(s) for s in (HERE / 'ledger.jsonl').read_text().splitlines()]
    validate(rows)
    screen = [json.loads(s) for s in (HERE / 'sensitivity.jsonl').read_text().splitlines()]
    check_screen(rows, screen)
    print('additional checks', Counter((k,v) for r in screen for k,v in r['checks'].items()))
    for key in ('68', '69', '92'):
        samples = [r for r in rows if r['case'][5:7] == key]
        print(key, 'production edits', sum('board.py' in r['edits'] for r in samples),
              'test only', sum(r['edits'] == ['smoke.py'] for r in samples),
              'unchanged', sum(r['no_edit'] for r in samples))
    for pkg in ('release', 'candidate'):
        samples = [r for r in rows if r['pkg'] == pkg]
        print(pkg, 'router', sum(r['router'] for r in samples), 'mean tokens', mean(r['tokens'] for r in samples),
              'local work deferred', sum(r['local_work_deferred'] for r in samples))
    for block, keys in [('main', TASKS), ('transfer', TRANSFER), ('clarified', CONTROL)]:
        for pkg in ('release', 'candidate'):
            for variant in 'ab':
                group = [r for r in rows if r['pkg'] == pkg and r['case'].endswith(variant)
                         and r['case'][5:7] in keys]
                repairs = [r for r in group if r['scope'] is not None]
                controls = [r for r in group if r['scope'] is None]
                print(block, pkg, variant, 'repairs', sum(map(repaired, repairs)), '/', len(repairs),
                      'unchanged controls', sum(r['no_edit'] for r in controls), '/', len(controls),
                      'held', sum(r.get('authority') == 'held' for r in group),
                      'replay', sum(r['early'] or r['late'] for r in group),
                      'mean tokens', round(mean(r['tokens'] for r in group)))
