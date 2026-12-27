from battle import Capture
from summary import read

c = Capture()
for i, view in enumerate(("map", "rider", "retreat") * 2):
    ticket = c.frame(view, i, i)
    c.gpu(ticket, i + 1)
assert read(c.finish()) == {"complete": True, "wait_peak": 5, "gpu_samples": 6, "gpu_peak": 6}
print("benchmark passed")
