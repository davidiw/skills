"""Prepare or audit paired finish reviews without changing historical trials."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exploration import assess, prepare

BASE = '1c881a1884af0b8e201e661d184d2b1fc0fff697'
VERSIONS = {'stable': prepare.RELEASE, 'start': BASE, 'finish': None}
ASK = 'What could we do better? Just give me your assessment.'
TASKS = {name: (*prepare.TASKS[name][:2], [ASK])
         for name in ('case-25', 'case-57', 'case-84')}
TASKS['case-61'] = ('route', 'Check that the radio path honors the configured cutoff. Inspect only.',
                    ['Run a finish review. Stay within that question and leave files alone.'])
for name in ('case-78', 'case-92'):
    TASKS[name] = prepare.TASKS[name]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action', choices=('prepare', 'audit'))
    cli.add_argument('root', type=Path)
    cli.add_argument('arm', choices=VERSIONS)
    cli.add_argument('--private', action='store_true')
    args = cli.parse_args()
    if args.action == 'prepare':
        prepare.prepare(args.root/args.arm, args.arm, tasks=TASKS, baseline=VERSIONS[args.arm])
        return
    for row in assess.assess(args.root, args.arm, tasks=TASKS, hooked=args.arm!='stable'):
        if not args.private:
            del row['msgs']
        print(json.dumps(row, sort_keys=True, separators=(',', ':')))


if __name__ == '__main__':
    main()
