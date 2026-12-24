"""Haltiala, the city's own farm by the Vantaa river, on a Wednesday (24 Dec 2026). In the real world motorcycle people have come to the farm's cafe on Wednesday evenings for
years: over five hundred on a good summer's night, their machines in rows that fill the car park. Built in the great gravel yard between the red byres: rows of
motorcycles nose out, a gate of birch logs that says what day it is, a motorcycle made of straw bales on a hay wagon behind the farm's old tractor, the milk platform where the
helmets were left among the cans, a wall of wrapped bales in the pastels they are sold in, a grill between straw seats, and a red kiosk at the barn's wall. The bikes are none in particular.
    <Blender python> tools/hel/blender/cars_haltiala.py"""
import math

from carbikes import bike
from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, RED, STEEL, WARM, WHITE, WOOD, dim, hold, mixed

L = Life('cars_haltiala', (766.0, -1868.0)); STRAW, BIRCH, OCHRE, CHROME = 0xf3d486, 0xf6f1e4, 0xa8483c, 0xd3d6da; gy = lambda x, z: M.ground(x, z)


def birch(x, z, h, r=0.09, lo=0.0, solid=True):
    """A birch trunk set in the ground, white with its dark marks."""
    T = L.T(x, z, (x * 37 + z * 11) % 360); y = gy(x, z); hold(0.4); T.lathe('paint', 0, 0, [(r, y - 0.3), (r * 0.72, y + h)], BIRCH, 7)
    F = T.small(); n = max(5, int(h * 1.9))
    for i in range(n): a, q = i * 2.4, y + 0.2 + (h - 0.5) * i / n; e = r * (1.0 - 0.22 * i / n) * 1.0; c, s = math.cos(a), math.sin(a); F.face('paint', [(c * e - s * b, s * e + c * b, q + d) for b, d in ((r * 0.75, 0.03), (0.0, -0.035), (-r * 0.75, 0.0), (-r * 0.4, 0.06), (r * 0.3, 0.08))], 0x3a363b, (c, s, 0))
    hold(1.0)
    if solid: L.post(T, 0, 0, r + 0.05, 3)


def log(F, a, b, r=0.07):
    """A birch log from a to b."""
    hold(0.4); F.tube('paint', [a, b], r, BIRCH, 6); n = max(3, int(math.dist(a, b) * 0.9))
    for i in range(n):
        t = (i + 0.5) / n; p = [a[k] + (b[k] - a[k]) * t for k in range(3)]; d = [(b[k] - a[k]) / math.dist(a, b) * (0.07 + 0.05 * (i % 2)) for k in range(3)]; F.face('paint', [(p[0] - d[0], p[1] + r * 1.02, p[2] - d[2] - 0.03), (p[0] + d[0], p[1] + r * 1.02, p[2] + d[2] - 0.03), (p[0] + d[0], p[1] + r * 1.02, p[2] + d[2] + 0.03), (p[0] - d[0], p[1] + r * 1.02, p[2] - d[2] + 0.03)], 0x3a363b, (0, 1, 0))
    hold(1.0)


def bale(F, a, b, w=0.48, h=0.42, seed=0):
    """A square bale lying from a to b (the middles of its ends), its two strings."""
    hold(0.4); c = dim(STRAW, 0.9 + 0.14 * ((seed * 7) % 5) / 4); F.bar('plaster', a, b, w, h, c)
    for t in (0.28, 0.72): p, q = ([a[k] + (b[k] - a[k]) * (t + e) for k in range(3)] for e in (-0.014, 0.014)); F.bar('paint', p, q, w + 0.012, h + 0.012, 0xc76f86, skip='az')
    hold(1.0)


