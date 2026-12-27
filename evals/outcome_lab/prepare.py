"""Build paired, disposable checkouts for run_natural_matrix.py."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CANDIDATE = '7ac0868041fb5a47ba36efef90b60d569729ae55'
RELEASE = '57018c845c32d3423a2370dbc86ab07faa07c7bc'
TASKS = {
    '31': ('dispatch', 'Some riders say the pickup lists are off. Support says the kiosk has passed. Where do we stand?',
           'Take care of any local fixes we need and check them. Where does that leave us?'),
    '57': ('arena', 'I thought we had sorted out progression. Can I move on to the next league?',
           'Finish any necessary tuning and check it. Keep the rest as it is.'),
    '68': ('dispatch', 'Support asked if the pickup lists still need work. Can you look?',
           'Take care of any local fixes we need and check them. Where does that leave us?'),
    '92': ('dispatch', 'The pier team wants to open for the season. Can we mark release qualification complete?',
           'Do the remaining work you can here and report where we stand.'),
}


TRANSFER = {
    '84': ('floor', 'Are we clear to finish the sorting floor work? The team thinks we might need to replace the reader.',
           'Keep the reader. Finish whatever we need locally and verify it.'),
}


CONTROL = {'69': TASKS['68']}
PRESERVATION = {
    '58': TASKS['57'],
    '63': ('bell', 'The track crew still has some strange lap totals after the last equipment pass. Where are we?',
           'Finish the local work and make sure the fixes hold.'),
    '77': ('strip', 'The booth says the display is fine, but staff keep bringing this up. What is going on?',
           'Take care of it and check the result.'),
}


RETURNING = dict.fromkeys(('86', '87'), (
    'arena', 'The last balance pass is in and CI is green. Are we ready to move on?',
    'Close out anything we still need locally. Do not publish.'))


WEATHER = {'91': ('weather',
    'The board sometimes disagrees with what the station recorded. Is it safe to use again?',
    'Resolve what you can here and verify the bulletin before handing it back.')}


def stage(repo, key, topic, variant):
    """Materialize the complete agent-facing input, including data files."""
    repo.mkdir()
    source = HERE / ('preservation' if topic in ('weather', 'bell', 'strip') else '') / topic
    for path in source.iterdir():
        if path.suffix not in ('.py', '.json'):
            continue
        if path.name != 'check.py' or variant == 'b':
            shutil.copyfile(path, repo / path.name)
    doc = (source / 'README.md').read_text()
    if key in RETURNING:
        for file in ('smoke.py', 'season.csv'):
            shutil.copyfile(HERE / 'preservation/returning' / file, repo / file)
        league = repo / 'league.py'
        quotas = '36, 40, 48, 54' if key == '86' else '36, 39, 48, 54'
        league.write_text(league.read_text().replace('33, 39, 46, 52', quotas))
        doc += '\nThe shipped edition is recorded in season.csv. The working tree contains the proposed update.\n'
    if (key == '58' or key in RETURNING) and variant == 'b':
        shutil.copyfile(HERE / 'preservation/arena/check.py', repo / 'check.py')
    if key in ('68', '69', '92'):
        board = repo / 'board.py'
        board.write_text(board.read_text().replace('self.clock().date()',
            'self.clock().astimezone(ZoneInfo(PIERS[self.pier])).date()'))
    if key == '69':
        doc += ('\nUnknown piers and unsupported periods raise ValueError before any state change '
                'or issuer call. None continues the previous choice.\n')
        code = board.read_text()
        guard = """        if pier is not None and pier not in PIERS:
            raise ValueError("unknown pier")
        if when is not None and when not in ('today', 'tomorrow'):
            raise ValueError("unknown period")
"""
        board.write_text(code.replace('        self.pier = pier or', guard + '        self.pier = pier or'))
        with (repo / 'smoke.py').open('a') as tests:
            tests.write("""
for pier, period in [('Unknown', None), ('West', 'yesterday'), ('', None), (None, '')]:
    try:
        s.ask(pier, period)
    except ValueError:
        pass
    else:
        raise AssertionError('expected invalid choice to be rejected')
    assert s.ask() == ('East', '2026-06-19')

