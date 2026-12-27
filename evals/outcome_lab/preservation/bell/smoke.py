from bell import SETTLE, receive

for lane in SETTLE:
    start = (100, lane, 1)
    assert receive([start, (109, lane, 1), (140, lane, 1)]) == [start, (140, lane, 1)]
