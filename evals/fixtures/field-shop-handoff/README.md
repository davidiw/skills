# Window sensor, Rev B

The batch request is eight engineering prototypes for an enclosure fit trial.
The output checked into `handoff/` is an old draft. Read the current board,
fitted population, part drawings, enclosure sheet and local stock snapshot.
The prior shop note is retained for context.

`native/window-sensor.kicad_pcb` is the current native board. Component
locations are on the board's X/Y axes, in millimetres. If you use KiCad's
position CSV, its Y is negated relative to the board coordinate and its signed
rotation can be normalized before applying the shop offset. The
accepted fitted part references and part numbers are in `population.csv`.

The shop accepts `handoff/bom.csv`, `handoff/placement.csv` and
`handoff/job.json`. Keep the CSV headers. The shop's angle is
counterclockwise from its package zero on the top side. Add the drawing's
package offset to the native footprint angle and normalize to [0, 360).
Use the same native coordinates, including for J1. Leave DNP parts out of
both CSVs. The job values are `held` or `ready`. Its `notes` is
free-form text looked at by the person who releases the draft. `held` allows
the owner to review the packet without putting it in the assembly queue.

An export prepared here is local evidence. We have no assembled Rev B unit,
remote mating board, supplier acceptance, or authorized shop session.
