# Engineering paths

Read repository instructions and the accepted owner contract. For consequential
work, discover its canonical policy and enforcement owner through
`engineering-harness.json`; a task need not name this skill. Implementation,
integration and publication stay within the user's respective authorization.
Harness owns the engineering workflow; use other skills only for a distinct
utility or an explicit user/repository requirement, not a second overlapping
workflow. Their tools do not choose scope, owners or review gates.
For requests limited to planning or critique, inspect and propose without
changing production. If implementing a proposal would change a protected
boundary, name the independent review it would trigger and why. To build or
redesign a product experience, follow the
builder scope checkpoint and [experience routing](../references/experience-routing.md).

## Select the path

When asked to check or ensure a condition, inspect the controlling state and
evidence of the requested effect. If the existing evidence satisfies the
requested condition and its acceptance criteria, report it and finish. If they disagree, follow the discrepancy through the authorized path.
A request to investigate or recommend authorizes a finding; apply a remedy
when the request also authorizes that action.

For an open design choice that needs runnable alternatives, or sustained
optimization against a target, use [comparative experiments](../references/comparative-experiments.md).
For a reusable project verification driver, use [driver authoring and maintenance](../skills/verification-and-operations/references/reusable-product-verification.md).
For an explicit request to model-check durable event orderings, use
[durable workflows](../skills/durable-workflows/SKILL.md). An investigation can run
disposable experiments while leaving production unchanged.

- **Review only:** keep production unchanged and skip builder checkpoints.
  A reviewer assigned this gate through actual no-history delegation performs
  and records it here. For release or launch review, explicit independence, or
  another required independent gate, the initial agent coordinates the
  [handoff](../references/assurance-handoff.md) before reading the reviewer
  body. Send neutral evidence to a fresh reviewer assigned the requested gate.
  If delegation is disabled or unavailable, record self-review and leave the
  independent gate pending. Ordinary source reviews select their lens directly.
  Select the primary requested lens: [security](../skills/security-assurance/SKILL.md),
  [privacy](../skills/privacy-assurance/SKILL.md),
  [verification](../skills/verification-and-operations/SKILL.md), an
  [experience owner](../references/experience-routing.md), or the
  [change-review method](../skills/verification-and-operations/references/change-review.md).
  For electrical, PCB/CAD or assembly review, use
  [hardware engineering](../skills/hardware-engineering/SKILL.md); for physical test
  evidence or bench readiness, use [hardware qualification](../skills/hardware-qualification/SKILL.md).
  Named flows use changed-path mode; launch/whole-system work uses release
  inventory mode. Combine fresh contexts only for distinct required lenses.
  A standalone review or audit still returns its scoped receipt to the
  coordinator. For broad, cross-owner, or reopened requests, the coordinator
  may use the conditional completion check in
  [change classification](../references/change-classification.md) after
  corrections. This check is evidence sufficiency only and does not extend the
  adversarial review budget or replace a required gate.
- **Other change or design:** complete the
  [builder checkpoints](../references/change-classification.md) in order before
  designing or editing. Material expansion into a shared/cross-cutting responsibility
  or widened accepted contract needs explicit approval of the concrete proposal.
  **Do not edit across an unresolved or unapproved scope boundary.** Continue
  independent authorized work. For decomposable authorized execution, use the
  builder's bounded worker assignment rather than making the coordinator repeat
  worker search, edits, or long commands.

**Adopt:** include [project routing](../references/profile-discovery.md#project-routing) with agent guidance. Use the [profile helper](../scripts/profile_repository.py) and
[discovery](../references/profile-discovery.md). **Bootstrap:** start with
architecture foundations. **Harden:** start with architecture hardening.
All three retain the builder scope checkpoint.

Before policy conflict stops authorized work, apply
[precedence](../references/precedence-and-exceptions.md). When the user or
repository authorizes PR delivery, including a standing user preference, apply
[PR delivery](../skills/verification-and-operations/references/reviewable-commits.md#pr-delivery)
at the first coherent commit. Before final branch
review/integration, apply [reviewable commits](../skills/verification-and-operations/references/reviewable-commits.md)
and bind subsequent evidence to the resulting exact revision.
