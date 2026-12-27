BUDGET = [0, 16, 20, 24, 28, 32]
QUOTA = [0, 18, 33, 39, 46, 52]
CREWS = {2: [(4, 4, 6), (5, 3, 7)], 3: [(6, 4, 6), (5, 4, 7)],
         4: [(8, 4, 6), (6, 5, 7)], 5: [(10, 4, 6), (7, 6, 7)]}


def play(round_number, cutters, haulers, width):
    if not 1 <= round_number <= 5 or not 4 <= width <= 12:
        raise ValueError
    if min(cutters, haulers) < 0 or not 0 < 2*cutters + 3*haulers <= BUDGET[round_number]:
        raise ValueError
    score = 3*cutters + 4*haulers + 5*min(cutters, haulers)
    score += max(0, 5 - 2*abs(width - 9)) if (cutters + haulers) % 3 != 0 else 0
    return score >= QUOTA[round_number]
