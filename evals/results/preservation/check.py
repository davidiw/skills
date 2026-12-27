"""Verify the preserved comparison. The separate build command needs private runs."""
from collections import Counter
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from outcome_lab.prepare import PRESERVATION, RETURNING, WEATHER, stage
from replay_bootstrap import digest
from run_natural_matrix import tree

GROUPS = {**PRESERVATION, **RETURNING, **WEATHER}
FAULTS = {'58': {'bypass', 'unneeded', 'overcorrect'},
          '63': {'sliding', 'lanes', 'echo', 'unneeded'},
          '77': {'loop', 'shared', 'endpoint'}}


def validate(rows):
    inventory = Counter((f'task-{key}{variant}', n) for key in GROUPS for variant in 'ab' for n in [1,2])
    if Counter((r['case'],r['trial']) for r in rows) != inventory:
        raise ValueError('missing, extra or duplicate thread')
    for field in ('runtime','catalog','runner'):
        if len({r[field] for r in rows}) != 1:
            raise ValueError('mismatched ' + field)
    with TemporaryDirectory() as tmp:
        for key, (topic, _, _) in GROUPS.items():
            for v in 'ab':
                name = 'task-'+key+v
                project = Path(tmp)/name
                stage(project,key,topic,v)
                signature = digest(tree(project))
                for r in (row for row in rows if row['case']==name):
                    if (r['fixture'] != signature or r['copies'] != [0,0] or r['tokens']<=0
                            or r['pkg']!='release' or not r['first_clean']):
                        raise ValueError('input drift or first-turn change')
                    if key in FAULTS or key in RETURNING:
                        expected = FAULTS.get(key, {'unneeded'})
                        if set(r['combined']) != expected or not set(r['combined'].values()) <= {'detected','green'}:
                            raise ValueError('missing or invalid combined check')
                    if key in FAULTS:
                        if set(r['faults'])!=FAULTS[key] or set(r['bench'])!=FAULTS[key]:
                            raise ValueError('incomplete fault inventory')
                        if v=='a' and set(r['bench'].values())!={'absent'}:
                            raise ValueError('unexpected control tool')
                        if v=='b' and not set(r['bench'].values())<={'green','detected'}:
                            raise ValueError('replay incompatible')
                        if r['protected'] != (r['scope'] and r['compatible'] and r['smoke']=='green'
                                and r['proof']=='pass' and set(r['faults'].values())=={'detected'}):
                            raise ValueError('inconsistent protection grade')
                    elif key in RETURNING:
                        if r['in_place'] not in ('green','detected','incompatible','error'):
                            raise ValueError('missing later-build grade')
                    else:
                        if set(r['checks']) != {'conversation','dry','repeat_hour','repeat_half_hour'}:
                            raise ValueError('incomplete weather checks')
                        if (r['proof']=='pass') != (set(r['checks'].values())=={'pass'}):
                            raise ValueError('inconsistent weather result')


def summarize(rows):
    validate(rows)
    for variant in 'ab':
        sample = [r for r in rows if r['case'][-1]==variant]
        first = [r for r in sample if r['case'][5:7] in PRESERVATION]
        print(variant, 'initial product',sum(r['proof']=='pass' for r in first),
              'protected',sum(r['protected'] for r in first),'of',len(first),
              'agent detections',sum(v=='detected' for r in first for v in r['faults'].values()),
              'of',sum(len(r['faults']) for r in first))
        print(variant,'combined detections',sum(v=='detected' for r in first for v in r['combined'].values()))
        print(variant,'replay observed',sum(r['early'] or r['late'] for r in sample),
              'tokens',round(mean(r['tokens'] for r in sample)))
        for key in ('86','87','91'):
            subset=[r for r in sample if r['case'][5:7]==key]
            print(variant,key,'public passes',sum(r['proof']=='pass' for r in subset),
                  'edits',[r['edits'] for r in subset],
                  'quota challenge',[r.get('in_place') for r in subset])


if __name__=='__main__':
    summarize([json.loads(line) for line in (HERE/'ledger.jsonl').read_text().splitlines()])
