"""The Crown Bridges (Kruunusillat, 2025 to 2026): three tram bridges newer than the laser flights, and the new land between them.

    HEL_SRC=... python3 -W ignore tools/hel/crown.py        (20 s; after ground.py and vectors.py, before rails.py; a second run changes nothing)

What the city's registers had of them were two or three footpaths a bridge, each with a deck of its own and a height made up. Here each is one deck as wide as
the bridge is (OpenStreetMap's outline; Kruunuvuorensilta's by its own cross-section, measured on street photographs), in work/net.pkl and in
vectors.json, so the tracks of rails.py, the walks and the wheels all go by the same height:
 - Kruunuvuorensilta: 1,186 m, highest a little east of its tower (20 m clear for ships); its look is Blender's (blender/kruunu.py), whose figures are in
   kruunu.json (this tool writes them);
 - Finkensilta, Merihaansilta and the short one over the canal: decks of the game's own look.
And the new land by Korkeasaari's shore (PALOSAARI), which the terrain model of 2021 has at the sea's level: raised to FILL metres, its shore sloped; in work/ground.npy and in the squares' own files.
"""
import gzip
import json
import os
import pickle
import struct
import sys

import numpy as np
import shapely
from scipy import ndimage
from scipy.interpolate import CubicSpline
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402
import osm  # noqa: E402

# Kruunuvuorensilta: along s from its east end (metres along the northern track), the deck's height
Y = [(-24, 3.5), (-10, 4.25), (37, 7.0), (110, 10.7), (176, 13.6), (247, 16.2), (316, 18.2), (389, 19.9), (461, 21.0), (533, 21.5), (606, 21.4), (674, 21.0), (746, 19.9), (819, 18.3), (891, 16.2),
     (965, 13.8), (1032, 11.1), (1100, 7.9), (1157, 4.6), (1163, 4.3)]
FROM, TO, TOWER = -24.0, 1162.0, 656.0
NORTH, SOUTH = 3.3, -13.3                                 # its edges, metres to the north of that track; the walk goes out round the tower:
BULGE = lambda d: 5.2 * np.clip(1 - np.abs(d) / 235, 0, 1) ** 1.4
# the others: a point on each and the way it goes, what it is called, its height at its western end, in the middle and at the other end
WIDE = [((1905, 9072), (220, 144), 'Finkensilta', 2.9, 7.8, 2.7), ((1235, 8950), (400, -10), 'Merihaansilta', 2.3, 6.4, 2.3), ((1787, 8944), (13, -15), 'silta', 3.05, 3.25, 3.0)]
NAMES = ('Kruunuvuorensilta', 'Finkensilta', 'Merihaansilta')
FOOT = ((2100.29, 8904.52), (2127.6, 9141.0), 4.6, 5.6, 2.5)      # (the footbridge from Mustikkamaa, whose line went on over the tram's)
# the new land: x0, z0, x1, z1 round it, its height, and that at the bridge's end
PALOSAARI, FILL, END = (2000, 9100, 2766, 9420), 2.4, 4.25
# its landing on the far shore, whose model is older than the bridge's end: the street's height from there on (s, y), smoothed into the bank at its sides
LAND = [(-90, 3.45), (-70, 3.6), (-55, 3.85), (-40, 3.85), (-24, 3.45), (-19, 3.3)]
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def along(line, step=2.0):
    n = max(1, round(line.length / step))
    s = np.linspace(0, line.length, n + 1)
    return s, shapely.get_coordinates(shapely.line_interpolate_point(line, s))


def tangents(p):
    t = np.gradient(p, axis=0)
    return t / np.hypot(*t.T)[:, None]


def even(p, k):
    """A line's points smoothed along it, its ends where they were."""
    n = min(8, len(p) - 1)
    return ndimage.gaussian_filter1d(np.r_[2 * p[0] - p[n:0:-1], p, 2 * p[-1] - p[-2:-n - 2:-1]], k, axis=0)[n:-n]


def deck(name, p, y, hw):
    d = np.hypot(*np.diff(p, axis=0).T).sum()
    return {'pts': np.c_[p, y], 'hw': np.asarray(hw, float), 't': tangents(p), 'foot': False, 'name': name, 'wet': True, 'len': float(d), 'joint': [True, True], 'was': np.asarray(y, float)}


