# Proposal comparison ledger

Each row in [trials.jsonl](trials.jsonl) represents one execution. Compare
revisions within the same case, prompt, supplied material, cues, setup and
scoring contract. The [field-work comparison](../field-work-comparison/README.md)
and [0.5.0 engineering campaign](../0.5.0-natural/README.md) cover implementation
and operational outcomes.

The [testing-strategy pilot](../testing-strategy-pilot/README.md) uses the same
ledger for a different question. Its published sample answers, blind grades and
native effort records cover Claude, agy, local-reason, local-audit and two Codex model generations.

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
