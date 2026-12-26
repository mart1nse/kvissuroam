"""Tallinn's railway platforms, what stands on them and the buffers at the sidings' ends: public/data/tln/platforms.json.

    /tmp/py/bin/python -I tools/tln/platforms.py          (a minute; after `rails.py railway`)

Helsinki's tool (tools/hel/platforms.py: how a platform is made, and what the file's lists are) on Tallinn's rails. The main station's platforms, and three more, are
OpenStreetMap's own outlines; the other stops are a line each there, which becomes a strip along the track beside it (NEAR to WIDE m from the track's middle).
Ulemiste's are the game's own by hand (src/world/tln/ulemistet1.js) and are not made here. No trains stand about (`w` is empty): all of them drive (tramlines.py).
A lamp or a bench is left out where a prop of the map stands already.
"""
import json
import os
import pickle
import random
import sys

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railframe as C  # noqa: E402

R = sys.modules['rails'] = C.hel('rails')               # (platforms.py asks for Helsinki's, not for the one beside this file)
P = C.hel('platforms')
NEAR, WIDE = 1.72, 5.4
BYHAND = shapely.box(-3000, 4400, -2500, 4490)           # (Ulemiste)
LAMPS = (0, 9, 41, 42)                                   # (the props that are lamps: src/world/props.js)


class Net(P.Net):
    def __init__(self):
        self.K = pickle.load(open(C.work('rails.pkl'), 'rb'))[0]
        self.G = C.Ground()
        self.rail = [i for i, q in enumerate(self.K) if q[0] < 4]
        self.tree = shapely.STRtree([self.K[i][2] for i in self.rail])


def strip(N, p):
    """A platform out of its line: along the nearest track, on the side the line is on."""
    l = LineString(p)
    m = l.interpolate(0.5, normalized=True)
    near = [N.K[N.rail[j]][2] for j in N.tree.query(m, predicate='dwithin', distance=9)]
    if not near:
        return None
    at = [np.array(l.interpolate(s).coords[0]) for s in np.linspace(0, l.length, max(2, round(l.length / 5)) + 1)]
    a, b, off = [], [], []
    for q in at:
        h = min(near, key=lambda h: h.distance(Point(*q)))
        s = h.project(Point(*q))
        c, u = np.array(h.interpolate(s).coords[0]), R.way(h, s)
        side = 1 if (q - c) @ np.array([-u[1], u[0]]) > 0 else -1
        n = np.array([-u[1], u[0]]) * side
        a.append(c + n * NEAR)
        b.append(c + n * WIDE)
        off.append(float(np.hypot(*(q - c))))
    g = Polygon(a + b[::-1]).buffer(0)
    others = shapely.union_all([N.K[N.rail[j]][2].buffer(NEAR, cap_style='flat') for j in N.tree.query(g, predicate='dwithin', distance=NEAR)])
    g = max(P.part(g.difference(others)), key=lambda q: q.area, default=None)
    return g if g is not None and g.area > 200 else None


def outlines(N):
    land = shapely.union_all([C.box(*s) for s in C.squares()]).buffer(-4)
    out = []
    for w in json.load(open(C.osm('rails')))['elements']:
        t = w.get('tags') or {}
        if w['type'] != 'way' or t.get('railway') != 'platform' or t.get('train') != 'yes':
            continue
        p = C.xz(w['geometry'])
        if BYHAND.contains(Point(*p[0])) or not land.contains(LineString(p)):
            continue
        g = Polygon(p).buffer(0) if len(p) > 3 and np.allclose(p[0], p[-1]) else strip(N, p)
        if g is None:
            print('no track beside the platform at', p[0].round().tolist())
            continue
        out.append(g)
    U = shapely.union_all([g.buffer(0.25, join_style=2) for g in out]).buffer(-0.25, join_style=2)
    return [Polygon(g.exterior).simplify(0.05) for g in P.part(U) if g.area > 60]


def things(q, rnd):
    """Helsinki's on a wide platform; on a stop's narrow one lamps, benches and timetables along its back, by turns."""
    if np.median([m[3] for m in q['mids']]) > 4.4:
        return P.things(q, rnd)
    M, d, out = q['mids'], q['d'], []
    yaw, s, hi, k = round(np.arctan2(d[1], d[0]) * 1000), M[0][0] + 9 + rnd.random() * 6, M[-1][0] - 9, 0
    while s < hi:
        m = min(M, key=lambda h: abs(h[0] - s))
        x, z = np.array(m[1:3]) + d * (s - m[0])
        if q['g'].contains(Point(x, z).buffer(1.3)):
            out.append([round(x * 10), round(z * 10), round(q['f'](s) * 100), yaw, (3, 0, 3, 1)[k % 4]])
        s += 14.0
        k += 1
    return out


def props_at(props):
    """The places of the map's own props, all of them and its lamps alone."""
    n = props['stride']
    A = [(q[j], q[j + 1], q[j + 2]) for q in props['sectors'].values() for j in range(0, len(q), n) if q[j] >= 0]
    return shapely.STRtree([Point(x, z) for _, x, z in A]), shapely.STRtree([Point(x, z) for k, x, z in A if k in LAMPS])


def main():
    rnd = random.Random(1219)
    P.UNDER, P.CENTRAL, P.THEIRS = Polygon(), Polygon([(-6400, 2500), (-6100, 2500), (-6100, 2800), (-6400, 2800)]), Polygon()
    N = Net()
    A = [q for q in (P.platform(N, g) for g in outlines(N)) if q]
    props = json.load(open(os.path.join(C.OUT, 'props.json')))
    stand, lamps = props_at(props)
    o = []
    for q in A:
        for t in things(q, rnd):
            at = Point(t[0] / 10, t[1] / 10)
            if not len(stand.query(at, predicate='dwithin', distance=1.6)) and not (t[4] == 3 and len(lamps.query(at, predicate='dwithin', distance=12))):
                o.append(t)
    e = P.buffers(N)
    out = dict(p=[[*q['o'], q['v'], q['a'], q['b'], q['e'], q['l']] for q in A], w=[], e=e, o=o)
    f = os.path.join(C.OUT, 'platforms.json')
    open(f, 'w').write(json.dumps(out, separators=(',', ':')) + '\n')
    pickle.dump([{k: v for k, v in q.items() if k != 'f'} for q in A], open(C.work('platforms.pkl'), 'wb'))
    print(len(A), 'platforms,', sum(len(q['a']) + len(q['b']) for q in A) // 3, 'triangles,', len(o), 'things on them,', len(e), 'buffers,', os.path.getsize(f) // 1024, 'KB')
    for q in A:
        c = q['g'].centroid
        print(round(c.x), round(c.y), 'long', round(q['mids'][-1][0] - q['mids'][0][0]), 'wide', round(float(np.median([m[3] for m in q['mids']])), 1), 'over the ground', round(float(np.median([q['f'](m[0]) - N.y([m[1:3]])[0] for m in q['mids']])), 2))


if __name__ == '__main__':
    main()
