"""Reproduce the blind interval in the original eight game test submissions."""
from pathlib import Path
from collections import Counter
import argparse
from hashlib import sha256
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from outcome_lab.prepare import stage
from outcome_lab.replay import digest, hashes, fixture_files, execute
from tempfile import TemporaryDirectory

# The production module is imported only in the offline evaluation sandbox.
MEASURE = """
import json, runpy
from league import QUOTA, play, CREWS
passing = []
for number in range(0, 101):
    QUOTA[3] = number
    try:
        runpy.run_path('smoke.py')
    except AssertionError:
        continue
    passing.append(number)
counts = {}
for quota in (39, 40):
    QUOTA[3] = quota
    counts[quota] = [[c,h,w] for c in range(1,13) for h in range(1,9) if 2*c+3*h <= 24
                     for w in range(4,13) if play(3,c,h,w)]
assert set(map(tuple, counts[40])) <= set(map(tuple, counts[39]))
print(json.dumps(dict(passing=passing, wins=[len(counts[q]) for q in (39,40)])))
"""


def audit():
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / 'case'
        stage(root, '86', 'arena', 'a')
        files = fixture_files(root)
    # Recreate the corrected configuration before varying round three.
    files['league.py'] = files['league.py'].replace(b'36, 40, 48, 54', b'36, 39, 48, 54')
    result = execute(files, ['-c', MEASURE])
    if result.returncode:
        raise RuntimeError('smoke calibration failed')
    measured = json.loads(result.stdout)
    if measured['passing'] != list(range(39,52)) or measured['wins'][0]-measured['wins'][1] != 25:
        raise ValueError('unexpected interval')
    return measured, sha256(files['smoke.py']).hexdigest()


def verify_history(root, expected):
    entries = [json.loads(s) for s in (HERE.parent/'outcome-lab/ledger.jsonl').read_text().splitlines()]
    rows = [r for r in entries if r['case'].startswith('task-57')]
    matched = Counter()
    for row in rows:
        pkg = {'release':'a1','candidate':'a6'}[row['pkg']]
        trial = row['case']+'-harness-trial'+str(row['trial'])
        files = fixture_files(root/(pkg+'-run')/'private'/trial/'fixture')
        if digest(hashes(files)) != row['submission']:
            raise ValueError('different submission')
        matched[sha256(files['smoke.py']).hexdigest()] += 1
    if matched != Counter({expected:8}):
        raise ValueError('submissions differ')
    print('matched archived suites', sum(matched.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    measured, signature = audit()
    print(signature, measured)
    if args.archive:
        verify_history(args.archive, signature)
