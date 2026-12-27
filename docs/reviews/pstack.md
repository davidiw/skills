# Engineering Harness and pstack

This comparison uses [pstack 0.15.51][upstream] and Engineering Harness 0.14.0 as the released baseline. It compares the bundled methods that an engineer can invoke. A team can extend either package. In particular, a general instruction to verify a change can lead a capable engineer to any of the checks below. A bundled procedure gives the next engineer a named owner, inputs and a result they can reproduce.

## Goal confirmation in the 0.16.0 development candidate

The [in-your-own-words skill](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/in-your-own-words/SKILL.md)
asks the agent to interpret the underlying problem. [Poteto mode](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/SKILL.md)
pairs that understanding with the first useful action. Our [project
instruction](../../plugins/engineering-harness/templates/agent-routing.md)
makes this available before a skill can be loaded. It adds an opt-out,
respects narrow formats and keeps follow-ups brief. The [continuation
comparison](../../evals/results/continuation/README.md) separates communication
from evidence that the work itself improved.

## What to bring into Harness

| Engineering decision | What pstack contributes | How Harness adopts it in 0.15.0 |
| --- | --- | --- |
| Which design should we build? | [Prototype] runs competing alternatives on a common surface so the reviewer can experience the difference. | Make a disposable, runnable comparison when a consequential choice is genuinely open. Use identical inputs, expose the behavior that would change the choice, and hand the decision to the existing product or architecture owner. |
| Is another optimization worth doing? | [Hillclimb] measures one change at a time against a representative workload and keeps a record of unsuccessful attempts. | Fix the workload, baseline, success target and correctness guardrails before iterating. A plateau calls for testing a different explanation. The team can stop when further measurement would cost more than the decision warrants. |
| Can a fresh checkout verify this feature, including after it changes? | [Create verification] and [maintain verification] pair a project-local driver with feature coverage, environment diagnosis and live maintenance. | Give a recurring user journey a runnable entry in the project's own toolchain. Prove that it detects broken behavior, retains inspectable evidence through cleanup, and works on replay. Re-drive the affected journey when the product changes. |
| Can an older worker publish after a successor takes over? | [Formal verification] selects a property and a checking tool. [Statechart] turns a failed check into an understandable event sequence. | Start with one durable-ordering property, enumerate the reachable states within a stated model, and replay a violating sequence at the real implementation boundary. The package includes a runnable example with a deliberately weakened fence. |

The installed entry points are [comparative experiments](../../plugins/engineering-harness/references/comparative-experiments.md), [project verification drivers](../../plugins/engineering-harness/skills/verification-and-operations/references/reusable-product-verification.md) and [bounded ordering checks](../../plugins/engineering-harness/skills/durable-workflows/references/bounded-ordering.md).

**Why adopt the whole verification workflow?** In one matched authoring exercise, both Harness and Harness with pstack wrote browser checks that caught a no-op Archive button and a wrong storage key. The pstack-assisted handoff also left launch, diagnosis, drive and cleanup instructions, a feature map, and four retained screenshots. That is a concrete benefit for the *next* engineer. The exercise alone gives no reason to prefer one package's defect detection rate.

The [native qualification results](../../evals/results/pstack-native/README.md) include the later driver replay, an observed false pass and the corrected procedure.

## What Harness has that pstack could adopt

| Capability | Closest bundled pstack method | What Harness supplies beyond it |
| --- | --- | --- |
| Adopting a repository and detecting policy drift | [Setup] configures models and role budgets. Project-local verification skills preserve knowledge of a particular feature. | A scanner proposes capabilities from repository evidence. An owner accepts or rejects the findings and identifies enforcement points. A drift check reopens a rejected finding when its underlying evidence changes. This makes inherited policy decisions inspectable across revisions. [Profile discovery][profiles] |
| Crash recovery and mixed-version upgrades | [Idempotency] explicitly asks about every crash point. [Formal verification] can explore event orders. | A failure matrix distinguishes effect, acknowledgment and authoritative readback, stale executors and account switches. The migration contract enumerates live readers, persisted work, supported versions and rollback binaries. An old mobile client with a queued write is an explicit test subject. [Failure matrix][durable] · [Migration contract][migration] |
| Launch-wide privacy and security assurance | [Blast radius] traces affected code and [shipping] verifies the patches in a release stack. | Separate owners can inventory the entire launch surface, including unchanged services. Privacy traces deletion through offline writers, processors and restored backups. Security checks trust boundaries across the release and records uncovered surfaces. [Privacy lifecycle][privacy] · [Release surface][security] |
| CAD, board bring-up and production qualification | [Create verification] provides a general pattern for driving a product and capturing observations. | Harness has design and qualification owners for physical systems. An operator records board revision, probe bandwidth, loads, operating corners and which measurements remain outstanding. The evidence contract distinguishes code, automated results, observations on the target and authority to release. [Bench qualification][bench] · [Evidence contract][evidence] |

The most transferable idea for pstack is the distinction between a good experiment and the claim it qualifies. A model can exclude a race within its bounds. A live driver can show what one build did. A qualified board or a privacy-ready launch needs additional evidence drawn from a different population. Harness gives each claim an owner and a place to record what remains unknown.

## Where to go next

1. **Blinded product evaluations.** pstack's [eval playbook][eval] hides variant identity from authors and judges and checks for contamination. Extend Harness's existing natural-prompt evaluations when human preference can change a decision. A useful first trial would present two anonymized outputs in counterbalanced order and record whether the preference survives the swap.
2. **Candidate cross-review.** [Arena] has competing builders judge the other candidates and graft useful pieces into a selected base. Try this on one expensive, open implementation choice. Compare the combined result with the best standalone candidate on the same workload and include the extra effort. Make it a default only if that cost buys a better result.
3. **Captured-trace diagnosis.** [Trace forensics][trace] starts from an existing profile or trace, reduces it to a queryable dataset and ties the finding back to a source location. An adoption trial should ask whether starting from the same capture yields a more specific, reproducible diagnosis than Harness's current debugging method.

[upstream]: https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack
[Prototype]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/prototype.md
[Hillclimb]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/hillclimb.md
[Create verification]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/create-verification-skill/SKILL.md
[maintain verification]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/maintain-verification-skill/SKILL.md
[Formal verification]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/create-formal-verification-skill/SKILL.md
[Statechart]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/statechart/SKILL.md
[Setup]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/setup-pstack/SKILL.md
[Idempotency]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/principle-make-operations-idempotent/SKILL.md
[Blast radius]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/blast-radius/SKILL.md
[shipping]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/shipping.md
[eval]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/eval.md
[Arena]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/arena/SKILL.md
[trace]: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/trace-forensics.md
[profiles]: ../../plugins/engineering-harness/references/profile-discovery.md
[durable]: ../../plugins/engineering-harness/skills/durable-workflows/references/failure-matrix.md
[migration]: ../../plugins/engineering-harness/skills/data-and-compatibility/references/compatibility-and-migrations.md
[privacy]: ../../plugins/engineering-harness/skills/privacy-assurance/references/release-data-lifecycle.md
[security]: ../../plugins/engineering-harness/skills/security-assurance/references/release-surface.md
[bench]: ../../plugins/engineering-harness/skills/hardware-qualification/references/bench-and-production.md
[evidence]: ../../plugins/engineering-harness/skills/verification-and-operations/references/evidence-contract.md
