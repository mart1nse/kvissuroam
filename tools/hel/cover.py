#!/usr/bin/env python3
"""What the ground of Helsinki is made of beside its streets, from the city's register of public areas, as Tallinn's is from its
base map (tools/tln/cover.py has the file; src/world/tln/coverfile.js reads it, src/world/roadtex.js paints it).

    python3 tools/hel/cover.py [sx_sz ...]        (2 minutes; after bake.py, again after a new bake: it writes into bm/)

The surfaces the wheels feel are right from the bake, so a file has none to change. Its shapes: lawns and beds (`beside` in the
square's bm/, laid as lawn whatever the photo's colour), sand and play floors left to the photo, gravel paths and yards, paths of
paving stones along their own way, tarmac paths. Vantaa publishes no such register: its paths are the painted lines.
"""
import gzip
import json
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely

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


def polygons(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0.5]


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
    b = [struct.pack('<IH', 0, len(shapes))]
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
