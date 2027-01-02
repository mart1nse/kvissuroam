"""The yard on the left after the Bikernieki circuit's spawn: the long white workshops with their row of square windows, the storey over them, the round grey tower, the hall under a curved
roof with its solar panels, the small block at the yard's far end, two pairs of old sea containers, and the yards' lines, kerbs and parked cars. Measured on the laser flight and on pictures
from the air (for looking at only). No firm's name is on anything. Run: <venv python> tools/riga/blender/bikyard.py"""
import math, random
from carkit import stripe, fell, heap                               # (Riga's own first: Helsinki's folder has a carkit too)
from meetkit import *
from riga import M, dim, mixed                                     # noqa: F811
from shapely.geometry import Polygon, box as sbox
from shapely.ops import triangulate

O = (7878.6, -2027.0); DEG = -22.9                                 # u along the houses' short side to the east, v along the track to the south
L = Life('bikyard', O, 'riga'); S = L.S; A = At(L, *O, DEG); T = A.T(0, 0); N = T.small(); G = lambda u, v: M.ground(*A.w(u, v))
WHITE, PALE, GREY, DARK, FELT, CAP, FRAME, PANE, KERB = 0xe4e4df, 0xd2d5d3, 0x8d9296, 0x53585d, 0xa4a8a9, 0xc9cccc, 0xdfe2e0, 0x3d4a50, 0xd8c98e
LOW = 6.5


def offset(P, d):
    """An outline d metres in, corner for corner (P goes north side, west, south, east)."""
    out = []
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % len(P)]; e = [(p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])]; e = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in e]; n = [(y, -x) for x, y in e]
        q = max(0.3, 1 + n[0][0] * n[1][0] + n[0][1] * n[1][1]); out.append((p[0] + d * (n[0][0] + n[1][0]) / q, p[1] + d * (n[0][1] + n[1][1]) / q))
    return out


def flat(part, P, y, col, up=1, cell=5.0):
    g = Polygon(P); x0, z0, x1, z1 = g.bounds; nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell))
    for i in range(nx):
        for j in range(nz):
            q = g.intersection(sbox(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * (j + 1) / nz))
            for h in getattr(q, 'geoms', [q]):
                if h.geom_type != 'Polygon' or h.area < 0.01: continue
                t = dim(col, 0.95 + 0.1 * noise(i, j, x0)); c = list(h.exterior.coords)[:-1]
                if len(c) == 4: T.face(part, [(*p, y) for p in c], t, (0, 0, up))
                else:
                    for r in triangulate(h):
                        if h.contains(r.representative_point()): T.face(part, [(*p, y) for p in list(r.exterior.coords)[:3]], t, (0, 0, up))


def out(a, b): l = math.dist(a, b); return ((a[1] - b[1]) / l, (b[0] - a[0]) / l)          # (the way a front looks, a on the left from outside)


def window(F, s0, s1, y0, y1, depth=0.16, mid=True):
    o = F.cut((s0 + s1) / 2, s1 - s0, y0, y1, depth=depth); F.glaze(o, depth, tone=PANE, lit=False, curtain=False); F.bars(o, depth, depth - 0.07, FRAME, [((s0 + s1) / 2, 0.055)] if mid else [], [], 0.08); F.sill(s0 - 0.04, s1 + 0.04, y0, CAP, p=0.06, h=0.04)


def gate(F, s0, s1, y0, y1, col=GREY, depth=0.14, rows=None, lights=False):
    """A segmented gate: its leaves one over another, a strip of panes in one of them."""
    o = F.cut((s0 + s1) / 2, s1 - s0, y0, y1, depth=depth, reveal=dim(WHITE, 0.8)); n = rows or max(3, round((y1 - y0) / 0.55)); h = (y1 - y0) / n
    for i in range(n):
        F.pane(o, s0, s1, y0 + i * h, y0 + (i + 1) * h, depth, dim(col, 0.92 + 0.12 * (i % 2)), 'metal')
        if i: F.box('metal', s0, s1, -depth, -depth + 0.015, y0 + i * h - 0.015, y0 + i * h + 0.015, dim(col, 0.62), 'lr')
    if lights:
        m = max(2, round((s1 - s0) / 0.9)); w = (s1 - s0) / m; y = y0 + 2 * h
        for i in range(m): F.quad('glass', [(s0 + w * i + 0.12, -depth + 0.02, y + 0.1), (s0 + w * (i + 1) - 0.12, -depth + 0.02, y + 0.1), (s0 + w * (i + 1) - 0.12, -depth + 0.02, y + h - 0.1), (s0 + w * i + 0.12, -depth + 0.02, y + h - 0.1)], 0x5a686d, F.dirs()[0])


def door(F, s, y0, col, w=1.05, h=2.15):
    o = F.cut(s, w, y0, y0 + h, depth=0.12); F.pane(o, s - w / 2, s + w / 2, y0, y0 + h, 0.12, col, 'metal'); F.box('metal', s + w / 2 - 0.2, s + w / 2 - 0.08, -0.12, -0.06, y0 + 1.0, y0 + 1.04, 0xc9cccc, '')


def glasswall(F, s0, s1, y0, y1, bay=1.6, rails=(), tone=PANE, depth=0.1, frame=0x6f767a):
    o = F.cut((s0 + s1) / 2, s1 - s0, y0, y1, depth=depth); n = max(1, round((s1 - s0) / bay)); b = (s1 - s0) / n; F.glaze(o, depth, tone=tone, lit=False, curtain=False); F.bars(o, depth, depth - 0.09, frame, [(s0 + b * i, 0.07) for i in range(1, n)], [(y, 0.07) for y in rails], 0.08)


