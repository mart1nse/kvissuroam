"""The cars that stand in Riga's kerbside bays, its centre's car parks and along the centre's kerbs (c OpenStreetMap contributors, ODbL, and by rule).

    python3 -I tools/riga/cars.py            (a minute; after bake.py: it reads the drawn carriageways out of bm/)
    python3 -I tools/riga/cars.py tidy       (a second: takes out of the list what stands where a car place's recipe has put something since, after a new blender/cars_*.py)

Into src/world/riga/streetcars.json: [x, z, degrees] ..., the way a car stands (0 north, clockwise). Three sources, in this order:
  - the bays somebody drew (parking_space, and street_side, lane: a long one is cut in places a car long or, where cars stand side by side, a car wide);
  - streets whose tags say that cars stand along their kerb;
  - in the centre's grid, where street photographs show them along nearly every kerb: one side of a street wide enough that two lanes (one, where it is one-way)
    are still free beside them. None there on a street with trams or trolleybuses, by a crossing, a corner, a bus stop or a gate.
About six in ten places are taken. The nearest to the centre first, MOST in all (src/world/parked.js goes over the whole list some times a second), and FEW of them
kept for the places farther out. None on the race track's ground (track.json) nor where a landmark made in Blender stands (src/world/riga/plan.json).
"""
import json
import math
import os
import random
import sys

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.affinity import rotate

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402

