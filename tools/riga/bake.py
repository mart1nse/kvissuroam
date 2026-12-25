"""The map's squares: ground, what the ground is, trees, and the ground photo. The houses come after (roofs.py puts them into the same files).

    python3 -I tools/riga/bake.py [--only 0_1,1_1 ...] [--no-photo] [--streets]     (some 3 s a square; after roads, widths, ground, houses0, street)

writes public/data/riga/{sec,ortho,bm}. Then roofs.py, vectors.py, tools/bake/ortho-ktx2.mjs, tools/bake/overview-small.py.

What the ground is comes from three sources, each over the one before: the infrared photo (what is green there is grass, what is bright and warm sand
or gravel, the rest paved), OpenStreetMap (beaches, pitches, tracks, railways, paths), and the streets as they were measured (street.py). The trees are the
laser scan's own: each crown's top is a tree, as high and as wide as it is there; the ones somebody wrote down give their kind.
"""
import argparse
import gzip
import json
import os
import pickle
import struct
import sys
import time

import cv2
import numpy as np
import shapely
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402
import osm  # noqa: E402
import photo  # noqa: E402
import treekinds  # noqa: E402

sys.path.insert(0, os.path.join(C.ROOT, 'tools', 'bake'))
B = C.hel('bake')
rast, rings, walls_near, GENUS, WIDE = B.rast, B.rings, B.walls_near, B.GENUS, B.WIDE
S, Q, PAD = C.S, 0.01, 16
GRASS, PAVED, GRAVEL, EARTH, WATER = 0, 1, 2, 3, 4
MAT = dict(asphalt=PAVED, pavers=PAVED, setts=PAVED, slabs=PAVED, concrete=PAVED, gravel=GRAVEL, earth=EARTH, grass=GRASS)
LATE = dict(path=0, stairs=1, cycle=2, walk=3, square=4, lot=5, drive=6, isle=7)
# Riga's list of old trees says its kinds in Latvian
LATV = {'liepa': 0, 'bērz': 1, 'ozol': 2, 'dižskābard': 2, 'skābard': 2, 'riekst': 2, 'papel': 3, 'apse': 3, 'egle': 4, 'tūja': 4, 'duglāz': 4, 'balteg': 4, 'paeglis': 4, 'priede': 5, 'lapeg': 5, 'kļava': 7, 'kastaņ': 7, 'pīlādz': 8, 'ābel': 8,
        'ķirs': 8, 'bumbier': 8, 'goba': 9, 'vīksn': 9, 'alksn': 9, 'osis': 9, 'vītol': 9}


def soft(t):
    """What a surface's tag is to a wheel, or None."""
    s = t.get('surface', '')
    if s in ('gravel', 'fine_gravel', 'compacted', 'unpaved', 'pebblestone'):
        return GRAVEL
    if s in ('sand', 'ground', 'dirt', 'earth', 'mud', 'clay'):
        return EARTH if s != 'sand' else GRAVEL
    if s in ('grass', 'grass_paver'):
        return GRASS
    if s in ('asphalt', 'paved', 'concrete', 'paving_stones', 'sett', 'cobblestone', 'unhewn_cobblestone', 'concrete:plates', 'tartan', 'acrylic', 'rubber', 'metal', 'wood', 'artificial_turf') and s != 'artificial_turf':
        return PAVED
    return None


