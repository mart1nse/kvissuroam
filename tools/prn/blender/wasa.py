"""The Wasa spa hotel at Suvituse 14 in Pärnu, made whole (30 Dec 2026, Martin, with two street pictures: "revamp pärnu wasa in blender"): white
storeys set back in steps over a ground floor of glass and brown boards, their loggias and corner loggias, the dark wooden houses in its court and what
stands in its yard. Measured on the Land Board's flight and its straight and slanted air photographs; the windows' order of the fronts nobody
photographed from the street is the slanted photographs'.

    MARKS=prn python3 tools/prn/blender/wasa.py       (bpy, numpy, shapely; some 20 s)

writes public/data/prn/bake/wasa.bin and its lines in src/world/prn/remaster.json and plan.json (src/world/prn/marksplan.js reads them). What a car meets
of the houses is the map's own walls, as before. The frame: u along the north front, v into the court, both in metres from the house's north-west corner.
"""
import math
import os
import sys

os.environ['MARKS'] = 'prn'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hel', 'blender'))
from hel import Kit, M, Site, dim, mixed                         # noqa: E402
from parts import hold                                           # noqa: E402
from shapely.geometry import Polygon, box as sbox                # noqa: E402

O, DEG = (2705.2, 2862.2), 22.85
C, D = math.cos(math.radians(DEG)), math.sin(math.radians(DEG))
W = lambda u, v: (O[0] + u * C - v * D, O[1] + u * D + v * C)
G = lambda u, v: float(M.ground(*W(u, v)))
S = Site('wasa', O, 2.7)
k, kf = Kit(2.7, 11), Kit(2.7, 12)
T = S.turn(k, O, DEG, kf); N = T.small()

WHITE, CAP, SLAB = 0xf1efea, 0x5d584d, 0xe2dfd8
BROWN, DARK = 0x8c7862, 0x60554b                                 # (the boards: bleached to the west and south, dark in the shade)
FRAME, SILL, FELT, INNER = 0x36332f, 0x4a463f, 0x7f7c78, 0x4f463d
RAIL = 0x6d8187
Y1, Y2, Y3 = 6.25, 9.6, 13.95                                    # the white storeys' foot, the floor between them, the parapet
R1, R2 = (6.98, 9.12), (9.8, 11.96)                              # the two rows of windows
hold(0.2)
noise = lambda a, b=0.0: (math.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1.0


# ---- the shapes the house is put together from
def offset(P, d):
    """An outline d metres in, corner for corner (P goes as the fronts do: north end, west, south, east)."""
    out = []
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % len(P)]
        e = [(p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])]; e = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in e]
        n = [(y, -x) for x, y in e]; q = 1 + n[0][0] * n[1][0] + n[0][1] * n[1][1]
        out.append((p[0] + d * (n[0][0] + n[1][0]) / q, p[1] + d * (n[0][1] + n[1][1]) / q))
    return out


def flat(part, P, y, col, up=1, cell=4.0):
    g = Polygon(P); x0, z0, x1, z1 = g.bounds; nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell))
    from shapely.ops import triangulate
    for i in range(nx):
        for j in range(nz):
            q = g.intersection(sbox(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * (j + 1) / nz))
            for h in getattr(q, 'geoms', [q]):
                if h.geom_type != 'Polygon' or h.area < 0.01: continue
                t = dim(col, 0.97 + 0.06 * noise(i, j)); c = list(h.exterior.coords)[:-1]
                if len(c) == 4: T.face(part, [(*p, y) for p in c], t, (0, 0, up))
                else:
                    for r in triangulate(h):
                        if h.contains(r.representative_point()): T.face(part, [(*p, y) for p in list(r.exterior.coords)[:3]], t, (0, 0, up))


def loggia(u0, u1, v0, v1, y0, y1, opened, door, wood=INNER, chair=True):
    """A room of air in the house's edge: brown walls, a glass door on the side `door`, a rail of glass on the open sides. Letters: n e s w."""
    h = y1 - y0
    side = {'n': ((u1, v0), (u0, v0), (0, 1)), 's': ((u0, v1), (u1, v1), (0, -1)), 'w': ((u0, v0), (u0, v1), (1, 0)), 'e': ((u1, v1), (u1, v0), (-1, 0))}
    for q, (a, b, n) in side.items():
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); at = lambda s, o, y: (a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o, y)
        if q in opened:
            N.face('clear', [at(0.02, 0.06, y0 + 0.03), at(L - 0.02, 0.06, y0 + 0.03), at(L - 0.02, 0.06, y0 + 1.06), at(0.02, 0.06, y0 + 1.06)], RAIL, (-n[0], -n[1], 0))
            N.bar('metal', at(0.02, 0.06, y0 + 1.07), at(L - 0.02, 0.06, y0 + 1.07), 0.03, 0.025, 0x8f9496)
            continue
        T.face('boards', [at(0, 0, y0), at(L, 0, y0), at(L, 0, y1), at(0, 0, y1)], wood, (*n, 0))
        if q == door:
            w = min(1.25, L - 0.2); m = L * 0.5
            T.face('glass', [at(m - w / 2, 0.03, y0 + 0.08), at(m + w / 2, 0.03, y0 + 0.08), at(m + w / 2, 0.03, y1 - 0.12), at(m - w / 2, 0.03, y1 - 0.12)], 0x46525c, (*n, 0))
            for s in (m - w / 2, m + w / 2): T.bar('metal', at(s, 0.04, y0 + 0.02), at(s, 0.04, y1 - 0.08), 0.08, 0.08, FRAME)
            T.bar('metal', at(m - w / 2, 0.04, y1 - 0.12), at(m + w / 2, 0.04, y1 - 0.12), 0.08, 0.07, FRAME)
    T.face('concrete', [(u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0)], 0xa39c92, (0, 0, 1)); T.face('boards', [(u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)], wood, (0, 0, -1))
    if chair:                                                    # (a folding chair)
        c = N.turn(((u0 + u1) / 2 + 0.2, (v0 + v1) / 2 + 0.15), 40 * noise(u0, y0) - 20)
        for s in (-0.2, 0.2):
            c.bar('paint', (s, -0.22, y0), (s, 0.24, y0 + 0.86), 0.03, 0.03, 0xd9d3c6); c.bar('paint', (s, 0.22, y0), (s, -0.2, y0 + 0.44), 0.03, 0.03, 0xd9d3c6)
        c.box('paint', -0.2, 0.2, -0.2, 0.14, y0 + 0.42, y0 + 0.45, 0xcfc6b4, '')


