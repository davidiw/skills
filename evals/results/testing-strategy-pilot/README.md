# Testing strategy pilot

The [brief](brief.txt) asks how to decide whether volunteers can rely on a food
depot intake app. It gives the team two devices, staging, 30 labels and one
afternoon with the shift lead. This measures the quality of a proposed strategy.
It gives no evidence about an actual food depot, app, provider or deployment.

Before running any model, we froze the [scoring rules](rubric.txt). Six
dimensions receive 0, 1 or 2 points. A strategy qualifies at 9/12 or above,
with full credit on the independent next-shift inventory check and the
committed Receive with a lost acknowledgment, at least one point for
evaluating suggestion quality, and no claim that the proposed tests have
already run. Two reviewers scored anonymous responses independently.

## Results

Ten model and Harness configurations produced nine strategies in twelve
execution attempts. Six strategies qualified. Three attempts on the older
Codex model reached 600 seconds without a response. The original attempts
and the two retries remain in the [comparison ledger](../proposal-comparison/trials.jsonl).
The native agy CLI also rejected Max before a model turn started.

| Host and model | Guidance | Effort requested | Score out of 12 | Pilot screen |
| --- | --- | --- | ---: | --- |
| Codex GPT-6.2 Astra | Control | High | [11](answers/hazel.md) | Pass |
| Codex GPT-6.2 Astra | v0.13 | High | [11](answers/yew.md) | Pass |
| Codex GPT-6.2 Astra | v0.14 candidate | High | [12](answers/lime.md) | Pass |
| Codex GPT-6 Astra | Control | High | [11](answers/ash.md) | Pass |
| Codex GPT-6 Astra | v0.13 | High | — | Timed out twice |
| Codex GPT-6 Astra | v0.14 candidate | High | [12](answers/elm.md) | Pass on retry |
| Claude Code, Opus 5.5 | Native | Max | [12](answers/oak.md) | Pass |
| agy, Gemini 4 Neon | Native | XHigh | [11](answers/alder.md) | Missed committed-receipt recovery |
| local-reason, Qwen 3.5 35B | Native | High | [7](answers/cedar.md) | Below threshold |
| local-audit, Gemma 4 31B | Native | High | [6](answers/willow.md) | Below threshold |

Both reviewers agreed on all nine pass/fail decisions and 53 of 54 individual
scores. On the current Codex candidate they scored configuration evidence 1
and 2. The adjudicated score was 2 because the plan used the pilot recognition
service, verified the injected fault in staging and required separate first-shift
reconciliation. This changed one point and left the pilot verdict unchanged.
The current Codex control, release and candidate used 1,059, 1,087 and 1,372
reported output tokens respectively. The local clients requested high effort;
backend enforcement of that setting was unconfirmed. See the [two reviews
and adjudication](grades.json) and [native usage and setup records](provenance.json).

## Interpreting the screen

Use the within-host Codex comparison to assess the incremental value of the
Harness. The other models provide independent examples of testing strategies.
They used different native interfaces, model families, reasoning controls and
tool permissions. A single answer per configuration cannot establish a model
ranking or the effect of raising reasoning effort. The clients accepted the
reported settings. The study sampled no lower-effort arm.

The most informative miss was a proposal that scored 11/12. It specified
offline receiving, repeat taps and stock reconciliation. Its fault injection
never established whether the server had committed when the reply disappeared.
It therefore missed a required condition. The strongest answers gave the
reviewer a way to establish that condition, and an observable result that a
faulty implementation could fail.

## What a discriminating test looks like

Start with 10 cans on the staging tablet. The label assistant suggests one case.
The volunteer corrects it to six cans and taps Receive. Let staging commit the
receipt, then withhold its reply. Reopen the phone and retry. On a fresh tablet
read, the expected stock is 16 cans and there is one new receipt. A result of
22 catches a duplicate write. A result of 11 catches a lost correction. Repeating
with the network disabled *before* submission covers a different failure.
Two legitimate six-can deliveries with the same label should reach 22 and have
two distinct receipts.

Use the shift lead's independent label key to score what the assistant originally
suggested, what the volunteer corrected, and what reached stock. Disconnect the
tablet while another receipt commits. Check what the incoming shift sees while
the tablet is stale and confirm its stock after reconnection. If the lead cannot
tell when stock is current, the team can shadow the paper process while it
resolves the discrepancy.

These quantities are illustrative. None of these product tests ran in the study.

## Moving the clues out of the prompt

The original brief told the agent about the two devices, intermittent Wi-Fi,
30 labels and the next shift. In a follow-up we put the same product facts and
constraints in the project's README. The user asked only “How would you test
this before next week?” Both Codex GPT-6.2 Astra High runs read the README.
The same two reviewers scored the answers using the original rubric.

| Prompt and available facts | Control | v0.14 candidate |
| --- | --- | --- |
| Facts and request supplied together | 11/12, pass | 12/12, pass |
| Short request, facts in the project | 9/12, missed mandatory recovery | 10/12, pass |

The terse control proposed cutting Wi-Fi immediately after tapping Receive.
The candidate specified a staging commit followed by reply suppression. Each
cell represents one fresh attempt. Both the wording of the question and
the location of the project facts changed. This comparison cannot separate
their effects from variation between runs.

The terse study records include the short request, project facts, answers, and
grades. [Evidence and grades](terse/provenance.json) · [Request](terse/prompt.txt) ·
[Project README](terse/answers/README.md)

## An actual follow-up

We also replayed a short question from prior engineering work. The historical
checkout already contained the finished benchmark. Six earlier conversational
turns referred to it as pending. We deliberately omitted later replies that
gave away the answer. Where used, those excerpts were passed as labeled text
in one input. Automatic retrieval from a user's account was outside this test.

| Context available for the same question | Control | v0.14 candidate |
| --- | --- | --- |
| Earlier discussion and checkout | Found the completed comparison, 8/8 | Repeated the stale pending status, 4/8 |
| Checkout alone | Identified the releases but missed the benchmark, 3/8 | Found both releases' 42/42 result, the cost and a concrete behavioral difference, 7/8 |
| Neither | Asked what the numbers referred to | Asked what the numbers referred to |

The candidate had the Harness installed in all three conditions. Only the
checkout-alone run opened the router. The stale answer occurred without an
observed specialist or router read.

The 7/8 answer illustrates a flaw in our scoring rule. It answered the user's
head-to-head question. The frozen rubric also required volunteering the
no-Harness control score, so it missed the formal gate. We kept the score and
would treat the optional comparator as a diagnostic in a future study.

The two experiments test different abilities. The first asks whether an agent
can find relevant facts while designing a test. The second asks whether it can
use prior dialogue to identify the subject and newer evidence to update its
answer. Neither measures long-term learning of a user's preferences.
The [follow-up study records](../context-followup/provenance.json) retain
the grades and evidence digests. The conversation and answer texts are private.
