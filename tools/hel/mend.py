#!/usr/bin/env python3
"""The bridges mended after every one of them was driven over and under (Martin, 24 Dec 2026: "the usual underpass and overpass audit").

    python3 tools/hel/mend.py [--look]        (a minute and a half; after slabs.py and pave.py, before under.py)

It works on the finished files, without the downloads. In order:
  - ends(): a bridge that ended over or under its street (up to 2 m) comes down to it;
  - profiles(): the scan of 2008 took a lamp, a sign or a tree over a bridge for its road: a height that bends like none can be
    driven is drawn anew between its ends, as smooth as a street, with room left for what passes under it;
  - level(): bridges that lie side by side and into one another lie at one height;
  - missing(): a street that the list says is on a bridge and that has none under it (one carriageway of Länsiväylä was a hole of
    94 m) gets one, as wide as itself, at the height of the bridge beside it, eased to the ground at its ends;
  - feet(): a footbridge lies as level between its banks as it can be walked;
  - underways(), lines(): the underpasses the registers have no bridge for, and the ground along a line drawn by hand (underways.json);
  - lower(): a street or a path under a bridge goes through as level as it does before and after (the ground model has humps, ditches
    and the bridge's own piers there), and as wide as it is;
  - clip(), land(): no ground comes up through a bridge, and none ends in a step: the ground past its end is raised or cut to it;
  - stems() (alone, `mend.py stems`): no tree on the tarmac of a street, no post where a tree was felled;
  - rails(): a railing that stood across a street or inside another bridge's top is opened there.
It is run once on what the steps before it wrote: vectors.json says so afterwards (`mended`), and a second run stops there.
"""
import gzip
import json
import math
import os
import re
import struct
import sys

import numpy as np
import shapely
import shapely.ops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
from under import KEEP, OUT, around, ground, outline, square, top  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
RAILWAY = 'Rada'
OTHERS = {(2, 14), (3, 13), (3, 14), (4, 13), (1, -12), (0, -12), (0, -13), (1, -13)}       # (the circuits' squares are their own)
CARS = None                                               # (stems(): the streets' lines)
NOWHERE = [(675, 10252)]                                  # bridges of the registers that lead nowhere here: a gangway against the wall of the Allas pools' house
STAIRS = [((-1200, 5664), 9, [-1226.8, 5636.5, 25.72])]    # a footbridge that ended in the air over the tracks: (its beginning, how many of its points stay, where its stairs come down: Ilmala's platform)
WIRE = 5.5                                                # (the trams' wire over their rails: rails.py)


def height(x, z):
    """The ground between its nodes."""
    q = square((math.floor((x + 800) / 640), math.floor((z + 800) / 640)))
    if not q.there:
        return None
    u, w = (x - q.x0) / 2, (z - q.z0) / 2
    i, j = min(int(w), 319), min(int(u), 319)
    a, b = u - j, w - i
    H = q.H
    return float((H[i, j] * (1 - a) + H[i, j + 1] * a) * (1 - b) + (H[i + 1, j] * (1 - a) + H[i + 1, j + 1] * a) * b)


def tracks():
    """The railway's and the metro's tracks where they lie on the ground, not on a bridge of their own (rails.json; heights are not in it)."""
    r = json.load(open(f'{OUT}/rails.json'))
    out = []
    for i, t in enumerate(r['t']):
        if t[0] not in (1, 2, 3):
            continue
        l, at = shapely.LineString(np.cumsum(np.asarray(t[1:], float).reshape(-1, 2), axis=0) / 10), 0.0
        for a, b in sorted((b[1] / 10, b[2] / 10) for b in r['b'] if b[0] == i) + [(1e9, 1e9)]:
            if min(a, l.length) - at > 3:
                out.append(shapely.ops.substring(l, at, min(a, l.length)))
            at = b
    return out


class City:
    def __init__(s):
        s.v = json.load(open(f'{OUT}/vectors.json'))
        s.D, s.R = s.v['decks'], s.v['roads']
        s.rail = tracks()
        s.keep = shapely.union_all(KEEP + [shapely.Polygon(r).buffer(0) for r in rings()])
        s.index()

    def index(s):
        s.shape = [outline(d, 0) for d in s.D]
        s.tree = shapely.STRtree(s.shape)

    def on(s, x, z, y=None, near=0.45):
        """The bridges that have the point on them (at about the height y)."""
        return [int(j) for j in s.tree.query(shapely.Point(x, z), 'intersects') if y is None or abs(top(s.D[j], x, z) - y) < near]

    def held(s, x, z, y, near=0.45):
        g = height(x, z)
        return g is not None and abs(g - y) < near or bool(s.on(x, z, y, near))


def rings():
    f = os.path.join(ROOT, 'keep.json')
    k = json.load(open(f))
    out = []

    def walk(a):
        if isinstance(a, dict):
            for b in a.values():
                walk(b)
        elif isinstance(a, list) and a and isinstance(a[0], list):
            if len(a) > 3 and isinstance(a[0][0], (int, float)):
                out.append([p[:2] for p in a])
            else:
                for b in a:
                    walk(b)
    walk(k)
    return out


# ------------------------------------------------------------------ what only a look at the place tells
def hand(c):
    """Places where the registers or the scan are wrong as a whole."""
    at = lambda n, x, z, r=6: [j for j, d in enumerate(c.D) if d['n'] == n and min(math.dist(p[:2], (x, z)) for p in d['pts']) < r]
    # Koskelantie's east bank: the street stands on the ground there, the scan's hole beside the old bridge's foot was given two bridges of 7 m
    out = [j for j in at('Koskelantie', 1839, 4719) + at('Koskelantie', 1833, 4730) if shapely.LineString([p[:2] for p in c.D[j]['pts']]).length < 9]
    plane([(1825.5, 4704), (1843, 4704), (1843, 4737), (1825.5, 4737)], lambda x, z: 15.4 - np.clip((x - 1832) / 8, 0, 1) * 0.4, low=True)
    # Pasilansilta's west end: solid ground between the bridge's end and the crossing
    plane([(-845, 6776), (-798, 6776), (-798, 6806), (-845, 6804)], lambda x, z: 25.0 + np.clip((x + 843) / 44.5, 0, 1) * 1.5, low=True)
    for r in list(c.R):
        if r.get('e', 0) == 1 and len(r['pts']) > 1 and r['type'] != RAILWAY:
            q = r['pts']
            if r['name'] == 'Koskelantie' and min(p[0] for p in q) > 1825 and max(p[0] for p in q) < 1842 and 4710 < q[0][1] < 4735:
                r['e'] = 0
            if r['name'] == 'Pasilansilta' and q[0][0] > -510 and q[-1][0] < -833 or r['name'] == 'Pasilansilta' and q[-1][0] > -510 and q[0][0] < -833:
                back = q[0][0] < q[-1][0]
                p = q[::-1] if back else list(q)
                i = next(k for k, v in enumerate(p) if v[0] < -799.5)
                f = (p[i - 1][0] + 799) / (p[i - 1][0] - p[i][0])
                m = [round(a + (b - a) * f, 2) for a, b in zip(p[i - 1], p[i])]
                r['pts'] = (p[:i] + [m])[::-1] if back else p[:i] + [m]
                c.R.append({**r, 'e': 0, 'pts': ([m] + p[i:])[::-1] if back else [m] + p[i:]})
    # the airport's ramp for buses and taxis climbs with the one beside it, up to the terminal's street: the scan has it down on the ground
    A, B = at('silta', 1168.3, -4329, 2), at('silta', 1165, -4331, 2)
    if A and B and A != B:
        A, B = c.D[A[0]], c.D[B[0]]
        L = [r for r in c.R if r['type'] == 'Ramp või ühenduste' and len(r['pts']) > 1 and math.dist(r['pts'][0][:2], (1120.7, -4219.4)) < 2 and math.dist(r['pts'][-1][:2], (1108, -4198)) < 3]
        if L and A['hw'] > B['hw'] and math.dist(A['pts'][-1][:2], (1128, -4230)) < 4:
            L[0]['e'] = 1
            K = [r for r in c.R if r.get('e', 0) == 1 and len(r['pts']) > 1 and math.dist(r['pts'][0][:2], (1168, -4329)) < 3 and math.dist(r['pts'][-1][:2], (1121, -4219)) < 3]
            g = shapely.LineString([p[:2] for p in A['pts']] + [p[:2] for r in K for p in r['pts'] if p[1] > -4229] + [p[:2] for p in L[0]['pts'][1:]])
            b = shapely.LineString([p[:2] for p in B['pts']])
            P, S = np.asarray(B['pts'], float), np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(B['pts'], float)[:, :2], axis=0).T))]
            u = np.linspace(0, g.length, round(g.length / 3) + 1)
            A['pts'] = [[round(p.x, 2), round(p.y, 2)] + [round(float(np.interp(b.project(p), S, (P[:, 2] + P[:, -1]) / 2)), 2)] * 2 for p in (g.interpolate(v) for v in u)]
            A['rs'] = [3] * len(u)
            A.pop('ws', None)
    # Mestarinsilta: its footway lies as high as itself, and it reaches on past the ramp that goes under its end
    A, B = at('Mestarinsilta', -6467, 3289, 4), at('silta', -6430, 3324, 4)
    if A and B:
        A, B = c.D[A[0]], c.D[B[0]]
        g, P = shapely.LineString([p[:2] for p in A['pts']]), np.asarray(A['pts'], float)
        S = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        for p in B['pts']:
            p[2:] = [round(float(np.interp(g.project(shapely.Point(p[:2])), S, P[:, 2:].mean(1))), 2)] * (len(p) - 2)
        further(c, A, 6.5)
    # the ramps down from Hämeenlinnanväylä to the airport's road, newer than the scan: a straight fall from end to end
    for names, a, b in ((((-5174, -6188), (-5162, -6151)), 62.9, 59.3), (((-5152, -6196),), 61.8, 60.5)):
        L = [c.D[j] for q in names for j in at('silta', *q, 2)[:1]]
        if names[0][0] == -5174:
            L = [d for d in (c.D[j] for j in at('silta', -5162, -6151, 1.5))]
        P = [p for d in L for p in d['pts']]
        if P:
            z = np.array([p[1] for p in P])
            for p in P:
                p[2:] = [round(float(a + (b - a) * (p[1] - z.min()) / (z.max() - z.min())), 2)] * (len(p) - 2)
    # Veturitie over the yard: two carriageways at two heights, each no further than half way to the other
    A, B = at('Veturitie', -910, 5980, 5), at('Veturitie', -900, 6017, 5)
    A, B = [j for j in A if j not in B], [j for j in B if j not in A]
    if A and B:
        part(c.D[A[0]], c.D[B[0]])
    # ...and further south, where one slab was laid over both: the western one comes up from the yard's level
    A = at('Veturitie', -765.7, 6223.2, 1.5)
    if A and len(A) == 1:
        c.D.append(halve(c.D[A[0]], -0.8, 5.7, 21.74, 22.9))
    c.D[:] = [d for j, d in enumerate(c.D) if j not in out]
    c.index()


def further(c, d, m):
    """A bridge's end with the larger z goes on by m metres, and the streets on it with it."""
    if d['pts'][0][1] > d['pts'][-1][1]:
        d['pts'].reverse(), d['rs'].reverse(), d.get('ws', []).reverse()
        d['rs'] = [(v & 1) << 1 | v >> 1 for v in d['rs']]
        for p in d['pts']:
            p[2:] = p[2:][::-1]
    a, b = np.asarray(d['pts'][-3], float), np.asarray(d['pts'][-1], float)
    o = (b - a)[:2] / math.dist(a[:2], b[:2])
    was = shapely.Point(b[:2])
    d['pts'].append([round(float(v), 2) for v in (*(b[:2] + o * m), *b[2:])])
    d['rs'].append(3)
    if d.get('ws'):
        d['ws'].append(d['ws'][-1])
    S = shapely.LineString([b[:2], b[:2] + o * m]).buffer(d['hw'], cap_style='flat')
    for k in range(len(c.R)):
        r = c.R[k]
        if r.get('e', 0) == 0 and r['type'] != RAILWAY and len(r['pts']) > 1:
            q = shapely.LineString([v[:2] for v in r['pts']])
            if q.distance(was) < d['hw'] and q.intersects(S):
                v = [q.project(shapely.Point(z)) for z in shapely.get_coordinates(q.intersection(S))]
                along = np.subtract(q.interpolate(max(v)).coords[0], q.interpolate(min(v)).coords[0])
                if max(v) - min(v) > 2 and abs(along @ o) > 0.7 * np.hypot(*along):
                    split(c, k, min(v), max(v))


