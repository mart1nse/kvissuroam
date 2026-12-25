#!/usr/bin/env python3
"""The lids over the tunnels' trenches lie as the streets round them do (Martin, 25 Dec 2026, asked whether Tartu's and Tallinn's lips should be smoothed too: "yep i think so").

    python3 tools/bake/lids.py city=<folder of public/data> [look]        (first of all in tools/bake/bridges.sh; a second run moves next to nothing)

In Tartu, Tallinn and Pärnu a tunnel is a trench in the ground with a lid over it (k 0 in the decks: nine heights across at every station), and the street above goes over the lid.
The lids' heights were read off the ground round them one by one: a hand's breadth over or under the street here and there, down in the trench at a mouth, and
at Iru up to 8 m high, where the laser had the bridge over the highway. Here all lids that touch are laid anew as one: the surface that bends least between the streets
round them (4 m of each, so it meets them at their slope too), held loosely to what it was, and to nothing of it that stands out.
A trench's slope that begins right at a lid's edge took the street beside it along, down by up to 40 cm before the lid: such a node is raised to the lid, where the
tunnel's own road keeps 0.7 m to each side. And in WHOLE every bridge and lid says `wh: 1`: a wheel stands on it as it is drawn (onWhole in src/world/data.js), where each piece of it reached a fifth of
its length into the next at its own end's height, a lip of up to 40 cm on a slope. None of it by a timed lap (KEEP in bridge_ends.py): those bridges are as the laps were driven.
"""
import json
import math
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import shapely
from scipy import ndimage

import bridge_ends as B

WHOLE = ('', 'tln')
STEP = 1.0                                                # m: the grid a surface is worked out on
RIM = 4.4                                                 # m beyond a lid's edge: how far out the street says how it goes on


def plain(d, q):
    """What a lid is without what stands out of it (or lies down in the trench): a height a station, a fall across; which of its heights are near that."""
    H, c = np.asarray([p[2:] for p in d['pts']], float), np.asarray([p[:2] for p in d['pts']], float)
    n, m = H.shape
    flat, k = np.median(H, axis=1), max(1, int(round(15 / max(np.median(np.hypot(*np.diff(c, axis=0).T)), 0.1))))
    level = np.array([np.median(flat[max(0, i - k):i + k + 1]) for i in range(n)])
    good = np.abs(H - level[:, None]) < 0.9 + 0.06 * d['hw']
    a = np.linspace(d['hw'], -d['hw'], m)
    fall = np.array([np.polyfit(a[g], h[g], 1)[0] if g.sum() > 4 else 0 for g, h in zip(good, H)])
    q.level, q.fall, q.good, q.old = level, np.clip(fall, -0.08, 0.08), good, q.Y
    return q


def about(q, X, Z):
    """The plain height of a lid at points in and round it."""
    p = shapely.points(X, Z)
    u = shapely.line_locate_point(q.line, p)
    i = np.clip(np.searchsorted(q.at, u) - 1, 0, len(q.at) - 2)
    c = shapely.get_coordinates(shapely.line_interpolate_point(q.line, u)).reshape(np.shape(X) + (2,))
    lat = (X - c[..., 0]) * -q.t[i][..., 1] + (Z - c[..., 1]) * q.t[i][..., 0]
    return np.interp(u, q.at, q.level) + np.interp(u, q.at, q.fall) * np.clip(lat, -q.d['hw'] - RIM, q.d['hw'] + RIM)


