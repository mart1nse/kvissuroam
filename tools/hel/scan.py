#!/usr/bin/env python3
"""The laser scan's returns over every house's own ground (the National Land Survey's 2008 flight, half a point a square metre,
https://mirrors.nic.funet.fi/index/geodata/mml/laserkeilaus/2008_latest/): what its roof's shape is read from (roofs.py).

    python3 -I tools/hel/scan.py [workers]        (a minute or two; after houses0.py; HEL_SRC/laz/*.laz -> HEL_SRC/work/scan.npz)

`at` [a house's first return, ..., the end], `x`, `z` (game metres), `y` (height, N2000), in the order of houses.pkl.
"""
import glob
import os
import pickle
import sys
from multiprocessing import get_context

import laspy
import numpy as np
import shapely
from rasterio.features import rasterize
from rasterio.transform import Affine

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground  # noqa: E402

R = 0.5
HOUSES = TREE = GROUND = None


def sheet(f):
    with laspy.open(f) as q:
        h = q.header
        x0, x1 = h.mins[0] - C.E0, h.maxs[0] - C.E0
        z0, z1 = C.N0 - h.maxs[1], C.N0 - h.mins[1]
        near = np.sort(TREE.query(shapely.box(x0, z0, x1, z1)))
        if not len(near):
            return None
        w, d = int((x1 - x0) / R) + 2, int((z1 - z0) / R) + 2
        idx = rasterize(((HOUSES[i], int(i) + 1) for i in near), (d, w), transform=Affine(R, 0, x0, 0, R, z0), dtype='int32')
        out, off = [], []
        for p in q.chunk_iterator(4_000_000):
            x, z, y = np.asarray(p.x) - C.E0, C.N0 - np.asarray(p.y), np.asarray(p.z)
            c = np.asarray(p.classification)
            if len(off) < 3:                       # (the ground's own returns against the map's ground: is it one height system?)
                g = np.flatnonzero(c == 2)[::400]
                off.append(y[g] - GROUND.at(np.stack([x[g], z[g]], 1)))
            last = np.asarray(p.return_number) == np.asarray(p.number_of_returns)
            i, j = ((z - z0) / R).astype(int), ((x - x0) / R).astype(int)
            k = np.where((i >= 0) & (i < d) & (j >= 0) & (j < w), idx[i.clip(0, d - 1), j.clip(0, w - 1)], 0)
            m = (k > 0) & last & (c != 7)
            out.append((k[m] - 1, x[m].astype('f4'), z[m].astype('f4'), y[m].astype('f4')))
    return [np.concatenate(v) for v in zip(*out)], float(np.median(np.concatenate(off)))


def main():
    global HOUSES, TREE, GROUND
    HOUSES = np.array([h['g'] for h in pickle.load(open(f'{ground.WORK}/houses.pkl', 'rb'))])
    TREE = shapely.STRtree(HOUSES)
    GROUND = ground.Ground(np.load(f'{ground.WORK}/ground.npy', mmap_mode='r'))
    files = sorted(glob.glob(os.path.join(C.SRC, 'laz', '*.laz')), key=lambda f: -os.path.getsize(f))
    with get_context('fork').Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as pool:
        got = [r for r in pool.imap_unordered(sheet, files) if r]
    print('the scan over the map\'s ground, by sheet:', np.percentile([o for _, o in got], [0, 50, 100]).round(2), 'm')
    k, x, z, y = (np.concatenate([g[i] for g, _ in got]) for i in range(4))
    o = np.argsort(k, kind='stable')
    at = np.searchsorted(k[o], np.arange(len(HOUSES) + 1))
    np.savez(f'{ground.WORK}/scan.npz', at=at.astype('int32'), x=x[o], z=z[o], y=y[o])
    n = np.diff(at)
    print(len(HOUSES), 'houses,', len(k), 'returns;', int((n > 5).sum()), 'houses with more than 5')


if __name__ == '__main__':
    main()
