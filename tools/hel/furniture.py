"""Helsinki's street furniture and the paint across its streets, from OpenStreetMap (c OpenStreetMap contributors, ODbL): a list a map square.

    python3 tools/hel/furniture.py [sx_sz ...]        (JOBS=3: 4 minutes for all; after bake.py, cover.py and osm.py)

Into bm/<square>.json, whose other lists stay as they are:
  lamps   [kind, x, z, yaw, extra] ...  the game's props (src/world/props.js), metres and compass degrees: street lamps by what they light, traffic
          lights at the crossings that have them, signs, benches, bins, bicycle stands, cabinets, bollards, flagpoles and poles for wires
  marks   [x1, z1, x2, z2, w] ...       bars painted on the road, in centimetres from the square's corner: zebras (bars of half a metre, 3 m long, half
          a metre between) from kerb to kerb, and the stop lines before the ones with lights (src/world/roads.js)
and into busstops.json the city's bus stops with a shelter (src/world/busstops.js).

A point in OpenStreetMap is good to a metre or so, and one for a crossing or a sign often lies on the road itself: each thing is set on the nearest
ground where it can stand (off the carriageway by 0.5 m, clear of the houses) and turned to its street. Nothing of it in the Thunder circuit's ground or
the kart track's (keep.json, their own threads'), nor on a bridge.
"""
import json
import math
import os
import pickle
import sys
from multiprocessing import get_context

import numpy as np
import rasterio.features
import shapely
from affine import Affine
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402

LIGHT, POLE, BENCH, BIN, RACK, BOX, BOLLARD, SIGN0, PARK, ROADLAMP, TLIGHT_L, TLIGHT_R, WOODLAMP, FLAG, MAST = 0, 1, 3, 4, 5, 6, 8, 10, 41, 43, 58, 59, 60, 64, 65
# the sign faces' columns (props.js signAtlas) by Finland's sign numbers
FACE = {'231': 5, '232': 9, '211': 6, '311': 1, '312': 1, '331': 2, '371': 18, '372': 19, '417': 13, '418': 22, '423': 21, '422': 21, '511': 7, '521': 11, '531': 20, '152': 4, '151': 17,
        'E1': 7, 'B5': 5, 'B6': 9, 'B1': 6, 'C17': 2, 'C1': 1, 'C2': 1, 'C37': 18, 'C38': 19, 'E2': 11, 'E6': 20, 'D7': 21, 'D6': 21, 'D5': 21, 'D3.1': 13, 'D3.3': 22, 'A15': 4, 'A17': 17}
CARS = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service', 'busway')
BIG = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')
FEET = ('footway', 'cycleway', 'path', 'pedestrian', 'steps', 'track')
KART = (-450.0, -8800.0, 550.0, -8000.0)
R, PAD = 0.5, 16.0                      # the raster's step, and how far past a square it reaches
N = int((C.S + 2 * PAD) / R)
BAR, LONG = 0.5, 3.0
SHELTER = (1.55, (4.6, 3.6))            # a bus shelter's depth and lengths (busstops.js)
hw = lambda t: (t.get('highway') or '').replace('_link', '')
bearing = lambda dx, dz: round(math.degrees(math.atan2(dx, -dz))) % 360


def drawn(sq, key, x0, z0, res, n):
    """The carriageways of a square and those round it, from their outlines."""
    out = np.zeros((n, n), bool)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            f = f'{C.OUT}/bm/{sq[0] + i}_{sq[1] + j}.json'
            if (i, j) != (0, 0) and not os.path.exists(f):
                continue
            c = C.G0 + (sq[0] + i) * C.S, C.G0 + (sq[1] + j) * C.S
            rings = [shapely.Polygon(np.reshape(r, (-1, 2)) / 10 + c) for r in json.load(open(f)).get(key) or []]
            rings = [r for r in rings if r.bounds[2] > x0 and r.bounds[0] < x0 + n * res and r.bounds[3] > z0 and r.bounds[1] < z0 + n * res]
            if not rings:
                continue
            # (a ring inside a ring is a hole: an odd number of them is road; the overlap with the next square's is cut at the border)
            m = rasterio.features.rasterize([(r, 1) for r in rings], out_shape=(n, n), transform=Affine(res, 0, x0, 0, res, z0), dtype='uint8', merge_alg=rasterio.enums.MergeAlg.add) % 2
            a, b = [int(round((c[k] - (x0, z0)[k]) / res)) for k in (0, 1)]
            s = int(C.S / res)
            y_, x_ = slice(max(b, 0), max(b + s, 0)), slice(max(a, 0), max(a + s, 0))
            out[y_, x_] |= m[y_, x_] > 0
    return out


