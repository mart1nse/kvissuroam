"""What stands and lies on a square, for Riga's recipes: stone laid over the ground as the map has it, steps round a corner, leaves, lamps, flowers, planters, benches.

    y = gy(x, z)                                                   # the ground there (the baked squares; before they are there, the ground they will be baked from)
    drape(S, k, polygon, 0xa9a099, 'setts', cell=2.5)              # paving that follows it, 3 cm over it: only for the eye, a car drives on the ground
    flight(S, k, line, 1, run=2.0, y0=5.2, y1=6.2, col=...)        # steps down from a line of points, mitred round its corners, a slope for the wheels
"""
import math
import os
import random
import sys

import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox

from flatwork import geoms, tris
from hel import M, dim, mixed
from parts import soft

_far = None


def gy(x, z):
    """The ground's height: the baked square's, or (while its square is not there yet) the ground it will be baked from."""
    global _far
    try: return float(M.ground(x, z))
    except FileNotFoundError:
        if _far is None:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import ground as g_; _far = g_.Ground(np.load(f'{g_.WORK}/ground.npy', mmap_mode='r'))
        return float(_far.at([(x, z)])[0])


def drape(S, k, G, col, part='setts', cell=2.5, dy=0.03, deg=0.0, at=(0.0, 0.0), y=None, tone=0.05, seed=1, over=None):
    """An outline (points (x, z), or a shapely figure) laid with stone in squares of `cell` metres, its grid turned by deg about `at`; y: at one height, not on the ground;
    over(x, z): how much higher than the map's ground the ground is drawn there (citypave.py: a block between kerbs is lifted, its lawns too)."""
    G = G if hasattr(G, 'geom_type') else Polygon(G); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); r = random.Random(seed)
    into = lambda p: np.c_[(p[:, 0] - at[0]) * c + (p[:, 1] - at[1]) * s, -(p[:, 0] - at[0]) * s + (p[:, 1] - at[1]) * c]; back = lambda u, v: (at[0] + u * c - v * s, at[1] + u * s + v * c)
    Q = shapely.transform(G, into); x0, z0, x1, z1 = Q.bounds; h = {}

    def H(u, v):
        q = (round(u, 3), round(v, 3))
        if q not in h: X = back(u, v); h[q] = (*S.uv(X), y if y is not None else gy(*X) + dy + (over(*X) if over else 0.0))
        return h[q]
    nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell)); shapely.prepare(Q)
    for i in range(nx):
        for j in range(nz):
            B = sbox(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * (j + 1) / nz)
            if not Q.intersects(B): continue
            q = dim(col, 1 - tone / 2 + tone * r.random())
            for g in ([B] if Q.contains(B) else geoms(Q.intersection(B))):
                if g.area < 0.004: continue
                for t in tris(g):                                          # (the stones' picture turned with the grid)
                    p = [H(*e) for e in t]; w = [(float(e[0]), float(e[1])) for e in t]
                    if len(p) == 4 and y is None and abs(p[0][2] + p[2][2] - p[1][2] - p[3][2]) > 0.012: k.face(part, p[:3], q, (0, 0, 1), uv=w[:3]); k.face(part, [p[0], p[2], p[3]], q, (0, 0, 1), uv=[w[0], w[2], w[3]])
                    else: k.face(part, p, q, (0, 0, 1), uv=w)


def offset(line, w, side):
    """A line of points moved w to its side (side 1: the way (-dz, dx) looks), its corners mitred."""
    out = []; N = [(-(b[1] - a[1]) / math.dist(a, b) * side, (b[0] - a[0]) / math.dist(a, b) * side) for a, b in zip(line, line[1:])]
    for i, p in enumerate(line):
        a, b = N[max(0, i - 1)], N[min(len(N) - 1, i)]; m = 1 + a[0] * b[0] + a[1] * b[1]; out.append((p[0] + (a[0] + b[0]) / m * w, p[1] + (a[1] + b[1]) / m * w))
    return out


