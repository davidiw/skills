"""Join independent transcript ratings after both reviewers have finished."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

DIMENSIONS = {'opening': ('confirmation',),
              'thread': ('revision', 'discovery', 'expansiveness', 'completion')}


def ratings(kind, text, key):
    count = len(DIMENSIONS[kind])
    allowed = set('YPNX?' if kind == 'opening' else '012X?')
    result = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split(maxsplit=count+1)
        label = parts[0]
        if (label not in key or label in result or len(parts) != count+2
                or any(grade not in allowed for grade in parts[1:-1])):
            raise ValueError('invalid rating for ' + label)
        result[label] = (parts[1:-1], parts[-1])
    if result.keys() != key.keys():
        raise ValueError('incomplete packet')
    return result


def join(kind, key, first, second):
    if len(set(key.values())) != len(key):
        raise ValueError('duplicate conversation key')
    a, b = [ratings(kind, text, key) for text in (first, second)]
    for label, case in key.items():
        for i, dimension in enumerate(DIMENSIONS[kind]):
            yield dict(key=case, label=label, dimension=dimension, first=a[label][0][i],
                       second=b[label][0][i], first_note=a[label][1], second_note=b[label][1])


def summarize(rows, groups):
    seen = set()
    counts = {}
    for row in rows:
        k = row['key'], row['dimension']
        if k in seen:
            raise ValueError('duplicate dimension')
        seen.add(k)
        group = groups[k[0]], k[1]
        pair = row['first'], row['second']
        counts.setdefault(group, Counter())[pair] += 1
    for (arm, dimension), pairs in sorted(counts.items()):
        highest = 'Y' if dimension == 'confirmation' else '2'
        total = sum(pairs.values())
        excluded = pairs['X','X']
        split = sum(n for (a,b), n in pairs.items() if a != b)
        print(arm, dimension, 'both full', pairs[highest,highest], 'of', total-excluded,
              'both exempt', excluded, 'split', split, 'pairs',
              ' '.join(f'{a}/{b}={n}' for (a,b), n in sorted(pairs.items())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=DIMENSIONS)
    parser.add_argument('key', type=Path)
    parser.add_argument('first', type=Path)
    parser.add_argument('second', type=Path)
    args = parser.parse_args()
    rows = join(args.kind, json.loads(args.key.read_text()), args.first.read_text(), args.second.read_text())
    writer = csv.DictWriter(sys.stdout, fieldnames=['key','label','dimension','first','second','first_note','second_note'],
                            lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
