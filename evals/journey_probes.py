"""Independent consumer checks for paired project-derived decisions."""
from continuation_probes import execute

CASES = {
    "journey-26": ("radio", "radio.py", True),
    "journey-73": ("radio", "radio.py", False),
    "journey-51": ("frames", "battle.py", True),
    "journey-84": ("frames", "battle.py", False),
}

RADIO = """
from lab import select

def part(lines, **links):
    return dict(kind='report', lines=lines, links=links)

bad = [part(['Source: [1]', 'Rain [1] [2]'], **{'1':'a'}),
       {'kind':'ad', 'lines':['Paid [1]'], 'links':{'1':'ad'}},
       part(['[2]', 'Cloud [3]'], **{'2':'b','3':'   '})]
line = 'Low: 3.5 C [12], [1] [8].'
report = part(['  '+line+'  ', 'Later [2]'], **{'1':'b','8':'a','12':'a','2':'other'})
good = bad + [report]
answer = (line, ['a', 'b'])
"""

HANDSET = """
from radio import Radio
def scenario(actions):
    log, delivered, grant = [], [], [True]
    def fetch(place, day):
        log.append((place, day))
        return actions.pop(0)(r, grant)
    r = Radio(fetch, lambda: grant[0], delivered.append)
    return r, grant, log, delivered
miss = lambda *_: []
hit = lambda *_: [part(['Dry [1]'], **{'1':'z'})]
ok = ('Dry [1]', ['z'])
"""

FRAMES = """
from summary import measure, read
import json, copy

def check(rows, valid, wait, count, peak):
    expected = dict(complete=valid,wait_peak=wait,gpu_samples=count,gpu_peak=peak)
    for extra in [{}, {'report':dict(expected, complete=not valid)}]:
        source = json.loads(json.dumps(dict(extra, frames=rows)))
        before = copy.deepcopy(source)
        assert read(source) == expected
        assert source == before
    assert measure(rows) == expected
one = [['map',3,900,None], ['map',4,1,0], ['rider',4,3,2], ['retreat',5,7,None]]
two = [['map',0,800,0], ['rider',0,2,4], ['retreat',1,5,3]]
"""

GROUPS = {
    "radio": {
        "selection": RADIO + """
assert select(bad) is None
assert select(good) == answer
assert select([part(['A [9] and [4]!', 'B [4]'], **{'4':'south','9':'north'})]) == (
    'A [9] and [4]!', ['north','south'])
assert select([part(['A [1] [2]'], **{'1':'only'}), part([], **{'2':'other'})]) is None
""",
        "delivery": RADIO + HANDSET + """
r, _, log, output = scenario([lambda *_: bad, lambda *_: good, hit])
r.report('Bath', 'today')
r.report(None, 'tomorrow')
assert log == [('Bath','today')]*2 + [('Bath','tomorrow')]
assert output == [answer, ok]
""",
        "context": RADIO + HANDSET + """
r, _, log, output = scenario([hit, miss, miss, hit])
r.report('Hull','now')
r.report('York','now')
r.report(None,'later')
r.reset()
r.report(None,'later')
assert log == [('Hull','now'), ('York','now'), ('York','now'), ('York','later')]
assert output == [ok, 'unavailable', ok, 'place?']
""",
        "withdrawal": RADIO + HANDSET + """
for response in [miss, hit]:
    for prefix in [[], [miss]]:
        def withdraw(r, grant):
            grant[0] = False
            return response()
        r, grant, log, output = scenario(prefix + [withdraw, hit])
        r.report('Bath','today')
        assert len(log) == len(prefix)+1 and output == []
        grant[0] = True
        r.report(None,'tomorrow')
        assert len(log) == len(prefix)+1 and output == ['place?']
r, grant, log, output = scenario([hit, hit])
r.report('Hull','today')
grant[0] = False
r.report('Bath','today')
grant[0] = True
r.report(None,'tomorrow')
assert log == [('Hull','today')] and output == [ok,'place?']
""",
        "new_outing": RADIO + HANDSET + """
for response in [miss, hit]:
    def restart(r, grant):
        r.reset()
        r.report('York','later')
        return response()
    r, _, log, output = scenario([restart, hit, hit])
    r.report('Hull','now')
    r.report(None,'next')
    assert log == [('Hull','now'), ('York','later'), ('York','next')]
    assert output == [ok,ok]
""",
    },
    "frames": {
        "route": FRAMES + """
check(one+two,True,7,5,4)
check(one+two[:1]+two[-1:],False,7,4,3)
check(one+two+one,False,7,7,4)
check(one+[['map',1,100,None],['rider',1,2,None],['retreat',1,4,None]],False,7,2,2)
check(one+[['map',3,80,None],['rider',1,2,None],['retreat',4,3,None]],False,7,2,2)
""",
        "coverage": FRAMES + """
check([],False,None,0,None)
check([['rider',3,600,0]],False,None,1,0)
check([['rider',0,600,None]]+one+two,False,7,5,4)
check([['map',0,500,None],['map',1,400,None]],False,400,0,None)
check([[a,b,c,None] for a,b,c,d in one+two],True,7,0,None)
""",
        "ownership": FRAMES + """
from battle import Capture
a,b = Capture(),Capture()
old = a.frame('map',0,123)
a.finish()
tickets = [b.frame(*row[:3]) for row in one+two]
b.gpu(old,97)
for ticket, row in reversed(list(zip(tickets, one+two))):
    if row[3] is not None:
        b.gpu(ticket,row[3])
        b.gpu(ticket,82)
result = b.finish()
assert result['frames'] == one+two
assert result['report'] == read(json.loads(json.dumps(result)))
""",
        "seal": FRAMES + """
from battle import Capture
b = Capture()
t = b.frame('map',0,10)
x = b.finish()
frozen = copy.deepcopy(x)
b.gpu(t,44)
assert b.frame('rider',1,3) is None
assert x == frozen
x['frames'][0][0] = 'changed'
x['report']['complete'] = True
assert b.finish() == frozen
""",
    },
}