def part(a, b):
    """Two bridges beside each other that reach into each other: each ends half way between their middles."""
    G = [shapely.LineString([p[:2] for p in d['pts']]) for d in (a, b)]
    new = []
    for d, g in ((a, G[1]), (b, G[0])):
        P = np.asarray(d['pts'], float)
        t = np.gradient(P[:, :2], axis=0)
        t /= np.hypot(*t.T)[:, None]
        n, W = np.c_[-t[:, 1], t[:, 0]], np.asarray(d.get('ws') or [d['hw']] * len(P), float)
        Q, ws = [], []
        for p, m, w in zip(P, n, W):
            q = shapely.Point(p[:2])
            o = np.asarray(g.interpolate(g.project(q)).coords[0]) - p[:2]
            far, side = float(np.hypot(*o)), 1 if o @ m > 0 else -1
            in_ = min(w, max(far / 2 - 0.05, 2.6))
            Q.append([round(float(v), 2) for v in (*(p[:2] + m * side * (in_ - w) / 2), *p[2:])])
            ws.append(round(float(in_ + w) / 2, 2))
        new.append((d, Q, ws))
    for d, Q, ws in new:
        d['pts'], d['ws'], d['hw'] = Q, ws, max(ws)


def halve(d, a, b, y0, y1):
    """A bridge cut along a line that lies a metres right of its middle at its beginning and b at its end: it keeps the left part, what
    comes back is the right one, at heights of its own."""
    P, W = np.asarray(d['pts'], float), np.asarray(d.get('ws') or [d['hw']] * len(d['pts']), float)
    t = np.gradient(P[:, :2], axis=0)
    t /= np.hypot(*t.T)[:, None]
    n = np.c_[-t[:, 1], t[:, 0]]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))] / 1.0
    cut = a + (b - a) * s / s[-1]
    r = dict(d)
    lw, rw, y = (W + cut) / 2, (W - cut) / 2, y0 + (y1 - y0) * s / s[-1]
    r['pts'] = [[round(float(v), 2) for v in (*(p[:2] - m * (c + w)), h, h)] for p, m, c, w, h in zip(P, n, cut, rw, y)]
    d['pts'] = [[round(float(v), 2) for v in (*(p[:2] + m * (w - c)), *p[2:])] for p, m, c, w in zip(P, n, cut, lw)]
    r['ws'], d['ws'] = [[round(float(v) - 0.03, 2) for v in q] for q in (rw, lw)]
    r['hw'], d['hw'] = max(r['ws']), max(d['ws'])
    r['rs'], d['rs'] = [2] * len(P), [3] * len(P)
    return r


def plane(ring, y, low=False, side=1.3):
    """Ground set to a height inside a ring (only raised, if low), sloping into what is round it."""
    g = shapely.Polygon(ring)
    P = Patch(g, 10)
    off, h = shapely.distance(g, shapely.points(P.X, P.Z)), y(P.X, P.Z)
    P.h = np.maximum(P.h, h - off / side) if low else np.clip(P.h, h - off / side, h + off / side)
    return P.put()


# ------------------------------------------------------------------ the bridges' own heights
class Line:
    """A bridge along its middle, a point a metre."""

    def __init__(s, d):
        s.d, P = d, np.asarray(d['pts'], float)
        s.at = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        s.len, s.g = float(s.at[-1]), shapely.LineString(P[:, :2])
        s.u = np.linspace(0, s.len, max(2, round(s.len)) + 1)
        s.p = np.c_[np.interp(s.u, s.at, P[:, 0]), np.interp(s.u, s.at, P[:, 1])]
        s.y0 = np.interp(s.u, s.at, (P[:, 2] + P[:, -1]) / 2)
        s.y = s.y0.copy()
        s.hw = np.interp(s.u, s.at, d.get('ws') or [d['hw']] * len(P))
        t = np.gradient(s.p, axis=0)
        s.t = t / np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        s.n = np.c_[-s.t[:, 1], s.t[:, 0]]

    def put(s):
        """The height it has now into the bridge: more points where it bends between them."""
        dy = s.y - s.y0
        if np.abs(dy).max() < 0.015:
            return False
        P, d = np.asarray(s.d['pts'], float), s.d
        S = list(s.at)
        for a, b in zip(s.at, s.at[1:]):
            if b - a > 5:
                S += list(np.linspace(a, b, int((b - a) / 4) + 1)[1:-1])
        S = np.array(sorted(S))
        Q = np.array([np.interp(S, s.at, P[:, i]) for i in range(P.shape[1])]).T
        mid = np.interp(S, s.at, (P[:, 2] + P[:, -1]) / 2)
        Q[:, 2:] += (np.interp(S, s.u, s.y) - mid)[:, None]
        rs = [d['rs'][min(len(P) - 1, max(0, int(np.searchsorted(s.at, v + 1e-6)) - 1))] for v in S]
        if d.get('ws'):
            d['ws'] = [round(float(v), 2) for v in np.interp(S, s.at, d['ws'])]
        d['pts'], d['rs'] = [[round(float(v), 2) for v in q] for q in Q], rs
        return True


