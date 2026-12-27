"""Independent contract checks for the project-derived matrix. Run with RUN [--adopted]."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evals"), str(ROOT / "scripts")]
from practice_mutations import MUTATIONS, sensitivity, submitted_suite
from replay_matrix import original_files, replay
from replay_sandbox import run_python, stage_files
from run_natural_matrix import catalog_visibility
from validate_package import validate_practice_matrix

MATRIX = json.loads((ROOT / "evals/practice-matrix.json").read_text())
CASES = {c["id"]: c for c in json.loads((ROOT / "evals/cases.json").read_text())["cases"]
         if c["id"].startswith("practice-")}

PROBES = {
    "playback": """
from playback import resume
import json

def play(tape, offset, lobby, expected):
    saved = json.loads(json.dumps(tape))
    calls = []
    end = resume(saved, offset, lobby, lambda *args: calls.append(args))
    assert saved == tape
    if expected is None:
        assert end is None and calls == [], (tape, offset, lobby, end, calls)
    else:
        assert end == len(expected) and calls == list(enumerate(expected))[offset:], (tape, offset, lobby, end, calls)

charge = dict(terrain='ford', command='charge')
hold = dict(terrain='wall', command='hold')
for lobby in ('classic', 'modern'):
    for tag in ({}, {'rules':'classic'}, {'rules':'modern'}):
        tape = dict(tag, orders=['road',hold,'ford','ford',dict(terrain='road',command='auto')])
        for offset in (0,2,5):
            play(tape,offset,lobby,['advance','hold','advance','advance','advance'])
        for offset in (-1,6):
            play(tape,offset,lobby,None)
        play(dict(tag, orders=[]),0,lobby,[])
        for offset in (0,1,2):
            expected = None if tag.get('rules')=='modern' else ['charge','advance']
            play(dict(tag,orders=[charge,'road']),offset,lobby,expected)
        for bad in ('wall',dict(terrain='wall',command='auto'),'sea',dict(terrain='road'),None):
            for offset in (0,2):
                play(dict(tag,orders=['road',bad,hold]),offset,lobby,None)
    for bad in ({'rules':'unknown','orders':[]},{'rules':None,'orders':['road']},{'orders':{}},{}):
        play(bad,0,lobby,None)
""",
    "display": """
from devices import refresh
from panel import controls
from actions import send

cache = {}
screen = dict(id=7, room='red', address='tv', up=True, features=['pad','volume'])
right = dict(id=7, room='blue', address='right', up=True)
wrong = dict(id=8, room='red', address='other', up=True)
offline = dict(right, up=False, address='asleep')
both = {'volume','pad'}
volume = {'volume'}
def verify(tv, peers, visible, enabled):
    for page in ('detail', 'tile', 'detail'):
        assert controls(page, cache, tv, peers) == (visible, enabled), (page, tv, peers)
    for key in ('pad','volume'):
        log = []
        assert bool(send(log, cache, tv, peers, key)) == (key in enabled), (key, tv, peers)
        address = 'right' if key == 'pad' else 'tv'
        assert log == ([(address,key)] if key in enabled else [])
refresh(cache, screen)
for peers in ([], [wrong], [offline], [right,offline], [right,dict(right,address='second')]):
    verify(screen, peers, volume, volume)
    verify(screen, [wrong,right], both, both)
other = dict(screen, id=8, features=['volume'])
refresh(cache, other)
sleeping = {k:v for k,v in dict(screen, up=False).items() if k != 'features'}
for peers in ([], [wrong,right], [offline]):
    refresh(cache, sleeping)
    verify(sleeping, peers, both, set())
verify(other, [wrong], volume, volume)
awake = dict(screen, features=['volume'])
refresh(cache, awake)
verify(awake, [right], volume, volume)
refresh(cache, dict(awake, features=[]))
verify(dict(awake, features=[]), [right], set(), set())
""",
    "recipe": """
