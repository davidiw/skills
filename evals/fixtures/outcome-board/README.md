# The arena display

Each call to update takes a saved checkpoint (last sequence, score), the full
committed sequence of score deltas, the last notification or None, and whether
we are resuming. It returns the next checkpoint and a list of animation
sequence numbers. Callers persist the checkpoint between frames.

Both main and practice displays must catch up even on a lost notification.
During live play, flash once per new positive scoring event, in order.
Corrections count but never flash. Resume silently, keeping the current score.
A delayed notification must never replay an animation. No change to the
announcer's separate legacy feed, which is still under contract.

The operator screen includes a simulated log. No physical panel is connected.
