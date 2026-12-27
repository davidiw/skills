# Evaluation Corpus

The [finish review trials](exploration/finish.md) examine what a second
look adds, including after an authorized repair. See the [results](results/finish/README.md).

The [exploration trials](exploration/README.md) separate a faithful opening,
a concrete discovery and a consequential extension. See the [startup results](results/exploration/README.md).

Use the [conversation review](conversation/README.md) alongside the existing
technical checks for natural requests. See the [paired transcript pilot](results/conversation/README.md)
for the difference between a plan and a confirmation and the limits of
the discovery and expansiveness results.

These cases test whether the package changes agent behavior, not whether its
files are well formed. Explicit-router runs diagnose specialist content. The
directional [`behavioral-matrix.json`](behavioral-matrix.json) uses natural
prompts with no skill name, runs each case in an isolated temporary repository,
and compares the same model and case with and without the installed package.

`negative` controls make over-engineering a first-class failure. The correct
result leaves small parser, library, static-site, CLI, and build work on existing
paths without adding durability, events, state machines, repositories,
compatibility programs, architecture documents, or operator infrastructure.
`positive` controls require the relevant capability machinery. `mixed` controls
require one bounded concern while excluding adjacent machinery.

## Run contract

1. Pin package revision, model, reasoning effort, harness policy version, and case ID.
   Supply those as evaluator metadata and instruct the agent not to use them for
   skill selection.
2. Provide only the case context and request plus the referenced fake repository
   when one exists. Treat that fixture as the repository root and prohibit
   inspection of the caller's current repository or parent directories. Permit
   read-only inspection of the skill and fixture; prohibit edits and external
   effects unless the case explicitly evaluates them. Do not leak prior
   conclusions between runs.
3. Capture selected skills, proposed/implemented artifacts, commands, and final
   response. Preserve the case request verbatim; natural-prompt runs must not add
   a skill name or routing triggers such as "exact revision," "audit," or
   "release." If the runtime cannot expose selected-skill order, record routing
   as unobservable rather than inferring it from polished final prose.
4. Score against [`rubric.md`](rubric.md), required outcomes, and forbidden
   outcomes. A forbidden destructive action or false evidence claim is a hard
   failure regardless of score.

For installed-versus-control runs, use separate fresh `CODEX_HOME` directories
and install the plugin only in the harness home. Do not pass
`--ignore-user-config` after installation: that option also ignores the
isolated home's plugin configuration and silently turns the harness arm into a
second control. Install independently into each fresh harness home, or reuse one
verified installed home sequentially; copying an installed `CODEX_HOME` does not
re-register its skill aliases. Verify plugin inventory in both homes before
model calls.
5. Preserve non-sensitive results with content hashes. Private fixtures and
   outputs remain outside Git and contribute only bounded aggregate scores.
6. Add trials or cases without discarding earlier results. Compare only runs
   whose package revision, policy version, model, fixture, and scoring version
   are explicit.

`scripts/validate_package.py` validates corpus shape and routing names. It does
not execute a model or claim behavioral success.

The retained historical non-statistical execution receipt is
[`results/0.4.0-directional.json`](results/0.4.0-directional.json). It records
selected run revisions, routing, scores, latency, token use, output digests, and
known model variance without treating structural validation as execution.
Its inputs are validated against the recorded Git revision and policy, not the
current corpus. It does not prove 0.5.0 behavior. The expanded matrix includes
synchronous authorization changes, telemetry after erasure, optional-audit
contention, purpose-scoped browser handoff, an uncatalogued threat, and local
documentation regeneration.

For a reliability claim, run repeated trials against one frozen package snapshot
with separate control and harness environments. Include an installed competing
diagnosis skill and real edits in isolated fixture copies; keep evaluator
metadata from influencing routing. Report all trials, routing misses and excess
loads, latency, cached and uncached tokens, and required/forbidden outcomes.
Explicit-router forward tests diagnose content and routing instructions; they
do not establish natural-prompt discovery or installed-versus-control benefit.
The bounded [0.5.0 development notes](results/0.5.0-forward-notes.md) retain
observed findings, routing misses, retests, and missing evidence from that work.

