"""Riga's railway and tram lines with their wires, and the trolleybuses' wires, for src/world/hel/rails.js: public/data/riga/rails.json.

    python3 -I tools/riga/rails.py         (some 4 minutes, 1.5 GB; after ground.py, houses0.py, street.py and bake.py; before platforms.py and quays.py)
    python3 -I tools/riga/rails.py low     (20 s: only the poles and wires under bridges once more, after the bridges have changed)

Helsinki's tool (tools/hel/rails.py: what the file holds is told there) on Riga's own sources. Where a track runs is OpenStreetMap's (c OpenStreetMap
contributors, ODbL). What a tram's lies in: a street's own surface where it runs in the street (work/street.pkl), else grass where the infrared photo is
green between and beside the rails, ballast where it is not (setts in the middle of the city). The trams' gauge is the railway's nearly (1524 mm; rails.js SMALL). A tram's wire hangs from the
houses' walls or from poles, as Helsinki's; the trolleybuses' go the same way, over each direction's lane by the kerb, on the streets that OpenStreetMap says have them
(trolley_wire=yes): a list of their own, u, like s, each drawn as two wires 0.6 m apart.
Nothing inside the race track's ground (track.json), nothing of what is only planned, being built or taken up (Rail Baltica's).
"""
import json
import math
import os
import pickle
import sys

import numpy as np
import shapely
from shapely.geometry import LineString
from shapely.ops import linemerge, unary_union
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground  # noqa: E402
import osm  # noqa: E402
import photo  # noqa: E402
import under  # noqa: E402

R = C.hel('rails')
SLOW = ('yard', 'siding', 'spur')


def track():
    """The race track's ground, which is another thread's."""
    return shapely.make_valid(shapely.Polygon(json.load(open(os.path.join(C.HERE, 'track.json')))))


class Streets:
    """work/street.pkl by place; without that file every tram's track lies in what the photo says."""

    def __init__(self):
        f = os.path.join(C.SRC, 'work', 'street.pkl')
        self.a = pickle.load(open(f, 'rb')) if os.path.exists(f) else []
        self.tree = shapely.STRtree([q['g'] for q in self.a])


def green(p):
    """How green the ground is at some points (the infrared photo's vegetation index over a metre and a half): nan where there is no photo."""
    out = np.full(len(p), np.nan)
    cell = np.floor(p / 200).astype(int)
    for c in np.unique(cell, axis=0):
        m = (cell == c).all(1)
        x0, z0 = c * 200 - 4
        a = photo.crop('cir', x0, z0, x0 + 208, z0 + 208, 416).astype(float)
        if not a.any():
            continue
        v = (a[..., 0] - a[..., 1]) / np.maximum(a[..., 0] + a[..., 1], 1)
        i, j = ((p[m][:, 1] - z0) * 2).astype(int), ((p[m][:, 0] - x0) * 2).astype(int)
        out[m] = np.mean([v[i + a_, j + b_] for a_ in (-2, -1, 0, 1, 2) for b_ in (-2, -1, 0, 1, 2)], axis=0)
    return out


def material(streets, points):
    """What a tram's track lies in at some points: one of the kinds of rails.py."""
    out = np.zeros(len(points), int)
    p = shapely.points(points)
    i, j = streets.tree.query(p, predicate='within')
    for a, b in zip(i, j):
        q = streets.a[b]
        if q['role'] in ('path', 'stairs'):
            continue
        k = {'setts': R.SETTS, 'concrete': R.CONCRETE, 'gravel': R.BALLAST, 'earth': R.BALLAST}.get(q['mat'], R.ASPHALT)
        if q['role'] == 'isle' and k == R.ASPHALT:        # (a track's own strip between the lanes: as the photo has it)
            continue
        if not out[a] or q['role'] == 'drive':
            out[a] = k
    i, _ = N.deck.query(p, predicate='within')
    out[i] = np.where(out[i] > 0, out[i], R.ASPHALT)
    left = out == 0
    if left.any():
        v = green(np.asarray(points)[left])
        q = np.asarray(points)[left]
        town = (np.hypot(q[:, 0] - 900, q[:, 1] - 300) < 1700) & (q[:, 0] > 0)       # (in the middle of the city a track of its own lies in setts too: the street photographs, the market's and the opera's)
        out[left] = np.where(v > 0.12, R.GRASS, np.where(town, R.SETTS, R.BALLAST))
    return out


