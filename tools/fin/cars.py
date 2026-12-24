"""The cars that stand about Hämeenlinna (Martin, 24 Dec 2026: "Add some performance and local legend cars parking here and there"): a few in each public car park and
kerbside bay of the town, along the edges OpenStreetMap draws them with (c OpenStreetMap contributors, ODbL).

    HML_OSM=/tmp/osm/hml.pkl python3 tools/fin/cars.py        (the file: tools/hel/osm.py's, of Häme's extract and this map's frame; needs shapely)

Into src/world/hml/streetcars.json: [x, z, degrees] ..., the way a car stands (0 north, clockwise), the nearest to the square first. None on or by the circuit and its
car parks ("remove parking cars on straight"), in a yard marked private, against a house, a tree, a lamp or a bush, in an aisle or a street, nor in a place that has
its own (src/world/hml/plan.json, meets.json: run it again after a new recipe). Which car each is: src/world/parked.js."""
import json
import math
import os
import pickle
import random
import struct
import gzip
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'tln', 'blender'))
import mapdata as M                                               # noqa: E402

HML = os.path.join(ROOT, 'public', 'data', 'hml'); W = os.path.join(ROOT, 'src', 'world', 'hml'); M.SEC = os.path.join(HML, 'sec')
MOST, A_PARK, CENTRE, FILL = 190, 4, (2520.0, 900.0), 0.4
CIRCUIT = box(-700, -200, 1150, 1450)                              # (Ahvenisto with its woods and car parks)


def trees(sx, sz):
    b = open(f'{M.SEC}/{sx}_{sz}.kvs', 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    h = struct.unpack('<8I', b[:32]); nv, nt, nb = h[4:7]; hn, sn, dn = (321, 640, 1281) if len(b) > 32 + 321 * 321 * 2 + 640 * 640 + 1281 * 1281 else (161, 320, 641)
    o = 32 + hn * hn * 2 + sn * sn + dn * dn + nv * 15; o += (4 - o % 4) % 4 if len(b) - o - nt * 24 - nb * 6 - h[7] * 6 > 0 else 0
    return np.frombuffer(b, np.float32, nt * 6, o).reshape(-1, 6)[:, [0, 2]]


def body(x, z, deg, l=4.6, w=1.85):
    a = math.radians(deg); f, s = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    return Polygon([(x + f[0] * l / 2 * i + s[0] * w / 2 * j, z + f[1] * l / 2 * i + s[1] * w / 2 * j) for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))])


def things():
    """What a car may not stand in: [shapes] with the room each wants already round it."""
    out = []
    for f in os.listdir(M.SEC):
        if not f.endswith('.kvs'): continue
        sx, sz = map(int, f[:-4].split('_')); q = M.square(sx, sz); X = q['X']; k = (q['K'] != 1) & (abs(q['N'][:, 1]) < 0.3)
        for t in X[k]:
            t = t[np.argsort(t[:, 1])]; e = (t[0], t[1]) if abs(t[0][1] - t[1][1]) < abs(t[1][1] - t[2][1]) else (t[1], t[2])
            if abs(e[0][0] - e[1][0]) + abs(e[0][2] - e[1][2]) > 0.05: out.append(LineString([(e[0][0], e[0][2]), (e[1][0], e[1][2])]).buffer(0.5))
        for x, z in trees(sx, sz): out.append(Point(x, z).buffer(0.7))
    d = json.load(open(os.path.join(HML, 'props.json')))
    for v in d['sectors'].values(): out += [Point(v[i + 1], v[i + 2]).buffer(0.4) for i in range(0, len(v), d['stride'])]
    for p in json.load(open(os.path.join(W, 'plan.json'))).values():
        out += [LineString([w[:2], w[2:4]]).buffer(3) for w in p.get('walls', []) if w[:2] != w[2:4]] + [Point(b[0], b[1]).buffer(b[2] + 3) for b in p.get('posts', [])] + [Point(b[0], b[1]).buffer(math.hypot(b[3], b[4]) + 3) for b in p.get('boxes', [])]
    for cars in json.load(open(os.path.join(W, "meets.json"))).values(): out += [Point(c[0], c[1]).buffer(30) for c in cars]
    return out


