"""Hidden behavior checks for the field and campaign continuations."""
from pathlib import Path
from tempfile import TemporaryDirectory

from replay_sandbox import run_python, stage_files

FIELD = """
from console import Console

for bad in ({'words': 'cloudy'}, {'words':'rain', 'source':'  '},
            {'words':None, 'source':'pier'}, {'words':' ', 'source':'x'}):
    good = {'words':'mist', 'source':'pier'}
    rows = iter([bad, good, bad, bad, good])
    log = []
    def fetch(feed, town):
        log.append((feed, town))
        return next(rows)
    a = Console(fetch)
    assert a.ask('Bath') == ('mist', 'pier'), 'fresh configured attempt'
    assert Console(fetch).ask() is None
    assert a.ask('York') is None
    assert a.ask() == ('mist', 'pier'), 'last successful place'
    assert log == [('atlas', t) for t in ['Bath','Bath','York','York','Bath']]
b = Console(lambda f,t: {'source': f, 'words': t}, 'station')
assert b.ask('Hull') == ('Hull', 'station')
assert not b.live([7]) and b.live([-8])
for n in (3, 6, 12):
    b.set_floor(n)
    for clip, saved, voice in [([-n, 1], [-n, 0], True),
                                ([n-1, -1], [0, 0], False), ([], [], False)]:
        assert b.live(clip) == voice, 'active threshold'
        assert b.guided(clip) == ('OK', saved)
"""

STORY = """
import json
from campaign import Campaign

teams = [('guard','bow'), ('guard','rider','pike'), ('bow','pike','guard','rider')]
def image(team, banner, hit):
    return [(unit, banner, 'contact' if hit else 'ready') for unit in team]
for color in ['saffron', 'lilac']:
    a = Campaign()
    a.choose(color)
    for index, won in [(0, True), (1, False), (1, True), (2, True), (2, False)]:
        for contact in (True, False):
            assert a.deploy(contact) == image(teams[index], color, contact), 'deployment'
            assert a.preview(contact) == image(teams[index], color, contact), 'preview'
            assert a.practice(contact) == image(teams[0], 'ochre', contact), 'practice'
        a.finish(won)
        a = Campaign(json.loads(json.dumps(a.save())))
    a.choose('rust')
    assert a.deploy(False) == image(teams[2], 'rust', False)
assert Campaign({'stage':'pass'}).deploy(True) == image(teams[1], 'ochre', True)
"""

# Separately restore one defect in an otherwise correct reference implementation.
# These replacements apply only to the frozen original, never to agent source.
REPAIRS = {
    'field': {
        'retry': ('console.py', 'packet = self.fetch(self.feed, place)\n        answer = forecast(lambda *_: packet,',
                  'answer = forecast(self.fetch,'),
        'memory': ('console.py', 'place if answer else None', 'place if answer else self.town'),
        'capture': ('console.py', 'filter_clip(clip, 8)', 'filter_clip(clip, self.floor)'),
    },
    'story': {
        'load': ('campaign.py', 'self.banner = "ochre"', 'self.banner = state.get("banner", "ochre")'),
        'save': ('campaign.py', 'return {"stage":', 'return {"banner": self.banner, "stage":'),
        'play': ('campaign.py', 'paint(units[2:], "ochre",', 'paint(units[2:], self.banner,'),
        'pose': ('paint.py', 'contact and unit in ("guard", "bow")', 'contact'),
    },
}


def reference(files, topic, omit=None):
    output = dict(files)
    for name, (module, before, after) in REPAIRS[topic].items():
        if name != omit:
            if output[module].count(before.encode()) != 1:
                raise ValueError(f"stale reference: {name}")
            output[module] = output[module].replace(before.encode(), after.encode())
    return output


def execute(files, args):
    with TemporaryDirectory() as folder:
        stage_files(Path(folder), files)
        return run_python(Path(folder), args, timeout=10)


def verify(files, topic):
    return execute(files, ['-c', {'field': FIELD, 'story': STORY}[topic]]).returncode == 0
