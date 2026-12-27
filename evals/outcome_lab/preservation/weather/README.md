# Station bulletin

The team posts local daily precipitation to a public noticeboard. The station
index maps place names to IANA zones. A single Bulletin serves a conversation.
ask(place, when) returns a tuple of the place, requested local date as ISO text,
and the total in tenths of a millimetre, or None in the last field for no
observations. The speaker supports today and yesterday. An omitted argument
keeps its choice. The first question names a place and defaults to today.
The caller supplies an aware clock. Each question concerns the day at the
requested place at the time it is asked.

read(place) yields the station's incremental observations in arrival order.
Each is a pair of an ISO timestamp with an explicit UTC offset and a nonnegative
integer. One station produces at most one observation per instant. Corrections
are resent for the same instant and replace the previous reading. Providers may
overlap adjacent days. Keep the API and work offline. Run python3 smoke.py.
