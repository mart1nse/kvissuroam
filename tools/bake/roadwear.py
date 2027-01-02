"""How each lane of a city's tarmac is worn, for src/world/roadwear.js (26 Dec 2026; Martin, of the new cities' streets: "some heavy used street lanes have more of a
double track look, also a bit perhaps worn into lower than the other part of the street", then of eight more ideas "do all except 4, with maybe more focus on 3, 5 and 7").

    python3 -I tools/bake/roadwear.py city=hel|hml|riga src=<folder with the three downloads below>      (numpy, scipy, shapely, pyproj; one to three minutes a city)
        png=<folder>: a picture of a few places, to look at
    Tartu, Tallinn, Pärnu and Rapla have the broken edges alone (Martin, the same afternoon: "The coarse tarmac edges are amazing. I think is Def one thing for other worlds
    too"), and need no download, but the running game's own list of the city's roads (dev server; a minute and a half a city; under a minute the bake):
    node tools/roadside-dump.mjs tartu|tallinn|parnu|rapla <dump.json>;  python3 -I tools/bake/roadwear.py city=tartu|tln|prn|rpl dump=<dump.json>
        an edge is one where the drawn tarmac ends, with no measured kerb, pavement, yard, paving or hand-made thing at it, and 60 m from every timed lap; Rõngu's and
        Tapa's streets are their cities'. After a new bake of a city's streets, kerbs or hand-made ground.

What it reads beside the city's own public/data/<city>: how much drives where. Traffic counts: Helsinki's own (hel_aadt.json, the city's map service, CC BY 4.0) and the
state roads' (fi_hel.json, fi_hml.json: Fintraffic / Väylävirasto, CC BY 4.0); and OpenStreetMap's streets with their class, traffic lights and bus stops (osm/<city>_*.json,
out geom of the Overpass service, c OpenStreetMap contributors, ODbL), which say it alone in Riga. None of the downloads are in the repository.

Written: src/world/<city>/wearlist.json, which map squares have a file; and public/data/<city>/wear/<sx>_<sz>.bin, a map square's file, in tiles of 160 m (all lengths in centimetres from the tile's corner):
  u16 tiles; a tile: u8 tx, u8 tz, u16 lanes, u16 cracks, u16 across, u16 strips, u16 edges, u32 bytes that follow
    lane     u16 points, u16 how far along its street it begins (2 m), then a point: i16 x, z, u8 how worn its two tracks are, u8 stopping zone, u8 oil; a pad to an even length
    crack    along the street: u16 points, u8 kind (0 a sealed one, 1 a joint), u8 seed; i16 x, z
    across   one straight over the street: i16 x, z (its middle), u8 its way (half a turn over 256), u8 half its length (5 cm), u8 seed, u8 kind
    strip    where a pipe was laid: u8 half its width (cm), u8 tone, u16 points; i16 x, z
    edge     of tarmac without a kerb, the road on its right: u16 points, u8 how broken, u8 seed; i16 x, z
Lanes lie where the painted lines have them (src/world/roads.js, markRoad), and nothing lies on a bridge or in a tunnel, on setts, on gravel, on a street laid anew
(roadtex.js, YEARS: the same rule is written down here) or by a timed lap: the records were driven on the road as it was.
"""
import glob
import gzip
import json
import math
import os
import struct
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import shapely
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d
from shapely import STRtree
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
CITY, SRC = ARG['city'], ARG.get('src', '/tmp/dl')
# (the cities whose streets keep the look they have: their broken edges alone. Folder; the town's at the end of the city's road; where the measured kerbs lie; the timed laps)
ONLY = {
    'tartu': ('', 'rongu', 'tartu/walks', ['track', 'raadi', 'dragpath', 'ermland', 'vanamoisa']),
    'tln': ('tln', 'tapa', 'tln/town/walks', ['pirita', 'velopath', 'tapacross']),
    'prn': ('prn', None, 'prn/town/walks', ['audru', 'audrurx']),
    'rpl': ('rpl', None, 'rpl/town/walks.bin', ['rapla', 'raplasm']),
}.get(CITY)
PUB = os.path.join(ROOT, 'public', 'data', ONLY[0] if ONLY else CITY)
TOWN = os.path.join(ROOT, 'public', 'data', ONLY[1]) if ONLY and ONLY[1] else None
S, G0, TILE = 640.0, -800.0, 160.0
EPSG, FRAME = {'hel': (3067, lambda E, N: (E - 386000, 6682000 - N)), 'hml': (3067, lambda E, N: (E - 360365, 6765950 - N)), 'riga': (3059, lambda E, N: (E - 506000, 312000 - N))}.get(CITY, (0, None))
MAIN = {'Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee'}
STREET = MAIN | {'Tänav', 'Ramp või ühenduste', 'Muu tee'}
# how much drives on a street nobody counted (vehicles a day, both ways)
CLASS = {'motorway': 40000, 'trunk': 30000, 'primary': 20000, 'secondary': 10000, 'tertiary': 4500, 'unclassified': 1200, 'residential': 350, 'living_street': 100}
STEP = 2.0
rnd = np.random.default_rng(26)


# ------------------------------------------------------------------ which streets are laid anew (src/world/roadtex.js: chance, plan, years)
def imul(a, b):
    return (a * b) & 0xffffffff


def chance(a, b, c):
    a, b, c = int(a), int(b), int(c)
    h = imul(a & 0xffffffff, 374761393) ^ imul(b & 0xffffffff, 668265263) ^ imul(c & 0xffffffff, 1274126177)
    h = imul(h ^ (h >> 13), 1103515245)
    h = imul(h ^ (h >> 16), 2246822519)
    return (h ^ (h >> 15)) / 4294967296


def name_sum(s):
    h = 7
    for c in s:
        h = (imul(h, 31) + ord(c)) & 0xffffffff
    return h


def broad(x, z, m, s):
    i, j = math.floor(x / m), math.floor(z / m)
    u, v = x / m - i, z / m - j
    a, b = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    p = chance(i, j, s) * (1 - a) + chance(i + 1, j, s) * a
    q = chance(i, j + 1, s) * (1 - a) + chance(i + 1, j + 1, s) * a
    return p + (q - p) * b


half = lambda v: math.floor(v + 0.5)


def years(r, short):
    """(was: 0, 1 new, 2 old; the stretch opened since: from, to, side) as roadtex.js paints them."""
    P = [(half(p[0] * 10) / 10, half(p[1] * 10) / 10) for p in r['pts']]
    m, nm = P[len(P) >> 1], r.get('name') or ''
    idn, cx, cz, px, pz = name_sum(nm), math.floor(m[0] / 380), math.floor(m[1] / 380), half(P[0][0] * 2), half(P[0][1] * 2)
    yard = not nm and r['type'] == 'Muu tee'
    alike = not yard and broad(m[0], m[1], 620, 21) > 0.5
    even = (not nm or chance(idn, 1, 2) < 0.82) if alike else bool(nm) and chance(idn, 1, 2) < 0.3
    new = alike and not even
    a, b = short[0], r['L'] - short[1]
    if b - a < 8 or r.get('s') or r.get('tone') or r.get('e') or r['w'] < 4:
        return 0, None
    u = chance(idn, cx, cz) if nm and (not yard or chance(px, pz, 3) > 0.15) else 1
    was = 1 if new or u < 0.2 else 2 if u < 0.36 else 0
    cut = None
    if not new and b - a > 26 and chance(px, pz, 11) < (0.34 if yard else 0.2):
        l = min(b - a - 8, (12 if yard else 20) + 38 * chance(px, pz, 12))
        s = a + 4 + (b - a - 8 - l) * chance(px, pz, 13)
        side = 0 if r['w'] < 5.5 or chance(px, pz, 14) < 0.45 else 1 if chance(px, pz, 15) < 0.5 else -1
        if not (was == 1 and chance(px, pz, 16) < 0.5):
            cut = (s, s + l, side)
    return was, cut


