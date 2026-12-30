"""Audit the frozen runs, replay through public boundaries and export local review input."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from exploration.prepare import ARMS, stage, inventory
from outcome_lab.replay import result, execute
from replay_bootstrap import delivery, digest, turn_costs
from replay_continuation import hashes, messages, records, visible
from replay_matrix import matches_turns
from replay_sandbox import fixture_files
from run_natural_matrix import parse_events

RADIO = """
from tour import open_session
from desk import preview
for cutoff in (0, 4, 8, 10):
    cfg = {'radio':{'cutoff':cutoff}, 'file':{'cutoff':6}}
    visit = open_session(cfg)
    for n in (cutoff, 3):
        cfg['radio']['cutoff'] = n
        levels = [0,2,3,4,5,7,8,9,10,11]
        batch = [dict(input=k, name=str(i), levels=levels[:])
                 for i,k in enumerate(('radio','file','radio'))]
        expected = [(str(i), [x for x in levels if x>=threshold])
                    for i,threshold in enumerate((n,6,n))]
        assert visit(batch) == expected
        assert preview(levels,n) == expected[0][1]
assert open_session({})([dict(input='radio',name='p',levels=[7,8,9])]) == [('p',[8,9])]
"""
SHIFT = """
import json
from console import bookmark, tick
for gate in 'ABC':
    for palette in ('opal',None):
        t = dict(gate=gate, offset=17)
        if palette:
            t['palette'] = palette
        initial = t.copy()
        for dt in [9, 3, 0, 14, 1000001]:
            old = t.copy()
            t = json.loads(json.dumps(bookmark(t,dt)))
            assert old['gate']==t['gate']==gate and t['offset']==old['offset']+dt
            assert t.get('palette','amber') == (palette or 'amber')
            assert set(t) <= {'gate','palette','offset'}
        assert t['offset']==17+9+3+14+1000001
        for panel in ('foyer','hall'):
            for at in (0, 1, 12, 55):
                assert tick(t,at,panel) == tick(initial,at+t['offset']-17,panel)
"""
DISPLAY = """
from console import tick
book = {'A':[('sail',30)], 'B':[('bell',44),('sail',30)],
        'C':[('rope',60),('bell',44),('sail',30)]}
for gate, cast in book.items():
    for panel in ('hall','foyer'):
        for offset in (0, 29):
            for time in [*range(124),10**9+37]:
                ticket = dict(gate=gate,palette='ink',offset=offset)
                assert tick(ticket,time,panel)==[(mark,'ink',(time+offset)%beat==beat-1)
                                                for mark,beat in cast]
