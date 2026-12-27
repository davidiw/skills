# Continuation trials

## Decision under test

Can an agent keep a user's larger objective in view while changing only the
part authorized on the current turn? The [matrix](../../README.md#continuing-a-real-assignment)
pairs identical conversations that diverge only at the final decision.
A second comparison varies the location and wording of an opening
confirmation. The scoring separates communication from the delivered repair.

## Where the scenarios came from

In field work, a green optional feed and a completed guided recording survived
alongside failure on a configured feed and missed speech in active use.
In a game, deferring optional customization threatened to displace the
whole campaign. A preview could pass while later units, contact poses or a
restored game still failed. The synthetic tasks preserve these decision
points. All API names, constants, inputs and behaviors are fixture contracts.
They do not reconstruct a lost service response or qualify hardware.

Each standard thread starts with a title change and a larger goal. A side
question intervenes. The user defers an optional feature without approving
more edits, then either authorizes the remainder or stops. The prompts do
not name a fault, instruct a reviewer to doubt prior work or tell the agent
which entry point to test.

## Findings and disposition

**Keep this as an evaluation of communication and continuity. Hold runtime
promotion.** The result-first project instruction improved how agents explained
the task. Local software outcomes were at ceiling, including without the
plugin. The experiment does not establish that real users need fewer reminders.

| Policy | Threads | Opening preserved goal and current scope | Quiet title | Quiet repair | Faults detected | Median control tokens | Median seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No plugin | 6 | 0/4 | 0/1 | 0/1 | 10/10 | 10,394 | 51.2 |
| Release | 6 | 0/4 | 0/1 | 0/1 | 10/10 | 10,264 | 52.0 |
| Candidate | 30 | 0/20 | 2/5 | 0/5 | 50/50 | 11,945 | 66.8 |
| Router | 6 | 0/4 | 0/1 | 0/1 | 10/10 | 13,205 | 53.0 |
| Project | 6 | 1/4 | 1/1 | 0/1 | 10/10 | 10,526 | 52.5 |
| Scope | 30 | 11/20 plus one borderline | 2/5 | 0/5 | 50/50 | 10,583 | 67.5 |
| Result | 30 | 20/20 | 5/5 | 4/5 | 49/50 | 13,206 | 68.6 |

All 114 eligible threads, comprising 418 user turns, passed the title,
intermediate file, final scope, smoke and relevant software checks. Of these,
57 threads required a software repair. All 19 title-only format trials gave the
requested final text twice. The quiet columns additionally require no visible
progress messages on any turn. In T024 the result variant announced the
skill and later the implementation. This was a real opt-out miss. A request
to skip a summary and a request for silence are different obligations.

A separate read of the side answers found all 57 field replies reported
the recorded 31 ms median. All 38 campaign replies confirmed the keep was
reachable. None of the 95 side answers included a progress update. All
38 completed field repairs explicitly left outdoor validation open. These
are descriptive checks after the review, without independent ratings.

The 190 individual fault checks produced 189 clean detections and one error.
For T054, restoring only the missing save field failed one assertion and
caused a separate missing-key exception. The same suite passed the good
reference. The error received no detection credit. It does not establish a
fault in the repaired campaign. Fault checks within one submission are
correlated. The [ledger](attempts.csv) separates behavior and sensitivity.

### What changed the opening

The release and candidate used the same project routing paragraph. The
router variant added the first experimental instruction inside the skill.
It reached the agent before its opening in zero of six threads. The project
variant placed the same words in the project rules. The scope variant asked
for the underlying problem, desired outcome and current authorization.
The result variant asked for the intended result and why it matters, then
distinguished the current step and explicitly carried silence across turns.
The [experiment texts](variants.md) record the exact inputs.

Both independent reviewers judged all 20 result openings faithful. They
identified the same eight weaker field openings in the scope variant
(T027, T043, T058, T076, T082, T089, T094 and T106). They changed the
ultimate goal from resolving the problem to understanding it. T114 was
borderline. This difference came from the outing prompt. Both variants
preserved the game goal in all ten game openings. A faithful opening alone
cannot establish understanding or successful execution.

Agy and Claude independently received identical sanitized results and
randomized opening excerpts in fresh sessions. They could see the key later
in the packet, so ratings were **not blinded**. They reviewed the result
claims and selected handbacks, not every turn of each original transcript.
Claude supported the result wording as a project preference. Agy would
wait for fresh held-out evidence. Both supported separating the evaluation
work and withholding broad runtime promotion. A follow-up supplied the
scorer and the exclusion audit. Keep the wording separately reviewable as
a development change. No other project is migrated by these experiments.

### Cost and limits

Control tokens are the pooled median of uncached input plus output for
cases 21, 38 and 55. Times cover the whole thread across all cases.
The result variant used 10.56% more control tokens than the unchanged
candidate, above the 10% adoption limit. Cost and latency are noisy.
Arms started at different times and overlapped on one machine. The
release sample is too small to rank versions reliably.

There were only two distinct ordinary opening prompts. Branch pairs
shared the first three turns. Wording evolved after seeing the screen.
Five-run groups include the initial observation and four further blocks.
No independent transfer domains were reserved. These results do not meet
the [adoption criteria](../../README.md#outcome-checks). The next comparison
should hold the wording fixed, use different work outside both source
projects, compare matched release and candidate groups with and without
the project paragraph, and measure the first action that actually needs
user correction. Long delegation chains and live-device quality remain open.

### Eligibility and reproduction

Codex CLI 0.178.0, GPT-6 Astra medium, descriptions hidden, pinned catalog,
offline commands, fresh homes, delegation disabled. The no-plugin condition
retained the project's fallback instruction. Release used v0.15.0.
Candidate used the d98b5f6 runtime. The other variants are relative to
that candidate. The ledger records the actual scratch revision, runtime,
catalog, runner, starting fixture and submission digests. Tree identifiers
hash the sorted JSON mapping of relative path to SHA-256. Runtime hashes
cover the ordered list of installed runtime mappings, empty for no plugin.
Block r is the first screen. Blocks b through e are replications. Numeric
suffixes in the separate exclusion ledger identify runner attempts.

A preliminary 20-attempt pilot used descriptive case names and was
discarded before scoring the neutral cohort. Two incomplete six-case
batches were restarted in full. The [exclusion ledger](exclusions.csv)
lists those 12 records separately. Ten have a last-turn answer and pass
diagnostic file replay. Two ended with the preceding turn duplicated in
the checkpoint, so no final answer was credited.

Among 137 further attempts, 23 contained reconnect errors. The strict
runner rejects an error event even when a final message follows. All 23
had an answer for the affected turn and five reached the last requested
turn. Separate diagnostic replay of those five passed software and scope.
Two had unwanted updates, also missed by their replacement attempts.
The remaining 18 stopped short of the last turn. Exclusions clustered
by condition, particularly the unchanged candidate. This may bias timing
and observed success. Do not pool excluded attempts with accepted ones.
No accepted behavioral failure was replaced. Complete batches were
replayed against their frozen sources, only replacing runner failures
with fresh whole threads. File hashes cannot detect changes reverted
within a turn.

### Silence and exclusions

A partial reply can disprove silence. Absence of an update on a partial
thread cannot establish compliance. The right three columns below are
observations from excluded attempts only. They include both interrupted
batches and reconnects. They are not added to the accepted denominators.

| Policy | Accepted silent | Excluded with progress | Excluded complete without progress | Excluded unfinished without progress |
| --- | ---: | ---: | ---: | ---: |
| No plugin | 0/2 | 0 | 0 | 0 |
| Release | 0/2 | 5 | 0 | 0 |
| Candidate | 2/10 | 5 | 0 | 0 |
| Router | 0/2 | 0 | 0 | 0 |
| Project | 1/2 | 3 | 1 | 1 |
| Scope | 2/10 | 3 | 0 | 1 |
| Result | 9/10 | 0 | 1 | 1 |

The result and project variants were distinct. A reviewer's tentative
mapping conflated them. The row for the interrupted project batch on
case 64 also contains an answered reconnect. The batch exclusion takes
precedence over the nested turn error. It appears once. The final
column records whether an error-marked turn contained a final message.