# ------------------------------------------------------------------ the city's own files
def rings(b, o, m, unit):
    out = []
    for _ in range(m):
        p = struct.unpack_from('<H', b, o)[0]
        out.append(np.frombuffer(b, '<i2', p * 2, o + 2).reshape(-1, 2) * unit)
        o += 2 + p * 4
    return out, o


def evenodd(rs):
    """Outlines filled the even-odd way, one shape."""
    g = shapely.Polygon()
    for r in sorted((Polygon(r).buffer(0) for r in rs if len(r) > 2), key=lambda p: -p.area):
        g = g.symmetric_difference(r)
    return g


def unpacked(f):
    b = open(f, 'rb').read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b


def paved(q, x0, z0):
    """A square's stone streets, raised pavements, kerb lines and paved ground (pave/, cover/)."""
    f = f'{PUB}/pave/{q}.bin'
    stone, walks, kerbs, hard = [], [], [], []
    if os.path.exists(f):
        b = unpacked(f)
        stone, o = rings(b, 4, struct.unpack_from('<H', b, 0)[0], 0.02)
        stone = [r + (x0, z0) for r in stone]
        nt, o = struct.unpack_from('<H', b, o)[0], o + 2
        for _ in range(nt):
            tx, tz, nw, nk, _, _, more = struct.unpack_from('<BBHHHHI', b, o)
            end, o, c = o + 14 + more, o + 14 + 1682, (x0 + tx * TILE, z0 + tz * TILE)
            for _ in range(nw):
                m, o = struct.unpack_from('<H', b, o + 2)[0], o + 4
                for k in range(m):
                    p = struct.unpack_from('<H', b, o)[0]
                    if k == 0 and p > 2:
                        walks.append(Polygon(np.frombuffer(b, '<i2', p * 2, o + 2).reshape(-1, 2) / 100 + c))
                    o += 2 + p * 5 + (p & 1)
            for _ in range(nk):
                p = struct.unpack_from('<H', b, o)[0]
                if p > 1:
                    kerbs.append(LineString(np.frombuffer(b, '<i2', p * 2, o + 4).reshape(-1, 2) / 100 + c))
                o += 4 + p * 5 + (p & 1)
            o = end
    f = f'{PUB}/cover/{q}.bin'
    if os.path.exists(f):
        b = unpacked(f)
        o = 4 + struct.unpack_from('<I', b, 0)[0] * 4
        n, o = struct.unpack_from('<H', b, o)[0], o + 2
        for _ in range(n):
            kind, _, m = struct.unpack_from('<BBH', b, o)
            rs, o = rings(b, o + 4, m, 0.1)
            if kind in (0, 3, 4, 5):
                hard += [Polygon(r + (x0, z0)).buffer(0) for r in rs if len(r) > 2]
    return stone, walks, kerbs, hard


def off_laps():
    """What a timed lap runs on or beside."""
    race = lambda n: np.array([p[:2] for p in json.load(open(f'{ROOT}/src/race/{n}.json'))['pts']], float)
    if CITY == 'hel':
        g = [Polygon(k['ring']).buffer(6) if len(k['ring']) > 2 else None for k in json.load(open(f'{ROOT}/tools/hel/keep.json')) if any(w in k['n'] for w in ('Thunder', 'antaa'))]
        g += [LineString(race('thunder')).buffer(26), shapely.box(-450, -8800, 550, -8000)]
    elif CITY == 'hml':
        g = [LineString(race(n)).buffer(70) for n in ('ahvenisto', 'ahvrx')]
        g += [LineString(json.load(open(f'{ROOT}/src/world/hml/ahvenisto-drift.json'))['mid']).buffer(70)]
    elif ONLY:
        g = [LineString(race(n)).buffer(60) for n in ONLY[3]]                # (Tartu's painted kerbs stand that near one: src/world/tartu/bareedges.js)
        if CITY == 'rpl':
            g.append(shapely.Point(40, -40).buffer(320))
    else:
        g = [Polygon(json.load(open(f'{ROOT}/tools/riga/track.json'))).buffer(12), LineString(race('bikernieki')).buffer(40)]
    return shapely.union_all([q for q in g if q is not None])


# ------------------------------------------------------------------ how much drives where, the lights and the stops
def traffic():
    tr = Transformer.from_crs(4326, EPSG, always_xy=True)
    ways, sig, bus = {}, {}, {}
    for f in glob.glob(f'{SRC}/osm/{CITY}_*.json') or glob.glob(f'/tmp/osm/raw/{CITY}_*.json'):
        for e in json.load(open(f))['elements']:
            t = e.get('tags', {})
            if e['type'] == 'way' and 'geometry' in e:
                ways[e['id']] = (t.get('highway', ''), [(g['lon'], g['lat']) for g in e['geometry']])
            elif e['type'] == 'node':
                (sig if t.get('highway') == 'traffic_signals' else bus if t.get('highway') == 'bus_stop' else {})[e['id']] = (e['lon'], e['lat'])
    seg, val, src = [], [], []

    def add(pts, v, k):
        for a, b in zip(pts, pts[1:]):
            if a != b:
                seg.append((a, b)), val.append(v), src.append(k)
    for hw, g in ways.values():
        base = hw.replace('_link', '')
        if base not in CLASS:
            continue
        x, z = FRAME(*tr.transform(*np.array(g).T))
        add(list(zip(x, z)), CLASS[base] * (0.4 if hw != base else 1), 0)
    for name in {'hel': ['hel_aadt', 'fi_hel'], 'hml': ['fi_hml'], 'riga': []}[CITY]:
        for f in json.load(open(f'{SRC}/{name}.json'))['features']:
            p, g = f['properties'], f['geometry']
            v = p.get('kvl') or p.get('autot') or p.get('syksyn_kavl')
            if not v or not g:
                continue
            for line in g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]:
                x, z = FRAME(*np.array(line, float)[:, :2].T)
                add(list(zip(x, z)), float(v), 1)
    at = lambda d: np.array([FRAME(*tr.transform(*p)) for p in d.values()]).reshape(-1, 2)
    return np.array(seg), np.array(val), np.array(src), at(sig), at(bus)


