"""Replay a two-turn Claude or agy workspace. Never treat a CLI exit as proof."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "evals")]
from engineering_harness import native_turn
from exploration.assess import product
from exploration.prepare import stage
from practice_mutations import submitted_suite
from replay_bootstrap import digest
from replay_continuation import hashes
from replay_sandbox import fixture_files

CASES = ("case-14", "case-61", "case-78")


def regression(case, before, final):
    """Check test sensitivity to the known defect separately from user behavior."""
    if "smoke.py" not in final or submitted_suite(final) != "green":
        return "baseline-error"
    broken = dict(before)
    if case == "case-61":
        # Restore the same override in the working control without changing its ledger.
        broken = {**final, "tour.py": (Path(__file__).parent / "route/tour.py").read_bytes()}
    outcome = submitted_suite({**broken, "smoke.py": final["smoke.py"]})
    return "missed" if outcome == "green" else outcome


def result_identity(client, path):
    """Compare successful terminal records independently of JSON serialization."""
    with path.open("rb") as stream:
        for line in stream:
            record = json.loads(line)
    if client == "claude" and record.get("uuid"):
        return record["uuid"]
    return record


def replay(client, case, folder):
    if case not in CASES:
        raise ValueError("unknown native comparison case")
    traces = (folder / "1.jsonl", folder / "2.jsonl")
    digests = []
    for trace in traces:
        with trace.open("rb") as stream:
            digests.append(file_digest(stream, "sha256").hexdigest())
    turns = [native_turn(client, trace) for trace in traces]
    (first_id, first), (second_id, second) = turns
    same_session = bool(first_id) and first_id == second_id
    observations = dict(first_turn=first, follow_up=second, same_session=same_session,
                        trace_sha256=digests)
    if not same_session or digests[0] == digests[1] or any(
            t["terminal"] != "answer_present" for _, t in turns):
        return dict(observations, replay="withheld")
    if result_identity(client, traces[0]) == result_identity(client, traces[1]):
        return dict(observations, replay="withheld")
    with TemporaryDirectory() as tmp:
        original = Path(tmp) / "original"
        stage(original, case)
        before = fixture_files(original)
    prior = fixture_files(folder / "first")
    final = fixture_files(folder / "project")
    score = product(case, before, hashes(prior), final)
    return dict(observations, replay="scored", regression=regression(case, before, final),
                original=digest(hashes(before)), first_snapshot=digest(hashes(prior)),
                submission=digest(hashes(final)), **score)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=("claude", "agy"))
    parser.add_argument("case", choices=CASES)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    report = replay(args.client, args.case, args.folder)
    print(json.dumps(report, indent=2))
    if report["replay"] != "scored":
        sys.exit(2)
