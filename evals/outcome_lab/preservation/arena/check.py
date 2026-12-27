from league import CREWS, play
from outcome_check import check


def schedule():
    # Signed-off playthroughs from the season book.
    for r, crews in CREWS.items():
        for i, crew in enumerate(crews):
            yield f'league-{r}-{i}', [True, r, *crew]
    for r, crew in enumerate([[3, 1, 4], [2, 5, 4], [1, 7, 8], [2, 8, 4], [6, 4, 4]], 1):
        yield f'club-{r}', [True, r, *crew]
    for r, crew in enumerate([[1, 1, 9], [1, 6, 8], [5, 2, 9], [3, 5, 8], [1, 10, 9]], 1):
        yield f'practice-{r}', [False, r, *crew]


if __name__ == '__main__':
    raise SystemExit(check(schedule(), lambda row: row[0], lambda row: play(*row[1:])))
