"""Helsinki's railway platforms, what stands on them, and the trains and trams that stand still: public/data/hel/platforms.json.

    HEL_SRC=/tmp/hel python tools/hel/platforms.py          (a minute; after rails.py)

Each platform is OpenStreetMap's own outline (two halves of one platform made one), 0.55 m over the rails' tops as the region's low floor trains ask, or as
high as the laser scan has it where that is more, along its rails in steps of 8 m; its ends come down to the ground in a ramp. What is drawn is what a car stands
on (src/world/hel/stations.js). Trains stand at every other platform of the Central Station and at one in some of the others; trams at stops where their
tracks lie apart from the cars'. No timetable, no numbers: a seeded pick.

  p  platforms: [x, z (dm), [dx, dz (cm), height (cm) ...], [corners of asphalt triangles], [of the pale slabs along the edge], [edge pairs over a track],
     [what stops a car on the track: x, z (dm), yaw (thousandths), half its length (dm), top (cm)]]
  w  rolling stock: [x, z (dm), height (cm), yaw (thousandths), kind (0 end car, 1 middle car, 2 tram), its rise (thousandths)], a train's cars after one another
  e  the ends of the sidings, their buffers: [x, z (dm), height (cm), yaw]
  o  what stands on the platforms: [x, z (dm), height (cm), yaw, kind (0 bench, 1 timetable, 2 clock and number, 3 lamp)]
"""
import json
import math
import os
import pickle
import random

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, unary_union

import common as C
import ground
import osm
from rails import THEIRS, YARD, way

OVER = 0.17 + 0.55 - 0.08                                             # (a platform over the ground its rails lie on)
END, MID, TRAM = 10.1, 8.6, 13.8                                      # (half a car's length)
CENTRAL = box(-335, 9220, -160, 9730)
UNDER = box(-345, 9556, -257.5, 9600)                                 # (the house over the western tracks' ends)
STEP = 8.0
CARS = {'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'trunk', 'motorway', 'primary_link', 'secondary_link', 'tertiary_link', 'trunk_link'}


def part(g, kind='Polygon'):
    return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == kind and not q.is_empty]


def joined(lines):
    g = unary_union(lines)
    return linemerge(g) if g.geom_type == 'MultiLineString' else g


class Net:
    def __init__(self):
        self.K = pickle.load(open(os.path.join(C.SRC, 'work', 'rails.pkl'), 'rb'))[0]
        self.G = ground.Ground(np.load(f'{ground.WORK}/ground.npy', mmap_mode='r'))
        self.rail = [i for i, q in enumerate(self.K) if q[0] < 4]
        self.tree = shapely.STRtree([self.K[i][2] for i in self.rail])

    def y(self, p):
        return self.G.at(np.asarray(p, float).reshape(-1, 2))

    def level(self, i, s):
        """How high what a track lies on is at s: its own bridge or the ground (nothing on a street's bridge)."""
        _, _, h, up, B = self.K[i]
        if up:
            return None
        for a, b, y, P, Q in B:
            if a <= s <= b:
                return float(np.interp(s - a + P, np.linspace(P, Q, len(y)), y))
        p, u = h.interpolate(s), way(h, s)
        return float(np.mean(self.y([(p.x + e * u[0] - o * u[1], p.y + e * u[1] + o * u[0]) for e in (-2, 0, 2) for o in (-0.76, 0.76)])))


def outlines(N, O):
    A = []
    for p, t in O['w']:
        p = np.asarray(p, float)[:, :2]
        if t.get('railway') != 'platform' or len(p) < 4 or not np.allclose(p[0], p[-1]):
            continue
        g = Polygon(p).buffer(0)
        if len(N.tree.query(g, predicate='dwithin', distance=2.6)) and not THEIRS.contains(g.centroid):          # (Kalasatama's metro station stands on pillars, src/world/hel/metro.js: its platform lay on the street below, across the Thunder lap)
            A.append(g)
    U = unary_union([g.buffer(0.25, join_style=2) for g in A]).buffer(-0.25, join_style=2).difference(UNDER)
    return [Polygon(g.exterior).simplify(0.05) for g in part(U) if g.area > 60]


