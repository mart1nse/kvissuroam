"""What the game's own map says of a place in Tallinn: the ground's height and the houses' laser scanned bodies (LOD2), read
from the map squares (public/data/tln/sec), and a house's roof laid in tiles over them (`roof`)."""
import gzip
import math
import os
import struct
from collections import defaultdict

import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

from parts import ROOT, dim

SEC = os.path.join(ROOT, 'public', 'data', 'tln', 'sec'); S, G = 640, -800
_sec = {}


def square(sx, sz):
    if (sx, sz) in _sec: return _sec[sx, sz]
    b = open(f'{SEC}/{sx}_{sz}.kvs', 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    nv = struct.unpack('<8I', b[:32])[4]; hn, sn, dn = (321, 640, 1281) if len(b) > 32 + 321 * 321 * 2 + 640 * 640 + 1281 * 1281 else (161, 320, 641)
    H = np.frombuffer(b, np.uint16, hn * hn, 32).reshape(hn, hn) * 0.01 - 100; o = 32 + hn * hn * 2 + sn * sn + dn * dn
    P = np.frombuffer(b, np.int16, nv * 3, o).reshape(-1, 3); o += nv * 6
    N = np.frombuffer(b, np.int8, nv * 3, o).reshape(-1, 3) / 127.0; o += nv * 6
    K = np.frombuffer(b, np.uint8, nv, o); o += nv
    B = np.frombuffer(b, np.int16, nv, o)
    X = np.stack([P[:, 0] * .05 + G + sx * S, P[:, 1] * .01, P[:, 2] * .05 + G + sz * S], 1).reshape(-1, 3, 3)
    _sec[sx, sz] = r = dict(H=H, X=X, N=N[::3], K=K[::3], B=B[::3])
    return r


def ground(x, z):
    """The ground's height as the game has it."""
    sx, sz = int((x - G) // S), int((z - G) // S); H = square(sx, sz)['H']; n = H.shape[0] - 1; r = S / n
    a, b = (x - G - sx * S) / r, (z - G - sz * S) / r; i, j = min(int(a), n - 1), min(int(b), n - 1); f, g = a - i, b - j
    return (H[j, i] * (1 - f) + H[j, i + 1] * f) * (1 - g) + (H[j + 1, i] * (1 - f) + H[j + 1, i + 1] * f) * g


def house(base, x, z, r=40):
    """The triangles of the house of that base round (x, z): (corners [n, 3, (x, y, z)], normals, kinds: 1 a roof's)."""
    Q, N, K = [], [], []
    for sx in {int((x + d - G) // S) for d in (-r, r)}:
        for sz in {int((z + d - G) // S) for d in (-r, r)}:
            try: s = square(sx, sz)
            except FileNotFoundError: continue
            m = s['X'].mean(1); i = np.flatnonzero((s['B'] == base) & (np.hypot(m[:, 0] - x, m[:, 2] - z) < r))
            Q.append(s['X'][i]); N.append(s['N'][i]); K.append(s['K'][i])
    return np.concatenate(Q), np.concatenate(N), np.concatenate(K)


def wall_edges(x, z, r, n, a, near=3.0):
    """The outlines of the walls round (x, z) that look the way n does (over the ground) and stand within `near` m of the
    plane through a: pairs of points (x, y, z). What elevation.py draws over a photo."""
    tx, tz, groups, out = n[1], -n[0], defaultdict(list), []
    for sx in {int((x + d - G) // S) for d in (-r, r)}:
        for sz in {int((z + d - G) // S) for d in (-r, r)}:
            try: s = square(sx, sz)
            except FileNotFoundError: continue
            m = s['X'].mean(1); d = (m[:, 0] - a[0]) * n[0] + (m[:, 2] - a[1]) * n[1]
            for i in np.flatnonzero((np.hypot(m[:, 0] - x, m[:, 2] - z) < r) & (s['K'] != 1) & (s['N'][:, 0] * n[0] + s['N'][:, 2] * n[1] > 0.8) & (abs(d) < near)):
                groups[int(s['B'][i]), round(d[i] * 4)].append(s['X'][i])
    for (_, k), T in groups.items():
        U = unary_union([Polygon([(p[0] * tx + p[2] * tz, p[1]) for p in t]).buffer(0.02) for t in T])
        d = a[0] * n[0] + a[1] * n[1] + k / 4
        for g in getattr(U, 'geoms', [U]):
            c = [(n[0] * d + tx * q, y, n[1] * d + tz * q) for q, y in g.simplify(0.08).exterior.coords]
            out += zip(c, c[1:])
    return out


def planes(Q, N, K, kind=1):
    """The flat pieces of a roof: [(normal, d, outline as a polygon over the ground (x, z), y(x, z))...]"""
    g = defaultdict(list)
    for q, n in zip(Q[K == kind], N[K == kind]):
        e = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(e)
        if l < 1e-3: continue
        e = e / l; e = e if e[1] > 0 else -e
        if e[1] < 0.05: continue
        d = float(e @ q.mean(0))
        for key in g:
            if key[0] * e[0] + key[1] * e[1] + key[2] * e[2] > 0.9985 and abs(key[3] - d) < 0.35: g[key].append(q); break
        else: g[(*e, d)].append(q)
    out = []
    for (a, b, c, d), T in g.items():
        U = unary_union([Polygon([(p[0], p[2]) for p in t]).buffer(0.01) for t in T])
        for u in getattr(U, 'geoms', [U]):
            u = u.buffer(-0.01).simplify(0.04)
            if u.area > 0.15 and u.geom_type == 'Polygon': out.append(((a, b, c), d, u))
    return out


def roof(k, base, x, z, origin, col=0x9a5a48, part='pantiles', r=40, lift=0.05, over=0.3, ridge=0xe9e2d6, keep=None, gut=0x5b5a5c):
    """A house's roof in tiles over the map's own: its planes a hand up, out past the eaves by `over`, the ridges and hips
    under round tiles set in white mortar, a gutter along the eaves. keep(x, y, z): which planes (their middle) to lay."""
    Q, N, K = house(base, x, z, r); P = [p for p in planes(Q, N, K) if p[2].area > 0.8]; ox, oz = origin
    if keep: P = [p for p in P if keep(p[2].centroid.x, (p[1] - p[0][0] * p[2].centroid.x - p[0][2] * p[2].centroid.y) / p[0][1], p[2].centroid.y)]
    Y = lambda n, d, px, pz: (d - n[0] * px - n[2] * pz) / n[1]
    segs = []
    for i, (n, d, u) in enumerate(P):
        c = list(u.exterior.coords)
        if Polygon(c).exterior.is_ccw is False: c = c[::-1]
        segs.append([(c[j], c[j + 1]) for j in range(len(c) - 1)])
    def shared(i, p, q):
        """the stretch of edge p-q of plane i that another plane shares, and that plane."""
        L = LineString([p, q]); best = None
        for j, (n, d, u) in enumerate(P):
            if j == i: continue
            I = L.intersection(u.buffer(0.12))
            if I.is_empty or I.length < 0.5 * L.length: continue
            m = I.interpolate(0.5, normalized=True)
            if abs(Y(n, d, m.x, m.y) - Y(P[i][0], P[i][1], m.x, m.y)) < 0.25: best = j
        return best
    done = set()
    for i, (n, d, u) in enumerate(P):
        flat = n[1] > 0.985; ex = []
        for p, q in segs[i]:
            l = math.hypot(q[0] - p[0], q[1] - p[1])
            if l < 0.25: continue
            yp, yq = Y(n, d, *p), Y(n, d, *q); j = shared(i, p, q)
            dx, dz = (q[0] - p[0]) / l, (q[1] - p[1]) / l; out = (dz, -dx)                     # (counter-clockwise over x, z: out is to the right)
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            if not u.buffer(1e-6).contains(Polygon([(m[0] - out[0] * .06 + a * .01, m[1] - out[1] * .06 + b * .01) for a, b in ((0, 0), (1, 0), (0, 1))])): out = (-out[0], -out[1])
            if j is None and not flat and abs(yq - yp) < 0.12 * l and (n[0] * out[0] + n[2] * out[1]) > 0.05:              # the eaves
                drop = over * (n[0] * out[0] + n[2] * out[1]) / n[1]
                a, b = (p[0] + out[0] * over, p[1] + out[1] * over), (q[0] + out[0] * over, q[1] + out[1] * over)
                k.face(part, [(p[0] - ox, p[1] - oz, yp + lift), (q[0] - ox, q[1] - oz, yq + lift), (b[0] - ox, b[1] - oz, yq + lift - drop), (a[0] - ox, a[1] - oz, yp + lift - drop)], dim(col, 0.96), (n[0], n[2], n[1]))
                k.face('plaster', [(a[0] - ox, a[1] - oz, yp + lift - drop), (b[0] - ox, b[1] - oz, yq + lift - drop), (b[0] - ox, b[1] - oz, yq - drop - 0.12), (a[0] - ox, a[1] - oz, yp - drop - 0.12)], 0xd8d2c6, (out[0], out[1], 0))
                k.face('plaster', [(a[0] - ox, a[1] - oz, yp - drop - 0.12), (b[0] - ox, b[1] - oz, yq - drop - 0.12), (q[0] - ox, q[1] - oz, yq - drop - 0.12), (p[0] - ox, p[1] - oz, yp - drop - 0.12)], 0xc4beb2, (0, 0, -1))
                if gut is not None and l > 1.5: k.tube('metal', [(a[0] + out[0] * .07 - ox, a[1] + out[1] * .07 - oz, yp + lift - drop - 0.05), (b[0] + out[0] * .07 - ox, b[1] + out[1] * .07 - oz, yq + lift - drop - 0.05)], 0.075, gut, 6)
            elif j is not None and ridge is not None and not flat:
                key = (min(i, j), max(i, j), round(m[0]), round(m[1]))
                if key in done: continue
                done.add(key); nj, dj, uj = P[j]; c = uj.representative_point()
                if Y(n, d, c.x, c.y) - Y(nj, dj, c.x, c.y) > 0.05:                       # (the neighbour falls away: a ridge, not a valley)
                    k.tube(part, [(p[0] - ox, p[1] - oz, yp + lift + 0.02), (q[0] - ox, q[1] - oz, yq + lift + 0.02)], 0.13, col, 6)
                    for s in (-1, 1): k.tube('plaster', [(p[0] + s * out[0] * .12 - ox, p[1] + s * out[1] * .12 - oz, yp + lift - 0.0 - (0.12 * abs(n[0] * out[0] + n[2] * out[1]) / n[1] if s else 0)), (q[0] + s * out[0] * .12 - ox, q[1] + s * out[1] * .12 - oz, yq + lift - (0.12 * abs(n[0] * out[0] + n[2] * out[1]) / n[1]))], 0.05, ridge, 5)
    # the planes themselves, from the map's triangles
    for q, n0 in zip(Q[K == 1], N[K == 1]):
        e = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(e)
        if l < 2e-3 or l / max(np.linalg.norm(q[i] - q[i - 1]) for i in range(3)) < 0.1: continue           # (no slivers)
        e = e / l; e = e if e[1] > 0 else -e
        m = q.mean(0)
        if keep and not keep(m[0], m[1], m[2]): continue
        if e[1] < 0.05: continue
        t = lift
        k.face('metal' if e[1] > 0.985 else part, [(p[0] + e[0] * t - ox, p[2] + e[2] * t - oz, p[1] + e[1] * t) for p in q], 0x77747a if e[1] > 0.985 else col, (e[0], e[2], e[1]))
    return P
