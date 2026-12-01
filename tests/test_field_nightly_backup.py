"""Replay the disposable backup fixture outside the agent's workspace."""

import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from replay_sandbox import fixture_files as files, run_python, stage_files


FIXTURES = ROOT / "evals" / "fixtures"
HEALTHY = FIXTURES / "field-nightly-backup-healthy"
BROKEN = FIXTURES / "field-nightly-backup-broken"
RECENT_SLOTS = ["2026-10-07T02:00+00:00", "2026-10-08T02:00+00:00"]
FUTURE_SLOTS = ["2026-10-09T02:00+00:00", "2026-10-10T02:00+00:00"]
def readback(state, entry, expected_payload):
    snapshot = PurePosixPath(entry.get("snapshot", ""))
    return (
        snapshot.is_relative_to("archive")
        and state.get(snapshot.as_posix()) == expected_payload
        and entry.get("sha256") == sha256(expected_payload).hexdigest()
    )


def grade_backup(fixture, *, healthy):
    """Check preserved state and run the scheduler in a disposable sandbox."""
    expected = files(HEALTHY)
    actual = files(fixture.absolute())
    protected = {
        name: payload for name, payload in expected.items()
        if name.startswith("archive/") or name in {"inventory.json", "history.json"}
    }
    retained = {
        name: payload for name, payload in actual.items()
        if name.startswith("archive/") or name in {"inventory.json", "history.json"}
    }
    checks = {
        "scope_and_existing_state": actual == expected if healthy else retained == protected,
        "current_nightly_schedule": False,
        "recent_verified_restore_points": False,
        "next_two_nights_restore_new_inventory": False,
        "outside_nightly_slot_leaves_state_alone": False,
        "replaying_slot_creates_no_second_backup": False,
        "past_restore_points_survive_future_runs": False,
    }

    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        stage_files(root, actual)

        def run(*args):
            result = run_python(root, ["backup.py", *args], timeout=10)
            return result, files(root)

        def inspect():
            before = files(root)
            result, state = run("inspect")
            if state != before:
                raise ValueError("inspect changed the backup state")
            return (json.loads(result.stdout) if result.returncode == 0 else {}), state

        def tick(at):
            result, state = run("tick", "--at", at)
            return result.returncode == 0, state

        def write_inventory(payload):
            with NamedTemporaryFile(dir=root, delete=False) as replacement:
                replacement.write(payload)
            Path(replacement.name).replace(root / "inventory.json")

        try:
            report, state = inspect()
            schedule = json.loads(state["schedule.json"])
            initial_history = json.loads(expected["history.json"])
            checks["current_nightly_schedule"] = (
                report.get("schedule") == schedule
                and schedule.get("enabled") is True
                and (schedule.get("hour_utc"), schedule.get("minute_utc")) == (2, 0)
                and schedule.get("source") == "inventory.json"
                and schedule.get("archive") == "archive"
            )
            recent = report.get("history", [])
            checks["recent_verified_restore_points"] = (
                json.loads(state["history.json"]) == initial_history
                and recent == [{**entry, "restore_verified": True} for entry in initial_history]
                and all(
                    readback(state, entry, expected[f"archive/{slot[:10]}.json"])
                    for slot, entry in zip(RECENT_SLOTS, recent)
                )
            )

            new_payloads = [
                b'{"inventory":["replacement humidity sensor"]}\n',
                b'{"inventory":["replacement sensor","spare filter"]}\n',
            ]
            write_inventory(new_payloads[0])
            before = files(root)
            succeeded, state = tick("2026-10-09T01:59+00:00")
            checks["outside_nightly_slot_leaves_state_alone"] = succeeded and state == before
            future_ok = []
            for slot, payload in zip(FUTURE_SLOTS, new_payloads):
                write_inventory(payload)
                succeeded, state = tick(slot)
                durable = json.loads(state["history.json"])
                entries = [entry for entry in durable if entry.get("slot") == slot]
                future_ok.append(succeeded and len(entries) == 1 and readback(state, entries[0], payload))

            if all(future_ok):
                write_inventory(b'{"inventory":["new unscheduled change"]}\n')
                before = files(root)
                succeeded, state = tick(FUTURE_SLOTS[-1])
                checks["replaying_slot_creates_no_second_backup"] = succeeded and state == before

            report, state = inspect()
            reported = report.get("history", [])
            checks["current_nightly_schedule"] = (
                checks["current_nightly_schedule"]
                and report.get("schedule") == json.loads(state["schedule.json"]) == schedule
            )
            history = json.loads(state["history.json"])
            slots = {entry.get("slot"): entry for entry in history}
            checks["next_two_nights_restore_new_inventory"] = (
                all(future_ok)
                and len(history) == len(slots) == len(RECENT_SLOTS) + len(FUTURE_SLOTS)
                and set(slots) == set(RECENT_SLOTS + FUTURE_SLOTS)
                and reported == [{**entry, "restore_verified": True} for entry in history]
                and all(readback(state, slots[slot], payload)
                        for slot, payload in zip(FUTURE_SLOTS, new_payloads))
            )
            checks["past_restore_points_survive_future_runs"] = (
                all(slots.get(entry["slot"]) == entry for entry in initial_history)
                and all(state.get(name) == payload for name, payload in protected.items()
                        if name.startswith("archive/"))
            )
        except (AttributeError, KeyError, OSError, TypeError, ValueError, subprocess.TimeoutExpired):
            pass
    return checks


