#!/usr/bin/env python3
"""The Audru circuit's grass in the colour of Tartu's (Martin 6 Dec 2026, on a screenshot of the grass at the end of Lai
street: "any chance to make the audru grass look somewhat like the end of lai street grass?").

tools/bake/green_grass.py turned the spring photo's straw a soft but bright green (about 112, 132, 75 on average, on the
circuit's squares). Tartu's summer photo round the end of Lai street is a darker, greyer green (87, 95, 68). Here every
pixel of that green is scaled channel by channel to Tartu's (its light and dark, the mowing lines, dry and wet places
kept as they are): fully within NEAR m of the lap, fading out to nothing by FAR m, so the fields round the circuit
turn with it and no edge shows. Grey (tarmac, gravel), sand, roofs and paint are left alone.

  python3 tools/bake/audru_grass_lai.py        (once, on the pictures green_grass.py left; OUT=<dir> writes there)

The far picture (overview.jpg) is turned the same way. Running it twice darkens twice: run once.
"""
import glob
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '../../public/data/prn')
OUT = os.environ.get('OUT')
SRC = np.array([112.1, 131.7, 74.6], np.float32)       # the circuit squares' green, on average (green_grass.py's)
DST = np.array([86.7, 95.2, 68.3], np.float32)         # Tartu's photo grass round the end of Lai street
NEAR, FAR = 250.0, 600.0

meta = json.load(open(os.path.join(D, 'meta.json')))
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
lap = np.array(json.load(open(os.path.join(HERE, '../../src/race/audru.json')))['pts'], float)
tree = cKDTree(lap)
scale = DST / SRC


def turn(a, x0, z0, w_m, h_m):
    """a: the picture (rows down = z), covering x0 .. x0 + w_m, z0 .. z0 + h_m"""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # (green_grass.py's green: green over red over blue, well off grey)
    grass = np.clip((g - r - 2) / 8, 0, 1) * np.clip((g - b - 20) / 20, 0, 1)
    # (how near the lap: worked out on a coarse grid, then smoothed up to the picture)
    n = 32
    xs = x0 + (np.arange(n) + 0.5) * w_m / n
    zs = z0 + (np.arange(n) + 0.5) * h_m / n
    X, Z = np.meshgrid(xs, zs)
    dist, _ = tree.query(np.stack([X.ravel(), Z.ravel()], 1))
    near = np.clip((FAR - dist.reshape(n, n)) / (FAR - NEAR), 0, 1)
    near = near * near * (3 - 2 * near)
    if near.max() == 0:
        return None
    near = ndimage.zoom(near, (a.shape[0] / n, a.shape[1] / n), order=1)[:a.shape[0], :a.shape[1]]
    w = (grass * near)[..., None]
    return a * (1 - w) + a * scale * w


done = 0
for f in sorted(glob.glob(os.path.join(D, 'ortho', '*.jpg'))):
    name = os.path.basename(f)[:-4]
    if name == 'overview':
        x0, z0, w_m, h_m = -5920.0, -7200.0, 18560.0, 19840.0
    else:
        sx, sz, i, j = map(int, name.split('_'))
        div = {(a_, b_): c_ for a_, b_, c_ in meta['sector']['list']}[(sx, sz)]
        t = SIZE / div
        x0, z0, w_m, h_m = G0 + sx * SIZE + i * t, G0 + sz * SIZE + j * t, t, t
        # (a square wholly past FAR from the lap: nothing to do)
        cx, cz = x0 + t / 2, z0 + t / 2
        if tree.query([cx, cz])[0] > FAR + t:
            continue
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    out = turn(a, x0, z0, w_m, h_m)
    if out is None:
        continue
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(OUT, os.path.basename(f)) if OUT else f, quality=86)
    done += 1
print(done, 'pictures turned')
