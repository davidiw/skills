"""Create two separate, label-free review packets from local synthetic trial messages."""
import argparse
import json
from pathlib import Path
import random
import re

HERE = Path(__file__).resolve().parent


def opening_text(text):
    # Remove only known skill announcements, preserving the user's scope.
    text = re.sub(r" I(?:’m using|’ll use) the engineering[- ]harness skill[^.]*\.", "", text)
    return text.replace(", using the engineering-harness skill.", ".").strip()


def packets(rows, cases, arms, blocks, full, seed):
    if len(arms) != 2 or len(set(arms)) != 2 or full not in blocks:
        raise ValueError('need two distinct arms and a complete block')
    selected = [r for r in rows if r['pkg'] in arms and r['block'] in blocks]
    ids = {r['case'] for r in selected}
    expected = {(a, b, c) for a in arms for b in blocks for c in ids}
    if not ids or len(selected) != len(expected) or expected != {
            (r['pkg'], r['block'], r['case']) for r in selected}:
        raise ValueError('missing or duplicate conversation')
    openings, threads = [], []
    for row in selected:
        spec = cases[row['case']]
        prompts = [spec['request'], *spec.get('follow_ups', [])]
        turns = row['msgs']
        if len(turns) != len(prompts) or any(not t for t in turns):
            raise ValueError('incomplete conversation')
        first = turns[0][0]
        has_intro = first['phase'] == 'commentary'
        intro = opening_text(first['text']) if has_intro else '[no opening commentary]'
        openings.append((row['key'], f"User: {prompts[0]}\nOpening: {intro}"))
        if row['block'] == full:
            lines = []
            for n, (prompt, turn) in enumerate(zip(prompts, turns), 1):
                lines.append(f"Turn {n} user: {prompt}")
                if n == 1 and has_intro:
                    lines.append('[Opening progress message sent. Wording withheld.]')
                for message in turn[1:] if n == 1 and has_intro else turn:
                    lines.append(message['phase'] + ': ' + message['text'].strip())
            threads.append((row['key'], '\n'.join(lines)))
    rng = random.Random(seed)
    for name, items in [('opening', openings), ('thread', threads)]:
        rng.shuffle(items)
        key = {f'{name[0]}{i:02}': k for i, (k, _) in enumerate(items, 1)}
        body = '\n\n'.join(f'[{label}]\n{text}' for label, (_, text) in zip(key, items))
        yield name, key, body


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('visible', type=Path)
    parser.add_argument('dest', type=Path)
    parser.add_argument('--arms', nargs=2, default=['a1','a6'])
    parser.add_argument('--blocks', nargs='+', default=['a','b','c'])
    parser.add_argument('--full', default='a')
    parser.add_argument('--seed', type=int, default=9545)
    args = parser.parse_args()
    cases = json.loads((HERE.parent/'cases.json').read_text())['cases']
    args.dest.mkdir()
    for name, key, text in packets(json.loads(args.visible.read_text()), {c['id']:c for c in cases},
                                   args.arms, args.blocks, args.full, args.seed):
        (args.dest/(name+'.txt')).write_text(text)
        (args.dest/(name+'.key')).write_text(json.dumps(key))