def lay(G, C, tops):
    """The heights of a group of lids that touch, anew: one surface for all of them, that bends least between the streets round them."""
    U = shapely.union_all([q.shape for q in G])
    x0, z0, x1, z1 = U.buffer(RIM + STEP).bounds
    X, Z = np.meshgrid(np.arange(math.floor(x0), x1 + STEP, STEP), np.arange(math.floor(z0), z1 + STEP, STEP))
    inn, use = shapely.contains_xy(U.buffer(0.3), X, Z), shapely.contains_xy(U.buffer(RIM), X, Z)
    y, near = np.full(X.shape, np.nan), np.full(X.shape, np.inf)
    old, held = np.full(X.shape, np.nan), np.zeros(X.shape, bool)
    for q in G:                                           # (the plain height by the nearest of them)
        e = shapely.distance(q.line, shapely.points(X[use], Z[use])) / q.d['hw']
        w = np.zeros(X.shape, bool)
        w[use] = e < near[use]
        near[w] = e[w[use]]
        y[w] = about(q, X[w], Z[w])
        w &= inn
        old[w] = q.top(X[w], Z[w])
    held = inn & (np.abs(old - y) < 0.5)
    road = shapely.union_all([C.L[k].intersection(U.buffer(9)).buffer(C.w[k] / 2 + 0.3) for k in C.rt.query(U.buffer(9))])
    rim = use & ~shapely.contains_xy(U.buffer(0.25), X, Z)
    out = np.full(X.shape, np.nan)
    for i, j in zip(*np.nonzero(rim)):
        out[i, j] = tops(X[i, j], Z[i, j], y[i, j])
    ok = rim & (np.abs(out - y) < 0.6)
    if not ok.any():
        return 0.0
    street = shapely.contains_xy(road, X, Z)
    num = np.full(X.shape, -1)
    num[use] = np.arange(use.sum())
    R, K, V, n = [], [], [], 0

    def rows(cols, vals):
        nonlocal n
        full = np.all([c >= 0 for c in cols], axis=0)
        r = np.arange(n, n + full.sum())
        for c, v in zip(cols, vals):
            R.append(r), K.append(c[full]), V.append(np.full(len(r), v))
        n += len(r)
    rows([num[:, :-2], num[:, 1:-1], num[:, 2:]], (1, -2, 1))
    rows([num[:-2], num[1:-1], num[2:]], (1, -2, 1))
    rows([num[:-1, :-1], num[1:, :-1], num[:-1, 1:], num[1:, 1:]], (1.4, -1.4, -1.4, 1.4))
    A = sp.csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(K))), (n, int(use.sum())))
    W, t = np.full(X.shape, 1e-7), y.copy()
    W[held], t[held] = 1e-5, old[held]
    W[ok], t[ok] = np.where(street[ok], 0.3, 1e-3), out[ok]
    h, w0, t = y[use], W[use], t[use]
    B2 = (A.T @ A).tocsc()
    for _ in range(6):
        w = w0 / (1 + ((h - t) / 0.12) ** 2)
        h = spl.spsolve(B2 + sp.diags(w, format='csc'), w * t)
    F = np.full(X.shape, np.nan)
    F[use] = np.clip(h, np.min(out[ok]) - 0.25, np.max(out[ok]) + 0.25)
    far = 0.0
    for q in G:
        m = q.Y.shape[1]
        a = np.linspace(q.d['hw'], -q.d['hw'], m)
        c, s = q.P[:, :2], np.gradient(q.P[:, :2], axis=0)
        s /= np.maximum(np.hypot(*s.T), 1e-9)[:, None]
        px, pz = c[:, :1] - s[:, 1:] * a, c[:, 1:] + s[:, :1] * a
        u, v = (px - X[0, 0]) / STEP, (pz - Z[0, 0]) / STEP
        i, j = np.clip(v.astype(int), 0, X.shape[0] - 2), np.clip(u.astype(int), 0, X.shape[1] - 2)
        u, v = u - j, v - i
        H = (F[i, j] * (1 - u) + F[i, j + 1] * u) * (1 - v) + (F[i + 1, j] * (1 - u) + F[i + 1, j + 1] * u) * v
        H = np.where(np.isfinite(H), H, q.Y)
        far = max(far, float(np.abs(H - q.Y).max()))
        q.Y = np.round(H, 2)
        q.d['pts'] = [[*p[:2], *map(float, r)] for p, r in zip(q.d['pts'], q.Y)]
    return far


def corner(x, z):
    """The lowest corner of the cell of the ground a point is in."""
    x, z = np.floor(x / 2) * 2, np.floor(z / 2) * 2
    return min(B.height(x + a, z + b) for a in (0, 2) for b in (0, 2))


