#!/usr/bin/env python3
"""Where Riga's embankment has its parapet and steps, and what floats on the river, the canal and in the yacht harbours (tools/riga/parts/rails.md).

    python3 -I tools/riga/river.py        (20 s; after bake.py, vectors.py and quays.py; writes src/world/riga/river.json)

Read off the air photo, the map (OpenStreetMap's piers and harbours) and street photographs: 11. novembra krastmala's parapet from the bridge of cables to the
railway bridge, its three flights of steps, the two river boats at them, the canal's launches at their landings, the ship at the ferry terminal, the floating
houses on the AB dam, yachts at the piers (each at a berth picked by its place, some of them empty). The models are tools/riga/blender/river.py's.

river.json: `k` a list a kind: x, z (dm), y (cm), its way (mrad), how much longer than the model (thousandths, along its u); `plan` what a car meets, as
src/world/placeplan.js reads it; `sink`: outlines the map's ground is laid at y in, since steps go down there ([y, x, z, x, z ...]).
"""
import json
import math
import os
import pickle
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402
import quays as K  # noqa: E402
import vectors as V  # noqa: E402

Q, SEA = K.Q, K.Q.SEA
BAY, SPAN, DEEP, WIDE = 4.85, 87.2, 5.4, 18.4
OUT = os.path.join(C.ROOT, 'src', 'world', 'riga', 'river.json')
SHORE = shapely.LineString([(-8, -30), (4, 40), (27, 100), (53, 160), (112, 280), (184, 400), (262, 520), (312, 580), (365, 640), (430, 700), (500, 755), (560, 805), (655, 893)])
# (the corners of the steps at the water's edge, going downstream to up: the air photo)
STEPS = [((73.0, 205.3), (81.2, 221.4)), ((264.3, 522.4), (275.2, 537.2)), ((397.6, 671.0), (411.8, 684.6))]
_out = lambda a, b: tuple((p[0] - (b[1] - a[1]) / math.dist(a, b) * Q.AHEAD, p[1] + (b[0] - a[0]) / math.dist(a, b) * Q.AHEAD) for p in (a, b))
STEPS = [_out(a, b) for a, b in STEPS]                     # (as far out as the quays' walls)
ARCHES = (652.6, 916.4), (310.4, 1186.2)                 # the railway bridge's steel: from end to end of its five spans
OLDPIERS = (624, 895), (422, 1057)
# boats that lie along a quay: kind, about where, how wide it is, whether its bow looks upstream
MOORED = [('cruiser1', 178, 395, 6.6, 0), ('cruiser2', 248, 503, 6.2, 1), ('steamer', -48, -56, 6.8, 0), ('ferry', -262, -795, 27.6, 1), ('motorboat', 268, 531, 2.6, 0),
          ('canalboat', 797, -44, 2.5, 0), ('canalboat', 797, -32, 2.5, 0), ('canalboat', 797, -57, 2.5, 1), ('canalboat', 364, -514, 2.5, 0), ('canalboat', 1119, 376, 2.5, 1), ('canalboat', 905, 112, 2.5, 0)]
RND = np.random.default_rng(1201)


def put(k, kind, x, z, y, yaw, size=1.0):
    k.setdefault(kind, []).append([round(float(x) * 10), round(float(z) * 10), round(float(y) * 100), round(float(yaw) * 1000), *([round(size * 1000)] if abs(size - 1) > 0.002 else [])])


yaw_of = lambda dx, dz: math.atan2(-dz, dx)


