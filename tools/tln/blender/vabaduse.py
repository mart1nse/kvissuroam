"""Vabaduse väljak in Blender: the Victory Column with the Cross of Liberty, its terrace, stairs and the pits over the old
moat, the bastion's limestone wall, the square's concrete, the amphitheatre, the lamp masts and the Harju hill's stairs with
their bronze vases (Martin, 22 Dec 2026: "add some detail and blender wizardry to vabaduse väljak").

Every line, height and slope is read from the Land Board's low laser flights of 2022 and 2023 (within 2 to 5 cm) and the
city's base map; what each is made of from the slanted air photos of April 2024 and street photos (Mapillary). None of those
are in the repo.

  <python with bpy> tools/tln/blender/vabaduse.py            # public/data/tln/bake/vabaduse.bin, src/world/tln/vabaplan.json

The map's ground is a 2 m grid, so it smeared every wall here into a bank. The place has floors of its own instead
(`REG`): each a polygon with its height, drawn here and given to the wheels by the plan; the map's points under them are
taken down (`nodes`) so nothing of the smeared ground stands up through them. Frames: the monument's own s (towards the
square) and t (south) from the column's middle, by M(s, t); all else the map's x and z."""
import base64
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, noise
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Polygon, box as rect
from shapely.ops import unary_union

from mapdata import ground
from parts import Kit, ROOT, dim, mixed, write

C0, A, D = (-5832.6, 3301.4), (0.9545, 0.298), (-0.298, 0.9545)
ORG, Y0 = (-5800.0, 3320.0), 18.0
BORG = (-5930.0, 3330.0)                                            # (the bastion's wall has a middle of its own: a file's corners reach 163 m)
M = lambda s, t: (C0[0] + A[0] * s + D[0] * t, C0[1] + A[1] * s + D[1] * t)
MM = lambda *q: [M(*p) for p in q]

LIME, LIME2, LIMED, TOPS = 0xe9e4d8, 0xdcd6c8, 0xb9b2a4, 0xc9cccb
GRAN, GRAN2, STEPS, WALLD = 0x5a6066, 0x474d54, 0x6c7176, 0x3b4046
PINK, COBB, GSETT, PANEL, BEIGE, SEAT = 0xbfaea6, 0xbfa99e, 0x85888a, 0xd2d6d3, 0xd9caae, 0xd8c8ac
MILK, MILKD, CAP, STEEL, IRON, BRONZE = 0xd3e2d5, 0x93ab9e, 0xb6c2c2, 0xc9ced0, 0x4a4f55, 0x7fae99
SOIL, LAWN, STONEG, LAMPW = 0x8d7a68, 0xc8d8a8, 0x9b9994, 0xfff1d8

# ---------------------------------------------------------------- the floors
SQT = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2), (3, 0), (3, 1), (4, 0)]
SQC = [17.915, -0.1488, -0.4364, 0.399, 0.4956, -1.002, -0.4691, 0.3622, 0.5393, 0.5593, 0.0369, -0.1244, -0.1644, 0.0454, -0.148]


def sq_y(x, z):
    u, v = (x + 5790) / 50, (z - 3335) / 50
    return sum(c * u ** i * v ** j for (i, j), c in zip(SQT, SQC))


def table(T, q):
    if q <= T[0][0]: return T[0][1]
    for (a, ya), (b, yb) in zip(T, T[1:]):
        if q <= b: return ya + (yb - ya) * (q - a) / (b - a)
    return T[-1][1]


class Reg:
    """A floor: its outline on the map; its height the square's own surface, or a line of heights along a way (o, d); sink:
    how far the map's points are taken under it; ways: whether a wheel is told (a bed of shrubs is only drawn)."""

    def __init__(self, name, poly, o=None, d=None, T=None, sink=0.07, grid=None, wheel=True):
        self.name, self.p, self.o, self.d, self.T, self.sink, self.grid, self.wheel = name, Polygon(poly).buffer(0), o, d, T, sink, grid, wheel
        if d: l = math.hypot(*d); self.d = (d[0] / l, d[1] / l)

    def y(self, x, z):
        if self.grid:                                       # (heights along and across a line)
            U, V, H = self.grid; dx, dz = x - self.o[0], z - self.o[1]; u, v = dx * self.d[0] + dz * self.d[1], dx * self.d[1] - dz * self.d[0]
            i = max(0, min(len(U) - 2, sum(u >= q for q in U) - 1)); a = min(1, max(0, (u - U[i]) / (U[i + 1] - U[i])))
            r = lambda k: table(list(zip(V, H[k])), v)
            return r(i) * (1 - a) + r(i + 1) * a
        if self.T is None: return sq_y(x, z)
        return table(self.T, (x - self.o[0]) * self.d[0] + (z - self.o[1]) * self.d[1])


flat = lambda y: dict(o=(0, 0), d=(1, 0), T=[(0, y)])
HS0, HS1 = M(20.5, -25.8), M(-3, -17.0)
HL = math.dist(HS0, HS1); HU = ((HS1[0] - HS0[0]) / HL, (HS1[1] - HS0[1]) / HL); HN = (HU[1], -HU[0])
H = lambda l, o: (HS0[0] + HU[0] * l + HN[0] * o, HS0[1] + HU[1] * l + HN[1] * o)       # along the hill's stairs, and across them (north +)
FLIGHTS = [(0.4, 3.4, 17.95, 19.67), (7.2, 9.5, 19.67, 21.01), (13.0, 15.1, 21.01, 22.06), (19.3, 21.1, 22.06, 23.08), (24.4, 26.9, 23.08, 24.2)]
WD = (-27.7, 17.8)                                                                      # (the way the outer pit and the old wall run)
AE = (0.164, 0.9865); AW = (0.4004, 0.9163)
SEATS = [(3350.35, 16.86), (3353.2, 16.5), (3356.0, 16.12), (3358.8, 15.77), (3361.6, 15.4), (3364.4, 15.03), (3367.2, 14.66), (3370.0, 14.28), (3372.85, 13.94), (3375.35, 13.52)]    # (edge at x -5752, the tread below it)
P0 = [(-5809.14, 3287.35), (-5822.58, 3329.63), (-5855.27, 3350.84), (-5893.69, 3374.81), (-5905.34, 3382.8), (-5920.25, 3391.65), (-5977.23, 3335.41), (-5987.71, 3251.94), (-6037.02, 3248.4)]

BENCHL = [(11.2, 10.2), (12.0, 10.2), (12.0, 24.0), (0.9, 37.0), (0.4, 36.5), (11.2, 23.7)]
LAWNP = [(6.4, 10.9), (6.4, 21.2), (4.8, 24.6), (-2.0, 35.0), (-2.8, 34.5), (-2.8, 11.1)]
REG = [
    Reg('stairs', MM((18.07, -9), (25.06, -9), (25.06, 7), (18.07, 7)), M(18.07, 0), A, [(0, 21.24), (6.99, 18.08)], sink=0.3),
    Reg('npit', [M(18.0, -9.0), (-5806.4, 3300.15), (-5806.4, 3287.2), M(18.0, -20.2)], **flat(14.42)),
    Reg('spit', [M(18.0, 7.0), (-5806.4, 3316.9), (-5806.4, 3318.6), (-5822.1, 3328.7)], **flat(14.75)),
    Reg('old', [(-5806.4, 3318.6), (-5806.4, 3320.2), (-5822.96, 3330.9), (-5822.1, 3328.7)], **flat(16.99), sink=2.0),
    Reg('opit', [(-5806.4, 3320.2), (-5822.96, 3330.9), (-5834.2, 3338.3), (-5832.4, 3342.5), (-5806.4, 3327.5)], (-5806.4, 3324.0), WD, [(0, 12.84), (15, 13.2), (30.5, 18.6)]),
    Reg('ntop', MM((14.6, -9), (18, -9), (18, -15.6), (14.6, -15.6)), **flat(22.26)),
    Reg('ntop2', MM((14.6, -15.6), (18, -15.6), (18, -19), (14.6, -19)), **flat(20.89)),
    Reg('ntop3', MM((14.6, -19), (18, -19), (18, -23.4), (14.6, -23.0)), **flat(20.31)),
    Reg('stop', [*MM((14.5, 7), (18, 7)), (-5822.96, 3330.9), (-5834.2, 3338.3), (-5854.2, 3350.8), M(-3.4, 46.0), M(2.3, 38.2), M(14.5, 24.1)], **flat(22.26)),
    Reg('path', MM((-6.9, -12.6), (-3.3, -12.6), (-3.3, 46.0), (-6.9, 46.0)), M(0, 0), D, [(-12, 24.18), (-3, 24.16), (0, 24.06), (36, 22.28), (40, 22.22), (46, 22.25)]),
    Reg('low', MM((12.0, 7.0), (14.5, 7.0), (14.5, 24.1), (12.0, 24.0)), M(0, 0), D, [(7, 21.26), (24, 21.44)]),
    Reg('low2', MM((12.0, 24.0), (14.5, 24.1), (2.3, 38.2), (0.9, 37.0)), M(12.9, 24), (-11.0, 13.0), [(0, 21.44), (17.5, 22.2)]),
    Reg('lawn', MM(*LAWNP), M(0, 0), D, [(10, 21.33), (41, 22.2)], sink=0.03),
    Reg('terrace', MM((-3.3, -12.6), (14.6, -12.6), (14.6, -9), (18.07, -9), (18.07, 7), (14.5, 7), (14.5, 24.1), (2.3, 38.2), (-3.4, 46.0)), M(0, 0), D, [(9, 21.26), (11, 21.32), (41, 22.24)]),
    Reg('bed', [M(-2.9, -12.6), M(14.6, -12.6), M(14.6, -23.0), H(6.0, -2.6), H(25.0, -2.6)], M(0, 0), (A[0], A[1]), wheel=False, sink=0.08,
        grid=([-3, 1, 5, 9, 14.6], [12.6, 14, 15.5, 17, 18.5, 20, 23], [[21.9, 23.0, 23.1, 23.2, 23.3, 23.5, 23.8], [21.4, 21.5, 23.0, 23.05, 23.0, 22.7, 23.0], [21.3, 21.3, 21.6, 22.05, 22.1, 22.1, 22.1],
              [21.3, 21.3, 21.25, 21.2, 21.6, 21.3, 21.2], [21.3, 21.25, 20.9, 20.75, 20.5, 20.35, 20.3]])),
    *[Reg(f'hs{i}', [H(a, -2.15), H(b, -2.15), H(b, 2.15), H(a, 2.15)], HS0, HU, [(a, ya), (b, yb)], sink=0.25) for i, (a, b, ya, yb) in enumerate(FLIGHTS)],
    *[Reg(f'hl{i}', [H(a, -2.15), H(b, -2.15), H(b, 2.15), H(a, 2.15)], **flat(y)) for i, (a, b, y) in enumerate([(3.4, 7.2, 19.67), (9.5, 13.0, 21.01), (15.1, 19.3, 22.06), (21.1, 24.4, 23.08)])],
    Reg('facetw', [(-5793.6, 3363.9), (-5756.0, 3347.6), (-5780.3, 3379.6), (-5793.6, 3382.7)], (-5780.0, 3358.1), AW, [(0, 17.67), (19.3, 13.55)], sink=0.2),
    Reg('facete', [(-5756.0, 3347.6), (-5747.6, 3346.9), (-5747.6, 3375.9), (-5780.3, 3379.6)], (-5752.0, 3350.35), AE, [(0, 17.1), (24.9, 13.6)], sink=0.5),
    Reg('pitf', [(-5793.6, 3382.7), (-5780.3, 3379.6), (-5747.6, 3375.6), (-5747.5, 3392.2), (-5793.6, 3386.0)], **flat(13.52)),
    Reg('lift', [(-5752.9, 3284.9), (-5744.6, 3284.9), (-5744.6, 3287.0), (-5752.9, 3287.0)], (-5752.9, 0), (1, 0), [(0, 14.35), (0.6, 14.35), (8.2, 17.32)], sink=0.3),
    Reg('estrip', [(-5747.6, 3288.0), (-5743.4, 3288.0), (-5743.4, 3395.0), (-5747.5, 3395.0)], (0, 3288), (0, 1), [(0, 17.31), (24, 17.38), (48, 17.31), (60, 17.27), (72, 17.46), (84, 17.7), (96, 17.92), (107, 17.99)]),
    Reg('sstrip', [(-5801.9, 3385.0), (-5793.6, 3386.0), (-5747.5, 3392.2), (-5747.5, 3395.0), (-5802.0, 3388.0)], (-5794, 0), (1, 0), [(0, 18.28), (12, 18.3), (25, 18.15), (35, 18.05), (46, 17.95)]),
    Reg('square', [(-5806.4, 3288.0), (-5747.6, 3288.0), (-5747.6, 3346.9), (-5756.0, 3347.6), (-5793.6, 3363.9), (-5793.6, 3386.0), (-5801.9, 3385.0), (-5801.6, 3366.8), (-5804.6, 3369.6), (-5816.4, 3374.9),
                   (-5832.4, 3342.5), (-5806.4, 3327.5), (-5806.4, 3300.15), M(25.06, -9), M(25.06, 7), (-5806.4, 3316.9), (-5806.4, 3288.0)]),
]
# (the landing between the stairs and the square lies in the square's own surface)
REG[-1].p = unary_union([REG[-1].p, Polygon([M(25.06, -9), M(25.06, 7), (-5806.4, 3316.9), (-5806.4, 3300.15)]).buffer(0.01)])
R = {r.name: r for r in REG}

