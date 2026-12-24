#!/usr/bin/env python3
"""The city's own 3D models of its houses (Rīgas apkaimju LOD2 modeļi, CC BY 4.0, from the scan of 2021 and 2022) as clean flat pieces of roof.

    python3 -I tools/riga/lod2.py [neighbourhood ...]     (2 processes, 1.6 GB, 22 minutes on a busy machine; after fetch.py, once; writes RIGA_SRC/work/lod2.pkl)

A list, a building each: p [(shape, (a, b, c)), ...] the pieces of its roof seen from above, y = a x + b z + c over each; foot, top its lowest
and highest point; of its neighbourhood. The models are drawn by hand and closed, walls and underside with them, ten to thirty thousand triangles
for a big one. Here:
  - every face that looks up is laid on the map and the map cut along all their edges; each spot takes the highest face over it, so nothing lies
    over anything else
  - neighbours in one plane become one piece (a few centimetres), and what is too small to see (under half a square metre, strips of a hand's
    width) goes to the neighbour it costs least: `join`, by how much room the change takes up. A spire's narrow steep sides cost much, so they stay
  - the line between two slopes is put where the two planes meet (`settle`), corners on a straight line are left out
tools/riga/roofs.py goes on with the same tools for each house of the map.
"""
import glob
import heapq
import math
import os
import pickle
import re
import struct
import sys
import time
from multiprocessing import get_context

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

GRID = 0.01


# ---------------------------------------------------------------- the files
def layer_of(h):
    """All shapes of one neighbourhood's file (a list of WKB). Some say they hold flat polygons and hold a mix: those are asked for as a collection."""
    import pyogrio
    try:
        return pyogrio.raw.read(h, layer=0)[2]
    except pyogrio.errors.GeometryError:
        pass
    names = [x.decode() for x in re.findall(rb'[A-Za-z0-9_]{4,60}', open(h + '/a00000001.gdbtable', 'rb').read()) if not x.startswith(b'GDB_')]
    why = ''
    f = C.work(f'lod2-{os.getpid()}.vrt')
    try:
        for n in names:
            open(f, 'w').write(f"<OGRVRTDataSource><OGRVRTLayer name='x'><SrcDataSource>{h}</SrcDataSource><SrcLayer>{n}</SrcLayer><GeometryType>wkbGeometryCollection25D</GeometryType></OGRVRTLayer></OGRVRTDataSource>")
            try:
                return pyogrio.raw.read(f)[2]
            except Exception as e:
                why = str(e)[:150]
    finally:
        if os.path.exists(f):
            os.remove(f)
    raise RuntimeError(f'{h}: {names[:12]} {why}')


def rings(b):
    """One model's faces: [corners x, y, z in the game's metres], each once round (no corner twice)."""
    out, o = [], 0

    def geom(o):
        t, n = struct.unpack_from('<II', b, o + 1)
        t = (t & 0xffff) % 1000
        o += 9
        if t in (3, 17):
            for k in range(n):
                m = struct.unpack_from('<I', b, o)[0]
                if k == 0:
                    out.append(np.frombuffer(b, '<f8', m * 3, o + 4).reshape(-1, 3))
                o += 4 + m * 24
            return o
        for _ in range(n):
            o = geom(o)
        return o
    geom(o)
    n = np.array([len(r) for r in out])
    v = np.concatenate(out)
    v = np.stack([v[:, 0] - C.E0, v[:, 2] - C.H0, C.N0 - v[:, 1]], 1)
    return v, n