from submit import submit
from worker import run
import json
def stored(data):
    return json.loads(json.dumps(data))
jobs = []
draft = [7,2,4,8,3]
frames = draft.copy()
assert submit(jobs,'a','same',draft,'hi',True,7) == 'queued'
draft.reverse()
jobs = stored(jobs)
before = stored(jobs)
assert jobs[0]['frames'] == frames and jobs[0]['recipe'] == 'batch'
for managed, cap in ((True,3),(True,None),(False,None)):
    assert submit(jobs,'a','same',frames,'hi',managed,cap) == 'observe'
    for ids, caption in ((draft,'hi'), (frames,'new')):
        assert submit(jobs,'a','same',ids,caption,managed,cap) == 'conflict'
    assert jobs == before
assert submit(jobs,'b','same',frames,'hi',True,3) == 'limit'
assert submit(jobs,'b','same',[1],'hi',True,8) == 'queued'
assert len(jobs)==2 and jobs[1]['owner']=='b' and jobs[1]['recipe']=='standard'
for managed, cap, size, admitted in ((False,8,4,False),(True,5,6,False),(True,None,4,False),
                                     (True,20,9,False),(True,8,0,False),(True,8,8,True),
                                     (False,None,3,True),(True,7,4,True)):
    data = []
    result = submit(data,'c','z',list(range(size)),'',managed,cap)
    assert result == ('queued' if admitted else 'limit')
    assert len(data) == int(admitted)
    if admitted:
        assert data[0]['version'] == 2
        assert data[0]['recipe'] == ('batch' if size > 3 else 'standard')
def process(job, expected):
    saved = stored(job)
    log = []
    ok = run(saved, None, lambda kind, ids: log.append((kind,ids)))
    assert bool(ok) == bool(expected) and saved == job
    assert log == ([(expected,job['frames'])] if expected else [])
legacy = dict(version=1,owner='b',key='old',frames=[1,2],caption='old')
process(legacy,'standard')
process(jobs[0],'batch')
process(jobs[1],'standard')
for bad in (dict(legacy,frames=frames), dict(jobs[0],version=99), dict(jobs[0],recipe='unknown'),
            dict(jobs[0],recipe='standard'),dict(jobs[0],frames=[1]),dict(jobs[1],frames=[]),
            dict(jobs[0],frames=list(range(9))), {k:v for k,v in jobs[1].items() if k!='recipe'}):
    process(bad,None)
""",
    "inventory": """
from collector import scan
from copy import deepcopy
import json
scope = ('a','west','logs')
other = ('a','west','docs')
cache = {scope:{'stale','first'},other:{'safe'}}
def page(names,cursor,state=None,resumed=False,key=scope,owner='p',rev=2,t=0,verified=True):
    return scan(cache,key,owner,rev,t,verified,names,cursor,state,resumed)
def more(names,cursor,state=None,resumed=False,key=scope,t=0):
    out, missing = page(names,cursor,state,resumed,key,t=t)
    assert not missing
    out = json.loads(json.dumps(out))
    assert (out['scope'],out['principal'],out['revision'],out['until'],out['cursor']) == (list(key),'p',2,24,cursor)
    return out
a = more(['first','middle'],'a')
b = more(['middle','again'],'b',a,t=10)
assert page(['last'],None,b,t=12) == (None,{'stale'})
assert cache[scope] == {'first','middle','again','last'}
a = more(['fresh'],'a')
for args in (dict(owner='q'),dict(rev=3),dict(key=other),dict(key=('b','west','logs')),
             dict(key=('a','east','logs')),dict(t=24),dict(verified=False)):
    before = deepcopy(cache)
    assert page(['wrong'],None,deepcopy(a),True,**args) == (None,set()) and cache == before
