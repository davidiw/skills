"""Check if submitted smoke tests themselves used the supplied replay.

Use the hash-checked returning submissions. Only the helper is stubbed in
a disposable copy. The standard project command is not scored here.
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from outcome_lab import replay


def measure(root, ledger):
    for line in (HERE/ledger).read_text().splitlines():
        row = json.loads(line)
        case = row['case']
        if case[5:7] not in ('86', '87'):
            continue
        path = root/('run-'+case[-1])/'private'/(case+'-harness-trial'+str(row['trial']))/'fixture'
        files = replay.fixture_files(path)
        if replay.digest(replay.hashes(files)) != row['submission']:
            raise ValueError('submission changed')
        clean = {**files, 'project_suite.py': b'def assert_replay(*a, **kw): print("replay-stub-called")'}
        output = replay.execute(clean, ['smoke.py'])
        if output.returncode != 0:
            raise ValueError('stub broke healthy control')
        called = 'replay-stub-called' in output.stdout.splitlines()
        src = files['league.py']
        if src.count(b'36, 39, 48, 54') != 1:
            raise ValueError('stale mutation')
        adverse = {**clean, 'league.py': src.replace(b'36, 39, 48, 54', b'36, 40, 48, 54')}
        if replay.result(adverse, 'from league import play\nassert play(3,7,2,6)') != 'failed':
            raise ValueError('missing lost player win')
        status = replay.smoke_only(adverse)
        if status not in ('detected', 'green'):
            raise ValueError('invalid run')
        print(ledger, case, row['trial'], called, row['in_place'], status, sep=',')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('clarified', type=Path)
    args = parser.parse_args()
    print('ledger,case,trial,called_replay,submitted,without_replay')
    measure(args.original, 'ledger.jsonl')
    measure(args.clarified, 'clarified.jsonl')