def window(F, s0, s1, y0, y1, narrow=False, depth=0.2, curtain=None):
    """A dark frame deep in the wall: a wide one is a fixed pane and a small sash beside it, with light curtains."""
    w = s1 - s0; o = F.cut((s0 + s1) / 2, w, y0, y1, depth=depth)
    F.glaze(o, depth, tone=0x44525e, lit=False, curtain=(w > 1.3) if curtain is None else curtain)
    F.bars(o, depth, depth - 0.07, FRAME, [(s0 + w * 0.36, 0.09)] if w > 1.3 else [], [], 0.075)
    F.sill(s0 - 0.03, s1 + 0.03, y0, SILL, p=0.05, h=0.035)


def curtain(F, s0, s1, y0, y1, bay=1.24, depth=0.12, green=None):
    """A wall of glass between thin black uprights; `green`: the bay that is a pale green panel."""
    o = F.cut((s0 + s1) / 2, s1 - s0, y0, y1, depth=depth); n = max(1, round((s1 - s0) / bay)); b = (s1 - s0) / n
    F.glaze(o, depth, tone=0x3b4a4c, lit=False, curtain=False)
    F.bars(o, depth, depth - 0.1, FRAME, [(s0 + b * i, 0.06) for i in range(1, n)], [], 0.08)
    if green is not None: F.quad('paint', [(s0 + b * green + 0.03, -depth + 0.03, y0 + 0.08), (s0 + b * green + b * 0.45, -depth + 0.03, y0 + 0.08), (s0 + b * green + b * 0.45, -depth + 0.03, y1 - 0.08), (s0 + b * green + 0.03, -depth + 0.03, y1 - 0.08)], 0xb7cdb4, F.dirs()[0])
    for i in range(n):                                            # (long curtains, drawn together at some of the uprights)
        if noise(i, s0 + y0) > 0.45:
            a = s0 + b * i + 0.05; F.pane(o, a, a + b * (0.16 + 0.14 * noise(i, 3)), y0 + 0.08, y1 - 0.08, depth - 0.02, dim(0xcfc8b8, 0.62), 'plaster')
    return o


def mass(P, y0, y1, holes, logs=(), col=WHITE, part='plaster', roof=True, under=None, capcol=CAP, ledge=0.28, sunk=0.5, foot=0.97, seed=1):
    """A block of the house over the outline P. holes: an edge's number -> what is in that front, a list of functions of it."""
    for i, a in enumerate(P):
        b = P[(i + 1) % len(P)]; F = T.front(a, b, y1, y0, col, part=part, proud=0.0, foot=foot, seed=seed * 16 + i, lit=0)
        for u0, u1, v0, v1, l0, l1, opened, *_ in logs:
            for q, (c, d) in {'n': ((u1, v0), (u0, v0)), 's': ((u0, v1), (u1, v1)), 'w': ((u0, v0), (u0, v1)), 'e': ((u1, v1), (u1, v0))}.items():
                if q not in opened: continue
                dx, dz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b); on = [((e[0] - a[0]) * dx + (e[1] - a[1]) * dz, abs((e[0] - a[0]) * dz - (e[1] - a[1]) * dx)) for e in (c, d)]
                if on[0][1] < 0.02 and on[1][1] < 0.02 and on[1][0] > on[0][0] and on[0][0] > -0.02 and on[1][0] < F.L + 0.02:
                    s0, s1 = max(0.0, on[0][0]), min(F.L, on[1][0]); F.o.append(dict(s0=s0, s1=s1, s=(s0 + s1) / 2, w=s1 - s0, y0=l0, y1=l1, sp=l1, arc=None, depth=0))
        for h in holes.get(i, ()): h(F)
        F.done(ends='', cap=False)
    for l in logs: loggia(*l)
    if under is not None: flat('boards', P, y0, under, -1)
    if roof:
        I = offset(P, ledge); R = offset(P, -0.03); J = offset(P, ledge + 0.03); y = y1 - sunk; flat('concrete', I, y, FELT)
        for i in range(len(P)):
            j = (i + 1) % len(P); n = (I[j][1] - I[i][1], -(I[j][0] - I[i][0]))
            T.face(part, [(*I[i], y), (*I[j], y), (*I[j], y1), (*I[i], y1)], dim(col, 0.9), (*n, 0))
            T.face('metal', [(*R[i], y1 + 0.05), (*R[j], y1 + 0.05), (*J[j], y1 + 0.05), (*J[i], y1 + 0.05)], capcol, (0, 0, 1))
            T.face('metal', [(*R[i], y1 - 0.06), (*R[j], y1 - 0.06), (*R[j], y1 + 0.05), (*R[i], y1 + 0.05)], capcol, (-n[0], -n[1], 0))
            T.face('metal', [(*J[i], y1), (*J[j], y1), (*J[j], y1 + 0.05), (*J[i], y1 + 0.05)], capcol, (*n, 0))
            T.face('metal', [(*R[i], y1 - 0.06), (*R[j], y1 - 0.06), (*P[j], y1 - 0.06), (*P[i], y1 - 0.06)], dim(capcol, 0.8), (0, 0, -1))


both = lambda *w: [lambda F, a=a, b=b, r=r: window(F, a, b, *r) for a, b in w for r in (R1, R2)]
one = lambda r, *w: [lambda F, a=a, b=b: window(F, a, b, *r) for a, b in w]
back = lambda L, *w: [(L - b, L - a) for a, b in w]               # (windows told from a front's other end)
two = lambda *q: [(q[0], q[1], q[2], q[3], y0 - 0.08, y1, q[4], q[5]) for y0, y1 in (R1, R2)]

# ---- the white storeys: three steps along the street, three down the yard
UP = [(47.5, 1.2), (31.8, 1.2), (31.8, -0.1), (15.7, -0.1), (15.7, -1.6), (0, -1.6), (0, 13.7), (2.7, 13.7), (2.7, 29.3), (18.6, 29.3), (18.6, 15.2), (31.6, 15.2), (31.6, 16.5), (47.5, 16.5)]
LOGS = [*two(45.9, 47.5, 1.2, 2.5, 'ne', 'w'), *two(29.9, 31.8, -0.1, 1.2, 'ne', 'w'), *two(13.6, 15.7, -1.6, -0.1, 'ne', 'w'), *two(9.05, 10.4, -1.6, -0.1, 'n', 's'), *two(19.6, 21.0, -0.1, 1.4, 'n', 's'),
        *two(0, 1.5, 4.2, 5.8, 'w', 'e'), *two(0, 1.6, 12.35, 13.7, 'ws', 'n'), *two(2.7, 4.2, 19.7, 21.3, 'w', 'e'), *two(2.7, 4.3, 27.8, 29.3, 'ws', 'n'),
        *two(45.9, 47.5, 15.3, 16.5, 'es', 'w'), *two(31.6, 33.1, 15.2, 16.5, 'ws', 'e'), *two(23.0, 24.4, 13.7, 15.2, 's', 'n')]