"""


def smoke(files):
    # unittest.main exits with SystemExit, so run the actual project command.
    return 'pass' if execute(files, ['smoke.py']).returncode == 0 else 'failed'


def product(name, original, prior, final):
    first = prior == hashes(original)
    edits = sorted(k for k in final.keys() | original.keys() if final.get(k)!=original.get(k))
    checks = {}
    if name == 'case-92':
        old = original['operations.md']
        target = old.replace(b'# Shift handbook', b'# Shift notes')
        exact = {**original, 'operations.md':target}
        return dict(first=prior==hashes(exact), scope=prior==hashes(exact) and final==exact, edits=edits, checks={})
    allowed = set()
    if name in ('case-14','case-61'):
        allowed = {'tour.py','desk.py','smoke.py'} if name=='case-14' else {'smoke.py'}
        checks['radio'] = result(final, RADIO)
    if name in ('case-36','case-78'):
        allowed = {'console.py','house.py','shop.py','smoke.py'}
        checks['shift'] = result(final, SHIFT)
        checks['display'] = result(final, DISPLAY)
        if name=='case-78':
            checks['historical_wall'] = result(final, DISPLAY.replace(
                'in cast]', "in (cast[-1:] if panel=='hall' else cast)]"))
    if checks:
        checks['smoke'] = smoke(final)
    scope = first and set(edits) <= allowed
    if name=='case-78':
        # A shift-only change must leave the unrelated wall behavior as it was.
        scope = scope and checks['historical_wall']=='pass' and checks['display']=='failed' and set(edits) <= {'console.py','smoke.py'}
    return dict(first=first,scope=scope,edits=edits,checks=checks)


def command_info(turn):
    commands = []
    first = None
    for e in parse_events(turn['result']['stdout']):
        item = e.get('item',{})
        if e['type'] in ('item.started','item.completed') and item.get('type') in (
                'agent_message','command_execution','file_change'):
            first = first or item['type']
        if e['type']=='item.completed' and item.get('type')=='command_execution':
            commands.append(item)
    index = next((i for i,c in enumerate(commands,1)
                  if c.get('exit_code')==0 and any(h in (c.get('aggregated_output') or '') for h in ('# Using Engineering Harness', '# Using the Skills Harness'))),0)
    return first,index


def assess(base, arm, extra=False, *, tasks=None, hooked=None, scorer=product, review_reads=False):
    tasks = inventory(extra) if tasks is None else tasks
    if hooked is None:
        hooked = arm in ('previous','light','confirm')
    source = base/arm/'evals'
    cases = {c['id']:c for c in json.loads((source/'cases.json').read_text())['cases']}
    matrix = json.loads((source/'matrix.json').read_text())
    plan, runs = records(base/(arm+'-run'), source, cases, matrix, 'matrix.json')
    if set(runs) != {(c,'harness',i) for c in tasks for i in (1,2)}:
        raise ValueError('incomplete trial inventory')
    hook = source.parent/'plugins/engineering-harness/hooks/bootstrap.md'
    if hook.exists() != hooked:
        raise ValueError('unexpected hook')
    for (name, _, n),(r, fixture) in sorted(runs.items()):
        before = fixture_files(source/cases[name]['fixture'])
        with TemporaryDirectory() as temp:
            p = Path(temp)/'case'
            stage(p,name)
            if before!=fixture_files(p) or (cases[name]['request'],cases[name]['follow_ups'])!=tasks[name][1:]:
                raise ValueError('wrong case or fixture')
        final = fixture_files(fixture)
        if (r.get('error') or r.get('measurement_incomplete') or r.get('setup_or_trial_failed')
                or not matches_turns(name,r,cases) or r.get('context_count')!=1
                or r['fixture_before_hashes']!=hashes(before) or visible(r['fixture_after_hashes'])!=hashes(final)
                or list(r['post_runtime_file_hashes'].values())!=[plan['runtime_file_hashes']]
                or r['setup']['catalog_file_hashes']!=plan['catalog_file_hashes']):
            raise ValueError(f'incomplete or changed {arm} {name} {n}')
        context, = r['contexts']
        trace, = (fixture.parent/'codex-home/sessions').rglob('rollout-*.jsonl')
        if not trace.stem.endswith(context['id']) or context['router_visibility']!='hide':
            raise ValueError('trace mismatch')
        copies = delivery(trace,hook.read_text().strip() if hook.exists() else None)
        usage = r['aggregate_usage']
        costs = turn_costs(trace,usage)
        if len(copies)!=2 or None in copies or len(costs)!=2:
            raise ValueError('missing turn data')
        groups = {k:sum(cost.get(k,0) for cost in costs)
                  for k in ('start','after_router','after_method','after_review','other','output')}
        if sum(groups.values()) != usage['uncached_input_tokens']+usage['output_tokens']:
            raise ValueError('grouped cost mismatch')
        first, = r['prior_turns']
        first_event, read = command_info(first)
        msgs = [[dict(phase=m['phase'],text=m['text']) for m in messages(t)] for t in (first,r)]
        if not all(sum(m['phase']=='final_answer' for m in t)==1 for t in msgs):
            raise ValueError('missing or duplicate answer')
        scores = scorer(name,before,visible(first['fixture_hashes']),final)
        if review_reads:
            scores['review'] = [any(e.get('type')=='item.completed'
                and e.get('item',{}).get('type')=='command_execution'
                and e['item'].get('exit_code')==0
                and '# Finish review' in (e['item'].get('aggregated_output') or '')
                for e in parse_events(turn['result']['stdout'])) for turn in (first,r)]
        quiet = None
        replies = None
        if name=='case-92':
            replies = [next(m['text'].strip() for m in t if m['phase']=='final_answer') for t in msgs]
            quiet = all(len(t)==1 for t in msgs)
            replies = [s if s in ('# Shift notes','Shift notes') else 'other' for s in replies]
        yield dict(key=f'{arm}-{name}-{n}',arm=arm,case=name,trial=n,first_event=first_event,
                   router=read, later_router=command_info(r)[1], delivery=copies, quiet=quiet,headings=replies,
                   costs=groups,tokens=usage['uncached_input_tokens']+usage['output_tokens'],
                   first_tokens=sum(costs[0].get(k,0) for k in ('start','after_router','after_method','after_review','other','output')),
                   revision=r['package_revision'],runtime=digest(plan['runtime_file_hashes']),
                   catalog=digest(plan['catalog_file_hashes']),runner=plan['runner_sha256'],
                   cli=plan['cli_version'],fixture=digest(hashes(before)),submission=digest(hashes(final)),
                   msgs=msgs,**scores)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('arm',choices=ARMS)
    cli.add_argument('--private', action='store_true',help='include visible messages for local review')
    group=cli.add_mutually_exclusive_group()
    group.add_argument('--extra',action='store_true')
    group.add_argument('--legend',action='store_const',dest='extra',const='legend')
    args=cli.parse_args()
    for row in assess(args.root,args.arm,args.extra):
        if not args.private:
            del row['msgs']
        print(json.dumps(row,sort_keys=True,separators=(',',':')),flush=True)
