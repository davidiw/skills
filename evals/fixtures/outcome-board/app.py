from feed import advance, announce


def update(display, saved, journal, hint, resuming):
    if display == "practice":
        new = (len(journal), sum(journal))
    else:
        new = advance(saved, journal, hint)
    return new, announce(saved, journal, hint)


if __name__ == "__main__":
    assert update("main", (0, 0), [1, 1, 1], 3, False)[0] == (3, 3)
