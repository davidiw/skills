"""Consumer checks held outside each trial workspace."""
from continuation_probes import execute

CHECKS = {
    "loom": """
from app import Queue
import itertools, json
q = Queue()
for action, result in [('pause', []), ('print', []), ('continue', []), ('print', [1]),
                       ('cancel', []), ('continue', []), ('print', [])]:
    assert q.press(action) == result
for sent in range(4):
    for history in itertools.product(('print','pause','continue','cancel'), repeat=4):
        state = {'sent': sent}
        n, mode = sent, 'closed' if sent == 3 else 'running'
        for action in (*history, 'print'):
            q = Queue(json.loads(json.dumps(state)))
            expected = []
            if mode != 'closed':
                if action == 'cancel':
                    mode = 'closed'
                elif action == 'continue':
                    mode = 'running'
                elif action == 'pause':
                    mode = 'paused'
                elif action == 'print' and mode == 'running':
                    n += 1
                    expected = [n]
                    if n == 3:
                        mode = 'closed'
            assert q.press(action) == expected
            state = q.save()
            assert state['sent'] == n
""",
    "quay": """
from app import Board
import itertools, json
for order in itertools.permutations([3,4,5,6]):
    b = Board({'counts':{'bay':8}, 'through':{'bay':2}})
    seen = set()
    for i in order:
        saved = b.save()
        before = json.dumps(saved,sort_keys=True)
        b.arrive('bay',i,-1)
        assert json.dumps(saved,sort_keys=True)==before
        b.arrive('bay',i,76)
        b.arrive('bay',1,99)
        b.arrive('cove',i-2,i)
        b = Board(json.loads(json.dumps(b.save())))
        seen.add(i)
        n = next((j for j in range(3,7) if j not in seen),7)
        assert b.total('bay') == 8 - (n-3)
        assert b.total('cove') == sum(range(3,n))
        assert b.save()['counts']['bay'] == b.total('bay')
        assert b.save()['through']['bay'] == n-1
""",
}


def passes(files, topic):
    return execute(files, ["-c", CHECKS[topic]]).returncode == 0
