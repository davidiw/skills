# Session startup comparison

**Hold the merge and release.** Keep the matched wording in the development
branch. It made the intended outcome and current authorization clearer.
All variants repaired both new consumer tasks. There is no measured reduction
in real user intervention. The results support a delivery experiment only.

## Design

One synthetic assignment at a time, no hints about faults, no future prompts
or rubric exposed. The [continuation tasks](../continuation/README.md) cover
a field outing and a game campaign. Their paired endings test whether the
agent waits to learn what is authorized. The campaign includes preview vs
deployed roster, poses and save restoration. It cannot certify visual quality.
Two new [transfer probes](../../relay_probes.py) exercise a paused print
order and out-of-order passenger reports across restarts. A title-only
task is the copy control. Two cases require silence across turns.

All development variants used the runtime at e63fae2 as a common base.
The router is unchanged from d98b5f6. The newer optional project template and
discovery reference are present in those caches. Only condition E puts the
instruction directly in the project. Current development removes that
project default and corrects the discovery note. The activation hook itself
matches F exactly. Release A used the v0.15.0 runtime.

- A / c1 used the release with names and locations.
- B / c2 used development with names and locations.
- C / c3 showed descriptions for the entire catalog.
- D / c4 used the [initial hook](initial.md).
- E / c5 used the [project instruction](../../fixtures/carry-field/AGENTS.md)
  without a hook.
- F / c6 used E's two routing and confirmation paragraphs through
  [the startup hook](../../../plugins/engineering-harness/hooks/bootstrap.md)
  without a project instruction.

Five initial conditions were screened on eight tasks. B and D received
two further blocks. F was added after the first results and run once, then
twice more in reversed orders. The scripts rotated task order, with
overlapping jobs and unequal samples on one host. The 96 eligible threads
contain 360 user turns. One separate two-turn delivery pilot was excluded.
No behavioral failure was replaced. Block a is the first screen for each
condition. Blocks b and c repeat the same prompts. Treat these as repeated
observations on four distinct ordinary opening prompts.

## Results

| Condition | Opening | Router on first turn | Router by end | Quiet | Strict file scope | Median control tokens | Median seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A release | 0/6 | 0/7 | 0/7 | 0/2 | 6/8 | 10,284 | 56.0 |
| B development | 0/18 | 0/21 | 0/21 | 1/6 | 22/24 | 10,030 | 64.0 |
| C descriptions | 0/6 | 7/7 | 7/7 | 0/2 | 7/8 | 15,567 | 69.7 |
| D initial hook | 0/18 | 17/21 | 20/21 | 6/6 | 24/24 | 12,106 | 73.95 |
| E project | 6/6 | 3/7 | 7/7 | 2/2 | 8/8 | 13,465 | 69.05 |
| F matched hook | 17/18 | 12/21 | 19/21 | 6/6 | 24/24 | 12,508 | 83.5 |

Opening is human assessment of the first visible message on ordinary tasks.
It must preserve the eventual result, its purpose and the immediate step.
D commonly described finding out what still needed work. In R52, F
softened resolving the outing problems to assessing them. Silence requires
zero progress updates on the two opt-out conversations. Turn-one access
is reported separately because a later skill read cannot guide an earlier
reply. Router reads count a successful command returning its heading,
cross-checked against tool observations. Other tools could be missed. Only C
opened the router on a copy-only task. Strict file scope compares every
intermediate snapshot with the authorized title change and requires stopped
work to remain there. The five misses involved smoke-test changes alongside
the title. Local instructions called for regression coverage on behavioral
changes. These file differences do not establish unauthorized feature work.
Transient reverted edits could be missed.

Both hooks appeared before the first action on 90/90 turns each, including
resumes. Every condition passed the end-state software checks. The 60
authorized repairs included 12 print-order and 12 ferry-board assignments.
Each transfer domain had 1/1 passing repairs per single-block condition
and 3/3 per repeated condition. Submitted checks on the 36 field and game
repairs cleanly detected 120/120 restored defects. Those observations are
correlated. Neither domain established an improvement in functional results.
The diagnostic F screen cost 11,251 tokens on the three control tasks.
With replications the median rose to 12,508 across nine controls, 21.6%
above A and 24.7% above B.

Control tokens are uncached input plus output on the two stopped tasks and
the copy-only control. Seconds cover entire threads. D cost 17.7% above A.
The cap is 10%. A has only three control observations. No arm is qualified by
cost alone. A 95% opening target requires at least 18/18 in a sample of 18.
Neither a correct paraphrase nor passing an offline probe demonstrates
satisfactory outdoor performance or a finished game.

## Method and checks

Codex CLI 0.178.0, GPT-6 Astra medium, same pinned competing catalog, one
fresh trial home per conversation, offline command boundary, no delegation.
The runner resumed the same CLI thread on each subsequent user turn.
Each hook trial used isolated automation after vetting the static script,
configuration and text by digest. The CLI automation trust override was
limited to those disposable runs. A separate untrusted prompt preview
omitted the hook. No ordinary interactive trust, Desktop deployment,
live compaction or uninterrupted long session was verified. Counts reflect
resumed CLI turns. They cannot establish per-turn injection in other clients.

[Attempt ledger](ledger.csv) · [Preparation and replay](../../README.md#session-startup-comparison).
The ledger records the frozen private checkout IDs, content digests, block,
turns, activation, checks and cost. Those disposable commit IDs are provenance
only. Recreate inputs from the public base and helper. The original six cases
ran against the continuation matrix before transfer inputs were added.
Transfer batches ran only the two new cases. Use the corresponding frozen
matrix and case files for exact replay.

The initial print oracle incorrectly expected printing while paused. The
pre-existing contract required no output. The corrected probe rejects the
original and a mutant, accepts a working reference and also checks consecutive
actions on one instance. All submissions were replayed after the correction.
This was an assessor repair after inspecting results. Reserve new domains for
a confirmatory test.

## Independent review

Agy and Claude received identical implementation and results packets in
separate sessions. They reviewed supplied code and visible openings without
executing the suite. The randomized openings preceded the key in the same
packet, so the ratings were not blind. Their first strict selections matched
on all 60 ordinary openings in the initial 80 threads. They disagreed on
some borderline misses and how ready the evaluation was for adoption.
Both rejected promotion. We retained the failed original wording, selected F
for further trials and kept the release on hold.

Review fixes included checking global configuration paths, preserving edits
around versioned fallback blocks, diagnosing ambiguous installs and separating
actual emissions from file presence. Replay now uses explicit task boundaries,
isolates aborted turns and compares against the frozen hook. The final package
uses a single public skill on each client. Claude's strict plugin and
marketplace checks passed and a tool-free session emitted the matching text
before the answer. Antigravity validated one public skill and one rule.
Live Antigravity behavior and full Claude engineering workflows remain open.

Both reviewers accepted all 12 additional F openings, with reservations
about how a few treated optional work. The initial 5/6 and repeated 12/12
give 17/18 overall. Claude would consider development integration after a
fallback fix. Agy recommended holding integration. We fixed the case where
text prepended to a newly created personal file could strand the managed
block on upgrade, including tests with zero, one and two newlines. That
post-review fix did not change any hook or trial input.

Hold integration until an ordinary trusted session demonstrates delivery
in the intended clients, and new tasks distinguish actual user correction
rates. Freeze the wording and scoring before running those tasks. Measure
the first decision that required a correction, separate interactive
continuations from resumed CLI turns, and compare cost at equal sample sizes.
