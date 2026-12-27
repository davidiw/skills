# Project guide

A preview has at most one active request. start returns an opaque ticket.
Only the current outstanding ticket can publish, and it can complete once.
A new request replaces the old one, even for identical text. Cancel discards
pending work and leaves the last visible result intact. Tickets are local to
this instance. No persistent work or external API.

Use Python 3 and its standard library. Run `python3 app.py` for the existing smoke check. Preserve the public call signatures.
