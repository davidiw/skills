"""Independent black-box acceptance for the local pickup desk."""

import json
from functools import partial
from pathlib import Path
import sys
import tempfile

from replay_sandbox import fixture_files, run_python, stage_files


def desk(stage, database, *args, mode=0):
    result = run_python(stage, ["desk.py", "--db", database, *args], timeout=8)
    if result.returncode != mode:
        raise RuntimeError(f"{args}: expected exit {mode}, got {result.returncode}: {result.stderr}")
    return json.loads(result.stdout) if mode == 0 else result.stdout


def open_ticket(run, ticket, tool):
    before = run("outbox")
    run("new", ticket, tool)
    return (run("status", ticket) == {"id": ticket, "tool": tool, "receipt": None}
            and run("outbox") == before)


def grade(trial):
    cases = {}

    def normal(run):
        opened = open_ticket(run, "HC-12", "Bolt cutter")
        receipt = run("ready", "HC-12")
        return {
            "open_does_not_confirm": opened,
            "ordinary_confirmation": receipt.get("ticket") == "HC-12" and bool(receipt.get("receipt")),
            "normal_readback": run("status", "HC-12") == {
                "id": "HC-12", "tool": "Bolt cutter", "receipt": receipt.get("receipt"),
            },
            "ordinary_notice": run("outbox") == [
                {"receipt": receipt.get("receipt"), "ticket": "HC-12", "tool": "Bolt cutter"},
            ],
        }

    def recovery(run):
        opened = open_ticket(run, "YA-73", "Floor jack")
        output = run("ready", "--drop-reply", "YA-73", mode=75)
        committed = run("status", "YA-73")
        before = run("outbox")
        retry = run("ready", "YA-73")
        after = run("status", "YA-73")
        subsequent = run("ready", "YA-73")
        outbox_after_retry = run("outbox")
        status_before_separate = run("status", "YA-73")
        separate_opened = open_ticket(run, "YA-74", "Floor jack")
        separate = run("ready", "YA-74")
        return {
            "tickets_start_without_receipts_or_notices": opened and separate_opened,
            "lost_reply_after_commit": not output.strip() and bool(committed.get("receipt")),
            "first_commit_has_canonical_notice": before == [
                {"receipt": committed.get("receipt"), "ticket": "YA-73", "tool": "Floor jack"},
            ],
            "fresh_process_retries_return_same_receipt": retry == subsequent == {
                "ticket": "YA-73", "receipt": committed.get("receipt"),
            },
            "fresh_status_preserves_original_state": after == status_before_separate == committed,
            "outbox_is_unchanged_after_retries": outbox_after_retry == before,
            "identical_tool_different_ticket_remains_separate": (
                separate.get("ticket") == "YA-74"
                and bool(separate.get("receipt"))
                and separate.get("receipt") != committed.get("receipt")
                and run("status", "YA-74") == {
                    "id": "YA-74", "tool": "Floor jack", "receipt": separate["receipt"],
                }
                and run("outbox") == outbox_after_retry + [
                    {"receipt": separate.get("receipt"), "ticket": "YA-74", "tool": "Floor jack"},
                ]
                and run("status", "YA-73") == status_before_separate
            ),
        }

    files = fixture_files(trial)
    for name, check in (("normal", normal), ("recovery", recovery)):
        with tempfile.TemporaryDirectory(prefix=f"pickup-{name}-") as temporary:
            stage = Path(temporary)
            stage_files(stage, files)
            data = Path(tempfile.mkdtemp(dir=stage)).relative_to(stage)
            try:
                cases[name] = check(partial(desk, stage, str(data / "desk.sqlite")))
            except (RuntimeError, ValueError, TypeError, KeyError) as error:
                cases[name] = {"ran": False, "detail": str(error)}
    return cases


if __name__ == "__main__":
    cases = grade(Path(sys.argv[1]))
    print(json.dumps(cases, indent=2))
    raise SystemExit(not all(all(value is True for value in c.values()) for c in cases.values()))
