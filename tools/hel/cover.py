#!/usr/bin/env python3
"""What the ground of Helsinki is made of beside its streets, from the city's register of public areas, as Tallinn's is from its
base map (tools/tln/cover.py has the file; src/world/tln/coverfile.js reads it, src/world/roadtex.js paints it).

    python3 tools/hel/cover.py [sx_sz ...]        (2 minutes; after bake.py, again after a new bake: it writes into bm/)

The surfaces the wheels feel are right from the bake, so a file has none to change. Its shapes: lawns and beds (`beside` in the
square's bm/, laid as lawn whatever the photo's colour), sand and play floors left to the photo, gravel paths and yards, paths of
paving stones along their own way, tarmac paths. Vantaa publishes no such register: its paths are the painted lines.
And bare ground, wherever neither a register nor a street says what is there: HSY's land cover (`paljas maa`) and what the 2023 photo
has as pale and grey (`bare`), harbour fields, building sites, trodden shores: gravel, for the eye and, where the map had grass, for
the wheels (the file's runs). Left as grass it lay there like snow.
"""
import gzip
import json
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
import rasterio.features
import shapely
from affine import Affine

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import street  # noqa: E402

OTHER, LOOSE, EARTH, STONES, HANDS, FLOOR = 0, 1, 2, 3, 4, 5
W = {}


def start():
    L = C.layer('ylre')
    W['L'] = L
    W['role'], W['surf'], W['laid'] = street.classes()
    decks = json.load(open(f'{C.OUT}/vectors.json'))['decks']
    W['off'] = np.array([shapely.LineString([p[:2] for p in d['pts']]).buffer(float(np.max(d['hw'])) + 1, cap_style='flat') for d in decks if len(d['pts']) > 1], object)
    W['tree'] = shapely.STRtree(W['off'])
    W['bare'] = C.layer('mp_paljas_maa')
    W['not'] = [C.layer(f'mp_{n}') for n in ('avokalliot', 'muu_vetta_lapaisematon_pinta', 'paallystetty_tie', 'vesi', 'merialue', 'pellot')]
    W['house'] = [C.layer(n) for n in ('rak_pks',)]


def polygons(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0.5]


def mask(shapes, x0, z0, touched=False):
    s = [q for q in shapes if not q.is_empty]
    if not s:
        return np.zeros((C.S, C.S), bool)
    return rasterio.features.rasterize(s, out_shape=(C.S, C.S), transform=Affine(1, 0, x0, 0, 1, z0), dtype='uint8', all_touched=touched) > 0


def bare(sx, sz, x0, z0, clip, g, role, laid):
    """Bare ground nobody has a word for, a mask of 1 m and its outlines."""
    f = f'{C.SRC}/orto/rgb_{sx}_{sz}.jpg'
    if not os.path.exists(f):
        return None, []
    px = cv2.blur(cv2.resize(cv2.imread(f), (C.S, C.S), interpolation=cv2.INTER_AREA), (5, 5)).astype(int)          # (b, g, r)
    lo, hi = px.min(2), px.max(2)
    pale = (hi > 158) & (hi - lo < 40) & (2 * px[..., 1] - px[..., 0] - px[..., 2] < 12)
    soft = np.isin(role, ['rough', 'field', 'meadow', 'wood']) & (laid < 0)                                           # (the register's own word is broad there: the photo decides)
    known = mask(g[~soft], x0, z0, True)
    for L in W['not']:
        known |= mask(L.g[L.at(clip)], x0, z0)
    for L in W['house']:
        known |= mask(L.g[L.at(clip)], x0, z0, True)
    m = (pale | mask(W['bare'].g[W['bare'].at(clip)], x0, z0)) & ~known
    m = cv2.morphologyEx(m.astype('uint8'), cv2.MORPH_OPEN, np.ones((3, 3), 'uint8'))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), 'uint8')) & ~known.astype('uint8') & 1
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
    m = (st[lab, cv2.CC_STAT_AREA] >= 40) & (m > 0)
    out = [shapely.geometry.shape(q) for q, v in rasterio.features.shapes(m.astype('uint8'), mask=m, transform=Affine(1, 0, x0, 0, 1, z0)) if v]
    if not out:
        return m, []
    u = shapely.union_all(out).buffer(1.2, 4).buffer(-1.7, 4).buffer(0.9, 4)                                          # (the steps of the metres rounded; a hand over its neighbours' edges)
    return m, polygons(shapely.simplify(shapely.intersection(u, clip), 0.45))


def ring(r, x0, z0):
    q = np.round((np.asarray(r.coords)[:-1] - (x0, z0)) * 10).astype(int)
    return q[np.r_[True, np.any(q[1:] != q[:-1], axis=1)]]


