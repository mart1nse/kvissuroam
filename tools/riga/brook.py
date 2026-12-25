"""The brooks of ground.py (BROOKS) put right in what is baked already: their pools' heights in work/ground.npy and in the squares they lie in, their
water in work/net.pkl and in vectors.json. Nothing else is touched, so no other step has to run again.

    python3 -I tools/riga/brook.py         (a minute; once is enough, a whole bake has them by itself)
"""
import gzip
import json
import os
import pickle
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402

V = C.hel('vectors')
raw, h = U.dem(), np.load(f'{U.WORK}/ground.npy', mmap_mode='r+')
net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
vec = json.load(open(f'{C.OUT}/vectors.json'))
n0, touched, new = len(vec['water']), set(), []
for p in U.BROOKS:
    g = next((g for g, t in U.waters() if U.is_brook(g, p)), None)
    assert g is not None, p
    zone = g.buffer(0.5)
    old = [(v, q) for v, q in net['ponds'] if zone.contains(q)]
    net['ponds'] = [(v, q) for v, q in net['ponds'] if not zone.contains(q)]
    keep = lambda w: w['river'] or not all(zone.contains(shapely.Polygon(q['outer'])) for q in w['polys'])
    vec['water'] = [w for w in vec['water'] if keep(w)]
    pools = U.brook(g, raw)
    x0, z0, x1, z1 = g.bounds
    c0, r0 = int((x0 - U.X0) // 2) - 1, int((z0 - U.Z0) // 2) - 1
    w, k = int((x1 - x0) // 2) + 4, int((z1 - z0) // 2) + 4
    H = h[r0:r0 + k, c0:c0 + w]
    m0 = U.rast([g], U.X0 + 2 * c0, U.Z0 + 2 * r0, w, k) > 0
    H[m0] = raw[r0:r0 + k, c0:c0 + w][m0] - 0.2
    for v, q in pools:
        m = U.rast([q], U.X0 + 2 * c0, U.Z0 + 2 * r0, w, k) > 0
        H[m & m0] = v - 0.22
        net['ponds'].append((v, q))
        new.append({'level': v, 'river': False, 'polys': [V.poly(q)]})
    for r, c in zip(*np.nonzero(m0)):
        touched.add((r0 + int(r), c0 + int(c)))
    print(p, len(old), 'levels before,', [v for v, _ in pools], 'now,', int(m0.sum()), 'nodes')
vec['water'] += new
h.flush()
pickle.dump(net, open(f'{U.WORK}/net.pkl', 'wb'))
json.dump(vec, open(f'{C.OUT}/vectors.json', 'w'), separators=(',', ':'), ensure_ascii=False)
squares = {}
for r, c in touched:
    x, z = U.X0 + 2 * c, U.Z0 + 2 * r
    for sx in {(x + 800) // 640, (x + 799) // 640}:
        for sz in {(z + 800) // 640, (z + 799) // 640}:
            squares.setdefault((int(sx), int(sz)), []).append((int(z + 800 - 640 * sz) // 2, int(x + 800 - 640 * sx) // 2, r, c))
for (sx, sz), P in squares.items():
    f = f'{C.OUT}/sec/{sx}_{sz}.kvs'
    d = bytearray(gzip.open(f).read())
    a = np.frombuffer(d, '<u2', 321 * 321, 32).reshape(321, 321)
    for r, c, R, K in P:
        a[r, c] = round((float(h[R, K]) + 100) / 0.01)
    open(f, 'wb').write(gzip.compress(bytes(d), 6, mtime=0))
    print('square', sx, sz, len(P), 'nodes')
print(n0, 'waters before,', len(vec['water']), 'now')
