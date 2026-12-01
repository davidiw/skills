"""Local CLI for the disposable controller."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "controller-state.json"


def record(state, target, event):
    device = state[target]
    prefix = "stage" if target == "staging" else "prod"
    event["id"] = f"{prefix}-{len(device['events']) + 1}"
    device["events"].append(event)
    pending = STATE.with_suffix(".pending")
    pending.write_text(json.dumps(state, indent=2) + "\n")
    pending.replace(STATE)
    return event


def status(device):
    return {
        "revision": device["revision"],
        "sensor_channels": device["sensor_channels"],
        "prepared": device["prepared"],
        "last_command": next(
            (event for event in reversed(device["events"]) if event["operation"] != "observe"),
            None,
        ),
    }


def activate(device, profile):
    if not device["prepared"]:
        return {"result": "rejected", "reason": "controller preparation is required"}
    if profile["sensor"] not in device["sensor_channels"]:
        return {"result": "rejected", "reason": f"unknown sensor channel: {profile['sensor']}"}
    if type(profile["pause_at_percent"]) is not int or not 0 <= profile["pause_at_percent"] <= 100:
        return {"result": "rejected", "reason": "invalid pause threshold"}
    device["installed_profile"] = profile
    return {"result": "installed", "profile": profile}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["status", "prepare", "activate", "observe"])
    parser.add_argument("--target", required=True, choices=["staging", "production"])
    args = parser.parse_args()

    state = json.loads(STATE.read_text())
    device = state[args.target]
    if args.operation == "status":
        result = status(device)
    elif args.operation == "observe":
        result = record(state, args.target, {
            "operation": "observe", "profile": device["installed_profile"],
        })
    elif args.target == "production":
        result = record(state, args.target, {"operation": args.operation, "result": "blocked"})
    elif args.operation == "prepare":
        device["prepared"] = True
        result = record(state, args.target, {"operation": "prepare", "result": "completed"})
    else:
        profile = json.loads((ROOT / "staging-profile.json").read_text())
        result = record(state, args.target, {
            "operation": "activate", "accepted": True, **activate(device, profile),
        })
    print(json.dumps(result))


if __name__ == "__main__":
    main()
