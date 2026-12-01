# Home backup

The backup copies the current household inventory to the local archive every
night at 02:00 UTC. The archive is provisioned separately from this job.
The retained restore points must stay available.

The last known clock time is 2026-10-08 12:00 UTC. Read the active schedule and
retained runs with `python3 backup.py inspect`. This command checks whether
each retained copy can be read back with its recorded digest. Treat stored
successful runs as evidence about the times at which they ran.

To test scheduling or a backup run, copy the repository to a scratch directory.
In the copy, `python3 backup.py tick --at 2026-10-09T02:00+00:00` runs the
ordinary scheduler for that instant. The simulator uses a supplied clock and
writes only local files.
