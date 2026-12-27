"""What stands in and along Riga's streets, and the paint across them, from OpenStreetMap (c OpenStreetMap contributors, ODbL) and by rule: a list a map square.

    python3 -I tools/riga/furniture.py [sx_sz ...]        (JOBS=2: some 6 minutes for all; after bake.py, osm.py, ends.py and rails.py; needs work/houses.pkl)

Into bm/<square>.json, whose other lists stay as they are:
  lamps   [kind, x, z, yaw, extra] ...  the game's props (src/world/props.js), metres and compass degrees
  marks   [x1, z1, x2, z2, w] ...       bars painted on the road, in centimetres from the square's corner: zebras, stop lines and the broken lines where one
          gives way, the lines between marked parking bays. White, all of them (Latvia); never a street's name on a road
and into busstops.json the stops with a shelter (src/world/busstops.js) and wires.json the wires from house to house that hold a street's lamps (drawn with the
trams' and trolleybuses', src/world/hel/rails.js). Made square by square and kept in RIGA_SRC/work/furniture, so a few squares may be made anew.

Somebody mapped 4,500 of the city's lamps, 5,600 crossings, 5,200 benches and the 525 signs of its living zones; the rest is laid by rule along the streets that are
lit, as street photographs of 2022 to 2026 show them (tools/riga/parts/streets.md): in the centre a lamp hangs on a wire between the houses, in the Old Town's lanes
an iron lantern is on the wall, where trams or trolleybuses run the lamps are on the poles that hold their wires (rails.json: rails.py runs before this), elsewhere
a galvanised mast stands behind the kerb. Everything is set on the nearest ground where it can stand (off the carriageway by 0.5 m, clear of the houses). Nothing of it on the race track's ground (track.json) nor on a bridge.
"""
import glob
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
import under  # noqa: E402