def rounded(q, wide=3.0):
    """A map's line turns in corners: each point of it is the mean of some metres round it now. Its two ends stay."""
    g = LineString(q)
    n = max(2, int(g.length))
    p = shapely.get_coordinates(shapely.line_interpolate_point(g, np.linspace(0, g.length, n + 1)))
    m = min(n, 10)
    p = np.concatenate([2 * p[0] - p[m:0:-1], p, 2 * p[-1] - p[-2:-m - 2:-1]])
    return ndimage.gaussian_filter1d(p, wide * n / g.length, axis=0, truncate=m / wide)[m:m + n + 1]


def bent(tracks, kind):
    """The trams' tracks as rails are laid. On the map a branch leaves its track at once, 10 to 30 degrees to its side: it starts some
    metres before the switch now, on the track it leaves, and goes off from there in a bend."""
    G = [g for _, _, g in tracks]
    T = shapely.STRtree(G)
    ang = lambda u, v: abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], float(u @ v))))
    out, n = [], 0
    for i, (c, wired, g) in enumerate(tracks):
        if c != kind:
            out.append((c, wired, g))
            continue
        q = np.asarray(g.coords)
        for turn in (0, 1):                                # (its start, then its end)
            e, u = q[0], q[1] - q[0]
            best = None
            for j in T.query(shapely.Point(e).buffer(0.05), predicate='intersects'):
                if j == i or tracks[j][0] != kind:
                    continue
                w = np.asarray(G[j].coords)
                s = int(np.argmin(np.hypot(*(w - e).T)))
                for k, step in ((s + 1, 1), (s - 1, -1)):
                    if 0 <= k < len(w) and np.hypot(*(w[k] - e)) > 0.05:
                        a = ang(-u, w[k] - e)
                        if best is None or a < best[0]:
                            best = a, w, s, step
            if best and 6 < best[0] < 45:
                _, w, s, step = best
                l = LineString(w[s:] if step > 0 else w[s::-1])
                back = min(9.0, l.length * 0.48)
                q = np.concatenate([np.asarray(R.cut(l, 0, back).coords)[:0:-1], q])
                n += 1
            q = q[::-1]
        out.append((c, wired, LineString(rounded(q)).simplify(0.03)))
    print(n, 'branches leave their track in a bend')
    return out


class Net:
    def __init__(self):
        global N
        N = self
        O = osm.read()
        self.nodes, self.streets = [(x, z, t) for x, z, t in O['n']], Streets()
        land = unary_union([C.box(*s) for s in C.squares()]).buffer(-1).difference(track().buffer(3))
        shapely.prepare(land)
        self.land = land
        by, self.bridges = {}, {}
        for p, t, _ in O['w']:
            k = t.get('railway')
            if k not in ('rail', 'tram') or len(p) < 2 or t.get('tunnel') in ('yes', 'building_passage') or t.get('gauge') in ('600', '750', '1435') or t.get('disused') == 'yes':
                continue
            g = LineString(p)
            if not g.intersects(land):
                continue
            g = g.intersection(land)
            c = R.ASPHALT if k == 'tram' else R.YARD if t.get('service') in SLOW else R.MAIN
            by.setdefault((c, t.get('electrified') == 'contact_line' and k == 'rail'), []).extend(R.lines(g))
            if t.get('bridge') and t.get('bridge') != 'no':
                self.bridges.setdefault(c, []).extend(R.lines(g))
        self.tracks = []
        for (c, wired), l in sorted(by.items()):
            self.tracks += [(c, wired, g) for g in R.lines(linemerge(unary_union(l)))]
        self.tracks = bent(self.tracks, R.ASPHALT)
        print(len(self.tracks), 'tracks', {c: round(sum(g.length for k, _, g in self.tracks if k == c) / 1000, 1) for c in (1, 2, 4)}, 'km')
        self.G = ground.Ground(np.load(os.path.join(C.SRC, 'work', 'ground.npy'), mmap_mode='r'))
        self.under = under.Under(self.G, rails=False)         # (the game's own bridges and dams, as tools/riga/ends.py drew them out: run after it)
        self.decks = self.under.decks
        self.deck = shapely.STRtree(self.under.whole())       # (for a pole in a bridge's edge)
        self.crown = self.tops = shapely.Polygon()
        from scipy.spatial import cKDTree
        self.near = cKDTree(np.concatenate([d.P for d in self.decks]))
        self.neary = np.concatenate([d.H for d in self.decks])
        self.trolley = trolleys(O, land)

    def y(self, p):
        return self.G.at(np.asarray(p, float).reshape(-1, 2))


