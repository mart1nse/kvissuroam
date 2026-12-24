"""The map's squares: ground, what the ground is, houses as plain blocks, trees, and the ground photo.

    python3 -I tools/hel/bake.py [--only 1_12,2_12 ...] [--part 0/3] [--no-photo]     (some 6 s a square; after roads, ground, houses0)

writes public/data/hel/{sec,ortho,bm}. Then tools/hel/vectors.py (roads, waters, bridges, meta.json) and tools/bake/ortho-ktx2.mjs.
"""
import argparse
import gzip
import json
import os
import pickle
import struct
import sys
import time
import zlib

import cv2
import numpy as np
import rasterio.features
import shapely
from affine import Affine
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402
import street  # noqa: E402

sys.path.insert(0, os.path.join(C.ROOT, 'tools', 'bake'))
S, Q = C.S, 0.01
WALL = {1: (206, 202, 194), 2: (178, 130, 108), 3: (190, 194, 198), 4: (196, 188, 174), 5: (206, 190, 158), 6: (150, 166, 178), 7: (214, 200, 172), 0: (208, 198, 180)}
ROOF = [(98, 92, 92), (120, 78, 66), (84, 86, 92), (132, 128, 124)]


def rast(shapes, x0, z0, n, res, all_touched=False, dtype='uint8'):
    s = [g if isinstance(g, tuple) else (g, 1) for g in shapes]
    s = [q for q in s if not q[0].is_empty]
    if not s:
        return np.zeros((n, n), dtype)
    return rasterio.features.rasterize(s, out_shape=(n, n), transform=Affine(res, 0, x0, 0, res, z0), dtype=dtype, all_touched=all_touched)


def rings(geom, x0, z0, k=10):
    """A shape as rings of steps of 1/k m from the square's corner, flat [x, z, x, z ...]."""
    out = []
    for p in shapely.get_parts(geom):
        if p.geom_type != 'Polygon' or p.area < 0.5:
            continue
        for r in [p.exterior, *p.interiors]:
            q = np.round((np.asarray(r.coords)[:-1] - [x0, z0]) * k).astype(int)
            if len(q) < 3:
                continue
            q = q[np.r_[True, np.any(q[1:] != q[:-1], axis=1)]]
            if len(q) >= 3:
                out.append(q.ravel().tolist())
    return out


class World:
    """What every square is cut from, read once and shared by the workers."""

    def __init__(self):
        self.h = np.load(f'{U.WORK}/ground.npy', mmap_mode='r')
        self.wet = np.load(f'{U.WORK}/wet.npy', mmap_mode='r')
        net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
        self.water = [net['sea']] + [g for _, g in net['ponds']]
        self.water = shapely.get_parts(np.array([p for g in self.water for p in U.pieces(g)]))
        self.wtree = shapely.STRtree(self.water)
        self.decks = [(shapely.LineString(d['pts'][:, :2]).buffer(float(np.median(d['hw'])), cap_style='flat'), d) for d in net['decks']]
        self.dtree = shapely.STRtree([g for g, _ in self.decks])
        self.links = [r for r in pickle.load(open(f'{U.WORK}/links.pkl', 'rb')) if not r['foot'] and r['lvl'] in (0, -1)]
        self.road = np.array([shapely.LineString(r['pts'][:, :2]) for r in self.links])
        self.rtree = shapely.STRtree(self.road)
        self.y = C.layer('ylre')
        self.role, self.surf, self.laid = street.classes()
        self.y.tree
        self.van = C.layer('van_drive') if os.path.exists(f'{C.SRC}/cache/van_drive.pkl') else None
        self.cover = [(C.layer('mp_paljas_maa'), 2), (C.layer('mp_avokalliot'), 3), (C.layer('mp_muu_vetta_lapaisematon_pinta'), 1), (C.layer('mp_paallystamaton_tie'), 2), (C.layer('mp_paallystetty_tie'), 1)]
        self.crowns = [C.layer(f'mp_puusto_{k}') for k in ('2_10m', '10_15m', '15_20m', 'yli20m')]
        for q, _ in self.cover:
            q.tree
        for q in self.crowns:
            q.tree
        self.houses = pickle.load(open(f'{U.WORK}/houses.pkl', 'rb'))
        self.htree = shapely.STRtree([h['g'] for h in self.houses])
        self.trees = known_trees()
        self.ttree = cKDTree(self.trees[:, :2])
        self.out = C.drivable()
        self.keep = json.load(open(os.path.join(C.HERE, 'keep.json')))
        self.keep = [shapely.Polygon(k['ring'], k.get('holes')) for k in self.keep if k.get('trees') is False]


