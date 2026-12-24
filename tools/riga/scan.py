"""The laser scan (LGIA, 2016 to 2018, 5 to 7 returns a square metre) read once for all: the ground's height at every 2 m node of the map, and
how high what grows stands over it, a metre a cell.

    python3 -I tools/riga/scan.py [--missing]          (some 10 minutes on 3 cores; after fetch.py scan)

writes RIGA_SRC/work/dem.npy (NaN where no return came off the ground: under houses, on water), dem_n.npy (how many did), and
top/<Ekm>_<Nkm>.npy, the highest return off a plant in each cell of 1 m, in centimetres over the ground (0: nothing).
"""
import os
import sys
from multiprocessing import get_context

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import fetch  # noqa: E402

SQ = C.squares()
X0, Z0 = C.G0 + C.S * min(s[0] for s in SQ), C.G0 + C.S * min(s[1] for s in SQ)
X1, Z1 = C.G0 + C.S * (max(s[0] for s in SQ) + 1), C.G0 + C.S * (max(s[1] for s in SQ) + 1)
NX, NZ = (X1 - X0) // 2 + 1, (Z1 - Z0) // 2 + 1


def points(e, n):
    """One square kilometre's returns: x, z, height, class (as the game has them)."""
    import laspy
    q = laspy.read(os.path.join(C.SRC, 'laz', f'{e}_{n}.laz'))
    return np.asarray(q.x) - C.E0, C.N0 - np.asarray(q.y), np.asarray(q.z, 'float32') - C.H0, np.asarray(q.classification)


def filled(h, n):
    """The holes of a grid filled from round them: from coarser and coarser means, the finest that knows anything."""
    v, w = np.where(n > 0, h, 0).astype('float32'), (n > 0).astype('float32')
    if min(v.shape) < 3:
        return np.full(v.shape, v.sum() / max(w.sum(), 1), 'float32')
    pz, px = v.shape[0] % 2, v.shape[1] % 2
    a, b = np.pad(v, ((0, pz), (0, px)), mode='edge'), np.pad(w, ((0, pz), (0, px)), mode='edge')
    s = lambda q: q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]
    sw = s(b)
    up = filled(s(a * b) / np.maximum(sw, 1e-6), sw)
    import cv2
    big = cv2.resize(up, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)[:v.shape[0], :v.shape[1]]
    return np.where(w > 0, v, big).astype('float32')


def one(t):
    f = os.path.join(C.SRC, 'laz', '%d_%d.laz' % t)
    if not os.path.exists(f):
        return t, None
    x, z, y, k = points(*t)
    x0, z0 = t[0] * 1000 - C.E0, C.N0 - (t[1] + 1) * 1000
    g = (k == 2) | (k == 8)
    c, r = np.round((x[g] - x0) / 2).astype(int), np.round((z[g] - z0) / 2).astype(int)
    i = np.clip(r, 0, 500) * 501 + np.clip(c, 0, 500)
    n = np.bincount(i, minlength=501 * 501)
    s = np.bincount(i, y[g], 501 * 501)
    # (a return or two far under or over the others at a node, a cellar's stairs, a car's roof: the node's own middle again without them)
    m = s / np.maximum(n, 1)
    ok = np.abs(y[g] - m[i]) < 0.6
    n = np.bincount(i[ok], minlength=501 * 501)
    s = np.bincount(i[ok], y[g][ok], 501 * 501)
    # what grows
    own = filled((s / np.maximum(n, 1)).reshape(501, 501), n.reshape(501, 501))
    v = (k >= 3) & (k <= 5)
    c, r = np.clip((x[v] - x0).astype(int), 0, 999), np.clip((z[v] - z0).astype(int), 0, 999)
    up = np.clip((y[v] - own[(r + 1) // 2, (c + 1) // 2]) * 100, 0, 6000)
    top = np.zeros(1000 * 1000, 'uint16')
    np.maximum.at(top, r * 1000 + c, up.astype('uint16'))
    np.save(C.work('top', '%d_%d.npy' % t), top.reshape(1000, 1000))
    return t, (s.astype('float32').reshape(501, 501), n.astype('uint16').reshape(501, 501), np.bincount(k, minlength=20)[:20])


def main():
    T = fetch.tiles()
    S, N = np.zeros((NZ, NX), 'float32'), np.zeros((NZ, NX), 'uint16')
    kinds, none = np.zeros(20, 'int64'), []
    with get_context('fork').Pool(3) as pool:
        for q, (t, r) in enumerate(pool.imap_unordered(one, T)):
            if r is None:
                none.append(t)
                continue
            r0, c0 = int(C.N0 - (t[1] + 1) * 1000 - Z0) // 2, int(t[0] * 1000 - C.E0 - X0) // 2
            a, b = max(0, -r0), max(0, -c0)
            e, f = min(501, NZ - r0), min(501, NX - c0)
            if e > a and f > b:
                S[r0 + a:r0 + e, c0 + b:c0 + f] += r[0][a:e, b:f]
                N[r0 + a:r0 + e, c0 + b:c0 + f] += r[1][a:e, b:f]
            kinds += r[2]
            if q % 40 == 39:
                print(q + 1, 'of', len(T), flush=True)
    h = np.where(N > 0, S / np.maximum(N, 1), np.nan).astype('float32')
    np.save(C.work('dem.npy'), h)
    np.save(C.work('dem_n.npy'), np.minimum(N, 255).astype('uint8'))
    print('missing', none if len(none) < 30 else len(none), '; nodes with ground', round(float((N > 0).mean()), 3), '; classes', {i: int(v) for i, v in enumerate(kinds) if v})


if __name__ == '__main__':
    main()
