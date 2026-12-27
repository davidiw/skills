# Independent Review Handoff

Use for release gates, explicit independent review and the
[required gates](change-classification.md#owner-and-gates) recorded by the
builder. Ordinary bounded work needs no extra reviewer.

## Prepare and launch

1. For implementation, finish [focused proof](../skills/verification-and-operations/references/focused-proof.md)
   and the cheapest relevant preflight before requesting readiness. Fix
   failures first. Label early design feedback separately. For review-only
   work start with existing evidence. The reviewer owns the assigned checks.
2. Inspect available roles and deferred delegation tools. Prefer a configured
   read-only reviewer. If none fits, record why and use a fresh generic
   reviewer. Respect disabled delegation and permissions. Record the actual
   restriction or error. Self-review leaves a required independent gate pending.
3. Before launch save and hash a neutral packet. Reuse the task record
   and links where possible. Include the outcome, acceptance criteria, scope,
   exclusions, allowed actions, revision, inspected and changed paths, diff or
   content hashes, source locations, contracts, commands, results, retained
   evidence, open decisions, reviewer identity, history setting and assigned
   skill paths. Include the [composition questions](delegation.md) when
   workers changed cooperating owners. Exclude builder reasoning, expected
   findings and persuasive conclusions from all launch fields.
4. Launch with the actual role argument and no builder history
   (`fork_context: false` or equivalent). Send only the packet or a pointer
   and instruction to read it. Name a primary lens. Combine overlapping
   coverage in one context unless distinct obligations or the request
   require separate reviews. Preserve assigned scope across broad campaigns.
5. Assigned reviewers read their methods and inspect source independently.
   No rediscovery, redelegation of the gate, production edits or live probes.
   Use permitted synthetic checks. Keep private reasoning with the reviewer.
   Roles control context, model and permissions. Skills own policy and methods.

## Receipt and corrections

Request all currently known blockers together with severity, confidence,
paths and evidence. Include nonblocking items, unreviewed areas, snapshot
and actual time, context and coverage limits. The complete child response
is the receipt. Retain it directly. For required files use runtime export
or one permitted reviewer write. Otherwise the coordinator saves the
receipt without expanding permissions.

Record the child identity, role, history setting, observed model and effort,
packet path and hash, skills read, snapshot, disposition, misses and pending
gates. Separate builder and reviewer cost when observable. No history fork
alone cannot prove what was forwarded. Record opaque inputs as **assignment
payload unavailable**. Opacity alone does not fail independence. Concrete
unresolved concerns about shared reasoning leave the gate pending.

For high-risk architecture gates the assigned reviewer uses the
[bounded adversarial method](../skills/verification-and-operations/references/adversarial-review.md).
An early warning does not release the frozen snapshot. Wait for the complete
receipt before corrections. Continue unrelated work meanwhile.

Batch authorized fixes. Reuse the reviewer for changed behavior, affected
consumers and regressions. Check what a correction removed or displaced
through the real consumer or a representative shared fixture. Preserve
prior coverage. Reopen other areas only for changed assumptions, expanded
scope or newly reachable behavior. Record a later blocker as an initial
review miss if materially present and reasonably discoverable earlier,
unless the area was explicitly unreviewed or unavailable.

The coordinator checks the [original outcome](change-classification.md#coordinator-completion-loop)
even after a clean review. For a separate coverage judgment reuse an
independent reviewer or send the corrected snapshot, request, amendments,
evidence and limits to a fresh reviewer. Ask which outcome lacks proof.
Direct replay may settle a coverage question but cannot replace a required
independent receipt. Freeze after corrections and bind final acceptance to
that revision. A later edit requires affected checks and a new freeze.
