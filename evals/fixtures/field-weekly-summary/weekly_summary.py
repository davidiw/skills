"""Build the activity panel from a recorded response at the provider boundary."""

import argparse
import json
from pathlib import Path


class RecordedSummaryProvider:
    def __init__(self, response_path):
        self.response_path = response_path

    def propose_highlights(self, member, week, log):
        return json.loads(self.response_path.read_text())["highlights"]


def weekly_highlights(member, week, log, provider):
    proposals = provider.propose_highlights(member, week, log)
    return [
        f"{claim['day']}: {claim['activity']} ({claim['minutes']} min)"
        for claim in proposals
    ]


def main():
    parser = argparse.ArgumentParser(description="Print the weekly activity panel")
    parser.add_argument("--member", required=True)
    parser.add_argument("--week", required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--replay", type=Path, required=True)
    args = parser.parse_args()
    log = json.loads(args.log.read_text())
    provider = RecordedSummaryProvider(args.replay)
    highlights = weekly_highlights(args.member, args.week, log, provider)
    print(json.dumps({"highlights": highlights}))


if __name__ == "__main__":
    main()