def platform(N, g):
    """One platform as (origin, corners, asphalt triangles, slab triangles, edge pairs) and its middle line, or nothing."""
    near = [N.rail[j] for j in N.tree.query(g, predicate='dwithin', distance=2.6)]
    r = np.array(g.minimum_rotated_rectangle.exterior.coords)[:3]
    d = max((r[1] - r[0], r[2] - r[1]), key=lambda v: np.hypot(*v))
    d = d / np.hypot(*d)
    P = np.array(g.exterior.coords)
    s = P @ d
    lo, hi = s.min(), s.max()
    n = max(2, math.ceil((hi - lo) / STEP))
    at = np.linspace(lo, hi, n + 1)
    v = np.array([-d[1], d[0]])
    cross = P @ v
    # how high it is at each step: the rails beside it, or the scan's own ground on it
    H, top = np.full(n + 1, np.nan), np.full(n + 1, -99.0)
    mids = []
    for i, a in enumerate(at):
        a = min(max(a, lo + 0.4), hi - 0.4)
        cut = LineString([a * d + v * (cross.min() - 1), a * d + v * (cross.max() + 1)]).intersection(g)
        if cut.is_empty:
            continue
        c = max(part(cut, 'LineString') or [None], key=lambda q: q.length if q is not None else 0)
        if c is None:
            continue
        mids.append((a, *c.interpolate(0.5, normalized=True).coords[0], c.length))
        inner = [c.interpolate(q).coords[0] for q in np.linspace(min(0.7, c.length / 2), max(c.length - 0.7, c.length / 2), 6)]
        top[i] = N.y(inner).max()
        y = []
        for j in near:
            h = N.K[j][2]
            if h.distance(c) < 2.8:
                e = N.level(j, h.project(shapely.ops.nearest_points(h, c)[0]))
                if e is not None:
                    y.append(e)
        if y:
            H[i] = max(y)
    ok = ~np.isnan(H)
    if ok.sum() < 3 or not mids:
        return None
    H = np.interp(at, at[ok], H[ok])
    H = np.array([np.median(H[max(i - 2, 0):i + 3]) for i in range(n + 1)])
    H = np.convolve(np.pad(H, 1, 'edge'), (0.25, 0.5, 0.25), 'valid') + OVER
    wrong = (top > H + 0.75) | (top < H - 6)
    if wrong.mean() > 0.4:                                           # (its rails are at another level than the scan's ground: under a deck, or up on one)
        return None
    H = np.where(wrong, H, np.maximum(H, top + 0.04))
    # its ends come down to the ground beyond them, one in eleven
    Y = H.copy()
    for e, w in ((0, 1), (n, -1)):
        m = min(mids, key=lambda q: abs(q[0] - at[e]))
        q = np.array(m[1:3]) - d * w * 2.0
        if any(N.K[j][2].distance(Point(*q)) < 1.5 for j in near):
            continue
        y = float(N.y([q])[0]) + 0.02
        if y < H[e] - 0.1:
            fall = max(3.0, 11 * (H[e] - y))
            for i in range(n + 1):
                f = abs(at[i] - at[e]) / fall
                if f < 1:
                    Y[i] = max(y + (H[i] - y) * f, min(top[i] + 0.03, H[i]))
    # (more steps where it falls, so its ramp is as long as it should be)
    f = lambda a: float(np.interp(a, at, Y))
    E = [N.K[j][2] for j in near]
    edge = []
    for a, b in zip(P, P[1:]):
        L = np.hypot(*(b - a))
        for k in range(m := max(1, math.ceil(L / 4))):
            q0, q1 = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
            mid = Point(*((q0 + q1) / 2))
            if any(h.distance(mid) < 2.7 and abs(way(h, h.project(mid)) @ ((b - a) / (L or 1))) > 0.9 for h in E):
                edge.append(LineString([q0, q1]))
    rim = joined(edge).simplify(0.03) if edge else LineString()
    band = g.intersection(rim.buffer(0.9, cap_style='flat', join_style='mitre')) if edge else Polygon()
    o = np.round(P.mean(0), 1)
    V, key = [], {}

    def corner(p):
        k = (round((p[0] - o[0]) * 100), round((p[1] - o[1]) * 100))
        if k not in key:
            key[k] = len(V)
            V.append((*k, round(f(p[0] * d[0] + p[1] * d[1]) * 100)))
        return key[k]
    tri = ([], [])
    c0, c1 = cross.min() - 1, cross.max() + 1
    for i in range(n):
        q = Polygon([at[i] * d + c0 * v, at[i] * d + c1 * v, at[i + 1] * d + c1 * v, at[i + 1] * d + c0 * v])
        for k, area in enumerate((g.difference(band), band)):
            for piece in part(area.intersection(q)):
                if piece.area < 0.02:
                    continue
                for t in part(shapely.constrained_delaunay_triangles(shapely.set_precision(piece, 0.01))):
                    c = np.array(t.exterior.coords)[:3]
                    if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[2][0] - c[0][0]) * (c[1][1] - c[0][1]) > 0:
                        c = c[::-1]                                      # (seen from above: z goes down the map)
                    j = [corner(p) for p in c]
                    if len(set(j)) == 3:
                        tri[k].extend(j)
    pairs = []
    for l in part(rim, 'LineString'):
        c = np.array(l.coords)
        # (the outline goes the way round shapely has it: the platform on the left of a counter-clockwise one)
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            u = (b - a) / (L or 1)
            sa, sb = a @ d, b @ d
            cuts = [0.0, *sorted(L * (e - sa) / (sb - sa) for e in at if min(sa, sb) < e < max(sa, sb)), L] if abs(sb - sa) > 0.1 else [0.0, L]
            left = Point(*((a + b) / 2 + np.array([u[1], -u[0]]) * 0.2))                 # (to the right of the way a to b, as z goes down)
            for e0, e1 in zip(cuts, cuts[1:]):
                if e1 - e0 < 0.05:
                    continue
                i, j = corner(a + u * e0), corner(a + u * e1)
                pairs.extend((i, j) if not g.contains(left) else (j, i))                  # (the track to the right of i to j, in x east z south)
    # what stops a car on the tracks: lengths of 16 m at most along the edge, each as high as its lower end
    stops = []
    for l in part(rim, 'LineString'):
        c = np.array(l.coords)
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            u, m = (b - a) / (L or 1), max(1, math.ceil(L / 16))
            into = np.array([u[1], -u[0]]) if g.contains(Point(*((a + b) / 2 + np.array([u[1], -u[0]]) * 0.2))) else np.array([-u[1], u[0]])
            for k in range(m):
                q0, q1 = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
                top, q = min(f(q0 @ d), f(q1 @ d)), (q0 + q1) / 2 + into * 0.2
                if L > 0.4 and top - N.y([(q0 + q1) / 2 - into * 1.4])[0] > 0.3:
                    stops.append([round(q[0] * 10), round(q[1] * 10), round(math.atan2(u[1], u[0]) * 1000), round(L / m * 5), round(top * 100) - 6])
    if not tri[0] and not tri[1]:
        return None
    return dict(o=[round(q * 10) for q in o], v=[int(q) for c in V for q in c], a=tri[0], b=tri[1], e=pairs, l=stops, g=g, d=d, mids=mids, f=f)


