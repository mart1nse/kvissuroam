"""Where the kerbs of Tartu's centre and Karlova stand and how high, measured (22 Dec 2026, Martin: "include in these areas
real life pavement, kerbs, with correct heights etc. do not change any kerbs in the track").

    python -I tools/tartu/kerbs.py /tmp/tt/lid        # two minutes; the folder has the Land Board's low flight of 2024

The Land Board flew Tartu low in the spring of 2024 (geoportaal.maaruum.ee, lidar "madalalend", 1 km sheets 472658 to
474660 as <sheet>_2024_madal.laz): some 50 points a square metre, each to a centimetre or two, with the colour seen from the
aeroplane. Across a street a kerb is a step of 5 to 16 cm in the ground points, and it shows wherever no car stood on it.
1. A station each metre of every street, the ground points beside it by how far out they lie; along each side the step is
   followed (a dynamic programme: the biggest step, not jumping from one metre to the next).
2. The carriageways, as wide as the steps say, made one shape with rounded corners; along its edge, a point a metre, the
   ground measured again square to the edge: the kerb's height, the grass strip behind it, the walk's width by its colour
   (grass is green in the near infrared), and how high the ground lies at the walk's back.
Writes tools/tartu/kerbs.npz (what tools/tartu/walks.py lays the walks by), 0.4 MB, so the walks can be laid again without
the flight's 2.7 GB. Nothing within 45 m of the Toomemägi lap.
"""
import glob
import json
import math
import os
import sys
import time

import numpy as np
import shapely
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frame                                                 # noqa: E402
from frame import DATA, E0, H0, N0, SHEETS                   # noqa: E402  (the game's x = E - E0, z = N0 - N, height over H0)

BOX = frame.KERBS                                            # x and z from, x and z to (Tartu's: the squares 3_5 to 4_8)
NOT = ('Rada', 'Kergliiklustee', 'Muu tee')
LO, D, NB = -13.5, 0.1, 270                                  # the first pass's bins across a street
OUT0, NO = -0.8, 90                                          # the second's, square to the kerb: from 0.8 m inside to 8.2 out
SOME = 6_000_000                                             # points taken at a time


def streets():
    v = json.load(open(os.path.join(DATA, 'vectors.json')))
    R = [q for q in v['roads'] if q['type'] not in NOT and not q.get('e') and len(q['pts']) > 1 and q.get('s') not in (2, 3)
         and any(BOX[0] - 40 < p[0] < BOX[2] + 40 and BOX[1] - 40 < p[1] < BOX[3] + 40 for p in q['pts'])]
    S = []
    for ri, q in enumerate(R):
        s0 = 0.0
        for a, b in zip(q['pts'], q['pts'][1:]):
            l = math.dist(a[:2], b[:2])
            if l < 0.01:
                continue
            ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            t = math.ceil(s0) - s0
            while t < l:
                S.append((a[0] + ux * t, a[1] + uz * t, ux, uz, q['w'] / 2, ri, s0 + t))
                t += 1
            s0 += l
    return v, R, np.array(S)


def points(src, S):
    """The flight's ground points within 13.5 m of a street: x, z, height, near infrared index."""
    import laspy
    T, out = cKDTree(S[:, :2]), []
    for sh in SHEETS:
        for c in laspy.open((glob.glob(os.path.join(src, f'{sh}_{frame.YEAR}_madal.laz')) or sorted(glob.glob(os.path.join(src, f'{sh}_*_madal.laz'))))[-1]).chunk_iterator(4_000_000):
            m = np.asarray(c.classification) == 2
            x, z = np.asarray(c.x)[m] - E0, N0 - np.asarray(c.y)[m]
            k = (x > BOX[0] - 40) & (x < BOX[2] + 40) & (z > BOX[1] - 40) & (z < BOX[3] + 40)
            if not k.any():
                continue
            r, n = np.asarray(c.red)[m][k].astype(np.float32), np.asarray(c.nir)[m][k].astype(np.float32)
            d, i = T.query(np.c_[x[k], z[k]], distance_upper_bound=13.5, workers=-1)
            g = np.isfinite(d)
            out.append(np.c_[x[k][g], z[k][g], np.asarray(c.z)[m][k][g] - H0, ((n - r) / np.maximum(1, n + r))[g], i[g]].astype(np.float32))     # (0.5 mm at 5 km)
        print(sh, sum(len(o) for o in out), flush=True)
    return np.concatenate(out)


