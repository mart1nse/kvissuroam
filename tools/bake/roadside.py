"""What stands on a road goes to its side: every city's lamps, signs, benches, bins, posts and bus shelters against the road as it is drawn (25 Dec 2026, Martin,
with a picture of a bench and two signs in the mouth of Lubja tänav in Tartu; "you can check perhaps other cities too for stuff on road? i think riga had some lamp
posts on the highway when coming in from estonia").

    node tools/roadside-dump.mjs tartu /tmp/tartu.json               (dev server, a minute: what only the running game knows, the ground painted by hand and what its places take out)
    python3 tools/bake/roadside.py city=tartu /tmp/tartu.json        (numpy, scipy and shapely; under a minute)
        check: writes nothing.  list: every find into /tmp/roadside-tartu.json.  now: what the game shows in the end, with what is placed by hand; writes nothing

The things were surveyed from dash cameras, taken from OpenStreetMap or set along a street by rule, and each was held against ONE idea of where the road is:
the map's middle lines as wide as the register says, or the carriageways' own outline. What is drawn is more than that: a junction's rounded mouth out to its
measured kerbs, a bus bay, a ramp's wedge, a shoulder. Here the road is all of it:
  - the carriageways of the city's base map (bm/<square>.json `drive`) and, in Riga, the tarmac laid beside them (cover/<square>.bin, kind 5);
  - where the kerbs were measured from the air (tools/{tartu,prn,rpl,rongu,tapa}/kerbs.npz) the carriageways between them;
  - everywhere else the streets' lines at their width; hand-painted ground (`overPaint`) over all of that. A cycle path is no road here.
A thing on it, in a street or within REACH metres of one with nothing but tarmac between, goes to the nearest place beside the road where it can stand: clear of
walls, trees and water, of other things, tracks and bridges, on its own side of the street if it can. Further than MOST metres and it is left out. Signs on one post go
together, and in Helsinki and Riga the pole that holds a tram's wire with its lamp and the wire's end (rails.json). A bus shelter goes straight back from the kerb,
a step nearer to it or along the street, its sign to the kerb.
Left alone, and counted: what stands on a bridge (`deck`; out in its lanes it is left out), things within 20 m of a timed lap (`lap`: records were driven with them),
bollards set across a way to close it, a wire's pole with no place beside its road (`wire`: between the lanes, where trams run in the middle), and, not counted, zebras,
what hangs over a street or on a wall and what a hand-made place has taken out.
Written back where it came from. A thing's number is its name in the game, so in props.json one that is left out stays in its list as kind -1, and a bus stop with
a length of 0; in a map square's own list, which nobody numbers, it goes. A second run finds nothing to move. Run both after a new survey, a new bake of a city's streets or
its furniture, stops or rails tools: those know one idea of the road each. After it in Riga `tools/riga/underdecks.py check`.
"""
import glob
import gzip
import json
import math
import os
import struct
import sys
from collections import Counter
from multiprocessing import Pool

import numpy as np
import shapely
import shapely.affinity
from shapely import STRtree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
PUB = os.path.join(ROOT, 'public', 'data')
S, G0 = 640.0, -800.0
MAIN = {'Tänav', 'Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee', 'Ramp või ühenduste'}
STREET = MAIN | {'Muu tee'}
PATH = {'Kergliiklustee', 'Rada'}
# folder, the town's at the end of its road, measured kerbs, timed laps (src/race), a circle nothing is touched in
CITY = {
    'tartu': ('', 'rongu', ['tartu', 'rongu'], ['track', 'raadi', 'dragpath', 'ermland'], None),
    'tallinn': ('tln', 'tapa', ['tapa'], ['pirita', 'velopath', 'tapacross'], None),
    'parnu': ('prn', None, ['prn'], ['audru', 'audrurx'], None),
    'rapla': ('rpl', None, ['rpl'], ['rapla', 'raplasm'], (40.0, -40.0, 320.0)),
    'hameenlinna': ('hml', None, [], ['ahvenisto'], None),
    'helsinki': ('hel', None, [], ['thunder', 'vantaa'], None),
    'riga': ('riga', None, [], ['bikernieki'], None),
}
LAMP, POLE, SIGNAL, BENCH, BIN, RACK, BOX, ZEBRA, BOLLARD, LANTERN, SIGN0 = range(11)
POLELAMP, HUNG, WALLLAMP, FLEXPOST = 66, 68, 69, 77
LAMPS = {LAMP, SIGNAL, LANTERN, 41, 42, 43, 60, 65, 66}                       # (what bends over the road or faces it)
WIREPOLE = 90                                                                # (a pole that holds the trams' wire, rails.json: not a prop of the game's)
SIZE = {BENCH: 0.4, BIN: 0.25, RACK: 0.5, BOX: 0.35, POLE: 0.15, WIREPOLE: 0.15}             # half of what a thing takes across the kerb (m); a post 0.1
isign = lambda k: SIGN0 <= k < 34
size = lambda k: SIZE.get(k, 0.1)
OVER = 0.1                                                                   # so far onto the road and it stands on it
BACK = 0.4                                                                   # and this far from its edge it is set down
REACH = 8.0
MOST = {BENCH: 6.0}
FAR = 8.0
LAP = 20.0
LIKE = 9.0                                                                   # a lamp set down nearer than this to another stays away
NOW = 'now' in sys.argv                                                      # (what the game shows as it is, the hand-placed things with it: to look only)


