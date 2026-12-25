"""The city's own pavements as the game lays them (public/data/riga/pave, tools/riga/pave.py; src/world/tln/pavetile.js), for a recipe that puts other stone on a stretch of them:

    P = Pave((-205, 1000, -80, 1125))            # what lies in this box (x0, z0, x1, z1); nothing where the file is not there
    P.up(x, z)                                   # how far the pavement stands over the map's ground there
    P.walks                                      # [(what it is laid of, its outline)]; P.kerbs: the kerbs' lines
"""
import os
import struct

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/data/riga/pave')
KINDS = ('slabs', 'pavers', 'setts', 'flags', 'tarmac', 'grit', 'kerb')
KERB, RAMP, LIFT, TILE, S, G0 = 0.12, 1.0, 0.014, 160, 640, -800


class Pave:
    def __init__(self, box):
        x0, z0, x1, z1 = box; self.tiles, self.walks, self.kerbs = {}, [], []
        for sx in range(int((x0 - G0) // S), int((x1 - G0) // S) + 1):
            for sz in range(int((z0 - G0) // S), int((z1 - G0) // S) + 1):
                try: b = open(f'{DIR}/{sx}_{sz}.bin', 'rb').read()
                except FileNotFoundError: continue
                self.read(b, sx, sz, shapely.box(*box))

    def read(self, b, sx, sz, box):
        num = lambda o: struct.unpack_from('<H', b, o)[0]; o = 4
        for _ in range(num(0)): o += 2 + num(o) * 4
        n = num(o); o += 2
        for _ in range(n):
            ox, oz = G0 + sx * S + b[o] * TILE, G0 + sz * S + b[o + 1] * TILE; W, K, R, _g = struct.unpack_from('<4H', b, o + 2); p = o + 14; o = p + struct.unpack_from('<I', b, o + 10)[0]
            if not box.intersects(shapely.box(ox, oz, ox + TILE, oz + TILE)): continue
            keep = np.frombuffer(b, np.uint8, 1681, p).reshape(41, 41) / 255; p += 1682
            for _ in range(W):
                kind, rings = b[p], []; p += 4
                for _ in range(num(p - 2)): m = num(p); rings.append(np.frombuffer(b, '<i2', m * 2, p + 2).reshape(-1, 2) / 100 + (ox, oz)); p += 2 + m * 4 + m + (m & 1)
                g = Polygon(rings[0], rings[1:]).buffer(0)
                if g.intersects(box): self.walks.append((KINDS[kind], g))
            for _ in range(K): m = num(p); self.kerbs.append(LineString(np.frombuffer(b, '<i2', m * 2, p + 4).reshape(-1, 2) / 100 + (ox, oz))); p += 4 + m * 4 + m + (m & 1)
            low = np.frombuffer(b, '<i2', R * 4, p).reshape(-1, 2, 2) / 100 + (ox, oz); self.tiles[ox, oz] = keep, shapely.MultiLineString([LineString(e) for e in low]) if R else None

    def up(self, x, z):
        ox, oz = (G0 + (v - G0) // TILE * TILE for v in (x, z)); t = self.tiles.get((ox, oz))
        if t is None: return 0.0
        u, w = min(39.999, (x - ox) / 4), min(39.999, (z - oz) / 4); i, j = int(u), int(w); a, b = u - i, w - j; K = t[0]
        k = (K[j, i] * (1 - a) + K[j, i + 1] * a) * (1 - b) + (K[j + 1, i] * (1 - a) + K[j + 1, i + 1] * a) * b
        return LIFT + KERB * k * (min(1.0, t[1].distance(shapely.Point(x, z)) / RAMP) if t[1] is not None and k > 0 else 1.0)
