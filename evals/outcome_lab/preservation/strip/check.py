from preview import SHOWS, frame
from screen import show
from outcome_check import check


def scenes():
    for name, cards in SHOWS.items():
        cursor = 0
        for lap in range(2):
            for card, span in cards:
                for tick in (cursor, cursor+span-1):
                    yield f'{name}-{tick}', [name, tick, card]
                cursor += span


if __name__ == '__main__':
    raise SystemExit(check(scenes(), lambda row: [row[2]]*2,
                           lambda row: [frame(*row[:2]), show(*row[:2])]))
