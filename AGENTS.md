# Engineering Harness Repository Rules

For implementation, debugging, design and engineering review, use the installed
`engineering-harness:using-engineering-harness` skill before choosing an approach.
For a settled, local copy or formatting edit, use the existing focused check
directly. If the skill is unavailable, follow this repository's guidance.

In your opening sentence, confirm in your own words the result the user
wants and why it matters. Distinguish that result from the step authorized
now. Then proceed without waiting for approval. On follow-ups, mention
only material changes to the goal or scope. Skip the recap when asked or
when the user specifies a narrow response format. If they ask for no
progress messages, keep working quietly across turns.

- `DESIGN.md` owns package architecture and the authority map.
- `plugins/engineering-harness/references/invariants.json` owns invariant wording, activation conditions,
  enforcement timing, and normative skill ownership. Regenerate its Markdown
  view after changes.
- `plugins/engineering-harness/references/capability-activation.json` owns capability vocabulary and
  activation. Repository profiles remain reviewed project decisions.
- The public entry point is `using-engineering-harness`; specialist skills are
  internal explicit-only references selected by that router.
- Changes to invariant meaning, activation, routing, profile interpretation, or
  evidence semantics require the version and migration treatment in
  `plugins/engineering-harness/references/versioning.md`.
- Run `python3 -m unittest discover -s tests`,
  `python3 scripts/validate_package.py`, and the official plugin and skill
  validators before integration.
- Implementation, integration, tagging, marketplace installation, and public
  release are separate actions. Perform only the scopes the user named.
- Keep public artifacts free of private content, local absolute paths, and
  machine-specific configuration.
- For instruction/discovery edits, follow `docs/agents/skill-authoring.md`.
