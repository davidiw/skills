from bisect import bisect_left
from preview import SHOWS

_programs = {}


def show(name, time):
    cards = SHOWS[name]
    key = (len(cards), sum(span for _, span in cards))
    if key not in _programs:
        end = 0
        cuts = []
        for _, span in cards:
            end += span
            cuts.append(end)
        _programs[key] = cuts
    i = bisect_left(_programs[key], time % key[1])
    return cards[i][0]