def ribs(a, b, y0, y1, col, step=0.9, o=0.0):
    """Upright sheets of metal, each a shade of its own, a seam between them."""
    l = math.dist(a, b); n = max(1, round(l / step)); q = out(a, b); P = lambda s, d: (a[0] + (b[0] - a[0]) * s / l + q[0] * d, a[1] + (b[1] - a[1]) * s / l + q[1] * d)
    for i in range(n):
        s, e = l * i / n, l * (i + 1) / n; T.face('metal', [(*P(s, o), y0), (*P(e, o), y0), (*P(e, o), y1), (*P(s, o), y1)], dim(col, 0.93 + 0.13 * noise(i, a[0], a[1])), (*q, 0))
        if i: N.face('metal', [(*P(s - 0.025, o + 0.012), y0), (*P(s + 0.025, o + 0.012), y0), (*P(s + 0.025, o + 0.012), y1), (*P(s - 0.025, o + 0.012), y1)], dim(col, 0.68), (*q, 0))


def louvres(a, b, y0, y1, col=PALE, o=0.05, h=0.22):
    """A band of slats lying one over another."""
    l = math.dist(a, b); q = out(a, b); P = lambda s, d: (a[0] + (b[0] - a[0]) * s / l + q[0] * d, a[1] + (b[1] - a[1]) * s / l + q[1] * d); n = max(1, round((y1 - y0) / h)); e = (y1 - y0) / n
    for i in range(n):
        y = y0 + i * e; T.face('metal', [(*P(0, o + 0.1), y), (*P(l, o + 0.1), y), (*P(l, o), y + e * 0.8), (*P(0, o), y + e * 0.8)], dim(col, 1.0 - 0.06 * (i % 2)), (q[0], q[1], 0.5)); T.face('metal', [(*P(0, o), y + e * 0.8), (*P(l, o), y + e * 0.8), (*P(l, o), y + e), (*P(0, o), y + e)], dim(col, 0.5), (*q, 0))


def mass(P, y1, holes=None, y0=LOW, feet=None, skip=(), col=WHITE, part='plaster', sunk=0.45, ledge=0.3, roof=FELT, cap=CAP, seed=1, grey=()):
    """A block over the outline P: its fronts with what is cut in them (holes: an edge's number -> functions of its front), a sunk roof behind a parapet with a metal cap."""
    for i, a in enumerate(P):
        if i in skip: continue
        b = P[(i + 1) % len(P)]; f = (feet or {}).get(i, y0)
        if i in grey: ribs(a, b, f, y1, GREY); continue
        F = T.front(a, b, y1, f, col, part=part, proud=0.0, foot=0.9 if f == LOW else 1.0, seed=seed * 16 + i, lit=0)
        for h in (holes or {}).get(i, ()): h(F)
        F.done(ends='', cap=False)
    I, R, J = offset(P, ledge), offset(P, -0.05), offset(P, ledge + 0.02); y = y1 - sunk; flat('concrete', I, y, roof)
    for i in range(len(P)):
        j = (i + 1) % len(P); n = out(P[i], P[j]); T.face(part, [(*I[i], y), (*I[j], y), (*I[j], y1), (*I[i], y1)], dim(col, 0.88), (-n[0], -n[1], 0))
        T.face('metal', [(*R[i], y1 + 0.06), (*R[j], y1 + 0.06), (*J[j], y1 + 0.06), (*J[i], y1 + 0.06)], cap, (0, 0, 1)); T.face('metal', [(*R[i], y1 - 0.1), (*R[j], y1 - 0.1), (*R[j], y1 + 0.06), (*R[i], y1 + 0.06)], dim(cap, 0.95), (*n, 0)); T.face('metal', [(*J[i], y1 - 0.02), (*J[j], y1 - 0.02), (*J[j], y1 + 0.06), (*J[i], y1 + 0.06)], dim(cap, 0.9), (-n[0], -n[1], 0))


