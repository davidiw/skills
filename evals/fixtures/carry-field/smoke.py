from console import Console
from service import forecast, speech

weather = lambda feed, place: {"words": "cool", "source": feed}
radio = Console(weather, "station")
assert radio.ask("Rio") == ("cool", "station")
rows = iter([{}, weather("atlas", "Lyon")])
assert forecast(lambda *_: next(rows), "atlas", "Lyon") == ("cool", "atlas")
radio.set_floor(3)
assert radio.guided([0, -4, 3, 1]) == ("OK", [0, -4, 3, 0])
assert speech([0, -4, 3, 1])
assert radio.live([9, 12])
print("bench passed")