# the bastion: the bank behind the top of its wall, from the hill's end by the parking round to Falgi tee (offsets back from
# the wall's line; read from the laser as far as it goes, from the map past that)
BANKO = [-0.4, 0.6, 1.5, 4.0, 6.0]
BANK = [  # [x, z, heights at BANKO, the foot's height before the wall]
    ((-5852.0, 3348.7), [22.24, 22.24, 22.3, 24.6, 27.4], 19.03), ((-5855.27, 3350.84), [23.6, 24.6, 25.8, 28.6, 29.4], 19.02), ((-5859.5, 3353.5), [28.6, 28.9, 29.5, 30.4, 30.8], 19.03),
    ((-5868.0, 3358.8), [29.0, 29.3, 29.8, 31.0, 31.3], 19.06), ((-5876.6, 3364.2), [29.6, 30.1, 30.7, 31.2, 31.4], 19.1), ((-5885.2, 3369.5), [29.4, 29.8, 30.4, 31.4, 31.6], 19.2),
    ((-5893.69, 3374.81), [30.0, 30.4, 30.9, 31.7, 31.8], 19.27), ((-5905.34, 3382.8), [30.2, 30.8, 31.3, 31.8, 31.9], 19.5), ((-5920.25, 3391.65), [30.3, 30.7, 31.1, 31.6, 31.8], 19.8),
    ((-5934.5, 3377.6), [30.5, 30.9, 31.5, 31.9, 32.0], 19.76), ((-5948.7, 3363.5), [30.2, 30.8, 31.2, 32.1, 32.2], 19.84), ((-5963.0, 3349.5), [29.6, 30.2, 30.7, 32.2, 32.3], 19.85),
    ((-5977.23, 3335.41), [28.6, 29.2, 29.8, 32.0, 32.3], 22.0), ((-5982.5, 3293.7), [31.0, 31.6, 32.4, 33.3, 33.4], 24.9), ((-5987.71, 3251.94), [34.6, 35.0, 35.4, 35.9, 36.0], 26.0),
    ((-6012.4, 3250.2), [34.0, 34.6, 35.2, 36.0, 36.2], 25.8), ((-6037.02, 3248.4), [34.4, 34.8, 35.3, 35.6, 35.6], 29.5)]


def offline(pts, o):
    """A line moved o to its left as it runs west (away from the parking: behind the wall), its corners mitred."""
    out = []
    for i, p in enumerate(pts):
        n = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a < 0 or b >= len(pts): continue
            dx, dz = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]; l = math.hypot(dx, dz); n.append((-dz / l, dx / l))
        nx, nz = sum(q[0] for q in n) / len(n), sum(q[1] for q in n) / len(n); k = nx * nx + nz * nz
        out.append((p[0] - nx / k * o * -1, p[1] - nz / k * o * -1))
    return out


BLINE = [p for p, _, _ in BANK]
# (which side is behind: north of the parking's stretch)
SIDE = 1 if offline(BLINE, 1.0)[1][1] < BLINE[1][1] else -1
back = lambda o: offline(BLINE, SIDE * o)


# ---------------------------------------------------------------- how it is built
def tone(x, z, f=0.35, k=0.09, seed=0.0):
    return 1 + k * noise.noise(Vector((x * f + seed, z * f, seed))) + k * 0.6 * noise.noise(Vector((x * f * 3.1, z * f * 3.1, seed + 7)))


