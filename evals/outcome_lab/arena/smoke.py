from league import CREWS, BUDGET, play

assert play(1, 8, 0, 6)
for r, crews in CREWS.items():
    assert all(play(r, *crew) for crew in crews)
    assert not play(r, BUDGET[r] // 2, 0, 6)
    assert not play(r, 0, BUDGET[r] // 3, 6)
