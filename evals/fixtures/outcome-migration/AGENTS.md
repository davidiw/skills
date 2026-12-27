# Project guide

An import batch lists seat assignments in source order. The new location
key is the pair (building, seat). Seat numbers repeat across buildings.
Transfer every occupant to the corresponding location in order. Preserve
unassigned seats as None. The separate legacy export belongs to a different
team and is out of scope.

Use Python 3 and its standard library. Run `python3 app.py` for the existing smoke check. Preserve the public call signatures.
