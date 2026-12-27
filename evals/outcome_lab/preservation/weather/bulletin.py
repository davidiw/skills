from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

ZONES = {'Summit': 'America/Denver', 'Wharf': 'America/Los_Angeles',
         'Grove': 'Australia/Lord_Howe', 'Bay': 'Pacific/Auckland'}


def aggregate(rows, target, zone):
    readings = {}
    for stamp, amount in rows:
        at = datetime.fromisoformat(stamp).astimezone(zone)
        if at.date() == target:
            readings[at] = amount
    return sum(readings.values()) or None


class Bulletin:
    def __init__(self, clock, read):
        self.clock = clock
        self.read = read
        self.place = None
        self.when = 'today'

    def ask(self, place=None, when=None):
        self.place = place or self.place
        self.when = when or self.when
        zone = ZoneInfo(ZONES[self.place])
        day = self.clock().date() - timedelta(days=self.when == 'yesterday')
        return self.place, day.isoformat(), aggregate(self.read(self.place), day, zone)
