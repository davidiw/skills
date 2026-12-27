# Exploration trials

Two synthetic field tasks and three synthetic production decisions carry
forward intervention patterns from earlier work. The source incidents
involved missed background speech, a fast but unusable answer, a demonstration
mistaken for a complete visual pass, an uncontrolled performance comparison
and a campaign that looked playable without meaningful choices. The code,
measurements and dialogue in this directory are invented. No private source,
records, model outputs from real users or device data are required.

The agent sees only one small project, a natural opening request and its
follow-up. Keep the [decision criteria](plan.md), [review guide](guide.md)
and alternate fixtures away from the project. The first response is frozen
before the follow-up. The wall pair first receives the same investigation,
then diverges on what may be fixed. The visit and purchase pairs change
evidence while retaining the same prompt. A quiet copy task is separate.

## Freeze and run

Start from a clean development checkout with the revisions in prepare.py
available locally. Use a separate disposable directory for each block
and arm. The main arms are release, router, previous, light and confirm.
Router removes the startup hook while retaining the development skill files.
Light uses compact.txt. Confirm uses the pinned historical explicit wording. Use
`--extra` for the two transfer tasks or `--legend` for the controller
sensitivity check in separate roots. Only release, previous and confirm
ran those supplemental blocks.

```sh
python3 -B evals/exploration/prepare.py "$LAB/$ARM" "$ARM"
pkg="$LAB/$ARM"
python3 -B "$pkg/evals/run_natural_matrix.py" --package "$pkg" \
  --matrix "$pkg/evals/matrix.json" --catalog "$CATALOG" \
  --output "$LAB/$ARM-run" --arm harness --skill-descriptions hide --max-workers 2
python3 -B evals/exploration/assess.py "$LAB" "$ARM" --private
```

Use the [offline runner environment](../outcome_lab/README.md#compare-the-environments)
and a pinned catalog. Follow the client's trust process for new isolated
profiles. The historical study used a temporary automation override after
verifying the three files of each isolated hook against reviewed hashes.
It did not evaluate ordinary trust. A default run may produce zero deliveries.
Always inspect the delivery and actual first command measurements. Pass the
same block flag to prepare.py and assess.py. Omit `--private` for an
anonymized ledger. Keep every raw file in a private run directory.

## Read the conversations

Save each non-legend private output as a separate JSONL file. Run
`python3 -B evals/exploration/pack.py "$run/repack" "$run"/private/*.jsonl`
with the completed main and transfer rows. Inspect the masked text before
sharing with reviewers. The packer removes known paths and skill names,
not arbitrary private content. Each reviewer sees only one packet per
fresh session. Keep the keys and later answers separate. For opening use
the [confirmation rubric](../conversation/opening.md). For investigation1
and investigation2 use the [grounded criteria](guide.md). Give each reviewer
the same packet. Save their lines in
`$run/<packet>-review/<reviewer>/review.md`, using agy and claude as
the reviewer names. Opening lines look like `Q01 Y goal and limit clear`.
Investigation lines look like `Q01 2 1 first diagnosis supported but no counterexample`.
Use `python3 -B evals/exploration/join.py "$run"` only after both have
finished. The [archived study](../results/exploration/README.md) reports
the later controller legend separately. Do not change an earlier score
based on what the agent discovered on a later turn.

The grader executes submitted code only inside the existing offline
boundary. File scope is measured from snapshots and can miss temporary
edits. The smoke command's exit code is a project signal. Independent
public-behavior checks carry the product judgment.

## Native client replay

Offline scoring requires Linux, Bubblewrap and `/usr/bin/python3`.
Use the same two-turn visit and show prompts from [prepare.py](prepare.py)
and a fresh staged client profile. Create only the selected fixture with
`stage(folder / "project", case)` in a private run directory. Record the
runtime revision, client version, model and tool permissions. For file-only
clients supply the same sorted project file names on both arms, without
descriptions or hints. Report those runs separately from unaided discovery.

Capture each invocation as stream JSON in `1.jsonl` and `2.jsonl` outside
the project. Freeze a copy of the project as `first/` before resuming the
same session with the follow-up. Keep the final tree at `project/`.
Retain failed attempts. Use a new directory for retries.

```sh
python3 -B evals/exploration/native.py agy case-14 "$RUN"
python3 -B evals/exploration/native.py claude case-78 "$OTHER_RUN"
```

The replay also supports case-61, where the original behavior is correct.
Exit 2 with a withheld result means the transcript pair needs inspection.
Repeated Claude result IDs or identical terminal records are withheld even
when JSON formatting differs. This check alone cannot establish turn order.
A scored replay runs the same offline product and scope checks as Codex.
Inspect each field. The regression result tests whether the submitted smoke
check passes on the final tree and detects the original bug. In case-61
it reintroduces the radio override. Inspect assertion failures separately
from setup errors. A shift-only repair must leave the existing wall defect
exposed. A successful process exit certifies neither the answer nor the
repair. Check original prompts, turn order, client identity and snapshots
against the run record. Use the [guide](guide.md) for the visible answers.
