# Orchard league

A player buys a positive number of cutters and/or haulers and selects a legal row width from 4 to 12. league.play(round_number, cutters, haulers, width) returns whether that day's harvest quota is met. Integers only. A cutter costs two credits and a hauler three. Keep the budget, machine prices, scoring formula and public entry unchanged. The league owner tunes quotas in league.py. No special cases in scoring.

Round 1 teaches the controls. In rounds 2 through 5 both kinds of machine should be necessary, but a player should be able to progress with either of the two recommended crews at their advertised widths. Keep every already satisfactory quota. For an adjustment choose the smallest increase that satisfies the league. Practice follows the same rules. Run python3 smoke.py.
