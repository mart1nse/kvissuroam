#!/usr/bin/env python3
"""The houses with their real roofs, written into the squares: Riga's form of tools/hel/roofs.py (the same files, byte for byte as the game reads them).

    python3 -I tools/riga/roofs.py scan [workers]        (some minutes; the laser's returns over the houses the city's models do not know -> work/scan.npz)
    python3 -I tools/riga/roofs.py [sx_sz ...]           (after bake.py, houses0.py, lod2.py and that; two squares side by side)

It rewrites only the houses of public/data/riga/sec/*.kvs and can be run again as often as wanted. A house's roof:
  - from the city's own 3D models (lod2.py): the pieces that lie over its walls' line, moved onto it (the two lists differ by some decimetres), cut
    along it, what is left over given the neighbour's plane, a neighbour house's slivers left out; then made light (`lod2.tidy`): every step, chimney
    and dormer that takes up less room than it is worth is gone, mansards, gables, hips, towers and larger dormers stay
  - a house the models do not know (Mārupe, Babīte, Ādaži, built since): from the laser scan's returns, as Helsinki's are; else by its use and year
Walls stand under the pieces' edges; where pieces meet within a hand's width of height their corners are one, so there is no crack and no sliver
of a wall between them.
"""
import gzip
import json
import math
import os
import pickle
import struct
import sys
import time
import types
import zlib
from multiprocessing import get_context

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import lod2 as L  # noqa: E402

for _n in ('mapbox_earcut', 'shapefile'):                  # (Helsinki's tool asks for both at its head; nothing here needs either)
    try:
        __import__(_n)
    except ImportError:
        sys.modules[_n] = types.ModuleType(_n)
import ground  # noqa: E402
import photo  # noqa: E402

R = C.hel('roofs')
YEAR = 2017                                                # the laser flight over most of the map; what was built later it does not know
LOD_YEAR = 2021
SHED = (1910, 1911, 1919, 511)
H = MODEL = TREE = AREA = None
MINE = {}


# ---------------------------------------------------------------- the city's models over one house
def models():
    """The models with a tree of their outlines, read once and shared."""
    global MODEL, TREE, AREA
    MODEL = pickle.load(open(C.work('lod2.pkl'), 'rb'))
    g = []
    for m in MODEL:
        f = np.array([q for q, _ in m['p']], object)
        u = f[0] if len(f) == 1 else shapely.coverage_union_all(f)
        m['u'] = u if u.is_valid else shapely.make_valid(u)
        m['f'], m['pl'] = f, np.array([p for _, p in m['p']])
        del m['p']
        g.append(m['u'])
    TREE = shapely.STRtree(g)
    AREA = shapely.area(g)


def over(p):
    """The models that stand on a house's ground (not a neighbour that laps over its edge), and how much of it they cover."""
    k = TREE.query(p, predicate='intersects')
    if not len(k):
        return [], 0.0
    u = np.array([MODEL[i]['u'] for i in k], object)
    g = shapely.intersection(u, p)
    a = shapely.area(g)
    keep = (a > 0.5 * AREA[k]) | (a > 0.25 * p.area) | (a > 5) & (shapely.area(shapely.buffer(g, -0.6)) > 0.5)
    if not keep.any():
        return [], 0.0
    return k[keep], float(shapely.area(shapely.union_all(g[keep])) / p.area)


def shift(p, u):
    """How far a model has to be moved to stand on a house's walls: the mean way from its outline to theirs, a metre at most."""
    ln = p.exterior
    n = max(8, min(400, int(ln.length)))
    s = (np.arange(n) + 0.5) * ln.length / n
    q = shapely.get_coordinates(shapely.line_interpolate_point(ln, s))
    e = shapely.get_coordinates(shapely.line_interpolate_point(ln, np.minimum(s + 0.05, ln.length))) - shapely.get_coordinates(shapely.line_interpolate_point(ln, np.maximum(s - 0.05, 0)))
    e = e / np.maximum(np.hypot(e[:, 0], e[:, 1]), 1e-9)[:, None]
    nn = np.stack([-e[:, 1], e[:, 0]], 1)
    B = shapely.boundary(u)
    t = np.zeros(2)
    pts = q
    for _ in range(4):
        c = shapely.get_coordinates(shapely.shortest_line(shapely.points(pts - t), B)).reshape(-1, 2, 2)[:, 1] + t
        d = pts - c                                        # (from the model's wall to the house's)
        r = (d * nn).sum(1)
        ok = (np.hypot(d[:, 0], d[:, 1]) < 1.3) & (np.abs(r) > 0.8 * np.hypot(d[:, 0], d[:, 1]) - 0.02)
        if ok.sum() < 6:
            return np.zeros(2)
        w = 1 / np.maximum(0.15, np.abs(r[ok]))
        N = nn[ok]
        A = (N * w[:, None]).T @ N + np.eye(2) * 0.02 * ok.sum()
        t = t + np.linalg.solve(A, (N * (w * r[ok])[:, None]).sum(0))
        if math.hypot(*t) > 1.0:
            return np.zeros(2)
    return t


