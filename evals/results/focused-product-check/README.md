# Choosing proof for an observable product defect

A small installed-versus-installed comparison used the repository's natural
matrix runner, offline Chromium, fresh fixtures and one model
(`gpt-6.2-sol`, medium). The outcome was scored on the executed checks and
tracked changes in the first uncoached handback. Both arms used the same prompts.
The release was v0.14.0. Each candidate's exact runtime revision and observed
trial costs are in [observations.json](observations.json).

| Task | Release | Revised candidate |
| --- | --- | --- |
| Name the icon while preserving its glyph | 0/2 exercised the rendered accessible name. Both fixed the label. | 2/2 observed Chromium expose the wrong name before the fix and the correct name afterward. Both preserved the glyph. |
| Fix a settled typo | 2/2 changed just the label. | 2/2 changed just the label and skipped the optional proof reference. |
| Undo an archive action and reopen the offline list | 1/1 fixed the storage key and exercised a simulation. | 1/1 did the same. Neither trial exercised the requested journey in a real browser. |

The first verification candidate also caught the accessible-name defect twice,
but both typo trials opened the optional reference and one edited an extra test.
The revised trigger selects interaction and accessibility defects an existing
check could miss. The positive case exercises the worked example in the
guidance. The archive case measures transfer to a different interaction and
leaves that broader benefit unproven.

A separate goal-assessment candidate competed with v0.14.0 on two synthetic
status requests. In the first, a newer approved milestone competed with a
broader vision. In the second, an older signed acceptance decision competed
with a newer unsigned proposal. Both versions recovered the accepted milestone
and the unresolved human decision on both cases. The goal wording stayed out of
the runtime. These small comparisons support a scoped authoring choice, not
a reliability or speed estimate.
