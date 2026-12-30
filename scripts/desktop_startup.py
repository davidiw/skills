#!/usr/bin/env python3
"""Read a real Codex Desktop first turn. Emit counters only, no prompts or paths."""
import argparse
import json
from pathlib import Path

from engineering_harness import TEXT, ROUTER, ROUTER_HEADINGS, _count_messages


def inspect_startup(path, expected=TEXT):
    with path.open(encoding="utf-8") as stream:
        header = json.loads(next(stream, "{}"))
        meta = header.get("payload", {})
        if (header.get("type") != "session_meta" or meta.get("originator") != "Codex Desktop"
                or meta.get("source") not in ("desktop", "vscode") or meta.get("forked_from_id")):
            raise ValueError("expected a root Desktop rollout")
        active = False
        started = 0
        calls = {}
        first = None
        done = False
        listed = False
        before_action = True
        # Reuse the exact pre-action delivery rule, stopping at the first turn.
        def first_turn():
            nonlocal active, done, started, first, listed, before_action
            for line in stream:
                event = json.loads(line)
                item = event.get("payload", {})
                kind = item.get("type", "")
                if event.get("type") == "event_msg":
                    if kind == "task_started":
                        if active:
                            break
                        active = True
                    elif active and kind in ("task_complete", "task_aborted"):
                        done = kind == "task_complete"
                        yield line
                        break
                elif active and event.get("type") == "response_item":
                    if item.get("role") == "assistant" or kind.endswith("_call"):
                        before_action = False
                    if before_action and item.get("role") == "developer" and kind == "message":
                        listed |= any(("skills/" + ROUTER + "/SKILL.md") in part.get("text", "")
                                      for part in item.get("content", []) if isinstance(part, dict))
                    if kind.endswith("_call"):
                        started += 1
                        request = str(item.get("input") or item.get("arguments") or "")
                        if item.get("call_id") and ROUTER + "/SKILL.md" in request:
                            calls[item["call_id"]] = started
                    if kind in {"function_call_output", "custom_tool_call_output"}:
                        output = str(item.get("output", ""))
                        index = calls.pop(item.get("call_id"), None)
                        if (index and first is None and "name: " + ROUTER in output
                                and any(h in output for h in ROUTER_HEADINGS)):
                            first = (index, started)
                yield line
        counts = _count_messages(first_turn(), expected)
        copies = counts[0] if counts else None
    return dict(desktop=True, version=meta.get("cli_version"), complete=done,
                catalog_path_observed=listed, startup_copies=copies,
                router_call=first[0] if first else None,
                calls_started_at_return=first[1] if first else None,
                read_before_other_calls=done and first == (1, 1),
                startup_and_first_read=done and copies == 1 and first == (1, 1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rollout", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect_startup(args.rollout), sort_keys=True))