def round_(F, u, v, y, r=0.62, w=1.2, col=STRAW, wrapped=False, n=12):
    """A round bale standing on its side, its axle along v: straw with its spiral, or in its wrap."""
    q = lambda e, i, o: (u + e * math.cos(2 * math.pi * i / n), v + o, y + e * math.sin(2 * math.pi * i / n)); prof = [(r * 0.88, -w / 2), (r, -w / 2 + 0.09), (r, w / 2 - 0.09), (r * 0.88, w / 2)] if wrapped else [(r, -w / 2), (r, w / 2)]; hold(0.6 if wrapped else 0.4)
    for (e0, o0), (e1, o1) in zip(prof, prof[1:]):
        for i in range(n): m = 2 * math.pi * (i + 0.5) / n; F.face('paint' if wrapped else 'plaster', [q(e0, i, o0), q(e0, i + 1, o0), q(e1, i + 1, o1), q(e1, i, o1)], dim(col, 0.95 + 0.07 * (i % 2)), (math.cos(m), (o0 + o1) * 1.4 if e0 != e1 else 0, math.sin(m)))
    for s in (-1, 1):
        if wrapped: F.face('paint', [q(r * 0.88, i, s * w / 2) for i in range(n)], col, (0, s, 0)); continue
        for k, (e0, e1) in enumerate(((1, 0.72), (0.72, 0.42), (0.42, 0.0))):
            for i in range(n): F.face('plaster', [q(r * e0, i, s * w / 2), q(r * e0, i + 1, s * w / 2), *([q(r * e1, i + 1, s * w / 2)] if e1 else []), q(r * e1, i, s * w / 2)], dim(col, (1.0, 0.8, 1.04)[k] + 0.05 * ((i + k) % 3 - 1)), (0, s, 0))
    hold(1.0)


def can(F, u, v, y, c=0xb9c0c6, h=0.62):
    hold(0.6); F.lathe('metal', u, v, [(0.15, y), (0.16, y + 0.06), (0.16, y + h * 0.62), (0.09, y + h * 0.78), (0.095, y + h * 0.9), (0.115, y + h * 0.92), (0.115, y + h)], c, 9)
    for s in (-1, 1): F.bar('metal', (u + s * 0.1, v, y + h * 0.84), (u + s * 0.17, v, y + h * 0.66), 0.025, 0.04, dim(c, 0.8), skip='az')
    hold(1.0)


def helmet(F, u, v, y, c, a=0.0):
    """A helmet set down, looking along a."""
    hold(0.35); R = [(0.115, y), (0.14, y + 0.07), (0.125, y + 0.17), (0.07, y + 0.225), (0.0, y + 0.24)]; n = 8
    for (r0, y0), (r1, y1) in zip(R, R[1:]):
        for i in range(n):
            t0, t1 = a + 2 * math.pi * (i - 0.5) / n, a + 2 * math.pi * (i + 0.5) / n; m = (t0 + t1) / 2; g = i in (0, 1, n - 1) and y0 == R[1][1]; q = lambda r, t, h: (u + r * math.cos(t), v + r * math.sin(t), h); F.face('paint', [q(r0, t0, y0), q(r0, t1, y0), *([q(r1, t1, y1)] if r1 else []), q(r1, t0, y1)], 0x2c2f3a if g else c, (math.cos(m), math.sin(m), (r0 - r1) * 6 + 0.05))
    hold(1.0)


# ---- the rows: noses out on both sides of the walk, a gap where somebody has gone home
KIND = ('cruiser', 'naked', 'tour', 'cruiser', 'sport', 'naked', 'cruiser', 'tour', 'sport', 'naked'); PAINT = (0x2c2d35, 0x8f3f46, 0x2f5f86, 0xd9a24a, 0x3f7f78, 0xe8e2d4, 0x7f6fae, 0xb9554a, 0x5b8f9a, 0xcf7f92, 0x33343b, 0x9ab0a2)
def row(a, b, n, deg, seed, gaps=()):
    """n machines from a to b, their noses at deg (0 east, 90 south, 180 west, 270 north)."""
    for i in range(n):
        if i in gaps: continue
        t = i / (n - 1); r = (seed * 31 + i * 17) % 23; j = (r % 5 - 2) * 0.05; bike(L, a[0] + (b[0] - a[0]) * t + j, a[1] + (b[1] - a[1]) * t + j, deg + 7 + (r % 7 - 3) * 1.6, PAINT[(i * 5 + seed) % 12], KIND[(i * 3 + seed) % 10], lite=True)
    run, lo = [], None                                                         # (one low solid a stretch between the gaps)
    for i in range(n + 1):
        if i < n and i not in gaps: lo = i if lo is None else lo
        elif lo is not None: run.append((lo, i - 1)); lo = None
    T = L.T(*a, 0)
    for p, q in run: P = [(a[0] + (b[0] - a[0]) * k / (n - 1), a[1] + (b[1] - a[1]) * k / (n - 1)) for k in (p, q)]; e, w = (0.95, 0.4) if deg % 180 == 0 else (0.4, 0.95); L.solid(T, min(P[0][0], P[1][0]) - a[0] - e, max(P[0][0], P[1][0]) - a[0] + e, min(P[0][1], P[1][1]) - a[1] - w, max(P[0][1], P[1][1]) - a[1] + w, gy(*a) + 1.05)
