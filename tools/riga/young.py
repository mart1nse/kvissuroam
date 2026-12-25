"""Bridges that are newer than the laser scan and the air photo: how high they must stand is worked out from what goes under them. ends.py calls it.

OpenStreetMap has streets that were built after the city was flown over (Zemgala gatve's viaduct past Braslas and Ierikju iela, Jana Cakstes gatve over Malu iela and
over its roundabout, Valdeku iela's and Piedrujas iela's bridges). The scan knows nothing of them, so they lay a metre or two over the street they cross. Here such a
bridge stands FREE over every street and track that its own span crosses, goes straight from the one to the next, and comes down at its ends at a street's slope: past
the span on a dam between two walls (as ends.py's), along the street, until the ground is there.
"""
import os
import sys

import numpy as np
import shapely
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FREE, TILT = 5.6, 0.075                                    # (4.6 m under a slab of 1 m)
# where one is, by its middle (x, z)
NEW = [(4173, -1123), (4276, -1462), (1115, 5584), (1108, 5570), (-1361, 6209), (-1340, 6216), (-369, 6031), (-374, 6031), (4053, 671), (4045, 666), (4053, 680), (4367, 3243)]
SHORT = [(-370, 6031)]                                     # (a roundabout 30 m past its end: lower and steeper)


def hull(s, y, at, tilt=TILT):
    """The line over all the points (s, y) that nowhere sags between them, and down from the first and the last."""
    o = np.argsort(s)
    q = []
    for p in zip(np.asarray(s, float)[o], np.asarray(y, float)[o]):
        while len(q) > 1 and (q[-1][1] - q[-2][1]) * (p[0] - q[-2][0]) <= (p[1] - q[-2][1]) * (q[-1][0] - q[-2][0]):
            q.pop()
        q.append(p)
    q = np.array(q)
    f = np.interp(at, q[:, 0], q[:, 1])
    return np.where(at < q[0, 0], q[0, 1] - tilt * (q[0, 0] - at), np.where(at > q[-1, 0], q[-1, 1] - tilt * (at - q[-1, 0]), f))


def raised(decks, foot, D, G, onward, crossed):
    """D's new bridges at their height, with their dams (D[k]['dam'], as ends.went_on leaves it)."""
    import pickle

    import common as C
    import ends
    streets = [shapely.LineString(np.asarray(r['pts'])[:, :2]) for r in pickle.load(open(C.work('links.pkl'), 'rb')) if r['lvl'] == 0 and not r['foot'] and len(r['pts']) > 1]
    tree, lines = crossed
    n = 0
    mid = [shapely.LineString(d['P']).interpolate(0.5, normalized=True) for d in D]
    new = [k for k in range(len(D)) if not foot[k] and (decks[k].pop('new', 0) or any(np.hypot(mid[k].x - x, mid[k].y - z) < 12 for x, z in NEW))]
    was = {k: shapely.LineString(D[k]['P']) for k in new}
    for k in new:
        d = D[k]
        P, W = d['P'], d['W']
        rest = [was[j] for j in new if j != k]             # (a bridge in two pieces goes straight on over their joint)
        T = shapely.STRtree(streets + rest)
        free, tilt = (4.7, 0.13) if any(np.hypot(mid[k].x - x, mid[k].y - z) < 12 for x, z in SHORT) else (FREE, TILT)
        a, b = onward(P, 0, streets + rest, T, far=190)[1:], onward(P, -1, streets + rest, T, far=190)[1:]
        Q = np.r_[a[::-1], P, b]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        s0, s1 = s[len(a)], s[len(a) + len(P) - 1]
        at = np.unique(np.r_[np.arange(s0, 0, -3.0)[::-1], np.linspace(s0, s1, max(2, round((s1 - s0) / 4)) + 1), np.arange(s1, s[-1], 3.0)])
        p = np.c_[np.interp(at, s, Q[:, 0]), np.interp(at, s, Q[:, 1])]
        w = np.interp(at, s[len(a):len(a) + len(P)], W)
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        nn = np.c_[-t[:, 1], t[:, 0]]
        g = np.maximum.reduce([G.at(p + nn * (w * f)[:, None]) for f in (-0.8, 0, 0.8)])
        need = []
        on = np.flatnonzero((at >= s0 - 0.1) & (at <= s1 + 0.1))
        more = {e: any(all(r.distance(shapely.Point(v)) < 2.5 for v in q[1:4]) for r in rest) for e, q in ((0, a), (1, b)) if len(q) > 4}
        near = [i for i in range(len(at)) if i in set(on) or (more.get(0) and at[i] < s0 or more.get(1) and at[i] > s1) and any(r.distance(shapely.Point(p[i])) < 2.5 for r in rest)]
        for i in near:
            c = shapely.LineString([p[i] - nn[i] * (w[i] + 2), p[i] + nn[i] * (w[i] + 2)]).buffer(6.0, cap_style='flat')
            for j in tree.query(c, predicate='intersects'):
                v = shapely.get_coordinates(shapely.intersection(lines[j], c))
                v = v[-1] - v[0] if len(v) > 1 else np.zeros(2)
                if abs(v @ t[i]) < 0.6 * np.hypot(*v) and np.hypot(*v) > 4:     # (across, not along)
                    need.append((at[i], float(g[i]) + free))
                    break
        if not need:
            print('  ', decks[k].get('n'), np.round(p[on[len(on) // 2]]).astype(int).tolist(), 'is new and crosses nothing')
            continue
        y = hull(*np.array(need).T, at, tilt)
        fine = np.arange(at[0], at[-1] + 1, 1.0)
        y = np.interp(at, fine, ndimage.gaussian_filter1d(np.interp(fine, at, y), 9.0, mode='nearest')) + 0.3
        low = y - g
        i0, i1 = on[0], on[-1]
        while i0 > 0 and low[i0] > 0.1 and not more.get(0):
            i0 -= 1
        while i1 < len(at) - 1 and low[i1] > 0.1 and not more.get(1):
            i1 += 1
        y = np.maximum(y, g + 0.05)
        q = slice(i0, i1 + 1)
        for i in (np.arange(on[0], i0 - 1, -1), np.arange(on[-1], i1 + 1)):
            if len(i) > 3:
                ends.BANKS.append((p[i], y[i], w[i], t[i] * (1 if i[-1] > i[0] else -1)))
        up = low[q] > 0.7
        d['dam'] = (at[q] < s0 + 0.1) | (at[q] > s1 - 0.1)
        d['P'], d['Y'], d['W'] = p[q], y[q], w[q]
        decks[k]['rs'] = [3 if u else 0 for u in up]
        n += 1
        print('  ', decks[k].get('n'), np.round(p[on[len(on) // 2]]).astype(int).tolist(), 'is new:', len(need), 'places crossed,', round(float(low[q].max()), 1), 'm up, dams of', round(float(s0 - at[i0])), 'and', round(float(at[i1] - s1)), 'm, the ends', round(float(low[i0]), 1), round(float(low[i1]), 1), 'over the ground')
    return n