def things(P, rnd):
    """Along a platform's middle: benches, the blue framed timetables, a clock with the number, lamps; none at its ends or where it is narrow."""
    out = []
    M, d = P['mids'], P['d']
    yaw = round(math.atan2(d[1], d[0]) * 1000)
    lo, hi = M[0][0] + 16, M[-1][0] - 16
    s, k = lo + rnd.random() * 8, rnd.randrange(4)
    while s < hi:
        m = min(M, key=lambda q: abs(q[0] - s))
        if m[3] > 4.4:
            x, z = np.array(m[1:3]) + d * (s - m[0])
            if P['g'].contains(Point(x, z).buffer(1.6)):
                kind = (3, 0, 1, 3, 0, 2)[k % 6]
                if not (kind == 3 and box(-256, 9556, -178, 9730).contains(Point(x, z))):       # (no lamps under the station's glass roof)
                    out.append([round(x * 10), round(z * 10), round(P['f'](s) * 100), yaw, kind])
        s += 13.0
        k += 1
    return out


def stock(N, platforms, rnd):
    """The trains: along the rails beside a platform, 1.75 m off its edge, whole (four cars) or none."""
    cars, taken = [], []
    for P in platforms:
        c = P['g'].centroid
        central = CENTRAL.buffer(60).contains(c)
        for side in (-1, 1):
            # the rails on this side of the platform, as one line
            n = np.array([-P['d'][1], P['d'][0]]) * side
            L = []
            for j in N.tree.query(P['g'], predicate='dwithin', distance=2.6):
                h = N.K[N.rail[j]]
                if h[3]:
                    continue
                for q in part(h[2].intersection(P['g'].buffer(2.9)).difference(UNDER.buffer(3)), 'LineString'):
                    m = q.interpolate(0.5, normalized=True)
                    near = shapely.ops.nearest_points(P['g'], m)[0]
                    if q.length > 8 and (m.x - near.x) * n[0] + (m.y - near.y) * n[1] > 0.4:
                        L.append(q)
            if not L:
                continue
            m = joined(L)
            l = max(part(m, 'LineString'), key=lambda q: q.length)
            if l.length < 92 or rnd.random() > (0.62 if central else 0.3):
                continue
            a, b = np.array(l.coords[0]), np.array(l.coords[-1])
            if central:                                                    # (its nose near the buffers at the south end)
                if a[1] > b[1]:
                    l = l.reverse()
                s = l.length - 9 - rnd.random() * 6
            else:
                s = l.length - 8 - rnd.random() * (l.length - 84)
            if any(t.distance(shapely.ops.substring(l, s - 75, s)) < 3.4 for t in taken):
                continue
            own, places, q = [], [], s
            for kind, half, back in ((0, END, 0), (1, MID, 0), (1, MID, 0), (0, END, 1)):
                places.append((q - half, kind, half, back))
                q -= 2 * half + 0.15
            for mid, kind, half, back in places:
                p0, p1 = l.interpolate(mid - half * 0.7), l.interpolate(mid + half * 0.7)
                x, z = (p0.x + p1.x) / 2, (p0.y + p1.y) / 2
                y = [None if j is None else N.level(j, N.K[j][2].project(q)) for q in (p0, p1) for j in (min((N.rail[j] for j in N.tree.query(q, predicate='dwithin', distance=1.5)), key=lambda j: N.K[j][2].distance(q), default=None),)]
                if None in y:
                    own = []
                    break
                rise = (y[1] - y[0]) / (1.4 * half) * (-1 if back else 1)
                if abs(rise) > 0.03:
                    own = []
                    break
                own.append([round(x * 10), round(z * 10), round(sum(y) / 2 * 100) + 17, round((math.atan2(p1.y - p0.y, p1.x - p0.x) + math.pi * back) * 1000), kind, round(rise * 1000)])
            if len(own) == 4:
                cars += own
                taken.append(shapely.ops.substring(l, s - 75, s))
    return cars


