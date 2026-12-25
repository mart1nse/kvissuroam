#!/usr/bin/env python3
"""The houses with their real roofs, written into the squares: Riga's form of tools/hel/roofs.py (the same files, byte for byte as the game reads them).

    python3 -I tools/riga/roofs.py scan [workers]        (after houses0.py and lod2.py: the laser's returns over the houses the city's models do not
                                                          know or not whole -> RIGA_SRC/work/scan.npz; 23 minutes with 2 workers on a busy machine, 2.9 GB)
    python3 -I tools/riga/roofs.py [sx_sz ...]           (after bake.py and that; 15 minutes for all with 2 processes, 3.3 GB)

It rewrites only the houses of public/data/riga/sec/*.kvs and can be run again as often as wanted: after every new bake of a square. The scan is cut
for one list of houses: after a houses0.py that gave another list run it again (the tool says so, and goes on without it). It also writes
work/roofs.pkl, what each house's roof came from, and work/nothere.json, the houses of the register nobody can see: a museum under a square, sheds
long gone. They get no walls here, and nothing else should stop a car at them.

A house's roof:
  - from the city's own 3D models (lod2.py): the pieces that lie over its walls' line, moved onto it (the two lists differ by some decimetres), cut
    along it, a neighbour house's slivers left out. What is left over is a flat roof as high as the laser has it, bare ground where it has the ground
    there (a terrace, a yard inside the line of a cellar), else the plane of what stands beside it
  - a house the models do not know (Mārupe, Babīte, Ādaži) or only a wing of: from the laser's returns over it, the planes they lie in found one
    after the other (`flats`), each return's own ground given to its plane; a tower or a wing the models do have is theirs
  - what neither has seen, most of it built since 2017: by its use and year as Helsinki's are, a plain gable, hip or flat roof
A church's tower goes up to the laser's highest return where the model ends short of it (`needle`).
Then it is made light (`light`): every step, chimney and dormer that takes up less room than it is worth is gone, mansards, gables, hips, towers and
larger dormers stay. No corner may leave the heights the roof was found with (`within`). Walls stand under the pieces' edges; where pieces meet
within a hand's width of height their corners are one, so there is no crack and no sliver of a wall between them.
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
MINE, SPIRE = {}, {}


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
    part = float(shapely.area(shapely.union_all(g[keep])) / p.area)
    sure = (a > 0.5 * AREA[k]) | (a > 0.5 * p.area)
    if part < 0.8 and (keep & ~sure).any():                # (a neighbour's house over a line that was drawn beside its own)
        keep &= sure
        if not keep.any():
            return [], 0.0
        part = float(shapely.area(shapely.union_all(g[keep])) / p.area)
    return k[keep], part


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
    home = use in (110, 112, 910, 1210) or use in SHED
    room = max(20, 2.4 * math.sqrt(a)) if home else (4 if use == 730 and a > 250 else 1) * max(26, 3.6 * math.sqrt(a))
    return min(8.0, 1.0 + a / 75), 0.2 if a < 60 else min(0.5, 0.25 + a / 1600), 0.25 if a < 60 else 0.5, room


def returns(i, g):
    """The laser's heights over a shape on a house's ground."""
    s = slice(R.SCAN['at'][i], R.SCAN['at'][i + 1])
    return R.SCAN['y'][s][shapely.contains_xy(g, R.SCAN['x'][s], R.SCAN['z'][s])]


def laid(ks, p):
    """The models moved onto a house's walls: the way they were moved, their edges, their pieces and planes; or None."""
    ms = [MODEL[i] for i in ks]
    u = ms[0]['u'] if len(ms) == 1 else shapely.union_all([m['u'] for m in ms])
    t = shift(p, u)
    rim = shapely.boundary(p)
    corner = shapely.get_coordinates(p)
    o = [q for q in (onto(m, t, p, corner, rim) for m in ms) if q is not None]
    return (t, *(np.concatenate([q[k] for q in o]) for k in range(3))) if o else None