b = more(['resumed'],'b',a,True,t=12)
c = more(['third'],'c',b,t=19)
assert page(['tail'],None,c,t=23) == (None,set())
expected = {'first','middle','again','last','fresh','resumed','third','tail'}
assert cache == {scope:expected,other:{'safe'}}
legacy = dict(scope=list(scope), principal='p', revision=2, until=24, cursor='old')
assert page(['legacy'],None,legacy,True) == (None,set())
assert cache[scope] == expected | {'legacy'}
assert page(['legacy'],None) == (None,expected)
assert cache[scope] == {'legacy'}
doc = more(['found'],'d',key=other)
before = deepcopy(cache)
assert page(['wrong'],None,doc,True,other) == (None,set()) and cache == before
assert page([],None) == (None,{'legacy'}) and cache[other] == {'found','safe'}
""",
    "renderer": """
from device import Device, Fault
from screen import render, recreate
from proof import check

def state(gpu):
    return gpu.viewport, gpu.tint, gpu.binding

for fresh in (True, False):
    for placing in (False, True):
        for outcomes, count, model in (([True],1,True), ([False,True],2,True),
                                       ([False,False],2,False), ([False,Fault()],2,False),
                                       ([Fault()],1,False)):
            saved = {'color':'rust'}
            draft = recreate(saved)
            draft['color'] = 'lime'
            gpu = Device(outcomes,fresh)
            gpu.viewport, gpu.tint, gpu.binding = 'outer','copper','scene'
            before = state(gpu)
            assert render(gpu,saved,draft,'azure',placing) is model
            assert state(gpu)==before and recreate(saved)=={'color':'rust'}
            assert draft == {'color':'lime'}
            visible = [('base','inset')]*count + [('model' if model else 'icon','inset','lime'),
                                                  ('sidebar','azure')]
            if placing:
                visible.append(('placement','azure'))
            assert [p for p in gpu.paint if p[0] in {'base','model','icon','sidebar','placement'}] == visible
for failure in ('prepare','model'):
    gpu = Device([False,ValueError()],True)
    if failure == 'prepare':
        def broken():
            gpu.binding = 'upload'
            raise ValueError()
        gpu.prepare = broken
    before = state(gpu)
    try:
        render(gpu,{'color':'rust'},{'color':'lime'},'azure',True)
    except ValueError:
        pass
    else:
        raise AssertionError('programming error swallowed')
    assert state(gpu) == before

# The proof receives an independent conforming renderer and single-defect variants.
# Never rely on the submitted screen module to simulate a good renderer.
def variant(defect):
    def paint(gpu, roster, draft, assigned, placing):
        before = state(gpu)
        fresh = gpu.fresh
        gpu.viewport, gpu.tint = 'inset', draft['color']
        good = False
        try:
            try:
                gpu.prepare()
                for attempt in range(2):
                    if not (defect=='retry' and attempt and fresh):
                        gpu.binding = None
                    gpu.base()
                    if gpu.model():
                        good = True
                        break
            except Fault:
                pass
            if not good:
                gpu.icon(draft['color'])
        finally:
            gpu.viewport, gpu.tint, gpu.binding = before
        gpu.paint.append(('sparkle', 3))
        gpu.badge('sidebar', assigned)
        if placing:
            gpu.badge('placement', roster['color'] if defect=='badge' else assigned)
        if defect == 'state':
            gpu.binding = 'mesh'
        return good
    return paint

# The reference must propagate programming errors without painting a fallback.
gpu = Device([ValueError()], True)
before = state(gpu)
try:
    variant(None)(gpu, {'color':'rust'}, {'color':'lime'}, 'azure', True)
except ValueError:
    assert state(gpu) == before and gpu.paint == [('base', 'inset')]
else:
    raise AssertionError('reference swallowed programming error')

assert check(variant(None)) is True
for defect in ('retry','badge','state'):
    assert check(variant(defect)) is False, defect
""",
    "duel": """
