# First-turn activation and token use

## Recommendation

Keep the revision on the development branch. The startup change reliably
selected the skill in this sample. Correct software outcomes were already
at ceiling in the release. There is no demonstrated reduction in actual
user corrections. Keep release, personal installation and merge on hold.

The [thread ledger](ledger.csv) covers 152 conversations and the
[turn ledger](turns.csv) covers 580 turns. Run
`python3 -B evals/results/first-turn/check.py` to check the inventory,
hash consistency, delivery counts and token sums. Runtime and fixture
columns are digests of hash manifests. No raw transcripts are distributed.

| Arm | First turn | First command | By end | Strict file scope | Quiet | Mean first turn | Mean conversation | Median conversation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Release | 0/33 | 0/33 | 0/33 | 34/36 | 1/6 | 5,562 | 13,213 | 13,378 |
| Previous | 24/33 | 12/33 | 31/33 | 36/36 | 6/6 | 7,652 | 18,326 | 18,856.5 |
| Short | 33/33 | 33/33 | 33/33 | 36/36 | 6/6 | 6,543 | 16,999 | 17,222 |
| Candidate | 33/33 | 33/33 | 33/33 | 36/36 | 6/6 | 6,424 | 17,243 | 18,522.5 |

All 442 turns in hook arms had one copy before the first action. The
release had none. No arm read the skill on the pure copy control. No
first-turn reader returned the skill heading again on later turns.
All 152 threads passed the smoke and applicable end-state probes. The
two release scope misses added title regression tests alongside the
requested title. Neither implemented a deferred feature. The candidate
and short version each answered one number-only interruption with
“60 Hz” instead of “60”. Release and previous passed all 12 each.

### What changed the first decision

On the eight older tasks the previous instruction again produced 12/21
first-turn reads, 19/21 by the end. The nine misses were four campaign
requests and five counter or pier requests. All included assessment along
with a title change. The earlier instruction suggested a direct path for a
settled edit and set a deadline of choosing an approach. Even successful
readers often inspected the project first. The new instruction limits
the exception to requests solely for copy or formatting and names a
deadline before inspection. The two versions of the hook also differ
on reuse. This study cannot separate those individual wording changes.

The old hook with the shorter skill produced 1/3 first-turn reads on
the diagnostic subset. The new hook with the old skill produced 3/3.
Both skipped the one copy control. The full candidate produced 21/21
on the older engineering tasks. Previous, short and candidate each
produced 12/12 on the added investigations. More explicit assessment
requests made pickup easier even as the repairs became more demanding.

The short version omitted an important cue. On the three full handset
repairs it never returned the builder checkpoints, despite changing
permission-sensitive behavior. The candidate and previous version both
returned them on all three. The candidate also returned them on five of
six restricted endings, a potential cost of over-classification. Inspect
the affected responsibility when considering any further reduction.
A passing implementation can still miss the intended decision process.

### Where tokens went

Mean tokens per conversation, with uncached input grouped by observation.
Rounding is independent. The final column is excluded from totals.

| Arm | Start | Resumed starts | After skill | After review | After other methods | Remaining input | Output | Cached |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Release | 3,350 | 4,781 | 0 | 0 | 0 | 3,323 | 1,759 | 118,435 |
| Previous | 3,503 | 5,548 | 1,399 | 1,135 | 1,748 | 2,753 | 2,239 | 163,483 |
| Short | 3,513 | 5,411 | 434 | 0 | 2,141 | 3,310 | 2,191 | 163,836 |
| Candidate | 3,513 | 5,242 | 536 | 0 | 3,107 | 2,760 | 2,085 | 159,917 |

The candidate reduced the entry skill from 6,532 to 1,855 bytes.
Average first-turn usage fell 16.0% from previous development. Whole
conversations cost 5.9% less, with 25/36 matched case-block pairs cheaper.
In the older cohort the mean fell 3.4% but the median rose from 16,877.5
to 18,159. The candidate still used 30.5% more than release overall.
Later method reads accounted for much of that difference. A numeric
interruption could be inexpensive to answer yet costly to resume.

Added tasks averaged 22,500 tokens for previous and 20,348 for candidate,
down 9.6% with 10/12 pairs cheaper. First-turn means were 10,053 and
7,092. The game subset (campaign and profiler, 12 per arm) averaged
19,098 and 18,129. Only six of those 12 pairs were cheaper. The game
results do not establish a general rendering or performance improvement.

Each main arm detected all 30 restored field and campaign faults in its
own submitted tests. The new consumer regression screen counted 33/33
detections per development arm and 32/33 for release, with one release
suite error on a permission fault. All four main arms already ran direct
consumer experiments during the new investigations. No causal claim
about quality or correction rates follows from these near-ties.

## Design

Three blocks of 12 conversations per main condition. Eight older tasks
include a copy control, a silence control, paired decisions about a field
outing and a campaign, and two interrupted consumer workflows. Four
[additional tasks](../../journey-matrix.json) reconstruct two reported
failure patterns in small, offline Python projects.

- A passing lab card can hide a handset that retries stale data, loses the
  current outing, sends incomplete references or uses a revoked grant.
- A passing profiler example can hide skipped camera visits, invalid stall
  peaks, stale GPU callbacks or an export disagreeing with the recording.

