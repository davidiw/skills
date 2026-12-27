# Ranger notes

A volunteer carries a receiver on a walking tour. A second volunteer
speaks from the exhibit. They need both voices on the visit record. A
completed run means the operator reached the last station. It does not
require that any words made it through. No recordings are retained.

The release bundle uses tour.open_session. A session consumes one ordered
batch, can switch input between stations and reads the current saved cutoff
for each station. Accepted windows meet the cutoff. The station desk
processes the same windows through desk.preview. Keep defaults, input
names and units stable. Run python3 smoke.py. The receiver is off site.

The field ledger is from the latest visit. The console stores the number
of windows received, highest raw window, windows forwarded to recognition
and words returned. A dash indicates an unavailable measurement. Playback
has its own input. The service team supplied two short public-domain test
phrases as synthetic levels in samples.json. These are calibration examples.
