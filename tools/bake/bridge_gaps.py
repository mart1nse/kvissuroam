#!/usr/bin/env python3
"""No hole in a street's bridge (Martin, 24 Dec 2026: "also roads going smoothly onto bridge and back").

    python3 tools/bake/bridge_gaps.py city=<folder of public/data> [look]        (half a minute for a big city; before bridge_ends.py)

A street on a bridge is often carried by several ribbons laid beside and after one another: the outside of a bend where two of them meet, a
corner where one is cut askew, the strip between two that do not quite touch. A wheel fell through there, or a railing stood in the middle of the
carriageway. Every half metre of every street that the list says is on a bridge is looked at: what no bridge holds, and a car can get to from
the street or lies between two of its bridges, gets a plate of its own at the height of what is round it (a deck as the others are, `gap: 1`), with a
railing where it ends in the air; the railings between it and its bridges are opened. Run again it takes its own plates out first and lays them anew.
First of all bridges that meet at one point are brought to one height there (`joints`: Helsinki's Lentoasemantie had two of them 1.84 m apart), and a
car's bridge that kinks by over 5 % within 4 m is drawn out (`even`).
"""
import json
import math
import sys

import numpy as np
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree

import bridge_ends as B

C = 0.25                                                  # m: a cell
WHOLE = B.CITY in ('hel', 'riga')
NEAR = 0.8                                                # m: this near a street's height a bridge or the ground holds it


def over(d, X, Z):
    """What the game says (onDeck in src/world/data.js, onWhole in the cities made since): whether the bridge has each point on it, its height there."""
    P, W, n = d.P, d.W, len(d.P)
    whole = WHOLE or d.d.get('wh') == 1                   # (lids.py: Tartu's and Tallinn's away from their laps)
    y, seg, side, end = np.full(X.shape, np.nan), np.full(X.shape, -1), np.zeros(X.shape), np.zeros(X.shape, bool)
    V = np.diff(P[:, :2], axis=0)
    l = np.hypot(*V.T)
    ll = np.maximum(l * l, 1e-9)

    def t_(i, k):
        return ((X[k] - P[i, 0]) * V[i, 0] + (Z[k] - P[i, 1]) * V[i, 1]) / ll[i]
    # (each piece asks only the points near it: twelve pieces' box first, then its own)
    out = np.maximum(W[1:], W[:-1]) * 1.01 + l * 0.2 + 0.3
    lo, hi = np.minimum(P[1:, :2], P[:-1, :2]) - out[:, None], np.maximum(P[1:, :2], P[:-1, :2]) + out[:, None]
    near = []
    for a in range(0, n - 1, 12):
        x0, z0, x1, z1 = *lo[a:a + 12].min(0), *hi[a:a + 12].max(0)
        some = np.flatnonzero((X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1))
        for i in range(a, min(a + 12, n - 1)):
            k = some[(X[some] >= lo[i, 0]) & (X[some] <= hi[i, 0]) & (Z[some] >= lo[i, 1]) & (Z[some] <= hi[i, 1])] if len(some) else some
            if len(k):
                near.append((i, k))
    for square in ((True, False) if whole else (False,)):     # (first what a piece has squarely, then what only reaches past an end of one)
        for i, k in near:
            k = k[seg[k] < 0]
            if l[i] < 1e-4 or not len(k):
                continue
            a, b, (dx, dz) = P[i], P[i + 1], V[i]
            t = t_(i, k)
            lat = ((Z[k] - a[1]) * dx - (X[k] - a[0]) * dz) / l[i]
            tc = np.clip(t, 0, 1)
            hw = W[i] + (W[i + 1] - W[i]) * tc
            if square:
                m = (t == tc) & (np.abs(lat) <= hw)
            else:
                m = (t >= (-0.2 if i > 0 else -0.15)) & (t <= (1.2 if i < n - 2 else 1.15)) & (np.abs(lat) <= hw)
                if whole:                                     # (on the outside of the bend between two, not over the next one's length)
                    m &= ((t >= 0) | (i == 0) | (t_(i - 1, k) > 1)) & ((t <= 1) | (i == n - 2) | (t_(min(i + 1, n - 2), k) < 0))
            if not m.any():
                continue
            k, t, tc, lat, hw = k[m], t[m], tc[m], lat[m], hw[m]
            f = (hw - lat) / (2 * hw)
            ya, yb = a[2] + (a[3] - a[2]) * f, b[2] + (b[3] - b[2]) * f
            y[k], seg[k], side[k], end[k] = ya + (yb - ya) * tc, i, lat / hw, (i == 0) & (t < 0) | (i == n - 2) & (t > 1)
    if whole and (seg < 0).any():                         # (and as it is drawn, in the cities made since: onWedge)
        t = np.array([P[min(i + 1, n - 1), :2] - P[max(i - 1, 0), :2] for i in range(n)])
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        N = np.c_[-t[:, 1], t[:, 0]] * W[:, None]
        L, R = P[:, :2] + N, P[:, :2] - N
        for i, k in near:
            k = k[seg[k] < 0]
            if not len(k):
                continue
            x, z = X[k], Z[k]
            a, b = R[i] - L[i], R[i + 1] - L[i + 1]
            p = ((x - L[i, 0]) * a[1] - (z - L[i, 1]) * a[0]) / max(np.hypot(*a), 1e-9)
            q = ((x - L[i + 1, 0]) * b[1] - (z - L[i + 1, 1]) * b[0]) / max(np.hypot(*b), 1e-9)
            with np.errstate(all='ignore'):
                u = p / (p - q)
                lx, lz = L[i, 0] + (L[i + 1, 0] - L[i, 0]) * u, L[i, 1] + (L[i + 1, 1] - L[i, 1]) * u
                rx, rz = R[i, 0] + (R[i + 1, 0] - R[i, 0]) * u - lx, R[i, 1] + (R[i + 1, 1] - R[i, 1]) * u - lz
                f = ((x - lx) * rx + (z - lz) * rz) / (rx * rx + rz * rz)
                m = (u >= 0) & (u <= 1) & (f >= 0) & (f <= 1)
            if m.any():
                k, u, f = k[m], u[m], f[m]
                ya, yb = P[i, 2] + (P[i, 3] - P[i, 2]) * f, P[i + 1, 2] + (P[i + 1, 3] - P[i + 1, 2]) * f
                y[k], seg[k], side[k] = ya + (yb - ya) * u, i, 1 - 2 * f
    return y, seg, side, end


