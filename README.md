# David's Skills

Install any of these plugins independently from the Codex marketplace in
[`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json).

| Plugin | Use it for |
| --- | --- |
| [Create 3D Assets](plugins/create-3d-assets/skills/create-3d-assets/SKILL.md) | Modeling, motion, export and in-scene comparisons |
| [Write Stories](plugins/write-stories/skills/write-stories/SKILL.md) | Fiction, dialogue, editing, branching stories and continuity |
| [Engineering Harness](#engineering-harness) | Software and hardware engineering, verification and review |

## Install the creative plugins

Use a reviewed commit containing the plugins. For example, from this checkout
after the commit has landed on GitHub, run the registration command once
and choose either or both install commands.

```bash
codex plugin marketplace add davidiw/skills --ref "$(git rev-parse HEAD)"
codex plugin add create-3d-assets@davidiw-skills
codex plugin add write-stories@davidiw-skills
```

If the marketplace is already pinned to another revision, record that pin and
your installed plugins before removing the registration with
`codex plugin marketplace remove davidiw-skills`. Register the new revision and
reinstall the plugins you use. Start a fresh session. Neither creative plugin
requires Engineering Harness. The older harness tag below predates both.

The optional [motion comparison tool](plugins/create-3d-assets/skills/create-3d-assets/references/motion.md)
and its tests require Python 3, ffprobe and FFmpeg with libx264 and
`-fps_mode` support. Run `python3 -B tests/test_compare_motion.py` from the checkout.

## Engineering Harness

Engineering Harness is an owned Codex plugin for making consequential software and hardware
changes without imposing distributed-system ceremony on ordinary work. It helps
an agent locate authority, reason about lifetime and contracts, preserve data
and compatibility, and produce evidence appropriate to the actual risk.

It is not a framework, architecture replacement, issue tracker, deployment
system, mandatory document set, or durable-runtime vendor. Repository-specific
instructions and accepted product decisions remain authoritative.

Stable **0.17.0** simplifies routing, preserves existing profiles and
checks native client traces. See the [changes and migration](CHANGELOG.md).

### Install the harness alone

Install the immutable **0.17.0** stable release:

```bash
codex plugin marketplace add davidiw/skills --ref v0.17.0
codex plugin add engineering-harness@davidiw-skills
```

To upgrade an existing registration pinned to an older release, first run
`codex plugin marketplace remove davidiw-skills`, then run both commands above.

For 0.17.0 installations and upgrades, open `/hooks` in Codex CLI.
Review the [startup command and files](docs/startup.md#codex) before
trusting the hook. Start a fresh session and check delivery. If you leave
the hook untrusted, invoke `$using-engineering-harness` explicitly when
needed. The startup confirmation depends on hook delivery.

Use `--ref main` only for deliberate development/nightly testing. Evidence and
repository profiles name the harness policy version they used; stable tags are
immutable.

For local development, pass the checkout root containing
`.agents/plugins/marketplace.json`; the marketplace selects the runtime subdirectory:

```bash
codex plugin marketplace add /path/to/skills-checkout
codex plugin add engineering-harness@davidiw-skills
```

## Four workflows

Ordinary requests can enter `change` through the public router when the client
selects it. Invoke `$using-engineering-harness` when explicitly asking to
bootstrap, adopt, harden, or diagnose routing. The router loads specialist
guidance internally; users do not select specialist skills.

### Bootstrap

Use for a new repository or major new subsystem. The harness establishes the
smallest useful authority map, quality scenarios, capability profile, boundary
checks, and verification path. A small project should remain small.

### Adopt

For a repository without a profile, generate a proposal from the Engineering
Harness checkout. Omit the output option to preview it on stdout. If an
accepted profile exists, start with the drift check below.

```bash
python3 plugins/engineering-harness/scripts/profile_repository.py TARGET_REPOSITORY \
  --output TARGET_REPOSITORY/engineering-harness.proposed.json
```

The proposal records confidence and relative evidence paths. Review uncertain
signals, assign real repository enforcement owners, record any approved scoped
exceptions, and save the reviewed profile as `engineering-harness.json` with
status `accepted`. For an existing profile, reconcile only the reviewed
differences. Preserve project decisions, sources, owners and exceptions.
Check drift without editing the profile:

```bash
python3 plugins/engineering-harness/scripts/profile_repository.py TARGET_REPOSITORY \
  --check TARGET_REPOSITORY/engineering-harness.json
```

Discovery proposes; it does not overrule repository decisions or prove a
capability absent. See
[`plugins/engineering-harness/references/profile-discovery.md`](plugins/engineering-harness/references/profile-discovery.md).

### Make the harness discoverable in a project

Install the plugin first. A client can show only skill names and paths.
On Codex CLI 0.178.0, `codex exec -c features.omit_skill_descriptions=false`
exposes descriptions for a run. This affects every listed skill. Check the
rendered catalog before attributing behavior to a description change.
For a repository that should routinely use the harness, review the
[short project instruction](plugins/engineering-harness/templates/agent-routing.md).
These commands add it once and verify the text.

```sh
python3 plugins/engineering-harness/scripts/profile_repository.py TARGET_REPOSITORY --install-routing
python3 plugins/engineering-harness/scripts/profile_repository.py TARGET_REPOSITORY --check-routing
```

Review the AGENTS.md diff. Keep equivalent custom rules in their owning file.
The [startup integration and doctor](docs/startup.md) can provide
routing and confirmation across projects. Check for duplicates before opting
in. The [comparison](evals/results/first-turn/README.md) covers the limits.
Start a fresh session in the target directory and check actual tool actions.
A matching instruction or an installed plugin alone cannot establish use.
See the [discovery comparison](evals/results/discovery/README.md) for
measured activation, task results and cost.

### Run a preservation check with the project tests

Use [the project test guide](scripts/lib/project-suite.md) to run an
existing replay alongside the normal test suite. This is optional and
independent of agent startup.

### Take a second look

At the end of a task, ask **“What could we do better?”** or
**“Run a finish review.”** In a new chat, name the change and what it
was meant to achieve. For explicit invocation use
`$using-engineering-harness Run a finish review on this change.`

Expect a check of the actual result, any unfinished commitment, and the
most useful further improvement if there is one. For example, after fixing
a queue that drops work, can a retry now deliver the same notification
twice? The [review](plugins/engineering-harness/references/finish-review.md)
can end with no further recommendation. Ask separately for changes or
include them in the request. This is an on-demand review. It adds no automatic end hook.

### Change

Use for normal implementation, fixes, migrations, and refactors. Internal risk
classification activates only the relevant invariants and specialist guidance.
Minimal work stays on the repository's normal focused path; consequential work
adds only the contracts and evidence its execution path requires.

Version 0.15.0 also handles requests such as these:

- “Let me try both layouts with the same unfinished workout before we choose.”
- “Bring offline search under 100 ms on a full history while preserving the results.”
- “Give the next developer a command that verifies Archive, Undo and reopen.”
- “Could a stalled worker still publish after its replacement takes over? Show me the sequence.”

The [comparison with pstack](docs/reviews/pstack.md) traces these methods to their
sources and compares each package's coverage.

### Harden

Use when incidents, recurring fixes, competing owners, or repeated coordination
guards demonstrate architecture divergence. Hardening consolidates ownership,
repairs the root cause, and prevents recurrence. It is not routine review or a
repository-wide cleanup. Adversarial proof and exact-revision review belong to
verification and operations.

For a named flow or diff, security/privacy assurance stays on the changed path.
For pre-launch or external security/privacy readiness, the same reviewers use
release-wide inventory and coverage matrices, including unchanged and legacy
surfaces. Merely preserving an existing authorization fence or working in a
sensitive repository does not activate an independent assurance review.

The normative workflow is in
[`plugins/engineering-harness/skills/using-engineering-harness/SKILL.md`](plugins/engineering-harness/skills/using-engineering-harness/SKILL.md).

## Capabilities and invariants

[`plugins/engineering-harness/references/invariants.json`](plugins/engineering-harness/references/invariants.json) defines the invariant
catalog, each invariant's single normative owner skill, its consumers, and its
enforcement timing. The generated readable view is
[`plugins/engineering-harness/references/engineering-invariants.md`](plugins/engineering-harness/references/engineering-invariants.md).

A version-controlled `engineering-harness.json` records project capabilities,
active enforcement, exceptions, discovery evidence, and the harness policy
version. [`plugins/engineering-harness/references/capability-activation.json`](plugins/engineering-harness/references/capability-activation.json)
maps capabilities to minimum active invariants.

Cheap deterministic checks normally accompany a declared foundational
boundary. Behavioral, performance, fault, physical, and operational evidence
scales with capability and risk. The harness rejects both missing protection and
speculative infrastructure.

Explicit user intent and repository-authoritative decisions take precedence
over generic recommendations unless an applicable safety constraint prohibits
the action. Conflicts and exceptions are reported rather than silently
rewritten. See
[`plugins/engineering-harness/references/precedence-and-exceptions.md`](plugins/engineering-harness/references/precedence-and-exceptions.md).

## Internal skills

The router progressively loads fourteen internal specialists:

| Skill | Normative responsibility |
| --- | --- |
| `architecture-foundations` | Authority, quality scenarios, ownership, boundaries, and composition |
| `durable-workflows` | Work lifetime, admission, replay, coalescing, fencing, and bounded units |
| `interfaces-and-events` | Independently consumed contracts, event truth, delivery, and boundary types |
| `application-composition` | Shared semantics across runtimes, adapters, UI ownership, and useful paint |
| `data-and-compatibility` | Representations, identity, deletion, migration, repair, and mixed versions |
| `architecture-hardening` | Divergence discovery, consolidation, root-cause repair, and recurrence prevention |
| `verification-and-operations` | Evidence semantics, fault injection, physical proof, exact revisions, and operations |
| `hardware-engineering` | Electrical/power/connector design, PCB/mechanical CAD, sourcing, and manufacturing handoff |
| `hardware-qualification` | First power-up, instrumented experiments, physical qualification, and minimum production circuit evidence |
| `security-assurance` | Authorization and trust threats, including defects outside the invariant catalog |
| `privacy-assurance` | Sensitive data use, derivation, retention, expiry, erasure, and delayed writers |
| `product-experience` | User jobs, task flows, information priority, navigation and recovery |
| `interface-design` | Hierarchy, composition, responsiveness and accessible rendered presentation |
| `brand-and-language` | Proposed/accepted identity and visual intent, naming, voice and product language |

Engineering implementation specialists own engineering invariants. Experience owners
consume those contracts and repository design authority without adding taste invariants. Assurance reviewers consume
them and may identify additional evidenced security/privacy obligations. The package authority map is in [`DESIGN.md`](DESIGN.md).

## Design provenance

The package independently synthesizes external engineering workflows and
lessons from repositories we operate. External work contributed harness,
progressive-disclosure, architecture, interface, and hardening techniques. Our
repositories contributed empirical durability, local-first, account, event,
physical-proof, AI-action, compatibility, and operational failure modes.

There is no runtime dependency on those projects and no claim that a skill maps
one-to-one to an upstream source. Exact reviewed revisions, licenses, adopted
influences, and rejected assumptions are in [`SOURCES.md`](SOURCES.md).

## Validation and versioning

The package uses Python 3 standard-library tooling:

```bash
python3 -m unittest discover -s tests
python3 scripts/validate_package.py
python3 scripts/render_invariants.py --check
python3 plugins/engineering-harness/scripts/validate_profile.py engineering-harness.json
python3 plugins/engineering-harness/scripts/profile_repository.py . --check engineering-harness.json
```

Structural validation does not claim that model evaluations ran. The behavioral
corpus in [`evals/cases.json`](evals/cases.json) contains both positive controls
and explicit over-engineering failures.

The current policy version lives in [`plugins/engineering-harness/.codex-plugin/plugin.json`](plugins/engineering-harness/.codex-plugin/plugin.json).
Release behavior and migration requirements are defined in
[`plugins/engineering-harness/references/versioning.md`](plugins/engineering-harness/references/versioning.md) and recorded in
[`CHANGELOG.md`](CHANGELOG.md).

Engineering Harness is available under the
[`BSD-3-Clause`](LICENSE) license.