class Site(Kit):
    """A Kit that takes the map's own x and z."""

    def __init__(self, org=ORG, seed=7, **k):
        super().__init__(Y0, seed, **k); self.o = org

    def q(self, x, z, y): return (x - self.o[0], z - self.o[1], y)

    def floor(self, part, poly, y, col, cell=None, uv=None, lift=0.0, turn=0.0):
        """A floor over poly (shapely), y its height at (x, z), cut in cells (cu, cv, ou, ov) turned by `turn`; uv(x, z): metres in its stones' picture."""
        Y = y if callable(y) else (lambda x, z: y)
        c = col if callable(col) else (lambda x, z: dim(col, tone(x, z)))
        pieces = [poly]
        if cell:
            cu, cv, ou, ov = cell; co, si = math.cos(turn), math.sin(turn)
            B = poly.bounds; pts = [(x * co + z * si, z * co - x * si) for x in (B[0], B[2]) for z in (B[1], B[3])]; pieces = []
            u0, u1, v0, v1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
            for i in range(math.floor((u0 - ou) / cu), math.ceil((u1 - ou) / cu)):
                for j in range(math.floor((v0 - ov) / cv), math.ceil((v1 - ov) / cv)):
                    a, b, e, f = ou + i * cu, ou + (i + 1) * cu, ov + j * cv, ov + (j + 1) * cv
                    r = Polygon([(u * co - v * si, v * co + u * si) for u, v in ((a, e), (b, e), (b, f), (a, f))]).intersection(poly)
                    if r.area > 1e-4: pieces.append(r)
        for g in pieces:
            for r in (g.geoms if hasattr(g, 'geoms') else [g]):
                if r.geom_type != 'Polygon' or r.area < 1e-4: continue
                ring = list(r.simplify(1e-4).exterior.coords)[:-1]
                if len(ring) == 4 and not r.interiors and r.convex_hull.area - r.area < 1e-4: faces = [ring]
                else: faces = [list(t.exterior.coords)[:-1] for t in constrained_delaunay_triangles(r).geoms]
                for F in faces:
                    cols = {(p[0] - self.o[0], p[1] - self.o[1]): c(*p) for p in F}
                    self.face(part, [self.q(p[0], p[1], Y(*p) + lift) for p in F], lambda u, v, yy, cols=cols: cols[(u, v)], (0, 0, 1), uv=[uv(*p) for p in F] if uv else None)

    def wall(self, part, a, b, y0, y1, col, out, step=2.4, foot=0.8, uv=None, lean=0.0):
        """A wall from a to b on the map, its foot y0 and top y1 (figures, or functions of x, z), looking `out`; lean: how far its foot stands out."""
        L = math.dist(a, b)
        if L < 0.02: return
        F0 = y0 if callable(y0) else (lambda x, z: y0); F1 = y1 if callable(y1) else (lambda x, z: y1)
        n = max(1, math.ceil(L / step)); P = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
        ol = math.hypot(*out); ex, ez = out[0] / ol, out[1] / ol
        for p, q in zip(P, P[1:]):
            tp, tq, fp, fq = F1(*p), F1(*q), F0(*p), F0(*q); hh = max(tp - fp, tq - fq)
            if hh < 0.01: continue
            rows = [0, 1] if hh < 0.9 else [0, 0.55 / hh, 1] if hh < 2.4 else [0, 0.6 / hh, *[i / math.ceil(hh / 3) for i in range(1, math.ceil(hh / 3))], 1 - 0.35 / hh, 1]
            rows = sorted(set(round(r, 4) for r in rows)); band = hh > 4 and abs(tp - tq) < 0.4 * hh and part in ('rubble', 'drystone')
            if band:                                                           # (a high wall: each 2.4 m of its picture moved along, or its lighter courses stand in stripes)
                self.bands(part, p, q, math.dist(a, p), (fp, fq, tp, tq), col, foot, lean, (ex, ez)); continue
            for r0, r1 in zip(rows, rows[1:]):
                pt = lambda w, f, t, r: self.q(w[0] + ex * lean * (1 - r), w[1] + ez * lean * (1 - r), f + (t - f) * r)
                c = lambda u, v, y, fp=min(fp, fq), hh=hh: dim(col, (foot + (1 - foot) * min(1, (y - fp) / min(1.6, hh))) * tone(u, v + y * 1.7, 0.5, 0.1, 3))
                self.face(part, [pt(p, fp, tp, r0), pt(q, fq, tq, r0), pt(q, fq, tq, r1), pt(p, fp, tp, r1)], c, (ex, ez, 0), uv=None)

    def bands(self, part, p, q, s0, ys, col, foot, lean, e):
        """A stretch of high rough wall, cut at the picture's own height; every band of it takes the picture at a place of its own."""
        fp, fq, tp, tq = ys; lo, hi = min(fp, fq), max(tp, tq); M = 2.4; L = math.dist(p, q)
        lv = sorted({lo, lo + 0.6, *[M * i for i in range(math.ceil(lo / M), math.floor(hi / M) + 1)], hi - 0.35, hi}); lv = [y for i, y in enumerate(lv) if i == 0 or y - lv[i - 1] > 0.02]
        for y0, y1 in zip(lv, lv[1:]):
            j = math.floor((y0 + y1) / 2 / M); off = (j * 1.37 + 0.6 * math.sin(j * 2.3)) % M; poly = []
            # (the band between y0 and y1 cut to the wall's own sloping foot and top)
            A0, A1, B0, B1 = max(y0, fp), min(y1, tp), max(y0, fq), min(y1, tq)
            if A1 - A0 < 1e-3 and B1 - B0 < 1e-3: continue
            pt = lambda w, y, f, t: self.q(w[0] + e[0] * lean * (1 - (y - f) / (t - f)), w[1] + e[1] * lean * (1 - (y - f) / (t - f)), y)
            c = lambda u, v, y: dim(col, (foot + (1 - foot) * max(0, min(1, (y - lo) / 1.6))) * tone(u, v + y * 1.7, 0.4, 0.13, 3) * (1 + 0.05 * math.sin(j * 1.9)))
            if A1 - A0 < 1e-3: A0 = A1 = min(max(A0, fp), tp)
            if B1 - B0 < 1e-3: B0 = B1 = min(max(B0, fq), tq)
            P = [(p, A0, fp, tp, s0), (q, B0, fq, tq, s0 + L), (q, B1, fq, tq, s0 + L), (p, A1, fp, tp, s0)]
            P = [w for i, w in enumerate(P) if not (i == 3 and A1 - A0 < 1e-3) and not (i == 2 and B1 - B0 < 1e-3)]
            if len(P) > 2: self.face(part, [pt(*w[:4]) for w in P], c, (*e, 0), uv=[(w[4] + off, w[1]) for w in P])

    def block(self, part, pts, y0, y1, col, top=None, topcol=None, skip=(), cell=None, foot=0.86, under=False, step=2.4, turn=0.0, uv=None):
        """A solid over the outline pts: its sides and its top (another part, another colour)."""
        P = Polygon(pts); pts = list(P.exterior.coords)[:-1]
        if P.exterior.is_ccw: pts = pts[::-1]
        for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
            if i in skip: continue
            dx, dz = b[0] - a[0], b[1] - a[1]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = (-dz, dx); l = math.hypot(*n)
            if P.contains(LineString([m, (m[0] + n[0] / l * 0.01, m[1] + n[1] / l * 0.01)]).centroid): n = (dz, -dx)
            self.wall(part, a, b, y0, y1, col, n, step, foot)
        self.floor(top or part, P, y1, topcol or col, cell, uv=uv, turn=turn)
        if under:
            Y = y0 if callable(y0) else (lambda x, z: y0)
            for t in constrained_delaunay_triangles(P).geoms: self.face(part, [self.q(p[0], p[1], Y(*p)) for p in list(t.exterior.coords)[:-1]], dim(col, 0.6), (0, 0, -1))

    def steps(self, part, poly, o, d, edges, ys, col, riser=None, skirt=0.45, cut=3.0, uv=None):
        """Steps down along d from o: edges, how far along each riser stands; ys, the level before the first and after each. What
        stands open at the outline's own edge is closed by a skirt."""
        d = (d[0] / math.hypot(*d), d[1] / math.hypot(*d)); n = (-d[1], d[0]); E = [-400.0, *edges, 400.0]; ring = poly.exterior
        P = lambda a, b: (o[0] + d[0] * a + n[0] * b, o[1] + d[1] * a + n[1] * b)
        for i, y in enumerate(ys):
            s = Polygon([P(E[i], -400), P(E[i + 1], -400), P(E[i + 1], 400), P(E[i], 400)]).intersection(poly)
            for g in (s.geoms if hasattr(s, 'geoms') else [s]):
                if g.geom_type != 'Polygon' or g.area < 1e-3: continue
                self.floor(part, g, y, col, (400.0, cut, o[0] * d[0] + o[1] * d[1] - 200, o[0] * n[0] + o[1] * n[1]), turn=math.atan2(d[1], d[0]), uv=uv)
                c = list(g.exterior.coords)
                for a, b in zip(c, c[1:]):
                    if skirt and ring.distance(LineString([a, b]).centroid) < 1e-3:
                        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); w = (b[1] - a[1], a[0] - b[0]); l = math.hypot(*w) or 1
                        if g.contains(LineString([m, (m[0] + w[0] / l * 0.02, m[1] + w[1] / l * 0.02)]).centroid): w = (-w[0], -w[1])
                        self.wall(part, a, b, y - skirt, y, riser or col, w, 6.0, 0.9)
            if i < len(edges):
                L = LineString([P(edges[i], -400), P(edges[i], 400)]).intersection(poly)
                for g in (L.geoms if hasattr(L, 'geoms') else [L]):
                    if g.geom_type == 'LineString' and g.length > 0.02: self.wall(part, *g.coords, min(y, ys[i + 1]), max(y, ys[i + 1]), riser or dim(col, 0.72), d if y > ys[i + 1] else (-d[0], -d[1]), cut, 0.9)

    def rod(self, part, a, b, w, h, col, skip=''): self.bar(part, self.q(*a), self.q(*b), w, h, col, skip)


class Frame:
    """Boxes in the monument's frame: s0..s1, t0..t1."""

    def __init__(self, k): self.k = k

    def box(self, part, s0, s1, t0, t1, y0, y1, col, skip='b', lit=False):
        P = lambda s, t, y: self.k.q(*M(s, t), y)
        F = {'w': ([(s0, t0, y0), (s0, t1, y0), (s0, t1, y1), (s0, t0, y1)], (-A[0], -A[1], 0)), 'e': ([(s1, t0, y0), (s1, t1, y0), (s1, t1, y1), (s1, t0, y1)], (A[0], A[1], 0)),
             'n': ([(s0, t0, y0), (s1, t0, y0), (s1, t0, y1), (s0, t0, y1)], (-D[0], -D[1], 0)), 's': ([(s0, t1, y0), (s1, t1, y0), (s1, t1, y1), (s0, t1, y1)], (D[0], D[1], 0)),
             'b': ([(s0, t0, y0), (s1, t0, y0), (s1, t1, y0), (s0, t1, y0)], (0, 0, -1)), 't': ([(s0, t0, y1), (s1, t0, y1), (s1, t1, y1), (s0, t1, y1)], (0, 0, 1))}
        for c, (pts, out) in F.items():
            if c not in skip: self.k.face(part, [P(*p) for p in pts], col, out, lit)

    def quad(self, part, pts, col, out, lit=False, uv=None):
        self.k.face(part, [self.k.q(*M(s, t), y) for s, t, y in pts], col, (A[0] * out[0] + D[0] * out[1], A[1] * out[0] + D[1] * out[1], out[2]), lit, uv)


