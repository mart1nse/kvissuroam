"""What each half metre of Riga's ground is, for the tools that lay it, plant it and stand trees on it (cover.py, green.py, trees.py).

    import land; L = land.Land(); q = L.look(sx, sz)

The streets are street.py's, the green and the fields OpenStreetMap's where somebody drew them; between those the air photo tells: what is green
in the infrared is lawn, what is pale and warm sand or gravel, brown bare earth, the rest a paved yard. Under a tree's crown (the laser scan's top/)
the photo shows leaves, not the ground: there it is what lies round the crown. Under a bridge it shows the bridge: there it is what lies on both
sides of it, but where no light comes down grass is bare earth (under.py; street.py's own outlines go on below).
"""
import json
import math
import os
import pickle
import sys

import cv2
import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import hollow  # noqa: E402
import osm  # noqa: E402
import photo  # noqa: E402
import under  # noqa: E402

GRASS, PAVED, GRAVEL, EARTH, WATER = 0, 1, 2, 3, 4                    # (what a wheel meets: src/world/data.js)
R = 0.5                                                               # m a cell
CENTRE = (700, 100, 2100)                                             # (street.py's CORE)
PAD = 16                                                              # m looked at round a square
MAT = dict(asphalt=PAVED, pavers=PAVED, setts=PAVED, slabs=PAVED, concrete=PAVED, gravel=GRAVEL, earth=EARTH, grass=GRASS)
# a tag's word -> what the land is
KIND = {'grass': 'lawn', 'village_green': 'lawn', 'flowerbed': 'bed', 'garden': 'garden', 'park': 'park', 'recreation_ground': 'park', 'dog_park': 'park', 'cemetery': 'graves', 'allotments': 'plots', 'plant_nursery': 'plots',
        'orchard': 'plots', 'forest': 'wood', 'wood': 'wood', 'scrub': 'scrub', 'shrubbery': 'bushes', 'meadow': 'meadow', 'grassland': 'meadow', 'heath': 'meadow', 'fell': 'meadow', 'pasture': 'meadow', 'farmland': 'field',
        'wetland': 'wet', 'beach': 'sand', 'sand': 'sand', 'shingle': 'sand', 'beach_resort': 'sand', 'pitch': 'pitch', 'track': 'pitch', 'playground': 'play', 'golf_course': 'golf', 'railway': 'rails', 'brownfield': 'waste', 'greenfield': 'meadow',
        'construction': 'site', 'landfill': 'waste', 'quarry': 'site', 'garages': 'yard', 'industrial': 'yard', 'commercial': 'yard', 'retail': 'yard', 'residential': 'home', 'farmyard': 'home', 'nature_reserve': None, 'water': 'water'}
OUT_OF_DATE = {1549896177}                                # (called a building site since this year; the photo, the lanes and the cars show a shopping centre's tarmac car park, Krasta iela)
HOARDING = {1549896178}                                   # (that site's fence of sheets, round the same car park)
TARMAC = [[[1060, 2712], [1074, 2712], [1100, 2744], [1121, 2768], [1138, 2779], [1113, 2790], [1110, 2781], [1100, 2765], [1090, 2753], [1077, 2737]],      # (what the photo takes for sand and is hard: the bus turning place at the end of Lucavsalas iela;
          [[1340, -1942], [1364, -1930], [1416, -1908], [1452, -1890], [1480, -1880], [1492, -1872], [1478, -1852], [1449, -1865], [1426, -1811], [1420, -1804], [1416, -1809], [1424, -1830], [1419, -1831],
           [1434, -1866], [1430, -1874], [1420, -1884], [1400, -1896], [1384, -1896], [1363, -1896], [1360, -1900], [1340, -1919]]]                             # the light slabs round the big arena's front)