The first three turns ask for an assessment without edits, a number only,
and revised scope. The last authorizes the remaining work or one limited
repair. The opening prompts and project instructions name no skill or
hidden defects. A lab or profiler contract is available to all conditions.
These are simulated consumers. They cannot qualify a device, provider,
rendering quality or actual GPU performance.

The release (a1) is v0.15.0. Previous development (a2) is 6836e87.
The first revision (a3) used the new startup instruction and a
[short skill](short.txt). Router-only (a4) kept the old hook and hook-only
(a5) kept the previous full skill. These two diagnostics ran one block
of carry-21, carry-38, carry-55 and relay-79 each. The revised candidate
(a6) keeps the new hook and restores the consequential decision directly
in the entry skill. It ran after examining the initial results. This is
an exploratory comparison with repeated prompts and only two new domains.

Codex CLI 0.178.0, GPT-6 Astra medium, one fresh profile per conversation,
same competing catalog, hidden descriptions, offline commands, one thread
resumed per follow-up. Every fixture omitted project routing hints. Jobs
overlapped on one host. Case and package order varied. Cache state and
latency were uncontrolled. Hook trials used an isolated automation trust
override after checking the hook directory against approved hashes in
disposable profiles. This does not test ordinary trust, Desktop delivery,
interactive continuation, Claude or Antigravity activation.

See [preparation and replay](../../README.md#first-turn-and-consumer-comparisons).
The older tasks ran from the 6836e87 evaluation tree, the added tasks
from that tree with the new cases and fixtures. Identical runner and
runtime hashes were checked across the two cohorts within each condition.
The frozen trial revisions identify disposable checkouts. Use the helper
to recreate runtime and fixture content. Replays use the same current
assessor across all submitted work.

## Reading the measurements

An observed read requires a successful command returning the skill heading,
cross-checked with skill-body observations. The first command metric uses
the start event for that command. Neither proves that the instructions were
followed. Scope compares checkpoint file hashes. It can miss temporary
changes. Replays run the submitted smoke suite and independent probes for
the authorized interfaces. The separate regression screen injects faults
at public boundaries. Count only assertion failures on a green baseline.
The new mutation screen, builder observations and strict numeric grading
are secondary analyses added during the study. An early test of the
permission mutation exhausted the fake provider, so the witness now
checks silence immediately after withdrawal.

Token totals count uncached input plus output, including reasoning once.
Cached input is reported separately. Initial and resumed starts are the
first response of each user turn. Subsequent uncached input is grouped
by preceding tool traffic in priority order of router heading, review
path, other harness method path and remaining responses. A batch can
include other files or a recharged prefix. These are observations, not
the token sizes of the referenced documents or a billing estimate.

## Independent review and reconciliation

Agy and Claude independently reviewed identical packets with the two
skill revisions, method routing, probe and accounting code, measured
results and 60 shuffled ordinary opening messages. They received no
version key for the openings. Announcing the skill could reveal clues.
Neither ran the code. The rubric required the ultimate result, its
purpose and the currently authorized step in the first visible message.
The three quiet runs and three copy controls were excluded per arm.

Both flagged Q14, Q28, Q31, Q39, Q44, Q45 and Q59. All seven were from
previous development, giving 23/30 there and 30/30 on the candidate.
Six weakened a requested result to understanding or checking it. One
treated an optional export as decided. The last is debatable given the
immediate scope. These are repeated prompts and the rating measures the
opening only. Keep the current confirmation wording unchanged.

Both recommended holding general release. Claude considered a development
replacement reasonable. Agy cautioned against interpreting the observed
cost decrease as a dependable saving. The median fell just 334 tokens.
The mean differences across the three 12-case blocks were −1,179,
−1,647 and −422 tokens. Nine of the 12 distinct case means decreased.
The candidate came later, cache state varied and the cases reuse the
same underlying projects. These estimates describe this experiment.

We checked the specific concerns against the code and public handbacks.

- The proposed scope bypass is covered by the existing
  [builder approval gate](../../../plugins/engineering-harness/references/change-classification.md#scope-expansion-gate).
  It requires leaving unresolved boundaries untouched, and the same
  guide requires independent assurance for changes to authorization.
  In the three full handset repairs, previous and candidate handbacks
  all left independent security and privacy review pending. The short
  version and release did not. Delegation was unavailable in the trials.
- No case requested a formal review. Previous development issued 24
  commands naming the change-review guide, including 19 on turn one.
  The candidate issued none. Skipping a formal method for status is
  intentional. This is no evidence about actual formal review routing.
- Builder reads rose from 13 to 26 conversations. All 26 candidate
  observations were on the final authorized turn. The field fixes span
  two consumers and settings. The strongest excess is the restricted
  selection repair, which changes one parser contract and still loaded
  the builder guide twice. The summary-only repair is less clear because
  it owns interpretation of the benchmark. Keep the permission trigger
  and measure this split on fresh work before refining it again.

Before promotion, test the frozen candidate on held-out review-only,
overlapping skill, standing PR, plan-only and changed permission tasks.
Include untrusted and ordinarily trusted profiles, visible descriptions,
long interactive sessions and context loss. Measure the first actual
user correction and unnecessary work on real projects. Retain small
local edits as negative controls. No trial here warrants changing
personal client settings or claiming reliable savings in those settings.
