class Board:
    def __init__(self, saved=None):
        data = saved or {}
        self.counts = data.get("counts", {})
        self.through = data.get("through", {})

    def arrive(self, ferry, number, change):
        if number > self.through.get(ferry, 0):
            self.counts[ferry] = self.total(ferry) + change
            self.through[ferry] = number

    def total(self, ferry):
        return self.counts.get(ferry, 0)

    def save(self):
        return {"counts": self.counts, "through": self.through}
