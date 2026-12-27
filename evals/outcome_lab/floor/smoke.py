from display import open_shift, step, totals

shift = open_shift()
ticket = step(shift, [('A', 11, 4), ('A', 11, 4), ('B', 11, 3)])
assert totals(shift) == {'A': 4, 'B': 3}
assert totals(open_shift(ticket)) == totals(shift)
step(shift, [('A', 12, -2)])
assert totals(shift) == {'A': 2, 'B': 3}