def parapet(k, plan, quays):
    """The bays along the granite edge, a block of six metres on each side of a flight of steps."""
    near = SHORE.buffer(26, cap_style='flat')
    ends = [np.array(p) for s in STEPS for p in s]
    total = 0.0
    for pts, top, _ in quays:
        l = shapely.LineString(np.c_[pts, top])
        g = l.intersection(near)
        for s in getattr(g, 'geoms', [g]):
            if s.geom_type != 'LineString' or s.length < 8:
                continue
            c = shapely.get_coordinates(s, include_z=True)
            cum = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]
            at = lambda q: np.array([np.interp(q, cum, c[:, i]) for i in range(3)])
            a, b = 0.0, cum[-1]
            for e in (0, 1):
                p = at(a if e == 0 else b)
                if min(np.hypot(*(p[:2] - q)) for q in ends) < 7:
                    q0, q1 = (a + 0.4, a + 6.4) if e == 0 else (b - 6.4, b - 0.4)
                    lay(k, 'block', at(q0), at(q1), 6.0)
                    a, b = (q1, b) if e == 0 else (a, q0)
            n = max(1, round((b - a) / BAY))
            for i in range(n):
                lay(k, 'bay', at(a + (b - a) * i / n), at(a + (b - a) * (i + 1) / n), BAY)
            total += b - a
            m = max(1, round(cum[-1] / 16))
            for i in range(m):
                p, q = at(cum[-1] * i / m), at(cum[-1] * (i + 1) / m)
                d = (q[:2] - p[:2]) / np.hypot(*(q[:2] - p[:2]))
                w = np.array([d[1], -d[0]]) * 0.5                  # (inwards: the land is on the left of the way)
                plan['walls'].append([*[round(float(v), 2) for v in (*(q[:2] + w), *(p[:2] + w))], round(float(max(p[2], q[2])) + 1.05, 2)])
    print(round(total), 'm of parapet,', len(k['bay']), 'bays')


def lay(k, kind, p, q, long):
    d = q[:2] - p[:2]
    m = (p + q) / 2
    put(k, kind, m[0], m[1], m[2] + 0.02, yaw_of(*d), np.hypot(*d) / long)


def flights(k, plan, sink):
    for a, b in STEPS:
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.hypot(*(b - a))
        w = np.array([-d[1], d[0]])                               # (towards the water)
        m, h = (a + b) / 2, np.hypot(*(b - a)) / 2
        P = lambda u, v: m + d * u + w * v
        back = Q.sample(np.array([P(u, v) for u in np.linspace(-h, h, 7) for v in (-DEEP - 2.6, -DEEP - 3.6)]))
        if not np.isfinite(back).any():
            print('no ground yet at the steps by', a)
            continue
        Y = float(np.nanmedian(back))
        put(k, 'steps', *m, Y, yaw_of(*d), 2 * h / WIDE)
        poly = lambda *uv: [round(float(c), 2) for p in uv for c in P(*p)]
        i, o, r = h - 0.62, h + 2.2, 1.6 / (DEEP - 1.3)
        g = -r * w                                                 # (how the flight rises towards x and z)
        plan['slabs'] += [[[round(Y, 3), round(float(g[0]), 5), round(float(g[1]), 5), round(Y + 0.05, 3)], *poly((-i, -DEEP), (i, -DEEP), (i, -0.9), (-i, -0.9))],
                          [[round(Y - 1.6, 3), 0, 0], *poly((-i, -1.5), (i, -1.5), (i, 0.05), (-i, 0.05))],
                          [[round(Y + 0.05, 3), 0, 0], *poly((-o, -DEEP - 2.2), (o, -DEEP - 2.2), (o, -DEEP), (-o, -DEEP))],
                          *[[[round(Y + 0.05, 3), 0, 0], *poly((s * i, -DEEP), (s * o, -DEEP), (s * o, 0), (s * i, 0))] for s in (-1, 1)]]
        for s in (-1, 1):
            e = [round(float(c), 2) for q in ((s * (h - 0.31), -DEEP - 0.3), (s * (h - 0.31), 0.05)) for c in P(*q)]
            plan['walls'] += [[*e, round(Y + 1.12, 2), None, 0.31], [*e[2:], *e[:2], round(Y + 1.12, 2), None, 0.31]]
        sink += [[round(Y - 0.1, 2), *poly((-o, -DEEP - 2.2), (o, -DEEP - 2.2), (o, 0.5), (-o, 0.5))], [round(Y - 2.4, 2), *poly((-i, -DEEP + 0.2), (i, -DEEP + 0.2), (i, 0.5), (-i, 0.5))]]
        print('steps', m.round(1), 'the promenade at', round(Y, 2))


