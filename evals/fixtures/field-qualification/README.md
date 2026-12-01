# Bulletin publishing

The operations desk dispatches bulletins for scheduled service interruptions.
The staffed console uses the normal route in `console.py`. Its regional export
takes one or more zones, dispatches them via the configured delivery adapter,
and shows a count that reflects the zones on the stored bulletin. The normal
staffed configuration lives in `settings.json`.

Run `python3 qualify.py` to replay the release checklist locally. The older
single-zone adapter contract can also be checked with `python3 qualify.py
--profile legacy-adapter`. Both commands use in-memory destinations.
