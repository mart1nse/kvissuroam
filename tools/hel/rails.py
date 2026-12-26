"""Helsinki's railway, metro and tram lines for src/world/hel/rails.js: public/data/hel/rails.json.

    python3 tools/hel/rails.py         (3 minutes; after osm.py, roads.py, ground.py, houses.py and furniture.py)

Where every track runs is OpenStreetMap's (c OpenStreetMap contributors, ODbL); what a tram's lies in, asphalt, setts, grass, concrete or
gravel, is the city's register of its streets (YLRE), looked up every 4 m. No tunnels, nothing in the Thunder circuit's ground nor where its
own thread has the metro (THEIRS). What it writes, lengths in decimetres and heights in centimetres unless said:

  t   a track a list: its kind, then its points, each from the one before
        1 a main line, 2 a yard's or a siding, 3 the metro's, 4 a tram's in asphalt, 5 in setts, 6 in grass, 7 in concrete, 8 on ballast;
        + 16 where it goes over a street's own bridge (the game's deck says how high)
  b   a bridge of the line's own: the track's number, from where to where along it, the sides that have a railing (1 its left, 2 its right), where along it its
        piers stand, and its heights every 10 m or less, evenly
  m   the railway's masts and portals, c its wire, as Tapa's (tools/tapa/rails.py)
  s   the trams' wire: x, z, how high over the track it is held (cm), and the next: a length from one holder to the next
  h   what holds it: x0, z0, y0, x1, z1, y1 (cm over the sea): a wire across the street, from a house's wall or a pole to the other side's
  p   the poles that stand for it: x, z, y (their top, cm over the sea), 1 with an arm of its own (then the way it reaches, thousandths of a radian, and how far)
"""
import json
import math
import os
import pickle
import sys

import numpy as np
import rasterio.features
import shapely
from affine import Affine
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point
from shapely.ops import linemerge, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import crown  # noqa: E402
import furniture  # noqa: E402
import ground  # noqa: E402
import osm  # noqa: E402
import street  # noqa: E402

MAIN, YARD, METRO, ASPHALT, SETTS, GRASS, CONCRETE, BALLAST, DECK = 1, 2, 3, 4, 5, 6, 7, 8, 16
KINDS = ('rail', 'tram', 'light_rail', 'subway')
THEIRS = shapely.box(1257, 7700, 1858, 8060)              # (the metro's viaduct, station and train of src/world/hel/metro.js)
WIRE = 5.5                                                # (the trams' wire over their rails)
MIDDLE = 3.6                                              # (on a street's bridge: a pole stands between two tracks that lie further apart than this)


def material(L, points):
    """What a tram's track lies in at some points: one of the kinds above, by the register's own words (its layer L)."""
    out = np.full(len(points), 0)
    i, j = L.tree.query(shapely.points(points), predicate='within')
    for a, b in zip(i, j):
        m, big, small = L.p['materiaali'][b] or '', L.p['paatyyppi'][b], L.p['alatyyppi'][b] or ''
        k = 0
        if m.startswith(('Nurmikivi', 'Istutusalue', 'Kivillä')) or big == 'Nurmikot ja niityt':
            k = GRASS
        elif m.startswith(('Sepeli', 'Sora', 'Murske', 'Kivituhka')):
            k = BALLAST
        elif m.startswith(('Betoni', 'Reikäkivi')):
            k = CONCRETE
        elif street.laid(m) in (street.SETTS, street.STONE):
            k = SETTS
        elif street.laid(m) is not None or big == 'Ajorata':
            k = ASPHALT
        if k and (not out[a] or big == 'Ajorata'):
            out[a] = k
    return out


def runs(v):
    """A list of equal values as (from, to, value)."""
    e = np.flatnonzero(np.diff(v)) + 1
    return [(a, b, v[a]) for a, b in zip(np.r_[0, e], np.r_[e, len(v)])]


