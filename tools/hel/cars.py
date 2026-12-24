"""The cars that stand in Helsinki's kerbside bays: where OpenStreetMap has the bays themselves drawn (c OpenStreetMap contributors, ODbL).

    HEL_SRC=/tmp/hel python3 tools/hel/cars.py

Into src/world/hel/streetcars.json: [x, z, degrees] ..., the way a car stands (0 north, clockwise). A long bay is cut in places a car long or, where cars stand
side by side, a car wide; about six in ten are taken. The nearest to the city's centre first, MOST of them in all: src/world/parked.js goes over the whole list
some times a second. None on or beside the Thunder circuit, the kart track, nor where a place has its own cars (src/world/hel/meets.js).
"""
import json
import math
import os
import pickle
import random

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box

import osm

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
MOST, CENTRE, FILL = 900, (60.0, 9800.0), 0.6
KART = box(-450, -8800, 550, -8000)
OWN = [Point(565, 10150).buffer(45), Point(5790, -3040).buffer(120), Point(3420, -5415).buffer(45), Point(3240, -3215).buffer(50), Point(375, 9950).buffer(70)]


def lap():
    P = json.load(open(os.path.join(ROOT, 'src', 'race', 'thunder.json')))['pts']
    return LineString([*P, P[0]]).buffer(26)


def bays(P, rnd):
    """The cars of one bay: [(x, z, degrees)...]"""
    q = Polygon(P)
    if len(P) < 4 or not q.is_valid or q.area < 8: return []
    r = q.minimum_rotated_rectangle
    if q.area < 0.72 * r.area: return []
    c = np.array(r.exterior.coords)[:4]; a, b = c[1] - c[0], c[2] - c[1]
    if np.hypot(*a) < np.hypot(*b): c = np.roll(c, -1, 0); a, b = c[1] - c[0], c[2] - c[1]
    L, W = np.hypot(*a), np.hypot(*b); a, b = a / L, b / W
    if W < 3.5: n, along = int(L / 6.3), True                              # (one behind the other)
    elif W < 7.0: n, along = int(L / 2.75), False                          # (side by side)
    else: return []
    if L < 4: return []
    if n == 0: n = 1
    out = []
    for i in range(n):
        if rnd.random() > FILL: continue
        m = c[0] + a * (L * (i + 0.5) / n) + b * W / 2; d = a if along else b
        if rnd.random() < 0.5: d = -d
        out.append((m[0] + a[0] * rnd.uniform(-0.15, 0.15), m[1] + a[1] * rnd.uniform(-0.15, 0.15), (math.degrees(math.atan2(d[0], -d[1])) + rnd.uniform(-1.6, 1.6)) % 360))
    return out


def main():
    course, rnd, B = lap(), random.Random(7), []
    with open(osm.FILE, 'rb') as fh: ways = pickle.load(fh)['w']
    for P, t in ways:
        if t.get('amenity') == 'parking_space' or t.get('amenity') == 'parking' and t.get('parking') in ('street_side', 'lane'):
            m = P.mean(0); B.append((math.hypot(m[0] - CENTRE[0], m[1] - CENTRE[1]), P))
    out, taken = [], []
    for _, P in sorted(B, key=lambda b: b[0]):
        q = Polygon(P) if len(P) > 3 else None
        if q is None or course.intersects(q) or KART.intersects(q) or any(o.intersects(q) for o in OWN): continue
        for x, z, d in bays(P, rnd):
            if any(abs(x - u) < 2.3 and abs(z - v) < 2.3 for u, v in taken[-60:]): continue
            taken.append((x, z)); out.append([round(float(x), 1), round(float(z), 1), round(float(d))])
        if len(out) >= MOST: break
    with open(os.path.join(ROOT, 'src', 'world', 'hel', 'streetcars.json'), 'w') as fh: json.dump(out, fh, separators=(',', ':'))
    print(len(out), 'cars, the farthest', round(max(math.hypot(x - CENTRE[0], z - CENTRE[1]) for x, z, _ in out)), 'm out')


main()
