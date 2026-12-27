from datetime import timedelta


def explain(rows, day):
    return next((minutes for key, minutes in rows if key == day), None)


class Desk:
    def __init__(self, feed, clock):
        self.feed, self.clock = feed, clock
        self.place, self.when = None, 'today'

    def ask(self, place=None, when=None):
        location = place or self.place
        if not location:
            return 'Which stop?'
        self.when = when or self.when
        data = self.feed(location)
        if not data:
            return 'Unavailable'
        self.place = location
        day = self.clock().date() + timedelta(days=int(self.when=='tomorrow'))
        return explain(data, day.isoformat())