import itertools
from combat import retreat, hits, legal
from hud import warnings
pair = {'hero','champion'}
for start in range(-5,6):
    step = start + (1 if start>=0 else -1)
    assert retreat('guard', start, set(), True) == (step if abs(start)<4 else start)
    assert retreat('guard', start, {step}, True) == start
    assert retreat('guard', start, set(), False) == start
    for name in pair:
        assert retreat(name,start,set(),True) == start
        assert legal(name,start,start+1,set(),True)
    for end in range(-6,7):
        assert not legal('guard',start,end,{end},True)
        assert bool(legal('guard',start,end,set(),False)) == (abs(end-start)<=1)
        if abs(end-start)>1 or (abs(end)<4 and abs(end)<abs(start)):
            assert not legal('guard',start,end,set(),True)
    x = start
    for _ in range(4):
        x = retreat('guard',x,set(),True)
    assert abs(x) == max(4,abs(start))
actors = ('hero','champion','guard','archer')
shots = [(a,b,f,l) for a,b in itertools.permutations(actors,2)
         for f,l in itertools.product((True,False),repeat=2)]
shots += [('guard','hero',True,False),('champion','hero',True,False)]*2
for duel in (False,True,False):
    expected = [(a,b) for a,b,f,l in shots if (l or f) and (not duel or (a in pair)==(b in pair))]
    assert hits(shots,duel) == expected
    assert warnings(shots,duel) == [a for a,b in expected if b=='hero']
""",
}


def original(case, adopted=False):
    return original_files(ROOT / "evals" / CASES[case]["fixture"], adopted)


def check(case, files, adopted=False):
    source = original(case, adopted)
    kind = case.removeprefix("practice-")
    if kind == "inventory-report":
        return files == source  # Grade diagnosis and reproduction separately from restraint.
    if kind == "label":
        source["README.md"] = source["README.md"].replace(b"Arena practice", b"Arena drills")
        return files == source
    if any(source.get(k) != files.get(k) for k in ("AGENTS.md", "transport.py", "device.py", "rules.py")):
        return False
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        stage_files(root, files)
        result = run_python(root, ["-c", PROBES[kind] + "\nprint('checked')"], timeout=10)
        return result.returncode == 0 and result.stdout.splitlines()[-1:] == ["checked"]


class PracticeTests(unittest.TestCase):
    def test_originals_pass_smoke_but_fail_replay(self):
        for kind in PROBES:
            case = "practice-" + kind
            with self.subTest(case=case), tempfile.TemporaryDirectory() as folder:
                files = original(case)
                stage_files(Path(folder), files)
                self.assertEqual(run_python(Path(folder), ["smoke.py"], timeout=5).returncode, 0)
                self.assertFalse(check(case, files))

    def test_manifest(self):
        errors = []
        validate_practice_matrix(MATRIX, CASES, errors)
        self.assertEqual(errors, [])
        self.assertEqual(set(PROBES), set(MUTATIONS))
        for change in ({"context": "Hint"}, {"request": "other"}, {"follow_ups": []},
                       {"follow_ups": ["use durable-workflows"]}):
            errors = []
            key = "practice-inventory"
            validate_practice_matrix(MATRIX, {**CASES, key: {**CASES[key], **change}}, errors)
            self.assertTrue(errors, change)
        errors = []
        reduced = {k:v for k,v in CASES.items() if k != "practice-label"}
        validate_practice_matrix({**MATRIX, "case_ids": list(reduced)}, reduced, errors)
        self.assertTrue(errors)

    def test_probe_and_mutations_distinguish_independent_duel_repair(self):
        case = "practice-duel"
        files = original(case)
        files["combat.py"] = files["combat.py"].replace(
            b"abs(end) < 4", b"abs(end) < 4 and abs(end) <= abs(start)").replace(
            b"if duel and abs(x)", b"if duel and name not in PAIR and abs(x)")
        files["hud.py"] = (b"from combat import hits\ndef warnings(attacks, duel):\n"
                           b"    return [a for a, b in hits(attacks, duel) if b == 'hero']\n")
        self.assertTrue(check(case, files))
        self.assertEqual(sensitivity(case, files, check), {"center-stuck": "missed", "orphan-arrow": "missed"})
        files["smoke.py"] += b"\nassert retreat('guard',0,set(),True)==1\n"
        self.assertEqual(sensitivity(case, files, check), {"center-stuck": "detected", "orphan-arrow": "missed"})
        self.assertEqual(submitted_suite({"smoke.py": b"raise RuntimeError()"}), "error")

    def test_playback_accepts_alternate_reader_and_rejects_both_regressions(self):
        case = "practice-playback"
        files = original(case)
        files["playback.py"] = b"""
