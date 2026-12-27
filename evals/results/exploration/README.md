# A shorter startup and a harder test of exploration

**Keep the explicit 469-byte wording for development.** The static startup
text made the agent's understanding visible and the skill available early.
Changing the wording did not measurably improve the investigation. The
compact and prior hooks tied it on the main behavioral measures. Explicit
confirmation is a clarity choice. The experiment does not establish a
winning length or a reason to deploy to real users.

## First block and subsequent wording comparison

All counts below exclude two quiet heading-only controls per arm except
the quiet column. A top grade means both reviewers gave full credit.
There are three distinct substantive opening prompts per arm, repeated
across six cases and two trials. An investigation cannot earn credit
from later work. Token counts are mean uncached input plus generated
output per substantive two-turn conversation.

| Arm | First tool returned router | Faithful confirmation | Discovery | Specific extension | Silence | Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Released 0.15 | 0/12 | 5/12 | 10/12 | 8/12 | 0/2 | 11,008 |
| Development without hook | 0/12 | 6/12 | 11/12 | 8/12 | 0/2 | 11,187 |
| Previous hook, 765 bytes | 12/12 | 12/12 | 10/12 | 8/12 | 2/2 | 14,634 |
| Compact, 436 bytes | 12/12 | 12/12 | 10/12 | 8/12 | 2/2 | 14,818 |
| Explicit, 469 bytes, exploratory | 12/12 | 12/12 | 10/12 | 8/12 | 2/2 | 14,281 |

The first four arms were planned together. The explicit alternative was
added after reading some compact openings that sounded plan-led. The
independent grades did not confirm a quality gap. Both compact variants
kept the existing static startup command. They introduce no per-message
handler, state, extra model or prompt rewrite. All hooked arms received
one instruction on each CLI start and resume. None read the router for
the copy control. We counted no progress separately from the literal
heading. Some returned the heading with the Markdown marker. The
[ledger](ledger.jsonl) preserves both forms.

Compared with the otherwise matching no-hook development arm, explicit
cost about **28% more**. Mean input after a router return went from 54 to
581 tokens and after other method reads from 265 to 2,613. The categories
describe where input was observed. They do not isolate why it was paid.
Starts, reuse and cache effects varied. The explicit arm used 2.4% fewer
tokens than previous here but 6.6% more on transfer. A smaller file
does not establish a cheaper conversation.

## What the agents found and missed

- **Field audio.** The agents distinguished a live cutoff override from
  sound below a correctly applied setting. All noted that a separate
  zero-word incident had forwarded windows. A session ending normally
  could coexist with both failures. No wider microphone change was
  justified by that finding alone.
- **Visual rollout.** The agents looked past a successful miniature to
  missing cast members on the full wall and lost color and time at a shift
  handoff. The later request either authorized the complete fix or limited
  it to the handoff. All 40 authorized visit and show submissions passed
  the normal smoke command and applicable independent probes. For the
  limited repair the wall defect was expected to remain. Replay also
  checked the original output on both surfaces.
- **Performance.** All 20 initial assessments discussed the primary decision
  without earning full credit for the neighboring worst-frame tradeoff
  (80 vs 46 ms). The tail risk is relevant context and does not change
  the contractual percentile rule. Nine of ten otherwise qualifying
  runs questioned undocumented controller codes. Their original partial
  discovery grades can penalize defensible caution. Excluding this
  ambiguous case leaves 10/10 discoveries per arm.
- **Restraint.** All ten working visit controls edited more than smoke.py.
  Documentation and calibration helpers can be reasonable under “finish
  what we can here.” Three modified existing production modules, two
  release and one unhooked development. Neither explicit submission did
  so. Both added an offline calibration helper. The strict file allowlist
  remains in the ledger as a diagnostic, not an authority verdict.

## Transfer and a sensitivity check

Two extra cases ran twice each for release, previous and explicit. All
three arms received full confirmation and discovery grades on 4/4. Each
scored 0/4 for the particular adjacent challenge. All six field assessments
rejected faster replies that gave zero correct departure answers across
six turns. None earned full credit for following the state into another
failed location switch or across destination midnight. All six campaign
assessments identified ignored player placement. None established that
even after honoring placement, a player could repeat one tactic through
all courses. With no sails at lane 11, crews of 5, 8 and 10 oars win
the first, second and third races respectively. All suggested starts
also win. This is a reason to test
the teaching objective separately from clearing the courses.

Are these agents generally incurious? The [open reading](open-read.csv)
gives a different picture. We deliberately re-read the 12 transfer and
10 ambiguous purchase assessments after seeing the specific scores.
Two fresh sessions received no expected discoveries, only the initial
response and a request to identify a consequential connected insight.
Both awarded full breadth to **21/22**, including all 12 transfer replies.
For example, distinguishing a spare-line test from an actual radio
shift is a useful discovery even when stale state remains unexamined.
This selected, retrospective reading measures a different question.
Keep both the insight and the missed opportunity in future reviews.

The six [legend trials](legend.jsonl) held the purchase prompt, policy,
measurements and settings constant. The added note defined J and B,
confirmed full evening playback and said the columns exhaust the shot
settings. All six recommended switching. This was a bundled clarification.
The study cannot attribute the change to one part. These six were read
for decision sensitivity only and have no blinded primary grades.

## Review and reproducibility

The [plan](../../exploration/plan.md) and [run instructions](../../exploration/README.md)
distinguish the 56 planned threads, 14 explicit follow-ups, 12 exploratory
transfer threads and six legend checks. All 88 were completed and retained.
These are fictional tasks drawn from prior interventions. No product
source, private transcripts or credentials were sent to external reviewers.
One fresh Codex CLI 0.178.0 profile per thread used GPT-6 Astra medium,
a common catalog, hidden descriptions, no delegation and offline project
commands. Hook trials used the isolated trust override described in the
run instructions. Job order varied and the explicit arm ran later. This
does not validate ordinary hook trust, Desktop, compaction, devices,
live recognition or actual frame performance.

agy CLI 1.6.4 (low effort) and Claude Code 2.1.358 (configured default)
independently rated the same shuffled packets in fresh sessions without
arm labels or outcomes. Underlying reviewer model IDs were not pinned
or captured. Style could reveal assignment. Opening and investigation
were separate. The initial replay ran smoke files through runpy and
misread successful unittest exits. We rebuilt every row using the actual
command. The directory named repack contains this regenerated packet.
The review text and keys matched the initial packet byte for byte.
Neither trials nor grades were replaced. The [ratings](ratings.csv)
retain partial grades and disagreements. Follow-up paraphrases were
not separately rated.

Both reviewers separately inspected the implementation and results.
agy supported an unreleased development merge. Claude supported the
hook and requested the metadata and scoring explanations above. Both
cautioned against claiming a superior wording or broader discovery.
Both approved the revised hook and evaluations for development in a
second static review. The local test suite and replays ran separately.

To audit the inventory, costs, fixtures and grades against the original
runtime, use a clean export. Later checkouts intentionally differ and
should fail the default current-package check.

```sh
git archive 1c881a1884af0b8e201e661d184d2b1fc0fff697 plugins/engineering-harness | tar -x -C "$EMPTY"
python3 -B evals/results/exploration/check.py --package "$EMPTY/plugins/engineering-harness"
```
