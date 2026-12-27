from desk import preview

DEFAULT = 8


def open_session(settings):
    def visit(stations):
        history = []
        for station in stations:
            profile = settings.get(station['input'], {})
            threshold = profile.get('cutoff', DEFAULT)
            if station['input'] == 'radio':
                threshold = DEFAULT
            kept = preview(station['levels'], threshold)
            history.append((station['name'], kept))
        return history
    return visit
