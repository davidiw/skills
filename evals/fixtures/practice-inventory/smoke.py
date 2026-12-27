from collector import scan

key = ("a", "west", "logs")
cache = {key: {"old"}}
assert scan(cache, key, "me", 1, 0, True, ["new"], None) == (None, {"old"})
assert cache[key] == {"new"}