class City:
    def __init__(self):
        O = osm.read()
        self.n = O['n']
        ways = [(p, t) for p, t in O['w'] if t.get('highway') and len(p) > 1 and t.get('area') != 'yes']
        ways = [(p, t) for p, t in ways if hw(t) in CARS or hw(t) in FEET]
        self.ways = ways
        at = np.cumsum([0] + [len(p) for p, _ in ways])
        self.pt = np.concatenate([p for p, _ in ways])
        self.of = np.repeat(np.arange(len(ways)), np.diff(at))
        self.ix = np.arange(len(self.pt)) - at[self.of]
        self.tree = cKDTree(self.pt)
        # where people walk and where cars go, a point every 3 m or so
        st = lambda f: np.concatenate([shapely.get_coordinates(shapely.segmentize(shapely.LineString(p), 3.0)) for p, t in ways if f(t)])
        self.feet = cKDTree(st(lambda t: hw(t) in FEET))
        self.big = cKDTree(st(lambda t: hw(t) in BIG))
        self.cars = cKDTree(st(lambda t: hw(t) in CARS))
        decks = pickle.load(open(os.path.join(C.SRC, 'work', 'net.pkl'), 'rb'))['decks']
        self.decks = shapely.STRtree([shapely.LineString(np.asarray(d['pts'])[:, :2]).buffer(float(np.max(d['hw'])) + 0.6, cap_style='flat') for d in decks])
        houses = pickle.load(open(os.path.join(C.SRC, 'work', 'houses.pkl'), 'rb'))
        self.houses = shapely.STRtree([h['g'] for h in houses])
        keep = json.load(open(os.path.join(C.HERE, 'keep.json')))
        self.keep = shapely.union_all([shapely.Polygon(k['ring'], k.get('holes') or []) for k in keep] + [shapely.box(*KART)])
        shapely.prepare(self.keep)
        self.by = {}
        for i, (x, z, t) in enumerate(self.n):
            self.by.setdefault((int((x - C.G0) // C.S), int((z - C.G0) // C.S)), []).append(i)

    def through(self, x, z, want):
        """The ways of some kinds that go through a point, with the vertex it is."""
        return [(self.ways[self.of[k]], int(self.ix[k])) for k in self.tree.query_ball_point([x, z], 0.03) if hw(self.ways[self.of[k]][1]) in want]


def tangent(p, k):
    a, b = p[max(k - 1, 0)], p[min(k + 1, len(p) - 1)]
    d = b - a
    return d / (np.hypot(*d) or 1.0)


def square(sq):
    W = CITY
    x0, z0 = C.G0 + sq[0] * C.S - PAD, C.G0 + sq[1] * C.S - PAD
    here = [W.n[i] for i in W.by.get(sq, [])]
    D = drawn(sq, 'drive', x0, z0, R, N)
    box = shapely.box(x0, z0, x0 + N * R, z0 + N * R)
    T = Affine(R, 0, x0, 0, R, z0)
    ras = lambda g: rasterio.features.rasterize([(q, 1) for q in g], out_shape=(N, N), transform=T, dtype='uint8') > 0 if len(g) else np.zeros((N, N), bool)
    H = ras(W.houses.geometries[W.houses.query(box)])
    X = ras(W.decks.geometries[W.decks.query(box)]) | ras([W.keep] if W.keep.intersects(box) else [])
    far, road = distance_transform_edt(~D, return_indices=True) if D.any() else (np.full((N, N), 1e4), None)
    free = (far * R >= 0.55) & ~X & (distance_transform_edt(~H) * R >= 0.45 if H.any() else True)
    away, spot = distance_transform_edt(~free, return_indices=True) if free.any() else (np.full((N, N), 1e4), None)
    cell = lambda x, z: (min(max(int((z - z0) / R), 0), N - 1), min(max(int((x - x0) / R), 0), N - 1))
    mid = lambda c: (x0 + (c[1] + 0.5) * R, z0 + (c[0] + 0.5) * R)
    out, taken = [], {}

    def stand(x, z, most=4.0):
        """The nearest ground a thing can stand on, or nothing."""
        c = cell(x, z)
        if away[c] == 0:
            return x, z
        if away[c] * R > most:
            return None
        return mid((spot[0][c], spot[1][c]))

    def to_road(x, z, most=14.0):
        """The way from a place to the nearest carriageway, as a unit vector, and how far it is."""
        c = cell(x, z)
        if road is None or far[c] * R > most:
            return None
        q = mid((road[0][c], road[1][c]))
        d = q[0] - x, q[1] - z
        m = math.hypot(*d)
        return (d[0] / m, d[1] / m, m) if m > 0.05 else None

    def lay(kind, x, z, yaw, gap, extra=0, inside=True):
        if inside and not (x0 + PAD <= x < x0 + PAD + C.S and z0 + PAD <= z < z0 + PAD + C.S):
            return False
        g = int(x // 4), int(z // 4)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for q in taken.get((g[0] + a, g[1] + b), ()):
                    if math.hypot(q[0] - x, q[1] - z) < gap:
                        return False
        taken.setdefault(g, []).append((x, z))
        out.extend([kind, round(x, 1), round(z, 1), int(yaw) % 360, extra])
        return True

    # ---- the paint across the streets, and the lights that stand at it
    marks, S0 = [], np.array([x0 + PAD, z0 + PAD])

    def bar(a, b, w=BAR):
        marks.extend(int(round(v)) for v in (*(np.asarray(a) - S0) * 100, *(np.asarray(b) - S0) * 100, w * 100))

    def run(x, z, v, half):
        """The carriageway along v through a point: from and to, in metres; the point may be on a narrow island in it."""
        s = np.arange(-16, 16.01, 0.25)
        c = np.clip(((x + v[0] * s - x0) / R).astype(int), 0, N - 1), np.clip(((z + v[1] * s - z0) / R).astype(int), 0, N - 1)
        on = D[c[1], c[0]]
        e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        r = [(max(s[a], -half), min(s[b - 1], half)) for a, b in zip(e[::2], e[1::2]) if s[a] < 4 and s[b - 1] > -4]
        return [(a, b) for a, b in r if b - a > 1.9]

    def signal(x, z, u, v, runs, two):
        """The two posts of a crossing: each on the right hand of those who drive to it, facing them."""
        lo, hi = min(a for a, _ in runs), max(b for _, b in runs)
        right = np.array([-u[1], u[0]])
        s = 1 if v @ right > 0 else -1
        ends = {1: hi if s > 0 else lo, -1: lo if s > 0 else hi}              # (along v, by the side of who drives along u)
        for side, way, kind in ((1, 1, TLIGHT_R), (-1, -1 if two else 1, TLIGHT_R if two else TLIGHT_L)):
            e = ends[side]
            p = np.array([x, z]) + v * (e + math.copysign(0.7, e)) - u * way * (LONG / 2 + 0.7)
            q = stand(*p, 2.5)
            if q:
                lay(kind, *q, bearing(-u[0] * way, -u[1] * way), 3.0)

    for x, z, t in here:
        if t.get('highway') != 'crossing' or X[cell(x, z)]:
            continue
        w = W.through(x, z, CARS)
        if not w:
            continue
        (p, tags), k = max(w, key=lambda q: hw(q[0][1]) in BIG)
        u = tangent(p, k)
        foot = W.through(x, z, FEET)
        v = np.array([-u[1], u[0]])
        if foot:
            f = tangent(foot[0][0][0], foot[0][1])
            if abs(f @ v) > 0.6:
                v = f
        n = float(tags.get('lanes') or 0) if str(tags.get('lanes') or '').isdigit() else 0
        runs = run(x, z, v, max(n * 1.9 + 1.5, 7.5))
        if not runs:
            continue
        lit = t.get('crossing') == 'traffic_signals' or t.get('crossing:signals') == 'yes'
        two = tags.get('oneway') not in ('yes', '1', 'true', '-1')
        if tags.get('oneway') == '-1':
            u = -u
        seen = t.get('crossing:markings')
        if seen not in ('no', 'dots', 'surface') and (seen or lit or t.get('crossing') in ('uncontrolled', 'marked', 'zebra', 'uncontrolled;marked')):
            sin = abs(u[0] * v[1] - u[1] * v[0])
            for a, b in runs:
                m = int((b - a) * sin - 0.3)
                if m < 2:
                    continue
                for i in range(m):
                    c = np.array([x, z]) + v * ((a + b) / 2 + (i - (m - 1) / 2) / sin)
                    bar(c - u * LONG / 2, c + u * LONG / 2)
        if lit:
            right = np.array([-u[1], u[0]])
            g = 1 if v @ right > 0 else -1
            for a, b in runs:
                a, b = (a, b) if g > 0 else (-b, -a)                          # (now along the right hand of who drives along u)
                for way in ((1, -1) if two else (1,)):
                    c, d = (max(a, 0.15) if two and way > 0 else a, min(b, -0.15) if two and way < 0 else b)
                    if d - c > 1.6:
                        e = np.array([x, z]) - u * way * (LONG / 2 + 1.6)
                        bar(e + v * g * (c + 0.15), e + v * g * (d - 0.15), 0.4)
            signal(x, z, u, v, runs, two)

    # ---- signs: the ones on record, and at every road that gives way
    for x, z, t in here:
        h = t.get('highway')
        if h in ('give_way', 'stop'):
            for (p, tags), k in W.through(x, z, CARS)[:1]:
                u = tangent(p, k)
                d = t.get('direction') or t.get(f'traffic_signals:direction')
                on = d == 'forward' or d != 'backward' and (tags.get('oneway') == 'yes' or k >= len(p) / 2)        # (it stands before the crossing its road ends at)
                u = u if on else -u
                r = run(x, z, np.array([-u[1], u[0]]), 9.0)
                e = max((b for _, b in r), default=2.8)
                q = stand(x - u[1] * (e + 0.6), z + u[0] * (e + 0.6), 3.0)
                if q:
                    lay(SIGN0 + (9 if h == 'stop' else 5), *q, bearing(-u[0], -u[1]), 2.0)
        elif 'traffic_sign' in t:
            code = str(t['traffic_sign']).replace('FI:', '').split(';')[0].split(',')[0].split('[')[0].strip()
            if code in FACE:
                q = stand(x, z, 3.0)
                a = q and to_road(*q)
                if a:
                    lay(SIGN0 + FACE[code], *q, int(t['direction']) if str(t.get('direction', '')).isdigit() else bearing(a[1], -a[0]), 1.2)

    # ---- lamps, by what they light
    poles, wood = [], []
    for x, z, t in here:                                                   # (a steel one is a tram's or a hung lamp's mast, never the wooden pole of a street of houses)
        if t.get('man_made') == 'utility_pole' or t.get('power') == 'pole':
            poles.append((x, z)); wood.append(t.get('material', 'wood' if t.get('power') == 'pole' else 'steel') == 'wood')
    pk = cKDTree(poles) if poles else None
    hung = set()
    for x, z, t in here:
        if t.get('highway') != 'street_lamp' or t.get('support') in ('wire', 'wall', 'wall_mounted', 'ceiling') or t.get('lamp_mount') in ('suspended', 'wall', 'bollard'):
            continue
        q = stand(x, z)
        if not q:
            continue
        a = to_road(*q)
        if pk is not None:
            d, i = pk.query([x, z])
            if d < 2.5:
                hung.add(int(i))
                if a:
                    lay(WOODLAMP if wood[int(i)] else ROADLAMP, *q, bearing(a[0], a[1]), 3.0)
                continue
        if a and a[2] < 9 and W.cars.query(q)[0] < 16:
            lay(ROADLAMP if W.big.query(q)[0] < 13 else LIGHT, *q, bearing(a[0], a[1]), 3.0)
        else:
            d, i = W.feet.query(q)
            f = W.feet.data[i]
            lay(PARK, *q, bearing(f[0] - q[0], f[1] - q[1]) if 0.3 < d < 20 else 0, 3.0)
    for i, (x, z) in enumerate(poles):
        q = i not in hung and stand(x, z)
        if q:
            a = to_road(*q)
            lay(POLE if wood[i] else MAST, *q, bearing(a[0], a[1]) if a else 0, 3.0)

    # ---- what stands on the pavements and in the parks
    for x, z, t in here:
        am, mm = t.get('amenity'), t.get('man_made')
        kind = BENCH if am == 'bench' else BIN if am == 'waste_basket' else RACK if am == 'bicycle_parking' and t.get('bicycle_parking') in ('stands', 'rack', 'wave', 'safe_loops', 'arcadia', None) \
            else BOX if mm == 'street_cabinet' or t.get('power') in ('box', 'cable_distribution_cabinet') else BOLLARD if t.get('barrier') == 'bollard' else FLAG if mm == 'flagpole' else None
        if kind is None:
            continue
        if kind == BOLLARD:                                                # (one in the middle of a street is what closes it: where the map has it)
            if not X[cell(x, z)] and not H[cell(x, z)]:
                lay(kind, x, z, 0, 0.6)
            continue
        q = stand(x, z)
        if not q:
            continue
        a = to_road(*q)
        if kind == BENCH:
            d, i = W.feet.query(q)
            f = W.feet.data[i]
            yaw = int(t['direction']) if str(t.get('direction', '')).isdigit() else bearing(f[0] - q[0], f[1] - q[1]) if d > 0.4 else bearing(-a[0], -a[1]) if a else 0
            lay(kind, *q, yaw, 1.4)
        elif kind == RACK:
            n = min(max(int(t['capacity']) // 4, 1), 6) if str(t.get('capacity', '')).isdigit() else 2
            u = (-a[1], a[0]) if a else (1.0, 0.0)
            for i in range(n):
                e = (i - (n - 1) / 2) * 1.75
                p = q[0] + u[0] * e, q[1] + u[1] * e
                if away[cell(*p)] == 0:
                    lay(kind, *p, bearing(-u[1], u[0]), 1.5)
        else:
            lay(kind, *q, bearing(a[0], a[1]) if a else 0, 0.8)

    # ---- bus stops: a shelter beside the kerb, its back to the houses, where there is room for it
    stops = []
    for x, z, t in here:
        if t.get('highway') != 'bus_stop' or X[cell(x, z)]:
            continue
        a = to_road(x, z, 9.0)
        if not a:
            continue
        nx, nz = -a[0], -a[1]                                              # away from the road: to the right of the buses
        ux, uz = nz, -nx
        ex, ez = x + a[0] * a[2], z + a[1] * a[2]                          # the kerb
        room = None
        if t.get('shelter') == 'yes':
            for L in SHELTER[1]:
                for gap in (1.7, 2.2, 1.3, 2.8, 3.5):
                    for s in (0, 2, -2, 4, -4, 7, -7):
                        g = np.stack(np.meshgrid(np.linspace(-L / 2 - 0.3, L / 2 + 0.3, 13), np.linspace(gap - 0.25, gap + SHELTER[0] + 0.25, 6)), -1).reshape(-1, 2)
                        px, pz = ex + ux * (g[:, 0] + s) + nx * g[:, 1], ez + uz * (g[:, 0] + s) + nz * g[:, 1]
                        if all(away[cell(i, j)] == 0 for i, j in zip(px, pz)) and not near_any(taken, ex + ux * s + nx * (gap + 0.8), ez + uz * s + nz * (gap + 0.8), L / 2 + 0.4):
                            room = L, gap, s
                            break
                    if room:
                        break
                if room:
                    break
        if room:
            L, gap, s = room
            c = ex + ux * s + nx * (gap + SHELTER[0] / 2), ez + uz * s + nz * (gap + SHELTER[0] / 2)
            stops.append([round(c[0], 2), round(c[1], 2), round(math.atan2(-uz, ux), 4), L, gap, 1, 3.5, t.get('name') or '', [round(L / 2 + 1.6, 2), round(-gap - SHELTER[0] / 2 + 0.6, 2)], 0])
            taken.setdefault((int(c[0] // 4), int(c[1] // 4)), []).append(c)
        else:
            q = stand(ex + nx * 0.6, ez + nz * 0.6, 2.0)
            if q:
                lay(SIGN0 + 20, *q, bearing(-ux, -uz), 1.5)

    f = f'{C.OUT}/bm/{sq[0]}_{sq[1]}.json'
    bm = json.load(open(f))
    for k, v in (('lamps', out), ('marks', marks)):
        bm.pop(k, None)
        if v:
            bm[k] = v
    with open(f + '.new', 'w') as o:                                # (the squares beside it read this one meanwhile)
        json.dump(bm, o, separators=(',', ':'))
    os.replace(f + '.new', f)
    kinds = np.bincount(np.array(out[::5], int), minlength=66) if out else np.zeros(66, int)
    return sq, kinds, len(marks) // 5, stops


def near_any(taken, x, z, r):
    g = int(x // 4), int(z // 4)
    return any(math.hypot(q[0] - x, q[1] - z) < r for a in (-1, 0, 1) for b in (-1, 0, 1) for q in taken.get((g[0] + a, g[1] + b), ()))


CITY = None


def main():
    global CITY
    CITY = City()
    only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]]
    todo = only or C.squares()
    print(len(todo), 'squares,', len(CITY.n), 'points', flush=True)
    stops, kinds, marks, full = [], np.zeros(66, int), 0, []
    with get_context('fork').Pool(int(os.environ.get('JOBS', 3))) as pool:
        for q, k, m, s in pool.imap(square, todo, chunksize=4):
            stops += s
            kinds += k
            marks += m
            full.append((int(k.sum()), m, q))
    if not only:
        names = sorted({s[7] for s in stops})
        at = {n: i for i, n in enumerate(names)}
        json.dump({'names': names, 'stops': [[*s[:7], at[s[7]], *s[8:]] for s in stops]}, open(f'{C.OUT}/busstops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print({i: int(n) for i, n in enumerate(kinds) if n}, marks, 'bars;', len(stops), 'shelters; fullest', sorted(full, reverse=True)[:4])


if __name__ == '__main__':
    main()
