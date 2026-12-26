"""Tallinn's tram lines and railway with their wires, for src/world/hel/rails.js: public/data/tln/rails.json.

    python3 -I tools/tln/rails.py fetch     (what OpenStreetMap has of rails, once, into TLN_SRC/osm)
    python3 -I tools/tln/railground.py      (before it: the ground where the squares' own is not what the trams run on)
    python3 -I tools/tln/rails.py           (a minute; after a new bake of the squares; then railpave.mjs and tramlines.py)
    python3 -I tools/tln/rails.py railway   (the railway's tracks, masts and wires with them)
    python3 -I tools/tln/rails.py look <dir>    (the trams' tracks on the air photo, drawn out straight: what they lie in, MADE below)

Helsinki's tool (tools/hel/rails.py: what the file holds is told there) with Riga's bends and bridges (tools/riga/rails.py), on the game's own Tallinn
(railframe.py). Where a track runs is OpenStreetMap's (c OpenStreetMap contributors, ODbL). Its trams' rails are 1067 mm apart, its railway's 1520.
What a tram's track lies in: the street's tarmac where cars drive on it, else as the air photo has it.
"""
import json
import math
import os
import sys

import numpy as np
import shapely
from shapely.geometry import LineString
from shapely.ops import linemerge, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railframe as C  # noqa: E402

sys.modules['common'] = C
R = C.hel('rails')
Q = C.tool('riga', 'rails')
OSM = os.path.join(C.SRC, 'osm', 'rails.json')
BOX = (59.33, 24.52, 59.51, 24.93)
SLOW = ('yard', 'siding', 'spur')
# where a tram's track has a bed of its own: between the two halves of the Parnu maantee viaduct's ramps, each a bridge by itself with a gap where the trams go up;
# and in the tunnel to the airport, whose floor lies so high at these z (the ground over it is the railway's and the street's)
RAMPS = shapely.union_all([shapely.box(-5886, 4697, -5836, 4812), shapely.box(-5958, 5094, -5914, 5171)])
TUBE, FLOOR = shapely.box(-2624, 4445.2, -2606, 4577.8), ((4445, 4500, 4577.8), (37.1, 37.6, 39.18))
RAILWAY = 'railway' in sys.argv
VIADUCT = shapely.union_all([RAMPS, shapely.box(-5945, 4697, -5836, 5171)])         # (the air photo has a house's wall drawn out over it: no telling what lies between the rails)
LOW = 4.3                                       # (m from the rails to the wire in there)


def fetch():
    import urllib.parse
    import urllib.request
    os.makedirs(os.path.dirname(OSM), exist_ok=True)
    b = ','.join(map(str, BOX))
    for f, q in (('rails', f'[out:json][timeout:120];(way[railway]({b});node[railway]({b}););out geom;'),
                 ('routes', f'[out:json][timeout:120];(relation[route=tram]({b});relation[route=train][operator~"Elron"]({b}););out geom;')):
        r = urllib.request.Request('https://overpass.openstreetmap.fr/api/interpreter', urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'map-build/1.0'})
        open(os.path.join(C.SRC, 'osm', f + '.json'), 'wb').write(urllib.request.urlopen(r, timeout=180).read())


def photo_kind(p):
    """What lies between the rails at some points, off the air photo: green is grass, brown and rough is ballast, else hard."""
    out = np.zeros(len(p), int)
    cell = np.floor(p / 160).astype(int)
    for c in np.unique(cell, axis=0):
        m = (cell == c).all(1)
        x0, z0 = c * 160 - 4
        a = C.photo(x0, z0, x0 + 168, z0 + 168, 4).astype(float)
        i, j = ((p[m][:, 1] - z0) * 4).astype(int), ((p[m][:, 0] - x0) * 4).astype(int)
        w = np.array([[a[i + u, j + v] for u in range(-6, 7, 2)] for v in range(-6, 7, 2)]).reshape(49, -1, 3)
        g = np.median((2 * w[..., 1] - w[..., 0] - w[..., 2]) / np.maximum(w.sum(-1), 30), axis=0)
        out[m] = np.where(g > 0.035, R.GRASS, 0)
    return out


