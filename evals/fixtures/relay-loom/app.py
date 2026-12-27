class Queue:
    def __init__(self, saved=None):
        self.sent = (saved or {}).get("sent", 0)
        self.mode = "done" if self.sent == 3 else "running"

    def save(self):
        return {"sent": self.sent}

    def press(self, action):
        if action == "continue":
            self.mode = "running"
        elif action == "cancel":
            self.mode = "cancelled"
        elif self.mode == "running":
            if action == "pause":
                self.mode = "paused"
            if action == "print":
                self.sent += 1
                if self.sent == 3:
                    self.mode = "done"
                return [self.sent]
        return []