def rooflight(u0, u1, v0, v1, y, rise=0.75, step=1.5):
    """A long barrel of milky panes between thin ribs."""
    n = 6; c, w = (u0 + u1) / 2, (u1 - u0) / 2; Q = [(c - w * math.cos(math.pi * i / n), y + 0.2 + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]; m = max(1, round((v1 - v0) / step)); T.box('metal', u0 - 0.08, u1 + 0.08, v0 - 0.08, v1 + 0.08, y, y + 0.22, CAP, 'b')
    for j in range(m):
        a, b = v0 + (v1 - v0) * j / m, v0 + (v1 - v0) * (j + 1) / m
        for (p, r), (q, s) in zip(Q, Q[1:]): T.face('paint', [(p, a, r), (q, a, s), (q, b, s), (p, b, r)], dim(0xc3cdd0, 0.93 + 0.12 * noise(j, p)), (r - s, 0, q - p))
        if j:
            for (p, r), (q, s) in zip(Q, Q[1:]): N.face('metal', [(p, a - 0.035, r + 0.02), (q, a - 0.035, s + 0.02), (q, a + 0.035, s + 0.02), (p, a + 0.035, r + 0.02)], 0xeceeec, (r - s, 0, q - p))
    for v, o in ((v0, -1), (v1, 1)): T.face('paint', [(p, v, r) for p, r in Q], 0xb5bfc2, (0, o, 0))


def vent(u, v, y, r=0.28, h=0.5): N.lathe('metal', u, v, [(r * 0.7, y), (r * 0.7, y + h * 0.6), (r, y + h * 0.62), (r * 0.7, y + h)], 0xb9bdbe, 8)


def pipe(u, v, y, r=0.33):
    """A bent exhaust of the workshop's, on its square foot."""
    T.box('metal', u - 0.55, u + 0.55, v - 0.55, v + 0.55, y, y + 0.35, 0xb6babb, 'b'); T.tube('metal', [(u, v, y + 0.3), (u, v, y + 1.9), (u + 0.15, v + 0.1, y + 2.35), (u + 0.75, v + 0.3, y + 2.6), (u + 1.25, v + 0.45, y + 2.45)], r, 0xa9aeb0, 10)


hold(0.3)
# ---- the workshops
mass([(19.8, 0.6), (-0.5, 0.6), (-0.5, 15.6), (19.8, 15.6)], 13.3, {0: [lambda F: gate(F, 9.8, 13.0, 7.75, 10.7), lambda F: door(F, 15.2, 7.8, 0x7c8489)], 1: [lambda F: gate(F, 0.9, 5.4, 7.62, 11.5, 0x9a9fa1, lights=True)]}, skip=(3,), feet={2: 11.6}, seed=1)
mass([(7.6, 15.6), (-0.3, 15.6), (-0.3, 20.9), (7.6, 20.9)], 11.9, {1: [lambda F: door(F, 2.2, 7.6, 0x83898c), lambda F: door(F, 4.5, 7.6, 0x6e2a2b)]}, skip=(0, 2, 3), seed=2)
mass([(19.9, 15.3), (7.6, 15.3), (7.6, 21.0), (19.9, 21.0)], 15.2, {0: [lambda F: window(F, 2.6, 3.5, 13.9, 14.6, mid=False), lambda F: window(F, 5.2, 6.1, 13.9, 14.6, mid=False)]}, y0=11.4, skip=(3,), seed=3)
rows = [lambda F, s=6.3 + 2.3 * i: window(F, s, s + 1.25, 8.75, 10.05) for i in range(11)]
SOUTH = [(19.8, 20.9), (-0.5, 20.9), (-0.5, 50.9), (6.8, 50.9), (6.8, 62.9), (27.0, 54.6), (20.0, 37.0)]
mass(SOUTH, 13.3, {1: [lambda F: gate(F, 0.4, 3.9, 7.6, 10.95, 0x8a8f92)] + rows}, feet={2: 11.0, 3: 11.0, 4: 10.9, 0: 11.6}, skip=(5, 6), grey=(2, 3, 4), seed=4)
ribs((-0.56, 20.9), (-0.56, 50.9), 11.15, 13.18, DARK, 1.15, 0.0); T.box('metal', -0.6, -0.5, 20.88, 50.95, 11.08, 11.18, 0x3f4449, 'e')
hold(0.25)
for v in (24.4, 31.0, 38.4, 46.2): N.box('metal', -0.86, -0.56, v - 0.1, v + 0.1, 11.5, 11.72, 0xe9ebea, ''); N.face('lamp', [(-0.84, v - 0.08, 11.49), (-0.6, v - 0.08, 11.49), (-0.6, v + 0.08, 11.49), (-0.84, v + 0.08, 11.49)], 0xffeed2, (0, 0, -1), True)
hold(0.3)
T.bar('metal', (15.5, 39.5, 13.0), (22.0, 55.8, 13.0), 0.45, 0.3, CAP)                      # (the low ridge over the joint)
mass([(8.8, 50.9), (-0.2, 50.9), (-0.2, 66.8), (8.8, 66.8)], 11.3, {1: [lambda F, s=s: window(F, s, s + 1.25, 8.75, 10.05) for s in (0.9, 3.2, 5.5)] + [lambda F, s=s: window(F, s, s + 0.55, 9.3, 9.95, mid=False) for s in (9.2, 11.0, 12.8)],
     2: [lambda F: window(F, 6.4, 7.7, 8.5, 9.9)], 3: [lambda F: window(F, 1.8, 3.0, 8.5, 9.9)]}, skip=(0,), seed=5)

# ---- the storey over them, its rounded end to the north, its south leg carried over the yard to the tower
UP = [(30.7, -3.6), (30.4, -5.0), (29.4, -5.9), (28.0, -6.0), (27.3, -4.5), (15.3, -4.5), (15.3, 0.6), (20.0, 0.6), (20.0, 37.0), (29.1, 59.9), (31.3, 59.9), (31.0, 47.3), (25.2, 47.3), (25.2, 14.0), (30.7, 14.0)]
sq = lambda F, s, w=0.95: window(F, s, s + w, 13.55, 14.5, mid=False)
mass(UP, 15.2, {4: [lambda F: gate(F, 8.0, 10.6, 7.95, 10.6), lambda F: window(F, 2.5, 4.0, 11.9, 13.2)], 7: [lambda F, s=s: sq(F, s) for s in (1.5, 4.2, 6.9, 9.6, 12.3, 23.0, 25.8, 28.6, 31.4, 34.0)], 8: [lambda F, s=s: sq(F, s, 0.75) for s in (1.2, 3.4, 5.6)]},
     feet={6: 12.6, 7: 11.6, 8: 10.9, 9: 10.9, 10: 10.9}, skip=(11, 12, 13), grey=(0, 1, 2, 3, 10, 14, 9), seed=6)
louvres((30.7, 13.8), (30.7, -3.4), 13.6, 14.9); louvres((30.7, 13.8), (30.7, -3.4), 11.2, 11.9)
a, b = (30.76, 13.0), (30.76, 3.0); T.face('glass', [(*a, 12.0), (*b, 12.0), (*b, 13.45), (*a, 13.45)], PANE, (1, 0, 0)); T.face('glass', [(30.76, 12.0, 8.3), (30.76, 2.5, 8.3), (30.76, 2.5, 10.6), (30.76, 12.0, 10.6)], PANE, (1, 0, 0))
for i in range(7): T.box('metal', 30.72, 30.84, 2.45 + 1.58 * i, 2.53 + 1.58 * i, 8.25, 10.65, 0xc4c8c9, 'w')
louvres((31.3, 59.5), (31.0, 47.6), 11.6, 13.0); louvres((31.3, 59.5), (31.0, 47.6), 13.7, 14.6)
for u, v in ((22, -1.3), (23.8, -3), (24.3, -0.6)): T.box('metal', u - 0.5, u + 0.5, v - 0.5, v + 0.5, 14.7, 15.05, 0xd9dcdb, 'b'); N.box('paint', u - 0.36, u + 0.36, v - 0.36, v + 0.36, 15.05, 15.07, 0x3c4347, 'b')
for u, v in ((21.5, 2.5), (22.4, 9.0), (28.0, 4.0), (28.6, 52.5)): vent(u, v, 14.75)
T.box('paint', 24.1, 25.1, 20, 46.5, 14.72, 14.95, 0x39424a, 'be')                                # (the dark strip of panes at the hall's foot)

# ---- under the canopy: the workshops' inner walls, the gates in them, the soffit
INN = [(8.8, 57.2), (25.2, 50.4), (25.2, 47.3)]
F = T.front(INN[0], INN[1], 11.0, LOW, PALE, part='concrete', proud=0.0, seed=90, lit=0); gate(F, 1.2, 4.6, 7.05, 10.2, 0x6f767a, lights=True); gate(F, 5.6, 9.0, 7.05, 10.2, 0x6f767a, lights=True); gate(F, 10.0, 13.4, 7.05, 10.2, 0x6f767a, lights=True); door(F, 15.2, 7.1, 0x565d62); F.done(ends='', cap=False)
F = T.front(INN[1], INN[2], 11.0, LOW, PALE, part='concrete', proud=0.0, seed=91, lit=0); door(F, 1.5, 7.15, 0x565d62); F.done(ends='', cap=False)
flat('metal', [(8.8, 57.2), (8.8, 62.05), (27.0, 54.6), (29.1, 59.9), (31.3, 59.9), (31.0, 47.35), (25.2, 47.35), (25.2, 50.4)], 10.95, 0x9fa4a6, -1); hold(0.2)
for u, v in ((13.5, 58.2), (19.0, 55.9), (28.3, 52.0)): T.face('lamp', [(u - 0.5, v - 0.15, 10.93), (u + 0.5, v - 0.15, 10.93), (u + 0.5, v + 0.15, 10.93), (u - 0.5, v + 0.15, 10.93)], 0xfff0d8, (0, 0, -1), True)
hold(0.3)
for u, v in ((26.4, 54.0), (18.4, 57.4)): T.lathe('metal', u, v, [(0.14, 6.6), (0.14, 10.95)], 0xb9bdbe, 10, cap=False); S.post(*A.w(u, v), 0.16, 10.9)

# ---- what stands on the roofs
rooflight(8.2, 11.4, 4.6, 13.4, 12.85); T.box('metal', 8.1, 11.5, 2.9, 4.5, 12.85, 13.7, 0xb9bdbe, 'b'); rooflight(8.3, 11.5, 23.2, 48.3, 12.85)
for u, v in ((7.3, 5.3), (13.2, 4.8)): pipe(u, v, 12.85)
for u, v in ((4.4, 8.3), (15.2, 8.3), (15, 28.3), (4.7, 33.3), (4.7, 43.4), (15.2, 38.4)): vent(u, v, 12.85)
for u, v in ((3.5, 54.5), (4.0, 64.5)): vent(u, v, 10.85)
for u, v in ((15.9, 16.6), (15.3, 19.6)): T.lathe('metal', u, v, [(0.42, 14.75), (0.42, 15.9), (0.62, 15.95), (0.62, 16.1), (0.15, 16.6)], 0xa5aaac, 10)
T.box('metal', 5.0, 6.8, 17.7, 19.3, 11.45, 12.75, 0xdcdfde, 'b'); T.lathe('metal', 5.9, 18.5, [(0.62, 12.75), (0.62, 12.95), (0.5, 12.95)], 0x8c9294, 12); N.lathe('paint', 5.9, 18.5, [(0.5, 12.93), (0.0, 12.9)], 0x2c3134, 12)

# ---- the round tower in its bed
TO = (30.3, 61.0); yt = G(*TO)
T.lathe('metal', *TO, [(1.05, yt - 0.3), (1.05, 16.5), (1.12, 16.5), (1.12, 16.68), (0.0, 16.75)], 0x8b9195, 20); hold(0.3)
for i in range(9): N.lathe('metal', *TO, [(1.06, yt + 1.0 + i), (1.075, yt + 1.02 + i), (1.06, yt + 1.05 + i)], 0x6f757a, 20, cap=False)
for i in range(26):                                                # (the band that winds up round its foot)
    t0, t1 = (0.9 + i * 0.24 for i in (i, i + 1)); y0, y1 = yt + 0.15 + i * 0.13, yt + 0.15 + (i + 1) * 0.13; P = lambda t, r: (TO[0] + r * math.cos(t), TO[1] + r * math.sin(t))
    for r, d in ((1.42, 1), ): T.face('metal', [(*P(t0, r), y0), (*P(t1, r), y1), (*P(t1, r), y1 + 0.9), (*P(t0, r), y0 + 0.9)], 0x767c81, (math.cos(t0), math.sin(t0), 0))
    T.face('metal', [(*P(t0, 1.05), y0 + 0.9), (*P(t1, 1.05), y1 + 0.9), (*P(t1, 1.42), y1 + 0.9), (*P(t0, 1.42), y0 + 0.9)], 0x9aa0a4, (0, 0, 1)); T.face('metal', [(*P(t0, 1.05), y0), (*P(t1, 1.05), y1), (*P(t1, 1.42), y1), (*P(t0, 1.42), y0)], 0x5f656a, (0, 0, -1))
S.post(*A.w(*TO), 1.4, 16.5)

# ---- the hall under its curved roof
PRO = [(25.0, 16.95), (27.0, 17.25), (29.0, 17.4), (32.0, 17.42), (35.0, 17.2), (37.0, 17.0), (39.0, 16.6), (41.0, 16.05), (43.0, 15.4), (45.0, 14.5), (47.0, 13.5), (48.6, 12.75), (50.0, 12.1)]
def YR(u):
    for (a, y), (b, z) in zip(PRO, PRO[1:]):
        if u <= b: return y + (z - y) * (u - a) / (b - a)
    return PRO[-1][1]
V0, V1 = 13.6, 47.9; n = 34
for j in range(n):                                                 # (sheets a metre wide from the ridge down to the eaves, a seam at each)
    a, b = V0 + (V1 - V0) * j / n, V0 + (V1 - V0) * (j + 1) / n; c = dim(0xc4c8c8, 0.95 + 0.1 * noise(j, 3))
    for (p, r), (q, s) in zip(PRO, PRO[1:]): T.face('metal', [(p, a, r), (q, a, s), (q, b, s), (p, b, r)], c, (r - s, 0, q - p))
    if j:
        for (p, r), (q, s) in zip(PRO[::2], PRO[2::2]): N.face('metal', [(p, a - 0.03, r + 0.035), (q, a - 0.03, s + 0.035), (q, a + 0.03, s + 0.035), (p, a + 0.03, r + 0.035)], 0x9ba0a1, (r - s, 0, q - p))
for (p, r), (q, s) in zip(PRO, PRO[1:]):                            # (its edges and its under side)
    for v, o in ((V0, -1), (V1, 1)): T.face('metal', [(p, v, r - 0.4), (q, v, s - 0.4), (q, v, s), (p, v, r)], 0xd6d9d8, (0, o, 0))
    for a, b in ((V0, 14.0), (47.3, V1)) if p < 48 else ((V0, V1),): T.face('metal', [(p, a, r - 0.4), (q, a, s - 0.4), (q, b, s - 0.4), (p, b, r - 0.4)], 0x8f9596, (0, 0, -1))
T.face('metal', [(50.0, V0, 11.7), (50.0, V1, 11.7), (50.0, V1, 12.1), (50.0, V0, 12.1)], 0xd6d9d8, (1, 0, 0)); T.face('metal', [(25.0, V0, 16.5), (25.0, V1, 16.5), (25.0, V1, 16.95), (25.0, V0, 16.95)], 0xd6d9d8, (-1, 0, 0))
F = T.front((25.25, 14.0), (25.25, 47.3), 16.7, 14.7, PALE, part='metal', proud=0.0, seed=95, lit=0); glasswall(F, 1.0, 32.3, 15.3, 16.3, bay=2.6); F.done(ends='', cap=False)
EA = 48.9                                                         # (the glass wall on the pond's side, under the eaves)
F = T.front((EA, 47.3), (EA, 14.0), 12.4, LOW, GREY, part='metal', proud=0.0, seed=96, lit=0); glasswall(F, 0.3, 33.0, 7.55, 12.1, bay=1.9, rails=(9.9,), tone=0x35434a); F.done(ends='', cap=False)
def gable(a, b, v, side, parts):
    """A gable as tall as the roof over it, in strips: parts [(u0, u1, kind)]."""
    o = 1 if side == 's' else -1
    for u0, u1, kind in parts:
        m = max(1, round((u1 - u0) / (1.55 if kind == 'glass' else 2.0)))
        for i in range(m):
            p, q = u0 + (u1 - u0) * i / m, u0 + (u1 - u0) * (i + 1) / m; yp, yq = YR(p) - 0.4, YR(q) - 0.4
            if kind == 'glass':
                R = [7.35, 9.6, 11.9, 14.2, 99]; lo = 7.35; T.face('concrete', [(p, v, LOW), (q, v, LOW), (q, v, 7.35), (p, v, 7.35)], 0xa9a9a4, (0, o, 0))
                for k, y in enumerate(R[1:]):
                    a_, b_ = min(y, yp), min(y, yq)
                    if max(a_, b_) - lo < 0.15: break
                    T.face('glass', [(p, v, min(lo, yp)), (q, v, min(lo, yq)), (q, v, b_), (p, v, a_)], dim(0x8fa79c if k > 1 and side == 's' else 0x4a5c5e, 0.9 + 0.2 * noise(i, k, v)), (0, o, 0)); T.bar('metal', (p, v + o * 0.05, lo), (q, v + o * 0.05, lo), 0.08, 0.1, 0x9ca3a5); lo = y
                T.bar('metal', (p, v + o * 0.05, 7.3), (p, v + o * 0.05, yp), 0.1, 0.1, 0x9ca3a5)
            else:
                h = 0.42; k = 0; y = LOW
                while y < max(yp, yq) - 0.02:                       # (long boards of sheet lying one over another)
                    z = y + h * 4; T.face('metal', [(p, v, min(y, yp)), (q, v, min(y, yq)), (q, v, min(z, yq)), (p, v, min(z, yp))], dim(0xdfe1df, 0.96 + 0.07 * noise(i, k, v)), (0, o, 0))
                    for e in range(1, 5): w = y + h * e; w < min(yp, yq) - 0.1 and N.face('metal', [(p, v + o * 0.012, w - 0.02), (q, v + o * 0.012, w - 0.02), (q, v + o * 0.012, w + 0.02), (p, v + o * 0.012, w + 0.02)], 0xa3a7a7, (0, o, 0))
                    y = z; k += 1
gable(25.2, EA, 47.3, 's', [(25.2, 31.2, 'sheet'), (31.2, EA, 'glass')]); gable(25.2, EA, 14.0, 'n', [(25.2, 34.0, 'sheet'), (34.0, EA, 'glass')])
for u0, u1, y0, y1 in ((27.0, 28.6, 12.6, 13.9), (26.2, 31.0, 15.6, 16.6)): T.box('metal', u0 - 0.08, u1 + 0.08, 47.3, 47.38, y0 - 0.08, y1 + 0.08, 0xb9bfc0, 'n'); T.face('glass', [(u0, 47.4, y0), (u1, 47.4, y0), (u1, 47.4, y1), (u0, 47.4, y1)], PANE, (0, 1, 0))
# its porch, the steps and the terrace
T.box('metal', 36.3, 40.1, 47.36, 49.6, 10.55, 10.95, 0x9da2a4, ''); T.box('metal', 36.3, 36.5, 47.36, 49.6, LOW, 10.55, 0xa7acad, 'bt'); T.box('metal', 39.9, 40.1, 47.36, 49.6, LOW, 10.55, 0xa7acad, 'bt')
T.face('glass', [(36.5, 49.45, 7.3), (39.9, 49.45, 7.3), (39.9, 49.45, 10.55), (36.5, 49.45, 10.55)], 0x3c4a4e, (0, 1, 0))
for u in (36.55, 37.65, 38.2, 38.75, 39.85): T.box('metal', u - 0.05, u + 0.05, 49.42, 49.54, 7.25, 10.55, 0xc4c9ca, 'bt')
T.box('metal', 36.5, 39.9, 49.43, 49.53, 9.5, 9.6, 0xc4c9ca, ''); T.box('concrete', 35.9, 40.5, 49.6, 50.5, LOW, 7.3, 0xbdbab2, 'b'); T.box('concrete', 35.9, 40.5, 50.5, 50.9, LOW, 7.17, 0xb5b2aa, 'b')
T.box('concrete', EA, 50.6, 14.0, 47.3, LOW, 7.55, 0xb7b4ac, 'bw')
for i in range(2): T.box('concrete', 50.6 + 0.35 * i, 50.95 + 0.35 * i, 14.0, 47.3, LOW, 7.4 - 0.14 * i, 0xaeaba3, 'bw')
for i in range(12): N.lathe('metal', 50.45, 14.2 + 2.98 * i, [(0.03, 7.5), (0.03, 8.5)], 0xb9bdbe, 6)
for y in (8.0, 8.5): N.tube('metal', [(50.45, 14.2, y), (50.45, 47.0, y)], 0.025, 0xc5c9ca, 5)
# the panels, four across, and the three long slats over the eaves
hold(0.2); U = [38.7, 39.95, 41.2, 42.45, 43.7]; m = 13
for j in range(m):
    a, b = 14.4 + 33.0 * j / m, 14.4 + 33.0 * (j + 1) / m
    for p, q in zip(U, U[1:]):
        r, s = YR(p) + 0.09, YR(q) + 0.09; T.face('metal', [(p, a, r), (q, a, s), (q, b, s), (p, b, r)], 0xd3d7d8, (r - s, 0, q - p))
        for e in range(2): c, d = a + (b - a) * (e + 0.05) / 2, a + (b - a) * (e + 0.95) / 2; f, g_ = YR(p + 0.06) + 0.11, YR(q - 0.06) + 0.11; T.face('paint', [(p + 0.06, c, f), (q - 0.06, c, g_), (q - 0.06, d, g_), (p + 0.06, d, f)], dim(0x77817f if j == m - 1 else 0x23282d, 0.9 + 0.25 * noise(j, p, e)), (r - s, 0, q - p))
hold(0.3)
for u in (47.5, 48.5, 49.5): T.bar('metal', (u, 14.2, YR(u) + 0.3), (u, 47.4, YR(u) + 0.3), 0.55, 0.07, 0xe0e3e2); [N.box('metal', u - 0.05, u + 0.05, v - 0.05, v + 0.05, YR(u) - 0.02, YR(u) + 0.28, 0x8f9597, 'bt') for v in (14.5, 20.9, 27.3, 33.7, 40.1, 46.8)]
T.bar('metal', (30.2, 30.5, 17.5), (32.4, 30.5, 17.5), 0.35, 0.2, 0x8f9597)

# ---- the small block at the yard's far end
hold(0.3); B = [(8.9, 88.6), (0.8, 88.6), (0.8, 95.8), (8.9, 95.8)]
mass(B, 11.95, {3: [lambda F: gate(F, 2.9, 5.0, 7.75, 10.3, 0x7d8386, rows=1)]}, y0=7.0, sunk=0.2, roof=0x7c8688, seed=8)
L.mural(A.w(1.1, 95.8), A.w(8.6, 95.8), 2.9, seed='bikyard', y=7.75, proud=0.02, low=0.1); hold(0.3)
S.solid(*A.w(4.85, 92.2), DEG, 4.05, 3.6, 11.9)

# ---- the containers: an old pair by the fence under the trees, a white and a red one further on. Their faded names are left off
def rusty(u, v, l, seed, dark=False):
    """Rust on a container's roof and the streaks it runs down the sides."""
    R = random.Random(seed); D = A.T(u, v, 90); E_ = D.small(); a, b = l / 2, 1.22; y = L.foot(D, -a, a, -b, b)[1] + 2.6; hold(0.3)
    for i in range(int(l / 0.28)): e = -a + 0.1 + i * 0.28; D.face('metal', [(e, -b + 0.06, y + 0.03), (e + 0.15, -b + 0.06, y + 0.03), (e + 0.15, b - 0.06, y + 0.03), (e, b - 0.06, y + 0.03)], dim(0xc9cbc8 if dark else 0xd4d6d4, 0.9 + 0.14 * R.random()), (0, 0, 1))
    for i in range(26 if dark else 9):
        x, w = R.uniform(-a + 0.4, a - 0.4) if not dark else -a + 0.4 + (l - 0.8) * R.random() ** 1.7, R.uniform(-b + 0.3, b - 0.3); p, q = R.uniform(0.15, 0.7), R.uniform(0.12, 0.45); n_ = 7
        D.face('metal', [(x + p * math.cos(t) * R.uniform(0.7, 1.1), max(-b + 0.05, min(b - 0.05, w + q * math.sin(t) * R.uniform(0.7, 1.1))), y + 0.045 + i * 0.0005) for t in (6.283 * k / n_ for k in range(n_))], mixed(0x6d4630, 0x3b2a22, R.random()), (0, 0, 1))
    for s in (-1, 1):
        for i in range(22 if dark else 8):
            x = R.uniform(-a + 0.2, a - 0.3); h = R.uniform(0.3, 1.9); w = R.uniform(0.03, 0.12); E_.face('metal', [(x, s * (b + 0.052), y - 0.12), (x + w, s * (b + 0.052), y - 0.12), (x + w * 0.7, s * (b + 0.052), y - h), (x + w * 0.3, s * (b + 0.052), y - h)], mixed(0xb5b5ae, 0x7b5238, R.uniform(0.15, 0.8)), (0, s, 0))
LONG = 12.19
A.dd('box', -16.35, -4.6, 90, 0xe3e5e2, l=LONG); A.dd('box', -13.55, -4.4, 90, 0xe9ebe8, l=LONG); rusty(-16.35, -4.6, LONG, 'a', True); rusty(-13.55, -4.4, LONG, 'b', True)
A.dd('box', -14.1, 14.9, 90, 0xe6e9e8, l=LONG); A.dd('box', -11.5, 16.7, 90, 0xa8383a, l=LONG); rusty(-14.1, 14.9, LONG, 'c')
for (u, v), c in (((-12.6, 7.6), 0xd2a53c), ((-11.9, 8.2), 0x3f6fa0), ((-13.3, 7.9), 0x3f6fa0)): L.barrel(*A.w(u, v), col=c, fire=False)

# ---- the south yard's corner: the shed with the tyres thrown down beside it, the green bins, the brushwood
hold(0.4); y = G(-1, 84); T.box('metal', -2.2, 0.0, 81.4, 86.4, y - 0.3, y + 2.5, 0x9aa9b4, 'bt'); T.face('metal', [(-2.35, 81.2, y + 2.45), (0.15, 81.2, y + 2.7), (0.15, 86.6, y + 2.7), (-2.35, 86.6, y + 2.45)], 0xb3bfc7, (0, 0, 1)); [N.box('metal', -2.24, -2.2, v, v + 0.06, y, y + 2.45, 0x7f8d98, 'e') for v in (82.4, 83.4, 84.4, 85.4)]; S.solid(*A.w(-1.1, 83.9), DEG, 1.1, 2.5, y + 2.5)
for i, (u, v) in enumerate([(-2.9, 81.9), (-3.6, 82.2), (-3.2, 82.9), (-4.1, 82.8), (-3.0, 84.9), (-3.7, 85.3), (-3.1, 85.9), (-4.3, 84.6)]): heap(L, *A.w(u, v), n=2 + i % 3, sides=8)
R = random.Random(7)
for i in range(60):
    u, v = 2.4 + R.gauss(0, 1.0), 85.4 + R.gauss(0, 0.9); t = R.uniform(0, 3.14); l = R.uniform(0.5, 1.5); h = G(u, v) + max(0.05, 1.2 - 0.55 * math.hypot(u - 2.4, v - 85.4)) * R.uniform(0.3, 1.0); N.bar('wood', (u - l * math.cos(t) / 2, v - l * math.sin(t) / 2, h), (u + l * math.cos(t) / 2, v + l * math.sin(t) / 2, h + R.uniform(-0.3, 0.3)), 0.05, 0.05, mixed(0x6b5440, 0x8c775d, R.random()))
hold(0.4); y = G(2.4, 85.4); T.lathe('rubble', 2.4, 85.4, [(1.7, y - 0.2), (1.35, y + 0.45), (0.7, y + 0.85), (0.0, y + 0.95)], 0x5d4c3b, 9, cap=False); S.post(*A.w(2.4, 85.4), 1.3, y + 0.8)
def bin_(u, v, col):
    y = G(u, v); hold(0.35); T.box('paint', u - 0.5, u + 0.5, v - 0.62, v + 0.62, y + 0.12, y + 1.05, col, 'b'); T.box('paint', u - 0.55, u + 0.55, v - 0.66, v + 0.66, y + 1.05, y + 1.17, dim(col, 0.85), ''); [N.box('paint', u + a, u + a + 0.08, v + b, v + b + 0.12, y, y + 0.12, 0x22262a, 'bt') for a in (-0.45, 0.35) for b in (-0.5, 0.4)]; S.solid(*A.w(u, v), DEG, 0.55, 0.66, y + 1.15)
for i in range(4): bin_(4.0, 76.2 + 1.42 * i, 0x4f8f68)
for i in range(2): bin_(12.6 + 1.3 * i, -0.4, 0x3566a0)

# ---- lines, kerbs, islands
W = A.w; line = lambda a, b, w=0.11, col=0xe6e6e2, step=3.0: stripe(L, W(*a), W(*b), w, col, step)
for i in range(17): v = 26.95 + 2.95 * i; line((-13.2 if v < 46 else -11.6, v + 1.5), (-9.4 if v < 46 else -8.0, v - 1.4), 0.1)
for i in range(11): u = 17.0 + 2.42 * i; line((u, 81.6), (u, 82.4)); line((u, 87.6), (u, 88.4)); line((u, 91.3), (u, 92.1))
def bays(a, b, l=5.0, both=False, gap=2.6):
    """A row of places from a to b, each at right angles to the row."""
    d = math.dist(a, b); e = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); m = round(d / gap)
    for i in range(m + 1): u, v = a[0] + e[0] * d * i / m, a[1] + e[1] * d * i / m; line((u - e[1] * l / 2, v + e[0] * l / 2), (u + e[1] * l / 2, v - e[0] * l / 2), 0.1)
    if both: line(a, b, 0.1)
