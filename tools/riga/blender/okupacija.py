"""The Museum of the Occupation of Latvia for the recipe `ratslaukums`: the dark copper box of 1971 on its open ground floor, the white house of 2022 that grows out of it, the
terrace with its steps, the birches and flags before it, and the memorial's tall copper wall.

s runs along the house from its square end (north-west) to the river of traffic behind (south-east), w across it from the Riflemen's side. Measured on the city's 3D model and photographs.
"""
import math
import random

import numpy as np
import shapely
from shapely.geometry import Polygon

from flatwork import *                                           # noqa: F401,F403
from riga import *                                               # noqa: F401,F403
from hel import Turn
from squarekit import BIRCH, drape, flagpole, flight, gy, tree

COP, COPD, WHITE_, GLASS, STONE_, STEP, SETT, SLAB, CORTEN = 0x55675d, 0x303f3a, 0xf4f3f0, 0x6f9aa4, 0x8f857c, 0xc4b4a8, 0x967d77, 0xb5aea4, 0x8f5f48
O = (453.98, 491.58); d = (0.5763, 0.8172); n = (0.8172, -0.5763); FL, YB, YT = 6.2, 8.8, 17.0; DEG = math.degrees(math.atan2(d[1], d[0]))
W = lambda s, w: (O[0] + d[0] * s + n[0] * w, O[1] + d[1] * s + n[1] * w)
RING = [W(-0.2, -0.2), W(-0.2, 16.0), W(34.0, 18.3), W(71.0, 18.3), W(71.0, 0.8), W(40.6, -0.2)]


