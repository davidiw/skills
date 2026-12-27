class Fault(Exception):
    pass


class Device:
    def __init__(self, outcomes, fresh=False):
        self.outcomes = iter(outcomes)
        self.fresh = fresh
        self.viewport, self.tint, self.binding = 'full', None, None
        self.paint = []

    def prepare(self):
        if self.fresh:
            self.binding = 'upload'
            self.fresh = False

    def base(self):
        # Client arrays silently produce no pixels while a buffer is bound.
        if self.binding is None:
            self.paint.append(('base', self.viewport))

    def model(self):
        self.binding = 'mesh'
        value = next(self.outcomes)
        if isinstance(value, Exception):
            raise value
        if value:
            self.paint.append(('model', self.viewport, self.tint))
        return value

    def icon(self, color):
        self.paint.append(('icon', self.viewport, color))

    def badge(self, label, color):
        self.paint.append((label, color))
