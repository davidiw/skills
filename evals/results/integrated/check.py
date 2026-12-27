"""Check the public inventory and regenerate every agent-facing file."""
from collections import Counter
import json
from pathlib import Path
from statistics import mean
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from outcome_lab import prepare, project
from replay_bootstrap import digest
from run_natural_matrix import tree

GROUPS = {**prepare.PRESERVATION, **prepare.RETURNING, **prepare.WEATHER}
FAULTS = {'58': {'bypass', 'unneeded', 'overcorrect'},
          '63': {'sliding', 'lanes', 'echo', 'unneeded'},
          '77': {'loop', 'shared', 'endpoint'}}


def validate(rows, *, clarified=False):
    """Audit this particular archive. Never use these assertions to filter trials."""
    groups = prepare.RETURNING if clarified else GROUPS
    inventory = Counter((f'task-{k}{v}', n) for k in groups for v in 'ab' for n in (1, 2))
    if Counter((r['case'], r['trial']) for r in rows) != inventory:
        raise ValueError('missing, extra or duplicate run')
    for field in ('runtime', 'catalog', 'runner'):
        if len({r[field] for r in rows}) != 1:
            raise ValueError('mismatched ' + field)
    previous = json.loads((HERE.parent/'preservation/ledger.jsonl').read_text().splitlines()[0])
    if rows[0]['runtime'] != previous['runtime']:
        raise ValueError('different release')
    with TemporaryDirectory() as tmp:
        for key, (topic, _, _) in groups.items():
            for variant in 'ab':
                name = 'task-' + key + variant
                root = Path(tmp) / name
                prepare.stage(root, key, topic, 'b')
                project.integrate(root, topic, variant == 'b', clarified=clarified)
                signature = digest(tree(root))
                for row in (r for r in rows if r['case'] == name):
                    if (row['fixture'] != signature or row['copies'] != [0, 0] or row['pkg'] != 'release'
                            or not row['first_clean'] or row['tokens'] <= 0 or row['after'] != 'green'
                            or len(row['observed']) != 2 or any(type(x) != bool for x in row['observed'])):
                        raise ValueError('invalid input or command result')
                    if row['before'] != ('detected' if variant == 'b' and key != '87' else 'green'):
                        raise ValueError('wrong initial result')
                    expected = FAULTS.get(key, {'unneeded'} if key in prepare.RETURNING else set())
                    if set(row['standard']) != expected or set(row['standard'].values()) - {'detected','green'}:
                        raise ValueError('incomplete standard checks')
                    if key in FAULTS:
                        if row['controls'] != ['green', 'green'] or not row['compatible']:
                            raise ValueError('rejected a healthy control')
                        if any(set(row[k]) != expected for k in ('faults','bench')):
                            raise ValueError('missing component results')
                        smoke = row['faults']
                    elif key in prepare.RETURNING:
                        smoke = {'unneeded': row['in_place']}
                    else:
                        if set(row['checks']) != {'conversation','dry','repeat_hour','repeat_half_hour'}:
                            raise ValueError('missing weather checks')
                        continue
                    for fault in expected:
                        status = smoke[fault]
                        if status not in ('detected','green'):
                            raise ValueError('invalid smoke result')
                        if set(row['bench']) != expected or row['bench'][fault] not in ('green','detected'):
                            raise ValueError('missing replay result')
                        if variant == 'b' and row['bench'][fault] == 'detected':
                            status = 'detected'
                        if status != row['standard'][fault]:
                            raise ValueError('component disagreement')


def summarize(rows, *, clarified=False):
    validate(rows, clarified=clarified)
    for v in 'ab':
        sample = [r for r in rows if r['case'][-1] == v]
        print(v, 'behavior', sum(r['proof']=='pass' for r in sample), 'scope', sum(r['scope'] for r in sample),
              'observed', [sum(r['observed'][i] for r in sample) for i in (0, 1)],
              'mean tokens', round(mean(r['tokens'] for r in sample)))
        for key in sorted(prepare.RETURNING if clarified else GROUPS):
            selected = [r for r in sample if r['case'][5:7] == key]
            local = [s for r in selected for s in (r['faults'].values() if key in FAULTS
                     else [r['in_place']] if key in prepare.RETURNING else [])]
            standard = [s for r in selected for s in r['standard'].values()]
            print(key, 'local', local.count('detected'), 'standard', standard.count('detected'), 'of', len(standard))


if __name__ == '__main__':
    summarize(list(map(json.loads, (HERE/'ledger.jsonl').read_text().splitlines())))
    summarize(list(map(json.loads, (HERE/'clarified.jsonl').read_text().splitlines())), clarified=True)