class World:
    """What every square is cut from, read once and shared by the workers."""

    def __init__(self):
        self.h = np.load(f'{U.WORK}/ground.npy', mmap_mode='r')
        net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
        w = [net['sea']] + [g for _, g in net['ponds']]
        self.water = np.array([p for g in w for p in U.pieces(g)], object)
        # (a lake in one piece is cut in blocks, or every square asks after all of it)
        cut = []
        for p in self.water:
            x0, z0, x1, z1 = p.bounds
            cut += [p] if max(x1 - x0, z1 - z0) < 1500 else [q for x in np.arange(x0, x1, 1000) for z in np.arange(z0, z1, 1000) for q in U.pieces(p.intersection(shapely.box(x, z, x + 1000, z + 1000)))]
        self.water = np.array(cut, object)
        self.wtree = shapely.STRtree(self.water)
        self.decks = [(shapely.LineString(d['pts'][:, :2]).buffer(float(np.median(d['hw'])), cap_style='flat'), d) for d in net['decks']]
        self.dtree = shapely.STRtree([g for g, _ in self.decks])
        L = pickle.load(open(f'{U.WORK}/links.pkl', 'rb'))
        self.links = [r for r in L if not r['foot'] and r['lvl'] in (0, -1)]
        self.road = np.array([shapely.LineString(r['pts'][:, :2]) for r in self.links])
        self.rtree = shapely.STRtree(self.road)
        self.paths = [r for r in L if r['foot'] and r['lvl'] == 0]
        self.path = np.array([shapely.LineString(r['pts'][:, :2]) for r in self.paths])
        self.ptree = shapely.STRtree(self.path)
        f = f'{U.WORK}/street.pkl'
        self.street = pickle.load(open(f, 'rb')) if os.path.exists(f) else []
        self.sg = np.array([s['g'] for s in self.street], object)
        self.stree = shapely.STRtree(self.sg) if len(self.sg) else None
        self.cover, self.stems = covers()
        self.cg = np.array([g for g, _, _ in self.cover], object)
        self.ctree = shapely.STRtree(self.cg)
        self.houses = pickle.load(open(f'{U.WORK}/houses.pkl', 'rb'))
        self.htree = shapely.STRtree([h['g'] for h in self.houses])
        self.ttree = cKDTree(self.stems[:, :2])
        self.out = C.drivable()
        f = os.path.join(C.HERE, 'keep.json')
        self.keep = [shapely.Polygon(k['ring']) for k in json.load(open(f))] if os.path.exists(f) else []


def covers():
    """OpenStreetMap's own word for a piece of ground: [(shape, surface, order)], and the trees it and the city's list have: x, z, kind (-1 not said)."""
    d = osm.read()
    out = []
    P = [(shapely.Polygon(p), t) for p, t, _ in d['w'] if len(p) > 3]
    for o, n, t, _ in d['r']:
        if any(k in t for k in ('landuse', 'natural', 'leisure')):
            P += [(shapely.Polygon(q, [h for h in n if len(h) > 3 and shapely.Polygon(q).contains(shapely.Point(h[0]))]), t) for q in o if len(q) > 3]
    for g, t in P:
        s = soft(t)
        u, n, l = t.get('landuse'), t.get('natural'), t.get('leisure')
        if n in ('beach', 'sand') or l == 'beach_resort' and s is None and False:
            out.append((g, GRAVEL, 2))
        elif u in ('forest', 'meadow', 'grass', 'allotments', 'orchard', 'cemetery') or n in ('wood', 'scrub', 'heath', 'grassland', 'wetland'):
            if u != 'cemetery':
                out.append((g, GRASS, 0 if u in ('forest', 'allotments') or n else 1))
        elif u == 'railway' and False:
            pass
        elif l in ('pitch', 'track') or t.get('sport'):
            if l == 'pitch' or l == 'track':
                out.append((g, s if s is not None else GRASS if t.get('sport') in ('soccer', 'football', 'rugby', 'baseball', 'cricket') else None, 3))
        elif l == 'playground':
            out.append((g, s if s is not None else GRAVEL, 3))
        elif t.get('highway') in ('pedestrian', 'footway', 'service') and t.get('area') == 'yes' or t.get('area:highway'):
            out.append((g, s if s is not None else PAVED, 4))
        elif t.get('amenity') == 'parking' and t.get('parking', 'surface') in ('surface', 'lane', 'street_side'):
            out.append((g, s if s is not None else PAVED, 5))
    out = [(g if g.is_valid else shapely.make_valid(g), s, o) for g, s, o in out if s is not None]
    out.sort(key=lambda q: (q[2], -q[0].area))
    # ---- trees
    T = []
    for x, z, t in d['n']:
        if t.get('natural') == 'tree':
            g = (t.get('genus') or (t.get('species') or t.get('taxon') or '').split(' ')[0]).strip()
            k = GENUS.get(g, 5 if t.get('leaf_type') == 'needleleaved' else -1)
            T.append((x, z, k))
    for p, t, _ in d['w']:
        if t.get('natural') == 'tree_row' and len(p) > 1 and False:
            pass
    import pyogrio
    f = os.path.join(C.SRC, 'small', 'rigas_dizkoku_datubaze.gpkg')
    m, _, g, c = pyogrio.raw.read(f, columns=['suga'])
    g = C.to_game(shapely.from_wkb(g))
    for q, s in zip(g, c[0]):
        k = next((v for w, v in LATV.items() if w in (s or '').lower()), -1)
        q = q.centroid
        T.append((q.x, q.y, k))
    T = np.array(T, float)
    keep = np.ones(len(T), bool)
    for i, j in cKDTree(T[:, :2]).query_pairs(2.0, output_type='ndarray'):
        keep[i if T[i, 2] < 0 <= T[j, 2] else j] = False
    print(len(out), 'pieces of ground from OpenStreetMap,', int(keep.sum()), 'trees written down', flush=True)
    return out, T[keep]