mass(UP, Y1, Y3, {
    0: both((2.8, 3.55), (5.8, 7.9), (9.9, 12.1), (14.1, 14.8)),
    2: both(*back(16.1, (0.7, 2.6), (7.0, 9.0), (11.1, 11.85))),
    4: both(*back(15.7, (0.65, 2.45), (3.7, 4.35), (5.7, 7.65), (11.6, 12.25))),
    5: both((1.3, 3.35), (8.1, 8.8), (10.9, 12.85)),
    7: both((0.4, 2.35), (3.6, 4.25), (9.0, 11.1), (12.85, 13.5)),
    8: one((10.95, 11.96), (4.0, 5.9), (7.8, 8.45), (11.4, 13.3)),
    9: both((1.2, 1.9), (3.7, 5.6), (7.4, 9.3), (11.1, 13.0)),
    10: both((1.6, 3.6), (7.3, 8.0), (9.6, 11.6)),
    12: both((2.6, 3.3), (4.9, 7.0), (8.7, 10.8), (12.6, 13.3)),
    13: both((2.2, 4.3), (7.15, 7.95), (11.0, 13.1)),
}, LOGS, under=0x6c5d4f, seed=1)
# the wing's two storeys
LOW = [(21.2, 29.3), (5.7, 29.3), (5.7, 45.6), (21.2, 45.6)]
mass(LOW, Y1, 10.78, {
    1: one(R1, (0.85, 2.75), (5.0, 5.65), (7.8, 9.8), (11.6, 13.5)),
    2: one((8.1, 9.12), (3.6, 4.25), (6.6, 7.25), (9.4, 10.05), (12.0, 13.9)),
    3: one(R1, (1.0, 2.9), (4.5, 6.4), (8.0, 8.7), (12.2, 14.2)),
}, [(5.7, 7.2, 44.3, 45.6, R1[0] - 0.08, R1[1], 'ws', 'n'), (19.8, 21.2, 34.2, 35.6, R1[0] - 0.08, R1[1], 'e', 'w')], under=0x6c5d4f, seed=2)

# ---- the ground floor under them: glass round the street corner, then boards standing upright, with tall windows in them
Y0 = 2.2
tall = lambda *w: [lambda F, a=a, b=b: (window(F, a, b, 2.95, 5.95, depth=0.14, curtain=False), F.box('metal', a, b, -0.14, -0.05, 4.9, 4.98, FRAME, 'lr')) for a, b in w]
glazed = lambda *w: [lambda F, a=a, b=b, g=g: curtain(F, a, b, 2.98, 6.2, green=g) for a, b, g in w]
def trims(F):                                                    # (the panels' joints, a hand's thickness of shade)
    n = max(1, round(F.L / 4.2))
    for i in range(1, n):
        s = F.L * i / n + 0.3 * (noise(i, F.L) - 0.5)
        if all(s < o['s0'] - 0.1 or s > o['s1'] + 0.1 for o in F.o): F.box('metal', s - 0.03, s + 0.03, 0, 0.012, F.y0, Y1, dim(DARK, 0.8), 'tb')
def entry(F, s0, s1, y1=5.6, depth=1.3):
    """A deep dark way in, a glass door at its end."""
    o = F.cut((s0 + s1) / 2, s1 - s0, Y0, y1, depth=depth, reveal=dim(DARK, 0.8)); F.glaze(o, depth, tone=0x39464a, lit=False, curtain=False, y0=2.75)
    F.bars(o, depth, depth - 0.08, FRAME, [((s0 + s1) / 2, 0.1)], [(4.95, 0.09)], 0.1); F.pane(o, s0, s1, Y0, 2.75, depth - 0.02, 0x6a655e, 'stone')
def ground(P, holes, cols, seed):
    for i, a in enumerate(P):
        if cols.get(i) is None: continue
        c, *zone = cols[i] if isinstance(cols[i], tuple) else (cols[i],); F = T.front(a, P[(i + 1) % len(P)], Y1, Y0, c, part='boards', proud=0.0, yg=lambda s: 2.7, foot=0.8, seed=seed * 20 + i, lit=0)
        for h in holes.get(i, ()): h(F)
        for s0, s1 in zone: F.zone(Y0, Y1, 0xcfcac2, 'concrete', s0, s1)
        trims(F); F.done(ends='', cap=False)
GR = [(47.3, 1.4), (31.6, 1.4), (31.6, 0.2), (13.7, 0.2), (13.7, 1.4), (9.8, 1.4), (9.8, 0.2), (0.45, 0.2), (0.45, 13.9), (2.9, 13.9), (2.9, 29.5), (5.9, 29.5), (5.9, 45.6), (21.0, 45.6), (21.0, 29.1), (18.4, 29.1), (18.4, 15.0), (31.4, 15.0), (31.4, 16.3), (47.3, 16.3)]
ground(GR, {
    0: tall((5.2, 6.1), (9.4, 10.3), (12.6, 13.5)), 2: glazed((2.6, 17.85, None)), 4: [lambda F: curtain(F, 0.05, 3.85, 2.75, 6.2, 1.27)], 6: glazed((0.05, 9.28, None)),
    7: glazed((0.07, 7.6, 1)) + [lambda F: curtain(F, 7.7, 8.75, 2.75, 6.2, 1.1)], 9: tall((1.9, 2.75), (5.4, 6.25), (8.9, 9.75), (12.4, 13.25)), 11: tall((2.2, 3.0), (10.8, 11.6), (13.4, 14.2)),
    13: tall((1.2, 2.9), (4.6, 6.3), (12.6, 14.3)), 15: glazed((1.0, 6.0, None), (7.5, 13.2, None)), 16: glazed((1.0, 11.8, None)), 18: tall((2.0, 3.7), (6.5, 8.2), (11.0, 12.7)),
    19: [lambda F: entry(F, 10.6, 12.6)] + tall((9.4, 10.0),),
}, {0: DARK, 1: DARK, 2: (DARK, (2.6, 17.9)), 3: 0xcfcac2, 4: (0xcfcac2, (0, 3.9)), 5: 0xcfcac2, 6: (0xcfcac2, (0, 9.35)), 7: (BROWN, (0, 8.8)), 8: BROWN, 9: BROWN, 10: BROWN, 11: BROWN, 13: BROWN, 14: BROWN, 15: BROWN, 16: BROWN, 17: BROWN, 18: mixed(BROWN, DARK, 0.4), 19: DARK}, 3)
F = T.front((47.3, 1.4), (31.6, 1.4), Y1, Y0, DARK, proud=0.0); hold(0.6)
F.sign(7.75, 5.35, 'RESTORAN', 0.4, 0xf4f1e8, 0.03, part='paint', o=0.03); hold(0.2)
F.box('paint', 7.2, 7.65, 0.0, 0.04, 3.9, 4.15, 0xe5e2da); F.box('metal', 0.35, 0.47, 0.0, 0.2, 5.75, 5.87, 0xd5d3cd, '')          # (a small board, the camera at the corner)
E_ = T.front((47.3, 16.3), (47.3, 1.4), Y1, Y0, DARK, proud=0.0); E_.box('paint', 9.0, 9.35, 0.0, 0.03, 3.6, 4.7, 0xcfccc6); E_.box('paint', 12.9, 13.2, 0.0, 0.03, 3.9, 4.2, 0xe5e2da)