def material(_, points):
    p = np.asarray(points, float)
    k = photo_kind(p)
    out = np.where(k == R.GRASS, R.GRASS, np.where(C_G.kind(p) == C.GRAVEL, R.BALLAST, R.ASPHALT))
    out[[R.road(x, z) for x, z in p]] = R.ASPHALT
    out[shapely.contains_xy(VIADUCT, p[:, 0], p[:, 1])] = R.ASPHALT
    i, _ = N.deck.query(shapely.points(p), predicate='within')
    out[i] = R.ASPHALT
    return out


class Net:
    def __init__(self):
        global N
        N = self
        self.streets, self.G = None, C_G
        land = unary_union([C.box(*s) for s in C.squares()]).buffer(-1)
        shapely.prepare(land)
        self.land, by, self.bridges = land, {}, {}
        for w in json.load(open(OSM))['elements']:
            t = w.get('tags') or {}
            k = t.get('railway')
            if w['type'] != 'way' or k not in (('rail', 'tram') if RAILWAY else ('tram',)) or len(w.get('geometry') or ()) < 2 or t.get('gauge') == '1435':
                continue
            g = LineString(C.xz(w['geometry']))
            if t.get('tunnel') == 'yes' and k == 'rail' or not g.intersects(land):
                continue
            g = g.intersection(land)
            c = R.ASPHALT if k == 'tram' else R.YARD if t.get('service') in SLOW else R.MAIN
            by.setdefault((c, t.get('electrified') == 'contact_line' and k == 'rail'), []).extend(R.lines(g))
            if t.get('bridge') and t.get('bridge') != 'no':
                self.bridges.setdefault(c, []).extend(R.lines(g))
        self.tracks = []
        for (c, wired), l in sorted(by.items()):
            self.tracks += [(c, wired, g) for g in R.lines(linemerge(unary_union(l)))]
        self.tracks = Q.bent(self.tracks, R.ASPHALT)
        print(len(self.tracks), 'tracks', {c: round(sum(g.length for k, _, g in self.tracks if k == c) / 1000, 1) for c in (1, 2, 4)}, 'km')
        self.under = Under(rails=False)
        self.decks = self.under.decks
        self.deck = shapely.STRtree(self.under.whole())
        self.crown = self.tops = shapely.Polygon()
        self.trolley, self.high = [], shapely.STRtree([])
        from scipy.spatial import cKDTree
        self.near = cKDTree(np.concatenate([d.P for d in self.decks]))
        self.neary = np.concatenate([d.H for d in self.decks])

    def y(self, p):
        return C_G.at(p)


C_G = C.Ground()
Under_ = Q.under.Under


def Under(ground=None, rails=True):
    return Under_(C_G, rails)


class City:
    """What Helsinki's tool asks of its street furniture's: the houses, the bridges and the ground that is another's."""

    def __init__(self):
        self.houses = shapely.STRtree([h['g'] for h in houses()])
        self.decks = shapely.STRtree([d.g.buffer(0.6) for d in N.decks])
        self.keep = shapely.Polygon()


def houses(got=[]):
    if not got:
        q = {tuple(c) for _, _, g in N.tracks for p in (shapely.get_coordinates(g.segmentize(200)),) for c in np.floor((p - C.G0) / C.S).astype(int)}
        q = {(i + a, j + b) for i, j in q for a in (-1, 0, 1) for b in (-1, 0, 1)} if len(q) < 60 else q
        got += C.houses(C_G, sorted(q))
        print(len(got), 'houses')
    return got


def trams(N, kept, out):
    Q.trams_(N, kept, out)
    out['u'] = []                                          # (no trolleybus's wires here)


def spans(N, c, g, had=R.spans):
    out = had(N, c, g)
    if c == R.ASPHALT and (g.intersects(RAMPS) or g.intersects(TUBE)):
        s = np.arange(0, g.length + 0.01, 1.0)
        p = shapely.line_interpolate_point(g, s)
        for area in (RAMPS, TUBE):
            for a, b, v in R.runs(shapely.contains(area, p).astype(int)):
                if v and b - a > 2:
                    out.append((float(s[a]), float(s[b - 1]), False))
    return out


def heights(N, g, lo, hi, had=R.heights):
    m = g.interpolate((lo + hi) / 2)
    if not RAMPS.contains(m) and not TUBE.contains(m):
        return had(N, g, lo, hi)
    p = shapely.get_coordinates(shapely.line_interpolate_point(g, np.linspace(lo, hi, max(2, math.ceil((hi - lo) / 6) + 1))))
    if TUBE.contains(m):
        return np.interp(p[:, 1], *FLOOR)
    return np.maximum(N.neary[N.near.query(p)[1]], N.y(p))


