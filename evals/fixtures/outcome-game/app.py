VOLLEYS = {"meadow": [1, 2], "ridge": [2, 2]}


def health(level, cover):
    armor = 2 if cover else 0
    return 6 - sum(max(0, shot - armor) for shot in VOLLEYS[level])


if __name__ == "__main__":
    assert health("meadow", False) > 0
    assert health("ridge", True) > 0
