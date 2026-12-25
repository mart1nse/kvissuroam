"""Pavements laid of another stone than the map's list says, as street photographs show them: python3 tools/riga/repave.py (a second; after every run of pave.py, whose files it mends in
place; running it again changes nothing). A walk is named by a point on it; it is one walk only as far as its tile of 160 m, so one that goes on has a point in each."""
import os
import struct

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, '../../public/data/riga/pave')
KINDS = ('slabs', 'pavers', 'setts', 'flags', 'tarmac', 'grit')
TILE, S, G0 = 160, 640, -800
SAY = [
    (1175, -125, 'pavers'), (1110, -112.5, 'pavers'),                # Tērbatas iela along the park, by the flower market: blocks from the parked cars to the shops
]


def mend(b, sx, sz, say):
    """The walks of one square's file that hold a point of `say`, given its stone; how many."""
    num = lambda o: struct.unpack_from('<H', b, o)[0]
    o, done = 4, 0
    for _ in range(num(0)):
        o += 2 + num(o) * 4
    n, o = num(o), o + 2
    for _ in range(n):
        ox, oz = G0 + sx * S + b[o] * TILE, G0 + sz * S + b[o + 1] * TILE
        walks, p = num(o + 2), o + 14
        o = p + struct.unpack_from('<I', b, o + 10)[0]
        mine = [(shapely.Point(x, z), KINDS.index(k)) for x, z, k in say if ox <= x < ox + TILE and oz <= z < oz + TILE]
        if not mine:
            continue
        p += 41 * 41 + 1
        for _ in range(walks):
            at, rings = p, []
            p += 4
            for _ in range(num(p - 2)):
                m = num(p)
                rings.append(np.frombuffer(b, '<i2', m * 2, p + 2).reshape(-1, 2) / 100 + (ox, oz))
                p += 2 + m * 4 + m + (m & 1)
            g = shapely.Polygon(rings[0], rings[1:]).buffer(0)
            for q, k in mine:
                if g.contains(q) and b[at] != k:
                    b[at] = k
                    done += 1
    return done


if __name__ == '__main__':
    squares = {}
    for x, z, k in SAY:
        squares.setdefault((int((x - G0) // S), int((z - G0) // S)), []).append((x, z, k))
    for (sx, sz), say in squares.items():
        f = f'{DIR}/{sx}_{sz}.bin'
        b = bytearray(open(f, 'rb').read())
        n = mend(b, sx, sz, say)
        if n:
            open(f, 'wb').write(b)
        print(f'{sx}_{sz}: {n} of {len(say)} walks laid anew')
