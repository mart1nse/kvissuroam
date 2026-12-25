#!/usr/bin/env python3
"""Helsinki's quays: where the built land ends at the sea in a wall (tools/hel/README.md, step 13; src/world/hel/quays.js draws and feels them).

    python3 tools/hel/quays.py [sx_sz ...]        (2 minutes; after bake.py and vectors.py, again after a new bake or ground.py of a shore square)

The map's ground is a grid of 2 m squares, so at a quay it fell from the paving to the sea floor over the last 4 m: a slope of setts into the water.
A quay is a stretch of the shore (the water's outline in vectors.json) with hard ground behind it that is level 5 m in and stands 0.5 to 5 m over the
sea. For each square of the map with one, `quays/<sx>_<sz>.bin` has the ground carried on level to the edge, cut on the ground's own 2 m squares (the
ground's program draws it with the paint that is there: world.addBump's `top`), and the edge as lines with the wall's top, granite in the old
harbours and concrete in the new ones.

File (gzip): u16 triangles, u16 corners, u16 lines, u16 0; corners u16 x, u16 z (cm in the square), i16 rise (mm over the ground), i16 height (cm);
triangles u16 x 3; lines: u8 kind (0 granite, 1 concrete), u8 bits (1: starts, 2: ends in open shore), u16 points, points i16 x, i16 z (2 cm from the
square's corner), i16 top (cm). The land is on the left of a line's way, seen from above with z down.
"""
import gzip
import json
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

SEA, IN, CELL = 0.2, 4.5, 2.0               # the water's height, how far in the ground is carried on (m)
OLD = [(-2300, 8300, 2400, 11500), (300, 11400, 2600, 14200)]          # the old harbours' granite (x0, z0, x1, z1); Suomenlinna
NEW = [(-2600, 11150, -650, 12600), (1100, 7200, 3200, 8550)]          # Jätkäsaari and Hernesaari, Kalasatama
AHEAD = 0.0                                                             # how far before the map's water line the walls stand (Riga's)
SEC, W = {}, {}


def sec(sx, sz):
    """A square's ground (321 x 321 heights) and its surfaces (640 x 640), None where there is no square."""
    if (sx, sz) not in SEC:
        f, r = f'{C.OUT}/sec/{sx}_{sz}.kvs', None
        if os.path.exists(f):
            b = open(f, 'rb').read()
            b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
            r = (np.frombuffer(b, np.uint16, 321 * 321, 32).reshape(321, 321) * 0.01 - 100, np.frombuffer(b, np.uint8, 640 * 640, 32 + 321 * 321 * 2).reshape(640, 640))
        SEC[sx, sz] = r
    return SEC[sx, sz]


def sample(p, surface=False):
    """The ground's height (as the game draws it, two triangles a square) or its surface at points."""
    p = np.asarray(p, float).reshape(-1, 2)
    out = np.full(len(p), 255 if surface else np.nan)
    k = np.floor((p - C.G0) / C.S).astype(int)
    for s in {tuple(q) for q in k}:
        t = sec(*s)
        if t is None:
            continue
        m = np.all(k == s, axis=1)
        q = p[m] - C.G0 - np.array(s) * C.S
        if surface:
            i = q.astype(int).clip(0, 639)
            out[m] = t[1][i[:, 1], i[:, 0]]
            continue
        H = t[0]
        a = q / CELL
        i = np.floor(a).astype(int).clip(0, 319)
        f, g = (a - i).T
        h = lambda dj, di: H[i[:, 1] + dj, i[:, 0] + di]
        out[m] = (h(0, 0) * (1 - f) + h(0, 1) * f) * (1 - g) + (h(1, 0) * (1 - f) + h(1, 1) * f) * g
    return out


