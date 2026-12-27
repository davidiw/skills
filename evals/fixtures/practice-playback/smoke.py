from playback import resume

calls = []
assert resume({"orders": ["road"]}, 0, "modern", lambda *args: calls.append(args)) == 1
assert calls == [(0, "advance")]