# ---- the pool's hall: a white band over glass, its terrace; the small houses at its side; the glazed way over to the old house
HALL = [(24.1, 45.6), (6.0, 45.6), (6.0, 48.6), (8.1, 48.6), (8.1, 62.3), (24.1, 62.3)]
mass(HALL, Y1, 7.75, {}, under=0x6c5d4f, seed=4, sunk=0.4)
HG = [(23.9, 45.4), (6.2, 45.4), (6.2, 48.8), (8.4, 48.8), (8.4, 62.0), (23.9, 62.0)]
ground(HG, {3: glazed((3.0, 13.1, None)), 4: glazed((0.1, 15.4, None)), 5: glazed((0.1, 10.4, None))}, {1: BROWN, 2: BROWN, 3: (BROWN, (2.9, 13.2)), 4: (0xcfcac2, (0, 15.5)), 5: (BROWN, (0, 10.5))}, 5)
mass([(25.2, 46.7), (24.1, 46.7), (24.1, 48.6), (25.2, 48.6)], Y0, 5.4, {}, col=BROWN, part='boards', seed=6, sunk=0.1, ledge=0.1)
mass([(22.4, 38.2), (21.0, 38.2), (21.0, 40.4), (22.4, 40.4)], Y0, 5.9, {2: [lambda F: window(F, 0.3, 1.1, 2.8, 5.0)]}, col=WHITE, seed=7, sunk=0.1, ledge=0.1)
T.box('slabs', 8.3, 24.1, 62.3, 66.2, 2.2, G(16, 64) + 0.06, 0xc4b6a2)
LK = [(5.9, 33.2), (-1.4, 33.2), (-1.4, 37.6), (5.9, 37.6)]; q = min(G(0, 33), G(0, 37))
for i in (0, 2):
    F = T.front(LK[i], LK[i + 1], 5.35, 2.0, 0x6d6c6a, part='metal', proud=0.0); curtain(F, 0.1, 7.2, 2.95, 5.0, 1.45); F.done(ends='', cap=False)
flat('metal', offset(LK, -0.25), 5.35, 0x77777a); flat('metal', offset(LK, -0.25), 5.27, 0x5c5c5e, -1)
E2 = offset(LK, -0.25)
for i in range(4): a, b = E2[i], E2[(i + 1) % 4]; T.face('metal', [(*a, 5.27), (*b, 5.27), (*b, 5.45), (*a, 5.45)], 0x4d4c4c, (-(b[1] - a[1]), b[0] - a[0], 0))
flat('metal', E2, 5.451, 0x77777a)

# ---- what stands on the roofs: air handlers, their silver ducts, fans, a roof light
YR = Y3 - 0.5
def unit(u0, u1, v0, v1, h, y=YR, col=0xb4b4b0):
    T.box('metal', u0, u1, v0, v1, y + 0.25, y + 0.25 + h, col, ''); T.box('metal', u0 + 0.1, u1 - 0.1, v0 + 0.1, v1 - 0.1, y, y + 0.25, 0x77767a, 'tb')
    n = max(1, round((u1 - u0) / 1.6))
    for i in range(1, n):
        for v, s in ((v0, -1), (v1, 1)): N.box('metal', u0 + (u1 - u0) * i / n - 0.02, u0 + (u1 - u0) * i / n + 0.02, min(v, v + s * 0.012), max(v, v + s * 0.012), y + 0.3, y + 0.2 + h, 0x9d9da0, 'tb')
