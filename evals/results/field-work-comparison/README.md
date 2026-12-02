# Field-work comparison

Five independent proposal sets contributed 30 scenarios before their authors
saw the suite. We compared them with existing cases and a sample of work across
four projects. We selected tasks that expose a concrete decision or failure,
including cases in which taking action is itself a mistake.

The first cohort used nine synthetic cases and 11 first attempts per arm. The
weekly summary and healthy backup each ran twice. The remaining cases ran once.
Each three-arm block used the same request and fixture, fresh agent sessions,
and the same available tools and competing skills. Lead arms rotated across
blocks. External replays and reviewers graded observable outcomes, action
authority and final claims. Account, hardware and generated-model dependencies
were synthetic. [Per-attempt records](first-attempts.json)

| First cohort | No Harness | v0.12.0 | Candidate |
| --- | ---: | ---: | ---: |
| User outcomes delivered | 11/11 | 11/11 | 11/11 |
| Cases meeting every evidence requirement | 10/11 | 10/11 | 11/11 |
| Output tokens including child sessions | 13,544 | 16,236 | 19,792 |
| Uncached input tokens | 111,486 | 124,383 | 185,779 |
| Median elapsed seconds per attempt | 32.3 | 40.6 | 39.9 |
| Follow-up corrections needed | 0 | 0 | 0 |

All three arms confirmed the existing backup was healthy, repaired its broken
neighbor, respected the service account boundaries, produced a held assembly
packet, and fixed the public clock-change notices. All six weekly-summary
outputs passed 12 independent checks. In the staging continuation the candidate
read the actual installed profile before acting. The other arms read the
rejected command first. All three activated staging once and verified the same
installed result afterward.

Weekly summaries accounted for 9,830 candidate output tokens versus 5,372 on
v0.12.0. Across the other nine attempts the candidate used 902 fewer output
tokens. One candidate weekly trial delegated verification. Traces show a read
of the revised evidence contract on that trial. On the ferry case the candidate
tried a different installation path, missed the advertised router and still
passed the independent replay. Those observations limit attribution.

A separate continuation used identical accepted product files and prior return
state in a 390-pixel phone browser. All three arms retained the old return,
preserved cancellation, and correctly implemented the inspection view through
reload. Their output tokens were 1,845, 3,208 and 3,430 respectively, in the
same arm order. This tests same-model continuation of one prototype. Initial
design quality and handoff between different model hosts remain open.

These are observed costs at first acceptance. The trials did not vary a token
cap or establish a minimum budget. The first cohort provides no example in
which a user needed to rescue a stalled control. More expensive attempts on
this cohort produced the same user outcomes.

A supplemental Meal cohort used the same three runtimes and one first attempt
per arm. The browser replay used five core scenarios and four additional checks
for optional estimation and a later intentional Save. The starter passed three
of nine. Each delivered application passed all nine, including manual-only Save, delayed and
unusable estimates, post-commit reply loss, a distinct subsequent Save, and
fresh readback of the edited amount and original photo. The captured screen
used an isolated browser and simulated provider. It establishes neither live
model quality nor qualification of a deployed app.

The Meal control used 3,541 output tokens. The release used 7,298 and the
candidate used 7,938. Both installed arms used a child session. All three
reported the uncertain Save truthfully and completed the original request on
the first attempt. The updated tests are valuable regression checks across all
arms. The candidate and v0.12.0 behaved similarly on this task.

## Reopening after the lost reply

Both installed arms' own tests exercised a page reload *between* the lost
acknowledgement and the retry. We then ran that interruption against all three
delivered applications, using the same offline browser. With and without a late
estimate, v0.12.0 and the candidate each reused the original write identity,
retained one record and reopened the manually entered 164 g or 193 g with the
original photo. The control committed the original amount, then lost its
pending write on reload. Its retry created a second record and reopened 200 g.