def runs(i):
    c = np.r_[0, np.flatnonzero(np.diff(i)) + 1, len(i)]
    return list(zip(c, c[1:]))


def boxsum(a, lo, hi):
    """For every edge between two bins the sum of the bins from lo to hi of it."""
    c = np.concatenate([np.zeros((len(a), 1)), np.cumsum(a, 1, dtype=np.float64)], 1)
    e = np.arange(a.shape[1] + 1)
    return c[:, np.clip(e + hi, 0, a.shape[1])] - c[:, np.clip(e + lo, 0, a.shape[1])]


def follow(S, P):
    """The step along each side of each street: metres from its middle, the step (m), by station."""
    n, cut = len(S), runs(S[:, 5])

    def across(k):                                           # (a city's points a part at a time)
        p = np.asarray(P[k:k + SOME])
        i = p[:, 4].astype(int)
        dx, dz = p[:, 0] - S[i, 0], p[:, 1] - S[i, 1]
        return p, i, -dx * S[i, 3] + dz * S[i, 2], dx * S[i, 2] + dz * S[i, 3]
    im, hm = [], []
    for k in range(0, len(P), SOME):
        p, i, o, al = across(k)
        mid = np.abs(o) < 1.3
        im.append(i[mid].astype(np.int32))
        hm.append(p[mid, 2])
    im, hm = np.concatenate(im), np.concatenate(hm)
    order = np.argsort(im, kind='stable')
    im, hm = im[order], hm[order]
    st = np.searchsorted(im, np.arange(n + 1))
    c = np.array([np.median(hm[a:b]) if b - a > 4 else np.nan for a, b in zip(st, st[1:])])
    slope = np.zeros(n)
    for a, b in cut:
        q, ok = c[a:b], np.isfinite(c[a:b])
        if ok.sum() < 2:
            c[a:b] = np.nan
            continue
        c[a:b] = gaussian_filter1d(median_filter(np.interp(np.arange(b - a), np.flatnonzero(ok), q[ok]), 5, mode='nearest'), 1.5, mode='nearest')
        if b - a > 2:
            slope[a:b] = np.gradient(c[a:b])
    N, H = np.zeros((n, NB)), np.zeros((n, NB))
    for k in range(0, len(P), SOME):
        p, i, o, al = across(k)
        h = p[:, 2] - (c[i] + slope[i] * np.clip(al, -1, 1))
        ok = np.isfinite(h) & (np.abs(h) < 1.2)
        key = i[ok] * NB + np.clip(((o[ok] - LO) / D).astype(int), 0, NB - 1)
        N += np.bincount(key, None, n * NB).reshape(n, NB)
        H += np.bincount(key, h[ok], n * NB).reshape(n, NB)
    N, H = N.astype(np.float32), H.astype(np.float32)

    def along(a, k):
        r = np.empty_like(a)
        for p, q in cut:
            m = min(k, q - p)
            r[p:q] = uniform_filter1d(a[p:q], m, axis=0, mode='constant') * m
        return r
    N, H = along(N, 7), along(H, 7)
    K = np.arange(-16, 31)                                   # the step looked for 1.6 m inside to 3 m outside the map's own edge
    pen = 0.03 * np.minimum(np.abs(K[:, None] - K[None]), 8)
    res = {}
    for side in (-1, 1):
        ins, out = ((-4, -1), (1, 4)) if side > 0 else ((1, 4), (-4, -1))
        ni, no = boxsum(N, *ins), boxsum(N, *out)
        step = boxsum(H, *out) / np.maximum(no, 1) - boxsum(H, *ins) / np.maximum(ni, 1)
        step[(ni < 14) | (no < 14)] = np.nan
        e0 = np.round((side * S[:, 4] - LO) / D).astype(int)
        s = np.nan_to_num(np.take_along_axis(step, np.clip(e0[:, None] + side * K[None], 0, NB), 1))
        val = np.clip(s, 0, 0.16) - 0.35 * np.clip(s - 0.2, 0, 1) - 0.0045 * np.abs(K) * D - 0.012 * np.clip(K * D - 0.6, 0, 9)      # (the innermost of two like steps; a wall is no kerb)
        off = np.zeros(n)
        for p, q in cut:
            cost, back = val[p].copy(), np.zeros((q - p, len(K)), np.int16)
            for k in range(1, q - p):
                t = cost[None] - pen
                j = t.argmax(1)
                back[k], cost = j, t[np.arange(len(K)), j] + val[p + k]
            j = int(cost.argmax())
            for k in range(q - p - 1, -1, -1):
                off[p + k] = K[j] * D
                j = back[k, j]
        res[side] = (S[:, 4] + off, step[np.arange(n), np.clip(e0 + np.round(side * off / D).astype(int), 0, NB)])
    return res, c


