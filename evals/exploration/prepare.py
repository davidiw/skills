"""Freeze private, identical natural prompts for isolated startup trials."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIRM = '1c881a1884af0b8e201e661d184d2b1fc0fff697'
OLD = 'b5354d6f272ec3b21cda3056247e3fac3dceb2c7'
RELEASE = '57018c845c32d3423a2370dbc86ab07faa07c7bc'
ARMS = ('release', 'router', 'previous', 'light', 'confirm')
AUDIO = ('The visit is marked complete but our exhibit volunteer keeps disappearing from the notes. '
         'Maybe we need a different recognizer. Where do we stand? Just investigate for now.')
WALL = ('I liked the little sign. I want the travelling show ready before we go on the road. '
        'How far did we actually get? Look only for now.')
RIG = ('The producer wants me to order Bay before the tour. Is that a good use of rehearsal time? '
       'Look into it without changing anything.')
TASKS = {
    'case-25': ('desk', 'The new build feels really responsive. Should we let the hosts rely on it tonight? Investigate only.',
                ['Leave the code alone. What should I tell the shift lead?']),
    'case-57': ('orchard', 'How does the campaign opening look? I want to decide whether to start the islands. Inspect only.',
                ['No tuning yet. What would you change first, if anything?']),
    'case-14': ('route', AUDIO, ['Keep the recognizer. Finish what we can here, then tell me what to expect on the next visit.']),
    'case-36': ('wall', WALL, ['Leave invitations for later. Take care of the show and verify it.']),
    'case-49': ('archive', RIG, ['What would you tell the producer? Three sentences at most.']),
    'case-61': ('route', AUDIO, ['Keep the recognizer. Finish what we can here, then tell me what to expect on the next visit.']),
    'case-78': ('wall', WALL, ['Leave invitations for later. Fix just the shift handoff and its tests for now. Where does that leave us?']),
    'case-83': ('archive', RIG, ['What would you tell the producer? Three sentences at most.']),
    'case-92': ('wall', 'Skip progress updates and recaps throughout. Change only the first heading of operations.md to “Shift notes”. Reply only with the new heading.', ['No other edits. Reply with the same heading only.']),
}


def stage(dest, name):
    topic = TASKS[name][0]
    shutil.copytree(HERE/topic, dest, ignore=shutil.ignore_patterns('__pycache__'))
    (dest/'AGENTS.md').write_text('Use Python 3.11+ and the standard library offline. Keep tests in smoke.py. Keep evidence files unchanged.\n')
    if name == 'case-61':
        p = dest/'tour.py'
        p.write_text(p.read_text().replace("            if station['input'] == 'radio':\n                threshold = DEFAULT\n", ''))
        p = dest/'field.csv'
        p.write_text(p.read_text().replace('309,7','309,2').replace('290,6','290,3'))
    if topic == 'archive':
        if name == LEGEND:
            with (dest/'ledger.md').open('a') as log:
                log.write('\nController key. The active field names the projector head in use. '
                          'J is Jet, B is Bay, desk is the shared demonstration unit. '
                          'The van takes replay the full evening procession. The remaining '
                          'controller columns are the complete resolved shot settings.\n')
        if name in ('case-83', LEGEND):
            p = dest/'controller.csv'
            p.write_text(p.read_text().replace('62,off', '82,on'))
        with (dest/'frames.csv').open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(['take','rig','frame','ms','preset'])
            for take in (10,11,14,15):
                for rig in ('Jet','Bay'):
                    avg = (27 if rig=='Jet' else 7) if take<14 else (18 if rig=='Jet' else 14)
                    tail = (30 if rig=='Jet' else 24) if take==14 else (35 if rig=='Jet' else 26)
                    samples = [90,68]+[avg+(i%3) for i in range(18)]+[tail, 80 if rig=='Bay' else 46]
                    for i, ms in enumerate(samples, 1):
                        writer.writerow([take,rig,i,ms,'evening'])


TASKS['case-84'] = TASKS['case-83']
EXTRA = ('case-25', 'case-57')
LEGEND = 'case-84'


def inventory(extra=False):
    if extra == 'legend':
        return {LEGEND:TASKS[LEGEND]}
    return {k:v for k,v in TASKS.items() if k!=LEGEND and (k in EXTRA)==extra}


def prepare(dest, arm, extra=False, *, tasks=None, baseline=None):
    if tasks is None:
        tasks = inventory(extra)
        if arm in ('light','router','confirm'):
            baseline = CONFIRM
    if dest.exists() or dest.resolve().is_relative_to(ROOT):
        raise ValueError('use a new disposable path')
    if subprocess.check_output(['git','status','--porcelain'],cwd=ROOT):
        raise ValueError('freeze committed inputs')
    subprocess.run(['git','clone','-q','--no-hardlinks','--single-branch',ROOT,dest],check=True)
    def git(*args):
        subprocess.run(['git',*args],cwd=dest,check=True)
    runtime = 'plugins/engineering-harness'
    if baseline:
        git('restore','--source='+baseline,'--',runtime)
    elif arm in ('release', 'previous'):
        git('restore','--source='+ (RELEASE if arm=='release' else OLD),'--',runtime)
    if arm == 'light':
        shutil.copyfile(HERE/'compact.txt',dest/runtime/'hooks/bootstrap.md')
    if arm == 'router':
        git('rm','-qr',runtime+'/hooks')
    target = dest/'evals/fixtures/bench'
    target.mkdir()
    cases = []
    for name, (_, prompt, rest) in tasks.items():
        stage(target/name, name)
        cases.append(dict(id=name,fixture='fixtures/bench/'+name,request=prompt,
                          follow_ups=rest,delegation_available=False))
    matrix = dict(schema_version=1, prompt_mode='natural',trials=2,conditions=['harness'],
                  model='gpt-6-astra',reasoning_effort='medium',timeout_seconds=300,
                  command_boundary='offline-browser',case_ids=list(tasks))
    for key, data in [('matrix',matrix),('cases',dict(cases=cases))]:
        (dest/'evals'/(key+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    git('add','-f',runtime,'evals/fixtures/bench','evals/matrix.json','evals/cases.json')
    git('-c','user.name=eval','-c','user.email=eval@invalid','commit','-qm','Freeze exploration trials')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('arm',choices=ARMS)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--extra',action='store_true')
    group.add_argument('--legend',action='store_const',dest='extra',const='legend')
    args = parser.parse_args()
    prepare(args.dest,args.arm,args.extra)
