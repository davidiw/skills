BOOK = {'port': ('sail', 30), 'yard': ('bell', 44), 'west': ('rope', 60)}
GATES = {'A': ['port'], 'B': ['yard', 'port'], 'C': ['west', 'yard', 'port']}


def preview(cast, cue, palette):
    mark, beat = BOOK[cast]
    return (mark, palette, (cue + 1) % beat == 0)
