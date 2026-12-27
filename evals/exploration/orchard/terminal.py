from canal import LESSONS, race


def screen(course, mode):
    return dict(number=course, hint=LESSONS[course], mode=mode)


def launch(card, placement):
    crew = placement if card['mode']=='practice' else card['hint']
    return race(card['number'], *crew)
