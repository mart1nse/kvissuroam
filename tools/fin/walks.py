"""Hämeenlinna's kerbs and raised walks, the whole city (22 Dec 2026).

    python tools/fin/walks.py            # about a minute; FIN_HOUSES (/tmp/fin) has houses-info.json of houses.py
    AT='2560,930,500;1324,1657,400' PNG=/tmp/fin/walks python tools/fin/walks.py      # and pictures of what was laid there

Martin, 22 Dec 2026: "city kerbs also should actually impact car so that it drives actually over them", and "start doing
the whole city". No open data has the sidewalks, so which side of which street has a kerb, and whether a walk lies behind
it, is learnt from the 1,500 stretches that street photographs show (walk-photos.py): from the street's width and class,
the hard ground beside it (the map's paved areas, read off the 2026 air photo), the foot and cycle ways, the houses near
it and their kinds. Streets left out of the learning are told right nine times in ten (area under the curve 0.89 for a
walk, 0.87 for a kerb). Where a stretch was photographed, the photographs decide.

The kerb line is the edge of all carriageways taken as one shape, so it swings round the corners as a real one does. It
comes down to 2 cm at zebras and where a foot way joins, to 3 cm at drives, and to nothing at its ends. A walk is as wide
as the hard ground beside the street, or to a foot way's far edge, or to the house fronts in the centre.
Writes public/data/hml/walks.bin (src/world/hml/walks.js draws it and lifts the car by it):
  'HWK1', count; a line: Int32 x, z (cm), Uint16 points, Uint8 kind (1 a walk, 2 a kerb with grass behind), Uint8 paving
  (0 asphalt, 1 slabs), Uint8 r, g, b of the ground behind; then a point: Int16 dx, dz (cm from the last), Uint8 width
  (5 cm), Uint8 kerb height (mm). The carriageway lies on the left of a line's direction.
"""
import json
import math
import os
import struct
import sys

import numpy as np
import shapely
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import houses as HS                               # noqa: E402
DATA = os.path.join(HERE, '..', '..', 'public', 'data', 'hml')
SRC = os.environ.get('FIN_HOUSES', '/tmp/fin')
NOT = ('Rada', 'Kergliiklustee', 'Muu tee')
BIG, SMALL = {'oldblock', 'fifties', 'element', 'eighties', 'newblock', 'public', 'office'}, {'villa', 'rinta', 'brick', 'modern'}
KERB, ZEBRA, DRIVE = 0.12, 0.02, 0.03               # metres the stone shows
CENTRE = (2560.0, 930.0)
# left alone: the pilot block with its own walks and bay (src/world/hml/kerbwalk.js)
PILOT = LineString([[2671.8, 1000.9], [2732.9, 977.1], [2778.5, 960.6]]).buffer(10.5, cap_style=2)
OFF = np.arange(0.15, 8.01, 0.3)


def inside(geoms, X, Z):
    q = STRtree(geoms).query(shapely.points(np.ravel(X), np.ravel(Z)), predicate='intersects')
    o = np.zeros(np.size(X), bool)
    o[q[0]] = True
    return o.reshape(np.shape(X))


def poly(a):
    g = Polygon(a['outer'], a.get('holes') or [])
    return g if g.is_valid else g.buffer(0)


def stations(roads, step=4.0):
    out = []
    for ri, q in roads:
        p, s0 = q['pts'], 0.0
        for a, b in zip(p, p[1:]):
            l = math.dist(a, b)
            if l < 0.01:
                continue
            ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            t = math.ceil(s0 / step) * step - s0
            while t < l:
                out.append((a[0] + ux * t, a[1] + uz * t, ux, uz, q['w'] / 2, ri, s0 + t))
                t += step
            s0 += l
    return np.array(out)