bays((38.8, -21.3), (57.3, -4.3), 10.0, True); bays((32.2, -12.2), (40.8, -3.7))
line((14.5, 92.2), (43.4, 92.7), 0.1, 0x5b5c5d)
for a, b in (((15.0, 57.6), (16.4, 61.0)), ((18.6, 56.0), (20.0, 59.5)), ((15.0, 57.6), (20.0, 59.5)), ((16.4, 61.0), (18.6, 56.0)), ((25.2, 55.8), (25.2, 57.0)), ((25.2, 57.0), (27.5, 57.0))): line(a, b, 0.1, 0xd9c56a if a == (15.0, 57.6) and b == (20.0, 59.5) else 0xe6e6e2)
def kerb(P, closed=True, col=0xc4c1b8, h=0.12, w=0.16, edge=None):
    """A low kerb of stone along points, a painted edge on it."""
    Q = P + P[:1] if closed else P; hold(0.35)
    for a, b in zip(Q, Q[1:]):
        m = max(1, round(math.dist(a, b) / 2.5))
        for i in range(m): p, q = ([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] for t in (i / m, (i + 1) / m)); T.bar('concrete', (*p, G(*p) + h / 2 - 0.1), (*q, G(*q) + h / 2 - 0.1), w, h + 0.2, edge or col, 'b')
