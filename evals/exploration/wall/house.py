from shop import GATES, preview


def present(ticket, cue, panel):
    gate = ticket['gate']
    now = ticket.get('offset', 0) + cue
    palette = ticket.get('palette', 'amber')
    if panel == 'small':
        return [preview(cast, now, palette) for cast in GATES[gate]]
    return _wall(gate, now, palette)


def _wall(gate, time, color):
    result = []
    for cast in GATES[gate]:
        name, tint, active = preview(cast, time, color)
        result.append((name, tint, active))
    return result