def known(i):
    """A house's roof from the city's models: its pieces and what it is, or None."""
    h = H[i]
    p = h['g']
    ks, part = over(p)
    if part < 0.55 and part * p.area < 60:
        return None
    o = laid(ks, p)
    if o is None:
        return None
    t, S, G, Q = o
    rim = shapely.boundary(p)
    ln = shapely.linestrings(S)
    ln = np.concatenate([[rim], ln[shapely.intersects(ln, p)]])
    f, pl = L.cut(ln, G, Q, p)
    if not len(f):
        return None
    c = shapely.get_coordinates(shapely.point_on_surface(f))
    y = pl[:, 0] * c[:, 0] + pl[:, 1] * c[:, 1] + pl[:, 2]
    a = shapely.area(f)
    # (a terrace, a stair, a slab on the ground is no roof)
    low = h['y'] + (1.5 if h['use'] in SHED or h['use'] == 512 else 2.0)
    with np.errstate(invalid='ignore'):
        pl[y < low] = np.nan
    ok = np.isfinite(pl[:, 0])
    if not ok.any():
        return None
    # what the models do not cover and is more than a sliver: a yard or a terrace where they or the laser have the ground there, else a flat roof as
    # high as the laser found it, or as what stands beside it
    w = 2 * a / shapely.length(f)
    new = 0.0
    for k in np.flatnonzero(~ok & (a > 4) & (w > 0.7)):
        v = returns(i, f[k])
        if len(v) >= 6 and a[k] > 8:
            bare = v < low + 0.3
            if bare.mean() > 0.6:
                pl[k] = 0, 0, BARE
            else:
                pl[k] = 0, 0, float(np.median(v[~bare]))
                new += a[k]
            continue
        if np.isfinite(y[k]) and a[k] > 8:
            pl[k] = 0, 0, BARE
            continue
        q = shapely.get_coordinates(shapely.line_interpolate_point(f[k].exterior, np.linspace(0.02, 0.98, 25), normalized=True))
        d = shapely.distance(shapely.points(q)[:, None], f[ok][None, :])
        j = d.argmin(1)
        m = d.min(1) < 0.05
        if m.any():
            v = pl[ok][j[m]]
            pl[k] = 0, 0, float(np.median(v[:, 0] * q[m, 0] + v[:, 1] * q[m, 1] + v[:, 2]))
            new += a[k]
    if new > 0.5 * a[ok].sum():                            # (most of it is a house the models do not have)
        return None
    ok = np.isfinite(pl[:, 0]) & (pl[:, 2] != BARE)
    y2 = np.where(ok, pl[:, 0] * c[:, 0] + pl[:, 1] * c[:, 1] + pl[:, 2], -99)
    o = np.argsort(y2)
    half = np.cumsum(np.where(ok, a, 0)[o])
    mid = float(y2[o][min(np.searchsorted(half, half[-1] / 2), len(o) - 1)])
    if h['year'] > LOD_YEAR and mid - h['y'] < 0.7 * h['h']:  # (the models have the house that stood there before it)
        return None
    g, q = light(h, f, pl, mid + 7)
    g, q = g[q[:, 2] > BARE / 2], q[q[:, 2] > BARE / 2]
    if not len(g):
        return None
    return g, q, dict(seen=True, src='lod2', raw=(f, pl), part=round(part, 2), off=round(float(math.hypot(*t)), 2))


def light(h, f, pl, tower=None, steps=0.0):
    """The pieces with everything left out that takes up less room than such a house may keep, until it has no more triangles than it may have:
    a roof of many small forms goes round again, and more of them are left out. (steps: how ragged the lines between two pieces come, metres)"""
    most, tol, inner, room = sizes(h['g'], h['use'])
    inner = max(inner, steps)
    f, pl = L.one_plane(f, pl)
    for k in range(6):
        f, pl = L.fewer(f, pl, most, tower)
        g = L.lines(f, pl, tol, inner=inner)
        if k == 5 or not len(g) or len(solid(g, pl, h['low'] - 2)[0]) <= room:
            return g, pl
        most, tol, inner = min(most * 1.6, 30.0), min(0.6, tol * 1.2), max(inner, min(1.0, inner * 1.25))