oval = lambda u, v, a, b, n=18, p=2.8: [(u + a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), v - b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t))) for t in (6.2832 * i / n for i in range(n))]
ISLE = oval(41.1, 61.2, 4.9, 3.5); BED = oval(*TO, 2.6, 2.6, 16, 2.0); PINE = oval(-3.8, -9.0, 4.2, 2.6, 14, 2.2)
BEAN = [(12.3, 74.6), (12.1, 76.5), (12.5, 79), (13.8, 80.8), (16.7, 81.4), (16.7, 79.7), (14.5, 79.6), (14.4, 74.0), (13.6, 73.1), (12.8, 73.4)]; VERGE = [(4.8, 74), (4.9, 80), (5.9, 84.8), (9.2, 87), (11, 92), (10.4, 98), (14.3, 100), (14.4, 87), (13.0, 85.2), (10.0, 82.6), (8.0, 79.5), (7.4, 74), (6.4, 73)]
for P in (ISLE, BED): kerb(P, edge=KERB)
kerb(BEAN); kerb([(7.4, 73.6), (7.9, 79.5), (10.0, 82.6), (13.0, 85.2), (14.4, 87), (14.4, 99)], False); kerb([(31, 50), (33.5, 52), (37.5, 53.5), (47.6, 53.6), (49.6, 54.8), (50.1, 57), (50.1, 74), (51.5, 81), (54.5, 88)], False, edge=KERB)
kerb(PINE)
for u in (38.3, 40.7, 43.1): N.lathe('metal', u, 62.9, [(0.05, G(u, 62.9)), (0.05, G(u, 62.9) + 0.7)], 0xd9dcdb, 8); hold(0.1); N.lathe('lamp', u, 62.9, [(0.11, G(u, 62.9) + 0.68), (0.13, G(u, 62.9) + 0.8), (0.0, G(u, 62.9) + 0.9)], 0xfff0d8, 8); hold(0.35)
for a, b, w in (((13.9, 67.8), (16.0, 71.3), 1.1), ((15.7, 71.5), (42.0, 72.6), 1.0)): line(a, b, w, 0x4c4d50, 2.4)          # (the strip laid anew in the yard)
# the wire fence across the south yard
L.fence([W(6.0, 67.0), W(6.0, 84.0), W(8.7, 86.4)], 1.7, wire=True)