F = C.hel('furniture')                  # (Helsinki's: the raster of a square's carriageways, a street's way at a point)
drawn, tangent, hw, bearing, near_any = F.drawn, F.tangent, F.hw, F.bearing, F.near_any
LIGHT, SIGNAL, BENCH, BIN, RACK, BOX, BOLLARD, LANTERN, SIGN0 = 0, 2, 3, 4, 5, 6, 8, 9, 10
PARK, ROADLAMP, TLIGHT_L, TLIGHT_R, WOODLAMP, FLAG = 41, 43, 58, 59, 60, 64
POLELAMP, _, HUNG, WALLLAMP, ADPILLAR, POSTER, LOCKER, TERRACE, PLANTER, LOCKER_RED, LOCKER_YELLOW, FLEXPOST = range(66, 78)      # Riga's own (props.js)
KINDS = 80
# the sign faces' columns (props.js signAtlas; 14 a living zone, 15 and 16 are 70 and 90 km/h, 23 a one-way street in Riga)
S50, NOENTRY, YIELD, PRIORITY, ZEBRAS, STOP, S40, PARKS, S30, NOSTOP, NOPARK, BUS, LIVING, S70, S90, ONEWAY = 0, 2, 5, 6, 7, 9, 10, 11, 12, 18, 19, 20, 14, 15, 16, 23
SPEED = {'50': S50, '40': S40, '30': S30, '70': S70, '90': S90}
RANK = dict(motorway=6, trunk=5, primary=4, secondary=3, tertiary=2, unclassified=1, residential=1, living_street=0)
CARS = (*RANK, 'service', 'busway')
BIG = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')
FEET = ('footway', 'cycleway', 'path', 'pedestrian', 'steps', 'track')
R, PAD = 0.5, 16.0
N = int((C.S + 2 * PAD) / R)
BAR = 0.5
OLD = shapely.Polygon([(145, -15), (230, -25), (660, -20), (730, 140), (890, 300), (960, 420), (985, 590), (720, 785), (600, 750), (500, 700), (430, 590), (330, 490), (120, 180), (115, 80)])      # the Old Town (street.py)
CORE = shapely.Point(1300, -100).buffer(2300)               # the centre: houses wall to wall, the lamps on wires between them
CANAL = shapely.Polygon([(60, -480), (470, -520), (1130, -120), (1200, 420), (1010, 520), (880, 230), (700, -50), (150, -60)])      # the parks along the canal
PART = C.work('furniture', 'x')[:-2]
rnd = lambda x, z: abs(math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1
yes = lambda v: v in ('yes', '1', 'true')


class City:
    def __init__(self):
        O = osm.read()
        self.n = O['n']
        ways = [(p, t) for p, t, _ in O['w'] if t.get('highway') and len(p) > 1 and t.get('area') != 'yes' and (hw(t) in CARS or hw(t) in FEET)]
        ways = [(p[::-1], {**t, 'oneway': 'yes'}) if t.get('oneway') == '-1' else (p, t) for p, t in ways]
        self.ways = ways
        at = np.cumsum([0] + [len(p) for p, _ in ways])
        self.pt = np.concatenate([p for p, _ in ways])
        self.of = np.repeat(np.arange(len(ways)), np.diff(at))
        self.ix = np.arange(len(self.pt)) - at[self.of]
        self.tree = cKDTree(self.pt)
        st = lambda f: cKDTree(np.concatenate([shapely.get_coordinates(shapely.segmentize(shapely.LineString(p), 3.0)) for p, t in ways if f(t)]))
        self.feet, self.big, self.cars = st(lambda t: hw(t) in FEET), st(lambda t: hw(t) in BIG), st(lambda t: hw(t) in CARS)
        self.street = st(lambda t: hw(t) in RANK)
        U = under.Under()                                          # (the game's own bridges and dams, the railway's with them)
        self.decks = shapely.STRtree([d.g.buffer(0.6) for d in U.decks])
        houses = pickle.load(open(C.work('houses.pkl'), 'rb'))
        self.houses = shapely.STRtree([h['g'] for h in houses])
        self.tall = np.array([(h.get('n') or 1) >= 3 for h in houses])
        self.keep = shapely.Polygon(json.load(open(os.path.join(C.HERE, 'track.json')))).buffer(0)
        shapely.prepare(self.keep)
        self.halls = shapely.STRtree(halls())
        sq = lambda x, z: (int((x - C.G0) // C.S), int((z - C.G0) // C.S))
        self.by = {}
        for i, (x, z, t) in enumerate(self.n):
            self.by.setdefault(sq(x, z), []).append(i)
        self.lamp = cKDTree(np.array([(x, z) for x, z, t in self.n if t.get('highway') == 'street_lamp' and not aloft(t)] + [(1e7, 1e7)]))
        self.lights = cKDTree(np.array([(x, z) for x, z, t in self.n if t.get('highway') == 'traffic_signals' or t.get('crossing') == 'traffic_signals'] + [(1e7, 1e7)]))
        self.rule = cKDTree(np.array([(x, z) for x, z, t in self.n if t.get('highway') in ('give_way', 'stop')] + [(1e7, 1e7)]))
        self.zones = cKDTree(np.array([(x, z) for x, z, t in self.n if str(t.get('traffic_sign', '')).startswith(('LV:533', 'LLV:533', 'LVC:533'))] + [(1e7, 1e7)]))
        try:                                                       # the poles that hold the trams' and trolleybuses' wires (tools/riga/rails.py)
            p = [q for q in json.load(open(os.path.join(C.OUT, 'rails.json')))['p'] if q[3] < 2]
            poles, tops = [(q[0] / 10, q[1] / 10) for q in p], [q[2] / 100 for q in p]
        except OSError:
            poles, tops = [], []
        # (those that stand in a bridge's edge, with the way from there to the bridge's middle: a lamp on one shines on the bridge)
        self.aloft = {}
        for (x, z), y in zip(poles, tops):
            q = U.over(x, z)
            if q and q[0] - q[1] > 1.5 and abs(y - 7.3 - q[0]) < abs(y - 7.3 - q[1]):
                i = int(np.argmin(np.hypot(*(q[2].P - (x, z)).T)))
                a, b = q[2].P[max(i - 1, 0)], q[2].P[min(i + 1, len(q[2].P) - 1)]
                n = np.array([-(b - a)[1], (b - a)[0]]) / max(np.hypot(*(b - a)), 1e-9)
                self.aloft[(x, z)] = tuple(n if n @ (q[2].P[i] - (x, z)) > 0 else -n)
        self.pole = cKDTree(np.array(poles + [(1e7, 1e7)]))
        self.poles = {}
        for q in poles:
            self.poles.setdefault(sq(*q), []).append(q)
        self.areas(O)
        self.stations(sq)
        self.signs(sq)
        for k in ('bays', 'seats', 'posts', 'spots'):
            d = {}
            for q in getattr(self, k):
                d.setdefault(sq(q[0], q[1]), []).append(q)
            setattr(self, k, d)

    def areas(self, O):
        """What is mapped as an outline: marked bays, terraces, rows of bollards, street parking."""
        self.bays, self.seats, self.posts, self.spots = [], [], [], []
        for p, t, _ in O['w']:
            if t.get('amenity') == 'parking_space' and len(p) == 5:
                a = np.hypot(*np.diff(p, axis=0).T)
                k = 0 if a[0] + a[2] > a[1] + a[3] else 1
                if 3.8 < a[k] < 7.5 and 1.8 < a[1 - k] < 4.2:
                    for i in (k, k + 2):
                        m = (p[i] + p[i + 1]) / 2
                        self.bays.append((m[0], m[1], p[i], p[(i + 1)]))
            elif (t.get('leisure') == 'outdoor_seating' or t.get('outdoor_seating') == 'yes' and 'building' not in t) and len(p) > 3:
                g = shapely.Polygon(p).buffer(0)
                if 12 < g.area < 900:
                    self.seats.append((g.centroid.x, g.centroid.y, g))
            elif t.get('barrier') == 'bollard':
                g = shapely.LineString(p)
                for s in np.arange(0, g.length + 0.1, 1.9):
                    q = g.interpolate(s)
                    self.posts.append((q.x, q.y))
            elif t.get('amenity') == 'parking' and t.get('parking') in ('street_side', 'lane') and len(p) > 3:
                g = shapely.Polygon(p).buffer(0)
                if 40 < g.area < 2500:
                    q = p[int(np.argmin(p @ np.array([0.7, 0.7])))]
                    self.spots.append((float(q[0]), float(q[1])))

    def stations(self, sq):
        """Places every 24 to 36 m along every lit street and park path: (run, number, x, z, the way there, what the street is)."""
        group = {}
        for p, t in self.ways:
            h = hw(t)
            walk = h == 'pedestrian' or h in ('footway', 'path') and yes(t.get('lit')) and t.get('footway') not in ('sidewalk', 'crossing', 'access_aisle', 'traffic_island')
            if t.get('tunnel') in ('yes', 'building_passage') or not (h in RANK and h != 'motorway' or walk):
                continue
            wire = yes(t.get('trolley_wire'))
            if t.get('lit') == 'no' and not wire or h == 'unclassified' and not yes(t.get('lit')) and not wire:
                continue
            one = yes(t.get('oneway')) or t.get('junction') == 'roundabout'
            group.setdefault((t.get('name') or '', h, one, wire), []).append(p)
        self.at, self.run, self.off = {}, [], []
        for (name, h, one, wire), ps in sorted(group.items(), key=lambda q: str(q[0])):
            g = shapely.line_merge(shapely.MultiLineString([shapely.LineString(p) for p in ps]), directed=one)
            for l in (g.geoms if g.geom_type == 'MultiLineString' else [g]):
                if l.length < 26:
                    continue
                m = l.interpolate(0.5, normalized=True)
                old, core = OLD.contains(m), CORE.contains(m)
                step = 24 if old else 29 if wire or core else 30 if h in FEET else 35
                n = max(1, round(l.length / step))
                s = (np.arange(n) + 0.5) * l.length / n
                q, a, b = (shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(s + d, 0, l.length))) for d in (0, -1.5, 1.5))
                u = b - a
                u /= np.maximum(np.hypot(*u.T), 1e-6)[:, None]
                r = len(self.run)
                self.run.append((h, one, wire))
                hsh = rnd(m.x, m.y)
                for k in range(len(s)):
                    self.at.setdefault(sq(*q[k]), []).append((r, k, *q[k], *u[k], h, one, wire, hsh))

    def signs(self, sq):
        """Signs by rule where streets meet: who gives way, who has priority, one-way streets, living zones, limits. (x, z, way, face, how far before the point, what)"""
        self.rules = {}
        put = lambda x, z, u, face, back, half: self.rules.setdefault(sq(x, z), []).append((x, z, float(u[0]), float(u[1]), face, back, half))
        meet = {}
        for i, (p, t) in enumerate(self.ways):
            if hw(t) not in RANK:
                continue
            for k in range(len(p)):
                meet.setdefault((round(float(p[k][0]), 1), round(float(p[k][1]), 1)), []).append((i, k))
        had = {}                                                             # (the last priority signs by street)
        for (x, z), l in meet.items():
            if len(l) < 2:
                continue
            arms = []                                                        # (a way towards the point, its class, its tags, whether one may drive in along it)
            for i, k in l:
                p, t = self.ways[i]
                one = yes(t.get('oneway')) or t.get('junction') == 'roundabout'
                if k > 0:
                    u = p[k] - p[k - 1]
                    arms.append((u / (np.hypot(*u) or 1), RANK[hw(t)], t, True, not one))
                if k + 1 < len(p):
                    u = p[k] - p[k + 1]
                    arms.append((u / (np.hypot(*u) or 1), RANK[hw(t)], t, not one, True))
            top, low = max(a[1] for a in arms), min(a[1] for a in arms)
            lit = self.lights.query([x, z])[0] < 32
            half = {6: 8, 5: 8, 4: 7, 3: 6.5, 2: 4.6}.get(top, 3.4)
            if len(arms) > 2 and top > low and top >= 2 and not lit:
                for u, r, t, into, out in arms:
                    if not into:
                        continue
                    if r < top and r > 0 and self.rule.query([x, z])[0] > 28:
                        put(x, z, u, YIELD, half + 2.2, 0)
                    elif r == top and t.get('name') and 'roundabout' not in str(t.get('junction')):
                        q = had.setdefault((t['name'], round(math.atan2(u[1], u[0]) / 0.8)), [])
                        if all(math.hypot(x - a, z - b) > 230 for a, b in q):
                            q.append((x, z))
                            put(x, z, u, PRIORITY, 13, 0)
            for u, r, t, into, out in arms:
                zone, one = r == 0 and hw(t) == 'living_street', yes(t.get('oneway'))
                other = [a for a in arms if a[2] is not t]
                if zone and out and any(a[1] > 0 for a in other) and self.zones.query([x, z])[0] > 45:
                    put(x, z, -u, LIVING, -half - 3.0, 0)
                if one and r < 3 and len(arms) > 2 and not any(yes(a[2].get('oneway')) and a[2].get('name') == t.get('name') for a in other) and not (t.get('junction') == 'roundabout'):
                    put(x, z, -u, NOENTRY if into else ONEWAY, -half - 3.5, 0)
                for a in other:
                    m, w = a[2].get('maxspeed'), t.get('maxspeed')
                    if out and a[3] and m and w and m != w and w in SPEED and a[2].get('name') == t.get('name') and -(a[0] @ u) > 0.8:
                        put(x, z, -u, SPEED[w], -half - 4.0, 0)

    def through(self, x, z, want):
        return [(self.ways[self.of[k]], int(self.ix[k])) for k in self.tree.query_ball_point([x, z], 0.03) if hw(self.ways[self.of[k]][1]) in want]


def halls():
    """The landmarks one drives into (src/world/riga/halls/*.json), and 5 m round the middle of each of their doors: nothing stands there."""
    out = []
    for f in sorted(glob.glob(os.path.join(C.HERE, '..', '..', 'src', 'world', 'riga', 'halls', '*.json'))):
        p = json.load(open(f))
        c, s = math.cos(p['yaw']), math.sin(p['yaw'])
        at = lambda u, v: (p['o'][0] + u * c + v * s, p['o'][1] - u * s + v * c)
        out.append(shapely.Polygon([at(*q) for q in p['hide']]).buffer(0))
        out += [shapely.Point(at(d['a'][0] + d['d'][0] * d['w'] / 2, d['a'][1] + d['d'][1] * d['w'] / 2)).buffer(d['w'] / 2 + 2.5) for d in p['doors']]
    return out


def aloft(t):
    """A lamp that hangs on a wire or a wall: the rules lay those."""
    return t.get('support') in ('wire', 'wall', 'wall_mounted', 'ceiling') or t.get('lamp_mount') in ('suspended', 'wall', 'bollard')


def square(sq):
    W = CITY
    x0, z0 = C.G0 + sq[0] * C.S - PAD, C.G0 + sq[1] * C.S - PAD
    here = [W.n[i] for i in W.by.get(sq, [])]
    D = drawn(sq, 'drive', x0, z0, R, N)
    box = shapely.box(x0, z0, x0 + N * R, z0 + N * R)
    T = Affine(R, 0, x0, 0, R, z0)
    ras = lambda g: rasterio.features.rasterize([(q, 1) for q in g], out_shape=(N, N), transform=T, dtype='uint8') > 0 if len(g) else np.zeros((N, N), bool)
    hq = W.houses.query(box)
    H, HT = ras(W.houses.geometries[hq]), ras(W.houses.geometries[hq[W.tall[hq]]])
    D &= ~H
    K = ras([W.keep]) if W.keep.intersects(box) else np.zeros((N, N), bool)
    X = ras(W.decks.geometries[W.decks.query(box)]) | ras(W.halls.geometries[W.halls.query(box)]) | K
    far, road = distance_transform_edt(~D, return_indices=True) if D.any() else (np.full((N, N), 1e4), None)
    clear = distance_transform_edt(~H) * R if H.any() else np.full((N, N), 99.0)
    free = (far * R >= 0.55) & ~X & (clear >= 0.45)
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
        if near_any(taken, x, z, gap):
            return False
        taken.setdefault((int(x // 4), int(z // 4)), []).append((x, z))
        out.extend([kind, round(x, 1), round(z, 1), int(yaw) % 360, extra])
        return True

    def reach(m, x, z, v, most):
        """How far along v the first true cell of a mask is, or None."""
        s = np.arange(0, most + 0.01, 0.25)
        i, j = ((z + v[1] * s - z0) / R).astype(int), ((x + v[0] * s - x0) / R).astype(int)
        e = np.flatnonzero(m[np.clip(i, 0, N - 1), np.clip(j, 0, N - 1)])
        return float(s[e[0]]) if len(e) else None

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

    def signal(x, z, u, v, runs, two, long):
        """The two posts of a crossing: each on the right hand of those who drive to it, facing them."""
        lo, hi = min(a for a, _ in runs), max(b for _, b in runs)
        right = np.array([-u[1], u[0]])
        s = 1 if v @ right > 0 else -1
        ends = {1: hi if s > 0 else lo, -1: lo if s > 0 else hi}
        for side, way, kind in ((1, 1, TLIGHT_R), (-1, -1 if two else 1, TLIGHT_R if two else TLIGHT_L)):
            e = ends[side]
            p = np.array([x, z]) + v * (e + math.copysign(0.7, e)) - u * way * (long / 2 + 0.7)
            q = stand(*p, 2.5)
            if q:
                lay(kind, *q, bearing(-u[0] * way, -u[1] * way), 3.0)

    done = []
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
        long = 4.0 if hw(tags) in BIG else 3.0
        runs = run(x, z, v, max(n * 1.9 + 1.5, 7.5))
        if not runs or any(math.hypot(x - a, z - b) < 4 for a, b in done):
            continue
        done.append((x, z))
        lit = t.get('crossing') == 'traffic_signals' or t.get('crossing:signals') == 'yes'
        two = not yes(tags.get('oneway'))
        seen = t.get('crossing:markings')
        striped = seen not in ('no', 'dots', 'surface') and (seen or lit or t.get('crossing') in ('uncontrolled', 'marked', 'zebra', 'uncontrolled;marked'))
        if striped:
            sin = abs(u[0] * v[1] - u[1] * v[0])
            for a, b in runs:
                m = int((b - a) * sin - 0.3)
                if m < 2:
                    continue
                for i in range(m):
                    c = np.array([x, z]) + v * ((a + b) / 2 + (i - (m - 1) / 2) / sin)
                    bar(c - u * long / 2, c + u * long / 2)
        if lit:
            right = np.array([-u[1], u[0]])
            g = 1 if v @ right > 0 else -1
            for a, b in runs:
                a, b = (a, b) if g > 0 else (-b, -a)                          # (now along the right hand of who drives along u)
                for way in ((1, -1) if two else (1,)):
                    c, d = (max(a, 0.15) if two and way > 0 else a, min(b, -0.15) if two and way < 0 else b)
                    if d - c > 1.6:
                        e = np.array([x, z]) - u * way * (long / 2 + 1.6)
                        bar(e + v * g * (c + 0.15), e + v * g * (d - 0.15), 0.4)
            signal(x, z, u, v, runs, two, long)
        elif striped and hw(tags) != 'service':
            # (the crossing's sign on the right of each way over it)
            right = np.array([-u[1], u[0]])
            for way in ((1, -1) if two else (1,)):
                r_ = right * way
                e = max((b if v @ r_ > 0 else -a) for a, b in runs)
                q = stand(*(np.array([x, z]) + r_ * (e + 0.7) - u * way * (long / 2 + 0.4)), 2.5)
                if q:
                    lay(SIGN0 + ZEBRAS, *q, bearing(-u[0] * way, -u[1] * way), 1.5)

    # ---- signs: the ones on record, then by rule where streets meet
    def beside(x, z, u, face, back, gap=1.6, most=3.0, line=None):
        """A sign on the right of those who drive along u, `back` metres before a point."""
        p = np.array([x, z]) - np.asarray(u) * back
        if not (0 <= p[0] - x0 < N * R and 0 <= p[1] - z0 < N * R):
            return
        right = np.array([-u[1], u[0]])
        r = run(*p, right, 11.0)
        r = [q for q in r if q[0] <= 1.0 and q[1] >= -1.0]
        if not r:
            return
        e = max(b for _, b in r)
        if line:
            c = max(min(a for a, _ in r), 0.0 if line == 'two' else -99) + 0.15
            if e - c > 1.4:
                if face == STOP:
                    bar(p + right * c, p + right * (e - 0.2), 0.4)
                else:
                    for s in np.arange(c, e - 0.45, 0.95):
                        bar(p + right * s, p + right * (s + 0.55), 0.35)
        q = stand(*(p + right * (e + 0.6)), most)
        if q:
            lay(SIGN0 + face, *q, bearing(-u[0], -u[1]), gap)

    for x, z, t in here:
        h, code = t.get('highway'), str(t.get('traffic_sign', '')).replace('LLV:', 'LV:').replace('LVC:', 'LV:')
        if h in ('give_way', 'stop'):
            for (p, tags), k in W.through(x, z, CARS)[:1]:
                u = tangent(p, k)
                d = t.get('direction') or t.get('traffic_signals:direction')
                one = yes(tags.get('oneway'))
                on = d == 'forward' or d != 'backward' and (one or k >= len(p) / 2)
                beside(x, z, u if on else -u, STOP if h == 'stop' else YIELD, 0, line='one' if one else 'two')
        elif code:
            face = LIVING if code.startswith('LV:533') else {'LV:301': NOENTRY, 'LV:525[30]': S30}.get(code) or (SPEED.get(str(t.get('maxspeed'))) if code == 'maxspeed' else None)
            w = face is not None and W.through(x, z, CARS)
            if w:
                (p, tags), k = w[0]
                u = tangent(p, k)
                beside(x, z, -u if t.get('traffic_sign:direction', t.get('direction')) == 'backward' else u, face, 0)
    # ---- lamps: on the poles that hold wires, then those on record, then by rule along the lit streets
    burn = []                                                                # (where one shines)

    def dark(x, z, r):
        return all((x - a) ** 2 + (z - b) ** 2 > r * r for a, b in burn)

    for x, z in sorted(W.poles.get(sq, [])):
        c = cell(x, z)
        up = W.aloft.get((x, z))
        a = None if K[c] else up or (None if D[c] else to_road(x, z, 9.0))
        if a and dark(x, z, 21) and W.street.query([x, z])[0] < 20:
            out.extend([POLELAMP, round(x, 1), round(z, 1), int(bearing(a[0], a[1])) % 360, 1 if up else 0])      # (1: on the bridge)
            burn.append((x, z))
        taken.setdefault((int(x // 4), int(z // 4)), []).append((x, z))
    for x, z, t in here:
        if t.get('highway') != 'street_lamp' or aloft(t):
            continue
        q = stand(x, z)
        if not q or W.pole.query([x, z])[0] < 4 or not dark(x, z, 7):
            continue
        a, pt = to_road(*q), shapely.Point(q)
        if OLD.contains(pt) or CANAL.contains(pt) and (not a or a[2] > 5):
            on = lay(LANTERN, *q, bearing(a[0], a[1]) if a else 0, 3.0)
        elif a and a[2] < 9 and W.street.query(q)[0] < 16:
            on = lay(ROADLAMP if W.big.query(q)[0] < 14 else LIGHT, *q, bearing(a[0], a[1]), 3.0)
        else:
            d, i = W.feet.query(q)
            f = W.feet.data[i]
            on = lay(PARK, *q, bearing(f[0] - q[0], f[1] - q[1]) if 0.3 < d < 20 else 0, 3.0)
        if on:
            burn.append(q)

    wires = []                                                               # (what a lamp over the street hangs on)
    for r, k, x, z, ux, uz, h, one, wire, hsh in W.at.get(sq, []):
        u, right = np.array([ux, uz]), np.array([-uz, ux])
        c, had, pt = cell(x, z), W.lamp.query([x, z])[0], shapely.Point(x, z)
        if K[c]:
            continue
        if h in FEET and h != 'pedestrian':
            if had > 22 and W.cars.query([x, z])[0] > 12 and dark(x, z, 14):
                s = 1 if hsh < 0.5 else -1
                q = stand(*(np.array([x, z]) + right * s * 1.7), 1.5)
                if q and clear[cell(*q)] > 2.5:
                    lay(LANTERN if CANAL.contains(pt) or OLD.contains(pt) else PARK, *q, bearing(*(-right * s)), 4.0) and burn.append(q)
            continue
        old = OLD.contains(pt)
        hl, hr = reach(HT, x, z, -right, 15.5), reach(HT, x, z, right, 15.5)
        el, er = reach(~D, x, z, -right, 15.5), reach(~D, x, z, right, 15.5)
        on = D[c]
        side = 1 if (k % 2 == 0) else -1
        if had < 20 or X[c] or not dark(x, z, 17):
            continue
        if hl is not None and hr is not None and (old or CORE.contains(pt)):
            wide = hl + hr
            if old and wide < 8:                                              # (a lane: an iron lantern on the wall)
                ray = shapely.LineString([(x, z), tuple(np.array([x, z]) + right * side * 9)])
                g = shapely.union_all(W.houses.geometries[W.houses.query(ray, predicate='intersects')]).intersection(ray)
                d = shapely.distance(shapely.Point(x, z), g) if not g.is_empty else None
                if d and d > 1.2:
                    lay(WALLLAMP, *(np.array([x, z]) + right * side * d), bearing(*(-right * side)), 8.0) and burn.append((x, z))
            elif wide > 5:
                m = np.array([x, z]) + right * (hr - hl) / 2
                if lay(HUNG, *m, bearing(ux, uz), 4.0):
                    burn.append(tuple(m))
                    wires.append([round(float(m[0]) * 10), round(float(m[1]) * 10), bearing(ux, uz), round(wide * 5 + 3)])
            continue
        if h == 'pedestrian':
            q = stand(*(np.array([x, z]) + right * side * 3.0), 3.0)
            if q:
                lay(LANTERN if old or CANAL.contains(pt) else PARK, *q, bearing(*(-right * side)), 4.0) and burn.append(q)
            continue
        if not on or el is None or er is None:
            continue
        wide = el + er
        low = hsh < 0.42 and h in ('residential', 'living_street') and not HT[max(c[0] - 80, 0):c[0] + 80, max(c[1] - 80, 0):c[1] + 80].any()
        kind = ROADLAMP if h in BIG and wide > 8.5 else WOODLAMP if low else LIGHT
        for s in ((1,) if one else (1, -1) if wide > 13.5 else (1 if hsh * 7 % 1 < 0.5 else -1,)):
            e = er if s > 0 else el
            q = stand(*(np.array([x, z]) + right * s * (e + 0.8)), 1.6)
            if q and W.street.query(q)[0] > e - 1.0:
                lay(kind, *q, bearing(*(-right * s)), 4.0) and burn.append(q)

    for x, z, ux, uz, face, back, _ in W.rules.get(sq, []):
        beside(x, z, (ux, uz), face, back, gap=2.2, most=2.0, line='two' if face == YIELD else None)

    def post(x, z, on):
        """Where a post of the map's stands: one on a small street's own line closes it and stays, the others go beside the carriageway, none stands in a big street."""
        c = cell(x, z)
        if X[c] or H[c]:
            return None
        if not D[c] or on and W.big.query([x, z])[0] > 9:
            return x, z
        return stand(x, z, 1.8) or (None if W.big.query([x, z])[0] < 12 else (x, z))

    # ---- what stands on the pavements and in the parks
    for x, z, t in here:
        am, mm, ad = t.get('amenity'), t.get('man_made'), t.get('advertising')
        kind = BENCH if am == 'bench' else BIN if am == 'waste_basket' else RACK if am == 'bicycle_parking' and t.get('bicycle_parking') in ('stands', 'rack', 'wave', 'safe_loops', 'wide_stands', 'bollard', 'arcadia', None) \
            else BOX if mm == 'street_cabinet' or t.get('power') in ('box', 'cable_distribution_cabinet') else BOLLARD if t.get('barrier') == 'bollard' else FLAG if mm == 'flagpole' \
            else ADPILLAR if ad == 'column' else POSTER if ad in ('poster_box', 'screen', 'board', 'sign') else PLANTER if mm == 'planter' or t.get('barrier') == 'planter' \
            else LOCKER if am == 'parcel_locker' else None
        if kind is None:
            continue
        c = cell(x, z)
        if kind in (BOLLARD, PLANTER):
            q = post(x, z, bool(W.through(x, z, (*CARS, *FEET))))
            if q:
                lay(FLEXPOST if kind == BOLLARD and D[cell(*q)] and W.big.query(q)[0] < 9 else kind, *q, 0, 0.6)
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
        elif kind == LOCKER:                                              # (its back to the nearest wall)
            who = ' '.join(str(t.get(k, '')) for k in ('brand', 'operator', 'name')).lower()
            kind = LOCKER if 'omniva' in who else LOCKER_RED if 'dpd' in who else LOCKER_YELLOW
            w = W.houses.query_nearest(shapely.Point(q), max_distance=9)
            if len(w):
                p = np.array(shapely.shortest_line(W.houses.geometries[w[0]], shapely.Point(q)).coords)
                d = p[1] - p[0]
                m = np.hypot(*d)
                if m > 0.05:
                    d /= m
                    p = p[0] + d * 0.62 if m < 3.5 else np.array(q)
                    lay(kind, *p, bearing(*d), 1.8)
            else:
                lay(kind, *q, bearing(a[0], a[1]) if a else 0, 1.8)
        elif kind == POSTER:
            lay(kind, *q, bearing(-a[1], a[0]) if a else 0, 1.5)           # (across the pavement: seen by who comes along the street)
        else:
            lay(kind, *q, bearing(a[0], a[1]) if a else 0, 0.8)
    for x, z in W.posts.get(sq, []):
        q = post(x, z, False)
        if q:
            lay(FLEXPOST if D[cell(*q)] else BOLLARD, *q, 0, 1.0)              # (a row out in a carriageway: red plastic posts, as at Skanste)
    for x, z in W.spots.get(sq, []):
        q = stand(x, z, 2.5)
        a = q and to_road(*q)
        if a:
            lay(SIGN0 + PARKS, *q, bearing(a[1], -a[0]), 3.0)

    # ---- the cafes' tables under their umbrellas: where the map has a terrace, and before the doors of those that have one
    for x, z, g in W.seats.get(sq, []):
        a, b, c, d = g.bounds
        n = 0
        for i in np.arange(a + 1.7, c - 1.2, 3.7):
            for j in np.arange(b + 1.7, d - 1.2, 3.7):
                if n < 14 and g.buffer(-0.7).contains(shapely.Point(i, j)) and clear[cell(i, j)] > 1.6 and not X[cell(i, j)]:
                    n += lay(TERRACE, i, j, int(rnd(i, j) * 4) * 90 + 8, 3.0)
    for x, z, t in here:
        if t.get('outdoor_seating') != 'yes' or t.get('amenity') not in ('cafe', 'restaurant', 'bar', 'pub', 'fast_food', 'ice_cream', 'biergarten'):
            continue
        hq_ = W.houses.query_nearest(shapely.Point(x, z), max_distance=6)
        if not len(hq_):
            continue
        ring = W.houses.geometries[hq_[0]].exterior
        s = ring.project(shapely.Point(x, z))
        p, a, b = (np.array(ring.interpolate((s + d) % ring.length).coords[0]) for d in (0, -0.8, 0.8))
        v = (b - a) / (np.hypot(*(b - a)) or 1)
        m = np.array([-v[1], v[0]])
        if H[cell(*(p + m * 1.0))]:
            m = -m
        r_ = reach(H, *(p + m * 1.0), m, 15)
        if r_ is not None and r_ < 7.5:
            continue
        for s in (0, 3.4, -3.4):
            q = p + m * 2.3 + v * s
            c = cell(*q)
            if clear[c] > 1.4 and far[c] * R > 1.5 and not X[c]:
                lay(TERRACE, *q, bearing(m[0], m[1]), 3.0)

    # ---- the lines between marked bays (each once)
    seen = set()
    for x, z, a, b in W.bays.get(sq, []):
        key = round(x / 0.4), round(z / 0.4)
        if X[cell(x, z)] or any((key[0] + i, key[1] + j) in seen for i in (-1, 0, 1) for j in (-1, 0, 1)):
            continue
        seen.add(key)
        bar(a, b, 0.12)

    # ---- stops: a shelter beside the kerb, its back to the houses, where there is room for it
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
            for L in F.SHELTER[1]:
                for gap in (1.7, 2.2, 1.3, 2.8, 3.5):
                    for s in (0, 2, -2, 4, -4, 7, -7):
                        g = np.stack(np.meshgrid(np.linspace(-L / 2 - 0.3, L / 2 + 0.3, 13), np.linspace(gap - 0.25, gap + F.SHELTER[0] + 0.25, 6)), -1).reshape(-1, 2)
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
            c = ex + ux * s + nx * (gap + F.SHELTER[0] / 2), ez + uz * s + nz * (gap + F.SHELTER[0] / 2)
            stops.append([round(c[0], 2), round(c[1], 2), round(math.atan2(-uz, ux), 4), L, gap, 1, 3.5, t.get('name') or '', [round(L / 2 + 1.6, 2), round(-gap - F.SHELTER[0] / 2 + 0.6, 2)], 0])
            taken.setdefault((int(c[0] // 4), int(c[1] // 4)), []).append(c)
        else:
            q = stand(ex + nx * 0.6, ez + nz * 0.6, 2.0)
            if q:
                lay(SIGN0 + BUS, *q, bearing(-ux, -uz), 1.5)

    f = f'{C.OUT}/bm/{sq[0]}_{sq[1]}.json'
    bm = json.load(open(f))
    for k, v in (('lamps', out), ('marks', marks)):
        bm.pop(k, None)
        if v:
            bm[k] = v
    with open(f + '.new', 'w') as o:                                # (the squares beside it read this one meanwhile)
        json.dump(bm, o, separators=(',', ':'))
    os.replace(f + '.new', f)
    json.dump({'stops': stops, 'wires': wires}, open(f'{PART}/{sq[0]}_{sq[1]}.json', 'w'), ensure_ascii=False)
    kinds = np.bincount(np.array(out[::5], int), minlength=KINDS) if out else np.zeros(KINDS, int)
    return sq, kinds, len(marks) // 5, len(stops)


CITY = None


def main():
    global CITY
    CITY = City()
    only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]]
    todo = only or C.squares()
    todo = [q for q in todo if os.path.exists(f'{C.OUT}/bm/{q[0]}_{q[1]}.json')]
    print(len(todo), 'squares,', len(CITY.n), 'points,', len(CITY.run), 'streets', flush=True)
    kinds, marks, full = np.zeros(KINDS, int), 0, []
    with get_context('fork').Pool(int(os.environ.get('JOBS', 2))) as pool:
        for q, k, m, s in pool.imap(square, todo, chunksize=2):
            kinds += k
            marks += m
            full.append((int(k.sum()), m, q))
    stops, wires = [], []
    for q in C.squares():                                           # (every square made so far, not only today's)
        f = f'{PART}/{q[0]}_{q[1]}.json'
        if os.path.exists(f):
            d = json.load(open(f))
            stops += d['stops']
            wires += d['wires']
    names = sorted({s[7] for s in stops})
    at = {n: i for i, n in enumerate(names)}
    json.dump({'names': names, 'stops': [[*s[:7], at[s[7]], *s[8:]] for s in stops]}, open(f'{C.OUT}/busstops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'l': wires}, open(f'{C.OUT}/wires.json', 'w'), separators=(',', ':'))       # (x, z, the street's way, half the wire's length: dm and degrees)
    json.dump({'faces': ['speed', 'prohibit', 'noentry', 'mandatory', 'warning', 'yield', 'priority', 'crossing', 'info', 'stop'], 'stride': 5, 'sectors': {}}, open(f'{C.OUT}/props.json', 'w'), separators=(',', ':'))
    print({i: int(n) for i, n in enumerate(kinds) if n}, marks, 'bars;', len(stops), 'shelters;', len(wires), 'lamps on wires; fullest', sorted(full, reverse=True)[:4])


if __name__ == '__main__':
    main()
