"""Vantaa's carriageways and pavements, measured.

    python3 -I tools/hel/vantaa.py        (3 minutes; before roads.py)

Vantaa publishes the middle lines of its carriageways and of its paths, not their edges. The region's land cover (HSY,
10 cm air photos and the city's base map) has the paved street from verge to verge, its islands cut out. So a point of
that street belongs to the carriageway or to the path beside it by whichever line it is nearer to, a path being some 3 m
wide: what comes out is each carriageway's own outline with its islands, turning lanes and lay-bys, and the pavements
beside it. Written as two layers in HEL_SRC/cache: van_drive (shape), van_walk (shape, kind).
"""
import os
import pickle
import sys
from multiprocessing import Pool

import numpy as np
import rasterio.features
import shapely
from affine import Affine
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

R, PAD = 0.25, 12.0
HALF = 1.6                       # half a path beside a street (m)


def far(shapes, x0, z0, n):
    """How far each cell is from the nearest of some lines (m)."""
    if not len(shapes):
        return np.full((n, n), 99.0, 'float32')
    a = rasterio.features.rasterize([(g, 1) for g in shapes], out_shape=(n, n), transform=Affine(R, 0, x0, 0, R, z0), all_touched=True, dtype='uint8')
    return ndimage.distance_transform_edt(a == 0).astype('float32') * R if a.any() else np.full((n, n), 99.0, 'float32')


def smooth(m):
    return ndimage.gaussian_filter(m.astype('float32'), 1.6) > 0.5


def outline(m, x0, z0, keep, least):
    out = []
    for g, v in rasterio.features.shapes(m.astype('uint8'), mask=m, transform=Affine(R, 0, x0, 0, R, z0)):
        p = shapely.simplify(shapely.geometry.shape(g), 0.18)
        p = shapely.intersection(shapely.make_valid(p), keep)
        if p.area > least:
            out.append(p)
    return out


def one(k):
    sx, sz = k
    b = C.box(sx, sz, PAD)
    n = int((C.S + 2 * PAD) / R)
    x0, z0 = C.G0 + sx * C.S - PAD, C.G0 + sz * C.S - PAD
    K, L, T = C.layer('van_keski'), C.layer('van_kevyt'), C.layer('mp_paallystetty_tie')
    i = K.at(b)
    i = np.array([j for j in i if K.p['taso'][j] in ('maanpinta', 'silta', 'rakenteen päällä') and K.p['paallyste'][j] != 'hiekka' and K.p['luokka'][j] not in ('pysäköintialue', 'tonttikatu', 'huoltotie')], int)
    if not len(i):
        return k, [], []
    j = np.array([q for q in L.at(b) if L.p['taso'][q] == 'maanpinta' and L.p['luokka'][q] in ('yhdistetty pyörätie ja jalkakäytävä', 'jalkakäytävä', 'puistokäytävä')], int)
    t = T.at(b)
    if not len(t):
        return k, [], []
    road = rasterio.features.rasterize([(g, 1) for g in T.g[t]], out_shape=(n, n), transform=Affine(R, 0, x0, 0, R, z0), dtype='uint8') > 0
    dk, dl = far(K.g[i], x0, z0, n), far(L.g[j], x0, z0, n)
    drive = road & (dk < 12) & ((dl > HALF) | (dk < 2.3))
    # (what lies past a path from the carriageway is the path's: only what hangs together with a middle line stays)
    lab, _ = ndimage.label(drive)
    on = np.unique(lab[(dk < 0.6) & drive])
    drive = smooth(np.isin(lab, on[on > 0]))
    lab, m = ndimage.label(drive)
    if m:
        ar = ndimage.sum_labels(np.ones_like(lab), lab, np.arange(1, m + 1))
        drive = np.isin(lab, np.flatnonzero(ar * R * R > 25) + 1)
    # (holes under 2 m2 are lamp posts and noise)
    hole, m = ndimage.label(~drive)
    if m:
        ar = ndimage.sum_labels(np.ones_like(hole), hole, np.arange(1, m + 1))
        drive |= np.isin(hole, np.flatnonzero(ar * R * R < 2) + 1)
    walk = smooth(road & ~drive & (dl < 3.2))
    keep = C.box(sx, sz, 0)
    return k, outline(drive, x0, z0, keep, 4), outline(walk, x0, z0, keep, 4)


def main():
    hull = shapely.STRtree(C.layer('van_keski').g)
    todo = [k for k in C.squares() if len(hull.query(C.box(*k, 0), predicate='intersects'))]
    drive, walk = [], []
    for n in ('van_kevyt', 'mp_paallystetty_tie'):
        C.layer(n)
    with Pool(4) as p:
        for q, (k, a, b) in enumerate(p.imap_unordered(one, todo, 4), 1):
            drive += a; walk += b
            if q % 100 == 0:
                print(q, 'of', len(todo), len(drive), len(walk), flush=True)
    for n, v in (('van_drive', drive), ('van_walk', walk)):
        g = np.array(v, object)
        with open(f'{C.SRC}/cache/{n}.pkl', 'wb') as f:
            pickle.dump((shapely.to_wkb(g), {}), f, 5)
        print(n, len(g), round(float(shapely.area(g).sum()) / 1e4), 'ha')


if __name__ == '__main__':
    main()