def onto(m, t, p, corner, rim):
    """A model's pieces moved by t, its corners laid onto the house's corners and walls where they nearly are: edges and shapes and planes."""
    f, pl = m['f'], m['pl'].copy()
    c, k, a, b, r = L.corners(f)
    c = c + t
    pl[:, 2] -= pl[:, 0] * t[0] + pl[:, 1] * t[1]
    n = len(c)
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    e, cnt = np.unique(lo.astype('int64') * n + hi, return_counts=True)
    out = np.zeros(n, bool)
    ends = np.stack([e // n, e % n], 1)
    out[ends[cnt == 1].ravel()] = True
    many = np.zeros(n, int)
    np.add.at(many, a, 1)
    d = np.hypot(c[:, None, 0] - corner[None, :, 0], c[:, None, 1] - corner[None, :, 1])
    j = d.argmin(1)
    near = d[np.arange(n), j] < np.where(out, 0.6, 0.3)
    c[near] = corner[j[near]]
    q = shapely.points(c)
    w = shapely.get_coordinates(shapely.shortest_line(q, rim)).reshape(-1, 2, 2)[:, 1]
    d = np.hypot(*(w - c).T)
    lay = ~near & out & (d < 0.45)
    c[lay] = w[lay]
    seg = c[ends].reshape(-1, 2, 2)
    seg = seg[(seg[:, 0] != seg[:, 1]).any(1)]
    # (where two pieces end together short of the wall their line goes on to it)
    go = ~near & ~lay & out & (many > 1) & (d < 2.5) & (d > 0.02)
    go &= shapely.intersects(p, q)
    more = np.stack([c[go], w[go]], 1)
    g = L.rebuilt(c, k, a, r)
    if g is None:
        return None
    bad = ~shapely.is_valid(g)
    if bad.any():
        g[bad] = shapely.make_valid(g[bad])
    return np.concatenate([seg, more]), g, pl


def sizes(p, use):
    """How much room a form has to take up to stay on such a house (m3), how straight its outline and the lines on its roof are drawn, and how
    many triangles it may have: a church with its tower four times as many."""
    a = p.area
    return min(8.0, 1.0 + a / 75), 0.2 if a < 60 else min(0.5, 0.25 + a / 1600), 0.25 if a < 60 else 0.5, (4 if use == 730 and a > 250 else 1) * max(26, 3.6 * math.sqrt(a))


def known(h):
    """A house's roof from the city's models: its pieces and what it is, or None."""
    p = h['g']
    if h['year'] and h['year'] > LOD_YEAR:
        return None
    ks, part = over(p)
    if part < 0.55:
        return None
    ms = [MODEL[i] for i in ks]
    u = ms[0]['u'] if len(ms) == 1 else shapely.union_all([m['u'] for m in ms])
    t = shift(p, u)
    rim = shapely.boundary(p)
    corner = shapely.get_coordinates(p)
    S, G, Q = [], [], []
    for m in ms:
        o = onto(m, t, p, corner, rim)
        if o is None:
            continue
        S.append(o[0]); G.append(o[1]); Q.append(o[2])
    if not S:
        return None
    G, Q = np.concatenate(G), np.concatenate(Q)
    ln = shapely.linestrings(np.concatenate(S))
    ln = np.concatenate([[rim], ln[shapely.intersects(ln, p)]])
    f, pl = L.cut(ln, G, Q, p)
    if not len(f):
        return None
    c = shapely.get_coordinates(shapely.point_on_surface(f))
    y = pl[:, 0] * c[:, 0] + pl[:, 1] * c[:, 1] + pl[:, 2]
    a = shapely.area(f)
    # (a terrace, a stair, a slab on the ground is no roof)
    low = h['y'] + (1.5 if h['use'] in SHED else 2.0)
    with np.errstate(invalid='ignore'):
        pl[y < low] = np.nan
    ok = np.isfinite(pl[:, 0])
    if a[ok].sum() < 0.5 * a.sum():
        return None
    # what the models do not cover and is more than a sliver: as high as what stands beside it
    w = 2 * a / shapely.length(f)
    for i in np.flatnonzero(~ok & (a > 4) & (w > 0.7)):
        q = shapely.get_coordinates(shapely.line_interpolate_point(f[i].exterior, np.linspace(0.02, 0.98, 25), normalized=True))
        d = shapely.distance(shapely.points(q)[:, None], f[ok][None, :]) if ok.sum() < 400 else None
        if d is None:
            continue
        j = d.argmin(1)
        m = d.min(1) < 0.05
        if m.any():
            v = pl[ok][j[m]]
            pl[i] = 0, 0, float(np.median(v[:, 0] * q[m, 0] + v[:, 1] * q[m, 1] + v[:, 2]))
    ok = np.isfinite(pl[:, 0])
    o = np.argsort(np.where(ok, y, 0))
    y2 = np.where(ok, pl[:, 0] * c[:, 0] + pl[:, 1] * c[:, 1] + pl[:, 2], -99)
    o = np.argsort(y2)
    half = np.cumsum(np.where(ok, a, 0)[o])
    mid = float(y2[o][min(np.searchsorted(half, half[-1] / 2), len(o) - 1)])
    most, tol, inner, room = sizes(p, h['use'])
    for k in range(6):                                     # (a roof of many small forms: once more, and more of them left out)
        g, q = L.tidy(f, pl, most, mid + 7, tol, inner=inner)
        if not len(g):
            return None
        if k == 5 or len(solid(g, q, h['low'] - 2)[0]) <= room:
            break
        most, tol, inner = min(most * 1.6, 30.0), min(0.6, tol * 1.2), min(1.0, inner * 1.25)
    return g, q, dict(seen=True, src='lod2', k=k, part=round(part, 2), off=round(float(math.hypot(*t)), 2))


# ---------------------------------------------------------------- walls and roof as triangles
def levels(xy, k, a, b, pl):
    """The height of each piece at each of its corners: pieces that nearly meet there meet."""
    pr = np.unique(np.stack([a, k], 1), axis=0)
    y = pl[pr[:, 1], 0] * xy[pr[:, 0], 0] + pl[pr[:, 1], 1] * xy[pr[:, 0], 1] + pl[pr[:, 1], 2]
    o = np.lexsort((y, pr[:, 0]))
    pr, y = pr[o], y[o]
    out = {}
    i = 0
    while i < len(pr):
        j = i + 1
        while j < len(pr) and pr[j, 0] == pr[i, 0] and y[j] - y[j - 1] < 0.4 and y[j] - y[i] < 0.7:
            j += 1
        m = float(y[i:j].mean())
        for s in range(i, j):
            out[int(pr[s, 0]), int(pr[s, 1])] = m
        i = j
    return out


def solid(f, pl, foot, open_=False):
    """The pieces as triangles, and the walls under them: [(three corners x, y, z)], how many of them are roof (Helsinki's `solid`, for pieces
    that share their corners)."""
    xy, k, a, b, r = L.corners(f)
    Y = levels(xy, k, a, b, pl)
    num = {(v[0], v[1]): i for i, v in enumerate(np.round(xy, 3).tolist())}
    T = []
    tri = shapely.constrained_delaunay_triangles(f)
    for i, t in enumerate(tri):
        c = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]
        for q in np.round(c, 3).tolist():
            v = [num.get((s[0], s[1])) for s in q]
            if None in v:
                continue
            v = [(xy[n][0], Y[n, i], xy[n][1]) for n in v]
            cr = (v[1][0] - v[0][0]) * (v[2][2] - v[0][2]) - (v[1][2] - v[0][2]) * (v[2][0] - v[0][0])
            if abs(cr) < 1e-4:
                continue
            T.append((v[0], v[2], v[1]) if cr > 0 else tuple(v))
    nroof = len(T)

    def wall(A, B, ya0, yb0, ya1, yb1):
        """An upright piece from A to B, seen from the left of that way (z runs down the map)."""
        p, q, s, t = (A[0], ya0, A[1]), (B[0], yb0, B[1]), (B[0], yb1, B[1]), (A[0], ya1, A[1])
        if yb1 - yb0 > 0.01:
            T.append((p, q, s))
        if ya1 - ya0 > 0.01:
            T.append((p, s, t))
    side = {}
    for i, u, v in zip(k.tolist(), a.tolist(), b.tolist()):
        side[u, v] = i
    # the outline, straight stretches of level or evenly sloping eaves as one wall
    nxt = {}
    for (u, v), i in side.items():
        j = side.get((v, u))
        if j is None:
            nxt.setdefault(u, []).append((v, i))
        elif i > j:
            continue
        else:
            y1, y2 = (Y[u, i], Y[v, i]), (Y[u, j], Y[v, j])
            if max(abs(y1[0] - y2[0]), abs(y1[1] - y2[1])) < 0.04:
                continue
            # (a piece's rings run with the piece on one side: its own edge u -> v is the wall's as seen from outside it, its neighbour's v -> u)
            if y1[0] - y2[0] > 0.01 or y1[1] - y2[1] > 0.01:
                edge(wall, xy[u], xy[v], min(y1[0], y2[0]), min(y1[1], y2[1]), *y1)
            if y2[0] - y1[0] > 0.01 or y2[1] - y1[1] > 0.01:
                edge(wall, xy[v], xy[u], min(y1[1], y2[1]), min(y1[0], y2[0]), y2[1], y2[0])
    todo = {(u, v): i for u, w in nxt.items() for v, i in w}
    prev = {}
    for u, w in nxt.items():
        for v, _ in w:
            prev.setdefault(v, []).append(u)

    def on(u, v):
        """The next stretch of wall in one line with u -> v, its roof's edge running on: its far corner, or None."""
        w = nxt.get(v, ())
        if len(w) != 1 or len(prev[v]) != 1 or (v, w[0][0]) not in todo:
            return None
        n, i, j = w[0][0], side[u, v], w[0][1]
        d, e = xy[v] - xy[u], xy[n] - xy[v]
        ld, le = math.hypot(*d), math.hypot(*e)
        if d @ e < 0 or abs(d[0] * e[1] - d[1] * e[0]) > 0.02 * max(ld, le) or abs(Y[v, i] - Y[v, j]) > 0.03 or abs((Y[v, i] - Y[u, i]) / ld - (Y[n, j] - Y[v, j]) / le) * min(ld, le) > 0.05:
            return None
        return n
    # (a run starts where the wall before it does not run on into it)
    firsts = [(u, v) for u, v in todo if not (len(prev.get(u, ())) == 1 and on(prev[u][0], u) == v)]
    for u, v in firsts + list(todo):
        if (u, v) not in todo:
            continue
        s, i = u, todo.pop((u, v))
        while True:
            n = on(u, v)
            if n is None:
                break
            u, v = v, n
            todo.pop((u, v))
        yb = Y[v, side[u, v]]
        if open_:
            edge(wall, xy[s], xy[v], Y[s, i] - 0.4, yb - 0.4, Y[s, i], yb)
        else:
            edge(wall, xy[s], xy[v], foot, foot, Y[s, i], yb)
    return T, nroof


def edge(wall, A, B, *y):
    """A piece's own edge as a wall seen from outside it (its rings run so that outside lies to the right of the way on the map)."""
    wall(B, A, y[1], y[0], y[3], y[2])


def canopy(f, pl, p, T, foot):
    """What a roof on posts has besides its edge: its underside, and posts at its corners."""
    out = []
    for A, B, D in T:                                      # (the roof's own triangles from under it)
        lo = [(v[0], v[1] - 0.4, v[2]) for v in (A, D, B)]
        out.append(tuple(lo))
    q = p.buffer(-0.35)
    c = shapely.get_coordinates(shapely.simplify(q, 0.5).exterior)[:-1] if q.geom_type == 'Polygon' and q.area > 3 else []
    if 3 <= len(c) <= 8:
        tr = shapely.STRtree(f)
        for x, z in c:
            i = tr.nearest(shapely.Point(x, z))
            top = pl[i][0] * x + pl[i][1] * z + pl[i][2] - 0.4
            e = [(x - 0.1, z - 0.1), (x - 0.1, z + 0.1), (x + 0.1, z + 0.1), (x + 0.1, z - 0.1)]
            for a, b in zip(e, e[1:] + e[:1]):
                P, Q, S, U = (a[0], foot, a[1]), (b[0], foot, b[1]), (b[0], top, b[1]), (a[0], top, a[1])
                out += [(P, Q, S), (P, S, U)]
    return out


# ---------------------------------------------------------------- one house
def nothing(i):
    """Does no house stand there? The city's models have none, the laser of 2016 found bare ground on it, and by the register it was there by
    then or has no storey over the ground (a museum under the town hall's square, cellars, sheds long gone)."""
    h = H[i]
    a, b = R.SCAN['at'][i], R.SCAN['at'][i + 1]
    if h['src'] != 'V' or h.get('open') or b - a < max(8, 0.5 * h['g'].area) or not (0 < h['year'] < YEAR - 1 or h['year'] < YEAR and not h['n']):
        return False
    return bool((R.SCAN['y'][a:b] < h['y'] + 1.3).mean() > 0.85)


def house(i):
    """One house's triangles: T, how many are roof, what it is. No triangle: nothing stands there."""
    h = H[i]
    foot = round(h['low'], 2) - 2.0
    got, info = None, {}
    try:
        got = known(h)
    except (shapely.errors.GEOSException, np.linalg.LinAlgError, ValueError, IndexError, KeyError) as e:
        info['bad'] = f'{type(e).__name__} {e}'[:80]
    if got:
        f, pl, t = got
        info.update(t)
    elif nothing(i):
        return [], 0, dict(ty='none', eav=h['y'], s=0.0, seen=True, src='none', pieces=0, flat=True)
    else:
        fs, t = guessed(i)
        f, pl = joined(h['g'], fs)
        info.update(t, src='scan' if t.get('seen') else 'kind')
    T, n = solid(f, pl, foot, bool(h.get('open')))
    if h.get('open'):
        T = T + canopy(f, pl, h['g'], T[:n], foot)
    y = [v[1] for q in T[n:] for v in q if v[1] > foot + 0.1] or [h['y'] + h['h']]
    a = shapely.area(f)
    s = np.hypot(pl[:, 0], pl[:, 1])
    info.update(eav=float(np.percentile(y, 20)), s=float((a * np.minimum(s, 3)).sum() / a.sum()), pieces=len(f), flat=bool((a * (s < 0.09)).sum() > 0.7 * a.sum()))
    info.setdefault('ty', 'flat' if info['flat'] else 'slope')
    return T, n, info


def guessed(i):
    """A house the models do not know: Helsinki's way, by the laser's returns over it or by its use and year."""
    try:
        fs, info = R.shape_of(i)
        fs = [(g, q) for g, q in fs if g.area > 0.02]
        if fs:
            return fs, info
    except (shapely.errors.GEOSException, np.linalg.LinAlgError, ValueError, IndexError) as e:
        pass
    h = H[i]
    return [(h['g'], (0.0, 0.0, h['y'] + h['h']))], dict(ty='flat', eav=h['y'] + h['h'], s=0.0, err=9, seen=False)


def joined(p, fs):
    """Helsinki's pieces as ones that share their corners."""
    g = np.array([q for q, _ in fs] + [None], object)[:-1]
    pl = np.array([q for _, q in fs], float)
    if len(g) == 1:
        return g, pl
    ln = np.concatenate([[shapely.boundary(p)], shapely.boundary(g)])
    f, q = L.cut(ln, g, pl, p)
    if not len(f) or not np.isfinite(q[:, 0]).any():
        return g[:1], pl[:1]
    return L.tidy(f, q, 0.3 if p.area < 200 else 0.8, None, 0.12)


# ---------------------------------------------------------------- the squares
def square(k):
    f = f'{C.OUT}/sec/{k[0]}_{k[1]}.kvs'
    d = gzip.open(f).read()
    hn, S, nd, nv, nt = struct.unpack('<4s7I', d[:32])[1:6]
    o = 32 + hn * hn * 2 + S * S + nd * nd
    x0, z0 = C.G0 + k[0] * C.S, C.G0 + k[1] * C.S
    im = photo.crop('rgb', x0, z0, x0 + C.S, z0 + C.S, 640).astype('float32')
    P, N, K, Q, B, told = [], [], [], [], [], []
    base0 = None
    for i in MINE.get(k, ()):
        h = H[i]
        base = round(h['low'], 2)
        if base == base0:                                  # (houses side by side are told apart by it: tools/tartu/walls.py)
            base = round(base - 0.01, 2)
        base0 = base
        T, nr, info = house(i)
        if not T:
            told.append((i, dict(info, top=h['y'], base=base, tris=0)))
            continue
        T = np.array(T, 'float64')
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        l = np.linalg.norm(n, axis=1)
        roof = np.arange(len(T)) < nr
        ok = l > 1e-3
        tall = T[:, :, 1].max() - base
        T, n, roof = T[ok], n[ok] / l[ok, None], roof[ok]
        v = (zlib.crc32(h['key'].encode()) % 1000) / 1000
        wall = np.clip(np.array(R.WALL.get(h['mat'], R.WALL[0])) * (0.92 + 0.14 * v), 0, 255)
        P.append(T); N.append(n); B.append(np.full(len(T), base))
        K.append(np.where(roof, 1, 2 if tall > 3.3 and h['g'].area > 45 and not h.get('open') else 0))
        c = R.roof_colour(im, x0, z0, h['g'])
        Q.append(np.where(roof[:, None], c if c.sum() > 12 else (112, 104, 98), wall))
        told.append((i, dict(info, top=float(T[:, :, 1].max()), base=base, tris=len(T))))
    if P:
        P, N, K, Q, B = (np.concatenate(v) for v in (P, N, K, Q, B))
        m = len(P) * 3
        p = P.reshape(-1, 3)
        pq = np.clip(np.round(np.stack([(p[:, 0] - x0) / 0.05, p[:, 1] / 0.01, (p[:, 2] - z0) / 0.05], 1)), -32767, 32767).astype('<i2')
        r3 = lambda a: np.repeat(a, 3, 0)
        bb = pq.tobytes() + np.clip(np.round(r3(N) * 127), -127, 127).astype('i1').tobytes() + np.clip(r3(Q), 0, 255).astype('u1').tobytes() + r3(K).astype('u1').tobytes() + np.round(r3(B) / 0.01).astype('<i2').tobytes()
    else:
        m, bb = 0, b''
    z = d[:16] + struct.pack('<I', m) + d[20:o] + bb + d[o + nv * 15:]
    with open(f, 'wb') as q:
        q.write(gzip.compress(z, 6, mtime=0))
    return k, m // 3, told


# ---------------------------------------------------------------- the laser's returns over the houses the models do not know
def unknown():
    """The houses whose roof the models do not say."""
    return [i for i, h in enumerate(H) if over(h['g'])[1] < 0.55 or h['year'] and h['year'] > LOD_YEAR]


def sheet(t):
    """One square kilometre's returns over those houses, two a square metre at most."""
    import scan
    if not os.path.exists(os.path.join(C.SRC, 'laz', '%d_%d.laz' % t)):
        return None
    g = np.array([H[i]['g'] for i in ASK], object)
    x0, z0 = t[0] * 1000 - C.E0, C.N0 - (t[1] + 1) * 1000
    near = np.flatnonzero(shapely.intersects(g, shapely.box(x0, z0, x0 + 1000, z0 + 1000)))
    if not len(near):
        return None
    from rasterio.features import rasterize
    from rasterio.transform import Affine
    idx = rasterize(((g[j], int(j) + 1) for j in near), (2000, 2000), transform=Affine(0.5, 0, x0, 0, 0.5, z0), dtype='int32')
    x, z, y, c = scan.points(*t)
    m = (c != 7) & (c != 18) & (x >= x0) & (x < x0 + 1000) & (z >= z0) & (z < z0 + 1000)
    x, z, y, c = x[m], z[m], y[m], c[m]
    cell = ((z - z0) * 2).astype(int) * 2000 + ((x - x0) * 2).astype(int)
    k = idx.ravel()[cell]
    m = k > 0
    x, z, y, c, k, cell = x[m], z[m], y[m], c[m], k[m], cell[m]
    # (of each half metre's returns the one off the building, and two of the four half metres of a square metre)
    o = np.lexsort((-y, c != 6, cell))
    first = o[np.r_[True, cell[o][1:] != cell[o][:-1]]]
    r, q = cell[first] // 2000, cell[first] % 2000
    first = first[(r + q) % 2 == 0]
    return k[first] - 1, x[first].astype('f4'), z[first].astype('f4'), y[first].astype('f4')


ASK = []


def scanned(workers):
    global ASK
    ASK = unknown()
    print(len(ASK), 'of', len(H), 'houses the models do not know', flush=True)
    c = shapely.get_coordinates(shapely.centroid([H[i]['g'] for i in ASK]))
    T = sorted({(int((x + d + C.E0) // 1000), int((C.N0 - z + e) // 1000)) for x, z in c for d in (-30, 30) for e in (-30, 30)})
    with get_context('fork').Pool(workers) as pool:
        got = [r for r in pool.imap_unordered(sheet, T) if r is not None and len(r[0])]
    k, x, z, y = (np.concatenate([g[i] for g in got]) for i in range(4))
    k = np.array(ASK)[k]
    o = np.argsort(k, kind='stable')
    at = np.searchsorted(k[o], np.arange(len(H) + 1))
    np.savez(C.work('scan.npz'), at=at.astype('int32'), x=x[o], z=z[o], y=y[o], keys=named())
    n = np.diff(at)[ASK]
    print(len(k), 'returns;', int((n > 5).sum()), 'houses with more than 5')


def named():
    """What tells whether a scan was cut for this very list of houses."""
    return zlib.crc32('|'.join(f"{h['key']} {h['at'][0]:.1f} {h['at'][1]:.1f}" for h in H).encode())


def start():
    """The houses, the models and the scan, read once for all."""
    global H
    H = pickle.load(open(f'{ground.WORK}/houses.pkl', 'rb'))
    for h in H:
        g = shapely.simplify(h['g'], 0.25 if h['g'].area > 60 else 0.12)
        h['g'] = shapely.orient_polygons(g if g.geom_type == 'Polygon' and g.is_valid and g.area > 0.8 * h['g'].area else h['g'])
        h['year'] = h['year'] or 0
    # (Helsinki's tool knows a scan of 2008: here a house is in it if it stood by 2017)
    R.H = [dict(h, year=h['year'] if h['year'] > YEAR else min(h['year'], 2007)) for h in H]
    R.TREE = shapely.STRtree([h['g'] for h in H])
    f = C.work('scan.npz')
    q = np.load(f) if os.path.exists(f) else {}
    if 'keys' in q and int(q['keys']) == named():
        R.SCAN = {k: q[k] for k in ('at', 'x', 'z', 'y')}
    else:
        if sys.argv[1:2] != ['scan']:
            print('no scan of these houses: run  roofs.py scan  first (those the models do not know get a roof by their use)', flush=True)
        R.SCAN = dict(at=np.zeros(len(H) + 1, 'int32'), x=np.zeros(0, 'f4'), z=np.zeros(0, 'f4'), y=np.zeros(0, 'f4'))
    models()
    MINE.clear()
    for i, h in enumerate(H):
        MINE.setdefault((int((h['at'][0] - C.G0) // C.S), int((h['at'][1] - C.G0) // C.S)), []).append(i)


def main():
    start()
    if sys.argv[1:2] == ['scan']:
        return scanned(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
    only = {tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]}
    todo = sorted((k for k in C.squares() if (not only or k in only) and os.path.exists(f'{C.OUT}/sec/{k[0]}_{k[1]}.kvs')), key=lambda k: -len(MINE.get(k, ())))
    f = f'{ground.WORK}/roofs.pkl'
    told = pickle.load(open(f, 'rb')) if only and os.path.exists(f) else {}
    tris, t0 = 0, time.time()
    with get_context('fork').Pool(min(2, len(todo))) as pool:
        for n, (k, t, q) in enumerate(pool.imap_unordered(square, todo), 1):
            tris += t
            told.update(q)
            if n % 50 == 0 or n == len(todo):
                print(n, 'of', len(todo), tris, 'triangles', round(time.time() - t0), 's', flush=True)
    pickle.dump(told, open(f, 'wb'))
    v = [told[i] for k in todo for i in MINE.get(k, ()) if i in told]
    by = {}
    for t in v:
        by.setdefault(t['src'], []).append(t['tris'])
    json.dump(sorted(H[i]['key'] for i, t in told.items() if t['src'] == 'none'), open(f'{ground.WORK}/nothere.json', 'w'))
    print(len(v), 'houses;', {k: (len(t), round(float(np.mean(t)), 1)) for k, t in by.items()}, '(how many, triangles each); bad', sum('bad' in t for t in v))


if __name__ == '__main__':
    main()
