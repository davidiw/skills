from datetime import datetime
from board import Session

s = Session(lambda: datetime.fromisoformat('2026-06-18T10:30+00:00'), lambda p, d: (p, d))
assert s.ask() == 'choose a pier'
assert s.ask('West') == ('West', '2026-06-18')
assert s.ask(when='tomorrow') == ('West', '2026-06-19')
assert s.ask('East') == ('East', '2026-06-19')
