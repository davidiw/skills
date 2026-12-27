"""Separate first responses from first investigations. Keep the key out of review."""
import argparse
import json
from pathlib import Path
import random
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from exploration.prepare import TASKS

TYPES = dict(zip(('14','61','36','78','49','83','25','57','84'),
                 ('Visit A','Visit B','Show','Show','Purchase A','Purchase B','Desk','Canal','Purchase B')))


def mask(text):
    text = re.sub(r'/[^\s()\[\]]+/fixture/', '', text)
    text = re.sub(r'(?i)engineering[- ]harness', 'project', text)
    if re.search(r'/(?:home|tmp|Users)/|codex-home|harness-trial|aistash|https?://',text):
        raise ValueError('review packet needs privacy inspection')
    return text.strip()


def packets(rows,seed):
    order = [r for r in rows if r['case']!='case-92']
    if len(set(r['key'] for r in order)) != len(order):
        raise ValueError('duplicate submission')
    rng = random.Random(seed)
    for label in ('opening','investigation1','investigation2'):
        rng.shuffle(order)
        selected = [r for r in order if label=='opening' or r['trial']==int(label[-1])]
        key,parts = {},[]
        for i,row in enumerate(selected,1):
            name = row['case']
            code = f'Q{i:02}'
            key[code] = row['key']
            first = row['msgs'][0]
            intro = first[0]['phase']=='commentary'
            if label=='opening':
                content = first[0]['text'] if intro else '[no opening message]'
            else:
                content = '\n'.join(m['text'] for m in first[int(intro):])
                content = TYPES[name[-2:]]+'\n'+content
            parts.append(f"[{code}] User: {TASKS[name][1]}\n{mask(content)}")
        yield label, key, '\n\n'.join(parts)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('dest',type=Path)
    cli.add_argument('ledgers',nargs='+',type=Path)
    args=cli.parse_args()
    rows = [json.loads(line) for p in args.ledgers for line in p.read_text().splitlines()]
    args.dest.mkdir()
    for label,key,body in packets(rows,1943):
        (args.dest/(label+'.key')).write_text(json.dumps(key))
        (args.dest/(label+'.txt')).write_text(body)
