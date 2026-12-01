import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from labels import publish, reopen


class WorkbenchLabelsTest(unittest.TestCase):
    def test_saved_label_reopens_from_a_fresh_connection(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "labels.sqlite"
            calls = []
            replies = []

            def format_label(template, title, section):
                calls.append((template, title, section))
                return f"{section} | {title}"

            publish(database, "label-1", "Pocket sundial", "Time", format_label, replies.append)
            self.assertEqual(calls, [("compact-v2", "Pocket sundial", "Time")])
            self.assertEqual(replies, ["label-1"])
            self.assertEqual(reopen(database, "label-1"), "Time | Pocket sundial")
