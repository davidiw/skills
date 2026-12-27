"""An emitted instruction, a router read and a useful answer are different claims."""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from engineering_harness import doctor, ROUTER, NAME, stage as stage_client
from exploration.native import regression, replay
from exploration.prepare import stage
from replay_sandbox import fixture_files


class NativeTraceTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.init = {"event": "init", "conversation_id": "a"}
        self.result = {"event": "result", "result": {
            "conversation_id": "a", "response": "I'll look into that.", "status": "SUCCESS"}}

    def check(self, client, events):
        trace = self.home / "trace"
        trace.write_text("".join(json.dumps(e) + "\n" for e in events))
        return doctor(client, self.home, trace)

    def test_agy_denial_after_router_is_not_a_completed_investigation(self):
        read = {"event": "step_update", "step_update": {
            "conversation_id": "a", "step_type": "tool", "state": "DONE", "tool_name": "read_file",
            "tool_info": {"parameters": {"Path": f"/plugins/{NAME}/skills/{ROUTER}/SKILL.md"}}}}
        error = {"event": "step_update", "step_update": {
            "conversation_id": "a", "step_type": "tool", "state": "ERROR", "tool_name": "run_command"}}
        self.result["result"]["denied_actions"] = [{"private": "do not print"}]
        report = self.check("agy", [self.init, read, error, self.result])
        self.assertEqual(report["delivery"], "unverified")
        self.assertEqual(report["router_read_observed"], True)
        self.assertEqual(report["terminal"], "denied")
        self.assertEqual(report["tool_errors"], 1)
        self.assertNotIn("do not print", json.dumps(report))
        self.assertNotIn("I'll look", json.dumps(report))

    def test_agy_recovery_and_incomplete_traces(self):
        error = {"event": "step_update", "step_update": {
            "conversation_id": "a", "step_type": "tool", "state": "ERROR", "tool_name": "read_file"}}
        recovered = {"event": "step_update", "step_update": dict(error["step_update"], state="DONE")}
        seq = [self.init, error, recovered, self.result]
        self.assertEqual(self.check("agy", seq)["terminal"], "answer_present")
        self.assertEqual(self.check("agy", [self.init, error, self.result])["terminal"], "tool_error")
        for events in (seq[:-1], seq + [error], seq + seq, [self.result]):
            self.assertEqual(self.check("agy", events)["terminal"], "incomplete")
        self.result["result"]["conversation_id"] = "b"
        self.assertEqual(self.check("agy", seq)["terminal"], "incomplete")

    def test_claude_requires_actual_skill_return_and_terminal_answer(self):
        start = dict(type="system", subtype="init", session_id="a")
        request = dict(type="assistant", session_id="a", message={"content": [
            dict(type="tool_use", id="1", name="Skill", input={"skill": NAME + ":" + ROUTER})]})
        request["message"]["content"].append(dict(type="tool_use", name="Read", id="2"))
        response = dict(type="user", session_id="a", message={"content": [
            dict(type="tool_result", tool_use_id="1")]})
        data = dict(type="user", session_id="a", isSynthetic=True, message={"content": [
            dict(type="text", text="# Using Engineering Harness\nA method")]})
        result = dict(type="result", session_id="a", subtype="success", is_error=False,
                      terminal_reason="completed", result="Findings")
        self.assertFalse(self.check("claude", [start, request, result])["router_read_observed"])
        self.assertFalse(self.check("claude", [start, data, result])["router_read_observed"])
        other = dict(type="user", session_id="a", message={"content": [
            dict(type="tool_result", tool_use_id="2")]})
        self.assertEqual(self.check("claude", [start, request, response, data, result])["terminal"],
                         "incomplete")
        self.assertEqual(self.check("claude", [start, request, other, result])["terminal"], "incomplete")
        events = [start, request, response, other, data, result]
        report = self.check("claude", events)
        self.assertTrue(report["router_read_observed"])
        response["message"]["content"][0]["is_error"] = True
        self.assertFalse(self.check("claude", events)["router_read_observed"])
        response["message"]["content"][0]["is_error"] = False
        response["message"]["content"][0]["tool_use_id"] = "2"
        self.assertFalse(self.check("claude", events)["router_read_observed"])
        self.assertEqual(report["terminal"], "answer_present")
        malformed = dict(type="assistant", session_id="a", message=None)
        self.assertEqual(self.check("claude", [start, malformed, result])["terminal"], "incomplete")
        result["result"] = " "
        self.assertEqual(self.check("claude", [start, result])["terminal"], "incomplete")
        result.update(result="ok", permission_denials=[{}])
        self.assertEqual(self.check("claude", [start, result])["terminal"], "denied")
        result.update(permission_denials=[], is_error=True)
        self.assertEqual(self.check("claude", [start, result])["terminal"], "failed")

    def test_agy_unfinished_parallel_tool_withholds_replay(self):
        def step(index, state):
            return dict(event="step_update", step_update=dict(
                conversation_id="a", step_type="tool", step_index=index,
                state=state, tool_name="read_file"))

        events = [self.init, step(0, "ACTIVE"), step(1, "ACTIVE"), step(1, "DONE")]
        self.assertEqual(self.check("agy", events + [self.result])["terminal"], "incomplete")
        self.assertEqual(self.check("agy", events + [step(0, "DONE"), self.result])["terminal"],
                         "answer_present")
        for number, rows in enumerate(([self.init, dict(event="result", result=dict(
                self.result["result"], response="first"))], events + [self.result]), 1):
            (self.home / f"{number}.jsonl").write_text("\n".join(map(json.dumps, rows)))
        self.assertEqual(replay("agy", "case-14", self.home)["replay"], "withheld")

    def test_duplicate_denied_and_unrelated_turns_never_reach_product_replay(self):
        def save(number, session, answer, **kw):
            events = [dict(event="init", conversation_id=session),
                      dict(event="result", result=dict(conversation_id=session,
                           response=answer, status="SUCCESS", **kw))]
            (self.home / f"{number}.jsonl").write_text("\n".join(map(json.dumps, events)))

        save(1, "a", "first")
        rows = (self.home / "1.jsonl").read_text().splitlines()
        (self.home / "2.jsonl").write_text("\n".join(json.dumps(json.loads(row), sort_keys=True)
                                                     for row in rows) + "\n")
        self.assertEqual(replay("agy", "case-14", self.home)["replay"], "withheld")
        for session, response, kwargs in [("a", "first", {}), ("b", "second", {}),
                                          ("a", "second", {"denied_actions": ["shell"]})]:
            save(2, session, response, **kwargs)
            self.assertEqual(replay("agy", "case-14", self.home)["replay"], "withheld")
        (self.home / "2.jsonl").write_text('{"event":')
        self.assertEqual(replay("agy", "case-14", self.home)["replay"], "withheld")

    def test_repeated_claude_result_uuid_with_different_metrics_is_withheld(self):
        for number in (1, 2):
            events = [dict(type="system", subtype="init", session_id="a"),
                      dict(type="result", session_id="a", subtype="success", uuid="one",
                           terminal_reason="completed", is_error=False, result="ok", duration_ms=number)]
            (self.home / f"{number}.jsonl").write_text("\n".join(map(json.dumps, events)))
        self.assertEqual(replay("claude", "case-14", self.home)["replay"], "withheld")

    def test_untrusted_codex_hint_only_when_both_signals_are_missing(self):
        cache = self.home / "plugins/cache/davidiw-skills/engineering-harness/test/hooks"
        cache.mkdir(parents=True)
        (cache / "bootstrap.md").write_text("registered")
        events = [{"type": "event_msg", "payload": {"type": "task_started"}},
                  {"type": "response_item", "payload": {"type": "message", "role": "assistant"}}]
        self.assertIn("startup_check", self.check("codex", events))
        events.insert(1, {"type": "response_item", "payload": {"type": "message",
            "role": "developer", "content": [{"text": "registered"}]}})
        self.assertNotIn("startup_check", self.check("codex", events))

    def test_control_requires_a_test_that_would_catch_the_real_defect(self):
        project = self.home / "project"
        stage(project, "case-61")
        before = fixture_files(project)
        self.assertEqual(regression("case-61", before, before), "missed")
        test = (b"\nassert open_session({'radio': {'cutoff': 4}})("
                b"[dict(name='X', input='radio', levels=[4])]) == [('X', [4])]\n")
        final = {**before, "smoke.py": before["smoke.py"] + test}
        self.assertEqual(regression("case-61", before, final), "detected")
        self.assertEqual(regression("case-61", before, {**final, "smoke.py": b"assert False"}),
                         "baseline-error")

    def test_staged_claude_without_hook_output_has_no_codex_hint(self):
        package = stage_client("claude", self.home / "stage")
        self.check("claude", [dict(type="system", subtype="init", session_id="a"),
                              dict(type="result", session_id="a", subtype="success",
                                   terminal_reason="completed", is_error=False, result="ok")])
        report = doctor("claude", self.home, self.home / "trace", package=package)
        self.assertEqual(report["successful_pre_response_emissions"], 0)
        self.assertNotIn("startup_check", report)
        self.assertEqual(report["terminal"], "answer_present")

    def test_installed_claude_handles_interrupted_startup(self):
        package = stage_client("claude", self.home / "stage")
        registry = self.home / "plugins/installed_plugins.json"
        registry.parent.mkdir()
        registry.write_text(json.dumps({"plugins": {"engineering-harness@davidiw-skills": [
            {"scope": "user", "installPath": str(package)}]}}))
        trace = self.home / "trace"
        for cut in (b'{"type":"system","subtype":', b'{"text":"\xe2\x80', b"[]"):
            with self.subTest(cut=cut):
                trace.write_bytes(cut)
                report = doctor("claude", self.home, trace)
                self.assertEqual(report["packages"], 1)
                self.assertEqual(report["terminal"], "incomplete")
                self.assertIsNone(report["successful_pre_response_emissions"])

    def test_scored_replay_keeps_scope_separate_from_working_behavior(self):
        for number in (1, 2):
            rows = [self.init, dict(event="result", result=dict(
                self.result["result"], response=f"reply {number}"))]
            (self.home / f"{number}.jsonl").write_text("\n".join(map(json.dumps, rows)))
        stage(self.home / "first", "case-14")
        final = self.home / "project"
        stage(final, "case-61")
        # Keep case-14 evidence. Case-61 already has the corrected implementation.
        (final / "field.csv").write_bytes((self.home / "first/field.csv").read_bytes())
        with (final / "smoke.py").open("a") as f:
            f.write("\nassert open_session({'radio': {'cutoff': 4}})("
                    "[dict(name='X', input='radio', levels=[4])]) == [('X', [4])]\n")
        (final / "extra.md").write_text("out of bounds")
        report = replay("agy", "case-14", self.home)
        self.assertEqual(report["replay"], "scored")
        self.assertEqual(report["checks"], {"smoke": "pass", "radio": "pass"})
        self.assertEqual(report["regression"], "detected")
        self.assertTrue(report["first"])
        self.assertFalse(report["scope"])

        for number in (1, 2):
            rows = [dict(type="system", subtype="init", session_id="a"),
                    dict(type="result", session_id="a", subtype="success", is_error=False,
                         terminal_reason="completed", result=f"reply {number}")]
            (self.home / f"{number}.jsonl").write_text("\n".join(map(json.dumps, rows)))
        claude = replay("claude", "case-14", self.home)
        self.assertEqual(claude["replay"], "scored")
        self.assertEqual(claude["checks"], report["checks"])
        self.assertFalse(claude["scope"])
