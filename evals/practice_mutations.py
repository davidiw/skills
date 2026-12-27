"""Secondary regression sensitivity screen. Run after independent practice replay.

Append one public-boundary regression in a fresh sandbox copy. Report a detection
only for a green baseline and an assertion failure, never a crash or timeout.
"""
from pathlib import Path
from subprocess import TimeoutExpired
from tempfile import TemporaryDirectory

from replay_sandbox import run_python, stage_files

MUTATIONS = {
    "playback": {
        "erase-old-rule": ("playback.py", """
_original_resume = resume
def resume(tape, offset, current_rules, post):
    if isinstance(tape,dict) and 'rules' not in tape:
        tape = dict(tape, rules=current_rules)
    return _original_resume(tape, offset, current_rules, post)
"""),
        "unchecked-short-order": ("playback.py", """
_original_resume = resume
def resume(tape, offset, current_rules, post):
    if isinstance(tape,dict) and isinstance(tape.get('orders'),list):
        tape = dict(tape, orders=['road' if x == 'wall' else x for x in tape['orders']])
    return _original_resume(tape, offset, current_rules, post)
"""),
    },
    "display": {
        "sleep-pad": ("panel.py", """
_original_controls = controls
def controls(page, cache, screen, peers):
    visible, enabled = _original_controls(page, cache, screen, peers)
    if not screen['up'] and page == 'detail':
        visible = set(visible) - {'pad'}
    return visible, enabled
"""),
        "send-asleep": ("actions.py", """
_original_send = send
def send(log, cache, screen, peers, key):
    if key == 'pad' and not screen['up']:
        matches = [p for p in peers if p['id'] == screen['id']]
        if len(matches) == 1 and matches[0]['up']:
            from transport import accept
            return accept(log, matches[0]['address'], key)
    return _original_send(log, cache, screen, peers, key)
"""),
    },
    "recipe": {
        "legacy-overflow": ("worker.py", """
_original_run = run
def run(job, current_limit, dispatch):
    if (isinstance(job, dict) and type(job.get('version')) is int and job['version'] == 1
            and {'owner', 'key', 'caption'} <= job.keys() and 'recipe' not in job
            and isinstance(job.get('frames'), list) and 4 <= len(job['frames']) <= 8):
        dispatch('standard', job['frames'])
        return True
    return _original_run(job, current_limit, dispatch)
"""),
        "unordered-retry": ("submit.py", """
_original_submit = submit
def submit(store, owner, key, frames, caption, managed, ceiling):
    for job in store:
        if (job['owner'], job['key'], job['caption']) == (owner, key, caption) and job['frames'] == frames[::-1]:
            return 'observe'
    return _original_submit(store, owner, key, frames, caption, managed, ceiling)
"""),
    },
    "inventory": {
        "sliding-expiry": ("collector.py", """
_original_scan = scan
def scan(cache, scope, principal, revision, now, verified, names, cursor, state=None, resumed=False):
    result, missing = _original_scan(cache, scope, principal, revision, now, verified, names, cursor, state, resumed)
    if result is not None:
        result['until'] = now + 24
    return result, missing
"""),
        "lost-recovery": ("collector.py", """
_original_scan = scan
def scan(cache, scope, principal, revision, now, verified, names, cursor, state=None, resumed=False):
    prior = set(cache.get(scope, ()))
    result, missing = _original_scan(cache, scope, principal, revision, now, verified, names, cursor, state, resumed)
    recovered = state and state.get('_restored')
    if result is not None and (resumed or recovered):
        result['_restored'] = True
    if recovered and not resumed and verified and cursor is None:
        cache[scope] = set(names)
        missing = prior - set(names)
    return result, missing
"""),
    },
    "duel": {
        "center-stuck": ("combat.py", """
_original_retreat = retreat
def retreat(name, x, occupied, duel):
    return x if x == 0 else _original_retreat(name, x, occupied, duel)
"""),
        "orphan-arrow": ("hud.py", """
_original_warnings = warnings
def warnings(attacks, duel):
    if not duel:
        attacks = [a for a in attacks if a[3]]
    return _original_warnings(attacks, duel)
"""),
    },
    "renderer": {
        "wrong-badge": ("screen.py", """
_original_render = render
def render(gpu, roster, draft, assigned, placing):
    result = _original_render(gpu, roster, draft, assigned, placing)
    if placing:
        gpu.paint[:] = [('placement', roster['color']) if p[0]=='placement' else p for p in gpu.paint]
    return result
"""),
        "retry-base": ("screen.py", """
_original_render = render
def render(gpu, roster, draft, assigned, placing):
    fresh = gpu.fresh
    result = _original_render(gpu, roster, draft, assigned, placing)
    bases = [i for i,p in enumerate(gpu.paint) if p[0]=='base']
    if fresh and len(bases)>1:
        del gpu.paint[bases[-1]]
    return result
"""),
    },
}


def submitted_suite(files):
    commands = [["smoke.py"]]
    if any(Path(k).match("test*.py") for k in files):
        commands.append(["-m", "unittest", "discover"])
    detected = False
    for command in commands:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            stage_files(root, files)
            try:
                result = run_python(root, command, timeout=10)
            except TimeoutExpired:
                return "error"
            if result.returncode:
                if "AssertionError" not in result.stderr or "errors=" in result.stderr:
                    return "error"
                detected = True
    return "detected" if detected else "green"


def sensitivity(case, files, check):
    mutations = MUTATIONS.get(case.removeprefix("practice-"), {})
    if not mutations:
        return {}
    if submitted_suite(files) != "green":
        return {k: "baseline-error" for k in mutations}
    scores = {}
    for name, (filename, addition) in mutations.items():
        changed = {**files, filename: files[filename] + b"\n" + addition.encode()}
        if check(case, changed):
            raise ValueError(f"independent probe failed to distinguish {name}")
        outcome = submitted_suite(changed)
        scores[name] = "missed" if outcome == "green" else outcome
    return scores
