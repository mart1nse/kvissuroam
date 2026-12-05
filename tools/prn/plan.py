#!/usr/bin/env python3
"""A plan picture of the map's own blocks round a point in Pärnu: python3 tools/prn/plan.py X Z R OUT.png [base ...]
Roofs shaded by height (dark low, light high), wall lines black, a 10 m grid with game coordinates; prints each wall
line of the named bases (x1 z1 x2 z2 y0 y1)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'realism'))
os.environ.setdefault('CITY', 'parnu')
import numpy as np
from PIL import Image, ImageDraw
import world  # noqa

x, z, r, out = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
bases = [int(b) for b in sys.argv[5:]]
S, G0 = world.S, world.G0
K = 1000 / (2 * r)
im = Image.new('RGB', (1000, 1000), (40, 60, 50)); d = ImageDraw.Draw(im)
px = lambda X, Z: ((X - x + r) * K, (Z - z + r) * K)
segs = []
for sx in range(int((x - r - G0) // S), int((x + r - G0) // S) + 1):
    for sz in range(int((z - r - G0) // S), int((z + r - G0) // S) + 1):
        try: H, pq, nq, cq, kind, base = world.read_sector(sx, sz)
        except FileNotFoundError: continue
        P = np.stack([pq[:, 0] * 0.05 + G0 + sx * S, pq[:, 1] * 0.01, pq[:, 2] * 0.05 + G0 + sz * S], 1).reshape(-1, 3, 3)
        k = kind.reshape(-1, 3)[:, 0]; b = base.reshape(-1, 3)[:, 0]; n = nq.reshape(-1, 3, 3)[:, 0] / 127.0
        near = (abs(P[:, :, 0].mean(1) - x) < r) & (abs(P[:, :, 2].mean(1) - z) < r)
        order = np.argsort(P[:, :, 1].mean(1))
        for i in order:
            if not near[i] or k[i] != 1: continue
            y = P[i, :, 1].mean()
            c = int(np.clip(60 + (y - 2) * 9, 60, 250))
            d.polygon([px(p[0], p[2]) for p in P[i]], fill=(c, c, int(c * 0.9)))
        for i in np.flatnonzero(near & (k != 1) & (abs(n[:, 1]) < 0.35)):
            t = P[i]; xs = t[:, [0, 2]]
            dd = np.linalg.norm(xs[:, None] - xs[None], axis=2); a, c2 = np.unravel_index(dd.argmax(), dd.shape)
            d.line([px(*xs[a]), px(*xs[c2])], fill=(0, 0, 0), width=2)
            if int(b[i]) in bases: segs.append((sx, sz, int(b[i]), *xs[a], *xs[c2], t[:, 1].min(), t[:, 1].max()))
g = 10 if r <= 80 else 50
for v in np.arange(np.ceil((x - r) / g) * g, x + r, g):
    d.line([px(v, z - r), px(v, z + r)], fill=(255, 80, 200), width=1); d.text((px(v, 0)[0] + 2, 2), str(int(v)), fill=(255, 255, 0))
for v in np.arange(np.ceil((z - r) / g) * g, z + r, g):
    d.line([px(x - r, v), px(x + r, v)], fill=(255, 80, 200), width=1); d.text((2, px(0, v)[1] + 2), str(int(v)), fill=(255, 255, 0))
im.save(out)
seen = {}
for s in segs:
    key = tuple(round(v, 1) for v in sorted([(s[3], s[4]), (s[5], s[6])])[0] + sorted([(s[3], s[4]), (s[5], s[6])])[1])
    o = seen.get(key)
    seen[key] = (s[2], min(s[7], o[1]) if o else s[7], max(s[8], o[2]) if o else s[8])
for key, (b, y0, y1) in sorted(seen.items(), key=lambda kv: -((kv[0][0] - kv[0][2]) ** 2 + (kv[0][1] - kv[0][3]) ** 2)):
    L = ((key[0] - key[2]) ** 2 + (key[1] - key[3]) ** 2) ** 0.5
    if L > 2: print(b, '%.1f %.1f  %.1f %.1f  y %.1f..%.1f  len %.1f' % (*key, y0, y1, L))