def trolleys(O, land):
    """The middle between a trolleybus's two wires, a line a direction: over the lane beside the kerb."""
    ids = {i for p, t, i in O['w'] if t.get('trolley_wire') == 'yes' and t.get('highway')}
    by, high = {}, []
    for r in pickle.load(open(os.path.join(C.SRC, 'work', 'links.pkl'), 'rb')):
        if r['id'] in ids and len(r['pts']) > 1:
            if r['lvl'] > 0:
                high.append(LineString(r['pts'][:, :2]))
            by.setdefault((bool(r['one']), round(min(r['w'], 16) / 2) * 2), []).append(LineString(r['pts'][:, :2]))
    out = []
    for (one, w), l in by.items():
        m = linemerge(shapely.MultiLineString(l), directed=True) if one else linemerge(unary_union(l))
        o = float(np.clip(w / 2 - 2.4, 1.7, 5.5))         # (a lane 3 m wide by the kerb, a little to its inner side; one way: from that carriageway's own middle)
        for g in getattr(m, 'geoms', [m]):
            g = g.simplify(0.2)
            for s in (o,) if one else (o, -o):            # (z runs south: shapely's left is the driver's right)
                q = shapely.offset_curve(g, s, join_style='mitre', mitre_limit=2.0)
                for h in R.lines(q.intersection(land)):
                    if h.length > 12:
                        out.append(h.simplify(0.05))
    N.high = shapely.STRtree(high)
    print('trolleybus wires:', len(out), 'lines,', round(sum(h.length for h in out) / 1000, 1), 'km')
    return out


class City:
    """What Helsinki's tool asks of its street furniture's: the houses, the bridges and the ground that is another's."""

    def __init__(self):
        self.houses = shapely.STRtree([h['g'] for h in R.furniture_houses()])
        self.decks = shapely.STRtree([d.g.buffer(0.6) for d in N.decks])
        self.keep = track()
        shapely.prepare(self.keep)


drawn_ = R.furniture.drawn


def drawn(sq, key, x0, z0, res, n):
    """(a square that is not baked has no carriageways yet)"""
    f = lambda i, j: os.path.join(C.OUT, 'bm', f'{sq[0] + i}_{sq[1] + j}.json')
    return drawn_(sq, key, x0, z0, res, n) if os.path.exists(f(0, 0)) else np.zeros((n, n), bool)


trams_, level_ = R.trams, R.level


def tops(N, p, way):
    """The bridges and dams over a point that run the same way as a wire does there: their heights."""
    out = []
    for i in N.under.tree.query(shapely.Point(p), predicate='dwithin', distance=0.6):
        d = N.under.decks[i]
        j = min(max(int(np.argmin(np.hypot(*(d.P - p).T))), 1), len(d.P) - 1)
        a, b = d.P[j - 1], d.P[j]
        t = (b - a) / max(np.hypot(*(b - a)), 1e-9)
        if abs(t @ way) > 0.82:
            out.append(float(np.interp(np.clip((p - a) @ t, 0, np.hypot(*(b - a))), (0, np.hypot(*(b - a))), (d.H[j - 1], d.H[j]))))
    return out


def level(N, k, h, up, B, s):
    """How high the street under a wire is: on its own bridge or dam (one that runs along it) as high as that is, below somebody else's the ground."""
    if k < R.ASPHALT or any(a <= s <= b for a, b, *_ in B):
        return level_(N, k, h, up, B, s)
    p = np.array(h.interpolate(s).coords[0])
    g = float(N.y([p])[0])
    t = [y for y in tops(N, p, R.way(h, s)) if up or y - g < 3.2]        # (a bridge's end, which lies on the street or a little over it)
    return max(t) if t else level_(N, k, h, up, B, s) if up else g


