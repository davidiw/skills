---
name: using-engineering-harness
description: "Route engineering changes, debugging, architecture, and code review. Coordinate independent reviews of corrections before integration. Route security and privacy reviews of changes or whole releases. Resume earlier work, compare results and evaluate product or engineering proposals. Route product flows, interfaces and brand identity, PCB/mechanical CAD, hardware qualification and manufacturing handoffs, shared testing and evidence policy, adoption and hardening. Keep routine fixes minimal."
---

# Using Engineering Harness

Read repository instructions and the accepted owner contract. For consequential
work, discover its canonical policy and enforcement owner through
`engineering-harness.json`; a task need not name this skill. Implementation,
integration and publication stay within the user's respective authorization.
Harness owns the engineering workflow; use other skills only for a distinct
utility or an explicit user/repository requirement, not a second overlapping
workflow. Their tools do not choose scope, owners or review gates.
For requests limited to planning or critique, inspect and propose without
changing production. When a proposal leaves a build-or-reuse choice open,
use project evidence first. If it doesn't settle the choice, check how a
maintained tool or published method handles a representative input. Explain
what to reuse, build or defer and what would change that recommendation.

For each protected boundary the proposal changes, name the review an
implementation would need and why. A change to authorization and a change
to what sensitive data is collected can occur in the same design. To build or
redesign a product experience, follow the
builder scope checkpoint and [experience routing](../../references/experience-routing.md).

## Select the path

When a follow-up relies on earlier work, recover the intended outcome and
settled choices from available conversation and project records. Verify facts
that may have changed against the current result, receipt or actual target.
Use a reversible assumption for an ordinary detail. If the subject or a
choice that changes the outcome is still unclear, ask one focused question.
Carry an authorized fix through the user action that shows it worked.

When asked to check or ensure a condition, inspect the controlling state and
evidence of the requested effect. If the existing evidence satisfies the
requested condition and its acceptance criteria, report it and finish. If they disagree, follow the discrepancy through the authorized path.
A request to investigate or recommend authorizes a finding; apply a remedy
when the request also authorizes that action.

- **Minimal change:** local and reversible inside one accepted owner/contract,
  with settled experience intent and without changed sensitive semantics, shared
  contention, durable/external effects or migration. Use the existing focused
  checks. When the change lives only in an excerpt, name the remaining check
  where it will be integrated. Settled copy, pure parser/library and static-page
  changes normally finish here. Reclassify if the solution broadens.
  If the cause remains unresolved, use the conditional
  [diagnosis method](../verification-and-operations/references/diagnosis.md);
  reading a method does not require its owner skill or an architecture exercise.
- **Review only:** keep production unchanged and skip builder checkpoints.
  A reviewer assigned this gate through actual no-history delegation performs
  and records it here. For release or launch review, explicit independence, or
  another required independent gate, the initial agent coordinates the
  [handoff](../../references/assurance-handoff.md) before reading the reviewer
  body. For a correction, hand off the prior receipt and the current snapshot;
  return the reviewer's evidence and confidence for each remaining finding.
  If delegation is disabled or unavailable, record self-review and leave the
  independent gate pending. Ordinary source reviews select their lens directly.
  Select the primary requested lens: [security](../security-assurance/SKILL.md),
  [privacy](../privacy-assurance/SKILL.md),
  [verification](../verification-and-operations/SKILL.md), an
  [experience owner](../../references/experience-routing.md), or the
  [change-review method](../verification-and-operations/references/change-review.md).
  For electrical, PCB/CAD or assembly review, use
  [hardware engineering](../hardware-engineering/SKILL.md); for physical test
  evidence or bench readiness, use [hardware qualification](../hardware-qualification/SKILL.md).
  Named flows use changed-path mode; launch/whole-system work uses release
  inventory mode. Combine fresh contexts only for distinct required lenses.
  A standalone review or audit still returns its scoped receipt to the
  coordinator. For broad, cross-owner, or reopened requests, the coordinator
  may use the conditional completion check in
  [change classification](../../references/change-classification.md) after
  corrections. This check is evidence sufficiency only and does not extend the
  adversarial review budget or replace a required gate.
- **Other change or design:** complete the
  [builder checkpoints](../../references/change-classification.md) in order before
  designing or editing. Material expansion into a shared/cross-cutting responsibility
  or widened accepted contract needs explicit approval of the concrete proposal.
  **Do not edit across an unresolved or unapproved scope boundary.** Continue
  independent authorized work. For decomposable authorized execution, use the
  builder's bounded worker assignment rather than making the coordinator repeat
  worker search, edits, or long commands.

**Adopt:** use the [profile helper](../../scripts/profile_repository.py) and
[discovery](../../references/profile-discovery.md). **Bootstrap:** start with
architecture foundations. **Harden:** start with architecture hardening.
All three retain the builder scope checkpoint.

Before policy conflict stops authorized work, apply
[precedence](../../references/precedence-and-exceptions.md). When the user or
repository authorizes PR delivery, including a standing user preference, apply
[PR delivery](../verification-and-operations/references/reviewable-commits.md#pr-delivery)
at the first coherent commit. Before final branch
review/integration, apply [reviewable commits](../verification-and-operations/references/reviewable-commits.md)
and bind subsequent evidence to the resulting exact revision.