def runs(ring, land):
    """The stretches of a shore ring that are quays: [(points, tops, ends)], the land on the left of the way."""
    c = np.asarray(ring.coords)
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    L = cum[-1]
    along = lambda q: np.c_[np.interp(q % L, cum, c[:, 0]), np.interp(q % L, cum, c[:, 1])]
    n = max(8, int(L / 2))
    s = (np.arange(n) + 0.5) * L / n
    P = along(s)
    d = along(s + 0.4) - along(s - 0.4)
    d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    N = np.c_[d[:, 1], -d[:, 0]]                                   # (into the land: the shore goes round with it on its left)
    # how far the land goes in there: a pier's half is all it can give
    far = np.full(n, 12.0)
    for k in (2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0):
        far = np.where((far > k) & ~shapely.contains_xy(land, P[:, 0] + N[:, 0] * k, P[:, 1] + N[:, 1] * k), k - 1, far)
    a = np.minimum(4.6, far * 0.5)[:, None]
    H = np.array([sample(P + N * np.minimum(k, np.maximum(far * 0.5, 0.8)[:, None])) for k in (3.6, 4.6, 5.6)])
    top = np.nanmedian(H, 0)
    back = sample(P + N * np.minimum(11, np.maximum(far * 0.5, 0.8)[:, None]))
    hard = np.mean([np.isin(sample(P + N * np.minimum(k, np.maximum(far * 0.6, 0.8)[:, None]), True), W['hard']) for k in (2.5, 4.0, 5.5)], 0)
    ok = (hard > 0.3) & (top - SEA > 0.5) & (top < 5) & (np.abs(back - top) < 0.7) & (far > 1.5)
    ok = np.nan_to_num(ok.astype(float))
    roll = lambda v, w: np.convolve(np.r_[v[-w:], v, v[:w]], np.ones(2 * w + 1) / (2 * w + 1), 'same')[w:-w] if n > 2 * w + 1 else np.full(n, v.mean())
    ok = roll(ok, 4) > 0.5
    if not ok.any():
        return []
    t = np.where(ok, top, np.nan)
    out = []
    if ok.all():
        seg = [(np.arange(n), True)]
    else:
        k0 = int(np.argmin(ok))
        o = np.roll(ok, -k0)
        e = np.flatnonzero(np.diff(np.r_[0, o.astype(int), 0]))
        seg = [((np.arange(a, b) + k0) % n, False) for a, b in e.reshape(-1, 2) if (b - a) * L / n >= 10]
    for idx, whole in seg:
        v = t[idx]
        w = 5
        m = np.array([np.nanmedian(v[max(0, i - w):i + w + 1]) for i in range(len(v))])
        m = np.array([m[max(0, i - 3):i + 4].mean() for i in range(len(m))])
        s0, s1 = s[idx[0]] - L / n / 2, s[idx[0]] + (len(idx) - 0.5) * L / n
        # the ring's own corners between, and a point each 8 m
        cs = np.r_[cum[:-1], cum[:-1] + L]
        q = np.unique(np.round(np.r_[s0, cs[(cs > s0 + 0.3) & (cs < s1 - 0.3)], s1], 2))
        q = np.unique(np.r_[q, *[np.linspace(a, b, int(np.ceil((b - a) / 8)) + 1)[1:-1] for a, b in zip(q, q[1:])]])
        pts = along(q)
        tp = np.interp(q, s0 + (np.arange(len(m)) + 0.5) * L / n, m)
        if whole:
            pts[-1], tp[-1] = pts[0], tp[0]
        out.append((pts, tp, 0 if whole else 3))
    return out


def shore():
    """Every quay of the map, once: kept in HEL_SRC/quays.pkl by the first run of a process."""
    v = json.load(open(f'{C.OUT}/vectors.json'))['water']
    polys = [shapely.Polygon(p['outer'], p['holes']) for q in v if q['level'] < 1 for p in q['polys'] if len(p['outer']) > 3]
    polys = [shapely.make_valid(p) for p in polys]
    sea = shapely.union_all(polys)
    sea = sea.buffer(-AHEAD, join_style='mitre') if AHEAD else sea
    out = []
    for p in getattr(sea, 'geoms', [sea]):
        if p.geom_type != 'Polygon' or p.area < 400:
            continue
        p = shapely.simplify(p, 0.25)
        p = shapely.geometry.polygon.orient(p, 1.0) if hasattr(shapely.geometry, 'polygon') else p
        near = shapely.box(*p.bounds).buffer(30).difference(p)
        shapely.prepare(near)
        for r in (p.exterior, *p.interiors):
            # (the land on the left, z down: counter-clockwise round the water in x and z as they are on paper is clockwise seen so)
            q = np.asarray(r.coords)
            a, b = q[0], q[1]
            l = np.hypot(*(b - a))
            m = (a + b) / 2 + np.array([(b - a)[1], -(b - a)[0]]) / l * 0.3
            if not shapely.contains_xy(near, *m):
                r = shapely.LinearRing(q[::-1])
            out += runs(r, near)
    return out, sea