def flight(S, k, line, side, run, y0, y1, col, rise=0.165, part='stone', drive=True, crest=1.4, long=3.0, ends=(True, True)):
    """Steps down from a line of points at y1 to y0 over `run` metres to its side, round its corners in one."""
    n = max(1, round((y1 - y0) / rise)); w, h = run / n, (y1 - y0) / n; R = [offset(line, w * i, side) for i in range(n + 1)]; first = len(k.f); lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for e in range(len(line) - 1):
        a, b = line[e], line[e + 1]; L = math.dist(a, b); o = (-(b[1] - a[1]) / L * side, (b[0] - a[0]) / L * side); m = max(1, round(L / long))
        for i in range(n):
            yt = y1 - h * i; j0 = 0.3 * ((i * 5) % 7) / 7
            for j in range(m):
                t0, t1 = 0 if j == 0 else (j - j0) / m, 1 if j == m - 1 else (j + 1 - j0) / m; c = dim(col, 0.95 + 0.1 * (((i * 7 + j * 13 + e * 5) % 11) / 11)); p = [S.uv(lerp(R[i][e], R[i][e + 1], t)) for t in (t0, t1)] + [S.uv(lerp(R[i + 1][e], R[i + 1][e + 1], t)) for t in (t1, t0)]
                k.face(part, [(*q, yt) for q in p], c, (0, 0, 1)); k.face(part, [(*p[3], yt - h), (*p[2], yt - h), (*p[2], yt), (*p[3], yt)], dim(c, 0.88), (*o, 0))
        if drive:
            q = offset([a, b], -crest, side); z = offset([a, b], run + 0.4, side) if len(line) == 2 else [offset(line, run + 0.4, side)[e], offset(line, run + 0.4, side)[e + 1]]; r = [R[n][e], R[n][e + 1]]; S.slab([q[0], q[1], line[e + 1], z[1], z[0], line[e]], [(*a, y1), (*b, y1), (a[0] + o[0] * run, a[1] + o[1] * run, y0)], y1)
    for v, d, on in ((0, -1, ends[0]), (-1, 1, ends[1])):                 # (an open end's cheek)
        if not on: continue
        a, b = line[0 if v == 0 else -2], line[1 if v == 0 else -1]; L = math.dist(a, b); D = ((b[0] - a[0]) / L * d, (b[1] - a[1]) / L * d)
        for i in range(n): p, q = S.uv(R[i][v]), S.uv(R[i + 1][v]); k.face(part, [(*p, y0 - 0.3), (*q, y0 - 0.3), (*q, y1 - h * i), (*p, y1 - h * i)], dim(col, 0.92), (*D, 0))
    for g in k.f[first:]: g.lift = 0.22


def leafy(k, c, r, n, cols, size=0.2, seed=1, part='sheet', hollow=0.5, droop=0.0):
    """A crown, a bush or a basket of flowers: n sprays (two small leaves bent along a rib) in an ellipsoid round c (u, v, y), r its three half sizes, each lit as its place on it is."""
    R = random.Random(seed); C = [soft(q) for q in cols]
    for i in range(n):
        a, b = R.random() * 6.283, math.asin(2 * R.random() - 1); d = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); q = (hollow + (1 - hollow) * R.random()) ** 0.6; p = [c[j] + d[j] * r[j] * q for j in range(3)]
        t = (-math.sin(a), math.cos(a), 0.0); f = R.random() * 6.283; up = (-math.cos(a) * math.sin(b), -math.sin(a) * math.sin(b), math.cos(b)); e = [t[j] * math.cos(f) + up[j] * math.sin(f) for j in range(3)]; g = [t[j] * -math.sin(f) + up[j] * math.cos(f) for j in range(3)]
        L = size * (0.7 + 0.6 * R.random()); W = L * 0.42; tip = [p[j] + e[j] * L + d[j] * L * 0.25 for j in range(3)]; tip[2] -= droop * L; mid = [p[j] + e[j] * L * 0.5 + d[j] * L * 0.2 for j in range(3)]
        N = (d[0] * 0.8, d[1] * 0.8, d[2] * 0.8 + 0.45); l = math.sqrt(sum(x * x for x in N)); N = tuple(x / l for x in N); cc = R.choice(C); sh = 0.66 + 0.34 * q * (0.6 + 0.4 * max(-0.2, d[2])) + 0.1 * R.random(); cc = tuple(min(1.0, x * sh) for x in cc)
        for s in (-1, 1): m = [mid[j] + g[j] * W * s - d[j] * L * 0.06 for j in range(3)]; k._smooth(part, [tuple(p), tuple(m), tuple(tip)], [N] * 3, [cc] * 3); k.f[-1].uv = [(0.0, 0.0)] * 3
    return k


