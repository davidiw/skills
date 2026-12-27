from screen import show
from preview import frame

for lookup in (frame, show):
    for tick, expected in [(0, 'jetty'), (512, 'boat'), (999, 'lights'), (1000, 'jetty')]:
        assert lookup('harbor', tick) == expected