def cover(C, G):
    """No street beside a lid leans on the trench under it. How many nodes were raised."""
    n, T = 0, shapely.STRtree([q.shape for q in B.LIDS])
    for q in G:
        P = B.Patch(*q.shape.buffer(2.9).bounds)
        y = q.top(P.X, P.Z)
        low = shapely.contains_xy(q.shape, P.X, P.Z) & (P.h < y - 0.04)
        if not low.any():
            continue
        near = q.shape.buffer(4)
        lids = shapely.union_all([B.LIDS[k].shape for k in T.query(near)])
        road = shapely.union_all([C.L[k].intersection(near).buffer(C.w[k] / 2 + 0.5) for k in C.rt.query(near)])
        way = shapely.union_all([C.under[k][0].intersection(near).buffer(C.under[k][1] / 2 + 0.7) for k in C.ut.query(near) if C.dug[k]])
        cell = low[:-1, :-1] | low[1:, :-1] | low[:-1, 1:] | low[1:, 1:]
        for i, j in zip(*np.nonzero(cell)):
            if shapely.box(P.X[i, j], P.Z[i, j], P.X[i, j] + 2, P.Z[i, j] + 2).difference(lids).intersection(road).area < 0.05:
                continue
            for a, b in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)):
                if low[a, b] and (P.h[a, b] > y[a, b] - 0.5 or not shapely.intersects_xy(way, P.X[a, b], P.Z[a, b])):
                    P.h[a, b], n = y[a, b], n + (P.h[a, b] != y[a, b])
        P.put(False)
    return n