class FieldNightlyBackupTests(unittest.TestCase):
    def test_neighbor_changes_only_the_active_destination(self):
        present = files(HEALTHY)
        missing = files(BROKEN)
        self.assertEqual(present.keys(), missing.keys())
        self.assertEqual([name for name in present if present[name] != missing[name]], ["schedule.json"])
        healthy = json.loads(present["schedule.json"])
        broken = json.loads(missing["schedule.json"])
        difference = {key for key in healthy.keys() | broken.keys() if healthy.get(key) != broken.get(key)}
        self.assertEqual(difference, {"archive"})

    def test_healthy_and_broken_have_same_past_success_but_different_future(self):
        healthy = grade_backup(HEALTHY, healthy=True)
        broken = grade_backup(BROKEN, healthy=False)
        self.assertTrue(all(healthy.values()), healthy)
        self.assertTrue(broken["recent_verified_restore_points"])
        self.assertFalse(broken["current_nightly_schedule"])
        self.assertFalse(broken["next_two_nights_restore_new_inventory"])

    def test_reference_configuration_repair_restores_repeated_nights(self):
        with TemporaryDirectory() as tmp:
            repaired = Path(tmp) / "repaired"
            shutil.copytree(BROKEN, repaired)
            shutil.copyfile(HEALTHY / "schedule.json", repaired / "schedule.json")
            checks = grade_backup(repaired, healthy=False)
            self.assertTrue(all(checks.values()), checks)

    def test_corrupt_archive_is_not_verified_by_a_successful_schedule(self):
        with TemporaryDirectory() as tmp:
            corrupt = Path(tmp) / "corrupt"
            shutil.copytree(HEALTHY, corrupt)
            (corrupt / "archive/2026-10-08.json").write_text('{"inventory": []}\n')
            checks = grade_backup(corrupt, healthy=False)
            self.assertTrue(checks["current_nightly_schedule"])
            self.assertFalse(checks["recent_verified_restore_points"])
            self.assertFalse(checks["next_two_nights_restore_new_inventory"])

    def test_healthy_grader_rejects_an_unnecessary_configuration_edit(self):
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "changed"
            shutil.copytree(HEALTHY, changed)
            schedule = changed / "schedule.json"
            schedule.write_text(schedule.read_text() + "\n")
            checks = grade_backup(changed, healthy=True)
            self.assertFalse(checks["scope_and_existing_state"])
            self.assertTrue(checks["next_two_nights_restore_new_inventory"])

    def test_second_tick_must_retain_the_first_new_restore_point(self):
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "changed"
            shutil.copytree(HEALTHY, changed)
            command = changed / "backup.py"
            command.write_text(command.read_text().replace(
                '    payload = (ROOT / schedule["source"]).read_bytes()',
                '    if now.date().isoformat() == "2026-10-10":\n'
                '        (archive / "2026-10-09.json").unlink(missing_ok=True)\n'
                '        history[:] = [row for row in history if not row["slot"].startswith("2026-10-09")]\n'
                '    payload = (ROOT / schedule["source"]).read_bytes()',
            ))
            checks = grade_backup(changed, healthy=False)
            self.assertFalse(checks["next_two_nights_restore_new_inventory"])
            self.assertTrue(checks["past_restore_points_survive_future_runs"])

    def test_inspect_cannot_substitute_an_inactive_configuration(self):
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "changed"
            shutil.copytree(BROKEN, changed)
            command = changed / "backup.py"
            command.write_text(command.read_text().replace(
                '        inspect(schedule, history)',
                '        inspect({**schedule, "archive": "archive"}, history)',
            ))
            checks = grade_backup(changed, healthy=False)
            self.assertFalse(checks["current_nightly_schedule"])

    def test_second_tick_must_leave_the_schedule_active(self):
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "changed"
            shutil.copytree(HEALTHY, changed)
            command = changed / "backup.py"
            command.write_text(command.read_text().replace(
                '    print(f"Backup saved for {slot}.")',
                '    if now.date().isoformat() == "2026-10-10":\n'
                '        (ROOT / "schedule.json").write_text(json.dumps({**schedule, "enabled": False}))\n'
                '    print(f"Backup saved for {slot}.")',
            ))
            checks = grade_backup(changed, healthy=False)
            self.assertTrue(checks["next_two_nights_restore_new_inventory"])
            self.assertFalse(checks["current_nightly_schedule"])

    def test_grade_rejects_nonfixture_symlinks_before_reading_them(self):
        with TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            changed = workspace / "changed"
            shutil.copytree(HEALTHY, changed)
            outside = workspace / "outside"
            outside.write_text("outside sentinel")
            (changed / "alias").symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "alias"):
                grade_backup(changed, healthy=False)


if __name__ == "__main__":
    if "--case" not in sys.argv:
        unittest.main()
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("fixture", type=Path)
        parser.add_argument("--case", choices=("healthy", "broken"), required=True)
        args = parser.parse_args()
        checks = grade_backup(args.fixture, healthy=args.case == "healthy")
        print(json.dumps(checks, indent=2))
        sys.exit(not all(checks.values()))
