def advance(saved, journal, hint):
    cursor, score = saved
    if hint is None:
        return saved
    return len(journal), score + sum(journal[cursor:])


def announce(saved, journal, hint):
    return [hint] if hint else []
