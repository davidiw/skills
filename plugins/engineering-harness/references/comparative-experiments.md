# Comparing runnable alternatives

Use this method when an open design choice depends on experiencing or measuring a difference, or when successive improvements must meet a measurable goal. For a settled change with a known check, run that check.

## Choose a design

1. Identify the decision, who can make it and what observation could change it. Select two materially different approaches. Include today's behavior when it is a viable choice. Hold the input, environment and acceptance criteria constant.
2. Make the smallest disposable versions that expose the difference. Use the project's scratch convention. For an interaction, make each version reachable through one labeled switcher or equivalent entry points. For computation, feed both the same representative workload. Exercise each path and keep the observed output next to the input and command.
3. Compare on what the user needs to decide. Report a disqualifying failure even when that version otherwise looks better. If an owner must judge recognition, comfort or comprehension, hand them the runnable comparison and identify the open question. A surrogate metric qualifies only the property it measures.
4. Recommend a direction and say which observation supports it or would reverse it. A tie can justify keeping today's behavior. Implement a selected design through its existing owner when the task authorizes implementation.

## Improve a measured result

Reproduce the problem on the workload that matters. Fix the metric and direction, target, acceptable error or noise, correctness guardrails and a sensible stopping point before trying changes. Measure the starting revision. A missing reproduction calls for a better workload.

Try one consequential change at a time against the current best. Rerun the same workload under comparable conditions and repeat measurements when noise could reverse the ranking. Keep a compact record of the hypothesis, revision or variant, observed result, correctness result and decision. Retain changes that earn their cost. Drop a faster variant if it loses required results.

When several attempts depend on the same explanation, identify one observation that would disprove it. Test that before spending another iteration on the same idea. Stop when the target is reproducibly met, a guardrail excludes the remaining approaches, or further information costs more than the open decision warrants. Report the best verified result, remaining gap and next plausible experiment if one remains.