def square(k):
    sx, sz = k
    x0, z0 = C.G0 + sx * C.S, C.G0 + sz * C.S
    clip = C.box(sx, sz, 2.0)
    d = W['tree'].query(clip, predicate='intersects')
    if len(d):
        clip = clip.difference(shapely.union_all(W['off'][d]))
    i = W['L'].at(clip)
    g, role, laid = W['L'].g[i], W['role'][i], W['laid'][i]
    shapes, area = [], np.zeros(6)

    def add(kind, mask, way=False, rough=0.08):
        if not mask.any():
            return
        u = shapely.simplify(shapely.union_all(shapely.intersection(g[mask], clip)), rough)
        parts = polygons(u)
        if not parts:
            return
        area[kind] += u.area
        groups = [(0, parts)]
        if way:
            groups = []
            for p in parts:
                c = np.asarray(p.minimum_rotated_rectangle.exterior.coords)
                e = c[1:3] - c[:2]
                e = e[np.argmax(np.hypot(*e.T))]
                groups.append((round((np.arctan2(e[1], e[0]) / np.pi + 1) % 1 * 255), [p]))
        for w, ps in groups:
            rings = [ring(r, x0, z0) for p in ps for r in (p.exterior, *p.interiors)]
            rings = [r for r in rings if len(r) > 2]
            if rings:
                shapes.append((kind, w, rings))
    path = np.isin(role, ['path', 'play'])
    add(OTHER, np.isin(role, ['sand', 'rock']) | (role == 'play') & (laid < 0))
    add(FLOOR, path & (laid == street.TARMAC))
    add(LOOSE, (path | np.isin(role, ['lot', 'drive'])) & (laid == street.LOOSE))
    add(EARTH, role == 'trail')
    add(STONES, path & np.isin(laid, [street.SLABS, street.PAVERS, street.SETTS, street.STONE]), True)
    m, ps = bare(sx, sz, x0, z0, clip, g, role, laid)
    runs = []
    if ps:
        area[LOOSE] += sum(p.area for p in ps)
        rings = [r for r in (ring(r, x0, z0) for p in ps for r in (p.exterior, *p.interiors)) if len(r) > 2]
        shapes.insert(0, (LOOSE, 0, rings))
        sec = gzip.decompress(open(f'{C.OUT}/sec/{sx}_{sz}.kvs', 'rb').read())
        nh = struct.unpack_from('<I', sec, 4)[0]
        surf = np.frombuffer(sec, 'u1', C.S * C.S, 32 + nh * nh * 2)
        t = np.flatnonzero(np.diff(np.r_[0, (m.ravel() & (surf == street.GRASS)).astype(int), 0]))
        at = 0
        for a, e in zip(t[::2], t[1::2]):
            while a < e:
                while a - at > 65535:
                    runs.append((65535, 0, 0))
                    at += 65535
                n = min(255, e - a)
                runs.append((a - at, n, street.GRAVEL))
                a += n
                at = a
    f = f'{C.OUT}/bm/{sx}_{sz}.json'
    bm = json.load(open(f))
    green = np.isin(role, ['lawn', 'bed'])
    bm.pop('beside', None)
    if green.any():
        u = shapely.simplify(shapely.union_all(shapely.intersection(g[green], clip)), 0.12)
        q = [ring(r, x0, z0) for p in polygons(u) for r in (p.exterior, *p.interiors)]
        q = [r.ravel().tolist() for r in q if len(r) > 2]
        if q:
            bm['beside'] = q
    json.dump(bm, open(f, 'w'), separators=(',', ':'))
    b = [struct.pack('<I', len(runs)), b''.join(struct.pack('<HBB', *r) for r in runs), struct.pack('<H', len(shapes))]
    for kind, w, rings in shapes:
        b.append(struct.pack('<BBH', kind, w, len(rings)))
        for r in rings:
            b.append(struct.pack('<H', len(r)) + r.astype('<i2').tobytes())
    z = gzip.compress(b''.join(b), 9, mtime=0)
    open(f'{C.OUT}/cover/{sx}_{sz}.bin', 'wb').write(z)
    return len(z), area


def main():
    only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]]
    os.makedirs(f'{C.OUT}/cover', exist_ok=True)
    total, area = 0, np.zeros(6)
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 3)), initializer=start) as ex:
        for n, a in ex.map(square, only or C.squares(), chunksize=4):
            total += n
            area += a
    print(total // 1024, 'KB; hectares left to the photo, gravel, earth, stones, -, tarmac', (area / 1e4).round(1))


if __name__ == '__main__':
    main()
