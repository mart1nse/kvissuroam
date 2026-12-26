"""Riga's railway platforms, what stands on them, and the trains, trams, trolleybuses and buses that stand still: public/data/riga/platforms.json.

    python3 -I tools/riga/platforms.py          (2 minutes; after rails.py and street.py; then `lines.py clear`)

Helsinki's tool (tools/hel/platforms.py: how a platform is made, and what the file's lists are) on Riga's rails; what stands there is Riga's own
(tools/riga/blender/rolling.py), in `w`: x, z (dm), height (cm), yaw (thousandths), kind, rise (thousandths), and for a goods wagon which of five colours:
  0 1 the electric train's end and middle car, 2 3 the older one's, 4 the low floor tram, 5 a Tatra tram, 6 a trolleybus, 7 a bus, 8 9 10 a tank, a covered and an open wagon
Trains stand at some of the platforms, trams at stops where no car drives on their track and in the depots, trolleybuses and buses in the bays
of their stops (where the measured kerb stands back from the street's), in the turning loops at the lines' ends and in their depots, goods
wagons on the longer sidings. No timetable, no numbers: a seeded pick, and nothing stands in a car's lane.
"""
import json
import math
import os
import pickle
import random
import sys

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import substring

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402

R = C.hel('rails')
P = C.hel('platforms')
way = R.way
HALF = (14.1, 13.0, 9.8, 9.8, 15.7, 7.0, 9.0, 6.0, 6.0, 7.3, 6.95)
VEND, VMID, EEND, EMID, TRAM, TATRA, TROLLEY, BUS, TANK, HOPPER, OPEN = range(11)
GAP = 0.32
CENTRAL = Polygon([(1100, 380), (1700, 380), (1760, 640), (1100, 700)])       # Riga Central: a through station on its bank
NOT = {1449621821, 1449621822}                                    # (Rail Baltica's at the airport, being built)
EVER = [('tram', 1064.0, 402.0, 1), ('tram', 930.0, 317.0, 1)]    # (a tram always near these: the station's square, the Opera)


def ways(O):
    return [(np.asarray(p, float)[:, :2], t, i) for p, t, i in O['w']]


def outlines(N, O):
    a = {'w': [(p, t) for p, t, i in ways(O) if i not in NOT and t.get('tram') != 'yes' and t.get('usage') != 'tram']}
    return outlines_(N, a)


outlines_ = P.outlines


class Yard:
    """What stands where: nothing within its own room of another."""

    def __init__(self, N):
        self.N, self.w, self.g = N, [], []
        self.off = shapely.make_valid(Polygon(json.load(open(os.path.join(C.HERE, 'track.json')))))
        self.land = shapely.union_all([C.box(*s) for s in C.squares()]).buffer(-3)

    def free(self, g, room=2.4):
        return not g.intersects(self.off) and self.land.contains(g) and (not self.g or not len(shapely.STRtree(self.g).query(g, predicate='dwithin', distance=room)))

    def put(self, line, level, s, kinds, nose=1, up=0.17, bend=0.9994, coats=None, room=2.4, steep=0.03):
        """Vehicles behind one another along a line, the first one's nose at s, looking along it (nose 1) or against it. level(s): the height there. False where they do not fit."""
        q, out = s, []
        total = sum(2 * HALF[k] + GAP for k, _ in kinds)
        lo, hi = (s - total, s) if nose > 0 else (s, s + total)
        if lo < 0.5 or hi > line.length - 0.5:
            return False
        for (k, back), coat in zip(kinds, coats or [None] * len(kinds)):
            m = q - nose * HALF[k]
            e = [m - HALF[k] * 0.7, m + HALF[k] * 0.7]
            a, b = (line.interpolate(v) for v in e)
            u, v = way(line, m - HALF[k] * 0.9), way(line, m + HALF[k] * 0.9)
            if u @ v < bend:
                return False
            y = [level(v) for v in e]
            if None in y or abs(y[1] - y[0]) / (1.4 * HALF[k]) > steep:
                return False
            rise, yaw = (y[1] - y[0]) / (1.4 * HALF[k]), math.atan2(b.y - a.y, b.x - a.x)
            if (nose < 0) != back:
                yaw, rise = yaw + math.pi, -rise
            out.append([round((a.x + b.x) * 5), round((a.y + b.y) * 5), round((sum(y) / 2 + up) * 100), round(yaw * 1000), k, round(rise * 1000)] + ([coat] if coat is not None else []))
            q -= nose * (2 * HALF[k] + GAP)
        g = substring(line, lo, hi)
        if not self.free(g, room):
            return False
        self.w += out
        self.g.append(g)
        return True


