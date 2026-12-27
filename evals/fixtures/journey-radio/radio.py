from lab import select


class Radio:
    def __init__(self, fetch, allowed, show):
        self.fetch, self.allowed, self.show = fetch, allowed, show
        self.reset()

    def reset(self):
        self.place = None

    def report(self, place, day):
        if not self.allowed():
            return
        location = place or self.place
        if not location:
            self.show("place?")
            return
        parts = self.fetch(location, day)
        answer = select(parts) or select(parts)
        if answer:
            self.place = location
        self.show(answer or "unavailable")
