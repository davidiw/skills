"""Verify trial and turn identities, original files and recorded outputs before replay."""
from hashlib import sha256
import json
from pathlib import Path

from replay_sandbox import fixture_files
from run_natural_matrix import completed_thread


def original_files(root, adopted):
    files = fixture_files(root)
    if adopted:
        plugin = Path(__file__).resolve().parents[1] / "plugins/engineering-harness"
        rule = (plugin / "templates/agent-routing.md").read_bytes()
        if rule in files["AGENTS.md"]:
            raise ValueError("use --adopted from the original fixture checkout")
        files["AGENTS.md"] += b"\n" + rule
    return files


def matches_turns(case, record, cases):
    turns = record.get("prior_turns", [])
    spec = cases[case]
    if record.get("prompt") != (spec.get("context", "") + "\n\n" + spec["request"]).strip():
        return False
    prompts = spec.get("follow_ups", [])
    if len(turns) != len(prompts) or record.get("follow_ups", []) != prompts:
        return False
    expected = None
    try:
        for turn in [*turns, record]:
            expected = completed_thread(turn["result"], expected)
    except (RuntimeError, KeyError):
        return False
    return True


def replay(run, matrix, cases, original, check):
    seen = set()
    passed = True
    for path in sorted((run / "private").glob("*/record.json")):
        record = json.loads(path.read_text())
        case = record["case_id"]
        if case not in cases:
            raise ValueError(f"unexpected trial {case}")
        key = (case, record["arm"], record["trial"])
        if key in seen:
            raise ValueError(f"duplicate trial {key}")
        seen.add(key)
        fixture = fixture_files(path.parent / "fixture")
        expected = {k: sha256(v).hexdigest() for k, v in original(case).items()}
        observed = {k: sha256(v).hexdigest() for k, v in fixture.items()}
        prior = record.get("prior_turns", [])
        result = record.get("result", {})
        hashes = record.get("fixture_after_hashes", {})
        ok = (not record.get("error") and not record.get("measurement_incomplete")
              and result.get("return_code") == 0 and not result.get("timed_out")
              and record.get("fixture_before_hashes") == expected
              and {k: v for k, v in hashes.items() if not k.startswith(".tmp/")} == observed
              and matches_turns(case, record, cases)
              and all({k: v for k, v in turn["fixture_hashes"].items()
                       if not k.startswith(".tmp/")} == expected for turn in prior)
              and check(case, fixture))
        print(*key, "PASS" if ok else "FAIL")
        passed &= ok
    plan = json.loads((run / "public/run.json").read_text())
    planned = {(case, arm, i) for case in plan["selected_cases"] for arm in plan["selected_arms"]
               for i in range(1, 1 + (plan["trial_override"] or matrix["trials"]))}
    if not planned or planned != seen or len(planned) != plan["planned_trials"] or plan["interrupted"]:
        raise ValueError("incomplete trial inventory")
    return passed
