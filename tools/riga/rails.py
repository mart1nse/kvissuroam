"""Riga's railway and tram lines with their wires, and the trolleybuses' wires, for src/world/hel/rails.js: public/data/riga/rails.json.

    python3 -I tools/riga/rails.py         (some 4 minutes, 1.5 GB; after ground.py, houses0.py, street.py and bake.py; before platforms.py and quays.py)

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
        self.decks = pickle.load(open(os.path.join(C.SRC, 'work', 'net.pkl'), 'rb'))['decks']
        self.deck = shapely.STRtree([LineString(np.asarray(d['pts'])[:, :2]).buffer(float(np.max(d['hw'])), cap_style='flat') for d in self.decks])
        self.crown = self.tops = shapely.Polygon()
        from scipy.spatial import cKDTree
        self.near = cKDTree(np.concatenate([np.asarray(d['pts'])[:, :2] for d in self.decks]))
        self.neary = np.concatenate([np.asarray(d['pts'])[:, 2] for d in self.decks])
        self.G = ground.Ground(np.load(os.path.join(C.SRC, 'work', 'ground.npy'), mmap_mode='r'))
        self.trolley = trolleys(O, land)

    def y(self, p):
        return self.G.at(np.asarray(p, float).reshape(-1, 2))


def trolleys(O, land):
    """The middle between a trolleybus's two wires, a line a direction: over the lane beside the kerb."""
    ids = {i for p, t, i in O['w'] if t.get('trolley_wire') == 'yes' and t.get('highway')}
    by = {}
    for r in pickle.load(open(os.path.join(C.SRC, 'work', 'links.pkl'), 'rb')):
        if r['id'] in ids and len(r['pts']) > 1:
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
    print('trolleybus wires:', len(out), 'lines,', round(sum(h.length for h in out) / 1000, 1), 'km')
    return out


class City:
    """What Helsinki's tool asks of its street furniture's: the houses, the bridges and the ground that is another's."""

    def __init__(self):
        self.houses = shapely.STRtree([h['g'] for h in R.furniture_houses()])
        self.decks = shapely.STRtree([LineString(np.asarray(d['pts'])[:, :2]).buffer(float(np.max(d['hw'])) + 0.6, cap_style='flat') for d in N.decks])
        self.keep = track()
        shapely.prepare(self.keep)


drawn_ = R.furniture.drawn


def drawn(sq, key, x0, z0, res, n):
    """(a square that is not baked has no carriageways yet)"""
    f = lambda i, j: os.path.join(C.OUT, 'bm', f'{sq[0] + i}_{sq[1] + j}.json')
    return drawn_(sq, key, x0, z0, res, n) if os.path.exists(f(0, 0)) else np.zeros((n, n), bool)


trams_ = R.trams


def wires(N, kept, out):
    """The trams' and the trolleybuses' wires together, so that where both run one wire across the street holds both."""
    line = [(R.ASPHALT, False, h, False, []) for h in N.trolley]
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


def main():
    R.Net, R.material, R.trams, R.legs = Net, material, wires, legs
    R.HALL = shapely.Polygon()                            # (the Central Station's wires go through: its hall is north of the tracks)
    R.furniture.City, R.furniture.drawn = City, drawn
    R.main()
    clear()


if __name__ == '__main__':
    main()
