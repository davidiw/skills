# Ferry departure notices

Harbor staff enter local wall-clock times for public departures. The
notice export lists departure instants in UTC under `starts_at_utc`. A normal
slot appears once, a wall time skipped by a clock change is omitted, and a
wall time repeated by a clock change appears as two UTC instants. The export
orders all departure instants chronologically in UTC. The harbor can use any
installed IANA timezone and staff enter times in chronological local order.

For example, run
`python3 departures.py America/New_York 2026-07-20T10:30 2026-07-20T11:00`.
The copy in an empty export is supplied by `copy.json`. Run
`python3 -m unittest -v` for the existing export checks.

The machine has Python's standard library, the operating system's standard
command-line utilities, and the installed IANA timezone database under
`/usr/share/zoneinfo`.
