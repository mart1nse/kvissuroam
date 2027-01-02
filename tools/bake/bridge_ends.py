#!/usr/bin/env python3
"""Every street runs smoothly onto its bridges and off them again (Martin, 24 Dec 2026: "also roads going smoothly onto bridge and back").

    python3 tools/bake/bridge_ends.py city=<folder of public/data> [box=x0,z0,x1,z1] [look]        (under a minute for a big city)

A bridge's top is a ribbon with heights of its own and the street beside it is the ground, and the two were measured apart: at nearly every
end the bridge lay 10 to 25 cm over or under its street, or met it at another slope or tilt, and the ground, which falls away under the
bridge, took one of a car's wheels down where the end is cut askew. So the ground is drawn anew there, on the finished squares:
  - under the bridge's last metres it comes up to just below the bridge's top, so there is ground right up to the edge;
  - from the edge on, over the carriageway of every street that goes on from there (and of those that meet it), it leaves at the bridge's
    own height, slope and tilt and eases into what was there: the surface that bends least, held to the old ground the more the farther
    off it is. How far that goes (5 to 18 m, felt to about three times that) follows from how much there is to make up;
  - the verge goes along and fades out over a few metres.
Nothing else is touched: no bridge's height, no street that goes by lower down, nothing round a timed lap or another track (KEEP).
`look` only says what would change. It can be run again: a second run moves next to nothing. `node tools/bridge-ends-test.mjs city=...`
walks every lane over every end and says what a car would feel.
"""
import glob
import gzip
import json
import math
import os
import struct
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import shapely
import shapely.ops

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
CITY = ARG.get('city', '')
DIR = [os.path.join(ROOT, 'public', 'data', CITY)] + {'tapa': [os.path.join(ROOT, 'public', 'data', 'tln')], 'rongu': [os.path.join(ROOT, 'public', 'data')]}.get(CITY, [])
S, G0, N = 640, -800, 321
BIG = 1.3                                                 # m: more than this between a bridge and its street is another fault
BEND = 0.0075                                             # how much a street's slope may change a metre (0.3 of a per cent in 40 cm)
DIVE = 2.4                                                # m: a street that far under a bridge's top on both sides of it goes under it
NOT = ('Rada', 'Raudtee', 'Kergliiklustee')


def lap(name, by):
    v = json.load(open(f'{ROOT}/src/race/{name}.json'))
    return shapely.LineString([p[:2] for p in v['pts']]).buffer(by)


def spans(town, by):
    """The bridges of a town attached to a city (src/world/attached.js), with the ground round them: the city's own list has none of them, though the town's squares lie among its own."""
    return [shapely.LineString([p[:2] for p in d['pts']]).buffer(d['hw'] + by) for d in json.load(open(f'{ROOT}/public/data/{town}/vectors.json'))['decks']]


def tubes():
    """Helsinki's road tunnels and the open cuttings before them: tools/hel/tunnels.py laid that ground."""
    f, out = f'{ROOT}/src/world/hel/tunnels.json', []
    for t in json.load(open(f))['tubes'] if os.path.exists(f) else []:
        P = np.array([p[:2] for p in t['st']])
        a, b = (P[0] - P[1]) / np.hypot(*(P[0] - P[1])), (P[-1] - P[-2]) / np.hypot(*(P[-1] - P[-2]))
        out.append(shapely.LineString([P[0] + a * 36, *P, P[-1] + b * 36]).buffer(max(max(-p[3], p[4]) for p in t['st']) + 3, cap_style='flat'))
    return out


KEEP = {
    '': lambda: [lap('track', 60), lap('raadi', 60), lap('dragpath', 60), lap('ermland', 60), lap('vanamoisa', 60), shapely.Point(2738.9, 1050.6).buffer(950)] + spans('rongu', 40),                  # (the four laps; the ERM jump: its hall and all a car may come down on)
    'tln': lambda: [lap('pirita', 150), lap('velopath', 150), lap('tapacross', 60)] + spans('tapa', 40),
    'hel': lambda: [shapely.box(-450, -8800, 550, -8000)] + [shapely.box(G0 + a * S, G0 + b * S, G0 + a * S + S, G0 + b * S + S) for a, b in ((2, 14), (3, 13), (3, 14), (4, 13), (1, -12), (0, -12), (0, -13), (1, -13))] + tubes(),
    'hml': lambda: [lap('ahvenisto', 60)],
    'prn': lambda: [lap('audru', 350), lap('audrurx', 350), shapely.Point(2827.5, -2791.2).buffer(45)],       # (the highway's two carriageways by the Jänesselja path, a metre apart in height: street_kinks.py lays them)
    'rpl': lambda: [lap('rapla', 320), lap('raplasm', 320)],
    'tapa': lambda: [lap('tapacross', 60)],
    'riga': lambda: [lap('bikernieki', 60), shapely.Polygon(json.load(open(f'{ROOT}/tools/riga/track.json'))).buffer(10)] + [shapely.box(G0 + a * S, G0 + b * S, G0 + a * S + S, G0 + b * S + S) for a, b in ((12, -3), (12, -2), (13, -3), (13, -2), (13, -1))],
}


