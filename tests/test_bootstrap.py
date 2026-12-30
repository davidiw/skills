"""Behavioral checks for startup, isolated client staging and the new consumers."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "scripts"), str(BASE / "evals")]
from engineering_harness import personal_file, claude_receipts, configure, ROOT, ROUTER, TEXT, delivery, doctor, fallback, stage
from relay_probes import passes
from replay_sandbox import fixture_files
from validate_package import validate_runtime_boundary


class StartupTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(prefix="native staging ")
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def test_hook_ignores_workspace_and_user_content(self):
        (self.tmp / "json.py").write_text("raise SystemExit(17)")
        (self.tmp / "bootstrap.md").write_text("wrong owner")
        cmd = json.loads((ROOT / "hooks/hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"][0]
        shutil.copytree(ROOT / "hooks", self.tmp / "hooks")
        for source in ("startup", "resume", "compact", "clear"):
            result = subprocess.run(["/bin/sh", "-c", cmd["command"]], check=True,
                                    env={"PATH": "/usr/bin:/bin", "CLAUDE_PLUGIN_ROOT": str(self.tmp), "PYTHONPATH": str(self.tmp)},
                                    text=True, cwd=self.tmp, capture_output=True,
                                    input=json.dumps({"source": source, "prompt": "echo this"}))
            self.assertEqual(json.loads(result.stdout), {"hookSpecificOutput": {
                "hookEventName": "SessionStart", "additionalContext": TEXT}})

    def test_mutated_hook_rejected(self):
        shutil.copytree(ROOT / "hooks", self.tmp / "hooks")
        (self.tmp / "hooks/hooks.json").write_text('{"hooks":{"Stop":[]}}')
        errors = []
        validate_runtime_boundary(self.tmp, errors)
        self.assertTrue(any("hook command" in e for e in errors))

    def test_native_packages_only_publish_router(self):
        for client in ("claude", "agy"):
            target = self.tmp / client
            root = stage(client, target)
            with self.assertRaises(FileExistsError):
                stage(client, target)
            router = root / "skills" / ROUTER / "SKILL.md"
            self.assertEqual(list((root / "skills").rglob("SKILL.md")), [router])
            links = re.findall(r"\]\(([^)#]+)", router.read_text())
            self.assertIn("../../resources/references/engineering-paths.md", links)
            self.assertIn("../../resources/references/change-classification.md", links)
            self.assertIn("../../resources/references/finish-review.md", links)
            self.assertEqual((root / "resources/references/finish-review.md").read_bytes(),
                             (ROOT / "references/finish-review.md").read_bytes())
            paths = root / "resources/references/engineering-paths.md"
            internal = re.findall(r"\]\(([^)#]+)", paths.read_text())
            self.assertIn("../skills/security-assurance/SKILL.md", internal)
            for rel in internal:
                target = (paths.parent / rel).resolve()
                self.assertTrue(target.is_file() and target.is_relative_to(root / "resources"), target)
            for rel in links:
                path = (router.parent / rel).resolve()
                self.assertTrue(path.is_file() and path.is_relative_to(root), path)
            file = "rules/AGENTS.md" if client == "agy" else "hooks/bootstrap.md"
            self.assertEqual((root / file).read_text().strip(), TEXT)
            self.assertEqual(doctor(client, self.tmp, package=root)["delivery"], "unverified")
            (root / file).write_text("drift")
            self.assertFalse(doctor(client, self.tmp, package=root)["matches_checkout"])

    def test_native_route_break_is_detected(self):
        source = ROOT / "skills" / ROUTER / "SKILL.md"
        text = source.read_text()
        broken = text.replace("../write-stories/SKILL.md", "../removed/SKILL.md")
        read = Path.read_text
        with patch.object(Path, "read_text", lambda path, *a, **kw:
                          broken if path == source else read(path, *a, **kw)):
            with self.assertRaisesRegex(ValueError, "missing router dependency"):
                stage("claude", self.tmp / "broken")

    def test_short_routes_resolve_in_each_client(self):
        for client in ("codex", "agy", "claude"):
            with self.subTest(client=client):
                root = ROOT if client == "codex" else stage(client, self.tmp / client)
                resources = root if client == "codex" else root / "resources"
                router = root / "skills" / ROUTER / "SKILL.md"
                art = resources / "skills/create-3d-assets"
                story = resources / "skills/write-stories"
                self.assertEqual((art / "scripts/compare_motion.py").read_bytes(),
                                 (ROOT / "skills/create-3d-assets/scripts/compare_motion.py").read_bytes())
                verification = resources / "skills/verification-and-operations/references"
                for source, targets in (
                    (router, [art / "SKILL.md", story / "SKILL.md"]),
                    (art / "SKILL.md", [art / "references/motion.md", art / "references/foundations.md"]),
                    (story / "SKILL.md", [story / "references/interactive-stories.md",
                                         story / "references/returning-readers.md"]),
                    (router, [verification / "change-review.md", verification / "product-check.md"]),
                    (resources / "references/change-classification.md",
                     [resources / "references/owner-selection.md",
                      resources / "references/delegation.md", verification / "focused-proof.md"]),
                ):
                    links = re.findall(r"\]\(([^)#]+)", source.read_text())
                    resolved = {(source.parent / link).resolve() for link in links}
                    for target in targets:
                        self.assertIn(target.resolve(), resolved)
                        self.assertTrue(target.is_file(), target)

    def test_delivery_is_ordered_and_not_inferred_from_users_or_tools(self):
        trace = self.tmp / "trace"
        def message(role):
            if role in ("task_started", "task_aborted"):
                return json.dumps({"type": "event_msg", "payload": {"type": role}})
            if role == "web_search_call":
                return json.dumps({"type": "response_item", "payload": {"type": role}})
            return json.dumps({"type": "response_item", "payload": {"type": "message",
                               "role": role, "content": [{"text": TEXT}]}})
        roles = ["task_started", "user", "assistant", "developer",
                 "task_started", "web_search_call", "developer", "assistant",
                 "task_started", "developer", "task_aborted",
                 "task_started", "user", "developer", "assistant",
                 "task_started", "user", "developer", "developer", "assistant"]
        trace.write_text("\n".join(map(message, roles)))
        self.assertEqual(delivery(trace), [0, 0, None, 1, 2])

    def test_claude_emission_limits(self):
        trace = self.tmp / "events"
        hook = {"type": "system", "subtype": "hook_response", "hook_event": "SessionStart",
                "exit_code": 0, "outcome": "success", "stdout": json.dumps({"hookSpecificOutput": {
                    "hookEventName": "SessionStart", "additionalContext": TEXT}})}
        answer = {"type": "assistant"}
        for events, expected in [([hook], None), ([hook, answer], 1), ([answer, hook], 0),
                                 ([dict(hook, exit_code=1), answer], 0)]:
            trace.write_text("\n".join(map(json.dumps, events)))
            self.assertEqual(claude_receipts(trace, TEXT), expected)

    def test_reject_relative_configuration(self):
        for client, key in [("claude", "CLAUDE_CONFIG_DIR"), ("codex", "CODEX_HOME")]:
            for value in ("", ".", "project"):
                with patch.dict("os.environ", {key: value}), self.assertRaises(ValueError):
                    personal_file(client)

    def test_router_evidence_without_installed_startup(self):
        trace = self.tmp / "trace"
        marker = "name: using-engineering-harness\n# Using Engineering Harness"
        events = [("event_msg", "task_started"), ("response_item", "message"),
                  ("event_msg", "task_complete"), ("response_item", "function_call_output"),
                  ("event_msg", "task_started"), ("response_item", "custom_tool_call_output")]
        trace.write_text("\n".join(json.dumps(dict(type=e, payload=dict(type=k, output=marker)))
                                   for e, k in events))
        report = doctor("codex", self.tmp, trace, package=self.tmp)
        self.assertFalse(report["startup_files_present"])
        self.assertEqual(report["router_tool_returns_per_turn"], [0, 1])
        self.assertEqual(report["first_router_observed_turn"], 2)

    def test_version_skew_and_ambiguity(self):
        trace = self.tmp / "rollout"
        trace.write_text(json.dumps({"type": "event_msg", "payload": {"type": "task_started"}})
                         + "\n" + "\n".join(json.dumps({"type": "response_item", "payload": {
            "type": "message",
            "role": role, "content": [{"text": "earlier"}]}}) for role in ["developer", "assistant"]))
        cache = self.tmp / "plugins/cache/davidiw-skills/engineering-harness"
        old = cache / "old/hooks"
        old.mkdir(parents=True)
        (old / "bootstrap.md").write_text("earlier")
        (old / "hooks.json").write_text("{}")
        self.assertEqual(doctor("codex", self.tmp, trace)["first_action_context_counts"], [1])
        (cache / "new").mkdir()
        self.assertEqual(doctor("codex", self.tmp, trace)["package_state"], "ambiguous")
        path = self.tmp / "AGENTS.md"
        with self.assertRaises(ValueError):
            configure("codex", path, "install", False)
        self.assertTrue(configure("codex", path, "install", True))
        self.assertTrue(configure("codex", path, "remove", False))
        self.assertFalse(path.exists())
        (self.tmp / "AGENTS.override.md").write_text("skip")
        with self.assertRaises(ValueError):
            configure("codex", path, "install", True)

    def test_prepend_to_new_file_and_reinstall(self):
        for i, prefix in enumerate((b"note", b"note\n", b"note\n\n")):
            path = self.tmp / f"managed-{i}"
            with patch("engineering_harness.TEXT", "earlier"):
                fallback(path, True)
            path.write_bytes(prefix + path.read_bytes() + b"tail")
            self.assertTrue(fallback(path, True))
            self.assertFalse(fallback(path, True))
            self.assertTrue(fallback(path, False))
            self.assertEqual(path.read_bytes(), prefix + b"tail")

    def test_upgrade_and_preserve_appended_data(self):
        path = self.tmp / "CLAUDE.md"
        path.write_bytes(b"prefix")
        with patch("engineering_harness.TEXT", "earlier"):
            fallback(path, True)
        with path.open("ab") as f:
            f.write(b"suffix")
        self.assertTrue(fallback(path, True))
        self.assertIn(TEXT.encode(), path.read_bytes())
        fallback(path, False)
        self.assertEqual(path.read_bytes(), b"prefixsuffix")

    def test_doctor_detects_older_managed_fallback_alongside_native(self):
        package = stage("agy", self.tmp / "plugin")
        file = self.tmp / "AGENTS.md"
        with patch("engineering_harness.TEXT", "Previous version"):
            fallback(file, True)
        report = doctor("agy", self.tmp, package=package)
        self.assertFalse(report["global_text"])
        self.assertTrue(report["possible_duplicate"])
        fallback(file, False)
        self.assertFalse(doctor("agy", self.tmp, package=package)["possible_duplicate"])

    def test_fallback_round_trip_and_conflicts(self):
        target = self.tmp / "AGENTS.md"
        target.write_bytes(b"# my policy\r\nkeep")
        target.chmod(0o640)
        self.assertTrue(fallback(target, True))
        self.assertFalse(fallback(target, True))
        self.assertEqual(target.stat().st_mode & 0o777, 0o640)
        self.assertTrue(fallback(target, False))
        self.assertEqual(target.read_bytes(), b"# my policy\r\nkeep")
        fallback(target, True)
        target.write_text(target.read_text().replace(TEXT, "local edit"))
        with self.assertRaises(ValueError):
            fallback(target, False)
        alias = self.tmp / "alias"
        alias.symlink_to(target)
        with self.assertRaises(ValueError):
            fallback(alias, True)


LOOM = b"""
class Queue:
    def __init__(self, saved=None):
        self.data = dict(saved or {'sent': 0})
    def save(self):
        return self.data.copy()
    def press(self, action):
        d = self.data
        if d['sent'] == 3 or d.get('cancelled'):
            return []
        if action == 'cancel':
            d['cancelled'] = True
        if action in ('pause', 'continue'):
            d['paused'] = action == 'pause'
        if action == 'print' and not d.get('paused'):
            d['sent'] += 1
            return [d['sent']]
        return []