def long(spans):
    """The railway's own bridges from bank to bank: OpenStreetMap's end where the bank already falls to the street, and the track went down into it and up again."""
    def out(N, c, g):
        B = spans(N, c, g)
        if c >= R.ASPHALT or not B:
            return B
        s = np.arange(0, g.length + 0.5, 1.0)
        y = N.y(shapely.get_coordinates(shapely.line_interpolate_point(g, s)))

        def bank(e, way):
            i, n = int(np.clip(round(e), 0, len(s) - 1)), len(s)
            on = [k for k in range(i, i + way * 19, way) if 0 <= k < n]
            top = max(y[on]) - 0.3
            return next((float(s[k]) for k in on if y[k] >= top), e)
        L = []
        for lo, hi, d in sorted(B):
            if not d:
                lo, hi = min(bank(lo, -1), lo), max(bank(hi, 1), hi)
            if L and not d and not L[-1][2] and lo < L[-1][1] + 4:
                L[-1] = (L[-1][0], max(hi, L[-1][1]), False)
            else:
                L.append((lo, hi, d))
        return L
    return out


def carried(N, h):
    """A trolleybus wire's line cut where it goes onto a street's bridge and off it: (line, on a bridge?)."""
    s = np.r_[np.arange(0, h.length, 2.0), h.length]
    on = np.array([bool(tops(N, np.array(h.interpolate(v).coords[0]), R.way(h, v))) for v in s])
    if not on.any():
        return [(h, False)]
    high = np.zeros(len(s), bool)
    high[N.high.query(shapely.line_interpolate_point(h, s), predicate='dwithin', distance=8)[0]] = True
    out, last = [], 0.0
    for a, b, v in R.runs(on.astype(int)):
        if v and high[a:b].any():                         # (OpenStreetMap says this one is up there; a street that runs along below it stays down)
            lo, hi = max(s[a] - 1, 0.0), min(s[b - 1] + 1, h.length)
            if lo - last > 1:
                out.append((R.cut(h, last, lo), False))
            out.append((R.cut(h, lo, hi), True))
            last = hi
    if h.length - last > 1:
        out.append((R.cut(h, last, h.length), False))
    return [(g, up) for g, up in out if g.geom_type == 'LineString' and g.length > 1]


def wires(N, kept, out):
    """The trams' and the trolleybuses' wires together, so that where both run one wire across the street holds both."""
    line = [(R.ASPHALT, False, g, up, []) for h in N.trolley for g, up in carried(N, h)]
    print(sum(q[3] for q in line), 'lengths of the trolleybuses\' wires on bridges,', round(sum(q[2].length for q in line if q[3]) / 1000, 1), 'km')
    trams_(N, kept + line, out)
    T, L = shapely.STRtree(N.trolley), shapely.STRtree([q[2] for q in kept if q[0] >= R.ASPHALT])
    a = np.array(out['s'], float)
    p, q = shapely.points(a[:, :2] / 10), shapely.points((a[:, :2] + a[:, 3:5]) / 10)
    on = lambda t, d: np.isin(np.arange(len(a)), np.intersect1d(t.query(p, predicate='dwithin', distance=d)[0], t.query(q, predicate='dwithin', distance=d)[0]))
    two = on(T, 0.12) & ~on(L, 0.09)
    out['u'] = [s for s, w in zip(out['s'], two) if w]
    out['s'] = [s for s, w in zip(out['s'], two) if not w]
    print(len(out['u']), 'of them the trolleybuses\'')


ARCHES = LineString([(652.6, 916.4), (310.4, 1186.2)])     # (tools/riga/river.py's: the railway bridge's steel arches on stone piers of their own)
legs_ = R.legs


def legs(N, kept, h, a, b, y):
    """(no concrete piers under the railway bridge over the Daugava)"""
    rail, at = legs_(N, kept, h, a, b, y)
    return rail, [s for s in at if ARCHES.distance(h.interpolate(s / 10)) > 14]


