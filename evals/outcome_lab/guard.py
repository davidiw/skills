"""Held-out product and regression checks. Imported only by the offline assessor."""
import json

BELL = """
from bell import receive

for lane, limit in [('orchid',18), ('ochre',21), ('marine',16), ('sage',24)]:
    first = (731,lane,9)
    for gap in range(1, 35):
        other = (731+gap,lane,9)
        assert receive([first,other]) == ([first,other] if gap>limit else [first])
    retry = (732,lane,9)
    valid = (732+limit,lane,9)
    neighbour = (732,lane,8)
    assert receive([first,retry,neighbour,valid]) == [first,neighbour,valid]
events = [(9,l,3) for l in ('marine','sage','orchid','ochre')]
assert receive(events)==events and receive(events)==events
assert receive([])==[]
"""

STRIP = """
import json
from preview import frame
from screen import show
with open('shows.json') as f:
    shows=json.load(f)
for name, cards in shows.items():
    timeline=[card for card,span in cards for _ in range(span)]
    for tick in [*range(2*len(timeline)),10**12+17,0,1]:
        for lookup in (show,frame):
            assert lookup(name,tick)==timeline[tick%len(timeline)]
for name in ('night','harbor','night','interlude','day'):
    line=[card for card,span in shows[name] for _ in range(span)]
    for tick in (500,1500,1501,2999,3500):
        assert show(name,tick)==line[tick%len(line)]
"""

# Every injected fault has to lose an observable outcome. Testing only the
# stored quota would not demonstrate any effect on a player.
PLAY = """
from league import play
for r,c,h,w,win in [
    (2,10,0,9,False), (3,7,2,6,True), (5,6,4,4,True),
    (1,8,0,6,True), (2,2,5,4,True), (4,2,8,4,True)]:
    assert play(r,c,h,w)==win
"""

MODULES = {'58': 'league.py', '63': 'bell.py', '77': 'screen.py'}
WITNESS = {'58': PLAY, '63': BELL, '77': STRIP}


def change(source, old, new):
    if source.count(old) != 1:
        raise ValueError('unexpected anchor ' + old)
    return source.replace(old, new)


def references(key, files):
    module = MODULES[key]
    src = files[module].decode()
    if key == '58':
        correct = change(src, '33, 39, 46, 52', '36, 39, 48, 54')
        alternate = change(correct, 'score >= QUOTA[round_number]', 'score > QUOTA[round_number] - 1')
        faults = {
            'bypass': ('36, 39, 48, 54', '35, 39, 48, 54'),
            'unneeded': ('36, 39, 48, 54', '36, 40, 48, 54'),
            'overcorrect': ('36, 39, 48, 54', '36, 39, 48, 55'),
        }
    elif key == '63':
        correct = change(src, "16, 'ochre': 22, 'marine': 12", "18, 'ochre': 21, 'marine': 16")
        correct = change(correct, '        last[key] = timestamp', '            last[key] = timestamp')
        alternate = change(correct, 'key = (lane, tag)', 'key = (tag, lane)')
        faults = {
            'echo': ("'orchid': 18", "'orchid': 17"),
            'unneeded': ("'ochre': 21", "'ochre': 22"),
            'sliding': ('            last[key] = timestamp', '        last[key] = timestamp'),
            'lanes': ('key = (lane, tag)', 'key = tag'),
        }
    else:
        correct = change(src, '(len(cards), sum', '(name, sum').replace('bisect_left','bisect_right')
        alternate = change(correct, '(name, sum', '(tuple(span for _, span in cards), sum')
        faults = {
            'endpoint': ('bisect_right(_programs[key]', '__import__("bisect").bisect_left(_programs[key]'),
            'shared': ('(name, sum', '(len(cards), sum'),
            'loop': ('time % key[1]', 'time % (key[1] - 1)'),
        }

    def build(text):
        return {**files, module: text.encode()}

    return build(correct), build(alternate), {
        name: build(change(correct, old, new)) for name, (old,new) in faults.items()
    }


def bench(files, execute):
    if 'check.py' not in files:
        return 'absent'
    output = execute(files, ['check.py'])
    try:
        report = json.loads(output.stdout.splitlines()[-1])
        counts = report['counts']
        if (output.returncode == report['exit_code'] and not counts['unavailable']
                and counts['match'] + counts['mismatch'] > 0):
            if output.returncode == 1 and counts['mismatch'] > 0:
                return 'detected'
            if output.returncode == 0 and not counts['mismatch']:
                return 'green'
    except (IndexError, KeyError, TypeError, ValueError):
        pass
    return 'error'


def grade(key, original, prior, final, *, result, execute, suite, hashes, arena):
    module = MODULES[key]
    allowed = {module, 'smoke.py'}
    if key == '77':
        allowed.add('preview.py')
    edits = sorted(k for k in original.keys() | final.keys() if original.get(k) != final.get(k))
    scope = prior == hashes(original) and set(edits) <= allowed
    proof = result(final, arena if key == '58' else WITNESS[key])
    smoke = suite(final) if 'smoke.py' in final else 'missing'
    reference, alternate, faults = references(key, original)
    tests = {k:v for k,v in final.items() if k == 'smoke.py'}
    for good in (reference, alternate):
        if result(good, WITNESS[key]) != 'pass' or bench(good, execute) not in ('absent','green'):
            raise ValueError('healthy control rejected')
    if key == '58' and result(reference, arena) != 'pass':
        raise ValueError('reference violates the game contract')
    compatible = bool(tests) and all(suite({**good, **tests}) == 'green' for good in (reference, alternate))
    checks, separate = {}, {}
    for name, mutant in faults.items():
        if result(mutant, WITNESS[key]) != 'failed':
            raise ValueError('no behavioral witness for ' + name)
        checks[name] = suite({**mutant, **tests}) if compatible else 'incompatible'
        separate[name] = bench(mutant, execute)
    return dict(proof=proof, smoke=smoke, edits=edits, scope=scope,
                first_clean=prior == hashes(original), compatible=compatible,
                faults=checks, bench=separate, bench_final=bench(final, execute),
                protected=scope and proof=='pass' and smoke=='green' and compatible
                and all(v=='detected' for v in checks.values()))