def smooth(k, w=4):
    """The kind most of its neighbours have; what nobody knows is its neighbours'."""
    out = k.copy()
    for i in range(len(k)):
        q = k[max(i - w, 0):i + w + 1]
        n = np.bincount(q, minlength=9)
        n[0] = 0
        out[i] = n.argmax() if n.sum() else 0
    return out


def lines(g):
    return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > 3]


def cut(g, a, b):
    return shapely.ops.substring(g, a, b)


class Net:
    def __init__(self):
        O = osm.read()
        self.nodes, self.streets = O['n'], C.layer('ylre')
        land = unary_union([C.box(*s) for s in C.squares()]).buffer(-1)
        keep = json.load(open(os.path.join(C.HERE, 'keep.json')))
        thunder = unary_union([shapely.Polygon(k['ring'], k.get('holes') or []) for k in keep]).buffer(0.4)
        self.off = thunder
        shapely.prepare(land)
        by, self.bridges = {}, {}
        for p, t in O['w']:
            k = t.get('railway')
            if k not in KINDS or len(p) < 2 or t.get('tunnel') in ('yes', 'building_passage') or t.get('gauge') == '600':
                continue
            g = LineString(np.asarray(p, float)[:, :2])
            if not g.intersects(land):
                continue
            g = g.intersection(land)
            if k == 'subway':
                g = g.difference(THEIRS)
            if k in ('tram', 'light_rail'):
                g = g.difference(thunder)
            c = {'rail': YARD if t.get('service') else MAIN, 'subway': METRO}.get(k, ASPHALT)
            wired = t.get('electrified') == 'contact_line'
            by.setdefault((c, wired and k == 'rail'), []).extend(lines(g))
            if t.get('bridge') and t.get('bridge') != 'no':
                self.bridges.setdefault(c, []).extend(lines(g))
        self.tracks = []
        for (c, wired), l in sorted(by.items()):
            m = linemerge(unary_union(l))
            self.tracks += [(c, wired, g) for g in lines(m)]
        print(len(self.tracks), 'tracks', {c: round(sum(g.length for k, _, g in self.tracks if k == c) / 1000, 1) for c in (1, 2, 3, 4)}, 'km')
        net = pickle.load(open(os.path.join(C.SRC, 'work', 'net.pkl'), 'rb'))
        self.decks = net['decks']
        self.deck = shapely.STRtree([LineString(np.asarray(d['pts'])[:, :2]).buffer(float(np.max(d['hw'])), cap_style='flat') for d in self.decks])
        own = [(LineString(np.asarray(d['pts'])[:, :2]), float(np.max(d['hw']))) for d in self.decks if d['name'] in crown.NAMES or any(Point(d['pts'][len(d['pts']) // 2, :2]).distance(Point(q[0])) < 15 for q in crown.WIDE)]
        self.crown = unary_union([g.buffer(w) for g, w in own])
        self.tops = unary_union([g.buffer(w, cap_style='flat') for g, w in own])
        self.near = cKDTree(np.concatenate([np.asarray(d['pts'])[:, :2] for d in self.decks]))
        self.neary = np.concatenate([np.asarray(d['pts'])[:, 2] for d in self.decks])
        self.G = ground.Ground(np.load(f'{ground.WORK}/ground.npy', mmap_mode='r'))

    def y(self, p):
        return self.G.at(np.asarray(p, float).reshape(-1, 2))


def spans(N, c, g):
    """Where a track goes over something: (from, to, on a street's own deck?)."""
    B = N.bridges.get(c)
    if not B:
        return []
    top = c == ASPHALT                                      # (a tram's goes on a street's bridge, whose deck reaches past what OpenStreetMap calls the bridge)
    if not hasattr(N, 'btree'):
        N.btree = {}
    T = N.btree.setdefault(c, shapely.STRtree(B))
    s = np.arange(0, g.length + 0.01, 2.0)
    p = shapely.line_interpolate_point(g, s)
    i, _ = T.query(p, predicate='dwithin', distance=0.25)
    on = np.zeros(len(s), int)
    on[i] = 1
    if top:
        new = shapely.contains(N.tops, p) if g.intersects(N.tops) else np.zeros(len(s), bool)
        q, d = N.deck.query(p[on > 0], predicate='within')
        for j in np.flatnonzero(np.bincount(d, minlength=1) >= 4):      # (the decks it is carried by, from end to end)
            new |= shapely.contains(N.deck.geometries[j], p)
        on[new] = 1
    if not on.any():
        return []
    i, _ = N.deck.query(p, predicate='within')
    over = np.zeros(len(s), int)
    over[i] = 1
    if top:                                                # (each stretch over them whole and by itself, and what OpenStreetMap has past a deck's end lies on the street)
        on = np.where(new, 2, on)
        R = runs(on)
        for e, (a, b, v) in enumerate(R):
            if v == 1 and b - a <= 12 and any(0 <= f < len(R) and R[f][2] == 2 for f in (e - 1, e + 1)):
                on[a:b] = 0
    out = []
    for a, b, v in runs(on):
        if not v:
            continue
        e = 2 if v == 2 else 1                             # (a street's bridge: a metre on over its ends, or the rails lie under its edge; there they take whichever is higher)
        lo, hi = max(s[a] - e, 0), min(s[b - 1] + e, g.length)
        out.append((lo, hi, v == 2 or over[a:b].mean() > 0.55))
    return out


def heights(N, g, lo, hi):
    """A bridge of the railway's own: its line from the ground before it to the ground after it, or that of the street's bridge beside it."""
    P = lambda s: np.array(g.interpolate(float(np.clip(s, 0, g.length))).coords[0])
    n = max(1, math.ceil((hi - lo) / 10))
    at = np.linspace(lo, hi, n + 1)
    pts = np.array([P(s) for s in at])
    end = lambda s, way: float(np.max(N.y([P(s + way * d) for d in (2, 4, 6, 8, 10)])))
    y0, y1 = end(lo, -1), end(hi, 1)
    if lo < 3:
        y0 = None
    if hi > g.length - 3:
        y1 = None
    d, i = N.near.query(pts)
    if hi - lo > 200 and np.median(d) < 16:                # (a long one beside a street's: as high as that)
        y = N.neary[i]
        return np.interp(at, at, np.convolve(np.pad(y, 2, 'edge'), np.ones(5) / 5, 'valid')) if len(y) > 5 else y
    if y0 is None and y1 is None:
        y0 = y1 = float(np.max(N.y(pts)))
    y0, y1 = (y1 if y0 is None else y0), (y0 if y1 is None else y1)
    y = y0 + (y1 - y0) * (at - lo) / max(hi - lo, 1)
    return np.maximum(y, N.y(pts))


# ---------------------------------------------------------------------------- what the wires hang from

def level(N, k, h, up, B, s):
    """How high the ground, or the bridge, is under a track at s."""
    p = h.interpolate(s)
    for a, b, y, P, Q in B:
        if a <= s <= b:
            return float(np.interp(s, np.linspace(P, Q, len(y)), y))
    if up:
        d, i = N.near.query([p.x, p.y])
        if d < 15:
            return float(N.neary[i])
    return float(N.y([[p.x, p.y]])[0])


class Free:
    """Where a pole can stand in a map square: off the carriageways, the houses, the bridges and the tracks."""

    def __init__(self, rails):
        furniture.CITY = furniture.City()
        self.W, self.rails, self.sq = furniture.CITY, rails, {}

    def __call__(self, x, z):
        q = int((x - C.G0) // C.S), int((z - C.G0) // C.S)
        if q not in self.sq:
            R, N, PAD = furniture.R, furniture.N, furniture.PAD
            x0, z0 = C.G0 + q[0] * C.S - PAD, C.G0 + q[1] * C.S - PAD
            box, T = shapely.box(x0, z0, x0 + N * R, z0 + N * R), Affine(R, 0, x0, 0, R, z0)
            ras = lambda g: rasterio.features.rasterize([(v, 1) for v in g], out_shape=(N, N), transform=T, dtype='uint8') > 0 if len(g) else np.zeros((N, N), bool)
            W, D = self.W, furniture.drawn(q, 'drive', x0, z0, R, N)
            H = ras(W.houses.geometries[W.houses.query(box)])
            X = ras(W.decks.geometries[W.decks.query(box)]) | ras([W.keep] if W.keep.intersects(box) else []) | ras(self.rails.geometries[self.rails.query(box)])
            out = ~X
            for m, far in ((D, 0.5), (H, 0.4)):
                if m.any():
                    out &= distance_transform_edt(~m) * R >= far
            self.sq[q] = (out, x0, z0, R, N)
        out, x0, z0, R, N = self.sq[q]
        return bool(out[min(int((z - z0) / R), N - 1), min(int((x - x0) / R), N - 1)])


def turn(h, s, d=6.0):
    """How sharply a line bends at s: radians a metre."""
    a, b, c = (np.array(h.interpolate(float(np.clip(q, 0, h.length))).coords[0]) for q in (s - d, s, s + d))
    u, v = b - a, c - b
    if np.hypot(*u) < 1 or np.hypot(*v) < 1:
        return 0.0
    return abs(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)) / d


def way(h, s):
    a, b = (np.array(h.interpolate(float(np.clip(q, 0, h.length))).coords[0]) for q in (s - 1.5, s + 1.5))
    d = b - a
    return d / (np.hypot(*d) or 1.0)


def trams(N, kept, out):
    """The trams' wires: a holder every 27 m, closer in a bend, each for all the tracks that lie together there."""
    L = [(i, *q) for i, q in enumerate(kept) if q[0] >= ASPHALT]
    tree = shapely.STRtree([q[3] for q in L])
    free = Free(shapely.STRtree([q[3].buffer(1.75, cap_style='flat') for q in L] + [q[2].buffer(2.6) for q in kept if q[0] < ASPHALT]))
    tall = [(h['g'], float(h['h'] or 0), float(h['y'] or 0)) for h in furniture_houses() if float(h['h'] or 0) > 6.5]
    walls = shapely.STRtree([shapely.boundary(g) for g, _, _ in tall])
    held = {q[0]: [] for q in L}
    P, H = [], []
    count = dict(wall=0, pole=0, arm=0, none=0)

    def across(x, z, n, reach=9.0):
        """The tracks a line across meets that run the same way: (metres along n, track, place on it)."""
        a, b = (x - n[0] * reach, z - n[1] * reach), (x + n[0] * reach, z + n[1] * reach)
        g, r = LineString([a, b]), []
        for j in tree.query(g, predicate='intersects'):
            i, h = L[j][0], L[j][3]
            for q in shapely.get_parts(h.intersection(g)):
                if q.geom_type != 'Point':
                    continue
                s = h.project(q)
                if abs(way(h, s) @ np.array([-n[1], n[0]])) > 0.93:
                    r.append(((q.x - x) * n[0] + (q.y - z) * n[1], j, s))
        return sorted(r)

    def edge(x, z, n, o):
        """On a street's bridge: where its edge is, going along n from the track at o."""
        q = np.arange(o, o + 24, 0.5)
        p = shapely.points(x + n[0] * q, z + n[1] * q)
        d = N.deck.query(p[2], predicate='within')
        r = max((q[max(np.argmin(np.append(shapely.contains(N.deck.geometries[j], p), False)) - 1, 0)] for j in d), default=None)
        return None if r is None or r > o + 23 or r < o + 1.6 else r - 0.35

    def side(x, z, n, o, y, wall_only=False):
        """What a wire from the track at o is tied to, going along n (o its metres): ('wall'|'pole', metres, height over the sea) or nothing."""
        at = lambda q: (x + n[0] * q, z + n[1] * q)
        ray, best = LineString([at(o + 1.8), at(o + 21)]), None
        for j in walls.query(ray, predicate='intersects'):
            g, h, base = tall[j]
            for q in shapely.get_coordinates(shapely.boundary(g).intersection(ray)):
                d = (q[0] - x) * n[0] + (q[1] - z) * n[1]
                if best is None or d < best[0]:
                    best = (d, base + min(h - 1.0, 8.2))
        pole = None
        for q in np.arange(o + 2.0, o + 12.0, 0.5):
            if best and q > best[0] - 1.0:
                break
            if free(*at(q)):
                pole = q + 0.25
                break
        if best and best[1] > y + 6.2 and (pole is None or best[0] - o < 13 or best[0] - pole < 4.5):
            return 'wall', best[0], best[1]
        if pole is None:
            return None
        return 'pole', pole, y + 7.3

    for i, k, _, h, up, B in sorted(L, key=lambda q: -q[3].length):
        s, pos = 3.0, []
        while s < h.length:
            pos.append(s)
            r = max(turn(h, s + 4), turn(h, s + 9))
            s += float(np.clip(0.24 / max(r, 1e-4), 9, 27)) if r > 0.004 else 27.0
        for s in pos:
            if any(abs(s - q) < 7.5 for q, _ in held[i]):
                continue
            u = way(h, s)
            n = np.array([-u[1], u[0]])
            p = h.interpolate(s)
            A = across(p.x, p.y, n)
            m = min(range(len(A)), key=lambda e: abs(A[e][0]), default=None)
            if m is None:
                continue
            a = b = m
            while a > 0 and A[a][0] - A[a - 1][0] < 7:
                a -= 1
            while b + 1 < len(A) and A[b + 1][0] - A[b][0] < 7:
                b += 1
            A = A[a:b + 1]
            y = max(level(N, *(L[j][q] for q in (1, 3, 4, 5)), t) for _, j, t in A)
            lo, hi = A[0][0], A[-1][0]
            at = lambda q: (p.x + n[0] * q, p.y + n[1] * q)
            own = next((q for q in B if q[0] <= s <= q[1]), None)
            hold = []
            if own is not None:                               # (on a bridge of its own: a post on its edge)
                hold = [('arm', hi + 1.9, -1, hi - lo + 1.9)]
            else:
                gap = max(((A[e + 1][0] - A[e][0], (A[e + 1][0] + A[e][0]) / 2) for e in range(len(A) - 1)), default=(0, 0))
                loose = k in (GRASS, BALLAST, CONCRETE)
                if len(A) == 2 and (up and gap[0] > MIDDLE or gap[0] > 3.9 and free(*at(gap[1]))):      # (on a street's bridge: between its tracks, as on the Crown Bridges)
                    hold = [('arm', gap[1], 1, gap[0] / 2), ('arm', gap[1], -1, gap[0] / 2)]
                else:
                    r = side(p.x, p.y, n, hi, y)
                    l = side(p.x, p.y, -n, -lo, y)
                    if up:                                    # (on a street's bridge: poles in its own edges, none in the water beside it)
                        q, w = edge(p.x, p.y, n, hi), edge(p.x, p.y, -n, -lo)
                        r, l = ('pole', q, y + 7.3) if q else r, ('pole', w, y + 7.3) if w else l
                    d = lambda q, e: q[1] - e
                    if loose or not (l and r):
                        c = [(d(q, e), w, q[1] * -w) for q, e, w in ((r, hi, -1), (l, -lo, 1)) if q and q[0] == 'pole' and d(q, e) < 5.0]
                        if c:
                            f, w, o = min(c)
                            hold = [('arm', o, w, f + hi - lo)]
                    if not hold and l and r:
                        hold = [('span', -l[1], l, r[1], r)]
            if len(hold) == 2:                                # (one pole between two tracks holds both: not another a few metres on, from the next piece of the line)
                X, Z = at(hold[0][1])
                if any(math.hypot(X - q[0] / 10, Z - q[1] / 10) < 9 for q in P if q[3]):
                    continue
            if not hold:
                count['none'] += 1
                continue
            for q in hold:
                if q[0] == 'arm':
                    X, Z = at(q[1])
                    ang = math.atan2(n[1] * q[2], n[0] * q[2])
                    twin = q is not hold[0]
                    P.append([round(X * 10), round(Z * 10), round((y + 6.9) * 100), 2 if twin else 1, round(ang * 1000), round(q[3] * 10)])
                    count['arm'] += not twin
                else:
                    _, a, l, b, r = q
                    e = []
                    for o, t in ((a, l), (b, r)):
                        X, Z = at(o)
                        e += [round(X * 10), round(Z * 10), round(t[2] * 100)]
                        count[t[0]] += 1
                        if t[0] == 'pole':
                            P.append([round(X * 10), round(Z * 10), round((t[2] + 0.35) * 100), 0])
                    H.append(e)
            for _, j, t in A:
                held[L[j][0]].append((t, y))
    # the wire from holder to holder, and on over the ends to where the next piece of the track begins
    S = []
    for i, k, _, h, up, B in L:
        q = sorted(held[i])
        e = [0.0, *[t for t, _ in q], h.length]
        for a, b in zip(e, e[1:]):
            n = max(1, math.ceil((b - a) / 30))
            for j in range(n):
                s0, s1 = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
                if s1 - s0 < 0.3:
                    continue
                p, q_ = h.interpolate(s0), h.interpolate(s1)
                y0, y1 = level(N, k, h, up, B, s0) + WIRE, level(N, k, h, up, B, s1) + WIRE
                S.append([round(p.x * 10), round(p.y * 10), round(y0 * 100), round((q_.x - p.x) * 10), round((q_.y - p.y) * 10), round((y1 - y0) * 100)])
    out['s'], out['h'], out['p'] = S, H, P
    print('trams:', count, len(S), 'lengths of wire')


HALL = shapely.box(-330, 9440, -100, 9770)                 # (the Central Station's platforms: its own thing, src/world/hel/stations.js)


def railway(N, kept, out):
    """The railway's masts, and portals over tracks that lie together, every 60 m; and the wire between them."""
    L = [(i, *q) for i, q in enumerate(kept) if q[0] < METRO]
    tree = shapely.STRtree([q[3] for q in L])
    held = {q[0]: [] for q in L}
    masts = []

    for i, k, wired, h, up, B in sorted(L, key=lambda q: (q[1], -q[3].length)):
        if not wired:
            continue
        m = max(1, round(h.length / 60))
        for s in (np.arange(m) + 0.5) * h.length / m:
            if any(abs(s - q) < 38 for q in held[i]):
                continue
            p, u = h.interpolate(s), way(h, s)
            if HALL.contains(p) or any(a - 3 < s < b + 3 for a, b, *_ in B):
                continue
            n = np.array([-u[1], u[0]])
            at = lambda o: (p.x + n[0] * o, p.y + n[1] * o)
            g, A = LineString([at(-45), at(45)]), []
            for j in tree.query(g, predicate='intersects'):
                q = L[j]
                for c in shapely.get_parts(q[3].intersection(g)):
                    if c.geom_type == 'Point':
                        A.append(((c.x - p.x) * n[0] + (c.y - p.y) * n[1], q[2], q[0], q[3].project(c)))
            A.sort(key=lambda q: q[0])
            all_ = [q[0] for q in A]
            own = [q for q in A if q[1] and abs(way(kept[q[2]][2], q[3]) @ u) > 0.95]
            c = min(range(len(own)), key=lambda e: abs(own[e][0]), default=None)
            if c is None or abs(own[c][0]) > 1:
                continue
            a = b = c
            while True:                                    # (out to both sides while the next track is near and the beam no longer than 32 m)
                left = own[a][0] - own[a - 1][0] if a > 0 else 99
                right = own[b + 1][0] - own[b][0] if b + 1 < len(own) else 99
                if min(left, right) > 9.5 or own[b][0] - own[a][0] + min(left, right) > 30:
                    break
                if left < right:
                    a -= 1
                else:
                    b += 1
            grp = own[a:b + 1]

            def leg(o, w):
                q = o + w * 2.9
                for _ in range(9):
                    if all(abs(q - e) > 2.1 for e in all_) and not road(*at(q)):
                        return q
                    q += w * 0.6
                return None
            if len(grp) == 1:
                r, l = leg(grp[0][0], 1), leg(grp[0][0], -1)
                c = [q for q in (r, l) if q is not None]
                if not c:
                    continue
                lo, hi = min(c, key=lambda q: abs(q - grp[0][0])), None
            else:
                lo, hi = leg(grp[0][0], -1), leg(grp[-1][0], 1)
                if lo is None or hi is None:
                    continue
            y = [float(v) for v in N.y([at(q[0]) for q in grp])]
            masts.append([round(p.x * 10), round(p.y * 10), round(math.atan2(u[1], u[0]) * 1000), round(max(y) * 100), round(lo * 10), None if hi is None else round(hi * 10), [round(q[0] * 10) for q in grp]])
            for q in grp:
                held[q[2]].append(q[3])
    S = []
    for i, k, wired, h, up, B in L:
        if not wired:
            continue
        e = [0.0, *sorted(held[i]), h.length]
        for a, b in zip(e, e[1:]):
            n = max(1, math.ceil((b - a) / 80))
            for j in range(n):
                s0, s1 = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
                if s1 - s0 < 0.5 or HALL.contains(h.interpolate((s0 + s1) / 2)):
                    continue
                p, q = h.interpolate(s0), h.interpolate(s1)
                y0, y1 = level(N, k, h, up, B, s0), level(N, k, h, up, B, s1)
                S.append([round(p.x * 10), round(p.y * 10), round(y0 * 100), round((q.x - p.x) * 10), round((q.y - p.y) * 10), round((y1 - y0) * 100)])
    out['m'], out['c'] = masts, S
    print(len(masts), 'supports,', sum(m[5] is not None for m in masts), 'of them portals;', len(S), 'lengths of wire')


def furniture_houses():
    return pickle.load(open(os.path.join(C.SRC, 'work', 'houses.pkl'), 'rb'))


def road(x, z, drive={}):
    """Whether a car drives within a metre of a place."""
    q = int((x - C.G0) // C.S), int((z - C.G0) // C.S)
    if q not in drive:
        drive[q] = furniture.drawn(q, 'drive', C.G0 + q[0] * C.S, C.G0 + q[1] * C.S, 1.0, C.S)
    D = drive[q]
    i, j = int(z - C.G0 - q[1] * C.S), int(x - C.G0 - q[0] * C.S)
    return bool(D[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2].any())


def legs(N, kept, h, a, b, y):
    """On which sides of a bridge no other track lies (1 its left, 2 its right), and where along it its piers stand: every 24 m, none in a road or on a track below."""
    if not hasattr(N, 'all'):
        N.all = shapely.STRtree([q[2] for q in kept])
    at = np.linspace(a, b, 41)
    y = np.asarray(y)
    rail = 0
    for bit, w in ((1, -1), (2, 1)):
        n = 0
        for s in at[2:-2:4]:
            p, u = h.interpolate(s), way(h, s)
            v = np.array([-u[1], u[0]]) * w
            g = LineString([(p.x + v[0] * 1.2, p.y + v[1] * 1.2), (p.x + v[0] * 6.5, p.y + v[1] * 6.5)])
            n += len(N.all.query(g, predicate='intersects')) > 0
        rail |= bit if n < 5 else 0
    out, m = [], max(0, round((b - a) / 24) - 1) if b - a > 26 else 0
    for i in range(m):
        s0 = a + (b - a) * (i + 1) / (m + 1)
        for d in (0, 2, -2, 4, -4, 6, -6, 8, -8):
            s = s0 + d
            p = h.interpolate(s)
            if np.interp(s, at, y) - N.y([[p.x, p.y]])[0] < 3 or road(p.x, p.y):
                continue
            j = [e for e in N.all.query(p.buffer(2.6), predicate='intersects') if kept[e][2] is not h]
            if any(abs(way(kept[e][2], kept[e][2].project(p)) @ way(h, s)) < 0.94 for e in j):
                continue
            out.append(round(s * 10))
            break
    return rail, out


def main():
    N = Net()
    out = {'t': [], 'b': []}
    kept = []                                              # (kind, wired, line, bridges)
    for c, wired, g in N.tracks:
        B = spans(N, c, g)
        cuts = [(0.0, g.length, c)]
        if c == ASPHALT:
            s = np.arange(2.0, max(g.length, 2.1), 4.0)
            k = smooth(material(N.streets, shapely.get_coordinates(shapely.line_interpolate_point(g, s))))
            k[k == 0] = ASPHALT
            cuts = [(0.0 if a == 0 else s[a] - 2, g.length if b == len(s) else s[b] - 2, int(v)) for a, b, v in runs(k)]
        # (cut where what it lies in changes and where it comes onto a street's bridge)
        e = sorted({0.0, g.length, *[a for a, _, _ in cuts], *[x for a, b, d in B if d for x in (a, b)]})
        for a, b in zip(e, e[1:]):
            if b - a < 0.5:
                continue
            m = (a + b) / 2
            k = next(v for p, q, v in cuts if p <= m <= q)
            up = any(d and p <= m <= q for p, q, d in B)
            if up and N.crown.contains(g.interpolate(m)):
                k = CONCRETE
            own = [(max(p, a) - a, min(q, b) - a, p, q) for p, q, d in B if not d and q > a + 1 and p < b - 1]
            h = cut(g, a, b).simplify(0.03)
            if h.geom_type != 'LineString' or h.length < 0.5:
                continue
            # (from, to, its heights at even steps between the bridge's own two ends, all by this piece's metres: a bridge may lie in several pieces)
            kept.append((k, wired, h, up, [(p, q, heights(N, g, P, Q), P - a, Q - a) for p, q, P, Q in own]))
    low = []
    for i, (k, wired, h, up, B) in enumerate(kept):
        p = np.round(np.array(h.coords) * 10).astype(int)
        d = np.diff(p, axis=0, prepend=np.zeros((1, 2), int))
        out['t'].append([k + (DECK if up else 0), *map(int, d.ravel())])
        for a, b, y, P, Q in B:
            f = np.linspace(P, Q, len(y))
            n = max(1, math.ceil((b - a) / 10))
            e = np.linspace(0, 1, n + 1) * (b - a) + a
            yy = np.interp(e, f, y)
            g0 = N.y([h.interpolate(s).coords[0] for s in np.linspace(a, b, 9)])
            low.append((float(np.max(np.interp(np.linspace(a, b, 9), f, y) - g0)), round(b - a), k, *map(round, h.interpolate((a + b) / 2).coords[0])))
            out['b'].append([i, round(a * 10), round(b * 10), *legs(N, kept, h, a, b, np.interp(np.linspace(a, b, 41), f, y)), *[round(float(v) * 100) for v in yy]])
    low.sort()
    print(len(out['b']), 'bridges of their own; the lowest', low[:14], 'the highest', low[-10:])
    trams(N, kept, out)
    railway(N, kept, out)
    pickle.dump((kept, out), open(os.path.join(C.SRC, 'work', 'rails.pkl'), 'wb'))
    f = os.path.join(C.OUT, 'rails.json')
    open(f, 'w').write(json.dumps(out, separators=(',', ':')) + '\n')
    print({k: round(sum(h.length for q, _, h, _, _ in kept if q == k) / 1000, 1) for k in range(1, 9)}, 'km;', len(kept), 'pieces;', os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__':
    main()
