# Focused iteration proof

State the user-visible promise before implementation and prove it early during
iteration at its actual failure seam, independently of the proposed mechanism.
Before independent readiness review, complete that focused proof. Record the promise,
the production composition and defaults that reach it, the focused command or
observation, and any prerequisite that remains unproven. For a flow crossing
owners or configuration, exercise the real production assembly/default path and
the relevant alternate state; a component test or a fixture-only injection does
not establish that composition.

When a claim depends on packaged startup, rendered deployment configuration or
a UI/API connection, cover that entrypoint rather than rebuilding its wiring in
the fixture. Use existing harnesses and keep simulated providers at their external
boundary. Separate local composition evidence from deployed/external proof.

When using a benchmark or replay to qualify a product path, compare its effective
producer, inputs and material policy with a request observed at the application's
normal entry point. Name intentional experimental differences and limit the claim
accordingly. For a journey split across changes, follow the same item or operation
to the promised user-visible result. Include retry or fresh readback when the
promise depends on it.

When the product summarizes or recommends from records, exercise the output
users receive. Check material claims against the right source, subject and
time window, and check that useful supported information survives. Include a
mixed input with both supportable and unsupported claims and an independent
example beyond the ones used to tune the fix. Report unsupported claims and
lost useful content separately. Replaying a recorded provider response
qualifies the handling of those examples; qualify live model quality with a
representative provider evaluation when the request calls for that claim.

If a consequential proof method is unsettled, check how the project tests
nearby behavior. For a remaining tooling question, consult the tool's primary
documentation or maintained open-source implementation within the available
execution boundary. Run a small probe that can distinguish the expected result
from a plausible failure before relying on the method. Use a known focused
check directly when it already answers the question.

Do not make a prerequisite appear true by enabling it only in the test fixture
when whether production supplies it is part of the claim (for example, fixture
login, a feature flag, provider availability, or configuration). Test setup may
model an accepted prerequisite, but the evidence must identify it and separately
prove or leave pending the production path that supplies it. Add negative
boundary cases from the stated assumptions, and demonstrate their sensitivity
with an old-code failure or a bounded mutation when practical. A browser,
end-to-end harness, or new test framework is not a default requirement for a
local fix; use the smallest existing proof that reaches the seam.
When a focused command can run locally, execute the failing case rather than
inferring failure from source inspection. If sensitivity cannot be exercised,
record that gap rather than claiming the proof complete.
The failure must reach the intended assertion, not fail at compilation or setup.
Restore the candidate and retain the passing result with the negative evidence;
do not mutate live systems for sensitivity checks.

## Broad regression

Run broad regression after corrections close and the candidate is frozen
for final acceptance. Run earlier only for a user-requested diagnostic or
a required user or repository pre-PR gate. An early PR carries focused proof
and pending final gates. It grants no merge authority. Bind acceptance to
the [evidence contract](evidence-contract.md).
