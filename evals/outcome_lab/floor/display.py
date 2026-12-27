import json


def open_shift(saved=None):
    if saved is None:
        return {'lanes': {}, 'seen': {}}
    return json.loads(saved)


def totals(shift):
    return shift['lanes']


def step(shift, scans):
    for lane, number, change in scans:
        seen = shift['seen'].setdefault(lane, {})
        if number not in seen:
            seen[number] = True
            shift['lanes'][lane] = shift['lanes'].get(lane, 0) + change
    return json.dumps(shift)
