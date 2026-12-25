#!/usr/bin/env python3
"""The earth heaps of old building sites taken off Helsinki's new shores.

    python3 tools/hel/heaps.py [look]            (some seconds; before sh tools/bake/bridges.sh; a second run finds nothing)

The ground model is of 2021, when Nihti (where the Crown Bridges begin) and the south end of Jätkäsaari were still being filled: flat-topped heaps of 9 m
and a hill of blasted stone of 24 m. The streets and the houses of the city's map today stand at 2.5 to 3.5 m there, so streets and a tram went over the
heaps at up to 93 %, and the houses had their first two floors in the earth. HEAPS: a box each [x0, z0, x1, z1] with the height over which ground
there is a heap: it is laid as the ground round it runs, with the far ground's own coarse heights.
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.interpolate import griddata

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = 'look' in sys.argv
sys.argv = [sys.argv[0], 'city=hel'] + (['look'] if LOOK else [])
sys.path.insert(0, os.path.join(HERE, '..', 'bake'))
import bridge_ends as B                                    # noqa: E402

HEAPS = [(1586, 8904, 1722, 9100, 3.5), (1480, 8966, 1784, 9262, 3.5),                                                      # Nihti
         (-2390, 11640, -2206, 12030, 3.2), (-2392, 11462, -2262, 11512, 3.2), (-2212, 11780, -2130, 11926, 3.2)]                                                # Jätkäsaari
# (a street over the edge of a fill that stays, evened along its way: its width, its points)
WAYS = [(4, [(-2284, 11664), (-2248, 11646), (-2217, 11629), (-2175, 11606)]), (4, [(-2182, 11691), (-2217, 11629)])]          # Haitinkuja, Jamaikankatu
FOOT = 4                                                   # its foot reaches so many nodes (2 m each) past where it is told by its height


def way(w, P):
    P = np.array(P, float)
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    u = np.arange(0, l[-1], 1.0)
    Q = np.c_[np.interp(u, l, P[:, 0]), np.interp(u, l, P[:, 1])]
    h = np.array([B.height(*q) for q in Q])
    n = len(u)
    W = np.full(n, 0.0006)
    W[:4], W[-4:] = 100, 100
    D = np.diff(np.eye(n), 2, axis=0)
    y = np.linalg.solve(40 * D.T @ D + np.diag(W), W * h)
    if np.abs(y - h).max() < 0.3:
        return
    A = B.Patch(Q[:, 0].min() - 12, Q[:, 1].min() - 12, Q[:, 0].max() + 12, Q[:, 1].max() + 12)
    d = (A.X[..., None] - Q[:, 0]) ** 2 + (A.Z[..., None] - Q[:, 1]) ** 2
    k, by = d.argmin(-1), np.sqrt(d.min(-1))
    past = np.maximum(0, by - w / 2 - 1.5) * 0.6
    on = (by < 12) & ~((k == 0) | (k == n - 1)) | (by < 1)
    A.h = np.where(on, np.clip(A.h, y[k] - past, y[k] + past), A.h)
    A.put()
    print('street at', Q[n // 2].round(), 'steepest', round(np.abs(np.diff(h)).max() * 100), '% before,', round(np.abs(np.diff(y)).max() * 100), 'now')


def main():
    c = B.City()
    lids = np.concatenate([d.P[:, :2] for d in c.D])
    cut = []
    for x0, z0, x1, z1, top in HEAPS:
        P = B.Patch(x0 - 20, z0 - 20, x1 + 20, z1 + 20)
        box = (P.X >= x0) & (P.X <= x1) & (P.Z >= z0) & (P.Z <= z1)
        heap = ndimage.binary_opening(np.nan_to_num(P.h, nan=-9) > top, iterations=1) & box
        heap = ndimage.binary_dilation(heap, iterations=FOOT) & (P.h > 1.5)
        for x, z in lids[(lids[:, 0] > x0 - 9) & (lids[:, 0] < x1 + 9) & (lids[:, 1] > z0 - 9) & (lids[:, 1] < z1 + 9)]:
            heap &= np.hypot(P.X - x, P.Z - z) > 9         # (a bridge's own end stays)
        if not heap.any():
            continue
        ring = ndimage.binary_dilation(heap, iterations=3) & ~heap & (P.h > 1.5) & (P.h < top + 0.6)
        at, h = np.c_[P.X[ring], P.Z[ring]], P.h[ring]
        q = np.c_[P.X[heap], P.Z[heap]]
        v = griddata(at, h, q, 'linear')
        v = np.where(np.isnan(v), griddata(at, h, q, 'nearest'), v)
        new = P.h.copy()
        new[heap] = v
        use = (heap | ring).astype(float)
        n = np.maximum(ndimage.uniform_filter(use, 5), 1e-6)
        for _ in range(60):                                # (evened out inside, its rim held; neither the water nor what is higher beside it)
            new[heap] = (ndimage.uniform_filter(np.where(use > 0, new, 0), 5) / n)[heap]
        most = float((P.h - new)[heap].max())
        P.h = np.where(heap, np.minimum(new, np.maximum(P.h, new - 0.3)), P.h)
        cut.append((P.X, P.Z, P.h, heap))
        print('heap at', (x0 + x1) // 2, (z0 + z1) // 2, int(heap.sum() * 4), 'm2, up to', round(most, 1), 'm off; the ground there now', np.round(np.percentile(P.h[heap], [0, 50, 100]), 1))
        P.put()
    for w, P in WAYS:
        way(w, P)
    f = os.path.join(HERE, '../../public/data/hel/coarse.bin')
    g = json.load(open(os.path.join(HERE, '../../public/data/hel/meta.json')))['coarse']
    H = np.fromfile(f, '<u2').reshape(g['nz'], g['nx'])
    n = 0
    for X, Z, h, heap in cut:
        for iz in range(int((Z.min() - g['z0']) // g['res']), int((Z.max() - g['z0']) // g['res']) + 2):
            for ix in range(int((X.min() - g['x0']) // g['res']), int((X.max() - g['x0']) // g['res']) + 2):
                d = np.hypot(X - g['x0'] - ix * g['res'], Z - g['z0'] - iz * g['res'])
                if d[heap].min(initial=99) < 26:
                    y = int(round((float(np.nanmean(h[d < 26])) + 100) * 100))
                    if y < H[iz, ix] - 30:
                        H[iz, ix], n = y, n + 1
    print(n, 'points of the far ground')
    if LOOK:
        return
    H.tofile(f)
    k = [q for q in B.SQ.values() if q.file and q.moved]
    for q in k:
        q.write()
    print(len(k), 'squares written')


main()