def faces_up(b):
    """The faces of a model that look up: corner list, how many corners each (the last the same as the first), their planes; its foot and top."""
    v, n = rings(b)
    at = np.r_[0, np.cumsum(n)]
    k = np.repeat(np.arange(len(n)), n)
    last = np.zeros(len(v), bool)
    last[at[1:] - 1] = True
    o = v.mean(0)
    p = v - o
    q = np.roll(p, -1, 0)
    cr = np.cross(p, q)
    cr[last] = 0
    N = np.stack([np.bincount(k, cr[:, i], len(n)) for i in range(3)], 1) / 2
    mid = np.stack([np.bincount(k[~last], p[~last, i], len(n)) for i in range(3)], 1) / np.maximum(n - 1, 1)[:, None]
    if (N * mid).sum() < 0:                                # (which way round a file draws its faces: a closed body has room inside)
        N = -N
    up = (N[:, 1] > 2e-3) & (N[:, 1] > 0.004 * np.linalg.norm(N, axis=1))
    a, c = -N[up, 0] / N[up, 1], -N[up, 2] / N[up, 1]
    mid = mid[up] + o
    pl = np.stack([a, c, mid[:, 1] - a * mid[:, 0] - c * mid[:, 2]], 1)
    return v[up[k]], n[up], pl, float(v[:, 1].min()), float(v[:, 1].max())


# ---------------------------------------------------------------- a map of flat pieces
def cut(lines, shapes, planes, inside=None):
    """The map cut along all lines: its pieces, and the plane of the highest shape over each (nan where there is none)."""
    m = shapely.union_all(lines, grid_size=GRID)
    f = np.array(shapely.get_parts(shapely.polygonize([m])))
    f = f[shapely.area(f) > 1e-5] if len(f) else f
    if not len(f):
        return f, np.zeros((0, 3))
    pt = shapely.point_on_surface(f)
    if inside is not None:
        ok = shapely.intersects(inside, pt)
        f, pt = f[ok], pt[ok]
    x, z = shapely.get_x(pt), shapely.get_y(pt)
    i, j = shapely.STRtree(shapes).query(pt, predicate='intersects')
    y = planes[j, 0] * x[i] + planes[j, 1] * z[i] + planes[j, 2]
    o = np.lexsort((y, i))
    pl = np.full((len(f), 3), np.nan)
    pl[i[o]] = planes[j[o]]                                # (the highest comes last and stays)
    return f, pl


def corners(f):
    """The corners of a list of shapes as numbers: xy, for each corner of each ring (without its last) its shape, its number and the next one's."""
    f = shapely.orient_polygons(f)
    r, k = shapely.get_rings(f, return_index=True)
    c, i = shapely.get_coordinates(r, return_index=True)
    key = np.round(c * 1000).astype('int64')
    key = key[:, 0] * (1 << 32) + key[:, 1]
    _, first, num = np.unique(key, return_index=True, return_inverse=True)
    num = num.ravel()
    last = np.r_[i[1:] != i[:-1], True]
    a = np.flatnonzero(~last)
    return c[first], k[i[a]], num[a], num[a + 1], i[a]


def moments(xy, f, a, b, n):
    """For n shapes the sums over their ground of [x, z, 1] times itself: (n, 3, 3)."""
    p, q = xy[a], xy[b]
    w = p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]
    s = lambda v: np.bincount(f, v, n)
    A = s(w) / 2
    X, Z = s(w * (p[:, 0] + q[:, 0])) / 6, s(w * (p[:, 1] + q[:, 1])) / 6
    XX = s(w * (p[:, 0] ** 2 + p[:, 0] * q[:, 0] + q[:, 0] ** 2)) / 12
    ZZ = s(w * (p[:, 1] ** 2 + p[:, 1] * q[:, 1] + q[:, 1] ** 2)) / 12
    XZ = s(w * (p[:, 0] * q[:, 1] + 2 * p[:, 0] * p[:, 1] + 2 * q[:, 0] * q[:, 1] + q[:, 0] * p[:, 1])) / 24
    M = np.stack([np.stack([XX, XZ, X], 1), np.stack([XZ, ZZ, Z], 1), np.stack([X, Z, A], 1)], 1)
    sg = np.sign(A)
    return M * np.where(sg == 0, 1, sg)[:, None, None]