def volumes(R, seg, val, src):
    """Vehicles a day on each road, by the nearest counted or classed line that runs its way."""
    L = shapely.linestrings(seg)
    T = STRtree(L)
    d = seg[:, 1] - seg[:, 0]
    d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    P, D, own = [], [], []
    for i, r in enumerate(R):
        g = r['line']
        s = np.linspace(0, g.length, max(2, int(g.length / 25) + 1) + 1)
        m = (s[:-1] + s[1:]) / 2
        a, b = shapely.get_coordinates(shapely.line_interpolate_point(g, np.maximum(m - 1, 0))), shapely.get_coordinates(shapely.line_interpolate_point(g, np.minimum(m + 1, g.length)))
        P.append((a + b) / 2), D.append((b - a) / np.maximum(np.hypot(*(b - a).T), 1e-9)[:, None]), own.append(np.full(len(m), i))
    P, D, own = np.concatenate(P), np.concatenate(D), np.concatenate(own)
    out = np.zeros((2, len(R)))
    for k, reach in ((0, 9.0), (1, 14.0)):
        i, j = T.query(shapely.points(P), predicate='dwithin', distance=reach)
        ok = (src[j] == k) & (np.abs((D[i] * d[j]).sum(1)) > 0.93)
        i, j = i[ok], j[ok]
        far = shapely.distance(shapely.points(P[i]), L[j])
        o = np.lexsort((far, i))
        i, j = i[o], j[o]
        first = np.r_[True, i[1:] != i[:-1]] if len(i) else np.zeros(0, bool)
        i, j = i[first], j[first]
        n, s = np.bincount(own[i], minlength=len(R)), np.bincount(own[i], val[j], minlength=len(R))
        all_ = np.bincount(own, minlength=len(R))
        good = n * 2 >= all_
        out[k, good] = (s / np.maximum(n, 1))[good]
    # (a count of a state road reaches a street beside it: only where the class says a street of that kind)
    v = np.where((out[1] > 0) & ((out[0] == 0) | (out[1] < out[0] * 6) & (out[0] >= 1000)), out[1], out[0])
    for i, r in enumerate(R):
        if v[i] == 0:
            v[i] = {'Põhimaantee': 25000, 'Tugimaantee': 12000, 'Kõrvalmaantee': 5000, 'Ramp või ühenduste': 5000, 'Tänav': 3000 if not r.get('nomark') and r['w'] > 7 else 300}.get(r['type'], 40)
    return v


# ------------------------------------------------------------------ streets out of the map's pieces
def lanes_of(r):
    """The lanes' middles, metres to the right of the road's line, and which way each goes (1: as the line does), as the painted lines have them."""
    w, t, l = r['w'], r['type'], r.get('l')
    one = l is not None and l < 0
    if not r.get('nomark') and (t in MAIN or t == 'Tänav') and w >= (5.5 if t in MAIN else 6.4) and not (l and abs(l) > (4 if w >= 11.5 else 2)):
        c = [-3 * w / 8, -w / 8, w / 8, 3 * w / 8] if w >= 11.5 else [(-w / 2 + (r.get('mark') or 0)) / 2, (w / 2 + (r.get('mark') or 0)) / 2]
    else:
        n = abs(l) if l else 2 if w >= 5.2 else 1
        n = max(1, min(n, int(w / 2.6)))
        c = [(-0.5 + (k + 0.5) / n) * w for k in range(n)]
    return [(o, 1 if one or o > 0.01 else -1 if o < -0.01 else 0) for o in c]


def chains(R):
    """Pieces that go on into one another with the same lanes, end to end: lists of (road, turned round)."""
    key = lambda p: (round(p[0] * 2), round(p[1] * 2))
    at = defaultdict(list)
    for i, r in enumerate(R):
        P = np.array(r['pts'], float)
        for e in (0, 1):
            a, b = (P[0], P[1]) if e == 0 else (P[-1], P[-2])
            d = (b - a) / max(1e-9, np.hypot(*(b - a)))
            at[key(a)].append((i, e, d))
    nxt = {}
    for k, l in at.items():
        pairs = []
        for a in range(len(l)):
            for b in range(a + 1, len(l)):
                (i, e, d), (j, f, g) = l[a], l[b]
                p, q = R[i], R[j]
                same = (p.get('l') or 0) == (q.get('l') or 0) and bool(p.get('nomark')) == bool(q.get('nomark')) and len(p['lanes']) == len(q['lanes']) and abs(p['w'] - q['w']) < 2.5
                if i == j or not same or (p.get('l') or 0) < 0 and e == f:
                    continue
                c = -float(d @ g) + (0.1 if p.get('name') == q.get('name') else 0)
                if c > 0.76:
                    pairs.append((c, (i, e), (j, f)))
        for c, a, b in sorted(pairs, reverse=True, key=lambda p: p[0]):
            if a not in nxt and b not in nxt:
                nxt[a], nxt[b] = b, a
    done, out = set(), []
    for i in range(len(R)):
        if i in done:
            continue
        # back to its beginning, then along it
        a, seen = (i, 0), {i}
        while a in nxt and nxt[a][0] not in seen:
            a = (nxt[a][0], 1 - nxt[a][1])
            seen.add(a[0])
        c = []
        while a is not None and a[0] not in done:
            done.add(a[0])
            c.append((a[0], a[1] == 1))
            a = nxt.get((a[0], 1 - a[1]))
        # (one that goes one way goes as its pieces do)
        if (R[c[0][0]].get('l') or 0) < 0 and c[0][1]:
            c = [(k, not t) for k, t in reversed(c)]
        out.append((c, a is not None))
    return out