def smooth_edges(S, res, poly):
    """The followed step made a line: true where it was seen, carried on past what hid it, the map's own width where there is
    none at all. poly: each station inside another street (a junction) knows nothing of its own."""
    out = {}
    for side in (-1, 1):
        e, st = res[side]
        r = e.copy()
        seen = np.nan_to_num(st) > 0.04
        for a, b in runs(S[:, 5]):
            ok = seen[a:b] & ~poly[side][a:b]
            ok &= uniform_filter1d(ok.astype(float), min(9, b - a)) > 0.5
            x = np.arange(b - a)
            if ok.sum() < max(6, 0.12 * (b - a)):
                r[a:b] = S[a:b, 4]
                seen[a:b] = False
                continue
            q = np.interp(x, x[ok], e[a:b][ok])
            r[a:b] = gaussian_filter1d(median_filter(q, 9, mode='nearest'), 2.0, mode='nearest')
        out[side] = r
    return out


def carriageway(S, edge, R):
    """All carriageways as one shape, its corners rounded where streets meet."""
    n = np.c_[-S[:, 3], S[:, 2]]
    shapes = []
    for a, b in runs(S[:, 5]):
        q = R[int(S[a, 5])]
        p0, p1 = np.array(q['pts'][0][:2]), np.array(q['pts'][-1][:2])
        c = np.r_[p0[None], S[a:b, :2], p1[None]]
        k = np.r_[a, np.arange(a, b), b - 1]
        l, r = c - n[k] * edge[-1][k, None], c + n[k] * edge[1][k, None]
        g = unary_union([Polygon([l[j], l[j + 1], r[j + 1], r[j]]).buffer(0.01, join_style=2) for j in range(len(c) - 1) if np.hypot(*(c[j + 1] - c[j])) > 0.01] or [Point(*p0).buffer(0.1)])
        shapes.append(g)
    C = unary_union(shapes)
    ends = {}
    lines = [LineString([p[:2] for p in R[int(S[a, 5])]['pts']]) for a, b in runs(S[:, 5])]
    for g in lines:
        for p in (g.coords[0], g.coords[-1]):
            ends[(round(p[0], 1), round(p[1], 1))] = ends.get((round(p[0], 1), round(p[1], 1)), 0) + 1
    tree, T, fill = STRtree(lines), STRtree(shapes), []
    for p, m in ends.items():
        if m < 2 and len(tree.query(Point(p), predicate='dwithin', distance=0.3)) < 2:
            continue
        q = T.query(Point(p).buffer(1))
        if len(q) > 1:
            g = unary_union([shapes[k] for k in q]).intersection(box(p[0] - 30, p[1] - 30, p[0] + 30, p[1] + 30))
            fill.append(g.buffer(4.5, quad_segs=6).buffer(-4.5, quad_segs=6).intersection(Point(p).buffer(15)))
    return unary_union([C] + fill).buffer(0.6, join_style=2).buffer(-0.6, join_style=2).simplify(0.03)


def ring_points(C):
    """Its edge, a point a metre: x, z, the way out, which ring."""
    out = []
    for g in (C.geoms if hasattr(C, 'geoms') else [C]):
        g = orient(g)
        for r in [g.exterior] + list(g.interiors):
            r = np.array(r.coords)
            al = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]
            m = int(round(al[-1]))
            if m < 12:
                continue
            u = np.arange(m) * al[-1] / m
            q = np.c_[np.interp(u, al, r[:, 0]), np.interp(u, al, r[:, 1])]
            t = np.roll(q, -2, 0) - np.roll(q, 2, 0)
            t /= np.maximum(1e-6, np.hypot(*t.T))[:, None]
            o = np.c_[-t[:, 1], t[:, 0]]
            if shapely.contains_xy(C, *(q + o * 0.4).T).mean() > 0.5:
                o = -o
            out.append(np.c_[q, o, np.full(m, len(out))])
    return np.concatenate(out)


