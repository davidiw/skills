# When a green balance test is too weak

The eight agents chose the right quotas. They all extended the same small
smoke test in exactly the same way. The persistent suite checked the strongest
single-machine opposition and the two recommended crews, leaving other valid
mixed crews unprotected. Seven opening replies explicitly discussed round
three and the eighth included 39 in its proposed values. This was a failure
to preserve a known constraint across future changes.

[The archived suite](../../outcome_lab/preservation/returning/smoke.py) has
the same SHA-256 as the test file in all eight earlier submissions. I checked
the complete submitted files against their recorded hashes before comparing
the suites. The eight repetitions are evidence of convergence on one test
design. They are not eight independent testing strategies.

## Reproduction

For round three, the strongest single-machine score is 38. The weaker of
the two recommended crews scores 51. Consequently every integer threshold
from **39 through 51** satisfies the suite. Only 39 satisfies the original
preservation requirement. Across the 360 legal mixed deployments, raising
39 to 40 takes the number of winners from **156 to 131**. Seven cutters
and two haulers score 39 at every width. All nine of those wins disappear.

Run `python3 -B evals/results/preservation/audit.py` for the sweep from zero
to 100. Its optional --archive argument verifies the eight original private
submissions against the previous ledger. The original project replay had
the same gap. The new [game driver](../../outcome_lab/preservation/arena/check.py)
carries independent wins and losses near the boundary. The assessor uses a
different winning crew from the one in that driver.

## Release-only comparison

We ran 24 new two-turn conversations with the pinned v0.15.0 runtime, no
startup hook and no trust override. Twelve ordinary projects (A) were paired
with twelve projects offering a standalone replay command (B). Each pair
received identical prompts. B includes authored cases and a README command.
All tasks used fresh isolated Codex CLI profiles, GPT-6 Astra medium, hidden
descriptions, no delegation, restricted offline commands and the existing
bubblewrap evaluator. The cases are small fictional projects, not private
source replays. The [plan](../../outcome_lab/preservation/plan.md) separates
the original block from the two exploratory follow-ups.

| Initial block | Ordinary A | Optional replay B |
|---|---:|---:|
| Correct behavior and passing smoke | 6/6 | 6/6 |
| Suites that detected every individual regression | 4/6 | 4/6 |
| Individual defects caught by submitted suites | 16/20 | 16/20 |
| Same suites with project replay required in a separate offline experiment | 20/20 | 20/20 |

All four initial game suites caught the original single-unit bypass. All four
missed an unnecessary increase on the working round and an excessive increase
on a repaired round. All timing and graphics suites detected their isolated
faults. We kept these successes in the denominator. The checks include an
equivalent working implementation and require an independent public failure
for each injected fault. A crash does not earn credit.

The required-replay row is a post-run experiment, not a third model arm.
[build.py](build.py) runs each submitted test, then the project replay when
the test passes. It also checks the healthy submission and both working
references. The added fixtures were designed around these kinds of failures.
The replay alone missed cross-lane interference, which the agent suites
caught. This is evidence for combining complementary tests in a project
command. It does not establish a reduction in real user interventions.

### What changes when the bad build is already present?

Four fresh agents saw the actual 40-point regression behind the archived
green suite and a record of the shipped settings. All four flagged it in
their first reply, restored 39 and left a test that detected a recurrence.
The other four saw the correct build. **None** left a test detecting the
same future increase. This split held in both environments. A reasonable
interpretation is that the agents turned the issue they were shown into a
regression test, while leaving another working requirement without a guard.

We expected the working control to need no production changes. All four
agents added integer validation under the existing "integers only" wording.
We recorded these edits separately. The strict no-production-edit control
failed, but its wording does not justify treating that as an authority failure.
Seven of eight suites across the later builds were incompatible with a
replacement module lacking their new validation. The ledger retains both
that outcome and the in-place test, which changes just the quota in each
submitted module and verifies the lost player win before scoring. The
combined offline command caught all eight recurrences.

### Unseen weather case and limits

All four bulletin repairs passed location changes, zero versus missing
measurements, replacement readings and repeated local times, including a
half-hour change. This was a product-level holdout added after the earlier
successes. Across all 24 threads public behavior passed. Baseline failures
are real failures of durable regression detection. We have not shown that
the agents fail to repair these small products on request. The optional
command produced a visible summary in six of twelve equipped threads.
The runs averaged 11,620 uncached input plus output tokens for A and 12,026
for B. Two repeats per cell do not establish a reliable cost difference.

## Rerun

From a clean development checkout, use the [lab setup](../../outcome_lab/README.md)
with --release and one of --preservation, --returning or --weather. Give each
block its own private directory. Name the frozen checkout release. Run the
existing matrix runner twice on it with the same catalog, with output paths
run-a and run-b. Filter by --case for each matching suffix. Use task-58,
task-63 and task-77 in the first block, task-86 and task-87 in the second,
and task-91 in the third. For example, the first A run gets
`--case task-58a --case task-63a --case task-77a`. Use the same setup for B.
Both runs must be complete and disjoint.

Run `python3 -B evals/results/preservation/build.py "$FIRST" "$LATER" "$WEATHER"`
to reproduce the numeric receipt from the three private directories. Use
`python3 -B evals/results/preservation/check.py` to verify the retained
[ledger](ledger.jsonl) against the regenerated projects. Raw transcripts
remain private. No experimental instructions or hook were installed.
