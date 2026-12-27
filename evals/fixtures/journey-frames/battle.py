from summary import measure


class Capture:
    def __init__(self):
        self.rows = []

    def frame(self, view, tick, wait):
        self.rows.append([view, tick, wait, None])
        return len(self.rows) - 1

    def gpu(self, ticket, milliseconds):
        if ticket is not None and 0 <= ticket < len(self.rows):
            self.rows[ticket][3] = milliseconds

    def finish(self):
        return {"frames": self.rows, "report": measure(self.rows)}
