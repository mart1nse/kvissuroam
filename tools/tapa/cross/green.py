"""What grows round Tapa's autocross track (tools/tapa/cross/README.md), after ground.py:

    python3 tools/tapa/cross/green.py [preview.png]

 - public/data/tln/green/21_6.bin and 22_6.bin (the land's kinds, a byte in 4 m: src/world/tln/greenfile.js): PIT, the old sand pit's
   rough grass with its yellow flowers and young willows, on all the open ground within 75 m of the course; WOOD where the map's
   trees stand close; BANK round the pond. What a file already has past that stays (its fences too). The game plants them near the car
   (src/world/prn/greens.js), on grass alone: never on the clay or the bare sand;
 - public/data/tln/tapa-grass.jpg: the ground's own colour under the tall grass's blades (src/world/rpl/tallgrass.js), a dot a metre,
   the clay and the sand filled in from the grass beside them.
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ground import G0, HN, POND as WATER, S, SDFN, SN, SX, SZ, TLN, ROOT, inside  # noqa: E402

PIT, WOOD, BANK = 15, 7, 9                      # (greens.js)
C, W = 4, 160
YARD = (13586, 3446, 13668, 3514)               # (the paddock: cut and driven on)
POND = (13498.5, 3288.5, 8.5)
X0, Z0, NX, NZ = 13100, 3230, 512, 460          # (tapa-grass.jpg's frame: GRASS_PIC in src/world/tln/tapacross.js)


def main():
    d = json.load(open(f'{ROOT}/src/race/tapacross.json'))
    P = np.array(d['pts'], float)
    line = cKDTree(P)
    pic, bare = np.zeros((NZ, NX, 3), np.float32), np.zeros((NZ, NX), bool)
    listed = json.load(open(f'{TLN}/green/list.json'))
    for sx in SX:
        key, x0, z0 = f'{sx}_{SZ}', G0 + sx * S, G0 + SZ * S
        raw = gzip.open(f'{TLN}/sec/{key}.kvs').read()
        nv, nt = struct.unpack_from('<2I', raw, 16)
        sur = np.frombuffer(raw, 'u1', SN * SN, 32 + HN * HN * 2).reshape(SN, SN)
        tr = np.frombuffer(raw, '<f4', nt * 6, 32 + HN * HN * 2 + SN * SN + SDFN * SDFN + nv * 15).reshape(-1, 6)
        x, z = np.meshgrid(x0 + (np.arange(W) + 0.5) * C, z0 + (np.arange(W) + 0.5) * C)
        xz = np.stack([x.ravel(), z.ravel()], 1)
        dist = line.query(xz)[0].reshape(W, W)
        ring = inside(x, z, ring=[list(p) for p in P])
        near = ring | (dist < 75)
        yard = (x > YARD[0]) & (x < YARD[2]) & (z > YARD[1]) & (z < YARD[3])
        stems = np.zeros((W, W), np.float32)
        a, b = ((tr[:, 0] - x0) / C).astype(int).clip(0, W - 1), ((tr[:, 2] - z0) / C).astype(int).clip(0, W - 1)
        np.add.at(stems, (b, a), 1)
        wood = ndimage.uniform_filter(stems, 5, mode='constant') * 25 >= 6
        kind = np.where(wood, WOOD, PIT)
        kind[np.hypot(x - POND[0], z - POND[1]) < POND[2] + 3.5] = BANK
        cx, cz = np.mean(WATER, 0)
        kind[inside(x, z, ring=[[cx + (a - cx) * 1.3, cz + (b - cz) * 1.4] for a, b in WATER])] = 0       # (nothing stands out in the water)
        at = f'{TLN}/green/{key}.bin'
        if os.path.exists(at):
            old = gzip.open(at).read()
            head, v, rest = old[:8], np.frombuffer(old, 'u1', W * W, 8).reshape(W, W).copy(), old[8 + W * W:]
        else:
            head, v, rest = struct.pack('<4H', 0, 0, 0, 1), np.zeros((W, W), 'u1'), b''
        v[near] = kind[near]
        v[yard] = 0                             # (cleared, not only left out: weeds grew up through the slab and the trucks)
        with open(at, 'wb') as f:
            f.write(gzip.compress(head + v.tobytes() + rest, 9, mtime=0))
        if key not in listed['files']:
            listed['files'].append(key)
        print(key, {int(k): int(n) for k, n in zip(*np.unique(v, return_counts=True))}, os.path.getsize(at), 'bytes')
        for tz in range(4):
            for tx in range(4):
                im = Image.open(f'{TLN}/ortho/{key}_{tx}_{tz}.jpg').convert('RGB').resize((160, 160), Image.BOX)
                put(pic, np.asarray(im, np.float32), x0 + tx * 160, z0 + tz * 160)
        put(bare, sur == 2, x0, z0)
    json.dump(listed, open(f'{TLN}/green/list.json', 'w'), separators=(',', ':'))
    grow = ndimage.binary_dilation(bare, iterations=2) | (pic[..., 1] < pic[..., 0] * 0.98)
    i = ndimage.distance_transform_edt(grow, return_distances=False, return_indices=True)
    pic = np.stack([ndimage.gaussian_filter(pic[..., k][i[0], i[1]], 1.0) for k in range(3)], -1)
    im = Image.fromarray(np.clip(pic, 0, 255).astype('uint8'))
    if len(sys.argv) > 1:
        im.save(sys.argv[1])
    im.save(f'{TLN}/tapa-grass.jpg', quality=82)
    print('tapa-grass.jpg', os.path.getsize(f'{TLN}/tapa-grass.jpg'), 'bytes,', round(float(grow.mean()) * 100), '% filled in')


def put(dst, src, x, z):
    a, b, h, w = x - X0, z - Z0, *src.shape[:2]
    c0, c1, r0, r1 = max(0, a), min(NX, a + w), max(0, b), min(NZ, b + h)
    if c1 > c0 and r1 > r0:
        dst[r0:r1, c0:c1] = src[r0 - b:r1 - b, c0 - a:c1 - a]


if __name__ == '__main__':
    main()