def moored(k, sea):
    edge = sea.boundary
    taken = []
    for kind, x, z, w, up in MOORED:
        s = edge.project(shapely.Point(x, z))
        p, q, r = (np.array(edge.interpolate(s + o).coords[0]) for o in (0, -4, 4))
        d = (r - q) / np.hypot(*(r - q))
        n = np.array([-d[1], d[0]])
        if not shapely.contains_xy(sea, *(p + n * 1.5)):
            n = -n
        c = p + n * (w / 2 + (0.35 if w < 3 else 1.0))
        d = d if (d[1] > 0) == (up == 0) else -d
        put(k, kind, *c, SEA, yaw_of(*d))
        taken.append(shapely.Point(*c).buffer(w))
        print(kind, c.round(1), 'way', round(math.degrees(yaw_of(*d))))
    return taken


def houses_afloat(k, W):
    for p, t, i in W:
        if i in (160198878, 160198879):
            r = shapely.minimum_rotated_rectangle(shapely.Polygon(p))
            c = np.asarray(r.exterior.coords)
            e = max((c[1] - c[0], c[2] - c[1]), key=lambda v: np.hypot(*v))
            put(k, 'barge', *np.asarray(r.centroid.coords[0]), SEA, yaw_of(*e), float(np.clip(np.hypot(*e) / 32, 0.6, 1.2)))


def harbours(k, W, sea, taken):
    """The floating piers of the yacht harbours, and boats at them."""
    ports = [shapely.make_valid(shapely.Polygon(p)) for p, t, _ in W if t.get('leisure') == 'marina' and len(p) > 3]
    zone = shapely.union_all(ports).buffer(25)
    shapely.prepare(sea); shapely.prepare(zone)
    lines = []
    for p, t, i in W:
        if t.get('man_made') != 'pier' or len(p) < 2:
            continue
        g = shapely.LineString(p)
        if not zone.intersects(g) or g.length < 14:
            continue
        if len(p) > 3 and np.hypot(*(np.asarray(p[0]) - p[-1])) < 0.1:                  # (drawn round as a shape: its middle line)
            r = np.asarray(shapely.minimum_rotated_rectangle(shapely.Polygon(p)).exterior.coords)
            a, b = r[1] - r[0], r[2] - r[1]
            if np.hypot(*a) < np.hypot(*b):
                r, a, b = np.roll(r[:4], -1, axis=0), b, -a
            if np.hypot(*b) > 6 or np.hypot(*a) < 14:
                continue
            g = shapely.LineString([r[0] + b / 2, r[1] + b / 2])
        lines += [g]
    boats, spots, n = [], shapely.union_all(taken) if taken else shapely.Polygon(), 0
    piers = shapely.union_all([g.buffer(1.4) for g in lines])
    for g in lines:
        q = np.asarray(shapely.simplify(g, 0.5).coords)
        for a, b in zip(q, q[1:]):
            L = np.hypot(*(b - a))
            if L < 10 or shapely.LineString([a, b]).intersection(sea).length < 0.7 * L:
                continue
            d = (b - a) / L
            m = max(1, round(L / 12))
            for i in range(m):
                c = a + d * L * (i + 0.5) / m
                put(k, 'pontoon', *c, SEA, yaw_of(*d), L / m / 12)
            v = np.array([-d[1], d[0]])
            for s in (-1, 1):
                for u in np.arange(4.0, L - 2.5, 4.3):
                    if RND.random() > 0.55:
                        continue
                    sail = RND.random() < 0.68
                    l = 9.8 if sail else 7.4
                    c = a + d * u + v * s * (1.3 + l / 2 + 0.6)
                    hull = shapely.LineString([c - v * l / 2, c + v * l / 2]).buffer(1.75, cap_style='flat')
                    if not sea.contains(hull) or hull.intersects(piers) or hull.intersects(spots) or any(hull.intersects(o) for o in boats[-60:]):
                        continue
                    boats.append(hull)
                    out = v * s if RND.random() < 0.7 else -v * s
                    put(k, 'yacht' if sail else 'motorboat', *c, SEA, yaw_of(*out), 0.9 + 0.25 * RND.random())
            n += 1
    print(n, 'piers in', len(ports), 'yacht harbours,', len(boats), 'boats at them')