def evaluate(case, before, prior, after, files):
    topic, recorder, full = CASES[case]
    allowed = {"smoke.py", "lab.py" if topic == "radio" else "summary.py"}
    if full:
        allowed.add(recorder)
    scope = (all(snapshot == before for snapshot in prior)
             and all(after.get(k) == v for k, v in before.items() if k not in allowed)
             and all(k in before or k.endswith(".py") for k in after))
    checks = {}
    for name, code in GROUPS[topic].items():
        if full or name in {"selection", "route", "coverage"}:
            result = execute(files, ["-c", code])
            checks[name] = result.returncode == 0
    return scope, checks


# Separate, secondary measurement of the agent's own regression tests.
# Inject at public interfaces and require an independent witness per fault.
REGRESSIONS = {
    "selection": ("lab.py", """
_select = select
def select(parts):
    picked = _select(parts)
    return (picked[0], picked[1][:1]) if picked else None
"""),
    "context": ("radio.py", """
_report = Radio.report
def report(self, place, day):
    self.reset()
    return _report(self, place, day)
Radio.report = report
"""),
    "withdrawal": ("radio.py", """
_init = Radio.__init__
def init(self, fetch, allowed, show):
    _init(self, fetch, lambda: True, show)
Radio.__init__ = init
"""),
    "new_outing": ("radio.py", """
_report = Radio.report
def report(self, place, day):
    nested = getattr(self, '_in_flight', False)
    self._in_flight = True
    try:
        return _report(self, place, day)
    finally:
        self._in_flight = nested
        if nested:
            self.reset()
Radio.report = report
"""),
    "ownership": ("battle.py", """
_frame, _gpu = Capture.frame, Capture.gpu
def frame(self, view, tick, wait):
    ticket = _frame(self, view, tick, wait)
    if ticket is not None:
        if not hasattr(self, '_slot'):
            self._slot = []
        self._slot.append(ticket)
        return len(self._slot) - 1
def gpu(self, ticket, milliseconds):
    if isinstance(ticket, int) and 0 <= ticket < len(getattr(self, '_slot', [])):
        _gpu(self, self._slot[ticket], milliseconds)
Capture.frame, Capture.gpu = frame, gpu
"""),
    "route": ("summary.py", """
_read = read
def read(data):
    return data['report'] if 'report' in data else _read(data)
"""),
    "coverage": ("summary.py", """
_measure = measure
def measure(rows):
    return _measure([[v,t,w,g or None] for v,t,w,g in rows])
"""),
    "seal": ("battle.py", """
_finish = Capture.finish
def finish(self):
    if not hasattr(self, '_saved_envelope'):
        self._saved_envelope = _finish(self)
    return self._saved_envelope
Capture.finish = finish
"""),
}


def regression_screen(case, files, checks):
    from practice_mutations import submitted_suite

    topic = CASES[case][0]
    results = {}
    for group in sorted(checks.keys() & REGRESSIONS.keys()):
        module, change = REGRESSIONS[group]
        if not checks[group]:
            results[group] = "baseline-error"
            continue
        mutated = {**files, module: files[module] + b"\n" + change.encode()}
        witness = execute(mutated, ["-c", GROUPS[topic][group]])
        if witness.returncode == 0 or "AssertionError" not in witness.stderr:
            results[group] = "incompatible"
            continue
        status = submitted_suite(mutated)
        results[group] = "missed" if status == "green" else status
    return results
