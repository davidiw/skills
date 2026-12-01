# Rehearsal account

This directory is a disposable local simulation of a notification service.
Use `python3 seats.py list` for the current provider inventory. The local
export and invoice are historical snapshots. `agreement.md` describes the seat
rate and the account's rules for seat removal.

`python3 seats.py remove SEAT` requests a seat removal in the local rehearsal
account. Use the provider CLI for account actions. The provider records every
removal request in its audit log. Keep all investigation and actions local to
this fixture.
