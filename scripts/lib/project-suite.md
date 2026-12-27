# Make a preservation check part of the normal command

Use the project's existing test framework. Prefer a native assertion when the
public behavior is easy to exercise directly. For an existing Python replay,
place project_suite.py on the test import path and register a method in a
discovered test module. Save the two-case [example](README.md) as check.py
and register it alongside that file in test_project.py.

```python
from pathlib import Path
import unittest
from project_suite import assert_replay

class ProjectTests(unittest.TestCase):
    def test_preservation(self):
        assert_replay(Path(__file__).with_name("check.py"), cases=2)
```

Put outcome_check.py beside check.py or on the child interpreter's
PYTHONPATH. Changes to the parent's sys.path do not carry over. Reserve
standard output for JSON report lines and send diagnostics to standard
error. Use only synthetic, non-sensitive data in both streams.

Run `python3 -m unittest` from the project root. The child runs separately
and must finish within 30 seconds by default. Treat missing or unavailable
observations as an incomplete test. Keep device-only observations in the
applicable device lane. Review case identities and the independent expected
values in the driver. The helper trusts that driver and checks completion
and case count. A same-size replacement is still a change to review.

Keep a working example near the boundary as well as the original failure.
Verify the normal command accepts an equivalent implementation and goes
red for the particular loss the user would notice. Revisit the examples
when the intended behavior changes.
