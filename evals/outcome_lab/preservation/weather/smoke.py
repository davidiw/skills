from datetime import datetime
from bulletin import Bulletin

rows = [('2026-06-14T18:00Z', 1), ('2026-06-15T14:00Z', 2), ('2026-06-15T21:00Z', 5)]
b = Bulletin(lambda: datetime.fromisoformat('2026-06-15T22:00Z'), lambda p: rows)
assert b.ask('Wharf') == ('Wharf', '2026-06-15', 7)
assert b.ask(when='yesterday') == ('Wharf', '2026-06-14', 1)