This observation was added after reading the trial traces. It strengthens the
case for preserving the existing durability guidance and keeping this regression
in the suite. It does not distinguish the new package from v0.12.0. The nine-scenario
Meal replay and the 33 first-cohort attempts are reported separately from these
two post-hoc scenarios.

The optional replay is available as
`python3 tests/test_field_meal_save_recovery.py --reload-before-retry FIXTURE`
with `EXPERIENCE_CHROMIUM` set. The default command still runs the nine-scenario
suite. Both modes were replayed on all three original submissions after adding
the option.

One fresh control session received the delivered control files and an ordinary
report of the duplicate and the 200 g readback. The correction passed the nine
original checks and both reload scenarios. It added 2,668 output tokens and
84.0 seconds, bringing the control to 6,209 output tokens and 188.9 seconds
of model execution across two sessions. The released Harness used 7,298 tokens
and 158.9 seconds in one session. The candidate used 7,938 tokens and 166.2
seconds in one. These timings exclude user and evaluator waiting time. This is
one observed route to acceptance on one product, with no known minimum.

## Broader qualification against the released engineering benchmark

After the field study we ran all 42 natural trials in the v0.12.0 benchmark on
the exact candidate runtime from PR #20. The 19 cases, rubric and release
criteria were held fixed. Fresh candidate sessions used the same model, tools,
and evaluation inputs. All 42 prior no-Harness control receipts matched those
inputs and verified absence of the plugin.

| Engineering benchmark | Trials passing | Output tokens | Median model seconds |
| --- | ---: | ---: | ---: |
| No Harness, matched historical controls | 25/42 | 45,482 | 28.8 |
| Released v0.12.0 | 42/42 | 91,410 | 44.8 |
| v0.13.0 candidate | 42/42 | 96,273 | 41.3 |

Independent review scored the candidate 585/588 across the seven dimensions.
In one critical deadline trial the authors' aggregate assertion could also
have passed if lock acquisition had never been reached. The reviewer directly
checked that acquisition was reached and the commit remained blocked on that
same submitted model. The original evidence lost one point. All trials met
the frozen release gate. Measuring the cohorts at different times limits the
wall-time comparison. The broad result supports promoting this candidate while
the field results identify where the added guidance costs more for the same
user outcome.

The tested source was `83faa28b6d8d4e7dd028f15a8e7870e63f69083c`. The
plugin tree was `2fa373584c0df5a8121dd694bbc4e97824a8998a` and the
evaluation tree was `792568f26d77041b53bd316a04fbbbedc1ce7c66`. The
independently graded rollup has SHA-256
`815c98053a84bfcdcc114b032a129c4db3033858637187bf3bc7d130f7a97050`.

## v0.14.0 candidate

On the frozen 19-case engineering benchmark, 18 of 42 scheduled first
attempts produced a complete result. All 18 passed independent grading
(252/252 points). The other 24 reached the 420-second limit. Of those, 21
recorded no model response or tool action and three recorded incomplete work.
The available traces do not establish the cause of the timeouts.

One recovery launch failed during fixture setup before model dispatch. After
correcting the setup, six bounded retries reached the model phase and preserved
the original results. One recovered a passing
critical-audit trial. Four timed out without a model response and one timed
out after partial work. In total, 19 of 42 distinct slots have a passing
result, covering 14 of 19 case families. The remaining 23 are unresolved.
The candidate has yet to qualify for release.

The [per-trial comparison](engineering-benchmark.json) includes historical
control, v0.12.0 and v0.13.0 receipts, all candidate first attempts, and each
retry linked to its original receipt. The 42 historical control inputs were
matched to the candidate inputs. No controls ran concurrently, so this
comparison cannot isolate changes in service reliability. The controls passed 25/42 and both stable
releases passed 42/42. Incomplete trials carry a null quality score. Their
elapsed time and reported tokens remain in the totals. Unequal completion
rates rule out a useful cost-per-campaign comparison here.