def heights(c, l, k):
    """A bridge street's height each metre: from the bridge that runs its way in its middle on, always the nearest."""
    s = np.linspace(0, l.length, max(2, round(l.length)) + 1)
    p = shapely.get_coordinates(shapely.line_interpolate_point(l, s))
    Y = np.full((len(k), len(s)), np.nan)
    for a, j in enumerate(k):
        Y[a] = over(c.D[j], p[:, 0], p[:, 1])[0]
    g = B.heights(*p.T)
    has = np.flatnonzero(np.isfinite(Y).any(0))
    if not len(has):
        return None
    m = has[np.argmin(np.abs(has - len(s) // 2))]
    way = p[min(m + 1, len(p) - 1)] - p[max(m - 1, 0)]
    along = [abs(way @ (c.D[j].P[-1, :2] - c.D[j].P[0, :2])) / (np.hypot(*way) * np.hypot(*(c.D[j].P[-1, :2] - c.D[j].P[0, :2])) + 1e-9) if np.isfinite(Y[a, m]) else -1 for a, j in enumerate(k)]
    y = np.full(len(s), np.nan)
    for o in (1, -1):
        v = Y[int(np.argmax(along)), m]
        for i in range(m, len(s) if o > 0 else -1, o):
            q = [w for w in (*Y[:, i], g[i]) if w == w and abs(w - v) < NEAR]
            v = min(q, key=lambda w: abs(w - v)) if q else v
            y[i] = v
    return s, y


def street(c, i):
    """How wide a street on a bridge is before it and after it: what is wider than that is its outline in the list, not a lane."""
    w = [c.w[i]]
    for e in (0, -1):
        j, end, seen = i, e, {i}
        for _ in range(6):
            p = shapely.Point(c.L[j].coords[end])
            q = [c.ends[n][1] for n in c.et.query(p, 'dwithin', 0.6) if c.ends[n][1] not in seen]
            g = [c.w[k] for k in q if c.R[k].get('e', 0) != 1]
            if g or not q:
                w += g and [min(g)]
                break
            j = q[0]
            seen.add(j)
            end = -1 if c.L[j].project(p) < 1 else 0
    return min(w)


def look(c):
    """The plates that are wanted now, what they touch, and what is left open."""
    cells = {}                                            # where nothing holds a street: its height there (one a storey)
    lane = set()                                          # ...and where that is a lane of it for sure
    for i, l in enumerate(c.L):
        if c.R[i].get('e', 0) != 1 or c.keep.intersects(l):
            continue
        r = max(1.2, c.w[i] / 2 - 0.2)
        S = l.buffer(r, cap_style='flat')
        for p in (l.coords[0], l.coords[-1]):             # (round where another goes on from there: the outside of the bend between them)
            if any(c.ends[n][1] != i for n in c.et.query(shapely.Point(p), 'dwithin', 0.6)):
                S = S.union(shapely.Point(p).buffer(r))
        k = [int(j) for j in c.dt.query(S, 'intersects')]
        h = heights(c, l, k) if k else None
        if h is None:
            continue
        x0, z0, x1, z1 = S.bounds
        X, Z = np.meshgrid((np.arange(math.floor(x0 / C), math.ceil(x1 / C) + 1) + 0.5) * C, (np.arange(math.floor(z0 / C), math.ceil(z1 / C) + 1) + 0.5) * C)
        shapely.prepare(S)
        m = shapely.contains_xy(S, X, Z)
        X, Z = X[m], Z[m]
        if not len(X):
            continue
        u = shapely.line_locate_point(l, shapely.points(X, Z))
        y = np.interp(u, *h)
        ok = np.zeros(len(X), bool)
        for j in k:
            t = over(c.D[j], X, Z)[0]
            ok |= np.abs(t - y) < NEAR
        n = np.flatnonzero(~ok)
        g = B.heights(X[n], Z[n])
        ok[n] = np.isnan(g) | (np.abs(g - y[n]) < NEAR)   # (past the map's edge there is no ground to miss)
        if not ok.all():
            m = ~ok & (shapely.distance(l, shapely.points(X, Z)) < street(c, i) / 2 - 0.4)
            lane |= set(zip((X[m] // C).astype(int).tolist(), (Z[m] // C).astype(int).tolist()))
        for a, b, q in zip(X[~ok], Z[~ok], y[~ok]):
            f = cells.setdefault((int(a // C), int(b // C)), [])
            if all(abs(w - q) >= NEAR for w in f):
                f.append(float(q))
    # what hangs together
    free = {(*e, n): w for e, f in cells.items() for n, w in enumerate(f)}
    seen, holes = set(), []
    for e in free:
        if e in seen:
            continue
        seen.add(e)
        g, todo = [], [e]
        while todo:
            a = todo.pop()
            g.append(a)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for n in range(3):
                        b = (a[0] + dx, a[1] + dz, n)
                        if b in free and b not in seen and abs(free[b] - free[a]) < NEAR:
                            seen.add(b), todo.append(b)
        holes.append(g)
    made, left, touched, gone, new = [], [], set(), set(), []
    for g in holes:
        # (what a plate has left open beside it: that plate again, for both and wider)
        old = [q for q in c.plates if any((a + i, b + j) in q['at'] for a, b, *_ in g for i in (-2, 0, 2) for j in (-2, 0, 2))] if c.plates else []
        both = {(*e, 0): w for q in old for e, w in q['at'].items()} | {(*e[:2], 0): free[e] for e in g}
        grow = max([q['grow'] for q in old], default=-0.3) + 0.3
        skip = {q['j'] for q in old}
        sure = sum(e[:2] in lane for e in g) * C * C > 2
        got = plate(c, list(both), both, grow, skip, sure) if old else None
        if got is None or got[0] is None:
            skip, both, grow = set(), {(*e[:2], 0): free[e] for e in g}, 0.0
            got = plate(c, list(both), both, 0.0, skip, sure)
        if got is None:
            continue
        d, k, room, why = got
        if d is None:
            left.append((len(g) * C * C, why, room, g))
            continue
        made.append(d), touched.update(k)
        c.plates = [q for q in c.plates if q['j'] not in skip]
        gone |= skip
        new.append({'at': {e[:2]: w for e, w in both.items()}, 'grow': grow, 'd': d})
    for j in gone:
        c.D[j].gone = True
    return holes, made, left, touched, new


def run(P):
    return np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]


def unfold(c):
    """No bridge's middle line goes back on itself for a step: its edges crossed there, and a railing stood across the street."""
    m = 0
    for d in c.D:
        if c.keep.intersects(d.line):
            continue
        A, W, rs, had = [list(p) for p in d.d['pts']], list(d.d.get('ws') or []), list(d.d.get('rs') or []), m
        while len(A) > 3:
            v = np.diff(np.array([p[:2] for p in A], float), axis=0)
            l = np.maximum(np.hypot(*v.T), 1e-9)
            t = v / l[:, None]
            j = np.flatnonzero(((t[1:] * t[:-1]).sum(1) < -0.1) & (np.minimum(l[1:], l[:-1]) < 1.2))
            if not len(j):
                break
            for q in (A, W, rs):
                if q:
                    del q[int(j[0]) + 1]
            m += 1
        if m > had:
            d.d['pts'] = A
            if W:
                d.d['ws'] = W
            if rs:
                d.d['rs'] = rs
            d.__init__(d.d)
    print(f'   {m} points taken out where a bridge went back on itself')


def joints(c):
    """Bridges that end at one point, at one height: the widest say most, and each comes to it over a stretch as long as it needs."""
    E = [(i, e) for i, d in enumerate(c.D) for e in (0, -1) if not c.keep.intersects(d.line)]
    p = shapely.points([c.D[i].P[e, :2] for i, e in E])
    y = np.array([c.D[i].P[e, 2:4].mean() for i, e in E])
    T, seen, out = shapely.STRtree(p), set(), 0
    for n in range(len(E)):
        k = [int(m) for m in T.query(p[n], 'dwithin', 1.0) if abs(y[m] - y[n]) < 3 and int(m) not in seen]
        if n in seen or len({E[m][0] for m in k}) < 2 or np.ptp(y[k]) < 0.05:
            continue
        seen |= set(k)
        w = np.array([c.D[E[m][0]].W.max() ** 2 for m in k])
        to = float((y[k] * w).sum() / w.sum())
        print(f'   bridges {np.ptp(y[k]):.2f} m apart at ({p[n].x:.0f},{p[n].y:.0f}) brought together')
        for m in k:
            d, o = c.D[E[m][0]], to - y[m]
            A = np.asarray(d.d['pts'], float)
            s = run(A)
            s = s if E[m][1] == 0 else s[-1] - s
            far = min(max(12, 45 * abs(o)), s.max())
            t = np.clip(s / far, 0, 1)
            A[:, 2:4] += (o * (1 - t * t * (3 - 2 * t)))[:, None]
            d.d['pts'] = [[*q[:2], round(q[2], 2), round(q[3], 2), *q[4:]] for q in A.tolist()]
            d.__init__(d.d)
        out += 1
    return out


def meet(c):
    """Two bridges of one street end to end: where the way turns there, or they end a hand's breadth apart, a wedge was open at the outer lane and a wheel fell 4.6 m through it for a moment
    (Pärnu maantee's viaduct in Tallinn). One of them goes on under the other for as much as the wedge is wide."""
    E = [(i, e) for i, d in enumerate(c.D) for e in (0, -1) if d.W[e] > 2.5 and not c.keep.intersects(d.shape)]
    if not E:
        return
    p = np.array([c.D[i].P[e, :2] for i, e in E])
    way = np.array([c.D[i].t[e] * (1 if e else -1) for i, e in E])          # (the way out of it)
    T, n, done = shapely.STRtree(shapely.points(p)), 0, set()
    for a, (i, e) in enumerate(E):
        d = c.D[i]
        for b in T.query(shapely.points(p[a]), 'dwithin', 1.6):
            q = c.D[E[b][0]]
            turn = -float(way[a] @ way[b])
            if E[b][0] == i or a in done or b in done or turn < 0.85 or d.W[e] > q.W[E[b][1]] + 0.01 or abs(d.P[e, 2:4].mean() - q.P[E[b][1], 2:4].mean()) > 0.15:
                continue
            far = float((p[b] - p[a]) @ way[a]) + 0.25 + min(1.0, d.W[e] * math.sqrt(1 - min(turn, 1) ** 2))
            if far < 0.15:
                continue
            A, o = d.d['pts'], 1 if e == 0 else -2
            s = math.dist(A[e][:2], A[o][:2])
            y = [round(v + (v - w) * min(far / max(s, 0.5), 0.5), 2) for v, w in zip(A[e][2:], A[o][2:])]
            at = 0 if e == 0 else len(A)
            A.insert(at, [round(float(v), 2) for v in p[a] + way[a] * far] + y)
            if d.d.get('ws'):
                d.d['ws'].insert(at, d.d['ws'][e])
            if d.d.get('rs'):
                d.d['rs'].insert(at, 0)                    # (no railing on that piece: it would stand in the other's lane)
            if e == 0 and d.d.get('rail'):
                d.d['rail'] = [v + 1 for v in d.d['rail']]
            done |= {a, b}
            n += 1
            print(f'   {d.d.get("n") or "a bridge"} at ({p[a][0]:.0f},{p[a][1]:.0f}) goes {far:.1f} m on under the next one')
    for i in {E[a][0] for a in done}:
        c.D[i].__init__(c.D[i].d)


def kink(y):
    """The most a height taken each metre bends within 4 m."""
    return float(np.abs(y[8:] - 2 * y[4:-4] + y[:-8]).max() / 4) if len(y) > 8 else 0.0


def even(c):
    out = 0
    for d in c.D:
        if d.line.length < 9 or c.keep.intersects(d.line):
            continue
        s = run(d.P)
        z = np.linspace(0, s[-1], round(s[-1]) + 1)
        m = d.P[:, 2:4].mean(1)
        y = np.interp(z, s, m)
        if kink(y) <= 0.05 or not any(c.w[i] >= 4.5 and shapely.intersection(c.L[i], d.shape).length > 0.5 * d.line.length for i in c.rt.query(d.shape, 'intersects')):
            continue
        n, was = len(y), kink(y)
        D2 = np.diff(np.eye(n), 2, axis=0)
        w = np.ones(n)
        w[[0, -1]] = 1e9
        for lam in 10 ** np.arange(0, 7, 0.25):
            v = np.linalg.solve(np.diag(w) + lam * D2.T @ D2, w * y)
            if kink(v) <= 0.048:
                break
        A = np.asarray(d.d['pts'], float)
        A[:, 2:4] += (np.interp(s, z, v) - m)[:, None]
        print(f'   {d.d.get("n")} at ({A[0, 0]:.0f},{A[0, 1]:.0f}): bends by {was * 100:.0f} % before, {kink(v) * 100:.0f} now, moved by {np.abs(v - y).max():.2f} m at most')
        d.d['pts'] = [[*q[:2], round(q[2], 2), round(q[3], 2), *q[4:]] for q in A.tolist()]
        d.__init__(d.d)
        out += 1
    return out


def main():
    v = json.load(open(f'{B.DIR[0]}/vectors.json'))
    had = sum(d.get('gap') == 1 for d in v['decks'])
    v['decks'] = [d for d in v['decks'] if d.get('gap') != 1]
    c = B.City()
    c.D = [d for d in c.D if d.d.get('gap') != 1]
    # (the same objects as in v)
    own = [d for d in v['decks'] if d['k'] == 1 and not d.get('mend') == 'no']
    for a, b in zip(c.D, own):
        a.d = b
    assert len(c.D) == len(own)
    unfold(c), joints(c), even(c), meet(c)
    c.dt = shapely.STRtree([d.shape.buffer(0.3) for d in c.D])
    n0, n1, left, lost, c.plates = 0, len(c.D), [], 0, []
    for turn in range(4):                                 # (what one plate leaves open the next turn closes)
        holes, new, left, touched, kept = look(c)
        n0 = n0 or len(holes)
        for q in kept:
            c.plates.append(q)
        near = [c.D[j] for j in touched if not hasattr(c.D[j], 'gone')]
        c.D = [d for d in c.D if not hasattr(d, 'gone')] + [B.Deck(d) for d in new]
        for q in c.plates:
            q['j'] = next(j for j, d in enumerate(c.D) if d.d is q['d'])
        lost += railings(near + c.D[len(c.D) - len(new):])
        for d in c.D:                                     # (its points and railings as they are now)
            d.__init__(d.d)
        c.dt = shapely.STRtree([d.shape.buffer(0.3) for d in c.D])
        if not new:
            break
    shut = closed(c)
    made = [d.d for d in c.D[n1:]]
    print(f'{B.CITY}: {n0} pieces of bridge streets that no bridge holds; {len(made)} closed with a plate ({had} were there), {len(left)} left:')
    for a, why, room, g in sorted(left, key=lambda q: -q[0])[:25]:
        q = np.array([e[:2] for e in g]).mean(0) * C
        print(f'   {a:.0f} m2 at ({q[0]:.0f},{q[1]:.0f}), {room:.1f} m wide: {why}')
    v['decks'] += made
    print('  ', lost, 'm of railing between them and their bridges opened,', shut)
    if 'look' not in sys.argv:
        json.dump(v, open(f'{B.DIR[0]}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))


def crossed(d, X, Z):
    """How a car comes off a bridge onto points beside it: (past an end of it, through a side with no railing)."""
    p = shapely.points(X, Z)
    u = shapely.line_locate_point(d.line, p)
    q = shapely.get_coordinates(shapely.line_interpolate_point(d.line, u))
    i = np.clip(np.searchsorted(d.at, u) - 1, 0, len(d.at) - 2)
    lat = (X - q[:, 0]) * -d.t[i][:, 1] + (Z - q[:, 1]) * d.t[i][:, 0]
    end = (u < 0.01) | (u > d.line.length - 0.01)
    rs = np.asarray(d.d.get('rs') or [3] * len(d.P))
    return end, ~end & ((rs[i] & rs[i + 1] & np.where(lat > 0, 1, 2)) == 0)


def plate(c, g, free, grow=0.0, skip=(), sure=False):
    if len(g) * C * C < 0.2:
        return None
    e, F = np.array([q[:2] for q in g]), np.array([free[q] for q in g])
    T = cKDTree(e)

    def y0(X, Z):
        """The street's height there (a plate of 40 m climbs by 3: held against the middle's height its two ends stood flat, a metre and more off their bridge)."""
        return F[T.query(np.c_[np.ravel(X), np.ravel(Z)] / C - 0.5)[1]]
    n = round(0.5 / C)

    def round_(e):
        a0 = e.min(0) - 2 * n - 2
        M = np.zeros(e.max(0) - a0 + 2 * n + 3, bool)
        M[tuple((e - a0).T)] = True
        I = np.argwhere(ndimage.binary_dilation(M, iterations=n) & ~M)
        return (*((I + a0 + 0.5) * C).T, float(ndimage.distance_transform_edt(M).max() * 2 - 1) * C)
    X, Z, room = round_(e)
    near = [int(j) for j in c.dt.query(shapely.box(X.min() - 1, Z.min() - 1, X.max() + 1, Z.max() + 1), 'intersects')]
    # which bridges it touches, and where a car gets to it from them
    hold, k, ends, sides = np.zeros(len(X), bool), set(), {}, 0
    E = (e + 0.5) * C
    for j in near:
        if j in skip:
            continue
        m = np.abs(over(c.D[j], X, Z)[0] - y0(X, Z)) < NEAR + 0.4
        if not m.any():
            continue
        k.add(j)
        hold |= m
        q = E[shapely.distance(c.D[j].shape, shapely.points(E)) < C * 1.5]
        if len(q):
            a, b = crossed(c.D[j], *q.T)
            sides += int(b.sum()) * C
            if a.sum() * C > 0.7:
                ends[j] = q[a]
    ground = np.abs(B.heights(X, Z) - y0(X, Z)) < NEAR
    share = float((hold | ground).mean())
    if not k or share < 0.6 and not ends and sides < 1.5 and not sure:            # (it runs along a railing: the street in the list is wider than its bridge)
        return None
    if share < 0.6 and ends and len(k) > 1 and not sure:
        # a bridge that is wider than the next one: its corner is led over to the narrow one's railing
        j = max(ends, key=lambda j: len(ends[j]))
        o = [i for i in k if i != j]
        p = shapely.points(E)
        off = shapely.distance(c.D[j].shape, p)
        q = np.min([shapely.distance(c.D[i].shape, p) for i in o], 0)
        w0 = float(q[off < 1].max()) if (off < 1).any() else 0
        L = min(max(4 * w0, 5), 14)
        m = (q <= w0 * (1 - off / L) + 0.1) & (off < L)
        if m.sum() * C * C < 0.2:
            return None
        e = e[m]
        X, Z, room = round_(e)
    if len(e) * C * C > 260 or room > 9:
        return None, k, room, 'too big for a plate'
    # a ribbon along its longer way
    p = (e + 0.5) * C
    m = p.mean(0)
    w, V = np.linalg.eigh(np.cov((p - m).T) + np.eye(2) * 1e-6)
    t, n = V[:, 1], np.array([-V[1, 1], V[0, 1]])
    u, q = (p - m) @ t, (p - m) @ n
    a, b = u.min() - 0.6 - grow, u.max() + 0.6 + grow
    s = np.linspace(a, b, max(2, round((b - a) / 1.0) + 1))
    lo, hi = [], []
    for v in s:
        r = np.abs(u - v) < 0.7
        lo.append(q[r].min() if r.any() else np.nan), hi.append(q[r].max() if r.any() else np.nan)
    at = np.arange(len(s))
    lo, hi = (np.interp(at, at[np.isfinite(f)], np.array(f)[np.isfinite(f)]) for f in (lo, hi))
    # (an even outline, nowhere inside what it has to cover)
    lo, hi = (ndimage.uniform_filter1d(ndimage.minimum_filter1d(lo, 5, mode='nearest'), 5, mode='nearest'), ndimage.uniform_filter1d(ndimage.maximum_filter1d(hi, 5, mode='nearest'), 5, mode='nearest'))
    lo, hi = lo - 0.5 - grow, hi + 0.5 + grow
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    P = m + s[:, None] * t + mid[:, None] * n
    D = [c.D[j] for j in sorted(k)]

    def level(x):
        """As high as the bridge it is nearest to."""
        z, y = shapely.Point(x), float(y0(*x)[0])
        q = sorted((round(d.shape.distance(z), 1), abs(float(d.top(*x)) - y), float(d.top(*x))) for d in D)
        q = [v for v in q if v[1] < NEAR + 0.6]
        return q[0][2] - 0.01 if q else y - 0.01
    pts = []
    for i in range(len(s)):
        o = P[min(i + 1, len(s) - 1)] - P[max(i - 1, 0)]
        o = np.array([-o[1], o[0]]) / max(np.hypot(*o), 1e-9) * half[i]
        pts.append([round(float(P[i, 0]), 2), round(float(P[i, 1]), 2), round(level(P[i] + o), 2), round(level(P[i] - o), 2)])
    d = {'k': 1, 'hw': round(float(half.max()), 2), 'ws': [round(float(v), 2) for v in half], 'pts': pts, 'n': D[0].d.get('n') or 'silta', 'b': 'girder', 'land': 1, 'gap': 1}
    # (never a lid over a lane: two bridges that part at different heights have a railing between them, not a slope)
    X, Z = (v.ravel() for v in np.meshgrid(np.arange(P[:, 0].min() - half.max(), P[:, 0].max() + half.max(), C), np.arange(P[:, 1].min() - half.max(), P[:, 1].max() + half.max(), C)))
    y = over(B.Deck(d), X, Z)[0]
    for j in near:
        if j not in skip:
            up = y - over(c.D[j], X, Z)[0]
            m = (up > 0.12) & (up < 1.9)
            if m.sum() * C * C > 3 and up[m].max() > 0.3:
                return None, k, room, f'a plate would lie {up[m].max():.1f} m over a bridge\'s lanes'
    return d, k, room, ''


def railings(near):
    """Up where a plate ends in the air, open between it and what it closes."""
    T = shapely.STRtree([d.shape.buffer(1) for d in near])
    m = 0
    for d in near:
        new = d.d.get('gap') == 1
        if not new and not T.query(d.shape, 'intersects').size:
            continue
        P, W = d.P, d.W
        s = d.at.copy()
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        z = np.linspace(0, s[-1], max(2, round(s[-1] / 0.5)) + 1)
        q = np.c_[np.interp(z, s, P[:, 0]), np.interp(z, s, P[:, 1])]
        t = np.array([P[min(i + 1, len(P) - 1), :2] - P[max(i - 1, 0), :2] for i in range(len(P))])
        t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        t = np.c_[np.interp(z, s, t[:, 0]), np.interp(z, s, t[:, 1])]
        nrm, w = np.c_[-t[:, 1], t[:, 0]], np.interp(z, s, W)
        old = np.asarray(d.d.get('rs') or [3] * len(P))
        was = old[np.minimum(np.searchsorted(s, z, 'right') - 1, len(P) - 2)] & old[np.minimum(np.searchsorted(s, z, 'right'), len(P) - 1)]
        gaps = np.zeros((2, len(z)), bool)
        for n, (bit, sg, col) in enumerate(((1, 1, 2), (2, -1, 3))):
            y = np.interp(z, s, P[:, col])
            o = q + nrm * ((w + 0.9) * sg)[:, None]
            f = q + nrm * ((w + 0.35) * sg)[:, None]
            held = np.zeros(len(z), bool)
            for j in T.query(shapely.box(*(np.r_[o.min(0), o.max(0)])), 'intersects'):
                r = near[j]
                if r is d or not new and r.d.get('gap') != 1:
                    continue
                held |= (np.abs(over(r, *o.T)[0] - y) < 0.6) & (np.abs(over(r, *f.T)[0] - y) < 0.6)
            if new:
                held |= np.abs(B.heights(*o.T) - y) < 0.6
                gaps[n] = held
            else:
                gaps[n] = (was & bit == 0) | held
                m += float((held & (was & bit != 0)).sum()) * 0.5
        if not new and not (gaps & np.array([was & 1, was & 2]).astype(bool)).any():
            continue
        # its points again, one at each end of an opening and one inside
        S = set(np.round(s, 3))
        for n in (0, 1):
            e = np.flatnonzero(np.diff(np.r_[False, gaps[n], False].astype(int)))
            for a, b in zip(e[::2], e[1::2]):
                if b - a > 2:
                    S |= {round(z[a], 3), round(z[b - 1], 3), round(z[(a + b - 1) // 2], 3)}
        S = np.array(sorted(S))
        S = S[np.r_[True, np.diff(S) > 0.05]]
        S[-1] = s[-1]
        rs = np.full(len(S), 3)
        for n, bit in ((0, 1), (1, 2)):                   # (from its first held spot to its last, not farther: a railing goes on right after)
            i = np.clip(np.round(S / (z[1] - z[0])).astype(int), 0, len(z) - 1)
            f = gaps[n] & np.r_[True, gaps[n][:-1]] & np.r_[gaps[n][1:], True]
            rs[f[i]] &= ~bit
        A = np.asarray(d.d['pts'], float)
        d.d['pts'] = [[round(float(np.interp(v, s, A[:, i])), 3 if i < 2 else 2) for i in range(A.shape[1])] for v in S]
        if d.d.get('ws'):
            d.d['ws'] = [round(float(np.interp(v, s, W)), 2) for v in S]
        d.d['rs'] = [int(v) for v in rs]
    return round(m)


def closed(c):
    """A railing again where a bridge's side stands open over nothing (more than a metre of it)."""
    m = m2 = 0
    for d in c.D:
        old = d.d.get('rs') or [3] * len(d.P)
        if c.keep.intersects(d.line):
            continue
        P, s = d.P, run(d.P)
        z = np.linspace(0, s[-1], max(2, round(s[-1] / 0.5)) + 1)
        t = np.array([P[min(i + 1, len(P) - 1), :2] - P[max(i - 1, 0), :2] for i in range(len(P))])
        t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        at = lambda a: np.interp(z, s, a)
        q, nrm, w = np.c_[at(P[:, 0]), at(P[:, 1])], np.c_[-at(t[:, 1]), at(t[:, 0])], at(d.W)
        i = np.clip(np.searchsorted(s, z, 'right') - 1, 0, len(P) - 2)
        old = np.asarray(old)
        was = old[i] & old[i + 1]
        bad, fold = np.zeros((2, len(z)), bool), np.zeros((2, len(z)), bool)
        for n, (bit, sg, col) in enumerate(((1, 1, 2), (2, -1, 3))):
            y = at(P[:, col])
            f = was & bit != 0                            # (the inside of a bend tighter than the bridge is wide: the edge lies across the bridge itself)
            for r in (0.35, 0.9, 1.5):
                f &= np.abs(over(d, *(q + nrm * ((w + r) * sg)[:, None]).T)[0] - y) < NEAR
            fold[n] = f
            if min(old) == 3:
                continue
            held = np.zeros(len(z), bool)
            for r in (0.35, 0.9, 1.5):
                o = q + nrm * ((w + r) * sg)[:, None]
                for j in c.dt.query(shapely.box(*(np.r_[o.min(0), o.max(0)])), 'intersects'):
                    held |= np.abs(over(c.D[j], *o.T)[0] - y) < NEAR
                held |= np.abs(B.heights(*o.T) - y) < NEAR
            f = (was & bit == 0) & ~held
            e = np.flatnonzero(np.diff(np.r_[False, f, False].astype(int)))
            for a, b in zip(e[::2], e[1::2]):
                bad[n, a:b] = b - a > 2
            e = np.flatnonzero(np.diff(np.r_[False, fold[n], False].astype(int)))
            for a, b in zip(e[::2], e[1::2]):
                fold[n, a:b] = b - a > 2
        if not bad.any() and not fold.any():
            continue
        m, m2 = m + bad.sum() * 0.5, m2 + fold.sum() * 0.5
        S = set(np.round(s, 3))
        for f in (*bad, *fold):
            e = np.flatnonzero(np.diff(np.r_[False, f, False].astype(int)))
            S |= {round(z[v], 3) for a, b in zip(e[::2], e[1::2]) for v in (a, b - 1)}
        S = np.array(sorted(S))
        S = S[np.r_[True, np.diff(S) > 0.05]]
        S[-1] = s[-1]
        i = np.clip(np.round(S / (z[1] - z[0])).astype(int), 0, len(z) - 1)
        rs = np.array([int(old[np.abs(s - v).argmin()]) if np.abs(s - v).min() < 0.06 else int(was[j]) for v, j in zip(S, i)])
        rs |= bad[0][i] * 1 | bad[1][i] * 2
        rs &= ~(fold[0][i] * 1 | fold[1][i] * 2)
        A = np.asarray(d.d['pts'], float)
        d.d['pts'] = [[round(float(np.interp(v, s, A[:, k])), 3 if k < 2 else 2) for k in range(A.shape[1])] for v in S]
        if d.d.get('ws'):
            d.d['ws'] = [round(float(np.interp(v, s, d.W)), 2) for v in S]
        d.d['rs'] = [int(v) for v in rs]
        d.__init__(d.d)
    return f'{m:.0f} m put back where a side stood open over nothing, {m2:.0f} m taken away that lay across its own bridge'


if __name__ == '__main__':
    main()
