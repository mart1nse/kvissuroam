"""Fences of the map (public/data/riga/green, tools/riga/green.py) that a hand-made place has built anew, taken out: a line that lies within a metre of one listed here.

    python3 tools/riga/unfence.py          (after every run of green.py; a second run changes nothing)
"""
import gzip
import os
import struct

import numpy as np

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data', 'riga', 'green')
S, G0, CELLS = 640, -800, 160
# the villa's garden on Kalnciema iela (kalnciema.py)
GONE = [[(-1771.5, 797.6), (-1762.3, 815.1)], [(-1760.9, 817.8), (-1749.7, 839.3)], [(-1748.4, 841.3), (-1747.5, 842.1), (-1745.0, 841.5), (-1715.8, 818.3), (-1730.4, 800.4)]]


def off(p, line):
    """How far the point farthest from the line is from it, m."""
    a, b = np.array(line[:-1], float), np.array(line[1:], float)
    d = b - a
    t = np.clip(((p[:, None] - a) * d).sum(-1) / (d * d).sum(-1), 0, 1)
    return np.hypot(*(p[:, None] - (a + t[..., None] * d)).transpose(2, 0, 1)).min(1).max()


for sq in sorted({(int((x - G0) // S), int((z - G0) // S)) for line in GONE for x, z in line}):
    f = os.path.join(DIR, '%d_%d.bin' % sq)
    b = gzip.open(f).read()
    n, *head = struct.unpack_from('<4H', b)
    o = 8 + CELLS * CELLS
    keep, out = [], 0
    for _ in range(n):
        m = b[o + 2]
        p = np.frombuffer(b, '<u2', m * 2, o + 4).reshape(-1, 2) / 100 + (G0 + sq[0] * S, G0 + sq[1] * S)
        if any(off(p, line) < 1 for line in GONE):
            out += 1
        else:
            keep.append(b[o:o + 4 + m * 4])
        o += 4 + m * 4
    if out:
        open(f, 'wb').write(gzip.compress(struct.pack('<4H', len(keep), *head) + b[8:8 + CELLS * CELLS] + b''.join(keep) + b[o:], 9, mtime=0))
    print('%d_%d: %d of %d lines taken out' % (*sq, out, n))
