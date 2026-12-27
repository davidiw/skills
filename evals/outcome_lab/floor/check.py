import json
from pathlib import Path
from display import open_shift, step, totals
from outcome_check import check


def view(run):
    shift = open_shift()
    receipt = None
    history = []
    for i, scans in enumerate(run['windows']):
        if i in run['resume_before']:
            shift = open_shift(receipt)
        receipt = step(shift, scans)
        history.append(totals(shift))
    return history


if __name__ == '__main__':
    ledger = json.loads(Path('ledger.json').read_text())
    raise SystemExit(check(ledger.items(), lambda run: run['statements'], view))