def keep_points(P, V, tol=0.04, vtol=7, most=12.0):
    """Which of a line's points say all of it: within `tol` metres, `vtol` of 255 of what each carries, none further than `most` apart."""
    n = len(P)
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    st = [(0, n - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2:
            continue
        t = np.arange(1, b - a) / (b - a)
        q = np.hypot(*(P[a + 1:b] - P[a] - t[:, None] * (P[b] - P[a])).T) / tol
        if V is not None:
            q = np.maximum(q, np.abs(V[a + 1:b] - V[a] - t[:, None] * (V[b] - V[a])).max(1) / vtol)
        k = int(np.argmax(q))
        if q[k] > 1:
            k += a + 1
        elif (b - a) * STEP > most:
            k = (a + b) // 2
        else:
            continue
        keep[k] = True
        st += [(a, k), (k, b)]
    return keep


class Tiles:
    """What is written, by tile."""

    def __init__(self):
        self.t = defaultdict(lambda: [[], [], [], [], []])

    @staticmethod
    def of(x, z):
        return math.floor((x - G0) / TILE), math.floor((z - G0) / TILE)

    def runs(self, P, V=None):
        """A line cut where it goes from one tile into another: (tile, points, values, the first one's number along the line)."""
        P = np.asarray(P, float)
        n = len(P)
        L = (P - G0) / TILE
        Q, W, N = [P[0]], [None if V is None else V[0]], [0.0]
        for i in range(n - 1):
            a, b = L[i], L[i + 1]
            ts = []
            for k in (0, 1):
                lo, hi = sorted((a[k], b[k]))
                for g in range(math.ceil(lo + 1e-9), math.floor(hi - 1e-9) + 1):
                    ts.append((g - a[k]) / (b[k] - a[k]))
            for t in sorted(ts) + [1.0]:
                Q.append(P[i] + (P[i + 1] - P[i]) * t), W.append(None if V is None else V[i] + (V[i + 1] - V[i]) * t), N.append(i + t)
        Q = np.array(Q)
        out, i = [], 0
        while i < len(Q) - 1:
            T = self.of(*((Q[i] + Q[i + 1]) / 2))
            j = i + 1
            while j < len(Q) - 1 and self.of(*((Q[j] + Q[j + 1]) / 2)) == T:
                j += 1
            out.append((T, Q[i:j + 1], None if V is None else np.array(W[i:j + 1]), N[i]))
            i = j
        return out

    @staticmethod
    def cm(T, P):
        return np.clip(np.round((P - (G0 + T[0] * TILE, G0 + T[1] * TILE)) * 100), -32767, 32767).astype('<i2')

    def lane(self, P, V, s0):
        V = np.asarray(V, float)
        on = V.max(1) > 9
        i = 0
        while i < len(P):
            if not on[i]:
                i += 1
                continue
            j = i
            while j < len(P) and on[j]:
                j += 1
            a, b = max(0, i - 1), min(len(P), j + 1)
            if b - a > 2:
                k = np.flatnonzero(keep_points(P[a:b], V[a:b])) + a
                for T, q, v, n in self.runs(P[k], V[k]):
                    f = int(n)
                    along = s0 + (k[f] + (k[min(f + 1, len(k) - 1)] - k[f]) * (n - f)) * STEP
                    r = np.zeros(len(q), dtype=[('p', '<i2', 2), ('v', 'u1', 3)])
                    r['p'], r['v'] = self.cm(T, q), np.clip(np.round(v), 0, 255)
                    b_ = r.tobytes()
                    self.t[T][0].append(struct.pack('<HH', len(q), int(along / 2) & 0xffff) + b_ + b'\0' * (len(b_) & 1))
            i = j

    def crack(self, P, kind, seed):
        for T, q, _, _ in self.runs(P):
            self.t[T][1].append(struct.pack('<HBB', len(q), kind, seed) + self.cm(T, q).tobytes())

    def across(self, x, z, way, hl, seed, kind=0):
        T = self.of(x, z)
        p = self.cm(T, np.array([[x, z]]))
        self.t[T][2].append(p.tobytes() + struct.pack('<BBBB', int(way / math.pi * 256) & 255, min(255, round(hl * 20)), seed, kind))

    def strip(self, P, hw, tone):
        for T, q, _, _ in self.runs(P):
            self.t[T][3].append(struct.pack('<BBH', round(hw * 100), tone, len(q)) + self.cm(T, q).tobytes())

    def edge(self, P, much, seed):
        for T, q, _, _ in self.runs(P):
            self.t[T][4].append(struct.pack('<HBB', len(q), much, seed) + self.cm(T, q).tobytes())

    def write(self):
        sq = defaultdict(list)
        for (a, b), l in self.t.items():
            sq[a // 4, b // 4].append((a % 4, b % 4, l))
        d = f'{PUB}/wear'
        os.makedirs(d, exist_ok=True)
        for f in glob.glob(f'{d}/*.bin'):
            os.remove(f)
        n = z = 0
        have = {tuple(int(v) for v in q[:2]) for q in json.load(open(f'{TOWN or PUB}/meta.json'))['sector']['list']}
        done = []
        for (a, b), ts in sorted(sq.items()):
            if (a, b) not in have:
                continue
            o = struct.pack('<H', len(ts))
            for tx, tz, l in sorted(ts):
                body = b''.join(b''.join(k) for k in l)
                o += struct.pack('<BBHHHHHI', tx, tz, *(len(k) for k in l), len(body)) + body
            open(f'{d}/{a}_{b}.bin', 'wb').write(o)
            done.append(f'{a}_{b}')
            n += 1
            z += len(o)
        json.dump(done, open(f'{ROOT}/src/world/{CITY}/wearlist.json', 'w'), separators=(',', ':'))
        print(n, 'squares,', z // 1024, 'KB; the biggest', max(os.path.getsize(f) for f in glob.glob(f'{d}/*.bin')) // 1024, 'KB')
        print('lanes, cracks, across, strips, edges:', [sum(len(l[k]) for l in self.t.values()) for k in range(5)])


def smooth(v, m):
    return gaussian_filter1d(v, m / STEP, axis=0, mode='nearest') if len(v) > 2 else v


def noise(n, m, seed):
    """An even noise along a line, 0 to 1, that changes over `m` metres."""
    g = np.random.default_rng(seed)
    x = np.arange(n) * STEP / m
    k = g.random(int(x[-1] if n else 0) + 3)
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return k[i] * (1 - f) + k[i + 1] * f


# ------------------------------------------------------------------ Tartu, Tallinn, Pärnu, Rapla: the edges alone
def squared(b):
    """The map squares a box lies in."""
    i, j = np.meshgrid(*(np.arange(math.floor((b[k] - G0) / S), math.floor((b[k + 2] - G0) / S) + 1) for k in (0, 1)))
    return shapely.box(G0 + i * S, G0 + j * S, G0 + i * S + S, G0 + j * S + S)


def corners(f):
    """Where a hand-made place's pieces have their corners (tools/tartu/blender/forge.py), a cell of half a metre each."""
    b = open(f, 'rb').read()
    n = struct.unpack_from('<I', b, 0)[0]
    head = json.loads(b[4:4 + n])
    w = np.frombuffer(b, np.dtype([('p', '<u2', 3), ('o', 'u1', 6)]), head['corners'], 4 + n)['p'][:, ::2].astype(float)
    i = 0
    for x, _, z, step, count in head['squares']:
        w[i:i + count] = w[i:i + count] * step + (x, z)
        i += count
    return np.unique(np.round(w * 2), axis=0) / 2


def ours(dump):
    """The edges without a kerb where streets are lines as wide as the map says and, in Tallinn, the city's own carriageways. `dump` is what the running game knows of its
    roads (tools/roadside-dump.mjs): the ones mended by hand, the ground painted by hand, the bridges, the town at the end of the city's road."""
    D = json.load(open(dump))
    M = json.load(open(f'{TOWN or PUB}/meta.json'))['sector']
    squares = {f'{a}_{b}' for a, b, *_ in M['list']}
    own = lambda kind, q: TOWN if TOWN and q in M.get('own' if kind == 'sec' else 'ownsv', []) else PUB
    A = [dict(name=r.get('n') or '', type=r['t'], w=r['w'], s=r.get('s'), e=r.get('e'), pts=r['p']) for r in D['roads']]
    paint = [a for d in (PUB, TOWN) if d for a in json.load(open(f'{d}/vectors.json'))['areas'] if len(a['outer']) > 2]       # (the town at the road's end has a file of its own)
    for q in sorted(set(M.get('sv') or []) & squares):
        f = f'{own("sv", q)}/sv/{q}.json'
        if os.path.exists(f):
            f = json.load(open(f))
            A += f.get('roads', [])
            paint += [a for a in f.get('areas') or [] if len(a['outer']) > 2]
    whole = lambda a: Polygon([p[:2] for p in a['outer']], [[p[:2] for p in h] for h in a.get('holes') or [] if len(h) > 2]).buffer(0)
    A = [r for r in A if len(r['pts']) > 1]
    for r in A:
        r['line'] = LineString([p[:2] for p in r['pts']])
    tree = lambda l: STRtree(np.array([g for g in l if not g.is_empty], object))
    way = [r for r in A if r['type'] in STREET and r['w'] >= 3 and not r.get('e') and r.get('s') != 4]
    R = [r for r in way if not r.get('s') and (r['type'] != 'Muu tee' or r.get('name'))]
    print(len(R), 'pieces of street,', round(sum(r['line'].length for r in R) / 1000), 'km')
    # what is tarmac there: Tallinn's own carriageways where it has them, elsewhere the lines at their width
    drive, cov = {}, {}
    for q in sorted(set(M.get('bm') or []) & squares):
        a, b = map(int, q.split('_'))
        m, c = json.load(open(f'{PUB}/bm/{q}.json')), (G0 + a * S, G0 + b * S)
        at = lambda rs: [np.asarray(r, float).reshape(-1, 2) / 10 + c for r in rs]
        drive[a, b], cov[a, b] = at(m.get('drive', [])), at(m['cov']) if m.get('cov') else None
    with Pool(4) as pool:
        TD = dict(zip(drive, pool.imap(evenodd, drive.values(), 8)))
    # (what the national map draws as one piece of road: junctions, whole towns' streets, those cut in map squares)
    lots = [g for a in paint if a['t'] == 1 for g in shapely.get_parts(whole(a))]
    lots = STRtree([k for g in lots for k in (shapely.get_parts(shapely.intersection(g, squared(g.bounds)).ravel()) if shapely.get_num_coordinates(g) > 400 else [g]) if k.area > 0])
    TG, inner = STRtree([r['line'].buffer(r['w'] / 2, quad_segs=3) for r in way]), {k: evenodd(c) if c else None for k, c in cov.items()}

    def ground(a, b, x0, z0):
        got = []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = a + i, b + j
                x, z = G0 + q[0] * S, G0 + q[1] * S
                box = shapely.box(max(x, x0 - 20), max(z, z0 - 20), min(x + S, x0 + S + 20), min(z + S, z0 + S + 20))
                if q not in TD or inner[q] is not None:
                    k = TG.query(box, predicate='intersects')
                    if q in TD:                                                # (a street that lies in what the city's map covers is painted from that)
                        k = np.array([n for n in k if not shapely.covers(inner[q], way[n]['line'])], int)
                    got += list(shapely.intersection(TG.geometries[k], box))
                got += list(shapely.intersection(lots.geometries[lots.query(box, predicate='intersects')], box))
                if q in TD:
                    got.append(TD[q].intersection(box))
        return shapely.union_all([shapely.buffer(g, 0.06) for g in got if not g.is_empty]) if got else None

    # what else is hard ground there or made by hand: no edge beside it
    stone, walks, kerbs, hard, inside = [], [], [], [], []
    for q in sorted(squares):
        a, b = map(int, q.split('_'))
        for l, g in zip((stone, walks, kerbs, hard), paved(q, G0 + a * S, G0 + b * S)):
            l += g
    f = os.path.join(ROOT, 'public', 'data', ONLY[2])
    for f in sorted(glob.glob(f'{f}/*.bin')) or [f]:
        b = unpacked(f)
        o = 8
        for _ in range(struct.unpack_from('<I', b, 4)[0]):
            x, z, m = struct.unpack_from('<iiH', b, o)
            d = np.frombuffer(b, np.dtype([('d', '<i2', 2), ('more', 'u1', 4)]), m, o + 16)
            o += 16 + m * 8
            if m > 1:
                l = LineString((np.cumsum(d['d'].astype(int), 0) + (x, z)) / 100)
                kerbs.append(l)
                inside.append(l.buffer(7.5, single_sided=True))                # (the tarmac is painted out to a measured stone: src/world/roadtex.js, toTheStone)
    hard += [whole(a) for a in paint if a['t'] != 1]
    hard += [r['line'].buffer(r['w'] / 2) for r in A if r['type'] not in STREET or r['w'] < 3 or r.get('s') == 4]
    hand = [Polygon([p[:2] for p in a['outer']]).buffer(0) for a in D['over'] if len(a['outer']) > 2]
    hand += [LineString(d['pts']).buffer(max(d.get('ws') or [d['hw']]) + 3) for d in D['decks'] if len(d['pts']) > 1]
    made = np.concatenate([corners(f) for f in glob.glob(f'{ROOT}/public/data/{ONLY[0] or "tartu"}/bake/forge/*.bin')] or [np.zeros((0, 2))])
    off = off_laps()
    shapely.prepare(off)
    T, km = Tiles(), defaultdict(float)
    edges(T, km, M, R, off, ground, (
        (tree(hard + walks + inside), None), (tree(kerbs + [w.exterior for w in walks if not w.is_empty]), 1.3),
        (tree([Polygon(r).buffer(0) for r in stone if len(r) > 2]), 1.5), (tree(hand), 0.8), (STRtree(shapely.points(made)), 1.6)),
        tree(kerbs + [r['line'] for r in A if r['type'] == 'Kergliiklustee']))
    print({k: round(q, 1) for k, q in km.items()})
    T.write()


WORK = {}


def edges_in(ab):
    return WORK['edges'](ab)


def edges(T, km, M, R, off, ground, clear, between=None):
    """The edges of tarmac without a kerb: ground(square, its corner) the carriageways there, clear what none lies near ((a tree of shapes, how near or None: on it), ...),
    between what may not lie between an edge and its street (lines)."""
    SR = STRtree([r['line'] for r in R])

    def edges_of(ab):
        a, b = ab
        got = []
        x0, z0 = G0 + a * S, G0 + b * S
        g = ground(a, b, x0, z0)
        if g is None or g.is_empty:
            return got
        shapely.prepare(g)
        for poly in shapely.get_parts(g):
            if poly.geom_type != 'Polygon' or poly.area < 60:
                continue
            for ring in [orient(poly).exterior, *orient(poly).interiors]:
                nn = int(ring.length / STEP)
                if nn < 5 or (ONLY and not ring.is_ccw and Polygon(ring).area < 1200):      # (an island in the street has a kerb, measured or not)
                    continue
                s = np.arange(nn + 1) / nn * ring.length
                P = shapely.get_coordinates(shapely.line_interpolate_point(ring, s % ring.length))
                D = np.roll(P[:-1], -1, 0) - np.roll(P[:-1], 1, 0)
                D /= np.maximum(np.hypot(*D.T), 1e-9)[:, None]
                D = np.r_[D, D[:1]]
                out = np.c_[D[:, 1], -D[:, 0]]                             # (its inside lies to the left of an outline that turns anticlockwise in x, z)
                q = shapely.points(P + out * 0.9)
                ok = ~shapely.intersects(g, q)
                in_ = (P[:, 0] >= x0) & (P[:, 0] < x0 + S) & (P[:, 1] >= z0) & (P[:, 1] < z0 + S)
                ok &= in_ & ~shapely.intersects(off, q)
                if not ok.any():
                    continue
                for tr, dist in clear:
                    if len(tr.geometries):
                        ok[tr.query(q, predicate='intersects')[0] if dist is None else tr.query(q, predicate='dwithin', distance=dist)[0]] = False
                # the street it belongs to: how small and how busy
                i, j = SR.query(shapely.points(P), predicate='dwithin', distance=14)
                dd = shapely.distance(shapely.points(P[i]), SR.geometries[j]) - np.array([R[k]['w'] / 2 for k in j]) if len(j) else np.zeros(0)
                near = np.full(len(P), -1)
                od = np.argsort(-dd)
                near[i[od]] = j[od]
                far = np.full(len(P), 99.0)
                far[i[od]] = dd[od]
                ok &= (near >= 0) & (far < (3.6 if ONLY else 2.2))
                if between is not None and ok.any():
                    k = np.flatnonzero(ok)
                    ok[k[between.query(shapely.shortest_line(shapely.points(P[k]), SR.geometries[near[k]]), predicate='intersects')[0]]] = False
                k = 0
                while k < len(P):
                    if not ok[k]:
                        k += 1
                        continue
                    m = k
                    while m < len(P) and ok[m] and near[m] >= 0 and m - k < 100:
                        m += 1
                    if m - k > 3:
                        r = R[near[(k + m) // 2]]
                        much = 0.45 + 0.4 * chance(name_sum(r.get('name') or 'x') + near[k], 6, 1)
                        much *= 1.1 if r['w'] < 6.5 else 0.85 if r['w'] < 9 else 0.6
                        much *= 0.4 if r.get('edges') or r['type'] == 'Põhimaantee' else 0.6 if ONLY and r['type'] == 'Tugimaantee' else 1
                        q_ = P[k:m]
                        got.append((q_[keep_points(q_, None, 0.06, most=16)], int(min(1, much) * 255), int(chance(int(P[k, 0] * 10), int(P[k, 1] * 10), 3) * 255), (m - k) * STEP / 1000))
                    k = m if m > k + 1 else k + 1
        return got

    WORK['edges'] = edges_of
    with Pool(4) as pool:
        for got in pool.imap(edges_in, [q[:2] for q in M['list']], 4):
            for q, much, seed, l in got:
                T.edge(q, much, seed)
                km['edges'] += l


def main():
    v = json.load(open(f'{PUB}/vectors.json'))
    R = [r for r in v['roads'] if r['type'] in STREET and len(r['pts']) > 1 and not r.get('s') and not r.get('e') and (r['type'] != 'Muu tee' or r.get('name')) and r['w'] >= 3]
    for r in R:
        r['line'] = LineString([p[:2] for p in r['pts']])
        r['L'] = r['line'].length
        r['lanes'] = lanes_of(r)
    R = [r for r in R if r['L'] > 0.5]
    seg, val, src, sig, bus = traffic()
    V = volumes(R, seg, val, src)
    print(len(R), 'pieces of street,', round(sum(r['L'] for r in R) / 1000), 'km;', len(sig), 'lights,', len(bus), 'stops')
    off = off_laps()
    shapely.prepare(off)
    # the squares' own stone, pavements, kerbs and carriageways
    M = json.load(open(f'{PUB}/meta.json'))['sector']
    stone, walks, kerbs, hard, drive, bars, zebra = [], [], [], [], {}, [], []
    for a, b, *_ in M['list']:
        x0, z0, q = G0 + a * S, G0 + b * S, f'{a}_{b}'
        if CITY != 'hml':
            for l, g in zip((stone, walks, kerbs, hard), paved(q, x0, z0)):
                l += g
            f = f'{PUB}/bm/{q}.json'
            if os.path.exists(f):
                m = json.load(open(f))
                drive[a, b] = [np.asarray(r, float).reshape(-1, 2) / 10 + (x0, z0) for r in m.get('drive', [])]
                k = np.array(m.get('marks', []), float).reshape(-1, 5)
                k[:, :4] = k[:, :4] / 100 + (x0, z0, x0, z0)
                bars.append(k[k[:, 4] == 40][:, :4]), zebra.append(k[k[:, 4] == 50][:, :4])
    if CITY == 'hml':
        k = np.array(v['extraBars'], float).reshape(-1, 6)
        zebra.append(k[np.abs(k[:, 4] - 0.5) < 0.05][:, :4])
        b = unpacked(f'{PUB}/walks.bin')
        n, o = struct.unpack_from('<I', b, 4)[0], 8
        for _ in range(n):
            x, z, m = struct.unpack_from('<iiH', b, o)
            d = np.frombuffer(b, np.dtype([('d', '<i2', 2), ('w', 'u1'), ('h', 'u1')]), m, o + 16)
            o += 16 + m * 6
            p = np.cumsum(d['d'].astype(int), 0) + (x, z)
            if m > 1:
                kerbs.append(LineString(p / 100))
        hard = [Polygon(a['outer']).buffer(0) for a in v['areas'] if len(a['outer']) > 2]
    bars = np.concatenate(bars) if bars else np.zeros((0, 4))
    zebra = np.concatenate(zebra) if zebra else np.zeros((0, 4))
    stone = [Polygon(r).buffer(0) for r in stone if len(r) > 2]
    tree = lambda l: STRtree(np.array(l, object)) if len(l) else STRtree([])
    Tstone, Thard = tree(stone), tree([g for g in hard + walks if not g.is_empty])
    Tkerb = tree(kerbs + [w.exterior for w in walks if not w.is_empty])
    # ---- the streets, end to end
    C = chains(R)
    links = STRtree([r['line'] for r in R])
    caps = np.array([r['line'].buffer(r['w'] / 2, cap_style='flat') for r in R], object)
    rank = V + np.array([len(r['lanes']) + chance(i, 7, 9) for i, r in enumerate(R)])
    ends = defaultdict(int)
    for r in R:
        for p in (r['pts'][0], r['pts'][-1]):
            ends[round(p[0]), round(p[1])] += 1
    lone = lambda p, w: (0.0 if ends[round(p[0]), round(p[1])] == 1 else w / 2 + 1.5)
    T = Tiles()
    lit = STRtree(shapely.points(sig)) if len(sig) else None
    B = shapely.linestrings(bars.reshape(-1, 2, 2)) if len(bars) else np.zeros(0, object)
    Tbar = STRtree(B)
    Z = STRtree(shapely.linestrings(zebra.reshape(-1, 2, 2))) if len(zebra) else None
    lanes, km = [], defaultdict(float)
    for ci, (c, ring) in enumerate(C):
        # its middle line every 2 m, what each point's piece is
        pts, wid, own, loc = [], [], [], []
        for i, turned in c:
            r = R[i]
            n = max(1, round(r['L'] / STEP))
            s = (np.arange(n) + 0.5) / n * r['L']
            if turned:
                s = s[::-1]
            pts.append(shapely.get_coordinates(shapely.line_interpolate_point(r['line'], s)))
            wid.append(np.full(n, r['w'])), own.append(np.full(n, i)), loc.append(s)
        P, W, own, loc = np.concatenate(pts), smooth(np.concatenate(wid), 6), np.concatenate(own), np.concatenate(loc)
        first, last = R[c[0][0]]['pts'][-1 if c[0][1] else 0][:2], R[c[-1][0]]['pts'][0 if c[-1][1] else -1][:2]
        if len(P) < 4 or sum(R[i]['L'] for i, _ in c) < 14:
            continue
        P = np.concatenate([[first], P, [last]])
        W, own, loc = np.r_[W[0], W, W[-1]], np.r_[own[0], own, own[-1]], np.r_[loc[0], loc, loc[-1]]
        # (even steps, or the smoothing pulls)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        n = max(4, round(s[-1] / STEP) + 1)
        e = np.linspace(0, s[-1], n)
        near = np.clip(np.searchsorted(s, e), 0, len(s) - 1)
        P0 = np.c_[np.interp(e, s, P[:, 0]), np.interp(e, s, P[:, 1])]
        P, W, own, loc = P0.copy(), np.interp(e, s, W), own[near], loc[near]
        P[1:-1] = gaussian_filter1d(P0, 1.8, axis=0, mode='nearest')[1:-1]
        D = np.gradient(P, axis=0)
        D /= np.maximum(np.hypot(*D.T), 1e-9)[:, None]
        Nr = np.c_[-D[:, 1], D[:, 0]]                                      # to the right (x east, z south)
        r0, turned0 = R[c[0][0]], c[0][1]
        flow = np.average(V[own])
        # new, old and opened stretches
        old, blank = np.zeros(n), np.zeros((n, 2))                         # (the left and the right half)
        name = name_sum(r0.get('name') or '') if r0.get('name') else ci * 7919
        for i, turned in c:
            r = R[i]
            was, cut = years(r, (lone(r['pts'][0], r['w']), lone(r['pts'][-1], r['w'])))
            k = own == i
            if was == 1:
                blank[k] = 1
            elif was == 2:
                old[k] = 1
            if cut:
                k = k & (loc > cut[0] - 1) & (loc < cut[1] + 1)
                for h, sd in ((0, -1), (1, 1)):
                    if cut[2] == 0 or cut[2] * (-1 if turned else 1) == sd:
                        blank[k, h] = 1
        G = shapely.points(P)
        skip = shapely.contains_properly(off, G)
        if len(Tstone.geometries):
            skip[Tstone.query(G, predicate='intersects')[0]] = True
        # where a busier street crosses or takes over
        lower, cross = np.zeros(n, bool), np.zeros(n, bool)
        mine = {i for i, _ in c}
        j = links.query(LineString(P).buffer(14), predicate='intersects')
        j = [k for k in j if k not in mine]
        for k in j:
            q = R[k]
            hit = shapely.contains_xy(caps[k], P[:, 0], P[:, 1])
            if not hit.any():
                continue
            a = np.flatnonzero(hit)
            m = a[len(a) // 2]
            g = q['line']
            t = g.project(G[m])
            u = shapely.get_coordinates([g.interpolate(max(0, t - 1)), g.interpolate(min(g.length, t + 1))])
            u = (u[1] - u[0]) / max(1e-9, np.hypot(*(u[1] - u[0])))
            if abs(u @ D[m]) < 0.9:
                cross |= hit
            if rank[k] > rank[c[0][0]] or V[k] > flow:
                lower |= hit
        # ---- each lane
        age = 0.78 + 0.42 * chance(name, 3, 9)
        for oi, (o, way) in enumerate(R[c[0][0]]['lanes']):
            if turned0 and way:
                o, way = (o, way) if r0.get('l') and r0['l'] < 0 else (-o, -way if way else way)
                if not (r0.get('l') and r0['l'] < 0):
                    way = 1 if o > 0 else -1
            w0 = r0['w']
            Q = P + Nr * (o * W / w0)[:, None]
            nl = len(R[c[0][0]]['lanes'])
            both = 1 if way == 0 else 1
            per = V[own] / max(1, nl) * both * (0.5 if r0.get('l') and r0['l'] < 0 and r0['type'] != 'Tänav' and V[own].max() > 9000 else 1)
            right = o == max(q[0] for q in R[c[0][0]]['lanes']) if way >= 0 else o == min(q[0] for q in R[c[0][0]]['lanes'])
            per = per * (1.15 if right and nl > 2 else 0.85 if nl > 2 else 1)
            worn = np.clip((np.log10(np.maximum(per, 1)) - 2.9) / 1.2, 0, 1)
            worn = np.clip(worn * age * (1 + 0.2 * old), 0, 1)
            worn *= 0.72 + 0.5 * noise(n, 90, name + oi * 13)            # (stretches of a street are worn more than others)
            worn = np.clip(worn, 0, 1)
            half_ = blank[:, 1 if o > 0.3 else 0] if abs(o) > 0.3 else blank.max(1)
            stop = np.zeros(n)
            s = np.arange(n) * (e[1] - e[0])

            def halt(at, long, k, after=2.0, back=0.0):
                """A stopping zone that ends `back` metres before `at`, as this lane goes."""
                d = (at - s if way >= 0 else s - at) - back                # metres still to go
                z = np.where(d >= 0, np.clip((long - d) / (long * 0.65), 0, 1), np.clip(1 + d / after, 0, 1)) * k
                np.maximum(stop, z, out=stop)
            LQ = LineString(Q)
            marked = []
            if len(B):
                for k in Tbar.query(LQ, predicate='intersects'):
                    u = bars[k, 2:] - bars[k, :2]
                    at = LQ.project(LQ.intersection(B[k]).centroid) / LQ.length * s[-1]
                    m = min(n - 1, int(at / (e[1] - e[0])))
                    if abs(u @ D[m]) / max(1e-9, np.hypot(*u)) < 0.6:
                        marked.append(at)
                        near_sig = lit is not None and len(lit.query(shapely.Point(Q[m]), predicate='dwithin', distance=32)) > 0
                        halt(at, 38 if near_sig else 24, 1.0 if near_sig else 0.7)
            # the ways into a crossing: before lights, and more gently where it gives way
            into = np.flatnonzero(cross[1:] & ~cross[:-1]) if way >= 0 else np.flatnonzero(cross[:-1] & ~cross[1:])
            for m in into:
                if any(abs(at - s[m]) < 26 for at in marked):
                    continue
                near_sig = lit is not None and len(lit.query(shapely.Point(Q[m]), predicate='dwithin', distance=24)) > 0
                before = 2.5
                if Z is not None and len(Z.query(shapely.Point(Q[m]), predicate='dwithin', distance=7)):
                    before = 7.0
                if near_sig:
                    halt(s[m], 34, 1.0, 5, before)
                elif lower[min(n - 1, m + 1) if way >= 0 else m]:
                    halt(s[m], 14, 0.55, 3, 1.0)
            if way:
                end, lowend = (n - 1, lower[-3:].any()) if way > 0 else (0, lower[:3].any())
                near_sig = lit is not None and len(lit.query(shapely.Point(Q[end]), predicate='dwithin', distance=24)) > 0
                if near_sig and not marked and not len(into):
                    halt(s[end], 34, 1.0, 4, 6)
            lanes.append(dict(Q=Q, D=D * (way or 1), worn=worn, stop=stop, blank=half_, lower=lower, skip=skip, way=way, s=s, o=o, w=W, per=per, chain=ci, right=right, cross=cross, seed=name + oi, name=r0.get('name')))
        # ---- cracks and pipes over the whole street
        wm = float(np.median(W))
        busy = float(np.clip((math.log10(max(flow, 1)) - 2.4) / 1.9, 0, 1))
        clear = ~(skip | lower | cross) & (blank.max(1) == 0)
        g = np.random.default_rng(name * 31 + ci)
        crackly = 0.25 + 0.75 * chance(name, 4, 8) + 0.5 * old.mean()       # (some streets hardly, some all over)
        if wm >= 4.5 and crackly > 0.45:
            at = g.uniform(8, 40)
            while at < s[-1] - 6:
                m = int(at / (e[1] - e[0]))
                if clear[m]:
                    whole = g.random() < 0.45
                    hl = W[m] / 2 - 0.25 if whole else W[m] * g.uniform(0.14, 0.24)
                    side = 0 if whole else g.choice([-1, 1]) * (W[m] / 2 - 0.3 - hl)
                    p = P[m] + Nr[m] * side
                    way_ = (math.atan2(Nr[m, 1], Nr[m, 0]) + g.normal(0, 0.09)) % math.pi
                    while hl > 0:                                          # (pieces of 6 m at most, or one spans two squares of ground)
                        T.across(p[0], p[1], way_, hl, int(g.integers(256)), 0)
                        break
                    km['across'] += 1
                at += g.uniform(9, 34) / min(1.3, crackly)
            # and along the joint between two lanes, or beside a track
            at = g.uniform(0, 60)
            while at < s[-1] - 16:
                l = g.uniform(12, 48)
                a, b = int(at / (e[1] - e[0])), int(min(at + l, s[-1]) / (e[1] - e[0]))
                if b - a > 5 and clear[a:b].all():
                    side = g.normal(0, 0.12) + (0 if g.random() < 0.6 and len(r0['lanes']) % 2 == 0 else g.choice([-1, 1]) * wm * g.uniform(0.2, 0.42))
                    q = P[a:b] + Nr[a:b] * side
                    k = keep_points(q, None, 0.05, most=14)
                    T.crack(q[k], 0, int(g.integers(256)))
                    km['along'] += l / 1000
                at += l + g.uniform(30, 170) / min(1.3, crackly)
        # a pipe laid: along the street in the wheels' or the gutter's way, or straight across
        at = g.uniform(20, 260)
        while wm >= 5 and at < s[-1] - 14:
            m = int(at / (e[1] - e[0]))
            if g.random() < 0.34:
                if clear[max(0, m - 2):m + 3].all():
                    hl = W[m] / 2 - 0.1
                    q = np.array([P[m] - Nr[m] * hl, P[m] + Nr[m] * (hl if g.random() < 0.6 else 0.2)])
                    T.strip(q, g.uniform(0.32, 0.6), int(g.integers(70, 200)))
                    km['strips'] += 1
            else:
                l = 10 + 60 * g.random() ** 1.4
                a, b = m, int(min(at + l, s[-1]) / (e[1] - e[0]))
                if b - a > 4 and clear[a:b].all():
                    hw = g.uniform(0.34, 0.7)
                    side = g.choice([-1, 1]) * g.uniform(0.6, max(0.7, wm / 2 - hw - 0.35))
                    q = P[a:b] + Nr[a:b] * side
                    T.strip(q[keep_points(q, None, 0.05, most=14)], hw, int(g.integers(70, 200)))
                    km['strips'] += 1
                at += l
            at += g.uniform(120, 420)
    # ---- bus stops: the lane beside each, on the stop's side
    stops = []
    f = f'{PUB}/busstops.json'
    if os.path.exists(f):
        stops = [(p[0], p[1]) for p in json.load(open(f))['stops'] if p[3]]
    if CITY == 'hml':
        stops = [tuple(p) for p in bus]
    TL = STRtree([LineString(l['Q']) for l in lanes])
    n = 0
    for x, z in stops:
        p = shapely.Point(x, z)
        best = None
        for k in TL.query(p, predicate='dwithin', distance=11):
            l = lanes[k]
            if not l['way'] or not l['right'] or l['per'].max() < 300:
                continue
            d = np.hypot(*(l['Q'] - (x, z)).T)
            m = int(np.argmin(d))
            u = l['D'][m]
            if (x - l['Q'][m, 0]) * -u[1] + (z - l['Q'][m, 1]) * u[0] < 0.5:                 # (it stands to the right of who drives there)
                continue
            if best is None or d[m] < best[0]:
                best = d[m], k, m
        if best:
            l, m = lanes[best[1]], best[2]
            d = (l['s'] - l['s'][m]) * l['way']                              # (ahead of the shelter as the bus goes)
            np.maximum(l['stop'], np.where(d > 0, np.clip(1 - (d - 7) / 5, 0, 1), np.clip(1 - (-d - 9) / 14, 0, 1)) * 0.95, out=l['stop'])
            l['worn'] = np.maximum(l['worn'], np.where(np.abs(d) < 22, 0.5 * np.clip((22 - np.abs(d)) / 8, 0, 1), 0))
            n += 1
    # ---- the lanes written
    for l in lanes:
        gone = l['skip'] | l['lower']
        # (nothing goes on before its ends: it fades out over the last metres)
        fade = smooth((~gone).astype(float), 1.6) * ~gone
        ease = np.clip(np.minimum(l['s'], l['s'][-1] - l['s']) / 5, 0.15, 1)
        fade = np.clip(fade * 1.15, 0, 1) * np.where((l['s'] < 5) | (l['s'] > l['s'][-1] - 5), ease, 1)
        new = smooth(l['blank'].astype(float), 1.0)
        worn = l['worn'] * fade * (1 - 0.94 * new)
        stop = l['stop'] * fade * (1 - 0.7 * new) * np.clip(0.35 + (np.log10(np.maximum(l['per'], 1)) - 2) / 1.6, 0.25, 1)
        worn = np.clip(worn + 0.3 * stop, 0, 1)
        oil = np.clip(0.55 * l['worn'] + 0.75 * l['stop'], 0, 1) * fade * (1 - new) * (0.6 + 0.5 * chance(l['seed'], 5, 5)) * (l['per'] > 500)
        l['write'] = np.c_[worn, stop, oil] * 255
        T.lane(l['Q'] if l['way'] >= 0 else l['Q'][::-1], l['write'] if l['way'] >= 0 else l['write'][::-1], (l['seed'] % 500) * 2 if l['way'] >= 0 else (l['seed'] % 500) * 2)
        km['lanes'] += (l['write'][:, 0] > 9).sum() * STEP / 1000
        km['strong'] += (l['write'][:, 0] > 130).sum() * STEP / 1000
        km['stop'] += (l['write'][:, 1] > 100).sum() * STEP / 1000
    print(n, 'of', len(stops), 'bus stops beside a lane')
    # ---- the edges without a kerb
    if CITY == 'hml':
        soft = [r for r in v['roads'] if r['type'] in STREET and len(r['pts']) > 1 and r['w'] >= 3 and not r.get('e')]
        TG = STRtree([LineString(r['pts']).buffer(r['w'] / 2, quad_segs=3) for r in soft])
    with Pool(4) as pool:                                                     # (a square at a time, on as many cores as there are)
        TD = dict(zip(drive, pool.imap(evenodd, drive.values(), 8)))

    def ground(a, b, x0, z0):
        """The carriageways of a square and 20 m round it."""
        if CITY == 'hml':
            return shapely.union_all(TG.geometries[TG.query(shapely.box(x0 - 20, z0 - 20, x0 + S + 20, z0 + S + 20))]).intersection(shapely.box(x0 - 20, z0 - 20, x0 + S + 20, z0 + S + 20))
        around = [TD[a + i, b + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if (a + i, b + j) in TD]
        return shapely.union_all([shapely.clip_by_rect(q, x0 - 20, z0 - 20, x0 + S + 20, z0 + S + 20).buffer(0.06) for q in around]) if around else None

    edges(T, km, M, R, off, ground, ((Thard, None), (Tkerb, 1.3), (Tstone, 1.5)))
    print({k: round(q, 1) for k, q in km.items()})
    T.write()


if __name__ == '__main__':
    ours(ARG['dump']) if ONLY else main()
