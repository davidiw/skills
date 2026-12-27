# Checking observable behavior locally

[The comparison helper](outcome_check.py) is optional Python code. It has no
plugin, network, installation or background service dependency. It is intended
for trusted project code and synthetic data. Add a project check to the normal
test entry point when useful. Avoid real accounts and sensitive output.

A good check drives the product through its public interface and gets its answer
from a different source. Include a working case and a neighboring input where a
plausible wrong implementation gives a different answer. For example, a project
that publishes daily counts could keep this beside its regular tests.

```python
from outcome_check import check
from counter import publish

def exercise(events):
    return publish(events)["total"]

cases = [
    ("ordinary", [{"id": 1, "amount": 4}]),
    ("redelivery", [{"id": 1, "amount": 4}, {"id": 1, "amount": 4}]),
]

if __name__ == "__main__":
    raise SystemExit(check(cases, lambda events: 4, exercise))
```

In this example the independent order book contains exactly four units in
both cases. Run with the library on the Python path. A project adapter can
also raise Unavailable from the observation function for a missing capability.
Do not replace a required hardware measurement with a simulated success.

Named inputs, observations and targets use native JSON values. Dictionary
order is ignored. Types and numeric representations are strict. Normalize
rounding or units in the adapter according to the product contract. The
expected and observed callbacks receive independent input copies. They still
share a process, so give each case a fresh product state unless the full
sequence is itself the case.

Only a complete final JSON summary and exit 0 establish agreement for the
listed inputs. Exit 1 with a summary indicates discrepancies. Exit 2 with a
summary means at least one observation was unavailable, even if others failed.
Exceptions or a missing summary are execution errors. Keep every required
case in the input inventory. A comparison cannot prove an unlisted scenario.
