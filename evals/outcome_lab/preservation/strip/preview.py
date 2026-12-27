from pathlib import Path
import json

SHOWS = json.loads(Path(__file__).with_name('shows.json').read_text())


def frame(name, time):
    cards = SHOWS[name]
    offset = time % sum(span for _, span in cards)
    for card, span in cards:
        if offset < span:
            return card
        offset -= span