# ---------------------------------------------------------------- the laser's returns over one house
def flats(pt):
    """The planes a cloud of returns lies in, the largest first: (a, b, c) each. Tried: the plane through each return and those next to it; the one
    that most returns lie in is taken with all of them, then the next among the rest."""
    from scipy.spatial import cKDTree
    n = len(pt)
    A = np.stack([pt[:, 0], pt[:, 1], np.ones(n)], 1)
    left = np.ones(n, bool)
    out = []
    rng = np.random.default_rng(n)
    while left.sum() >= max(6, 0.03 * n) and len(out) < 14:
        i = np.flatnonzero(left)
        t = cKDTree(pt[i, :2])
        s = rng.permutation(len(i))[:90]
        k = min(len(i), 7)
        j = t.query(pt[i[s], :2], k)[1].reshape(len(s), k)
        B, y = A[i][j], pt[i][j][:, :, 2]
        G = np.einsum('nki,nkj->nij', B, B) + np.eye(3) * 1e-6
        q = np.linalg.solve(G, np.einsum('nki,nk->ni', B, y)[:, :, None])[:, :, 0]
        q = q[np.hypot(q[:, 0], q[:, 1]) < 2.0]
        if not len(q):
            break
        hit = np.abs(A[i] @ q.T - pt[i, 2][:, None]) < 0.13
        b = hit.sum(0).argmax()
        m, v = hit[:, b], q[b]
        for _ in range(3):
            if m.sum() < 4:
                break
            v = np.linalg.lstsq(A[i][m], pt[i][m, 2], rcond=None)[0]
            m = np.abs(A[i] @ v - pt[i, 2]) < 0.13
        if m.sum() < max(5, 0.02 * n):
            break
        if math.hypot(v[0], v[1]) < 0.035:                 # (a flat roof's fall to its drains)
            v = np.array([0.0, 0.0, float(np.median(pt[i][m, 2]))])
        out.append(v)
        left[i[m]] = False
    return np.array(out).reshape(-1, 3)


BARE = -1e6                                                # (the height of ground without a roof among the pieces of one)


