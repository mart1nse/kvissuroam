"""Where a house's outline in the register is wider than the house: nothing stands there, so nothing may stop a car there and the ground is the yard it is.

    python3 -I tools/riga/hollow.py              (a minute and a half; after bake.py and roofs.py: finds them, work/hollow.npz)
    python3 -I tools/riga/hollow.py write        (3 min: opens them in what stops a car, the squares' fields; after bake.py, clear.py or anything that wrote those anew)
    CITY=riga python3 -I tools/riga/cover.py     (the ground of them after that: land.py asks `at`)

The register draws what belongs to a house, not what one sees of it: the garage under a yard, the forecourt of the Art Museum, a hall half pulled down, a church with its
closed garden. roofs.py builds what the city's 3D houses or the laser show, but the field a car is stopped by and the ground's own tools went by the outlines: some 3,000
places where a car stood before nothing, on the raw air photo with its cars and black shadows. A place counts from 12 m2 on where a car would fit (2.5 m wide). A house a
landmark's recipe has hidden (remaster.json) keeps its outline: what is met there is that recipe's.
And the other way round: a roof on posts is left out of the field, but some of them have walls down to the ground (a garage's ramp hall, the glass entrances by the
Congress House), and one drove through those: `write` puts their feet into it, half a metre thick.
"""
import gzip
import json
import os
import pickle
import struct
import sys

import cv2
import numpy as np
import shapely
import shapely.affinity

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

R, N = 0.5, int(C.S / 0.5)
ELL = lambda m: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(m / R) | 1,) * 2)
TRACK = {(12, -3), (12, -2), (13, -3), (13, -2), (13, -1)}       # (the race track's own ground)
FILE = C.work('hollow.npz')
_all = None