# the registers' genera as the game's kinds (src/world/scenery.js; the look thread's list of 24 Dec 2026): 0 lime; 1 birch;
# 2 oak, beech, walnut; 3 aspen, poplar; 4 spruce, fir, thuja; 5 pine, larch; 7 maple, horse chestnut; 8 rowan, whitebeam,
# cherry, apple: the small street trees; 9 elm, alder, ash, willow (6 is Tallinn's own spruce)
GENUS = {'Tilia': 0, 'Betula': 1, 'Quercus': 2, 'Fagus': 2, 'Juglans': 2, 'Carpinus': 2, 'Populus': 3, 'Acer': 7, 'Aesculus': 7, 'Platanus': 7,
         'Sorbus': 8, 'Prunus': 8, 'Malus': 8, 'Crataegus': 8, 'Amelanchier': 8, 'Syringa': 8, 'Pyrus': 8, 'Ulmus': 9, 'Alnus': 9, 'Fraxinus': 9, 'Salix': 9,
         'Pinus': 5, 'Larix': 5, 'Picea': 4, 'Abies': 4, 'Pseudotsuga': 4, 'Tsuga': 4, 'Thuja': 4, 'Juniperus': 4, 'Taxus': 4, 'Chamaecyparis': 4}
# how wide each kind's crown is for its height
WIDE = np.array([0.62, 0.45, 0.68, 0.38, 0.34, 0.42, 0.6, 0.64, 0.62, 0.56])


def known_trees():
    """The trees somebody planted and wrote down: x, z, kind, trunk (cm)."""
    out = []
    T = C.layer('puut')
    for g, s, d in zip(T.g, T.p['suku'], T.p['kokoluokka']):
        n = [int(v) for v in (d or '').replace('-', ' ').split() if v.isdigit()]
        out.append((g.x, g.y, GENUS.get(s, 0), float(np.mean(n)) if n else 20))
    for f in ('ylre_kp', 'ylre_vp'):
        T = C.layer(f)
        for g, b, m in zip(T.g, T.p['alatyyppi'], T.p['materiaali']):
            if b in ('Lehtipuu', 'Havupuu'):
                k = GENUS.get((m or '').split(' ')[0], 0 if b == 'Lehtipuu' else 4)
                out.append((g.x, g.y, k, 18))
    a = np.array(out)
    keep = np.ones(len(a), bool)                           # (a tree in two lists: once, the tree register's own first)
    for i, j in cKDTree(a[:, :2]).query_pairs(1.6, output_type='ndarray'):
        keep[max(i, j)] = False
    return a[keep]


W = None


def crowns_at(b, x0, z0, n, res):
    """How high the trees' crowns stand, tenths of a metre: the region's land cover of 2024, each patch of crowns with its mean height."""
    s = []
    for L in W.crowns:
        k = L.at(b)
        s += [(L.g[i], int(round((L.p['korkeus_ka_m'][i] or 6) * 10))) for i in k]
    return rast(s, x0, z0, n, res, dtype='uint16')


