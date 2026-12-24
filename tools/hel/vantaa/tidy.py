"""The city's bake made ready for the kart track (tools/hel/vantaa/README.md): run first after every new bake of the squares.

Inside the track's site (`site` in src/world/hel/vantaaground.json) the hall, the tower, the huts and the containers are Blender's and
stand where the 2026 air photo has them (vantaathings.json), so the city map's own blocks there go out of the squares, walls, roofs and
the outline a car stops at. Prints what went. The roads and their paint are the city map's (vectors.json): the one road that comes in,
from Katriinantie, stays.

  python3 tools/hel/vantaa/tidy.py [check]
"""
import glob
import gzip
import json
import struct
import sys

import cv2
import numpy as np
from scipy import ndimage

from common import ROOT

HN, SN, SDFN, S, G0 = 321, 640, 1281, 640, -800
CHECK = 'check' in sys.argv[1:]
SITE = np.float32(json.load(open(f'{ROOT}/src/world/hel/vantaaground.json'))['site'])


def main():
    lo, hi = SITE.min(0), SITE.max(0)
    for f in sorted(glob.glob(f'{ROOT}/public/data/hel/sec/*.kvs')):
        sx, sz = map(int, f.rsplit('/', 1)[1][:-4].split('_'))
        x0, z0 = G0 + S * sx, G0 + S * sz
        if x0 > hi[0] or x0 + S < lo[0] or z0 > hi[1] or z0 + S < lo[1]:
            continue
        r = gzip.open(f).read()
        nv, nt = struct.unpack_from('<2I', r, 16)
        o = 32 + HN * HN * 2 + SN * SN + SDFN * SDFN
        parts = [np.frombuffer(r, t, nv * n, o + k * nv).reshape(nv, n) for t, n, k in (('<i2', 3, 0), ('i1', 3, 6), ('u1', 3, 9), ('u1', 1, 12), ('<i2', 1, 13))]
        xz = np.stack([x0 + parts[0][:, 0] * 0.05, z0 + parts[0][:, 2] * 0.05], 1).reshape(-1, 3, 2)
        mid = xz.mean(1).astype(np.float32)
        inside = np.array([cv2.pointPolygonTest(SITE, (float(x), float(z)), False) >= 0 for x, z in mid]) if len(mid) else np.zeros(0, bool)
        print(f'{sx}_{sz}: {int(inside.sum())} of {len(mid)} wall and roof triangles stand on the site' + (f', x {mid[inside, 0].min():.0f} to {mid[inside, 0].max():.0f}, z {mid[inside, 1].min():.0f} to {mid[inside, 1].max():.0f}' if inside.any() else ''))
        if CHECK or not inside.any():
            continue
        keep = np.repeat(~inside, 3)
        px = 2 / 1
        left = np.zeros((SDFN, SDFN), np.uint8)
        for t in xz[~inside]:
            cv2.fillPoly(left, [np.round((t - [x0, z0]) * px * 16).astype(np.int32)], 1, shift=4)
        far = ndimage.distance_transform_edt(left == 0) / px if left.any() else np.full(left.shape, 99.0)
        ours = np.zeros((SDFN, SDFN), np.uint8)
        cv2.fillPoly(ours, [np.round((SITE - [x0, z0]) * px * 16).astype(np.int32)], 1, shift=4)
        sd = np.frombuffer(r, 'u1', SDFN * SDFN, o - SDFN * SDFN).reshape(SDFN, SDFN).copy()
        sd[(ours > 0) & (far > 13)] = 255
        body = bytearray(r[:o])
        struct.pack_into('<I', body, 16, int(keep.sum()))
        body[o - SDFN * SDFN:o] = sd.tobytes()
        body += b''.join(p[keep].tobytes() for p in parts) + r[o + nv * 15:]
        with open(f, 'wb') as fh:
            fh.write(gzip.compress(bytes(body), 9, mtime=0))


if __name__ == '__main__':
    main()