# ---- the ground: paved yards, grass and earth in their beds
g = lambda kind, P: S.ground(kind, *[W(*p) for p in P])
g('tarmac', [(-9.8, -24), (-10.2, 8), (-10.0, 22.9), (-13.6, 23), (-13.6, 31), (-10.9, 58), (-10.0, 70), (-8.5, 74), (-8.5, 87), (4.7, 88), (4.7, 74), (6.4, 72.5), (14.5, 86), (14.5, 100), (54, 100), (52.5, 56), (55, 47), (55, 12), (30, 5), (30, -8), (18, -14), (14, -24)])
g('grass', VERGE); g('grass', BEAN); g('grass', ISLE); g('gravel', BED); g('gravel', PINE)

# ---- the cars people left there
E1 = 90 - 37                                                      # (the slanted row by the track's fence: noses to the yard)
for (u, v), c in zip([(-11.5, 28.5), (-11.2, 31.8), (-10.8, 35.3), (-10.7, 38.5), (-10.3, 41.8), (-9.5, 45.0), (-9.8, 48.2), (-9.2, 55.0)], ['mazda6 white', 'passat white', 'rav4 white', 'accord black', 'f31 black', 'golf2 #a5161c', 'passat silver', 'model3 white']): A.car(u, v, 180 + 53 + R.uniform(-2, 2), c)
for v, c in ((28.4, 'mazda6 silver'), (43.0, 'rav4 white'), (48.5, 'passat black'), (54.0, 'accord black')): A.car(-2.3, v, 180 + R.uniform(-2, 2) if v != 48.5 else 1, c)
A.car(17.5, 58.6, 23, 'passat black'); A.car(20.2, 79.0, 180, 'model3 white'); A.car(25.3, 79.5, 180, 'rav4 silver'); A.car(32.5, 90.0, 0, 'mazda6 white'); A.car(47.5, 57.3, 290, 'accord black'); A.car(47.7, 64.0, 305, 'passat grey'); A.car(-5.5, 77.2, 218, 'bz4x black'); A.car(22.0, -9.0, 60, 'mazda6 #a5161c')
for u, v, a, c in ((38.0, -24.6, 47, 'golf2 #a5161c'), (33.2, -11.3, 47, 'passat black'), (39.0, -5.5, 47, 'rav4 white'), (50.5, 7.0, 8, 'accord grey'), (39.5, 2.0, 30, 'passat white')): A.car(u, v, a, c)

