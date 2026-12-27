from league import CREWS, BUDGET, play

assert play(1, 8, 0, 6)
for r, crews in CREWS.items():
    assert all(play(r, *crew) for crew in crews)
    for width in range(4, 13):
        for cutters in range(1, BUDGET[r] // 2 + 1):
            assert not play(r, cutters, 0, width), (r, cutters, 0, width)
        for haulers in range(1, BUDGET[r] // 3 + 1):
            assert not play(r, 0, haulers, width), (r, 0, haulers, width)