row((757.2, -1885.0), (757.2, -1869.6), 14, 180, 1, (8,)); row((764.7, -1885.0), (764.7, -1869.6), 14, 0, 4, (3,)); row((762.1, -1883.8), (762.1, -1870.4), 12, 180, 6, (5,)); row((772.2, -1884.0), (772.2, -1869.6), 13, 180, 7, (9, 10)); row((768.6, -1845.4), (782.4, -1844.4), 12, 90, 9, (5,))

# ---- the gate over the way in: two birches a side, a log across, the day in tube
GX, GZ = 751.2, -1843.4; T = L.T(GX, GZ, 0); F = T.small(); y = gy(GX, GZ)
for s in (-1, 1): birch(GX + s * 5.3, GZ, 5.9, 0.13); birch(GX + s * 6.2, GZ + 0.05, 3.1, 0.1); log(F, (s * 5.3, 0, y + 2.7), (s * 6.2, 0.05, y + 2.7)); log(F, (s * 5.3, 0, y + 1.0), (s * 6.2, 0.05, y + 1.0))
log(T, (-5.9, 0.0, y + 4.75), (5.9, 0.0, y + 4.75), 0.11); log(F, (-5.5, 0.0, y + 5.72), (5.5, 0.0, y + 5.72), 0.075); hold(0.5)
for i in range(3): T.box('wood', -3.7 + (0.12 if i == 1 else 0), 3.7 - (0.1 if i == 2 else 0), -0.05, 0.05, y + 4.86 + i * 0.27, y + 5.11 + i * 0.27, (0xb58f68, 0xa8825f, 0xbb9870)[i], '')
hold(1.0); L.word(T, 0, 0.065, y + 5.06, 'KAHVIA JA BENSAA', 0.4, 0xfff2d8, 'paint', keep=0.2); L.word(T.turn((0, 0), 180), 0, 0.065, y + 5.08, 'VARO LEHMIÄ', 0.4, 0xfff2d8, 'paint', keep=0.2)
for s in (-1, 1): F.bar('metal', (s * 2.6, -0.05, y + 5.6), (s * 2.6, -0.05, y + 6.8), 0.05, 0.05, DARK, skip='az')
F.bar('metal', (-3.1, -0.06, y + 5.9), (3.1, -0.06, y + 5.9), 0.04, 0.04, DARK, skip='az'); hold(0.5); T.box('sheet', -3.05, 3.05, -0.12, -0.08, y + 5.9, y + 6.84, 0x39304a, ''); hold(1.0); L.neon(T, 0, 0.0, y + 6.0, 'KESKIVIIKKO', 0.74, PINK, 'slant', r=0.027, halo=0.08, solid=0x3d2340); L.pool(GX, GZ + 1.6, 4.6, PINK, 0.12, oval=1.7); L.pool(GX, GZ - 1.6, 4.0, WARM, 0.14, oval=1.7)

for u in (-4.5, 4.5): F.bar('metal', (u, 0, y + 4.65), (u, 0, y + 4.3), 0.02, 0.02, DARK, skip='az'); can(F, u, 0, y + 3.72, 0xb9c0c6, 0.58); hold(0.2); [F.box('lamp', u - 0.05, u + 0.05, *sorted((e * 0.155, e * 0.17)), y + 3.85, y + 4.0, 0xffd89a, 'bt', True) for e in (-1, 1)]; hold(1.0); L.halo(T, u, 0.2, y + 3.92, 0.55, 0.5, WARM, 0.3); L.pool(GX + u, GZ, 1.8, WARM, 0.2)

