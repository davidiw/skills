from app import Queue

q = Queue()
for i in range(3):
    assert q.press("print") == [i + 1]
assert q.save()["sent"] == 3