# ------------------------------------------------------------------ the squares
class Square:
    def __init__(s, k, file=None):
        s.k, s.x0, s.z0, s.moved = k, G0 + k[0] * S, G0 + k[1] * S, False
        s.file = file or next((f for f in ('%s/sec/%d_%d.kvs' % (d, *k) for d in DIR) if os.path.exists(f)), None)
        if s.file:
            s.b = gzip.open(s.file).read()
            s.H = np.frombuffer(s.b, '<u2', N * N, 32).reshape(N, N) * 0.01 - 100
            s.was = s.H

    def write(s):
        """With the feet of the trees that stand on what moved."""
        b = bytearray(s.b)
        _, hn, sn, dn, nv, nt = struct.unpack_from('<4s5I', b)
        b[32:32 + hn * hn * 2] = np.clip(np.round((s.H + 100) / 0.01), 0, 65535).astype('<u2').tobytes()
        o = 32 + hn * hn * 2 + sn * sn + dn * dn + nv * 15
        if nt:
            t = np.frombuffer(bytes(b[o:o + nt * 24]), '<f4').reshape(-1, 6).copy()
            u, w = np.clip((t[:, 0] - s.x0) / 2, 0, 319.999), np.clip((t[:, 2] - s.z0) / 2, 0, 319.999)
            i, j = w.astype(int), u.astype(int)
            D, a, c = s.H - s.was, u - j, w - i
            d = (D[i, j] * (1 - a) + D[i, j + 1] * a) * (1 - c) + (D[i + 1, j] * (1 - a) + D[i + 1, j + 1] * a) * c
            t[:, 1] += np.where(np.abs(d) > 0.02, d, 0)
            b[o:o + nt * 24] = t.astype('<f4').tobytes()
        open(s.file, 'wb').write(gzip.compress(bytes(b), 6, mtime=0))


SQ = {}
LIDS = []                                                 # a street over a tunnel's trench goes on a lid (k 0 in the decks: Tartu, Tallinn, Pärnu): the trench under it stays as deep as it is


def lid(x, z):
    """The height of the lid over a point, or none."""
    return max((float(d.top(x, z)) for d in LIDS if d.box[0] <= x <= d.box[2] and d.box[1] <= z <= d.box[3] and shapely.contains_xy(d.shape, x, z)), default=None)



def square(k):
    if k not in SQ:
        SQ[k] = Square(k)
    return SQ[k]


def height(x, z):
    q = square((math.floor((x - G0) / S), math.floor((z - G0) / S)))
    if not q.file:
        return math.nan
    u, w = (x - q.x0) / 2, (z - q.z0) / 2
    i, j = min(int(w), N - 2), min(int(u), N - 2)
    a, b, H = u - j, w - i, q.H
    return float((H[i, j] * (1 - a) + H[i, j + 1] * a) * (1 - b) + (H[i + 1, j] * (1 - a) + H[i + 1, j + 1] * a) * b)


def heights(X, Z):
    """The same for many points."""
    X, Z = np.asarray(X, float), np.asarray(Z, float)
    out, a, b = np.full(X.shape, np.nan), np.floor((X - G0) / S).astype(int), np.floor((Z - G0) / S).astype(int)
    for k in set(zip(a.ravel().tolist(), b.ravel().tolist())):
        q = square(k)
        if q.file:
            m = (a == k[0]) & (b == k[1])
            u, w = (X[m] - q.x0) / 2, (Z[m] - q.z0) / 2
            i, j = np.minimum(w.astype(int), N - 2), np.minimum(u.astype(int), N - 2)
            f, g, H = u - j, w - i, q.H
            out[m] = (H[i, j] * (1 - f) + H[i, j + 1] * f) * (1 - g) + (H[i + 1, j] * (1 - f) + H[i + 1, j + 1] * f) * g
    return out