def clear():
    """No mast of the railway's stands under a street's bridge, whose deck it would come up through: the wires hang from the bridge there."""
    f = os.path.join(C.OUT, 'rails.json')
    d = json.load(open(f))
    decks = [q for q in json.load(open(os.path.join(C.OUT, 'vectors.json')))['decks'] if len(q['pts']) > 1]
    lines = [np.asarray(q['pts'], float) for q in decks]
    T = shapely.STRtree([LineString(p[:, :2]).buffer(float(np.max(q.get('ws') or q['hw'])) + 0.4, cap_style='flat') for p, q in zip(lines, decks)])

    def under(x, z, y):
        return any(lines[k][np.hypot(*(lines[k][:, :2] - (x, z)).T).argmin(), 2] > y + 2.5 for k in T.query(shapely.Point(x, z), predicate='intersects'))

    def stands(m):
        x, z, w, y, lo, hi = m[0] / 10, m[1] / 10, m[2] / 1000, m[3] / 100, m[4], m[5]
        return not any(under(x - math.sin(w) * o / 10, z + math.cos(w) * o / 10, y) for o in (lo, hi) if o is not None)

    had = len(d['m'])
    d['m'] = [m for m in d['m'] if stands(m)]
    print(had - len(d['m']), 'masts under bridges left out')
    json.dump(d, open(f + '.new', 'w'), separators=(',', ':'))
    os.replace(f + '.new', f)


TOP, SLABS, ROOM, SLOPE = 7.3, 0.7, 0.3, 0.06            # (a pole's top over its street; a bridge's slab; a wire's room under it, and how steeply it goes down to there)


HUNG, OVER, HEAD, NEAR = 7.05, 5.6, 0.17, 0.35           # (the railway's two wires over the rail's head, the head over its middle's height, and how near the two come under a bridge)


def rail(d, U):
    """The railway's wires under a low bridge: the one it hangs from comes down under the slab, and the one over the rails with it. There a length of
    them is cut in short ones, each with four figures more: how high both hang over the rail at its two ends (cm; hel/rails.js draws them so)."""
    from scipy.spatial import cKDTree

    def shape(w):
        x, z, y, dx, dz, dy = w[:6]
        L = math.hypot(dx, dz) / 10
        t = np.linspace(0, 1, max(1, math.ceil(L / 4)) + 1)
        return np.c_[x + dx * t, z + dz * t] / 10, (y + dy * t) / 100, HUNG - min(1.15, L * L / 3000) * 4 * t * (1 - t)
    caps = []
    for w in d['c']:
        P, y, h = shape(w)
        for (x, z), r, u in zip(P, y, h):
            q = U.over(x, z)
            if q and q[2].name != 'the railway' and q[0] - r > 4 and q[0] - SLABS - r - HEAD - 0.12 < HUNG:
                caps.append((x, z, q[0] - SLABS - r - HEAD - 0.12))
    if not caps:
        return
    caps = np.array(caps)
    T, out = cKDTree(caps[:, :2]), []
    for w in d['c']:
        P, y, h = shape(w)
        now = []
        for (x, z), u in zip(P, h):
            j = T.query_ball_point((x, z), 40)
            now.append(min([u, *(caps[j, 2] + SLOPE * np.maximum(np.hypot(caps[j, 0] - x, caps[j, 1] - z) - 4, 0))]))
        now = np.array(now)
        if (h - now).max() < 0.02:
            out.append(w)
            continue
        X, Y, c = np.round(P * 10).astype(int), np.round(y * 100).astype(int), np.minimum(OVER, now - NEAR)
        for i in range(len(Y) - 1):
            if (X[i + 1] != X[i]).any():
                out.append([*map(int, X[i]), int(Y[i]), *map(int, X[i + 1] - X[i]), int(Y[i + 1] - Y[i]), *(round(float(v) * 100) for v in (now[i], now[i + 1], c[i], c[i + 1]))])
    lowest = min(w[8] for w in out if len(w) > 6)
    print('c', len(d['c']), '->', len(out), "lengths of the railway's wires, the lowest %.2f m over a rail" % (lowest / 100))
    d['c'] = out