def measured(i):
    """A house's roof from the laser's returns over it: its pieces and what it is, or None. Each return has the ground nearest to it and lies in one
    of the planes the whole cloud is made of, the one its neighbours lie in if it can; what lies in one plane side by side is one piece."""
    from scipy.spatial import cKDTree
    h = H[i]
    p, a0 = h['g'], h['g'].area
    s = slice(R.SCAN['at'][i], R.SCAN['at'][i + 1])
    pt = np.stack([R.SCAN['x'][s], R.SCAN['z'][s], R.SCAN['y'][s]], 1).astype(float)
    n0 = len(pt)
    if n0 < max(8, 0.4 * a0):
        return None
    low = pt[:, 2] < h['y'] + (1.7 if a0 < 60 or h['use'] in SHED else 2.1)
    # (younger than the flight by the register: only if a house as high as that one is stood there already)
    if h['year'] > YEAR - 1 and not (min(R.SCAN['b'][s].mean(), (~low).mean()) > 0.6 and 0.6 < (np.median(pt[~low, 2]) - h['y']) / h['h'] < 1.6):
        return None
    if R.SCAN['b'][s].mean() > 0.4:                        # (a crown over a roof is no roof)
        ok = low | R.SCAN['b'][s]
        pt, low = pt[ok], low[ok]
    if (~low).sum() < max(6, (0.5 if a0 < 150 or R.SCAN['b'][s].sum() < 60 else 0.08) * n0):
        return None
    # (bare ground at a wall's foot is nobody's; a whole terrace of it has no roof)
    bare = pt[:0]
    if low.sum() >= 16:
        bare = pt[low & (low[cKDTree(pt[:, :2]).query(pt[:, :2], 9)[1]].sum(1) >= 7)]
        bare = bare if len(bare) >= 16 else bare[:0]
    pt = pt[~low]
    mid = float(np.median(pt[:, 2])) - h['y']
    n = h['n'] or 0
    # (a crown over a shed, a mast, a crane)
    sure = R.SCAN['b'][s].mean() > 0.7
    shed = 9.0 if sure and np.ptp(np.percentile(pt[:, 2], [10, 90])) < 3 else 5.5
    if mid > (shed if h['use'] in SHED and a0 < 120 else (n or 2) * 3.8 + 4 if h['use'] in (110, 112) else 90):
        return None
    if len(pt) > 3000:
        part = 3000 / len(pt)
        pt = pt[np.random.default_rng(i).random(len(pt)) < part]
        bare = bare[np.random.default_rng(i).random(len(bare)) < part]
    o = pt.mean(0) * (1, 1, 0)
    pt = pt - o
    bare = bare - o
    j = cKDTree(pt[:, :2]).query(pt[:, :2], min(9, len(pt)))[1]
    # (a chimney's return, a hole in a skylight: far from all those round it)
    ok = np.abs(pt[:, 2] - np.median(pt[j[:, 1:], 2], 1)) < 1.6
    pt = pt[ok]
    if len(pt) < 6:
        return None
    Q = flats(pt)
    if not len(Q):
        return None
    j = cKDTree(pt[:, :2]).query(pt[:, :2], min(7, len(pt)))[1][:, 1:]
    d = np.minimum(((pt[:, :2] @ Q[:, :2].T + Q[:, 2] - pt[:, 2:]) / 0.12) ** 2, 16)
    k = d.argmin(1)
    for _ in range(6):
        w = d.copy()
        for c in range(j.shape[1]):
            w += 1.2
            w[np.arange(len(pt)), k[j[:, c]]] -= 1.2
        k2 = w.argmin(1)
        if (k2 == k).all():
            break
        k = k2
    # the ground nearest to each return
    if len(bare):
        pt, k, Q = np.concatenate([pt, bare]), np.r_[k, np.full(len(bare), len(Q))], np.concatenate([Q, [(0.0, 0.0, BARE)]])
    c = shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(pt[:, :2]), extend_to=shapely.transform(p, lambda v: v - o[:2]), ordered=True))
    c = shapely.transform(c, lambda v: v + o[:2])
    pl = Q[k]
    pl = np.stack([pl[:, 0], pl[:, 1], pl[:, 2] - pl[:, 0] * o[0] - pl[:, 1] * o[1]], 1)
    # (a tower, a wing the city's models do have: theirs, over the laser's)
    tower, ks = None, over(p)[0]
    own = laid(ks, p) if len(ks) and h['year'] <= LOD_YEAR else None
    if own:
        G, Q = own[2], own[3]
        q = shapely.get_coordinates(shapely.point_on_surface(G))
        ok = (Q[:, 0] * q[:, 0] + Q[:, 1] * q[:, 1] + Q[:, 2] > h['y'] + 2) & (shapely.area(shapely.intersection(G, p)) > 0.05)
        if ok.any():
            c = shapely.difference(c, shapely.union_all(G[ok]))
            left = shapely.area(c) > 1e-4
            c, pl, tower = np.concatenate([c[left], G[ok]]), np.concatenate([pl[left], Q[ok]]), mid + h['y'] + 7
    e = shapely.boundary(c)
    e = e[shapely.intersects(e, p)]
    f, pl = L.cut(np.concatenate([[shapely.boundary(p)], e]), c, pl, p)
    if not len(f) or not np.isfinite(pl[:, 0]).any():
        return None
    g, q = light(h, f, pl, tower, max(0.7, 1.1 * math.sqrt(a0 / len(pt))))
    g, q = g[q[:, 2] > BARE / 2], q[q[:, 2] > BARE / 2]
    return (g, q, dict(seen=True, src='scan', raw=(f, pl), err=round(float(np.sqrt(np.minimum(d, 16).min(1).mean()) * 0.12), 2))) if len(g) else None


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


def within(xy, Y, raw):
    """The corners' heights kept between the lowest and the highest that the roof has within a metre of them as it was found: a slope carried on past
    its end stands over the house as a horn."""
    f, pl = raw
    p = shapely.points(xy)
    i, j = shapely.STRtree(f).query(p, predicate='dwithin', distance=1.0)
    c = shapely.get_coordinates(shapely.shortest_line(f[j], p[i]))[::2]
    y = pl[j, 0] * c[:, 0] + pl[j, 1] * c[:, 1] + pl[j, 2]
    ok = np.isfinite(y) & (y > BARE / 2)
    lo, hi = np.full(len(xy), np.inf), np.full(len(xy), -np.inf)
    np.minimum.at(lo, i[ok], y[ok])
    np.maximum.at(hi, i[ok], y[ok])
    return {k: v if lo[k[0]] > hi[k[0]] else min(max(v, float(lo[k[0]]) - 0.15), float(hi[k[0]]) + 0.15) for k, v in Y.items()}