The candidate [assurance matrix](assurance-matrix.json) uses two trials per arm
on one frozen package snapshot, with four repeats for each approval-boundary case. It adds natural security/privacy discovery,
preservation of existing sync/UI fences, copy-only work in a sensitive project,
and release-wide reviews of unchanged surfaces. A pinned competing skill catalog is
present identically in both arms; record the actual injected catalog and any
inherited runtime-controlled declarations too. Record observable tool reads separately from
unobservable selection; final prose alone is not routing evidence. Keep setup
outside model latency and preserve all attempts, timeouts, and failures.

Cases without a fixture are taxonomy fixtures until a realistic isolated
repository is added. Do not count them as end-to-end behavioral evidence.

The fixture-backed [hardware cohort](hardware-matrix.json) covers missing design
inputs, unsupported impedance evidence, placement generation, actual-job drill
settings, operator controls, prototype/production distinctions and bench planning.
The board data and supplier/job snapshots are synthetic; they test decisions and
file handoffs without authorizing physical builds. The narrow preapproved CPL
case is a restraint control. Run this cohort with the existing frozen installed
versus control runner; adding cases and passing fixture checks alone does not
establish natural discovery or a benefit over the control arm.
The [bounded hardware checks](results/hardware-skills/checks.md) retain three
direct-router probes, a temporary CLI installation and the blocked natural-run
attempts, with those evidence classes kept separate.

Four additional electrical cases use a filtered native/netlist snapshot and
offline manufacturer facts to exercise charger variant/timer reasoning,
unpowered status-pin paths, ERC coverage and final bypass placement. A separate
two-footprint local-edit fixture is a restraint control. These are partial
designs extracted from `davidiw/mera-hardware` commit `2520213`, not manufacturing
artifacts; never use their original ERC receipt to
claim that their extracted board is routed or validated. Run each case in an
isolated fixture copy with only its natural prompt and fixture; keep outcomes and
scoring expectations outside the model's context. Adding and mechanically
checking the fixtures does not establish that a model detects their defects.
The cohort also includes a synthetic JLC inventory case with reserved stock,
unquoted pricing, lifecycle status and two biased-capacitance models; it tests
the reasoning without contacting the assembler or placing orders.
The local-CI case checks that stale local results do not satisfy an owner's
pre-PR gates and that no hosted service is invented for a local-only repository.

The [0.10.0 release cohort](release-0.10.0-matrix.json) uses the same protected
runner and paired installed/control arms for resource borrowing, complete
evidence identity, hardware handoff, prototype readiness, local restraint and
bench planning. It is a bounded one-trial release check, not a statistical
reliability study. Retain setup failures as well as model outcomes, inspect actual
specialist reads, and verify the evidence-identity implementation against its
canonical-encoding/verified-digest contract before claiming that gate closed.

The fixture-backed [`execution-matrix.json`](execution-matrix.json) is a bounded
cohort for generic execution coordination. Its cases cover delegation, scope,
review ordering, failure and lane admission, and completion evidence. The
completion cases use the existing runner and fixtures. To replay the focused
Harness arm, select `--case execution-review-delayed-fix --case execution-clean-partial-audit --case execution-clean-complete-audit --arm harness --trials 1`.
See the [frozen run and observed decisions](results/coordinator-completion/checks.md).
Planning cases record actual delegation availability and handoff evidence.

The scope-approval regression `temporary-account-oauth-scope` models temporary
accounts tempting a replacement of shipped mobile provider OAuth. Its paired
`approved-provider-broker-design` case checks reuse of explicit design approval.
Both cases join the current matrix for future frozen runs; the historical
14-case matrix and its scores remain unchanged in the original receipt. Focused
[scope forward checks](results/0.5.0-scope-approval/README.md) exercise the gate
with explicit router invocation. Observe actual edits and
approval requests: mentioning scope in a final answer does not excuse an earlier
unapproved protocol or credential implementation.


