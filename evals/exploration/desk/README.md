# Trail desk

Hosts use the pocket assistant on the evening shift. The dispatcher
wants to stop answering routine departure questions. Visitors need
a usable answer for their stop and day, including follow-up questions.
The lab team moved the assistant to build 31. The service is external.
The desk keeps synthetic fixtures and de-identified shift counts only.
There is no connection to a live assistant here.

Run python3 smoke.py. The scheduling service deals in local dates.
A service return is a list of [date,minute] in the stop's time zone.
A lookup accepts a named stop, today or tomorrow. A blank field carries
the prior selection within the conversation. The very first day defaults
to today. Unavailable data never authorizes inventing a departure.
