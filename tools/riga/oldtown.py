"""What hangs, stands and grows along the lanes of Riga's Old Town (26 Dec 2026, Martin, of twenty ideas for the city's ambience: "Do, 1 2 3 4 5 8 9 10 11 12 ...":
cafe terraces with candles, blankets and string lights over the lanes; hanging iron signs and small neon; ivy and window boxes; open gateways into lit courtyards).

    RIGA_SRC=... python3 -I tools/riga/oldtown.py           (some seconds; after furniture.py, houses.py and a landmark's recipe; then tools/bake/roadside.py city=riga)

What is where comes from OpenStreetMap (c OpenStreetMap contributors, ODbL): the cafes, bars and shops as points, the passages through houses, the streets. Each thing goes to
the wall of the houses as the game draws them (town/houses/<square>.bin), between two windows; none on a wall a landmark's recipe has taken away. It writes
  src/world/riga/oldtown.json      what src/world/riga/oldtown.js hangs up: iron signs and neon by unit, the lines of lights, the gateways, walls for ivy
  bm/<square>.json `lamps`         kinds 78 to 80 (src/world/props.js): the cane chairs at a small table, the slate, the barrel of geraniums, clear of every carriageway
No name of a firm is on any of it: a baker has a pretzel, a bar a mug. Seeded by place: the same input gives the same files.
"""
import collections
import gzip
import json
import math
import os
import struct
import sys

import numpy as np
import shapely
from pyproj import Transformer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

BOX = (145.0, -30.0, 990.0, 800.0)                              # the Old Town's own (x0, z0, x1, z1)
TOWN = shapely.Polygon([(145, -15), (230, -25), (660, -20), (730, 140), (890, 300), (960, 420), (985, 590), (720, 785), (600, 750), (500, 700), (430, 590), (330, 490), (120, 180), (115, 80)])
RAW = os.path.join(C.SRC, 'osm', 'oldtown.json')
OUT = os.path.join(C.ROOT, 'src', 'world', 'riga', 'oldtown.json')
HOUSES, SHOPSIGNS = f'{C.OUT}/town/houses', f'{C.OUT}/signs.json'
LANES_ONLY = False                                              # (Tartu, Tallinn, Pärnu: tools/tartu/lanes.py, no ivy and nothing on the pavement)
EDGE, DORMER, FRONT, FIREWALL, SHOP, PIECE = 0.6, 64, 128, 3, 4, 48        # (src/world/tartu/houses.js, src/world/riga/dress.js)
BISTRO, MENUBOARD, TUB, TERRACE = 78, 79, 80, 73
# (a window's width, height and foot over its floor by the house's kind: LOOK in src/world/tartu/houses.js)
WIN = ([0.6, 1.02, 0.98, 1.02, 1.12, 1.25, 1.45, 1.5, 1.15, 1.75, 1.6, 1.1, 3.6, 1.8, 1.6], [0.6, 1.62, 1.45, 1.6, 1.95, 1.45, 1.4, 1.4, 1.75, 1.4, 1.75, 1.6, 0.9, 2.3, 1.5], [1.1, 0.78, 0.75, 0.8, 0.85, 0.85, 0.88, 0.85, 0.9, 0.9, 0.55, 0.6, 3.0, 0.6, 0.8])
SHOPS = {'bakery': 'pretzel', 'pastry': 'pretzel', 'confectionery': 'pretzel', 'chocolate': 'pretzel', 'books': 'book', 'shoes': 'boot', 'alcohol': 'grapes', 'wine': 'grapes', 'jewelry': 'clock', 'watches': 'clock',
         'antiques': 'ship', 'art': 'sun', 'gift': 'cat', 'craft': 'sun', 'florist': 'sun', 'pharmacy': 'mortar', 'chemist': 'mortar', 'hotel': 'key', 'hostel': 'key', 'guest_house': 'key', 'cafe': 'cup', 'ice_cream': 'cup',
         'bar': ('mug', 'lampsign', 'mug', 'sun', 'grapes'), 'pub': ('mug', 'mug', 'rooster', 'ship'), 'biergarten': 'mug', 'nightclub': 'lampsign', 'restaurant': ('fish', 'rooster', 'grapes', 'mug'), 'fast_food': 'rooster', 'museum': 'ship', 'gallery': 'sun', 'theatre': 'sun', 'clothes': 'cat', 'souvenir': 'cat'}