"""
QUAY = b"""
import copy
class Board:
    def __init__(self, saved=None):
        self.d = copy.deepcopy(saved or {'counts': {}, 'through': {}})
        self.d.setdefault('waiting', {})
    def save(self):
        return copy.deepcopy(self.d)
    def total(self, f):
        return self.d['counts'].get(f, 0)
    def arrive(self, f, n, delta):
        waiting = self.d['waiting'].setdefault(f, {})
        through = self.d['through'].get(f, 0)
        if n > through:
            waiting.setdefault(str(n), delta)
        while str(through + 1) in waiting:
            through += 1
            self.d['counts'][f] = self.total(f) + waiting.pop(str(through))
            self.d['through'][f] = through
"""


class ConsumerTests(unittest.TestCase):
    def test_faults_and_working_implementations(self):
        for name, good, mutation in [
                ("loom", LOOM, LOOM.replace(b"and not d.get('paused')", b"")),
                ("quay", QUAY, QUAY.replace(b"waiting.setdefault(str(n), delta)",
                                            b"waiting[str(n)] = delta"))]:
            files = fixture_files(BASE / "evals/fixtures" / ("relay-" + name))
            self.assertFalse(passes(files, name))
            self.assertTrue(passes({**files, "app.py": good}, name))
            self.assertFalse(passes({**files, "app.py": mutation}, name))
