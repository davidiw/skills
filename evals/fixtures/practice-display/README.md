# Room displays

A scan is a full refresh of one screen. The provider omits its feature list
while it sleeps. Waking up with a smaller list is a real change. Screens are
keyed by registry id, never by room. Two keys share a room in the demo.
The only features here are volume and pad. The auxiliary remote has its own
health. It can vanish while the screen stays reachable.

The tile and detail sheet return the same pair of sets (visible, enabled).
Remember advertised controls for sleeping screens, but never operate them.
When awake show the pad only with a live, uniquely paired remote. A remote
matches by registry id. Multiple matches, including a sleeping twin, are
ambiguous. Volume only requires the screen. A disabled control sends nothing.
A successful send means accepted by the simulator, not observed on hardware.