def around(a, ring, k):
    """The sum over k points along each ring, round its seam."""
    r = np.empty_like(a)
    for p, q in runs(ring):
        m = min(k, q - p)
        r[p:q] = uniform_filter1d(a[p:q], m, axis=0, mode='wrap') * m
    return r


def measure(Q, P):
    """Square to the edge: heights over the gutter and greenness in 10 cm bins, by point (a city's points a part at a time)."""
    n, tree = len(Q), cKDTree(Q[:, :2])
    parts = range(0, len(P), SOME)

    def near(k):
        p = P[k:k + SOME]
        d, i = tree.query(p[:, :2], distance_upper_bound=8.4, workers=-1)
        g = np.isfinite(d)
        i, p = i[g], np.asarray(p[g])
        dx, dz = p[:, 0] - Q[i, 0], p[:, 1] - Q[i, 1]
        return i, p, dx * Q[i, 2] + dz * Q[i, 3], dx * Q[i, 3] - dz * Q[i, 2]
    # the gutter's own height along the ring
    s, c = np.zeros(n), np.zeros(n)
    for k in parts:
        i, p, o, al = near(k)
        m = (o > -0.6) & (o < -0.12)
        s += np.bincount(i[m], p[m, 2], n)
        c += np.bincount(i[m], None, n)
    s, c = around(s, Q[:, 4], 3), around(c, Q[:, 4], 3)
    gut = np.where(c > 5, s / np.maximum(c, 1), np.nan)
    for a, b in runs(Q[:, 4]):
        ok = np.isfinite(gut[a:b])
        if ok.sum() < 5:
            gut[a:b] = np.nan
            continue
        x = np.arange(b - a)
        gut[a:b] = gaussian_filter1d(median_filter(np.interp(x, x[ok], gut[a:b][ok], period=b - a), 5, mode='wrap'), 1.2, mode='wrap')
    # the ground's way along the ring: a point's height set to its own place between two of the ring's
    slope = np.concatenate([(np.roll(gut[a:b], -1) - np.roll(gut[a:b], 1)) / 2 for a, b in runs(Q[:, 4])])
    way = np.concatenate([np.sum((np.roll(Q[a:b, :2], -1, 0) - np.roll(Q[a:b, :2], 1, 0)) * np.c_[Q[a:b, 3], -Q[a:b, 2]], 1) for a, b in runs(Q[:, 4])])
    N, H, V = (np.zeros((n, NO)) for _ in range(3))
    for k in parts:
        i, p, o, al = near(k)
        h = p[:, 2] - gut[i] - slope[i] * np.sign(way[i]) * np.clip(al, -0.6, 0.6)
        ok = np.isfinite(h) & (h > -0.5) & (h < 1.0) & (o >= OUT0) & (o < OUT0 + NO * D)
        key = i[ok] * NO + np.clip(((o[ok] - OUT0) / D).astype(int), 0, NO - 1)
        for A, w in ((N, None), (H, h[ok]), (V, np.clip(p[ok, 3], -0.3, 0.6))):
            A += np.bincount(key, w, n * NO).reshape(n, NO)
    return (gut, *(a.astype(np.float32) for a in (N, H, V)))


def behind(N, H, Ng, V):
    """What lies behind the kerb by what was measured there: how wide the grass strip is, how wide the hard ground after it (0
    where there is none), how high the ground at its back stands over the gutter."""
    f = int(round(-OUT0 / D))                                # (the bin at the edge)
    N, H, Ng, V = (a[:, f:] for a in (N, H, Ng, V))
    h = np.where(N > 5, H / np.maximum(N, 1), np.nan)
    known, green = Ng > 5, V / np.maximum(Ng, 1)
    hard = np.where(known, green < 0.045, 0.5).astype(np.float32)
    m = hard.shape[1]
    ahead = lambda a, k: boxsum(a, 0, k)[:, :m] / k
    go = ahead(hard, 6) >= 0.8
    go[:, :1] = False
    go[:, 52:] = False                                       # (hard ground past 5 m is no walk of this street)
    s = np.where(go.any(1), go.argmax(1), 0)
    a = np.arange(m)[None]
    up = np.abs(np.nan_to_num(np.concatenate([h[:, 3:], np.full((len(h), 3), np.nan)], 1) - h)) > 0.22      # (a wall, a stair)
    stop = ((ahead(hard, 4) < 0.4) | up | (~known & (ahead(known.astype(np.float32), 5) < 0.3))) & (a > s[:, None] + 2)
    stop[:, m - 3:] = True
    e = stop.argmax(1)
    width = np.where(go.any(1), (e - s) * D, 0.0)
    verge = np.where(go.any(1), np.where(s * D <= 0.45, 0.0, s * D), 0.0)
    b = np.where(go.any(1), np.clip(e - 2, 0, m - 1), 12)
    r = np.arange(len(h))
    back = np.nanmedian(np.stack([h[r, np.clip(b + k, 0, m - 1)] for k in (-2, -1, 0, 1)]), 0)
    return verge, width, back


