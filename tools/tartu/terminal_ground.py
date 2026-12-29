"""The ground of the Terminal station in Kärkna (tools/tartu/blender/terminal.py): the heights are of the year its tower was dug, a pit of 2 m where the lawn and the terrace lie now, an
earth bank beside it, a trench where the pumps stand. It is laid as the street picture of June 2026 shows it, falling evenly from the house over the forecourt to the road.

    python3 tools/tartu/terminal_ground.py [check]          # after every new bake of Tartu's squares round x -3020, z -5965, then terminal.py (once: a second run sharpens its eased edges)
"""
import gzip
import json
import math
import os
import sys

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data')
O, A = (-3007.5, -5957.4), math.radians(34.75)                                       # (the station's frame: u along the house, v towards the road)
AREA = (-46.0, 26.0, -37.0, 29.0); EASE = 5.0
FALL = [(-37, 7.1), (-8, 6.75), (0, 6.55), (6.5, 6.35), (24, 6.08), (29, 5.95)]; UP = [(-20, 0.0), (-4, 0.2), (0, 0.35), (6, 0.12), (30, 0.12)]      # (along v, and how much higher it lies before the long house)
meta = json.load(open(f'{OUT}/meta.json')); HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']; SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']; R = SIZE / (HN - 1)
corners = [(O[0] + u * math.cos(A) - v * math.sin(A), O[1] + u * math.sin(A) + v * math.cos(A)) for u in AREA[:2] for v in AREA[2:]]
sq = lambda i: range(math.floor((min(c[i] for c in corners) - G0) / SIZE), math.floor((max(c[i] for c in corners) - G0) / SIZE) + 1)
for sx in sq(0):
    for sz in sq(1):
        f = f'{OUT}/sec/{sx}_{sz}.kvs'; d = gzip.open(f).read(); h = np.frombuffer(d, '<u2', HN * HN, 32).reshape(HN, HN); H = h * Q + OFF
        c, r = np.meshgrid(np.arange(HN), np.arange(HN)); x, z = G0 + sx * SIZE + c * R - O[0], G0 + sz * SIZE + r * R - O[1]; u, v = x * math.cos(A) + z * math.sin(A), z * math.cos(A) - x * math.sin(A)
        w = np.clip(np.minimum(np.minimum(u - AREA[0], AREA[1] - u), np.minimum(v - AREA[2], AREA[3] - v)) / EASE, 0, 1); w = w * w * (3 - 2 * w)
        T = np.interp(v, *zip(*FALL)) + np.clip(u / 10, 0, 1) * np.interp(v, *zip(*UP)); N = H + (T - H) * w; n = np.where((w > 0) & (np.abs(N - H) > Q), np.round((N - OFF) / Q), h).astype('<u2')
        print(f'{sx}_{sz}: {(n != h).sum()} nodes, up {(N - H).max():.2f} m, down {(H - N).max():.2f} m')
        if (n != h).any() and 'check' not in sys.argv: open(f, 'wb').write(gzip.compress(d[:32] + n.tobytes() + d[32 + 2 * HN * HN:], 6))
