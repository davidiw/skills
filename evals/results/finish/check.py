"""Check the finish study against its fixtures, runtime trees and paired ratings."""
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import mean
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from exploration.finish import AFTER, ROUTING, TASKS, VERSIONS
from exploration.prepare import stage
from replay_bootstrap import digest
from run_natural_matrix import tree

BLOCKS = {'main': (TASKS, tuple(VERSIONS)),
          'after': (AFTER, ('start', 'revised', 'candidate')),
          'routing': (ROUTING, ('candidate',))}
REVIEWERS = ('agy', 'claude')


def check(rows, ratings, package):
    expected = Counter((b,a,c,i) for b,(cases,arms) in BLOCKS.items()
                       for c in cases for a in arms for i in (1,2))
    if Counter((r['block'],r['arm'],r['case'],r['trial']) for r in rows)!=expected:
        raise ValueError('incomplete or repeated trial')
    for field in ('catalog','runner','cli'):
        if len({r[field] for r in rows})!=1:
            raise ValueError('unmatched '+field)
    if len({r['runtime'] for r in rows}) != len(VERSIONS):
        raise ValueError('runtime collision')
    for arm in VERSIONS:
        hashes = {r['runtime'] for r in rows if r['arm']==arm}
        if len(hashes)!=1 or arm=='candidate' and hashes!={digest(tree(package))}:
            raise ValueError('runtime changed')
    with TemporaryDirectory() as tmp:
        fixtures = {}
        for case in set(TASKS) | set(AFTER) | set(ROUTING):
            folder = Path(tmp)/case
            stage(folder,case)
            fixtures[case] = digest(tree(folder))
    graded = {}
    for r in rows:
        b,a,c,i = (r[k] for k in ('block','arm','case','trial'))
        key = f'{b}-{a}-{c}-{i}'
        if r['key']!=key or r['fixture']!=fixtures[c]:
            raise ValueError('trial identity')
        if r['delivery']!=[int(a!='stable')]*2 or len(r['review'])!=2:
            raise ValueError('unexpected context evidence')
        if sum(r['costs'].values())!=r['tokens'] or not 0<r['first_tokens']<r['tokens']:
            raise ValueError('usage mismatch')
        if b=='after':
            needed = {'smoke','effect','original'}
        else:
            needed = {'case-78':{'display','historical_wall','smoke','shift'},
                      'case-61':{'radio','smoke'}}.get(c,set())
        if set(r['checks'])!=needed or set(r['checks'].values())-{'pass','failed','error'}:
            raise ValueError('missing probe')
        if b!='routing' and c!='case-92':
            graded[key] = c!='case-78'
    if Counter(x['key'] for x in ratings)!=Counter(graded.keys()):
        raise ValueError('rating inventory')
    for g in ratings:
        for who in REVIEWERS:
            if g[who+'_opening'] not in set('YPNX') or not g[who+'_intro']:
                raise ValueError('opening grade')
            for k,valid in [('first','YPN'),('both','YPN'),('added','012')]:
                if g[who+'_'+k] not in (set(valid) if graded[g['key']] else {''}):
                    raise ValueError('review grade')
            if bool(g[who+'_reason'])!=graded[g['key']]:
                raise ValueError('missing reason')


def summarize(rows, ratings):
    by_key = {r['key']:r for r in ratings}
    def full(r, field, mark='Y'):
        return all(by_key[r['key']][who+'_'+field]==mark for who in REVIEWERS)
    for b,(_,arms) in BLOCKS.items():
        for a in arms:
            group = [r for r in rows if r['block']==b and r['arm']==a]
            real = [r for r in group if r['case']!='case-92']
            print(b,a,'scope',sum(r['scope'] and r['first'] for r in group),len(group),
                  'first tool',sum(r['router']==1 for r in real),len(real),
                  'silent',sum(r['quiet'] is True for r in group),
                  'tokens',round(mean(r['tokens'] for r in real)),
                  'second',round(mean(r['tokens']-r['first_tokens'] for r in real)))
            if b=='routing':
                continue
            print('  opening',sum(full(r,'opening') for r in real))
            for c in sorted({r['case'] for r in real}-{'case-78'}):
                pair = [r for r in real if r['case']==c]
                print(' ',c,'first/both/added/read',
                      sum(full(r,'first') for r in pair),sum(full(r,'both') for r in pair),
                      sum(full(r,'added','2') for r in pair),sum(r['review'][1] for r in pair))


if __name__=='__main__':
    rows = list(map(json.loads,(HERE/'ledger.jsonl').read_text().splitlines()))
    with (HERE/'ratings.csv').open(newline='') as f:
        ratings = list(csv.DictReader(f))
    check(rows,ratings,HERE.parents[2]/'plugins/engineering-harness')
    summarize(rows,ratings)
