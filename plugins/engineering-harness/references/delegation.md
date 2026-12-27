# Delegated work

Give each write worker one precise assignment: accepted owner and invariant;
allowed scope and exact files/seams; required regression/failure proof;
non-goals and blocked boundaries; a proportional time/token or investigation
budget; and the required result/evidence handback. Give a command worker the
exact command, snapshot, timeout/budget, permitted environment and retained
output. A worker reports useful artifacts, findings, command results, or a
concrete blocker when available; it does not consume turns narrating that it is
waiting.

When the work calls for a separate tester, the builder
hands over the requested outcome, starting conditions and accepted limits.
Before comparing plans, let the tester independently identify the observation
that would decide the outcome and one case that could disprove it. Run that
focused check and reconcile any disagreement. Reuse existing tests and
assignments when they suffice. Ordinary focused tests need no extra role or gate.

Reuse the coordinator’s task record. Carry approved and pending boundaries,
evidence and remaining decisions through later assignments.

When multiple workers change cooperating owners, the coordinator makes one short
composition pass after handback and before any independent adversarial review:
which sequences cross changed owners, and what happens at every transition?
Record one to three highest-risk cross-owner scenarios in the existing stable
review packet, including teardown/re-entry or delayed completion when meaningful,
and point to focused composition regressions. Surface the seams as neutral
reviewer questions, not expected findings. This adds no agent, independent gate,
or review budget. Update the packet only for the changed snapshot or newly
relevant evidence. This execution assignment is not an independent review:
required fresh-review separation still uses the [assurance handoff](assurance-handoff.md).