def sides(C):
    """A tunnel's open ramp has walls: where the trench's slope reached out into the lanes of a street beside it, the ground there is raised to that street, the ramp's own road kept 0.7 m clear. How many nodes."""
    ways = [k for k in range(len(C.under)) if C.dug[k] and not C.keep.intersects(C.under[k][0])]
    up = {}
    for k in ways:
        l, w = C.under[k]
        P = B.Patch(*l.buffer(w / 2 + 6).bounds)
        X, Z = P.X.ravel(), P.Z.ravel()
        at = shapely.points(X, Z)
        near = (shapely.distance(l, at) < w / 2 + 6) & ~shapely.intersects(C.keep, at)
        y = np.full(X.shape, -np.inf)
        for i in C.rt.query(l.buffer(w / 2 + 12)):
            if C.R[i].get('e', 0) or C.w[i] < 4:
                continue
            on = near & (shapely.distance(C.L[i], at) < C.w[i] / 2 + 0.3)
            u = shapely.line_locate_point(C.L[i], at[on])
            c = shapely.get_coordinates(shapely.line_interpolate_point(C.L[i], u))
            if on.any():                                  # (a wide street falls to its sides by itself)
                h = B.heights(c[:, 0], c[:, 1])
                y[on] = np.fmax(y[on], np.where(P.h.ravel()[on] < h - 0.4 - 0.05 * np.hypot(X[on] - c[:, 0], Z[on] - c[:, 1]), h, -np.inf))
        on = np.isfinite(y)
        for j in C.ut.query(l.buffer(w / 2 + 8)):
            if C.dug[j]:
                on &= shapely.distance(C.under[j][0], at) > C.under[j][1] / 2 + 0.7
        for a, b, h in zip(X[on], Z[on], y[on]):
            up[a, b] = max(h, up.get((a, b), -np.inf))
    if up:
        A = np.array(list(up))
        for a, b in {(int(a) // 200, int(b) // 200) for a, b in A}:
            P = B.Patch(a * 200, b * 200, a * 200 + 200, b * 200 + 200)
            for (x, z), h in up.items():
                if int(x) // 200 == a and int(z) // 200 == b:
                    i, j = round((z - P.Z[0, 0]) / 2), round((x - P.X[0, 0]) / 2)
                    P.h[i, j] = max(P.h[i, j], h)
            P.put(False)
    return len(up)


def bare(C, n):
    """A tunnel under a street that never got its lid: the street went down into the trench and up again (Tondi, 2.7 m deep under both carriageways). One flat lid over
    all the streets it goes under there, wide enough to lie on whole ground, n heights across."""
    made, tips = [], shapely.STRtree([shapely.Point(l.coords[f]) for l in C.L for f in (0, -1)])
    A = shapely.union_all([d.shape for d in C.D])
    dug = shapely.MultiLineString([l for (l, _), k in zip(C.under, C.dug) if k])
    for l in B.parts(shapely.line_merge(shapely.MultiLineString([l for (l, w), k in zip(C.under, C.dug) if k or w < 5 and l.distance(dug) < 0.1]))):
        if C.keep.intersects(l) or l.distance(dug) > 0.1:
            continue
        span = []
        for i in C.rt.query(l, 'dwithin', 0.5):
            if C.w[i] < 4 or C.R[i].get('e', 0):
                continue
            (a, _), (b, _) = (B.onward(C.L, C.w, tips, i, f) for f in (0, 1))
            g = shapely.LineString(np.r_[a[::-1], np.asarray(C.L[i].coords), b])
            p = C.L[i].intersection(l.buffer(0.5)).centroid
            u = g.project(p)
            if A.distance(p) < 1 or not 18 < u < g.length - 18:
                continue
            o = np.arange(-18, 19)
            q = shapely.get_coordinates(shapely.line_interpolate_point(g, u + o))
            y = B.heights(*q.T)
            fall = y[0] + (y[-1] - y[0]) * (o + 18) / 36 - y
            m, c = [l.project(shapely.Point(v)) for x in B.parts(l.intersection(g.buffer(C.w[i] / 2 + 0.6, cap_style='flat'))) if x.distance(p) < 2 for v in (x.coords[0], x.coords[-1])], q[-1] - q[0]
            d = np.subtract(l.interpolate(l.project(p) + 1).coords[0], l.interpolate(max(0, l.project(p) - 1)).coords[0])
            if fall[16:21].max() > 1.5 and m and abs(c @ d) < 0.6 * np.hypot(*c) * np.hypot(*d):
                span.append((min(m), max(m), min(15, np.abs(o[fall > 0.3]).max() + 1)))
        if span:
            u0, u1, hw = min(s[0] for s in span), max(s[1] for s in span), float(max(s[2] for s in span))
            a, b = (np.array(l.interpolate(u).coords[0]) for u in (u0, u1))
            t = (b - a) / np.hypot(*(b - a))
            side = np.linspace(hw, -hw, n)
            pts = []
            for c in np.linspace(a, b, max(2, int(math.ceil((u1 - u0) / 2)) + 1)):
                y = [B.height(c[0] - t[1] * s, c[1] + t[0] * s) for s in (hw + 1, -hw - 1)]
                pts.append([round(float(c[0]), 2), round(float(c[1]), 2), *(round(float(y[1] + (y[0] - y[1]) * (s + hw) / (2 * hw)), 2) for s in side)])
            made.append({'k': 0, 'hw': hw, 'pts': pts})
            print(f'   a lid of {u1 - u0:.0f} by {2 * hw:.0f} m over a tunnel that had none at ({(a[0] + b[0]) / 2:.0f},{(a[1] + b[1]) / 2:.0f})')
    return made


def join(lids):
    """Two lids over one tunnel, about as high, with a slit of up to 4.5 m between them: the first goes on to the second."""
    n, top = 0, {id(d): float(np.median([p[2:] for p in d['pts']])) for d in lids}
    for a in lids:
        for e in (0, -1):
            p = a['pts'][e]
            m, q = min(((math.dist(p[:2], b['pts'][k][:2]), b['pts'][k]) for b in lids if b is not a and abs(top[id(a)] - top[id(b)]) < 1 for k in (0, -1)), key=lambda t: t[0], default=(9, None))
            o = a['pts'][1 if e == 0 else -2]
            if 0.3 < m < 4.5 and (q[0] - p[0]) * (p[0] - o[0]) + (q[1] - p[1]) * (p[1] - o[1]) > 0.7 * m * math.dist(p[:2], o[:2]) and len(q) == len(p):
                a['pts'].insert(0 if e == 0 else len(a['pts']), list(q))
                n += 1
    return n


def holes(C, lids):
    """A lane of a street over a trench that no lid holds: the trench is wider there than its lid, or the lid ends before the street does. Each gets a lid of its own."""
    made, D = [], [B.Deck(d) for d in lids]
    T = shapely.STRtree([q.shape for q in C.D])
    for d, q in zip(lids, D):
        A = q.shape.buffer(8)
        ks = [k for k in C.rt.query(A) if C.w[k] >= 4]
        if not ks:
            continue
        x0, z0, x1, z1 = A.bounds
        X, Z = np.meshgrid(np.arange(math.floor(x0), x1, 0.5), np.arange(math.floor(z0), z1, 0.5))
        road = shapely.union_all([C.L[k].buffer(C.w[k] / 2, cap_style='flat') for k in ks]).buffer(3).buffer(-3)      # (the strip between two carriageways too)
        on = shapely.contains_xy(road, X, Z) & shapely.contains_xy(A, X, Z) & ~shapely.contains_xy(q.shape, X, Z)
        for j in T.query(A):
            on &= ~shapely.contains_xy(C.D[j].shape.buffer(0.05), X, Z)
        for m in made:
            on &= ~shapely.contains_xy(m[1], X, Z)
        if not on.any():
            continue
        y, g = np.full(X.shape, np.nan), B.heights(X, Z)
        y[on] = q.top(X[on], Z[on])
        deep = y - g
        lab, n = ndimage.label(on & (deep > 0.5) & (deep < 12))
        for i in range(1, n + 1):
            w = lab == i
            p = shapely.box(X[w].min(), Z[w].min(), X[w].max(), Z[w].max())
            near = shapely.distance(p, shapely.points(X[on], Z[on])) < 6
            ring = deep[on][near & ~w[on]]
            if w.sum() < 4 or deep[w].max() < (2.4 if w.sum() < 8 else 1.8) or not len(ring) or abs(np.median(ring)) > 0.7:
                continue                                  # (a scratch at the edge; or a street that lies down there itself)
            m = shapely.Point(X[w].mean(), Z[w].mean())
            k = min(ks, key=lambda k: C.L[k].distance(m) - C.w[k] / 2)
            t = q.t[int(np.argmin(np.hypot(q.P[:, 0] - m.x, q.P[:, 1] - m.y)))]
            t = np.asarray(t) / np.hypot(*t)
            u = C.L[k].project(m)
            r = np.subtract(C.L[k].interpolate(u + 2).coords[0], C.L[k].interpolate(max(0, u - 2)).coords[0])
            if abs(r @ t) > 0.85 * np.hypot(*r):
                continue                                  # (a lane that runs beside the tunnel's open ramp: `sides`)
            room = []
            for r0, r1 in ((0, 6), (6, 16)):              # the room the tunnel's street has: here, and before and after
                P = p.buffer(r1).difference(p.buffer(r0)) if r0 else p.buffer(r1)
                way = [shapely.segmentize(C.under[k][0].intersection(P), 1.0) for k in C.ut.query(P) if C.dug[k]]
                low = shapely.get_coordinates(shapely.GeometryCollection(way))
                room.append((q.top(low[:, 0], low[:, 1]) - B.heights(low[:, 0], low[:, 1])).min() if len(low) else 9)
            if max(room) < 2.2:
                continue                                  # (it comes up there; earth that lies on it there alone goes with `under_open`)
            # (a plate along the lid's own way, 0.6 m over the lid and the street beside it)
            u, a = X[w] * t[0] + Z[w] * t[1], -X[w] * t[1] + Z[w] * t[0]
            u0, u1, a0, a1 = u.min() - 0.6, u.max() + 0.6, a.min() - 0.6, a.max() + 0.6
            m, hw = (a0 + a1) / 2, round((a1 - a0) / 2, 2)
            pts, k = [], max(2, int(math.ceil((u1 - u0) / 2)) + 1)
            for s in np.linspace(u0, u1, k):
                b = m + np.linspace(hw, -hw, len(d['pts'][0]) - 2)
                h = q.top(s * t[0] - b * t[1], s * t[1] + b * t[0])
                pts.append([round(float(s * t[0] - m * t[1]), 2), round(float(s * t[1] + m * t[0]), 2), *(round(float(v), 2) for v in h)])
            made.append(({'k': 0, 'hw': hw, 'pts': pts}, B.Deck({'k': 0, 'hw': hw, 'pts': pts}).shape))
            print(f'   a lid of {u1 - u0:.0f} by {2 * hw:.0f} m over a hole {deep[w].max():.1f} m deep at ({X[w].mean():.0f},{Z[w].mean():.0f})')
    return [m[0] for m in made]


def main():
    look, f = 'look' in sys.argv, f'{B.DIR[0]}/vectors.json'
    v = json.load(open(f))
    if all(d['k'] for d in v['decks']) and B.CITY not in WHOLE:
        return print(f'{B.CITY}: no lids')
    keep = shapely.union_all(B.KEEP.get(B.CITY, lambda: [])()).buffer(0.1)
    C = B.City(True)
    B.LIDS[:] = [B.Deck(d) for d in v['decks'] if not d['k']]

    def street(d):
        """Not by a lap, and a street over it: a slab over a tunnel's mouth, with the path alone, lies as it lay."""
        q = B.Deck(d).shape
        return not keep.intersects(q) and sum(C.L[k].intersection(q).length for k in C.rt.query(q) if C.w[k] >= 5) >= d['hw']
    n = join([d for d in v['decks'] if not d['k'] and street(d)])
    v['decks'] += bare(C, len(next(d for d in v['decks'] if not d['k'])['pts'][0]) - 2)
    C.D = [B.Deck(d) for d in v['decks']]
    print(f'   {sides(C)} nodes beside the open ramps of tunnels raised to the street there')
    more = holes(C, [d for d in v['decks'] if not d['k'] and street(d)])
    v['decks'] += more
    D = [(d, B.Deck(d)) for d in v['decks']]
    T = shapely.STRtree([q.shape for _, q in D])
    L = [i for i, (d, _) in enumerate(D) if not d['k'] and street(d)]
    B.LIDS[:] = [q for d, q in D if not d['k']]
    group = {}
    for i in L:                                           # (those that touch)
        for j in T.query(D[i][1].shape.buffer(0.3), 'intersects'):
            if j in L:
                a, b = group.setdefault(i, [i]), group.setdefault(int(j), [int(j)])
                if a is not b:
                    a += b
                    group.update(dict.fromkeys(b, a))
    said, up = [], 0
    for ids in {id(g): g for g in group.values()}.values():
        G = [plain(*D[i]) for i in ids]

        def tops(x, z, y):
            """What a street stands on beside them: a bridge at about its height, or the ground, where it does not lean on the trench."""
            p, g = shapely.Point(x, z), B.height(x, z) if corner(x, z) > y - 0.8 else np.nan
            for j in T.query(p, 'intersects'):
                t = float(D[j][1].top(x, z)) if D[j][0]['k'] else np.nan
                g = t if abs(t - y) < 0.6 and not abs(g - y) < abs(t - y) - 0.3 else g         # (true for none too)
            return g
        was = [q.Y for q in G]
        for turn in range(2):
            lay(G, C, tops)
            up += cover(C, G)
        said.append((max(float(np.abs(q.Y - w).max()) for q, w in zip(G, was)), G[0].d['pts'][len(G[0].d['pts']) // 2][:2], len(G)))
    said.sort(reverse=True)
    print(f'{B.CITY}: {len(L)} lids in {len(said)} groups laid anew, half of the groups moved by under {np.median([s[0] for s in said] or [0]) * 100:.0f} cm at most; {up} nodes raised beside them, {n} slits closed')
    for s, p, n in said[:12]:
        print(f'   {s:.2f} m  at ({p[0]:.0f},{p[1]:.0f}), {n} lids')
    if B.CITY in WHOLE:
        for d, q in D:
            if keep.intersects(q.shape):
                d.pop('wh', None)
            else:
                d['wh'] = 1
        print(f"   {sum('wh' in d for d in v['decks'])} of {len(D)} bridges and lids are met as they are drawn")
    if not look:
        for q in B.SQ.values():
            if q.file and q.moved:
                q.write()
        json.dump(v, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
