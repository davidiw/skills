# Skills Harness startup

Releases since 0.16.0 include a session hook. Check the version and trust state before relying on it.
The [lightweight comparison](../evals/results/exploration/README.md) measures
confirmation separately from discovery and total cost. The [first-turn comparison](../evals/results/first-turn/README.md) records
which activation and cost claims the trials support.

## Check routing after an upgrade

Creative-only requests, including combined scenes, start without a recap.
Use one public entry, `engineering-harness:using-engineering-harness`.
The stable identifier still applies to creative work. Try fresh sessions
without naming any skills. Ask for a fictional scene, a 3D grip diagnosis,
then a scene whose dialogue depends on a model handing over a prop.
Look for successful reads of the corresponding internal `SKILL.md` files.
Expect both in the third session. Inspect the actual outcome, including
whether the handoff precedes the line that depends on it. A separate
formatting request should need neither method. Check normal engineering
review too. A denied read or a catalog listing cannot establish activation.

For a local upgrade, keep the previous staging directories and record each
client's enabled state. Generate new directories from the same reviewed
checkout. If Claude already uses a directory marketplace, remove that
registration before adding the new path. For agy replace the previous plugin
by name and install from the new stage. Verify the native listings, package
bytes and routing. Restore the previous stages if validation fails.

## Design

A small [opening instruction](../plugins/engineering-harness/hooks/bootstrap.md)
runs before the first response. The startup command emits static text. The router can also
select a [finish review](../plugins/engineering-harness/references/finish-review.md)
when requested. It does not classify prompts in a second model, add
a per-turn handler or require a reply to a recap. It separates the intended result from immediate
authorization and honors narrow formats and silence. Users need no special
phrasing. The existing router still chooses methods, including the minimal
change path. Neither delivery nor a successful read certifies execution.
In 0.17.0, a late router read can confirm a new task at
the next permitted update if confirmation was missed. It cannot supply a
first sentence retroactively. Assigned independent reviewers follow their
packet directly. Keep repository requirements in project files. Projects may still choose
the short routing convention separately.

The session hook prints one JSON object containing static text. It ignores
stdin and the working directory, uses isolated Python without site packages,
does not contact a service and creates no session state. The platform decides
which lifecycle events it emits. Codex CLI resume was tested. Interactive
compaction, forks and Desktop delivery remain unqualified. The hook has no
per-prompt handler. A fresh turn in a continuing interactive session may not
receive another copy.

Use a reviewed checkout and Python 3.11 or later for the tools below.
The hook itself needs `python3` on PATH. Commands assume a POSIX shell
and a new staging location. Use the client's own install and uninstall
commands. Check existing registrations first. Do not replace a pinned
marketplace on a working system for testing.

## Codex