def solid(f, pl, foot, open_=False, raw=None):
    """The pieces as triangles, and the walls under them: [(three corners x, y, z)], how many of them are roof (Helsinki's `solid`, for pieces
    that share their corners). raw: the pieces and planes as they were found, which no corner may leave."""
    xy, k, a, b, r = L.corners(f)
    Y = levels(xy, k, a, b, pl)
    if raw:
        Y = within(xy, Y, raw)
    Y = {i: max(y, foot + 2.3) for i, y in Y.items()}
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

    def on(run):
        """The next corner of a wall in one line, along the ground and along its top, with all the corners it has; or None."""
        u, v = run[-2:]
        w = nxt.get(v, ())
        if len(w) != 1 or len(prev[v]) != 1 or (v, w[0][0]) not in todo:
            return None
        n, i, j = w[0][0], side[u, v], w[0][1]
        if abs(Y[v, i] - Y[v, j]) > 0.03:
            return None
        A, d = xy[run[0]], xy[n] - xy[run[0]]
        l = math.hypot(*d)
        ya, yb = Y[run[0], side[run[0], run[1]]], Y[n, j]
        if l < 0.05:
            return None
        for p, c in zip(run, run[1:]):
            e = xy[c] - A
            t = float(e @ d) / l
            if not 0 < t < l or abs(d[0] * e[1] - d[1] * e[0]) > 0.03 * l or abs(Y[c, side[p, c]] - ya - (yb - ya) * t / l) > 0.05:
                return None
        return n
    # (a run starts where the wall before it does not run on into it)
    firsts = [(u, v) for u, v in todo if not (len(prev.get(u, ())) == 1 and on([prev[u][0], u]) == v)]
    for u, v in firsts + list(todo):
        while (u, v) in todo:
            run = [u, v]
            todo.pop((u, v))
            while (n := on(run)) is not None:
                todo.pop((run[-1], n))
                run.append(n)
            s, v = run[0], run[-1]
            ya, yb = Y[s, side[s, run[1]]], Y[v, side[run[-2], v]]
            if open_:
                edge(wall, xy[s], xy[v], ya - 0.4, yb - 0.4, ya, yb)
            else:
                edge(wall, xy[s], xy[v], foot, foot, ya, yb)
            u, v = v, nxt[v][0][0] if len(nxt.get(v, ())) == 1 else None
    return T, nroof


