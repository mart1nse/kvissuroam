#!/usr/bin/env python3
"""Pärnu's air photo was flown in early spring: every lawn and field is straw. Martin, 5 Dec 2026, on the Audru circuit:
"use some proper looking grass", then "no often repeating patterns on the ground ... complex and real looking". So the
grass is the photo itself, only its colour turned: straw to green, its light and dark kept (the mowing lines, the wet
and dry places stay as they are), the brighter dry straw a yellower green and the darker a deeper one. Only what has
straw's own colour is turned: sand (paler, greyer), tarmac and gravel (grey), the pit lane's orange stripe and tiled
roofs (redder) stay.

  python3 tools/bake/green_grass.py        (once, on the pictures as tools/bake/ortho.py and unstamp.py leave them:
                                            a second run over green pictures changes next to nothing)
"""
import glob, os
import numpy as np
from PIL import Image

d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/prn/ortho')
n = 0
for f in sorted(glob.glob(os.path.join(d, '*.jpg'))):
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # straw: red over green over blue, well off grey, not as red as orange paint or a tiled roof
    w = np.clip((r - b - 30) / 18, 0, 1) * np.clip((r - g + 4) / 8, 0, 1) * np.clip((34 - (r - g)) / 10, 0, 1)
    lum = 0.3 * r + 0.55 * g + 0.15 * b
    dry = np.clip((lum - 150) / 50, 0, 1)[..., None]
    # (grass is darker than straw: 0.82 of the photo's light; a soft green, not a lime)
    out = lum[..., None] * 0.82 * (np.array([0.79, 1.0, 0.50], np.float32) + dry * np.array([0.09, 0.0, 0.10], np.float32))
    a = a * (1 - w[..., None]) + out * w[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f, quality=86)
    n += 1
print(n, 'pictures')
