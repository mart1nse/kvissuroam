#!/usr/bin/env python3
"""No bridge that ends down in the bank it spans from (Martin, 24 Dec 2026: "also roads going smoothly onto bridge and back").

    python3 tools/bake/bridge_dips.py city=<folder of public/data> [look]        (first of all, before bridge_gaps.py; a second run finds nothing)

A ground model has its bridges cut out, and often some metres of the road before them too: a cut or a river bank goes on up to there. A bridge's end was given
the ground's height at that spot, so one end lay 1 to 7 m too low and the street ran down to it and up again, where the bridge beside it goes straight across.
Each street over a bridge is followed 90 m to both sides, and its line is drawn taut over such a dip: the bridge's ends come up to it, and the ground
between them and where the street has its true height again is filled as wide as the street is, with banks. A valley that a street really goes down
into is no dip: it bends softly (FLAT), or stands in REAL.
"""
import json
import math
import sys

import numpy as np
import shapely

import bridge_ends as B

FLAT, TAUT = 400.0, 1500.0                                # m: a hollow rounder than this is real; how round the line over a dip is
DEEP, FAR = 0.45, 90
REAL = {'hel': [(962, -10251), (3961, 1563), (1779, -6582), (-6593, 9372), (1145, -4268), (-878, 6073), (9019, -888), (4122, 484), (-8488, -2031), (2765, 8173), (-830, 6131)]}      # (looked at one by one: a brook's valley, the old river bridge, two ramps down, ...)


def over(y, r):
    """The line over a profile (a point a metre) that nowhere hollows more than a circle of r m; past its ends it goes on as it was going."""
    n, m = 150, min(12, len(y) - 1)
    t = np.arange(1, n + 1)
    y = np.r_[(y[0] + (y[0] - y[m]) / m * t)[::-1], y, y[-1] + (y[-1] - y[-1 - m]) / m * t]
    s = np.arange(len(y), dtype=float)
    q = (s[:, None] - s[None, :]) ** 2 / (2 * r)
    return ((y[None, :] - q).max(1)[:, None] + q).min(0)[n:-n]


class Map(B.City):
    def top(s, x, z, y):
        """The street's height at a point: a bridge's or the ground's, whichever is nearer to y, and which bridge."""
        g, out = B.height(x, z), (math.inf, None, None)
        l = B.lid(x, z)                                                   # (over a tunnel's trench its lid is the ground)
        if l is not None and abs(l - y) < abs(g - y):
            g = l
        for k in s.dt.query(shapely.Point(x, z), 'intersects'):
            t = float(s.D[k].top(x, z))
            out = min(out, (abs(t - y), t, int(k)), key=lambda v: v[0])
        if out[1] is None or out[0] > 2.5 or g == g and abs(g - y) < out[0] - 0.05:
            return g, None
        return out[1], out[2]

    def on(s, i, end, n=FAR):
        """The street on from an end of street i, the straightest way: its line, and the streets it takes."""
        c = np.asarray(s.L[i].coords)
        c = c if end else c[::-1]
        p, d = c[-1], c[-1] - c[max(-len(c), -2)]
        out, seen, m = [], [i], 0.0
        while m < n:
            best = None
            for k in s.et.query(shapely.Point(p), 'dwithin', 1.0):
                q, j = s.ends[k]
                if j in seen:
                    continue
                v = np.asarray(s.L[j].coords)
                v = v if np.hypot(*(v[0] - p)) < 1.0 else v[::-1]
                a = (v[1] - v[0]) @ d / max(np.hypot(*(v[1] - v[0])) * np.hypot(*d), 1e-9)
                if best is None or a > best[0]:
                    best = a, j, v
            if best is None or best[0] < 0.5:
                break
            _, j, v = best
            seen.append(j), out.append(v)
            m += s.L[j].length
            p, d = v[-1], v[-1] - v[-2]
        return out, seen[1:]


def beside(o, g, y, up):
    """Does another street lie in the same dip beside this one (the other carriageway, a path along it)? Then it is no reason to leave the ground as it is."""
    u = np.arange(0, o.length, 2.0)
    q = shapely.line_interpolate_point(o, u)
    f, off = shapely.line_locate_point(g, q), shapely.distance(g, q)
    j = np.clip(np.round(f).astype(int), 0, len(y) - 1)
    m = (off < 20) & (up[j] > 0.2)
    if m.sum() < 2:
        return False
    p = shapely.get_coordinates(q)
    h = np.array([B.height(*v) if w else np.nan for v, w in zip(p, m)])
    along = abs(np.ptp(f[m])) > 0.8 * np.hypot(*np.ptp(p[m], axis=0))
    return along and float(np.nanmedian(np.abs(h - y[j])[m])) < 0.8