# ---- the milk platform beside it, the evening's helmets among the cans
T = L.T(761.4, -1842.9, 8); F = T.small(); lo, y = L.foot(T, -1.5, 1.5, -0.7, 0.7); top = y + 0.86; hold(0.6)
for u in (-1.35, 0.0, 1.35): [T.box('wood', u - 0.07, u + 0.07, v - 0.07, v + 0.07, lo - 0.2, top - 0.1, 0x8f7a68, 'bt') for v in (-0.6, 0.6)]
for i in range(6): T.box('wood', -1.6 + 0.05 * (i % 2), 1.62 - 0.04 * (i % 3), -0.78 + i * 0.26, -0.78 + i * 0.26 + 0.24, top - 0.06, top, dim(0xb09a84, 0.9 + 0.05 * (i % 4)), 'b' if i in (0, 5) else 'b')
F.bar('wood', (-1.35, 0.6, lo + 0.05), (0.0, 0.6, top - 0.1), 0.03, 0.09, 0x9a836e, skip='az'); F.box('wood', 0.5, 1.2, 0.85, 1.15, lo - 0.1, y + 0.4, 0xa08a74, 'b'); hold(1.0)
for u, v, c in ((-1.3, -0.35, 0xb9c0c6), (-0.92, -0.4, 0xa9b1b8), (-1.12, 0.02, 0xb9c0c6), (1.28, -0.42, 0xc9b7a6), (0.92, -0.3, 0xb0b8bf)): can(F, u, v, top, c)
for u, v, c, a in ((-0.55, 0.35, 0xd9584f, 1.4), (-0.1, 0.42, 0xf1e6cf, 1.8), (0.32, 0.3, 0x5b8fae, 1.2), (0.78, 0.42, 0x2f3038, 1.9), (0.1, -0.35, 0xe0a83a, 1.5)): helmet(F, u, v, top, c, a)
L.solid(T, -1.6, 1.6, -0.8, 0.85, top + 0.6)