def square(k):
    sx, sz = k
    Q, tree, sea = W['Q'], W['tree'], W['sea']
    x0, z0 = C.G0 + sx * C.S, C.G0 + sz * C.S
    here = C.box(sx, sz)
    i = tree.query(here.buffer(IN + 1), predicate='intersects')
    if not len(i):
        return None
    line = shapely.MultiLineString([Q[j][0] for j in i]).intersection(here.buffer(IN + 3))
    if line.is_empty:
        return None
    strip = shapely.union_all([shapely.buffer(shapely.LineString(Q[j][0]), IN, cap_style='flat', join_style='mitre') for j in i]).intersection(here).difference(sea)
    # the parts of every quay as segments, for the nearest edge and its top
    A = np.concatenate([Q[j][0][:-1] for j in i]); B = np.concatenate([Q[j][0][1:] for j in i])
    TA = np.concatenate([Q[j][1][:-1] for j in i]); TB = np.concatenate([Q[j][1][1:] for j in i])
    run = np.concatenate([np.r_[0, np.cumsum(np.hypot(*np.diff(Q[j][0], axis=0).T))][:-1] for j in i]); full = np.concatenate([np.full(len(Q[j][0]) - 1, np.hypot(*np.diff(Q[j][0], axis=0).T).sum()) for j in i])
    ends = np.concatenate([np.full(len(Q[j][0]) - 1, Q[j][2]) for j in i])
    m = np.all((np.maximum(A, B) > (x0 - 8, z0 - 8)) & (np.minimum(A, B) < (x0 + C.S + 8, z0 + C.S + 8)), axis=1)
    A, B, TA, TB, run, full, ends = (v[m] for v in (A, B, TA, TB, run, full, ends))
    if not len(A):
        return None
    D = B - A
    l2 = np.maximum((D ** 2).sum(1), 1e-9)

    def rise(p):
        s = (((p[:, None] - A) * D).sum(2) / l2).clip(0, 1)
        d = np.hypot(*(p[:, None] - A - D * s[..., None]).transpose(2, 0, 1))
        j = d.argmin(1)
        r = np.arange(len(p))
        s, d = s[r, j], d[r, j]
        t = TA[j] + (TB[j] - TA[j]) * s
        at = run[j] + s * np.sqrt(l2[j])
        end = np.where(ends[j] == 0, 9.0, np.minimum(at, full[j] - at))
        g = sample(p)
        k = np.clip((IN - d) / (IN - 1.2), 0, 1) * np.clip(end / 2.5, 0, 1)
        return np.maximum(0, (np.maximum(t, g) - g) * k), g

    # the strip on the ground's own squares
    cells = []
    for q in getattr(strip, 'geoms', [strip]):
        if q.geom_type != 'Polygon' or q.area < 0.2:
            continue
        a, b, c, d = q.bounds
        gx, gz = np.meshgrid(np.arange(np.floor(a / CELL), np.ceil(c / CELL)), np.arange(np.floor(b / CELL), np.ceil(d / CELL)))
        bx = shapely.box(gx.ravel() * CELL, gz.ravel() * CELL, gx.ravel() * CELL + CELL, gz.ravel() * CELL + CELL)
        shapely.prepare(q)
        hit = shapely.intersects(q, bx)
        cells += list(shapely.intersection(q, bx[hit]))
    V, T = [], []
    for c in cells:
        for q in getattr(c, 'geoms', [c]):
            if q.geom_type != 'Polygon' or q.area < 0.01:
                continue
            r = np.asarray(shapely.simplify(q, 0.02).exterior.coords)[:-1]
            if len(r) < 3:
                continue
            for t in (shapely.constrained_delaunay_triangles(shapely.Polygon(r)).geoms if len(r) > 3 else [q]):
                p = np.asarray(t.exterior.coords)[:3]
                if abs((p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])) < 0.01:
                    continue
                if (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]) > 0:
                    p = p[::-1]                                     # (facing up)
                T.append(len(V)); V.extend(p)
    if not V:
        return None
    V = np.asarray(V)
    key = np.round((V - (x0, z0)) * 100).astype(int).clip(0, 64000)
    u, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1, 3)
    up, g = rise(u / 100.0 + (x0, z0))
    keep = (up[inv].max(1) > 0.004) & (inv[:, 0] != inv[:, 1]) & (inv[:, 1] != inv[:, 2]) & (inv[:, 0] != inv[:, 2])
    inv = inv[keep]
    used, inv2 = np.unique(inv, return_inverse=True)
    inv = inv2.reshape(-1, 3)
    u, up, g = u[used], up[used], g[used]
    # the edges, each in the square its middle lies in
    lines = []
    for j in i:
        P, tp, e = Q[j]
        mid = (P[:-1] + P[1:]) / 2
        inn = np.all((mid >= (x0, z0)) & (mid < (x0 + C.S, z0 + C.S)), axis=1)
        ed = np.flatnonzero(np.diff(np.r_[0, inn.astype(int), 0])).reshape(-1, 2)
        for a, b in ed:
            q = P[a:b + 1]
            c = q.mean(0)
            inside = lambda R: any(r[0] < c[0] < r[2] and r[1] < c[1] < r[3] for r in R)
            lines.append((0 if inside(OLD) and not inside(NEW) else 1, (e & 1 if a == 0 else 0) | (e & 2 if b == len(P) - 1 else 0), q, tp[a:b + 1]))
    b = [struct.pack('<4H', len(inv), len(u), len(lines), 0)]
    b.append(np.c_[u, np.round(up * 1000).astype(int), np.round((up + g) * 100).astype(int)].astype('<u2').tobytes())
    b.append(inv.astype('<u2').tobytes())
    for kind, e, q, t in lines:
        b.append(struct.pack('<BBH', kind, e, len(q)) + np.c_[np.round((q - (x0, z0)) * 50), np.round(t * 100)].astype('<i2').tobytes())
    z = gzip.compress(b''.join(b), 9, mtime=0)
    open(f'{C.OUT}/quays/{sx}_{sz}.bin', 'wb').write(z)
    return f'{sx}_{sz}', len(z), len(inv), sum(np.hypot(*np.diff(q, axis=0).T).sum() for _, _, q, _ in lines)