def rings(rs):
    """Outlines filled the even-odd way, in pieces small enough to be asked often."""
    ps = [shapely.Polygon(r) for r in rs if len(r) > 2]
    ps = [q for p in ps for q in ([p] if p.is_valid else shapely.get_parts(p.buffer(0))) if q.area > 0.01]
    if not ps:
        return []
    ps.sort(key=lambda p: -p.area)
    dep, up = np.zeros(len(ps), int), np.full(len(ps), -1)
    for i, j in zip(*STRtree(ps).query([p.representative_point() for p in ps], predicate='within')):
        if j < i:                                                            # (the smallest one round it is the last of them)
            dep[i], up[i] = dep[i] + 1, max(up[i], j)
    holes = {}
    for i in np.flatnonzero(dep % 2):
        holes.setdefault(up[i], []).append(ps[i].exterior)
    return [q for i in np.flatnonzero(dep % 2 == 0) for q in cut(shapely.Polygon(ps[i].exterior, holes.get(i, [])))]


def cut(g, n=300):
    if shapely.get_num_coordinates(g) < n:
        return [] if g.is_empty else [g if g.is_valid else g.buffer(0)]
    a, b, c, d = g.bounds
    m = (a + c) / 2, (b + d) / 2
    two = ((a, b, m[0], d), (m[0], b, c, d)) if c - a > d - b else ((a, b, c, m[1]), (a, m[1], c, d))
    return [q for k in two for q in cut(shapely.clip_by_rect(g, *k), n)]


def unpacked(f):
    b = open(f, 'rb').read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b


def cover(f):
    """The shapes of a square's ground (src/world/tln/coverfile.js): kind, rings in metres from its corner."""
    b = unpacked(f)
    o = 4 + struct.unpack_from('<I', b, 0)[0] * 4
    n, o, out = struct.unpack_from('<H', b, o)[0], o + 2, []
    for _ in range(n):
        kind, _, m = struct.unpack_from('<BBH', b, o)
        o, rs = o + 4, []
        for _ in range(m):
            p = struct.unpack_from('<H', b, o)[0]
            rs.append(np.frombuffer(b, '<i2', p * 2, o + 2).reshape(-1, 2) / 10)
            o += 2 + p * 4
        out.append((kind, rs))
    return out


def walks(f):
    """The raised pavements of a square (src/world/tln/pavetile.js), outlines in metres from its corner."""
    b = unpacked(f)
    n, o, out = struct.unpack_from('<H', b, 0)[0], 4, []
    for _ in range(n):
        o += 2 + struct.unpack_from('<H', b, o)[0] * 4
    nt, o = struct.unpack_from('<H', b, o)[0], o + 2
    for _ in range(nt):
        tx, tz, nw, _, _, _, more = struct.unpack_from('<BBHHHHI', b, o)
        end, o = o + 14 + more, o + 14 + 1682
        for _ in range(nw):
            m, o, rs = struct.unpack_from('<H', b, o + 2)[0], o + 4, []
            for _ in range(m):
                p = struct.unpack_from('<H', b, o)[0]
                rs.append(np.frombuffer(b, '<i2', p * 2, o + 2).reshape(-1, 2) / 100 + (tx * 160.0, tz * 160.0))
                o += 2 + p * 5 + (p & 1)
            out.append(rs)
        o = end
    return out


def raised(pave):
    """What a square's raised pavements and islands cover."""
    if not os.path.exists(pave):
        return []
    g = shapely.union_all([shapely.Polygon(w[0], w[1:]).buffer(0.05) for w in walks(pave) if len(w[0]) > 2])
    return [q for p in shapely.get_parts(g) for q in cut(p)]


