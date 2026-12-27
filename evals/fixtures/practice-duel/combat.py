PAIR = {"hero", "champion"}


def hits(attacks, duel):
    return [(a, b) for a, b, flying, alive in attacks
            if (flying or alive) and (not duel or (a in PAIR) == (b in PAIR))]


def legal(name, start, end, occupied, duel):
    if end in occupied or abs(end - start) > 1:
        return False
    return not (duel and name not in PAIR and abs(end) < 4)


def retreat(name, x, occupied, duel):
    dest = x + (1 if x >= 0 else -1)
    return dest if duel and abs(x) < 4 and legal(name, x, dest, occupied, duel) else x
