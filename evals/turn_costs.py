"""Account for each response once. No message text leaves this module."""
from collections import Counter
import json

from attribute_costs import usage_sum

ROUTER_HEADINGS = ("# Using Engineering Harness", "# Using the Skills Harness")
REVIEW = "references/change-review.md"


def router_visible(output):
    return any(heading in output for heading in ROUTER_HEADINGS)


def turn_costs(path, expected):
    """Split by the preceding observation, without assigning causation to a file.

    Returned tool output can be batched with other reads. Cache misses can
    recharge an earlier prefix. Count each usage record at its own boundary.
    """
    rows, totals, seen = [], [], {}
    current = None
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            event = json.loads(line)
            item = event.get("payload", {})
            kind = item.get("type")
            if event["type"] == "event_msg" and kind == "task_started":
                current = item["turn_id"]
                row = Counter()
                rows.append(row)
                pending = set()
                commands = {}
                continue
            if current is None:
                continue
            if event["type"] == "response_item":
                if kind in {"function_call", "custom_tool_call"}:
                    commands[item.get("call_id")] = str(item.get("arguments", item.get("input", "")))
                elif kind in {"function_call_output", "custom_tool_call_output"}:
                    call = commands.pop(item.get("call_id"), "")
                    output = str(item.get("output", ""))
                    if router_visible(output):
                        pending.add("router")
                        row["router_outputs"] += 1
                    if REVIEW in call:
                        pending.add("review")
                    if "engineering-harness/" in call and ("/skills/" in call or "/references/" in call):
                        pending.add("method")
                    row["tool_returns"] += 1
            if event["type"] != "token_usage_record":
                continue
            rid = item["response_id"]
            usage = usage_sum([item["usage"]])
            if rid in seen:
                if seen[rid] != (usage, item["turn_id"]):
                    raise ValueError("conflicting response counters")
                continue
            if item["turn_id"] != current:
                raise ValueError("out-of-turn usage")
            seen[rid] = (usage, current)
            totals.append(usage)
            if not row["responses"]:
                group = "start"
            elif "router" in pending:
                group = "after_router"
            elif "review" in pending:
                group = "after_review"
            elif "method" in pending:
                group = "after_method"
            else:
                group = "other"
            row[group] += usage["uncached_input_tokens"]
            row["responses"] += 1
            row["output"] += usage["output_tokens"]
            row["cached"] += usage["cached_input_tokens"]
            pending.clear()
    if not rows or any(not r["responses"] for r in rows) or usage_sum(totals) != usage_sum([expected]):
        raise ValueError("per-response accounting does not reconcile with thread usage")
    return [dict(row) for row in rows]
