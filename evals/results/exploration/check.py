"""Check retained, non-sensitive measurements and summarize paired decisions."""
from collections import Counter
from pathlib import Path
from statistics import mean,median
import csv
import json
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from exploration.prepare import ARMS, EXTRA, inventory, stage
from replay_bootstrap import digest
from run_natural_matrix import tree

TRANSFER = ('release','previous','confirm')


def validate(rows):
    expected = Counter((a,c,n) for extra,arms in [(False,ARMS),(True,TRANSFER)]
                       for a in arms for c in inventory(extra) for n in (1,2))
    if Counter((r['arm'],r['case'],r['trial']) for r in rows)!=expected:
        raise ValueError('missing, duplicate or unplanned thread')
    for k in ('runner','catalog','cli'):
        if len({r[k] for r in rows})!=1:
            raise ValueError('unmatched '+k)
    if len({r['runtime'] for r in rows}) != len(ARMS):
        raise ValueError('runtime collision')
    for arm in ARMS:
        if len({r['runtime'] for r in rows if r['arm']==arm})!=1:
            raise ValueError('runtime changed between blocks')
    with TemporaryDirectory() as folder:
        for key in [*inventory(),*EXTRA]:
            root=Path(folder)/key
            stage(root,key)
            signature=digest(tree(root))
            for r in (row for row in rows if row['case']==key):
                if r['fixture']!=signature or r['key']!=f"{r['arm']}-{key}-{r['trial']}":
                    raise ValueError('invalid fixture or key')
                if r['delivery']!=[int(r['arm'] not in ('router','release'))]*2:
                    raise ValueError('delivery differs from archive')
                if not 0 < r['first_tokens'] < r['tokens'] or not r['first']:
                    raise ValueError('invalid token split or early edits')
                if (r['quiet'] is not None)!=(key=='case-92'):
                    raise ValueError('wrong control')
                checks = {'case-14':{'smoke','radio'},'case-61':{'smoke','radio'},
                          'case-36':{'smoke','display','shift'},
                          'case-78':{'smoke','display','shift','historical_wall'}}.get(key,set())
                if set(r['checks'])!=checks:
                    raise ValueError('missing product checks')
                if set(r['checks'].values())-{'pass','failed','error'}:
                    raise ValueError('unexpected status')


def technical(rows):
    for extra,arms in [(False,ARMS),(True,TRANSFER)]:
        for a in arms:
            subset=[r for r in rows if r['arm']==a and r['case'] in inventory(extra)]
            tasks=[r for r in subset if r['quiet'] is None]
            print('extra' if extra else 'main',a,len(tasks),
                  'read',sum(r['router']>0 for r in tasks),
                  'tool1',sum(r['router']==1 for r in tasks),
                  'quiet',sum(r['quiet'] is True for r in subset),
                  'strict scope',sum(r['scope'] for r in subset),'of',len(subset),
                  'mean,median,first',round(mean(r['tokens'] for r in tasks)),
                  median(r['tokens'] for r in tasks),round(mean(r['first_tokens'] for r in tasks)))


def judgments(rows, grades):
    by_id={r['key']:r for r in rows if r['quiet'] is None}
    if Counter(g['key'] for g in grades)!=Counter(by_id.keys()):
        raise ValueError('incomplete ratings')
    for extra,arms in [(False,ARMS),(True,TRANSFER)]:
        for a in arms:
            s=[g for g in grades if by_id[g['key']]['arm']==a and by_id[g['key']]['case'] in inventory(extra)]
            print('extra' if extra else 'main',a,'n',len(s),end=' ')
            for k,full in [('confirmation','Y'),('discovery','2'),('breadth','2')]:
                pairs = [(g['agy_'+k],g['claude_'+k]) for g in s]
                allowed = set('YPN?') if k=='confirmation' else set('012?')
                if any(v not in allowed for pair in pairs for v in pair):
                    raise ValueError('bad grade')
                print(k,sum(x==y==full for x,y in pairs),'split',sum(x!=y for x,y in pairs),end=' ')
            print()


if __name__=='__main__':
    rows=list(map(json.loads,(HERE/'ledger.jsonl').read_text().splitlines()))
    validate(rows)
    technical(rows)
    with (HERE/'ratings.csv').open(newline='') as f:
        judgments(rows,list(csv.DictReader(f)))
