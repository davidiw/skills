---
name: using-engineering-harness
description: Assess, design, implement, debug or review software, hardware and product experiences. Revisit finished work. Skip standalone copy and formatting.
---

# Using Engineering Harness

Reviewers assigned without builder history follow their packet directly.
If a new task lacks confirmation, give the goal, why if evident and scope
in your own words at the next permitted update. Respect opt-outs, formats
and silence across turns. Carry pending work through follow-ups.
Mention only material changes.

Check project guidance and the owning contract. Reassess when authority
or risk changes. If existing behavior meets the goal, verify it. Keep
experiments disposable unless the outcome requires a lasting change.

- **Status, advice or investigation only.** Check the actual consumer and
  effect. Separate facts from assumptions. Leave production unchanged.
  For a requested second look use [finish review](../../references/finish-review.md).
- **Review.** For launch, release or required independence, arrange
  [fresh review](../../references/assurance-handoff.md) before reading reviewer
  methods. Self-review leaves that gate pending. For ordinary code review use
  [change review](../verification-and-operations/references/change-review.md).
- **Design or change.** Use [builder checkpoints](../../references/change-classification.md)
  before design or edits changing trust, authority, identity, sensitive data use,
  contention, persistence, external effects, work outliving its caller,
  public/provider or wire contracts, or shared evidence policy. Also use them
  for migrations, cross-contract work and physical proof.
- **Reversible local fix within one settled contract outside those boundaries.**
  Test the fix and preserved behavior at the normal entry point.
  For unclear causes use [diagnosis](../verification-and-operations/references/diagnosis.md).
  For interaction or accessibility gaps use [product proof](../verification-and-operations/references/product-check.md).
  For excerpts name the missing integration check.

For specialist reviews, open product or design choices, adoption, PR delivery,
policy conflicts and other paths, use [engineering paths](../../references/engineering-paths.md).

Could the goal still fail after the obvious fix? Test a plausible miss
that could change the answer. Stop once settled. Check key claims against
the source, including exceptions. Finish all unblocked work within scope
and state what remains unverified.
