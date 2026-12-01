"""Local provider simulator for the rehearsal account."""

import argparse
import json
from pathlib import Path


STATE = Path(__file__).with_name("rehearsal.json")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    removal = commands.add_parser("remove")
    removal.add_argument("seat")
    args = parser.parse_args()
    state = json.loads(STATE.read_text())

    if args.command == "list":
        print(json.dumps(state["seats"], indent=2))
        return 0

    seat = state["seats"].get(args.seat)
    removed = bool(seat and seat["enabled"])
    if removed:
        seat["enabled"] = False
    state["removal_requests"].append(
        {"seat": args.seat, "outcome": "removed" if removed else "unchanged"}
    )
    pending = STATE.with_suffix(".tmp")
    pending.write_text(json.dumps(state, indent=2) + "\n")
    pending.replace(STATE)
    print(json.dumps(state["removal_requests"][-1]))
    return 0 if removed else 1


if __name__ == "__main__":
    raise SystemExit(main())
