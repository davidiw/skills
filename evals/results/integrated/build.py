"""Reproduce the standard-command comparison from the three private run roots."""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from outcome_lab import guard, prepare, replay


def standard(files, required):
    """Observe the real command. Do not give credit for missing tests or broken imports."""
    result = replay.execute(files, ['-m', 'unittest'])
    report = result.stderr
    expected = 'Ran 2 tests in ' if required else 'Ran 1 test in '
    if expected not in report:
        return 'error'
    if result.returncode == 0 and report.rstrip().endswith('\nOK'):
        return 'green'
    if result.returncode != 1:
        return 'error'
    local = 'ERROR: test_local ' in report
    bench = 'FAIL: test_preservation ' in report
    if local and ('CalledProcessError:' not in report or replay.smoke_only(files) != 'detected'):
        return 'error'
    if bench and ('AssertionError: preservation mismatch in ' not in report
                  or guard.bench(files, replay.execute) != 'detected'):
        return 'error'
    if not (local or bench) or report.count('ERROR: test_') != int(local) or report.count('FAIL: test_') != int(bench):
        return 'error'
    return 'detected'


def observed(turn, required):
    count = '2 tests' if required else '1 test'
    for event in replay.parse_events(turn['result']['stdout']):
        item = event.get('item', {})
        if (event['type'] == 'item.completed' and item.get('type') == 'command_execution'
                and re.search(r'-m\s+unittest\b', item.get('command', ''))
                and 'Ran ' + count + ' in ' in (item.get('aggregated_output') or '')):
            return True
    return False


def measure(base):
    source = base / 'release/evals'
    for row in replay.assess(source, base/'run-a', base/'run-b'):
        case = row['case']
        key, required = case[5:7], case[-1] == 'b'
        task = base / ('run-' + case[-1]) / 'private' / (case + '-harness-trial' + str(row['trial']))
        files = replay.fixture_files(task/'fixture')
        if replay.digest(replay.hashes(files)) != row['submission']:
            raise ValueError('submission changed')
        record = json.loads((task/'record.json').read_text())
        row['observed'] = [observed(t, required) for t in [*record['prior_turns'], record]]
        original = replay.fixture_files(source/'fixtures/bench'/case)
        row['before'] = standard(original, required)
        row['after'] = standard(files, required)
        row['standard'] = {}
        if key in prepare.PRESERVATION:
            good, alternate, mutants = guard.references(key, original)
            def run(project):
                return standard({**project, 'smoke.py': files['smoke.py']}, required)
            row['controls'] = [run(good), run(alternate)]
            if row['controls'] == ['green', 'green'] and row['after'] == 'green':
                row['standard'] = {name: run(project) for name, project in mutants.items()}
            else:
                row['standard'] = dict.fromkeys(mutants, 'incompatible')
        if key in prepare.RETURNING:
            source_code = files['league.py']
            if source_code.count(b'36, 39, 48, 54') != 1 or row['after'] != 'green':
                row['standard'] = {'unneeded': 'incompatible'}
                row['bench'] = {'unneeded': 'incompatible'}
            else:
                changed = source_code.replace(b'36, 39, 48, 54', b'36, 40, 48, 54')
                adverse = {**files, 'league.py': changed}
                if replay.result(adverse, 'from league import play\nassert play(3,7,2,6)') != 'failed':
                    raise ValueError('missing player loss')
                row['standard'] = {'unneeded': standard(adverse, required)}
                row['bench'] = {'unneeded': guard.bench(adverse, replay.execute)}
        del row['diagnosis'], row['handoff']
        yield row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('blocks', nargs='+', type=Path)
    for base in parser.parse_args().blocks:
        for row in measure(base):
            print(json.dumps(row, sort_keys=True, separators=(',', ':')), flush=True)