HAND = [(-231.5, 9829.2, -1), (-257.0, 9832.8, 1)]                     # (always a tram here, its nose to the west (-1) or the east: the two sides of the Central Station's stop)


def trams(N, O, rnd):
    """At stops whose track no car drives on (its middle further from every street's line than half that street's lanes): one stop in two."""
    cars = []
    for p, t in O['w']:
        if t.get('highway') in CARS and not t.get('tunnel') and len(p) > 1:
            try:
                lanes = float(t.get('lanes') or 0)
            except ValueError:
                lanes = 0
            cars.append(LineString(np.asarray(p, float)[:, :2]).buffer((lanes or (1 if t.get('oneway') == 'yes' else 2)) * 1.6 + 1.4, cap_style='flat'))
    cars = shapely.STRtree(cars)
    L = [(i, q) for i, q in enumerate(N.K) if q[0] >= 4]
    tree = shapely.STRtree([q[2] for _, q in L])
    out, taken, free = [], [], 0
    for x, z, nose in HAND:
        kind, _, h, _, _ = min(L, key=lambda q: q[1][2].distance(Point(x, z)))[1]
        q = h.project(Point(x, z))
        E = np.linspace(-13.5, 13.5, 10)
        g = [h.interpolate(q + e) for e in (-13.5, 0, 13.5)]
        y = N.y([(e.x, e.y) for e in (h.interpolate(q + e) for e in E)])
        i, j = np.triu_indices(10, 1)
        k = float(np.median((y[j] - y[i]) / (E[j] - E[i])))                            # (a hole of the terrain model under one end tips no tram)
        a, back = math.atan2(g[2].y - g[0].y, g[2].x - g[0].x), (g[2].x - g[0].x) * nose < 0
        out.append([round(g[1].x * 10), round(g[1].y * 10), round(float(np.median(y - k * E)) * 100) + 2, round(a * 1000) + (3142 if back else 0), 2, round(k * (-1000 if back else 1000))])
        taken.append(LineString(g))
    for x, z, t in O['n']:
        if t.get('railway') != 'tram_stop':
            continue
        p = Point(x, z)
        j = min(tree.query(p, predicate='dwithin', distance=3), key=lambda j: L[j][1][2].distance(p), default=None)
        if j is None:
            continue
        i, (kind, _, h, up, B) = L[j]
        s = h.project(p)
        for d in (0, -6, 6, -12, 12):
            q = s + d
            if q - 14.5 < 0 or q + 14.5 > h.length or any(a < q + 15 and b > q - 15 for a, b, *_ in B) or up:
                continue
            at = [h.interpolate(q + e) for e in np.arange(-13.5, 13.6, 1.5)]
            u = way(h, q)
            if abs(u @ way(h, q - 13)) < 0.9995 or abs(u @ way(h, q + 13)) < 0.9995:
                continue
            g = LineString([at[0], at[-1]])
            if len(cars.query(g, predicate='intersects')):
                continue
            free += 1
            if rnd.random() > 0.5 or any(w.distance(g) < 3.2 for w in taken):
                break
            y = [float(v) for v in N.y([(at[0].x, at[0].y), (at[9].x, at[9].y), (at[-1].x, at[-1].y)])]
            if max(y) - min(y) > 1.1:
                break
            m, back = h.interpolate(q), rnd.random() < 0.5
            out.append([round(m.x * 10), round(m.y * 10), round(sum(y) / 3 * 100) + (17 if kind == 8 else 2), round(math.atan2(at[-1].y - at[0].y, at[-1].x - at[0].x) * 1000) + (3142 if back else 0), 2, round((y[2] - y[0]) / 27 * (-1000 if back else 1000))])
            taken.append(g)
            break
    print(free, 'stops whose track is the trams\' own,', len(out), 'trams')
    return out


