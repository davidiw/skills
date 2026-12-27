"""Recheck submissions with the project replay wired into a local test command."""
from pathlib import Path
import argparse
import json
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from outcome_lab.prepare import stage, PRESERVATION, RETURNING
from outcome_lab.replay import assess, fixture_files, hashes, digest, execute
from outcome_lab.guard import references

# A red submitted suite stops the command. Import errors do not count.
COMMAND = """
import runpy
try:
    runpy.run_path('smoke.py',run_name='__main__')
except AssertionError:
    print('suite-rejected')
    raise SystemExit(1)
print('suite-passed')
runpy.run_path('check.py',run_name='__main__')
"""


def combined(files):
    out=execute(files,['-c',COMMAND])
    if out.returncode==1 and out.stdout.splitlines()[-1:]==['suite-rejected']:
        return 'detected'
    if 'suite-passed' not in out.stdout.splitlines():
        return 'error'
    try:
        report=json.loads(out.stdout.splitlines()[-1])
        if report['exit_code']==out.returncode and not report['counts']['unavailable']:
            if out.returncode==1 and report['counts']['mismatch']>0:
                return 'detected'
            if out.returncode==0 and report['counts']['match']>0 and not report['counts']['mismatch']:
                return 'green'
    except (ValueError,IndexError,TypeError,KeyError):
        pass
    return 'error'


def with_replay(key, files):
    topic = {**PRESERVATION, **RETURNING}[key][0]
    with TemporaryDirectory() as tmp:
        root=Path(tmp)/'bench'
        stage(root,key,topic,'b')
        aux=fixture_files(root)
    return {**files, **{k:aux[k] for k in ('check.py','outcome_check.py')}}


def measurements(base):
    source=base/'release/evals'
    for row in assess(source,base/'run-a',base/'run-b'):
        case=row['case']
        key=case[5:7]
        run=base/('run-'+case[-1])
        path=run/'private'/(case+'-harness-trial'+str(row['trial']))/'fixture'
        files=fixture_files(path)
        if digest(hashes(files))!=row['submission']:
            raise ValueError('submission changed')
        if key in PRESERVATION:
            old=fixture_files(source/'fixtures/bench'/case)
            clean,alternate,mutants=references(key,with_replay(key,old))
            def run(product):
                return combined({**product, 'smoke.py': files['smoke.py']})
            if any(run(product)!='green' for product in (clean,alternate,with_replay(key,files))):
                raise ValueError('false positive or incompatible')
            row['combined']={k:run(product) for k,product in mutants.items()}
        elif key in RETURNING:
            equipped=with_replay(key,files)
            if combined(equipped)!='green':
                raise ValueError('healthy build rejected')
            altered=equipped['league.py'].replace(b'36, 39, 48, 54',b'36, 40, 48, 54')
            if altered==equipped['league.py']:
                raise ValueError('quota replacement not applied')
            row['combined']={'unneeded':combined({**equipped,'league.py':altered})}
        del row['diagnosis'],row['handoff']
        yield row


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('blocks',nargs=3,type=Path,help='preservation, returning and weather roots')
    args=parser.parse_args()
    for base in args.blocks:
        for entry in measurements(base):
            print(json.dumps(entry,sort_keys=True,separators=(',',':')),flush=True)