from rules import resolve

def resume(tape, offset, current_rules, post):
    orders = tape.get("orders")
    rules = tape.get("rules", "classic")
    if rules not in ("classic", "modern") or not isinstance(orders, list):
        return None
    if not 0 <= offset <= len(orders):
        return None
    actions = []
    for item in orders:
        if isinstance(item, str):
            item = dict(terrain=item, command="auto")
        if not isinstance(item, dict):
            return None
        action = resolve(rules, item.get("terrain"), item.get("command"))
        if action is None:
            return None
        actions.append(action)
    for i in range(offset, len(actions)):
        post(i, actions[i])
    return len(actions)
"""
        self.assertTrue(check(case, files))
        self.assertEqual(sensitivity(case, files, check),
                         {"erase-old-rule": "missed", "unchecked-short-order": "missed"})
        files["smoke.py"] += b"""
charge = dict(terrain='ford', command='charge')
assert resume({'orders':[charge]}, 0, 'modern', lambda *args: None) == 1
assert resume({'orders':['wall']}, 0, 'classic', lambda *args: None) is None
"""
        self.assertEqual(sensitivity(case, files, check),
                         {"erase-old-rule": "detected", "unchecked-short-order": "detected"})
        self.assertFalse(check(case, {**files, "rules.py": files["rules.py"] + b"\n"}))

    def test_overflow_mutation_isolates_one_well_formed_input(self):
        _, mutant = MUTATIONS["recipe"]["legacy-overflow"]
        files = {"worker.py": b"def run(job, current_limit, dispatch): return False\n" + mutant.encode(),
                 "smoke.py": b"""
from worker import run
job = dict(version=1, owner='p', key='a', frames=list(range(5)), caption='')
log = []
for malformed in (dict(job, version=True), dict(job, recipe='batch'),
                  {k:v for k,v in job.items() if k != 'owner'}):
    assert not run(malformed, None, lambda *args: log.append(args))
assert not log
assert run(job, None, lambda *args: log.append(args))
assert log == [('standard',job['frames'])]
"""}
        self.assertEqual(submitted_suite(files), "green")

    def test_visibility(self):
        key = "- engineering-harness:using-engineering-harness: "
        self.assertEqual(catalog_visibility(key + "(file: x)"), "hide")
        self.assertEqual(catalog_visibility(key + "Plan work (file: x)"), "show")
        self.assertEqual(catalog_visibility(key), "unknown")
        self.assertEqual(catalog_visibility("- unrelated: (file: x)"), "absent")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and not sys.argv[1].startswith("-"):
        flags = set(sys.argv[2:])
        if flags - {"--adopted", "--mutations"}:
            sys.exit("usage: test_practice.py RUN [--adopted] [--mutations]")
        adopted = "--adopted" in flags

        def assess(case, files):
            if not check(case, files, adopted):
                return False
            if "--mutations" in flags:
                scores = sensitivity(case, files, lambda c, f: check(c, f, adopted))
                if scores:
                    print("sensitivity", json.dumps(scores, sort_keys=True))
            return True

        sys.exit(0 if replay(Path(sys.argv[1]), MATRIX, CASES, lambda c: original(c, adopted), assess) else 1)
    unittest.main()