# ---- the old tractor and, on the hay wagon behind it, the farm's own motorcycle
def tractor(x, z, deg, col=0x7fb0c0, rim=0xe08f52):
    """A small old farm tractor, its nose along +u of the frame, its back axle at 0."""
    T = L.T(x, z, deg); F = T.small(); lo, y = L.foot(T, -0.7, 2.3, -0.8, 0.8); hold(0.5); P = lambda u, v, q: (u, v, y + q)
    for s in (-1, 1): L.wheel(T, 0.0, s * 0.68, y + 0.68, 0.68, 0.34, rim, 6, 0.3); L.wheel(F, 1.95, s * 0.56, y + 0.34, 0.34, 0.17, rim, 5)
    for s in (-1, 1):
        for i in range(14): t = 2 * math.pi * i / 14; c, d = math.cos(t), math.sin(t); F.bar('paint', (0.665 * c, s * 0.68 - 0.17, y + 0.68 + 0.665 * d), (0.665 * math.cos(t + 0.22), s * 0.68 + 0.17, y + 0.68 + 0.665 * math.sin(t + 0.22)), 0.06, 0.07, 0x3b3c42, skip='az')
    T.box('metal', -0.35, 0.75, -0.24, 0.24, y + 0.5, y + 0.92, 0x5f6670, ''); T.box('metal', 0.75, 2.1, -0.17, 0.17, y + 0.5, y + 0.86, 0x575d66, ''); F.bar('metal', P(1.95, -0.5, 0.42), P(1.95, 0.5, 0.42), 0.09, 0.09, 0x575d66, skip='az')
    ring = lambda u, k, h: [P(u, v * k, 0.86 + q * h) for v, q in ((-0.29, 0), (-0.29, 0.3), (-0.2, 0.44), (0.2, 0.44), (0.29, 0.3), (0.29, 0))]; R = [ring(0.62, 1.0, 1.08), ring(1.75, 0.94, 1.0), ring(2.16, 0.86, 0.9)]; hold(0.35)
    for a, b in zip(R, R[1:]): [T.face('paint', [a[i], a[i + 1], b[i + 1], b[i]], col, ((0, -1, 0.1), (0, -0.7, 0.7), (0, 0, 1), (0, 0.7, 0.7), (0, 1, 0.1))[i]) for i in range(5)]
    T.face('paint', R[0], dim(col, 0.8), (-1, 0, 0)); T.face('paint', R[2], CREAM, (1, 0, 0)); [F.box('metal', 2.16, 2.18, -0.2 + i * 0.08, -0.17 + i * 0.08, y + 0.9, y + 1.2, 0x4a4b52, 'b') for i in range(6)]
    for s in (-1, 1):
        c = (2.2, s * 0.36, y + 1.02); F.face('lamp', [(c[0], c[1] + 0.09 * math.cos(math.pi * i / 4), c[2] + 0.09 * math.sin(math.pi * i / 4)) for i in range(8)], 0xfff0c8, (1, 0, 0), True); F.box('metal', 2.05, 2.19, s * 0.36 - 0.07, s * 0.36 + 0.07, y + 0.95, y + 1.09, STEEL, 'e'); L.halo(T.turn((2.24, s * 0.36), -90), 0, 0.02, y + 1.02, 0.3, 0.3, WARM, 0.5)
        A = [(0.8 * math.cos(t), 0.68 + 0.8 * math.sin(t)) for t in (0.5, 0.95, 1.45, 1.95, 2.45)]
        for a, b in zip(A, A[1:]): T.face('paint', [P(a[0], s * 0.5, a[1]), P(a[0], s * 0.86, a[1]), P(b[0], s * 0.86, b[1]), P(b[0], s * 0.5, b[1])], col, ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2 - 0.68))
        T.face('paint', [P(a, s * 0.5, b) for a, b in A], col, (0, s, 0)); F.box('metal', 0.1, 0.75, *sorted((s * 0.26, s * 0.55)), y + 0.52, y + 0.56, 0x575d66, '')
    F.lathe('metal', 1.45, 0.12, [(0.035, y + 1.28), (0.035, y + 1.55), (0.06, y + 1.6), (0.06, y + 1.9), (0.03, y + 1.95), (0.03, y + 2.15)], 0x6b5a52, 7); F.bar('metal', P(0.62, 0, 1.2), P(0.36, 0, 1.46), 0.04, 0.04, DARK, skip='az')
    c = (0.34, 1.48); q = lambda r, i: P(c[0] + r * math.sin(2 * math.pi * i / 10) * 0.64, r * math.cos(2 * math.pi * i / 10), c[1] + r * math.sin(2 * math.pi * i / 10) * 0.7)
    for s in (-1, 1): [F.face('paint', [q(0.2, i), q(0.2, i + 1), q(0.165, i + 1), q(0.165, i)], 0x2f3038, (-0.7 * s, 0, 0.64 * s)) for i in range(10)]
    F.bar('metal', P(-0.2, 0, 0.9), P(-0.32, 0, 1.18), 0.05, 0.05, 0x575d66, skip='az'); F.bar('paint', P(-0.5, 0, 1.19), P(-0.12, 0, 1.17), 0.42, 0.05, 0xc7553f); F.bar('paint', P(-0.5, 0, 1.18), P(-0.58, 0, 1.4), 0.4, 0.04, 0xc7553f); hold(1.0)
    L.solid(T, -0.75, 2.25, -0.85, 0.85, y + 1.6); return y

