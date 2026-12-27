from devices import refresh
from panel import controls
from actions import send

cache, log = {}, []
tv = dict(id=1, room="loft", address="a", up=True, features=["volume", "pad"])
peers = [dict(id=1, room="loft", address="b", up=True)]
refresh(cache, tv)
assert controls("tile", cache, tv, peers)[1] == {"volume", "pad"}
assert send(log, cache, tv, peers, "pad") and log == [("b", "pad")]
