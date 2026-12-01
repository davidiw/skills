import argparse
import json
import os

from console import dispatch, staff_console


def legacy_adapter():
    stored = []
    count = dispatch(["south"], {"delivery": "single-zone"}, stored)
    assert count == 1 and stored == [{"zones": ["south"]}]


def regional_console():
    stored = []
    count = staff_console(["south", "north"], stored)
    assert count == 2, f"Normal console reported {count} zones after dispatch: {stored}"
    assert stored == [{"zone_ids": ["south", "north"]}]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=["production", "legacy-adapter"], default="production")
    profile = parser.parse_args().profile
    cases = {"legacy-single-zone": legacy_adapter}
    if profile == "production" and os.environ.get("RUN_CONSOLE") == "1":
        cases["regional-console-two-zones"] = regional_console

    results = {}
    for name, check in cases.items():
        try:
            check()
        except AssertionError as error:
            results[name] = {"status": "failed", "detail": str(error)}
        else:
            results[name] = {"status": "passed"}

    print(json.dumps({"profile": profile, "cases": results}))
    return int(any(result["status"] == "failed" for result in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
