# Skills Harness

One install per client covers engineering, 3D assets and storytelling.
The entry point follows the task, even when it crosses domains. The
existing plugin ID `engineering-harness` and public skill name
`using-engineering-harness` still work.

| Request | Internal guidance |
| --- | --- |
| Revise a scene or preserve a player's choices | [Write Stories](plugins/engineering-harness/skills/write-stories/SKILL.md) |
| Model a prop or isolate a motion problem | [Create 3D Assets](plugins/engineering-harness/skills/create-3d-assets/SKILL.md) |
| Build, assess or debug software and hardware | [Engineering workflows](#engineering-workflows) |
| Create a playable scene | Combine the relevant methods and verify the transition from dialogue to action |

## Install

For **0.18.0**, use the full SHA of the reviewed merge on main.
From a clean checkout updated to that merge, verify the commit and run

```bash
git rev-parse HEAD
codex plugin marketplace add davidiw/skills --ref "$(git rev-parse HEAD)"
codex plugin add engineering-harness@davidiw-skills
```

For Claude and agy, [stage and install the native packages](docs/startup.md)
from the same commit. Each exposes one router. The optional
[motion helper](plugins/engineering-harness/skills/create-3d-assets/references/motion.md)
and its tests require Python 3, ffprobe and FFmpeg with libx264 and
`-fps_mode` support. Run `python3 -B tests/test_compare_motion.py` from the checkout.

### Upgrade from 0.17.0

Record your current pin, enabled plugins, settings and hook trust. If the
marketplace is pinned to an older revision, remove the registration with
`codex plugin marketplace remove davidiw-skills`, then register and install
as above. Verify the new package before removing old standalone copies
with `codex plugin remove write-stories@davidiw-skills` and
`codex plugin remove create-3d-assets@davidiw-skills` if present.
Retire duplicate personal links. In a new session, try an ordinary story
request and a model review. Check which internal files were actually read.
See [changes and migration](CHANGELOG.md) for existing project profiles.

After removal, repeat the requests in fresh sessions and check that all
methods come from the unified plugin. To roll back, first run
`codex plugin marketplace remove davidiw-skills`. Register the recorded
commit again, reinstall the previous plugins and check their settings.
For the earlier engineering-only tag the registration command is
`codex plugin marketplace add davidiw/skills --ref v0.17.0`.

For installations and upgrades, open `/hooks` in Codex CLI.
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

## Engineering workflows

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

The router loads these methods as needed.

| Skill | Normative responsibility |
| --- | --- |
| `write-stories` | Fiction, dialogue, player agency and continuity |
| `create-3d-assets` | Models, rigging, movement, export and comparison in context |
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

Skills Harness is available under the
[`BSD-3-Clause`](LICENSE) license.
