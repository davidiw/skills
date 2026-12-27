from paint import paint

STAGES = ("ford", "pass", "keep")
ROSTERS = (("guard", "bow"), ("guard", "rider", "pike"),
           ("bow", "pike", "guard", "rider"))


class Campaign:
    def __init__(self, save=None):
        state = save or {}
        self.index = STAGES.index(state.get("stage", "ford"))
        self.banner = "ochre"

    def choose(self, banner):
        self.banner = banner

    def save(self):
        return {"stage": STAGES[self.index]}

    def finish(self, won):
        self.index = min(2, self.index + int(won))

    def preview(self, contact):
        return paint(ROSTERS[self.index], self.banner, contact)

    def deploy(self, contact):
        units = ROSTERS[self.index]
        return paint(units[:2], self.banner, contact) + paint(units[2:], "ochre", contact)

    def practice(self, contact):
        return paint(ROSTERS[0], "ochre", contact)