def at(x0, z0, m):
    """The hollow places in a box of m metres from (x0, z0), a cell of half a metre; none where nobody has looked."""
    global _all
    if _all is None:
        _all = dict(np.load(FILE)) if os.path.exists(FILE) else {}
    n = int(m / R)
    out, i, j = np.zeros((n, n), bool), int(round((x0 - C.G0) / R)), int(round((z0 - C.G0) / R))
    for sz in range(j // N, (j + n - 1) // N + 1):
        for sx in range(i // N, (i + n - 1) // N + 1):
            p = _all.get(f'{sx}_{sz}')
            if p is None:
                continue
            a = np.unpackbits(p).reshape(N, N).astype(bool)
            u0, u1, v0, v1 = max(i, sx * N), min(i + n, (sx + 1) * N), max(j, sz * N), min(j + n, (sz + 1) * N)
            out[v0 - j:v1 - j, u0 - i:u1 - i] = a[v0 - sz * N:v1 - sz * N, u0 - sx * N:u1 - sx * N]
    return out


def parts(d):
    hn, sn, nd, nv, nt = struct.unpack('<5I', d[4:24])
    o = 32 + hn * hn * 2 + sn * sn
    return o, nd, nv, nt


def triangles(sx, sz):
    f = f'{C.OUT}/sec/{sx}_{sz}.kvs'
    if not os.path.exists(f):
        return np.zeros((0, 3, 2))
    d = gzip.open(f).read()
    o, nd, nv, _ = parts(d)
    return np.frombuffer(d, '<i2', nv * 3, o + nd * nd).reshape(-1, 3)[:, [0, 2]].reshape(-1, 3, 2) / 20 + [C.G0 + C.S * sx, C.G0 + C.S * sz]


def stems(sx, sz):
    """The trees of a square: x, z, height."""
    f = f'{C.OUT}/sec/{sx}_{sz}.kvs'
    if not os.path.exists(f):
        return np.zeros((0, 3))
    d = gzip.open(f).read()
    o, nd, nv, nt = parts(d)
    return np.frombuffer(d, '<f4', nt * 6, o + nd * nd + nv * 15).reshape(-1, 6)[:, [0, 2, 3]]


def hidden(H, tree):
    """The houses a landmark's recipe stands for."""
    f, out = os.path.join(C.ROOT, 'src', 'world', 'riga', 'remaster.json'), set()
    for v in json.load(open(f)).values() if os.path.exists(f) else ():
        for h in v.get('houses') or []:
            i = tree.query(shapely.Point(h['x'], h['z']), predicate='dwithin', distance=4)
            out.update(int(k) for k in i)
    f = os.path.join(C.ROOT, 'src', 'world', 'riga', 'plan.json')
    for v in json.load(open(f)).values() if os.path.exists(f) else ():
        for c in v.get('clear') or []:
            out.update(int(k) for k in tree.query(shapely.make_valid(shapely.Polygon(np.reshape(c, (-1, 2)))), predicate='intersects'))
    return out


def find():
    H = [h for h in pickle.load(open(C.work('houses.pkl'), 'rb')) if not h.get('open')]
    G = np.array([h['g'] for h in H] + [None], object)[:-1]
    tree = shapely.STRtree(G)
    keep, out, n, area = hidden(H, tree), {}, 0, 0.0
    for sx, sz in C.squares():
        if (sx, sz) in TRACK:
            continue
        x0, z0 = C.G0 + C.S * sx - 8, C.G0 + C.S * sz - 8
        m = N + 32
        line, own = np.zeros((m, m), 'uint8'), np.zeros((m, m), 'uint8')
        P = lambda c: np.round((np.asarray(c) - [x0, z0]) / R * 16).astype(np.int32)
        for k in tree.query(shapely.box(x0, z0, x0 + m * R, z0 + m * R)):
            for q in G[k].geoms if G[k].geom_type == 'MultiPolygon' else [G[k]]:
                if int(k) not in keep:
                    cv2.fillPoly(line, [P(r.coords) for r in (q.exterior, *q.interiors)], 1, shift=4)
        for k in keep.intersection(tree.query(shapely.box(x0, z0, x0 + m * R, z0 + m * R)).tolist()):
            for q in G[k].geoms if G[k].geom_type == 'MultiPolygon' else [G[k]]:
                cv2.fillPoly(own, [P(q.exterior.coords)], 1, shift=4)
        for u in (-1, 0, 1):
            for v in (-1, 0, 1):
                t = triangles(sx + u, sz + v)
                b = (t.max(1) > [x0, z0]).all(1) & (t.min(1) < [x0 + m * R, z0 + m * R]).all(1)
                for p in P(t[b]):
                    cv2.fillConvexPoly(own, p, 1, shift=4)
        a = cv2.morphologyEx(line & (1 - own), cv2.MORPH_OPEN, ELL(2.5))
        c, lab, st, _ = cv2.connectedComponentsWithStats(a, connectivity=4)
        a = (a > 0) & (st[lab, cv2.CC_STAT_AREA] >= 12 / R ** 2)
        if not a.any():
            continue
        n += int((st[1:, cv2.CC_STAT_AREA] >= 12 / R ** 2).sum())
        area += a[16:-16, 16:-16].sum() * R * R
        a = (cv2.dilate(a.astype('uint8'), ELL(2.5)) > 0) & (own == 0)          # (up to the walls that are there, and out over the outline's own edge)
        out[f'{sx}_{sz}'] = np.packbits(a[16:-16, 16:-16])
    np.savez_compressed(FILE, **out)
    print(n, 'places,', round(area), 'm2 in', len(out), 'squares;', len(keep), 'houses are a landmark\'s')


def bare_walls(d, field, drive):
    """The feet of the walls that are drawn down to the ground and that nothing in the field stands for, as lines in the square's own metres."""
    hn, sn, nd, nv, nt = struct.unpack('<5I', d[4:24])
    o = 32 + hn * hn * 2 + sn * sn + nd * nd
    ground = np.frombuffer(d, '<u2', hn * hn, 32).reshape(hn, hn) * 0.01 - 100
    t = np.frombuffer(d, '<i2', nv * 3, o).reshape(-1, 3, 3) / [20, 100, 20]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    t = t[np.abs(n[:, 1]) < 0.2 * (np.linalg.norm(n, axis=1) + 1e-9)]
    t = np.take_along_axis(t, np.argsort(t[:, :, 1], 1)[:, :, None], 1)
    a, b, top = t[:, 0], t[:, 1], t[:, 2, 1]
    ok = (np.hypot(a[:, 0] - b[:, 0], a[:, 2] - b[:, 2]) > 1.5) & (np.abs(a[:, 1] - b[:, 1]) < 0.8)
    a, b, top = a[ok], b[ok], top[ok]
    ok = np.ones(len(a), bool)
    for s in (0.25, 0.5, 0.75):
        p = a + (b - a) * s
        r, c = (np.clip(np.round(p[:, k] * 2).astype(int), 0, nd - 1) for k in (2, 0))
        g = ground[tuple(np.clip(np.round(p[:, k] / C.S * (hn - 1)).astype(int), 0, hn - 1) for k in (2, 0))]
        ok &= (p[:, 1] - g < 1.2) & (top - g > 0.7) & (field[r, c] > 78)           # (78: 0.9 m from anything)
    return [q for q in shapely.linestrings(np.stack([a[ok][:, [0, 2]], b[ok][:, [0, 2]]], 1)) if not drive(q)]


def write(only):
    """The field of each such square: what it would be with the outlines whole, what it is without the hollow parts; where the square says the first it gets the second."""
    import bake
    H = pickle.load(open(C.work('houses.pkl'), 'rb'))
    tree = shapely.STRtree([h['g'] for h in H])
    lost = set(json.load(open(C.work('nothere.json'))))
    out, PAD, F = C.drivable(), 16, 0.25
    roads = shapely.STRtree([s['g'] for s in pickle.load(open(C.work('street.pkl'), 'rb')) if s['role'] == 'drive'])
    taken = [shapely.buffer(H[i]['g'], 1.0) for i in hidden(H, tree)]
    roads = shapely.STRtree([*roads.geometries, *taken])                 # (neither across a street nor where a landmark's recipe stands instead)
    n = metres = shut = 0
    known = set(np.load(FILE).files)
    for k in sorted(known | {f'{i}_{j}' for i, j in C.squares() if (i, j) not in TRACK}):
        sx, sz = map(int, k.split('_'))
        f = f'{C.OUT}/sec/{k}.kvs'
        if only and k not in only or not os.path.exists(f):
            continue
        d = gzip.open(f).read()
        o, nd, nv, nt = parts(d)
        x0, z0 = C.G0 + C.S * sx - PAD, C.G0 + C.S * sz - PAD
        old = np.frombuffer(d, 'u1', nd * nd, o).astype(int).reshape(nd, nd)
        street = lambda q: len(roads.query(shapely.affinity.translate(q, x0 + PAD, z0 + PAD), predicate='intersects')) > 0
        if k not in known and not bare_walls(d, old, street):
            continue
        T = stems(sx, sz)
        g = [H[i]['g'] for i in tree.query(C.box(sx, sz, PAD), predicate='intersects') if not H[i].get('open') and H[i]['key'] not in lost]
        size = int((C.S + 2 * PAD) / F)
        still = [shapely.Point(x, z).buffer(float(np.clip(0.03 * h, 0.14, 0.42)), 4) for x, z, h in T]
        beyond = C.box(sx, sz, PAD).difference(out)
        if not beyond.is_empty:
            still.append(beyond)
        houses = bake.rast(g, x0, z0, size, F, all_touched=True) if g else np.zeros((size, size), 'uint8')
        rest = bake.rast(still, x0, z0, size, F, all_touched=True) if still else np.zeros((size, size), 'uint8')
        gone = np.kron(at(x0, z0, C.S + 2 * PAD), np.ones((2, 2), bool))

        def field(occ):
            sd = (cv2.distanceTransform(1 - occ, cv2.DIST_L2, 5) - cv2.distanceTransform(occ, cv2.DIST_L2, 5)) * F if occ.any() else np.full(occ.shape, 99.0, 'float32')
            s4 = (sd[:-1, :-1] + sd[1:, :-1] + sd[:-1, 1:] + sd[1:, 1:]) / 4
            b = int(PAD / F) - 1
            return np.clip(np.round((s4[b:b + 2 * nd - 1:2, b:b + 2 * nd - 1:2] + 4.0) / 16.0 * 255), 0, 255).astype(int)
        was, now = field(houses | rest), field(np.where(gone, 0, houses).astype('uint8') | rest)
        m = (now > was) & (np.abs(old - was) <= 3)                       # (where it says something else somebody has closed or opened it: that stays)
        new = np.where(m, now, old)
        walls = bare_walls(d, new, street)
        if walls:
            line = bake.rast([shapely.affinity.translate(q, x0 + PAD, z0 + PAD).buffer(0.25) for q in walls], x0, z0, size, F, all_touched=True)
            new = np.minimum(new, field(line))
            shut += sum(q.length for q in walls)
        if not (new != old).any():
            continue
        n += 1
        metres += int((m & (old < 64) & (now >= 64)).sum()) / 4
        new = new.astype('uint8')
        open(f + '.new', 'wb').write(gzip.compress(d[:o] + new.tobytes() + d[o + nd * nd:], 6, mtime=0))
        os.replace(f + '.new', f)
    print(n, 'squares written,', round(metres), 'm2 a car can stand on again;', round(shut), 'm of walls that stop one now')


if __name__ == '__main__':
    write(set(sys.argv[2:])) if 'write' in sys.argv else find()
