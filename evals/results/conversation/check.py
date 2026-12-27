"""Audit the pilot against the original conversation inventory."""
from collections import Counter
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from conversation.score import DIMENSIONS, summarize


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def audit():
    originals = read(HERE.parent/'first-turn/ledger.csv')
    source = {x['key']:x for x in originals if x['pkg'] in ('a1','a6')}
    if len(source) != 72:
        raise ValueError('unexpected source inventory')
    timing = read(HERE/'timing.csv')
    if Counter(r['key'] for r in timing) != Counter(source.keys()):
        raise ValueError('opening times missing or duplicated')
    silent = Counter()
    for row in timing:
        old = source[row['key']]
        if old['silent']:
            ok = int(row['progress_messages']) == 0
            if str(ok) != old['silent']:
                raise ValueError('conflicting silence evidence')
            silent[old['pkg'],ok] += 1
        elif row['first_event'] != 'agent_message' or int(row['progress_messages']) == 0:
            raise ValueError('opening timing differs from pilot')
    all_rows = []
    for kind, dims in DIMENSIONS.items():
        rows = read(HERE/(kind+'.csv'))
        ids = [k for k,x in source.items() if kind == 'opening' or x['block'] == 'a']
        if Counter((r['key'],r['dimension']) for r in rows) != Counter((k,d) for k in ids for d in dims):
            raise ValueError('unexpected review inventory')
        if len(set(r['label'] for r in rows)) != len(ids) or len({(r['label'],r['key']) for r in rows}) != len(ids):
            raise ValueError('inconsistent review labels')
        for row in rows:
            original = source[row['key']]
            for rater in ('first','second'):
                grade = row[rater]
                allowed = 'YPNX?' if kind=='opening' else '012X?'
                if len(grade)!=1 or grade not in allowed or not row[rater+'_note'].strip():
                    raise ValueError('invalid rating or missing observation')
                if kind=='opening' and (grade=='X') != bool(original['silent']):
                    raise ValueError('incorrect opt-out classification')
        all_rows.extend(rows)
    return all_rows, {k:x['pkg'] for k,x in source.items()}, silent


if __name__ == '__main__':
    rows, groups, quiet = audit()
    summarize(rows, groups)
    print('quiet', quiet)