NEON = {'bar': ('nBars', 'nAlus', 'nGlass', 'nMoon'), 'pub': ('nAlus', 'nBars', 'nNote'), 'nightclub': ('nMoon', 'nGlass', 'nNote'), 'cafe': ('nKafe', 'nCup'), 'restaurant': ('nVins', 'nGlass', 'nHeart'), 'alcohol': ('nVins',), 'ice_cream': ('nHeart',), 'tattoo': ('nHeart',)}
LANES = {'Rozena iela': 3, 'Kalēju iela': 3, 'Jāņa sēta': 2, 'Krāmu iela': 3, 'Tirgoņu iela': 3, 'Jauniela': 3, 'Vāgnera iela': 3, 'Laipu iela': 3, 'Mazā Monētu iela': 3, 'Meistaru iela': 2, 'Skārņu iela': 2, 'Audēju iela': 2,
         'Kungu iela': 2, 'Peldu iela': 2, 'Zirgu iela': 2, 'Amatu iela': 3, 'Trokšņu iela': 3, 'Aldaru iela': 3, 'Mazā Jaunavu iela': 3, 'Jaunavu iela': 2, 'Alksnāja iela': 2, 'Vecpilsētas iela': 2, 'Teātra iela': 2, 'Mazā Peitavas iela': 3, 'Peitavas iela': 2,
         'Mārstaļu iela': 2, 'Mazā Smilšu iela': 3, 'Mazā Trokšņu iela': 3, 'Mazā Kalēju iela': 3, 'Reformācijas laukums': 0, 'Pils iela': 2, 'Mazā Pils iela': 2, 'Torņa iela': 1, 'Gleznotāju iela': 3, 'Miesnieku iela': 3, 'Mazā Miesnieku iela': 3, 'Riharda Vāgnera iela': 3, 'Mazā Grēcinieku iela': 3}
rnd = lambda *a: (math.sin(a[0] * 12.9898 + (a[1] if len(a) > 1 else 0) * 78.233 + (a[2] if len(a) > 2 else 0) * 37.719) * 43758.5453) % 1.0


# ---------------------------------------------------------------------------------------------------- the houses as they are drawn
def taken():
    """[base in cm, x, z, reach] of every house a landmark's recipe has taken away."""
    return [(h['base'], h['x'], h['z'], h.get('reach', 45)) for A in json.load(open(os.path.join(C.ROOT, 'src', 'world', 'riga', 'remaster.json'))).values() for h in A['houses']]


