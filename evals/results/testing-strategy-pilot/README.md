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