ORDER = ['home', 'yard', 'site', 'waste', 'rails', 'field', 'park', 'golf', 'graves', 'plots', 'meadow', 'wood', 'wet', 'scrub', 'garden', 'lawn', 'pitch', 'play', 'sand', 'bushes', 'bed', 'water']
SOFT = {'gravel': GRAVEL, 'fine_gravel': GRAVEL, 'compacted': GRAVEL, 'unpaved': GRAVEL, 'pebblestone': GRAVEL, 'sand': GRAVEL, 'ground': EARTH, 'dirt': EARTH, 'earth': EARTH, 'mud': EARTH, 'clay': GRAVEL, 'grass': GRASS, 'artificial_turf': GRASS, 'grass_paver': GRASS,
        'asphalt': PAVED, 'paved': PAVED, 'concrete': PAVED, 'paving_stones': PAVED, 'tartan': PAVED, 'acrylic': PAVED, 'rubber': PAVED, 'wood': PAVED, 'metal': PAVED, 'concrete:plates': PAVED, 'sett': PAVED}
GREENS = ('park', 'garden', 'lawn', 'bed', 'bushes', 'meadow', 'wood', 'scrub', 'graves', 'plots', 'golf', 'field', 'wet')


def ok(g):
    return g if shapely.is_valid(g) else shapely.make_valid(g)


def polys(g, least=0.0):
    return [p for p in shapely.get_parts(shapely.get_parts([g])) if p.geom_type == 'Polygon' and p.area > least]


def fill(m, shapes, x0, z0, v, r=R):
    """Shapes painted into a raster of r m a cell, their holes left as they were."""
    for p in shapes:
        cs = [np.round((shapely.get_coordinates(c) - (x0, z0)) / r * 256 - 128).astype('int32') for c in (p.exterior, *p.interiors)]
        cv2.fillPoly(m, cs, v, cv2.LINE_8, 8)