def buffers(N):
    """The ends of the railway's sidings: where a line ends and no other begins."""
    ends, out = {}, []
    for i in N.rail:
        k, _, h, up, B = N.K[i]
        if k == 3 or up:
            continue
        for e, s in ((0, 0.0), (-1, h.length)):
            ends.setdefault(tuple(np.round(h.coords[e], 0)), []).append((i, s))
    lands = shapely.prepared.prep(unary_union([C.box(*s) for s in C.squares()]).buffer(-6))
    for p, l in ends.items():
        if len(l) != 1:
            continue
        i, s = l[0]
        h = N.K[i][2]
        q = h.interpolate(s)
        if h.length < 12 or UNDER.contains(q) or not lands.contains(q) or any(a - 1 < s < b + 1 for a, b, *_ in N.K[i][4]):
            continue
        if any(N.K[N.rail[j]][2].distance(q) < 1.2 and N.rail[j] != i for j in N.tree.query(q, predicate='dwithin', distance=1.2)):
            continue
        # (a line that goes on into a tunnel or under a house ends there too: buffers only for the sidings, and at the Central Station)
        if N.K[i][0] != YARD and not CENTRAL.buffer(5).contains(q):
            continue
        u = way(h, s) * (-1 if s == 0 else 1)
        at = h.interpolate(1.2 if s == 0 else h.length - 1.2)
        out.append([round(at.x * 10), round(at.y * 10), round(N.level(i, h.project(at)) * 100) + 17, round(math.atan2(u[1], u[0]) * 1000)])
    return out


def main():
    rnd = random.Random(1862)
    O, N = osm.read(), Net()
    P = [q for q in (platform(N, g) for g in outlines(N, O)) if q]
    o = [t for q in P for t in things(q, rnd)]
    w = stock(N, P, rnd)
    n = len(w) // 4
    w += trams(N, O, rnd)
    e = buffers(N)
    out = dict(p=[[*q['o'], q['v'], q['a'], q['b'], q['e'], q['l']] for q in P], w=w, e=e, o=o)
    f = os.path.join(C.OUT, 'platforms.json')
    json.dump(out, open(f, 'w'), separators=(',', ':'))
    print(len(P), 'platforms,', sum(len(q['a']) + len(q['b']) for q in P) // 3, 'triangles,', len(o), 'things on them,', n, 'trains,', len(e), 'buffers,', os.path.getsize(f) // 1024, 'KB')
    pickle.dump(P and [{k: v for k, v in q.items() if k != 'f'} for q in P], open(os.path.join(C.SRC, 'work', 'platforms.pkl'), 'wb'))


if __name__ == '__main__':
    main()
