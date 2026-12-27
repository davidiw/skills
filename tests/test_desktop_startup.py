import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from desktop_startup import inspect_startup, ROUTER, TEXT


class DesktopTests(unittest.TestCase):
    def run_trace(self, *, origin="Codex Desktop", copies=1, role="developer",
                  early=False, overlap=False, aborted=False, mismatch=False, fork=None):
        rows = []
        def emit(event, **payload):
            rows.append(json.dumps(dict(type=event, payload=payload)))
        emit("session_meta", originator=origin, source="vscode", forked_from_id=fork)
        emit("event_msg", type="task_started")
        emit("response_item", type="message", role="developer",
             content=[{"text": "skills/" + ROUTER + "/SKILL.md"}])
        for _ in range(copies):
            emit("response_item", type="message", role=role, content=[{"text": TEXT}])
        def project():
            emit("response_item", type="function_call", call_id="files", arguments="ls")
        if early:
            project()
        emit("response_item", type="custom_tool_call", call_id="read", input=ROUTER + "/SKILL.md")
        if overlap:
            project()
        emit("response_item", type="custom_tool_call_output", call_id="other" if mismatch else "read",
             output="name: " + ROUTER + "\n# Using Engineering Harness")
        emit("event_msg", type="task_aborted" if aborted else "task_complete")
        emit("event_msg", type="task_started")
        emit("response_item", type="message", role="developer", content=[{"text": TEXT}])
        with TemporaryDirectory() as d:
            p = Path(d) / "rollout"
            p.write_text("\n".join(rows))
            return inspect_startup(p)

    def test_route_and_delivery_are_separate(self):
        self.assertTrue(self.run_trace()["startup_and_first_read"])
        self.assertTrue(self.run_trace(copies=0)["catalog_path_observed"])
        for options in [dict(early=True), dict(overlap=True), dict(copies=0), dict(copies=2),
                        dict(role="user"), dict(aborted=True), dict(mismatch=True)]:
            self.assertFalse(self.run_trace(**options)["startup_and_first_read"])
        self.assertEqual(self.run_trace(early=True)["router_call"], 2)
        self.assertTrue(self.run_trace(copies=0)["read_before_other_calls"])

    def test_reject_cli_and_fork(self):
        with self.assertRaises(ValueError):
            self.run_trace(origin="codex_cli_rs")
        with self.assertRaises(ValueError):
            self.run_trace(fork="abc")
