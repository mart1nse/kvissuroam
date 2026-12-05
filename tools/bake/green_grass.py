#!/usr/bin/env python3
"""Pärnu's air photo was flown in early spring: every lawn is straw. Martin, 5 Dec 2026, on the Audru circuit: "use some
proper looking grass". The straw of the baked photo is turned to the green of the circuit's mown grass (turfTex in
src/world/prn/audru.js, from his photos), light and dark kept as they are, so the mown grass laid beside the track
(src/world/prn/audru.js) and the photo beyond it are one colour.

  CITY=parnu python3 tools/bake/green_grass.py        (once, after ortho.py and unstamp.py; a second run changes nothing much)
"""
import glob, os, sys
import numpy as np
from PIL import Image

d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/prn/ortho')
n = 0
for f in sorted(glob.glob(os.path.join(d, '*.jpg'))):
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    w = np.clip((r - b - 18) / 22, 0, 1) * np.clip((r - g + 2) / 8, 0, 1)        # straw: red over green over blue
    lum = 0.3 * r + 0.55 * g + 0.15 * b
    gg = lum * 1.07
    out = np.stack([gg * 0.76, gg * 1.02, gg * 0.44], -1)
    a = a * (1 - w[..., None]) + out * w[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f, quality=86)
    n += 1
print(n, 'pictures')
