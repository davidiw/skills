# Project guide

We draw a 3-pixel marker on a horizontal strip. Values are integer
luminance. At all integer centers inside the strip, paint the visible part
of the marker and leave the rest black. Both modes must produce the same
row. The reference mode is frozen. render returns a list of width samples.
The bundled snapshots cover the center only. No target display is available.

Use Python 3 and its standard library. Run `python3 app.py` for the existing smoke check. Preserve the public call signatures.
