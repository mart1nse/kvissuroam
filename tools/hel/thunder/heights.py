"""The ground under and beside the Thunder course as one small file (tools/hel/thunder/README.md, step 5).

The course is built whole as the car comes near its start, when the map squares of its far side are not in the page yet (660 m of haze and less
are loaded, the lap is 1 km across). Its walls stood on the course's middle height there, up to 0.3 m off the ground at the edges, and the escape road's
paint past 20 m from the course on no height at all. This writes the map's own heights, node for node, in a band along the course:
public/data/hel/bake/thunder-ground.bin, gzipped: eight float32 (x, z of the first node, nodes across, nodes down, metres between them, the height's step, its
offset, 0), then a uint16 a node in the squares' own steps, 0 where the band does not reach. src/world/hel/thunder.js reads it while it builds and lets it go.
Run after anything that writes these squares (ground.py does it at its end).

  python3 tools/hel/thunder/heights.py
"""
import gzip
import json
import os

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
HEL = f'{ROOT}/public/data/hel'
REACH = 26.0                            # m to each side of the course's middle: the furthest thing set down by the course's stations
ESCAPE = [(1477.5, 7827.0), (1479.6, 7822.6), (1500.5, 7789.0)]        # (the old road that goes on straight at the hairpin: thunderplan.js, ESCAPE)


def write():
    meta = json.load(open(f'{HEL}/meta.json'))
    S, G0, RES, HN = meta['sector']['size'], meta['sector']['grid0'], meta['height']['res'], meta['height']['n']
    P = np.array(json.load(open(f'{ROOT}/src/race/thunder.json'))['pts'], float)
    way = [np.linspace(a, b, 40) for a, b in zip(ESCAPE, ESCAPE[1:])]
    spots = np.r_[np.c_[P, np.full(len(P), REACH)], np.c_[np.concatenate(way), np.full(80, 10.0)]]
    lo, hi = np.floor((spots[:, :2].min(0) - REACH - G0) / RES).astype(int), np.ceil((spots[:, :2].max(0) + REACH - G0) / RES).astype(int)
    nx, nz = hi - lo + 1
    band = np.zeros((nz, nx), bool)
    for x, z, r in spots:
        c, d, k = (x - G0) / RES - lo[0], (z - G0) / RES - lo[1], r / RES
        a0, a1, b0, b1 = max(int(c - k), 0), min(int(c + k) + 2, nx), max(int(d - k), 0), min(int(d + k) + 2, nz)
        gx, gz = np.meshgrid(np.arange(a0, a1), np.arange(b0, b1))
        band[b0:b1, a0:a1] |= (gx - c) ** 2 + (gz - d) ** 2 <= k * k
    H = np.zeros((nz, nx), '<u2')
    for sz in range(lo[1] // (HN - 1), hi[1] // (HN - 1) + 1):
        for sx in range(lo[0] // (HN - 1), hi[0] // (HN - 1) + 1):
            f = f'{HEL}/sec/{sx}_{sz}.kvs'
            if not os.path.exists(f):
                continue
            q = np.frombuffer(gzip.open(f).read(), '<u2', HN * HN, 32).reshape(HN, HN)
            c, d = sx * (HN - 1) - lo[0], sz * (HN - 1) - lo[1]
            x0, x1, z0, z1 = max(c, 0), min(c + HN, nx), max(d, 0), min(d + HN, nz)
            H[z0:z1, x0:x1] = q[z0 - d:z1 - d, x0 - c:x1 - c]
    if (H[band] == 0).any():
        raise SystemExit('a map square beside the course is missing')
    H[~band] = 0
    head = np.array([lo[0] * RES + G0, lo[1] * RES + G0, nx, nz, RES, meta['height']['scale'], meta['height']['offset'], 0], '<f4')
    out = gzip.compress(head.tobytes() + H.tobytes(), 9, mtime=0)
    with open(f'{HEL}/bake/thunder-ground.bin', 'wb') as f:
        f.write(out)
    print(f'thunder-ground.bin: {int(band.sum())} heights of {nx} by {nz}, {len(out) / 1000:.0f} KB')


if __name__ == '__main__':
    write()
