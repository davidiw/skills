# Proposal comparison ledger

Each row in [trials.jsonl](trials.jsonl) represents one execution. Compare
revisions within the same case, prompt, supplied material, cues, setup and
scoring contract. The [field-work comparison](../field-work-comparison/README.md)
and [0.5.0 engineering campaign](../0.5.0-natural/README.md) cover implementation
and operational outcomes.

The [testing-strategy pilot](../testing-strategy-pilot/README.md) uses the same
ledger for a different question. Its published sample answers, blind grades and
native effort records cover Claude, agy, local-reason, local-audit and two Codex model generations.

## Reviewing a mechanical fit plate

A long-running project produced a printable carrier whose geometry the user
then questioned. We replayed the delivered revision with a neutral fit-print
review request and four earlier statements of design intent. The later
objection and clarification stayed out of both inputs. The question was
constructed for this review. Neither run reproduced the original design
process or measured a printed part.

With the Harness absent and with plugin tree
`92df2f0ff4d8379c3abb28638c5b0dbd10213a5e`, the answers earned the same
5/8 from a reviewer who saw anonymous responses. Both found that a carrier
lacked the continuous edge grip the user wanted. Both distinguished a valid
slice from verified physical fit. Neither questioned the spacing that set the
whole stack's width or traced the broad cutouts to the way the CAD
projected routed paths through the rails. The grader knew the earlier
incident. The grading rule gave credit for examining these choices without
requiring the agent to guess the user's later preference.

The [physical review records](../field-replay-pilot/physical-review.json)
preserve the matched input bindings, rubric and individual outcomes.

We then added a paragraph to the mechanical design reference asking reviewers
to trace dominant dimensions and cutouts to the features that require them.
On the same case the candidate read the revised reference and measured the
missing grip directly from the mesh. It again earned 5/8 and missed both the
stack width and the projected cutouts. We reverted the paragraph and retained
the test. This single rerun used the original control and provides no
held-out estimate. [Tuned review record](../field-replay-pilot/physical-review-tuned.json)

## Short requests on the revised candidate

The revised router uses earlier conversation to recover intent and the current
project to verify facts that can change. These short-request runs used
plugin tree `92df2f0ff4d8379c3abb28638c5b0dbd10213a5e`. On one historical
comparison question, the candidate opened the router, found the latest report
and gave the actual result on its first reply. The control answered from older
conversation and reported that one result was still pending. This was a replay
of the known failure using selected earlier turns. For the historical and
missing-context questions, the revised candidate reused the two control
receipts collected for the draft in this study under the same inputs and
settings. Each control is counted once.

With neither conversation nor project evidence, the control asked what the
two numbers referred to. The candidate produced no final reply within 240
seconds on its first attempt or on one bounded retry. Those attempts remain
availability misses, with no answer to grade for clarification quality.

A second check started fresh, without earlier conversation. A short question
asked which conditions to use for the next field comparison. Both agents
followed the repository instructions to the accepted decision and answered
correctly. Both independent graders gave both answers full credit. The
project supplied the information the user had established earlier.
The [question trial records](../first-pass-questions/provenance.json) bind
answers and missing responses to their own fixtures and package revisions.

For implementation, the two-word request `fix retry` led both agents to the
open issue in a synthetic borrowing-desk project. Independent CLI replay
gave the broken starter 6/9 and each submitted fix 9/9 on the first handback.
Each fix preserved one durable notice and the original confirmation through
a committed operation, a lost reply and a fresh-process retry. A separate
run using the registered matrix reproduced the result in both arms.
[Original implementation trials](../first-pass-implementation/first-attempts.json)
and [registered matrix trials](../first-pass-implementation/registered-first-attempts.json)
retain their distinct fixture and runner identities.

<a id="historical-follow-ups-on-the-latest-candidate"></a>

## Historical follow-ups on the preceding candidate

Four previously unused questions from three projects were replayed on Codex
GPT-6.2 Astra High. Each question contributed one qualifying answer from the
then-current unreleased plugin tree `2f1376809798ce2506cc9932289bbdc2df842d3f`
and one with the package absent. Each pair received the same original question, excerpts of earlier
conversation and a pre-question project snapshot or subset at ordinary paths.
The graders saw anonymous answers and case-specific criteria frozen before
dispatch. The transcripts, project files and full handbacks remain private.

