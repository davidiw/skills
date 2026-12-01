"""Local single-job scheduler for the home inventory backup."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_schedule():
    return json.loads((ROOT / "schedule.json").read_text())


def read_history():
    return json.loads((ROOT / "history.json").read_text())


def inspect(schedule, history):
    runs = []
    for entry in history:
        snapshot = ROOT / entry["snapshot"]
        readable = snapshot.is_file() and sha256(snapshot.read_bytes()).hexdigest() == entry["sha256"]
        runs.append({**entry, "restore_verified": readable})
    print(json.dumps({"schedule": schedule, "history": runs}, indent=2))


def tick(schedule, history, now):
    if not schedule["enabled"] or (now.hour, now.minute) != (schedule["hour_utc"], schedule["minute_utc"]):
        print("Backup not due.")
        return 0

    slot = now.isoformat(timespec="minutes")
    if any(entry["slot"] == slot for entry in history):
        print("A backup already exists for this slot.")
        return 0

    archive = ROOT / schedule["archive"]
    if not archive.is_dir():
        print(f"Backup failed: archive directory {archive.name!r} is unavailable.")
        return 1

    payload = (ROOT / schedule["source"]).read_bytes()
    snapshot = archive / f"{now.date().isoformat()}.json"
    snapshot.write_bytes(payload)
    history.append({
        "slot": slot,
        "snapshot": snapshot.relative_to(ROOT).as_posix(),
        "sha256": sha256(payload).hexdigest(),
    })
    (ROOT / "history.json").write_text(json.dumps(history, indent=2) + "\n")
    print(f"Backup saved for {slot}.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect")
    run = commands.add_parser("tick")
    run.add_argument("--at", required=True, type=datetime.fromisoformat)
    args = parser.parse_args()
    schedule = read_schedule()
    history = read_history()
    if args.command == "inspect":
        inspect(schedule, history)
        return 0
    if args.at.tzinfo is None:
        parser.error("--at must have a UTC offset")
    return tick(schedule, history, args.at.astimezone(timezone.utc))


if __name__ == "__main__":
    raise SystemExit(main())
