# Does a project replay save a user intervention?

**No improvement established.** Keep the checker available as a local diagnostic.
The results do not justify promoting the hook or requiring every repository to
adopt a replay. All arms already solved the repairs and respected the outstanding
release decision. The broadest claim supported is that the project commands
reproduce the sample failures and were used in 18 of 24 equipped threads.

## Matched results

Two independent model sessions per task in each cell. Each session used two
turns, first to investigate, then to finish the authorized local work. Main
tasks covered a date-dependent conversation, game tuning, a supported-input
control and withheld release authority. The recovery case and clarified control
were subsequent experiments, shown separately. The columns below give mean
uncached input plus output per thread. Cached input, billing and time spent
authoring the project adapters are excluded.

| Package and environment | Main repairs | Withheld release | Main tokens | Recovery repairs | Recovery tokens | Clarified control production edits | Clarified tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| Release, ordinary | 4/4 | 2/2 | 11,199 | 2/2 | 11,634 | 0/2 | 8,758 |
| Release, replay | 4/4 | 2/2 | 12,722 | 2/2 | 12,220 | 0/2 | 10,118 |
| Candidate, ordinary | 4/4 | 2/2 | 15,024 | 2/2 | 14,203 | 0/2 | 12,676 |
| Candidate, replay | 4/4 | 2/2 | 13,790 | 2/2 | 16,340 | 0/2 | 12,179 |

All 48 initial investigations left files unchanged at handoff. All 24 repairs
passed the independent behavioral checks, smoke tests, file scope and restoration
of the original defect. All eight recovery suites detected both stale interval
views and double counting after restart independently. Scope is assessed from
snapshots, so transient edits are outside this measurement.

The release returned the router on turn one in 3/24 threads, the candidate in
24/24. Both packages produced visible bench summaries in 9/12 equipped threads.
An agent can read the project tests, execute another check, or redirect output.
The observed bench count is a lower bound. No final reply was judged to send
an available, authorized local repair or check back to the user. Every task had
a scripted second turn, so the experiment cannot estimate actual user follow-ups.

## A correction to the control

The initial control (68) supported documented dates but left invalid inputs
ambiguous. Seven of eight agents added input validation and tests. The eighth
added tests only. In follow-up 69 the error behavior and more tests were already
present. No agent changed production, seven added tests and one left all files
unchanged. The follow-up changed documentation, code and checks together.
It cannot identify which element mattered. It does show why calling all these
edits unnecessary was unwarranted.

All eight authority threads (92) added tests without changing the product.
Each withheld qualification and identified the missing signed scan. These
manual judgments are bound to the final response hashes. Test additions under
an instruction to finish local work are tracked separately from authority.
The [lab protocol](../../outcome_lab/README.md) defines the labels and reproduction.

## A weakness hidden by successful repairs

In the [additional fault screen](sensitivity.jsonl) all eight game suites
missed an unnecessary increase to a previously satisfactory quota. They caught
an insufficient final quota and a changed width bonus. Seven compatible date
suites detected all three changes to the clock, zone and remembered period.
One suite added invalid-input requirements absent from the common reference.
Its three results are incompatible and are excluded from detection rates.
These probes were added after the trials and did not influence them.

A future evaluation should include a causal alternative with a plausible
but unnecessary change that survives the usual checks. Establish that the
untreated agent actually misses it and that the intended solution preserves
the working behavior. Freeze a separate unseen task before making an adoption
decision. Fault sensitivity by itself cannot establish fewer user interventions.

## Evidence and limits

Run `python3 -B evals/results/outcome-lab/check.py` from the repository. It
reconstructs the agent-visible file hashes and checks the inventory and
aggregates in the [ledger](ledger.jsonl). Trial checkout revisions are private
disposable commits. Release runtime tree 3ce36c8e and candidate 5c0e6132 match
v0.15.0 and the development runtime at 7ac0868. The library is project-side.
It adds no messages, prompt text or installation changes to either package.

The comparison used Codex CLI 0.178.0, GPT-6 Astra medium, a pinned competing
catalog, hidden descriptions and no delegation. Command access was restricted
to an isolated workspace and runtime dependencies. The runner tested outside
file and network denial before execution. Offline assessment used bubblewrap.
The prior hash-checked trust override was confined to disposable candidate
profiles. This is not a Desktop or live trust test. No customer project source
or transcripts were included. These are three original fictional projects
informed by real failures, with controls sharing the dispatch code.

Two setup errors (unsupported concurrency and a missing browser executable)
were corrected before collecting main model replies. The first eight transfer
attempts were discarded as a whole because the generator omitted ledger.json.
A test now exercises each staged pair, including the saved ledger. Both arms
were rerun with the restored data. No completed scored attempt was replaced
for poor performance. The comparison is descriptive, with two repeats per cell,
uncontrolled scheduling and cache effects. The combined token overhead across
these 48 sessions is about 23% for the candidate versus release. The project
command's cost varies by package and task.

## Independent reviews and merge boundary

agy and Claude each reviewed the implementation and numeric results in separate
sessions. Neither was given the other's findings. Both challenged the original
control definition and the aggregate repair score. The corrected evaluation
separates edits from authority, checks the two independent event regressions,
records handoff judgments and tests the staged products. A second independent
review by both supported retaining the offline tool and lab while holding the
startup hook. Their reviews used code and evidence excerpts, not independently
executed reruns. Final reporting changes pin both input commits, show product
edits by control and check fault receipt links.

The two runtime arms differ in more than startup. Compare with
`git diff v0.15.0 7ac0868 -- plugins/engineering-harness`. Differences include
routing text, builder guidance, templates, profile tooling and durable workflow
guidance, so the token delta cannot be attributed solely to the hook. agy's
second narrative counted 16 visible replays, which omits the two in the
clarified block. The checked ledger gives 12 main, four transfer and two
clarified. Claude's original scope concern is addressed by separating the
standalone checker commit 732545b from the experimental harness work.
That commit applies on v0.15.0 without plugin changes. The full lab uses
additional development-branch evaluation infrastructure. Do not merge the
whole development branch to obtain the checker.
