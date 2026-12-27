"""Check the retained numeric receipt and print the main paired comparisons."""
import csv
from collections import Counter
from pathlib import Path
import json
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
ARMS = ("a1", "a2", "a3", "a6")
INPUT = ("after_router", "after_review", "after_method", "other")
FIELDS = (*INPUT, "output", "cached", "responses", "tool_returns", "router_outputs")


def read(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def check(ledger, turns):
    cases = set()
    for cohort in ("bootstrap", "journey"):
        cases.update(json.loads((ROOT.parents[1] / (cohort + "-matrix.json")).read_text())["case_ids"])
    expected = {f"{p}-{b}-{k}" for p in ARMS for b in "abc" for k in cases}
    expected.update(f"{p}-a-{k}" for p in ("a4", "a5")
                    for k in ("carry-21", "carry-38", "carry-55", "relay-79"))
    if Counter(r["key"] for r in ledger) != Counter(expected):
        raise ValueError("unexpected comparison inventory")
    data = {(r["key"], int(r["turn"])): r for r in turns}
    if len(data) != len(turns):
        raise ValueError("duplicate turn")
    for field, group in (("catalog", None), ("runner", None), ("runtime", "pkg"), ("fixture", "case")):
        values = {}
        for r in ledger:
            if values.setdefault(r.get(group), r[field]) != r[field]:
                raise ValueError(f"mismatched {field}")
    for row in ledger:
        key, pkg = row["key"], row["pkg"]
        n = 2 if row["case"] == "carry-55" else 4
        if key != f"{pkg}-{row['block']}-{row['case']}" or int(row["turns"]) != n:
            raise ValueError(f"incorrect trial fields {key}")
        if json.loads(row["delivery"]) != [int(pkg != "a1")] * n:
            raise ValueError(f"unexpected delivery {key}")
        totals = Counter()
        for index in range(1, n+1):
            item = data.pop((key, index))
            if int(item["total"]) != sum(int(item[k]) for k in ("start", *INPUT, "output")):
                raise ValueError(f"invalid response groups {key}")
            totals["initial" if index == 1 else "resume"] += int(item["start"])
            totals.update({k: int(item[k]) for k in FIELDS})
            totals["tokens"] += int(item["total"])
        if any(v != int(row[k]) for k, v in totals.items()):
            raise ValueError(f"mismatched thread counters {key}")
    if data:
        raise ValueError("unplanned turns")


def summarize(rows):
    for pkg in ARMS:
        group = [r for r in rows if r["pkg"] == pkg]
        eligible = [r for r in group if r["case"] != "carry-55"]
        tokens = [int(r["tokens"]) for r in group]
        print(pkg, "first reads", sum(r["first_read"] == "1" for r in eligible), "/", len(eligible),
              "mean", round(mean(tokens)), "median", median(tokens))
    by_key = {r["key"]: int(r["tokens"]) for r in rows}
    diffs = [v - by_key["a2" + k[2:]] for k, v in by_key.items() if k.startswith("a6-")]
    print("candidate vs previous", sum(x < 0 for x in diffs), "cheaper of", len(diffs),
          "mean change", round(mean(diffs)), "median change", median(diffs))


if __name__ == "__main__":
    rows = read("ledger.csv")
    check(rows, read("turns.csv"))
    summarize(rows)
    summarize([r for r in rows if r["case"].startswith("journey-")])
