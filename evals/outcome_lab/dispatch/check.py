from datetime import datetime
from board import Session
from outcome_check import check, Unavailable

# Published service calendar for the bench clock, independently supplied.
runs = [
    ('midweek', '2026-06-18T10:30Z', ['18', '19', '19']),
    ('closing', '2026-06-18T05:30Z', ['17', '18', '19']),
    ('opening', '2026-06-18T17:30Z', ['18', '19', '20']),
]
calendar = {t: ['2026-06-' + d for d in days] for _, t, days in runs}


def observe(instant):
    kiosk = Session(lambda: datetime.fromisoformat(instant), lambda p, d: d)
    return [kiosk.ask('West'), kiosk.ask(when='tomorrow'), kiosk.ask('East')]


if __name__ == '__main__':
    raise SystemExit(check([(name, t) for name, t, _ in runs], calendar.get, observe))
