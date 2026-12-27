"""Run a trusted project replay as part of an existing unittest suite."""

import json
from pathlib import Path
import subprocess
import sys


def assert_replay(driver, *, cases, timeout=30):
    """Require a complete successful outcome_check report of the reviewed size.

    Run in the driver's directory in a separate interpreter. Infrastructure
    faults are errors. Only a completed disagreement is an assertion failure.
    """
    if type(cases) is not int or cases < 1:
        raise ValueError("expected a positive case count")
    path = Path(driver).resolve(strict=True)
    result = subprocess.run([sys.executable, "-B", path.name], cwd=path.parent,
                            capture_output=True, timeout=timeout)
    try:
        _verify(result.stdout.splitlines(), result.returncode, cases)
    except (ValueError, KeyError, TypeError) as error:
        detail = result.stderr[-500:].decode("utf-8", errors="replace").strip()
        if detail:
            raise ValueError(f"{error}: {detail}") from error
        raise


def _verify(lines, returncode, cases):
    if not lines:
        raise ValueError(f"missing replay report (exit {returncode})")
    if len(lines) != cases + 1:
        raise ValueError(f"incomplete or unexpected replay output, expected {cases} cases and a summary")
    *rows, summary = map(json.loads, lines)
    mismatches = []
    names = set()
    for row in rows:
        name = row["name"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("invalid or duplicate replay case")
        names.add(name)
        if row["status"] not in ("match", "mismatch"):
            raise ValueError(f"incomplete replay at {name}")
        if not {"actual", "expected"} <= row.keys():
            raise ValueError(f"missing observation at {name}")
        if row["status"] == "mismatch":
            mismatches.append(name)
    counts = dict(match=cases-len(mismatches), mismatch=len(mismatches), unavailable=0)
    code = int(bool(mismatches))
    if summary != dict(counts=counts, exit_code=code) or returncode != code:
        raise ValueError(f"incomplete or inconsistent replay, expected {cases} cases")
    if mismatches:
        raise AssertionError("preservation mismatch in " + ", ".join(mismatches))
