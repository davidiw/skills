def warnings(attacks, duel):
    return [a for a, b, flying, alive in attacks if b == "hero" and (alive or flying)]