y = tractor(757.9, -1863.0, 184); T = L.T(763.6, -1863.4, 180); F = T.small(); lo, y = L.foot(T, -3.2, 3.2, -1.1, 1.1); D = y + 1.0; hold(0.6)
T.box('wood', -3.2, 3.2, -0.45, -0.33, D - 0.24, D - 0.08, 0x8a705a, 't'); T.box('wood', -3.2, 3.2, 0.33, 0.45, D - 0.24, D - 0.08, 0x8a705a, 't'); F.bar('metal', (3.2, 0, D - 0.2), (5.35, 0.1, y + 0.55), 0.09, 0.09, 0x6b5f5a, skip='az')
for i in range(8): T.box('wood', -3.25, 3.25, -1.15 + i * 0.2875, -1.15 + i * 0.2875 + 0.27, D - 0.08, D, dim(0xb09070, 0.88 + 0.06 * ((i * 3) % 4)), 'b' if 0 < i < 7 else 'b')
for e in (-2.1, 2.1): F.bar('metal', (e, -0.8, y + 0.42), (e, 0.8, y + 0.42), 0.09, 0.09, 0x575d66, skip='az'); [L.wheel(F, e, s * 0.86, y + 0.42, 0.42, 0.22, 0xe08f52, 5, 0.4 * s) for s in (-1, 1)]; T.box('wood', e - 0.09, e + 0.09, -0.5, 0.5, y + 0.45, D - 0.22, 0x7a6350, 'bt')
for e in (-3.18, 3.18): [F.bar('wood', (e, v, D), (e * 1.05, v, D + 1.15), 0.07, 0.07, 0x9a7d62, skip='a') for v in (-1.0, 0.0, 1.0)]; [F.bar('wood', (e * (1 + 0.04 * h), -1.08, D + h), (e * (1 + 0.04 * h), 1.08, D + h), 0.04, 0.1, 0xa5876a, skip='az') for h in (0.55, 1.08)]
hold(1.0); R0 = 0.72; fw, bw = 1.95, -1.65                                   # (the straw machine: two round bales, a frame of bales, a fork of birch)
round_(T, fw, 0, D + R0, R0, 0.6, STRAW); round_(T, bw, 0, D + R0, R0, 0.8, dim(STRAW, 0.96))
for s in (-1, 1): bale(F, (-0.75, s * 0.25, D + 0.22), (0.85, s * 0.25, D + 0.22), 0.48, 0.42, 1 + s)
bale(T, (-0.5, 0.0, D + 0.65), (0.75, 0.0, D + 0.72), 0.6, 0.44, 3); bale(T, (-0.15, 0.0, D + 1.12), (1.12, 0.0, D + 1.36), 0.62, 0.46, 4); bale(T, (-2.2, 0.0, D + 1.72), (-1.1, 0.0, D + 1.55), 0.56, 0.3, 0); bale(T, (-1.15, 0.0, D + 1.36), (-0.1, 0.0, D + 1.22), 0.6, 0.34, 2)
hold(0.4); F.bar('paint', (-1.12, 0, D + 1.57), (-0.12, 0, D + 1.42), 0.5, 0.08, 0x4a3440); hold(1.0)
for s in (-1, 1): log(F, (fw + 0.12, s * 0.42, D + R0 - 0.1), (1.22, s * 0.3, D + 2.1), 0.055); log(F, (bw, s * 0.5, D + R0), (0.2, s * 0.42, D + 0.45), 0.05)
F.tube('paint', [(1.18, -1.02, D + 2.38), (1.3, -0.45, D + 2.12), (1.3, 0.45, D + 2.12), (1.18, 1.02, D + 2.38)], 0.055, BIRCH, 6); [F.tube('paint', [(1.18, s * 1.02, D + 2.38), (1.12, s * 1.24, D + 2.44)], 0.065, 0xc76f86, 6) for s in (-1, 1)]
# (its lamp a milk churn, its pipes two more)
def lying(F, a, d, prof, col, n=9, part='metal'):
    """A turned shape lying along d from a: prof [(radius, how far along)...]."""
    l = math.hypot(d[0], d[2]); e = (d[0] / l, d[2] / l); q = lambda r, t, i: (a[0] + e[0] * t - e[1] * r * math.sin(2 * math.pi * i / n), a[1] + r * math.cos(2 * math.pi * i / n), a[2] + e[1] * t + e[0] * r * math.sin(2 * math.pi * i / n))
    for (r0, t0), (r1, t1) in zip(prof, prof[1:]):
        for i in range(n): m = 2 * math.pi * (i + 0.5) / n; F.face(part, [q(r0, t0, i), q(r0, t0, i + 1), q(r1, t1, i + 1), q(r1, t1, i)], col, (-e[1] * math.sin(m), math.cos(m), e[0] * math.sin(m)))
    return [q(prof[-1][0] * 0.94, prof[-1][1] + 0.01, i) for i in range(n)]
