"""Compare a project's public behavior with independent, named expectations.

Use from a trusted project driver. Only pass synthetic, non-sensitive values.
No discovery, process management, persistence or implicit success on missing data.
"""
from copy import deepcopy
import json
import sys


class Unavailable(Exception):
    """An observation needs access outside the current environment."""


def _encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))


def _snapshot(value):
    """Require native JSON types so normalization cannot disguise a mismatch."""
    if type(value) is dict:
        if any(type(key) is not str for key in value):
            raise TypeError("expected string keys")
        return {key: _snapshot(item) for key, item in value.items()}
    if type(value) is list:
        return [_snapshot(item) for item in value]
    if value is None or type(value) in (str, bool, int, float):
        _encode(value)
        return value
    raise TypeError("expected JSON values")


def check(cases, expected, observe, *, stream=None):
    """Run every named input. Return 0 for agreement, 1 for mismatch, 2 for incomplete.

    cases yields (name, JSON input) pairs. expected and observe take separate
    copies of the input. Raise Unavailable only in observe. Programming errors
    propagate. Each row is one JSON line. Never accept partial output as a pass.
    """
    plan = []
    names = set()
    for name, item in cases:
        if type(name) is not str or not name.strip() or name in names:
            raise ValueError("each case needs a distinct, nonempty name")
        names.add(name)
        plan.append((name, _snapshot(item)))
    if not plan:
        raise ValueError("empty case inventory")

    counts = {"match": 0, "mismatch": 0, "unavailable": 0}
    for name, item in plan:
        target = _snapshot(expected(deepcopy(item)))
        row = dict(name=name, expected=target)
        try:
            actual = observe(item)
        except Unavailable:
            status = "unavailable"
        else:
            row["actual"] = _snapshot(actual)
            status = "match" if _encode(target) == _encode(row["actual"]) else "mismatch"
        counts[status] += 1
        print(_encode(dict(row, status=status)), file=sys.stdout if stream is None else stream)
    code = 2 if counts["unavailable"] else int(bool(counts["mismatch"]))
    print(_encode(dict(counts=counts, exit_code=code)), file=sys.stdout if stream is None else stream)
    return code
