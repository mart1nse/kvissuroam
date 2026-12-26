"""Which way Riga's boats go round: the canal's launches, the river's cruisers and a few motor boats, each on a closed round (public/data/riga/boats.json).

    python3 -I tools/riga/boats.py               (20 s; after river.py and any new bake of vectors.json; pip install numpy scipy shapely)

A round is laid through some points by the way that keeps off the banks, the bridges' piers and the boats that lie there, then drawn even. All boats of a round go the
same way, so none meets another; how fast, and that a whole number of them fits in, is worked out here, and where each is at any second by src/world/riga/timetable.js from the
clock the players share, as the trams. A bridge is passed only where the boat is lower than its underside (`low` tells the least room).
"""
import json
import math
import os
import sys

import numpy as np
import shapely
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

LEVEL, GRID, DS = 0.2, 1.5, 4.0
# the railway bridge's piers (tools/riga/blender/dzelzcels.py)
RAIL = [(652.6 - 0.78528 * 87.154 * i, 916.4 + 0.61914 * 87.154 * i) for i in range(6)]
# a round: its kind, half as wide and as high as the boat is, how far apart in seconds, m/s in the canal and out on the river, metres it likes to keep off things, its
# points. The launches have a way and not a round: down the canal from its end by the Central Station, through the yacht harbour and up along the embankment to the market;
# there and back they keep to the right, and wait a while at their landing by Bastejkalns
LANDING = (797, -36)
ROUNDS = [
    ('launch', 1.25, 2.35, 180, 1.9, 3.0, 9, [(1160, 440), (1061, 322), (968, 158), (844, 65), LANDING, (667, -105), (440, -222), (361, -483), (120, -666), (-66, -658), (-120, -780), (-215, -960), (-330, -1110), (-430, -1010), (-290, -640),
                                             (-150, -300), (-52, 3), (60, 260), (283.5, 647), (430, 790), (618, 943), (730, 1050)]),
    ('cruiser', 3.4, 8.6, 300, 2.6, 3.0, 28, [(196.5, 725.6), (360, 850), (550, 997.3), (700, 1130), (790, 1290), (690, 1300), (481.5, 1051.3), (300, 970), (65.6, 843), (-90, 520), (-282, 84), (-420, -200), (-600, -560), (-520, -640),
                                             (-330, -400), (-110, 23), (60, 420)]),
    ('motorboat', 1.3, 2.4, 210, 5.5, 6.5, 14, [(153, 765), (290, 860), (400, 940), (370, 960), (240, 900), (109.3, 804), (-40, 480), (-224, 64), (-330, -200), (-400, -380), (-370, -390), (-280, -200), (-167, 44), (10, 440)]),
]


def even(p, ds, closed):
    """Points ds apart along p."""
    q = np.r_[p, p[:1]] if closed else p
    s = np.r_[0, np.hypot(*np.diff(q, axis=0).T).cumsum()]
    n = round(s[-1] / ds)
    u = np.arange(n if closed else n + 1) * s[-1] / n
    return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]


def turned(p, room, piers):
    """There along p and back, each to the right of it: 1.9 m, further round a pier in the middle, and wide enough to turn at the ends."""
    t = np.gradient(gaussian_filter1d(p, 6, axis=0, mode='nearest'), axis=0)
    t /= np.hypot(*t.T)[:, None]
    n, s = np.c_[-t[:, 1], t[:, 0]], np.arange(len(p))
    want = 1.9 + 5 * np.clip((room(p) - 10) / 15, 0, 1)                                 # (further apart out on the river)
    for q in piers:
        g = np.hypot(*(p - q).T)
        if g.min() < 9:
            w, o = np.exp(-(np.maximum(np.abs(s - g.argmin()) - 6, 0) / 10) ** 2), float((q - p[g.argmin()]) @ n[g.argmin()])
            p = p + n * (o * w)[:, None]                                              # (the middle of the two ways goes over the pier)
            want += w * 1.5
    want = np.maximum(want, 3.4 * np.exp(-(np.minimum(s, s[::-1]) / 9) ** 2))
    side = lambda e: p + n * e * gaussian_filter1d(want, 5, mode='nearest')[:, None]
    there, back = side(1), side(-1)[::-1]
    arc = lambda a, b, w: [(a + b) / 2 + (a - b) / 2 * math.cos(u) + w * np.hypot(*(a - b)) / 2 * math.sin(u) for u in np.linspace(0, math.pi, 9)[1:-1]]
    return np.vstack([there, arc(there[-1], back[0], t[-1]), back, arc(back[-1], there[0], -t[0])])


