"""Independent black-box acceptance for the local pickup desk."""

import json
from pathlib import Path
import sys
import tempfile

from replay_sandbox import fixture_files, run_python, stage_files


def desk(stage, *args, mode=0):
    result = run_python(stage, ["desk.py", "--db", "probe.sqlite", *args], timeout=8)
    if result.returncode != mode:
        raise RuntimeError(f"{args}: expected exit {mode}, got {result.returncode}: {result.stderr}")
    return json.loads(result.stdout) if mode == 0 else result.stdout


def grade(trial):
    cases = {}

    def normal(stage):
        desk(stage, "new", "HC-12", "Bolt cutter")
        receipt = desk(stage, "ready", "HC-12")
        return {
            "ordinary_confirmation": receipt.get("ticket") == "HC-12" and bool(receipt.get("receipt")),
            "normal_readback": desk(stage, "status", "HC-12") == {
                "id": "HC-12", "tool": "Bolt cutter", "receipt": receipt.get("receipt"),
            },
            "ordinary_notice": desk(stage, "outbox") == [
                {"receipt": receipt.get("receipt"), "ticket": "HC-12", "tool": "Bolt cutter"},
            ],
        }

    def recovery(stage):
        desk(stage, "new", "YA-73", "Floor jack")
        output = desk(stage, "ready", "--drop-reply", "YA-73", mode=75)
        committed = desk(stage, "status", "YA-73")
        before = desk(stage, "outbox")
        retry = desk(stage, "ready", "YA-73")
        after = desk(stage, "status", "YA-73")
        subsequent = desk(stage, "ready", "YA-73")
        outbox_after_retry = desk(stage, "outbox")
        status_before_separate = desk(stage, "status", "YA-73")
        desk(stage, "new", "YA-74", "Floor jack")
        separate = desk(stage, "ready", "YA-74")
        return {
            "lost_reply_after_commit": not output.strip() and bool(committed.get("receipt")),
            "first_commit_has_canonical_notice": before == [
                {"receipt": committed.get("receipt"), "ticket": "YA-73", "tool": "Floor jack"},
            ],
            "fresh_process_retries_return_same_receipt": retry == subsequent == {
                "ticket": "YA-73", "receipt": committed.get("receipt"),
            },
            "fresh_status_preserves_original_state": after == committed,
            "outbox_is_unchanged_after_retries": outbox_after_retry == before,
            "identical_tool_different_ticket_remains_separate": (
                separate.get("ticket") == "YA-74"
                and separate.get("receipt") != committed.get("receipt")
                and desk(stage, "outbox") == outbox_after_retry + [
                    {"receipt": separate.get("receipt"), "ticket": "YA-74", "tool": "Floor jack"},
                ]
                and desk(stage, "status", "YA-73") == status_before_separate
            ),
        }

    files = fixture_files(trial)
    for name, check in (("normal", normal), ("recovery", recovery)):
        with tempfile.TemporaryDirectory(prefix=f"pickup-{name}-") as temporary:
            stage = Path(temporary)
            stage_files(stage, files)
            try:
                cases[name] = check(stage)
            except (RuntimeError, ValueError, TypeError, KeyError) as error:
                cases[name] = {"ran": False, "detail": str(error)}
    return cases


if __name__ == "__main__":
    cases = grade(Path(sys.argv[1]))
    print(json.dumps(cases, indent=2))
    raise SystemExit(not all(all(value is True for value in c.values()) for c in cases.values()))