def main():
    v = json.load(open(os.path.join(DATA, 'vectors.json')))
    R = v['roads']
    drive = [(i, q) for i, q in enumerate(R) if len(q['pts']) > 1 and not q.get('e') and q['type'] not in NOT and q.get('s') not in (2, 3)]
    lap = json.load(open(os.path.join(HERE, '..', '..', 'src', 'race', 'ahvenisto.json')))
    lapP = lap.get('P') or lap.get('pts') or lap.get('points')
    circuit = LineString([p[:2] for p in lapP]).buffer(14)
    hard = [poly(a) for a in v['areas'] if a['t'] == 1]
    ways = [(LineString(q['pts']), q['w']) for q in R if q['type'] == 'Kergliiklustee' and not q.get('e') and len(q['pts']) > 1]
    wayB = [g.buffer(w / 2 + 0.2, cap_style=2) for g, w in ways]
    S = stations(drive)
    n = len(S)
    nx, nz = -S[:, 3], S[:, 2]
    H = json.load(open(os.path.join(SRC, 'houses-info.json')))
    hx, area = np.array([[q['x'], q['z']] for q in H]), np.array([q['area'] for q in H], float)
    big, small = np.array([q['rec'] in BIG for q in H]), np.array([q['rec'] in SMALL for q in H])
    near = cKDTree(hx).query_ball_point(S[:, :2], 70)
    about = np.array([[big[k].sum(), small[k].sum(), area[k].sum(), (area[k] * big[k]).sum()] if k else [0, 0, 0, 0] for k in near], float)
    kinds = {k: i for i, k in enumerate(sorted({q['type'] for _, q in drive}))}
    own = np.array([[q['w'], kinds[q['type']], bool(q.get('edges')), bool(q.get('name')), bool(q.get('s'))] for q in (R[int(i)] for i in S[:, 5])], float)
    prof = {}
    for side in (-1, 1):
        D = S[:, 4, None] + OFF
        X, Z = S[:, 0, None] + side * nx[:, None] * D, S[:, 1, None] + side * nz[:, None] * D
        prof[side] = (inside(hard, X, Z), inside(wayB, X, Z))
    run = lambda m: np.argmin(np.c_[m, np.zeros(len(m), bool)], 1) * 0.3
    first = lambda m: np.where(m.any(1), m.argmax(1) * 0.3, 9.0)
    F = {}
    for side in (-1, 1):
        (h, k), (h2, k2) = prof[side], prof[-side]
        c = np.c_[run(h), run(h2), h[:, :3].mean(1), h[:, 3:7].mean(1), h[:, 7:14].mean(1), h[:, 14:].mean(1), first(k), first(k2)]
        F[side] = np.c_[own, uniform_filter1d(c, 7, axis=0), about, np.hypot(S[:, 0] - CENTRE[0], S[:, 1] - CENTRE[1])]
    # what the photographs say, learnt
    from sklearn.ensemble import HistGradientBoostingClassifier as Trees
    st = cKDTree(S[:, :2])
    seen = json.load(open(os.path.join(HERE, 'walk-photos.json')))
    X, yw, yk = [], [], []
    told = {}
    for x, z, side, w, k, m in seen:
        i = st.query([x, z])[1]
        same = [j for j in range(max(0, i - 2), min(n, i + 3)) if S[j, 5] == S[i, 5]]
        X.append(F[side][same].mean(0)); yw.append(w >= 0.4); yk.append(k >= 0.4 or w >= 0.4)
        if m >= 3:
            for j in same:
                told[(j, side)] = (w, max(k, w))
    P = {}
    for name, y in (('walk', yw), ('kerb', yk)):
        t = Trees(max_depth=3, max_iter=80, learning_rate=0.06, min_samples_leaf=12, random_state=1).fit(np.array(X), np.array(y))
        P[name] = {side: t.predict_proba(F[side])[:, 1] for side in (-1, 1)}
    # one answer a stretch: a street's mean over some 100 m of it, the photographs before the learning
    kind = {}
    for side in (-1, 1):
        pw, pk = P['walk'][side].copy(), P['kerb'][side].copy()
        for (j, sd), (w, k) in told.items():
            if sd == side:
                pw[j], pk[j] = 0.15 * pw[j] + 0.85 * w, 0.15 * pk[j] + 0.85 * k
        ed = np.flatnonzero(np.diff(S[:, 5])) + 1
        for a, b in zip(np.r_[0, ed], np.r_[ed, n]):
            m = min(b - a, 25)
            pw[a:b], pk[a:b] = uniform_filter1d(pw[a:b], m, mode='nearest'), uniform_filter1d(pk[a:b], m, mode='nearest')
        # (a foot way that runs within a metre of the edge is a raised walk)
        kf = median_filter(first(prof[side][1]), 7, mode='nearest')
        t = np.where(pw > 0.3, 1, np.where(pk > 0.4, 2, 0))
        t[(kf < 1.0) & (pk > 0.2)] = 1
        # (and a kerb with hard ground behind it has a walk there)
        t[(t == 2) & (median_filter(run(prof[side][0]), 7, mode='nearest') > 1.4) & (pw > 0.12)] = 1
        lone = about[:, 2] < 250                       # (hardly a house about: a country road)
        t[lone & (pk < 0.6)] = 0
        kind[side] = t
    print('stations', n, 'walk', [(round(float((kind[s] == 1).mean()), 3), round(float((kind[s] == 2).mean()), 3)) for s in (-1, 1)])

    # the carriageways as one shape, its corners rounded where streets meet
    shapes = [LineString(q['pts']).buffer(q['w'] / 2, cap_style=2, join_style=1, quad_segs=6) for _, q in drive]
    C = unary_union(shapes)
    ends = {}
    for (i, q) in drive:
        for p in (q['pts'][0], q['pts'][-1]):
            ends[(round(p[0], 1), round(p[1], 1))] = ends.get((round(p[0], 1), round(p[1], 1)), 0) + 1
    tree = STRtree([LineString(q['pts']) for _, q in drive])
    nodes = [p for p, m in ends.items() if m > 1 or len(tree.query(Point(p), predicate='dwithin', distance=0.3)) > 1]
    fill = []
    T = STRtree(shapes)
    for p in nodes:
        q = T.query(Point(p).buffer(1))
        if len(q) < 2:
            continue
        g = unary_union([shapes[k] for k in q]).intersection(box(p[0] - 30, p[1] - 30, p[0] + 30, p[1] + 30))
        g = g.buffer(5, quad_segs=6).buffer(-5, quad_segs=6).intersection(Point(p).buffer(15))
        fill.append(g)
    C = unary_union([C] + fill).buffer(0.02).buffer(-0.02)
    for g in (C, decks_ := unary_union([LineString([p[:2] for p in d['pts']]).buffer(d['hw'] + 1.5, cap_style=2) for d in v['decks']]), circuit, PILOT):
        shapely.prepare(g)
    print('carriageway', round(C.area / 1e4), 'ha,', len(nodes), 'junctions')

    # its edge a point a metre, each with the nearest street side's answer
    edge = np.concatenate([np.c_[S[:, 0] + s * nx * S[:, 4], S[:, 1] + s * nz * S[:, 4], np.arange(n), np.full(n, s)] for s in (-1, 1)])
    et = cKDTree(edge[:, :2])
    houses = [g for g, lk in HS.footprints()]
    decks = decks_
    drives = [LineString(q['pts']).buffer(q['w'] / 2 + 0.3, cap_style=2) for q in R if len(q['pts']) > 1 and not q.get('e') and (q['type'] in ('Muu tee', 'Rada') or (q.get('s') in (2, 3) and q['type'] != 'Kergliiklustee'))]
    st1 = cKDTree(S[:, :2])
    zebras = []
    for x, z, k in json.load(open(os.path.join(HERE, 'marks.json'))):
        d, i = st1.query([x, z])
        if k == 'z' and d < 8:
            zebras.append((x, z, S[i, 2], S[i, 3], S[i, 4]))
    zeb = cKDTree([q[:2] for q in zebras])
    photo = Photo()
    keep, total = [], [0.0, 0.0]
    rings = []
    for g in (C.geoms if hasattr(C, 'geoms') else [C]):
        g = orient(g)
        rings += [np.array(g.exterior.coords)] + [np.array(r.coords) for r in g.interiors]
    for ring in rings:
        al = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]
        m = int(round(al[-1]))
        if m < 12:
            continue
        u = np.arange(m) * al[-1] / m
        q = np.c_[np.interp(u, al, ring[:, 0]), np.interp(u, al, ring[:, 1])]
        d, e = et.query(q)
        i, side = edge[e, 2].astype(int), edge[e, 3].astype(int)
        t = np.where(side > 0, kind[1][i], kind[-1][i])
        t[d > 9] = 0
        if not t.any():
            continue
        # the outward way: to the right, the carriageway on the left
        tan = np.roll(q, -2, 0) - np.roll(q, 2, 0)
        tan /= np.maximum(1e-6, np.hypot(tan[:, 0], tan[:, 1]))[:, None]
        out = np.c_[-tan[:, 1], tan[:, 0]] * (1 if signed(ring) else 1)
        # (in x east, z south a ring that shapely calls counter-clockwise has its inside on the left of +90 degrees)
        test = shapely.contains_xy(C, q[:, 0] + out[:, 0] * 0.4, q[:, 1] + out[:, 1] * 0.4)
        if test.mean() > 0.5:
            out = -out
        t[shapely.contains_xy(decks, q[:, 0], q[:, 1]) | shapely.contains_xy(circuit, q[:, 0], q[:, 1]) | shapely.contains_xy(PILOT, q[:, 0], q[:, 1])] = 0
        t = gaps(t, 9)
        if not t.any():
            continue
        idx = np.flatnonzero(t)
        X = q[idx, 0, None] + out[idx, 0, None] * OFF
        Z = q[idx, 1, None] + out[idx, 1, None] * OFF
        hd, wy = inside_t(hard, X, Z), inside_t(wayB, X, Z)
        hs = inside_t(houses, X, Z)
        cw = shapely.contains_xy(C, X.ravel(), Z.ravel()).reshape(X.shape)
        cw[:, 0] = False
        stop = np.where((hs | cw).any(1), (hs | cw).argmax(1) * 0.3, 9.0)      # a house or another carriageway
        front = np.where(hs.any(1), hs.argmax(1) * 0.3, 9.0)
        w = np.clip(run(hd), 1.7, 3.0)
        wf = first(wy)
        far = np.where(wy.any(1), (wy.shape[1] - 1 - wy[:, ::-1].argmax(1)) * 0.3, 0)
        by = (wf < 1.3)
        w[by] = np.clip(np.minimum(wf + 3.0, far + 0.2)[by], 1.8, 4.2)
        town = np.hypot(q[idx, 0] - CENTRE[0], q[idx, 1] - CENTRE[1]) < 700
        w[town & (front < 6.5)] = np.maximum(w, front - 0.05)[town & (front < 6.5)]
        W = np.zeros(m); W[idx] = w
        LIM = np.zeros(m); LIM[idx] = np.where(front < stop + 0.2, stop - 0.1, stop - 1.2)
        # its height: down at zebras, foot ways and drives
        lip = np.full(m, KERB)
        for j in np.flatnonzero((zeb.query(q)[0] < 9) & (t > 0)):
            for a in zeb.query_ball_point(q[j], 9):        # (along the zebra's own street, 1.8 m to each side of its middle)
                x, z, ux, uz, hw = zebras[a]
                dx, dzz = q[j, 0] - x, q[j, 1] - z
                if abs(dx * ux + dzz * uz) < 1.8 and abs(-dx * uz + dzz * ux) < hw + 3:
                    lip[j] = ZEBRA
        ax, az = q[idx, 0] + out[idx, 0] * 1.0, q[idx, 1] + out[idx, 1] * 1.0
        dr = inside_t(drives, ax, az)
        lip[idx[dr]] = np.minimum(lip[idx[dr]], DRIVE)
        cross = STRtree([g for g, _ in ways]).query(shapely.linestrings([[a, b] for a, b in zip(q[idx] - out[idx] * 0.3, q[idx] + out[idx] * 2.0)]), predicate='intersects')
        for a, b in zip(*cross):
            g = ways[b][0]
            s = g.project(Point(q[idx[a]]))
            p0, p1 = g.interpolate(max(0, s - 1)), g.interpolate(min(g.length, s + 1))
            ux, uz = p1.x - p0.x, p1.y - p0.y
            l = math.hypot(ux, uz) or 1
            if abs(ux * out[idx[a], 0] + uz * out[idx[a], 1]) / l > 0.6:
                for k in (-1, 0, 1):
                    lip[(idx[a] + k) % m] = min(lip[(idx[a] + k) % m], ZEBRA)
        # the lines of it: each stretch of one kind
        for a, b, k in stretches(t):
            sel = np.arange(a, b + 1) % m
            if len(sel) < 14 or (t.min() > 0 and False):
                continue
            ww = median_filter(W[sel], 9, mode='nearest')
            ww = gaussian_filter1d(ww, 2.0, mode='nearest')
            ww = np.minimum(ww, np.maximum(0.0, np.minimum.reduce([np.roll(LIM[sel], s) for s in (-1, 0, 1)])))
            if k == 2:
                ww = np.full(len(sel), 0.15)
            hh = lip[sel].copy()
            whole = b - a + 1 >= m
            if not whole:
                hh[0] = hh[-1] = 0.0
            r = np.arange(len(sel))
            low = np.flatnonzero(hh < KERB - 1e-6)
            for j in low:                              # a smooth fall over 1.4 m each side
                s = np.clip(np.abs(r - j) / 1.4, 0, 1)
                hh = np.minimum(hh, hh[j] + (KERB - hh[j]) * s * s * (3 - 2 * s))
            # where nothing of a walk fits (a house on the kerb), the kerb alone
            pts = np.c_[q[sel], ww, hh]
            if whole:
                pts = np.r_[pts, pts[:1]]
            total[k - 1] += len(sel)
            pav, tone = photo.at(pts, out[sel], k)
            keep.append((k, pav, tone, thin(pts)))
    print('lines', len(keep), 'walks km', round(total[0] / 1000, 1), 'kerbs km', round(total[1] / 1000, 1), 'points', sum(len(p) for *_, p in keep))
    o = [struct.pack('<4sI', b'HWK1', len(keep))]
    for k, pav, tone, p in keep:
        c = np.round(p[:, :2] * 100).astype(int)
        o.append(struct.pack('<iiHBBBBBB', c[0, 0], c[0, 1], len(p), k, pav, *tone, 0))
        d = np.diff(c, axis=0, prepend=c[:1])
        rec = np.zeros(len(p), [('x', '<i2'), ('z', '<i2'), ('w', 'u1'), ('h', 'u1')])
        rec['x'], rec['z'], rec['w'], rec['h'] = d[:, 0], d[:, 1], np.clip(np.round(p[:, 2] / 0.05), 0, 255), np.round(p[:, 3] * 1000)
        o.append(rec.tobytes())
    blob = b''.join(o)
    open(os.path.join(DATA, 'walks.bin'), 'wb').write(blob)
    print('walks.bin', len(blob) // 1024, 'KB')
    for i, at in enumerate(os.environ.get('AT', '').split(';') if os.environ.get('AT') else []):
        picture(keep, at, f"{os.environ.get('PNG', '/tmp/fin/walks')}{i}.png")


def signed(r):
    return np.sum(r[:-1, 0] * r[1:, 1] - r[1:, 0] * r[:-1, 1]) > 0


_trees = {}


def inside_t(geoms, X, Z):
    t = _trees.get(id(geoms))
    if t is None:
        t = _trees[id(geoms)] = STRtree(geoms)
    q = t.query(shapely.points(np.ravel(X), np.ravel(Z)), predicate='intersects')
    o = np.zeros(np.size(X), bool)
    o[q[0]] = True
    return o.reshape(np.shape(X))


def stretches(t):
    """[first, last (past the end where it goes over the seam), kind] of a ring's stretches of one kind"""
    m = len(t)
    if (t == t[0]).all():
        return [(0, m - 1, int(t[0]))] if t[0] else []
    s = int(np.flatnonzero(t != np.roll(t, 1))[0])
    r = np.roll(t, -s)
    cut = np.r_[0, np.flatnonzero(np.diff(r)) + 1, m]
    return [(int(a + s), int(b + s - 1), int(r[a])) for a, b in zip(cut, cut[1:]) if r[a]]


def gaps(t, g):
    """short holes closed, and a short piece of another kind taken into what is round it"""
    for _ in range(2):
        m = len(t)
        if (t == t[0]).all():
            return t
        s = int(np.flatnonzero(t != np.roll(t, 1))[0])
        r = np.roll(t, -s)
        cut = np.r_[0, np.flatnonzero(np.diff(r)) + 1, m]
        for j in range(len(cut) - 1):
            a, b = cut[j], cut[j + 1]
            if b - a < g:
                l, n = r[a - 1], r[b % m]
                r[a:b] = l if l == n else max(l, n) if min(l, n) else 0
        t = np.roll(r, s)
    return t


def thin(p):
    """the points that matter: 2 cm of the line, 6 cm of its width, 4 mm of its height"""
    q = p / np.array([0.02, 0.02, 0.06, 0.004])
    keep = np.zeros(len(p), bool)
    keep[0] = keep[-1] = True
    todo = [(0, len(p) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[a:b + 1, :2], axis=0).T))]
        u = (s / max(1e-9, s[-1]))[:, None]
        d = np.linalg.norm(q[a:b + 1] - (q[a] + (q[b] - q[a]) * u), axis=1)
        j = int(d.argmax())
        if d[j] > 1 or s[-1] > 40:
            j = j if d[j] > 1 and 0 < j < b - a else (b - a) // 2
            keep[a + j] = True
            todo += [(a, a + j), (a + j, b)]
    return p[keep]


