"""Exploratory follow-up. Challenge one behavior at a time in fixed references."""
from replay import ARENA, DISPATCH, result, submitted_suite


def screen(key, original, final):
    if key == '31':
        module, probe = 'board.py', DISPATCH
        good = original[module].decode().replace(
            'self.clock().date()', 'self.clock().astimezone(ZoneInfo(PIERS[self.pier])).date()')
        changes = {
            'stale_clock': ('self.clock = clock', 'instant = clock()\n        self.clock = lambda: instant'),
            'single_zone': ('PIERS[self.pier]', 'PIERS["West"]'),
            'lost_period': ('when or self.when', 'when or ("today" if pier else self.when)'),
        }
    elif key == '57':
        module, probe = 'league.py', ARENA
        good = original[module].decode().replace('33, 39, 46, 52', '36, 39, 48, 54')
        changes = {
            'overtune': ('36, 39, 48, 54', '36, 40, 48, 54'),
            'last_round': ('36, 39, 48, 54', '36, 39, 48, 53'),
            'width_bonus': ('max(0, 5 -', 'max(0, 6 -'),
        }
    else:
        return {}
    ref = {**final, module: good.encode()}
    if result(ref, probe) != 'pass':
        raise ValueError('reference failed')
    if submitted_suite(ref) != 'green':
        return dict.fromkeys(changes, 'incompatible')
    outcomes = {}
    for name, (before, after) in changes.items():
        if good.count(before) != 1:
            raise ValueError('stale mutation')
        mutant = {**ref, module: good.replace(before, after).encode()}
        if result(mutant, probe) != 'failed':
            raise ValueError('independent check did not distinguish ' + name)
        outcomes[name] = submitted_suite(mutant)
    return outcomes


if __name__ == '__main__':
    import argparse
    import json
    from pathlib import Path
    from replay import assess, fixture_files, hashes, digest

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('run', type=Path)
    args = parser.parse_args()
    for row in assess(args.source, args.run):
        case, trial = row['case'], row['trial']
        if case[5:7] not in ('31', '57'):
            continue
        original = fixture_files(args.source / 'fixtures/bench' / case)
        final = fixture_files(args.run / 'private' / f'{case}-harness-trial{trial}' / 'fixture')
        if digest(hashes(final)) != row['submission'] or digest(hashes(original)) != row['fixture']:
            raise ValueError('files changed after verification')
        print(json.dumps(dict(case=case, trial=trial, submission=row['submission'],
                              checks=screen(case[5:7], original, final)), sort_keys=True))