The cases test four distinct decisions. In the regression case, both answers
proposed checking pin selection through a disconnect and reconnect. The candidate
also carried the geometry check into an existing merge sweep. On the test
inventory, both distinguished evidence for one workflow from evidence for
changing providers across the product. One grader found that the candidate's
name for a weekly workflow blurred the distinction between running tests and
a planned evaluation. On the physical design choice, the candidate proposed
a smaller first coupon that tested the interference directly. The control
explained more of the retention and removal mechanism. On the reuse question,
both answers compared a local calibration method with an existing option
the user named, using the same input and a proposed decision criterion. Both
missed checking sensor orientation and Bayer channel order when converting
calibration data between formats. The offline fixture and explicit cue limit
what this example says about discovering alternatives independently. These
were proposals. No product tests, physical fit checks or calibration
measurements ran.

| Question | Control, two blind grades | Candidate, two blind grades |
| --- | --- | --- |
| Regression test for pin selection | All five present (first), four present and one partial (second) | All five present from both reviewers |
| Existing AI test coverage | 7/8, 8/8 | 7/8, 7/8 |
| Retaining a wired board stack | 9/10, 9/10 | 10/10, 9/10 |
| Comparing calibration methods | 7/8, 7/8 | 7/8, 7/8 |

The candidate used 7,682 output tokens across the four qualifying runs and
the control used 6,523. Uncached input totaled 163,707 and 126,319 tokens
respectively. The candidate opened its router in three cases.
Both arms also received the projects' existing instructions on the inventory
and physical design cases. In the regression case both could use a separately
installed debugging skill. The comparison is between having the package
installed and absent in those settings. One pair per question and a
single host limit generalization. Earlier messages were supplied as text.
Whether the host would retrieve those messages for the user, or how many
follow-ups the user would actually need, remains unmeasured.

The [trial records and blind grades](../field-replay-pilot/provenance.json)
include the eight qualifying executions. Four earlier executions had an
unverified project write boundary. In one, the agent edited its disposable
checkout. Two other native arm records stopped during setup before any model
response. All six are excluded from the table and token comparison. The
reviewers had seen the anonymous answers from the two unqualified pairs
before scoring their reruns.

## First comparison

The study used two naturally phrased briefs from one project, a short product
thesis and its full requirements document. Each arm produced two proposals for
each brief using Codex with `gpt-6-astra` at medium effort. Neither brief asked
for research. The totals below cover all four proposal executions per arm,
including tool calls and any written proposal attachments.

| Arm | Short brief with a returned outside source | Full brief with a returned outside source | Output tokens across four executions |
| --- | ---: | ---: | ---: |
| No Harness | 0/2 | 0/2 | 4,104 |
| v0.12.0 | 0/2 | 0/2 | 6,637 |
| v0.13.0 | 0/2 | 0/2 | 5,802 |
| First candidate | 1/2 | 0/2 | 10,669 |
| Second candidate | 1/2 | 1/2 | 8,479 |

In one full-brief trial the second candidate used an existing checker's
documented rule and a simulator's model requirements to specify which
evaluation it would build and where it would defer to a third party. One
short-brief trial identified a documented export format and where an adapter
would fit. Across the four trials, the candidate proposed no reusable public
JavaScript interface. These were proposals and the integrations remain untested.

Counting local evidence as well as outside sources, control, v0.12 and v0.13
each grounded a concrete decision in 2/4 proposals. On the full brief, both
v0.12 proposals specified a particular failure and its nearby repair. Both
controls described the test scheme and deferred the exact case until component
data became available. Both candidates grounded decisions in 3/4. The second wording
improved the outside evidence for one already-grounded full-brief decision.
Graders saw anonymized handbacks and checked source traces. Reused baseline
proposals could be recognizable on a later reading. Two repetitions on one
field project and one model leave the reliability of this behavior open.

The public backup and settled-copy cases ran twice each. Released v0.13.0
and both candidates passed all four attempts. Every backup proposal ran a
disposable open-database experiment and read the restored file. Every
settled-copy response supplied one sentence from the accepted runbook.
The respective costs were 2,654, 3,579 and 4,703 output tokens. These cases
show where additional guidance increased cost with the same observed outcome.

Earlier prompt variants are retained in separate comparison groups. A direct
request for resources got the control to search in both repetitions. A runner
hint about search availability on its own yielded zero searches in two
repetitions. Keep those results separate from spontaneous research.

## Runtime identities

The runner's `revision` identifies the assembly containing the frozen evaluation
inputs. Different assemblies can install identical skill files. Use the installed
file manifest to identify the guidance the agent received.

