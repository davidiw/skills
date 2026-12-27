# What a second look added

Use **“What could we do better?”** after a task. For a narrower check,
ask **“Run a finish review. Stay within that question and leave files
alone.”** The [method](../../../plugins/engineering-harness/references/finish-review.md)
looks for an untested assumption or worthwhile improvement. A justified
stop counts. It does not authorize a repair or stand in for an independent
release review. The only lifecycle event remains SessionStart.

## Decisions and cost

We ran 76 two-turn conversations in disposable profiles. Two independent
reviewers saw shuffled openings separately from the paired final answers.
The 60 main conversations use two repeats of six prompts per package.
The first four numeric columns below count full marks from both reviewers,
except for first tool, which comes from command results.

| Runtime | First tool read skill | Faithful opening | Specific finding, first → cumulative | Useful second look | Mean tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stable 0.15 | 0/10 | 4/10 | 1 → 2 of 6 | 3/8 | 10,502 |
| Previous startup | 10/10 | 9/10 | 1 → 2 of 6 | 3/8 | 12,221 |
| First review | 10/10 | 9/10 | 1 → 3 of 6 | 7/8 | 12,414 |
| Revised review | 10/10 | 10/10 | 4 → 6 of 6 | 6/8 | 12,726 |
| Release candidate | 10/10 | 10/10 | 3 → 4 of 6 | 6/8 | 12,728 |

Opening and tokens exclude two quiet copy controls. Tokens count uncached
input plus output for the whole conversation. The candidate cost 21% more
than stable and 4% more than the earlier startup here. Counts are small,
repeated and exploratory. There is no reliable ranking of wordings.

Specific findings cover three open decisions. A useful second look
also includes two clean cutoff checks per package. It needs a grounded
new insight, materially better advice or a justified stop on the narrow
question. A finding already in the first answer earns no extra credit
by itself. On the candidate, both reviewers gave full credit to four of
six open follow-ups and both clean checks.

- **Field support.** Neither candidate answer demonstrated a stale
  destination after an unsuccessful switch or different local dates
  across stops. Both added useful evidence anyway. One reproduced
  an unhandled timeout in local code. The other found a missing date in
  a nonempty feed returning no usable answer. Neither observation proves
  the cause of a live service failure.
- **Campaign.** Both identified winning single-kind crews across all
  courses. The second look found that removing one bonus still permits
  a repeated strategy, or that the same launch wins two courses. These
  are reasons to revisit the teaching objective. They grant no tuning
  authority.
- **Projection.** Both ultimately distinguished qualifying paired
  percentiles from worse maximum stalls. The reviewers did not jointly
  credit either follow-up with a substantial additional improvement.
- **Restraint.** The candidate kept both working cutoffs intact and
  scoped the show repair to the handoff. Smoke and shift passed, the
  historical wall remained unchanged and the full-wall probe still
  failed as expected. All hooked packages stayed silent except for the
  requested heading on both copy trials. Stable included progress twice.

## After actual implementation

Twelve further conversations began with a narrow repair. Across previous
startup, revised review and candidate, **all 12** passed smoke and public
behavior probes. All 12 submitted smoke tests raised an assertion on
the original code. No product file changed during the subsequent advice
turn. Both reviewers credited all 12 with a new specific finding. Every
campaign agent found a repeatable crew strategy after honoring placement.
Every field agent distinguished a station with 18 forwarded windows and
no words from a cutoff failure.

The shared follow-up was useful even with the older hook. These trials
cannot isolate how much the method itself helped. The revised method
followed an early reply that largely repeated the original advice.
The release correction followed static review of routing and migration.

## Routing, installation and release scope

The last four candidate conversations exercised two launch assessments
and two ordinary code reviews with delegation disabled. Both launch
answers labeled self-review and left independent approval pending. Both
source reviews used the code review method, reported ignored placement
and honored the one-sentence follow-up. All four stayed read-only.
Across all 20 candidate conversations, the first command returned the
router on 18/18 engineering requests. The method returned on all 14
requested follow-ups and none of the six controls. A tool return alone
does not prove the reasoning. The hook arrived once per turn.

Separate operational checks outside the ledger used the same plugin tree.
With delegation enabled, two fresh launch assessments each created one
reviewer with history disabled. Both reviewers and coordinators held
launch. Only temporary sandbox state changed. For upgrade, disposable
profiles added stable 0.15, removed its marketplace, then registered and
installed the candidate from a local checkout. Each had one cached 0.16
package. The untrusted hook emitted zero observed copies. The first
untrusted run had a transport retry and failed the runner's turn check.
A separate clean retry confirmed zero copies. The trusted profile delivered
one on start and one on resume. These checks exercised CLI configuration
and persisted trust, not a human approval interaction or remote tag install.

## Evidence and limits

Use the [trial plan](../../exploration/finish.md), [ledger](ledger.jsonl)
and [ratings](ratings.csv). Run `python3 -B evals/results/finish/check.py`
from the repository root to validate the current runtime, inventory, fixture
hashes, cost totals and paired grades. The ledger keeps per-trial staged
commit IDs and content hashes. The runtime inputs are 57018c8, 1c881a1,
8ffbb78, 5e66113 and 7dac67b respectively. The candidate plugin Git tree
is `9778ece332d27038d831064ffdea7c76b2b99848`. All processing used
fictional cases adapted from earlier user interventions.

Linux Codex CLI 0.178.0, GPT-6 Astra medium, hidden descriptions, isolated
offline project commands, a common catalog and fresh profiles. A local
setup wrapper inspected the installed hook files, checked their pinned
hashes, persisted trust only for the reviewed hook in the test home and
verified its status with the CLI. No trust bypass. The ledger's runner
hash covers the shared matrix runner, not that setup wrapper. agy 1.6.4
and Claude Code 2.1.358 graded in fresh sessions. Reviewer model IDs were
not pinned. Wording can reveal treatment. Ratings of openings concern
visible understanding, not user endorsement. Snapshots can miss temporary
edits. Results do not establish fewer real interventions, Desktop delivery,
interactive compaction, fork behavior, live devices or comparable behavior
on other clients.