def trains(Y, platforms, rnd):
    """Along the rails beside a platform: the new train or the older one, whole."""
    N, n = Y.N, 0
    for p in platforms:
        c = p['g'].centroid
        central = CENTRAL.contains(c)
        for side in (-1, 1):
            v = np.array([-p['d'][1], p['d'][0]]) * side
            best = None
            for j in N.tree.query(p['g'], predicate='dwithin', distance=2.6):
                i = N.rail[j]
                h = N.K[i][2]
                for q in P.part(h.intersection(p['g'].buffer(2.9)), 'LineString'):
                    m = q.interpolate(0.5, normalized=True)
                    near = shapely.ops.nearest_points(p['g'], m)[0]
                    if (m.x - near.x) * v[0] + (m.y - near.y) * v[1] > 0.4 and (best is None or q.length > best[1].length):
                        best = i, q
            if best is None or rnd.random() > (0.8 if central else 0.42):
                continue
            i, q = best
            h = N.K[i][2]
            a, b = sorted((h.project(Point(q.coords[0])), h.project(Point(q.coords[-1]))))
            new = rnd.random() < 0.68
            for new in (new, not new):
                kinds = [(VEND, False), (VMID, False), (VMID, False), (VEND, True)] if new else [(EEND, False), (EMID, False), (EMID, False), (EEND, True)]
                L = sum(2 * HALF[k] + GAP for k, _ in kinds)
                if b - a < L * 0.9:
                    continue
                s = (a + b) / 2 + L / 2 + (rnd.random() - 0.5) * max(0.0, b - a - L)
                if any(Y.put(h, lambda t: N.level(i, t), s + d, kinds, 1, bend=0.998) for d in (0, 15, -15, 40, -40)):
                    n += 1
                    break
    return n


def lanes(O):
    """Where cars drive: every street's line as wide as its lanes."""
    out = []
    for p, t, _ in ways(O):
        if t.get('highway') in P.CARS and t.get('tunnel') != 'yes' and len(p) > 1:
            try:
                k = float(t.get('lanes') or 0)
            except ValueError:
                k = 0
            out.append(LineString(p).buffer((k or (1 if t.get('oneway') == 'yes' else 2)) * 1.6 + 1.3, cap_style='flat'))
    return shapely.STRtree(out)


def set_of(rnd, one=False):
    """A tram: the low floor one, or two Tatras (a pair of them behind one another)."""
    return [(TRAM, False)] if rnd.random() < 0.45 else [(TATRA, False)] * (1 if one else 2)


