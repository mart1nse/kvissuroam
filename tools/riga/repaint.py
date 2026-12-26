"""Colours of the houses changed without building them anew (public/data/riga/town/houses/looks.bin; houses.py wants the city's sources, this the lists alone):
the lines of looks.txt named here, and the wooden houses whose photograph was taken in the shade of their trees (looks.py `boards`).

    python3 tools/riga/repaint.py          (a second run changes nothing; houses.py, run again, goes by the same lines and the same rule)
"""
import gzip
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, '..', '..', 'public', 'data', 'riga', 'town', 'houses')
S, G0, TIMBER = 640, -800, (1, 3)
LINES = ('-2_2',)                                         # the squares whose lines have changed since the houses were built
rgb = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]
trim = lambda wall: [min(255, int(v + (236 - v) * 0.72)) for v in wall]      # (houses.py's own)


def read(name):
    return gzip.open(os.path.join(DIR, name)).read()


def lines():
    key, out = None, []
    for ln in open(os.path.join(HERE, 'looks.txt')):
        ln = ln.split('#')[0].strip()
        if ln[:1] == '[':
            key = ln[1:-1]
        elif ln and key in LINES:
            f = ln.split()
            out.append((key, float(f[0]), float(f[1]), f[4], dict(q.split('=', 1) for q in f[5:])))
    return out


b = bytearray(read('looks.bin'))
n = struct.unpack_from('<I', b, 4)[0]
first = {(x, z): f for x, z, f in struct.iter_unpack('<2iI', bytes(b[8:8 + n * 12]))}
at = 8 + n * 12
rows = np.frombuffer(b, 'u1', struct.unpack_from('<I', b, at)[0] * 32, at + 4).reshape(-1, 32)
was = rows.copy()

for i in np.flatnonzero(np.isin(rows[:, 3], TIMBER)):
    r = rows[i]
    v = looks.boards([int(q) for q in r[:3]], rgb(looks.PAL['wood'][int(r[19]) * len(looks.PAL['wood']) // 256]))
    if v:
        r[:3], r[4:7] = v, trim(v)
print(int((rows != was).any(1).sum()), 'of', int(np.isin(rows[:, 3], TIMBER).sum()), 'wooden houses out of the shade')

for key, x, z, wall, o in lines():
    q = tuple(int(v) for v in key.split('_'))
    h = read(key + '.bin')
    c = struct.unpack_from('<2I', h, 4)[1]
    row = np.frombuffer(h, '<i4', c * 3, 28).reshape(-1, 3)[:, 2]
    mid = np.frombuffer(h, '<i2', c * 4, 28 + c * 12).reshape(-1, 4)[:, 2:] * 0.05 + (G0 + q[0] * S, G0 + q[1] * S)
    d = np.hypot(*(mid - (x, z)).T)
    i = int(d.argmin())
    r = rows[first[q] + row[i]]
    r[:3] = rgb(wall)
    r[4:7] = rgb(o['t']) if 't' in o else trim(rgb(wall))
    if 'r' in o:
        r[8:11] = rgb(o['r'])
    print(key, x, z, wall, '%.1f m off the house' % d[i])

if (rows != was).any():
    open(os.path.join(DIR, 'looks.bin'), 'wb').write(gzip.compress(bytes(b), 9, mtime=0))