def axis():
    """Kruunuvuorensilta's reference line: the northern track, on past its ends; T(s, o): the point o metres to its north."""
    R = None
    for p, t in osm.read()['w']:
        p = np.asarray(p, float)[:, :2]
        if t.get('railway') == 'light_rail' and t.get('bridge') and len(p) == 32 and p[:, 0].min() > 2600 and p[:, 0].max() < 3700:
            R = p if R is None or p[0, 0] > 3608 else R
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(R, axis=0).T))]
    X = CubicSpline(d, R)

    def T(s, o=0.0):
        s = np.asarray(s, float)
        q, u = X(np.clip(s, 0, d[-1])), X(np.clip(s, 0, d[-1]), 1)
        u /= np.hypot(u[..., 0], u[..., 1])[..., None]
        q = q + u * (s - np.clip(s, 0, d[-1]))[..., None]
        return q + np.stack([-u[..., 1], u[..., 0]], -1) * np.broadcast_to(np.asarray(o, float), s.shape)[..., None]
    return T


def crown():
    T = axis()
    k = np.array(Y)
    f = CubicSpline(k[:, 0], ndimage.gaussian_filter1d(k[:, 1], 0.5, mode='nearest'))
    s = np.arange(FROM, TO + 0.1, 2.0)
    south = SOUTH - BULGE(s - TOWER)
    mid, half = (NORTH + south) / 2, (NORTH - south) / 2
    json.dump({'s': [FROM, 2.0], 'tower': TOWER, 'north': NORTH, 'track': [[round(float(v), 3) for v in q] for q in T(s)], 'south': [round(float(v), 3) for v in south], 'y': [round(float(v), 3) for v in f(s)]},
              open(os.path.join(C.HERE, 'kruunu.json'), 'w'), separators=(',', ':'))
    return deck('Kruunuvuorensilta', T(s, mid), f(s), half)


