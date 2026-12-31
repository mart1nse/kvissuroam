"""Where Tartu's hand-made places stand (24 Dec 2026, for the gardens' fences and plants of the whole map): `near(xz, r)`, whether a point is
within r m of anything a place built itself, and `laps(xz, r)`, within r m of a timed lap, the drag strip or the ERM jump's landing.

A place's own fences, walls, sheds, steps and paths are its pieces as Blender's forge made them (public/data/tartu/bake/forge, one a place;
src/world/forge.js reads them the same way), so what the laser flight sees there is left to the place: tools/prn/yards.py lays no second
fence beside one built after a photograph, tools/prn/greens_zones.py lets nothing grow through its paving."""
import glob
import json
import os
import struct

import numpy as np
from scipy.spatial import cKDTree

import frame

FORGE = os.path.join(frame.DATA, 'tartu', 'bake', 'forge')


def corners(f):
    """A forged piece's corners (n, 3) and triangles."""
    b = open(f, 'rb').read()
    n = struct.unpack('<I', b[:4])[0]
    head = json.loads(b[4:4 + n])
    m, v0 = head['corners'], 4 + n
    w = np.frombuffer(b, np.dtype([('p', '<u2', 3), ('o', 'u1', 6)]), m, v0)['p'].astype(float)
    i = 0
    for x, y, z, step, count in head['squares']:
        w[i:i + count] = w[i:i + count] * step + (x, y, z)
        i += count
    at = v0 + ((m * 12 + 3) & ~3)
    return w, np.frombuffer(b, '<u4' if head['wide'] else '<u2', head['indices'], at).reshape(-1, 3).astype(int)


# What stands in the gardens round the runners in Äksi, x z radius (m): landmark files now (tools/heroes/blender/aksi), no forged pieces.
GARDENS = ((-3024, -5936, 9), (-3036.5, -5940.5, 6), (-3003, -5920, 5), (-3052.5, -5950.5, 3), (-3014, -5959, 9), (-3024, -5951, 10),       # (the Terminal in Kärkna: the flight saw its building site's netting)
           (-1747.2, -13256.8, 3.4), (-1749.7, -13264.6, 2.7), (-1729.5, -13214.3, 8), (-1749, -13240.7, 2.2), (-1722.4, -13216.6, 2.6), (-1815.7, -13306, 2.4),
           (-1727.2, -13244.8, 2.5), (-1824.1, -13301.5, 2.6), (-1759.6, -13252.4, 4), (-1744.3, -13240.3, 1.2), (-1727.4, -13219.5, 0.9), (-1824.7, -13240.6, 3))

# Whole grounds that are a place's own, outlines of x, z (m): Tamme staadion with its side pitches, courts and service house (tools/tartu/blender/tamme*.py).
GROUNDS = ([(961.1, 4192.1), (1035.2, 4281.3), (1021.5, 4295.3), (1069.4, 4353), (1107.1, 4406.2), (1107.4, 4441), (1101, 4448.9), (1127.6, 4503.6), (1033.4, 4549.9), (1011.7, 4554.3), (995.5, 4557.4), (965.6, 4500.3), (957.1, 4499.6), (853.6, 4374.9), (837.3, 4336.5), (816.8, 4311.9)],)


def within(q, ring):
    """Which of the points lie inside an outline."""
    x, z, inside = q[:, 0], q[:, 1], np.zeros(len(q), bool)
    for (x0, z0), (x1, z1) in zip(ring, ring[1:] + ring[:1]):
        if z0 != z1: inside ^= ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / (z1 - z0) + x0)
    return inside


def filled(ring):
    """The numbers of the half metre squares inside an outline."""
    r = np.array(ring) * 2; (a, b), (c, d) = np.floor(r.min(0)).astype(int), np.ceil(r.max(0)).astype(int); g = np.stack(np.meshgrid(np.arange(a, c), np.arange(b, d)), -1).reshape(-1, 2)
    return g[within((g + 0.5) / 2, ring)].astype(np.int32)


def spots():
    """A point in every half metre of the map that a hand-made piece stands over."""
    out = [*map(filled, GROUNDS), np.array([(int(np.floor((x + a / 2) * 2)), int(np.floor((z + b / 2) * 2))) for x, z, r in GARDENS for a in range(-16, 17) for b in range(-16, 17)
                     if (a * a + b * b) / 4 <= r * r], np.int32)]
    for f in sorted(glob.glob(os.path.join(FORGE, '*.bin'))):
        P, T = corners(f)
        a, b, c = (P[T[:, k]][:, [0, 2]] for k in range(3))
        far = np.maximum(np.hypot(*(b - a).T), np.maximum(np.hypot(*(c - a).T), np.hypot(*(c - b).T)))
        e = np.maximum(1, np.ceil(far / 0.6)).astype(int)
        for k in np.unique(e):                                    # (points over each triangle, 0.6 m apart)
            s = np.array([(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)])
            m = e == k
            q = a[m][:, None] + (b - a)[m][:, None] * s[None, :, :1] + (c - a)[m][:, None] * s[None, :, 1:]
            out.append(np.unique(np.floor(q.reshape(-1, 2) * 2).astype(np.int32), axis=0))
    return (np.unique(np.concatenate(out), axis=0) + 0.5) / 2


_tree = {}


def _of(name, make):
    if name not in _tree:
        _tree[name] = cKDTree(make())
    return _tree[name]


def near(q, r):
    return np.isfinite(_of('hand', spots).query(q, distance_upper_bound=r)[0])


def laps(q, r):
    return np.isfinite(_of('laps', frame.lap).query(q, distance_upper_bound=r)[0])