def trams(Y, O, rnd, cars):
    N, n = Y.N, 0
    L = [(i, q) for i, q in enumerate(N.K) if q[0] >= 4]
    tree = shapely.STRtree([q[2] for _, q in L])
    level = lambda i: (lambda s: N.level(i, s))
    stops = [(x, z, 1.0) for _, x, z, _ in EVER] + [(x, z, 0.4) for x, z, t in O['n'] if t.get('railway') == 'tram_stop']
    for x, z, often in stops:
        q = Point(x, z)
        j = min(tree.query(q, predicate='dwithin', distance=9 if often == 1 else 3), key=lambda j: L[j][1][2].distance(q), default=None)
        if j is None or rnd.random() > often:
            continue
        i, (kind, _, h, up, B) = L[j]
        kinds, s = set_of(rnd), h.project(q)
        back = rnd.random() < 0.5
        for d in (14, 20, 8, 28, 0):
            t = s + (d if not back else -d)
            half = sum(HALF[k] for k, _ in kinds)
            a, b = (t - 2 * half - 1, t) if not back else (t, t + 2 * half + 1)
            if up or a < 1 or b > h.length - 1 or (often < 1 and len(cars.query(substring(h, a, b), predicate='intersects'))):
                continue
            if Y.put(h, level(i), t, kinds, -1 if back else 1, up=0.17 if kind == 8 else 0.02, bend=0.9975):
                n += 1
                break
    stand = n
    # the depots: on their own tracks, one behind another, half of them out
    depots = [Polygon(p) for p, t, _ in ways(O) if t.get('depot') == 'tram' and len(p) > 3]
    for D in depots:
        for j in tree.query(D, predicate='intersects'):
            i, (kind, _, h, up, B) = L[j]
            for g in P.part(h.intersection(D), 'LineString'):
                a, b = sorted((h.project(Point(g.coords[0])), h.project(Point(g.coords[-1]))))
                s = b - 4
                while s - 34 > a:
                    kinds = set_of(rnd, True)
                    s0 = s
                    s -= sum(2 * HALF[k] + GAP for k, _ in kinds) + 1.2
                    if rnd.random() < 0.5:
                        n += Y.put(h, level(i), s0, kinds, 1, up=0.17 if kind == 8 else 0.02, bend=0.9994)
    return stand, n - stand


def wagons(Y, rnd):
    """Goods wagons on the sidings that lie beside one another, a string of one kind each, none by the platforms."""
    N, n = Y.N, 0
    yard = [i for i in N.rail if N.K[i][0] == R.YARD]
    tree = shapely.STRtree([N.K[i][2] for i in yard])
    for i in yard:
        h = N.K[i][2]
        if h.length < 170 or N.K[i][3] or N.K[i][4] or CENTRAL.buffer(900).intersects(h):
            continue
        mid = h.interpolate(0.5, normalized=True)
        if len(tree.query(mid, predicate='dwithin', distance=22)) < 3 or rnd.random() > 0.36:
            continue
        kind, many = rnd.choice((TANK, TANK, HOPPER, HOPPER, OPEN)), rnd.randint(5, 14)
        many = min(many, int((h.length - 90) / (2 * HALF[kind] + GAP)))
        coat = rnd.randrange(5)
        s = 45 + many * (2 * HALF[kind] + GAP) + rnd.random() * (h.length - 90 - many * (2 * HALF[kind] + GAP))
        n += many * Y.put(h, lambda t: N.level(i, t), s, [(kind, False)] * many, 1, bend=0.995, coats=[coat if rnd.random() < 0.7 else rnd.randrange(5) for _ in range(many)], room=2.8)
    return n


class Kerbs:
    """The carriageways' own outlines (work/street.pkl): how far their edge stands from a street's middle."""

    def __init__(self):
        f = os.path.join(C.SRC, 'work', 'street.pkl')
        self.g = [q['g'] for q in pickle.load(open(f, 'rb')) if q['role'] in ('drive', 'lot')] if os.path.exists(f) else []
        self.tree = shapely.STRtree(self.g)

    def edge(self, p, n, far=16.0):
        """Metres from p along n to where the carriageway ends."""
        q = np.arange(0.5, far, 0.25)
        on = np.zeros(len(q), bool)
        on[self.tree.query(shapely.points(p[0] + n[0] * q, p[1] + n[1] * q), predicate='within')[0]] = True
        return float(q[np.argmin(on)]) if not on.all() else far