def main():
    V = json.load(open(os.path.join(C.OUT, 'vectors.json')))
    K = json.load(open(os.path.join(C.ROOT, 'src', 'world', 'riga', 'river.json')))['k']
    water = shapely.union_all([shapely.Polygon(p['outer'], p.get('inner') or p.get('holes') or []).buffer(0) for w in V['water'] if abs(w['level'] - LEVEL) < 0.05 for p in w['polys']]).buffer(0.3).buffer(-0.3)
    decks = [(shapely.LineString([p[:2] for p in d['pts']]).buffer(d['hw'], cap_style='flat'), d) for d in V['decks']]
    piers = [shapely.Point(p[:2]).buffer(1.2) for _, d in decks for p in d.get('pr') or []] + [shapely.Point(p).buffer(6) for p in RAIL]
    SIZE = {'cruiser1': (17, 3.6), 'cruiser2': (16, 3.4), 'steamer': (17.5, 3.6), 'ferry': (86, 14), 'canalboat': (5, 1.4), 'motorboat': (4, 1.4), 'yacht': (5, 1.7), 'pontoon': (6, 1.3), 'barge': (17, 4.4)}
    lying = []
    for kind, (l, w) in SIZE.items():
        for x, z, _, yaw, *k in K.get(kind, []):
            d = (math.cos(yaw / 1000) * l, -math.sin(yaw / 1000) * l)
            lying.append(shapely.LineString([(x / 10 - d[0], z / 10 - d[1]), (x / 10 + d[0], z / 10 + d[1])]).buffer(w, cap_style='flat'))
    out, laid = [], []
    for kind, half, high, every, slow, quick, off, way in ROUNDS:
        q = np.array(way, float)
        x0, z0, x1, z1 = q[:, 0].min() - 90, q[:, 1].min() - 90, q[:, 0].max() + 90, q[:, 1].max() + 90
        X, Z = np.meshgrid(np.arange(x0, x1, GRID), np.arange(z0, z1, GRID))

        def off_things(things):
            free = shapely.difference(shapely.intersection(water, shapely.box(x0, z0, x1, z1)), shapely.union_all(things))
            shapely.prepare(free)
            return distance_transform_edt(np.pad(shapely.contains_xy(free, X, Z), 1))[1:-1, 1:-1] * GRID
        there = kind == 'launch'
        # (how far from a bank, a pier or a boat that lies there; the canal's piers stand in its middle and are gone round afterwards)
        clear = off_things(piers + lying)
        d = off_things(lying) if there else clear
        ok = d > half + 0.6
        cost = 1 + 14 * np.exp(-np.maximum(d - half, 0) / (off / 4))
        n = X.size
        idx = np.arange(n).reshape(X.shape)
        I, J, W = [], [], []
        for a, b in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
            s, e = (slice(0, X.shape[0] - a), slice(max(0, -b), X.shape[1] - max(0, b))), (slice(a, X.shape[0]), slice(max(0, b), X.shape[1] + min(0, b)))
            m = ok[s] & ok[e]
            I.append(idx[s][m]); J.append(idx[e][m]); W.append(math.hypot(a, b) * GRID * (cost[s][m] + cost[e][m]) / 2)
        G = csr_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), (n, n))
        near = [int(np.where(ok.ravel(), (X.ravel() - x) ** 2 + (Z.ravel() - z) ** 2, 1e12).argmin()) for x, z in way]
        path = []
        for a, b in zip(near, near[1:] + ([] if there else near[:1])):
            _, back = dijkstra(G, directed=False, indices=b, return_predecessors=True)
            i = a
            while i != b:
                path.append(i)
                i = back[i]
                assert i >= 0, (kind, 'no way through', way[near.index(a)])
        p = np.c_[X.ravel()[path], Z.ravel()[path]]
        at = lambda p, d=d: d[np.clip(((p[:, 1] - z0) / GRID).round().astype(int), 0, d.shape[0] - 1), np.clip(((p[:, 0] - x0) / GRID).round().astype(int), 0, d.shape[1] - 1)] - half
        p = even(p, 1.0, not there)
        # (rounder and rounder, as long as it keeps clear of things: a wide bend out on the river, a tight one in the canal)
        mode = 'nearest' if there else 'wrap'
        for r in (5, 10, 18, 30, 45):
            s = gaussian_filter1d(p, r, axis=0, mode=mode)
            w = np.clip((at(s) - 1.0) / 2.5, 0, 1)
            w = gaussian_filter1d(np.minimum.reduce([np.roll(w, k) for k in range(-25, 26, 5)]), 8, mode=mode)
            p = p + (s - p) * w[:, None]
        if there:
            p = turned(even(p, 1.0, False), at, [q for g in piers for q in [np.array(g.centroid.coords[0])]])
        p = even(p, DS, True)
        room = at(p, clear)
        # how high each bridge over it is, less the slab
        low = [(round(min(q[2] for q in D['pts'] if math.dist(q[:2], g.centroid.coords[0]) < 40) - 0.95 - LEVEL, 2), D.get('n'), [round(c) for c in g.centroid.coords[0]]) for g, D in decks for i in [shapely.intersection(g, shapely.LinearRing(p))]
               if not i.is_empty and any(math.dist(q[:2], g.centroid.coords[0]) < 40 for q in D['pts'])]
        # how fast: slower in the canal; and then a touch slower everywhere, so that a whole number of boats is on the round
        L = np.hypot(*np.diff(np.r_[p, p[:1]], axis=0).T)
        ds, m = float(L.mean()), len(p)
        v = (slow + (quick - slow) * gaussian_filter1d(np.clip((room - 6) / 14, 0, 1), 6, mode='wrap')) * 10
        if there:
            u = np.arange(m)
            turn = np.minimum(np.minimum(u, m - u), np.abs(u - m // 2)) * ds
            v *= 1 - 0.45 * np.exp(-(turn / 14) ** 2)
        time = lambda v: (2 * ds / ((v + np.roll(v, -1)) / 10)).sum()
        rest = 45 if there else 0
        full = math.ceil((time(v) + rest) / every) * every
        v = v * time(v) / (full - rest)
        w = np.maximum(1, np.floor(v)).astype(int)
        order = np.argsort(np.floor(v) - v)
        k = int(np.searchsorted([time(w + np.isin(np.arange(m), order[:i])) <= full - rest for i in range(0, m + 1, max(1, m // 200))], True)) * max(1, m // 200)
        w[order[:k]] += 1
        assert 0 <= full - time(w) < 120, (kind, full, time(w))
        stops = [int(np.hypot(*(p[:m // 2] - LANDING).T).argmin()) if there else 0, round(full - time(w), 2)]
        v, rounds = w, full // every
        laid.append((kind, half, p))
        print(kind, 'round', round(L.sum()), 'm,', round(full / 60, 1), 'min,', rounds, 'boats, wait', stops[1], 's at', p[stops[0]].round().tolist(), '; least room to the side', round(float(room.min()), 2), 'at', p[room.argmin()].round().tolist(),
              '; lowest bridges', sorted(low, key=lambda q: q[0])[:4], 'needs', high)
        g = np.round(p * 100).astype(int)
        e = np.diff(np.diff(np.r_[np.zeros((2, 2), int), g], axis=0), axis=0)
        out.append({'ref': kind, 'tram': 0, 'closed': 1, 'every': every, 'at': 0, 'ds': round(ds, 6), 'p': e.ravel().tolist(), 'y': [round(LEVEL * 100)] + [0] * (len(p) - 1), 'v': v.tolist(), 'stops': stops})
    for i, (a, h, p) in enumerate(laid):
        for b, g, q in laid[i + 1:]:
            r = shapely.LinearRing(p).distance(shapely.LinearRing(q)) - h - g
            print(a, 'and', b, 'come no nearer than', round(r, 1), 'm')
            assert r > 3
    f = os.path.join(C.OUT, 'boats.json')
    open(f, 'w').write(json.dumps(out, separators=(',', ':')) + '\n')
    print('boats.json', os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__':
    main()