W = KINDS = None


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
            i, j = int(C.N0 - (k + 1) * 1000 - z0), int(e * 1000 - C.E0 - x0)              # (that sheet's corner in ours)
            r0, r1, c0, c1 = max(i, 0), min(i + 1000, n), max(j, 0), min(j + 1000, n)
            if r1 > r0 and c1 > c0:
                out[r0:r1, c0:c1] = a[r0 - i:r1 - i, c0 - j:c1 - j] / 100.0
    return out


def trees(sx, sz, rng, free, shut, cir):
    """The square's trees: x, z, height, crown, kind + 16. `free`: 1 m cells a stem may stand on, `shut`: under a roof (PAD m round the square)."""
    x0, z0 = C.G0 + sx * S - PAD, C.G0 + sz * S - PAD
    n = S + 2 * PAD
    top = canopy(x0, z0, n)
    top[shut] = 0
    # (a cable, a lamp, a crane: a cell or two high up with nothing round it)
    op = ndimage.median_filter(top, 3)
    top = np.where(top > op + 6, op, top)
    m = cv2.morphologyEx((top > 1.8).astype('uint8'), cv2.MORPH_OPEN, np.ones((2, 2), 'uint8')) > 0
    fill = cv2.morphologyEx(np.where(m, top, 0), cv2.MORPH_CLOSE, np.ones((3, 3), 'uint8'))
    sm = cv2.GaussianBlur(fill, (0, 0), 0.9)
    peak = np.zeros(top.shape, bool)
    for lo, hi, r in ((1.8, 5, 1), (5, 10, 1), (10, 16, 2), (16, 23, 2), (23, 60, 3)):
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        peak |= (sm >= cv2.dilate(sm, k) - 1e-4) & (sm >= lo) & (sm < hi)
    peak &= m
    r, c = np.nonzero(peak)
    P = np.c_[c + 0.5, r + 0.5, cv2.dilate(fill, np.ones((3, 3), 'uint8'))[r, c]]
    # those written down first: a crown's top within its reach is that tree
    near = W.ttree.query_ball_point([x0 + n / 2, z0 + n / 2], n * 0.71)
    K = W.stems[near] - [x0, z0, 0]
    K = K[(K[:, 0] >= 0) & (K[:, 0] < n) & (K[:, 1] >= 0) & (K[:, 1] < n)] if len(K) else K
    kind = np.full(len(P), -1)
    if len(K):
        big = cv2.dilate(fill, np.ones((5, 5), 'uint8'))[K[:, 1].astype(int), K[:, 0].astype(int)]
        h = np.where(big > 1.8, big, 5.5)
        if len(P):
            i = cKDTree(K[:, :2]).query(P[:, :2])
            drop = i[0] < np.clip(0.16 * h[i[1]], 1.6, 3.2)
            P, kind = P[~drop], kind[~drop]
        P, kind = np.concatenate([np.c_[K[:, :2], h], P]), np.r_[K[:, 2].astype(int), kind]
    own = np.arange(len(P)) < len(K)
    if not len(P):
        return np.zeros((0, 5))
    # no two in one place: the tallest stays
    order = np.lexsort((-P[:, 2], ~own))
    P, kind, own = P[order], kind[order], own[order]
    keep = np.ones(len(P), bool)
    gap = np.where(own, 1.2, np.clip(0.085 * P[:, 2] + 0.55, 1.0, 2.6))
    pr = cKDTree(P[:, :2]).query_pairs(5.0, output_type='ndarray')
    if len(pr):
        pr = pr[np.lexsort((pr[:, 1], pr[:, 0]))]
        d = np.hypot(*(P[pr[:, 0], :2] - P[pr[:, 1], :2]).T)
        for (i, k), dd in zip(pr, d):
            if keep[i] and keep[k] and dd < gap[i] + gap[k]:
                keep[k] = False
    P, kind, own = P[keep], kind[keep], own[keep]
    # how wide: the ground each tree has under its crown
    r, c = np.nonzero(m)
    a = np.zeros(len(P))
    if len(r):
        d, i = cKDTree(P[:, :2]).query(np.c_[c + 0.5, r + 0.5], distance_upper_bound=8.0)
        a = np.bincount(i[np.isfinite(d)], minlength=len(P)).astype(float)
    wide = 2 * np.sqrt(np.maximum(a, 1) / np.pi) * 1.12
    # what kind: needles are dark in the infrared, leaves bright
    xi, zi = np.clip(P[:, 0].astype(int), 0, n - 1), np.clip(P[:, 1].astype(int), 0, n - 1)
    v = cir[zi, xi]
    u = rng.random(len(P))
    need = v < NEEDLE + 12 * (rng.random(len(P)) - 0.5)
    deep = cv2.blur(m.astype('float32'), (41, 41))[zi, xi]                       # (in a wood, or by itself)
    h = P[:, 2]
    leafwood = np.select([(h < 7) & (u < 0.3), u < 0.46, u < 0.6, u < 0.78, u < 0.88, u < 0.94], [8, 1, 3, 9, 7, 0], 2)
    leaftown = np.select([(h < 6.5) & (u < 0.55), u < 0.36, u < 0.6, u < 0.74, u < 0.84, u < 0.92], [8, 0, 7, 1, 9, 2], 3)
    k = np.where(need, np.where((h > 7) & (rng.random(len(h)) < np.where(deep > 0.5, 0.88, 0.5)), 5, 4), np.where(deep > 0.62, leafwood, leaftown))
    kind = np.where(kind >= 0, kind, k)
    base = h * WIDE[kind]
    wide = np.clip(wide, 0.55 * base, 1.35 * base)
    wide = np.where((a < 3) & own, base, wide)
    # a stem on a carriageway or in a house's wall steps off it
    away, idx = cv2.distanceTransformWithLabels((~free).astype('uint8'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    zr, zc = np.nonzero(free)
    if len(zr):
        lut = np.zeros(idx.max() + 1, 'int64')
        lut[idx[zr, zc]] = np.arange(len(zr))
        far = away[zi, xi]
        j = lut[idx[zi, xi]]
        mv = far > 0
        P[mv, 0], P[mv, 1] = zc[j[mv]] + 0.5, zr[j[mv]] + 0.5
        ok = far <= np.clip(0.3 * wide, 1.5, 4.0)
        P, kind, wide = P[ok], kind[ok], wide[ok]
    T = np.c_[P[:, 0] + x0, P[:, 1] + z0, P[:, 2] * rng.uniform(1.0, 1.06, len(P)), wide, 16 + kind]
    for g in W.keep:
        T = T[~shapely.contains_xy(g, T[:, 0], T[:, 1])]
    ok = (T[:, 0] >= x0 + PAD) & (T[:, 0] < x0 + PAD + S) & (T[:, 1] >= z0 + PAD) & (T[:, 1] < z0 + PAD + S)
    return T[ok]


NEEDLE = 105.0
GREEN = 0.05


def bare(b):
    """(what the street's tool took for a carriageway on the ground and is the bridge's own top in the photo: under.py)"""
    if not hasattr(bare, 'tree'):
        import under
        bare.tree = shapely.STRtree(under.Under().bare())
    return shapely.union_all(bare.tree.geometries[bare.tree.query(b, predicate='intersects')])


def drive_shape(b):
    """The carriageways and car parks in a box as street.py measured them; the links at their width where it has not been."""
    if W.stree is not None:
        k = W.stree.query(b, predicate='intersects')
        g = {r: shapely.union_all([shapely.intersection(shapely.make_valid(W.sg[i]), b) for i in k if W.street[i]['role'] == r and W.street[i]['mat'] not in ('gravel', 'earth', 'grass')]) for r in ('drive', 'lot')}
        return shapely.union(shapely.difference(g['drive'], bare(b)), g['lot'])
    j = W.rtree.query(b, predicate='intersects')
    g = [W.road[i].buffer(W.links[i]['w'] / 2) for i in j if not W.links[i]['gravel']]
    return shapely.intersection(shapely.union_all(g), b).buffer(0.25, join_style='mitre').buffer(-0.25, join_style='mitre') if g else shapely.Polygon()


def foot(g, U, clip):
    """Where a street lies at a deck's end the two outlines are up to half a metre apart (a few of them two), and the lawn under both lay across the lanes as a green line: the street goes on 1.5 m in under the deck."""
    more = []
    for d in U.at(clip):
        for a, b in ((0, 1), (-1, -2)):
            if d.W[a] < 2 or abs(d.H[a] - float(np.ravel(U.G.at(d.P[a]))[0])) > 0.6:
                continue
            v = (d.P[b] - d.P[a]) / max(float(np.hypot(*(d.P[b] - d.P[a]))), 1e-6)
            quad = lambda s, e: shapely.Polygon([d.L[a] + v * s, d.R[a] + v * s, d.R[a] + v * e, d.L[a] + v * e])
            p = shapely.intersection(g, quad(-3.0, 0.3))
            if not p.is_empty:
                more.append(shapely.intersection(shapely.union_all([shapely.transform(p, lambda q, t=t: q + v * t) for t in np.arange(0.3, 3.4, 0.3)]), quad(-2.8, 1.8)))
    return shapely.union_all([g, *more]) if more else g


def outlines(x0, z0):
    """The carriageways' real outlines (src/world/roadtex.js `bm`); a street that runs under a bridge goes on there (the bridge's own is not in street.pkl)."""
    clip = shapely.box(x0 - 2, z0 - 2, x0 + S + 2, z0 + S + 2)
    if not hasattr(outlines, 'tails'):
        import under
        outlines.U = under.Under(rails=False)
        outlines.tails = shapely.STRtree(outlines.U.tails())
    t = outlines.tails
    g = shapely.difference(drive_shape(clip), shapely.union_all(t.geometries[t.query(clip, predicate='intersects')]))      # (but not the last metres of what goes up onto it)
    g = shapely.difference(g, shapely.union_all([p for p in outlines.U.off(W.street, W.stree.query(clip, predicate='intersects')) if shapely.intersects(p, clip)]) if W.stree is not None else shapely.Polygon())
    g = shapely.union_all([g, *(p for p in outlines.U.on if shapely.intersects(p, clip))])      # (a street below that street.py has not)
    g = foot(g, outlines.U, clip)
    return rings(shapely.simplify(g, 0.08), x0, z0)


def ground_kinds(wide, x0, z0, n, rgb, cir):
    """What the ground is, a metre a cell: the photo's word, then the map's, then the streets'."""
    N, R = cir[..., 0].astype('float32'), cir[..., 1].astype('float32')
    nd = cv2.GaussianBlur((N - R) / (N + R + 8), (0, 0), 1.0)
    c = cv2.GaussianBlur(rgb.astype('float32'), (0, 0), 1.2)
    warm = c[..., 0] - c[..., 2]
    lum = c.mean(2)
    k = np.full((n, n), PAVED, 'uint8')
    k[(warm > 14) & (lum > 118)] = GRAVEL                     # (bare sand and gravel)
    k[(warm > 10) & (lum <= 118) & (lum > 70)] = EARTH
    k[nd > GREEN] = GRASS
    k = ndimage.median_filter(k, 5)
    s = []
    for i in np.sort(W.ctree.query(wide, predicate='intersects')):
        g, v, o = W.cover[i]
        s.append((g, v + 1))
    a = rast(s, x0, z0, n, 1.0)
    k = np.where(a > 0, a - 1, k)
    s = []
    if W.stree is None:
        for i in W.ptree.query(wide, predicate='intersects'):
            r = W.paths[i]
            v = soft(r['tags'])
            s.append((W.path[i].buffer(max(r['w'], 1.6) / 2), (v if v is not None else GRAVEL if r['h'] in ('track', 'path') else PAVED) + 1))
        for i in W.rtree.query(wide, predicate='intersects'):
            s.append((W.road[i].buffer(W.links[i]['w'] / 2), 3 if W.links[i]['gravel'] else 2))
    else:
        j = sorted(W.stree.query(wide, predicate='intersects'), key=lambda i: LATE.get(W.street[i]['role'], 3))
        s = [(W.sg[i], MAT.get(W.street[i]['mat'], PAVED) + 1) for i in j]
    a = rast(s, x0, z0, n, 1.0)
    return np.where(a > 0, a - 1, k).astype('uint8')


def square(sx, sz, pic=True):
    t0 = time.time()
    rng = np.random.default_rng((sx + 100) * 1000 + sz + 100)
    x0, z0 = C.G0 + sx * S, C.G0 + sz * S
    wide = C.box(sx, sz, PAD)
    n = S + 2 * PAD
    r0, c0 = (z0 - U.Z0) // 2, (x0 - U.X0) // 2
    hm = np.asarray(W.h[r0:r0 + S // 2 + 1, c0:c0 + S // 2 + 1], 'float32')
    b = wide.bounds
    cir, rgb = photo.crop('cir', *b, n), photo.crop('rgb', *b, n)
    kinds = ground_kinds(wide, x0 - PAD, z0 - PAD, n, rgb, cir)
    w = W.wtree.query(wide, predicate='intersects')
    wet = rast([W.water[i] for i in w], x0 - PAD, z0 - PAD, n, 1.0) > 0
    kinds[wet] = WATER
    surf = kinds[PAD:-PAD, PAD:-PAD]
    hs = [W.houses[i] for i in W.htree.query(wide, predicate='intersects')]
    solid = [h['g'] for h in hs if not h.get('open')]
    walls = rast(solid, x0 - PAD, z0 - PAD, n, 1.0, all_touched=True) > 0
    shut = rast([h['g'] for h in hs], x0 - PAD, z0 - PAD, n, 1.0) > 0
    drive = rast([drive_shape(wide)], x0 - PAD, z0 - PAD, n, 1.0) > 0
    # (nothing grows out of a bridge)
    d = [W.decks[i][0] for i in W.dtree.query(wide, predicate='intersects')]
    over = rast(d, x0 - PAD, z0 - PAD, n, 1.0, all_touched=True) > 0
    T = trees(sx, sz, rng, ~(wet | walls | drive | over), shut | over, cv2.blur(cir[..., 0], (3, 3)))
    if KINDS is not None:
        T = KINDS.better(sx, sz, T)                      # (treekinds.py: no poles and awnings among them, and which tree each is)
    if len(T) > 9500:                                  # (a square of nothing but forest: its shortest left out, evenly)
        T = T[np.argsort(-T[:, 2] * rng.uniform(0.6, 1.0, len(T)))[:9500]]
    ty = U.Ground(W.h).at(T[:, :2]) if len(T) else np.zeros(0)
    sdq = walls_near(sx, sz, solid, T[:, :3], W.out)
    nd = len(sdq)
    rec = np.zeros(len(T), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('h', '<f4'), ('c', '<f4'), ('k', '<f4')])
    if len(T):
        rec['x'], rec['z'], rec['y'], rec['h'], rec['c'], rec['k'] = T[:, 0], T[:, 1], ty, np.clip(T[:, 2], 2, 38), np.clip(T[:, 3], 1.5, 16), T[:, 4]
    hq = np.clip(np.round((hm + 100.0) / Q), 0, 65535).astype('<u2')
    assert hq.shape == (321, 321) and surf.shape == (S, S) and sdq.shape == (nd, nd)
    head = struct.pack('<4s7I', b'KVS1', hq.shape[0], S, nd, 0, len(rec), 0, 0)
    blob = gzip.compress(head + hq.tobytes() + surf.tobytes() + sdq.tobytes() + rec.tobytes(), 6, mtime=0)
    open(f'{C.OUT}/sec/{sx}_{sz}.kvs', 'wb').write(blob)
    json.dump({'drive': outlines(x0, z0)}, open(f'{C.OUT}/bm/{sx}_{sz}.json', 'w'), separators=(',', ':'))
    if pic:
        a = photo.crop('rgb', x0, z0, x0 + S, z0 + S, 1024)
        Image.fromarray(grade(a)).save(f'{C.OUT}/ortho/{sx}_{sz}_0_0.jpg', quality=86)
    return len(blob), len(T), np.bincount(surf.ravel(), minlength=5), time.time() - t0


def standing(sx, sz):
    """What stops a car in a square, made again once roofs.py has said which houses of the register stand no longer (work/nothere.json)."""
    t0, f = time.time(), f'{C.OUT}/sec/{sx}_{sz}.kvs'
    d = gzip.open(f).read()
    hn, sn, nd, nv, nt = struct.unpack('<5I', d[4:24])
    o = 32 + hn * hn * 2 + sn * sn
    wide = C.box(sx, sz, PAD)
    hs = [W.houses[i] for i in W.htree.query(wide, predicate='intersects')]
    gone = sum(h['key'] in NOT_HERE for h in hs)
    if gone:
        T = np.frombuffer(d, '<f4', nt * 6, o + nd * nd + nv * 15).reshape(-1, 6)
        q = walls_near(sx, sz, [h['g'] for h in hs if not h.get('open') and h['key'] not in NOT_HERE], T[:, [0, 2, 3]], W.out)
        open(f, 'wb').write(gzip.compress(d[:o] + q.tobytes() + d[o + nd * nd:], 6, mtime=0))
    return os.path.getsize(f), gone, 0, time.time() - t0


NOT_HERE = set()
CURVE = None


def grade(a):
    """The photo is dark and cool (a June morning): brought to the tone the other cities' photos have."""
    global CURVE
    if CURVE is None:
        x = np.arange(256) / 255.0
        CURVE = [np.clip(255 * (np.clip((x - lo) / (hi - lo), 0, 1) ** g), 0, 255).astype('uint8') for lo, hi, g in ((0.03, 0.90, 0.80), (0.05, 0.92, 0.84), (0.09, 0.96, 0.90))]
    return np.stack([CURVE[k][a[..., k]] for k in range(3)], 2)


def streets(sx, sz):
    """The carriageways alone, made again in a square's bm/ (what the other tools have put in there stays)."""
    t, f = time.time(), f'{C.OUT}/bm/{sx}_{sz}.json'
    bm = {**json.load(open(f)), 'drive': outlines(C.G0 + sx * S, C.G0 + sz * S)}
    json.dump(bm, open(f + '.new', 'w'), separators=(',', ':'))
    os.replace(f + '.new', f)
    return os.path.getsize(f), 0, 0, time.time() - t


def _one(q):
    return q[:2], standing(*q[:2]) if q[2] == 'standing' else square(*q) if q[2] is not None else streets(*q[:2])


def main():
    global W, KINDS
    p = argparse.ArgumentParser()
    p.add_argument('--only')
    p.add_argument('--workers', type=int, default=3)
    p.add_argument('--no-photo', action='store_true')
    p.add_argument('--streets', action='store_true')               # (only the carriageways' outlines)
    p.add_argument('--standing', action='store_true')              # (only what stops a car, after roofs.py: the houses that are gone let it through)
    a = p.parse_args()
    sq = [tuple(int(v) for v in q.split('_')) for q in a.only.split(',')] if a.only else C.squares()
    for d in ('sec', 'ortho', 'bm'):
        os.makedirs(f'{C.OUT}/{d}', exist_ok=True)
    t = time.time()
    W = B.W = World()
    if a.standing:
        # (the track's own squares have their field from its own tool: tools/riga/bikernieki/ground.py)
        NOT_HERE.update(json.load(open(f'{U.WORK}/nothere.json')))
        sq = [q for q in sq if q not in ((12, -3), (12, -2), (13, -3), (13, -2), (13, -1))]
    elif not a.streets:
        KINDS = treekinds.Kinds()
    print('read in', round(time.time() - t), 's', flush=True)
    import multiprocessing as mp
    done = 0
    with mp.get_context('fork').Pool(min(a.workers, len(sq))) as pool:
        for q, r in pool.imap_unordered(_one, [(i, j, 'standing' if a.standing else None if a.streets else not a.no_photo) for i, j in sq]):
            done += 1
            if len(sq) < 40 or done % 40 == 0:
                print(q, '%.2f MB, %d trees, ground %s, %.1f s' % (r[0] / 1e6, *r[1:]), f'{done}/{len(sq)}', flush=True)


if __name__ == '__main__':
    main()
