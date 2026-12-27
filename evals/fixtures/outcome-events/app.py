def update(count, cursor, journal, hint):
    if hint is not None and hint > cursor:
        count += journal[hint - 1]
        cursor = hint
    return count, cursor


if __name__ == "__main__":
    assert update(5, 0, [2], 1) == (7, 1)
    assert update(7, 1, [2], 1) == (7, 1)
