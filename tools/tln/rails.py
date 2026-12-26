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
PIT = shapely.box(-2620, 4402, -2335, 4432)     # (sidings of the building site at Ulemiste, where the game's ground is older than they are: a trench 7 m deep)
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
        for w in json.load(open(C.osm('rails')))['elements']:
            t = w.get('tags') or {}
            k = t.get('railway')
            if w['type'] != 'way' or k not in (('rail', 'tram') if RAILWAY else ('tram',)) or len(w.get('geometry') or ()) < 2 or t.get('gauge') == '1435':
                continue
            g = LineString(C.xz(w['geometry']))
            if t.get('tunnel') == 'yes' and k == 'rail' or not g.intersects(land):
                continue
            g = g.intersection(land)
            if k == 'rail' and t.get('service') in SLOW:
                g = g.difference(PIT)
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


def dips(N, g, had):
    """The railway's bridges that OpenStreetMap does not call so: where the ground under a track falls into a street or a path and comes up again within some 90 m. On the
    map's own deck where there is one, else on a bridge of the track's own."""
    from scipy.ndimage import grey_closing, maximum_filter1d
    s = np.arange(0, g.length + 0.01, 1.0)
    p = shapely.get_coordinates(shapely.line_interpolate_point(g, s))
    y, out = N.y(p), []
    if len(s) < 6:
        return out
    off = maximum_filter1d((y < 1).astype(int), 13) > 0      # (a square of the map that is empty, and a few metres before it)
    if off.all():
        return out
    y = np.interp(s, s[~off], y[~off])
    d = grey_closing(y, 95, mode='nearest') - y
    on, _ = N.deck.query(shapely.points(p), predicate='within')
    deck = np.zeros(len(s), bool)
    deck[on] = True
    for a, b, v in R.runs((d > 0.12).astype(int)):
        if not v or d[a:b].max() < 0.5 or any(lo - 2 < s[b - 1] and hi + 2 > s[a] for lo, hi, _ in had):
            continue
        deep = np.arange(a, b)[d[a:b] > 0.5 * d[a:b].max()]
        up = bool(deck[deep].mean() > 0.6)
        if not up and (d[a:b].max() < 1.4 or deep[0] - a > 7 or b - 1 - deep[-1] > 7):       # (a hollow of the ground's, which the track goes down into)
            continue
        out.append((float(max(s[a] - 1, 0)), float(min(s[b - 1] + 1, g.length)), up))
        print('the track goes over a dip', [round(float(q)) for q in p[(a + b) // 2]], b - a, 'm long,', round(float(d[a:b].max()), 1), 'm deep', 'on the map\'s own deck' if out[-1][2] else '')
    return out


def spans(N, c, g, had=R.spans):
    out = had(N, c, g)
    if c < R.ASPHALT:
        out = out + dips(N, g, out)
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


def onto(N, h, s, y):
    """The railway's height where it runs on a deck of the map's: that one's, not the street's under it (y)."""
    from scipy.ndimage import grey_closing
    q = np.arange(max(0, s - 60), min(h.length, s + 60) + 0.01, 1.0)
    g = N.y(shapely.get_coordinates(shapely.line_interpolate_point(h, q)))
    top = grey_closing(g, 95, mode='nearest')[np.argmin(abs(q - s))]
    if top - y < 0.5:
        return y
    p = h.interpolate(s)
    i = [i for i in N.near.query_ball_point((p.x, p.y), 13) if abs(N.neary[i] - top) < 1.2]
    return float(N.neary[min(i, key=lambda i: np.hypot(*(N.near.data[i] - (p.x, p.y))))]) if i else y


def level(N, k, h, up, B, s, had=Q.level):
    y = had(N, k, h, up, B, s)
    return y if k >= R.ASPHALT or any(a <= s <= b for a, b, *_ in B) else onto(N, h, s, y)


def railway(N, kept, out, had=R.railway):
    """The railway's masts and wires, on a deck of the map's as high as the track there: a wire's end as high as the next one's that begins there, no mast up from the street
    under a bridge."""
    from scipy.spatial import cKDTree
    had(N, kept, out)
    w = np.array(out['c'], float)
    P, y = np.vstack([w[:, :2], w[:, :2] + w[:, 3:5]]) / 10, np.r_[w[:, 2], w[:, 2] + w[:, 5]]
    new = np.array([y[i].max() if y[i].max() - y[i].min() > 60 else v for i, v in zip(cKDTree(P).query_ball_point(P, 4), y)])
    print((new != y).sum(), 'ends of the railway\'s wires taken up to the bridge they are on')
    for q, a, b in zip(out['c'], new[:len(w)], new[len(w):]):
        q[2], q[5] = round(a), round(b - a)
    L, masts = [q for q in kept if q[0] < R.ASPHALT], []
    tree = shapely.STRtree([q[2] for q in L])
    for m in out['m']:
        p = shapely.Point(m[0] / 10, m[1] / 10)
        k, _, h, up, B = L[int(tree.nearest(p))]
        t = level(N, k, h, up, B, h.project(p)) * 100
        if t - m[3] > 60:
            legs = [(p.x - math.sin(m[2] / 1000) * o / 10, p.y + math.cos(m[2] / 1000) * o / 10) for o in m[4:6] if o is not None]
            print('a mast on a bridge', p, 'stays' if (on := all(len(N.deck.query(shapely.Point(q), predicate='within')) for q in legs)) else 'goes')
            if not on:
                continue
            m[3] = round(t)
        masts.append(m)
    out['m'] = masts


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


def beside(had):
    """The railway laid in beside the trams' tracks and wires as they were (moved apart, their strips measured, their gaps closed: tramlines.py, railpave.mjs), all of its
    own that the file had before gone."""
    f = os.path.join(C.OUT, 'rails.json')
    d = json.load(open(f))
    out = {k: list(v) for k, v in had.items()}
    keep = [i for i, t in enumerate(had['t']) if (t[0] & 15) >= 4]
    to = {i: n for n, i in enumerate(keep)}
    out['t'] = [had['t'][i] for i in keep]
    out['k'] = [had['k'][i] for i in keep]
    out['b'] = [[to[b[0]], *b[1:]] for b in had['b'] if b[0] in to]
    mine = {i: n + len(keep) for n, i in enumerate(i for i, t in enumerate(d['t']) if (t[0] & 15) < 4)}
    out['t'] += [d['t'][i] for i in mine]
    out['k'] += [''] * len(mine)
    out['b'] += [[mine[b[0]], *b[1:]] for b in d['b'] if b[0] in mine]
    out['m'], out['c'] = d['m'], d['c']
    open(f, 'w').write(json.dumps(out, separators=(',', ':')) + '\n')
    print(len(keep), 'tracks of the trams as they were,', len(mine), 'of the railway;', os.path.getsize(f) // 1024, 'KB')


def close():
    """A bit of way under 3 m between a switch and a bridge is no track to the tool: the bridge's own track is taken on to the switch."""
    f = os.path.join(C.OUT, 'rails.json')
    d = json.load(open(f))
    P = [np.cumsum(np.reshape(t[1:], (-1, 2)), 0) / 10 if (t[0] & 15) < 4 else np.zeros((0, 2)) for t in d['t']]
    own = np.repeat(np.arange(len(P)), [len(p) for p in P])
    V, G, n = np.vstack(P), [LineString(p) if len(p) > 1 else None for p in P], 0
    tree = shapely.STRtree([g if g is not None else LineString([(9e5, 9e5), (9e5, 9e5 + 1)]) for g in G])
    for i, p in enumerate(P):
        if len(p) < 2:
            continue
        for e, q in ((0, 1), (-1, -2)):
            if any(int(j) != i for j in tree.query(shapely.Point(p[e]).buffer(0.25), predicate='intersects')):
                continue
            u, on = (p[e] - p[q]) / np.hypot(*(p[e] - p[q])), V - p[e]
            far = np.hypot(*on.T)
            k = np.flatnonzero((far < 3.2) & (own != i) & (on @ u > 0.97 * far))
            if len(k):
                k = k[np.argmin(far[k])]
                p = P[i] = np.vstack([V[k:k + 1], p] if e == 0 else [p, V[k:k + 1]])
                w = np.round(p * 10).astype(int)
                d['t'][i] = [d['t'][i][0], *np.r_[w[:1], np.diff(w, axis=0)].ravel().tolist()]
                for b in d['b']:
                    if e == 0 and b[0] == i:
                        b[1:3] = [round(v + 10 * float(far[k])) for v in b[1:3]]
                n += 1
    print(n, 'tracks taken on to the one they go on from')
    open(f, 'w').write(json.dumps(d, separators=(',', ':')) + '\n')


def main():
    f = os.path.join(C.OUT, 'rails.json')
    had = json.load(open(f)) if RAILWAY and os.path.exists(f) else None
    R.Net, R.material, R.trams, R.level, R.railway = Net, material, trams, level, railway
    R.spans, R.heights, R.legs = Q.long(spans), heights, legs
    R.MIDDLE = 3.4
    R.HALL = shapely.Polygon()
    R.furniture.City, R.furniture.drawn, R.furniture_houses = City, Q.drawn, houses
    R.main()
    Q.clear()
    Q.low()
    tunnel()
    if had and had.get('k'):
        beside(had)
    if RAILWAY:
        close()


Q.N = None
Q.under.Under = Under
if __name__ == '__main__':
    if 'fetch' in sys.argv:
        fetch()
    elif 'look' in sys.argv:
        look(sys.argv[-1])
    else:
        main()
