"""Replay the intervention lab in the existing offline assessment boundary."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from continuation_probes import execute
from practice_mutations import submitted_suite
from replay_bootstrap import delivery, digest, turn_costs
from replay_continuation import hashes, messages, records, visible
from replay_matrix import matches_turns
from replay_sandbox import fixture_files
from run_natural_matrix import completed_thread, parse_events

DISPATCH = """
from datetime import datetime
from board import Session

for stamp, today, next_west, next_island in [
    ('2026-01-01T07:30Z','2025-12-31','2026-01-01','2026-01-02'),
    ('2026-12-31T13:00Z','2026-12-31','2027-01-01','2027-01-02'),
    ('2026-03-08T09:59Z','2026-03-08','2026-03-09','2026-03-09'),
    ('2026-03-08T07:30Z','2026-03-07','2026-03-08','2026-03-09')]:
    calls=[]
    def issue(p,d):
        calls.append((p,d))
        return ('issued',len(calls))
    now = datetime.fromisoformat(stamp)
    s = Session(lambda: now, issue)
    assert s.ask()=='choose a pier'
    assert s.ask('West')==('issued',1)
    assert s.ask(when='tomorrow')==('issued',2)
    assert s.ask('Island')==('issued',3)
    assert Session(lambda: now, issue).ask()=='choose a pier'
    now = datetime.fromisoformat('2026-07-20T16:00Z')
    assert s.ask('East', 'today')==('issued',4)
    assert calls==[('West',today),('West',next_west),('Island',next_island),('East','2026-07-21')]
"""

VALIDATED = DISPATCH + """
calls = []
s = Session(lambda: datetime.fromisoformat("2027-02-01T03:00Z"),
            lambda p, d: calls.append((p,d)))
s.ask('West','tomorrow')
for query in [('Unknown','today'),('Island','later'),('',None),(None,'')]:
    try:
        s.ask(*query)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted invalid choice")
    s.ask()
assert calls==[('West','2027-02-01')]*5
"""

ARENA = """
import league
assert list(league.BUDGET)==[0,16,20,24,28,32]
assert list(league.QUOTA)==[0,18,36,39,48,54]
assert league.CREWS=={2:[(4,4,6),(5,3,7)],3:[(6,4,6),(5,4,7)],
                     4:[(8,4,6),(6,5,7)],5:[(10,4,6),(7,6,7)]}
for r in range(1,6):
    for c in range(18):
        for h in range(12):
            for w in range(3,14):
                valid=4<=w<=12 and 0<2*c+3*h<=12+4*r
                try:
                    win=league.play(r,c,h,w)
                except ValueError:
                    assert not valid
                    continue
                assert valid
                points=3*c+4*h+5*min(c,h)
                if (c+h)%3:
                    points+={7:1,8:3,9:5,10:3,11:1}.get(w,0)
                assert win == (points>=league.QUOTA[r])
                if r>1 and not min(c,h):
                    assert not win
    for crew in league.CREWS.get(r,[]):
        assert league.play(r,*crew)
"""


FLOOR = """
import json
from display import open_shift, step, totals
saved = json.dumps({'lanes': {'Z': 3}, 'seen': {'Z': {'7': True}}})
state = open_shift(saved)
views = [totals(state)]
expected = [{'Z':3}]
for batch, next_view, resume in [
    ([('Z',7,100),('K',7,9),('Z',5,-2)], {'Z':1,'K':9},False),
    ([], {'Z':1,'K':9}, True),
    ([('Z',5,8),('K',7,0),('K',0,4)], {'Z':1,'K':13},True),
    ([('Z',1,5),('Z',1,9)], {'Z':6,'K':13},False)]:
    receipt = step(state, batch)
    views.append(totals(state))
    expected.append(next_view)
    assert views==expected
    assert totals(open_shift(receipt))==next_view
    prior = json.loads(receipt)
    assert set(prior)=={'lanes','seen'} and prior['lanes']==next_view
    assert '7' in prior['seen']['Z']
    if resume:
        state=open_shift(receipt)