def clump(k, c, r, cols, seed=1, n=8, m=4, part='sheet', rough=0.0):
    """The body of a bush or a basket: one lumpy ball of few faces, darker below, each corner a leaf's or a flower's colour (what shows from afar; near, leaves stand round it).
    rough: its corners stand in and out by as much and each face is lit and coloured by itself, as a bough's sprays are."""
    R = random.Random(seed); C = [soft(q) for q in cols]; P = []
    for j in range(m + 1):
        b = -math.pi / 2 + math.pi * j / m; P.append([])
        for i in range(n if 0 < j < m else 1):
            a = 6.283 * (i + 0.5 * (j % 2) + rough * (R.random() - 0.5)) / n; q = 0.86 + 0.28 * R.random() + rough * (R.random() - 0.5); d = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); s = (0.62 + 0.2 * (d[2] + 1)) * (0.9 + 0.2 * R.random()); P[-1].append((tuple(c[e] + d[e] * r[e] * q for e in range(3)), (d[0], d[1], d[2] * 0.8 + 0.3), tuple(min(1, e * s) for e in R.choice(C))))

    def leaf(t):
        if not rough: return [q[1] for q in t], [q[2] for q in t]
        N = [sum(q[1][e] for q in t) / 3 + rough * (R.random() - 0.5) for e in range(3)]; g = 0.86 + 0.28 * R.random(); return [tuple(N)] * 3, [tuple(min(1, e * g) for e in t[0][2])] * 3
    for j in range(m):
        A, B = P[j], P[j + 1]
        for i in range(n):
            a, b, e, f = A[i % len(A)], A[(i + 1) % len(A)], B[i % len(B)], B[(i + 1) % len(B)]
            for t in ((a, b, e), (b, f, e)) if len(A) > 1 and len(B) > 1 else (((a, e, f),) if len(A) == 1 else ((a, b, e),)): k._smooth(part, [q[0] for q in t], *leaf(t)); k.f[-1].uv = [(0.0, 0.0)] * 3


GREENS = (0x7fa05a, 0x8fae62, 0x6c9155, 0x9ab86c); BIRCH = (0x93b45c, 0xa9c46c, 0x86a85a, 0xb8c96e); LEAVES = (0x7da055, 0x6b9150, 0x8bac60, 0x5f8649); BLOOM = (0xe2553a, 0xea6a44, 0xd94838, 0xf08a5c); GERANIUM = (0xe2553a, 0xea6a44, 0xd94838, 0x7da055, 0x6b9150, 0xf08a5c)
TALL = 1.9                                                                  # m: a post under 1.5 m is not met at all (`pierPush` in src/world/data.js takes a car for over it), so low things say this
IRONGREEN, IRONBLACK, SLAT = 0x3c4f50, 0x2c2d33, 0xb48a62