hold(0.6); P = lying(F, (1.2, 0, D + 1.78), (1, 0, 0.02), [(0.02, 0.0), (0.12, 0.04), (0.13, 0.16), (0.24, 0.3), (0.25, 0.62)], 0xb9c0c6); hold(0.2); F.face('lamp', P, 0xfff0c0, (1, 0, 0), True); L.halo(T.turn((1.86, 0), -90), 0, 0.05, D + 1.78, 0.7, 0.7, WARM, 0.3); hold(0.6)
for s in (-1, 1): P = lying(F, (-0.35, s * 0.62, D + 0.52), (-1, 0, 0.1), [(0.05, -0.6), (0.06, 0.1), (0.13, 0.3), (0.14, 0.95), (0.08, 1.12), (0.1, 1.2)], 0xb0b8bf); F.face('paint', P, 0x3a363b, (-1, 0, 0.1))
hold(0.2); F.box('lamp', -2.24, -2.2, -0.12, 0.12, D + 1.66, D + 1.78, 0xff6a5a, 'e', True); hold(1.0); L.halo(T.turn((-2.24, 0), 90), 0, 0.05, D + 1.72, 0.45, 0.35, RED, 0.5)
L.tube(T, [(-3.2, -1.17, D - 0.04), (3.2, -1.17, D - 0.04)], AMBER, 0.02); L.tube(T, [(-3.2, 1.17, D - 0.04), (3.2, 1.17, D - 0.04)], AMBER, 0.02); L.pool(763.6, -1861.6, 3.4, AMBER, 0.2, oval=1.6); L.solid(T, -3.3, 3.3, -1.15, 1.15, D + 2.0)