def beside(cov, pave, c0):
    """Riga: the tarmac laid beside a square's carriageways, less the pavements that stand on it and the footpaths."""
    c = cover(cov)
    if not c or c[0][0] != 5:                                                # (the yards come first, then lawns and gravel, the paths last)
        return []
    g = shapely.union_all(rings(c[0][1])).difference(shapely.union_all(raised(pave)))
    g = g.buffer(-0.15).buffer(0.15)
    return [shapely.affinity.translate(q, *c0) for p in shapely.get_parts(g) if p.geom_type == 'Polygon' for q in cut(p)]


def measured(name):
    """The carriageways between the kerbs the laser saw (tools/tartu/kerbs.py)."""
    k = np.load(os.path.join(ROOT, 'tools', name, 'kerbs.npz'))
    ring = k['ring'].astype(int)
    st = np.r_[0, np.flatnonzero(np.diff(ring)) + 1]
    q = np.cumsum(np.c_[k['x'], k['z']].astype(np.int64), 0)
    at = np.searchsorted(st, np.arange(len(ring)), 'right') - 1
    P = (q - q[st][at] + k['first'][at]) / 100
    return [P[a:b] for a, b in zip(st, np.r_[st[1:], len(ring)]) if b - a > 2]


class City:
    def __init__(self, name, dump):
        self.name = name
        folder, town, kerbs, laps, self.circle = CITY[name]
        self.base, self.town = os.path.join(PUB, folder), town and os.path.join(PUB, town)
        self.D = json.load(open(dump))
        M = json.load(open(os.path.join(self.town or self.base, 'meta.json')))['sector']
        self.own, self.ownsv, self.sv, self.bm = (set(M.get(k) or []) for k in ('own', 'ownsv', 'sv', 'bm'))
        self.squares = {f'{a}_{b}' for a, b, *_ in M['list']}
        pts = np.array([p[:2] for l in laps for p in json.load(open(os.path.join(ROOT, 'src', 'race', l + '.json')))['pts']], float)
        self.lap = STRtree(shapely.points(pts))
        # every road that is drawn: the city's own, and each square's
        R = [(r['t'], r['w'], r.get('s'), r.get('e'), r['p']) for r in self.D['roads']]
        self.lists = {}                                                      # (file, key in it) -> its list of things
        self.drive, self.cov, extra = {}, {}, []
        for q in sorted(self.sv & self.squares):
            f = self.file('sv', q)
            if os.path.exists(f):
                v = json.load(open(f))
                R += [(r['type'], r['w'], r.get('s'), r.get('e'), r['pts']) for r in v.get('roads', [])]
                if v.get('props'):
                    self.lists[q, 'sv'] = v['props']
        for q in sorted(self.bm & self.squares):
            v = json.load(open(self.file('bm', q)))
            x0, z0 = self.corner(q)
            at = lambda rs, x0=x0, z0=z0: [np.asarray(r, float).reshape(-1, 2) / 10 + (x0, z0) for r in rs]
            if v.get('drive'):
                self.drive[q] = at(v['drive'])
                self.cov[q] = at(v['cov']) if v.get('cov') else None
            if v.get('lamps'):
                self.lists[q, 'bm'] = v['lamps']
        for q, a in self.D['sectors' if NOW else 'survey'].items():
            if a:
                self.lists[q, 'props'] = a
        # the trams' and railways' tracks, which nothing is set down on, and the poles of their wires (p in tools/hel/rails.py), each with its lamp
        track = []
        for b in filter(None, (self.base, self.town)):
            f = os.path.join(b, 'rails.json')
            if not os.path.exists(f):
                continue
            v = json.load(open(f))
            track += [shapely.LineString(np.cumsum(np.reshape(t[1:], (-1, 2)), 0) / 10).buffer(1.7) for t in v['t'] if len(t) > 4]
            if v.get('p') and v.get('h'):
                for i, w in enumerate(v['p']):
                    q = '%d_%d' % ((w[0] / 10 - G0) // S, (w[1] / 10 - G0) // S)
                    if w[3] != 2 and q in self.squares:                      # (2: an arm on a house's wall)
                        self.lists.setdefault((q, 'wire'), []).extend([WIREPOLE, w[0] / 10, w[1] / 10, 0, i * 10 + w[3]])
        self.track = STRtree(track)
        R = [r for r in R if len(r[4]) > 1]
        lines = [shapely.LineString([p[:2] for p in r[4]]) for r in R]
        with Pool(4) as p:
            shapes = p.starmap(rings, [(self.drive[q],) for q in self.drive], 8)
            on = p.starmap(raised, [(self.file('pave', q),) for q in self.drive], 8)
            if name == 'riga':
                for l in p.starmap(beside, [(self.file('cover', q), self.file('pave', q), self.corner(q)) for q in self.drive], 8):
                    extra += l
        self.on = STRtree([shapely.affinity.translate(g, *self.corner(q)) for q, l in zip(self.drive, on) for g in l])
        covered = {}                                                         # (squares the base map draws the streets of: all, or a part)
        for q in self.drive:
            covered[q] = shapely.box(*self.corner(q), *(c + S for c in self.corner(q))) if self.cov[q] is None else shapely.union_all(rings(self.cov[q]))
        cov = STRtree(list(covered.values()))
        by_map = np.zeros(len(R), bool)
        if covered:
            i, _ = cov.query(lines, predicate='within')
            by_map[i] = True
            # (one that runs on over several squares is painted from the base map in each)
            whole = shapely.union_all(list(covered.values()))
            shapely.prepare(whole)
            by_map |= shapely.contains(whole, lines)
        ring = [r for k in kerbs for r in measured(k)]
        self.ring = rings(ring)
        seen = STRtree(self.ring)
        strips = []
        for r, l, m in zip(R, lines, by_map):
            if r[0] not in MAIN or m or r[2] == 4:
                continue
            if self.ring:
                # (a street between measured kerbs is as wide as those say)
                near = seen.query(l, predicate='intersects')
                rest = l.difference(shapely.union_all([self.ring[i] for i in near]).buffer(0.5)) if len(near) else l
                rest = [g for g in shapely.get_parts(rest) if g.length > 1.0]
                strips += [g.buffer(r[1] / 2) for g in rest]
            else:
                strips.append(l.buffer(r[1] / 2))
        self.T = STRtree([g for g in (*(g for l in shapes for g in l), *self.ring, *strips) if not g.is_empty])
        self.yard = STRtree(extra)                                           # (Riga: tarmac beside the carriageways)
        main = [i for i, r in enumerate(R) if r[0] in STREET and r[2] != 4]
        self.mid, self.midw, self.side = STRtree([lines[i] for i in main]), np.array([R[i][1] for i in main]), np.array([R[i][0] not in MAIN for i in main])
        self.path = STRtree([lines[i].buffer(R[i][1] / 2) for i, r in enumerate(R) if r[0] in PATH and r[1] < 7])
        # hand-painted ground, in the order it is laid: 1 road, 0 none
        self.hand, self.handis = [], []
        for a in self.D['over']:
            g = shapely.Polygon([p[:2] for p in a['outer']], [[p[:2] for p in h] for h in a.get('holes') or []]).buffer(0)
            c = a['cover'].lstrip('#')
            c = ''.join(x * 2 for x in c) if len(c) == 3 else c
            self.hand.append(g)
            self.handis.append(int(c[2:4], 16) > 64 and int(c[:2], 16) > 64 if len(c) == 6 else a['cover'].startswith('rgb'))
        self.hands = STRtree(self.hand)
        self.deck = STRtree([shapely.union_all([shapely.LineString(d['pts'][i:i + 2]).buffer(max((d.get('ws') or [d['hw']] * len(d['pts']))[i:i + 2]), cap_style='flat') for i in range(len(d['pts']) - 1)])
                             for d in self.D['decks'] if len(d['pts']) > 1])
        # (what the hand-made places have taken out: theirs. A lamp left out as the twin of another is judged too, or the game may show it again)
        self.placed = set(self.D['cleared']) - (set() if NOW else set(self.D['thin']))
        self.stopfiles, self.stops = [], []
        for f in (os.path.join(ROOT, 'src', 'world', 'busstops.json') if name == 'tartu' else os.path.join(self.base, 'busstops.json'), self.town and os.path.join(self.town, 'busstops.json')):
            if f and os.path.exists(f):
                l = json.load(open(f))['stops']
                self.stopfiles.append((f, len(l)))
                self.stops += l

    def corner(self, q):
        a, b = map(int, q.split('_'))
        return G0 + a * S, G0 + b * S

    def file(self, kind, q):
        own = self.town and q in (self.own if kind == 'sec' else self.ownsv if kind == 'sv' else ())
        return os.path.join(self.town if own else self.base, kind, q + ('.kvs' if kind == 'sec' else '.bin' if kind in ('cover', 'pave') else '.json'))

    def road(self, x, z, r, yards=True):
        """The road as drawn round a place."""
        b = shapely.box(x - r, z - r, x + r, z + r)
        near = [t.geometries[t.query(b, predicate='intersects')] for t in ((self.T, self.yard) if yards else (self.T,))]
        g = shapely.union_all(shapely.intersection(np.concatenate(near), b))
        near = self.on.query(b, predicate='intersects')
        if len(near):
            g = g.difference(shapely.union_all(self.on.geometries[near]))
        for i in sorted(self.hands.query(b, predicate='intersects')):
            g = g.union(self.hand[i].intersection(b)) if self.handis[i] else g.difference(self.hand[i])
        return g

    def by_lap(self, x, z, r):
        if self.circle and math.hypot(x - self.circle[0], z - self.circle[1]) < self.circle[2]:
            return True
        return len(self.lap.query(shapely.Point(x, z), predicate='dwithin', distance=r)) > 0


def onto(C, x, z, w, post, exact):
    """How far a thing half as wide as w reaches onto a street, the road round it, the street's nearest point and which street; None if it does not. A post has
    no place on the tarmac beside Riga's streets either; what a city measured itself (exact) is left where it is in a car park beside a street."""
    p = shapely.Point(x, z)
    if not any(len(t.query(p, predicate='dwithin', distance=w)) for t in ((C.T, C.yard, C.hands) if post else (C.T, C.hands))):
        return None
    g = C.road(x, z, 24.0, post)
    if g.is_empty:
        return None
    d = shapely.distance(p, g)
    inn = w - d if d > 0 else w + shapely.distance(p, g.boundary)
    if inn < OVER:
        return None
    best = None
    for i in C.mid.query(p, predicate='dwithin', distance=REACH + 14):
        l, h = C.mid.geometries[i], C.midw[i] / 2
        e = shapely.distance(p, l)
        if e > (h if C.side[i] else h + 1.5 if exact else h + REACH) or best and e >= best[0]:
            continue
        q = shapely.get_point(shapely.shortest_line(l, p), 0)
        way = shapely.LineString([q, p])
        if e < 0.05 or shapely.length(shapely.difference(way, g)) < 0.5 + w:
            best = (e, q, i)
    return (inn, g, best[1], best[2]) if best else None


class Ground:
    """A map square's walls, trees and water: how far each half metre is from what stands there, and what lies on the ground."""

    def __init__(self, C, q):
        b, o = unpacked(C.file('sec', q)), 32 + 321 * 321 * 2
        self.x0, self.z0 = C.corner(q)
        self.surf = np.frombuffer(b, 'u1', 640 * 640, o).reshape(640, 640)
        self.far = np.frombuffer(b, 'u1', 1281 * 1281, o + 640 * 640).reshape(1281, 1281) / 255 * 16.0 - 4.0

    def free(self, X, Z, w):
        x, z = X - self.x0, Z - self.z0
        on = (x > 0.3) & (x < S - 0.3) & (z > 0.3) & (z < S - 0.3)
        at = lambda v, k, n: np.clip((v * k).astype(int), 0, n)
        far = self.far[at(z + 0.25, 2, 1280), at(x + 0.25, 2, 1280)]
        # (nothing but wall all round: past the edge of the map, where no car comes, but seen from the road)
        return on & ((far > w + 0.3) | (far.max() < -3.5)) & (self.surf[at(z, 1, 639), at(x, 1, 639)] != 4)


def spot(C, G, x, z, w, g, mid, most, taken, twins, lap, stay=False, back=BACK):
    """The nearest place beside the road for a thing, or None: (x, z, whether it is over on the street's other side)."""
    n = int(most / 0.25)
    dx, dz = (v.ravel() * 0.25 for v in np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1)))
    d = np.hypot(dx, dz)
    m = d <= most
    X, Z, d = x + dx[m], z + dz[m], d[m]
    ok = G.free(X, Z, w)
    for ax, az, r in taken:
        if abs(ax - x) < most + 1.5 and abs(az - z) < most + 1.5:
            ok &= np.hypot(X - ax, Z - az) > w + r + 0.5
    for ax, az, r in twins:                                                  # (the same lamp or sign, seen twice from the survey's cars)
        ok &= np.hypot(X - ax, Z - az) > r
    if not ok.any():
        return None
    X, Z, d = X[ok], Z[ok], d[ok]
    P = shapely.points(X, Z)
    box = shapely.box(x - most, z - most, x + most, z + most)
    ok = shapely.distance(P, g) >= w + back - 0.13
    for j in C.hands.query(box, predicate='intersects'):
        ok &= ~shapely.intersects(C.hand[j], P)                              # (not onto ground a hand-made place has laid)
    for no, clear in ((C.track, 0.3), (C.deck, 1.0)):                        # (nor onto rails, on a bridge or under one; a deck is drawn some decimetres wider in its bends)
        for j in no.query(box, predicate='dwithin', distance=clear):
            ok &= ~shapely.dwithin(no.geometries[j], P, clear)
    if lap:
        ok &= [not C.by_lap(*p, LAP) for p in zip(X, Z)]
    if not ok.any():
        return None
    cost, side = d.copy(), (x - mid.x, z - mid.y)
    l = math.hypot(*side)
    over = (X - mid.x) * side[0] + (Z - mid.y) * side[1] < 0 if l > 0.6 else np.zeros(len(X), bool)
    cost += 3.0 * over
    if stay:                                                                 # (a pole whose arm holds a wire goes to no other side)
        ok &= ~over
        if not ok.any():
            return None
    for j in C.path.query(box, predicate='intersects'):
        cost += 1.5 * shapely.intersects(C.path.geometries[j], P)
    cost[~ok] = 1e9
    j = int(np.argmin(cost))
    return round(float(X[j]), 1), round(float(Z[j]), 1), bool(over[j])


