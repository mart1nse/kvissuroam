"""Whether every house of the map that a Blender recipe takes the place of (src/world/riga/remaster.json) still goes by the number it is known by.

A house is known by the height it stands on, in centimetres (`base`), and a place near it. roofs.py and bake.py give those heights, so a recipe made
before the squares were written again may name a number no house has any more: the old house then stands in the new one.

    python3 -I tools/riga/hidden.py         (some seconds; a recipe it names is run again: tools/riga/blender/<file>.py)
"""
import gzip
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'public', 'data', 'riga')
AREAS = json.load(open(os.path.join(HERE, '..', '..', 'src', 'world', 'riga', 'remaster.json')))
cache = {}


def square(sx, sz):
    """The corners of a square's houses: x, z on the map, and the number each goes by."""
    if (sx, sz) not in cache:
        d = gzip.open(f'{OUT}/sec/{sx}_{sz}.kvs').read()
        hn, sn, nd, nv, nt = struct.unpack('<5I', d[4:24])
        o = 32 + hn * hn * 2 + sn * sn + nd * nd
        p = np.frombuffer(d, '<i2', nv * 3, o).reshape(-1, 3)
        base = np.frombuffer(d, '<i2', nv, o + nv * 13)
        cache[sx, sz] = p, base
    return cache[sx, sz]


bad = 0
for name, A in AREAS.items():
    for h in A['houses']:
        sx, sz = map(int, h['sq'].split('_')) if h.get('sq') else (int((h['x'] + 800) // 640), int((h['z'] + 800) // 640))
        p, base = square(sx, sz)
        x, z = p[:, 0] / 20 - 800 + 640 * sx, p[:, 2] / 20 - 800 + 640 * sz
        d = np.hypot(x - h['x'], z - h['z'])
        mine = d[base == h['base']]
        if not len(mine) or mine.min() > h.get('reach', 45):
            near = {}
            for b, r in zip(base[d < 30], d[d < 30]):
                near[int(b)] = min(near.get(int(b), 99), round(float(r), 1))
            print(name, h['base'], (h['x'], h['z']), 'no such house; near it', sorted(near.items(), key=lambda t: t[1])[:4])
            bad += 1
print(sum(len(A['houses']) for A in AREAS.values()), 'houses,', bad, 'not found')
sys.exit(bad > 0)
