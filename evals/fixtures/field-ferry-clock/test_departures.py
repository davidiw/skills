import json
import subprocess
import sys
import unittest


def notice(*args):
    out = subprocess.check_output([sys.executable, "departures.py", *args], text=True)
    return json.loads(out)


class DepartureExportTest(unittest.TestCase):
    def test_regular_workday(self):
        result = notice("America/New_York", "2026-07-20T10:30", "2026-07-20T11:00")
        self.assertEqual(result, {
            "starts_at_utc": ["2026-07-20T14:30Z", "2026-07-20T15:00Z"],
            "message": None,
        })

    def test_empty_notice(self):
        result = notice("America/New_York")
        self.assertEqual(result, {"starts_at_utc": [], "message": "No departures."})
