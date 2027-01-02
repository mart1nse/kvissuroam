"""What the Vanamõisa ringrada's tools share: the course at a metre a point, as src/race/vanamoisacourse.js makes it, and the map's squares."""
import gzip
import json
import os
import struct

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
DATA = f'{ROOT}/public/data'
DTM = os.environ.get('VR_DTM', '/tmp/w/dtm/54762.tif')               # the Land Board's 1 m ground model, sheet 54762 (README)
Q, OFF, HN, SN, SDFN, S, G0 = 0.01, -100.0, 321, 640, 1281, 640, -800


def lap():
    """(points, half widths, the way to the right) a metre apart"""
    d = json.load(open(f'{ROOT}/src/race/vanamoisa.json'))
    a, w = np.array(d['pts'], float), np.array(d['hw'], float)
    p0, p1, p2, p3 = np.roll(a, 1, 0), a, np.roll(a, -1, 0), np.roll(a, -2, 0)
    mid = (9 * (p1 + p2) - p0 - p3) / 16
    P = np.empty((2 * len(a), 2))
    P[::2], P[1::2] = a, mid
    W = np.empty(2 * len(a))
    W[::2], W[1::2] = w, (w + np.roll(w, -1)) / 2
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.hypot(*t.T)[:, None]
    return P, W, np.stack([-t[:, 1], t[:, 0]], 1)


class Square:
    """one map square's file, whole"""
    def __init__(self, name):
        self.name, self.path = name, f'{DATA}/sec/{name}.kvs'
        sx, sz = map(int, name.split('_'))
        self.x0, self.z0 = G0 + sx * S, G0 + sz * S
        raw = open(self.path, 'rb').read()
        self.raw = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw
        r = self.raw
        nv, nt = struct.unpack_from('<2I', r, 16)
        self.hq = np.frombuffer(r, '<u2', HN * HN, 32).reshape(HN, HN).copy()
        self.h = self.hq * Q + OFF
        o = 32 + HN * HN * 2
        self.su = np.frombuffer(r, 'u1', SN * SN, o).reshape(SN, SN).copy()
        self.rest = r[o + SN * SN:o + SN * SN + SDFN * SDFN + nv * 15]
        self.tr = np.frombuffer(r, '<f4', nt * 6, o + SN * SN + len(self.rest)).reshape(-1, 6).copy()
        self.tail = r[o + SN * SN + len(self.rest) + nt * 24:]

    def write(self):
        head = bytearray(self.raw[:32])
        struct.pack_into('<I', head, 20, len(self.tr))
        b = bytes(head) + self.hq.astype('<u2').tobytes() + self.su.tobytes() + self.rest + self.tr.astype('<f4').tobytes() + self.tail
        if b != self.raw:
            open(self.path, 'wb').write(gzip.compress(b, 9, mtime=0))


def squares(P, r=30):
    """the squares within r metres of the course"""
    k = {(int((x + dx - G0) // S), int((z + dz - G0) // S)) for x, z in P[::4] for dx in (-r, r) for dz in (-r, r)}
    return [f'{a}_{b}' for a, b in sorted(k) if os.path.exists(f'{DATA}/sec/{a}_{b}.kvs')]