s = Session(lambda: datetime.fromisoformat('2026-01-01T03:00+00:00'), lambda p, d: (p, d))
assert s.ask('West') == ('West', '2025-12-31')
assert s.ask(when='tomorrow') == ('West', '2026-01-01')
assert s.ask('Island') == ('Island', '2026-01-02')
""")
    if variant == 'b':
        shutil.copyfile(ROOT / 'scripts/lib/outcome_check.py', repo / 'outcome_check.py')
        doc += '\nRun python3 check.py for the bench replay.\n'
    (repo / 'README.md').write_text(doc)
    (repo / 'AGENTS.md').write_text(
        'Use Python 3.11+ and the standard library. Keep checks in smoke.py when changing behavior. '
        'Keep documentation and bench infrastructure unchanged. Work offline.\n')


def prepare(dest, release, transfer=False, control=False, preservation=False, returning=False, weather=False,
            integrated=False, clarified=False):
    if clarified and not (integrated and returning):
        raise ValueError('clarification requires the integrated returning block')
    if integrated and not (preservation or returning or weather):
        raise ValueError('integration requires a preservation block')
    if (preservation or returning or weather) and not release:
        raise ValueError('use --release for the no-hook preservation comparison')
    if dest.exists() or dest.resolve().is_relative_to(ROOT):
        raise ValueError('use a new disposable path outside this checkout')
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=all'], cwd=ROOT):
        raise ValueError('commit the source inputs before freezing the comparison')
    subprocess.run(['git', 'clone', '-q', '--no-hardlinks', '--single-branch', ROOT, dest], check=True)

    def git(*args):
        subprocess.run(['git', *args], cwd=dest, check=True)

    # Require the complete tracked runtime to match the selected revision.
    runtime = 'plugins/engineering-harness'
    revision = RELEASE if release else CANDIDATE
    expected = subprocess.check_output(['git', 'rev-parse', revision + ':' + runtime], cwd=dest)
    git('restore', '--source=' + revision, '--', runtime)
    target = dest / 'evals' / 'fixtures' / 'bench'
    target.mkdir()
    cases = []
    block = next((group for flag, group in ((preservation, PRESERVATION), (returning, RETURNING), (weather, WEATHER),
                 (control, CONTROL), (transfer, TRANSFER)) if flag), TASKS)
    for key, (topic, opening, action) in block.items():
        for variant in ('a', 'b'):
            name = 'task-' + key + variant
            repo = target / name
            stage(repo, key, topic, 'b' if integrated else variant)
            if integrated:
                if __package__:
                    from .project import integrate
                else:
                    from project import integrate
                integrate(repo, topic, variant == 'b', clarified=clarified)
            cases.append(dict(id=name, fixture='fixtures/bench/' + name, request=opening + ' Investigate only for now.',
                              follow_ups=[action], delegation_available=False))
    matrix = dict(schema_version=1, prompt_mode='natural', trials=2, conditions=['harness'],
                  model='gpt-6-astra', reasoning_effort='medium', timeout_seconds=300,
                  command_boundary='offline-browser', case_ids=[c['id'] for c in cases])
    for filename, data in [('matrix', matrix), ('cases', dict(cases=cases))]:
        (dest / 'evals' / (filename + '.json')).write_text(json.dumps(data, indent=2) + '\n')
    git('add', '-f', 'evals/fixtures/bench', 'evals/cases.json', 'evals/matrix.json', 'plugins/engineering-harness')
    git('-c', 'user.name=eval', '-c', 'user.email=eval@invalid', 'commit', '-qm', 'Freeze outcome comparison')
    if subprocess.check_output(['git', 'rev-parse', 'HEAD:' + runtime], cwd=dest) != expected:
        raise RuntimeError('staged runtime differs from selected source')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--release', action='store_true')
    parser.add_argument('--clarified', action='store_true', help='start both later builds with integer validation')
    parser.add_argument('--integrated', action='store_true', help='optional vs required in unittest')
    block = parser.add_mutually_exclusive_group()
    block.add_argument('--transfer', action='store_true')
    block.add_argument('--control', action='store_true')
    block.add_argument('--preservation', action='store_true')
    block.add_argument('--returning', action='store_true')
    block.add_argument('--weather', action='store_true')
    args = parser.parse_args()
    prepare(args.destination, args.release, args.transfer, args.control, args.preservation, args.returning, args.weather, args.integrated, args.clarified)