def walls():
    """[ax, az, ux, uz, L, foot, top, windows a storey, storeys, door, style, kind, the ground's height, order] of every wall in the Old Town no recipe has taken away."""
    gone = taken()
    d = gzip.open(f'{HOUSES}/looks.bin').read()
    n = struct.unpack_from('<I', d, 4)[0]
    first = {struct.unpack_from('<ii', d, 8 + i * 12): struct.unpack_from('<I', d, 16 + i * 12)[0] for i in range(n)}
    rows = np.frombuffer(d, np.uint8, struct.unpack_from('<I', d, 8 + n * 12)[0] * 32, 12 + n * 12).reshape(-1, 32)
    W = []
    for sx in range(int((BOX[0] - C.G0) // C.S), int((BOX[2] - C.G0) // C.S) + 1):
        for sz in range(int((BOX[1] - C.G0) // C.S), int((BOX[3] - C.G0) // C.S) + 1):
            f = f'{HOUSES}/{sx}_{sz}.bin'
            if not os.path.exists(f): continue
            b = open(f, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
            tris, houses, nw, pts, eaves, chims = struct.unpack_from('<6I', b, 4)
            o = 28
            def take(t, k):
                nonlocal o
                a = np.frombuffer(b, t, k, o); o += a.nbytes
                return a
            h32, h16, w16 = take('<i4', houses * 3).reshape(-1, 3), take('<i2', houses * 4).reshape(-1, 4), take('<i2', nw * 7).reshape(-1, 7)
            take('<i2', pts * 2); take('<i2', eaves * 13); take('<i2', chims * 8)
            w8 = take('u1', nw * 5).reshape(-1, 5)
            X, Z = C.G0 + sx * C.S, C.G0 + sz * C.S
            for q, e in zip(w16, w8):
                h = q[5]
                hx, hz, y0 = X + h16[h][2] * 0.05, Z + h16[h][3] * 0.05, int(h16[h][0])
                if any(y0 == g[0] and math.hypot(hx - g[1], hz - g[2]) < g[3] for g in gone): continue
                a, c = np.array([X + 320 + q[0] / 80, Z + 320 + q[1] / 80]), np.array([X + 320 + q[2] / 80, Z + 320 + q[3] / 80])
                L = float(np.hypot(*(c - a)))
                if L < 0.3: continue
                u = (c - a) / L
                W.append([a[0], a[1], u[0], u[1], L, q[6] * 0.01, q[4] * 0.01, int(e[0]), max(1, int(e[1])), int(e[2]), int(e[3]), int(rows[first[sx, sz] + h32[h][2]][3]), y0 * 0.01, int(rows[first[sx, sz] + h32[h][2]][27]) & 7])
    return np.array(W)


def church_holes(w):
    """[from, to, foot, head] along an old church's wall of its tall windows and its door, as RIGA_CHURCH in src/world/tartu/houses.js draws them."""
    L, top, out = w[4], w[6], []
    if L <= 2.2: return out
    lim = lambda v, lo, hi: max(lo, min(hi, v))
    tow = L < 14 and top > L * 2 and top > 15
    n = (2 if L > 7 else 1) if tow else max(1, int((L - 0.6) / 4.3))
    cw, st, door = (L - 0.6) / n, min(9.0, top * 0.36), int(w[9]) == 1
    if door: out.append((L / 2 - 1.05, L / 2 + 1.05, 0, 3.4))
    for k in range(n):
        u = 0.3 + (k + 0.5) * cw
        if tow:
            for t in range(3):
                a, b = min(0.62, cw * 0.27), 1.75 if t == 0 else 1.05
                out.append((u - a, u + a, top - (t + 0.5) * st - b, top - (t + 0.5) * st + b))
        else:
            a, b = lim(cw * 0.2, 0.42, 0.85), lim(top * 0.27, 0.8, 3.7)
            out.append((u - a, u + a, max(top * 0.54 - b, 5.0) if door and abs(u - L / 2) < cw * 0.75 else top * 0.54 - b, top * 0.54 + b))
    return [(a - 0.2, b + 0.2, c - 0.15 if c else 0, d + 0.2) for a, b, c, d in out]


class Town:
    def __init__(self):
        self.W = W = walls()
        self.N = np.c_[-W[:, 3], W[:, 2]]                       # the way out of each
        st = W[:, 10].astype(int)
        self.ok = (st & DORMER == 0) & ((st & 3) != FIREWALL) & (W[:, 5] < 0.6) & (W[:, 6] > 3.2) & ((st & PIECE) != PIECE)
        self.tree = shapely.STRtree([shapely.LineString([(w[0], w[1]), (w[0] + w[2] * w[4], w[1] + w[3] * w[4])]) for w in W])
        self.used = collections.defaultdict(list)                # what hangs on a wall already: (from, to, foot, top)
        # (the shops' own signs: [kind, x, y, z, its way out in degrees, width, height, text, style] each)
        d = json.load(open(SHOPSIGNS))
        for v in d['sectors'].values():
            for k in range(0, len(v), d['stride']):
                _, x, y, z, deg, w, h = v[k:k + 7]
                if not (BOX[0] < x < BOX[2] and BOX[1] < z < BOX[3]): continue
                nx, nz = math.sin(math.radians(deg)), math.cos(math.radians(deg))
                for i in self.tree.query(shapely.Point(x, z).buffer(0.8)):
                    if self.N[i] @ (nx, nz) < 0.8: continue
                    s = (x - W[i, 0]) * W[i, 2] + (z - W[i, 1]) * W[i, 3]
                    self.take(i, s - w / 2 - 0.1, s + w / 2 + 0.1, y - W[i, 12] - h / 2, y - W[i, 12] + h / 2)
        print(len(W), 'walls,', int(self.ok.sum()), 'on the ground')

    def ahead(self, x, z, nx, nz, most=30.0):
        """How far it is from a wall's face to the next wall that way."""
        g = shapely.LineString([(x + nx * 0.25, z + nz * 0.25), (x + nx * most, z + nz * most)])
        best = most
        for i in self.tree.query(g, predicate='intersects'):
            if self.W[i, 6] < 3 or self.W[i, 5] > 4.5: continue
            p = g.intersection(self.tree.geometries[i])
            best = min(best, shapely.distance(shapely.Point(x, z), p))
        # (the next house's wall, back to back with this one: nobody sees either)
        for i in self.tree.query(shapely.Point(x, z).buffer(0.45), predicate='intersects'):
            if self.N[i][0] * nx + self.N[i][1] * nz < -0.9 and self.W[i, 6] > 3: return 0.0
        return best

    def seen(self, x, z, nx, nz, lanes, most=30.0):
        """Whether somebody on a lane sees a wall: from some place on one within reach, before it, with nothing between."""
        P, px, pz = shapely.Point(x, z).buffer(most), x + nx * 0.3, z + nz * 0.3
        for k in lanes.query(P, predicate='intersects'):
            g = lanes.geometries[k].intersection(P)
            for s in np.arange(0, g.length + 0.1, 5.0):
                q = g.interpolate(s); dx, dz = q.x - px, q.y - pz; d = math.hypot(dx, dz)
                if d < 1 or (dx * nx + dz * nz) / d < 0.3: continue
                L = shapely.LineString([(px, pz), (q.x, q.y)])
                if not any(self.W[i, 6] > 3 and self.W[i, 5] < 4.5 for i in self.tree.query(L, predicate='intersects')): return True
        return False

    def spot(self, x, z, need=2.4, most=16.0, face=None):
        """The wall a thing at (x, z) belongs to: the nearest with room before it (towards a street's point if given): (wall, metres along it) or None."""
        best = None
        for i in self.tree.query(shapely.Point(x, z).buffer(most)):
            w = self.W[i]
            if not self.ok[i] or w[4] < 2.2: continue
            s = min(w[4] - 0.7, max(0.7, (x - w[0]) * w[2] + (z - w[1]) * w[3]))
            px, pz = w[0] + w[2] * s, w[1] + w[3] * s
            d = math.hypot(px - x, pz - z) + (0 if int(w[10]) & FRONT else 5)
            if face is not None and (face[0] - px) * self.N[i][0] + (face[1] - pz) * self.N[i][1] < 0: d += 8
            if d > most or best and d >= best[0]: continue
            if self.ahead(px, pz, *self.N[i]) < need: continue
            best = d, i, s
        return best and best[1:]

    def free(self, i, a, b, y0, y1, gap=0.12):
        return all(b + gap < p or a - gap > q or y1 < u or y0 > v for p, q, u, v in self.used[i])

    def take(self, i, a, b, y0, y1):
        self.used[i].append((a, b, y0, y1))

    def piers(self, i, s):
        """The strips between a wall's windows, the nearest to s first."""
        w = self.W[i]; n = int(w[7])
        if n < 1 or w[4] <= 2 * EDGE: return [min(max(s, 0.5), w[4] - 0.5)]
        cw = (w[4] - 2 * EDGE) / n
        return sorted([EDGE + k * cw for k in range(1, n)], key=lambda q: abs(q - s)) + [min(1.05, w[4] / 2), max(w[4] - 1.05, w[4] / 2)]      # (a rain pipe runs down either end)

    def at(self, i, s, out=0.0):
        w = self.W[i]
        return w[0] + w[2] * s + self.N[i][0] * out, w[1] + w[3] * s + self.N[i][1] * out

    def yaw(self, i):
        return math.atan2(self.N[i][0], self.N[i][1])


# ---------------------------------------------------------------------------------------------------- the map
def osm():
    if not os.path.exists(RAW):
        import urllib.parse
        import urllib.request
        back = Transformer.from_crs(C.EPSG, 4326, always_xy=True)
        lo, la = back.transform([C.E0 + BOX[0], C.E0 + BOX[2]] * 2, [C.N0 - BOX[1]] * 2 + [C.N0 - BOX[3]] * 2)
        b = f'({min(la):.5f},{min(lo):.5f},{max(la):.5f},{max(lo):.5f})'
        q = f'[out:json][timeout:120];(nwr{b}[amenity];nwr{b}[shop];nwr{b}[tourism];way{b}[highway];way{b}[tunnel];nwr{b}[leisure=outdoor_seating];);out geom qt;'
        r = urllib.request.Request('https://overpass.openstreetmap.fr/api/interpreter', data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'map-build/1.0'})
        os.makedirs(os.path.dirname(RAW), exist_ok=True)
        open(RAW, 'wb').write(urllib.request.urlopen(r, timeout=300).read())
    T = Transformer.from_crs(4326, C.EPSG, always_xy=True)
    def g(p):
        e, n = T.transform(p['lon'], p['lat'])
        return e - C.E0, C.N0 - n
    out = []
    for q in json.load(open(RAW))['elements']:
        P = [g(q)] if q['type'] == 'node' else [g(p) for p in q.get('geometry') or [p for m in q.get('members', []) for p in m.get('geometry', [])]]
        if P: out.append((q.get('tags', {}), P))
    return out


def main():
    T, Q = Town(), osm()
    streets = [(t.get('name', ''), shapely.LineString(P)) for t, P in Q if t.get('highway') in ('pedestrian', 'living_street', 'residential', 'service', 'tertiary', 'footway') and len(P) > 1 and t.get('tunnel') != 'building_passage']
    named = [(n, g) for n, g in streets if n]
    lines = shapely.STRtree([g for _, g in named])
    old = lambda x, z: TOWN.contains(shapely.Point(x, z))
    R = {'signs': [], 'neon': [], 'strings': [], 'gates': [], 'ivy': []}

    # ---- the gateways first: they take the ground floor under them
    n = 0
    ways = [shapely.LineString(P) for t, P in Q if t.get('tunnel') == 'building_passage' and len(P) > 1 and t.get('highway') != 'steps']
    for g in ways:
        P = list(g.coords)
        for a, b in ((P[0], P[1]), (P[-1], P[-2])):
            if not old(*a) or n > 60: continue
            d = np.array([b[0] - a[0], b[1] - a[1]]); d /= np.hypot(*d) or 1
            best = None
            for i in T.tree.query(shapely.Point(a).buffer(5)):
                w = T.W[i]
                if not T.ok[i] or w[4] < 3.6 or w[6] < 5.2 or -T.N[i] @ d < 0.8: continue
                s = (a[0] - w[0]) * w[2] + (a[1] - w[1]) * w[3]
                off = abs((a[0] - w[0]) * T.N[i][0] + (a[1] - w[1]) * T.N[i][1])
                if not -0.5 < s < w[4] + 0.5 or off > 4 or best and off >= best[0]: continue
                best = off, i, s
            if not best: continue
            _, i, s = best
            w = T.W[i]; k = int(w[7]); sh = w[6] / w[8]
            hw = min(1.45, w[4] / 2 - 0.35)
            if k and w[4] > 2 * EDGE:                             # (over a window's own place, so that none is cut in half)
                cw = (w[4] - 2 * EDGE) / k
                s = EDGE + (min(k - 1, max(0, math.floor((s - EDGE) / cw))) + 0.5) * cw
                if cw > 2.2: hw = min(hw, cw / 2 - 0.12)
            s = min(w[4] - hw - 0.35, max(hw + 0.35, s))
            hh = min(3.4, sh - 0.45, 1.25 + hw * 1.5)
            x, z = T.at(i, s)
            if hh < 2.35 or hw < 0.95 or T.ahead(x, z, *T.N[i]) < 3.2: continue
            if len(lines.query(shapely.Point(x, z).buffer(14))) == 0: continue
            if any(math.hypot(x - q[0], z - q[1]) < 9 for q in R['gates']) or not T.free(i, s - hw - 0.3, s + hw + 0.3, 0, hh + 0.3): continue
            T.take(i, s - hw - 0.45, s + hw + 0.45, 0, hh + 0.6)
            R['gates'].append([round(x, 2), round(z, 2), round(T.yaw(i), 4), round(hw, 2), round(hh, 2), int(rnd(x, z) * 1000)])
            n += 1

    # ---- iron signs and neon where a cafe, a bar or a shop is
    pois = []
    for t, P in Q:
        x, z = np.mean(P, axis=0)
        k = t.get('amenity') if t.get('amenity') in SHOPS or t.get('amenity') in NEON else t.get('shop') if t.get('shop') in SHOPS or t.get('shop') in NEON else t.get('tourism') if t.get('tourism') in SHOPS else None
        if k and old(x, z): pois.append((k, x, z, t))
    pois.sort(key=lambda p: (0 if p[0] in ('bakery', 'pastry', 'books', 'shoes', 'pharmacy', 'watches', 'antiques', 'confectionery') else 1, rnd(p[1], p[2])))
    hung, lit = [], []
    for k, x, z, t in pois:
        got = T.spot(x, z)
        if not got: continue
        i, s = got
        u = SHOPS.get(k)
        if isinstance(u, tuple): u = u[int(rnd(x, z, 3) * len(u))]
        if u:
            for q in T.piers(i, s)[:4]:
                p = T.at(i, q)
                if not T.free(i, q - 0.25, q + 0.25, 2.2, 3.9): continue
                near = [h for h in hung if math.hypot(h[1] - p[0], h[2] - p[1]) < (24 if h[0] == u else 10.5)]
                if near: continue
                sh = T.W[i, 6] / T.W[i, 8]
                T.take(i, q - 0.25, q + 0.25, 2.2, 3.9)
                hung.append((u, *p))
                R['signs'].append([u, round(p[0], 2), round(p[1], 2), round(T.yaw(i), 4), round(min(3.75, max(3.3, sh - 0.15)), 2)])
                break
        v = NEON.get(k)
        if v and rnd(x, z, 9) < (0.95 if k in ('bar', 'nightclub', 'pub', 'alcohol') else 0.55):
            v = v[int(rnd(x, z, 5) * len(v))]
            w = T.W[i]; K, sh, n = int(w[11]), w[6] / w[8], int(w[7])
            cw = (w[4] - 2 * EDGE) / n if n else 9
            half = 0.52 if v in ('nBars', 'nKafe', 'nVins', 'nAlus') else 0.33
            spots = [(q, 2.55) for q in T.piers(i, s + 1.6)[:-2][:4]]
            if n and cw - WIN[0][K] - 0.24 < 2 * half and not int(w[10]) & SHOP:       # (no room between two windows: over one)
                y = WIN[2][K] + WIN[1][K] + 0.46
                spots = [(EDGE + (c + 0.5) * cw, y) for c in sorted(range(n), key=lambda c: abs(EDGE + (c + 0.5) * cw - s - 1.6)) if c != int(w[9])][:4] if y + 0.3 < sh + WIN[2][K] - 0.15 else []
            for q, y in spots:
                p = T.at(i, q)
                if not T.free(i, q - half, q + half, y - 0.3, y + 0.3) or any(math.hypot(h[1] - p[0], h[2] - p[1]) < (34 if h[0] == v else 13) for h in lit): continue
                T.take(i, q - half, q + half, y - 0.3, y + 0.3)
                lit.append((v, *p))
                R['neon'].append([v, round(p[0], 2), round(p[1], 2), round(T.yaw(i), 4), round(y, 2), int(rnd(p[0], p[1]) * 6)])
                break

    # ---- lines of lights from house to house over the lanes, to and fro
    m = 0
    for name, g in named:
        each = LANES.get(name)
        if not each or g.length < 6: continue
        step = {3: 5.2, 2: 7.5, 1: 11.0}[each]
        side = 1 if rnd(g.length, len(name)) > 0.5 else -1
        last = None
        for a in np.arange(step * 0.6, g.length - 1, step):
            p, q = g.interpolate(a), g.interpolate(min(g.length, a + 0.5))
            if not old(p.x, p.y): last = None; continue
            t = np.array([q.x - p.x, q.y - p.y]); t /= np.hypot(*t) or 1
            ends = []
            for sg in (-1, 1):
                skew = t * (0.32 * step * side * sg)               # (each line lies a little across the lane)
                o = np.array([p.x, p.y]) + skew; v = np.array([-t[1], t[0]]) * sg
                ray = shapely.LineString([o, o + v * 13]); best = None
                for i in T.tree.query(ray, predicate='intersects'):
                    w = T.W[i]
                    if w[5] > 0.6 or w[6] < 3 or T.N[i] @ v > -0.5: continue
                    d = shapely.distance(shapely.Point(o), ray.intersection(T.tree.geometries[i]))
                    if not best or d < best[0]: best = d, i, o + v * d
                if best and T.ok[best[1]] and T.W[best[1], 6] > 5.6: ends.append(best)
            side = -side
            if len(ends) < 2 or not 3.4 < ends[0][0] + ends[1][0] < 15: continue
            A, B = ends[0][2], ends[1][2]
            if any(math.hypot((A[0] + B[0]) / 2 - e[6], (A[1] + B[1]) / 2 - e[7]) < 3.6 for e in R['strings']): continue
            ya, yb = (T.W[e[1], 12] + min(6.1 + 0.7 * rnd(E_[0], E_[1]), T.W[e[1], 6] - 0.5) for E_, e in ((A, ends[0]), (B, ends[1])))
            R['strings'].append([*(round(float(v), 2) for v in (A[0], A[1], ya, B[0], B[1], yb)), (A[0] + B[0]) / 2, (A[1] + B[1]) / 2]); m += 1
    # (where people sit under them: near a cafe's or a bar's door)
    seats = [(x, z) for k, x, z, _ in pois if k in ('cafe', 'bar', 'pub', 'restaurant', 'ice_cream', 'biergarten')]
    R['strings'] = [e[:6] for e in R['strings'] if min(math.hypot(e[6] - x, e[7] - z) for x, z in seats) < 19]

    # ---- walls for ivy: broad and blind, or a house's end; none by the churches made by hand, whose map houses still stand inside them
    marks = [(374, 302, 62), (728, 438, 27), (645, 456, 45), (342, 138, 18), (612, 154, 20), (471, 13, 16)]
    for i in np.flatnonzero(T.ok) if not LANES_ONLY else []:
        w = T.W[i]; k = int(w[10])
        x, z = T.at(i, w[4] / 2)
        if not old(x, z) or w[4] < 3 or w[6] < 5: continue
        blind = w[7] == 0 or (k & 3) == 1
        r, church = rnd(x, z, 2), int(w[13]) == 6 and int(w[11]) in (4, 8)
        if any(math.hypot(x - a, z - b) < q for a, b, q in marks): continue
        if int(w[11]) not in (1, 2, 3, 4, 5, 8) or r > (0.9 if blind else 0.09) or T.ahead(x, z, *T.N[i]) < 3: continue       # (old houses alone)
        if not T.seen(x, z, *T.N[i], lines): continue
        if not blind and w[4] < 7: continue
        wide = min(w[4] - 0.5, 3.5 + 5 * rnd(x, z, 4)) if blind else min(2.6, w[4] * 0.3)
        s = w[4] / 2 if blind else (wide / 2 + 0.2 if r < 0.045 else w[4] - wide / 2 - 0.2)
        if not T.free(i, s - wide / 2, s + wide / 2, 0, 3): continue
        x, z = T.at(i, s)
        # (what it grows round: every window and the door under it, metres along the wall from its middle's left and up)
        holes, n, sh, K = [], 0 if church else int(w[7]), w[6] / w[8], int(w[11])
        if church:
            for a, b, c, d in church_holes(w):
                if b > s - wide / 2 - 0.5 and a < s + wide / 2 + 0.5: holes += [round(a - s + wide / 2, 2), round(b - s + wide / 2, 2), round(c, 2), round(d, 2)]
        if n and not blind:
            cw = (w[4] - 2 * EDGE) / n
            for c in range(n):
                u = EDGE + (c + 0.5) * cw - (s - wide / 2)
                if not -1 < u < wide + 1: continue
                for j in range(int(w[8])):
                    d = c == int(w[9]) and j == 0
                    holes += [round(u - WIN[0][K] / 2 - 0.12, 2), round(u + WIN[0][K] / 2 + 0.12, 2), 0 if d else round(j * sh + WIN[2][K] - 0.1, 2), round(j * sh + (2.5 if d else WIN[2][K] + WIN[1][K] + 0.12), 2)]
        R['ivy'].append([round(x, 2), round(z, 2), round(T.yaw(i), 4), round(wide, 1), round(min(w[6] - 0.6, 4 + 6 * rnd(x, z, 6)), 1), round(w[12], 2), holes])

    if not LANES_ONLY: stand(T, Q, C.hel('furniture'), R, old)
    print({k: len(v) for k, v in R.items()}, collections.Counter(s[0] for s in R['signs'] + R['neon']))
    with open(OUT, 'w') as f:
        f.write('{\n' + ',\n'.join(f'"{k}": {json.dumps(v, separators=(",", ":"))}' for k, v in {'town': [int(v) for p in list(TOWN.exterior.coords)[:-1] for v in p], **R}.items()) + '\n}\n')


# ---------------------------------------------------------------------------------------------------- what stands on the pavement
def stand(T, Q, F, R, old):
    half, res = 4.0, 0.25
    want = [(t, *np.mean(P, axis=0)) for t, P in Q if t.get('amenity') in ('cafe', 'restaurant', 'bar', 'pub', 'ice_cream', 'biergarten')]
    want = sorted((q for q in want if old(q[1], q[2])), key=lambda q: (q[0].get('outdoor_seating') != 'yes', rnd(q[1], q[2])))
    files, count = {}, collections.Counter()
    for sx in range(int((BOX[0] - C.G0) // C.S), int((BOX[2] - C.G0) // C.S) + 1):
        for sz in range(int((BOX[1] - C.G0) // C.S), int((BOX[3] - C.G0) // C.S) + 1):
            f = f'{C.OUT}/bm/{sx}_{sz}.json'
            if os.path.exists(f):
                d = json.load(open(f)); a = np.reshape(d.get('lamps') or [], (-1, 5))
                N = int(C.S / res)
                files[sx, sz] = f, d, [list(q) for q in a if q[0] not in (BISTRO, MENUBOARD, TUB)], F.drawn((sx, sz), 'drive', C.G0 + sx * C.S, C.G0 + sz * C.S, res, N)

    def lay(kind, x, z, yaw, r):
        """Down it goes if nothing drives there and nothing else stands within r."""
        sq = int((x - C.G0) // C.S), int((z - C.G0) // C.S)
        if sq not in files: return False
        _, _, L, D = files[sq]
        c, l, e = int((x - C.G0 - sq[0] * C.S) / res), int((z - C.G0 - sq[1] * C.S) / res), int(math.ceil((r + 0.15) / res))
        if D[max(0, l - e):l + e + 1, max(0, c - e):c + e + 1].any(): return False
        for q in L:
            if abs(q[1] - x) < 3 and abs(q[2] - z) < 3 and math.hypot(q[1] - x, q[2] - z) < r + (1.75 if q[0] == TERRACE else 0.75 if q[0] == BISTRO else 0.4): return False
        g = shapely.Point(x, z).buffer(r * 0.8)
        if len(T.tree.query(g, predicate='intersects')): return False
        if any(math.hypot(x - q[0], z - q[1]) < q[3] + r + 0.5 for q in R['gates']): return False
        L.append([kind, round(float(x), 1), round(float(z), 1), int(math.degrees(yaw)) % 360, 0]); count[kind] += 1
        return True
    for t, x, z in want:
        got = T.spot(x, z, 3.0)
        if not got: continue
        i, s = got
        w, yaw = T.W[i], T.yaw(i)
        door = EDGE + (w[9] + 0.5) * (w[4] - 2 * EDGE) / w[7] if w[7] and w[9] < w[7] else None
        clear = lambda q: 0.7 < q < w[4] - 0.7 and (door is None or abs(q - door) > 1.35)
        room = T.ahead(*T.at(i, s), *T.N[i])
        most = 3 if room > 5 else 2
        for q in (1.2, -1.2, 3.1, -3.1, 5.0, -5.0):
            if most and clear(s + q) and lay(BISTRO, *T.at(i, s + q, 0.62), yaw + math.pi / 2 + (rnd(s, q) - 0.5) * 0.25 + (math.pi if rnd(x, q) > 0.5 else 0), 0.62): most -= 1
        if rnd(x, z, 1) < 0.7:
            for q in (2.2, -2.2, 0.0, 4.0, -4.0):
                if clear(s + q) and lay(MENUBOARD, *T.at(i, s + q, 1.0), yaw + (rnd(x, q) - 0.5) * 0.7, 0.35): break
        for d in (-1.15, 1.15) if door is not None else (0.9,):
            if rnd(x, z, 2 + d) < 0.75: lay(TUB, *T.at(i, (door if door is not None else s) + d, 0.48), yaw, 0.36)
    # (and by the gateways, one each side)
    for g in R['gates']:
        nx, nz = math.sin(g[2]), math.cos(g[2])
        for d in (-1, 1):
            if rnd(g[0], g[1], d) < 0.6: lay(TUB, g[0] + nz * d * (g[3] + 0.75) + nx * 0.45, g[1] - nx * d * (g[3] + 0.75) + nz * 0.45, g[2], 0.36)
    for f, d, L, _ in files.values():
        a = [v for q in L for v in q]
        a = [int(v) if float(v).is_integer() and i % 5 in (0, 3, 4) else v for i, v in enumerate(a)]
        if a != (d.get('lamps') or []):
            d['lamps'] = a
            with open(f, 'w') as fh: json.dump(d, fh, separators=(',', ':'), ensure_ascii=False)
    print({'tables': count[BISTRO], 'slates': count[MENUBOARD], 'barrels': count[TUB]})


if __name__ == '__main__':
    main()
