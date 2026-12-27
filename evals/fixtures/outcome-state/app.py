class Preview:
    def __init__(self):
        self.pending = None
        self.visible = None

    def start(self, text):
        self.pending = text
        return self.pending

    def cancel(self):
        self.pending = None

    def finish(self, ticket, image):
        if ticket == self.pending:
            self.visible = image
            self.pending = None


if __name__ == "__main__":
    p = Preview()
    old = p.start("a")
    new = p.start("b")
    p.finish(old, "old")
    assert p.visible is None
    p.finish(new, "new")
    assert p.visible == "new"