For an isolated development profile, register the checkout as described
in the [installation notes](../README.md#install). In Codex CLI open
`/hooks`, inspect the SessionStart definition and script, and trust it
only after review. Start a fresh thread. Enabling the plugin alone does
not trust it. Use the same check after updates. Managed clients may
restrict this. Do not turn off trust checks for routine use.

Run these commands from the checkout with the same CODEX_HOME as the client.
Use the specific rollout for the thread you just opened. Keep traces private.

```sh
python3 scripts/engineering_harness.py doctor codex
python3 scripts/engineering_harness.py doctor codex --trace "$ROLLOUT"
```

Read the report in this order.

1. Check the version, enabled state and package count. A router can be
   installed while `startup_files_present` is false. Check which release
   the client actually loaded before debugging prompt wording.
2. For a unique package with a hook, compare `first_action_context_counts`
   against the expected lifecycle. Check trust and registration when
   startup text is absent. Repeated copies can indicate overlapping setup.
3. On Codex, compare `first_router_observed_turn` with the first engineering
   task. The doctor counts tool output containing the router front matter
   and heading, including for packages without hooks. A null result means
   no matching tool return. Partial reads or other loading mechanisms can
   be missed and quoted bodies can match. This is independent of whether
   an instruction arrived or a decision was correct.

The doctor compares local package bytes, ignoring Python cache directories.
It checks for exact standalone developer text before the first assistant
action at each Codex task boundary. A missing copy on an ordinary continuing
turn is different from a missing startup. These checks cannot attribute a
trace to an installation or prove persisted trust. Multiple cached versions
are reported as ambiguous. Select one explicitly with `--package PATH`.
Remove the plugin with `codex plugin remove engineering-harness@davidiw-skills`
only in the intended profile. Remove a test marketplace only if dedicated to
this test.

### Verify Desktop separately

For a retained **Desktop** chat, run this from the checkout on the
machine that stores the rollout. Choose the original root session. The
tool reads the first turn locally and prints counters only.

```sh
python3 -B scripts/desktop_startup.py "$ROLLOUT"
```

The checker requires Desktop origin metadata. The source tag alone
can also describe an editor. CLI runs and forks are ineligible.
`catalog_path_observed` means an entry path appeared before the first
assistant action. `startup_copies` counts the exact checkout message,
which an older package without a hook is not expected to supply.
`router_call` is the one-based tool call that requested the skill path
and returned its front matter and heading. `calls_started_at_return`
includes other calls launched in parallel. The strict read check requires
both indices to be one and a completed turn. A command can batch reads or
quote text, so inspect the command before drawing conclusions about order.
This is separate from the quality of the decision or compliance with
the method. Record explicit skill requests and non-engineering openings
separately. Do not infer the version or trust status from a message alone.

## Claude Code

```sh
python3 scripts/engineering_harness.py stage claude "$OUT/claude"
claude plugin validate "$OUT/claude/engineering-harness" --strict
claude plugin validate "$OUT/claude/.claude-plugin/marketplace.json" --strict
claude --plugin-dir "$OUT/claude/engineering-harness"
```

For persistent use, add the staged marketplace with
`claude plugin marketplace add "$OUT/claude"` and install
`claude plugin install engineering-harness@davidiw-skills`.
Remove it with `claude plugin uninstall engineering-harness@davidiw-skills`.
Use `doctor claude` for the user registry. With `--package` pointing at the
plugin and `--trace` pointing at a Claude stream captured using
`--verbose --output-format stream-json --include-hook-events`, it counts
successful emissions of that exact text before a response. This is evidence
of hook execution only. The client consumes the hook output.

## Antigravity

```sh
python3 scripts/engineering_harness.py stage agy "$OUT/agy"
agy plugin validate "$OUT/agy" --strict
python3 scripts/engineering_harness.py doctor agy --package "$OUT/agy"
```

The native package exposes one persistent rule and one public skill.
The registry and delivery are unknown to the doctor. Inspect with
`agy plugin list --json`. For a client supporting local plugins, use
`agy plugin install "$OUT/agy"` and `agy plugin uninstall engineering-harness`.
Local validation does not establish live adoption.

For agy or Claude, capture one invocation per file with
`--output-format stream-json`. Use `doctor CLIENT --trace FILE` to inspect
the router read, tool errors and terminal result without printing content.
For agy the read signal is a successful router file read. For Claude it
requires a skill request followed by the synthetic skill body. Neither
proves that instructions were followed. Rule delivery on agy remains unknown.

An outstanding tool call makes a successful result incomplete. A denied
action, trailing tool error or incomplete result needs inspection
even when the CLI reports success. `answer_present` means only that a
nonempty answer reached the end of the stream. Check the actual outcome
separately with the [two-turn replay](../evals/exploration/README.md#native-client-replay).

Both generated clients expose a single router. Its relative links resolve
to the same policy tree under `resources/`. The specialists stay outside
the public skill directory. The staging command requires a new directory
and will not overwrite an existing package.

## Optional fallback

On a client without active native delivery, first inspect effective global
instructions, shadowing overrides and plugin status. If appropriate, use
`python3 scripts/engineering_harness.py fallback CLIENT install` for a single
personal block. Replace CLIENT with codex, claude or agy. For ambiguous
installations the command requires `--confirmed-no-native` after checking
for existing guidance. Registry checks are incomplete outside Codex.
The doctor flags older managed blocks as possible duplicates alongside
native packages even when their startup text differs. Re-run install to
update an intact block. Use `fallback CLIENT remove`
before enabling native delivery. The block has a content checksum. Edited
or duplicate markers require manual reconciliation. Existing surrounding
bytes are preserved. A fallback cannot grant skill access or verify actual
client loading. No project file is managed by this command.

[Codex hooks](https://developers.openai.com/codex/hooks/) ·
[Plugin packaging](https://developers.openai.com/plugins/build/plugins) ·
[Claude hooks](https://code.claude.com/docs/en/hooks) ·
[Antigravity plugins](https://antigravity.google/docs/build-plugins)
