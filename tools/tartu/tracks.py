"""The railway station's ground laid level under its tracks. The bake's 2 m grid lets the first platform run down to the rails over three metres (29.8 m at its middle, 29.1 at the
second rail), where the real one ends in a wall 0.8 m high: the platforms are slabs of tools/tartu/blender/vaksal.py, and what lies between and beyond them is one bed at BED here.

    python3 tools/tartu/tracks.py [check]          # after every new bake of Tartu's squares 1_6 and 2_6, once (a second run moves ten nodes at the ends by centimetres)
"""
import gzip
import json
import math
import os
import struct
import sys

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data')
BED = 29.08                                      # (the broken stone is drawn at 29.12)
O, U = (530.0, 3600.0), (0.6716, 0.7409)         # the station's frame: s along the tracks, v over them
S0, S1, V0, V1, EASE = -166.0, 100.0, 0.4, 22.6, 9.0
A0, A1, DOWN, FLOOR = -152.0, 84.0, 7.0, 29.9    # (the first platform's two ends, how far each goes down to the bed, its floor: what lies under those ramps stays under them)
meta = json.load(open(f'{OUT}/meta.json')); HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']; SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']; R = SIZE / (HN - 1)
for sx, sz in ((1, 6), (2, 6)):
    f = f'{OUT}/sec/{sx}_{sz}.kvs'; d = gzip.open(f).read(); h = np.frombuffer(d, '<u2', HN * HN, 32).reshape(HN, HN); H = h * Q + OFF
    c, r = np.meshgrid(np.arange(HN), np.arange(HN)); x, z = G0 + sx * SIZE + c * R - O[0], G0 + sz * SIZE + r * R - O[1]; s, v = x * U[0] + z * U[1], z * U[0] - x * U[1]
    w = np.clip(np.minimum(s - S0, S1 - s) / EASE, 0, 1) * ((v > V0) & (v < V1)); N = np.where(w > 0, H + (BED - H) * w, H)
    e = np.maximum(A0 - s, s - A1); N = np.where((e > -1.5) & (e < DOWN + 1.0) & (v > -2.1) & (v < 4.0), np.minimum(N, FLOOR + (BED - FLOOR) * np.clip(e / DOWN, 0, 1) - 0.22), N); n = np.where(np.abs(N - H) > Q, np.round((N - OFF) / Q), h).astype('<u2')
    print(f'{sx}_{sz}: {(n != h).sum()} nodes, up {(N - H).max():.2f} m, down {(H - N).max():.2f} m')
    if (n != h).any() and 'check' not in sys.argv: open(f, 'wb').write(gzip.compress(d[:32] + n.tobytes() + d[32 + 2 * HN * HN:], 6))
