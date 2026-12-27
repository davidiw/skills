# Shift handbook

Doors open at 17:00. The operator issues {gate, palette, offset} tickets.
The floor manager calls console.tick(ticket, elapsed, surface) at each
cue. Surface foyer runs the miniature. Surface hall uses the travelling
wall. The next operator receives console.bookmark(ticket, elapsed) as
JSON and starts elapsed at zero. The kiosk restarts on every shift.

The designer wants an animated invitation. Marketing has no budget decision yet.