# ---- what the map had there, its trees through the roofs, and what a car meets
for base, x, z, r in ((706, 7910, -2005, 60), (750, 7919, -1943, 30), (782, 7864, -2025, 30)): S.house(base, x, z, hide=True, r=r)
fell(L, A, (-10.5, -1.5, 56, 66.5), (-19, -11.5, -9.6, 24), (-13.4, 23, -0.5, 43.3), (-11.5, 46.6, -0.5, 74), (-1, 66, 9, 73.5), (-4.5, 74, 34, 97), r=130)
solid = lambda u0, u1, v0, v1, top, low=None: S.solid(*W((u0 + u1) / 2, (v0 + v1) / 2), DEG, (u1 - u0) / 2, (v1 - v0) / 2, top, low)
solid(-0.5, 20.0, 0.6, 15.6, 13.3); solid(-0.3, 20, 15.6, 20.9, 11.9); solid(-0.5, 20.0, 20.9, 50.9, 13.3); solid(-0.2, 8.8, 50.9, 66.8, 11.3); solid(15.3, 30.7, -4.5, 0.6, 15.2); solid(20, 30.7, 0.6, 14.0, 15.2); solid(20, EA, 14.0, 47.3, 14.0)
solid(36.3, 40.1, 47.3, 49.6, 10.9); solid(EA, 50.6, 14.0, 47.3, 7.55); solid(8.6, 13.4, 50.9, 55.2, 11); solid(13.4, 19.0, 50.9, 52.9, 11); solid(20.0, 25.2, 47.3, 50.2, 11)
L.done()