class Patch:
    """The nodes in a box, over the squares' edges."""

    def __init__(s, x0, z0, x1, z1):
        s.j0, s.i0, s.j1, s.i1 = math.floor((x0 - G0) / 2), math.floor((z0 - G0) / 2), math.ceil((x1 - G0) / 2), math.ceil((z1 - G0) / 2)
        s.h = np.full((s.i1 - s.i0 + 1, s.j1 - s.j0 + 1), np.nan)
        for q, a, b in s.each():
            s.h[a] = q.H[b]
        s.was = s.h.copy()
        s.X, s.Z = np.meshgrid(np.arange(s.j0, s.j1 + 1) * 2.0 + G0, np.arange(s.i0, s.i1 + 1) * 2.0 + G0)

    def each(s):
        n = N - 1
        for sz in range((s.i0 - 1) // n, s.i1 // n + 1):
            for sx in range((s.j0 - 1) // n, s.j1 // n + 1):
                q = square((sx, sz))
                oi, oj = sz * n, sx * n
                a0, a1, b0, b1 = max(s.i0, oi), min(s.i1, oi + n), max(s.j0, oj), min(s.j1, oj + n)
                if q.file and a1 >= a0 and b1 >= b0:
                    yield q, np.s_[a0 - s.i0:a1 - s.i0 + 1, b0 - s.j0:b1 - s.j0 + 1], np.s_[a0 - oi:a1 - oi + 1, b0 - oj:b1 - oj + 1]

    def put(s, lids=True):
        d = np.where(np.isfinite(s.h), s.h - s.was, 0)
        for l in LIDS if lids else ():
            x0, z0, x1, z1 = l.box
            if x1 >= s.X[0, 0] and x0 <= s.X[0, -1] and z1 >= s.Z[0, 0] and z0 <= s.Z[-1, 0]:
                f = shapely.contains_xy(l.shape, s.X, s.Z) & (d > 0)
                if f.any():
                    d[f & (s.was < l.top(s.X, s.Z) - 0.5)] = 0
        if np.abs(d).max() < 0.015:
            return 0.0
        for q, a, b in s.each():
            if np.abs(d[a]).max() > 0.004:
                if not q.moved:
                    q.moved, q.H = True, q.H.copy()
                q.H[b] = np.round(q.H[b] + d[a], 2)
        return float(np.abs(d).max())


# ------------------------------------------------------------------ the bridges
class Deck:
    """As the game reads it (onDeck in src/world/data.js): its ends reach 0.15 of their piece farther than their last point."""

    def __init__(s, d):
        s.d, P = d, np.asarray([[p[0], p[1], p[2], p[-1]] for p in d['pts']], float)
        W = np.asarray(d.get('ws') or [d['hw']] * len(P), float)
        a, b = P[0, :2] + (P[0, :2] - P[1, :2]) * 0.15, P[-1, :2] + (P[-1, :2] - P[-2, :2]) * 0.15
        s.P, s.W = P, W
        xy = np.r_[[a], P[1:-1, :2], [b]]
        t = np.gradient(xy, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        n = np.c_[-t[:, 1], t[:, 0]] * W[:, None]
        s.shape = shapely.Polygon(np.r_[xy + n, (xy - n)[::-1]]).buffer(0)
        s.box = s.shape.bounds
        s.line = shapely.LineString(xy)
        s.at = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
        s.t = t
        s.Y = np.asarray([p[2:] for p in d['pts']], float) if len(d['pts'][0]) > 4 else P[:, 2:]          # (a street's own bridge over an underpass has nine heights across, not two)

    def top(s, X, Z, on=False):
        """Its height at points; past an end it goes on as it was going (on: as steep as its last 5 m), or not."""
        p = shapely.points(X, Z)
        u = shapely.line_locate_point(s.line, p)
        i = np.clip(np.searchsorted(s.at, u) - 1, 0, len(s.at) - 2)
        q = shapely.get_coordinates(shapely.line_interpolate_point(s.line, u)).reshape(np.shape(X) + (2,))
        lat = (X - q[..., 0]) * -s.t[i][..., 1] + (Z - q[..., 1]) * s.t[i][..., 0]
        f = np.clip(0.5 - lat / (2 * np.interp(u, s.at, s.W)), -0.2, 1.2)
        m = s.Y.shape[1] - 1
        j = np.clip((f * m).astype(int), 0, m - 1)
        A = np.stack([np.interp(u, s.at, y) for y in s.Y.T])
        lo, hi = np.take_along_axis(A, j[None], 0)[0], np.take_along_axis(A, j[None] + 1, 0)[0]
        y = lo + (hi - lo) * (f * m - j)
        if on:
            for e in (0, -1):
                o = -s.t[0] if e == 0 else s.t[-1]
                c = shapely.get_coordinates(s.line)[e]
                over = (X - c[0]) * o[0] + (Z - c[1]) * o[1]
                r = min(5.0, s.at[-1])
                m = s.Y.mean(1)
                g = (m[e] - np.interp(r if e == 0 else s.at[-1] - r, s.at, m)) / r
                y = np.where((over > 0) & (u == (0 if e == 0 else s.line.length)), y + g * over, y)
        return y


def cut(g, a, b):
    return shapely.ops.substring(g, max(0, min(a, b)), min(g.length, max(a, b)))


def longer(q, m=2.9):
    """The line begun m metres sooner."""
    c = np.asarray(q.coords)
    p = np.asarray(q.interpolate(min(2.0, q.length)).coords[0])
    return shapely.LineString(np.r_[[c[0] - (p - c[0]) / max(np.hypot(*(p - c[0])), 1e-6) * m], c])


def parts(g):
    return [v for v in getattr(g, 'geoms', [g]) if v.geom_type == 'LineString' and v.length > 0.05]


def onward(L, W, tips, i, f, n=45.0, off=6):
    """The street on from an end of street i (f 0 its first, 1 its last), the straightest way: its points for n metres and more, and which streets it takes."""
    c = np.asarray(L[i].coords)[::1 if f else -1]
    out, seen = c, {int(i)}
    while n > 0:
        p, d, best = out[-1], out[-1] - out[-2], None
        for m in tips.query(shapely.Point(p), 'dwithin', 0.6):            # (tips: every street's two ends in turn)
            j = int(m) // 2
            if j in seen or abs(W[j] - W[i]) > off:
                continue
            q = np.asarray(L[j].coords)[::-1 if m % 2 else 1]
            a = (q[1] - q[0]) @ d / max(np.hypot(*(q[1] - q[0])) * np.hypot(*d), 1e-9)
            if a > 0.7 and (best is None or a > best[0]):
                best = a, j, q
        if best is None:
            break
        seen.add(best[1])
        out, n = np.r_[out, best[2][1:]], n - L[best[1]].length
    return out[len(c):], seen


class City:
    def __init__(s, lids=False):
        v = json.load(open(f'{DIR[0]}/vectors.json'))
        R = list(v['roads'])
        for d in DIR:
            for f in sorted(glob.glob(f'{d}/sv/*.json')):
                if d == DIR[0] or not os.path.exists(f'{DIR[0]}/sv/{os.path.basename(f)}'):
                    R += json.load(open(f)).get('roads') or []
        s.D = [Deck(d) for d in v['decks'] if d['k'] == 1 and not d.get('mend') == 'no']
        LIDS[:] = [Deck(d) for d in v['decks'] if d['k'] == 0]
        ALL = [r for r in R if len(r['pts']) > 1]
        R = s.dive(ALL)
        R = [r for r in R if r['type'] not in NOT and r['w'] >= 3 and r.get('e', 0) != -1]
        s.R, s.L = R, np.array([shapely.LineString([p[:2] for p in r['pts']]) for r in R], object)
        s.w = np.array([r['w'] for r in R], float)
        s.D += LIDS if lids else []                                                    # (a street runs onto a lid and off it as onto a bridge)
        U = [r for r in ALL if r.get('e', 0) != 1] + [r for r in s.dug]
        s.under = [(shapely.LineString([p[:2] for p in r['pts']]), r['w']) for r in U]
        s.dug = [r.get('e', 0) == -1 for r in U]          # (which of them are a tunnel's)
        s.ut = shapely.STRtree([l for l, _ in s.under])
        s.keep = shapely.union_all(KEEP.get(CITY, lambda: [])()).buffer(0.1)          # (the nodes on its edge too)
        s.rt, s.dt = shapely.STRtree(s.L), shapely.STRtree([d.shape for d in s.D])
        ends = [(shapely.Point(l.coords[e]), i) for i, l in enumerate(s.L) for e in (0, -1)]
        s.ends, s.et = ends, shapely.STRtree([p for p, _ in ends])

    def dive(s, R):
        """The map calls few streets under a bridge so (e -1). One that lies far under its top on both sides and is no way up onto it goes under it: that
        much of it is given out as such, or its underpass would be filled in to meet the bridge (Veneküla kogujatee; Järveküla-Jüri tee before its tunnel's mouth, which the lid reaches out over)."""
        low = [i for i, r in enumerate(R) if r.get('e', 0) != 1]
        L = np.array([shapely.LineString([p[:2] for p in R[i]['pts']]) for i in low], object)
        W = [R[i]['w'] for i in low]
        E = [shapely.Point(l.coords[f]) for l in L for f in (0, -1)]
        tl, te, cuts = shapely.STRtree(L), shapely.STRtree(E), {}
        up = shapely.STRtree([shapely.Point(r['pts'][f][:2]) for r in R if r.get('e', 0) == 1 for f in (0, -1)])

        roofs = shapely.union_all([d.shape for d in s.D + LIDS])
        for d in s.D + LIDS:
            for i in tl.query(d.shape, 'intersects'):
                r = R[low[i]]
                if r['type'] == 'Raudtee' or r['w'] < 2 or r.get('e', 0) == -1:
                    continue
                (a, sa), (b, sb) = onward(L, W, te, i, 0), onward(L, W, te, i, 1)
                g = shapely.LineString(np.r_[a[::-1], np.asarray(L[i].coords), b])
                x = max(parts(g.intersection(d.shape)), key=lambda q: q.length, default=None)
                if x is None:
                    continue
                u0, u1 = sorted((g.project(shapely.Point(x.coords[0])), g.project(shapely.Point(x.coords[-1]))))
                near = [sorted((g.project(shapely.Point(q.coords[0])), g.project(shapely.Point(q.coords[-1])))) for q in parts(g.intersection(roofs))]
                for _ in near:                                            # (what lies over it side by side, a carriageway each, is one bridge here)
                    for q0, q1 in near:
                        if q0 < u1 + 9 and q1 > u0 - 9:
                            u0, u1 = min(u0, q0), max(u1, q1)
                top, sides = float(np.mean(d.top(*np.asarray(x.coords).T))), 0
                for u, o in ((u0, -1), (u1, 1)):
                    room = u if o < 0 else g.length - u
                    if room < 6:                                          # (it ends there: at the bridge's own street it goes up)
                        if up.query(g.interpolate(u + o * room), 'dwithin', 0.6).size and not any(R[low[j]].get('e', 0) == -1 for j in sa | sb):
                            sides = -9
                        continue
                    y = [height(*g.interpolate(u + o * v).coords[0]) for v in (6, min(12, room), min(20, room))]
                    sides += 1 if max(y) < top - DIVE else -9
                if sides > 0:
                    cuts.setdefault(low[i], []).append(d.shape.buffer(12))
        out, s.dug = [], []
        for i, r in enumerate(R):
            if i not in cuts:
                out.append(r)
                continue
            l, z = shapely.LineString([p[:2] for p in r['pts']]), shapely.union_all(cuts[i])
            s.dug += [{**r, 'pts': [list(p) for p in q.coords], 'e': -1} for q in parts(l.intersection(z))]
            out += [{**r, 'pts': [list(p) for p in q.coords]} for q in parts(l.difference(z))]
        return out

    def over(s, p, y, but=None):
        """The bridge over a point nearest a height."""
        out = [(abs(float(s.D[k].top(p.x, p.y)) - y), k) for k in s.dt.query(p, 'intersects') if k != but]
        return min(out) if out else (9.0, None)

    def crossings(s):
        """Where a street goes over a bridge's edge onto ground of about its height: (street, m along it, +1 / -1 the way out, bridge, point)."""
        out = []
        for i, l in enumerate(s.L):
            for k in s.dt.query(l, 'intersects'):
                d = s.D[k]
                for q in parts(l.intersection(d.shape)):
                    a, b = sorted((l.project(shapely.Point(q.coords[0])), l.project(shapely.Point(q.coords[-1]))))
                    for u, o in ((a, -1), (b, 1)):
                        p = l.interpolate(np.clip(u - o * 0.05, 0, l.length))
                        y = float(d.top(p.x, p.y))
                        if s.keep.intersects(p):
                            continue
                        if 0.3 < u < l.length - 0.3:
                            go = [(i, u, o)]
                        else:                                             # (a street that ends at the edge: those that go on from its end)
                            end = l.interpolate(u)
                            go = [(j, 0.0, 1) if s.L[j].project(end) < 1 else (j, s.L[j].length, -1) for j in {s.ends[n][1] for n in s.et.query(end, 'dwithin', 0.6)} if j != i]
                        for j, v, w in go:
                            e = s.L[j].interpolate(np.clip(v + w * 1.0, 0, s.L[j].length))
                            if d.shape.contains(e) or s.over(e, y, k)[0] < 1.5:
                                continue                                  # (the next bridge goes on from there)
                            g = height(e.x, e.y)
                            if g == g and abs(y - g) < BIG:
                                out.append((j, v, w, k, p, y - g))
        return out

    def beyond(s, starts, far):
        """The streets that go on from there, off every bridge, up to far metres by the way they go: [(line, width)]."""
        got, todo, seen = [], list(starts), {}
        while todo:
            i, u, o, left = todo.pop()
            l = s.L[i]
            if seen.get((i, o, round(u)), 0) >= left:
                continue
            seen[i, o, round(u)] = left
            q = cut(l, u, u + o * left)
            if q.length < 0.05:
                rest = left
                end = shapely.Point(l.coords[0 if o < 0 else -1])
            else:
                # (up to the next bridge)
                stop = q.length
                for k in s.dt.query(q, 'intersects'):
                    for x in parts(q.intersection(s.D[k].shape)):
                        v = min(l.project(shapely.Point(c)) * o for c in x.coords) - u * o
                        if v > 0.7 or x.length > 1:
                            stop = min(stop, max(v, 0))
                q = cut(l, u, u + o * stop)
                if q.length < 0.05:
                    continue
                got.append((q, s.w[i], i))
                if stop < min(left, (l.length - u) if o > 0 else u) - 0.1:
                    continue
                rest, end = left - q.length, shapely.Point(l.coords[0 if o < 0 else -1])
                for j in s.rt.query(q, 'intersects'):                    # (those that cross it or begin at it, on the ground too)
                    if j == i or s.R[j].get('e', 0) == 1:
                        continue
                    x = s.L[j].intersection(q)
                    for c in shapely.get_coordinates(x.centroid if x.geom_type != 'Point' else x):
                        c = shapely.Point(c)
                        if s.dt.query(c, 'intersects').size:
                            continue
                        v = s.L[j].project(c)
                        m = left - abs(l.project(c) - u)
                        for w in (-1, 1):
                            if m > 1 and (v > 0.5 if w < 0 else v < s.L[j].length - 0.5):
                                todo.append((int(j), v, w, m))
            if rest > 0.5 and (o > 0 and u + (left - rest) > l.length - 0.3 or o < 0 and u - (left - rest) < 0.3):
                for n in s.et.query(end, 'dwithin', 0.6):
                    j = s.ends[n][1]
                    if j == i:
                        continue
                    w = 1 if s.L[j].project(end) < 1 else -1
                    todo.append((j, 0.0 if w > 0 else s.L[j].length, w, rest))
        return got

    def ease(s, group):
        """The ground drawn anew round some ends that lie by one another."""
        big = 5.0
        for i, u, o, k, p, dy in group:
            l, d = s.L[i], s.D[k]
            q = [l.interpolate(np.clip(u + o * v, 0, l.length)) for v in (-5, -1, 2, 6)]
            y = [float(d.top(v.x, v.y)) for v in q[:2]] + [height(v.x, v.y) for v in q[2:]]
            y0 = y[1] + (y[1] - y[0]) / 4
            step, turn = y[2] - y0, (y[3] - y[2]) / 4 - (y[1] - y[0]) / 4
            if y[2] == y[2] and y[3] == y[3]:
                big = max(big, math.sqrt(2 * abs(step) / BEND), 1.6 * abs(turn) / BEND / 2)
        big = min(big, 18.0)
        far = 3.2 * big
        ways = s.beyond([(i, u, o, far) for i, u, o, *_ in group], far)
        if not ways:
            return 0.0, big
        mine = {i for *_, i in ways}
        first = shapely.union_all([g[4] for g in group])
        C = [q.buffer(w / 2 + 0.8, cap_style='flat') for q, w, _ in ways]
        for q, w, _ in ways:                                              # (round where one goes on as the next)
            C += [shapely.Point(c).buffer(w / 2 + 0.6) for c in (q.coords[0], q.coords[-1]) if first.distance(shapely.Point(c)) > w / 2 + 1]
        C = shapely.union_all(C).difference(shapely.union_all([d.shape for d in (s.D[k] for k in {g[3] for g in group})]))
        x0, z0, x1, z1 = C.bounds
        P = Patch(x0 - 14, z0 - 14, x1 + 14, z1 + 14)
        at = shapely.points(P.X, P.Z)
        # the bridges these streets stand on, as high as their streets
        near = sorted({k for _, _, _, k, *_ in group} | {int(k) for k in s.dt.query(C, 'intersects')})
        top, on = np.full(P.h.shape, np.nan), np.zeros(P.h.shape, bool)
        roof = np.zeros(P.h.shape, bool)
        for k in near:
            d = s.D[k]
            inside = shapely.contains_xy(d.shape, P.X, P.Z)
            if not inside.any():
                continue
            roof |= inside
            level = any(g[3] == k for g in group)
            if not level:                                                 # (one farther on that these streets come to: is it as high as they are?)
                e = shapely.ops.nearest_points(C, d.shape)[1]
                level = abs(float(d.top(e.x, e.y)) - height(*shapely.get_coordinates(shapely.ops.nearest_points(C.difference(d.shape.buffer(0.7)), d.shape)[0])[0])) < BIG if not C.difference(d.shape.buffer(0.7)).is_empty else False
                if level:                                                 # (a steep ramp that comes up beside them: the street does not go down with it)
                    n = int(np.argmin(np.hypot(d.P[:, 0] - e.x, d.P[:, 1] - e.y)))
                    q, w = d.P[max(n - 2, 0)], d.P[min(n + 2, len(d.P) - 1)]
                    level = abs(w[2] - q[2]) < 0.12 * max(math.hypot(*(w[:2] - q[:2])), 0.1)
            if level:
                t = d.top(P.X, P.Z)
                m = inside & (~on | (t > top))
                top[m], on = t[m], on | inside
        street = shapely.contains_xy(C, P.X, P.Z)
        # another street's own ground, lower down or not joined to these: it stays
        other = np.zeros(P.h.shape, bool)
        for j in s.rt.query(shapely.box(*C.bounds).buffer(14), 'intersects'):
            if j not in mine and s.R[j].get('e', 0) != 1:
                other |= shapely.contains_xy(s.L[j].buffer(s.w[j] / 2 + 0.6, cap_style='flat'), P.X, P.Z) & ~roof
        other |= shapely.contains_xy(s.keep, P.X, P.Z)
        # (2.95 m in: whatever square of the ground's heights the edge runs through has all its corners up. Farther where the ground is close under the bridge anyway:
        # between two bridges side by side, or at a corner cut askew, a hand's breadth of open ground is left, and a wheel found it half a metre down)
        far_in = shapely.distance(C, at)
        under = on & ((far_in < 2.95) | (far_in < 6) & (top - P.h < 1.7)) & ~other & np.isfinite(P.h)
        for j in s.ut.query(shapely.box(*C.bounds).buffer(14), 'intersects'):        # (a street, a path or a track that goes by down there keeps its ground)
            l, w = s.under[j]
            for k in near:
                for q in parts(l.intersection(s.D[k].shape)):
                    p = q.interpolate(0.5, normalized=True)
                    a, b = np.subtract(q.coords[-1], q.coords[0])
                    m = s.D[k].t[np.abs(s.D[k].at - s.D[k].line.project(p)).argmin()]
                    if q.length > 2.5 and abs(a * m[..., 0] + b * m[..., 1]) > 0.9 * q.length:          # (the bridge's own street, where the list does not say that it is on one)
                        a, b = sorted(l.project(shapely.Point(q.coords[n])) for n in (0, -1))
                        o = [l.interpolate(v) for v in (a - 3, b + 3) if 0 <= v <= l.length]
                        if any(abs(height(v.x, v.y) - float(s.D[k].top(v.x, v.y))) < 0.8 for v in o):
                            continue
                    if q.length > 2.5 and float(s.D[k].top(p.x, p.y)) - height(p.x, p.y) > (0.5 if s.dug[j] else 1.8):
                        under &= ~shapely.contains_xy(q.buffer(w / 2 + (0.6 if w > 3 else -0.2), cap_style='flat'), P.X, P.Z)
        # (by the bridge the bank stands out a little to each side of the street, or a wheel at its edge is let down at the corner)
        bank = shapely.contains_xy(shapely.union_all([longer(q).buffer(w / 2 + 2.3, cap_style='flat') for q, w, _ in ways]).intersection(first.buffer(max(w for _, w, _ in ways) / 2 + 5)), P.X, P.Z)
        free = (street | bank & ~other) & ~roof & np.isfinite(P.h) & ~shapely.contains_xy(s.keep, P.X, P.Z)
        if 'why' in sys.argv:
            for a, b, c, d, e, f in zip(P.X[on], P.Z[on], P.h[on], top[on], other[on], shapely.distance(C, at)[on]):
                print(a, b, 'ground %.2f top %.2f' % (c, d), 'other' if e else '', '%.1f from the street' % f)
        # no filling beside the bridge where the street is wider than it, and none on a street that goes by lower down
        level = float(np.median([s.D[k].top(p.x, p.y) for *_, k, p, _ in group]))
        # (a tunnel's own way out in the open before its mouth is no part of the street beside it: the tram's ramp at Ülemiste was filled up to the road's height)
        well = np.zeros(P.h.shape, bool)
        for j in s.ut.query(shapely.box(*C.bounds).buffer(14), 'intersects'):
            if s.dug[j]:
                well |= shapely.contains_xy(s.under[j][0].buffer(s.under[j][1] / 2 + 0.7, cap_style='flat'), P.X, P.Z)
        lane = shapely.contains_xy(shapely.union_all([q.buffer(w / 2, cap_style='flat') for q, w, _ in ways]), P.X, P.Z)
        well &= ~roof & (P.h < level - np.where(lane, 1.2, 0.4))
        free &= ~well
        other |= well
        slim = shapely.contains_xy(shapely.union_all([longer(q).buffer(min(w / 2, max(s.D[k].W.max() for k in {g[3] for g in group})) + 2.3, cap_style='flat') for q, w, _ in ways]), P.X, P.Z)
        free &= ~((P.h < level - 1.2) & (other | ~slim))
        fixed = on & (shapely.distance(C, at) < 12) & ~free
        if not free.any():
            return 0.0, big
        num = np.full(P.h.shape, -1)
        num[free] = np.arange(free.sum())
        val = np.where(fixed, top, 0.0)
        ok = free | fixed
        rows, cols, dat, rhs = [], [], [], []
        n = 0
        I, J = np.nonzero(ok)
        for di, dj, w in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 0.5), (1, -1, 0.5)):
            for i, j in zip(I, J):
                a, b = (i - di, j - dj), (i + di, j + dj)
                if not (0 <= a[0] and 0 <= min(a[1], b[1]) and b[0] < ok.shape[0] and max(a[1], b[1]) < ok.shape[1]) or not (ok[a] and ok[b]) or not (free[a] or free[b] or free[i, j]):
                    continue
                r = 0.0
                for c, m in ((a, w), ((i, j), -2 * w), (b, w)):
                    if free[c]:
                        rows.append(n), cols.append(num[c]), dat.append(m)
                    else:
                        r -= m * val[c]
                rhs.append(r)
                n += 1
        A = sp.csr_matrix((dat, (rows, cols)), (n, int(free.sum())))
        away = shapely.distance(shapely.union_all([g[4] for g in group]), at)[free]
        by = shapely.distance(shapely.union_all([s.D[k].shape for k in near]), at)[free]
        h0, x = P.h[free], P.h[free].copy()
        f = np.clip((away / far - 0.5) / 0.45, 0, 1)
        k = 64 / big ** 4 * np.clip((by - 0.5) / 3.5, 0.02, 1) * (1 + 3e4 * f ** 4) * np.where(street[free], 1, 0.02)
        for _ in range(4):
            w = k * np.where(f > 0.6, 1, 1 / (1 + ((x - h0) / 0.6) ** 2))
            M = A.T @ A + sp.diags(w + 1e-9)
            x = spl.spsolve(M.tocsc(), A.T @ np.asarray(rhs) + w * h0)
        P.h[free] = x
        # under the bridge's last metres
        t = top - 0.03
        P.h[under] = t[under]
        # the verge goes along, and stands no steeper than earth does
        new = np.where(free | under, P.h - P.was, np.nan)
        m = np.argwhere(free | under)
        rest = ~(free | under | other | roof) & np.isfinite(P.h) & (shapely.distance(C, at) < 13)
        if rest.any():
            from scipy.spatial import cKDTree
            ij = np.argwhere(rest)
            dist, q = cKDTree(m).query(ij, k=3, distance_upper_bound=6)
            good = np.isfinite(dist)
            wt = np.where(good, 1 / np.maximum(dist, 0.1) ** 2, 0)
            qq = np.where(good, q, 0)
            d = (new[tuple(m[qq].reshape(-1, 2).T)].reshape(qq.shape) * wt).sum(1) / np.maximum(wt.sum(1), 1e-9)
            hc = (P.h[tuple(m[qq].reshape(-1, 2).T)].reshape(qq.shape) * wt).sum(1) / np.maximum(wt.sum(1), 1e-9)
            r = dist[:, 0] * 2
            had = np.isfinite(r)
            r = np.where(had, r, 99)
            y = P.was[rest] + d * np.clip(1 - (r - 1.5) / 6.5, 0, 1)
            moved = np.abs(d) > 0.02
            # (never past the street's own height: beside ground that came up out of a trench it was sent up with it, and stood as a hump of 0.4 m at the kerb)
            w = P.was[rest]
            P.h[rest] = np.where(had & moved, np.clip(y, np.where(d > 0, w, np.minimum(hc, w)), np.where(d > 0, np.maximum(w, hc), w)), P.h[rest])
        street = float(np.abs(P.h - P.was)[free & street].max())
        P.put(False)                                                      # (what lies under a lid is minded above, as under a bridge)
        return street, big


def main():
    c = City(True)
    X = c.crossings()
    if 'box' in ARG:
        b = shapely.box(*map(float, ARG['box'].split(',')))
        X = [x for x in X if b.contains(x[4])]
    # ends that lie by one another are drawn as one
    left, groups = list(range(len(X))), []
    T = shapely.STRtree([x[4] for x in X])
    seen = set()
    for i in left:
        if i in seen:
            continue
        g, todo = [], [i]
        seen.add(i)
        while todo:
            v = todo.pop()
            g.append(v)
            for j in T.query(X[v][4], 'dwithin', 16):
                if j not in seen:
                    seen.add(int(j)), todo.append(int(j))
        groups.append([X[v] for v in g])
    moved = []
    for g in groups:
        m, big = c.ease(g)
        moved.append((m, c.R[g[0][0]].get('name') or c.R[g[0][0]]['type'], [round(g[0][4].x), round(g[0][4].y)], round(big, 1), len(g)))
    n = np.array([v[0] for v in moved]) if moved else np.zeros(1)
    print(f'{CITY}: {len(X)} places where a street goes over a bridge\'s edge, in {len(groups)} spots; the street moved by over 2 cm at {(n > 0.02).sum()}, half of them under {np.median(n) * 100:.0f} cm, the most {n.max():.2f} m')
    for v in sorted(moved, reverse=True)[:12]:
        print('   %.2f m  %s at %s (over %s m, %d streets)' % v)
    if 'look' in sys.argv:
        return
    k = [q for q in SQ.values() if q.file and q.moved]
    for q in k:
        q.write()
    print(len(k), 'squares written')


if __name__ == '__main__':
    main()