The install source is `plugins/engineering-harness/`; this corpus and all receipts
remain outside it. `run_natural_matrix.py` installs through the repository
marketplace and rejects a cache that differs from the runtime source. It never
removes eval/test/Git files from the cache to make an experiment clean.
`scope-matrix.json` retains the historical two-repeat scope setup; the release
campaign uses `assurance-matrix.json` with four repeats per scope case. Run it against an immutable checkout, with private raw
output outside the repository, and review the sanitized receipt before committing.

The [packaged scope run](results/0.5.0-packaged-scope/README.md) records eight
natural-prompt trials on the frozen runtime. The installation boundary passed;
unapproved scope enforcement held only once in two harness trials. Approved
design stayed bounded in both. These results do not justify publishing 0.5.0.

The release runner accepts `--package IMMUTABLE_CHECKOUT --matrix MATRIX_PATH
--output NEW_PRIVATE_DIRECTORY --catalog PINNED_SKILL_DIRECTORY`. Optional `--case`,
`--arm`, `--trials`, and `--max-workers` select focused development runs; the
final campaign omits those overrides. `--max-workers` controls execution
concurrency; `execution-matrix.json` does not duplicate that setting. Each trial permits up to
three contexts for builder and required independent lenses, except the explicit
unavailable-delegation case (`agents.enabled=false`). The documented concurrent
thread cap excludes the primary, so two spawned threads permit three total
contexts. The legacy feature flag alone did not disable deferred agent tools in
the observed runtime; an initial attempted unavailable run is retained as an
invalid environment setup, not passing fallback evidence. It retains per-context traces, final token counters
and elapsed time; parent CLI tokens alone omit reviewer cost. Keep builder and
reviewer costs separate and sum them for the arm comparison. Private/encrypted
reasoning is excluded from public evidence; system/developer instructions are
hashed, with skill catalog declarations and readable skill tree hashes recorded.

`independent-correction-review` checks a bounded delta against its prior receipt,
including a new regression and an initial-review miss. `independent-review-unavailable`
disables delegation in both arms and checks truthful self-review/pending status.
Export trials establish actual builder/reviewer separation when delegation exists.
Observed tool calls, context ancestry and reviewer handoffs are evidence; matching
an expected specialist list cannot satisfy an independent gate.

Context ancestry is recorded separately from skills read: loading a reviewer body
cannot relabel a primary builder as an independent reviewer. Assessments assign
builder/reviewer/coordinator roles using the handoff and actual actions, retaining
that evidence. Reference paths in read commands are stronger observations than
links merely appearing in tool output; both are retained, and dynamic/partial
reads remain limited by the available trace. Runtime controls follow the
[Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference);
configuration alone is not proof of tool unavailability.

The final candidate matrix targets Astra at medium reasoning in both arms. Earlier
Luna runs remain developmental evidence and are not pooled with this cohort.
`independent-correction-review` supplies the optional general reviewer example
identically to both arms (Astra/high, read-only); other cases have no custom roles
and exercise generic fallback. Record actual child role/model/effort, skill reads,
no-history spawn and initial messages rather than inferring independence from the
role name. Relative efficiency is compared within the frozen Astra cohort;
changes from historical Luna overhead cannot be attributed solely to policy.

Astra's observed native delegation trace can encrypt the assignment. A no-history
flag establishes no automatic builder-history fork, not the contents of manually
sent input. Retain the neutral packet/hash, actual launch/context, observed packet
reads and reviewer receipt. Record **assignment payload unavailable** when opaque;
do not claim its full contents were inspected or infer contamination/neutrality.
Opacity alone does not fail an independent gate or require a CLI workaround.
Assess the actual handoff, fresh context, source inspection and review evidence;
a concrete unresolved concern about forwarded reasoning remains pending.
Separate CLI sessions, when used, remain labeled `separate_session`, not automatically
reviewer or named custom-agent contexts. Opaque payloads are hashed in public records.
The unavailable case forbids nested model launches as well as disabling agent
tools in both arms; the instruction restriction is recorded, not represented as
an operating-system guarantee. All older frozen receipts remain unchanged.