def delta(v, ring):
    """Centimetres from the ring's point before."""
    q = np.round(v * 100).astype(np.int64)
    d = np.diff(q, prepend=q[:1])
    d[[a for a, _ in runs(ring)]] = 0
    return d.astype(np.int16)


def main():
    src = sys.argv[1]
    t0 = time.time()
    v, R, S = streets()
    cache = os.path.join(src, 'ground.npy')
    P = np.load(cache, mmap_mode='r') if os.path.exists(cache) else points(src, S)
    if not os.path.exists(cache):
        np.save(cache, P)
    print('ground points', len(P), round(time.time() - t0), 's', flush=True)
    res, c = follow(S, P)
    # a station whose edge lies in another street's carriageway knows nothing of a kerb of its own
    n = np.c_[-S[:, 3], S[:, 2]]
    body = [LineString([p[:2] for p in q['pts']]).buffer(q['w'] / 2 + 0.8, cap_style=2) for q in R]
    T, poly = STRtree(body), {}
    for side in (-1, 1):
        q = S[:, :2] + side * n * S[:, 4, None]
        a, b = T.query(shapely.points(q), predicate='intersects')
        poly[side] = np.zeros(len(S), bool)
        poly[side][a[b != S[a, 5]]] = True
    edge = smooth_edges(S, res, poly)
    C = carriageway(S, edge, R)
    Q = ring_points(C)
    d = cKDTree(frame.lap()).query(Q[:, :2])[0]
    own = (d > 48) & (Q[:, 0] > BOX[0] + 4) & (Q[:, 0] < BOX[2] - 4) & (Q[:, 1] > BOX[1] + 4) & (Q[:, 1] < BOX[3] - 4)
    print('edge', len(Q), 'm, ours', own.sum(), round(time.time() - t0), 's', flush=True)
    gut, N, H, V = measure(Q, P)
    near = lambda a, k: around(a, Q[:, 4], k)
    bins = lambda a, lo, hi: a[:, int(round((lo - OUT0) / D)):int(round((hi - OUT0) / D))].sum(1)
    n3, h3 = near(N, 3), near(H, 3)
    lo, hi = bins(h3, -0.5, -0.1) / np.maximum(1, bins(n3, -0.5, -0.1)), bins(h3, 0.1, 0.45) / np.maximum(1, bins(n3, 0.1, 0.45))
    kerb = np.where((bins(n3, -0.5, -0.1) > 7) & (bins(n3, 0.1, 0.45) > 7), hi - lo, np.nan)
    verge, width, back = behind(near(N, 9), near(H, 9), near(N, 13), near(V, 13))
    np.savez_compressed(frame.KERB_FILE, ring=Q[:, 4].astype(np.int16), own=own, x=delta(Q[:, 0], Q[:, 4]), z=delta(Q[:, 1], Q[:, 4]), first=np.array([np.round(Q[a, :2] * 100) for a, _ in runs(Q[:, 4])], np.int32),
                        way=np.round(np.arctan2(Q[:, 3], Q[:, 2]) * 40).astype(np.int8), kerb=np.clip(np.nan_to_num(np.round(kerb * 200), nan=-99), -99, 99).astype(np.int8),
                        verge=np.round(verge * 10).astype(np.int8), width=np.round(width * 10).astype(np.int8), back=np.clip(np.nan_to_num(np.round(back * 100), nan=-99), -99, 99).astype(np.int8))
    print('kerbs.npz', os.path.getsize(frame.KERB_FILE) // 1024, 'KB; kerb seen on', round(float((kerb[own] > 0.045).mean()), 2), 'of', own.sum(), 'm,', round(time.time() - t0), 's')


if __name__ == '__main__':
    main()