def bends(y, w=6):
    """The sharpest change of its slope over w metres, and its steepest w metres."""
    w = min(w, max(1, (len(y) - 1) // 2))
    g = (y[w:] - y[:-w]) / w
    return float(np.abs(g[w:] - g[:-w]).max()) if len(g) > w else 0.0, float(np.abs(g).max())


def smooth_(y, a, b, k, grade):
    """The scan's height between two ends, without what bends more than k or climbs more than grade."""
    n = len(y)
    chord = abs(b - a) / max(n - 1, 1)
    D2 = np.diff(np.eye(n), 2, axis=0)
    K = D2.T @ D2
    best = np.linspace(a, b, n)
    for lam in (3, 10, 30, 100, 300, 1e3, 3e3, 1e4, 3e4, 1e5, 3e5, 1e6, 3e6, 1e7, 1e8):
        w = np.ones(n)
        for _ in range(4):
            w[0] = w[-1] = 1e9
            r = y.copy()
            r[0], r[-1] = a, b
            v = np.linalg.solve(np.diag(w) + lam * K, w * r)
            w = 1 / (1 + ((y - v) / 0.35) ** 2)
        q = bends(v)
        if q[0] < k and q[1] < max(grade, chord * 1.25 + 0.01):
            return v
    return best


def streets_on(c):
    """The bridges a car's street is on."""
    c.by = {}
    for k, r in enumerate(c.R):
        if r.get('e', 0) == 1 and r['type'] not in (RAILWAY, 'Muu tee') and len(r['pts']) > 1:
            g = shapely.LineString([p[:2] for p in r['pts']])
            for j in c.tree.query(g, 'intersects'):
                if c.shape[j].intersection(g).length > min(5, 0.6 * c.shape[j].length / 2):
                    c.by.setdefault(int(j), []).append(k)
    return set(c.by)


def away(c, j, e, far=48):
    """The streets that leave a bridge by its end: (width, a point a metre outward from the end)."""
    L, out = c.line[j], []
    q, o = L.p[e], (-L.t[0] if e == 0 else L.t[-1])
    for k in c.by.get(j, ()):
        r = c.R[k]
        a = min(math.dist(r['pts'][0][:2], q), math.dist(r['pts'][-1][:2], q))
        if a > L.hw[e] + 25 and shapely.LineString([p[:2] for p in r['pts']]).distance(shapely.Point(q)) > L.hw[e] + 3:
            continue
        g = chain(c.R, k, far + a + 5)
        p = shapely.get_coordinates(shapely.line_interpolate_point(g, np.arange(0, g.length, 1.0)))
        if len(p) < 6:
            continue
        u, w = (p - q) @ o, np.abs((p - q) @ np.array([-o[1], o[0]]))
        i = int(np.argmin(np.where(w < L.hw[e] + 1.5, np.abs(u), 1e9)))
        if abs(u[i]) > 1.2 or w[i] >= L.hw[e] + 1.5:
            continue
        s = (p[min(i + 3, len(p) - 1)] - p[max(i - 3, 0)]) @ o
        if abs(s) < 3.5:
            continue
        p = p[i:] if s > 0 else p[:i + 1][::-1]
        if len(p) > 9 and not any(np.hypot(*(p[8] - v[8])) < 1.0 for _, v in out):
            out.append((r['w'], p[:far + 1]))
    return out


def floor(c, p, y):
    """How high a street lies at its points: the ground, or the bridge it goes on over."""
    out = []
    for v in p:
        t = [h for h in (top(c.D[k], *v) for k in c.on(*v)) if abs(h - y) < 2.5]
        g = height(*v)
        out.append(min(t, key=lambda h: abs(h - y)) if t else np.nan if g is None else g)
    return np.array(out)


def calm(g, y, most=30):
    """Where a street past a bridge's end has come to rest, and how high it would be at the end if it went on so: (metres, height)."""
    first = None
    for i in range(0, min(len(g) - 8, most)):
        d = np.diff(g[i:i + 9])
        if not np.isfinite(d).all() or np.abs(d).max() > 0.1 or abs(d[4:].mean() - d[:4].mean()) > 0.05:
            continue
        v = g[i] - (d.mean() if i < 4 else np.clip(d.mean(), -0.06, 0.06)) * i
        if abs(v - y) < 3.6:
            # (a slope followed back over many metres says less than the bridge's own end, if that lies between the two)
            v = i, float(y if i > 3 and min(v, g[i]) - 0.2 < y < max(v, g[i]) + 0.2 else v)
            if first is None:
                first = v
            elif abs(g[first[0]] - g[i]) > 1.1 and max(abs(g[n + 3] - g[n]) for n in range(first[0], i - 2)) > 1.1 and abs(g[i] - y) < abs(g[first[0]] - y) - 0.4:
                return v                                  # (the first was a mound heaped up before the bridge, with a step down past it)
    return first


def ends(c, cars):
    """How high each end of a car's bridge is to be: its street's height, or the next bridge's."""
    want = {}
    for j in cars:
        d, L = c.D[j], c.line[j]
        for e in (0, -1):
            o = L.t[0] * -1 if e == 0 else L.t[-1]
            q = L.p[e] + o * 1.2
            on = [k for k in c.on(*q) if k != j and abs(top(c.D[k], *q) - L.y[e]) < 1.6]
            g = [height(*(L.p[e] + o * 2.5 + L.n[e] * v * L.hw[e])) for v in (-0.6, -0.3, 0, 0.3, 0.6)]
            g = [v for v in g if v is not None]
            if on:
                k = max(on, key=lambda k: c.shape[k].area)
                if c.shape[k].area > c.shape[j].area or k not in cars:
                    want[j, e] = top(c.D[k], *L.p[e]) if k in cars else L.y[e]
                continue
            if c.keep.intersects(c.shape[j]):
                continue
            rest = [calm(floor(c, p, L.y[e]), L.y[e]) for _, p in away(c, j, e)]
            rest = [v for v in rest if v]
            if rest:
                i, y = sorted(rest, key=lambda v: v[1])[len(rest) // 2]
                want[j, e] = y if i < 4 or abs(y - L.y[e]) > 0.5 else float(L.y[e])
            elif g and abs(np.median(g) - L.y[e]) < 2.1:
                want[j, e] = float(np.median(g))
    return want


def profiles(c):
    cars = streets_on(c)
    c.line = [Line(d) for d in c.D]
    low = [(shapely.LineString([p[:2] for p in r['pts']]), 5.3 if r['type'] == RAILWAY else 4.3) for r in c.R if r.get('e', 0) != 1 and r['type'] != 'Muu tee' and len(r['pts']) > 1] + [(l, 5.3) for l in c.rail]
    lt = shapely.STRtree([g for g, _ in low])
    want, n, m = ends(c, cars), 0, 0
    for j in sorted(cars):
        if c.D[j]['k'] != 1 or c.keep.intersects(c.shape[j]):
            continue
        L = c.line[j]
        a, b = want.get((j, 0), L.y[0]), want.get((j, -1), L.y[-1])
        if max(abs(a - L.y[0]), abs(b - L.y[-1])) > 0.12:
            r = min(L.len / 2, 30)
            ease = lambda v: 1 - np.clip(v / r, 0, 1) ** 2 * (3 - 2 * np.clip(v / r, 0, 1))
            L.y = L.y + (a - L.y[0]) * ease(L.u) + (b - L.y[-1]) * ease(L.len - L.u)
            n += 1
        k, g = bends(L.y)
        chord = abs(L.y[-1] - L.y[0]) / L.len
        if L.len < 8 or k < 0.05 and g < max(0.095, chord * 1.3 + 0.01):
            continue
        was = L.y.copy()
        L.y = smooth_(L.y, L.y[0], L.y[-1], 0.045, 0.075)
        # room for the street or the railway below, as much as it had or needs
        need = 0.0
        for i in lt.query(c.shape[j], 'intersects'):
            for q in getattr(low[i][0].intersection(c.shape[j]), 'geoms', [low[i][0].intersection(c.shape[j])]):
                if q.geom_type != 'LineString' or q.length < 3:
                    continue
                p = q.interpolate(0.5, normalized=True)
                s = L.g.project(p)
                f = s / L.len
                h = height(p.x, p.y)
                if h is None or not 0.12 < f < 0.88:
                    continue
                lack = min(np.interp(s, L.u, was) - h, low[i][1]) - (np.interp(s, L.u, L.y) - h)
                if lack > 0.05:
                    need = max(need, lack / (4 * f * (1 - f)))
        if need:
            v = L.u / L.len
            L.y = L.y + min(need, 0.03 * L.len) * 4 * v * (1 - v)
        m += 1
    c.cars = cars
    return n, m


def feet(c):
    """The footbridges: the scan gave many the height of the trees, roofs and parapets over them, and led their ends down into the cut
    they cross. Each end goes on to the bank it stands before, and between them the bridge is level enough to walk."""
    rail = shapely.STRtree([shapely.LineString([p[:2] for p in r['pts']]) for r in c.R if r.get('e', 0) == 1 and r['type'] == RAILWAY and len(r['pts']) > 1])
    low = [(shapely.LineString([p[:2] for p in r['pts']]), 5.6 if r['type'] == RAILWAY else 2.7 if r['type'] == 'Muu tee' else 4.7) for r in c.R if r.get('e', 0) != 1 and len(r['pts']) > 1] + [(l, 5.6) for l in c.rail]
    lt = shapely.STRtree([g for g, _ in low])
    n = m = 0
    for j, d in enumerate(c.D):
        L = c.line[j]
        if j in c.cars or d['k'] != 1 or d.get('mend') or L.len < 8 or np.median(L.hw) > 5 or c.keep.intersects(c.shape[j]) or len(rail.query(c.shape[j], 'intersects')):
            continue
        k, g = bends(L.y)
        if k < 0.12 and g < 0.17:
            continue
        # (one that runs along a street's bridge has that one's height)
        for i in c.tree.query(c.shape[j].buffer(2), 'intersects'):
            if i in c.cars and c.line[i].len > 0.6 * L.len:
                A, pt = c.line[i], shapely.points(L.p)
                s = shapely.line_locate_point(A.g, pt)
                y = np.interp(s, A.u, A.y)
                on = shapely.distance(A.g, pt) < np.interp(s, A.u, A.hw) + L.hw + 2
                if on.mean() > 0.7 and abs(np.median(L.y) - np.median(y)) < 4.6:
                    L.y = y
                    break
        mid = float(np.median(L.y[len(L.y) // 3:-(len(L.y) // 3)]))
        E = []
        for e in (0, -1):
            o = L.t[0] * -1 if e == 0 else L.t[-1]
            on = [top(c.D[k], *(L.p[e] + o * v)) for v in (0.8, -0.8) for k in c.on(*(L.p[e] + o * v)) if k != j and k in c.cars or k != j and c.shape[k].area > c.shape[j].area]
            on = [y for y in on if abs(y - L.y[e]) < 6.5]
            if on:
                E.append((0.0, min(on, key=lambda y: abs(y - mid))))
                continue
            G = []
            for v in np.arange(0.5, 8.1, 0.5):
                h = [height(*(L.p[e] + o * v + L.n[e] * w)) for w in (-1, 0, 1)]
                if None not in h:
                    G.append((v, float(np.median(h))))
            G = [(v, y) for v, y in G if y < mid + 0.6 and y > L.y[e] - 1.5] or [(0.5, float(L.y[e]))]
            far = max(y for _, y in G)
            v, y = next((v, y) for v, y in G if y > far - 0.5)
            E.append((0.0, max(G[0][1], float(L.y[e]) if L.y[e] < G[0][1] + 3 else G[0][1])) if y < G[0][1] + 0.8 else (v + 0.7, y))
        for e, (v, y) in zip((0, -1), E):
            if v:
                q = L.p[e] + (L.t[0] * -1 if e == 0 else L.t[-1]) * v
                p = [round(float(q[0]), 2), round(float(q[1]), 2)] + [round(y, 2)] * (len(d['pts'][0]) - 2)
                d['pts'].insert(0 if e == 0 else len(d['pts']), p)
                d['rs'].insert(0 if e == 0 else len(d['rs']), 3)
                if d.get('ws'):
                    d['ws'].insert(0 if e == 0 else len(d['ws']), d['ws'][e])
                m += 1
        c.line[j] = L = Line(d)
        a, b = E[0][1], E[1][1]
        chord = a + (b - a) * L.u / L.len
        y = np.minimum(L.y, chord + 1.2 + 0.015 * L.len)
        y[0], y[-1] = a, b
        L.y = smooth_(y, a, b, 0.05, 0.085)
        need = 0.0
        for i in lt.query(c.shape[j], 'intersects'):
            for q in getattr(low[i][0].intersection(c.shape[j]), 'geoms', [low[i][0].intersection(c.shape[j])]):
                if q.geom_type != 'LineString' or q.length < 2:
                    continue
                p = q.interpolate(0.5, normalized=True)
                s = L.g.project(p)
                f, h = s / L.len, height(p.x, p.y)
                if h is not None and 0.1 < f < 0.9:
                    need = max(need, (low[i][1] - (np.interp(s, L.u, L.y) - h)) / (4 * f * (1 - f)))
        if need:
            v = L.u / L.len
            L.y = L.y + min(need, 0.045 * L.len) * 4 * v * (1 - v)
        n += 1
    return n, m


def level(c):
    """Bridges beside one another that reach into each other: the smaller takes the larger's height there, eased back past it."""
    n = 0
    for j in sorted(range(len(c.D)), key=lambda j: -c.shape[j].area):
        for k in c.tree.query(c.shape[j], 'intersects'):
            k = int(k)
            if k == j or c.shape[k].area > c.shape[j].area or c.keep.intersects(c.shape[k]):
                continue
            A, B = c.line[j], c.line[k]
            if (k in c.cars) > (j in c.cars) or c.shape[j].intersection(c.shape[k]).area < 3 or abs(np.subtract(A.p[-1], A.p[0]) @ np.subtract(B.p[-1], B.p[0])) < 0.9 * np.hypot(*(A.p[-1] - A.p[0])) * np.hypot(*(B.p[-1] - B.p[0])):
                continue
            pt = shapely.points(B.p)
            s = shapely.line_locate_point(A.g, pt)
            on = (shapely.distance(A.g, pt) < np.interp(s, A.u, A.hw) + B.hw - 0.4) & (s > 0.02) & (s < A.len - 0.02)
            if on.sum() < 3:
                continue
            dy = np.interp(s, A.u, A.y) - B.y
            m = np.abs(np.median(dy[on]))
            if np.abs(dy[on]).max() < 0.03 or m > (4 if on.mean() > 0.8 else 2.2 if on[:4].any() or on[-4:].any() else 0.75):       # (one that lies wholly in the other has no height of its own; one that comes into it at its end follows it there)
                continue
            i = np.arange(len(dy))
            e = np.interp(i, i[on], dy[on])
            far = np.array([np.abs(i[on] - v).min() for v in i])
            f = np.clip(1 - far / 14.0, 0, 1)
            f = f * f * (3 - 2 * f)
            # (an end of its own that stands on its street stays there)
            for q, w in ((0, i), (-1, len(i) - 1 - i)):
                if not on[q]:
                    f = f * np.clip(w / max(1.0, min(14.0, far[q])), 0, 1)
            B.y = B.y + e * f
            n += 1
    return n


def heights(c):
    n, m = profiles(c)
    f, g = feet(c)
    k = level(c)
    p = sum(L.put() for L in c.line)
    print(f, 'footbridges made level enough to walk,', g, 'of their ends taken on to the bank')
    print(n, 'bridges with an end brought to their street,', m, 'with their height drawn anew,', k, 'levelled with the one beside them;', p, 'changed')
    c.index()


# ------------------------------------------------------------------ the ground itself
LOCK = {(2, 14), (3, 13), (3, 14), (4, 13), (1, -12), (0, -12), (0, -13), (1, -13)}      # (the two tracks' own squares)
MOVED = {}


class Patch:
    """The nodes of the ground in a box, over the squares' edges."""

    def __init__(s, g, more=3):
        x0, z0, x1, z1 = g.bounds
        s.j0, s.i0 = math.floor((x0 - more + 800) / 2), math.floor((z0 - more + 800) / 2)
        s.j1, s.i1 = math.ceil((x1 + more + 800) / 2), math.ceil((z1 + more + 800) / 2)
        s.h = np.full((s.i1 - s.i0 + 1, s.j1 - s.j0 + 1), np.nan)
        s.lock = np.zeros(s.h.shape, bool)
        for q, a, b in s.each():
            s.h[a] = q.H[b]
            s.lock[a] |= q.k in LOCK
        s.was = s.h.copy()
        s.X, s.Z = np.meshgrid(np.arange(s.j0, s.j1 + 1) * 2.0 - 800, np.arange(s.i0, s.i1 + 1) * 2.0 - 800)

    def each(s):
        for q in around(s.j0 * 2 - 800 - 1, s.i0 * 2 - 800 - 1, s.j1 * 2 - 800 + 1, s.i1 * 2 - 800 + 1):
            oi, oj = q.k[1] * 320, q.k[0] * 320
            a0, a1, b0, b1 = max(s.i0, oi), min(s.i1, oi + 320), max(s.j0, oj), min(s.j1, oj + 320)
            if a1 >= a0 and b1 >= b0:
                yield q, np.s_[a0 - s.i0:a1 - s.i0 + 1, b0 - s.j0:b1 - s.j0 + 1], np.s_[a0 - oi:a1 - oi + 1, b0 - oj:b1 - oj + 1]

    def put(s):
        """How much it moved at most."""
        d = np.where(np.isfinite(s.h) & ~s.lock, s.h - s.was, 0)
        if np.abs(d).max() < 0.015:
            return 0.0
        for q, a, b in s.each():
            if q.k not in LOCK and np.abs(d[a]).max() > 0.004:
                if q.k not in MOVED:
                    MOVED[q.k] = q.H.copy()
                    q.H = q.H.copy()
                q.H[b] += d[a]
        return float(np.abs(d).max())


def save():
    """The squares whose ground has moved, their trees' feet with it."""
    import gzip
    import struct
    for k, was in MOVED.items():
        q, f = square(k), f'{OUT}/sec/%d_%d.kvs' % k
        b = bytearray(gzip.open(f).read())
        _, hn, sn, dn, nv, nt = struct.unpack_from('<4s5I', b)
        b[32:32 + hn * hn * 2] = np.clip(np.round((q.H + 100) / 0.01), 0, 65535).astype('<u2').tobytes()
        o = 32 + hn * hn * 2 + sn * sn + dn * dn + nv * 15
        t = np.frombuffer(bytes(b[o:o + nt * 24]), '<f4').reshape(-1, 6).copy()
        if nt:
            u, w = np.clip((t[:, 0] - q.x0) / 2, 0, 319.999), np.clip((t[:, 2] - q.z0) / 2, 0, 319.999)
            i, j = w.astype(int), u.astype(int)
            D, a, c = q.H - was, u - j, w - i
            d = (D[i, j] * (1 - a) + D[i, j + 1] * a) * (1 - c) + (D[i + 1, j] * (1 - a) + D[i + 1, j + 1] * a) * c
            t[:, 1] += np.where(np.abs(d) > 0.02, d, 0)
            b[o:o + nt * 24] = t.astype('<f4').tobytes()
        open(f, 'wb').write(gzip.compress(bytes(b), 6, mtime=0))
    print(len(MOVED), 'squares of ground written')


def bare(c):
    """A mound left under a bridge where the ground lies low on both of its sides and before and behind: its piers and its top, which
    the ground model kept in places."""
    n = 0
    for j, d in enumerate(c.D):
        L = c.line[j]
        if d['k'] != 1 or L.len < 16 or c.keep.intersects(c.shape[j]):
            continue
        V = np.arange(1.5, 46, 1.5)
        lim, at = [], []
        for sg in (-1, 1):
            q = L.p[:, None, :] + L.n[:, None, :] * (sg * (L.hw[:, None] + V[None, :]))[..., None]
            free = np.ones(q.shape[:2], bool)
            free.reshape(-1)[c.tree.query(shapely.points(q.reshape(-1, 2)), 'dwithin', 0.6)[0]] = False
            i = np.where(free.any(1), free.argmax(1), -1)
            h = [height(*q[a, min(b + 1, len(V) - 1)]) if b >= 0 else None for a, b in enumerate(i)]
            lim.append(np.array([np.nan if v is None else v for v in h]))
            at.append(L.hw + V[np.maximum(i, 0)] + 1.5)
        mid = np.array([np.nan if height(*v) is None else height(*v) for v in L.p])
        line = (lim[0] * at[1] + lim[1] * at[0]) / (at[0] + at[1])
        with np.errstate(invalid='ignore'):
            low = (lim[0] < L.y - 2.5) & (lim[1] < L.y - 2.5)
            up = low & (mid > line + 0.45)
        # (what goes on from an end is the bank it stands on)
        a, b = 0, len(up) - 1
        while a < len(up) and (a < 5 or not low[a] or mid[a] > line[a] + 0.45):
            a += 1
        while b >= 0 and (len(up) - 1 - b < 5 or not low[b] or mid[b] > line[b] + 0.45):
            b -= 1
        if b - a < 4 or not up[a:b + 1].any():
            continue
        P = Patch(c.shape[j], 2)
        pt = shapely.points(P.X, P.Z)
        t = shapely.line_locate_point(L.g, pt) * (len(L.u) - 1) / max(L.len, 1e-6)
        k = np.clip(np.round(t).astype(int), 0, len(L.u) - 1)
        lat = (P.X - L.p[k, 0]) * L.n[k, 0] + (P.Z - L.p[k, 1]) * L.n[k, 1]
        m = np.where(low, lim[0] + (lim[1] - lim[0]) * 0, np.nan)
        f = np.clip((lat + at[0][k]) / (at[0][k] + at[1][k]), 0, 1)
        y = m[k] * (1 - f) + np.where(low, lim[1], np.nan)[k] * f + 0.2
        ok = (k >= a) & (k <= b) & np.isfinite(y) & (np.abs(lat) < L.hw[k] + 1.5)
        P.h = np.where(ok & (P.h > y), y, P.h)
        n += P.put() > 0.2
    print(n, 'bridges with a mound of their own under them cleared')


def lower(c):
    """The streets and paths under the bridges."""
    low = [k for k, r in enumerate(c.R) if r.get('e', 0) != 1 and r['type'] != RAILWAY and len(r['pts']) > 1]
    only = [c.R[k] if c.R[k].get('e', 0) != 1 else {**c.R[k], 'type': RAILWAY} for k in range(len(c.R))]
    n, m, most, seen = 0, 0, 0, set()
    # what a bridge's end stands on stays: the ground behind it, as far as it is as high as the bridge
    foot, high = [], []
    for j, d in enumerate(c.D):
        if d['k'] == 1:
            L = c.line[j]
            for e, o in ((0, -L.t[0]), (-1, L.t[-1])):
                foot.append(shapely.LineString([L.p[e] - o * 0.6, L.p[e] + o * 5]).buffer(L.hw[e] + 0.6, cap_style='flat'))
                high.append(L.y[e])
    ft = shapely.STRtree(foot)
    for i in low:
        r = c.R[i]
        own = shapely.LineString([p[:2] for p in r['pts']])
        if not [j for j in c.tree.query(own, 'intersects') if c.D[j]['k'] == 1 and own.intersection(c.shape[j]).length >= 1]:
            continue
        path = r['type'] == 'Muu tee'
        L = chain(only, i, 90)
        s = np.arange(0, L.length, 1.0)
        p = shapely.get_coordinates(shapely.line_interpolate_point(L, s))
        g = np.array([height(*v) if height(*v) is not None else np.nan for v in p])
        roof, dead = np.full(len(s), np.inf), np.zeros(len(s), bool)
        for a, j in zip(*c.tree.query(shapely.points(p), 'intersects')):
            if c.D[j]['k'] == 1:
                h = top(c.D[int(j)], *p[a])
                if h - g[a] > 1.9:                                    # (else it is the bridge's own street, or a pier stands there)
                    roof[a] = min(roof[a], h)
                    dead[a] |= c.keep.intersects(c.shape[j])
        u = np.flatnonzero(np.isfinite(roof))
        if not len(u):
            continue
        mine = shapely.distance(own, shapely.points(p[u])) < 0.6
        for w in np.split(np.arange(len(u)), np.flatnonzero(np.diff(u) > 34) + 1):       # (bridges in a row: one stretch)
            if not mine[w].any() or dead[u[w]].any():
                continue
            a, b = u[w[0]], u[w[-1]] + 1
            key = tuple(np.round(p[(a + b) // 2] / 3).astype(int)), path
            if key in seen:
                continue
            seen.add(key)
            rest = lambda q: np.abs(np.diff(g[max(0, q - 3):q + 4])).max(initial=0) < 0.09
            a, b = max(0, a - 22), min(len(s) - 1, b + 22)
            for _ in range(9):
                a = a if rest(a) else max(0, a - 4)
                b = b if rest(b) else min(len(s) - 1, b + 4)
            if b - a < 14:
                continue
            q, h, up = p[a:b + 1], g[a:b + 1], roof[a:b + 1]
            if not np.isfinite(h).all() or not any(square((math.floor((v[0] + 800) / 640), math.floor((v[1] + 800) / 640))).U[int(v[1] + 800) % 640, int(v[0] + 800) % 640] != 4 for v in q):
                continue
            k, steep = bends(h)
            v, rough = h, k > (0.13 if path else 0.075)
            if rough:
                v = smooth_(h, h[0], h[-1], 0.085 if path else 0.05, 0.13 if path else 0.08)
                v = np.minimum(v, np.maximum(h, up - (2.6 if path else 4.3)))
            l = shapely.LineString(q)
            P = Patch(l, r['w'] / 2 + 6)
            at = shapely.points(P.X, P.Z)
            t, off = shapely.line_locate_point(l, at), shapely.distance(l, at)
            y = np.interp(t, np.arange(len(q)), v)
            hw = r['w'] / 2 + (0.2 if path else 0.5)
            e = np.clip(np.minimum(t, l.length - t) / 14, 0, 1)      # (full under the bridge, nothing at the ends of the stretch)
            room = np.minimum(off, hw) * 0.05 + np.maximum(off - hw, 0) * 4 + 0.05
            new = np.clip(P.h, y - room, y + room)
            for f in ft.query(shapely.box(*l.bounds).buffer(9), 'intersects'):
                new = np.where(shapely.intersects_xy(foot[f], P.X, P.Z) & (np.abs(P.h - high[f]) < 1.2), P.h, new)
            P.h = np.where((off < hw + 5) & (t > 0.01) & (t < l.length - 0.01), P.h + (new - P.h) * e, P.h)
            if np.nanmax(np.abs(P.h - P.was)) > 0.15:
                z = P.put()
                n += z > 0
                m += rough
                most = max(most, z)
                if z > 2.5:
                    print('   ground moved', round(z, 1), 'm on', r['name'] or r['type'], [round(w) for w in q[len(q) // 2]])
    print(n, 'times the ground made level on a street or path under a bridge,', m, 'of them along it;', round(most, 1), 'm at most')


def beneath(c):
    """The streets, paths and tracks that go under a bridge, 40 m to each side of it: (line, half width, heights a metre)."""
    out = []
    for l, w in [(shapely.LineString([p[:2] for p in r['pts']]), r['w'] / 2) for r in c.R if r.get('e', 0) != 1 and len(r['pts']) > 1] + [(l, 1.8) for l in c.rail]:
        S = []
        for j in c.tree.query(l, 'intersects'):
            x = l.intersection(c.shape[j])
            q = x.centroid
            g = height(q.x, q.y) if c.D[j]['k'] == 1 and not x.is_empty else None
            if g is not None and top(c.D[j], q.x, q.y) - g > 2.2:
                S.append(l.project(q))
        if S:
            p = shapely.ops.substring(l, max(0, min(S) - 40), min(l.length, max(S) + 40))
            if p.length > 3:
                h = [height(*v) for v in shapely.get_coordinates(shapely.line_interpolate_point(p, np.arange(0, p.length, 1.0)))]
                if None not in h:
                    out.append((p, w, np.array(h)))
    c.low, c.lowtree = out, shapely.STRtree([v[0] for v in out])


def spare(c, P, y, ways):
    """No filling onto a street that goes by lower down: what a bridge's end brings there leans against it."""
    at = None
    ways = [shapely.LineString(p).buffer(1.5) for _, p in ways]
    for i in c.lowtree.query(shapely.box(P.X.min(), P.Z.min(), P.X.max(), P.Z.max()), 'intersects'):
        l, w, h = c.low[i]
        if any(l.intersection(v).length > 8 for v in ways):
            continue
        at = shapely.points(P.X, P.Z) if at is None else at
        s, off = shapely.line_locate_point(l, at), shapely.distance(l, at)
        g = np.interp(s, np.arange(len(h)), h)
        lim = np.where(y - g > 1.2, g + 0.02 + np.maximum(off - w - 0.9, 0) / 1.2, np.inf)
        P.h = np.where((P.h > lim) & (P.h > P.was), np.maximum(lim, P.was), P.h)


def regrade(c):
    """The street past a car's bridge, from the height the bridge ends at to where the ground is calm."""
    n, left = 0, []
    beneath(c)
    R = [shapely.LineString([p[:2] for p in r['pts']]) if len(r['pts']) > 1 else shapely.Point() for r in c.R]
    rt = shapely.STRtree(R)
    for j in sorted(c.cars):
        if c.D[j]['k'] != 1 or c.keep.intersects(c.shape[j]):
            continue
        L = c.line[j]
        for e in (0, -1):
            o = -L.t[0] if e == 0 else L.t[-1]
            if [k for k in c.on(*(L.p[e] + o * 0.8)) if k != j]:
                continue
            ways = away(c, j, e)
            y0 = float(L.y[e])
            for wide, p in ways:
                g = np.array([np.nan if height(*v) is None else height(*v) for v in p])
                on = [i for i, v in enumerate(p) if i > 1 and [k for k in c.on(*v) if k != j]]
                far = min(on) if on else len(p) - 1                    # (another bridge begins there)
                if not np.isfinite(g).all() or far < 5 or np.abs(g[0:4] - y0).max() < 0.12:
                    continue
                r = calm(g, y0)
                i = max(r[0] if r else 0, 5)
                while i < far and abs(g[i] - y0) / i > 0.065:
                    i += 1
                if i >= far and abs(g[far] - y0) / far > 0.1:
                    left.append((round(y0 - float(g[2]), 1), j, c.D[j]['n'], [round(v) for v in L.p[e]]))
                    continue
                # no filling onto a street that goes by underneath
                l = shapely.LineString(p[:i + 1])
                m1 = (g[min(i + 6, len(g) - 1)] - g[i]) / max(1, min(i + 6, len(g) - 1) - i)
                m0 = (L.y[-1] - L.y[-5]) / 4 if e == -1 and len(L.y) > 5 else (L.y[0] - L.y[4]) / 4 if len(L.y) > 5 else 0
                f = np.arange(i + 1) / i
                m0, m1 = np.clip(m0, -0.07, 0.07) * i, np.clip(m1, -0.07, 0.07) * i
                y = (2 * f ** 3 - 3 * f ** 2 + 1) * y0 + (f ** 3 - 2 * f ** 2 + f) * m0 + (3 * f ** 2 - 2 * f ** 3) * g[i] + (f ** 3 - f ** 2) * m1
                bad = False
                for k in rt.query(l, 'intersects'):
                    if c.R[k].get('e', 0) == 1:
                        continue
                    x = R[k].intersection(l)
                    if x.geom_type == 'Point' and 1.5 < l.project(x) and np.interp(l.project(x), np.arange(i + 1), y) - height(x.x, x.y) > 1.8:
                        bad = True
                if bad:
                    left.append((round(y0 - float(g[2]), 1), j, c.D[j]['n'], [round(v) for v in L.p[e]], 'over a street'))
                    continue
                h = float(np.abs(g[:i + 1] - y).max())
                P = Patch(l, wide / 2 + 3 + 1.5 * h)
                at = shapely.points(P.X, P.Z)
                t = shapely.line_locate_point(l, at)
                half = wide / 2 + 1.0
                if len(ways) == 1:
                    half = np.maximum(half, L.hw[e] + 0.4 - (L.hw[e] + 0.4 - half) * np.clip(t / 12, 0, 1))
                off = shapely.distance(l, at)
                room = np.maximum(off - half, 0) / 1.4 + 0.02
                yy = np.interp(t, np.arange(i + 1), y)
                w = np.clip((i - t) / 3, 0, 1)
                back = ((P.X - L.p[e][0]) * o[0] + (P.Z - L.p[e][1]) * o[1]) < -1.0
                P.h = np.where(back | (t >= i - 0.01) & (off > 0.5), P.h, P.h + (np.clip(P.h, yy - room, yy + room) - P.h) * w)
                spare(c, P, y0, ways)
                n += P.put() > 0.05
    print(n, 'streets past a bridge drawn on from its end; left:', sorted(left, key=lambda v: -abs(v[0])))


def clip(c):
    n = 0
    for j, d in enumerate(c.D):
        if d['k'] != 1 or c.keep.intersects(c.shape[j]):
            continue
        g = shapely.LineString([p[:2] for p in d['pts']])
        P = Patch(c.shape[j], 1)
        at = shapely.points(P.X, P.Z)
        near = shapely.distance(c.shape[j], at)
        P_ = np.asarray(d['pts'], float)
        s0 = np.r_[0, np.cumsum(np.hypot(*np.diff(P_[:, :2], axis=0).T))]
        t = shapely.line_locate_point(g, at)
        y = np.interp(t, s0, (P_[:, 2] + P_[:, -1]) / 2)
        e = np.minimum(t, g.length - t)
        lim = y - 0.03 - 0.3 * np.clip(e / 5, 0, 1)
        up = P.h - lim
        P.h = np.where((up > 0) & (t > 0.05) & (t < g.length - 0.05) & ((near <= 0) | (near < 0.9) & (up < 0.9)), lim, P.h)
        n += P.put() > 0.05
    print(n, 'bridges whose ground came up through them')


def land(c):
    """The ground past a bridge's end, to the bridge's height."""
    R = [shapely.LineString([p[:2] for p in r['pts']]) if len(r['pts']) > 1 else shapely.Point() for r in c.R]
    rt, n, left = shapely.STRtree(R), 0, []
    for j, d in enumerate(c.D):
        if d['k'] != 1 or c.keep.intersects(c.shape[j]):
            continue
        L = Line(d)
        for e in (0, -1):
            o = L.t[0] * -1 if e == 0 else L.t[-1]
            q, y = L.p[e], L.y[e]
            if c.shape[j].length < 8 or [k for k in c.on(*(q + o * 0.8)) if k != j]:
                continue
            g = [height(*(q + o * 1.0 + L.n[e] * v * L.hw[e])) for v in (-0.5, 0, 0.5)]
            if None in g or abs(y - np.median(g)) < 0.1:
                continue
            dy = y - float(np.median(g))
            car = j in c.cars
            if abs(dy) > 2.6 or dy < 0 and abs(dy) > 1.9:
                left.append((round(dy, 1), j, d['n'], [round(v) for v in q]))
                continue
            far = float(np.clip(abs(dy) / (0.07 if car else 0.12), 5, 30))
            box = shapely.LineString([q - o * 3, q + o * far]).buffer(L.hw[e] + 1 + abs(dy) * 2, cap_style='flat')
            # (not onto a street that goes by below)
            by = [i for i in rt.query(box, 'intersects') if c.R[i].get('e', 0) != 1 and R[i].distance(shapely.Point(q)) > L.hw[e] + 1.5 and abs((np.subtract(R[i].coords[-1], R[i].coords[0]) / max(R[i].length, 1e-6)) @ o) < 0.5 and R[i].distance(shapely.Point(q)) < 12]
            if by and abs(dy) > 0.5:
                far = max(4.0, min(far, min(R[i].distance(shapely.Point(q)) for i in by) - 1))
            P = Patch(box, 2)
            u, w = (P.X - q[0]) * o[0] + (P.Z - q[1]) * o[1], np.abs((P.X - q[0]) * o[1] - (P.Z - q[1]) * o[0])
            f = np.clip(1 - np.maximum(u - 1.0, 0) / far, 0, 1)
            f = f * f * (3 - 2 * f)
            f *= np.clip(1 - np.maximum(w - L.hw[e] - 0.7, 0) / max(1.5, abs(dy) * 1.6), 0, 1)
            f *= np.clip(1 + (u + 0.5) / 2.5, 0, 1)
            base = np.where(u < 2, np.clip(P.h, min(g), max(g)), P.h) if dy > 0 else P.h
            P.h = np.where(f > 0, np.maximum(P.h, base + dy * f) if dy > 0 else P.h + dy * f, P.h)
            if dy > 0:
                spare(c, P, y, away(c, j, e))
            n += P.put() > 0.05
    print(n, 'ends of bridges with the ground brought to them; left as they are:', sorted(left, key=lambda v: -abs(v[0])))


# ------------------------------------------------------------------ bridges the list lacks
JOINS = {}


def joins(R, e):
    """The streets that begin or end at a point."""
    if id(R) not in JOINS:
        at = JOINS[id(R)] = {}
        for i, r in enumerate(R):
            if len(r['pts']) > 1:
                for p in {tuple(r['pts'][0][:2]), tuple(r['pts'][-1][:2])}:
                    at.setdefault((round(p[0]), round(p[1])), set()).add(i)
    x, z = round(e[0]), round(e[1])
    return sorted(set().union(*(JOINS[id(R)].get((x + a, z + b), ()) for a in (-1, 0, 1) for b in (-1, 0, 1))))


def chain(R, k, far=40.0):
    """A street's line, and what goes on straightest from its two ends."""
    P, used = [tuple(p[:2]) for p in R[k]['pts']], {k}
    for end in (1, 0):
        got = 0
        while got < far:
            e, b = (P[-1], P[-2]) if end else (P[0], P[1])
            u = np.subtract(e, b) / (math.dist(e, b) or 1)
            best = None
            for i in joins(R, e):
                r = R[i]
                if i in used or r['type'] == RAILWAY:
                    continue
                for q in (r['pts'], r['pts'][::-1]):
                    if abs(q[0][0] - e[0]) < 0.6 and abs(q[0][1] - e[1]) < 0.6:
                        v = np.subtract(q[1][:2], q[0][:2]) / (math.dist(q[0][:2], q[1][:2]) or 1)
                        c = float(u @ v) - 0.02 * abs(r['w'] - R[k]['w'])
                        if c > 0.8 and (best is None or c > best[0]):
                            best = (c, i, [tuple(p[:2]) for p in q])
            if best is None:
                break
            used.add(best[1])
            got += shapely.LineString(best[2]).length
            P = P + best[2][1:] if end else best[2][1:][::-1] + P
    return shapely.LineString(P)


def missing(c, look):
    new = []
    for k, r in enumerate(c.R):
        if r.get('e', 0) != 1 or r['type'] == RAILWAY or len(r['pts']) < 2:
            continue
        l = shapely.LineString([p[:2] for p in r['pts']])
        m = max(2, int(l.length))
        q = [l.interpolate(l.length * i / m) for i in range(m + 1)]
        off = np.ones(m + 1, bool)
        off[c.tree.query(q, 'intersects')[0]] = False
        if not off.any() or c.keep.intersects(l):
            continue
        # how far the ground lies under the bridge beside it, there
        gap = np.zeros(m + 1)
        for i in np.flatnonzero(off):
            j = c.tree.query_nearest(q[i], max_distance=16)
            g = height(q[i].x, q[i].y)
            if len(j) and g is not None:
                gap[i] = top(c.D[int(j[0])], q[i].x, q[i].y) - g
        if (gap > 1.0).sum() * l.length / m < 2.5:
            continue
        L = chain(c.R, k)
        if any(d['line'].hausdorff_distance(L) < 1 or d['line'].buffer(1).contains(l) for d in new):
            continue
        at = [L.project(p) for p, w in zip(q, gap) if w > 1.0]
        a, b = min(at), max(at)
        n = int(L.length)
        s = np.arange(n + 1.0)
        p = np.array([L.interpolate(v).coords[0] for v in s])
        g = np.array([height(*v) if height(*v) is not None else np.nan for v in p])
        t = np.gradient(p, axis=0)
        t /= np.hypot(*t.T)[:, None]
        # the bridge beside it, that goes the same way
        ref, own = np.full(n + 1, np.nan), np.zeros(n + 1, bool)
        for i in range(n + 1):
            pt = shapely.Point(p[i])
            best = None
            for j in c.tree.query(pt, 'dwithin', 16):
                P = c.D[j]['pts']
                u = np.subtract(P[-1][:2], P[0][:2])
                w = c.shape[j].distance(pt)
                e = shapely.LineString([v[:2] for v in P])
                f = e.project(pt)
                if abs(u @ t[i]) < 0.85 * np.hypot(*u) or not (0.05 < f < e.length - 0.05 or w == 0):
                    continue
                if best is None or w < best[0]:
                    best = (w, top(c.D[j], *p[i]), j)
            if best:
                ref[i], own[i] = best[1], best[0] == 0
        ia, ib = int(a), min(n, math.ceil(b))
        near = np.flatnonzero(np.isfinite(ref))
        if not len(near):
            print('  no bridge beside', r['name'], p[ia])
            continue
        ref = np.interp(s, near, ref[near])
        slope = np.abs(np.gradient(g))

        def ashore(i, way):
            while 0 < i + way < n:
                i += way
                if own[i] and way * (i - (ib if way > 0 else ia)) > 3:
                    return i
                if g[i] > ref[i] - 1.0 and np.nanmax(slope[max(0, min(i, i + 3 * way)):max(i, i + 3 * way) + 1]) < 0.07:
                    return i
            return i
        i0, i1 = ashore(ia, -1), ashore(ib, 1)
        at_, off_ = [i0], [(-0.02 if own[i0] else g[i0] - ref[i0] + 0.01)]
        for i in range(i0 + 1, i1):
            if own[i]:
                at_.append(i)
                off_.append(-0.02)
        at_.append(i1)
        off_.append(-0.02 if own[i1] else g[i1] - ref[i1] + 0.01)
        st = np.unique(np.r_[np.arange(i0, i1, 2), i1])
        y = ref[st] + np.interp(st, at_, off_)
        if len(y) > 5:                                    # (no corner in its height where the bridge beside it begins or ends)
            k_ = np.convolve(np.r_[[2 * y[0] - y[1]], y, [2 * y[-1] - y[-2]]], [0.25, 0.5, 0.25], 'valid')
            y[1:-1] = k_[1:-1]
        j = int(c.tree.query_nearest(shapely.Point(p[(ia + ib) // 2]))[0])
        B = c.D[j]
        d = {'k': 1, 'hw': round(r['w'] / 2 + 0.6, 2), 'pts': [[round(float(p[i][0]), 2), round(float(p[i][1]), 2), round(float(h), 2), round(float(h), 2)] for i, h in zip(st, y)],
             'rs': [3] * len(st), 'n': r['name'] or 'silta', 'b': B.get('b', 'girder'), 'land': 1, 'mend': 1}
        if B.get('w'):
            d['w'] = B['w']
        new.append({'d': d, 'line': L, 'len': i1 - i0})
        print('  ', r['name'] or '-', 'w', r['w'], 'long', i1 - i0, 'from', d['pts'][0], 'to', d['pts'][-1], 'ground', round(g[i0], 2), round(g[i1], 2), 'beside', j, B['n'], 'its own from', [int(v) for v in at_[1:-1]][:1], [int(v) for v in at_[1:-1]][-1:])
    print(len(new), 'bridges that were missing:', sum(d['len'] for d in new), 'm')
    c.D += [d['d'] for d in new]
    c.index()


# ------------------------------------------------------------------ underpasses without a bridge
def split(c, k, a, b):
    """A street's piece from a to b metres along it goes up on a bridge."""
    r = c.R[k]
    l = shapely.LineString([p[:2] for p in r['pts']])
    a, b = (0 if a < 1.5 else a), (l.length if b > l.length - 1.5 else b)
    cut = lambda u, v: [[round(x, 2), round(z, 2)] for x, z in shapely.ops.substring(l, u, v).coords]
    r['pts'], r['e'] = cut(a, b), 1
    c.R += [{**r, 'e': 0, 'pts': cut(u, v)} for u, v in ((0, a), (b, l.length)) if v - u > 0.5]


def underways(c):
    """A path or a canal goes under a street there, the registers have no bridge for it, and the ground model leads the street down
    into it and up again (underways.json, from the national road network's list of what lies under a road, on the air photo)."""
    U = json.load(open(os.path.join(ROOT, 'underways.json')))
    for n, u in U.items():
        if not n or 'line' in u:
            continue
        g = shapely.LineString(u['street'])
        m = max(3, round(g.length / 4))
        p = shapely.get_coordinates(shapely.line_interpolate_point(g, np.linspace(0, g.length, m + 1)))
        t = np.gradient(p, axis=0)
        t /= np.hypot(*t.T)[:, None]
        nrm = np.c_[-t[:, 1], t[:, 0]]
        lat = np.linspace(1, -1, 9) * u['half']
        e = []                                            # (as the street lies at its two ends, from side to side)
        for i in (0, m):
            h = np.array([np.median([height(*(p[i] + nrm[i] * w + t[i] * o * (-1 if i == 0 else 1))) for o in (0, 1.5, 3)]) for w in lat])
            mid = np.median(h[2:7])
            e.append(np.clip(h, mid - 0.3, mid + 0.3))
        f = np.linspace(0, 1, m + 1)[:, None]
        Y = e[0] * (1 - f) + e[1] * f
        d = {'k': 1, 'hw': u['half'], 'pts': [[round(float(v), 2) for v in (*q, *y)] for q, y in zip(p, Y)], 'rs': [3] * (m + 1), 'n': n.rstrip(' 2'), 'b': 'girder', 'land': 1, 'mend': 1}
        w = np.asarray(u['under'], float)
        l = shapely.LineString(w[:, :2])
        P = Patch(l, u['w'] + 8)
        pt = shapely.points(P.X, P.Z)
        s, off = shapely.line_locate_point(l, pt), shapely.distance(l, pt)
        y = np.interp(s, np.r_[0, np.cumsum(np.hypot(*np.diff(w[:, :2], axis=0).T))], w[:, 2])
        ends = np.clip(np.minimum(s, l.length - s) / 6, 0, 1)
        over = np.maximum(off - u['w'], 0)
        new = np.where(over == 0, y, np.where(over < 6, np.minimum(P.h, y + over * 2.5), P.h))
        P.h = P.h + (new - P.h) * ends
        moved = P.put()
        S = outline(d, 0)
        for k in range(len(c.R)):
            r = c.R[k]
            if r.get('e', 0) == 0 and r['type'] != RAILWAY and len(r['pts']) > 1:
                q = shapely.LineString([v[:2] for v in r['pts']])
                if not q.intersects(S):
                    continue
                v = [q.project(shapely.Point(z)) for z in shapely.get_coordinates(q.intersection(S))]
                a, b = min(v), max(v)
                along = np.subtract(q.interpolate(b).coords[0], q.interpolate(a).coords[0])
                if b - a > 4 and abs(along @ np.subtract(p[-1], p[0])) > 0.7 * np.hypot(*along) * g.length:
                    split(c, k, a, b)
        if u.get('road'):
            for r in c.R:
                if r.get('e', 0) == 0 and shapely.LineString([v[:2] for v in r['pts']] if len(r['pts']) > 1 else [(0, 0), (1, 1)]).hausdorff_distance(l) < 12:
                    r['w'] = min(r['w'], u['w'] * 2)
        elif not u.get('canal'):
            c.R.append({'type': 'Muu tee', 'name': '', 'w': round(u['w'] * 2 - 0.6, 1), 'e': 0, 's': 2, 'nomark': True, 'pts': [[round(float(v), 2) for v in q[:2]] for q in w]})
        c.D.append(d)
        print('  ', n, 'long', round(g.length), 'wide', u['half'] * 2, 'at', d['pts'][0][2], d['pts'][-1][2], 'floor', w[0, 2], w[-1, 2], 'ground moved', round(moved, 1))
    c.index()


def lines(c, only=None):
    """The ground along a line where nothing above has it right (underways.json, the entries with a line: x, z, height): dug, filled or both."""
    for n, u in json.load(open(os.path.join(ROOT, 'underways.json'))).items():
        if not n or 'line' not in u or (only and n != only):
            continue
        w = np.asarray(u['line'], float)
        l = shapely.LineString(w[:, :2])
        P = Patch(l, u['w'] + 8)
        pt = shapely.points(P.X, P.Z)
        s, off = shapely.line_locate_point(l, pt), np.maximum(shapely.distance(l, pt) - u['w'], 0)
        y = np.interp(s, np.r_[0, np.cumsum(np.hypot(*np.diff(w[:, :2], axis=0).T))], w[:, 2])
        f = np.clip(np.minimum(s, l.length - s) / 3, 0, 1)
        new = np.clip(P.h, y - off * 2 if u['do'] != 'dig' else -1e9, y + off * 2 if u['do'] != 'fill' else 1e9)
        P.h = P.h + (new - P.h) * f
        print('  ', n, u['do'], 'ground moved', round(P.put(), 1))


# ------------------------------------------------------------------ railings across a street
def rails(c):
    road = [shapely.LineString([p[:2] for p in r['pts']]).buffer(max(1.2, r['w'] / 2 - 0.2), cap_style='flat') if len(r['pts']) > 1 and r['type'] != RAILWAY and r.get('e', 0) != -1 else shapely.Polygon() for r in c.R]
    tree = shapely.STRtree(road)
    opened = m = 0
    for j, d in enumerate(c.D):
        if d['k'] != 1 or c.keep.intersects(c.shape[j]):
            continue
        P = np.asarray(d['pts'], float)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        W = np.asarray(d.get('ws') or [d['hw']] * len(P), float)
        n = max(2, round(s[-1] / 0.5))
        u = np.linspace(0, s[-1], n + 1)
        q = np.c_[[np.interp(u, s, P[:, i]) for i in (0, 1)]].T
        t = np.array([P[min(i + 1, len(P) - 1), :2] - P[max(i - 1, 0), :2] for i in range(len(P))])
        t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        t = np.c_[np.interp(u, s, t[:, 0]), np.interp(u, s, t[:, 1])]
        nrm, w = np.c_[-t[:, 1], t[:, 0]], np.interp(u, s, W)
        gaps = {}
        for bit, sg, col in ((1, 1, 2), (2, -1, P.shape[1] - 1)):      # (decks.js edges(): the left edge is the line plus (-dz, dx))
            y = np.interp(u, s, P[:, col])
            e = q + nrm * (w * sg)[:, None]
            out, far, in_ = e + nrm * 0.9 * sg, e + nrm * 2.0 * sg, e - nrm * 0.9 * sg
            hit = {}
            for g, name in ((out, 'o'), (in_, 'i')):
                a, b = tree.query(shapely.points(g), 'intersects')
                for v, r in zip(a, b):
                    hit.setdefault((int(v), name), set()).add(int(r))
            open_ = np.zeros(n + 1, bool)
            for i in range(n + 1):
                both = hit.get((i, 'o'), set()) & hit.get((i, 'i'), set())
                if both and c.held(*out[i], y[i]) and c.held(*far[i], y[i], 0.6):
                    open_[i] = True
                elif [k for k in c.on(*out[i], y[i], 0.3) if k != j and k in c.on(*e[i], y[i], 0.3) and c.shape[k].boundary.distance(shapely.Point(e[i])) > 0.5]:
                    open_[i] = True
            if open_.any():
                a = np.flatnonzero(np.diff(np.r_[False, open_, False].astype(int)))
                g = [[max(0.0, u[a[i]] - 0.6), min(float(s[-1]), u[a[i + 1] - 1] + 0.6)] for i in range(0, len(a), 2)]
                k = [g[0]]
                for v in g[1:]:                           # (a piece of railing under 3 m between two gaps goes too)
                    if v[0] - k[-1][1] < 3:
                        k[-1][1] = v[1]
                    else:
                        k.append(v)
                if k[0][0] < 2:
                    k[0][0] = 0.0
                if k[-1][1] > s[-1] - 2:
                    k[-1][1] = float(s[-1])
                gaps[bit] = k
        if not gaps:
            continue
        S = set(np.round(s, 3))
        for k in gaps.values():
            for a, b in k:
                S |= {round(a, 3), round(b, 3), round((a + b) / 2, 3)}
        S = np.array(sorted(S))
        S = S[np.r_[True, np.diff(S) > 0.05]]
        S[-1] = s[-1]
        d['pts'] = [[round(float(np.interp(v, s, P[:, i])), 3 if i < 2 else 2) for i in range(P.shape[1])] for v in S]
        if d.get('ws'):
            d['ws'] = [round(float(np.interp(v, s, W)), 2) for v in S]
        rs = np.full(len(S), 3)
        for bit, k in gaps.items():
            for a, b in k:
                rs[(S > a + 0.01) & (S < b - 0.01) | (S <= 0.01) & (a <= 0.01) | (S >= s[-1] - 0.01) & (b >= s[-1] - 0.01)] &= ~bit
                m += b - a
        d['rs'] = [int(v) for v in rs]
        opened += 1
    print(opened, 'bridges with their railing opened,', round(m), 'm of it')
    c.index()


def spanned(d, R):
    """The tracks that lay down into a cutting and up again where a street or a path goes through under them: a bridge from rim to rim for each. The map
    they come from (rails.py) calls some of them bridges and forgets the rest; beside a street's bridge it speaks of the street's alone, and the tram
    between its two halves lay in the water. The wires over them, which hung as low, go up with them."""
    V = json.load(open(f'{OUT}/vectors.json'))['decks']
    decks = shapely.STRtree([outline(q, 0) for q in V])
    T = [shapely.LineString(np.cumsum(np.array(t[1:], float).reshape(-1, 2), axis=0) / 10) for t in d['t']]
    near = shapely.STRtree(T)
    own, new, longer, straight = {}, [], 0, 0
    legs = lambda a, b: [round((a + (b - a) * (q + 1) / m) * 10) for q in range(m - 1)] if b - a > 26 and (m := round((b - a) / 24)) > 1 else []
    for b in d['b']:                                       # (those it has go on to the rim where they end before it)
        h, n = T[b[0]], len(b) - 6
        g = lambda s: v if (v := height(*h.interpolate(s).coords[0])) is not None else -99.0
        e = [b[1] / 10, b[2] / 10]
        y = [b[5] / 100, b[-1] / 100]
        for k, way in ((0, -1), (1, 1)):
            if b[3] & 4 << k and any(q is not b and q[0] == b[0] and abs(q[2 - k] / 10 - e[k]) < 2 for q in d['b']) or g(e[k] + way) > y[k] - 0.5:
                continue
            for j in range(1, 46):
                v = e[k] + way * j
                if not 3 < v < h.length - 3:               # (to where the track itself ends)
                    v = min(max(v, 0.0), h.length)
                    if g(v) > y[k] - 0.7:
                        e[k], y[k] = v, max(g(v), y[k] - 0.35)
                    break
                if g(v) > y[k] - 0.35 and abs(g(v) - g(v + way * 3)) < 0.21:
                    e[k], y[k] = v, g(v)
                    break
        if e != [b[1] / 10, b[2] / 10]:
            at = [q / 100 for q in b[5:]]
            if n < 2 or e[1] - e[0] < 70 or max(at) - min(at) < 0.045 * (e[1] - e[0]):         # (a long one with a shape of its own keeps it)
                at = y
            v = np.interp(np.linspace(*e, max(1, math.ceil((e[1] - e[0]) / 10)) + 1), [e[0], *np.linspace(b[1] / 10, b[2] / 10, len(at)), e[1]] if at is not y else e, [y[0], *at, y[1]] if at is not y else y)
            b[1:] = [round(e[0] * 10), round(e[1] * 10), b[3], b[4] or legs(*e), *[round(float(q) * 100) for q in v]]
            longer += 1
        at = np.linspace(b[5], b[-1], len(b) - 5)
        if b[2] - b[1] < 700 and (at - b[5:]).max() > 25:                      # (nor does a short one hang between its ends)
            b[5:] = [round(float(q)) for q in at]
            straight += 1
        own.setdefault(b[0], []).append((b[1] / 10, b[2] / 10))
    for i, t in enumerate(d['t']):
        k, h = t[0] & 15, T[i]
        if t[0] & 16 or h.length < 8:                      # (16: on a street's bridge already)
            continue
        street = 4 <= k < 8                                # (in a street's paving, or in its lawn)
        s = np.arange(0, h.length, 1.0)
        p = shapely.get_coordinates(shapely.line_interpolate_point(h, s))
        g = np.array([height(*q) if height(*q) is not None else np.nan for q in p])
        if not np.isfinite(g).all():
            continue
        for a, b in own.get(i, []):                        # (a bridge it has: level with its ends)
            e = np.flatnonzero((s >= a - 1) & (s <= b + 1))
            if len(e):
                g[e] = np.interp(s[e], [s[e[0]], s[e[-1]]], [g[e[0]], g[e[-1]]])
        if street:
            for q, j in zip(*decks.query(shapely.points(p), 'intersects')):
                if V[j]['k'] == 1 and g[q] < (y := top(V[j], *p[q])) < g[q] + 9:
                    g[q] = y
        # how deep each metre lies under the lower of what is before and behind it; from the deepest out to where it is level again on both sides
        deep = np.zeros(len(s))
        for w in (5, 8, 12, 16, 20, 28):
            if len(s) > 2 * w:
                deep[w:-w] = np.maximum(deep[w:-w], np.minimum(g[:-2 * w], g[2 * w:]) - g[w:-w])
        found, left, most = [], deep.copy(), 34 if street else 60
        while (m := int(left.argmax())) and left[m] > (2.2 if street else 1.5):
            a = next((j for j in range(m, max(m - most, 3), -1) if g[j] - g[m] > 0.7 * deep[m] and abs(g[j] - g[j - 3]) < 0.21), None)
            b = next((j for j in range(m, min(m + most, len(s) - 4)) if g[j] - g[m] > 0.7 * deep[m] and abs(g[j] - g[j + 3]) < 0.21), None)
            if a is None and m <= most and g[0] - g[m] > 0.7 * deep[m]:            # (it ends on the rim, at a switch)
                a = 0
            if b is None and len(s) - m <= most and g[-1] - g[m] > 0.7 * deep[m]:
                b = len(s) - 1
            if a is None or b is None:
                left[max(0, m - 6):m + 7] = 0
                continue
            left[a:b + 1] = 0
            fall = np.diff(g[a:b + 1])
            if b - a <= most and fall.min() < -0.3 and fall.max() > 0.3 and abs(g[b] - g[a]) < 0.05 * (b - a) + 0.3:
                found.append((a, b))
        kept = []
        for a, b in sorted(found):
            if any(a < q[1] + 1 and b > q[0] - 1 for q in kept) or any(a < q[1] and b > q[0] for q in own.get(i, [])):
                continue
            kept.append((a, b))
            y = np.interp(np.linspace(a, b, max(1, math.ceil((b - a) / 10)) + 1), [a, b], [g[a], g[b]])
            rail = 0
            for bit, w in ((1, -1), (2, 1)):               # (a railing where no other track and no street's bridge lies beside it)
                m = 0
                for v in np.linspace(a, b, 9)[1:-1]:
                    c, e = h.interpolate(v - 0.5), h.interpolate(v + 0.5)
                    n = np.array([c.y - e.y, e.x - c.x]) * w / max(c.distance(e), 1e-6)
                    q = shapely.LineString([(c.x + n[0] * 1.2, c.y + n[1] * 1.2), (c.x + n[0] * 6.5, c.y + n[1] * 6.5)])
                    m += len(near.query(q, 'intersects')) > 0 or any(V[j]['k'] == 1 for j in decks.query(q, 'intersects'))
                rail |= bit if m < 3 else 0
            new.append([i, round(a * 10), round(b * 10), rail, legs(a, b), *[round(float(v) * 100) for v in y]])
    d['b'] += new
    # (a switch on a bridge: the track that begins there has a bridge from there to the rim, and is as high as the one it leaves)
    level_ = lambda b, p: float(np.interp(T[b[0]].project(p) * 10, np.linspace(b[1], b[2], len(b) - 5), b[5:]))
    B, all_ = shapely.STRtree([shapely.ops.substring(T[b[0]], b[1] / 10, b[2] / 10) for b in d['b']]), list(d['b'])
    for i, t in enumerate(d['t']):
        h = T[i]
        for end, way in ((0.0, 1), (h.length, -1)) if h.length > 12 and not t[0] & 16 else ():
            o = h.interpolate(end)
            y = max([level_(all_[j], o) / 100 for j in B.query(o, 'dwithin', distance=1.0) if all_[j][0] != i], default=None)
            g = lambda v: v if (v := height(*h.interpolate(end + way * v).coords[0])) is not None else 99.0
            if y is None or g(0) > y - 1 or any(b[0] == i and b[1] / 10 - 2 < end < b[2] / 10 + 2 for b in all_):
                continue
            v = next((v for v in range(3, min(60, int(h.length) - 3)) if g(v) > y - 0.7 and abs(g(v) - g(v + 3)) < 0.21), None)
            if v is None or any(b[0] == i and min(end, end + way * v) < b[2] / 10 and max(end, end + way * v) > b[1] / 10 for b in all_):
                continue
            a, b = sorted((end, end + way * v))
            new.append([i, round(a * 10), round(b * 10), 0, [], *[round(q * 100) for q in ((y, g(v)) if way > 0 else (g(v), y))]])
            d['b'].append(new[-1])
    P = [[T[b[0]].interpolate(b[k] / 10) for k in (1, 2)] for b in d['b']]
    B = shapely.STRtree([shapely.ops.substring(T[b[0]], b[1] / 10, b[2] / 10) for b in d['b']])
    for _ in range(3):
        for i, b in enumerate(d['b']):
            for k in (0, 1):
                up = max([level_(d['b'][j], P[i][k]) for j in B.query(P[i][k], 'dwithin', distance=1.0) if j != i and d['b'][j][0] != b[0]], default=0) - b[5 if k == 0 else -1]
                if 15 < up < 900:
                    f = np.linspace(1 - k, k, len(b) - 5)
                    b[5:] = [round(float(q)) for q in np.array(b[5:]) + f * up]
    if not new:
        return
    at = {}
    for b in new:
        at.setdefault(b[0], []).append((b[1] / 10, b[2] / 10, b[5] / 100, b[-1] / 100))
    tracks_ = sorted(at)
    N = shapely.STRtree([T[j] for j in tracks_])

    def up(x, z):
        """How high the track of a new bridge runs at a point on it."""
        q = shapely.Point(x / 10, z / 10)
        for j in N.query(q, 'dwithin', distance=0.4):
            v = T[tracks_[j]].project(q)
            for a, b, ya, yb in at[tracks_[j]]:
                if a <= v <= b:
                    return ya + (yb - ya) * (v - a) / (b - a)
        return None
    raised = 0
    for key, over in (('c', 0.0), ('s', WIRE)):
        for w in d[key]:
            for e in (0, 1):
                y = up(w[0] + e * w[3], w[1] + e * w[4])
                if y is None or w[2] + e * w[5] >= (y + over) * 100 - 20:
                    continue
                v = round((y + over) * 100)
                w[2], w[5] = (v, w[5] + w[2] - v) if e == 0 else (w[2], v - w[2])
                raised += 1
    for m in d['m']:
        w = m[2] / 1000
        y = [v for o in m[6] if (v := up(m[0] - math.sin(w) * o, m[1] + math.cos(w) * o)) is not None]
        if y and max(y) * 100 > m[3]:
            m[3] = round(max(y) * 100)
    ways = shapely.union_all([T[b[0]].interpolate((b[1] + b[2]) / 20).buffer(16) for b in new])
    print('railway:', longer, 'bridges led on to the rim,', straight, 'that hung between their ends laid straight,', len(new), 'tracks led over the cutting they lay down into, at', len(shapely.get_parts(ways)), 'places;', raised, 'ends of wire raised')


def pillars(R):
    """The railway bridges' own pillars (rails.json; rails.py stands them by the registers' areas alone, which leave out many a small street): none in a
    street's lanes or across a path, but up to 10 m on along the bridge or not at all. And no wall down to the ground where a bridge goes on as another
    (4 at its beginning, 8 at its end, beside the railings' 1 and 2: src/world/hel/rails.js). A second run changes nothing."""
    f = f'{OUT}/rails.json'
    d = json.load(open(f))
    if not d.get('led'):
        spanned(d, R)
        d['led'] = 1
    G = [(shapely.LineString([p[:2] for p in r['pts']]), r['w']) for r in R if r['type'] != RAILWAY and len(r['pts']) > 1 and r.get('e', 0) != 1]
    tree = shapely.STRtree([g for g, _ in G])
    T = [shapely.LineString(np.cumsum(np.array(t[1:]).reshape(-1, 2), axis=0) / 10) for t in d['t']]

    def foot(h, s):
        p, a, b = h.interpolate(s), h.interpolate(max(s - 1, 0)), h.interpolate(min(s + 1, h.length))
        u = np.array([a.y - b.y, b.x - a.x]) / math.dist(a.coords[0], b.coords[0])
        return shapely.LineString([np.array(p.coords[0]) - u * 1.35, np.array(p.coords[0]) + u * 1.35]).buffer(0.45, cap_style='flat')

    def stands(h, s):
        q = foot(h, s)
        # (a wide street is two carriageways drawn as one line: a pillar between them is where it is)
        return not any(G[j][0].distance(q) < (G[j][1] / 2 + 0.3 if G[j][1] < 12 else 0) for j in tree.query(q.buffer(7)))
    ends = {}
    for i, b in enumerate(d['b']):
        for k in (1, 2):
            p = T[b[0]].interpolate(b[k] / 10)
            ends.setdefault(i, []).append((p.x, p.y))
    at = shapely.STRtree([shapely.Point(p) for i in ends for p in ends[i]])
    moved = gone = joined = 0
    for i, b in enumerate(d['b']):
        h, legs = T[b[0]], []
        for l in b[4]:
            o = next((o for o in (0, 2, -2, 4, -4, 6, -6, 8, -8, 10, -10) if (o == 0 or b[1] + 40 < l + o * 10 < b[2] - 40 and all(abs(l + o * 10 - m) > 80 for m in legs)) and stands(h, l / 10 + o)), None)
            gone, moved = gone + (o is None), moved + bool(o)
            legs += [] if o is None else [l + o * 10]
        b[4] = legs
        bits = b[3] & 3
        for k in (0, 1):
            if any(j // 2 != i for j in at.query(shapely.Point(ends[i][k]).buffer(1.2), 'intersects')):
                bits |= 4 << k
        joined += bits > 3 and bits != b[3]
        b[3] = bits
    json.dump(d, open(f, 'w'), separators=(',', ':'))
    open(f, 'a').write('\n')
    print('railway bridges:', moved, 'pillars moved out of a street,', gone, 'taken away;', joined, 'bridges go on as another')


def platforms(R):
    """A platform goes straight on over a street that passes under it (platforms.json; platforms.py led it down to the ground there, one in eleven, into the
    street's own lanes). A second run changes nothing."""
    f = f'{OUT}/platforms.json'
    d = json.load(open(f))
    G = [shapely.LineString([p[:2] for p in r['pts']]).buffer(r['w'] / 2 + 0.5, cap_style='flat') for r in R
         if r['type'] != RAILWAY and r['w'] >= 3 and len(r['pts']) > 1 and r.get('e', 0) != 1]
    tree = shapely.STRtree(G)
    for n, p in enumerate(d['p']):
        o = np.array(p[:2]) / 10
        V = np.array(p[2], float).reshape(-1, 3) / 100
        X = o + V[:, :2]
        m = X.mean(0)
        t = np.linalg.eigh(np.cov((X - m).T))[1][:, 1]
        s = (X - m) @ t
        at = np.unique(np.round(s, 1))
        y = np.array([V[np.abs(s - a) < 0.6, 2].max() for a in at])
        # its level: what most of it within 60 m keeps to
        lev = np.array([np.quantile(y[np.abs(at - a) < 60], 0.7) for a in at])
        low = y < lev - 0.25
        e = np.flatnonzero(np.diff(np.r_[False, low, False].astype(int)))
        area = shapely.union_all([shapely.Polygon(X[p[k][i:i + 3]]).buffer(0.02) for k in (3, 4) for i in range(0, len(p[k]), 3)])
        for a, b in zip(e[::2], e[1::2]):
            if (lev - y)[a:b].max() < 1.2:
                continue
            lo, hi = at[a] - 0.05, at[b - 1] + 0.05
            c, u = m + t * (lo + hi) / 2, np.array([-t[1], t[0]])
            box = shapely.Polygon([m + t * q + u * w for q, w in ((lo, -30), (hi, -30), (hi, 30), (lo, 30))])
            g = area.intersection(box)
            under = [j for j in tree.query(g, 'intersects') if G[j].intersection(g).area > 3]
            if not under:
                continue
            ya, yb = (y[a - 1] if a else None), (y[b] if b < len(at) else None)
            ya, yb = ya if ya is not None else yb, yb if yb is not None else ya
            line = lambda q: ya + (yb - ya) * np.clip((q - lo) / (hi - lo), 0, 1)
            k = (s > lo) & (s < hi)
            V[k, 2] = np.maximum(V[k, 2], line(s[k]))
            for q in p[6]:
                v = (np.array(q[:2]) / 10 - m) @ t
                if lo - 8 < v < hi + 8:
                    q[4] = max(q[4], round(float(line(v)) * 100) - 6)
            print(f'   platform {n}: level over the street at ({c[0]:.0f},{c[1]:.0f}), {hi - lo:.0f} m of it, up to {(lev - y)[a:b].max():.1f} m higher than before')
        p[2] = [int(v) for v in np.round(V * 100).astype(int).ravel()]
    json.dump(d, open(f, 'w'), separators=(',', ':'))


def fences(R):
    """No fence or hedge across a street's lanes (green/*.bin; green.py took them off the registers as they are, and a yard's fence there crosses streets that
    pass on a bridge or were drawn wider since). What runs along a street, a tram's fence or a median's rail, stays. A second run changes nothing."""
    import gzip
    import struct
    street = [r for r in R if r['type'] not in (RAILWAY, 'Raudtee', 'Kergliiklustee', 'Muu tee') and r['w'] >= 3 and r.get('e', 0) != 1 and len(r['pts']) > 1]
    mid = [shapely.LineString([p[:2] for p in r['pts']]) for r in street]
    lanes = [l.buffer(max(0.6, r['w'] / 2 - 0.5), cap_style='flat') for l, r in zip(mid, street)]
    tree = shapely.STRtree(lanes)

    def cut(l):
        """The parts of a line that may stay."""
        for i in tree.query(l, 'intersects'):
            keep = []
            for part in shapely.get_parts(l):
                q = np.asarray(part.coords)
                for a, b in zip(q[:-1], q[1:]):
                    s = shapely.LineString([a, b])
                    if s.length and s.intersects(lanes[i]):
                        at = mid[i].project(s.intersection(lanes[i]).centroid)
                        u, v = (mid[i].interpolate(t) for t in (max(0, at - 1), min(mid[i].length, at + 1)))
                        w = np.array([v.x - u.x, v.y - u.y])
                        if abs(w[0] * (b - a)[1] - w[1] * (b - a)[0]) > 0.5 * (np.hypot(*w) or 1) * s.length:
                            s = s.difference(lanes[i])
                    keep += [g for g in shapely.get_parts(s) if g.geom_type == 'LineString' and g.length]
            l = shapely.line_merge(shapely.MultiLineString(keep))
            if l.is_empty:
                break
        return l

    n = m = 0
    for f in sorted(q for q in os.listdir(f'{OUT}/green') if q.endswith('.bin')):
        a, b = map(int, f[:-4].split('_'))
        o = np.array([-800 + a * 640, -800 + b * 640])
        raw = gzip.open(f'{OUT}/green/{f}').read()
        count, *more = struct.unpack_from('<4H', raw)
        at, out, hit = 8 + 160 * 160, [], 0
        for _ in range(count):
            head = struct.unpack_from('<4B', raw, at)
            pts = np.frombuffer(raw, '<u2', head[2] * 2, at + 4).reshape(-1, 2)
            whole = raw[at:at + 4 + 4 * head[2]]
            at += len(whole)
            l = shapely.LineString(pts / 100 + o) if len(pts) > 1 else None
            if l is None or not l.length or not len(tree.query(l, 'intersects')):
                out.append(whole)
                continue
            left = cut(l)
            if left.length > l.length - 0.3:
                out.append(whole)
                continue
            hit, n, m = hit + 1, n + 1, m + l.length - left.length
            for p in shapely.get_parts(left):
                if p.geom_type == 'LineString' and p.length >= 1:
                    c = np.clip(np.round((np.asarray(p.coords) - o) * 100), 0, 64000).astype('<u2')
                    out.append(struct.pack('<4B', head[0], head[1], len(c), head[3]) + c.tobytes())
        if hit:
            with open(f'{OUT}/green/{f}', 'wb') as g:
                g.write(gzip.compress(struct.pack('<4H', len(out), *more) + raw[8:8 + 160 * 160] + b''.join(out) + raw[at:], 9, mtime=0))
    print('fences and hedges across a street:', n, 'cut,', round(m), 'm taken away')


def stairs(D):
    for (x, z), n, (px, pz, y) in STAIRS:
        for d in D:
            if math.hypot(d['pts'][0][0] - x, d['pts'][0][1] - z) < 3 and len(d['pts']) > n + 1:
                d['pts'][n:] = [[px, pz, y, y]]
                for k in ('ws', 'rs'):
                    if k in d:
                        d[k][n + 1:] = []


DIVES = [((1197.3, -3923.6), 34.3), ((1359.6, -4747.7), 39.7), ((1272.5, -4770.4), 42.3), ((598.5, 10855.9), 6.45)]   # footbridges whose own end lay 0.7 to 3 m under the pavement it goes on as


def dives():
    """Those ends raised (6 % at most from there on), and two pits of the terrain model by the airport road filled. Alone, after bridges.sh; a second run changes nothing."""
    v = json.load(open(f'{OUT}/vectors.json'))
    for (x, z), y in DIVES:
        d, q = min(((d, q) for d in v['decks'] for q in (0, -1)), key=lambda e: math.dist(e[0]['pts'][e[1]][:2], (x, z)))
        for p in d['pts']:
            low = y - 0.06 * math.dist(p[:2], (x, z)) - min(p[2:])
            p[2:] = [round(h + max(0, low), 2) for h in p[2:]]
        print('raised', d['n'], (x, z), 'to', d['pts'][q][2])
    plane([(1191, -3927), (1199.9, -3927), (1199.9, -3911), (1191, -3911)], lambda x, z: 34.3 + np.clip((z + 3923) / 13, 0, 1) * 0.7, low=True)
    # (the airport road's south end: the wall under it leans a metre or two into the street behind it, on the model's 2 m)
    plane([(1205, -3827.9), (1213, -3829.9), (1226.5, -3829.9), (1226.5, -3826), (1205, -3826)], lambda x, z: 33.75 - np.clip((x - 1222) / 6, 0, 1) * 0.6, low=True, side=0.6)
    # (what is left of a bank across a street: the ramp under that end, and Mestarintie's south end, where a wall of 3 m stood in the model)
    plane([(1210, -3846), (1230.5, -3846), (1230.5, -3835.9), (1210, -3835.9)], lambda x, z: 27.35 - (x - 1210) * 0.012 - np.clip((-3838 - z) / 8, 0, 1) * (0.35 + np.clip((x - 1214) / 8, 0, 1) * 0.9), side=0.4)
    plane([(-6955, 4082), (-6943, 4082), (-6943, 4100), (-6955, 4100)], lambda x, z: 15.2 + np.clip((z - 4080) / 20, 0, 1) * 0.9, side=0.6)
    # (Veturitie's bridge by the depot: the street before its south end hung down at one side)
    plane([(-780.1, 6210.1), (-790, 6196), (-780, 6189), (-770, 6205.9), (-770, 6210.1)], lambda x, z: 25.88 - np.maximum(0, (x + 778) * -0.57 + (z - 6208) * -0.82) * 0.09, low=True, side=0.8)
    save()
    json.dump(v, open(f'{OUT}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))


def _stems(k):
    """A square's trees that stand on the tarmac of a street, or right in a car's way where the outlines know no tarmac: which of them."""
    f = f'{OUT}/sec/{k[0]}_{k[1]}.kvs'
    x0, z0 = -800 + 640 * k[0], -800 + 640 * k[1]
    b = gzip.open(f).read()
    n = struct.unpack_from('<I', b, 20)[0]
    t = np.frombuffer(b[len(b) - n * 24:], '<f4').reshape(-1, 6)
    if not n:
        return []
    paved = shapely.Point(0, 0).buffer(0)
    for a in json.load(open(f'{OUT}/bm/{k[0]}_{k[1]}.json'))['drive']:         # (rings one in another, even and odd)
        if len(a) >= 6:
            paved = paved.symmetric_difference(shapely.make_valid(shapely.Polygon(np.reshape(a, (-1, 2)) / 10 + (x0, z0))))
    shapely.prepare(paved)
    p = shapely.points(t[:, 0], t[:, 2])
    out = shapely.contains(paved, p) & (shapely.distance(paved.boundary, p) > 0.3)
    i, j = CARS[0].query(p, predicate='dwithin', distance=1.25)
    for a, c in zip(i, j):
        l = CARS[1][c]
        s = l.project(p[a])
        q, r = (np.array(l.interpolate(np.clip(s + d, 0, l.length)).coords[0]) for d in (-1, 1))
        m = np.array([q[1] - r[1], r[0] - q[0]]) / (math.dist(q, r) or 1)
        side = [shapely.contains_xy(paved, *((q + r) / 2 + m[:, None].T * w * np.arange(2, 9)[:, None]).T).any() for w in (1, -1)]
        out[a] |= not all(side)                                    # (a street's line down the green between its two carriageways: those trees stay)
    return [int(v) for v in np.flatnonzero(out)]


def _posts(k):
    """A square's own distances to the nearest wall or stem without what is no longer there: the bytes, how many square metres of it, or None."""
    import bake
    import houses as H
    import walls as W
    f = f'{OUT}/sec/{k[0]}_{k[1]}.kvs'
    b = gzip.open(f).read()
    _, hn, sn, dn, nv, nt = struct.unpack_from('<4s5I', b)
    o, wide, h, t = 32 + hn * hn * 2 + sn * sn, C.box(*k, 16), [], []
    for q in [(k[0] + i, k[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
        if os.path.exists(f'{OUT}/sec/{q[0]}_{q[1]}.kvs'):
            s = W.load(q)
            for a, e in W.houses(s) if s['nv'] else ():
                P = s['P'][a:e]
                if shapely.box(P[:, 0].min(), P[:, 2].min(), P[:, 0].max(), P[:, 2].max()).intersects(wide):
                    h.append(H.footprint(P.reshape(-1, 3, 3), s['K'][a:e][::3]))
            c = gzip.open(f'{OUT}/sec/{q[0]}_{q[1]}.kvs').read()
            n = struct.unpack_from('<I', c, 20)[0]
            t.append(np.frombuffer(c[len(c) - n * 24:], '<f4').reshape(-1, 6))
    t = np.concatenate(t)
    t = t[shapely.contains_xy(wide, t[:, 0], t[:, 2])]
    old = np.frombuffer(b[o:o + dn * dn], 'u1').reshape(dn, dn)
    new = bake.walls_near(*k, [g for g in h if g is not None], t[:, [0, 2, 3]], CARS[2])
    m = (old < 70) & (new.astype(int) - old > 10)                  # (under 0.4 m to something, and it is gone)
    return (k, np.maximum(old, new).tobytes(), float(m.sum()) / 4) if m.any() else None


def stems():
    """No tree on the tarmac of a street (the laser's trees of 2008 where a street was laid since, the register's a metre off its kerb), and no post
    that nobody sees: what a tree felled since the bake (slabs.py, here) left in the squares' own distances is taken out. A second run changes nothing.
    `mend.py stems 2_14 3_13` does the squares it is given, the circuits' too."""
    global CARS
    from multiprocessing import get_context
    os.environ['CITY'] = 'helsinki'
    sys.path += [os.path.join(ROOT, '..', d) for d in ('tartu', 'bake')]
    v = json.load(open(f'{OUT}/vectors.json'))
    L = [shapely.LineString([p[:2] for p in r['pts']]) for r in v['roads'] if len(r['pts']) > 1 and r.get('e') != -1 and r['type'] != 'Muu tee' and r.get('w', 4) >= 3]
    CARS = shapely.STRtree(L), L, C.drivable()
    own = [tuple(map(int, a.split('_'))) for a in sys.argv[1:] if re.fullmatch(r'-?\d+_-?\d+', a)]      # (named squares alone: a circuit's thread its own)
    sq = own or [k for k in C.squares() if k not in OTHERS and os.path.exists(f'{OUT}/sec/{k[0]}_{k[1]}.kvs')]
    n = post = 0
    with get_context('fork').Pool(3) as pool:
        for k, out in zip(sq, pool.map(_stems, sq, 8)):
            if out:
                f = f'{OUT}/sec/{k[0]}_{k[1]}.kvs'
                b = bytearray(gzip.open(f).read())
                nt = struct.unpack_from('<I', b, 20)[0]
                t = np.frombuffer(bytes(b[len(b) - nt * 24:]), '<f4').reshape(-1, 6)
                struct.pack_into('<I', b, 20, nt - len(out))
                b[len(b) - nt * 24:] = np.delete(t, out, 0).tobytes()
                open(f, 'wb').write(gzip.compress(bytes(b), 6, mtime=0))
                n += len(out)
    print(n, 'trees that stood on the tarmac felled', flush=True)
    done = []
    with get_context('fork').Pool(3) as pool:
        for q in pool.imap_unordered(_posts, sq, 4):
            if q:
                done.append(q)
    for k, new, m2 in done:
        f = f'{OUT}/sec/{k[0]}_{k[1]}.kvs'
        b = bytearray(gzip.open(f).read())
        _, hn, sn, dn = struct.unpack_from('<4s3I', b)
        o = 32 + hn * hn * 2 + sn * sn
        b[o:o + dn * dn] = new
        open(f, 'wb').write(gzip.compress(bytes(b), 6, mtime=0))
        post += m2
    print(round(post), 'm2 of posts that nobody sees out of', len(done), 'squares')


def main():
    if 'dives' in sys.argv:                                # (alone, after bridges.sh)
        return dives()
    if 'stems' in sys.argv:                                # (alone, after slabs.py, pave.py or any bake)
        return stems()
    if 'fences' in sys.argv:                               # (alone, after green.py)
        return fences(json.load(open(f'{OUT}/vectors.json'))['roads'])
    if 'platforms' in sys.argv:                            # (alone, after platforms.py)
        return platforms(json.load(open(f'{OUT}/vectors.json'))['roads'])
    if 'pillars' in sys.argv:                              # (alone, after rails.py)
        return pillars(json.load(open(f'{OUT}/vectors.json'))['roads'])
    c = City()
    if c.v.get('mended'):
        sys.exit('vectors.json has been mended already: begin again from what vectors.py, slabs.py and the bake wrote (README.md, 12)')
    c.D[:] = [d for d in c.D if not any(math.hypot(d['pts'][0][0] - x, d['pts'][0][1] - z) < 3 for x, z in NOWHERE)]
    stairs(c.D)
    hand(c)
    underways(c)
    heights(c)
    bare(c)
    lower(c)
    missing(c, '--look' in sys.argv)
    c.line = [Line(d) for d in c.D]
    c.cars = streets_on(c)
    clip(c)
    regrade(c)
    lines(c)
    land(c)
    rails(c)
    if '--look' not in sys.argv:
        save()
        c.v['mended'] = 1
        for r in c.R:                                      # (in tenths, or a page gets the line as text: src/world/vecpack.js)
            r['pts'] = [[round(p[0], 1), round(p[1], 1)] for p in r['pts']]
        json.dump(c.v, open(f'{OUT}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        pillars(c.R)
        platforms(c.R)
        fences(c.R)


if __name__ == '__main__':
    main()