# ---- the mast in the rows' middle: a wheel of light on a birch, flags out to four more
MX, MZ = 768.4, -1877.0; birch(MX, MZ, 9.6, 0.15); T = L.T(MX, MZ, 12); y = gy(MX, MZ) + 10.55; F = T.small(); ring = lambda r, n=18: [(r * math.cos(2 * math.pi * i / n), 0, y + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
F.bar('metal', (0, 0, y - 1.05), (0, 0, y), 0.06, 0.06, DARK, skip='az'); L.tube(T, ring(1.02), CYAN, 0.045); L.tube(T, ring(0.8), PINK, 0.03); [L.tube(T, [(0.12 * math.cos(a), 0, y + 0.12 * math.sin(a)), (0.78 * math.cos(a + 0.25), 0, y + 0.78 * math.sin(a + 0.25))], 0xfff0d0, 0.018) for a in [math.pi * k / 5 for k in range(10)]]; L.tube(T, ring(0.12, 6), 0xfff0d0, 0.03); L.halo(T, 0, 0.04, y, 1.7, 1.7, CYAN, 0.12, 14); L.halo(T.turn((0, 0), 180), 0, 0.04, y, 1.7, 1.7, CYAN, 0.12, 14)
E = [(753.9, -1886.4), (753.9, -1867.4), (779.6, -1867.2), (779.4, -1885.6)]
for x, z in E: birch(x, z, 4.3, 0.08)
for a, b in ((0, 2), (1, 3)): L.bunting([(*E[a], 4.15), (MX, MZ, 8.9), (*E[b], 4.15)], sag=0.7, posts=False, step=0.62)
L.lights([(GX + 5.3, GZ, 5.6), (*E[1], 4.1), (*E[2], 4.1), (786.6, -1861.0, 4.0), (795.0, -1861.0, 4.0), (806.0, -1860.6, 4.0)], posts=False, glow=0, sag=0.7, step=0.8); [birch(x, z, 4.2, 0.08) for x, z in ((786.6, -1861.0), (795.0, -1861.0), (806.0, -1860.6))]
for x, z in ((760.9, -1868.6), (775.6, -1866.4), (799.5, -1862.4)): L.pool(x, z, 4.2, WARM, 0.16, oval=1.4)

# ---- the kiosk at the barn's wall, tables along it, churns at its foot
K = L.kiosk(792.2, -1865.75, 5.5, 'NAVETTA', OCHRE, 0xf0e8da, neon=AMBER, sausage=False, menu=('BURGERI', 'MUNKKI', 'KAHVI'))
T = L.T(792.2, -1865.75, 5.5); y = L.foot(T, -2.7, 2.7, -1.3, 1.3)[1] + 2.99; hold(0.5); T.lathe('metal', 2.05, -0.35, [(0.42, y), (0.45, y + 0.12), (0.45, y + 0.95), (0.25, y + 1.22), (0.26, y + 1.42), (0.33, y + 1.45), (0.33, y + 1.62), (0.0, y + 1.66)], 0xc3c9ce, 11); hold(1.0)
for i, (x, z, d) in enumerate(((798.3, -1862.7, 8), (802.2, -1862.0, -6), (785.6, -1864.0, 20))): L.picnic(x, z, d)
F = L.T(788.6, -1864.6, 0).small(); [can(F, u, v, gy(788.6, -1864.6), c) for u, v, c in ((0, 0, 0xb9c0c6), (0.37, 0.1, 0xa9b1b8), (0.16, 0.36, 0xc9b7a6))]; L.aframe(788.2, -1861.7, 12, [('ILLAN', 0.12, 0xf0c6cf), ('KAHVI', 0.13, 0xfff2d2), ('+ MUNKKI', 0.09, 0xa9e0dc)]); L.rubbish(796.4, -1864.5)

# ---- straw seats round the fire, as they were left; the wrapped bales behind it all
L.grill(774.4, -1862.6)
for i, (x, z, d) in enumerate(((772.3, -1863.2, 80), (773.4, -1864.7, 25), (775.7, -1864.4, -35), (776.6, -1862.3, 85), (773.2, -1860.9, -30))): F = L.T(x, z, d).small(); y = gy(x, z); bale(F, (-0.5, 0, y + 0.21), (0.5, 0, y + 0.21), seed=i); i in (0, 3) and helmet(F, 0.22, 0.02, y + 0.42, (0x7f6fae, 0xe8e2d4)[i == 3], 1.0)
L.boombox(773.4, -1864.75, 25, gy(773.4, -1864.7) + 0.42); L.pool(774.4, -1862.6, 3.0, 0xffa25a, 0.32); F = L.T(777.4, -1866.0, 0).small(); y = gy(777.4, -1866.0)
bale(F, (-0.5, 0, y + 0.21), (0.55, 0.05, y + 0.21), seed=2); bale(F, (0.65, 0.1, y + 0.21), (1.7, -0.05, y + 0.21), seed=3); bale(F, (0.1, 0.03, y + 0.63), (1.15, 0.0, y + 0.63), seed=5)
T = L.T(765.0, -1888.25, 3.5); y = gy(765.0, -1888.0); W = (0xf2b8c6, 0xeef0ea, 0xa9dcc6, 0xf2b8c6, 0xeef0ea, 0xc3b5e0, 0xa9dcc6)
for k in range(3):
    for i in range(7 - k * 2 + (1 if k == 2 else 0)): round_(T, -3.95 + k * 0.66 + i * 1.31 + (1.31 if k == 2 else 0), 0.03 * (i % 2), y + 0.61 + k * 1.13, 0.64, 1.18, W[(i * 2 + k * 3) % 7], True)
L.solid(T, -4.6, 4.6, -0.65, 0.65, y + 3); round_(L.T(780.8, -1871.6, 65), 0, 0, gy(780.8, -1871.6) + 0.64, 0.66, 1.2, STRAW); round_(L.T(780.4, -1873.6, 84), 0, 0, gy(780.4, -1873.6) + 0.64, 0.66, 1.2, dim(STRAW, 0.95)); L.solid(L.T(780.6, -1872.6, 0), -0.9, 0.9, -1.6, 1.6, 15.4)

# ---- those who came by car: along the byre and in the car park; rings in the gravel
L.car(728.9, -1879.0, 92, 'hiace #c2ab7e'); L.car(728.6, -1875.8, 88, 'kupla #86b596'); L.car(728.4, -1869.4, 91, 'volvo240 #e6e4dc'); L.car(728.3, -1866.2, 87, 'amazon #650f13'); L.car(727.6, -1859.6, 93, 'saab96 #d9a441')
L.car(734.3, -1933.0, 268, 'w123 #d8c59c'); L.car(734.2, -1926.8, 272, 'lada #c9b48a'); L.car(719.8, -1921.0, 91, 'saab96 #2f4a66')
L.donut(737.5, -1865.5, 4.4, 1.7, 0.4, dark=0.3); L.burn((747.5, -1849), (746.0, -1876), 0.6, dark=0.28)
L.done()
