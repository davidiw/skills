# Project guide

One stream contains a complete ordered journal of signed inventory deltas.
Sequence numbers start at 1. A hint can be late, repeated or missing.
The consumer checkpoints its count and cursor together after each call.
On reconnect it gets the same journal and no hint. The journal includes
all committed entries through the latest one. Two equal deltas can be
different events. Preserve the caller-owned journal and return a tuple.

Use Python 3 and its standard library. Run `python3 app.py` for the existing smoke check. Preserve the public call signatures.
