#!/usr/bin/env python3
"""Make the ring's squares lighter after the bake (the Tallinn suburbs ring, 28 Nov 2026: about 1 MB a square, 3,300
squares, too much for the repository).

  python3 tools/bake/ring_light.py public/data/tln squares.json [--photos 512] [--field 4]

--field M   the obstacle field keeps distances up to M metres and no more (the game asks it about 1.6 m at most:
            respawn, kerbs, walls), so the long smooth slopes between far-apart things are flat and pack small:
            a square of woods 348 KB -> 209 KB at 4 m.
--photos P  open-country squares (one air photo tile) get a P-pixel tile instead of 1024 (512: 1.25 m a pixel,
            the fields and woods seen from the road; about a quarter of the size).
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

PUB, SQ = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
opt = {args[i]: float(args[i + 1]) for i in range(0, len(args) - 1, 2)}
meta = json.load(open(f'{PUB}/meta.json'))
smin, smax = meta['sdf']['min'], meta['sdf']['max']
div = {(s[0], s[1]): s[2] for s in meta['sector']['list']}
before = after = 0
for sx, sz in [tuple(s) for s in json.load(open(SQ))]:
    p = f'{PUB}/sec/{sx}_{sz}.kvs'
    if not os.path.exists(p):
        continue
    if '--field' in opt:
        blob = open(p, 'rb').read()
        raw = bytearray(gzip.decompress(blob))
        magic, hn, sn, nd, nv, nt, nb, nf = struct.unpack('<4s7I', bytes(raw[:32]))
        o = 32 + hn * hn * 2 + sn * sn
        vmax = int(round((opt['--field'] - smin) / (smax - smin) * 255))
        D = np.frombuffer(bytes(raw[o:o + nd * nd]), 'uint8')
        raw[o:o + nd * nd] = np.minimum(D, vmax).tobytes()
        out = gzip.compress(bytes(raw), 6)
        before += len(blob)
        after += len(out)
        open(p, 'wb').write(out)
    if '--photos' in opt and div.get((sx, sz)) == 1:
        t = f'{PUB}/ortho/{sx}_{sz}_0_0.jpg'
        if os.path.exists(t):
            im = Image.open(t)
            px = int(opt['--photos'])
            if im.size[0] > px:
                before += os.path.getsize(t)
                im.resize((px, px), Image.LANCZOS).save(t, quality=78)
                after += os.path.getsize(t)
print(f'{before / 1e6:.0f} MB -> {after / 1e6:.0f} MB')
