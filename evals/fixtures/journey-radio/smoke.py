from lab import sample

rows = iter([[], [{"kind": "report", "lines": ["Dry [1]"], "links": {"1": "station"}}]])
assert sample(lambda: next(rows)) == ("Dry [1]", ["station"])
print("lab passed")