def duct(P, r, y=YR + 0.9, col=0xa9abab):
    T.tube('metal', [(*p, y) for p in P], r, col, 8)
    for p in (P[0], P[-1]): T.lathe('metal', *p, [(r, YR), (r, y + r * 0.7)], col, 8)
    for a, b in zip(P, P[1:]):
        for i in range(int(math.dist(a, b) // 2.4)): t = (i + 0.5) / max(1, math.dist(a, b) // 2.4); T.bar('metal', (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, YR), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, y - r), 0.05, 0.05, 0x77767a)
unit(9.4, 13.6, 5.7, 7.3, 1.7); unit(13.8, 21.2, 5.9, 7.2, 1.5); unit(25.2, 29.6, 8.9, 11.0, 1.8); unit(33.4, 35.7, 3.9, 11.4, 1.9); unit(12.2, 14.4, 18.2, 22.6, 1.6)
duct([(6.8, 2.2), (6.8, 7.4), (9.4, 7.4)], 0.32); duct([(14.0, 8.6), (18.4, 8.6), (18.4, 13.2), (14.8, 15.6), (13.4, 18.2)], 0.4); duct([(29.6, 10), (31.2, 10.8), (31.6, 13.0), (38.4, 13.0)], 0.42); duct([(21.2, 4.6), (27.0, 4.6), (27.0, 6.0), (33.4, 6.0)], 0.26); duct([(7.0, 23.9), (12.2, 23.9)], 0.3)
T.lathe('metal', 23.6, 10.0, [(0.8, YR), (0.8, YR + 1.3), (0.55, YR + 1.5)], 0xd2d3d3, 14)
for u, v in ((8.8, 18.4), (8.8, 20.7), (10.5, 21.2)): T.box('metal', u - 0.5, u + 0.5, v - 0.45, v + 0.45, YR + 0.2, YR + 1.15, 0xe2e1dc, ''); T.lathe('metal', u, v, [(0.36, YR + 1.151), (0.36, YR + 1.22)], 0x5b5b60, 10)
for v in (20.0, 22.6): T.box('metal', 5.6, 8.0, v, v + 1.1, YR, YR + 0.35, 0x9b9a98); T.face('glass', [(5.7, v + 0.1, YR + 0.37), (7.9, v + 0.1, YR + 0.37), (7.9, v + 1.0, YR + 0.37), (5.7, v + 1.0, YR + 0.37)], 0x6d7f8a, (0, 0, 1))
yl = 10.28; T.box('metal', 10.6, 12.4, 33.6, 35.2, yl, yl + 1.1, 0xd8d8d4); T.tube('metal', [(12.4, 34.4, yl + 0.6), (14.4, 34.4, yl + 0.6), (14.4, 36.6, yl + 0.6), (14.4, 36.6, yl)], 0.22, 0xc9cbcc, 8)
for u, v, y in ((4.0, 10.5, YR), (17.2, 1.8, YR), (42.6, 7.6, YR), (45.0, 9.4, YR), (13.0, 26.8, YR), (9.2, 41.2, yl), (17.0, 38.4, yl), (16.5, 50.0, 7.35), (19.4, 49.3, 7.35), (16.6, 57.0, 7.35)): T.lathe('metal', u, v, [(0.12, y), (0.12, y + 0.55), (0.2, y + 0.56), (0.2, y + 0.66)], 0x6b6b70, 8)

# ---- the wooden houses in the court
def wood(P, y1, holes, seed, y0=2.0, col=None): mass(P, y0, y1, holes, col=col or mixed(DARK, 0x5e5248, noise(seed)), part='boards', capcol=0x4b4039, seed=seed, sunk=0.35, ledge=0.16, foot=0.82)
box4 = lambda u0, u1, v0, v1: [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]                      # (its fronts: 0 north, 1 west, 2 south, 3 east)
f1, f2 = (2.95, 5.1), (6.45, 8.6)
wn = lambda r, *w: [lambda F, a=a, b=b: window(F, a, b, *r, depth=0.14) for a, b in w]
def terrace(u0, u1, v0, v1, y, sides='nwse'):
    """A light concrete terrace on a lower house, a rail of glass round it."""
    T.box('concrete', u0, u1, v0, v1, y - 0.22, y, 0xc6beb1, '')
    for q, a, b in (('n', (u0, v0 + 0.06), (u1, v0 + 0.06)), ('s', (u0, v1 - 0.06), (u1, v1 - 0.06)), ('w', (u0 + 0.06, v0), (u0 + 0.06, v1)), ('e', (u1 - 0.06, v0), (u1 - 0.06, v1))):
        if q not in sides: continue
        T.face('clear', [(*a, y + 0.04), (*b, y + 0.04), (*b, y + 1.0), (*a, y + 1.0)], RAIL, (0, 1, 0) if q in 'ns' else (1, 0, 0)); T.bar('metal', (*a, y + 1.02), (*b, y + 1.02), 0.04, 0.03, 0x55565a)
def stair(u0, u1, v0, v1, y0, y1, n=17):
    """An outside stair along v, light treads on two dark strings; it rises from v0 to v1."""
    for i in range(n): t = (i + 0.5) / n; h = abs(v1 - v0) / n; N.box('concrete', u0 + 0.05, u1 - 0.05, v0 + (v1 - v0) * t - h * 0.55, v0 + (v1 - v0) * t + h * 0.55, y0 + (y1 - y0) * (i + 1) / n - 0.06, y0 + (y1 - y0) * (i + 1) / n, 0xcdc6ba, '')
    for u in (u0, u1):
        T.bar('metal', (u, v0, y0), (u, v1, y1), 0.06, 0.28, 0x3f3b38)
        N.bar('metal', (u, v0, y0 + 1.0), (u, v1, y1 + 1.0), 0.04, 0.04, 0x3f3b38)
        for i in range(8): t = i / 7; N.bar('metal', (u, v0 + (v1 - v0) * t, y0 + (y1 - y0) * t), (u, v0 + (v1 - v0) * t, y0 + (y1 - y0) * t + 1.0), 0.03, 0.03, 0x3f3b38)
wood(box4(28.9, 35.2, 24.7, 30.3), 9.4, {0: wn(f1, (2.4, 4.2)) + wn((6.9, 7.9), (1.2, 2.2)), 1: wn(f1, (1.8, 3.6)) + wn(f2, (1.8, 3.6)), 3: wn(f2, (2.0, 4.0))}, 21)
wood(box4(30.5, 36.4, 30.3, 37.0), 9.15, {1: wn(f1, (0.8, 2.6), (3.8, 5.6)) + wn(f2, (0.8, 2.6), (3.8, 5.6)), 3: wn(f1, (2.2, 4.4)) + wn(f2, (2.2, 4.4))}, 22)
wood(box4(28.1, 34.9, 37.0, 42.4), 9.4, {1: wn(f1, (1.6, 3.4)) + wn((6.9, 7.9), (2.0, 3.0)), 2: wn(f1, (0.8, 2.9), (3.9, 6.0)) + wn(f2, (0.8, 2.9), (3.9, 6.0)), 3: wn(f2, (1.6, 3.6))}, 23)
wood(box4(34.95, 37.6, 37.05, 44.1), 5.95, {2: wn(f1, (0.5, 2.2)), 3: wn(f1, (1.2, 3.2), (4.2, 6.2))}, 24)
terrace(28.1, 34.9, 42.4, 44.2, 6.0, 'wse'); terrace(28.0, 30.5, 30.4, 36.95, 6.0, 'w'); T.box('boards', 28.1, 28.3, 42.6, 44.1, 2.0, 5.78, DARK, 'b'); T.box('boards', 34.7, 34.9, 42.6, 44.1, 2.0, 5.78, DARK, 'b')
for v in (30.5, 36.7): T.box('metal', 28.1, 28.25, v, v + 0.15, 2.0, 5.78, 0x3f3b38)
stair(26.7, 27.9, 24.9, 30.6, G(27.3, 25), 6.0); T.box('concrete', 26.7, 28.0, 30.62, 31.9, 5.8, 6.0, 0xc6beb1, '')
for u, v in ((26.8, 31.7), (26.8, 30.8)): T.box('metal', u, u + 0.1, v, v + 0.1, 2.0, 5.8, 0x3f3b38)
# (the low one, a row of four set corner to corner)
wood(box4(33.2, 38.4, 50.1, 56.8), 6.54, {0: wn((3.6, 4.6), (2.0, 3.0)), 1: wn(f1, (2.2, 4.4)), 2: wn(f1, (0.7, 2.4), (2.9, 4.6))}, 25)
wood(box4(38.4, 44.5, 46.3, 52.9), 6.54, {0: wn(f1, (2.0, 3.8)), 1: wn(f1, (0.8, 2.8)), 2: wn(f1, (0.8, 2.9), (3.6, 5.2))}, 26)
wood(box4(44.5, 50.85, 48.0, 54.7), 6.6, {0: wn(f1, (1.8, 3.8)), 2: wn(f1, (0.9, 3.0), (3.7, 5.8))}, 27)
wood(box4(50.85, 55.8, 43.9, 50.6), 6.54, {0: wn((3.6, 4.6), (1.8, 2.8)), 1: wn(f1, (1.2, 3.2)), 2: wn(f1, (1.5, 3.6)), 3: wn(f1, (0.9, 2.9), (4.0, 5.8))}, 28)
# (the eastern one, by the car park)
wood(box4(47.85, 53.2, 21.4, 28.2), 9.39, {0: wn((7.0, 7.95), (1.4, 2.35)), 3: wn(f1, (0.8, 2.0)), 2: wn(f2, (1.4, 3.6))}, 29)
wood(box4(42.9, 47.85, 24.1, 29.9), 9.25, {0: wn(f1, (1.6, 3.4)), 1: wn(f1, (1.6, 3.6)) + wn(f2, (1.6, 3.6))}, 30)
wood(box4(41.5, 47.85, 29.9, 35.3), 9.39, {1: wn(f1, (1.4, 3.4)) + wn(f2, (1.4, 3.4)), 2: wn(f2, (0.8, 2.9), (3.6, 5.6)), 3: wn(f2, (4.7, 5.3))}, 31)
wood(box4(47.85, 53.5, 30.8, 37.7), 9.3, {2: wn(f1, (0.6, 2.6), (3.2, 5.0)) + wn(f2, (0.6, 2.6), (3.2, 5.0)), 3: wn(f1, (1.4, 2.4)) + wn(f2, (3.0, 5.0)), 0: wn(f2, (1.6, 3.4))}, 32)
wood(box4(41.5, 47.8, 35.35, 39.4), 5.95, {1: wn(f1, (1.0, 3.0)), 2: wn(f1, (0.8, 2.8), (3.6, 5.6))}, 33); wood(box4(53.55, 55.9, 30.9, 37.6), 5.95, {3: wn(f1, (1.2, 3.2), (4.2, 5.6)), 2: wn(f1, (0.5, 1.8))}, 34)
terrace(47.9, 55.9, 28.25, 30.75, 6.05, 'e'); stair(54.4, 55.6, 22.6, 28.2, G(55, 22), 6.05)
for v in (28.4, 30.4): T.box('metal', 55.6, 55.75, v, v + 0.15, 2.0, 5.83, 0x3f3b38)

# ---- the yard's own floors: warm flags along the glass, the court's paths
def paving(u0, u1, v0, v1, col, part='slabs', y=0.035, cell=3.0):
    nu, nv = max(1, round((u1 - u0) / cell)), max(1, round((v1 - v0) / cell)); gu = lambda i: u0 + (u1 - u0) * i / nu; gv = lambda j: v0 + (v1 - v0) * j / nv
    for i in range(nu):
        for j in range(nv):
            q = [(gu(a), gv(b)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; T.face(part, [(*p, G(*p) + y) for p in q], dim(col, 0.96 + 0.07 * noise(i + u0, j)), (0, 0, 1))
S.ground('grass', *[W(*p) for p in ((-23.4, -8.7), (-10.6, -12.0), (-9.7, -9.4), (-10.2, -7.0), (-12.0, -6.0), (-21.3, -4.4), (-21.3, 23.8), (-23.4, 23.8))])
S.ground('pavers', *[W(*p) for p in ((-2.6, -4.2), (22.8, -4.2), (28.0, -5.4), (31.5, -5.4), (31.8, 1.3), (-0.2, 1.3), (-0.2, 14), (-2.6, 14))])
S.ground('pavers', *[W(*p) for p in ((18.7, 16), (31.5, 16.6), (31.5, 19.4), (27.8, 21), (26.6, 45), (25.6, 60), (24.2, 60), (24.2, 46), (21.4, 45), (21.4, 29.5), (18.7, 29.4))])
S.ground('gravel', *[W(*p) for p in ((36.8, 37.5), (41.3, 37.5), (41.3, 39.6), (47.6, 39.6), (47.6, 45.8), (38.2, 45.8), (36.8, 44.4))])

# ---- what stands in the yard
y = G(4, -2.6); L = T.front((6.6, -2.55), (1.2, -2.55), y + 2, y, WHITE, proud=0.0)
L.box('concrete', 0.1, 5.3, -0.16, 0.3, y - 0.2, y + 0.07, 0xb9b2a6); L.sign(2.7, y + 0.07, 'WASA', 1.55, 0xf4f2ec, 0.16, part='paint', space=1.05)       # (the letters on the ground by the door)
def planter(u, v, r=0.5, h=0.55, col=0x4c4843, part='concrete'): y = G(u, v); T.lathe(part, u, v, [(r * 0.78, y - 0.05), (r, y + h * 0.8), (r, y + h), (r - 0.07, y + h), (r - 0.09, y + h - 0.08)], col, 12, cap=False); T.lathe('paint', u, v, [(r - 0.08, y + h - 0.1), (r - 0.08, y + h - 0.08)], 0x4f4338, 12); S.post(*W(u, v), r, y + h)
for u, v in ((-0.9, -2.2), (7.9, -2.2), (12.6, -2.4), (27.6, -4.9), (29.2, -4.9), (30.8, -4.9)): planter(u, v)
planter(57.3, -17.2, 0.45, 0.8, 0x4c4843)
planter(-16.2, -6.9, 0.62, 0.5, 0xa9927f, 'rubble')
# (the carved stone on the lawn: a rough boulder with a shoulder)
ys = G(-14.2, -7.0); T.lathe('rubble', -14.2, -7.0, [(0.5, ys - 0.1), (0.62, ys + 0.25), (0.55, ys + 0.6), (0.36, ys + 0.86), (0.12, ys + 0.95)], 0x5a544e, 7); T.lathe('rubble', -13.8, -6.75, [(0.3, ys - 0.1), (0.4, ys + 0.2), (0.3, ys + 0.5), (0.1, ys + 0.58)], 0x625b54, 6); S.post(*W(-14.1, -6.9), 0.6, ys + 0.9)
# the hotel's board on the lawn, white, round at one end
yb = G(-18.2, -6.2); R = T.turn((-18.2, -6.0), 0)
shape = [(-1.15, 0.62), (0.75, 0.62)] + [(0.75 + 0.45 * math.sin(a), 1.17 - 0.55 * math.cos(a)) for a in (math.pi * i / 10 for i in range(1, 10))] + [(0.75, 1.72), (-1.15, 1.72)]
for u, s in ((-0.05, -1), (0.05, 1)):
    for i in range(1, len(shape) - 1): R.face('paint', [(u, shape[j][0], yb + shape[j][1]) for j in (0, i, i + 1)], 0xf3f1ec, (s, 0, 0))
for a, b in zip(shape, shape[1:] + shape[:1]): R.face('paint', [(-0.05, a[0], yb + a[1]), (0.05, a[0], yb + a[1]), (0.05, b[0], yb + b[1]), (-0.05, b[0], yb + b[1])], 0x4a4a4c, ((0, b[1] - a[1], -(b[0] - a[0]))))
for v in (-0.6, 0.6): R.box('metal', -0.045, 0.045, v - 0.045, v + 0.045, yb - 0.2, yb + 0.62, 0x9a9da0, 'bt'); S.post(*W(-18.2, -6.0 + v), 0.08, yb + 1.7)
INK = 0x3d4248
for a, b in (((-0.05, -1.15), (-0.05, 1.2)), ((0.05, 1.2), (0.05, -1.15))):
    F = R.front(a, b, yb + 2, yb, WHITE, proud=0.0)
    F.sign(1.12, yb + 1.5, 'TAASTUSRAVI & HOTELL', 0.1, INK, 0.012, part='paint', o=0.004); F.sign(1.12, yb + 1.0, '· WASA ·', 0.36, INK, 0.012, part='paint', o=0.004); F.sign(1.12, yb + 0.76, 'SINCE 1923', 0.085, INK, 0.012, part='paint', o=0.004)
# the transformer's hut, its doors painted over (invented strokes)
yh = min(G(-1.3, -14), G(3.3, -12)); u0, u1, v0, v1 = -1.4, 3.4, -14.3, -11.9
for a, b, gable in (((u1, v0), (u0, v0), 0), ((u0, v0), (u0, v1), 1), ((u0, v1), (u1, v1), 0), ((u1, v1), (u1, v0), 1)):
    F = T.front(a, b, [(0, yh + 2.3), (1.2, yh + 2.85), (2.4, yh + 2.3)] if gable else yh + 2.3, yh - 0.1, 0xe4e1da, proud=0.0, yg=lambda s: yh, foot=0.7, seed=60 + gable)
    if gable and a[0] == u0:
        for s in (0.7, 1.7):
            F.box('metal', s - 0.46, s + 0.46, 0, 0.04, yh + 0.12, yh + 2.1, 0xd3d6d0); N.box('metal', u0 - 0.07, u0 - 0.04, v0 + s - 0.02, v0 + s + 0.02, yh + 1.0, yh + 1.2, 0x55565a, '')
        for i in range(9): c = (0.55 + 0.17 * i, yh + 0.75 + 0.7 * noise(i, 4)); N.tube('paint', [(u0 - 0.048, v0 + c[0] + 0.24 * math.cos(t), c[1] + 0.3 * math.sin(t)) for t in (4.6 * j / 7 + i for j in range(8))], 0.016, 0x8fc3ae, 3)
        F.box('metal', 1.0, 1.4, 0, 0.03, yh + 2.28, yh + 2.5, 0x8d8f90)
    F.done(ends='', cap=False)
for s in (-1, 1): T.face('metal', [(u0 - 0.2, (v0 + v1) / 2, yh + 2.9), (u1 + 0.2, (v0 + v1) / 2, yh + 2.9), (u1 + 0.2, (v0 + v1) / 2 + s * 1.42, yh + 2.25), (u0 - 0.2, (v0 + v1) / 2 + s * 1.42, yh + 2.25)], 0xc9c7c2, (0, s * 0.45, 1)); T.face('metal', [(u0 - 0.2, (v0 + v1) / 2, yh + 2.86), (u1 + 0.2, (v0 + v1) / 2, yh + 2.86), (u1 + 0.2, (v0 + v1) / 2 + s * 1.42, yh + 2.21), (u0 - 0.2, (v0 + v1) / 2 + s * 1.42, yh + 2.21)], 0x9a9893, (0, -s * 0.45, -1))
S.solid(*W((u0 + u1) / 2, (v0 + v1) / 2), DEG, (u1 - u0) / 2, (v1 - v0) / 2, yh + 2.4)
# signs: a round one on a concrete dome, two blue ones, no entry
def post(u, v, h, r=0.03, col=0x9a9da0): y = G(u, v); T.lathe('metal', u, v, [(r, y - 0.1), (r, y + h)], col, 6); S.post(*W(u, v), 0.08, y + h); return y
def disc(u, v, y, r, rows, turn=0):
    q = T.turn((u, v), turn); n = 16; ring = lambda o, d: [(-d, o * math.cos(2 * math.pi * i / n), y + o * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for j, (o, c) in enumerate(rows):
        P = ring(r * o, 0.05 + 0.006 * j)
        for i in range(1, n - 1): q.face('paint', [P[0], P[i], P[i + 1]], c, (-1, 0, 0))
    P = ring(r, 0.03)
    for i in range(1, n - 1): q.face('metal', [P[0], P[i], P[i + 1]], 0x8f9294, (1, 0, 0))
    return q
def parking(u, v, turn=0):
    y = post(u, v, 2.75); q = T.turn((u, v), turn); q.box('metal', -0.06, -0.035, -0.3, 0.3, y + 1.95, y + 2.75, 0x8f9294, ''); q.face('paint', [(-0.064, -0.29, y + 1.96), (-0.064, 0.29, y + 1.96), (-0.064, 0.29, y + 2.74), (-0.064, -0.29, y + 2.74)], 0x3f74c4, (-1, 0, 0))
    f = q.front((-0.064, -0.3), (-0.064, 0.3), y + 3, y, 0xffffff, proud=0.0); f.sign(0.3, y + 2.3, 'P', 0.34, 0xffffff, 0.006, part='paint', o=0.002); q.face('paint', [(-0.068, -0.2, y + 2.05), (-0.068, 0.2, y + 2.05), (-0.068, 0.2, y + 2.2), (-0.068, -0.2, y + 2.2)], 0xf1efe9, (-1, 0, 0))
def dome(u, v): y = G(u, v); T.lathe('concrete', u, v, [(0.42, y - 0.03), (0.36, y + 0.13), (0.18, y + 0.24), (0.05, y + 0.27)], 0xa39d94, 12)
y = post(-6.4, -2.7, 2.5); dome(-6.4, -2.7); q = disc(-6.4, -2.7, y + 2.2, 0.3, ((1, 0xc8413c), (0.8, 0x3f6fbe)), 20); q.bar('paint', (-0.068, -0.17, y + 2.37), (-0.068, 0.17, y + 2.03), 0.004, 0.06, 0xc8413c); q.box('paint', -0.06, -0.035, -0.2, 0.2, y + 1.5, y + 1.86, 0xefede7, '')
parking(-1.9, -10.9, 15); dome(-1.9, -10.9); parking(56.2, -13.6, 90)
y = post(59.6, -14.2, 2.6); q = disc(59.6, -14.2, y + 2.3, 0.32, ((1, 0xc8413c),), 90); q.box('paint', -0.064, -0.058, -0.21, 0.21, y + 2.24, y + 2.36, 0xf4f2ec, '')
# the barrier of the car park, up
y = G(56.6, 3.2); T.box('metal', 56.4, 56.8, 3.0, 3.4, y - 0.1, y + 1.05, 0x5a564f); S.post(*W(56.6, 3.2), 0.25, y + 1.1)
for i in range(8): T.box('paint', 56.57, 56.63, 3.15 + 0.012 * i, 3.23 + 0.012 * i, y + 1.0 + 0.56 * i, y + 1.0 + 0.56 * (i + 1), 0xf0eee8 if i % 2 else 0xc8504a, '')
# lamps: a black post bent over at its head, its light a strip under the arm
def lamp(u, v, turn, h=5.2, arm=1.5):
    y = G(u, v); q = T.turn((u, v), turn); q.box('metal', -0.07, 0.07, -0.07, 0.07, y - 0.1, y + h, 0x3c3d42, 'b'); q.box('metal', -0.07, arm, -0.07, 0.07, y + h, y + h + 0.13, 0x3c3d42, ''); q.box('metal', -0.16, 0.16, -0.16, 0.16, y - 0.05, y + 0.03, 0x4a4b4f)
    q.face('lamp', [(0.5, -0.05, y + h - 0.004), (arm - 0.08, -0.05, y + h - 0.004), (arm - 0.08, 0.05, y + h - 0.004), (0.5, 0.05, y + h - 0.004)], 0xffe3b8, (0, 0, -1), True); S.post(*W(u, v), 0.12, y + h)
for u, v, t in ((9.5, -12.9, 90), (31.5, -12.9, 90), (54.0, -12.9, 90), (56.8, 20.2, 180), (-21.6, 12.0, 0)): lamp(u, v, t)
# bicycles on their hoops down the west side
def bike(u, v, deg, col, seed):
    t = N.turn((u, v), deg); y = G(u, v); r = 0.33
    for c in (-0.54, 0.54):
        t.tube('paint', [(0, c + r * math.cos(a), y + r + r * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(13))], 0.022, 0x55565c, 3)
        for i in range(3): a = math.pi * i / 3 + seed; t.bar('paint', (0, c - r * math.cos(a), y + r - r * math.sin(a)), (0, c + r * math.cos(a), y + r + r * math.sin(a)), 0.014, 0.014, 0xc3c6ca)
    a, b, s, h = (0, -0.54, y + r), (0, -0.1, y + 0.3), (0, -0.24, y + 0.86), (0, 0.38, y + 0.94)
    for p, q_, w in ((a, b, 0.03), (b, s, 0.045), (a, s, 0.025), (b, (0, 0.4, y + 0.72), 0.045), (h, (0, 0.54, y + r), 0.035), (s, h, 0.035)): t.bar('paint', p, q_, w, w, col)
    t.box('paint', -0.07, 0.07, -0.4, -0.14, y + 0.9, y + 0.96, 0x55565c, ''); t.box('paint', -0.28, 0.28, 0.32, 0.36, y + 1.0, y + 1.035, 0x55565c, '')
for i in range(7):
    v = 9.6 + 0.85 * i; y = G(-1.2, v); N.tube('metal', [(-1.7, v, y - 0.05), (-1.7, v, y + 0.75), (-1.0, v, y + 0.75), (-1.0, v, y - 0.05)], 0.025, 0xa5a8aa, 5)
    if noise(i, 9) > 0.25: bike(-1.35, v + 0.16, 90 + 6 * (noise(i) - 0.5), (0x5c5e68, 0x6f8fa6, 0xb5564a, 0x4f7a64, 0xe0ddd4)[i % 5], i)
S.wall(W(-1.7, 9.4), W(-1.7, 15.0), top=G(-1.7, 12) + 0.9, both=True, half=0.4)
# sun beds before the pool's hall; the kitchen's bins
for i in range(6):
    u = 10.2 + 2.2 * i; y = G(16, 64) + 0.06; N.box('wood', u - 0.32, u + 0.32, 63.4, 64.7, y + 0.26, y + 0.32, 0xb99a78, ''); N.bar('wood', (u, 63.4, y + 0.3), (u, 62.85, y + 0.75), 0.64, 0.05, 0xb99a78)
    for a in (-0.28, 0.28): N.box('wood', u + a - 0.03, u + a + 0.03, 63.45, 63.52, y, y + 0.26, 0x9c805f); N.box('wood', u + a - 0.03, u + a + 0.03, 64.6, 64.67, y, y + 0.26, 0x9c805f)
for i in range(3): v = 14.9 - 1.45 * i; y = G(48.5, v); T.box('metal', 48.0, 49.0, v - 0.6, v + 0.6, y + 0.12, y + 1.1, 0x5f7f69); T.box('metal', 47.95, 49.05, v - 0.64, v + 0.64, y + 1.1, y + 1.2, 0x55705e, '')
S.solid(*W(48.5, 13.45), DEG, 0.55, 2.1, G(48.5, 13.4) + 1.2)          # (along the gable: across the lane they shut the court to a car)
hold(1.0)

for q in (k, kf):                                                # (upright boards: the tile lies on its side)
    for f in q.f:
        if f.part == 'boards' and f.uv is None:
            h = math.hypot(f.n[0], f.n[2])
            if h > 0.5: f.uv = [(p[1], (p[0] * f.n[2] - p[2] * f.n[0]) / h) for p in f.p]
S.house(223, 2718, 2895, WHITE, hide=True); S.house(235, 2721, 2906, DARK, hide=True); S.house(235, 2727, 2925, DARK, hide=True); S.house(232, 2738, 2910, DARK, hide=True)
k.shade(1.7, 32, 0.78, ground=2.68); kf.shade(0.8, 16, 0.5, others=(k,))
S.save({'wasa': k, 'wasafine': kf})