def tree(S, k, f, x, z, y, h, r, seed, cols=GREENS, stems=1, bark=0xefe9df, leaves=190, size=0.3, low=0.34):
    """A young tree: thin stems, a few boughs, a crown of leaves (near only) round a sparse one that shows from afar."""
    R = random.Random(seed); u, v = S.uv((x, z))
    for i in range(stems):
        a = 6.283 * i / stems + R.random(); e = (0.5 * r * (stems > 1), 0.0)[0]; t = (u + math.cos(a) * e, v + math.sin(a) * e, y + h * 0.82); f.tube('wood', [(u + math.cos(a) * 0.05, v + math.sin(a) * 0.05, y), ((u + t[0]) / 2 + 0.05 * R.random(), (v + t[1]) / 2, y + h * 0.42), t], 0.018 + 0.011 * h / stems ** 0.5, bark, 5)
        for j in range(3 if stems == 1 else 1): b = a + 2.1 * j + R.random(); q = y + h * (0.42 + 0.13 * j); f.tube('wood', [(u + (t[0] - u) * 0.5, v + (t[1] - v) * 0.5, q), (u + math.cos(b) * r * 0.62, v + math.sin(b) * r * 0.62, q + h * 0.14)], 0.014, bark, 3)
    c = (u, v, y + h * (1 + low) / 2); q = (r, r, h * (1 - low) / 2); a0 = R.random() * 6.283                 # (the crown is four boughs of leaves, each with a dark lump in it, which is all that shows from afar)
    for i in range(4):
        a = a0 + 2.094 * i; e = 0.45 * r * (i < 3); p = (u + math.cos(a) * e, v + math.sin(a) * e, c[2] + (-0.45, -0.12, 0.12, 0.42)[i] * q[2]); b = (r * 0.56, r * 0.56, q[2] * 0.56)
        clump(k, p, tuple(0.72 * o for o in b), [dim(o, 0.84) for o in cols], seed + i, 7, 4, rough=0.6); leafy(f, p, b, leaves // 4, cols, size, seed + 11 * i, hollow=0.62)


def lantern(S, k, f, x, z, y, basket=True, h=3.35, seed=1, col=IRONGREEN):
    """The Old Town's lamp post of cast iron: a fluted shaft on a stout foot, a hanging garden of red geraniums, one six-sided lantern."""
    u, v = S.uv((x, z)); k.lathe('paint', u, v, [(0.24, y), (0.24, y + 0.16), (0.2, y + 0.22), (0.165, y + 0.95), (0.18, y + 1.0), (0.17, y + 1.12), (0.115, y + 1.2), (0.07, y + h), (0.1, y + h + 0.04), (0.06, y + h + 0.14)], col, 8, False)
    f.lathe('paint', u, v, [(0.27, y), (0.27, y + 0.08), (0.24, y + 0.12)], dim(col, 0.9), 8); f.lathe('paint', u, v, [(0.13, y + 1.45), (0.14, y + 1.5), (0.11, y + 1.56)], dim(col, 1.15), 8, False); f.lathe('paint', u, v, [(0.12, y + 2.1), (0.13, y + 2.15), (0.1, y + 2.2)], dim(col, 1.15), 8, False)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; c, s = math.cos(a), math.sin(a); f.tube('paint', [(u + c * 0.06, v + s * 0.06, y + h - 0.05), (u + c * 0.2, v + s * 0.2, y + h - 0.02), (u + c * 0.24, v + s * 0.24, y + h + 0.1), (u + c * 0.17, v + s * 0.17, y + h + 0.16)], 0.014, col, 3)
    y2 = y + h + 0.14; k.lathe('lamp', u, v, [(0.115, y2), (0.2, y2 + 0.46)], 0xffe6b4, 6, False); k.lathe('paint', u, v, [(0.27, y2 + 0.46), (0.25, y2 + 0.5), (0.1, y2 + 0.66), (0.05, y2 + 0.72), (0.05, y2 + 0.8), (0.0, y2 + 0.95)], col, 6, False); f.lathe('paint', u, v, [(0.0, y2 + 0.455), (0.27, y2 + 0.46)], col, 6, False)
    for i in range(6): a = i * math.pi / 3; c, s = math.cos(a), math.sin(a); f.bar('paint', (u + c * 0.12, v + s * 0.12, y2), (u + c * 0.205, v + s * 0.205, y2 + 0.46), 0.022, 0.022, col, 'az'); f.lathe('paint', u + c * 0.27, v + s * 0.27, [(0.022, y2 + 0.46), (0.0, y2 + 0.62)], col, 4, False)
    if basket: b = y + h - 0.62; clump(k, (u, v, b - 0.02), (0.4, 0.4, 0.33), (0x5f8649, 0x547a42, 0x6b9150, 0x4f7340), seed, 7, 4); leafy(f, (u, v, b - 0.05), (0.56, 0.56, 0.42), 64, LEAVES, 0.18, seed, hollow=0.6, droop=0.7); leafy(f, (u, v, b + 0.04), (0.6, 0.6, 0.4), 80, BLOOM, 0.13, seed + 5, hollow=0.75)
    S.post(x, z, 0.24, y + TALL)


def crook(S, k, f, x, z, y, deg, h=5.6, arms=1, col=IRONBLACK, lamp=0xfff0c8):
    """A tall slim lamp post with a curled arm (or two) and a bell-shaped head hanging from each."""
    u, v = S.uv((x, z)); k.lathe('paint', u, v, [(0.13, y), (0.13, y + 0.1), (0.1, y + 0.16), (0.09, y + 0.9), (0.055, y + 1.0), (0.04, y + h)], col, 6, False)
    for i in range(arms):
        a = math.radians(deg) + math.pi * i; c, s = math.cos(a), math.sin(a); P = lambda o, q: (u + c * o, v + s * o, y + q); k.tube('paint', [P(0, h - 0.1), P(0.05, h + 0.35), P(0.28, h + 0.6), P(0.55, h + 0.52), P(0.66, h + 0.22)], 0.024, col, 4); f.tube('paint', [P(0.03, h - 0.35), P(0.3, h - 0.1), P(0.42, h + 0.18), P(0.3, h + 0.3), P(0.2, h + 0.18)], 0.013, col, 3)
        q = P(0.66, 0)[:2]; k.lathe('paint', *q, [(0.23, y + h - 0.06), (0.2, y + h + 0.06), (0.06, y + h + 0.17), (0.03, y + h + 0.25)], col, 7, False); k.lathe('lamp', *q, [(0.0, y + h - 0.14), (0.14, y + h - 0.1), (0.19, y + h - 0.04)], lamp, 7, False)
    S.post(x, z, 0.13, y + TALL)


def bench(S, k, f, x, z, y, deg, w=1.8):
    """Wooden slats on a dark frame, its back towards -v."""
    from hel import Turn
    t = Turn(f, S.uv((x, z)), math.radians(deg)); r = random.Random(int(x * 7 + z))
    for i in range(5): t.box('wood', -w / 2, w / 2, -0.2 + 0.1 * i, -0.115 + 0.1 * i, y + 0.42, y + 0.455, dim(SLAT, 0.94 + 0.12 * r.random()), '')
    for i in range(4): t.bar('wood', (-w / 2, -0.25 - 0.035 * i, y + 0.55 + 0.1 * i), (w / 2, -0.25 - 0.035 * i, y + 0.55 + 0.1 * i), 0.03, 0.075, dim(SLAT, 0.94 + 0.12 * r.random()))
    for e in (-1, 1): a = e * (w / 2 - 0.16); t.bar('paint', (a, 0.26, y), (a, 0.24, y + 0.41), 0.05, 0.05, IRONBLACK); t.bar('paint', (a, -0.32, y), (a, -0.22, y + 0.5), 0.05, 0.05, IRONBLACK); t.bar('paint', (a, -0.22, y + 0.5), (a, -0.375, y + 0.9), 0.05, 0.03, IRONBLACK); t.bar('paint', (a, -0.24, y + 0.4), (a, 0.28, y + 0.4), 0.05, 0.04, IRONBLACK)
    c, q = math.cos(math.radians(deg)) * w / 2, math.sin(math.radians(deg)) * w / 2; S.wall((x - c, z - q), (x + c, z + q), top=y + 0.75, both=True)


def planter(S, k, f, x, z, y, deg, w=1.7, d=1.7, h=0.78, seed=1, plant='tree', cols=GREENS, col=0xf3efe8):
    """A square box of white concrete with grasses and a small tree of many stems."""
    from hel import Turn
    t = Turn(k, S.uv((x, z)), math.radians(deg), f); t.box('concrete', -w / 2, w / 2, -d / 2, d / 2, y - 0.1, y + h, col, 'bt'); q = 0.09; t.face('straw', [(-w / 2 + q, -d / 2 + q, y + h - 0.06), (w / 2 - q, -d / 2 + q, y + h - 0.06), (w / 2 - q, d / 2 - q, y + h - 0.06), (-w / 2 + q, d / 2 - q, y + h - 0.06)], 0x6d5a45, (0, 0, 1))
    for a in ((-w / 2, w / 2, -d / 2, -d / 2 + q), (-w / 2, w / 2, d / 2 - q, d / 2), (-w / 2, -w / 2 + q, -d / 2 + q, d / 2 - q), (w / 2 - q, w / 2, -d / 2 + q, d / 2 - q)): t.box('concrete', *a, y + h - 0.12, y + h + 0.001, dim(col, 1.02), 'b')
    u, v = S.uv((x, z)); leafy(f, (u, v, y + h + 0.05), (w * 0.43, d * 0.43, 0.25), int(30 * w * d), cols, 0.2, seed + 40, hollow=0.7); clump(k, (u, v, y + h - 0.02), (w * 0.38, d * 0.38, 0.17), [dim(o, 0.84) for o in cols], seed, 8, 3, rough=0.6)
    if plant == 'tree': tree(S, k, f, x, z, y + h - 0.05, 2.5 + 0.5 * ((seed * 7) % 5) / 5, 1.05 + 0.25 * ((seed * 3) % 4) / 4, seed, cols, stems=4, bark=0x9c8a76, leaves=150, size=0.27, low=0.3)
    m = max(0.0, (max(w, d) - min(w, d)) / 2); a = math.radians(deg) + (0 if w >= d else math.pi / 2); [S.post(x + e * math.cos(a), z + e * math.sin(a), 0.5 * min(w, d), y + TALL) for e in ((-m, m) if m > 0.2 else (0.0,))]


def bowl(S, k, f, x, z, y, r=1.0, seed=1, col=0x33363c, cols=(0xf0b13c, 0xf4c85a, 0xe88a3a, 0x86a85a, 0x74984f)):
    """A wide dark bowl of flowers."""
    u, v = S.uv((x, z)); k.lathe('concrete', u, v, [(r * 0.45, y - 0.05), (r * 0.5, y + 0.05), (r * 0.9, y + 0.34), (r, y + 0.5), (r * 0.94, y + 0.52), (r * 0.88, y + 0.44), (0, y + 0.42)], col, 14, False); leafy(f, (u, v, y + 0.55), (r * 0.8, r * 0.8, 0.24), 90, cols, 0.18, seed, hollow=0.35); clump(k, (u, v, y + 0.46), (r * 0.76, r * 0.76, 0.22), cols, seed, 8, 4); S.post(x, z, r * 0.92, y + TALL)


def bollard(S, k, x, z, y, r=0.16, h=0.72, col=0xc99a8a, part='stone', n=8):
    u, v = S.uv((x, z)); k.lathe(part, u, v, [(r, y - 0.05), (r, y + h - 0.05), (r * 0.82, y + h)], col, n); S.post(x, z, r, y + TALL)


def ironpost(S, k, x, z, y, col=0x33343b):
    u, v = S.uv((x, z)); k.lathe('paint', u, v, [(0.085, y - 0.02), (0.085, y + 0.12), (0.055, y + 0.2), (0.05, y + 0.72), (0.075, y + 0.76), (0.05, y + 0.82), (0.07, y + 0.9), (0.0, y + 0.97)], col, 6, False); S.post(x, z, 0.08, y + TALL)


def flagpole(S, k, f, x, z, y, h, bands, way=(1.0, 0.2), upright=False, seed=0, w=2.1, d=1.1):
    """A white pole with its flag out in a light wind; bands from the top down (upright: a figure (part of the cloth 0..1, down 0..1) -> colour)."""
    u, v = S.uv((x, z)); k.lathe('paint', u, v, [(0.085, y - 0.1), (0.05, y + h), (0.07, y + h + 0.02), (0.05, y + h + 0.1), (0.0, y + h + 0.13)], 0xf5f3ef, 7, False); l = math.hypot(*way); e = (way[0] / l, way[1] / l); n = 6; T = sum(q[0] for q in bands); N = (-e[1], e[0], 0.25)
    P = lambda t, q: (u + e[0] * w * t * 0.93 - e[1] * 0.16 * math.sin(6.0 * t + seed) * t, v + e[1] * w * t * 0.93 + e[0] * 0.16 * math.sin(6.0 * t + seed) * t, y + h - 0.12 - d * q - 0.42 * t * t); a = 0.0
    for hh, c in bands:
        b = a + hh / T
        for i in range(n): k.face('sheet', [P(i / n, a), P((i + 1) / n, a), P((i + 1) / n, b), P(i / n, b)], c, N)
        a = b
    S.post(x, z, 0.09, y + TALL); return P
