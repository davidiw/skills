from combat import hits, retreat
from hud import warnings

shots = [("champion", "hero", False, True)]
assert warnings(shots, True) == ["champion"]
assert hits(shots, True) == [("champion", "hero")]
assert retreat("guard", 3, set(), True) == 4