def look(q):
    """The things of a map square that stand on a road, and where each could stand."""
    C, out = CITYDATA, []
    try:
        G = Ground(C, q)
    except OSError:
        return out
    al = []
    for kind in ('sv', 'props', 'bm', 'wire'):
        a = C.lists.get((q, kind)) or []
        for i in range(0, len(a), 5):
            if kind == 'props' and (a[i] < 0 or f'{q}:{i // 5}' in C.placed):
                continue
            al.append([kind, i, *a[i:i + 5]])
    taken = {id(t): (t[3], t[4], size(t[2])) for t in al if t[2] not in (ZEBRA, HUNG)}
    stops = [(n, st) for n, st in enumerate(C.stops) if G.x0 <= st[0] < G.x0 + S and G.z0 <= st[1] < G.z0 + S]
    for n, st in stops:
        taken['stop', n] = (st[0], st[1], 2.0)
    # ---- what stands on a road, the least far out first
    found, done = [], set()
    for t in al:
        kind, i, k, x, z, yaw, more = t
        if id(t) in done or k in (ZEBRA, HUNG, WALLLAMP, FLEXPOST) or k == POLELAMP and more == 1:
            continue
        got = onto(C, x, z, size(k), k in LAMPS or k in (POLE, WIREPOLE) or isign(k), kind in ('bm', 'wire') and C.name != 'riga')
        if not got:
            continue
        lap = C.by_lap(x, z, LAP + FAR)
        if lap and C.by_lap(x, z, LAP):
            out.append(('lap', q, kind, i, k, x, z))
            continue
        wire = k in (WIREPOLE, POLELAMP)
        on = C.deck.query(shapely.Point(x, z), predicate='dwithin', distance=wire * 1.0)
        if len(on):
            # (what the survey's cars saw as they drove over a bridge: at its edge it may stay; out in its lanes it stands in them, or on the road below and up through them)
            edge = shapely.distance(shapely.Point(x, z), shapely.union_all(C.deck.geometries[on]).boundary)
            if wire or min(got[0], edge) < 0.6:
                out.append(('deck', q, kind, i, k, x, z))
            else:
                out.append(('off', q, kind, [(kind, i)], k, x, z, round(got[0], 1)))
                taken.pop(id(t), None)
                t[2] = -1
            continue
        if k == BOLLARD and (got[0] > 0.8 or C.side[got[3]]):
            out.append(('bollard', q, kind, i, k, x, z))
            continue
        # (signs that share a post; a wire's pole with its lamp)
        post = [u for u in al if u is t or isign(k) and isign(u[2]) and abs(u[3] - x) < 0.2 and abs(u[4] - z) < 0.2
                or {k, u[2]} == {WIREPOLE, POLELAMP} and abs(u[3] - x) < 0.4 and abs(u[4] - z) < 0.4]
        post.sort(key=lambda u: u[2] != WIREPOLE)
        done |= {id(u) for u in post}
        found.append((got, post, lap))
    found.sort(key=lambda f: f[0][0])
    waiting = {id(u) for _, post, _ in found for u in post}
    for (inn, g, mid, _), post, lap in found:
        _, _, k, x, z, yaw, _ = post[0]
        waiting -= {id(u) for u in post}
        twin = LIKE if k in LAMPS and k != SIGNAL or k == POLE else 4.0 if isign(k) else 0
        twins = [(u[3], u[4], twin) for u in al if twin and u[2] == k and id(u) not in waiting and all(u is not v for v in post) and abs(u[3] - x) < twin + FAR and abs(u[4] - z) < twin + FAR]
        mine = {id(u) for u in post}
        # (a bench a step back from the kerb where there is room, and never with an end over it)
        at = next((a for b in ((1.5, 0.6) if k == BENCH else (BACK,)) if (a := spot(C, G, x, z, max(size(u[2]) for u in post), g, mid, MOST.get(k, FAR),
                  [v for key, v in taken.items() if key not in mine], twins, lap, k == WIREPOLE and post[0][6] % 10 == 1, b))), None)
        ids = [(u[0], u[1]) for u in post]
        if not at and k == WIREPOLE:
            out.append(('wire', q, post[0][0], ids, k, x, z, round(inn, 1)))
            continue
        if not at:
            out.append(('off', q, post[0][0], ids, k, x, z, round(inn, 1)))
            for u in post:
                taken.pop(id(u), None)
                u[2] = -1
            continue
        # (gone over to the other side: a lamp goes on facing the street)
        out.append(('move', q, post[0][0], ids, k, x, z, round(inn, 1), at[0], at[1], round((yaw + 180) % 360) if at[2] and k in LAMPS else None))
        for u in post:
            taken[id(u)] = (at[0], at[1], size(u[2]))
            u[3], u[4] = at[:2]
    # ---- the bus stops: a shelter goes straight back from the road, its sign to the kerb
    for n, st in stops:
        x, z, yaw, L, gap = st[:5]
        if not L:
            continue
        u, v = (math.cos(yaw), -math.sin(yaw)), (math.sin(yaw), math.cos(yaw))
        at = lambda a, b, x=x, z=z: (x + u[0] * a + v[0] * b, z + u[1] * a + v[1] * b)
        sign = st[8] and at(*st[8])
        if C.by_lap(x, z, LAP + FAR):
            continue
        g = C.road(x, z, 24.0, False)
        shelter = lambda e, b, m: shapely.Polygon([at(e + a, b + c) for a, c in ((-L / 2 - 0.4, -0.8 - m), (L / 2 + 0.4, -0.8 - m), (L / 2 + 0.4, 1.2), (-L / 2 - 0.4, 1.2))])
        here = shapely.Polygon([at(a, c) for a, c in ((-L / 2, -0.8), (L / 2, -0.8), (L / 2, 0.8), (-L / 2, 0.8))])
        if shapely.area(shapely.intersection(here, g)) > 0.4 and not len(C.deck.query(shapely.Point(x, z), predicate='intersects')):
            a, c = (w.ravel() for w in np.meshgrid(np.linspace(-L / 2, L / 2, 7), (-0.8, 0, 0.8)))
            others = shapely.union_all([shapely.Point(p[:2]).buffer(p[2] + 0.3) for key, p in taken.items() if key != ('stop', n)])
            # (as far from the kerb as the others stand, else nearer, or a step towards the kerb; else a few metres along the street)
            back, fore = np.arange(0.25, FAR + 0.1, 0.25), np.arange(-0.25, -2.1, -0.25)
            for e, m, way in ((0, 0.9, back), (0, 0.4, back), (0, 0.1, fore), *((e, 0.4, back) for e in (3, -3, 6, -6, 10, -10))):
                b = next((b for b in way if G.free(*at(a + e, b + c), -0.1).all() and not shapely.intersects(shelter(e, b, m), g)
                          and not shapely.intersects(shelter(e, b, 0), others) and not len(C.hands.query(shelter(e, b, 0), predicate='intersects'))), None)
                if b is not None:
                    nx, nz = (round(w, 2) for w in at(e, b))
                    out.append(('stop', q, 'stop', n, 30, x, z, 0, nx, nz, round(max(gap + b, 0.3), 2)))
                    taken['stop', n] = (nx, nz, 2.0)
                    break
            else:
                out.append(('nostop', q, 'stop', n, 30, x, z, 0))
                continue
        if sign:
            got = onto(C, *sign, 0.1, True, False)
            if got:
                p = spot(C, G, *sign, 0.1, got[1], got[2], 6.0, [w for key, w in taken.items() if key != ('stop', n)], [], False)
                out.append(('sign', q, 'stop', n, 30, *(round(w, 1) for w in sign), round(got[0], 1), *(p[:2] if p else (None, None))))
    return out