def needle(h, T, n):
    """A church's spire where the model ends short of it (a cross, a cock, a ball on their rod): the roof's very top drawn up to the laser's highest
    return, if that stands right over it and is no crown of a tree beside it; four thin triangles where the top is no point but a box."""
    q = SPIRE.get(h['key'])
    if q is None:
        return T, n
    k = np.array(T[:n]).reshape(-1, 3)
    v = k[k[:, 1].argmax()]
    y0, y = float(v[1]), float(q[0, 2])
    r = np.hypot(q[:, 0] - v[0], q[:, 1] - v[2])[q[:, 2] > y0 + 0.5]
    if y - y0 < 1.0 or y0 - h['y'] < 18 or y - y0 > 0.5 * (y0 - h['y']) or len(r) < 3 or np.percentile(r, 85) > 2.2:
        return T, n
    k = k[k[:, 1] > y0 - 0.8]
    k = k[np.hypot(k[:, 0] - v[0], k[:, 2] - v[2]) < 3]
    if np.hypot(k[:, 0] - v[0], k[:, 2] - v[2]).max() < 0.15:
        top = (v[0], y, v[2])
        return [tuple(top if abs(p[0] - v[0]) + abs(p[2] - v[2]) < 0.02 and abs(p[1] - y0) < 0.02 else p for p in t) for t in T], n
    x, z = (k[:, 0].min() + k[:, 0].max()) / 2, (k[:, 2].min() + k[:, 2].max()) / 2
    w = min(1.0, max(0.2, 0.35 * float(min(np.ptp(k[:, 0]), np.ptp(k[:, 2])))))
    c = [(x + a * w, y0 - 0.5, z + b * w) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    return [(c[i], c[i - 3], (x, y, z)) for i in range(4)] + T, n + 4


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
    q = shapely.simplify(q, 0.5) if q.geom_type == 'Polygon' and q.area > 1 else shapely.oriented_envelope(p).buffer(-0.12)
    c = shapely.get_coordinates(q.exterior)[:-1] if q.geom_type == 'Polygon' and not q.is_empty else []
    at = []
    for v in c:                                            # (not two side by side, ten at most)
        if len(at) < 10 and all(math.hypot(*(v - w)) > min(2.0, 0.25 * math.sqrt(p.area)) for w in at):
            at.append(v)
    tr = shapely.STRtree(f)
    for x, z in at:
        i = tr.nearest(shapely.Point(x, z))
        top = pl[i][0] * x + pl[i][1] * z + pl[i][2] - 0.4
        e = [(x - 0.1, z - 0.1), (x - 0.1, z + 0.1), (x + 0.1, z + 0.1), (x + 0.1, z - 0.1)]
        for a, b in zip(e, e[1:] + e[:1]):
            P, Q, S, U = (a[0], foot, a[1]), (b[0], foot, b[1]), (b[0], top, b[1]), (a[0], top, a[1])
            out += [(P, Q, S), (P, S, U)]
    return out


# ---------------------------------------------------------------- one house
def nothing(i):
    """Does no house stand there? The city's models have none, the laser of 2015 to 2018 found bare ground on it, and by the register it was there
    years before that or has neither year nor storey (a museum under the town hall's square, foundations, cellars, sheds long gone)."""
    h = H[i]
    a, b = R.SCAN['at'][i], R.SCAN['at'][i + 1]
    if h['src'] != 'V' or h.get('open') or b - a < max(8, 0.5 * h['g'].area) or h['year'] > YEAR - 4 or not h['year'] and h['n']:
        return False
    return bool((R.SCAN['y'][a:b] < h['y'] + 1.3).mean() > 0.85)


def house(i):
    """One house's triangles: T, how many are roof, what it is. No triangle: nothing stands there."""
    h = H[i]
    foot = round(h['low'], 2) - 2.0
    got, info = None, {}
    try:
        got = known(i) or (None if h.get('open') else measured(i))
    except (shapely.errors.GEOSException, np.linalg.LinAlgError, ValueError, IndexError, KeyError) as e:
        info['bad'] = f'{type(e).__name__} {e}'[:80]
    if got:
        f, pl, t = got
        info.update(t)
    elif h.get('open'):                                    # (a roof on posts: one flat sheet)
        v = R.SCAN['y'][R.SCAN['at'][i]:R.SCAN['at'][i + 1]]
        v = v[(v > h['y'] + 2.2) & (v < h['y'] + 9)]
        y = float(np.median(v)) if len(v) > 5 and h['year'] < YEAR else h['y'] + max(2.6, h['h'])
        f, pl = np.array([h['g'], None], object)[:-1], np.array([(0.0, 0.0, y)])
        info.update(ty='flat', src='scan' if len(v) > 5 else 'kind', seen=len(v) > 5)
    elif nothing(i):
        return [], 0, dict(ty='none', eav=h['y'], s=0.0, seen=True, src='none', pieces=0, flat=True)
    else:
        fs, t = guessed(i)
        # (many wings, or a line no rectangles fit, and nobody measured it: a flat roof looks like a house, five made-up gables run into each other do not)
        if t.get('ty') != 'slope' and (t.get('n', 1) > 2 or t.get('iou', 1) < 0.72):
            fs, t = [(h['g'], (0.0, 0.0, h['y'] + max(2.4, h['h'])))], dict(t, ty='flat')
        f, pl = joined(h, fs)
        info.update(t, src='kind')
    T, n = solid(f, pl, foot, bool(h.get('open')), info.pop('raw', None))
    T, n = needle(h, T, n)
    if h.get('open'):
        T = T + canopy(f, pl, h['g'], T[:n], foot)
    y = [v[1] for q in T[n:] for v in q if v[1] > foot + 0.1] or [h['y'] + h['h']]
    a = shapely.area(f)
    s = np.hypot(pl[:, 0], pl[:, 1])
    info.update(eav=float(np.percentile(y, 20)), s=float((a * np.minimum(s, 3)).sum() / a.sum()), pieces=len(f), flat=bool((a * (s < 0.09)).sum() > 0.7 * a.sum()))
    info.setdefault('ty', 'flat' if info['flat'] else 'slope')
    return T, n, info


def guessed(i):
    """A house nobody measured: Helsinki's way, by its use and year."""
    try:
        fs, info = R.shape_of(i)
        fs = [(g, q) for g, q in fs if g.area > 0.02]
        if fs:
            return fs, info
    except (shapely.errors.GEOSException, np.linalg.LinAlgError, ValueError, IndexError):
        pass
    h = H[i]
    return [(h['g'], (0.0, 0.0, h['y'] + h['h']))], dict(ty='flat', eav=h['y'] + h['h'], s=0.0, err=9, seen=False)


def joined(h, fs):
    """Helsinki's pieces as ones that share their corners."""
    p = h['g']
    g = np.array([q for q, _ in fs] + [None], object)[:-1]
    pl = np.array([q for _, q in fs], float)
    if len(g) == 1:
        return g, pl
    f, q = L.cut(np.concatenate([[shapely.boundary(p)], shapely.boundary(g)]), g, pl, p)
    if not len(f) or not np.isfinite(q[:, 0]).any():
        return g[:1], pl[:1]
    return light(h, f, q)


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
    """The houses whose roof the models do not say, or not all of it."""
    out = []
    for i, h in enumerate(H):
        part = over(h['g'])[1]
        if part < 0.55 or (1 - part) * h['g'].area > 15 or h['year'] and h['year'] > LOD_YEAR:
            out.append(i)
    return out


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
    return k[first] - 1, x[first].astype('f4'), z[first].astype('f4'), y[first].astype('f4'), c[first] == 6


ASK = []


def scanned(workers):
    global ASK
    ASK = unknown()
    print(len(ASK), 'of', len(H), 'houses the models do not know', flush=True)
    c = shapely.get_coordinates(shapely.centroid([H[i]['g'] for i in ASK]))
    T = sorted({(int((x + d + C.E0) // 1000), int((C.N0 - z + e) // 1000)) for x, z in c for d in (-30, 30) for e in (-30, 30)})
    with get_context('fork').Pool(workers) as pool:
        got = [r for r in pool.imap_unordered(sheet, T) if r is not None and len(r[0])]
    k, x, z, y, b = (np.concatenate([g[i] for g in got]) for i in range(5))
    k = np.array(ASK)[k]
    o = np.argsort(k, kind='stable')
    at = np.searchsorted(k[o], np.arange(len(H) + 1))
    np.savez(C.work('scan.npz'), at=at.astype('int32'), x=x[o], z=z[o], y=y[o], b=b[o], keys=named())
    n = np.diff(at)[ASK]
    print(len(k), 'returns;', int((n > 5).sum()), 'houses with more than 5')
    spires()


def spires():
    """The churches' highest returns, those within a tower's width of the very highest that is not alone in the air (a bird is), 25 m of its height."""
    import scan
    W = {}
    for h in H:
        if h['use'] == 730 or 'aznīc' in str(h['kind']):
            W.setdefault((int((h['at'][0] + C.E0) // 1000), int((C.N0 - h['at'][1]) // 1000)), []).append(h)
    out = {}
    for t, hs in sorted(W.items()):
        if not os.path.exists(os.path.join(C.SRC, 'laz', '%d_%d.laz' % t)):
            continue
        x, z, y, c = scan.points(*t)
        ok = (c != 7) & (c != 18)
        x, z, y = x[ok], z[ok], y[ok]
        for h in hs:
            b = h['g'].bounds
            m = np.flatnonzero((x > b[0]) & (x < b[2]) & (z > b[1]) & (z < b[3]) & (y > h['y'] + 12))
            q = np.stack([x[m], z[m], y[m]], 1).astype(float)[shapely.contains_xy(h['g'], x[m], z[m])]
            q = q[np.argsort(-q[:, 2])]
            for p in q[:6]:
                n = (np.hypot(q[:, 0] - p[0], q[:, 1] - p[1]) < 3) & (q[:, 2] <= p[2]) & (q[:, 2] > p[2] - 25)
                if (q[n, 2] > p[2] - 5).sum() > 2:
                    out[h['key']] = q[n]
                    break
    pickle.dump(out, open(C.work('spires.pkl'), 'wb'))
    print(len(out), 'churches with their towers\' tops')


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
        R.SCAN = {k: q[k] for k in ('at', 'x', 'z', 'y', 'b') if k in q}
        R.SCAN.setdefault('b', np.zeros(len(R.SCAN['x']), bool))
    else:
        if sys.argv[1:2] != ['scan']:
            print('no scan of these houses: run  roofs.py scan  first (those the models do not know get a roof by their use)', flush=True)
        R.SCAN = dict(at=np.zeros(len(H) + 1, 'int32'), x=np.zeros(0, 'f4'), z=np.zeros(0, 'f4'), y=np.zeros(0, 'f4'), b=np.zeros(0, bool))
    models()
    if os.path.exists(C.work('spires.pkl')):
        SPIRE.update(pickle.load(open(C.work('spires.pkl'), 'rb')))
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
