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


def spots():
    """A point in every half metre of the map that a hand-made piece stands over."""
    out = []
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