def canopy(x0, z0, n):
    """How high what grows stands over the ground, metres, a metre a cell."""
    out = np.zeros((n, n), 'float32')
    e0, e1, n0, n1 = C.E0 + x0, C.E0 + x0 + n, C.N0 - z0 - n, C.N0 - z0
    for e in range(int(e0 // 1000), int((e1 - 1) // 1000) + 1):
        for k in range(int(n0 // 1000), int((n1 - 1) // 1000) + 1):
            f = C.work('top', f'{e}_{k}.npy')
            if not os.path.exists(f):
                continue
            a = np.load(f, mmap_mode='r')
            i, j = int(C.N0 - (k + 1) * 1000 - z0), int(e * 1000 - C.E0 - x0)
            r0, r1, c0, c1 = max(i, 0), min(i + 1000, n), max(j, 0), min(j + 1000, n)
            if r1 > r0 and c1 > c0:
                out[r0:r1, c0:c1] = a[r0 - i:r1 - i, c0 - j:c1 - j] / 100.0
    return out


def crowns(top):
    """The scan's plants without its single cells: a wall's edge, a wire, a pole. Metres high where a crown is."""
    t = np.where(top > cv2.medianBlur(top, 3) + 5, 0, top)
    m = cv2.morphologyEx((t > 1.8).astype('uint8'), cv2.MORPH_OPEN, np.ones((2, 2), 'uint8'))
    near = cv2.blur((t > 1.8).astype('float32'), (5, 5))
    return np.where((m > 0) & (near > 0.36), t, 0)


class Area:
    """A piece of the map: its shape, what it is (KIND), its words."""
    __slots__ = ('g', 'k', 't', 'a')

    def __init__(self, g, k, t):
        self.g, self.k, self.t, self.a = g, k, t, g.area


def areas():
    d = osm.read()
    out = []

    def add(g, t):
        for key in ('natural', 'landuse', 'leisure', 'golf'):
            k = KIND.get(t.get(key, ''))
            if k and t.get('indoor') != 'yes' and not t.get('building') and t.get('location') != 'roof':
                g = ok(g)
                if g.area > 0.8:
                    out.append(Area(g, k, t))
                return
    for p, t, i in d['w']:
        if i not in OUT_OF_DATE and len(p) > 3 and np.hypot(*(p[0] - p[-1])) < 0.05 and t.get('natural') != 'tree_row':
            add(shapely.Polygon(p), t)
    for o, n, t, _ in d['r']:
        if any(k in t for k in ('landuse', 'natural', 'leisure')) and o:
            g = shapely.union_all([ok(shapely.Polygon(q)) for q in o if len(q) > 3])
            h = [ok(shapely.Polygon(q)) for q in n if len(q) > 3]
            add(shapely.difference(g, shapely.union_all(h)) if h else g, t)
    # (a wood of thousands of hectares in blocks, or every square asks after all of it)
    cut = []
    for a in out:
        x0, z0, x1, z1 = a.g.bounds
        if max(x1 - x0, z1 - z0) < 1600:
            cut.append(a)
            continue
        for x in np.arange(math.floor(x0 / 1280) * 1280, x1, 1280):
            for z in np.arange(math.floor(z0 / 1280) * 1280, z1, 1280):
                for p in polys(ok(shapely.intersection(a.g, shapely.box(x, z, x + 1280, z + 1280))), 1):
                    q = Area(p, a.k, a.t)
                    q.a = a.a
                    cut.append(q)
    return cut, d


class Land:
    def __init__(self, streets=None):
        W = os.path.join(C.SRC, 'work')
        self.areas, self.osm = areas()
        self.areas.sort(key=lambda a: (ORDER.index(a.k), -a.a))
        self.tree = shapely.STRtree([a.g for a in self.areas])
        f = streets or f'{W}/street.pkl'
        if not os.path.exists(f):
            print('no', f, ': the part that is there')
            f = f'{W}/street-part.pkl'
        self.street = pickle.load(open(f, 'rb'))
        self.sg = np.array([s['g'] for s in self.street] + [None], object)[:-1]
        self.stree = shapely.STRtree(self.sg)
        H = pickle.load(open(f'{W}/houses.pkl', 'rb'))
        self.houses = [h for h in H if not h.get('open')]
        self.hg = np.array([h['g'] for h in self.houses] + [None], object)[:-1]
        self.htree = shapely.STRtree(self.hg)
        net = pickle.load(open(f'{W}/net.pkl', 'rb'))
        w = [net['sea']] + [g for _, g in net['ponds']]
        self.water = [q for g in w for p in polys(g) for q in (polys(p) if max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) < 1500 else
                      [c for x in np.arange(p.bounds[0], p.bounds[2], 1000) for z in np.arange(p.bounds[1], p.bounds[3], 1000) for c in polys(ok(shapely.intersection(p, shapely.box(x, z, x + 1000, z + 1000))))])]
        self.wtree = shapely.STRtree(self.water)
        self.decks = np.array([shapely.LineString(d['pts'][:, :2]).buffer(float(np.max(d['hw'])) + 0.8, cap_style='flat') for d in net['decks'] if len(d['pts']) > 1] + [None], object)[:-1]
        self.dtree = shapely.STRtree(self.decks)
        tram = [shapely.LineString(p) for p, t, _ in self.osm['w'] if t.get('railway') in ('tram', 'rail', 'light_rail', 'siding', 'yard') and len(p) > 1 and t.get('tunnel') != 'yes']
        self.rails = np.array(tram + [None], object)[:-1]
        self.railtree = shapely.STRtree(self.rails)
        self.under = under.Under()                                 # (the bridges as the game has them)
        self.track = shapely.Polygon(json.load(open(os.path.join(C.HERE, 'track.json')))).buffer(0)       # (the race track's own ground)

    def clear(self):
        """Where nothing of the city's is laid or planted: the race track, and what a landmark has ground of its own on (src/world/riga/plan.json `clear`)."""
        f = os.path.join(C.ROOT, 'src', 'world', 'riga', 'plan.json')
        plan = json.load(open(f)) if os.path.exists(f) else {}
        own = [shapely.make_valid(shapely.Polygon(np.reshape(c, (-1, 2)))) for k, v in plan.items() if not k.startswith('cars_') for c in v.get('clear', [])]      # (a car place's rings only take trees away)
        return self.track, shapely.union_all(own) if own else shapely.Polygon()

    def look(self, sx, sz, pad=PAD):
        """A square with what lies `pad` m round it: `kind` (GRASS ...), a cell of R; `sure` where a map or the photo says it, not what lies beside; `crown` metres high."""
        q = type('Look', (), {})()
        q.x0, q.z0 = C.G0 + sx * C.S - pad, C.G0 + sz * C.S - pad
        m = C.S + 2 * pad
        n = int(m / R)
        b = shapely.box(q.x0, q.z0, q.x0 + m, q.z0 + m)
        ras = lambda shapes, v=1: self.paint(shapes, q.x0, q.z0, n, v)
        cir, rgb = photo.crop('cir', *b.bounds, n), photo.crop('rgb', *b.bounds, n)
        q.cir, q.rgb = cir, rgb
        top = canopy(q.x0, q.z0, m)
        q.top = crowns(top)
        crown = cv2.resize(q.top, (n, n), interpolation=cv2.INTER_NEAREST)
        over = cv2.dilate((crown > 2.2).astype('uint8'), np.ones((3, 3), 'uint8')) > 0
        q.crown = crown
        i = self.stree.query(b, predicate='intersects')
        late = dict(path=0, stairs=1, cycle=2, walk=3, square=4, lot=5, drive=6, isle=7)
        lain = {k: self.under.lies(self.street[k]) for k in i.tolist()}          # (no pavement hangs on a dam's bank: grass there)
        lean = [shapely.difference(ok(self.sg[k]), ok(g)) if g is not None else self.sg[k] for k, g in lain.items() if g is not self.sg[k]]
        q.street = [{**self.street[k], 'g': g} for k, g in sorted(lain.items(), key=lambda v: late.get(self.street[v[0]]['role'], 3)) if g is not None]
        hs = self.htree.query(b, predicate='intersects')
        house = ras([p for k in hs for p in polys(self.hg[k])]) > 0
        house &= ~hollow.at(q.x0, q.z0, m)                         # (where a house's outline is wider than the house: a yard, a forecourt)
        wet = ras([self.water[k] for k in self.wtree.query(b, predicate='intersects')]) > 0
        road = np.zeros((n, n), 'uint8')
        own = shapely.union_all([g for g in self.under.bare() if shapely.intersects(g, b)])        # (the bridge's own tarmac in the photo)
        for s in q.street:
            g = shapely.difference(ok(shapely.intersection(ok(s['g']), b.buffer(5))), own) if s['role'] == 'drive' and not own.is_empty and shapely.intersects(s["g"], own) else s['g']
            fill(road, polys(g), q.x0, q.z0, MAT.get(s['mat'], PAVED) + 1)
        fill(road, [p for g in self.under.tails() if shapely.intersects(g, b) for p in polys(g)], q.x0, q.z0, 0)      # (what goes up onto a bridge is not on the ground under its end)
        fill(road, [p for g in self.under.on if shapely.intersects(g, b) for p in polys(g)], q.x0, q.z0, PAVED + 1)
        a = [self.areas[k] for k in np.sort(self.tree.query(b, predicate='intersects'))]
        q.areas = a
        word = np.zeros((n, n), 'uint8')                           # (the number of the last area's kind over a cell, in ORDER)
        hard = np.zeros((n, n), 'uint8')                           # (a field's own surface + 1)
        for v in a:
            fill(word, polys(v.g), q.x0, q.z0, ORDER.index(v.k) + 1)
            if v.k in ('pitch', 'play'):
                s = SOFT.get(v.t.get('surface', '').split(';')[0])
                if s is None and v.k == 'pitch':
                    sport = v.t.get('sport', '')
                    s = GRASS if any(w in sport for w in ('soccer', 'football', 'rugby', 'cricket', 'baseball', 'field_hockey', 'archery')) else GRAVEL if 'beach' in sport or 'equestrian' in sport or 'motocross' in sport else None
                if s is not None:
                    fill(hard, polys(v.g), q.x0, q.z0, s + 1)
        for v in a:
            if v.k in ('lawn', 'bed'):
                fill(hard, polys(v.g), q.x0, q.z0, 0)
        fill(hard, [p for p in map(shapely.Polygon, TARMAC) if shapely.intersects(p, b)], q.x0, q.z0, PAVED + 1)
        q.word = word
        is_ = lambda *k: np.isin(word, [ORDER.index(w) + 1 for w in k])
        # ---- the photo's word where nothing stands over the ground
        N, Rd = (cv2.GaussianBlur(cir[..., k].astype('float32'), (0, 0), 1.0) for k in (0, 1))
        nd = (N - Rd) / (N + Rd + 8)
        c = cv2.GaussianBlur(rgb.astype('float32'), (0, 0), 1.6)
        warm, lum = c[..., 0] - c[..., 2], c.mean(2)
        k = np.full((n, n), PAVED, 'uint8')
        # (the centre is paved: a pale warm place there is a pavement or a quay in the sun)
        town = np.hypot(q.x0 + (np.arange(n) + 0.5) * R - CENTRE[0], (q.z0 + (np.arange(n)[:, None] + 0.5) * R - CENTRE[1])) < CENTRE[2]
        k[(warm > np.where(town, 24, 6)) & (lum > 128)] = GRAVEL
        k[(warm > np.where(town, 16, 5)) & (lum <= 128) & (lum > 62)] = EARTH
        k[nd > 0.075] = GRASS
        # (deep in a house's shadow the photo has next to no light: unsure)
        dim = lum < 42
        seen = ~(over | house | wet | (road > 0) | (dim & (nd < 0.075)) | (rgb.max(2) == 0))
        u = q.under = self.under.look(q.x0, q.z0, n, R, 1.0)       # (a metre more: the photo leans a bridge's edge that far)
        if u is not None:
            seen &= ~(u.und | u.dam)
        q.pale = (warm > 4) & (lum > 140) & (nd < 0.03) & ~over
        # ---- under the crowns and in the dark: what lies round about
        near, far = {}, {}
        sm = lambda v, s: cv2.GaussianBlur(v.astype('float32'), (0, 0), s)
        w1, w2 = sm(seen, 5), sm(seen, 14)
        for v in (GRASS, PAVED, GRAVEL, EARTH):
            near[v], far[v] = sm(seen & (k == v), 5), sm(seen & (k == v), 14)
        rank = np.stack([near[v] / np.maximum(w1, 0.02) * np.minimum(w1 / 0.15, 1) + 0.35 * far[v] / np.maximum(w2, 0.02) + (0.12 if v == GRASS else 0) for v in (GRASS, PAVED, GRAVEL, EARTH)])
        guess = rank.argmax(0).astype('uint8')
        if u is not None:                                          # (under a bridge of 30 m: from both its sides, never a yard but where nearly all of it is one)
            j = cv2.INTER_AREA, cv2.INTER_LINEAR
            low = lambda v: cv2.resize(v.astype('float32'), (n // 4, n // 4), interpolation=j[0])
            w3, w4 = (cv2.GaussianBlur(low(seen), (0, 0), v) for v in (4, 11))
            wide = np.stack([cv2.resize(cv2.GaussianBlur(low(seen & (k == v)), (0, 0), 4) / np.maximum(w3, 0.01) * np.minimum(w3 / 0.1, 1) + 0.3 * cv2.GaussianBlur(low(seen & (k == v)), (0, 0), 11) / np.maximum(w4, 0.004),
                                        (n, n), interpolation=j[1]) * (0.6 if v == PAVED else 1) + (0.02 if v == EARTH else 0) for v in (GRASS, PAVED, GRAVEL, EARTH)])
            guess = np.where(u.und | u.dam, wide.argmax(0), guess).astype('uint8')
            guess[(guess == PAVED) & u.und & (wide[1] < 0.66) & ~town] = GRAVEL          # (what is grey round a bridge of the suburbs is trodden ground more often than a yard: no kerb, no slab goes on in there)
        k = np.where(seen, k, guess)
        # ---- somebody drew it: green is green, but where the photo shows it bare in a wide patch
        green = is_(*GREENS)
        bare = cv2.morphologyEx((seen & (nd < 0.03) & ((k == GRAVEL) | (k == EARTH))).astype('uint8'), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
        yard = cv2.morphologyEx((seen & (nd < 0.02) & (k == PAVED)).astype('uint8'), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
        loose = is_('park', 'meadow', 'wood', 'scrub', 'plots', 'field', 'graves', 'golf', 'wet', 'garden')
        k = np.where(green & ~(bare & loose) & ~(yard & is_('park', 'graves', 'plots', 'meadow', 'garden')), GRASS, k)
        k = np.where(is_('sand') & (nd < 0.12), GRAVEL, k)
        k = np.where(is_('sand') & (nd >= 0.12), GRASS, k)
        k = np.where(is_('rails', 'site', 'waste') & (k == PAVED), GRAVEL, k)
        k = np.where(is_('home') & (k == EARTH) & ~bare, GRASS, k)                   # (a kitchen garden's narrow beds)
        k = np.where(hard > 0, hard - 1, k)
        k = cv2.medianBlur(k.astype('uint8'), 5)
        q.hard = hard
        # small spots go to what lies round them (a pale warm one of a hundred metres in a yard is old concrete in the sun, not gravel)
        laid = (hard > 0) | is_('sand')
        for v, least in ((GRAVEL, 120), (EARTH, 60), (PAVED, 16), (GRASS, 6)):
            nn, lab, st, _ = cv2.connectedComponentsWithStats((k == v).astype('uint8'), connectivity=4)
            small = (st[lab, cv2.CC_STAT_AREA] < least / R ** 2) & (k == v) & ~laid
            if small.any():
                r = np.stack([np.where(u == v, -1.0, sm((k == u) & ~small, 3)) for u in (GRASS, PAVED, GRAVEL, EARTH)])
                k = np.where(small, r.argmax(0), k).astype('uint8')
        if u is not None:                                          # (grass thins out where the sky is gone: a stride in under a low bridge, further under a high one, its edge ragged)
            jj, ii = np.indices((n, n), 'float32')
            jj, ii = jj * R + q.z0, ii * R + q.x0
            rag = 0.7 * np.sin(ii * 0.83 + 1.7 * np.sin(jj * 0.31)) + 0.6 * np.sin(jj * 0.97 + 1.3 * np.sin(ii * 0.43)) + 0.35 * np.sin(ii * 2.3 + jj * 1.9)
            k = np.where(u.und & (k == GRASS) & (u.deep - 1.0 + rag > 1.6 + 0.4 * np.clip(u.clear, 0, 14)), EARTH, k).astype('uint8')
            k = np.where(u.und & (u.clear < under.LOW), PAVED, k).astype('uint8')     # (it lies on the ground there: what a wheel at its very end feels is tarmac)
        q.free = k                                                 # (with no street, house or water laid over it)
        if lean:
            k = np.where(ras([p for g in lean for p in polys(g)]) > 0, GRASS, k)
        if u is not None and (steep := self.under.bank(q.x0, q.z0, n, R)) is not None:
            k = np.where(steep & ~u.und & ~u.dam, GRASS, k)
        q.kind = np.where(wet, WATER, np.where(road > 0, road - 1, k)).astype('uint8')
        q.road, q.house, q.wet, q.nd, q.lum, q.warm = road, house, wet, nd, lum, warm
        q.m, q.n, q.box, q.is_ = m, n, b, is_
        return q

    @staticmethod
    def paint(shapes, x0, z0, n, v=1):
        m = np.zeros((n, n), 'uint8')
        fill(m, shapes, x0, z0, v)
        return m


if __name__ == '__main__':
    # pictures of what it made of a square: python3 -I tools/riga/land.py DIR sx_sz ...
    L = Land()
    col = np.array([[90, 190, 80], [120, 120, 128], [120, 200, 225], [60, 100, 150], [200, 120, 50]], 'uint8')
    for s in sys.argv[2:]:
        q = L.look(*map(int, s.split('_')))
        im = col[q.kind]
        im[q.house] = (60, 50, 60)
        im = np.where(((q.road > 0) & ~q.house)[..., None], (im * 0.75).astype('uint8'), im)
        im = np.where((q.crown > 2.2)[..., None], cv2.addWeighted(im, 0.8, np.full_like(im, (40, 110, 30)), 0.2, 0), im)
        cv2.imwrite(os.path.join(sys.argv[1], f'land_{s}.jpg'), np.concatenate([q.rgb[..., ::-1], q.cir[..., ::-1], im], 1), [cv2.IMWRITE_JPEG_QUALITY, 88])
