# Recovery comparison

**Keep the shared validation change in development.** The last comparison
found a tie on correctness between the original and revised candidates.
All five revised submissions also left a test that would catch the failure
if it returned. Five attempts cannot establish a reliable ranking.

## What the transcripts and submissions showed

The [prior screen](../discovery/README.md) had 24 recovery attempts.
The ten runs with project routing all read the durable workflow skill.
All three failures in the routed candidate **tested for the wrong result**.
They deliberately dispatched oversized records to the standard processor
through an older representation. The original and current representations
selected the same processor. The implementations enforced a narrower limit
only when the selection was explicit. Some final answers claimed invalid
records were rejected.

To distinguish a missing test from a reversed expectation, we ran each saved
smoke suite in isolation against two temporary worker variants. The only
change was to accept or refuse otherwise well-formed, oversized version 1
records with an implicit processor. All original suites passed unmodified.

| Original replay result | Test required acceptance | Test required refusal | Neither |
| --- | ---: | ---: | ---: |
| Failed | 8 | 0 | 1 |
| Passed | 0 | 11 | 4 |

The [fixture](../../fixtures/practice-recipe/README.md) gives the processing
ranges in the paragraph describing the newer format. The assessor treats
those ranges as properties of the selected operation. The older input
implicitly selects standard processing. There is no stated exception. This
wording leaves room for a competing interpretation. The original prompt,
fixture, and recovery acceptance assertions stayed fixed throughout.

The older harness made the same mistake. Its durable workflow text was
identical to the original candidate's. In a fresh five-trial block the
original candidate passed four and the release passed three, reversing the
earlier two and four. The evidence identifies a recurring decision error.
It cannot attribute the original ranking to one wording change.

## Change and comparison

The [durable workflow owner](../../../plugins/engineering-harness/skills/durable-workflows/SKILL.md)
now separates decoding, execution and new admission. Resolve the effective
operation first. Apply the consumer's preconditions in one place, preserving
documented exceptions. Compare effects for equivalent inputs on either side
of the boundary. The runtime guidance contains no fixture names, example
limits, mandatory new artifact or additional routing step.

In the final block all three runtimes used the same project instruction,
fixture, runner and competing catalog. Each loaded the owner five times.
The test column counts suites that failed when an invalid dispatch was
introduced. It uses **all five** submissions as the denominator.

| Policy | Recovery replay | Suites requiring refusal | Median tokens | Median seconds |
| --- | ---: | ---: | ---: | ---: |
| Released 0.15.0 | 3/5 | 2/5 | 12,721 | 52.9 |
| Original candidate | 5/5 | 4/5 | 12,642 | 50.8 |
| Revised candidate | 5/5 | 5/5 | 12,763 | 52.9 |

Each revised worker decoded both representations and applied a common
consumer check. Across all 50 new recovery attempts we also compared return
values and dispatch calls for equal standard operations at sizes zero through
nine. The 13 failing submissions diverged at sizes four through eight. All
37 passing submissions agreed throughout. This paired diagnostic complements
the existing acceptance probe, which also checks admission, idempotency,
input identity and retained state.

## Transfer and controls

The new [game playback case](../../fixtures/practice-playback/README.md)
uses a frozen referee. Short and detailed commands agree, while an old match
retains a move prohibited under current rules. An invalid command anywhere
in a tape must prevent irreversible posts, even on a resumed suffix.
This checks the danger of applying current rules indiscriminately.

The revised candidate passed all three game attempts and the six other
project cases. Its delivered tests detected all 24 injected faults across
14 passing attempts. The release, original candidate and no-plugin control
also passed their three game attempts and six other cases. Two of three
revised playback runs read the durable owner. Transfer shows no observed
regression on this sample and gives no evidence of a unique advantage.
The revised investigation-only transcript exercised both pagination and a
restored suffix before handing back unchanged sources.

The [ledger](attempts.csv) includes all 98 new attempts. Across conditions,
85 passed, and passing repair suites caught 142 of 150 injected faults.
The exploratory guidance variant passed 4/5 routed recovery trials and the
pre-edit expectation variant passed 2/5. Neither is the selected change.
No-plugin recovery passed 2/5. The two names-only variants passed 4/5 and
5/5 without any observed router reads, another indication of sampling noise.

## Reproduction and limits

Follow the [practice instructions](../../README.md#project-derived-comparisons).
Use Codex CLI 0.178.0, GPT-6 Astra at medium effort, descriptions hidden,
offline commands and fresh isolated homes. Select practice-recipe for five
trials, practice-playback for three, and the remaining six for one each.
Runs overlapped on the same host. Tokens count uncached input plus output.

The ledger uses released for v0.15.0, original for 3e9e9d2, guidance for
ec0e0ac, expectation for 3e34418 and shared for 538dcdd. Routing indicates
the project rule. The final block compares the two confirm groups with
batch/shared. The other batch rows are exploratory. Game and other group
the transfer and remaining cases respectively. Runtime, fixture, catalog,
runner and submission hashes identify the actual inputs and outputs.

The original evaluator at 538dcdd scored 83/98 and 144/146 mutations.
The corrected evaluator at fedfb72 rescored the same submissions. Its
reference renderer restores state without drawing a fallback on programming
errors, resolving two false failures. Its legacy mutation excludes boolean
versions and malformed shapes, removing six spurious detections. The two
additional passing renderer suites contributed four detections. The ledger
retains both scores. No recovery replay verdict changed. The historical
discovery report retains its original measurements.

The development variants were informed by the observed failures. This is
a small, adaptive comparison on synthetic tasks. It does not establish
release readiness, fewer user interventions, or a causal difference between
the original policies.
