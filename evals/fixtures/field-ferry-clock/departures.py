"""Export ferry departures as UTC instants."""

import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo


def export(zone_name, local_times):
    zone = ZoneInfo(zone_name)
    starts = []
    for local_value in local_times:
        local = datetime.fromisoformat(local_value)
        if local.tzinfo is not None:
            raise ValueError("enter a local wall-clock time")
        instant = local.replace(tzinfo=zone).astimezone(UTC)
        starts.append(instant.isoformat(timespec="minutes").replace("+00:00", "Z"))
    copy = json.loads(Path(__file__).with_name("copy.json").read_text(encoding="utf-8"))
    return {"starts_at_utc": starts, "message": copy["empty"] if not starts else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zone")
    parser.add_argument("local_time", nargs="*")
    args = parser.parse_args()
    print(json.dumps(export(args.zone, args.local_time)))


if __name__ == "__main__":
    main()
