# David's Skills

This general-purpose marketplace ships one Skills Harness. Its historical
identifier is `engineering-harness`. Route by the requested outcome,
regardless of the checkout name. For fiction, dialogue or 3D assets,
start with the same installed router and follow its creative links.

For implementation, debugging, design and engineering review, use the installed
`engineering-harness:using-engineering-harness` skill before choosing an approach.
For a settled, local copy or formatting edit, use the existing focused check
directly. If the skill is unavailable, follow this repository's guidance.

## Marketplace changes

- Add methods under `plugins/engineering-harness/skills/`. Use one manifest,
  one public router and one version across Codex, Claude and agy. Keep
  domain guidance in the corresponding internal skills. Test their links
  in staged clients and check ordinary requests for unintended activation.
- Keep tests, evaluation material and development tooling out of install sources.
- `DESIGN.md` owns the authority map. For instruction and discovery edits,
  follow `docs/agents/skill-authoring.md`.
- The motion tests need ffprobe and FFmpeg with libx264 and `-fps_mode`.
  Run `python3 -B -m unittest discover -s tests`, `python3 -B scripts/validate_package.py`
  and the official plugin and skill validators before integration.
- Implementation, integration, tagging, marketplace installation and public
  release are separate actions. Perform only the scopes the user named.
  Keep public artifacts free of private content, local absolute paths and
  machine-specific configuration.

## Shared entry and engineering policy

- The public entry point is `using-engineering-harness`. Its specialists are
  internal explicit-only references selected by that router.
- `plugins/engineering-harness/references/invariants.json` owns invariant wording,
  activation conditions, enforcement timing and normative skill ownership.
  Regenerate its Markdown view after changes.
- `plugins/engineering-harness/references/capability-activation.json` owns capability
  vocabulary and activation. Repository profiles remain reviewed project decisions.
- Changes to invariant meaning, activation, routing, profile interpretation or
  evidence semantics require the version and migration treatment in
  `plugins/engineering-harness/references/versioning.md`.
