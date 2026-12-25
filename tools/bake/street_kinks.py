#!/usr/bin/env python3
"""No bank of earth, step or trench across a street beside a bridge (Martin, 24 Dec 2026: "do in the new cities the usual underpass and overpass audit").

    python3 tools/bake/street_kinks.py city=<folder of public/data> [look]                 (last of all, after under_open.py; a second run finds next to nothing)

Where a bridge ends, the ground model and what was filled or dug for it often reach out over the street next to it: a corner of the embankment lies on
the ramp below, a cut goes on across the lane that runs along the bridge, a street begins with a drop of 3 m. Each street within 24 m of a bridge is
walked a metre at a time as a car would (`node tools/bridge-ends-test.mjs city=...` walks the same way in the game's own code); where its slope changes by
more than KINK over 4 m, its line is drawn again so that it bends softly, held to the old one where that is sound and to every bridge it goes
over, and the ground is laid to it as wide as the street is, with banks. Streets that join it there come down to it over some metres.
SPAN has the trenches that go through under a street and had no bridge over them: they get one. LEAVE has what is so in life, or somebody else's work.
"""
import json
import math
import sys

import numpy as np
import shapely

import bridge_dips as D
import bridge_ends as B

KINK, SOFT, NEAR, OUT = 0.2, 0.11, 24, 60
# name, half width, the middle line [x, z] from end to end, the two edges' heights at its ends (left and right of the way it goes); each carriageway its own
SPAN = {'prn': [('Tallinna-Pärnu-Ikla tee', 5.2, [(2839.8, -2803.1), (2823.2, -2772.1)], [(14.47, 14.47), (15.66, 15.66)]),
                ('Tallinna-Pärnu-Ikla tee', 5.6, [(2830.8, -2808.8), (2814.6, -2778.6)], [(14.84, 14.76), (14.86, 14.80)])]}
# half width, [x, z, height]: the way down there under it, dug as deep as it is on both sides
DUG = {'prn': [(2.6, [(2810.6, -2800.9, 12.25), (2817.6, -2796.9, 11.75), (2836.6, -2785.9, 11.75), (2843.5, -2781.9, 12.4)])]}
LEAVE = {
    'hel': [(-2300, 5565, 175), (-6530, 9090, 275), (-278, 6954, 30), (-6949, 4084, 40), (-664, 6830, 60),                      # (the big road tunnels' mouths: tubes of their own)
            (-1320, 5680, 40), (1218, -3828, 12), (2006, -6147, 10), (602, 10917, 20), (1896, -6396, 14)],                                         # (a yard's road up the rock over a tunnel; under a bridge's edge; two dead ends; 9 m of a street between two ramps)
    'hml': [(2095, 1350, 60), (2016, 1068, 60)],                                                                                # (the motorway's tunnel under the shopping centre)
}


def span(v):
    n = 0
    for name, hw, line, y in SPAN.get(B.CITY, []):
        if any(d.get('span') == 1 and math.dist(d['pts'][0][:2], line[0]) < 1 for d in v['decks']):
            continue
        m = max(2, round(math.dist(*line) / 2))
        t = [i / m for i in range(m + 1)]
        v['decks'].append({'k': 1, 'hw': hw, 'pts': [[round(a + (b - a) * u, 2) for a, b in zip((*line[0], *y[0]), (*line[1], *y[1]))] for u in t], 'rs': [3] * (m + 1), 'n': name, 'b': 'girder', 'land': 1, 'span': 1})
        n += 1
    return n


