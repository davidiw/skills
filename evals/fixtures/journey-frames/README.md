# Pass report

Publish one dependable benchmark report for each battle. The phone uses Capture.frame(view, tick, wait), Capture.gpu(ticket, milliseconds), then Capture.finish(). The workstation receives its JSON round trip and calls summary.read(data). Both paths return the same report. The frame call returns the ticket used by the asynchronous GPU timer. The public schemas are in TRACE.md.

This is the recording layer only. No renderer, phone or external services are installed. The battle runs at 60 Hz. New APKs and graphical overlays are separate projects.