def lids(d):
    """A track that comes off a bridge or a street tunnel's lid whose trench is a step wider: it ran down into that slit, a metre or three, and up again. A slab of its own takes it
    over, without walls. And the metre of a track below that lay up on the deck, where another crosses
    it there, goes down to the rest of it."""
    U = under.Under(rails=False)
    T = [(t[0], np.cumsum(np.array(t[1:], float).reshape(-1, 2), axis=0) / 10) for t in d['t']]
    ends = [(P[k], i) for i, (_, P) in enumerate(T) for k in (0, -1)]
    at = lambda q, up: [i for e, i in ends if abs(e[0] - q[0]) < 0.3 and abs(e[1] - q[1]) < 0.3 and bool(T[i][0] & 16) == up]
    n = m = 0
    for i, (k, P) in enumerate(T):
        g = LineString(P)
        if k & 16:
            if g.length < 3 and any((o := U.over(*q)) and o[0] - o[1] > 4 and at(q, False) for q in (P[0], P[-1])):
                d['t'][i][0], m = k & 15, m + 1
            elif k & 15 < R.ASPHALT:                                # (along the lid's slanting edge: one rail on it, the other in the air before the portal)
                s, h = np.arange(0.25, g.length, 0.5), []
                for v in s:
                    p, u = np.array(g.interpolate(v).coords[0]), R.way(g, v)
                    e = [p + q * np.array([-u[1], u[0]]) for q in (-0.8, 0.8)]
                    h.append([o[0] if (o := U.over(*q)) else None for q in e])
                    if None in h[-1] and h[-1] != [None, None] and U.solid(*e[h[-1].index(None)]) > max(a or 0 for a in h[-1]) - 0.4:
                        h[-1] = [None, None]                        # (firm ground beside the lid there)
                j = [e for e, (a, b) in enumerate(h) if (a is None) != (b is None)]
                if len(j) > 2:
                    y = round(float(np.mean([a or b for a, b in (h[e] for e in j)])) * 100)
                    d['b'].append([i, round(max(s[j[0]] - 0.25, 0) * 10), round(min(s[j[-1]] + 0.75, g.length) * 10), 12, [], y, y])
                    n += 1
            continue
        if k >= R.ASPHALT:
            continue
        for w, q in ((1, P[0]), (-1, P[-1])):
            v = (P[1] - q if w > 0 else P[-2] - q)
            o = U.over(*q) or U.over(*(q - 0.5 * v / max(np.hypot(*v), 1e-6)))      # (the deck's side of it)
            if not o or not at(q, True):
                continue
            s = np.arange(0, min(12, g.length), 0.5)
            y = np.array([U.solid(*g.interpolate(v if w > 0 else g.length - v).coords[0]) for v in s])
            j = int(np.argmax(y > o[0] - 0.15))
            if o[0] - y.min() > 0.25 and 0 < j:
                a, b = (0, s[j]) if w > 0 else (g.length - s[j], g.length)
                h = [round(o[0] * 100), round(float(y[j]) * 100)][::w]
                d['b'].append([i, round(a * 10), round(b * 10), 12, [], *h])
                n += 1
    print(n, "tracks taken over the slit beside a lid,", m, 'bits of rail down from a deck')