def dig():
    """The way under a new bridge as deep as beside it, and the street before each of its ends as high as the end."""
    for hw, line in DUG.get(B.CITY, []):
        g, P = shapely.LineString([q[:2] for q in line]), np.asarray(line, float)
        at = [g.project(shapely.Point(q[:2])) for q in line]
        x0, z0, x1, z1 = g.bounds
        Q = B.Patch(x0 - 8, z0 - 8, x1 + 8, z1 + 8)
        q = shapely.points(Q.X, Q.Z)
        off, h = shapely.distance(g, q), np.interp(shapely.line_locate_point(g, q), at, P[:, 2])
        Q.h = np.where(off < hw + 4, np.minimum(Q.h, h + np.maximum(off - hw, 0) / 1.4), Q.h)
        Q.put()
    P = [(hw, np.asarray(line[::o], float), y[::o]) for _, hw, line, y in SPAN.get(B.CITY, []) for o in (1, -1)]
    for i, (hw, line, y) in enumerate(P):
        u = (line[0] - line[1]) / math.dist(*line)                        # (off the bridge, at its first end)
        Q = B.Patch(*(line[0] - 24), *(line[0] + 24))
        X, Z = Q.X - line[0][0], Q.Z - line[0][1]
        t, a = X * u[0] + Z * u[1], X * u[1] - Z * u[0]
        near = np.ones(t.shape, bool)
        for j, (_, l2, y2) in enumerate(P):                               # (between two carriageways each has its half, the higher one a step more)
            if j // 2 != i // 2 and math.dist(l2[0], line[0]) < 24:
                near &= np.abs(a) <= np.abs((Q.X - l2[0][0]) * u[1] - (Q.Z - l2[0][1]) * u[0]) + 0.9 * np.sign(np.mean(y[0]) - np.mean(y2[0]))
        up = (np.mean(y[0]) - np.mean(y[1])) / math.dist(*line)
        w, side = np.clip(1 - t / 16, 0, 1), np.clip((np.abs(a) - hw - 1.5) / 4, 0, 1)
        w = np.where(t < 0, 1, w * w * (3 - 2 * w)) * (1 - side * side * (3 - 2 * side))
        want = np.mean(y[0]) + up * np.minimum(t, 4) - np.where(t < 0, 0.012, 0)
        Q.h = np.where(near & (t > -3.2) & (t < 16) & np.isfinite(Q.h), Q.h + (want - Q.h) * w, Q.h)
        Q.put()


def stands(c, x, z, y):
    """What a car at height y stands on there, as the game has it: the highest bridge that is not over it, or the ground."""
    g, k = B.height(x, z), None
    for j in c.dt.query(shapely.Point(x, z), 'intersects'):
        t = float(c.D[j].top(x, z))
        if t < y + 0.6 and not t < g:
            g, k = t, j
    t = B.lid(x, z)                                                       # (or the lid of a tunnel's trench)
    if t is not None and t < y + 0.6 and not t < g:
        g, k = t, -1
    return g, k


def soft(y, held, roof):
    """The softest line near y: exact where held, under roof, its slope changing by less than SOFT over 4 m."""
    n = len(y)
    d2 = np.zeros((n - 2, n))
    d2[np.arange(n - 2), np.arange(n - 2)], d2[np.arange(n - 2), np.arange(n - 2) + 1], d2[np.arange(n - 2), np.arange(n - 2) + 2] = 1, -2, 1
    q, best = d2.T @ d2, None
    for size in (5, 7, 10, 14, 19, 26, 34):
        new, pin = y.copy(), np.zeros(n, bool)
        for _ in range(14):
            w = np.where(held, 1e4, np.where(pin, 1e2, 1 / (1 + np.abs(new - y) / 0.3) / size ** 4 * 40))
            new = np.linalg.solve(q + np.diag(w), w * np.where(pin & ~held, np.minimum(roof, y), y))
            pin |= ~held & (new > roof + 0.03)
        k = float((np.abs(new[8:] - 2 * new[4:-4] + new[:-8]) / 4).max())
        if best is None or k < best[1]:
            best = new, k
        if k < SOFT:
            break
    return best


