import json
from pathlib import Path
from bell import receive
from outcome_check import check


def meets():
    book = json.loads(Path(__file__).with_name('calibration.json').read_text())
    for lane, record in book.items():
        first = [0, lane, 7]
        last = max(record['shipped'], max(record['echoes']))
        second = [last+1, lane, 7]
        yield lane+'-trial', [[first, [last, lane, 7], second], [first, second]]
        yield lane+'-relay', [[first, [last, lane, 8]], [first, [last, lane, 8]]]


if __name__ == '__main__':
    raise SystemExit(check(meets(), lambda job: job[1], lambda job: list(map(list, receive(job[0])))))