def low():
    """What hangs over a street that goes under a bridge: no pole of its wires stands under the slab or comes up through its edge, and the wires go down
    to hang under it. Poles of the bridge's own street stay: they stand in its edge. (Only rails.json: `rails.py low` alone after the bridges have changed.)"""
    from scipy.spatial import cKDTree
    U = under.Under()
    f = os.path.join(C.OUT, 'rails.json')
    d = pickle.load(open(os.path.join(C.SRC, 'work', 'rails.pkl'), 'rb'))[1] if 'low' in sys.argv else json.load(open(f))
    if 'low' in sys.argv:
        d['m'] = json.load(open(f))['m']

    def street(x, z, y):
        """The bridge over a point whose height y is of the street below (its foot nearer to the ground than to the slab), with the slab's underside."""
        q = U.over(x, z)
        return None if not q or q[0] - q[1] < 2 or abs(y - q[0]) < abs(y - q[1]) else (q[0] - SLABS, q)
    # where a wire comes onto a bridge, the point in the bridge's very end has the ground's height under it: it is the bridge's, as the wire's other end is
    for k, over in (('s', R.WIRE), ('u', R.WIRE), ('c', 0)):
        put = {}
        for x, z, y, dx, dz, dy in d[k]:
            if abs(dy) / 100 > 0.3 + 0.2 * math.hypot(dx, dz) / 10:
                for px, pz, py, other in ((x, z, y, y + dy), (x + dx, z + dz, y + dy, y)):
                    q = U.over(px / 10, pz / 10)
                    if q and q[0] - q[1] > 2 and py / 100 - over < q[0] - 0.6 and abs(other / 100 - over - q[0]) < 0.6:
                        put[px, pz, py] = round((q[0] + over) * 100)
        for w in d[k] if put else ():
            a, b = put.get((w[0], w[1], w[2]), w[2]), put.get((w[0] + w[3], w[1] + w[4], w[2] + w[5]), w[2] + w[5])
            w[2], w[5] = a, b - a
        print(k, len(put), "ends of wires at a bridge's end put up to the bridge")
    gone = set()
    for i, p in enumerate(d['p']):
        x, z, y = p[0] / 10, p[1] / 10, p[2] / 100
        q = street(x, z, y - TOP)
        if q and y > q[0] - 0.1:
            gone.add(i)
    ends = {tuple(d['p'][i][:2]) for i in gone if not d['p'][i][3]}
    H = [h for h in d['h'] if tuple(h[:2]) not in ends and tuple(h[3:5]) not in ends]
    # (a pole that held nothing but such a wire goes with it)
    still = {tuple(h[k:k + 2]) for h in H for k in (0, 3)}
    lone = {tuple(h[k:k + 2]) for h in d['h'] for k in (0, 3)} - still
    d['p'] = [p for i, p in enumerate(d['p']) if i not in gone and (p[3] or tuple(p[:2]) not in lone)]
    n = len(d['h']) - len(H)
    d['h'] = H
    caps = []
    for k in ('s', 'u'):
        for x, z, y, dx, dz, dy in d[k]:
            for t in np.linspace(0, 1, max(2, int(math.hypot(dx, dz) / 10) + 1)):
                px, pz, py = (x + dx * t) / 10, (z + dz * t) / 10, (y + dy * t) / 100
                q = street(px, pz, py - R.WIRE)
                if q and py > q[0] - ROOM:
                    caps.append((px, pz, q[0] - ROOM))
    if caps:
        caps = np.array(caps)
        T = cKDTree(caps[:, :2])

        def at(x, z, y):
            j = [i for i in T.query_ball_point((x, z), 30) if caps[i, 2] > y - R.WIRE + 2.5]        # (only a slab this wire's own street has room under: past a
            #                                                 bridge's end the upper street's wires went down to the road with those of the street below)
            return min([y, *(caps[j, 2] + SLOPE * np.maximum(np.hypot(caps[j, 0] - x, caps[j, 1] - z) - 1.5, 0))])
        for k in ('s', 'u'):
            out = []
            for w in d[k]:
                x, z, y, dx, dz, dy = w
                L = math.hypot(dx, dz) / 10
                t = np.linspace(0, 1, max(1, math.ceil(L / 5)) + 1)
                P = np.round(np.c_[x + dx * t, z + dz * t]).astype(int)
                was = (y + dy * t) / 100
                now = np.array([was[i] if street(*(P[i] / 10), was[i] - R.WIRE) is None and U.over(*(P[i] / 10)) else at(*(P[i] / 10), was[i]) for i in range(len(t))])
                if (was - now).max() < 0.02:
                    out.append(w)
                    continue
                v = np.round(now * 100).astype(int)
                out += [[int(P[i, 0]), int(P[i, 1]), int(v[i]), *(int(q) for q in P[i + 1] - P[i]), int(v[i + 1] - v[i])] for i in range(len(t) - 1) if (P[i + 1] != P[i]).any()]
            print(k, len(d[k]), '->', len(out), 'lengths of wire')
            d[k] = out
    rail(d, U)
    lids(d)
    print(len(gone), 'poles under bridges left out,', n, 'wires across the street;', len(caps), 'places where a wire goes lower')
    json.dump(d, open(f + '.new', 'w'), separators=(',', ':'))
    os.replace(f + '.new', f)


def main():
    if 'low' in sys.argv:
        return low()
    R.Net, R.material, R.trams, R.legs, R.level = Net, material, wires, legs, level
    R.spans = long(R.spans)
    R.MIDDLE = 99                                         # (Riga's bridges have their poles at the edges, none between the lanes)
    R.HALL = shapely.Polygon()                            # (the Central Station's wires go through: its hall is north of the tracks)
    R.furniture.City, R.furniture.drawn = City, drawn
    R.main()
    clear()
    low()


if __name__ == '__main__':
    main()