F = C.hel('furniture')
MOST, FEW, CENTRE, FILL = 950, 200, (800.0, 0.0), 0.6
CORE = shapely.Point(1300, -100).buffer(2300)
OLD = shapely.Polygon([(145, -15), (230, -25), (660, -20), (730, 140), (890, 300), (960, 420), (985, 590), (720, 785), (600, 750), (500, 700), (430, 590), (330, 490), (120, 180), (115, 80)])
CAR = 6.4                                                           # a place along a kerb
R, PAD = 0.5, 16.0
N = int((C.S + 2 * PAD) / R)
STREETS = ('secondary', 'tertiary', 'unclassified', 'residential')
deg = lambda d: math.degrees(math.atan2(d[0], -d[1]))
sq = lambda x, z: (int((x - C.G0) // C.S), int((z - C.G0) // C.S))


def bay(P, rnd):
    """The cars of one drawn bay: [(x, z, degrees) ...]"""
    if len(P) < 4:
        return []
    q = shapely.Polygon(P)
    if not q.is_valid or q.area < 8:
        return []
    r = shapely.minimum_rotated_rectangle(q)
    if q.area < 0.72 * r.area:
        return []
    c = np.array(r.exterior.coords)[:4]
    a, b = c[1] - c[0], c[2] - c[1]
    if np.hypot(*a) < np.hypot(*b):
        c = np.roll(c, -1, 0)
        a, b = c[1] - c[0], c[2] - c[1]
    L, W = np.hypot(*a), np.hypot(*b)
    a, b = a / L, b / W
    if L < 4 or W >= 7.0:
        return []
    n, along = (int(L / 6.3), True) if W < 3.5 else (int(L / 2.75), False)          # (one behind the other; side by side)
    if L < 6.5 and W < 3.5 and L / W < 2.6:
        n = 1
    out = []
    for i in range(max(n, 1)):
        if rnd.random() > FILL:
            continue
        m = c[0] + a * (L * (i + 0.5) / max(n, 1)) + b * W / 2
        d = a if along else b
        if rnd.random() < 0.5:
            d = -d
        out.append((m[0] + a[0] * rnd.uniform(-0.15, 0.15), m[1] + a[1] * rnd.uniform(-0.15, 0.15), (deg(d) + rnd.uniform(-1.6, 1.6)) % 360))
    return out


class Roads:
    """The carriageways as they are drawn, a square at a time."""

    def __init__(self):
        self.had = {}

    def on(self, x, z):
        k = sq(x, z)
        if k not in self.had:
            x0, z0 = C.G0 + k[0] * C.S - PAD, C.G0 + k[1] * C.S - PAD
            ok = os.path.exists(f'{C.OUT}/bm/{k[0]}_{k[1]}.json')
            self.had[k] = (x0, z0, F.drawn(k, 'drive', x0, z0, R, N) if ok else None)
        x0, z0, m = self.had[k]
        return m is not None and bool(m[int((z - z0) / R), int((x - x0) / R)])

    def side(self, x, z, nx, nz):
        """How far the kerb is from a point of the middle line, 0 where there is no street."""
        if not self.on(x, z):
            return 0.0
        d = 0.0
        while d < 12 and self.on(x + nx * (d + 0.5), z + nz * (d + 0.5)):
            d += 0.5
        return d


def places():
    """What the places of the car people have (blender/cars_*.py: the cars of meets.json, the solids of plan.json), as one shape with 0.8 m round it"""
    W = os.path.join(C.ROOT, 'src', 'world', 'riga')
    slab = lambda x, z, d, hx, hz: rotate(shapely.box(x - hx, z - hz, x + hx, z + hz), d, origin=(x, z)).buffer(0.8)       # (z runs south: a turn by the compass)
    out = [slab(c[0], c[1], math.degrees(c[2]), 1.0, 2.5) for cars in json.load(open(os.path.join(W, 'meets.json'))).values() for c in cars]
    for name, p in json.load(open(os.path.join(W, 'plan.json'))).items():
        if name.startswith('cars_'):
            out += [slab(*b[:5]) for b in p.get('boxes', [])] + [shapely.Point(q[0], q[1]).buffer(1.2) for q in p.get('posts', [])]
    return shapely.union_all(out)


def tidy(cars):
    taken = places()
    shapely.prepare(taken)
    return [c for c in cars if not taken.intersects(rotate(shapely.box(c[0] - 0.9, c[1] - 2.3, c[0] + 0.9, c[1] + 2.3), c[2], origin=(c[0], c[1])))]


def told(t, side):
    """What the tags say of a side: 'along', 'across', False (none) or None (nothing said)."""
    for k in (f'parking:{side}', 'parking:both'):
        v = t.get(k)
        if v in ('no', 'separate'):
            return False
        if v in ('lane', 'street_side', 'yes', 'on_kerb', 'half_on_kerb'):
            if str(t.get(f'{k}:restriction', '')).startswith('no_'):
                return False
            return 'across' if t.get(f'{k}:orientation') in ('perpendicular', 'diagonal') else 'along'
    for k in (f'parking:lane:{side}', 'parking:lane:both'):
        v = t.get(k)
        if v in ('no', 'no_parking', 'no_stopping', 'separate'):
            return False
        if v in ('parallel', 'perpendicular', 'diagonal'):
            return 'along' if v == 'parallel' else 'across'
    if any(str(t.get(k, '')).startswith('no_') for k in (f'parking:condition:{side}', 'parking:condition:both', f'parking:{side}:restriction', 'parking:both:restriction')):
        return False
    return None


LIST = os.path.join(C.ROOT, 'src', 'world', 'riga', 'streetcars.json')


def save(cars):
    with open(LIST, 'w') as fh:
        json.dump(cars, fh, separators=(',', ':'))


def main():
    if 'tidy' in sys.argv:
        old = json.load(open(LIST))
        new = tidy(old)
        save(new)
        return print(len(old) - len(new), 'cars taken out,', len(new), 'left')
    O, rnd, G = osm.read(), random.Random(7), Roads()
    keep = shapely.union_all([shapely.Polygon(json.load(open(os.path.join(C.HERE, 'track.json')))).buffer(8)]
                             + [shapely.Polygon(list(zip(c[::2], c[1::2]))).buffer(3) for p in json.load(open(os.path.join(C.ROOT, 'src', 'world', 'riga', 'plan.json'))).values() for c in p.get('clear', [])])
    shapely.prepare(keep)
    far = lambda x, z: math.hypot(x - CENTRE[0], z - CENTRE[1])
    ways = [(np.asarray(p), t) for p, t, _ in O['w'] if t.get('highway')]
    tram = [p for p, t, _ in O['w'] if t.get('railway') == 'tram']
    pts = lambda L, s: np.concatenate([shapely.get_coordinates(shapely.segmentize(shapely.LineString(p), s)) for p in L if len(p) > 1] + [np.array([[1e7, 1e7]])])
    tram = cKDTree(pts(tram, 2.0))
    no = [(x, z) for x, z, t in O['n'] if t.get('highway') in ('crossing', 'traffic_signals', 'stop', 'give_way') or t.get('barrier') in ('gate', 'lift_gate', 'swing_gate') or t.get('kerb') == 'lowered' or t.get('entrance') == 'garage']
    halt = cKDTree(np.array([(x, z) for x, z, t in O['n'] if t.get('highway') == 'bus_stop' or t.get('public_transport') in ('platform', 'stop_position')] + [(1e7, 1e7)]))
    meet = {}
    for i, (p, t) in enumerate(ways):
        if t['highway'] in ('footway', 'path', 'steps', 'cycleway', 'track', 'corridor') and t.get('footway') != 'crossing':
            continue
        for q in p:
            meet.setdefault((round(float(q[0]), 1), round(float(q[1]), 1)), set()).add(i)
    corner = cKDTree(np.array([k for k, v in meet.items() if len(v) > 1 and len({ways[i][1].get('name') or i for i in v}) > 1] + no + [(1e7, 1e7)]))

    got = []                                                         # (how good, how far from the centre, the car)
    for p, t, _ in O['w']:                                           # 1: drawn bays
        if t.get('amenity') == 'parking_space' or t.get('amenity') == 'parking' and t.get('parking') in ('street_side', 'lane'):
            if t.get('access') in ('no',) or t.get('parking') in ('underground', 'multi-storey') or t.get('indoor') == 'yes' or str(t.get('layer', '0')) not in ('0', '1'):
                continue
            m = np.mean(p[:-1], 0)
            if not shapely.intersects_xy(keep, *m):
                got += [(0, far(*m), c) for c in bay(np.asarray(p), rnd)]
    drawn = len(got)
    for p, t in ways:                                                # 2, 3: along the kerbs
        h = t['highway']
        if h not in STREETS and h != 'living_street' or t.get('bridge') or t.get('tunnel') or t.get('area') == 'yes' or t.get('junction') == 'roundabout' or t.get('trolley_wire') == 'yes':
            continue
        one = t.get('oneway') in ('yes', '-1', '1')
        m = p[len(p) // 2]
        ruled = h in STREETS and CORE.contains(shapely.Point(m)) and not OLD.contains(shapely.Point(m)) and h != 'secondary'
        says = {s: told(t, s) for s in ('right', 'left')}
        if not ruled and not any(says.values()):
            continue
        l = shapely.LineString(p)
        n = int(l.length // CAR)
        if n < 2:
            continue
        # (which kerb by rule: the one a street's name says, so that both halves of it have the same)
        pick = 'right' if sum(map(ord, t.get('name') or 'x')) % 2 else 'left'
        for side, sg in (('right', 1), ('left', -1)):
            how = says[side]
            if how is False or how is None and not (ruled and (side == pick or not one)):
                continue
            run = []
            for i in range(n):
                s = l.length * (i + 0.5) / n
                q, a, b = (np.array(l.interpolate(min(max(s + d, 0), l.length)).coords[0]) for d in (0, -2, 2))
                u = b - a
                u /= np.hypot(*u) or 1
                run.append((q, u, G.side(*q, -u[1] * sg, u[0] * sg), G.side(*q, u[1] * sg, -u[0] * sg)))
            w = np.array([r[2] for r in run])
            mid = float(np.median(w))
            for q, u, a, b in run:
                if a < 2.0 or abs(a - mid) > 0.8 or b < 1.0:
                    continue
                free = a + b - 2.1
                if how is None and (free < (3.4 if one else 5.6) or b + a > 16):
                    continue
                if how and free < (2.9 if one else 4.4):
                    continue
                d = u * (1 if sg > 0 or one else -1) * (-1 if one and t.get('oneway') == '-1' else 1)       # (the way the traffic beside it goes)
                x, z = q + np.array([-u[1], u[0]]) * sg * (a - 1.12)
                if corner.query([x, z])[0] < 9.5 or halt.query([x, z])[0] < 17 or tram.query([x, z])[0] < 3.2 or shapely.intersects_xy(keep, x, z) or rnd.random() > (FILL + 0.12 if how else FILL):
                    continue
                got.append((1 if how else 2, far(x, z), (x, z, (deg(d) + rnd.uniform(-1.6, 1.6)) % 360)))
    got.sort(key=lambda g: g[1])
    area = C.outline()
    shapely.prepare(area)
    out, cell, tally = [], {}, [0, 0, 0]

    def add(g):
        x, z, d = g[2]
        k = (int(x // 6), int(z // 6))
        if any(math.hypot(x - a, z - b) < 5.0 and abs((d - e + 90) % 180 - 90) < 30 and _near(x - a, z - b, d) or math.hypot(x - a, z - b) < 2.2
               for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, e in cell.get((k[0] + i, k[1] + j), [])):
            return
        cell.setdefault(k, []).append((x, z, d))
        out.append([round(float(x), 1), round(float(z), 1), round(float(d))])
        tally[g[0]] += 1
    for g in got:
        if len(out) >= MOST - FEW:
            break
        add(g)
    rest = [g for g in got if g[0] < 2 and g[1] > got[min(len(got) - 1, MOST - FEW)][1] and shapely.intersects_xy(area, *g[2][:2])]
    rnd.shuffle(rest)                                                # (farther out: whole bays here and there, not a car a bay)
    seeds = [g for g in rest[:FEW // 8]]
    tree = cKDTree(np.array([g[2][:2] for g in rest])) if rest else None
    for g in seeds:
        for i in tree.query(g[2][:2], 8, distance_upper_bound=40)[1]:
            if i < len(rest) and len(out) < MOST:
                add(rest[i])
    out = tidy(out)
    save(out)
    print(f'{drawn} places drawn as bays, {sum(g[0] == 1 for g in got)} told by tags, {sum(g[0] == 2 for g in got)} by rule; {len(out)} cars ({tally[0]} bays, {tally[1]} tags, {tally[2]} rule), {os.path.getsize(LIST) >> 10} KB')


def _near(dx, dz, d):
    """Two cars that point alike: one behind the other wants 5 m, side by side 2.4."""
    a = math.radians(d)
    along, across = abs(dx * math.sin(a) - dz * math.cos(a)), abs(dx * math.cos(a) + dz * math.sin(a))
    return along < 5.0 and across < 2.3


if __name__ == '__main__':
    main()
