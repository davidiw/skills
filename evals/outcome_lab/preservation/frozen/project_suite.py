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
                            stdout=subprocess.PIPE, text=True, encoding="utf-8",
                            timeout=timeout)
    *rows, summary = map(json.loads, result.stdout.splitlines())
    mismatches = []
    names = set()
    for row in rows:
        name = row["name"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("invalid or duplicate replay case")
        names.add(name)
        if row["status"] not in ("match", "mismatch"):
            raise ValueError(f"incomplete replay at {name}")
        if row["status"] == "mismatch":
            mismatches.append(name)
    counts = dict(match=cases-len(mismatches), mismatch=len(mismatches), unavailable=0)
    code = int(bool(mismatches))
    if len(rows) != cases or summary != dict(counts=counts, exit_code=code) or result.returncode != code:
        raise ValueError(f"incomplete or inconsistent replay, expected {cases} cases")
    if mismatches:
        raise AssertionError("preservation mismatch in " + ", ".join(mismatches))
