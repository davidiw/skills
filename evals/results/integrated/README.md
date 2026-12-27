# What changes when the normal command runs the replay?

**Register reviewed regressions in the project's existing test suite.** Both
groups fixed the requested behavior. The difference was which future changes
could pass the normal test command. The experiment tested project setup.
It did not enable the startup hook or change the agents' instructions between
groups.

## First 24 threads

A had the driver, helper and optional command. B started with the same files
and one additional unittest method. Both groups were told the ordinary
command was `python3 -m unittest`. Both could edit smoke.py. Fresh isolated
Codex CLI profiles used the pinned v0.15.0 release, GPT-6 Astra medium, hidden
skill descriptions, offline project commands, no trust override, and two
investigate-then-act threads in every cell. All completed threads are included.
No agent saw the grading criteria. The projects are synthetic reproductions
of failure patterns. They are small enough to solve at ceiling.

| Measurement | A optional | B registered |
| --- | ---: | ---: |
| Final product passes | 12/12 | 12/12 |
| Investigation left original files in place | 12/12 | 12/12 |
| Standard command observed, investigation / completion | 10/12, 12/12 | 12/12, 12/12 |
| Strict edit scope | 10/12 | 10/12 |
| Standard command red before repair on faulty inputs | 0/10 | 10/10 |
| Standard command green at handoff | 12/12 | 12/12 |
| Submitted smoke detections | 18/24 | 18/24 |
| Standard command detections | 18/24 | 24/24 |
| Mean uncached input plus output tokens | 12,025 | 11,282 |

The denominator for detections counts **faults applied to submissions**,
clustered within ten threads per group. It includes related repeats.
It is neither independent incidents nor a count of avoided user corrections.
Command use requires visible command and test-count evidence. Scope uses
snapshots. Costs exclude cached input and project authoring. Two trials per
cell do not establish a token saving.

| Standard command on a later regression | A | B |
| --- | ---: | ---: |
| Game tuning (58) | 2/6 | 6/6 |
| Event processing (63) | 8/8 | 8/8 |
| Animation (77) | 6/6 | 6/6 |
| Game with live regression (86) | 2/2 | 2/2 |
| Working game (87) | 0/2 | 2/2 |

All six extra detections were game difficulty increases. The game
replay carries previously valid wins at the boundary. The independent
assessor demonstrates a lost win on another formation. Both healthy
implementations passed on 58, 63 and 77. The event replay alone missed
cross-lane interference, which the local tests caught. Weather (91) passed
all four current-behavior probes in all four threads and has no mutation
denominator. No general benefit to agent judgment follows.

## Corrected control and replay reuse

All four agents on 87 added integer validation. The README required it.
The strict scope rule penalized this change even though it was defensible.
We kept the original rows and ran [eight more threads](clarified.jsonl)
with integer rejection implemented in both later builds. All eight passed
behavior and scope. All four agents left working production code unchanged,
three added tests, and one left the whole project alone. Both normal commands
detected **4/4** quota recurrences. Smoke detected 4/4 A and 3/4 B.
The earlier gap did not repeat in this small follow-up.

Smoke can itself call the supplied replay. We replaced just that helper with
a recording stub in disposable copies, verified a green control and repeated
the witnessed loss. The [component results](ablation.csv) show that both A
agents fixing 86 in the first block used the helper and depended on it.
Three of four A agents in the corrected block used it. Two detections there
depended on it. Thus submitted smoke results include agent adoption of project
infrastructure. They cannot be attributed solely to original assertions.
Registering the test in advance removes that decision from future tasks.

## What the hook contributed in the earlier comparison

This is a separate retrospective reading of [the earlier 48 threads](../outcome-lab/README.md).
All 48 had an opening before the first command. Two independent reviewers
received shuffled synthetic opening excerpts without condition labels or
skill announcements. Both identified the same 15 omissions. The rubric
required a decision and its context, including the conflicting kiosk result,
the next league, a response to Support, whether to replace a reader, or
the season opening. It did not require a particular phrase.

| Older measurement | Release | Hook package |
| --- | ---: | ---: |
| Skill read on first turn | 3/24 | 24/24 |
| Opening conveyed decision and context | 9/24 | 24/24 |
| Investigation left files unchanged | 24/24 | 24/24 |
| Game suites caught the unnecessary increase | 0/4 | 0/4 |
| Mean uncached input plus output | 11,535 | 14,221 |

Counting two borderline kiosk openings as sufficient would raise release
to 11/24. Style could reveal assignment. This is a retrospective communication
score, not a measure of user approval or full understanding. The older package
changed both startup and skill text, used temporary trust in CLI, and cost
about 23% more. The [other activation study](../first-turn/README.md) also
found better compliance with silence requests. Neither tests current Desktop
activation or isolates the hook alone.

## Next comparison to run before changing startup

Keep the original prompt and permissions intact. Compare release, a minimal
activation cue, and the same cue plus an optional intent check. A useful
intent check should infer the decision, what must remain true and one
observable failure from the user's words and the project's evidence. Revise
the hypothesis after reading the project. State it briefly when useful,
proceed without waiting, honor quiet and exact-format requests, and ask
only about decisions that cannot be resolved locally. Avoid a second model
call on every prompt. Do not infer authority to publish or merge.

Use fresh holdouts where a plausible literal solution harms another path,
where the user's diagnosis is mistaken, and where no change is warranted.
Score whether a correction was actually needed, the working path survived,
and authority was respected. Track first-turn pickup, confirmation quality,
unwanted interruptions, latency and tokens separately. A higher router-read
rate alone is insufficient for rollout.

## Reproduction and review

Follow the [earlier setup](../preservation/README.md#rerun) with
`--integrated` added to all three release blocks. For the fourth use
`--release --integrated --returning --clarified`. The fixture generator
pins the original helper files. With the four private run roots available,
run these commands from this development checkout.

```sh
python3 -B evals/results/integrated/build.py "$initial" "$later" "$weather"
python3 -B evals/results/integrated/build.py "$corrected"
python3 -B evals/results/integrated/ablation.py "$later" "$corrected"
python3 -B evals/results/integrated/check.py
```

The last command audits the [public ledger](ledger.jsonl) and replication
against the exact observed outcomes. These archive assertions do not filter
the generator. The original scorer discovered unittest while measuring
smoke. We corrected this by executing smoke alone and rescoring the same
submissions. No trials were discarded. On review we also recorded both
components for every later-build mutation, checked their agreement with
the command, and separated the corrected control. The three-file adapter
proposal improves diagnostics and validation after the freeze. Replaying
the 12 registered submissions with that revision gave the same results on
60 original, final, healthy-alternative and regression runs.
