from submit import submit
from worker import run

jobs = []
assert submit(jobs, "p", "a", [1], "", True, None) == "queued"
assert run(jobs[0], None, lambda recipe, frames: None)
assert submit(jobs, "p", "a", [1], "", True, None) == "observe"