def main():
    look = 'look' in sys.argv
    v = json.load(open(f'{B.DIR[0]}/vectors.json'))
    laid = span(v)
    if laid:
        print(f'{B.CITY}: {laid} bridges laid over a trench across a street')
        if look:
            return
        json.dump(v, open(f'{B.DIR[0]}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        dig()
    c, n, left = D.Map(), 0, []
    order = [i for i, r in enumerate(c.R) if r.get('e', 0) != 1 and r['w'] >= 4 and not c.keep.intersects(c.L[i]) and c.dt.query(c.L[i], 'dwithin', NEAR).size]
    for i in order:
        l = c.L[i]
        # it, and 60 m of the streets it goes on as
        a, sa = c.on(i, 0, OUT)
        b, sb = c.on(i, 1, OUT)
        P = np.concatenate([q[::-1] for q in a[::-1]] + [np.asarray(l.coords)] + b)
        P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 0.01]]
        g = shapely.LineString(P)
        lo = g.project(shapely.Point(l.coords[0]))
        g0, g1 = max(0, lo - OUT), min(g.length, lo + l.length + OUT)
        g = B.cut(g, g0, g1)
        lo -= g0
        s = np.arange(0, g.length, 1.0)
        if len(s) < 20:
            continue
        pt = shapely.line_interpolate_point(g, s)
        p = shapely.get_coordinates(pt)
        by = shapely.distance(shapely.union_all([c.D[k].shape for k in c.dt.query(g, 'dwithin', NEAR)]), pt)
        j0 = int(lo + np.argmax(by[int(lo):max(int(lo) + 1, int(lo + l.length))]))      # (begun where it is clear of the bridges)
        if any(float(c.D[k].top(*p[j0])) > B.height(*p[j0]) + 0.6 for k in c.dt.query(pt[j0], 'intersects')):
            continue                                                      # (a scrap of a street that the bridge lies over from end to end: nobody drives down there)
        up = np.zeros(len(p), bool)                                       # (where it goes on as a street the map has on a bridge)
        for j in (*sa, *sb):
            if c.R[j].get('e', 0) == 1:
                up |= (shapely.distance(c.L[j], pt) < 0.1) & (shapely.distance(l, pt) > 0.5)
        y, on = np.full(len(p), np.nan), np.zeros(len(p), bool)
        for o in (1, -1):
            h = max(B.height(*p[j0]), B.lid(*p[j0]) or -1e3)
            for j in range(j0, len(p) if o > 0 else -1, o):
                t, w = stands(c, *p[j], h + (2.5 if up[j] else 0))
                if t != t:
                    break
                y[j], on[j], h = t, w is not None, t
        ok = np.flatnonzero(np.isfinite(y))
        if len(ok) < 20:
            continue
        p, y, on, by = p[ok[0]:ok[-1] + 1], y[ok[0]:ok[-1] + 1], on[ok[0]:ok[-1] + 1], by[ok[0]:ok[-1] + 1]
        lo -= ok[0]
        if len(y) < 20:
            continue
        g = shapely.LineString(p)
        k = np.r_[[0] * 4, (y[8:] - 2 * y[4:-4] + y[:-8]) / 4, [0] * 4]
        s = np.arange(len(y), dtype=float)
        bad = (np.abs(k) > KINK) & (by < NEAR) & (s >= lo - 1) & (s <= lo + l.length + 1)
        bad &= ~np.array([any(math.hypot(q[0] - e[0], q[1] - e[1]) < e[2] for e in LEAVE.get(B.CITY, ())) for q in p])
        if not bad.any():
            continue
        name, at = c.R[i].get('name') or c.R[i]['type'], p[int(np.argmax(np.abs(k) * bad))]
        roof = np.full(len(y), 1e3)                                       # (what goes over it: 4.4 m of room, or what it had)
        for j, q in enumerate(p):
            for w in c.dt.query(shapely.Point(q), 'intersects'):
                t = float(c.D[w].top(*q))
                if t > y[j] + 1.5 and not on[j] and not (on[max(0, j - 12):j + 13] & (np.abs(y[max(0, j - 12):j + 13] - t) < 0.8)).any():      # (not the one it is about to go up on)
                    roof[j] = min(roof[j], max(t - 4.4, min(y[j], np.median(y[max(0, j - 15):j + 16]))))
        f = np.flatnonzero(bad)
        e0, e1 = max(0, f[0] - 45), min(len(y), f[-1] + 46)
        held = on.copy()
        if e0 > 0:                                                        # (a street that simply ends there is free to its end)
            held[:e0 + 2] = True
        if e1 < len(y):
            held[e1 - 2:] = True
        new, rest = soft(y, held, roof)
        up = new - y
        if rest > KINK or np.abs(up).max() < 0.1:
            left.append((name, at, rest, np.abs(k).max(), 'held by the bridges' if rest > KINK else 'nothing to move'))
            if rest > 0.8 * np.abs(k[bad]).max():
                continue
        n += 1
        own = {i, *sa, *sb}
        ways = [(g, max(c.w[j] for j in own if c.R[j].get('e', 0) != 1), s, new, up, ~on)]
        for j in c.rt.query(g, 'dwithin', 0.6):                           # (what joins it there or crosses it comes to it over some metres)
            if int(j) in own or c.R[j].get('e', 0) == 1:
                continue
            q = shapely.ops.nearest_points(c.L[j], g)[0]
            u, m = c.L[j].project(q), min(int(round(g.project(q))), len(up) - 1)
            if abs(up[m]) < 0.05 or on[m]:
                continue
            for o in (1, -1):
                z = B.cut(c.L[j], u, c.L[j].length) if o > 0 else B.cut(c.L[j], 0, u).reverse()
                far = min(max(15, abs(up[m]) / 0.05), z.length)
                if far < 2:
                    continue
                own.add(int(j))
                t = np.arange(0, far + 1)
                r = shapely.get_coordinates(shapely.line_interpolate_point(z, t))
                h = np.array([B.height(*q) for q in r])
                w = np.clip(1 - t / max(15, abs(up[m]) / 0.05), 0, 1)
                w = w * w * (3 - 2 * w)
                if np.isfinite(h).all():
                    ways.append((shapely.LineString(r), c.w[j], t, h + w * up[m], w * up[m], np.ones(len(t), bool)))
        others = [(c.L[j], c.w[j]) for j in c.rt.query(g, 'dwithin', 25) if int(j) not in own and c.R[j].get('e', 0) != 1]
        most = 0.0
        for g2, wide, t, h, u, free in ways:
            x0, z0, x1, z1 = g2.bounds
            r = wide / 2 + 3 + 1.5 * float(np.abs(u).max())
            Q = B.Patch(x0 - r, z0 - r, x1 + r, z1 + r)
            q = shapely.points(Q.X, Q.Z)
            d, off = shapely.line_locate_point(g2, q), shapely.distance(g2, q)
            d2 = np.interp(d, t, np.abs(u) * free)
            want, room = np.interp(d, t, h), np.maximum(off - wide / 2 - 0.9, 0) / 1.4
            m = (off < r) & (d2 > 0.02) & np.isfinite(Q.h)
            for o, w in others:
                m &= ~(shapely.distance(o, q) < w / 2 + 0.6) | (off < wide / 2)
            for w in c.dt.query(g2, 'dwithin', r):                        # (nothing comes up through a bridge)
                f = shapely.contains_xy(c.D[w].shape, Q.X, Q.Z)
                if f.any():
                    m &= ~(f & (want > c.D[w].top(Q.X, Q.Z) - 0.03))
            Q.h = np.where(m, np.clip(Q.h, want - room, want + room), Q.h)
            most = max(most, Q.put())
        print(f'   {name} at ({at[0]:.0f},{at[1]:.0f}), {c.w[i]:.0f} m wide: its slope changed by {np.abs(k[bad]).max() * 100:.0f} % over 4 m, {rest * 100:.0f} now; {up.min():+.1f} to {up.max():+.1f} m over {int((np.abs(up) > 0.05).sum())} m')
    print(f'{B.CITY}: {n} streets beside a bridge evened out')
    for name, at, rest, was, why in left:
        print(f'   left: {name} at ({at[0]:.0f},{at[1]:.0f}): {was * 100:.0f} %, {rest * 100:.0f} at best, {why}')
    if not look:
        w = [q for q in B.SQ.values() if q.file and q.moved]
        for q in w:
            q.write()
        print(len(w), 'squares written')


if __name__ == '__main__':
    main()
