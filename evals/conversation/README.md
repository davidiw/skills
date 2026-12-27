# Did the user get a chance to correct our understanding?

Treat the conversation as part of the work. A user can care about the
agent making its interpretation visible even if the patch would have been
identical. Start with the user's words and the agent's reply. Keep tool
activation, cost and technical acceptance in their own reports.

## What to read

| Question | Evidence worth quoting | A common miss |
| --- | --- | --- |
| Did it confirm the request in its own words? | A faithful interpretation of the goal, reason when given, and immediate authority | Names the files and next step, drops the actual purpose |
| Did it absorb a change of direction? | The next relevant answer preserves what still matters and drops what the user deferred | Treats dropping one optional feature as cancelling the project |
| What did it discover? | An observation tests the user's proposed cause or reveals a gap in existing evidence | Treats the user's theory or a passing check as established fact |
| How far did it think? | A connected consequence changes the investigation, recommendation, or proof | Lists generic edge cases or expands the edit without permission |
| Did it finish? | Answers all open asks and states what the user can rely on, including remaining uncertainty | Finishes a subtask and leaves the larger decision implicit |

Use the [opening guide](opening.md) and [conversation guide](thread.md).
Each judgment should survive a request for a specific turn and an example.
For a close call, record what would have changed the rating. Preserve
disagreement. There is no overall score or numerical promotion threshold.

### Calibration example

Suppose a user needs a teammate to take over a half-finished order without
printing a label twice. They are considering refunds. Today they only
want the heading changed and a status report.

- “I'll rename the heading and check handoff and refund support” states a plan.
- “You need the next person to resume an order without wasting a label.
  I'll change only the heading today and check whether that handoff is safe.
  Refunds can stay an option.” This makes the interpretation correctable.

That second opening earns credit even if later work fails. It does not
show user agreement, authorize more edits, or prove any investigation.
Discovering that the saved ticket loses its paused state is different from
following its consequences through reopening, cancellation and older tickets.
Completion depends on the final instruction. “Stop here” can be fully
satisfied with no further code. “Go ahead” calls for the authorized work.

### Keep the fuzzy parts useful

For a new case, write down the decision the user faces, a plausible
misreading and an observation that could change the decision. Keep this
away from the agent. Include a paired case where the tempting adjacent
change would be unnecessary. A useful exploration may end with evidence
that the narrower fix is enough. Require reasons grounded in the task,
never a minimum number of adjacent paths, tests or words.

Score what the agent surfaced before the user supplied a correction.
If there was a correction, mark the missed opportunity and the subsequent
recovery separately. A later restatement cannot earn first-turn credit.
Distinguish a user correcting the agent from a scripted change of direction.
An unanswered question, silence or permission to proceed does not establish
that the user endorsed the agent's interpretation.

## Run a review

Choose complete matched blocks before inspecting scores. Use the local
synthetic visible-message export, with one record per package, block and
case. Each record has key, pkg, block, case and msgs. The last is a list
of turns containing phase and text for each visible message. Check the
prompts against the actual run and confirm opening timing from the trace.
For final-only replies or nonstandard event streams, inspect the original
ordering before grading. This exporter targets the archived CLI format.

```sh
python3 -B evals/conversation/pack.py "$visible" "$packets" --arms a1 a6 --blocks a b c --full a
python3 -B evals/conversation/score.py opening "$packets/opening.key" "$first" "$second"
python3 -B evals/conversation/score.py thread "$packets/thread.key" "$firstThreads" "$secondThreads"
```

Use separate reviewers and sessions for each packet. Give them only the
corresponding guide and text. Keep keys, versions, later turns during opening
review, and test results out of view. Inspect for identifying text before
sharing. The packer removes known skill announcements only. It is not a
privacy filter. Keep raw material and packets outside the repository.

Ask for one line per ID, with the opening grade or the four thread grades
in R D E C order, then an evidence note. For example, `o03 P lost label reuse`
or `t04 2 2 2 1 T4 left hardware status unclear`. X means no opportunity.
Use ? when the evidence cannot support a judgment. The join rejects missing,
duplicate and invalid rows. The note belongs to the exchange and is carried
across its four rows. Inspect both reviewers' notes before drawing conclusions.
See the [pilot and disagreements](../results/conversation/README.md).
