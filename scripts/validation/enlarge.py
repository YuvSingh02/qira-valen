#!/usr/bin/env python3
"""enlarge.py IMAGE x0 y0 x1 y1 OUT.png : crop at native resolution and scale to at most 860 px. Reads only."""
import sys
from PIL import Image
a = Image.open(sys.argv[1]).convert("RGB").crop(tuple(map(int, sys.argv[2:6]))); k = 860 / max(a.size); a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS).save(sys.argv[6]); print("OK", a.size)