def main():
    c, look, n, done = Map(), 'look' in sys.argv, 0, []
    order = 2 * sorted((i for i, r in enumerate(c.R) if r.get('e', 0) == 1 and c.L[i].length > 3 and r['w'] >= 4), key=lambda i: -c.L[i].length)      # (twice: the other carriageway's ground may stand in the way at first)
    for i in order:
        l = c.L[i]
        m = l.interpolate(0.5, normalized=True)
        t = np.subtract(l.interpolate(min(l.length, l.length / 2 + 2)).coords[0], l.interpolate(max(0, l.length / 2 - 2)).coords[0])
        k = [j for j in c.dt.query(m, 'intersects') if abs(t @ c.D[j].t[np.argmin(np.hypot(*(c.D[j].P[:, :2] - m.coords[0]).T))]) > 0.7 * np.hypot(*t)]      # (its own, not one that crosses it)
        if not len(k) or c.keep.intersects(l) or any(math.dist(m.coords[0], q) < 25 for q in REAL.get(B.CITY, ())):
            continue
        a, sa = c.on(i, 0)
        b, sb = c.on(i, 1)
        P = np.concatenate([v[::-1] for v in a[::-1]] + [np.asarray(l.coords)] + b)
        P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 0.01]]
        g = shapely.LineString(P)
        mid = g.project(m)
        lo, hi = max(0, mid - l.length / 2 - FAR), min(g.length, mid + l.length / 2 + FAR)
        g = B.cut(g, lo, hi)
        mid -= lo
        p = shapely.get_coordinates(shapely.line_interpolate_point(g, np.arange(0, g.length, 1.0)))
        y, at, j0 = np.full(len(p), np.nan), [None] * len(p), min(round(mid), len(p) - 1)
        for o in (1, -1):
            h = max(float(c.D[j].top(m.x, m.y)) for j in k)
            for j in range(j0, len(p) if o > 0 else -1, o):
                t, w = c.top(*p[j], h)
                if t != t:
                    break
                y[j], at[j], h = t, w, t
        ok = np.flatnonzero(np.isfinite(y))
        if len(ok) < 30:
            continue
        p, y, at = p[ok[0]:ok[-1] + 1], y[ok[0]:ok[-1] + 1], at[ok[0]:ok[-1] + 1]
        held = np.array([w is not None for w in at])
        hop = np.abs(np.diff(y))
        hop = np.flatnonzero((hop > 2.6) | (hop > 0.6) & held[1:] & held[:-1])      # (from there on it is not this street: the line went over to a road a storey lower)
        j = j0 - ok[0]
        lo, hi = max([h + 1 for h in hop if h < j], default=0), min([h + 1 for h in hop if h >= j], default=len(y))
        if hi - lo < 30:
            continue
        p, y, at, held = p[lo:hi], y[lo:hi], at[lo:hi], held[lo:hi]
        g = shapely.LineString(p)
        a0 = b0 = j - lo                                              # (its own bridge, and 15 m to both sides)
        while a0 > 0 and held[max(0, a0 - 4):a0].any():
            a0 -= 1
        while b0 < len(y) - 1 and held[b0 + 1:b0 + 5].any():
            b0 += 1
        near = (np.arange(len(y)) >= a0 - 15) & (np.arange(len(y)) <= b0 + 15)
        dip = over(y, FLAT) - y
        if (dip * near).max() < DEEP:                                 # (or the next one's)
            near = np.convolve(held, np.ones(25), 'same') > 0
        if not held.any() or (dip * near).max() < DEEP:
            continue
        s0 = int(np.argmax(dip * near))
        for r in (TAUT, 800.0, FLAT):                                 # (rounder where the tauter line would reach past what is known)
            new, e = over(y, r), [s0, s0]
            while e[0] > 0 and new[e[0]] - y[e[0]] > 0.03:            # (only the hollow that dip is in)
                e[0] -= 1
            while e[1] < len(y) - 1 and new[e[1]] - y[e[1]] > 0.03:
                e[1] += 1
            if e[0] > 1 and e[1] < len(y) - 2:
                break
        else:                                                         # (cut off by the map's edge or a street's end: nothing says how high it is there)
            continue
        up = np.where((np.arange(len(y)) >= e[0]) & (np.arange(len(y)) <= e[1]), new - y, 0)
        s = np.arange(len(y), dtype=float)
        l = np.array([v if v is not None else np.nan for v in (B.lid(*q) for q in p)], float)
        if (np.abs(l - y) < 0.3).any():                               # (a tunnel's lid stays, and so the street comes down to it)
            w = np.clip(np.abs(s[:, None] - s[np.abs(l - y) < 0.3]).min(1) / 20, 0, 1)
            up *= w * w * (3 - 2 * w)
            if up.max() < 0.1:
                continue
        n += 1
        text = f'   {c.R[i]["name"] or "-"} at ({m.x:.0f},{m.y:.0f}): up by {up.max():.1f} m at ({p[s0][0]:.0f},{p[s0][1]:.0f}), {e[1] - e[0]} m of it'
        # its bridges
        for k in {w for w in at if w is not None}:
            d = c.D[k]
            u = shapely.line_locate_point(g, shapely.points(d.P[:, :2]))
            off = shapely.distance(g, shapely.points(d.P[:, :2]))
            if np.ptp(u) < 0.5 * d.line.length:                       # (one that crosses it)
                continue
            r = np.where((np.interp(u, s, up) > 0.02) & (off < d.W + 3), np.interp(u, s, y + up) - (d.P[:, 2] + d.P[:, 3]) / 2, 0).clip(0)      # (up to the line, not by so much: the other carriageway may have raised it)
            for q, v in zip(d.d['pts'], r):
                q[2:4] = [round(h + float(v), 2) for h in q[2:4]] if len(q) > 3 else [round(q[2] + float(v), 2)]
            d.__init__(d.d)
        # and the ground before them
        own = {i, *sa, *sb}
        ways = [(g, max(c.w[j] for j in own if c.R[j].get('e', 0) != 1) if any(c.R[j].get('e', 0) != 1 for j in own) else c.w[i], s, y + up, up, ~(held & np.r_[held[2:], True, True] & np.r_[True, True, held[:-2]]))]
        for j in c.rt.query(g, 'dwithin', 0.6):                       # (a street that leaves it there comes down to its own height over some metres)
            if int(j) in own or c.R[j].get('e', 0) == 1:
                continue
            for f in (0, -1):
                q = shapely.Point(c.L[j].coords[f])
                v = min(int(round(g.project(q))), len(up) - 1)
                if q.distance(g) < 1.0 and up[v] > 0.05 and not held[v]:
                    own.add(int(j))
                    t = np.arange(0, min(max(15, up[v] / 0.05), c.L[j].length) + 1)
                    l2 = c.L[j] if f == 0 else c.L[j].reverse()
                    z = shapely.get_coordinates(shapely.line_interpolate_point(l2, t))
                    w = np.clip(1 - t / max(15, up[v] / 0.05), 0, 1)
                    w = w * w * (3 - 2 * w)
                    h = np.array([B.height(*r) for r in z])
                    if len(z) > 1 and np.isfinite(h).all():
                        ways.append((shapely.LineString(z), c.w[j], t, h + w * up[v], w * up[v], np.ones(len(t), bool)))
        others = [(c.L[j], c.w[j]) for j in c.rt.query(g, 'dwithin', 25) if int(j) not in own and c.R[j].get('e', 0) != 1 and not beside(c.L[j], g, y, up)]
        most = 0.0
        for g2, wide, t, h, u, free in ways:
            x0, z0, x1, z1 = g2.bounds
            r = wide / 2 + 3 + 1.6 * float(u.max())
            Q = B.Patch(x0 - r, z0 - r, x1 + r, z1 + r)
            pt = shapely.points(Q.X, Q.Z)
            f, off = shapely.line_locate_point(g2, pt), shapely.distance(g2, pt)
            rise = np.interp(f, t, u * free)
            want = np.interp(f, t, h) - 0.02 - np.maximum(off - wide / 2 - 1.0, 0) / 1.6
            m2 = (rise > 0.02) & (off < r) & (want > Q.h) & ((off > wide / 2 + 1) | (want - Q.h < rise + 2.5))      # (never the deep place under a bridge)
            for o, w in others:
                a = shapely.distance(o, pt) < w / 2 + 0.6
                if (a & m2).any():
                    if (Q.h - want)[a & m2].min() < -0.4 and o.crosses(g2):
                        text += f'; {w:.0f} m street crosses there'
                    m2 &= ~a
            Q.h = np.where(m2, want, Q.h)
            most = max(most, Q.put())
        print(text + f'; ground filled up to {most:.1f} m')
        done.append((round(m.x), round(m.y)))
    print(f'{B.CITY}: {len(set(done))} streets over a bridge lay in a dip')
    if look:
        return
    v = json.load(open(f'{B.DIR[0]}/vectors.json'))
    own = [d for d in v['decks'] if d['k'] == 1 and not d.get('mend') == 'no']
    assert len(own) == len(c.D)
    for a, b in zip(own, c.D):
        a['pts'] = b.d['pts']
    json.dump(v, open(f'{B.DIR[0]}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for q in B.SQ.values():
        if q.file and q.moved:
            q.write()


if __name__ == '__main__':
    main()