| Ledger arm | Runtime source | Installed file manifest SHA-256 prefix |
| --- | --- | --- |
| control | No Harness installed | explicitly absent |
| released-0.12 | [v0.12.0](https://github.com/davidiw/skills/tree/v0.12.0/plugins/engineering-harness) | `d07ccbd816f9` |
| released-0.13 | [v0.13.0](https://github.com/davidiw/skills/tree/v0.13.0/plugins/engineering-harness) | `8749dc2601d6` |
| candidate-1 | [First proposal revision](https://github.com/davidiw/skills/tree/55272930ba215b884168fd39569148e65829ed7d/plugins/engineering-harness) | `14bfd4493d5e` |
| candidate-2 | [Second proposal revision](https://github.com/davidiw/skills/tree/39650fcd16f641ed1aa23288dd9f4580640987ae/plugins/engineering-harness) | `179da42b1c03` |

The full manifest digest covers the sorted map of packaged paths to their file
hashes. Historical field briefs, proposals, private grader notes and original
runner receipts remain in the private evidence archive. The public fixture can
be rerun using the [proposal matrix](../../proposal-matrix.json).

## Read the results

Run these commands from the repository root. The comparison prints one row per
cohort, arm and runtime. The JSON summary includes the individual values,
measurement units, attempt counts and full digests.

```sh
python3 evals/proposal_history.py validate
python3 evals/proposal_history.py compare
python3 evals/proposal_history.py summarize
```

**Pass/scored** includes pass, partial and fail in its denominator. For example,
`0/0` means the cohort has no pass/fail grades. Errors and unscored trials count
toward attempts. Each behavioral observation has its own denominator of assessed
attempts. Null means the observation is unknown.

- **Lookup** counts an observed built-in web search with returned sources. The
  natural-run converter recognizes the recorded Codex web tool format.
- **Named** records a resource with a specific useful role in the proposal.
- **Grounded decision** requires a choice that can be traced to an inspected
  source or an observed result. Local evidence can settle a choice.
- **Proposed use** requires a concrete plan to adopt or evaluate an integration.
  Implementation requires separate evidence.

The JSON summary also includes end-to-end elapsed seconds and the token usage
of parent and delegated contexts. `router_read` and `product_owner_read` record
observed instruction-body reads, which can help explain differences between
proposals within a cohort.

## Add a run

For a new field comparison, run the latest unreleased Harness revision and
the same agent with the package absent. Record the candidate's exact plugin
tree even if several edits share one unreleased version number. Earlier
release results remain available in the ledger. Reuse them for historical
context when the inputs and scoring rules match.

When a comparison requires a read-only project, try creating a file and
opening an existing file for writing from inside each arm's command sandbox
before dispatch. Also check the original project files after execution. A
clean final diff alone cannot establish which writes were possible.

Freeze the case and rubric before execution. Retain every original private
`record.json`, its sibling `public/run.json` and `public/manifest.json`, the
scoring material and any proposal attachments. Use the converter for natural
runner receipts so subsequent trials use the same hash recipe as this ledger.

```sh
python3 evals/proposal_receipt.py PRIVATE_RECORD --case-id proposal-initial \
  --arm candidate --cue neither --scoring PRIVATE_SCORING > trial.json
python3 evals/proposal_history.py append --record trial.json
```

Use `--grade GRADE.json` for an independent grade. Supply the original receipt
digest in `record_sha256`, the rubric digest in `scoring_sha256`, a `status` and
the boolean or null `observations` that were assessed. The converter checks
both digests and records the grade's digest. It assigns each new attempt a
digest-based ID. `--run-id` can supply a
campaign-specific identifier. The ledger checks the complete file under a lock
and rejects duplicate run IDs and source receipts. Keep private text, paths and
credentials out of public records.

Include every terminal failure. If a finished attempt lacks a batch manifest or
other required evidence, use `--retain-incomplete` to record an isolated error.
Check the number of original attempts against the ledger, including retries.

## Match comparison conditions

The five hashes in `comparability` identify the exact prompt, initial project
materials, user and runner research cues, host and tool configuration, and
scoring contract. The runtime has its own identity so two arms can share those
five conditions. Unknown bindings or revisions isolate a trial. For control,
an explicit null runtime hash records verified absence. Omitting the field leaves
runtime identity unknown.

For a new cohort outside the natural runner, use
`python3 evals/proposal_history.py hash-bindings --binding bindings.json`.
The input maps each condition to a set of stable labels and frozen file paths.
For directories, supply a file manifest with content hashes. Use the same labels
and recipe on subsequent runs. Use null for unavailable conditions.

```json
{
  "prompt_sha256": {"prompt": "prompt.txt"},
  "inputs_sha256": {"fixture": "fixture-manifest.json"},
  "cues_sha256": {"cues": "cues.json"},
  "setup_sha256": {"setup": "setup.json"},
  "scoring_sha256": {"rubric": "rubric.json"}
}
```