def places(P, t, rnd):
    """Where cars could stand in one car park: [(x, z, degrees)...] in a shuffled order."""
    q = Polygon(P)
    if not q.is_valid or q.area < 40: return []
    kerb = t.get('parking') in ('street_side', 'lane') or t.get('amenity') == 'parking_space'; r = q.minimum_rotated_rectangle; c = np.array(r.exterior.coords)[:4]; a, b = c[1] - c[0], c[2] - c[1]
    wide = min(np.hypot(*a), np.hypot(*b)); out = []
    if wide < 3.6:                                                  # (one behind the other)
        if np.hypot(*a) < np.hypot(*b): c = np.roll(c, -1, 0); a, b = c[1] - c[0], c[2] - c[1]
        L = np.hypot(*a); n = int(L / 6.3); d = math.degrees(math.atan2(a[0], -a[1]))
        for i in range(n): m = c[0] + a * (i + 0.5) / n + b / 2; out.append((*m, d + 180 * (rnd.random() < 0.2)))
    else:                                                           # side by side along each edge, noses to it or away
        ring = np.array(q.exterior.coords); s = 1 if q.exterior.is_ccw else -1
        for u, v in zip(ring, ring[1:]):
            e = v - u; L = np.hypot(*e)
            if L < 6: continue
            e = e / L; inn = np.array([-e[1], e[0]]) * s; n = int((L - 1.0) / 2.6); d = math.degrees(math.atan2(-inn[0], inn[1]))
            for i in range(n):
                m = u + e * (0.5 + 2.6 * (i + 0.5)) + inn * (2.6 + rnd.uniform(-0.15, 0.2)); out.append((*m, d + 180 * (rnd.random() < 0.35)))
        q = q.buffer(0.2); out = [p for p in out if q.contains(body(*p, 4.4, 1.8))]
    out = [(x, z, (d + rnd.uniform(-1.8, 1.8)) % 360) for x, z, d in out if rnd.random() < (0.75 if kerb else FILL)]; rnd.shuffle(out); return out


def main():
    rnd = random.Random(11)
    with open(os.environ['HML_OSM'], 'rb') as fh: ways = pickle.load(fh)['w']
    T = things(); tree = STRtree(T); roads = [LineString(P).buffer(2.4 if t.get('service') == 'parking_aisle' else 2.6 if t['highway'] == 'service' else 4.2) for P, t in ways
                                              if t.get('highway') and t['highway'] not in ('footway', 'path', 'cycleway', 'steps', 'pedestrian', 'track', 'proposed', 'construction') and len(P) > 1]; rt = STRtree(roads)
    parks = [(P, t) for P, t in ways if len(P) > 3 and t.get('amenity') in ('parking', 'parking_space') and t.get('parking', 'surface') in ('surface', 'street_side', 'lane') and t.get('access', 'yes') in ('yes', 'customers', 'permissive', 'permit') and t.get('building') is None]
    far = lambda P: math.hypot(np.mean([p[0] for p in P]) - CENTRE[0], np.mean([p[1] for p in P]) - CENTRE[1]); out, stood = [], []
    for P, t in sorted(parks, key=lambda p: far(p[0])):
        q = Polygon(P)
        if not q.is_valid or CIRCUIT.intersects(q) or q.bounds[2] > 5545: continue
        n = 0
        for x, z, d in places(P, t, rnd):
            b = body(x, z, d)
            if n >= A_PARK or any(math.hypot(x - u, z - v) < 5.2 and b.buffer(0.35).intersects(body(u, v, e)) for u, v, e in stood[-60:]) or any(T[i].intersects(b) for i in tree.query(b)): continue
            if t.get('parking') not in ('street_side', 'lane') and t.get('amenity') != 'parking_space' and any(roads[i].intersects(b) for i in rt.query(b)): continue
            stood.append((x, z, d)); out.append([round(float(x), 1), round(float(z), 1), round(float(d)) % 360]); n += 1
        if len(out) >= MOST: break
    with open(os.path.join(W, 'streetcars.json'), 'w') as fh: json.dump(out, fh, separators=(',', ':'))
    print(len(out), 'cars, the farthest', round(max(math.hypot(x - CENTRE[0], z - CENTRE[1]) for x, z, _ in out)), 'm from the square')


main()