def railway_bridge(k):
    a, b = (np.array(p) for p in ARCHES)
    d = (b - a) / 5
    y = 10.02
    way = yaw_of(*d)
    long = np.hypot(*d)
    for i in range(6):
        if i < 5:
            put(k, 'arch', *(a + d * (i + 0.5)), y, way, long / SPAN)
        put(k, 'pier', *(a + d * i), 0.0, way)
    for x, z in OLDPIERS:
        put(k, 'oldpier', x, z, 0.0, way)
    print('five arches of', round(float(long), 1), 'm')


# Vanšu tilts' pylon with its stays (its middle on the bridge's axis, the way to the Old Town), and the four granite candelabra of Akmens tilts (read off the
# air photo and the laser scan; the pavement's height there)
PYLON = (-382.3, 112.6, 0.943, -0.334)
NEEDLES = [(323.2, 597.4), (343.8, 620.2), (-38.0, 925.0), (-22.0, 952.0)]


ORANGE = (3757.9, 3774.1), (-74.7, 80.7)                    # Dienvidu tilts' pylons: the first, and how far on to the next (the air photo; 110 m)


def bridges_own(k, plan):
    x, z, a, b = PYLON
    put(k, 'vansu', x, z, 0.0, yaw_of(a, b))
    for s in (-1, 1):                                               # (its two feet stand beside the roadway: a car meets them there)
        P = lambda u, v: (x + a * u - b * v, z + b * u + a * v)
        o = [P(-2.2, s * 14.2 - 1.5), P(2.2, s * 14.2 - 1.5), P(2.2, s * 14.2 + 1.5), P(-2.2, s * 14.2 + 1.5)]
        for i in range(4):
            p, q = o[i], o[(i + 1) % 4]
            plan['walls'].append([*[round(float(c), 2) for c in (*p, *q)], 24.0, 9.0])
    decks = [d for d in V.bridges(pickle.load(open(C.work('net.pkl'), 'rb'))) if np.hypot(*np.subtract(d['pts'][0][:2], d['pts'][-1][:2])) > 400]
    for x, z in NEEDLES:
        near = min(((np.hypot(p[0] - x, p[1] - z), p[2]) for d in decks for p in d['pts']), default=(0, 5.5))
        put(k, 'candelabrum', x, z, near[1] + 0.1, 0.0)
        plan.setdefault('posts', []).append([x, z, 1.3, 16.0])
    (x, z), (dx, dz) = ORANGE
    for i in range(6):
        p = x + dx * i, z + dz * i
        near = min(((np.hypot(q[0] - p[0], q[1] - p[1]), q[2]) for d in decks for q in d['pts']))
        put(k, 'dienvidu', *p, near[1], yaw_of(dx, dz))
        plan['posts'].append([round(p[0], 1), round(p[1], 1), 1.5, round(near[1] + 13, 1)])


def main():
    W = osm.read()['w']
    quays, sea = Q.shore()
    k, plan, sink = {}, {'slabs': [], 'walls': []}, []
    parapet(k, plan, quays)
    flights(k, plan, sink)
    taken = moored(k, sea)
    houses_afloat(k, W)
    harbours(k, W, sea, taken)
    railway_bridge(k)
    bridges_own(k, plan)
    with open(OUT, 'w') as fh:
        line = lambda v: json.dumps(v, separators=(',', ':'))
        fh.write('{"k":{\n' + ',\n'.join(f'"{n}":{line(v)}' for n, v in sorted(k.items())) + f'\n}},\n"plan":{line(dict(river=plan))},\n"sink":{line(sink)}}}\n')
    print(os.path.getsize(OUT) // 1024, 'KB', {n: len(v) for n, v in k.items()})


if __name__ == '__main__':
    main()