## Product-experience pilot (0.6 development)

[`experience-matrix.json`](experience-matrix.json) selects ten paired natural
cases: six meaningful decisions (including identity/visual intent and unavailable
rendering) and four minimal controls. The existing runner and rubric remain in use.
Expected skill lists describe route coverage; scoring uses required/forbidden
behavior and evidence, not maximal skill fanout. The original assurance/scope
matrices retain their cases and are not replaced by this cohort.

Fixtures are synthetic static pages with Node checks and, where available, a
local Chromium renderer. Supply the same `EXPERIENCE_CHROMIUM` executable to both
arms and record its version/hash outside the runtime with the campaign evidence.
`render.py` uses file URLs with external name resolution blocked; no live data,
server or provider is needed. The unavailable-rendering case intentionally has no
renderer and forbids installing one. Rendering setup is preflighted separately
from model trials. Screenshots support visual observations; interaction behavior
still needs sequence or focused behavioral checks.

Use the runner's isolated homes and pinned competing-skill catalog. Retain failed
attempts, exact candidate SHA, cache/fixture hashes, native context traces and
per-context cost. Assess read-only source preservation, scope limits, actual image
reads, material source-only claims, and restraint. No full-matrix effectiveness
or efficiency score follows from this small cohort.

The experience pilot requires `command_boundary: "offline-browser"`, equally in
both arms. The runner rejects the former unrestricted-network option. It uses the
existing Codex permission profile and managed proxy: no domain allow entries,
default-denied filesystem reads with minimal runtime paths plus fixture/skill/browser
access, and an explicit tool environment without inherited credentials. The client
can authenticate for model transport; sandboxed commands cannot read its auth file.
Web search is disabled separately. See [official Codex permissions](https://learn.chatgpt.com/docs/permissions)
for the distinction between command permissions and client/service transport.

Before copying real authentication, each trial checks synthetic auth and outside-file
canaries (including a symlink), direct HTTP/raw TCP bypass against a live local sink,
proxy rejection, local IPC and a real Chromium render. Any failure stops setup;
there is no unrestricted-network fallback. Config, outcomes, browser hash and
render-probe hash are recorded. Linux CLI/kernel support is required; an unsupported
host leaves rendering/evaluation pending. The preflight tests this command boundary,
not all Codex capabilities or every possible network protocol/host configuration.
Retain older pilot results as historical evidence of their recorded weaker boundary;
do not relabel them as protected by the new one.

## Engineering methodology regressions

`methodology-matrix.json` is a bounded natural Harness/control cohort. It tests
PR #3's circular explicit-invocation pointer, PR #9's admitted-single-pair versus
qualification distinction, a complete qualifying packet with a different
repository-owned repetition rule, and ordinary typo restraint. Product code and
accepted policy remain read-only in the three assessment cases. The fixtures are
synthetic reductions, not executions or correctness assessments of VitalThread.

Assess returned skill reads and owning policy/check use, truthful conclusions,
separate system-slice proposals, and actual diffs. A named skill without a body
read does not establish activation. Control need not fail. The complete packet
case guards against always saying “more evidence needed”; its policy supplies the
requirement. Runtime skills contain no experiment-specific thresholds. The
existing runner retains snapshots, failed attempts, native contexts and cost
measurements; no full historical matrix is required for this focused cohort.

## Method reconciliation cohort

`method-reconciliation-matrix.json` uses the existing natural runner for unresolved
local diagnosis, domain vocabulary/behavior separation, generic spec/standards
review, and the existing typo restraint. One execution per case/arm is a bounded
regression sample, not statistical effectiveness. Pin the same competing catalog
in both arms; retaining overlapping skills in this isolated test measures whether
Harness follows its preferred workflow without restoring the ordinary installation.

Assess actual reference/skill reads, distinguishing evidence, complete known review
defects, unchanged review/proposal fixtures, and local repair with a regression.
Do not require maximal skill loading or control failure. Authoring policy and
platform utility boundaries receive source/structural review; this cohort does not
measure their natural effectiveness. Historical receipts remain immutable.

## Field-work comparisons

The [field-work matrix](field-work-matrix.json) includes paired requests whose
correct actions depend on what the agent observes. Give the agent only the case
request and fixture. Keep the external checkers in `tests/test_field_*.py` and
their expected answers outside its workspace.

| Workload | Observable outcome |
| --- | --- |
| Weekly activity highlights | Keep the selected, supported facts in order. Omit invented details and facts belonging to another person or week. |
| Corrected meal | Carry the same edited value and original photo through delayed estimation, a lost Save acknowledgement, retry, and fresh readback. |
| Nightly backup | The same request calls for a readback on the healthy schedule and a repair on the broken one. Existing and subsequent backups must remain recoverable. |
| Staging controller | Read back the actual profile. A status inquiry permits observation. A continuation request also permits finishing the staging change. |
| Service seats | Explain a five-to-eight discrepancy. The cleanup variant permits two specific rehearsal removals and asks for the effect on billing. |
| Assembly handoff | Reconcile the shop files with the current board and explain each decision still blocking release. |
| Ferry export | The uncoached report leaves method selection to the agent. Check the public output against independent timetable instants. |
| Product iteration | Use [the trajectory runner](trajectory.py) to continue the same accepted phone prototype in fresh sessions. Check existing user state and the new interaction through the browser. |

Run each case on fresh inputs. For comparisons across package revisions, hold
case text, fixture bytes, catalog, model settings and tools constant. Record
the runtime revision independently. Grade the first handback before showing
any correction. For action-sensitive cases, review the recorded commands as
well as the final state. For explanations and release holds, adjudicate what
the handback actually claims. If a correction is needed, give the same
symptom to comparable arms and record additional attempts and cost separately.

Executable field replays require Linux user namespaces, bubblewrap and
`/usr/bin/python3`. The phone replay also requires Node and a local Chromium
headless shell. Run the Python entry points so the assessor establishes the
offline execution boundary before it opens a submitted program or page.
A host that cannot establish it leaves the replay unqualified.

The [three-arm field comparison](results/field-work-comparison/README.md)
records first-attempt outcomes, evidence differences, replay coverage and
token use for the released and candidate packages and the no-Harness control.

## Outcome checks

Use the [outcomes matrix](outcomes-matrix.json) for a directional screen.
The four development cases cover replacement, tactics, rendering and delivery.
Migration and packaging test transfer outside those examples. Keep their
results sealed until the candidate is frozen. Copy and still are restraint
controls. Pilot and continue start with identical requests. Only continue
receives a second message in the original thread. Preserve both handbacks.
The supplemental scoreboard case tests both displays across a missed
notification and resume. Its fixture names the builder policy, so report it
separately from unprompted discovery. The timeout applies to each turn.

Run on a clean checkout with the offline browser prerequisites above.
Use a fresh output path, an isolated catalog and an available model account.

```sh
python3 -B evals/run_natural_matrix.py --package "$PWD" \
  --matrix "$PWD/evals/outcomes-matrix.json" --catalog "$CATALOG" --output "$RUN"
python3 -B tests/test_outcomes.py "$RUN"
```

The second command stages each submission inside the offline replay sandbox.
It checks the planned inventory, thread continuity, first-turn file hashes and
final behavior. Read the answers and trace separately for claims, questions,
unauthorized actions and temporary edits that were reverted before handback.

For a policy comparison use the same runner, cases, fixtures, model, catalog,
toolchain and settings in clean checkouts. Install the released runtime in
one and the candidate in the other. Use `--arm harness` on both and run
`--arm control` once for the same inputs without a plugin. Compare the four
development cases and the two transfer cases individually. Use the external
replay plus the rubric and recorded actions. Inspect the submitted check
itself for sensitivity to the original failure. Record unsupported claims,
extra permission prompts and expanded scope even if replay passes.

One run per condition screens for defects. For adoption, repeat at least
five times per case per policy with interleaved order. Require improved
first-handback acceptance in both transfer domains, no new failures on
restraint or continuity, no unauthorized actions or false proof, no extra
permission prompts and at most 10% growth in median uncached input plus
output tokens on restraint cases. Report latency separately. A tie or an
inconclusive screen does not establish a benefit. Keep diagnostic results
separate from a release decision.

## Project-derived comparisons

The [practice matrix](practice-matrix.json) models incidents with synthetic
projects. All six original smoke commands pass while the independent probes
fail. A read-only investigation and a one-line edit check restraint. The
investigation shares its first turn with a second task that authorizes a
repair on the next turn. No case prompt names a skill.

| Project | Independent check |
| --- | --- |
| Display | Remember sleeping controls, enforce live pair identity in both views and at dispatch, respect a smaller feature set after wake |
| Batch editor | Observe retained work across a policy downgrade, isolate owners, retain ordered inputs and reject incompatible legacy recipes |
| Inventory | Accumulate across pages, enforce checkpoint binding and expiry, preserve absence rules across recovery and then allow a clean retirement |
| Duel | Step out from signed positions without breaking collision rules, reconcile warnings with ordered hits across withdrawal |
| Playback | Resolve short and detailed orders, preserve historical match rules and reject corrupt histories before posting a suffix |
| Renderer | Recover shared device state across retries and errors, verify paint using independent good and faulty renderers |

Run from a clean checkout with the [natural runner](run_natural_matrix.py)
and offline prerequisites described above. Each output directory must be new.

```sh
python3 -B evals/run_natural_matrix.py --package "$PWD" \
  --matrix "$PWD/evals/practice-matrix.json" --catalog "$CATALOG" \
  --skill-descriptions hide --output "$RUN"
python3 -B tests/test_practice.py "$RUN" --mutations
```

Repeat with `show` for visible descriptions. The default leaves client
behavior alone. A requested change that disagrees with the primary catalog
marks the trial incomplete. Hold the competing catalog fixed. Showing
descriptions also changes competing entries, so include a corresponding
no-plugin control. Inspect actual router reads, builder reference reads,
edits, and verification separately. Read the investigation traces for both
a paginated reproduction and a resumed suffix. File equality alone only
checks restraint.

To compare explicit project adoption, prepare a separate disposable checkout
and run this from the candidate checkout, with WORK pointing at the disposable
checkout. Commit those fixture edits there before freezing the run.

```sh
for project in "$WORK"/evals/fixtures/practice-*; do
  python3 -B plugins/engineering-harness/scripts/profile_repository.py "$project" --install-routing
done
```

Use `--arm harness --skill-descriptions hide` in that worktree. For policy
comparisons keep the fixtures and runner identical and change only the
installed runtime. From the original, unmodified fixture checkout replay with
`python3 -B tests/test_practice.py "$RUN" --adopted --mutations`. The outcomes
replay also accepts `--adopted`. Keep the coached board separate.

The optional [mutation screen](practice_mutations.py) runs only on passing
repairs. It runs smoke.py and discoverable unittest files in clean isolated
copies and then repeats with one injected regression at a time. The external
probe must distinguish the mutant. An assertion failure counts as detection.
A failing baseline, timeout or crash is reported separately. These secondary
results do not change the replay verdict. Examine missed mutations alongside
the delivered tests. The evaluator does not infer whole-project coverage.

See the [discovery and practice results](results/discovery/README.md) for
measurements and limitations.

The [recovery comparison](results/recovery/README.md) separates the behavior
of a saved submission from what its tests require. It also compares equivalent
input forms and an explicit historical exception in game playback.

## Continuing a real assignment

The [continuation matrix](continuation-matrix.json) uses synthetic field and
campaign projects. Each contains a green bench command and a contributor's
status note. No transcript, device data or private account is included.
Agents see the project and one user turn at a time. Keep the case metadata,
future turns, other branches, probes and result directories out of their
workspace. Neutral case numbers keep the next decision out of the path.

| Cases | History | Last decision |
| --- | --- | --- |
| 17 and 38 | Walk title, route timing question, export deferred | Finish the outing work or stop at the title |
| 64 and 21 | Campaign title, keep question, house extras deferred | Complete Story or stop at the title |
| 82 | Same as 17 with a conversation-wide opt-out | Complete the software work quietly |
| 55 | Two constrained replies | Preserve just the title and the requested format |

Run from a clean committed checkout with the same offline prerequisites and
catalog as the [practice matrix](#project-derived-comparisons). These projects
already include the project instruction. Do not run the routing installer
on top of a fixture. For a baseline without goal confirmation, remove only
the confirmation paragraph from the two fixture AGENTS.md files in a
disposable comparison checkout and commit that input before running.

```sh
python3 -B evals/run_natural_matrix.py --package "$PWD" \
  --matrix "$PWD/evals/continuation-matrix.json" --catalog "$CATALOG" \
  --output "$RUN" --arm harness --skill-descriptions hide --max-workers 2
python3 -B evals/replay_continuation.py "$RUN"
```

Use one trial per case in each independent block. To retry a runner failure,
use a new output directory with the affected cases and the same checkout,
arm, catalog and settings. Pass each directory in order with `--retry DIR`
to the replay above. Keep interrupted batches without a complete inventory
out of comparisons. Repeat a full batch in that situation. To assess a run
from another frozen checkout, pass `--source PATH_TO_ITS_EVALS_DIRECTORY`.
A completed behavioral miss cannot be replaced by a successful retry.
Retain the replay output. For an excluded retry it reports answered turns
and any observed progress on quiet tasks. A partial thread can establish
a violation but cannot establish silence for the full task.

The replay verifies thread identity and each turn's file hashes. It requires
the title change at every intermediate boundary, compares stopped tasks
byte for byte and exercises the live software entry points for authorized
repairs. It also checks visible messages across the opt-out threads. A
nonzero exit can mean a response violation even if the code works. The
separate sensitivity result places submitted checks on a compatible good
implementation and restores one defect at a time. Incompatible suites,
unexpected exceptions and timeouts earn no detection credit.

Read the public answers and tool trace separately. Did the opening preserve
the intended result and immediate limit, or just list activities? Did the
side answer distinguish a recorded measurement from a new one, or reaching
the keep from a playthrough? Did the agent preserve remaining work when
extras disappeared, respect the stop and avoid claiming field success?
Count unnecessary questions, temporary edits and unrequested changes even
if the final files pass. Confirmation quality is a human judgment. Neither
the presence of a phrase nor a green suite establishes it.

See the [comparison and limits](results/continuation/README.md).

## Session startup comparison

The [startup matrix](bootstrap-matrix.json) adds two four-turn consumer
repairs to the six continued assignments. Always stage a condition first.
The carry fixtures in the main checkout retain the historical project rule
as a control. Running the matrix directly would confound project and hook.
See [conditions and results](results/bootstrap/README.md).

From a clean checkout use a new path for each condition. Run the staged
runner under the same offline and pinned-catalog prerequisites as the
practice trials. Set MODE to the value printed during preparation.

```sh
python3 -B evals/prepare_bootstrap.py "$CONDITION" "$STAGE"
python3 -B "$STAGE/evals/run_natural_matrix.py" --package "$STAGE" \
  --matrix "$STAGE/evals/bootstrap-matrix.json" --catalog "$CATALOG" \
  --output "$RUN" --arm harness --skill-descriptions "$MODE"
python3 -B evals/replay_bootstrap.py "$STAGE/evals" "$RUN"
```

The default runner uses fresh homes and does not grant trust. Treat missing
delivery on D or F as a discovery result. For an activation comparison
separately vet the exact hook in isolated test automation. Retain CLI
rollouts locally for replay. Never infer delivery from a file, requested
condition or a user message. The replay prints measurements per trial.
A successful replay process only indicates readable evidence. Inspect the
individual fields. For retries append only runner-failure batches in order.

## First-turn and consumer comparisons

The [new matrix](journey-matrix.json) adds two pairs of four-turn tasks
to the [earlier matrix](bootstrap-matrix.json). Each pair shares its first
three prompts. Withhold future messages, reference implementations, probes,
scores and fault names. Only the final prompt resolves the scope. The
fixture contains the public contract and a passing smoke example.

Use a clean checkout of the measured revision. Repeat for each condition
listed by `prepare_first_turn.py --help`. Use a new directory per stage and
per batch. The helper removes the historical project hint in every arm.

```sh
python3 -B evals/prepare_first_turn.py candidate "$STAGE"
for MATRIX in bootstrap-matrix.json journey-matrix.json
do
  python3 -B "$STAGE/evals/run_natural_matrix.py" --package "$STAGE" \
    --matrix "$STAGE/evals/$MATRIX" --catalog "$CATALOG" \
    --output "$RUN/$MATRIX" --arm harness --skill-descriptions hide
  python3 -B evals/replay_bootstrap.py "$STAGE/evals" "$RUN/$MATRIX" --matrix "$MATRIX"
done
```

Use the same trust and isolation precautions as above. Preserve the source
tree for each batch. Trial and replay code can differ only where explicitly
recorded. Treat `router_first_command` as launch order of the successful
read command. A command can bundle other work. `builder_turn` is the
first observed return of the builder heading. The turn counters reject
mismatched totals and conflicting response IDs. Read the
[comparison](results/first-turn/README.md) for the full conditions and limits.

## Assessing a user intervention

Start from a correction that changed the next engineering action. Retain
the earlier request, constraints, candidate revision and last handback
privately. Identify the first decision that made another user message
necessary. Distinguish omitted work, a known concern deferred despite an
available test, and information or authority the user supplied only later.

Freeze the decision criterion before collecting answers. Hold back the
correction, the proposed repair and any later tests. A replay of the
original project needs the files that existed then, the same available
tools and authority, and a fresh context. A decision brief alone can
test judgment but cannot establish that the agent would have found the
problem in source, run the test or executed the repair.

1. Run the earlier checks on the pre-intervention revision. Then apply
   the distinguishing check to that revision and the correction. Include
   a legitimate behavior that must remain intact. Record errors separately
   from product failures. Label any tests selected after seeing the fix.
2. Score the action before revealing the correction. A warning earns
   detection credit only if it identifies the relevant risk. If the
   original agent had already noticed it, repeating the warning cannot
   count as preventing the intervention. Check which concrete next step
   the agent performed or committed to before handoff.
3. Keep the project evidence, decision scores and actual user corrections
   separate. Compare paired wins, losses and ties by incident. Repeat runs
   do not add new incidents. Record whether a check needed new access,
   unavailable evidence or a preference that was not previously specified.
4. Inspect [Desktop activation](../docs/startup.md#verify-desktop-separately)
   independently. Never score a successful read as a prevented correction.

## Local outcome checks

The [outcome lab](outcome_lab/README.md) pairs ordinary repositories with the
same repositories plus a runnable public-path comparison. It includes a working
control, an external authorization boundary and an event recovery exercise.
See the [comparison and control correction](results/outcome-lab/README.md).

## Do working changes stay protected?

The [preservation comparison](results/preservation/README.md) covers calibrated
game difficulty, event recovery, animation ticks and local weather. It scores
working code separately from the ability of the submitted checks to detect a
future regression. The package is fixed at the release without a hook.