def build(S, k, f):
    T = Turn(k, (0, 0), 0.0, f); uv = S.uv; R = random.Random(4)
    front = lambda a, b, top, y0, col, part='concrete': T.front(uv(W(*a)), uv(W(*b)), top, y0, col, part=part, proud=0.0)
    up = (0, 0, 1); flat = lambda part, P, y, col, out=up, K=k, lit=False: K.face(part, [(*uv(W(*p)), y) for p in P], col, out, lit)

    # ---- the copper box: nine rows of folded trays, each a little darker or greener than its neighbours, its lower lip standing out
    ROWS = 9; h = (YT - 0.12 - YB) / ROWS
    for a, b in (((0, 15.8), (0, 0)), ((0, 0), (40.54, 0)), ((34.98, 15.8), (0, 15.8))):
        F = front(a, b, YT, YB, COPD); q = twin(F, f); L = F.L; m = round(L / 1.56); N = F.dirs()[0]; fill(F, 'concrete', rect(0, YB, L, YT), 0.0, COPD); z = (N[0], N[1], 0.0)
        for j in range(ROWS):
            y0, y1 = YB + h * j + 0.03, YB + h * (j + 1) - 0.05
            for i in range(m):
                s0, s1 = L * i / m + 0.03, L * (i + 1) / m - 0.03; c = mixed(dim(COP, 0.93 + 0.13 * R.random()), 0x7c9a88, 0.22 * R.random() ** 3); o0, o1 = 0.16, 0.06
                F.quad('concrete', [(s0, o0, y0), (s1, o0, y0), (s1, o1, y1), (s0, o1, y1)], lambda u, v, y, c=c, y0=y0: dim(c, 0.86 + 0.24 * (y - y0) / h), (N[0], N[1], 0.12)); F.quad('concrete', [(s0, 0.0, y0), (s1, 0.0, y0), (s1, o0, y0), (s0, o0, y0)], dim(c, 0.5), (0, 0, -1))
                for s_, e in ((s0, -1), (s1, 1)): q.quad('concrete', [(s_, 0.0, y0), (s_, o0, y0), (s_, o1, y1), (s_, 0.0, y1)], dim(c, 0.7), (e * F.d[0], e * F.d[1], 0))
        F.box('concrete', 0, L, -0.3, 0.12, YT - 0.12, YT + 0.06, dim(COP, 1.1), '')
    flat('concrete', [(0.3, 0.3), (0.3, 15.5), (35.0, 15.5), (40.2, 0.3)], 16.5, 0x9aa09c); SF = front((40.54, 0.0), (34.98, 15.8), YT, YB, COPD); fill(SF, 'concrete', rect(0, 16.3, SF.L, YT), 0.0, dim(COP, 0.9)); fill(SF, 'concrete', rect(0, YB, 1.2, 16.4), 0.0, dim(COP, 0.8))
    for s0, s1, w0, w1 in ((6, 11, 4, 8), (22, 24.5, 8, 11)): T_box(T, uv, W, s0, s1, w0, w1, 16.5, 17.6, 0x7f8784)
    flat('concrete', [(-0.0, -0.0), (0.0, 15.8), (35.0, 15.8), (40.54, 0)], YB, 0x857e78, (0, 0, -1))

    # ---- under it: the stone block at the square's end, an open hall on slim piers one drives through, the glass foyer
    for a, b in (((0.45, 15.55), (0.45, 1.3)), ((0.45, 1.3), (4.85, 1.3)), ((4.85, 1.3), (4.85, 15.55)), ((4.85, 15.55), (0.45, 15.55))):
        F = front(a, b, YB, 5.0, STONE_); L = F.L; m = max(1, round(L / 1.45)); N = F.dirs()[0]
        for j in range(4):
            y0, y1 = 5.0 + 0.95 * j, 5.0 + 0.95 * (j + 1); off = 0.5 * (j % 2); ed = sorted({0, L, *[min(L, max(0, L * (i + off) / m)) for i in range(m + 1)]})
            for s0, s1 in zip(ed, ed[1:]): F.quad('stone', [(s0, 0.0, y0), (s1, 0.0, y0), (s1, 0.0, y1), (s0, 0.0, y1)], dim(mixed(STONE_, 0xb39f8c, 0.7 * R.random()), 0.92 + 0.16 * R.random()), N)
    for s in (8.4, 13.2, 18.0, 22.8):
        for w in (2.4, 13.4): T_box(T, uv, W, s - 0.22, s + 0.22, w - 0.55, w + 0.55, FL - 0.02, YB, 0xe6e0d8, 'plaster'); S.wall(*[W(*p) for p in ((s - 0.22, w - 0.55), (s + 0.22, w - 0.55), (s + 0.22, w + 0.55), (s - 0.22, w + 0.55), (s - 0.22, w - 0.55))][::-1], top=YB)
    for w in (5.0, 8.0, 11.0): [flat('lamp', [(s, w - 0.09), (s, w + 0.09), (s + 2.6, w + 0.09), (s + 2.6, w - 0.09)], YB - 0.03, 0xfff1d2, (0, 0, -1), k, True) for s in (6.4, 11.2, 16.0, 20.8)]

    def glazed(a, b, y0, y1, every=1.5, warm=0.45, deep=0.0, seed=3):
        F = front(a, b, y1, y0, GLASS); q = twin(F, f); L = F.L; m = max(1, round(L / every)); r = random.Random(seed); N = F.dirs()[0]
        for i in range(m):
            s0, s1 = L * i / m, L * (i + 1) / m; lit = r.random() < warm; e = lambda u, v, y, y0=y0: mixed(0xf6cf8c, 0xfff0cf, min(1, (y - y0) / max(0.5, y1 - y0)))
            F.quad('lamp' if lit else 'glass', [(s0, deep, y0), (s1, deep, y0), (s1, deep, y1), (s0, deep, y1)], e if lit else 0x5d7480, N, lit); q.box('metal', s0 - 0.03, s0 + 0.03, deep, deep + 0.07, y0, y1, 0x3a4046, 'b')
        q.box('metal', 0, L, deep, deep + 0.07, y1 - 0.08, y1, 0x3a4046, ''); q.box('metal', 0, L, deep, deep + 0.07, y0, y0 + 0.07, 0x3a4046, ''); return F
    glazed((27.7, 15.4), (27.7, 1.4), FL, YB, warm=0.7); glazed((27.7, 1.4), (40.55, 1.4), FL, YB, warm=0.55, seed=5); glazed((34.1, 15.4), (27.7, 15.4), FL, YB, warm=0.6, seed=8)
    S.wall(*[W(*p) for p in ((27.7, 1.4), (40.55, 1.4), (40.55, 1.0), (70.85, 1.0), (70.85, 18.1), (34.1, 18.1), (34.1, 15.4), (27.7, 15.4), (27.7, 1.4))][::-1], top=16.4); S.wall(*[W(*p) for p in ((0.45, 1.3), (4.85, 1.3), (4.85, 15.55), (0.45, 15.55), (0.45, 1.3))][::-1], top=YB)

    # ---- the white house: stone slabs of many lengths, a ribbon of glass at the old house's foot, a glass edge on its roof
    TOP = 16.45

    def white(a, b, seed, y0=4.8):
        F = front(a, b, TOP, y0, WHITE_); q = twin(F, f); L = F.L; r = random.Random(seed); N = F.dirs()[0]; g = 0.035
        fill(F, 'concrete', rect(0, 8.75, L, TOP), -0.03, 0xa9a7a4); fill(F, 'concrete', rect(0, y0, L, 8.12), -0.03, 0xa9a7a4)
        for y in (*[y0 + (8.1 - y0) / 4 * j for j in range(4)], *[8.75 + 0.9625 * j for j in range(8)]):
            H_ = (8.1 - y0) / 4 if y < 8.1 else 0.9625; s = -r.random() * 2.5
            while s < L:
                l = r.choice((1.8, 2.7, 3.6, 4.5)); s0, s1 = max(0, s), min(L, s + l); s += l
                if s1 - s0 > 0.08: F.quad('concrete', [(s0 + g / 2, 0.0, y + g / 2), (s1 - g / 2, 0.0, y + g / 2), (s1 - g / 2, 0.0, y + H_ - g / 2), (s0 + g / 2, 0.0, y + H_ - g / 2)], dim(WHITE_, 0.955 + 0.05 * r.random()), N)
        m = max(1, round(L / 2.4))
        for i in range(m): s0, s1 = L * i / m, L * (i + 1) / m; lit = r.random() < 0.4; F.quad('lamp' if lit else 'glass', [(s0, -0.12, 8.12), (s1, -0.12, 8.12), (s1, -0.12, 8.75), (s0, -0.12, 8.75)], 0xf8d9a0 if lit else 0x57707e, N, lit); q.box('metal', s0 - 0.02, s0 + 0.02, -0.12, -0.05, 8.12, 8.75, 0x50565c, 'b')
        F.quad('concrete', [(0, -0.12, 8.12), (L, -0.12, 8.12), (L, 0, 8.12), (0, 0, 8.12)], WHITE_, up); F.quad('concrete', [(0, -0.12, 8.75), (L, -0.12, 8.75), (L, 0, 8.75), (0, 0, 8.75)], 0xb7b5b2, (0, 0, -1)); F.box('concrete', 0, L, -0.3, 0.0, TOP - 0.02, TOP, WHITE_, 'bw')
        for i in range(max(1, round(L / 1.6))): e0, e1 = L * i / max(1, round(L / 1.6)) + 0.02, L * (i + 1) / max(1, round(L / 1.6)) - 0.02; F.box('sheet', e0, e1, -0.24, -0.2, TOP, TOP + 0.9, mixed(0x8fc4c4, 0xb9dcd8, r.random()), 'bw')
        return F
    white((40.55, 0.95), (70.85, 0.95), 11); white((70.85, 0.95), (70.85, 18.1), 12); white((70.85, 18.1), (34.1, 18.1), 13, 4.7)
    flat('concrete', [(40.5, 1.2), (34.1, 18.0), (70.7, 18.0), (70.7, 1.2)], 15.8, 0xc9c6c1); T_box(T, uv, W, 46, 57, 6.0, 12.5, 15.8, 17.7, 0x8f979b); T_box(T, uv, W, 60, 64, 8.0, 12.0, 15.8, 17.2, 0xdcd9d4)
    glazed((34.1, 18.1), (34.1, 15.8), YB, 16.4, 1.1, 0.0, seed=21); flat('concrete', [(27.7, 15.4), (34.1, 15.4), (34.1, 18.1), (27.7, 15.8)], YB, 0x857e78, (0, 0, -1))
    glazed((40.55, 0.9), (40.55, 0.0), YB, 16.9, 0.9, 0.0, seed=2)

    # ---- the floor: a terrace of reddish setts between bands of pale slabs, six steps round it, a broad landing towards the traffic
    terrace = rect(2.6, -12.5, 41.2, 1.3); M_ = lambda g: shapely.transform(g, lambda p: np.c_[O[0] + d[0] * p[:, 0] + n[0] * p[:, 1], O[1] + d[1] * p[:, 0] + n[1] * p[:, 1]])

    def laid(G, reds, y=None, cell=2.4, dy=0.035):
        """An outline in the house's own frame: reddish setts where `reds` are, pale slabs elsewhere."""
        drape(S, k, M_(G.intersection(reds)), SETT, 'setts', cell, dy, DEG, O, y, 0.07, 5); drape(S, k, M_(G.difference(reds)), SLAB, 'slabs', cell, dy, DEG, O, y, 0.05, 6)
    fields = join(*[rect(a + 0.17, b, e - 0.17, c) for a, e in zip((3.6, 10, 16, 22, 28, 34), (10, 16, 22, 28, 34, 39.6)) for b, c in ((-10.6, -5.2), (-4.85, 0.9))])
    laid(terrace, fields, FL, 3.0); hall = rect(0.9, 1.3, 41.0, 18.7).difference(join(rect(0.45, 1.3, 4.85, 15.55), rect(27.7, 1.4, 41, 19))); hall = join(hall, rect(27.6, 15.4, 34.1, 18.7))
    drape(S, k, M_(hall), 0xbdb2a6, 'slabs', 3.2, 0, DEG, O, FL, 0.05, 7)
    flight(S, k, [W(2.6, 1.3), W(2.6, -12.5), W(41.2, -12.5)], 1, 2.0, 5.2, FL, STEP, ends=(False, True)); LAND = 5.7; flight(S, k, [W(41.2, -12.5), W(41.2, -2.2)], 1, 1.05, LAND, FL, STEP)
    laid(rect(41.2, -12.5, 45.6, -2.2), rect(41.6, -12.1, 45.2, -2.2), LAND); flight(S, k, [W(41.2, -12.5), W(45.6, -12.5), W(45.6, -2.2)], 1, 1.05, 5.12, LAND, STEP, ends=(True, True)); S.slab([W(41.2, -12.5), W(45.6, -12.5), W(45.6, -2.2), W(41.2, -2.2)], LAND)
    flight(S, k, [W(34.1, 18.7), W(0.9, 18.7), W(0.9, 15.6)], 1, 1.7, 5.35, FL, STEP, ends=(True, False))
    S.slab([W(3.9, -11.2), W(41.2, -11.2), W(41.2, -0.5), W(28.0, 1.4), W(28.0, 15.4), W(34.1, 15.6), W(34.1, 17.4), W(2.2, 17.4), W(2.2, 15.4), W(3.9, 1.2)], FL)
    # the bed of birches along the white wall
    BED = [(41.4, 0.95), (41.4, -2.2), (68.5, -2.2), (68.5, 0.95)]
    for a, b in ((BED[0], BED[1]), (BED[1], BED[2]), (BED[2], BED[3])): F = front(a, b, 5.75, 4.8, STEP); L = F.L; m = max(1, round(L / 2.4)); [F.box('stone', L * i / m, L * (i + 1) / m - 0.012, -0.32, 0.0, 4.8, 5.75, dim(STEP, 0.95 + 0.1 * R.random()), 'bw') for i in range(m)]
    drape(S, k, M_(rect(41.5, -1.9, 68.3, 0.95)), SETT, 'setts', 2.6, 0, DEG, O, 5.66, 0.08, 8); S.wall(*[W(*p) for p in BED[::-1]], top=5.75)
    for i, s in enumerate((43.6, 48.4, 53.6, 59.0, 64.6)): x, z = W(s, -0.75); tree(S, k, f, x, z, 5.6, (5.6, 4.2, 5.2, 5.9, 5.4)[i], (1.25, 0.9, 1.15, 1.3, 1.2)[i], 30 + i, BIRCH, 1 if i != 1 else 2, 0xf4f0ea, (190, 120, 170, 200, 180)[i], 0.25, 0.22); S.post(x, z, 0.12, 7.5)
    # the three flags: Latvia's, Ukraine's, Europe's
    way = (0.75, 0.35)
    for i, s in enumerate((34.4, 37.0, 39.6)):
        x, z = W(s, -2.6); B = (((2, 0x9b2335), (1, 0xf6f3ee), (2, 0x9b2335)), ((1, 0x2f6fc4), (1, 0xf2cf3e)), ((1, 0x2b4a9c),))[i]; P = flagpole(S, k, f, x, z, FL, 9.6, B, way, seed=i)
        if i == 2:
            for j in range(12):
                a = j * math.pi / 6; c = (0.5 + 0.17 * math.cos(a), 0.5 + 0.3 * math.sin(a))
                for e in (-0.02, 0.02): p = [P(c[0] + x_ * 0.024, c[1] + y_ * 0.045) for x_, y_ in ((-1, 0), (0, -1), (1, 0), (0, 1))]; f.face('sheet', [(q[0] - way[1] * e * 1.4, q[1] + way[0] * e * 1.4, q[2]) for q in p], 0xf2cf3e, (-way[1] * (1 if e > 0 else -1), way[0] * (1 if e > 0 else -1), 0))

    # ---- the memorial wall: a tall leaf of copper-brown mosaic with small lights in it, a low dark way through its foot
    a, b, c_, d_ = (467.41, 554.28), (482.06, 543.97), (482.5, 544.56), (467.81, 554.88); Y0, Y1 = 4.9, 15.2; r = random.Random(77)
    for p, q_, cell, small in ((b, a, 0.62, True), (d_, c_, 1.24, False)):
        F = T.front(uv(p), uv(q_), Y1, Y0, CORTEN, part='rust', proud=0.0); q = twin(F, f); L = F.L; N = F.dirs()[0]; m, l = round(L / cell), round((Y1 - Y0) / cell); hole = (1.6, 3.1) if small else (L - 3.1, L - 1.6); plain = (0, 4.6) if small else (L - 4.6, L)
        for i in range(m):
            for j in range(l):
                s0, s1, y0, y1 = L * i / m, L * (i + 1) / m, Y0 + (Y1 - Y0) * j / l, Y0 + (Y1 - Y0) * (j + 1) / l; sm, ym = (s0 + s1) / 2, (y0 + y1) / 2
                if plain[0] < sm < plain[1] and ym < 8.6: continue
                t = 0.5 + 0.5 * math.sin(0.55 * i + 0.9 * math.sin(0.4 * j)) * math.cos(0.5 * j - 0.3 * i); c = mixed(mixed(0x7a5c4f, 0x757164, t), 0x9c7a62, 0.3 * r.random()); F.quad('rust', [(s0, 0, y0), (s1, 0, y0), (s1, 0, y1), (s0, 0, y1)], dim(c, 0.9 + 0.2 * r.random()), N)
                if small and r.random() < 0.8:
                    e = 0.13 + 0.07 * r.random(); w_ = r.random() < 0.08 + 0.4 * (ym < 8.0); q.quad('lamp' if w_ else 'rust', [(sm - e, 0.035, ym), (sm, 0.035, ym - e), (sm + e, 0.035, ym), (sm, 0.035, ym + e)] if (i + j) % 2 else [(sm - e, 0.035, ym - e), (sm + e, 0.035, ym - e), (sm + e, 0.035, ym + e), (sm - e, 0.035, ym + e)], 0xffd79a if w_ else dim(c, 1.25), N, w_)
        fill(F, 'rust', rect(*(plain[0], Y0, plain[1], Y0 + (Y1 - Y0) * math.ceil((8.6 - Y0) / ((Y1 - Y0) / l) - 0.5) / l)).difference(rect(hole[0], Y0, hole[1], 7.3)), 0.0, CORTEN, 1.6); fill(F, 'metal', rect(hole[0], Y0, hole[1], 7.3), -0.3, 0x2a2228); rim(F, 'rust', rect(hole[0], Y0, hole[1], 7.3), -0.3, 0.0, dim(CORTEN, 0.7), inward=True)
    for p, q_ in ((a, d_), (c_, b)): F = T.front(uv(p), uv(q_), Y1, Y0, CORTEN, part='rust', proud=0.0); fill(F, 'rust', rect(0, Y0, F.L, Y1), 0.0, CORTEN, 1.7)
    k.face('rust', [(*uv(p), Y1) for p in (a, b, c_, d_)], dim(CORTEN, 1.1), up); S.wall(b, c_, d_, a, b, top=Y1)
    for i in range(7): t = 0.1 + 0.8 * i / 6; x, z = a[0] + (b[0] - a[0]) * t - 0.576 * 2.4, a[1] + (b[1] - a[1]) * t - 0.817 * 2.4; y = gy(x, z) + 0.04; u, v = uv((x, z)); f.box('lamp', u - 0.14, u + 0.14, v - 0.14, v + 0.14, y - 0.02, y + 0.01, 0xffe4b0, 'b', True)
    return laid, M_


def T_box(T, uv, W, s0, s1, w0, w1, y0, y1, col, part='concrete'):
    """A box in the house's own frame."""
    P = [uv(W(*p)) for p in ((s0, w0), (s1, w0), (s1, w1), (s0, w1))]
    for i, o in zip(range(4), ((-n[0], -n[1]), (d[0], d[1]), (n[0], n[1]), (-d[0], -d[1]))): p, q = P[i], P[(i + 1) % 4]; T.k.face(part, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], dim(col, 0.96), (*o, 0))
    T.k.face(part, [(*p, y1) for p in P], col, (0, 0, 1))