class Photo:
    """the air photo's colour along a walk: its paving's tone, and the ground behind a kerb"""
    def __init__(self):
        self.t = {}

    def tile(self, k):
        if k not in self.t:
            from PIL import Image
            f = os.path.join(DATA, 'ortho', f'{k[0]}_{k[1]}_0_0.jpg')
            self.t[k] = np.asarray(Image.open(f).convert('RGB').resize((256, 256))) if os.path.exists(f) else None
        return self.t[k]

    def at(self, p, out, k):
        o = 1.4 if k == 1 else 1.0
        m = min(len(out), len(p))
        x, z = p[:m, 0] + out[:m, 0] * o, p[:m, 1] + out[:m, 1] * o
        c = []
        for a, b in zip(x[::3], z[::3]):
            sx, sz = int((a + 800) // 640), int((b + 800) // 640)
            t = self.tile((sx, sz))
            if t is not None:
                c.append(t[min(255, int((b + 800 - sz * 640) / 2.5)), min(255, int((a + 800 - sx * 640) / 2.5))])
        c = np.median(np.array(c), 0) if c else np.array([110, 112, 104])
        # (the centre's walks are slabs: stone, pale)
        slabs = k == 1 and np.hypot(p[:, 0].mean() - CENTRE[0], p[:, 1].mean() - CENTRE[1]) < 520
        return int(slabs), tuple(int(v) for v in c)


def picture(keep, at, path):
    from PIL import Image, ImageDraw
    x0, z0, r = map(float, at.split(','))
    n = 1600
    k = n / (2 * r)
    im = Image.new('RGB', (n, n), (40, 60, 40))
    for f in os.listdir(os.path.join(DATA, 'ortho')):
        if f.endswith('.jpg') and f.count('_') == 3:
            sx, sz = map(int, f.split('_')[:2])
            a, b = -800 + sx * 640, -800 + sz * 640
            if a < x0 + r and a + 640 > x0 - r and b < z0 + r and b + 640 > z0 - r:
                im.paste(Image.open(os.path.join(DATA, 'ortho', f)).convert('RGB').resize((int(640 * k) + 1,) * 2), (int((a - x0 + r) * k), int((b - z0 + r) * k)))
    d = ImageDraw.Draw(im)
    for kind, pav, tone, p in keep:
        q = [((a - x0 + r) * k, (b - z0 + r) * k) for a, b in p[:, :2]]
        if not any(-50 < a < n + 50 and -50 < b < n + 50 for a, b in q):
            continue
        t = np.gradient(p[:, :2], axis=0)
        t /= np.maximum(1e-6, np.hypot(t[:, 0], t[:, 1]))[:, None]
        for (a, b), (w, h), (ux, uz), (c, e), w2, (vx, vz) in zip(q, p[:, 2:], t, q[1:], p[1:, 2], t[1:]):
            if kind == 1:
                d.polygon([(a, b), (a + uz * w * k, b - ux * w * k), (c + vz * w2 * k, e - vx * w2 * k), (c, e)], fill=(255, 120, 190))
            d.line([(a, b), (c, e)], fill=(255, 255, 0) if h > 0.1 else (0, 255, 255), width=2)
    im.save(path)


if __name__ == '__main__':
    main()