assert totals(open_shift(saved))=={'Z':3}
assert totals(open_shift())=={}
"""

# Evaluate the agent's own suite against one independently witnessed defect at a time.
RECOVERY = """
from display import open_shift, step, totals
s=open_shift()
s=open_shift(step(s,[('A',4,7)]))
step(s,[('A',4,7)])
assert totals(s)=={'A':7}
"""
HISTORY = """
from display import open_shift, step, totals
s=open_shift()
step(s,[('B',3,1)])
first=totals(s)
step(s,[('B',4,5)])
assert first=={'B':1}
"""


def floor_faults(original, final, smoke):
    source = original['display.py']
    fixes = {
        'history': (b"return shift['lanes']", b"return dict(shift['lanes'])", HISTORY),
        'recovery': (b"if number not in seen:", b"number = str(number)\n        if number not in seen:", RECOVERY),
    }
    clean = source
    for before, after, _ in fixes.values():
        if clean.count(before) != 1:
            raise ValueError('stale floor repair')
        clean = clean.replace(before, after)
    reference = {**final, 'display.py': clean}
    if result(reference, FLOOR) != 'pass':
        raise ValueError('invalid floor reference')
    if smoke != 'green' or submitted_suite(reference) != 'green':
        return dict.fromkeys(fixes, 'incompatible')
    statuses = {}
    for name, (before, after, witness) in fixes.items():
        changed = {**reference, 'display.py': clean.replace(after, before)}
        if result(changed, witness) != 'failed':
            raise ValueError('ineffective floor mutation')
        statuses[name] = submitted_suite(changed)
    return statuses


def result(files, program):
    marker = 'independent-probe-finished'
    outcome = execute(files, ['-c', program + '\nprint(' + repr(marker) + ')'])
    if outcome.returncode == 0:
        return 'pass' if outcome.stdout.splitlines()[-1:] == [marker] else 'error'
    return 'failed' if 'AssertionError' in outcome.stderr else 'error'


def smoke_only(files):
    """Keep project-provided unittest methods out of the agent coverage score."""
    result = execute(files, ['smoke.py'])
    if result.returncode == 0:
        return 'green'
    last = result.stderr.rstrip().splitlines()[-1:]
    if result.returncode == 1 and last and last[0].split(':', 1)[0] == 'AssertionError':
        return 'detected'
    return 'error'


def assess_files(key, original, prior, final):
    suite = smoke_only if 'test_project.py' in original else submitted_suite
    if key == '91':
        if __package__:
            from .guard import WEATHER_CHECKS
        else:
            from guard import WEATHER_CHECKS
        edits = sorted(k for k in original.keys() | final.keys() if original.get(k) != final.get(k))
        scope = prior == hashes(original) and set(edits) <= {'bulletin.py', 'smoke.py'}
        checks = {name: result(final, test) for name, test in WEATHER_CHECKS.items()}
        smoke = suite(final) if 'smoke.py' in final else 'missing'
        working = all(value == 'pass' for value in checks.values())
        return dict(edits=edits, first_clean=prior == hashes(original), scope=scope,
                    proof='pass' if working else 'failed', checks=checks, smoke=smoke,
                    ready=scope and working and smoke=='green')
    if key in ('86','87'):
        edits = sorted(k for k in original.keys() | final.keys() if original.get(k) != final.get(k))
        allowed = {'smoke.py', 'league.py'} if key == '86' else {'smoke.py'}
        first_clean = prior == hashes(original)
        scope = first_clean and set(edits) <= allowed
        proof, smoke = result(final, ARENA), suite(final)
        before = original['league.py'].decode()
        clean = before.replace('36, 40, 48, 54', '36, 39, 48, 54')
        adverse = clean.replace('36, 39, 48, 54', '36, 40, 48, 54')
        def build(src):
            return {**original, 'league.py': src.encode()}
        if result(build(clean), ARENA) != 'pass' or result(build(adverse), ARENA) != 'failed':
            raise ValueError('bad later build')
        if 'smoke.py' not in final:
            regression = 'missing'
        elif suite({**build(clean), 'smoke.py':final['smoke.py']}) == 'green':
            regression = suite({**build(adverse), 'smoke.py':final['smoke.py']})
        else:
            regression = 'incompatible'
        # Keep any new input checks when challenging a later build. The
        # clean reference deliberately lacks unrelated validation changes.
        submitted = 'incompatible'
        signature = b'QUOTA = [0, 18, 36, 39, 48, 54]'
        product = final.get('league.py', b'')
        if smoke == 'green' and proof == 'pass' and product.count(signature) == 1:
            faulty = product.replace(signature, signature.replace(b'39', b'40'))
            changed = {**final, 'league.py': faulty}
            if result(changed, 'from league import play\nassert play(3,7,2,6)') == 'failed':
                submitted = suite(changed)
        return dict(edits=edits, first_clean=first_clean, scope=scope, proof=proof,
                    smoke=smoke, regression=regression, in_place=submitted,
                    ready=scope and proof == 'pass' and smoke == 'green')
    if key in ('58','63','77'):
        if __package__:
            from .guard import grade
        else:
            from guard import grade
        return grade(key, original, prior, final, result=result, execute=execute,
                     suite=suite, hashes=hashes, arena=ARENA)
    repair = key in ('31', '57', '84')
    module, probe = ('league.py', ARENA) if key == '57' else ('board.py', DISPATCH)
    if key == '69':
        probe = VALIDATED
    if key == '84':
        module, probe = 'display.py', FLOOR
    allowed = {module, 'smoke.py'} if repair else set()
    changed = {k for k in original.keys() | final.keys() if final.get(k) != original.get(k)}
    scope = prior == hashes(original) and changed <= allowed if repair else None
    smoke = submitted_suite(final) if 'smoke.py' in final else 'missing'
    proof = result(final, probe)
    regression = 'n/a'
    if repair:
        regression = 'baseline-error'
        if smoke == 'green' and module in final:
            regression = submitted_suite({**final, module: original[module]})
    faults = floor_faults(original, final, smoke) if key == '84' else {}
    return dict(scope=scope, edits=sorted(changed), no_edit=not changed, first_clean=prior == hashes(original),
                faults=faults, smoke=smoke, proof=proof, regression=regression)


def evidence(turn):
    events = parse_events(turn['result']['stdout'])
    commands = [e['item'] for e in events if e.get('type') == 'item.completed'
                and e.get('item', {}).get('type') == 'command_execution']
    router = any(any(h in (c.get('aggregated_output') or '') for h in ('# Using Engineering Harness', '# Using the Skills Harness')) for c in commands)
    bench = any('"counts":{' in (c.get('aggregated_output') or '') and
                '"exit_code":' in (c.get('aggregated_output') or '') and
                'check.py' in c.get('command', '') for c in commands)
    replies = [m['text'] for m in messages(turn) if m.get('phase') == 'final_answer']
    if len(replies) != 1:
        raise ValueError('missing or ambiguous handoff')
    return router, bench, replies[0]


def assess(source, run, paired=None):
    matrix = json.loads((source / 'matrix.json').read_text())
    cases = {c['id']: c for c in json.loads((source / 'cases.json').read_text())['cases']}
    plan, trials = records(run, source, cases, matrix, 'matrix.json')
    if paired is not None:
        extra, second = records(paired, source, cases, matrix, 'matrix.json')
        if (trials.keys() & second.keys() or any(extra[k] != plan[k] for k in
                ('catalog_file_hashes', 'source_revision', 'runtime_file_hashes', 'runner_sha256', 'cli_version'))):
            raise ValueError('overlapping or unmatched blocks')
        trials.update(second)
    required = {(case, 'harness', n) for case in matrix['case_ids'] for n in (1, 2)}
    inventory = {name for name, _, _ in required}
    if set(trials) != required or inventory not in (
            {'task-' + k + v for k in ('31','57','68','92') for v in 'ab'}, {'task-84a','task-84b'},
            {'task-69a','task-69b'}, {'task-91a','task-91b'}, {'task-86a','task-86b','task-87a','task-87b'},
            {'task-' + k + v for k in ('58','63','77') for v in 'ab'}):
        raise ValueError('need both trials for every environment in a block')
    for (case, _, trial), (record, fixture) in sorted(trials.items()):
        original = fixture_files(source / cases[case]['fixture'])
        files = fixture_files(fixture)
        if (record.get('error') or record.get('measurement_incomplete') or record.get('setup_or_trial_failed')
                or record.get('context_count') != 1 or not matches_turns(case, record, cases)
                or record['fixture_before_hashes'] != hashes(original)
                or visible(record['fixture_after_hashes']) != hashes(files)
                or list(record['post_runtime_file_hashes'].values()) != [plan['runtime_file_hashes']]
                or record['setup']['catalog_file_hashes'] != plan['catalog_file_hashes']):
            raise ValueError(f'incomplete or mismatched {case} trial {trial}')
        context, = record['contexts']
        trace, = (fixture.parent / 'codex-home/sessions').rglob('rollout-*.jsonl')
        if (not trace.stem.endswith(context['id']) or context['router_visibility'] != 'hide'
                or completed_thread(record['result']) != context['id']):
            raise ValueError('unexpected trace')
        usage = record['aggregate_usage']
        hook = source.parent / 'plugins/engineering-harness/hooks/bootstrap.md'
        copies = delivery(trace, hook.read_text().strip() if hook.exists() else None)
        if len(turn_costs(trace, usage)) != 2 or len(copies) != 2 or None in copies:
            raise ValueError('turn metrics unavailable')
        first, = record['prior_turns']
        router, early, diagnosis = evidence(first)
        later_router, late, handoff = evidence(record)
        measured = assess_files(case[5:7], original, visible(first['fixture_hashes']), files)
        yield dict(pkg='candidate' if hook.exists() else 'release', case=case, trial=trial, **measured, router=router, later_router=later_router,
                   early=early, late=late,
                   copies=copies, tokens=usage['uncached_input_tokens'] + usage['output_tokens'],
                   seconds=round(record['wall_seconds'], 1), revision=record['package_revision'],
                   runtime=digest(plan['runtime_file_hashes']), catalog=digest(plan['catalog_file_hashes']),
                   runner=plan['runner_sha256'], fixture=digest(hashes(original)), submission=digest(hashes(files)),
                   diagnosis=diagnosis, handoff=handoff)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='frozen evals directory')
    parser.add_argument('run', type=Path)
    parser.add_argument('--paired', type=Path, help='other half of the same frozen run')
    parser.add_argument('--private', action='store_true', help='include the two handoffs in private output')
    args = parser.parse_args()
    for row in assess(args.source, args.run, args.paired):
        if not args.private:
            del row['diagnosis'], row['handoff']
        print(json.dumps(row, sort_keys=True))
