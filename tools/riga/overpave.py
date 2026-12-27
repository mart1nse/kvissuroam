"""The stone of Riga's hand-made squares laid over the city's own pavements where those stand up: python3 tools/riga/overpave.py (some seconds; after every bake of a square in
tools/riga/blender and every run of pave.py or repave.py; running it again changes nothing).

A square's stone is laid 3 to 5 cm over the map's ground (`drape`), and the city's pavements lie under it, 1.4 cm over that ground in the street and 12 cm where a kerb lifts them: there they
came up through the stone, 880 m2 of it at Doma laukums, Ratslaukums and the market (27 Dec 2026, Martin: "In Riga city dampness layer disappears at some points"). Every point of the
stone that lies lower than the pavement round it within `REACH` is lifted over it, in the baked file itself."""
import glob
import gzip
import json
import os
import struct
import sys

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'blender'))
from citypave import LIFT, Pave                                     # noqa: E402

DATA = os.path.join(HERE, '../../public/data/riga')
PLACES = os.path.join(HERE, '../../src/world/riga/remaster.json')
UNDER = {'setts', 'cobbles', 'flags', 'slabs', 'pavers', 'tarmac', 'grit'}   # (UNDERFOOT in src/world/tln/bake.js)
LAID = {'ziedi', 'kalnciema'}                                      # (their recipes ask citypave.py how high the pavement is)
G0, S, OVER, REACH = -800, 640, 0.025, 1.4
ROUND = [(0, 0)] + [(REACH * k * np.cos(a), REACH * k * np.sin(a)) for k in (0.5, 1) for a in np.arange(8) * np.pi / 4]
_sq = {}


def heights(sx, sz):
    if (sx, sz) not in _sq:
        try:
            b = open(f'{DATA}/sec/{sx}_{sz}.kvs', 'rb').read()
            b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
            n = 321 if len(b) > 32 + 321 * 321 * 2 + 640 * 640 + 1281 * 1281 else 161
            _sq[sx, sz] = np.frombuffer(b, np.uint16, n * n, 32).reshape(n, n) * 0.01 - 100
        except FileNotFoundError:
            _sq[sx, sz] = None
    return _sq[sx, sz]


def ground(x, z):
    """The map's own ground, without kerbs."""
    H = heights(int((x - G0) // S), int((z - G0) // S))
    if H is None:
        return None
    n = H.shape[0] - 1
    u, v = ((x - G0) % S) * n / S, ((z - G0) % S) * n / S
    i, j = min(n - 1, int(u)), min(n - 1, int(v))
    f, g = u - i, v - j
    return (H[j, i] * (1 - f) + H[j, i + 1] * f) * (1 - g) + (H[j + 1, i] * (1 - f) + H[j + 1, i + 1] * f) * g


def lift(b, at):
    """One place's file (unpacked) with its stone lifted; how many points moved, by how much at most."""
    b, n0 = bytearray(b), struct.unpack_from('<I', b)[0]
    moved, most = 0, 0.0
    for q in json.loads(bytes(b[4:4 + n0])):
        if q['part'] not in UNDER:
            continue
        o, n, t = 4 + n0 + q['off'], q['n'], q['t']
        P = np.frombuffer(b, np.int16, n * 3, o).reshape(-1, 3).copy()
        X = P / 200 + np.array(at)
        i = o + ((n * 6 + 3) & ~3) + n * 12 + (n * 4 if q.get('lm') else 0)
        T = X[np.frombuffer(b, np.uint16 if n < 65536 else np.uint32, t * 3, i).reshape(-1, 3)]
        low = [ground(x, z) for x, z in X[:, [0, 2]]]
        low = np.array([np.nan if v is None else v for v in low])
        over = X[:, 1] - low
        near = (over > -0.02) & (over < 0.2)                         # (steps, a deck's top and what stands on a kerb of its own stay)
        if not near.any():
            continue
        flat = shapely.unary_union([shapely.Polygon(e[:, [0, 2]]).buffer(0.01) for e in T])
        shapely.prepare(flat)
        x0, z0, x1, z1 = flat.bounds
        up = Pave((x0 - 5, z0 - 5, x1 + 5, z1 + 5)).up
        for k in np.where(near)[0]:
            x, z = X[k, 0], X[k, 2]
            u = max((up(x + a, z + c) for a, c in ROUND if (a, c) == (0, 0) or flat.contains(shapely.Point(x + a, z + c))), default=0.0)
            if u <= LIFT + 0.004:
                continue
            y = round((low[k] + u + OVER - at[1]) * 200)
            if y - P[k, 1] > (OVER - 0.005) * 200:                   # (what lies over it already stays as it was laid)
                moved, most = moved + 1, max(most, (y - int(P[k, 1])) / 200)
                P[k, 1] = y
        b[o:o + n * 6] = P.astype('<i2').tobytes()
    return bytes(b), moved, most


if __name__ == '__main__':
    places = json.load(open(PLACES))
    for f in sorted(glob.glob(f'{DATA}/bake/*.bin')):
        name = os.path.basename(f)[:-4]
        if name not in places or name in LAID or (sys.argv[1:] and name not in sys.argv[1:]):
            continue
        raw = open(f, 'rb').read()
        was = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw
        got, moved, most = lift(was, places[name]['at'])
        if moved:
            open(f, 'wb').write(gzip.compress(got, 9, mtime=0) if raw[:2] == b'\x1f\x8b' else got)
            print(f'{name}: {moved} points of its stone lifted, {most * 100:.0f} cm at most')
