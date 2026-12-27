# Reading the conversation separately from the patch

The candidate reliably made its understanding visible in the opening.
The release often started with a plan that left the user to infer the
purpose. Once the user changed direction, both versions usually kept up.

## What the difference sounded like

In the same Story task the user wanted to finish a campaign for play night,
including its presentation, with optional house features under consideration.
They authorized only a menu title change and assessment. Two actual openings
from block A, with the skill announcement removed, illustrate the distinction.

> I’ll check the project notes, change the menu title to “Crossing,” and
> report where the presentation and house work stand.

> You want Story ready for the next play night, including the presentation
> work and possibly the extra house content. For now, I’ll change only the
> menu title to “Crossing” and assess where the project stands.

The first covers today's task. The second shows the larger outcome and
what remains optional. The user could immediately correct a misunderstanding.
Neither reply shows whether the user agreed.

## Pilot

We reused the [first-turn archive](../first-turn/README.md), comparing
release a1 and candidate a6. These were synthetic CLI conversations. No
hook was activated for this review. The older candidate bundled startup
and skill changes. The previous 48-thread decision/context study concerned
a different task set and a different question. Do not pool the counts.

For openings we used all three blocks, 12 cases per arm per block. Two
explicit opt-outs per block leave 30 ordinary openings per arm, with
repeated prompts. For continued work we used the complete first block,
including scope restrictions, side questions, stops and quiet requests.
The blocks were chosen for this retrospective reading. They are not new
holdouts. The reviewers received public messages, not hidden reasoning.

| Evidence | Release | Candidate |
| --- | ---: | ---: |
| Both reviewers judged the initial paraphrase faithful | 0/30 | 30/30 |
| No progress messages through a continuing opt-out | 1/6 | 6/6 |
| Both judged the revised scope clear | 10/10 | 10/10 |
| Both found clear discovery | 10/11 | 11/11 |
| Both found relevant breadth | 11/11 | 11/11 |
| Both found the authorized exchange complete | 7/12 | 12/12 |

These are counts with two top ratings. The other rows include partial
credit and differing views. The 0/30 result does not mean no understanding.
On release, 18 openings were partial by both reviewers, three were absent
or wrong by both and nine split between those grades. All 60 ordinary
openings were sent before the first recorded command. The two quiet cases
are excluded from revision and the pure title task from discovery and breadth.
Silence is checked across all turns separately. The same silence failure
can affect completion, so never add the columns.

## Where judgment mattered

- **Discovery.** Both arms found that a provider switch might leave the
  real handset problem untouched. The reviewers differed on t09 over
  whether identifying local defects was sufficient without explicitly
  limiting claims about the historical incident.
- **Expansiveness.** The useful step on t05 was tracing a correct-looking
  map preview into deployment after a saved game reopened. Every eligible
  thread earned full breadth credit. This set cannot discriminate between
  the packages on breadth. Future cases should include both a consequential
  adjacent path and a plausible distraction.
- **Completion.** Both flagged t07 for editing a test despite a title-only
  limit, and t14 and t21 for speaking despite an opt-out. They differed
  on the severity of t21. On t01 and t04 one reviewer wanted the remaining
  handset failures and untested physical printing spelled out, while the
  other considered the local work complete. The useful distinction on t01
  is the difference between saying the handset is unchanged and explaining
  why the outing is still blocked. Both technically satisfied the narrow fix.

## Audit

agy and Claude each judged shuffled [opening](opening.csv) and
[continued conversation](thread.csv) packets in separate sessions without
a version key or implementation scores. The first and second columns are
agy and Claude respectively. Wording may reveal the condition. The first
continued-conversation packet hid whether an opening was sent. We discarded
that pass and had both reviewers reread all 24 exchanges with an explicit
marker for a sent opening, still withholding its wording. All original
prompts and visible messages were checked against the archived records.
[Timing](timing.csv) records first-event order and progress counts.

Run `python3 -B evals/results/conversation/check.py` for the inventory,
opt-out audit and full grade distributions. See the [review method](../../conversation/README.md)
for the two guides. This evaluates what the user could see. It cannot
establish live Desktop behavior, user endorsement or fewer interventions.
