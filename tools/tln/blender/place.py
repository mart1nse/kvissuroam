"""A place's houses made anew over the map's own: the fronts on its streets (fronts.py), their roofs in tiles (mapdata.py),
and the list the game needs to take the map's plain walls and roofs away there (src/world/tln/remaster.json).

    PL = Place('oldtown', (-5712, 2930), 14.0)          # the file's name, its own origin (x, z), its zero height
    f = PL.front(k, a, b, 29.1, 0xe9cfc2)               # a wall of the map from a to b (x, z), a on the left from the street
    PL.roof(k, 1400, -5697, 2884, 0x8f5648)             # that house's roof; its other walls take the front's colour
    PL.save({'north': k, ...})
"""
import json
import math
import os

import mapdata as M
from fronts import Front
from parts import ROOT, write

LIST = os.path.join(ROOT, 'src', 'world', 'tln', 'remaster.json')


class Place:
    def __init__(self, name, origin, y0):
        self.name, self.o, self.y0 = name, origin, y0; self.houses, self.walls, self.blocks, self.signs, self.last = [], [], [], [], 0xd8d2c6

    def uv(self, p): return (p[0] - self.o[0], p[1] - self.o[1])

    def front(self, k, a, b, top, col, cut=True, **o):
        A, B = self.uv(a), self.uv(b); L = math.hypot(B[0] - A[0], B[1] - A[1]); d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
        yg = lambda s: M.ground(a[0] + d[0] * s - d[1] * 0.5, a[1] + d[1] * s + d[0] * 0.5)
        lo = min(yg(L * i / 8) for i in range(9)); self.last = col
        if cut: self.walls.append([round(float(q), 2) for q in (*a, *b)])
        return Front(k, A, B, top, lo - 0.5, col, yg=yg, **o)

    def house(self, base, x, z, col=None, hide=False, roof=False, r=60, reach=0):
        """What the game does with that house of the map: hide it whole, or leave out its roof and the walls the fronts stand on.
        (A number is the house's foot in centimetres: a small one with another of the same number near it gives r and reach, m.)"""
        Q = M.house(base, x, z, r)[0]; m = Q.mean(1); self.houses.append(dict(base=base, x=round(float(m[:, 0].mean()), 1), z=round(float(m[:, 2].mean()), 1), wall=col or self.last, **(dict(reach=reach) if reach else {}), **(dict(hide=1) if hide else dict(roof=1) if roof else {})))

    def roof(self, k, base, x, z, col=0x9a5a48, wall=None, **o):
        self.house(base, x, z, wall, roof=True); return M.roof(k, base, x, z, self.o, col, r=60, **o)

    def block(self, x, z, a, l, w, low, top):
        """A house the map does not have, as a car meets it: a box l by w round (x, z), its l turned a (radians) from x towards z; a car
        up on the roofs round it (over `low`) is stopped by its walls and stands on its roof at `top`."""
        self.blocks.append([round(v, 3) for v in (x, z, a, l, w, low, top)])

    def bare(self, x0, z0, x1, z1):
        """No shop sign of the map's own hangs in this box: the model has what the house has."""
        self.signs.append([x0, z0, x1, z1])

    def save(self, kits, name=None):
        write(name or self.name, kits)
        if name: return
        D = json.load(open(LIST)) if os.path.exists(LIST) else {}
        D[self.name] = dict(at=[self.o[0], self.y0, self.o[1]], models=list(kits), houses=self.houses, walls=self.walls, **(dict(blocks=self.blocks) if self.blocks else {}), **(dict(signs=self.signs) if self.signs else {}))
        with open(LIST, 'w') as fh: fh.write('{\n' + ',\n'.join(f' {json.dumps(n)}: {json.dumps(v, separators=(",", ":"))}' for n, v in sorted(D.items())) + '\n}\n')