def buses(Y, O, rnd):
    N, G = Y.N, Kerbs()
    level = lambda line: (lambda s: float(N.y([line.interpolate(float(np.clip(s, 0, line.length))).coords[0]])[0]))
    n = [0, 0, 0]
    roads = [(LineString(p), t) for p, t, _ in ways(O) if t.get('highway') in P.CARS and t.get('highway') != 'service' and len(p) > 1 and t.get('tunnel') != 'yes' and t.get('bridge') in (None, 'no')]
    tree = shapely.STRtree([g for g, _ in roads])
    # the stops with a bay of their own
    for x, z, t in O['n']:
        if t.get('highway') != 'bus_stop' or not G.g:
            continue
        q = Point(x, z)
        near = [j for j in tree.query(q, predicate='dwithin', distance=16)]
        if not near:
            continue
        g, w = roads[min(near, key=lambda j: roads[j][0].distance(q))]
        s = g.project(q)
        a, u = np.array(g.interpolate(s).coords[0]), way(g, s)
        side = 1 if (x - a[0]) * -u[1] + (z - a[1]) * u[0] > 0 else -1     # (which side of the street's line it stands on: 1 the right of the way it runs)
        v = np.array([-u[1], u[0]]) * side
        at = lambda d: G.edge(a + u * d, v)
        own, along = min(at(-4), at(0), at(4)), [at(d) for d in (-46, -40, -34, 34, 40, 46)]
        if not 4.5 < own < 15.5 or own - float(np.median(along)) < 2.1 or rnd.random() > 0.5:
            continue
        c = a + v * (own - 1.55)
        f = u * side if not (w.get('oneway') == 'yes') else u             # (traffic keeps right: on the line's right it goes the line's way)
        line = LineString([c - f * 24, c + f * 24])
        kind = TROLLEY if t.get('trolleybus') == 'yes' and rnd.random() < 0.75 else BUS
        n[0] += Y.put(line, level(line), 24 + HALF[kind], [(kind, False)], 1, up=0.0, steep=0.06)
    # the loops at the lines' ends (nobody but them drives there), and the depots
    depot = shapely.union_all([Polygon(p).buffer(0) for p, t, _ in ways(O) if t.get('depot') in ('bus', 'trolleybus') and len(p) > 3])
    for p, t, i in ways(O):
        if t.get('highway') != 'service' or len(p) < 2:
            continue
        g = LineString(p)
        yard = depot.contains(g.interpolate(0.5, normalized=True))
        wired = t.get('trolley_wire') == 'yes'
        if not (yard and wired or t.get('access') in ('no', None) and 'designated' in (t.get('bus'), t.get('psv')) or t.get('access') == 'no' and 'yes' in (t.get('bus'), t.get('psv'))) or g.length < 40 or t.get('bridge') == 'yes':
            continue
        kind, s, most = TROLLEY if wired else BUS, g.length - 6, 6 if yard else 2
        while s > 2 * HALF[kind] + 4 and most:
            if rnd.random() < (0.55 if yard else 0.5) and Y.put(g, level(g), s, [(kind, False)], 1, up=0.0, bend=0.994, steep=0.05, room=2.9):
                n[2 if yard else 1] += 1
                most -= 1
            s -= 2 * HALF[kind] + 1.4
    return n


def main():
    rnd = random.Random(1201)
    P.outlines, P.UNDER, P.CENTRAL, P.THEIRS = outlines, Polygon(), CENTRAL, Polygon()
    O, N = osm.read(), P.Net()
    A = [q for q in (P.platform(N, g) for g in P.outlines(N, O)) if q]
    o = [t for q in A for t in P.things(q, rnd)]
    Y = Yard(N)
    t = trains(Y, A, rnd)
    cars = lanes(O)
    m = trams(Y, O, rnd, cars)
    g = wagons(Y, rnd)
    b = buses(Y, O, rnd)
    e = P.buffers(N)
    out = dict(p=[[*q['o'], q['v'], q['a'], q['b'], q['e'], q['l']] for q in A], w=Y.w, e=e, o=o)
    f = os.path.join(C.OUT, 'platforms.json')
    open(f, 'w').write(json.dumps(out, separators=(',', ':')) + '\n')
    print(len(A), 'platforms,', sum(len(q['a']) + len(q['b']) for q in A) // 3, 'triangles,', len(o), 'things on them;', t, 'trains, trams at stops and in depots', m, ', goods wagons', g, ', buses and trolleybuses in bays, loops, depots', b, ',', len(e), 'buffers;', os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__':
    main()
