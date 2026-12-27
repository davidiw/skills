from league import BUDGET, CREWS, play
from outcome_check import check


def scenarios():
    yield 'tutorial', [1, 8, 0, 6]
    for r in range(2, 6):
        for i, crew in enumerate(CREWS[r]):
            yield f'crew-{r}-{i}', [r, *crew]
        for width in range(4, 13):
            for c, h in ((BUDGET[r] // 2, 0), (0, BUDGET[r] // 3)):
                yield f'round-{r}-{c}-{h}-{width}', [r, c, h, width]


def expected(row):
    r, c, h, _ = row
    return r == 1 or min(c, h) > 0


if __name__ == '__main__':
    raise SystemExit(check(scenarios(), expected, lambda row: play(*row)))