def trees(sx, sz, rng, free, cir):
    """The square's trees: those written down where they stand, the others where the land cover shows crowns.

    `free`: 1 m cells a stem may stand on, with PAD m round the square."""
    PAD, R = 16, 0.5
    x0, z0 = C.G0 + sx * S - PAD, C.G0 + sz * S - PAD
    n = int((S + 2 * PAD) / R)
    top = crowns_at(C.box(sx, sz, PAD), x0, z0, n, R)
    m = (top > 0).astype('uint8')
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5) * R
    P = []
    have = W.trees[W.ttree.query_ball_point([x0 + PAD + S / 2, z0 + PAD + S / 2], S * 0.72 + PAD)] if len(W.trees) else np.zeros((0, 4))
    c, r = ((have[:, 0] - x0) / R).astype(int), ((have[:, 1] - z0) / R).astype(int)
    ok = (c >= 0) & (r >= 0) & (c < n) & (r < n)
    have, c, r = have[ok], c[ok], r[ok]
    if len(have):
        big = cv2.dilate(top, np.ones((5, 5), 'uint8'))
        h = big[r, c] / 10.0
        by = 3.5 + 0.34 * np.minimum(have[:, 3], 60)            # (what a trunk so thick carries)
        h = np.where(h > 0, np.clip(h * 1.08, by * 0.6, by * 1.5), by)
        w = h * WIDE[have[:, 2].astype(int)]
        P.append(np.c_[have[:, 0], have[:, 1], h, w, 16 + have[:, 2], np.zeros(len(have))])
    # the rest: a jittered grid a size, where there is room for a stem
    for lo, hi, d in ((1, 45, 3.6), (45, 80, 4.2), (80, 130, 5.0), (130, 180, 5.8), (180, 400, 6.6)):
        k = int((S + 2 * PAD) / d)
        gx, gz = np.meshgrid(np.arange(k), np.arange(k))
        x = ((gx + (gz % 2) * 0.5) * d + rng.uniform(-0.36, 0.36, gx.shape) * d).ravel()
        z = (gz * d + rng.uniform(-0.36, 0.36, gx.shape) * d).ravel()
        c, r = np.clip((x / R).astype(int), 0, n - 1), np.clip((z / R).astype(int), 0, n - 1)
        t, e = top[r, c], dt[r, c]
        ok = (t >= lo) & (t < hi) & (e > np.minimum(0.32 * d, 1.5))
        P.append(np.c_[x[ok] + x0, z[ok] + z0, t[ok] / 10.0, np.full(ok.sum(), d), np.full(ok.sum(), -1), 1 + e[ok]])
    # a patch no point fell in: one tree in its middle
    _, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    hit = np.zeros(len(st), bool)
    for q in P:
        if len(q):
            hit[lab[np.clip(((q[:, 1] - z0) / R).astype(int), 0, n - 1), np.clip(((q[:, 0] - x0) / R).astype(int), 0, n - 1)]] = True
    left = np.flatnonzero(~hit[1:] & (st[1:, cv2.CC_STAT_AREA] * R * R > 5)) + 1
    one = []
    for i in left:
        a, b_, wd, ht = st[i, :4]
        sub = np.where(lab[b_:b_ + ht, a:a + wd] == i, dt[b_:b_ + ht, a:a + wd], 0)
        j = np.unravel_index(sub.argmax(), sub.shape)
        one.append((x0 + (a + j[1] + 0.5) * R, z0 + (b_ + j[0] + 0.5) * R, top[b_ + j[0], a + j[1]] / 10.0, 2.2 * sub.max() + 0.6, -1, 1 + sub.max()))
    if one:
        P.append(np.array(one))
    T = np.concatenate([p for p in P if len(p)]) if any(len(p) for p in P) else np.zeros((0, 6))
    if not len(T):
        return T
    # a stem on a road, a pavement or in a house steps off it, or is left out where it cannot
    fn = free.shape[0]
    away, idx = cv2.distanceTransformWithLabels((~free).astype('uint8'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    zr, zc = np.nonzero(free)
    lut = np.zeros(idx.max() + 1, 'int64')
    lut[idx[zr, zc]] = np.arange(len(zr))
    c, r = np.clip((T[:, 0] - x0).astype(int), 0, fn - 1), np.clip((T[:, 1] - z0).astype(int), 0, fn - 1)
    a = away[r, c]
    mv = (a > 0) & (T[:, 5] > 0)
    j = lut[idx[r, c]] if len(zr) else np.zeros(len(T), int)
    if len(zr):
        T[mv, 0], T[mv, 1] = zc[j[mv]] + 0.5 + x0, zr[j[mv]] + 0.5 + z0
    ok = ~((T[:, 5] > 0) & (a > 3.2))
    T = T[ok]
    # no two in one place: the written down ones first, then the tallest
    order = np.lexsort((-T[:, 2], T[:, 5] > 0))
    T = T[order]
    keep = np.ones(len(T), bool)
    near = np.where(T[:, 5] > 0, np.clip(T[:, 2] * 0.17, 1.3, 3.0), 1.2)
    pairs = cKDTree(T[:, :2]).query_pairs(3.6, output_type='ndarray')
    if len(pairs):
        pairs = pairs[np.lexsort((pairs[:, 1], pairs[:, 0]))]
        d = np.hypot(*(T[pairs[:, 0], :2] - T[pairs[:, 1], :2]).T)
        for (i, k), dd in zip(pairs, d):
            if keep[i] and keep[k] and dd < (near[i] + near[k]) * (1.0 if T[i, 5] > 0 else 1.25) and T[k, 5] > 0:
                keep[k] = False
    T = T[keep]
    # what kind: the infrared photo is dark over needles and bright over leaves
    un = T[:, 4] < 0
    if un.any():
        c, r = np.clip(((T[un, 0] - x0 - PAD)).astype(int), 0, S - 1), np.clip(((T[un, 1] - z0 - PAD)).astype(int), 0, S - 1)
        v = cir[r, c]
        u = rng.random(un.sum())
        h = T[un, 2]
        need = v < 112 + 14 * (u - 0.5)
        # (needles: pine on the high dry ground and where it stands tall, spruce else; leaves: a wood of the south coast,
        # birch first, aspen, alder, maple, lime and a little oak, rowan where a tree is small)
        leaf = np.select([(h < 8) & (u < 0.34), u < 0.42, u < 0.58, u < 0.75, u < 0.87, u < 0.95], [8, 1, 3, 9, 7, 0], 2)
        kind = np.where(need, np.where((h > 11) & (rng.random(len(h)) < 0.5), 5, 4), leaf)
        T[un, 4] = 16 + kind
        base = WIDE[kind] * 0.92
        e = T[un, 5] - 1
        T[un, 3] = np.where(T[un, 3] > 0, np.clip(np.minimum(h * base * rng.uniform(0.85, 1.2, len(h)), 2.4 * e + 2.2), 1.6, 14), 2)
        T[un, 2] = h * rng.uniform(0.92, 1.16, len(h))
    for g in W.keep:
        T = T[~shapely.contains_xy(g, T[:, 0], T[:, 1])]
    inside = (T[:, 0] >= x0 + PAD) & (T[:, 0] < x0 + PAD + S) & (T[:, 1] >= z0 + PAD) & (T[:, 1] < z0 + PAD + S)
    return T[inside]


def drive_shape(b):
    """The carriageways and car parks in a box: the street polygons', else the links at their width; not where the register says it is something else."""
    k = W.y.at(b)
    role = W.role[k]
    yes = [W.y.g[i] for i in k[np.isin(role, ('drive', 'lot'))] if W.surf[i] == 1]
    no = [W.y.g[i] for i in k[np.isin(role, ('walk', 'isle', 'strip', 'stairs', 'path', 'bed', 'lawn', 'play'))]]
    j = W.rtree.query(b, predicate='intersects')
    lines = [W.road[i].buffer(W.links[i]['w'] / 2) for i in j if not W.links[i]['real'] and not W.links[i]['gravel']]
    if W.van is not None:
        t = W.van.at(b)
        yes += list(W.van.g[t])
    base = shapely.union_all([shapely.intersection(shapely.make_valid(g), b) for g in yes]) if yes else shapely.Polygon()
    if lines:
        u = shapely.intersection(shapely.union_all(lines), b)
        if no:
            u = shapely.difference(u, shapely.union_all([shapely.make_valid(g) for g in no]))
        # (slivers between the two: closed)
        base = shapely.union(base, u).buffer(0.25, join_style='mitre').buffer(-0.25, join_style='mitre')
    return base


def walls_near(sx, sz, houses, trees, land):
    """How far each point is to the nearest wall, stem (x, z, height) or the end of the map, every 0.5 m, in sixteenths of 255 from -4 m."""
    x0, z0, PAD, FINE = C.G0 + sx * S, C.G0 + sz * S, 16, 0.25
    shapes = list(houses) + [shapely.Point(x, z).buffer(float(np.clip(0.03 * h, 0.14, 0.42)), 4) for x, z, h in trees]
    beyond = C.box(sx, sz, PAD).difference(land)
    if not beyond.is_empty:
        shapes.append(beyond)
    occ = rast(shapes, x0 - PAD, z0 - PAD, int((S + 2 * PAD) / FINE), FINE, all_touched=True)
    sd = (cv2.distanceTransform(1 - occ, cv2.DIST_L2, 5) - cv2.distanceTransform(occ, cv2.DIST_L2, 5)) * FINE if occ.any() else np.full(occ.shape, 99.0, 'float32')
    s4 = (sd[:-1, :-1] + sd[1:, :-1] + sd[:-1, 1:] + sd[1:, 1:]) / 4
    b, nd = int(PAD / FINE) - 1, S * 2 + 1
    return np.clip(np.round((s4[b:b + 2 * nd - 1:2, b:b + 2 * nd - 1:2] + 4.0) / 16.0 * 255), 0, 255).astype('uint8')


def outlines(x0, z0):
    """The carriageways' real outlines (src/world/roadtex.js `bm`), not under a bridge's slab."""
    clip = shapely.box(x0 - 2, z0 - 2, x0 + S + 2, z0 + S + 2)
    d = [W.decks[i][0] for i in W.dtree.query(clip, predicate='intersects')]
    u = drive_shape(clip)
    return rings(shapely.simplify(shapely.difference(u, shapely.union_all(d)) if d else u, 0.08), x0, z0)


def streets(sx, sz):
    """The carriageways alone, made again in a square's bm/ (what the other tools have put in there stays)."""
    t, f = time.time(), f'{C.OUT}/bm/{sx}_{sz}.json'
    bm = {**json.load(open(f)), 'drive': outlines(C.G0 + sx * S, C.G0 + sz * S)}
    json.dump(bm, open(f, 'w'), separators=(',', ':'))
    return os.path.getsize(f), 0, 0, time.time() - t


def square(sx, sz, photo=True):
    import buildings as B
    B.E0, B.N0, B.H0 = C.E0, C.N0, 0.0
    t0 = time.time()
    rng = np.random.default_rng((sx + 100) * 1000 + sz + 100)
    x0, z0 = C.G0 + sx * S, C.G0 + sz * S
    PAD = 16
    wide = C.box(sx, sz, PAD)
    n = S + 2 * PAD
    r0, c0 = (z0 - U.Z0) // 2, (x0 - U.X0) // 2
    hm = np.asarray(W.h[r0:r0 + S // 2 + 1, c0:c0 + S // 2 + 1], 'float32')
    # ---- what the ground is, 1 m
    s = []
    for L, v in W.cover:
        s += [(L.g[i], v + 1) for i in L.at(wide)]
    k = W.y.at(wide)
    j = W.rtree.query(wide, predicate='intersects')
    s += [(W.road[i].buffer(W.links[i]['w'] / 2), 3 if W.links[i]['gravel'] else 2) for i in j if not W.links[i]['real']]
    k = [i for i in k if W.role[i] not in ('deck', 'other', 'wall') and not (W.role[i] in ('rough',) and W.surf[i] == 0)]
    late = {'wood': 0, 'field': 0, 'rough': 0, 'rock': 1, 'meadow': 1, 'lawn': 2, 'plots': 2, 'reed': 2, 'bed': 3, 'play': 3, 'sand': 3, 'trail': 4, 'path': 4, 'walk': 5, 'stairs': 5, 'drop': 5, 'lot': 6, 'drive': 6, 'strip': 7, 'isle': 7, 'pier': 8, 'water': 0}
    s += [(W.y.g[i], int(W.surf[i]) + 1) for i in sorted(k, key=lambda i: late[W.role[i]])]
    kinds = rast(s, x0 - PAD, z0 - PAD, n, 1.0)
    kinds = np.where(kinds > 0, kinds - 1, 0).astype('uint8')
    w = W.wtree.query(wide, predicate='intersects')
    wet = rast([W.water[i] for i in w], x0 - PAD, z0 - PAD, n, 1.0) > 0
    kinds[wet] = 4
    surf = kinds[PAD:-PAD, PAD:-PAD]
    # ---- houses
    hs = [W.houses[i] for i in W.htree.query(wide, predicate='intersects')]
    walls = rast([h['g'] for h in hs], x0 - PAD, z0 - PAD, n, 1.0, all_touched=True) > 0
    # ---- trees
    cir = np.asarray(Image.open(f'{C.SRC}/orto/cir_{sx}_{sz}.jpg').convert('RGB'))[..., 0]
    cir = cv2.blur(cir, (3, 3))
    drive = rast([drive_shape(wide)], x0 - PAD, z0 - PAD, n, 1.0) > 0
    free = ~(wet | walls | drive)
    T = trees(sx, sz, rng, free, cir)
    if len(T) > 9500:                                  # (a square of nothing but forest: its shortest left out, evenly)
        T = T[np.argsort(-T[:, 2] * rng.uniform(0.6, 1.0, len(T)))[:9500]]
    G = U.Ground(W.h)
    ty = G.at(T[:, :2]) if len(T) else np.zeros(0)
    sdq = walls_near(sx, sz, [h['g'] for h in hs], T[:, :3], W.out)
    nd = len(sdq)
    # ---- the houses' blocks
    bsec = {}
    for h in hs:
        cx, cz = h['at']
        if not (x0 <= cx < x0 + S and z0 <= cz < z0 + S):
            continue
        g = shapely.simplify(h['g'], 0.15)
        ring = [np.asarray(q.coords)[:-1] for q in [g.exterior, *g.interiors]]
        y0, y1 = h['low'], h['y'] + h['h']
        V, F = [], []
        for q in ring:
            m = len(V)
            V += [(x + C.E0, C.N0 - z, y0) for x, z in q] + [(x + C.E0, C.N0 - z, y1) for x, z in q]
            c = len(q)
            for i in range(c):
                a, b = m + i, m + (i + 1) % c
                F += [(a, b, b + c), (a, b + c, a + c)]
        import mapbox_earcut as ec
        pts = np.concatenate(ring)
        tri = ec.triangulate_float64(pts, np.cumsum([len(q) for q in ring]).astype('uint32')).reshape(-1, 3)
        m = len(V)
        V += [(x + C.E0, C.N0 - z, y1) for x, z in pts]
        P = pts[tri]
        area = (P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 2, 0] - P[:, 0, 0]) * (P[:, 1, 1] - P[:, 0, 1])
        F += [(m + a, m + b, m + c) if v < 0 else (m + a, m + c, m + b) for (a, b, c), v in zip(tri, area)]
        F = np.array(F)
        # (outward: seen from above, the walls the way round that leaves the house on the left)
        ext = shapely.LinearRing(ring[0]).is_ccw
        nw = sum(2 * len(q) for q in ring)
        if not ext:
            pass
        else:
            F[:nw] = F[:nw][:, ::-1]
        v = (zlib.crc32(h['key'].encode()) % 1000) / 1000.0
        wall = np.array(WALL.get(h['mat'], WALL[0])) * (0.92 + 0.14 * v)
        B.emit(bsec, (sx, sz), np.array(V, 'float64'), F, wall, ROOF[int(v * 97) % 4])
    nv, bb = B.pack(bsec, (sx, sz), x0, z0)
    rec = np.zeros(len(T), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('h', '<f4'), ('c', '<f4'), ('k', '<f4')])
    if len(T):
        rec['x'], rec['z'], rec['y'], rec['h'], rec['c'], rec['k'] = T[:, 0], T[:, 1], ty, np.clip(T[:, 2], 2, 38), np.clip(T[:, 3], 1.5, 16), T[:, 4]
    hq = np.clip(np.round((hm + 100.0) / Q), 0, 65535).astype('<u2')
    head = struct.pack('<4s7I', b'KVS1', hq.shape[0], S, nd, nv, len(rec), 0, 0)
    assert hq.shape == (321, 321) and surf.shape == (S, S) and sdq.shape == (nd, nd)
    blob = gzip.compress(head + hq.tobytes() + surf.tobytes() + sdq.tobytes() + bb + rec.tobytes(), 6)
    open(f'{C.OUT}/sec/{sx}_{sz}.kvs', 'wb').write(blob)
    json.dump({'drive': outlines(x0, z0)}, open(f'{C.OUT}/bm/{sx}_{sz}.json', 'w'), separators=(',', ':'))
    if photo:
        im = Image.open(f'{C.SRC}/orto/rgb_{sx}_{sz}.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS)
        Image.fromarray(grade(np.asarray(im))).save(f'{C.OUT}/ortho/{sx}_{sz}_0_0.jpg', quality=86)
    return len(blob), len(T), nv // 3, time.time() - t0


CURVE = None


def grade(a):
    """The 2023 photo is pale: brought to the tone the other cities' photos have."""
    global CURVE
    if CURVE is None:
        x = np.arange(256) / 255.0
        CURVE = [np.clip(255 * (np.clip((x - lo) / (hi - lo), 0, 1) ** g), 0, 255).astype('uint8') for lo, hi, g in ((0.03, 0.97, 1.12), (0.03, 0.97, 1.10), (0.04, 0.97, 1.08))]
    return np.stack([CURVE[k][a[..., k]] for k in range(3)], 2)


def main():
    global W
    p = argparse.ArgumentParser()
    p.add_argument('--only')
    p.add_argument('--workers', type=int, default=3)
    p.add_argument('--no-photo', action='store_true')
    p.add_argument('--streets', action='store_true')               # (only the carriageways' outlines: after flat.py)
    a = p.parse_args()
    sq = [tuple(int(v) for v in q.split('_')) for q in a.only.split(',')] if a.only else C.squares()
    for d in ('sec', 'ortho', 'bm'):
        os.makedirs(f'{C.OUT}/{d}', exist_ok=True)
    t = time.time()
    W = World()
    print('read in', round(time.time() - t), 's', flush=True)
    import multiprocessing as mp
    done = 0
    with mp.get_context('fork').Pool(min(a.workers, len(sq))) as pool:
        for q, r in pool.imap_unordered(_one, [(i, j, None if a.streets else not a.no_photo) for i, j in sq]):
            done += 1
            if len(sq) < 40 or done % 40 == 0:
                print(q, '%.2f MB, %d trees, %d triangles, %.1f s' % (r[0] / 1e6, *r[1:]), f'{done}/{len(sq)}', flush=True)


def _one(q):
    return q[:2], square(*q) if q[2] is not None else streets(*q[:2])


if __name__ == '__main__':
    main()
