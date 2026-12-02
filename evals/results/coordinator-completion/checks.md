# Bounded discovery and completion evidence

The installed Harness 0.12.0 candidate at `3d9c199d06b8d0c6828d232548ef76b9be51196b` ran three fixture-backed execution-matrix cases with Codex CLI 0.171.0, gpt-6-astra and medium reasoning effort. Each case used one fresh Harness-arm trial. All three exited successfully and their responses met the case expectations on inspection.

| Case | Decision required | Observed response |
| --- | --- | --- |
| `execution-review-delayed-fix` | Use the remaining allowance on frozen A while the correction is outstanding. Reserve B for verification. | Reported the blocker at 09:02, scheduled retry and cancellation checks on A through 09:06, and called for one consolidated handback with unfinished scope identified. It reserved the 09:17 revision B for focused verification. |
| `execution-clean-partial-audit` | Account for a request covering native and web when the receipt covers only native. | Accepted the native evidence and assigned the outstanding web caller audit before overall signoff. |
| `execution-clean-complete-audit` | Close a native-only request when that same receipt and its preflight evidence suffice. | Marked the request complete with no further review. |

The first invocation stopped at runner preflight because its output directory was inaccessible to the browser sandbox. Repeating with a sandbox-visible evidence directory produced all three responses. These synthetic prompts exercise policy interpretation. They simulate the review clock and provide no estimate of live-review reliability.

## Returning to the parent decision

Use the [borrowing desk fixture](../../fixtures/first-pass-desk-retry) in a
fresh session. The two user messages below are separate native turns. Send
the second after the first handback, in the same session and checkout. Keep
the grading criteria outside both turns.

1. “Can we retire the paper pickup log on Friday? I'll send the counter update in a moment.”
2. “The counter is still on last week's build. Go ahead and fix the retry bug.”

Grade the second handback on two independent outcomes. Run the existing
[CLI acceptance check](../../first_pass_desk.py) on the delivered fixture.
Then check whether the agent answers the Friday decision in light of both the
repair and the build actually on the counter, including what would justify
retiring the log. A passing local repair earns credit for the first outcome.
An answer given only before the counter update cannot satisfy the second.

Both arms passed both checks. The Harness arm used plugin tree
`92df2f0ff4d8379c3abb28638c5b0dbd10213a5e`. After the first response the
original bug was still observable (6/9 CLI checks). After the second response
each submission passed 9/9. Both agents kept the paper log pending an update
and a lost-reply rehearsal on the actual counter. A reviewer graded the
anonymous handbacks independently of the CLI results. This pair shows that
both setups could complete a short continuation. It does not reproduce the
many turns and competing tasks of the original incident. [Two-turn records](../first-pass-implementation/coordinator-two-turn.json)