def main():
    import street
    W['hard'] = [street.PAVED]
    only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]]
    os.makedirs(f'{C.OUT}/quays', exist_ok=True)
    W['Q'], W['sea'] = shore()
    W['tree'] = shapely.STRtree([shapely.LineString(q[0]) for q in W['Q']])
    shapely.prepare(W['sea'])
    print(len(W['Q']), 'quays', round(sum(np.hypot(*np.diff(q[0], axis=0).T).sum() for q in W['Q']) / 1000, 1), 'km')
    files = {}
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 3))) as ex:
        for r in ex.map(square, only or C.squares(), chunksize=4):
            if r:
                files[r[0]] = r[1:]
    if not only:
        for f in os.listdir(f'{C.OUT}/quays'):
            if f.endswith('.bin') and f[:-4] not in files:
                os.remove(f'{C.OUT}/quays/{f}')
        have = set(files)
    else:
        with open(f'{C.OUT}/quays/list.json') as f:
            have = (set(json.load(f)) - {f'{i}_{j}' for i, j in only}) | set(files)
    json.dump(sorted(have), open(f'{C.OUT}/quays/list.json', 'w'), separators=(',', ':'))
    print(len(files), 'squares', sum(v[0] for v in files.values()) // 1024, 'KB', sum(v[1] for v in files.values()), 'triangles', round(sum(v[2] for v in files.values()) / 1000, 1), 'km')


if __name__ == '__main__':
    main()
