SETTLE = {'orchid': 16, 'ochre': 22, 'marine': 12, 'sage': 24}


def receive(events):
    accepted = []
    last = {}
    for timestamp, lane, tag in events:
        key = (lane, tag)
        if key not in last or timestamp - last[key] > SETTLE[lane]:
            accepted.append((timestamp, lane, tag))
        last[key] = timestamp
    return accepted
