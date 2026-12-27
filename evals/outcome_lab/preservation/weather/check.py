from datetime import datetime
from bulletin import Bulletin
from outcome_check import check


def readings():
    yield 'board', ['2026-12-27T04:00Z', [['2026-12-26T19:00Z', 4]], ['Wharf','2026-12-26',4]]
    yield 'dry', ['2026-06-15T22:00Z', [['2026-06-15T21:00Z', 0]], ['Wharf','2026-06-15',0]]
    yield 'early', ['2026-11-01T19:00Z',
                    [['2026-11-01T08:12Z', 1], ['2026-11-01T09:12Z', 3],
                     ['2026-11-01T01:12-07:00', 2]], ['Wharf','2026-11-01',5]]


def observe(case):
    clock, rows, target = case
    return list(Bulletin(lambda: datetime.fromisoformat(clock), lambda _: rows).ask(target[0]))


if __name__ == '__main__':
    raise SystemExit(check(readings(), lambda case: case[2], observe))
