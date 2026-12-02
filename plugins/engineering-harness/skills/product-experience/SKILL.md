---
name: product-experience
description: Diagnose or shape user jobs, task flows, information priority, navigation, and recovery. Use when a meaningful product experience decision is unresolved or UX critique is requested; not for settled presentation fixes.
---

# Product Experience

Own what people are trying to accomplish and how they understand, complete, and
recover from that task. Use the brief and accepted product decisions to set the
scope of the work. In a product proposal, connect the intended end-to-end
experience to the first slice: what decision can someone make with it, and what
important part of the product still needs proof? If a sparse brief supports
materially different user goals, illustrate the difference with a concrete user
action, recommend a direction and identify what would change it. Reuse a goal
the user has already settled.

1. Establish the user, usage situation, job, intended outcome, and accepted
   surface/owner from the brief and repository evidence. Reuse settled facts.
   When the user leaves a decision open, state a reasonable, reversible
   assumption and proceed within the authorized scope. Use the existing scope
   decision when an assumption would exceed that authority.
2. Inspect any current path and available rendering. Separate observed friction
   from source inference and untested hypotheses about user behavior. For
   meaningful experience claims, use the
   [rendered-evidence contract](../interface-design/references/rendered-evidence.md).
3. Decide whether friction concerns product/IA, flow/state, visual treatment,
   language, or implementation. Rank blocked tasks, misleading consequences and
   inaccessible recovery ahead of polish. For navigation or multi-state flows,
   read [tasks and recovery](references/tasks-and-recovery.md).
4. Choose the shape of the work under the router's existing scope decision.
   - **Create:** turn the brief into a primary journey and the smallest
     representative slice that reaches a useful result. Decide where it begins,
     what users need at each step, and how they resume or recover if interrupted.
   - **Evolve:** use the requested outcome and feedback to decide which earlier
     choices still serve the job and which to revisit. Carry the change through
     affected entry points, states, and vocabulary.
   - **Preserve:** for a bounded correction, make the least disruptive change
     sufficient to complete the existing job. Check existing destinations before
     adding one.
5. Implement authorized work and verify the relevant sequence and states. Specify
   observable success without claiming measured comprehension or engagement from
   expert inspection. Preserve useful behavior even when presentation changes.

UI craft belongs to interface-design only when a visual decision remains;
identity/wording belongs to brand-and-language when unresolved. Consume those
contracts without automatic skill fanout. Application Composition owns useful
loading and shared semantics; Durable Workflows owns persistence/recovery mechanics;
authorization remains with its existing owner. Consult exact relevant
[invariants](../../references/invariants.json) only for unresolved engineering
obligations, and [precedence](../../references/precedence-and-exceptions.md) for conflicts.

Done means an in-scope result with relevant experience evidence and explicit
limits, or a concrete approval handback. Ordinary successful work needs a short
result. Keep proposal-only design and critique read-only. Use the existing
fresh-review handoff when independent review is required.