def legs(N, kept, h, a, b, y, had=R.legs):
    m = h.interpolate((a + b) / 2)
    return (28, []) if RAMPS.contains(m) or TUBE.contains(m) else had(N, kept, h, a, b, y)         # (4, 8: no walls at its ends; 16: level with what lies beside it)


def tunnel():
    """No pole over the tunnel, and its wire under its ceiling."""
    f = os.path.join(C.OUT, 'rails.json')
    d = json.load(open(f))
    n = len(d['p'])
    over = TUBE.buffer(2.2)
    d['p'] = [p for p in d['p'] if not over.contains(shapely.Point(p[0] / 10, p[1] / 10))]
    d['h'] = [h for h in d['h'] if not any(over.contains(shapely.Point(h[k] / 10, h[k + 1] / 10)) for k in (0, 3))]

    def wire(x, z, y):
        if not -2624 < x / 10 < -2606 or not 4425 < z / 10 < 4600:
            return y
        return min(y, round(100 * (float(np.interp(z / 10, *FLOOR)) + LOW + 0.1 * max(FLOOR[0][0] - z / 10, z / 10 - FLOOR[0][-1], 0) + (0.034 * max(z / 10 - FLOOR[0][-1], 0)))))
    for w in d['s']:
        a, b = wire(*w[:3]), wire(w[0] + w[3], w[1] + w[4], w[2] + w[5])
        w[2], w[5] = a, b - a
    print(n - len(d['p']), 'poles over the tunnel left out')
    json.dump(d, open(f + '.new', 'w'), separators=(',', ':'))
    os.replace(f + '.new', f)


def look(folder):
    """Every tram's track on the photo, 14 m wide and 400 m a row."""
    from PIL import Image
    from scipy.ndimage import map_coordinates
    n = Net()
    L = sorted([g for c, _, g in n.tracks if c == R.ASPHALT and g.length > 60], key=lambda g: -g.length)
    rows, log = [], []
    for e, g in enumerate(L[:14]):
        for a in np.arange(0, g.length, 400):
            s = np.arange(a, min(a + 400, g.length), 0.25)
            p = shapely.get_coordinates(shapely.line_interpolate_point(g, s))
            u = np.gradient(p, axis=0) if len(p) > 2 else np.ones((len(p), 2))
            v = np.c_[-u[:, 1], u[:, 0]] / np.maximum(np.hypot(*u.T), 1e-9)[:, None]
            o = np.arange(-7, 7, 0.25)
            P = p[None] + v[None] * o[:, None, None]
            x0, z0 = np.floor(P.reshape(-1, 2).min(0)) - 1
            x1, z1 = np.ceil(P.reshape(-1, 2).max(0)) + 1
            im = C.photo(x0, z0, x1, z1, 4)
            r = np.zeros((len(o), 1600, 3), 'uint8')
            for ch in range(3):
                r[:, :len(s), ch] = map_coordinates(im[..., ch], [(P[..., 1] - z0) * 4, (P[..., 0] - x0) * 4], order=1, mode='nearest')
            k = material(None, p[::16])
            for i, q in enumerate(k):
                r[-5:, i * 16:i * 16 + 16] = {R.GRASS: (0, 255, 0), R.ASPHALT: (120, 120, 120), R.BALLAST: (255, 160, 0)}.get(int(q), (255, 0, 255))
            rows.append(r)
            log.append((len(rows) - 1, e, int(a), [round(float(q)) for q in p[0]], [round(float(q)) for q in p[-1]]))
    for i in range(0, len(rows), 16):
        Image.fromarray(np.concatenate(rows[i:i + 16])).save(os.path.join(folder, f'tracks{i // 16}.jpg'), quality=85)
    print(*log, sep='\n')


def main():
    R.Net, R.material, R.trams, R.level = Net, material, trams, Q.level
    R.spans, R.heights, R.legs = Q.long(spans), heights, legs
    R.MIDDLE = 3.4
    R.HALL = shapely.Polygon()
    R.furniture.City, R.furniture.drawn, R.furniture_houses = City, Q.drawn, houses
    R.main()
    Q.clear()
    Q.low()
    tunnel()


Q.N = None
Q.under.Under = Under
if __name__ == '__main__':
    if 'fetch' in sys.argv:
        fetch()
    elif 'look' in sys.argv:
        look(sys.argv[-1])
    else:
        main()