def wide(at, way, name, y0, ym, y1):
    """A bridge by its outline in OpenStreetMap: its middle and half width across a track that runs over it."""
    W = osm.read()['w']
    P = next(g for g in (Polygon(np.asarray(p)[:, :2]) for p, t in W if t.get('man_made') == 'bridge' and len(p) > 3) if g.contains(Point(at)))
    rail = [LineString(np.asarray(p)[:, :2]) for p, t in W if t.get('railway') in ('light_rail', 'tram') and LineString(np.asarray(p)[:, :2]).intersects(P)]
    rail = max(shapely.get_parts(linemerge(unary_union(rail).intersection(P))), key=lambda e: e.length)
    s, p = along(rail)                                    # (its middle goes as its track does, whose ends lie square to the street's)
    if np.dot(p[-1] - p[0], way) < 0:
        p = p[::-1]
    p = even(p, 2.0)                                      # (its corners rounded)
    t = tangents(p)
    n = np.c_[-t[:, 1], t[:, 0]]
    o = np.zeros((len(p), 2))                             # (how far the outline is to either side)
    for i, (q, v) in enumerate(zip(p, n)):
        g = LineString([q - v * 40, q + v * 40]).intersection(P)
        o[i] = np.sort((shapely.get_coordinates(max(shapely.get_parts(g), key=lambda e: e.length))[[0, -1]] - q) @ v)
    h, mid, k = (o[:, 1] - o[:, 0]) / 2, o.mean(1), min(4, len(p) // 3)                 # (across its last metres the outline's end cuts it: as before them)
    mid[:k], mid[-k:] = mid[k], mid[-k - 1]
    p = p + n * ndimage.gaussian_filter1d(mid, 3, mode='nearest')[:, None]
    f, hw = s / s[-1], float(np.median(h)) - 0.05
    y = y0 + (y1 - y0) * f + (ym - (y0 + y1) / 2) * 4 * f * (1 - f)
    ends = []
    for last in (True, False):                             # (the shore lies aslant of it: the deck goes on straight till all its width is on land, and ends at the street's height)
        p, y = p[::-1], y[::-1]
        u = (p[0] - p[2]) / np.hypot(*(p[0] - p[2]))
        on, y2 = ashore(name, p[0], u, hw)
        n = max(1, round(on / 2))
        g = np.linspace(0, on, n + 1)[1:, None]
        y = np.r_[(y[0] + (y2 - y[0]) * smooth(g[:, 0] / on))[::-1], y]
        p = np.r_[(p[0] + u * g)[::-1], p]
        ends.append((p[0], u, y2, on))
    ENDS[name] = (hw, ends)
    return deck(None if name == 'silta' else name, p, even(y[:, None], 1.5)[:, 0], np.full(len(p), hw)), P


ENDS = {}                                                 # what each of them ends on: its half width, and an end's place, the way out over it, the height, how far it was carried on


def first(name, box):
    """The ground in a box of nodes as it was before this tool: kept in work/, so a second run begins from the same."""
    f = f'{U.WORK}/crown-{name}.npy'
    if not os.path.exists(f):
        np.save(f, np.array(np.load(f'{U.WORK}/ground.npy', mmap_mode='r')[box[0]:box[1], box[2]:box[3]]))
    return np.load(f).astype(float)


def round_(at, r):
    """The nodes within r of a point: rows and columns, and their places."""
    c0, c1, r0, r1 = int((at[0] - r - U.X0) // 2), int((at[0] + r - U.X0) // 2) + 1, int((at[1] - r - U.Z0) // 2), int((at[1] + r - U.Z0) // 2) + 1
    return (r0, r1, c0, c1), *np.meshgrid(U.X0 + 2.0 * np.arange(c0, c1), U.Z0 + 2.0 * np.arange(r0, r1))


def ashore(name, at, u, hw):
    """How far on from its outline's end all of a deck's width stands on dry land, and the street's height a little past that."""
    at = np.round(at, 1)
    box, X, Z = round_(at, 44)
    a = first(f'{name}-{int(at[0])}', box)

    def across(on):
        q = at + u * on + np.array([-u[1], u[0]]) * np.linspace(-hw, hw, 9)[:, None]
        return ndimage.map_coordinates(a, [(q[:, 1] - Z[0, 0]) / 2, (q[:, 0] - X[0, 0]) / 2], order=1)
    on = next(v for v in np.arange(1.0, 26.0) if across(v).min() > max(1.4, np.median(across(v)) - 0.45))
    return on + 1.0, float(np.median(across(on + 7.0)))


def under(name, i, h):
    """The ground at an end of one of them: under the deck below it, past it at its height; (rows and columns, heights)."""
    hw, ends = ENDS[name]
    e, u, y2, on = ends[i]
    was = np.round(e - u * on, 1)
    box, X, Z = round_(was, 44)
    a = np.array(h[box[0]:box[1], box[2]:box[3]], float)
    s, o = (X - e[0]) * u[0] + (Z - e[1]) * u[1], np.abs((Z - e[1]) * u[0] - (X - e[0]) * u[1])
    a = np.where((s < -1.5) & (s > -on - 4) & (o < hw - 0.8), np.minimum(a, y2 - 0.5), a)
    k = smooth(1 - (s - 1) / 9) * (s > -1.5) * smooth(1 - (o - hw) / 4) * (a > 0.8)
    return box, a + (y2 - 0.02 - a) * k


def foot():
    a, b, y0, ym, y1 = FOOT
    s, p = along(LineString([a, b]))
    f = s / s[-1]
    return deck('Korkeasaaren silta', p, y0 + (y1 - y0) * f + (ym - (y0 + y1) / 2) * 4 * f * (1 - f), np.full(len(p), 3.5))


def bridges():
    """These bridges, and what says of a bridge of the city's own list that it lay along one of them."""
    new, outs = [crown()], []
    for w in WIDE:
        d, P = wide(*w)
        new.append(d)
        outs.append(P.buffer(14 if w[2] == 'silta' else 1.5))          # (the short one's ends reach out over the streets)
    new.append(foot())
    outs.append(LineString(new[0]['pts'][:, :2]).buffer(24))
    names = {d['name'] for d in new} | {q[1] for q in WIDE}

    def old(name, pts):
        g = LineString(np.asarray([p[:2] for p in pts], float))
        return name != 'silta' and name in names or any(g.intersection(P).length > 0.6 * g.length for P in outs)
    return new, old


# ---------------------------------------------------------------------------- the new land
def fill(h, wet):
    """The new land's height on the nodes of its box; (rows and columns, heights)."""
    x0, z0, x1, z1 = PALOSAARI
    c0, c1, r0, r1 = (x0 - U.X0) // 2, (x1 - U.X0) // 2 + 1, (z0 - U.Z0) // 2, (z1 - U.Z0) // 2 + 1
    a, w = np.array(h[r0:r1, c0:c1], float), np.array(wet[r0:r1, c0:c1]) > 0
    raw = np.array(np.load(f'{U.WORK}/dem.npy', mmap_mode='r')[r0:r1, c0:c1], float)
    X, Z = np.meshgrid(x0 + 2.0 * np.arange(a.shape[1]), z0 + 2.0 * np.arange(a.shape[0]))
    lab, n = ndimage.label(~w & (np.abs(raw) < 0.12))
    size = np.bincount(lab.ravel())
    new = np.isin(lab, [i for i in range(1, n + 1) if size[i] > 120])
    off = ndimage.distance_transform_edt(~new) * 2.0      # m from the new land, and from the water
    sea = ndimage.distance_transform_edt(~w) * 2.0
    end = np.array([2705.0, 9264.0])
    up = FILL + (END - FILL) * smooth(1 - (np.hypot(X - end[0], Z - end[1]) - 9) / 60) + 0.12 * np.sin(X / 17.0) * np.sin(Z / 13.0 + 1)
    y = 0.35 + (up - 0.35) * smooth((sea - 1) / 6.5) * smooth(1 - (off - 3) / 14)
    ground = np.where(w, a, np.where(new, y, np.maximum(np.minimum(a, np.where(raw > 0.12, raw, a)), y * (off < 17))))
    return (r0, r1, c0, c1), ground


def landing(h):
    """The street's ground before the bridge's eastern end; (rows and columns, heights)."""
    T, s = axis(), np.arange(-90.0, -18.0, 1.0)
    w = LineString(T(s, -5.0))
    x0, z0, x1, z1 = (int(v // 2 * 2) for v in w.buffer(24).bounds)
    c0, c1, r0, r1 = (x0 - U.X0) // 2, (x1 - U.X0) // 2 + 1, (z0 - U.Z0) // 2, (z1 - U.Z0) // 2 + 1
    f = f'{U.WORK}/landing.npy'                              # (as the model had it: a second run begins from the same)
    if not os.path.exists(f):
        np.save(f, np.array(h[r0:r1, c0:c1]))
    a = np.load(f).astype(float)
    X, Z = np.meshgrid(x0 + 2.0 * np.arange(a.shape[1]), z0 + 2.0 * np.arange(a.shape[0]))
    p = shapely.points(X, Z)
    y = np.interp(shapely.line_locate_point(w, p) - 90, *zip(*LAND))
    k = smooth(1 - (shapely.distance(w, p) - 11) / 9) * smooth((shapely.line_locate_point(w, p) - 1) / 18)
    under = smooth(1 - shapely.distance(shapely.LineString(T(np.arange(-19.0, 1.0), -5.0)), p) / 10)      # (and low enough under the deck)
    return (r0, r1, c0, c1), np.where(under > 0.3, np.minimum(a + (y - a) * k, 3.2), a + (y - a) * k)


def square(sx, sz, box, new, only=None):
    """A square's own file: its nodes in the box (rows and columns of the whole ground; of a square's own box, `only` some), the trees' feet.
    How much it moved at most, None where there is none."""
    r0, r1, c0, c1 = box
    f = f'{C.OUT}/sec/{sx}_{sz}.kvs'
    if not os.path.exists(f):
        return None
    b = bytearray(gzip.open(f).read())
    _, hn, sn, dn, nv, nt = struct.unpack_from('<4s5I', b)
    H = np.frombuffer(bytes(b[32:32 + hn * hn * 2]), '<u2').reshape(hn, hn).copy()
    X0, Z0 = C.G0 + sx * C.S, C.G0 + sz * C.S
    i0, j0 = (Z0 - U.Z0) // 2, (X0 - U.X0) // 2
    a0, a1, e0, e1 = max(r0, i0), min(r1, i0 + hn), max(c0, j0), min(c1, j0 + hn)
    if a1 <= a0 or e1 <= e0:
        return None
    was = H * 0.01 - 100.0
    put = was.copy()
    put[a0 - i0:a1 - i0, e0 - j0:e1 - j0] = new[a0 - r0:a1 - r0, e0 - c0:e1 - c0]
    if only is not None:
        put = np.where(only, put, was)
    H = np.clip(np.round((put + 100.0) / 0.01), 0, 65535).astype('<u2')
    b[32:32 + hn * hn * 2] = H.tobytes()
    t0 = 32 + hn * hn * 2 + sn * sn + dn * dn + nv * 15
    if nt:
        tr = np.frombuffer(bytes(b[t0:t0 + nt * 24]), '<f4').reshape(-1, 6).copy()
        at = [(tr[:, 2] - Z0) / 2, (tr[:, 0] - X0) / 2]
        d = ndimage.map_coordinates(put, at, order=1, mode='nearest') - ndimage.map_coordinates(was, at, order=1, mode='nearest')
        tr[:, 1] += np.where(np.abs(d) > 0.02, d, 0)
        b[t0:t0 + nt * 24] = tr.astype('<f4').tobytes()
    open(f, 'wb').write(gzip.compress(bytes(b), 6, mtime=0))
    return round(float(np.abs(put - was).max()), 2)


def squares(box, new):
    """The files of every square the box touches."""
    r0, r1, c0, c1 = box
    x0, z0, x1, z1 = U.X0 + 2 * c0, U.Z0 + 2 * r0, U.X0 + 2 * (c1 - 1), U.Z0 + 2 * (r1 - 1)
    done = [(f'{sx}_{sz}', square(sx, sz, box, new)) for sx in range((x0 - C.G0) // C.S, (x1 - C.G0) // C.S + 1) for sz in range((z0 - C.G0) // C.S, (z1 - C.G0) // C.S + 1)]
    print('squares:', [q for q in done if q[1] is not None])


def farther():
    """The end of the map stands as a wall in the squares' own distances (bake.py walls_near): made again where it has moved out along the bridge."""
    import bake
    land, was = C.drivable(), C.outline().buffer(120)
    houses = pickle.load(open(f'{U.WORK}/houses.pkl', 'rb'))
    tree = shapely.STRtree([h['g'] for h in houses])
    done = []
    for sx, sz in C.squares():
        f, wide = f'{C.OUT}/sec/{sx}_{sz}.kvs', C.box(sx, sz, 16)
        if land.difference(was).intersection(wide).area < 1:
            continue
        b = bytearray(gzip.open(f).read())
        _, hn, sn, dn, nv, nt = struct.unpack_from('<4s5I', b)
        o = 32 + hn * hn * 2 + sn * sn
        t = np.frombuffer(bytes(b[o + dn * dn + nv * 15:][:nt * 24]), '<f4').reshape(-1, 6)
        new = bake.walls_near(sx, sz, [houses[i]['g'] for i in tree.query(wide, predicate='intersects')], t[:, [0, 2, 3]], land)
        old = np.frombuffer(bytes(b[o:o + dn * dn]), 'u1').reshape(dn, dn)
        b[o:o + dn * dn] = new.tobytes()
        open(f, 'wb').write(gzip.compress(bytes(b), 6, mtime=0))
        done.append((f'{sx}_{sz}', round(float((new != old).mean()), 3), 'opened', round(float((old < 60).mean() - (new < 60).mean()), 3)))
    print('the map goes on:', done)


def main():
    import vectors
    net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
    decks, old = bridges()
    net['decks'] = [d for d in net['decks'] if not old(d['name'], d['pts'])] + decks
    f = f'{C.OUT}/vectors.json'
    v = json.load(open(f))
    print('out:', [(d['n'], len(d['pts'])) for d in v['decks'] if old(d['n'], d['pts'])])
    v['decks'] = [d for d in v['decks'] if not old(d['n'], d['pts'])] + vectors.decks({'decks': decks})        # (the others as they are: the circuits' own tools have changed some)
    h, wet = np.load(f'{U.WORK}/ground.npy', mmap_mode='r+'), np.load(f'{U.WORK}/wet.npy', mmap_mode='r')
    ends, boxes = [(n, i) for n in ENDS for i in (0, 1)], []
    for n, i in ends:                                     # (each begins from the ground as it was; two of them lie so near that their boxes overlap)
        e, u, _, on = ENDS[n][1][i]
        at = np.round(e - u * on, 1)
        box = round_(at, 44)[0]
        h[box[0]:box[1], box[2]:box[3]] = first(f'{n}-{int(at[0])}', box)
    for f_ in (lambda: fill(h, wet), lambda: landing(h), *(lambda e=e: under(*e, h) for e in ends)):
        box, new = f_()
        h[box[0]:box[1], box[2]:box[3]] = new.astype('float32')
        boxes.append(box)
    h.flush()
    for box in boxes:
        squares(box, np.array(h[box[0]:box[1], box[2]:box[3]], float))
    farther()
    print('carried on to the street:', {n: [(round(q[3], 1), round(q[2], 2)) for q in e] for n, (_, e) in ENDS.items()})
    json.dump(v, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    pickle.dump(net, open(f'{U.WORK}/net.pkl', 'wb'))
    meta = json.load(open(f'{C.OUT}/meta.json'))
    meta['boundary'] = vectors.boundary()                 # (the map goes on along the bridge to its landing: common.drivable)
    json.dump(meta, open(f'{C.OUT}/meta.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for d in v['decks'][-len(decks):]:
        print(d['n'], len(d['pts']), 'points,', d['pts'][0], d['pts'][-1], 'half', d['hw'])


if __name__ == '__main__':
    main()
