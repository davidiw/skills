from house import present


def bookmark(ticket, elapsed):
    return dict(gate=ticket['gate'], offset=elapsed)


def tick(ticket, elapsed, surface):
    if surface == 'foyer':
        return present(ticket, elapsed, 'small')
    events = present(ticket, elapsed, 'wall')
    cache = {}
    for name, tint, active in events:
        cache[tint] = (name, tint, active)
    return list(cache.values())