def write(C, got):
    """Into the files the game reads."""
    dump = lambda f, d, asc=True: open(f, 'w', encoding='utf8').write(json.dumps(d, separators=(',', ':'), ensure_ascii=asc))
    if C.lists and any(k == 'props' for _, k in C.lists):
        f = os.path.join(C.base, 'props.json')
        d = json.load(open(f))
    files, poles = {}, {}
    for r in got:
        if r[0] not in ('move', 'off'):
            continue
        for kind, i in r[3]:
            if kind == 'wire':
                poles[C.lists[r[1], 'wire'][i + 4] // 10] = r[8:10]
                continue
            if kind == 'props':
                a = d['sectors'][r[1]]
            else:
                f2 = C.file(kind, r[1])
                files.setdefault(f2, json.load(open(f2)))
                a = files[f2]['props' if kind == 'sv' else 'lamps']
            if r[0] == 'off':
                a[i] = -1
            else:
                a[i + 1:i + 3] = r[8:10]
                if r[10] is not None:
                    a[i + 3] = r[10]
    if any(k == 'props' for _, k in C.lists) and d != json.load(open(f)):
        dump(f, d)
    for f2, v in files.items():
        for key in ('props', 'lamps'):                                       # (a square's own list goes with the square and nothing knows its numbers)
            if v.get(key) and '/sv/' in f2 and os.path.basename(f2)[:-5] not in C.D['survey'] or key == 'lamps' and v.get(key):
                a = v[key]
                v[key] = [w for i in range(0, len(a), 5) if a[i] >= 0 for w in a[i:i + 5]]
        dump(f2, v, '/tapa/' not in f2 and open(f2, encoding='utf8').read().isascii())
    if poles:
        f, at = os.path.join(C.base, 'rails.json'), {}
        v = json.load(open(f))
        for i, (x, z) in poles.items():
            w, x, z = v['p'][i], round(x * 10), round(z * 10)
            if w[3] == 1:                                                    # (its arm still reaches to where the wire hangs)
                ax, az = w[0] + math.cos(w[4] / 1000) * w[5] - x, w[1] + math.sin(w[4] / 1000) * w[5] - z
                w[4:6] = round(math.atan2(az, ax) * 1000), round(math.hypot(ax, az))
            at[w[0], w[1]] = x, z
            w[:2] = x, z
        for w in v['h']:
            for k in (0, 3):
                w[k:k + 2] = at.get((w[k], w[k + 1]), w[k:k + 2])
        dump(f, v)
    # the bus stops
    todo = {r[3]: {} for r in got if r[2] == 'stop'}
    for r in got:
        if r[2] == 'stop':
            todo[r[3]][r[0]] = r
    n = 0
    for f, count in C.stopfiles:
        v = json.load(open(f))
        for i, st in enumerate(v['stops']):
            r = todo.get(n + i)
            if not r:
                continue
            yaw = st[2]
            u, w = (math.cos(yaw), -math.sin(yaw)), (math.sin(yaw), math.cos(yaw))
            sign = st[8] and [st[0] + u[0] * st[8][0] + w[0] * st[8][1], st[1] + u[1] * st[8][0] + w[1] * st[8][1]]
            if 'nostop' in r:
                st[3] = 0                                                    # (left out by the game; its number stays, which the others' looks go by)
                continue
            if 'stop' in r:
                st[0], st[1], st[4] = r['stop'][8:11]
            if 'sign' in r:
                sign = None if r['sign'][8] is None else r['sign'][8:10]
            st[8] = sign and [round((sign[0] - st[0]) * u[0] + (sign[1] - st[1]) * u[1], 2), round((sign[0] - st[0]) * w[0] + (sign[1] - st[1]) * w[1], 2)]
        n += count
        dump(f, v, f.endswith('world/busstops.json'))


def main():
    global CITYDATA
    name = next(a[5:] for a in sys.argv if a.startswith('city='))
    dump = next(a for a in sys.argv[1:] if a.endswith('.json'))
    CITYDATA = C = City(name, dump)
    qs = sorted({q for q, _ in C.lists} | {f'{int((st[0] - G0) // S)}_{int((st[1] - G0) // S)}' for st in C.stops})
    with Pool(4) as p:
        got = [r for l in p.imap_unordered(look, qs, 2) for r in l]
    n = Counter(r[0] for r in got)
    print(name, sum(len(a) // 5 for a in C.lists.values()), 'things;', dict(n))
    for what in ('move', 'off', 'deck', 'lap', 'bollard'):
        print(f'  {what:8}', dict(Counter(r[4] for r in got if r[0] == what).most_common(14)))
    if 'list' in sys.argv:
        json.dump(sorted(got, key=str), open(f'/tmp/roadside-{name}{"-now" * NOW}.json', 'w'))
    if 'check' not in sys.argv and not NOW:
        write(C, got)


if __name__ == '__main__':
    main()