def join(f, pl, most, tower=None, thin=0.12):
    """Neighbours made one, the cheapest first, until the next would cost more than `most`. What it costs: the room between the old roof and the
    new (cubic metres), much less where the two differ by centimetres only, less for what is narrow (a wall's top, a chimney), more for what
    stands high over the rest (`tower`: over that height). A shape without a plane goes to the neighbour with the longest common edge.
    -> the number of its new piece for each shape, the new pieces' planes."""
    n = len(f)
    xy, k, a, b, _ = corners(f)
    o = xy.mean(0)
    xy = xy - o
    M = moments(xy, k, a, b, n)
    p = pl.copy()
    p[:, 2] += pl[:, 0] * o[0] + pl[:, 1] * o[1]
    # who lies beside whom, along how many metres
    l = np.hypot(*(xy[a] - xy[b]).T)
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    e = lo.astype('int64') * len(xy) + hi
    s = np.argsort(e, kind='stable')
    same = np.flatnonzero(e[s][1:] == e[s][:-1])
    near = [{} for _ in range(n)]
    for u, v, w in zip(k[s[same]].tolist(), k[s[same + 1]].tolist(), l[s[same]].tolist()):
        if u != v:
            near[u][v] = near[u].get(v, 0.0) + w
            near[v][u] = near[v].get(u, 0.0) + w
    A = M[:, 2, 2].tolist()
    P = np.bincount(k, l, n).tolist()
    M = [m for m in M]
    own = [None if not np.isfinite(q[0]) else q for q in p]
    B = [None if q is None else m @ q for m, q in zip(M, own)]
    E = [None if q is None else float(q @ b_) for q, b_ in zip(own, B)]
    to = list(range(n))
    turn = [0] * n

    def wide(i):
        return 2 * A[i] / max(P[i], 1e-6)

    def weight(i, slope, up):
        w = wide(i)
        r = min(1.0, (w / 0.6) ** 2)
        if slope > 1.7 and w > thin:
            r = max(r, 0.6)
        if w < thin:
            r = 0.02
        return r * (5.0 if up else 1.0)

    def into(i, j):
        """What it costs to lay i in j's plane."""
        q = own[j]
        e_ = max(0.0, E[i] - 2 * float(q @ B[i]) + float(q @ (M[i] @ q)))
        d = math.sqrt(e_ / A[i])
        y = B[i][2] / A[i]
        up = tower is not None and y > tower
        # (a chimney, a box of machines: small, stands in the middle of one roof and as far over it all round, where a dormer runs into it)
        box = 0.2 if A[i] < 6 and len(near[i]) == 1 and not up and P[i] - near[i].get(j, 0.0) < 0.05 * P[i] and y - float(q @ M[i][2]) / A[i] > 0.93 * d else 1.0
        return A[i] * d * min(1.0, (d / 0.25) ** 2) * weight(i, math.hypot(own[i][0], own[i][1]), up) * box

    def level(i):
        """A flat piece's height, or None."""
        q = own[i]
        return B[i][2] / A[i] if q is not None and abs(q[0]) + abs(q[1]) < 0.08 else None

    def sunk(i, j):
        """Is i a flat roof behind a parapet, j that parapet? (All round it stands higher, by 1.5 m at most: nobody on the ground sees it.)"""
        a, b_ = level(i), level(j)
        if a is None or b_ is None or not 0.1 < b_ - a < 1.5 or near[i][j] < 0.5 * P[i] or sum(near[i].values()) < 0.92 * P[i]:
            return False
        return all(own[w] is None or B[w][2] / A[w] > a + 0.1 for w in near[i])

    def price(i, j):
        """(cost, plane) of the two as one; plane None: i's ground in j's plane, 1: j's in i's."""
        if own[i] is None or own[j] is None:
            return -near[i][j], None if own[i] is None else 1
        if sunk(i, j):
            return 0.1, None
        if sunk(j, i):
            return 0.1, 1
        if A[i] > A[j]:
            i, j, swap = j, i, True
        else:
            swap = False
        best = into(i, j), 1 if swap else None
        # one plane through both
        m, b_, e_ = M[i] + M[j], B[i] + B[j], E[i] + E[j]
        try:
            q = np.linalg.solve(m, b_)
        except np.linalg.LinAlgError:
            return best
        t = A[i] + A[j]
        d = math.sqrt(max(0.0, e_ - float(q @ b_)) / t)
        y = b_[2] / t
        up = tower is not None and y > tower
        v = t * d * min(1.0, (d / 0.25) ** 2) * (5.0 if up else 1.0)
        return (v, q) if v < best[0] else best
    heap = []

    def push(i, j):
        v, q = price(i, j)
        if v <= most:
            heapq.heappush(heap, (v, i, j, turn[i], turn[j], len(heap), q))
    for i in range(n):
        for j in near[i]:
            if i < j:
                push(i, j)
    while heap:
        v, i, j, ti, tj, _, q = heapq.heappop(heap)
        if to[i] != i or to[j] != j or turn[i] != ti or turn[j] != tj:
            continue
        if q is None or isinstance(q, int):
            s_, b2 = (i, j) if q is None else (j, i)       # (s_ goes into b2 and lies in its plane from now on)
            pq = own[b2]
            if pq is not None:
                M[b2] = M[b2] + M[s_]
                add = M[s_] @ pq
                B[b2] = B[b2] + add
                E[b2] += float(pq @ add)
            else:
                M[b2] = M[b2] + M[s_]
        else:
            s_, b2 = (i, j) if A[i] < A[j] else (j, i)
            M[b2], B[b2], E[b2], own[b2] = M[i] + M[j], B[i] + B[j], E[i] + E[j], q
        common = near[i][j]
        A[b2] = A[i] + A[j]
        P[b2] = P[i] + P[j] - 2 * common
        to[s_] = b2
        turn[b2] += 1
        del near[b2][s_]
        for w, ln in near[s_].items():
            if w != b2:
                near[w].pop(s_)
                near[b2][w] = near[w][b2] = near[b2].get(w, 0.0) + ln
        near[s_] = {}
        for w in near[b2]:
            push(min(b2, w), max(b2, w))

    def root(i):
        while to[i] != i:
            i = to[i]
        return i
    r = np.array([root(i) for i in range(n)])
    ids, num = np.unique(r, return_inverse=True)
    q = np.array([own[i] if own[i] is not None else (np.nan,) * 3 for i in ids])
    q[:, 2] -= q[:, 0] * o[0] + q[:, 1] * o[1]
    return num.ravel(), q


