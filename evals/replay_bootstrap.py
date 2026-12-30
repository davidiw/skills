"""Replay one frozen comparison block, retaining delivery separately from outcome."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from engineering_harness import delivery
from turn_costs import turn_costs
from replay_continuation import complete_trials, records, score
from replay_sandbox import fixture_files
from run_natural_matrix import parse_events


def digest(data):
    return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def assess(source, runs, matrix_name="bootstrap-matrix.json"):
    matrix = json.loads((source / matrix_name).read_text())
    cases = {item["id"]: item for item in json.loads((source / "cases.json").read_text())["cases"]
             if item["id"] in matrix["case_ids"]}
    batches = [records(path, source, cases, matrix, matrix_name) for path in runs]
    plan = batches[0][0]
    for (case, arm, number), (record, fixture) in complete_trials(batches).items():
        runtime = [plan["runtime_file_hashes"]] if arm == "harness" else []
        if (list(record["post_runtime_file_hashes"].values()) != runtime
                or record["setup"]["catalog_file_hashes"] != plan["catalog_file_hashes"]
                or record.get("context_count") != 1 or record.get("setup_or_trial_failed")):
            raise ValueError(f"runtime or context mismatch {case}")
        context, = record["contexts"]
        traces = list((fixture.parent / "codex-home/sessions").rglob("rollout-*.jsonl"))
        if len(traces) != 1:
            raise ValueError(f"expected one rollout for {case}, found {len(traces)}")
        trace = traces[0]
        if not trace.stem.endswith(context["id"]):
            raise ValueError("unexpected rollout")
        files = fixture_files(fixture)
        result = score(record, cases, fixture_files(source / cases[case]["fixture"]), files)
        turns = record["prior_turns"] + [record]
        reads = []
        builder_turn = None
        first_command = None
        first_read_command = None
        for index, turn in enumerate(turns, 1):
            for event in parse_events(turn["result"]["stdout"]):
                item = event.get("item", {})
                if (event.get("type") == "item.started" and item.get("type") == "command_execution"
                        and first_command is None):
                    first_command = (index, item["id"])
                if event.get("type") != "item.completed" or item.get("exit_code") != 0:
                    continue
                output = item.get("aggregated_output") or ""
                if "# Builder Checkpoints" in output and not builder_turn:
                    builder_turn = index
                if "# Using Engineering Harness" in output or "# Using the Skills Harness" in output:
                    if not reads:
                        first_read_command = (index, item["id"])
                    reads.append(index)
        usage = record["aggregate_usage"]
        doc = source.parent / "plugins/engineering-harness/hooks/bootstrap.md"
        expected = doc.read_text().strip() if doc.parent.exists() else None
        if doc.parent.exists() and not expected:
            raise ValueError("missing frozen hook text")
        counts = delivery(trace, expected)
        if len(counts) != len(turns) or None in counts:
            raise ValueError("turn boundaries missing in rollout")
        costs = turn_costs(trace, usage)
        if len(costs) != len(turns):
            raise ValueError("unexpected usage boundaries")
        yield dict(turn_costs=costs, case=case, arm=arm, trial=number, revision=record["package_revision"],
                   fixture=digest(record["fixture_before_hashes"]), runtime=digest(runtime),
                   catalog=digest(plan["catalog_file_hashes"]), runner=plan["runner_sha256"],
                   submission=digest(record["fixture_after_hashes"]), delivery=counts,
                   router_first_command=bool(first_command and first_command == first_read_command),
                   builder_turn=builder_turn, first_read=min(reads, default=0), visibility=context.get("router_visibility"),
                   tokens=usage["uncached_input_tokens"] + usage["output_tokens"],
                   seconds=round(record["wall_seconds"], 1), turns=len(turns), **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="frozen package evals directory")
    parser.add_argument("runs", nargs="+", type=Path, help="original batch followed by retries")
    parser.add_argument("--matrix", choices=["bootstrap-matrix.json", "continuation-matrix.json", "journey-matrix.json"],
                        default="bootstrap-matrix.json")
    args = parser.parse_args()
    for row in assess(args.source, args.runs, args.matrix):
        print(json.dumps(row, sort_keys=True))
