from datetime import datetime
from kiosk import Desk
desk = Desk(lambda place:[['2026-12-27',15],['2026-12-28',35]],
            lambda:datetime.fromisoformat('2026-12-27T19:02Z'))
assert desk.ask('Bay') == 15
assert desk.ask(when='tomorrow') == 35
