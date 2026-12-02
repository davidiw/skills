#!/usr/bin/env python3
"""Convert a completed natural-matrix receipt to a public proposal ledger row.

Pass the private original record.json and matching run and manifest from the same
runner output. The helper derives the digest of the exact user prompt, canonical
fixture manifest, cue flags, comparable host binding, and raw scoring bytes. The
installed runtime hash identifies the arm, so it stays outside setup_sha256.
The output contains digests, measurements and observations. Keep the original
runner directory and the scoring file in private storage. Terminal runner
failures are retained with isolated comparison bindings. Use --retain-incomplete
only after a run has ended with missing evidence such as its batch manifest.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

from proposal_history import parse_ledger


def verify(condition, message):
    if not condition:
        raise ValueError(message)


CUE = {
    "both": (True, True), "ask": (True, False), "hint": (False, True), "neither": (False, False),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def read(path):
    return json.loads(path.read_text())


def trace_metrics(contexts):
    """Count unique live web tool calls with returned source results."""
    calls = set()
    results = set()
    for ctx in contexts:
        for e in ctx["trace"]:
            item = e["payload"]
            params = f"{item.get('input', '')} {item.get('arguments', '')}"
            if item["type"] in ("custom_tool_call", "function_call") and "tools.web__run" in params:
                calls.add(item["call_id"])
            if item["type"] in ("custom_tool_call_output", "function_call_output"):
                if item.get("call_id") in calls and "wordlim" in str(item.get("output")):
                    results.add(item["call_id"])
    return {"web_calls_requested": len(calls), "web_calls_with_results": len(results)}


def observed_skill_reads(contexts):
    """Record observed reads, leaving incomplete trace coverage unknown."""
    bodies = [c.get("skill_bodies_observed") for c in contexts]
    found = {}
    for measurement, skill in (("router_read", "using-engineering-harness"),
                               ("product_owner_read", "product-experience")):
        if any(isinstance(names, list) and skill in names for names in bodies):
            found[measurement] = measured(1, "trials")
        elif bodies and all(isinstance(names, list) for names in bodies):
            found[measurement] = measured(0, "trials")
    return found


def measured(value, unit):
    return {"value": value, "unit": unit}


def identity(case_id, arm, cue, trial, origin, record_sha256, run_id):
    if run_id:
        return run_id
    base = f"{case_id}-{arm}-{cue}-{trial}"
    return base if origin == "historical" else f"{base}-{record_sha256[:16]}"


def recorded_at(result):
    started = result.get("started_at")
    if started is None:
        return None
    return datetime.fromtimestamp(started, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def failed_execution(raw):
    result = raw.get("result", {})
    return (bool(raw.get("measurement_incomplete")) or bool(raw.get("setup_or_trial_failed"))
            or bool(result.get("timed_out"))
            or (result.get("return_code") is not None and result["return_code"] != 0))


def isolated_attempt(record_bytes, raw, *, case_id, arm, cue, origin, run_id=None):
    """Capture an unqualified receipt without inferring unavailable setup or outcomes."""
    record_sha256 = sha(record_bytes)
    expansion, hint = CUE[cue]
    result = raw.get("result", {})
    evidence = {}
    for key, value in raw.get("aggregate_usage", {}).items():
        if type(value) is int and value >= 0:
            evidence[key] = measured(value, "tokens")
    elapsed = raw.get("wall_seconds")
    if type(elapsed) in (int, float) and elapsed >= 0:
        evidence["elapsed"] = measured(elapsed, "seconds")
    context_count = raw.get("context_count")
    if type(context_count) is int and context_count >= 0:
        evidence["contexts"] = measured(context_count, "contexts")
    if result.get("timed_out"):
        evidence["timed_out"] = measured(1, "trials")
    evidence.update(observed_skill_reads(raw.get("contexts", [])))

    return {
        "schema_version": 1, "case_id": case_id, "trial": raw["trial"],
        "run_id": identity(case_id, arm, cue, raw["trial"], origin, record_sha256, run_id),
        "arm": arm, "revision": raw.get("package_revision"), "origin": origin,
        "recorded_at": recorded_at(result), "record_sha256": record_sha256,
        "condition": {"cue": cue, "user_resource_request": expansion, "runner_research_hint": hint},
        "comparability": dict.fromkeys(("prompt_sha256", "inputs_sha256", "cues_sha256",
                                       "setup_sha256", "scoring_sha256")),
        "measurements": evidence, "status": "error",
    }


def assemble(record_path, *, case_id, arm, cue, scoring, origin, observations=None,
             expected_proposal_sha256=None, blind_grade_sha256=None, grade_vector=None, run_id=None,
             retain_incomplete=False):
    record_bytes = record_path.read_bytes()
    raw = json.loads(record_bytes)
    if failed_execution(raw) or retain_incomplete:
        return isolated_attempt(record_bytes, raw, case_id=case_id, arm=arm, cue=cue,
                                origin=origin, run_id=run_id)
    root = record_path.parents[2]
    run_path = root / "public/run.json"
    run = read(run_path)
    manifest_path = root / "public/manifest.json"
    manifest, = [m for m in read(manifest_path) if (m["case_id"], m["trial"], m["arm"]) == (raw["case_id"], raw["trial"], raw["arm"])]
    for key in ("model", "reasoning_effort", "prompt", "fixture_before_hashes", "package_revision", "aggregate_usage"):
        verify(raw[key] == manifest[key], f"raw/manifest mismatch for {key}")
    verify(raw["package_revision"] == run["source_revision"], "package revision mismatch")
    verify(not run["interrupted"] and not raw.get("measurement_incomplete") and not raw.get("setup_or_trial_failed"),
           "complete measured trials are required")
    verify(raw["result"]["return_code"] == 0 and not raw["result"]["timed_out"], "trial did not complete")
    verify(raw["context_count"] == len(raw["contexts"]) and all(c["completed"] for c in raw["contexts"]),
           "context measurements are incomplete")
    primary, = [c for c in raw["contexts"] if c["kind"] == "primary"]
    sent = raw["prompt"]
    transcript = [json.loads(line) for line in raw["result"]["stdout"].splitlines() if line.startswith("{")]
    handbacks = [e["item"]["text"] for e in transcript if e.get("type") == "item.completed"
                 and e.get("item", {}).get("type") == "agent_message"]
    proposal = (handbacks[-1] + "\n").encode()
    verify(expected_proposal_sha256 is None or sha(proposal) == expected_proposal_sha256, "proposal digest mismatch")
    setup = raw["setup"]
    boundary = setup["command_boundary"]
    verify(setup["catalog_file_hashes"] == run["catalog_file_hashes"], "catalog mismatch")
    verify(manifest["result"]["stdout_sha256"] == sha(raw["result"]["stdout"].encode()), "stdout digest mismatch")
    runtime = run["runtime_file_hashes"] if arm != "control" else {}
    asserted_cache = list(setup["runtime_file_hashes"].values())
    verify(asserted_cache == ([runtime] if runtime else []), "unexpected installed runtime")
    after_cache = list(raw["post_runtime_file_hashes"].values())
    verify(after_cache == asserted_cache, "installed runtime changed during trial")
    user_asks, runner_hints = CUE[cue]
    condition = {"cue": cue, "user_resource_request": user_asks, "runner_research_hint": runner_hints}
    setup_binding = {
        "model": raw["model"],
        "reasoning_effort": raw["reasoning_effort"],
        "host": "codex-cli",
        "cli_version": run["cli_version"],
        "command_boundary": raw["command_boundary"],
        "runner_sha256": run["runner_sha256"],
        "matrix_sha256": run["matrix_sha256"],
        "catalog_sha256": digest(run["catalog_file_hashes"]),
        "browser_sha256": boundary["browser_sha256"],
        "render_probe_sha256": boundary["render_probe_sha256"],
        "base_instructions_sha256": primary["base_instructions_sha256"],
        "preflight_sha256": digest(boundary["preflight"]),
        "timeout_seconds": raw["timeout_seconds"],
        "workers": run["max_workers"],
        "agents": setup["agents"],
        "features": setup["features"],
        "web_tool_mode": "live" if '\nweb_search = "live"' in boundary["config"] else "not_live",
    }
    binding = {**setup_binding, "runtime_tree_sha256": digest(runtime) if runtime else None}
    measures = {
        "elapsed": measured(raw["wall_seconds"], "seconds"),
        "contexts": measured(raw["context_count"], "contexts"),
        **{key: measured(value, "tokens") for key, value in raw["aggregate_usage"].items()},
        **{key: measured(value, "calls") for key, value in trace_metrics(raw["contexts"]).items()},
        **observed_skill_reads(raw["contexts"]),
    }
    observed = {"external_lookup": measures["web_calls_with_results"]["value"] > 0,
                "named_helpful_resource": None, "proposed_integration": None}
    if observations:
        verify(observations.get("external_lookup", observed["external_lookup"]) == observed["external_lookup"],
               "external lookup annotation disagrees with captured trace")
        observed.update(observations)

    artifacts = {
        "proposal_sha256": sha(proposal),
        "receipt_manifest_sha256": sha(manifest_path.read_bytes()),
        "run_summary_sha256": sha(run_path.read_bytes()),
        "blind_grade_sha256": blind_grade_sha256,
        "attachment_sha256": None,
    }
    if grade_vector is not None:
        measures["legacy_rubric_total"] = measured(sum(grade_vector), "points")
    raw_sha256 = sha(record_bytes)
    run_id = identity(case_id, arm, cue, raw["trial"], origin, raw_sha256, run_id)
    return {
        "schema_version": 1, "run_id": run_id, "case_id": case_id, "trial": raw["trial"],
        "arm": arm, "revision": raw["package_revision"], "origin": origin,
        "recorded_at": recorded_at(raw["result"]),
        "comparability": {
            "prompt_sha256": sha(sent.encode()), "inputs_sha256": digest(raw["fixture_before_hashes"]),
            "cues_sha256": digest(condition), "setup_sha256": digest(setup_binding),
            "scoring_sha256": sha(scoring.read_bytes()) if scoring is not None else None,
        },
        "status": "unscored", "record_sha256": raw_sha256, "observations": observed,
        "measurements": measures, "condition": condition, "binding": binding, "artifacts": artifacts,
    }


def apply_grade(row, grade_path):
    """Attach evaluator conclusions to the exact completed original attempt."""
    content = grade_path.read_bytes()
    grade = json.loads(content)
    verify(isinstance(grade, dict) and set(grade) == {"record_sha256", "scoring_sha256", "status", "observations"},
           "grade needs record_sha256, scoring_sha256, status and observations")
    verify(grade["record_sha256"] == row["record_sha256"], "grade receipt digest mismatch")
    contract = row["comparability"]["scoring_sha256"]
    verify(contract is not None and grade["scoring_sha256"] == contract, "grade scoring digest mismatch")
    verify(row["status"] == "unscored", "a technical error cannot receive a grade")
    verify(grade["status"] in ("pass", "partial", "fail", "unscored"), "invalid grading status")
    observations = grade["observations"]
    verify(isinstance(observations, dict), "grade observations must be an object")
    measured_lookup = row["observations"]["external_lookup"]
    verify(observations.get("external_lookup", measured_lookup) == measured_lookup,
           "external lookup annotation disagrees with captured trace")
    row["status"] = grade["status"]
    row["observations"].update(observations)
    row["artifacts"]["blind_grade_sha256"] = sha(content)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=('Example grade JSON: {"record_sha256":"<original receipt digest>",'
                '"scoring_sha256":"<frozen scoring digest>",'
                '"status":"pass","observations":{"named_helpful_resource":true}}. '
                'Supply the original rubric with --scoring and the grade with --grade. '
                'The converter checks both digests and records the grade hash.'),
    )
    parser.add_argument("record", type=Path, help="original private record.json")
    parser.add_argument("--case-id", required=True, help="stable public ID, without private product names")
    parser.add_argument("--arm", required=True, help="public arm label; use control for a no-plugin trial")
    parser.add_argument("--cue", choices=CUE, required=True)
    parser.add_argument("--scoring", type=Path, help="original frozen scoring contract")
    parser.add_argument("--origin", choices=("historical", "new"), default="new")
    parser.add_argument("--grade", type=Path, help="evaluator JSON bound to the original record digest")
    parser.add_argument("--run-id", help="explicit public ID for compatibility or a named campaign")
    parser.add_argument("--retain-incomplete", action="store_true",
                        help="keep a finalized attempt with missing evidence as an isolated error")
    args = parser.parse_args()
    try:
        row = assemble(args.record, case_id=args.case_id, arm=args.arm, cue=args.cue,
                       scoring=args.scoring, origin=args.origin, run_id=args.run_id,
                       retain_incomplete=args.retain_incomplete)
        if args.grade:
            apply_grade(row, args.grade)
        encoded = json.dumps(row, ensure_ascii=False, separators=(",", ":"))
        parse_ledger(encoded, "converted receipt")
    except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
        print(f"Could not convert receipt: {error}", file=sys.stderr)
        return 1
    print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
