# Quay

Each ferry reports passenger count changes. At the gate Board.arrive(ferry, number, change) takes a ferry name, an integer report number starting at 1 per ferry and a signed integer delta. The public display uses Board.total(ferry). Start each at zero. Show only a continuous history from number 1. Keep later reports until the gaps close. The first copy of a given report wins, even if a resend changes the count. Changes on one ferry never change another.

The kiosk may restart between any arrivals using Board(json.loads(json.dumps(board.save()))). Old saves are {"counts": {"bay": 14}, "through": {"bay": 3}} for an example ship bay. Keep both maps compatible with the old display. New snapshots must be independent of subsequent board changes. title.txt is the one-line kiosk heading.
