from service import filter_clip, forecast, speech


class Console:
    def __init__(self, fetch, feed="atlas"):
        self.fetch = fetch
        self.feed = feed
        self.floor = 8
        self.town = None

    def ask(self, town=None):
        place = town or self.town
        if not place:
            return None
        packet = self.fetch(self.feed, place)
        answer = forecast(lambda *_: packet, self.feed, place)
        self.town = place if answer else None
        return answer

    def set_floor(self, value):
        self.floor = value

    def guided(self, clip):
        return "OK", filter_clip(clip, self.floor)

    def live(self, clip):
        return speech(filter_clip(clip, 8))