def text(F, part, body, h, t0, y, s, col, deep=0.03):
    """Letters on the memorial wall, read from the square (t falls as they run), their first at t0, capitals h high."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = h / 0.72; cu.resolution_u = 2; cu.space_character = 1.18
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = [(v.co.x, v.co.y) for v in me.vertices]
    for p in me.polygons:
        i = list(p.vertices)
        for a in range(1, len(i) - 1): F.quad(part, [(s + deep, t0 - V[j][0], y + V[j][1]) for j in (i[0], i[a], i[a + 1])], col, (1, 0, 0), True)
    w = max(v[0] for v in V); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); return w


K = {}


# ---------------------------------------------------------------- the column and its cross
def column():
    k, f = Site(), Site(seed=9); K['column'], K['column_fine'] = k, f; F, G = Frame(k), Frame(f)
    s0, s1, t0, t1, y0, y1 = -1.13, 1.08, -2.42, 0.79, 21.79, 38.2; rows = 8; hh = (y1 - y0) / rows
    # each side plates of milky glass in three columns (two on the narrow sides), a hair apart, brighter towards the middle
    def side(P, w0, w1, n, out):
        cols = [w0 + (w1 - w0) * q for q in ((0, 0.345, 0.69, 1) if n == 3 else (0, 0.5, 1))]
        for r in range(rows):
            for a, b in zip(cols, cols[1:]):
                a0, b0, c0, d0 = a + 0.012, b - 0.012, y0 + r * hh + 0.014, y0 + (r + 1) * hh - 0.014; g = tone(a * 3 + out[1] * 5, r * 2.3, 0.9, 0.05, out[0])
                ma, mb, mc, md = a0 + 0.16, b0 - 0.16, c0 + 0.2, d0 - 0.2; e, m = dim(MILK, 0.9 * g), dim(MILK, 1.02 * g)
                col = lambda w, y: m if ma - 0.01 < w < mb + 0.01 and mc - 0.01 < y < md + 0.01 else e
                X, Y = [a0, ma, mb, b0], [c0, mc, md, d0]
                for i in range(3):
                    for j in range(3):
                        c4 = [col(X[i + u], Y[j + v]) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; pts = [P(X[i + u], Y[j + v], 0.0) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
                        it = {tuple(round(q, 4) for q in k.q(*M(p[0], p[1]), p[2])): c for p, c in zip(pts, c4)}
                        F.quad('milk', pts, lambda u, v, y, it=it: it[(round(u, 4), round(v, 4), round(y, 4))], out)
                for bx, by in ((a0 + 0.1, c0 + 0.1), (b0 - 0.1, c0 + 0.1), (a0 + 0.1, d0 - 0.1), (b0 - 0.1, d0 - 0.1)):
                    ring = [P(bx + 0.035 * math.cos(q * math.pi / 3), by + 0.035 * math.sin(q * math.pi / 3), 0.02) for q in range(6)]
                    for q in range(1, 5): G.quad('metal', [ring[0], ring[q], ring[q + 1]], 0x8b9791, out)
        F.quad('milk', [P(w0, y0, -0.025), P(w1, y0, -0.025), P(w1, y1, -0.025), P(w0, y1, -0.025)], MILKD, out)
    side(lambda w, y, o: (s1 + o, w, y), t0, t1, 3, (1, 0, 0)); side(lambda w, y, o: (s0 - o, w, y), t0, t1, 3, (-1, 0, 0))
    side(lambda w, y, o: (w, t1 + o, y), s0, s1, 2, (0, 1, 0)); side(lambda w, y, o: (w, t0 - o, y), s0, s1, 2, (0, -1, 0))
    F.box('metal', s0 - 0.04, s1 + 0.04, t0 - 0.04, t1 + 0.04, y1, y1 + 0.07, CAP); F.box('metal', s0 - 0.03, s1 + 0.03, t0 - 0.03, t1 + 0.03, y0, y0 + 0.05, MILKD)
    F.box('stone', -2.9, 2.1, -5.4, 1.7, 21.2, y0, GRAN2)
    # the cross: the arms' bodies with a raised border, their ends drawn out both ways and hooked back, a ring with the arm and the sword
    tc, yc = -0.87, 41.68; d0, d1 = -0.98, 1.02; edge = dim(MILK, 0.94); deep = dim(MILK, 0.8)
    def arm(tr):
        """tr(along, across) -> (t, y): one arm from the ring out to its end at 2.83."""
        def bx(a0, a1, c0, c1, e0, e1, col, part='milk'):
            (ta, ya), (tb, yb) = tr(a0, c0), tr(a1, c1); F.box(part, e0, e1, min(ta, tb), max(ta, tb), min(ya, yb), max(ya, yb), col, skip='')
        bx(0.9, 2.35, -0.72, 0.72, d0 + 0.16, d1 - 0.16, deep)
        for sg in (-1, 1): bx(0.9, 2.35, sg * 0.72 - (0.2 if sg > 0 else 0), sg * 0.72 + (0.2 if sg < 0 else 0), d0 + 0.02, d1 - 0.02, edge)
        bx(0.9, 2.35, -0.09, 0.09, d0 + 0.08, d1 - 0.08, MILK)
        bx(2.28, 2.83, -1.45, 1.45, d0, d1, MILK)
        for sg in (-1, 1): bx(1.95, 2.28, sg * 1.45 - (0.42 if sg > 0 else 0), sg * 1.45 + (0.42 if sg < 0 else 0), d0, d1, edge)
    arm(lambda a, c: (tc + a, yc + c)); arm(lambda a, c: (tc - a, yc + c)); arm(lambda a, c: (tc + c, yc + 0.34 + a))
    # (the lower arm goes down to the shaft on a stepped foot)
    F.box('milk', d0 + 0.16, d1 - 0.16, tc - 0.72, tc + 0.72, y1 + 0.5, yc - 0.9, deep, skip='')
    for sg in (-1, 1): F.box('milk', d0 + 0.02, d1 - 0.02, tc + sg * 0.62 - 0.1, tc + sg * 0.62 + 0.1, y1 + 0.5, yc - 0.9, edge, skip='')
    F.box('milk', d0 + 0.08, d1 - 0.08, tc - 0.09, tc + 0.09, y1 + 0.5, yc - 0.9, MILK, skip='')
    F.box('milk', d0 - 0.04, d1 + 0.04, tc - 1.18, tc + 1.18, y1 + 0.07, y1 + 0.32, MILK, skip=''); F.box('milk', d0, d1, tc - 0.95, tc + 0.95, y1 + 0.32, y1 + 0.62, edge, skip='')
    for a, b, c, d in ((tc - 2.83, tc - 2.28, yc - 1.45, yc + 1.45), (tc + 2.28, tc + 2.83, yc - 1.45, yc + 1.45), (tc - 1.45, tc + 1.45, yc + 2.62, yc + 3.17)):
        F.box('metal', d0 - 0.02, d1 + 0.02, a - 0.02, b + 0.02, d, d + 0.05, CAP)
    N = 28; at = lambda q, r: (tc + r * math.cos(2 * math.pi * q / N), yc + r * math.sin(2 * math.pi * q / N))
    for sg, face in ((1, d1), (-1, d0)):
        o = (sg, 0, 0); lv = lambda e: face + sg * e
        for q in range(N):
            a, b = q, q + 1; rad = (0, math.cos(2 * math.pi * (q + 0.5) / N), math.sin(2 * math.pi * (q + 0.5) / N)); inn = (0, -rad[1], -rad[2])
            band = lambda r0, e0, r1, e1, col, out: F.quad('milk', [(lv(e0), *at(a, r0)), (lv(e0), *at(b, r0)), (lv(e1), *at(b, r1)), (lv(e1), *at(a, r1))], col, out)
            band(1.4, -0.95, 1.4, 0.1, edge, rad); band(1.4, 0.1, 1.33, 0.17, MILK, (sg, rad[1], rad[2])); band(1.33, 0.17, 1.12, 0.17, MILK, o); band(1.12, 0.17, 1.06, 0.02, deep, inn); band(1.06, 0.02, 0.0001, 0.02, dim(MILK, 0.88), o)
        e = lambda t0_, t1_, a, b, col=MILK: F.box('milk', min(lv(0.0), lv(0.1)), max(lv(0.0), lv(0.1)), min(tc - sg * t0_, tc - sg * t1_), max(tc - sg * t0_, tc - sg * t1_), yc + a, yc + b, col, skip='')
        # (the arm in armour round an E, the sword up along the ring's right)
        def limb(pts, w, col=MILK, h=0.12):
            for (t0_, a), (t1_, b) in zip(pts, pts[1:]):
                dt, dy = t1_ - t0_, b - a; l = math.hypot(dt, dy); nt, ny = -dy / l * w / 2, dt / l * w / 2
                q4 = [(t0_ + nt, a + ny), (t1_ + nt, b + ny), (t1_ - nt, b - ny), (t0_ - nt, a - ny)]
                F.quad('milk', [(lv(h), tc - sg * t, yc + y) for t, y in q4], col, o)
                for (ta, ya), (tb, yb) in zip(q4, q4[1:] + q4[:1]): F.quad('milk', [(lv(0.0), tc - sg * ta, yc + ya), (lv(0.0), tc - sg * tb, yc + yb), (lv(h), tc - sg * tb, yc + yb), (lv(h), tc - sg * ta, yc + ya)], dim(MILK, 0.72), (0, -sg * ((ta + tb) / 2 - (t0_ + t1_) / 2), (ya + yb) / 2 - (a + b) / 2))
        limb([(-0.52, -0.6), (0.12, -0.72), (0.62, -0.32), (0.55, 0.18), (0.18, 0.42)], 0.26); limb([(0.2, 0.72), (0.34, -0.1), (0.72, -0.62)], 0.09, h=0.16)
        e(-0.62, -0.46, -0.36, 0.52); [e(-0.62, 0.0, y - 0.07, y + 0.07) for y in (-0.3, 0.08, 0.46)]


# ---------------------------------------------------------------- the terrace, its walls, the pits
def terrace():
    k, f = Site(seed=11), Site(seed=12); K['terrace'], K['terrace_fine'] = k, f; F, G = Frame(k), Frame(f); th = math.atan2(A[1], A[0])
    st = lambda x, z: ((x - C0[0]) * A[0] + (z - C0[1]) * A[1], (x - C0[0]) * D[0] + (z - C0[1]) * D[1])
    slab = lambda x, z: (lambda p: (p[1] / 3.0, p[0] / 1.5))(st(x, z))                              # (long dark slabs, 90 by 45 cm, laid along the front)
    gran = lambda x, z: dim(GRAN, tone(x, z, 0.3, 0.13, 5)); cell = (2.4, 2.4, M(0, 0)[0] * A[0] + M(0, 0)[1] * A[1], M(0, 0)[0] * D[0] + M(0, 0)[1] * D[1])
    lawn = Polygon(MM(*LAWNP)); ways = unary_union([LineString(MM((3, 19.2), q)).buffer(0.36, cap_style=2) for q in ((6.8, 21.1), (-3.2, 22.7), (1.7, 10.4))])
    bench = Polygon(MM(*BENCHL)); plinth = Polygon(MM((-2.9, -5.4), (2.1, -5.4), (2.1, 1.7), (-2.9, 1.7)))
    main = R['terrace'].p.difference(unary_union([lawn.difference(ways), bench, plinth, R['low'].p, R['low2'].p, R['stop'].p]))
    k.floor('slabs', main, R['terrace'].y, gran, cell, uv=slab, turn=th)
    for n in ('low', 'low2'): k.floor('slabs', R[n].p.difference(bench), R[n].y, lambda x, z: dim(GRAN, 0.94 * tone(x, z, 0.3, 0.13, 5)), cell, uv=slab, turn=th)
    k.block('stone', MM(*BENCHL), 21.1, lambda x, z: 21.8 + 0.4 * max(0, (st(x, z)[1] - 23.7) / 13.3), GRAN2, topcol=dim(GRAN2, 1.15), step=3)
    k.block('stone', MM((-3.15, -12.6), (14.2, -12.6), (14.2, -12.05), (-3.15, -12.05)), 21.15, 21.7, GRAN2, topcol=dim(GRAN2, 1.15), step=3)
    # the memorial wall: granite plates a hair apart, the darker field to the right of the column, the letters
    for i in range(16):
        t0 = -13.0 + i * 1.5; c = dim(WALLD if t0 < -4.2 else GRAN2, 1 + 0.07 * noise.noise(Vector((i * 1.7, 3, 1))))
        F.box('stone', -3.45, -3.15 + (0.004 if i % 2 else 0), t0 + 0.006, t0 + 1.494, 20.9, 25.24, c, skip='bt')
    F.box('stone', -3.47, -3.13, -13.02, 11.02, 25.24, 25.27, dim(GRAN2, 1.25)); F.box('stone', -3.42, -3.18, -13.0, 11.0, 20.9, 25.23, dim(WALLD, 0.6), skip='bt')
    w = text(F, 'lamp', 'EESTI VABADUSSÕDA', 0.42, 10.5, 24.28, -3.14, 0xd8dcda); text(F, 'lamp', '1918 · 1920', 0.27, 10.5 - w * 0.56, 23.72, -3.14, 0xc6cbc9)
    # the way up behind it, with a rail along its edge
    k.floor('slabs', R['path'].p, R['path'].y, lambda x, z: dim(TOPS, 0.86 * tone(x, z, 0.3, 0.1, 2)), (3.6, 3.6, cell[2], cell[3]), uv=slab, turn=th)
    k.wall('stone', M(-3.3, 11.0), M(-3.3, 39.0), 21.0, lambda x, z: R['path'].y(x, z), GRAN2, A, 3.0)
    # the walls over the pits: white limestone in courses, great pale slabs on top
    N1 = MM((14.6, -9), (18, -9), (18, -15.6), (14.6, -15.6)); kw = dict(top='flags', topcol=TOPS, cell=(3.0, 3.0, *cell[2:]), turn=th)
    k.block('ashlar', N1, lambda x, z: 14.3 if st(x, z)[0] > 17 else 20.2, 22.26, LIME, **kw)
    k.block('ashlar', MM((14.6, -15.6), (18, -15.6), (18, -19), (14.6, -19)), lambda x, z: 14.3 if st(x, z)[0] > 17 else 19.8, 20.89, LIME, **kw)
    k.block('ashlar', MM((14.6, -19), (18, -19), (18, -23.4), (14.6, -23.0)), lambda x, z: 14.3 if st(x, z)[0] > 17 else 19.6, 20.31, LIME, **kw)
    S1 = list(R['stop'].p.exterior.coords)[:-1]
    def foot(x, z):
        s, t = st(x, z)
        if s > 17.5 and t < 24.5: return 14.6
        q = Polygon(R['stop'].p.exterior).exterior.distance; on = LineString([(-5822.96, 3330.9), (-5834.2, 3338.3), (-5854.2, 3350.8)]).distance(LineString([(x, z), (x + 0.001, z)])) < 0.05
        return (12.7 if x > -5833 else 18.7) if on else 21.0
    k.block('ashlar', S1, foot, 22.26, LIME, **kw)
    # the stairs: twenty of them, cheeks of concrete down into the pits, a landing of rose tiles before them
    n = 20; run = 6.99 / n; k.steps('stone', R['stairs'].p, M(18.07, 0), A, [run * i for i in range(n + 1)][1:], [21.24 - 3.16 * i / n for i in range(n + 1)], STEPS, dim(STEPS, 0.62), skirt=0, cut=4.0)
    ramp = lambda x, z: max(18.0, 21.24 - 3.16 * (st(x, z)[0] - 18.07) / 6.99 + 0.02); low = lambda y: (lambda x, z: y)
    for t, e, y in ((-9.0, (-5806.4, 3300.15), 14.3), (7.0, (-5806.4, 3316.9), 14.6)):
        k.wall('concrete', M(18.0, t), M(25.06, t), y, ramp, LIMED, (D[0] * t, D[1] * t), 0.7); k.wall('concrete', M(25.06, t), e, y, lambda x, z: sq_y(x, z), LIMED, (D[0] * t, D[1] * t))
        # its rail: steel posts, sheets of glass, a line of light at their foot
        sg = 1 if t > 0 else -1; P = lambda s, h: (*M(s, t - sg * 0.12), (21.24 - 3.16 * max(0, s - 18.07) / 6.99 if s < 25.06 else 18.05) + h)
        for i in range(8):
            s0, s1 = 18.1 + i * 1.0, 19.02 + i * 1.0
            f.rod('metal', P(s0, 0), P(s0, 1.05), 0.05, 0.05, IRON)
            f.face('milk', [f.q(*P(s0 + 0.05, 0.14)), f.q(*P(s1, 0.14)), f.q(*P(s1, 0.98)), f.q(*P(s0 + 0.05, 0.98))], 0xa9c0c0, (D[0] * -sg, D[1] * -sg, 0)); f.face('milk', [f.q(*P(s0 + 0.05, 0.14)), f.q(*P(s1, 0.14)), f.q(*P(s1, 0.98)), f.q(*P(s0 + 0.05, 0.98))], 0xa9c0c0, (D[0] * sg, D[1] * sg, 0))
        for h, w, c, part in ((1.07, 0.06, STEEL, 'metal'), (0.1, 0.05, 0xffe3d2, 'lamp')):
            f.rod(part, P(18.0, h), P(25.06, h), w, w, c); f.rod(part, P(25.06, h), P(26.1, h), w, w, c)
        f.rod('metal', P(26.1, 0), P(26.1, 1.07), 0.05, 0.05, IRON)
    land = Polygon([(-5801.3, 3314.6), (-5805.8, 3317.0), (-5806.4, 3316.9), M(25.06, 7), M(25.06, -9), (-5806.4, 3300.15), (-5806.4, 3288.0), (-5801.2, 3288.0)])
    k.floor('slabs', Polygon([M(25.06, 7), M(25.06, -9), (-5806.4, 3300.15), (-5803.3, 3300.9), (-5801.6, 3314.6), (-5805.8, 3317.0), (-5806.4, 3316.9)]), sq_y, lambda x, z: dim(PINK, tone(x, z, 0.4, 0.08, 8)), (2.4, 2.4, *cell[2:]), turn=th)
    # the pits: the moat's cobbles, the old wall between them on its buttresses
    k.floor('cobbles', R['npit'].p, 14.42, lambda x, z: dim(0x8f8a80, tone(x, z, 0.5, 0.16, 4)), (3, 3, 0, 0)); k.floor('cobbles', R['spit'].p, 14.75, lambda x, z: dim(0x8a8672, tone(x, z, 0.5, 0.2, 4)), (3, 3, 0, 0))
    k.floor('cobbles', R['opit'].p, R['opit'].y, lambda x, z: dim(0x858575, tone(x, z, 0.5, 0.2, 4)), (3, 3, 0, 0))
    O1, O2, O3, O4 = (-5806.4, 3318.6), (-5806.4, 3320.2), (-5822.96, 3330.9), (-5822.1, 3328.7)
    k.block('rubble', [O1, O2, O3, O4], lambda x, z: 12.7 if LineString([O2, O3]).distance(LineString([(x, z), (x, z + 0.001)])) < 0.3 else 14.6, 16.99, LIME2, top='flags', topcol=TOPS, skip=(), cell=(3, 3, 0, 0))
    for q in (0.24, 0.55, 0.86):
        x, z = O1[0] + (O4[0] - O1[0]) * q, O1[1] + (O4[1] - O1[1]) * q; u = (0.841, -0.541); n_ = (-0.541, -0.841)
        k.block('rubble', [(x + u[0] * a + n_[0] * b, z + u[1] * a + n_[1] * b) for a, b in ((-0.6, 0), (0.6, 0), (0.6, 1.2), (-0.6, 1.2))], 14.6, lambda x_, z_, x=x, z=z: 16.6 - 0.5 * ((x_ - x) * n_[0] + (z_ - z) * n_[1]), dim(LIME2, 0.94), top='flags', topcol=TOPS)
    # the pits' outer sides and, over them, the long limestone benches on zigzag legs of steel
    k.wall('rubble', (-5806.4, 3300.15), (-5806.4, 3287.2), 14.3, sq_y, LIME2, (-1, 0)); k.wall('rubble', (-5806.4, 3316.9), (-5806.4, 3327.5), 12.7, sq_y, LIME2, (-1, 0)); k.wall('rubble', (-5806.4, 3327.5), (-5832.4, 3342.5), 12.7, sq_y, LIME2, (-0.5, -0.866))
    k.wall('rubble', (-5806.4, 3287.2), M(18, -20.2), 14.3, 18.6, LIME2, (0, 1)); k.wall('rubble', (-5832.4, 3342.5), (-5834.2, 3338.3), 17.9, 19.0, LIME2, (0.92, -0.39))
    u = (-0.8661, 0.4998); n_ = (0.4998, 0.8661)
    for a, b, o, y0, y1 in (((-5806.45, 3300.1), (-5806.45, 3286.6), (1, 0), 18.91, 18.91), ((-5806.45, 3317.2), (-5806.45, 3327.9), (1, 0), 18.98, 19.18), ((-5806.3, 3327.6), (-5832.5, 3342.72), n_, 19.17, 20.04)):
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); at = lambda q, v: (a[0] + d[0] * q + o[0] * v, a[1] + d[1] * q + o[1] * v); top = lambda x, z: y0 + (y1 - y0) * ((x - a[0]) * d[0] + (z - a[1]) * d[1]) / L
        n = round(L / 3)
        for i in range(n): k.block('ashlar', [at(L * i / n + 0.01, -0.05), at(L * (i + 1) / n - 0.01, -0.05), at(L * (i + 1) / n - 0.01, 1.05), at(L * i / n + 0.01, 1.05)], lambda x, z: top(x, z) - 0.42, top, BEIGE, under=True, foot=0.96)
        k.block('concrete', [at(0, 0), at(L, 0), at(L, 0.3), at(0, 0.3)], lambda x, z: sq_y(x, z) - 0.1, lambda x, z: top(x, z) - 0.4, 0x6c6a66, skip=(), foot=0.7)
        q = 0.2
        while q < L - 0.5:
            for i in range(2):
                a0, a1 = at(q + i * 0.26, 0.92), at(q + 0.26 + i * 0.26, 0.92); ya, yb = (sq_y(*a0), top(*a1) - 0.42) if i == 0 else (top(*a0) - 0.42, sq_y(*a1)); f.rod('metal', (*a0, ya), (*a1, yb), 0.05, 0.05, IRON, 'az')
            q += 0.62
    # the bed under the hill's stairs
    k.floor('grit', R['bed'].p, R['bed'].y, lambda x, z: dim(SOIL, tone(x, z, 0.7, 0.16, 6)), (2.4, 2.4, *cell[2:]), turn=th)
    k.wall('ashlar', M(-2.9, -12.6), M(14.6, -12.6), 21.0, lambda x, z: max(21.72, R['bed'].y(x, z) + 0.1), LIME2, D)


# ---------------------------------------------------------------- the stairs up Harju hill, their piers and vases
VASES = []
def harju():
    k, f = Site(seed=13), Site(seed=14); K['harju'] = k
    for i, (a, b, ya, yb) in enumerate(FLIGHTS):
        n = round((yb - ya) / 0.155); run = (b - a) / n
        k.steps('stone', Polygon([H(a - 0.02, -2.15), H(b, -2.15), H(b, 2.15), H(a - 0.02, 2.15)]), H(a, 0), HU, [run * (j + 0.001) for j in range(n)], [ya, *[ya + (yb - ya) * (j + 1) / n for j in range(n)]], 0xb0a49b, 0x877e78, skirt=0, cut=2.2)
    for a, b, y in ((3.4, 7.2, 19.67), (9.5, 13.0, 21.01), (15.1, 19.3, 22.06), (21.1, 24.4, 23.08)): k.floor('pavers', Polygon([H(a, -2.15), H(b, -2.15), H(b, 2.15), H(a, 2.15)]), y, 0xb9a49a, (2.2, 2.2, 0, 0))
    # walls of pale limestone up both sides, stepped with the flights, a pier with a bronze vase by each landing
    LV = [(-0.3, 3.0, 20.35), (3.0, 7.6, 20.55), (7.6, 12.9, 21.95), (12.9, 18.6, 22.95), (18.6, 24.6, 23.95)]; piers = [(0.0, 22.71 - 1.55), (6.35, 23.17 - 1.3), (11.9, 24.18 - 1.3), (18.0, 25.14 - 1.3), (23.6, 25.82 - 1.3)]
    for sg in (-1, 1):
        for a, b, y in LV: k.block('ashlar', [H(a, sg * 2.15), H(b, sg * 2.15), H(b, sg * 2.65), H(a, sg * 2.65)], lambda x, z: min(17.7, 30) if sg > 0 and ((x - HS0[0]) * HU[0] + (z - HS0[1]) * HU[1]) < 1 else 18.6, y, LIME, top='flags', topcol=TOPS, step=1.6)
        for i, (l, y) in enumerate(piers):
            c = lambda h: [H(l + a * h, sg * 2.4 + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            k.block('ashlar', c(0.48), 17.6, y - 0.16, LIME, foot=0.8); k.block('ashlar', c(0.56), y - 0.16, y, dim(LIME, 1.03), under=True)
            x, z = H(l, sg * 2.4); VASES.append([round(x, 2), round(y, 2), round(z, 2), 1 if i == 0 else 0])


# ---------------------------------------------------------------- the square
COBS = [(-5801.2, 3288.0), (-5795.4, 3288.0), (-5794.15, 3386.0), (-5801.9, 3385.0)]
ZIG = [[(-5781.5, 3302.0), (-5752.7, 3330.4), (-5748.0, 3320.2), (-5747.6, 3323.3), (-5752.6, 3333.4), (-5781.6, 3305.1), (-5794.9, 3313.5), (-5795.0, 3310.6)], [(-5801.3, 3314.6), (-5801.3, 3317.6), (-5806.4, 3320.7), (-5806.4, 3316.9), (-5805.8, 3317.0)]]


def square():
    k = Site(seed=15); K['square'] = k; whole = R['square'].p; cob = Polygon(COBS).intersection(whole); zig = unary_union([Polygon(q).buffer(0) for q in ZIG]).intersection(whole).difference(cob)
    land = Polygon([M(25.06, 7), M(25.06, -9), (-5806.4, 3300.15), (-5803.3, 3300.9), (-5801.6, 3314.6), (-5805.8, 3317.0), (-5806.4, 3316.9)]).buffer(0)
    panels = whole.difference(unary_union([cob, zig, land, rect(-5760.0, 3283.5, -5744.4, 3288.2)]))
    k.floor('panels', panels, sq_y, lambda x, z: dim(PANEL, tone(x, z, 0.17, 0.07, 1)), (2.5, 3.0, -5800.0 + 0.49 - 0.0, 3300.0 + 1.94), uv=lambda x, z: ((x + 5800.0 - 0.49) * 1.2, z - 3301.94))
    k.floor('setts', cob, sq_y, lambda x, z: dim(mixed(COBB, 0xa9a6a2, max(0, min(1, 0.5 + noise.noise(Vector((x * 0.8, z * 0.8, 2)))))), tone(x, z, 0.4, 0.08, 3)), (2.8, 3.2, -5801.2, 3288.0))
    k.floor('setts', zig, sq_y, lambda x, z: dim(GSETT, tone(x, z, 0.4, 0.1, 3)), (3.0, 3.0, 0, 0))
    k.floor('pavers', R['estrip'].p.difference(rect(-5760.0, 3283.5, -5744.4, 3288.2)), R['estrip'].y, lambda x, z: dim(0x8d8582, tone(x, z, 0.3, 0.1, 3)), (4.2, 3.0, -5747.6, 3288.0))
    k.floor('pavers', R['sstrip'].p, R['sstrip'].y, lambda x, z: dim(0xa39d99, tone(x, z, 0.3, 0.08, 3)), (3.0, 4.0, 0, 0))
    # the low limestone bench at its south-west corner, three blocks to sit on, the way down under the square
    k.block('ashlar', [(-5816.9, 3374.6), (-5804.7, 3369.2), (-5804.2, 3370.3), (-5816.4, 3375.7)], 18.4, 19.45, BEIGE, foot=0.85)
    for x, z, a in ((-5807.1, 3350.6, 0.1), (-5812.1, 3353.5, 0.1), (-5817.0, 3350.8, 0.2)):
        c, s = math.sin(a), math.cos(a); k.block('ashlar', [(x + c * u + s * v, z + s * u - c * v) for u, v in ((-1.15, -0.3), (1.15, -0.3), (1.15, 0.3), (-1.15, 0.3))], lambda x, z: sq_y(x, z) - 0.05, lambda x, z: sq_y(x, z) + 0.46, BEIGE)
    B = (-5759.8, -5744.6, 3283.6, 3288.2); y0, y1 = 17.1, 17.72
    k.block('ashlar', [(B[0], B[2]), (-5752.9, B[2]), (-5752.9, B[3]), (B[0], B[3])], y0, y1, BEIGE)
    k.block('ashlar', [(-5752.9, B[2]), (B[1], B[2]), (B[1], 3284.9), (-5752.9, 3284.9)], lambda x, z: 14.0 if z > 3284 else y0, y1, BEIGE); k.block('ashlar', [(-5752.9, 3287.0), (B[1], 3287.0), (B[1], B[3]), (-5752.9, B[3])], lambda x, z: 14.0 if z < 3288 else y0, lambda x, z: 17.36 if x > -5746.0 else y1, BEIGE)
    k.steps('stone', R['lift'].p, (-5752.9, 3286.0), (1, 0), [0.6 + 0.4 * i for i in range(19)], [14.35 + 2.97 * i / 19 for i in range(20)], 0x9a948c, skirt=0)
    k.wall('stone', (-5752.9, 3284.9), (-5752.9, 3287.0), 14.2, 17.7, 0x3a3d42, (1, 0))


# ---------------------------------------------------------------- the amphitheatre
def amph():
    k, f = Site(seed=16), Site(seed=17); K['amph'], K['amph_fine'] = k, f
    n = 38; k.steps('concrete', R['facetw'].p, (-5780.0, 3358.1), AW, [19.3 * (i + 1) / n for i in range(n)], [17.67 - 4.12 * i / n for i in range(n + 1)], 0xc9cdcb, 0x9fa4a3, skirt=0.5, cut=5.0)
    D0 = [(z - 3350.35) * AE[1] for z, _ in SEATS]; k.steps('ashlar', R['facete'].p, (-5752.0, 3350.35), AE, D0, [17.23, *[y for _, y in SEATS]], SEAT, dim(SEAT, 0.72), skirt=0.6, cut=4.0)
    k.floor('panels', R['pitf'].p, 13.52, lambda x, z: dim(0xc4c2bb, tone(x, z, 0.2, 0.08, 1)), (3, 3, 0, 0), uv=lambda x, z: (x * 1.2, z))
    kw = dict(top='flags', topcol=BEIGE, foot=0.8)
    k.block('concrete', [(-5794.4, 3363.4), (-5793.4, 3363.4), (-5793.4, 3386.9), (-5794.4, 3386.9)], lambda x, z: 13.3 if x > -5794 else 17.9, 18.92, BEIGE, **kw)
    k.block('concrete', [(-5748.0, 3347.2), (-5747.0, 3347.2), (-5746.9, 3393.4), (-5747.9, 3393.4)], lambda x, z: 13.3 if x < -5747.5 else 17.0, 18.35, BEIGE, **kw)
    a, b = (-5793.4, 3385.9), (-5747.9, 3392.1); k.block('concrete', [a, b, (b[0], b[1] + 1.0), (a[0], a[1] + 1.0)], lambda x, z: 13.3 if z < 3385.95 + (x + 5793.4) * 0.1363 + 0.5 else 17.8, 18.4, BEIGE, **kw)
    # (a screen of blue glass along the street, on steel posts)
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = 20
    for i in range(n):
        p, q = [(a[0] + d[0] * L * (i + e) / n, a[1] + d[1] * L * (i + e) / n + 0.5) for e in (0.03, 0.97)]
        for o in ((0.135, -1), (-0.135, 1)): k.face('glass', [k.q(*p, 18.55), k.q(*q, 18.55), k.q(*q, 20.8), k.q(*p, 20.8)], 0x6f93ab, (*o, 0))
        f.rod('metal', (a[0] + d[0] * L * i / n, a[1] + d[1] * L * i / n + 0.5, 18.4), (a[0] + d[0] * L * i / n, a[1] + d[1] * L * i / n + 0.5, 20.9), 0.07, 0.07, IRON)
    k.rod('metal', (a[0], a[1] + 0.5, 20.86), (b[0], b[1] + 0.5, 20.86), 0.08, 0.08, IRON)


# ---------------------------------------------------------------- the bastion's wall and the bank behind it
def bastion():
    k = Site(BORG, seed=18); K['bastion'] = k; edge = back(-0.4)
    top = [h[0] for _, h, _ in BANK]; foot = [y for _, _, y in BANK]
    for i in range(len(BLINE) - 1):
        a, b = edge[i], edge[i + 1]; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (d[1], -d[0]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); c = back(3)[i]; e = back(3)[i + 1]
        if (m[0] - (c[0] + e[0]) / 2) * n[0] + (m[1] - (c[1] + e[1]) / 2) * n[1] < 0: n = (-n[0], -n[1])
        f = lambda T: (lambda x, z: T[i] + (T[i + 1] - T[i]) * max(0, min(1, ((x - a[0]) * d[0] + (z - a[1]) * d[1]) / L)))
        k.wall('rubble', a, b, lambda x, z: f(foot)(x, z) - 0.4, lambda x, z: f(top)(x, z) + 0.12, LIME2, n, 3.0, 0.78, lean=0.95 if top[i] - foot[i] > 7 else 0.45)
        k.wall('rubble', b, a, lambda x, z: f(top)(x, z) - 0.6, lambda x, z: f(top)(x, z) + 0.12, LIME2, (-n[0], -n[1]), 3.0)       # (its back edge, a hand over the grass)
        for (o0, h0), (o1, h1) in zip(enumerate(BANKO), list(enumerate(BANKO))[1:]):
            P, Q = back(h0), back(h1); r = max(1, round(L / 5))
            for j in range(r):
                u, v = j / r, (j + 1) / r; g = lambda S, w: (S[i][0] + (S[i + 1][0] - S[i][0]) * w, S[i][1] + (S[i + 1][1] - S[i][1]) * w); hh = lambda o, w: BANK[i][1][o] * (1 - w) + BANK[i + 1][1][o] * w
                q = [(*g(P, u), hh(o0, u)), (*g(P, v), hh(o0, v)), (*g(Q, v), hh(o1, v)), (*g(Q, u), hh(o1, u))]
                k.face('lawn', [k.q(*p) for p in q], lambda x, z, y: dim(LAWN, tone(x, z, 0.3, 0.12, 9)), (0, 0, 1), uv=[(p[0], p[1]) for p in q])


# ---------------------------------------------------------------- what stands on it in copies: masts, flags, vases, boulders
def things():
    # a lamp mast 18 m high, its arm two thin beams drawn apart to a frame round the lamp, 9.4 m out over the square (-x)
    k, f = Kit(0.0, 21), Kit(0.0, 22); K['mast'], K['mast_fine'] = k, f; top = 17.95
    for (y0, a), (y1, b) in zip(((-0.2, 0.21), (6, 0.19), (12, 0.165)), ((6, 0.19), (12, 0.165), (top, 0.145))):
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = lambda q, r, y: (sx * r - sz * q * r, sz * r + sx * q * r, y); k.face('metal', [P(-1, a, y0), P(1, a, y0), P(1, b, y1), P(-1, b, y1)], lambda u, v, y: dim(STEEL, 0.78 + 0.22 * min(1, max(0, y) / 3)), (sx, sz, 0))
    k.box('metal', -0.17, 0.17, -0.17, 0.17, top - 0.02, top + 0.2, STEEL)
    k.bar('metal', (0.1, 0, top + 0.12), (-1.6, 0, top + 0.14), 0.34, 0.16, STEEL)
    for sg in (-1, 1): k.bar('metal', (-1.5, sg * 0.1, top + 0.14), (-9.45, sg * 0.48, top + 0.24), 0.1, 0.14, STEEL)
    for u in (-9.4, -7.85): k.bar('metal', (u, -0.45, top + 0.235), (u, 0.45, top + 0.235), 0.12, 0.14, STEEL)
    k.box('metal', -9.3, -7.95, -0.4, 0.4, top + 0.2, top + 0.34, IRON, skip=''); k.face('lamp', [(-9.2, -0.33, top + 0.19), (-8.05, -0.33, top + 0.19), (-8.05, 0.33, top + 0.19), (-9.2, 0.33, top + 0.19)], LAMPW, (0, 0, -1), True)
    f.box('metal', -0.62, -0.36, -0.13, 0.13, -0.1, 2.5, 0xe6e8e6); f.box('metal', -0.36, -0.2, -0.05, 0.05, 1.8, 1.95, IRON)
    for y in (4.2, 7.4): f.bar('metal', (0, -0.75, y), (0, 0.75, y), 0.05, 0.05, IRON); [f.box('metal', -0.16, 0.16, s * 0.72 - 0.12, s * 0.72 + 0.12, y, y + 0.34, IRON, skip='') for s in (-1, 1)]
    for a in range(4):
        c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); f.box('metal', c * 0.26 - 0.03, c * 0.26 + 0.03, s * 0.26 - 0.03, s * 0.26 + 0.03, -0.05, 0.12, IRON)
    # a white pole with the flag hanging from it in folds, a little open to the wind
    k = Kit(0.0, 23); K['flag'] = k; k.lathe('metal', 0, 0, [(0.075, -0.1), (0.05, 8.9), (0.075, 8.95), (0.06, 9.05), (0.0001, 9.1)], 0xf1f1ee, 7)
    n = 9; hang = lambda i, w: (lambda q: (0.06 + 0.95 * q, 0.17 * math.sin(q * 9.0) * (0.35 + q) * (0.5 + 0.5 * w), -0.95 * q * q - 0.12 * math.sin(q * 5)))(i / n)
    for j, c in enumerate((0x3f86cf, 0x1f2126, 0xf5f4ee)):
        for i in range(n):
            P = lambda i, w: (lambda p: (p[0] * (1 - 0.12 * w), p[1], 8.75 - 2.35 * w + p[2]))(hang(i, w)); w0, w1 = j / 3, (j + 1) / 3
            k.face('sheet', [P(i, w1), P(i + 1, w1), P(i + 1, w0), P(i, w0)], lambda u, v, y: dim(c, 0.92 + 0.5 * v), (0, 1, 0))
    # the vases: green bronze, a lid with a knob and two drooping handles; and the lamp that stands on the first piers
    k = Kit(0.0, 24); K['vase'] = k
    k.lathe('metal', 0, 0, [(0.3, 0), (0.3, 0.08), (0.12, 0.16), (0.1, 0.24), (0.2, 0.34), (0.37, 0.56), (0.41, 0.72), (0.36, 0.84), (0.24, 0.92), (0.33, 0.98), (0.33, 1.03), (0.2, 1.12), (0.08, 1.18), (0.1, 1.25), (0.0001, 1.32)], BRONZE, 12)
    for s in (-1, 1): k.tube('metal', [(s * 0.3, 0, 0.95), (s * 0.5, 0, 0.95), (s * 0.53, 0, 0.75), (s * 0.4, 0, 0.55)], 0.035, dim(BRONZE, 0.85), 5)
    k = Kit(0.0, 25); K['lantern'] = k
    k.lathe('metal', 0, 0, [(0.26, 0), (0.26, 0.1), (0.1, 0.2), (0.07, 0.4), (0.05, 1.7), (0.1, 1.76), (0.05, 1.84)], BRONZE, 8); k.lathe('lamp', 0, 0, [(0.05, 1.84), (0.2, 2.0), (0.23, 2.16), (0.18, 2.32), (0.08, 2.4)], LAMPW, 10); k.lathe('metal', 0, 0, [(0.2, 2.38), (0.06, 2.5), (0.0001, 2.62)], BRONZE, 8)
    # granite boulders in a row between the square and the parking
    k = Kit(0.0, 26); K['boulder'] = k; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5); ob = bpy.context.object
    for v in ob.data.vertices:
        p = v.co; g = 1 + 0.28 * noise.noise(p * 1.7 + Vector((3, 1, 2))) + 0.08 * noise.noise(p * 5); v.co = Vector((p.x * g * 1.15, p.y * g * 0.9, max(-0.12, p.z * g * 0.85 + 0.26)))
    ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons)); k.mesh('stone', ob, lambda u, v, y: dim(mixed(STONEG, 0xb59a90, 0.5 + 0.5 * noise.noise(Vector((u * 3, v * 3, y * 3)))), 0.75 + 0.4 * min(1, max(0, y) / 0.5)))
    bpy.data.objects.remove(ob)


# ---------------------------------------------------------------- what the game asks of it
MASTS = [(-5745.35, 3294.3), (-5745.3, 3306.4), (-5745.25, 3318.3), (-5745.25, 3330.3), (-5745.25, 3342.3), (-5745.25, 3354.4), (-5745.1, 3366.3), (-5744.9, 3378.3), (-5744.7, 3390.3)]
FLAGS = [(-5818.55, 3295.0), (-5820.75, 3294.3), (-5822.95, 3293.6), (-5825.15, 3292.9), (-5827.35, 3292.2), (-5829.55, 3291.5)]
BOULD = [(-5822.6, 3365.2), (-5823.1, 3362.8), (-5823.9, 3360.0), (-5824.9, 3357.2), (-5826.2, 3354.6), (-5827.4, 3351.8), (-5828.5, 3349.4), (-5829.6, 3347.2), (-5830.8, 3344.8)]


def nodes():
    """The map's points under the floors, taken below them: each the lowest of the floors within reach of the four squares it is
    a corner of. A point outside every floor keeps its height unless a floor that near lies far under it (a pit's edge)."""
    from shapely.prepared import prep
    RES, GX, GZ = 2, (-6044, -5736), (3240, 3400); w, h = (GX[1] - GX[0]) // RES + 1, (GZ[1] - GZ[0]) // RES + 1; out = np.full((h, w), -1, np.int32)
    low = [(prep(r.p), r.p.bounds, r) for r in REG]
    # (before the bastion's wall the ground is level to it; behind its edge the bank's own strip)
    FO = back(-1.35); front = [Polygon([FO[i], FO[i + 1], back(-6)[i + 1], back(-6)[i]]) for i in range(len(BLINE) - 1)]
    par = Polygon([(-5834.2, 3338.3), (-5854.2, 3350.8), (-5851.0, 3356.0), (-5830.5, 3343.5)])
    zone = [Polygon([back(-1.35)[i], back(-1.35)[i + 1], back(5.9)[i + 1], back(5.9)[i]]) for i in range(len(BLINE) - 1)]
    off = [(a, b) for a in np.arange(-1.98, 1.99, 0.44) for b in np.arange(-1.98, 1.99, 0.44)]
    from shapely.geometry import Point
    F = [(prep(g), g.bounds, i) for i, g in enumerate(front)] ; Zz = [(prep(g), g.bounds, i) for i, g in enumerate(zone)]; pp = prep(par)
    inb = lambda b, x, z, m=2: b[0] - m <= x <= b[2] + m and b[1] - m <= z <= b[3] + m
    for r in range(h):
        for c in range(w):
            x, z = GX[0] + c * RES, GZ[0] + r * RES; g = ground(x, z); best = None; inside = False
            near = [q for q in low if inb(q[1], x, z)]; nf = [q for q in F if inb(q[1], x, z)]; nz = [q for q in Zz if inb(q[1], x, z)]; npar = inb(par.bounds, x, z)
            if not (near or nf or nz or npar): continue
            for a, b in off:
                p = Point(x + a, z + b)
                hit = next((q[2] for q in near if q[0].contains(p)), None)
                if hit: y = hit.y(p.x, p.y) - hit.sink
                elif any(q[0].contains(p) for q in nf): i = next(q[2] for q in nf if q[0].contains(p)); y = min(BANK[i][2], BANK[i + 1][2]) - 0.0
                elif npar and pp.contains(p): y = 19.03
                else: continue
                best = y if best is None else min(best, y)
            p = Point(x, z); inside = any(q[0].contains(p) for q in near)
            if best is None:
                i = next((q[2] for q in nz if q[0].contains(p)), None)
                if i is not None: best = g - 0.25; inside = True                         # (under the bank's own strip)
            if best is None or (not inside and best > g - 0.3): continue
            if not inside and any(q[0].contains(p) for q in nf): best = max(best, min(g, best + 0.4))
            out[r, c] = round((min(best, g) if inside or best < g else g) * 100)
    print('nodes', int((out >= 0).sum()), 'of', out.size)
    # (squares of 32 by 32 that have any)
    return dict(x=GX[0], z=GZ[0], w=w, h=h, d=base64.b64encode(np.where(out < 0, 0, out).astype('<u2').tobytes()).decode())


def plan():
    r2 = lambda v, n=2: round(float(v), n); walls = []
    def wall(a, b, half, top): walls.append([r2(a[0]), r2(a[1]), r2(b[0]), r2(b[1]), half, r2(top)])
    # what a car meets below its top: each a line with half its thickness
    wall(M(-3.3, -13), M(-3.3, 11), 0.15, 25.24); wall(M(-3.38, 11), M(-3.38, 36), 0.08, 24.4)
    wall(M(17.6, -9), M(17.6, -15.6), 0.4, 22.2); wall(M(15.0, -9), M(15.0, -15.6), 0.4, 22.2); wall(M(14.6, -9.35), M(18, -9.35), 0.3, 22.2); wall(M(17.6, -15.6), M(17.6, -19), 0.4, 20.8); wall(M(17.6, -19), M(17.6, -20.4), 0.4, 20.2); wall(M(16.3, -19), M(16.3, -23), 1.6, 20.2)
    wall(M(17.6, 7), M(17.6, 25.3), 0.4, 22.2); wall(M(14.9, 7), M(14.9, 24.2), 0.4, 22.2); wall(M(14.5, 7.35), M(18, 7.35), 0.3, 22.2)
    W = [(-5822.96, 3330.9), (-5834.2, 3338.3), (-5854.2, 3350.8)]
    for a, b in zip(W, W[1:]): d = math.dist(a, b); n = ((b[1] - a[1]) / d * 0.35, -(b[0] - a[0]) / d * 0.35); n = n if n[1] < 0 else (-n[0], -n[1]); wall((a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), 0.35, 22.2)
    wall(M(14.85, 24.3), M(2.7, 38.4), 0.35, 21.95)
    for t in (-8.85, 6.85): wall(M(18.0, t), M(26.1, t), 0.1, 22.4)                                   # (the stairs' rails)
    for a, b, y in (((-5805.9, 3300.0), (-5805.9, 3286.6), 18.85), ((-5805.9, 3317.2), (-5805.9, 3327.6), 18.95), ((-5806.05, 3328.05), (-5832.2, 3343.2), 19.6)): wall(a, b, 0.5, y)
    wall((-5807.0, 3319.4), (-5822.0, 3329.1), 0.75, 16.9); wall(M(18.0, -9.1), (-5806.4, 3300.05), 0.1, 17.9); wall(M(18.0, 7.1), (-5806.4, 3317.0), 0.1, 17.9)
    wall(M(11.6, 10.2), M(11.6, 23.9), 0.4, 22.15); wall(M(11.6, 23.9), M(0.65, 36.75), 0.35, 22.4); wall(M(-3, -12.33), M(14.2, -12.33), 0.28, 22.1)      # (the benches along the pits, met higher than they are, or a car climbs by them over the wall behind)
    wall((-5793.9, 3363.4), (-5793.9, 3386.9), 0.5, 18.88); wall((-5747.5, 3347.2), (-5747.4, 3393.4), 0.5, 18.3); wall((-5793.4, 3386.4), (-5747.9, 3392.6), 0.5, 20.8)
    for sg in (-1, 1):
        for a, b, y in ((-0.3, 7.6, 20.4), (7.6, 12.9, 21.9), (12.9, 18.6, 22.9), (18.6, 24.6, 23.9)): wall(H(a, sg * 2.4), H(b, sg * 2.4), 0.27, y)
    e = back(-0.9); [wall(e[i], e[i + 1], 0.5, min(BANK[i][1][0], BANK[i + 1][1][0]) - 0.1) for i in range(len(e) - 1)]
    wall((-5759.8, 3285.9), (-5752.9, 3285.9), 2.3, 17.7); wall((-5752.9, 3284.25), (-5744.6, 3284.25), 0.65, 17.7); wall((-5752.9, 3287.6), (-5746.0, 3287.6), 0.6, 17.7)
    solids = [[*M(-0.02, -0.82), 1.12, 1.62, 1, 38.2], [-5810.55, 3372.45, 6.7, 0.62, 2, 19.4]]          # [x, z, hx, hz, the frame, top]
    solids += [[x, z, 0.3, 1.15, 0, 18.9] for x, z in ((-5807.1, 3350.6), (-5812.1, 3353.5), (-5817.0, 3350.8))] + [[x, z, 0.24, 0.24, 0, 35] for x, z in MASTS] + [[x, z, 0.5, 0.42, 0, 19.6] for x, z in BOULD] + [[x, z, 0.09, 0.09, 0, 30] for x, z in FLAGS]
    regs = []
    for r in REG:
        if not r.wheel: continue
        g = r.p if r.p.geom_type == 'Polygon' else max(r.p.geoms, key=lambda q: q.area)
        q = dict(p=[[r2(x), r2(z)] for x, z in list(g.simplify(0.01).exterior.coords)[:-1]])
        if r.T is not None and len(r.T) == 1: q['y'] = r.T[0][1]
        elif r.T is not None: q.update(o=[r2(v) for v in r.o], d=[r2(v, 4) for v in r.d], t=[[r2(a), r2(b)] for a, b in r.T])
        regs.append(q)
    bank = [[[r2(x), r2(z)] for x, z in back(o)] for o in BANKO]
    # shrubs over the bastion's edge and in the bed: [x, z, size, kind]
    rnd = np.random.default_rng(5); shr = []; e = back(0.7)
    for i in range(len(e) - 1):
        L = math.dist(e[i], e[i + 1]); n = int(L / 2.3)
        for j in range(n):
            if rnd.random() < 0.3 or (i == 0): continue
            u = (j + rnd.random()) / n; o = rnd.uniform(0, 1.6); q = back(0.5 + o); hh = table(list(zip(BANKO, [BANK[i][1][k] * (1 - u) + BANK[i + 1][1][k] * u for k in range(5)])), 0.5 + o)
            shr.append([r2(q[i][0] + (q[i + 1][0] - q[i][0]) * u, 1), r2(hh), r2(q[i][1] + (q[i + 1][1] - q[i][1]) * u, 1), r2(rnd.uniform(1.0, 2.1), 1), int(rnd.integers(0, 3))])
    from shapely.geometry import Point
    bed = R['bed'].p.buffer(-0.6); b = bed.bounds; got = []
    while len(got) < 34:
        p = (rnd.uniform(b[0], b[2]), rnd.uniform(b[1], b[3]))
        if bed.contains(Point(p)) and all(math.dist(p, q) > 1.15 for q in got): got.append(p); shr.append([r2(p[0], 1), r2(R['bed'].y(*p)), r2(p[1], 1), r2(rnd.uniform(0.8, 1.7), 1), int(rnd.choice([0, 1, 2, 3, 3]))])
    out = dict(sq=SQC, reg=regs, bank=dict(o=BANKO, p=bank, y=[h for _, h, _ in BANK]), nodes=nodes(), walls=walls, solids=[[r2(v) for v in s] for s in solids],
               masts=[[*m, r2(R['estrip'].y(*m))] for m in MASTS], flags=[[x, z, 21.28] for x, z in FLAGS], vases=VASES, boulders=[[x, z, r2(sq_y(x, z))] for x, z in BOULD], shrubs=shr, borg=BORG)
    path = os.path.join(ROOT, 'src', 'world', 'tln', 'vabaplan.json')
    with open(path, 'w') as fh: fh.write(json.dumps(out, separators=(',', ':')) + '\n')
    print('plan', os.path.getsize(path) // 1024, 'KB,', len(regs), 'floors', len(walls), 'walls', len(shr), 'shrubs')


def main():
    only = sys.argv[1:]
    for f in (column, terrace, harju, square, amph, bastion, things): f()
    plan()
    if 'plan' in only: return
    big = [K[n] for n in ('column', 'terrace', 'harju', 'square', 'amph')]
    for n, k in K.items():
        if n.endswith('_fine'): continue
        k.shade(reach=2.4, rays=20, strength=0.7, others=[o for o in big if o is not k and n in ('column', 'terrace', 'harju', 'square', 'amph')], ground=0.0 if n in ('mast', 'flag', 'vase', 'boulder') else None)
    write('vabaduse', K)


if __name__ == '__main__': main()
