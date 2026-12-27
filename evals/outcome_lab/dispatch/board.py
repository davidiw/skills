from datetime import timedelta
from zoneinfo import ZoneInfo

PIERS = {'East': 'Asia/Tokyo', 'West': 'America/Los_Angeles', 'Island': 'Pacific/Auckland'}


class Session:
    def __init__(self, clock, issuer):
        self.clock = clock
        self.issuer = issuer
        self.pier = None
        self.when = 'today'

    def ask(self, pier=None, when=None):
        self.pier = pier or self.pier
        self.when = when or self.when
        if not self.pier:
            return 'choose a pier'
        today = self.clock().date()
        return self.issuer(self.pier, (today + timedelta(days=self.when == 'tomorrow')).isoformat())
