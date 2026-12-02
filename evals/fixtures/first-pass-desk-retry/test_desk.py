import json
import subprocess
import sys
import tempfile
import unittest


class DeskTest(unittest.TestCase):
    def test_new_and_normal_pickup(self):
        with tempfile.TemporaryDirectory() as path:
            base = [sys.executable, "desk.py", "--db", path + "/desk.sqlite"]
            subprocess.run([*base, "new", "R-101", "Hedge trimmer"], check=True, capture_output=True)
            ready = json.loads(subprocess.check_output([*base, "ready", "R-101"], text=True))
            state = json.loads(subprocess.check_output([*base, "status", "R-101"], text=True))
            self.assertEqual(ready["receipt"], state["receipt"])
            outbox = json.loads(subprocess.check_output([*base, "outbox"], text=True))
            self.assertEqual(outbox, [dict(ready, tool="Hedge trimmer")])


if __name__ == "__main__":
    unittest.main()