def whole(f, num, n):
    """The shapes of each new piece put together."""
    s = np.argsort(num, kind='stable')
    at = np.searchsorted(num[s], np.arange(n + 1))
    out = []
    for i in range(n):
        g = f[s[at[i]:at[i + 1]]]
        q = g[0] if len(g) == 1 else shapely.coverage_union_all(g)
        if q.geom_type != 'Polygon':
            q = shapely.union_all(g)
            if q.geom_type != 'Polygon':
                q = max(shapely.get_parts(q), key=lambda r: r.area)
        out.append(q)
    return np.array(out, object)


def straight(f, tol, edge=True):
    """The pieces without the corners nobody would miss, what two share the same on both sides."""
    try:
        q = shapely.coverage_simplify(f, tol, simplify_boundary=edge)
    except shapely.errors.GEOSException:
        return f
    return q if (shapely.get_type_id(q) == 3).all() and not shapely.is_empty(q).any() else f


def settle(f, pl, far=1.2):
    """Every corner moved to where the slopes round it meet (`far` metres at most, twice that between two pieces that meet along most of their
    line: the notch a chimney left in a ridge): on the outline only along it, a corner of the outline not at all."""
    xy, k, a, b, r = corners(f)
    n = len(xy)
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    e = lo.astype('int64') * n + hi
    u, cnt = np.unique(e, return_counts=True)
    rim = u[cnt == 1]
    out = [[] for _ in range(n)]
    for t in rim.tolist():
        out[t // n].append(t % n)
        out[t % n].append(t // n)
    who = [[] for _ in range(n)]
    for i, j in zip(a.tolist(), k.tolist()):
        who[i].append(j)
    # two pieces' common line: how much of it lies where their planes meet
    s = np.argsort(e, kind='stable')
    t = np.flatnonzero(e[s][1:] == e[s][:-1])
    u, v = k[s[t]], k[s[t + 1]]
    m = (xy[a[s[t]]] + xy[b[s[t]]]) / 2
    g = pl[u] - pl[v]
    off = np.abs(g[:, 0] * m[:, 0] + g[:, 1] * m[:, 1] + g[:, 2]) / np.maximum(np.hypot(g[:, 0], g[:, 1]), 0.04)
    crease = {}
    for i, j, q, l in zip(u.tolist(), v.tolist(), (off < 0.4).tolist(), np.hypot(*(xy[a[s[t]]] - xy[b[s[t]]]).T).tolist()):
        c = crease.setdefault((min(i, j), max(i, j)), [0.0, 0.0])
        c[q] += l
    new = xy.copy()
    for i in range(n):
        w = who[i]
        if len(w) < 2 or len(out[i]) not in (0, 2):
            continue
        x, z = xy[i]
        q = pl[w]
        y = q[:, 0] * x + q[:, 1] * z + q[:, 2]
        d = None
        if out[i]:
            u1, u2 = xy[out[i][0]] - xy[i], xy[out[i][1]] - xy[i]
            l1, l2 = math.hypot(*u1), math.hypot(*u2)
            if abs(u1[0] * u2[1] - u1[1] * u2[0]) > 0.05 * l1 * l2 or u1 @ u2 > 0:
                continue
            d = u1 / l1
        # pairs of planes that nearly touch here
        rows, rhs = [], []
        for s in range(len(w)):
            for t in range(s + 1, len(w)):
                g = q[s] - q[t]
                l = math.hypot(g[0], g[1])
                h = y[s] - y[t]
                c = crease.get((min(w[s], w[t]), max(w[s], w[t])), (1.0, 0.0))
                if l > 0.04 and abs(h) < far * l * (2.0 if c[1] > c[0] else 0.8):
                    rows.append(g[:2] / l)
                    rhs.append(-h / l)
        if not rows:
            continue
        R, h = np.array(rows), np.array(rhs)
        if d is not None:
            c = R @ d
            m = float((c * h).sum() / ((c * c).sum() + 0.02)) if (c * c).sum() > 0.1 else 0.0
            if m > 0:
                m = min(m, l1 * 0.95)
            else:
                m = max(m, -l2 * 0.95)
            v = d * m
        else:
            v = np.linalg.solve(R.T @ R + np.eye(2) * 0.01, R.T @ h)
        if math.hypot(*v) <= 2 * far:
            new[i] = xy[i] + v
    if not np.any(new != xy):
        return f
    for part in (1.0, 0.5):
        g = rebuilt(xy + (new - xy) * part, k, a, r)
        if g is not None and shapely.is_valid(g).all() and shapely.coverage_is_valid(g) and abs(shapely.area(g).sum() - shapely.area(f).sum()) < 0.02 * shapely.area(f).sum() + 0.2:
            return g
    return one_by_one(f, xy, new, k, a, r)


def rebuilt(xy, k, a, r):
    """The pieces again from their corners' numbers."""
    at = np.flatnonzero(np.r_[True, r[1:] != r[:-1]])
    end = np.r_[at[1:], len(r)]
    out, cur = [], None
    for s, e in zip(at.tolist(), end.tolist()):
        c = xy[a[s:e]]
        if cur != k[s]:
            out.append([c, []])
            cur = k[s]
        else:
            out[-1][1].append(c)
    try:
        return np.array([shapely.Polygon(e, h) for e, h in out] + [None], object)[:-1]
    except (ValueError, shapely.errors.GEOSException):
        return None


def one_by_one(f, xy, new, k, a, r):
    """Where all corners moved together would fold a piece: each by itself, those that fold one stay."""
    moved = np.flatnonzero((new != xy).any(1))
    if len(moved) > 400:
        return f
    now = xy.copy()
    who = {}
    for i, j in zip(a.tolist(), k.tolist()):
        who.setdefault(i, set()).add(j)
    sel = {}
    for j in range(len(f)):
        sel[j] = np.flatnonzero(k == j)

    def ok(js):
        for j in js:
            s = sel[j]
            g = rebuilt(now, k[s], a[s], r[s])
            if g is None or not g[0].is_valid:
                return False
        return True
    for i in moved.tolist():
        now[i] = new[i]
        if not ok(who.get(i, ())):
            now[i] = xy[i]
    g = rebuilt(now, k, a, r)
    return g if g is not None and shapely.is_valid(g).all() and shapely.coverage_is_valid(g) else f


def fewer(f, pl, most, tower=None, thin=0.12):
    """Pieces and planes joined. Those without a plane that lie by themselves are left out."""
    num, q = join(f, pl, most, tower, thin)
    ok = np.isfinite(q[:, 0])
    return whole(f, num, len(q))[ok], q[ok]


def lines(g, q, tol=0.12, edge=True, far=1.2, inner=0.0):
    """The lines of joined pieces settled and straightened (`inner`: those between two pieces more than the outline)."""
    if len(g) > 1:
        g = straight(g, tol, edge)
        g = settle(g, q, far)
        if inner:
            g = straight(g, inner, False)
        return straight(g, tol, edge)
    return np.array([shapely.simplify(g[0], tol * 0.5 if edge else 0.01)], object) if len(g) else g


def one_plane(f, pl):
    """Neighbours that lie in the very same plane as one."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    xy, k, a, b, _ = corners(f)
    e = np.minimum(a, b).astype('int64') * len(xy) + np.maximum(a, b)
    s = np.argsort(e, kind='stable')
    t = np.flatnonzero(e[s][1:] == e[s][:-1])
    i, j = k[s[t]], k[s[t + 1]]
    m = (pl[i] == pl[j]).all(1)
    n, num = connected_components(coo_matrix((np.ones(m.sum()), (i[m], j[m])), shape=(len(f), len(f))), directed=False)
    if n == len(f):
        return f, pl
    q = np.empty((n, 3))
    q[num] = pl
    return whole(f, num, n), q


def kept(f, pl, lo, hi):
    """The planes that stay between a building's lowest and highest point over their own shape. (A nearly upright face that was given its neighbours'
    ground stands a hundred metres over them.) The others are laid anew through their corners' heights, cut off there."""
    c, i = shapely.get_coordinates(f, return_index=True)
    y = pl[i, 0] * c[:, 0] + pl[i, 1] * c[:, 1] + pl[i, 2]
    out = np.zeros(len(f), bool)
    out[i[(y > hi + 0.3) | (y < lo - 0.3)]] = True
    if not out.any():
        return pl
    pl = pl.copy()
    for k in np.flatnonzero(out):
        q, v = c[i == k], np.clip(y[i == k], lo, hi)
        o = q.mean(0)
        A = np.concatenate([q - o, np.ones((len(q), 1))], 1)
        p = np.linalg.solve(A.T @ A + np.diag([1e-3, 1e-3, 0.0]), A.T @ v)
        w = A @ p
        if w.max() > hi + 0.3 or w.min() < lo - 0.3 or math.hypot(p[0], p[1]) > 12:
            p = np.array([0.0, 0.0, float(np.median(v))])
        pl[k] = p[0], p[1], p[2] - p[0] * o[0] - p[1] * o[1]
    return pl


def model(b):
    """One building of the city's: dict(p, foot, top) and how many faces it had, or None."""
    v, n, pl, foot, top = faces_up(b)
    if not len(n):
        return None, 0
    c = np.round(v[:, [0, 2]] / GRID) * GRID
    k = np.repeat(np.arange(len(n)), n)
    rg = shapely.linearrings(c, indices=k, handle_nan='allow')
    f = shapely.polygons(rg)
    last = np.r_[k[1:] != k[:-1], True]
    i = np.flatnonzero(~last)
    e = np.concatenate([c[i], c[i + 1]], 1)
    flip = (e[:, 0] > e[:, 2]) | (e[:, 0] == e[:, 2]) & (e[:, 1] > e[:, 3])
    e[flip] = e[flip][:, [2, 3, 0, 1]]
    e = np.unique(np.round(e, 3), axis=0)
    e = e[(e[:, :2] != e[:, 2:]).any(1)]
    ln = shapely.linestrings(e.reshape(-1, 2, 2))
    bad = ~shapely.is_valid(f)
    f[bad] = shapely.make_valid(f[bad])
    g, p = cut(ln, f, pl)
    if not len(g):
        return None, len(n)
    none = ~np.isfinite(p[:, 0])
    if none.any():                                         # (a crack between two faces is roof, a yard is none)
        w = 2 * shapely.area(g) / shapely.length(g)
        keep = ~none | (w < 0.06)
        g, p = g[keep], p[keep]
    if not np.isfinite(p[:, 0]).any():
        return None, len(n)
    A = shapely.area(g)
    ok = np.isfinite(p[:, 0])
    m = shapely.point_on_surface(g)
    y = p[:, 0] * shapely.get_x(m) + p[:, 1] * shapely.get_y(m) + p[:, 2]
    o = np.argsort(y[ok])
    half = np.cumsum(A[ok][o])
    mid = float(y[ok][o][np.searchsorted(half, half[-1] / 2)])
    g, p = fewer(g, p, 0.12, mid + 7)
    g = lines(g, p)
    p = kept(g, p, foot, top)
    return dict(p=[(s, tuple(float(v_) for v_ in q)) for s, q in zip(g, p)], foot=foot, top=top), len(n)


def one(h):
    name = os.path.basename(os.path.dirname(h))[:-5]
    out, told = [], [0, 0, 0, 0]
    t0 = time.time()
    for w in layer_of(h):
        if w is None:
            continue
        w = bytes(w)
        try:
            m, n = model(w)
        except (shapely.errors.GEOSException, np.linalg.LinAlgError, ValueError, IndexError) as e:
            told[3] += 1
            print(name, 'a model left out:', type(e).__name__, str(e)[:80], flush=True)
            continue
        told[0] += n
        if m and m['p']:
            m['of'] = name
            out.append(m)
            told[1] += len(m['p'])
            told[2] += sum(len(shapely.get_coordinates(s)) - 3 for s, _ in m['p'])
    return name, out, told, time.time() - t0


def main():
    F = glob.glob(f'{C.SRC}/lod2/*_lod2/*.gdb')
    if sys.argv[1:]:
        F = [f for f in F if os.path.basename(os.path.dirname(f))[:-5] in sys.argv[1:]]
    size = lambda h: sum(os.path.getsize(q) for q in glob.glob(h + '/*'))
    out, tot = [], np.zeros(4, int)
    with get_context('fork').Pool(2, maxtasksperchild=4) as pool:
        for name, m, t, s in pool.imap_unordered(one, sorted(F, key=size, reverse=True)):
            out += m
            tot += t
            print(f'{name}: {len(m)} buildings, {t[0]} faces up -> {t[1]} pieces, {t[2]} triangles, {s:.0f} s', flush=True)
    f = C.work('lod2.pkl' if not sys.argv[1:] else 'lod2-part.pkl')
    pickle.dump(out, open(f, 'wb'), 5)
    n = np.array([len(m['p']) for m in out])
    print(len(out), 'buildings,', tot[0], 'faces that look up ->', tot[1], 'pieces,', tot[2], 'triangles; pieces a building', np.percentile(n, [10, 50, 90, 99, 100]), '; left out', tot[3])


if __name__ == '__main__':
    main()
