"""The Central Market's open market (tools/riga/blender/tirguskit.py): a comb of folded roofs, straw yellow above and dark below, over rows of kiosks; between its teeth
the long tables under low gabled roofs; and along the four halls' market ends the fruit stalls under their umbrellas, with a lane between the two that a car can drive.

    /tmp/bv/bin/python tools/riga/blender/tirgus4.py

Its frame: u along the lane (to the east), v away from the halls. The roofs' outline and folds are off the city's 3D model (a tooth every 26.5 m, 9.1 m wide).
"""
import math
import random

from riga import Kit, Site, dim
from tirguskit import AWN, CRATE, FRUIT, bunch, finish, heap, umbrella
from warekit import hide

S = Site('tirgus4', (1050.0, 915.0), 5.0); K = {n: Kit(S.y0) for n in ('w', 'wfine', 'e', 'efine')}
O, DEG = (1030.0, 930.0), -34.0; W_, E_ = (S.turn(K[n], O, DEG, K[n + 'fine']) for n in ('w', 'e')); of = lambda u: W_ if u < 33 else E_
P = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(W_.P(u, v))
STRAW, UNDER, OCHRE, BOARD, BLUE, BROWN, INK = 0xf3d583, 0xc4c0bc, 0xd9b46a, 0xc9c3b8, 0x6f9fc6, 0xa98d80, 0x59656a
G = 5.5; R = random.Random(4)
ring = lambda u0, u1, v0, v1: [P(*p) for p in ((u0, v0), (u0, v1), (u1, v1), (u1, v0), (u0, v0))]


def between(F, x):
    for (a, p), (b, q) in zip(F, F[1:]):
        if a <= x <= b: return p + (q - p) * (x - a) / (b - a)
    return F[0][1] if x < F[0][0] else F[-1][1]


def shop(q, L, y0, top, seed, out=0.0, end=False):
    """A row of kiosks' front in a frame of its own (q: x along it, -v out): boards, a wide window in a blue frame each 3 m, some of them open with their goods out."""
    r = random.Random(seed); n = max(1, round(L / 3.05)); w = L / n; f = q.small(); g = lambda part, pts, c, **o: q.face(part, [(x, 0, y) for x, y in pts], c, (0, -1, 0), **o)
    for i in range(n):
        a, b = w * i, w * (i + 1); c = dim(BOARD, r.uniform(0.95, 1.05)); s0, s1 = a + 0.2, b - 0.2; kind = r.random()
        g('boards', [(a, y0 - 0.6), (b, y0 - 0.6), (b, y0 + 0.85), (a, y0 + 0.85)], c); g('boards', [(a, y0 + 2.45), (b, y0 + 2.45), (b, top(b)), (a, top(a))], dim(c, 0.95))
        for p, e in ((a, s0), (s1, b)): g('boards', [(p, y0 + 0.85), (e, y0 + 0.85), (e, y0 + 2.45), (p, y0 + 2.45)], c)
        if kind < 0.42: g('lamp', [(s0, y0 + 0.85), (s1, y0 + 0.85), (s1, y0 + 2.45), (s0, y0 + 2.45)], r.choice((0xffe3b4, 0xffd9a8, 0xfbe9cc)), lit=True)
        elif kind < 0.8: g('glass', [(s0, y0 + 0.85), (s1, y0 + 0.85), (s1, y0 + 2.45), (s0, y0 + 2.45)], 0x70899a)
        else: g('panels', [(s0, y0 + 0.85), (s1, y0 + 0.85), (s1, y0 + 2.45), (s0, y0 + 2.45)], dim(r.choice(AWN), 0.95))
        for y in (y0 + 0.82, y0 + 2.42): q.box('paint', s0 - 0.07, s1 + 0.07, -0.07, 0, y, y + 0.09, BLUE, 's')
        for x in (s0, s1): q.box('paint', x - 0.05, x + 0.05, -0.07, 0, y0 + 0.9, y0 + 2.45, BLUE, 'bts')
        if kind < 0.8:
            for k in (1, 2): x = s0 + (s1 - s0) * k / 3; f.box('paint', x - 0.03, x + 0.03, -0.05, 0, y0 + 0.9, y0 + 2.42, BLUE, 'bts')
        if kind < 0.42:                                                                # (what lies in the window, in front of its light)
            for k in range(4): x = s0 + (s1 - s0) * (k + 0.5) / 4; h = r.uniform(0.25, 0.6); f.box('plaster', x - 0.24, x + 0.24, -0.03, 0, y0 + 0.92, y0 + 0.92 + h, r.choice(FRUIT + AWN), 'bs')


def folded(t, u0, u1, F, seed=0, along=True):
    """A roof folded across its length: F its folds [(v, y)...]; top, underside, the straw-yellow edges, posts."""
    for (a, p), (b, q) in zip(F, F[1:]):
        c = dim(STRAW, 1.04 if q < p else 0.93)
        for i in range(3): x0, x1 = u0 + (u1 - u0) * i / 3, u0 + (u1 - u0) * (i + 1) / 3; t.face('paint', [(x0, a, p), (x1, a, p), (x1, b, q), (x0, b, q)], dim(c, 0.985 + 0.015 * i), (0, (p - q), b - a))
        t.face('panels', [(u0, a, p - 0.34), (u1, a, p - 0.34), (u1, b, q - 0.34), (u0, b, q - 0.34)], UNDER, (0, 0, -1))
        for u, g in ((u0, -1), (u1, 1)): t.face('paint', [(u, a, p), (u, b, q), (u, b, q - 0.36), (u, a, p - 0.36)], dim(STRAW, 1.06), (g, 0, 0))
    for (v, y), g in ((F[0], -1), (F[-1], 1)): t.face('paint', [(u0, v, y), (u1, v, y), (u1, v, y - 0.36), (u0, v, y - 0.36)], dim(STRAW, 1.08), (0, g, 0))


def tooth(m, F, seed, wide=4.55, core=2.45, south=True):
    t = of(m); v0, v1 = F[0][0], F[-1][0]; folded(t, m - wide, m + wide, F, seed); under = lambda v: between(F, v) - 0.34; a, b = v0 + 1.7, v1 - 1.5; L = b - a
    shop(t.turn((m - core, b), -90), L, G, lambda x: under(b - x), seed); shop(t.turn((m + core, a), 90), L, G, lambda x: under(a + x), seed + 1)
    shop(t.turn((m - core, a), 0), 2 * core, G, lambda x: under(a), seed + 2); shop(t.turn((m + core, b), 180), 2 * core, G, lambda x: under(b), seed + 3)
    n = round((v1 - v0 - 0.8) / 6.3)
    for i in range(n + 1):
        v = v0 + 0.4 + (v1 - v0 - 0.8) * i / n
        for g in (-1, 1): u = m + g * (wide - 0.35); t.box('paint', u - 0.08, u + 0.08, v - 0.08, v + 0.08, 4.9, under(v), OCHRE, 'bt')
    S.wall(*ring(m - core - 0.05, m + core + 0.05, a - 0.05, b + 0.05), top=8.6)
    for g in (-1, 1): S.post(*P(m + g * (wide - 0.35), v0 + 0.4), 0.12, 9.5); S.post(*P(m + g * (wide - 0.35), v1 - 0.4), 0.12, 9.5)
    # a lamp on its end over the lane
    f = t.small(); y = F[0][1]; f.bar('metal', (m + 1.5, v0 + 0.3, y), (m + 1.5, v0 - 0.35, y + 0.75), 0.06, 0.06, 0xb9c2c4, ''); f.box('paint', m + 1.3, m + 1.7, v0 - 0.95, v0 - 0.3, y + 0.72, y + 0.86, 0xc6ced0, ''); f.box('lamp', m + 1.36, m + 1.64, v0 - 0.9, v0 - 0.4, y + 0.69, y + 0.72, 0xffe6bc, 'tnsew', lit=True)


def spine(u0, u1, v0, v1, ends=(10.4, 8.95, 10.4), seed=0):
    """The roof between two teeth: a low gable whose length sags to its middle."""
    t = of((u0 + u1) / 2); vm, um = (v0 + v1) / 2, (u0 + u1) / 2; H = lambda u: between([(u0, ends[0]), (um, ends[1]), (u1, ends[2])], u)
    for a, b in ((u0, um), (um, u1)):
        for v, g in ((v0, -1), (v1, 1)):
            t.face('paint', [(a, vm, H(a)), (b, vm, H(b)), (b, v, H(b) - 0.5), (a, v, H(a) - 0.5)], dim(STRAW, 1.03 if g > 0 else 0.93), (0, g * 0.1, 1)); t.face('paint', [(a, v, H(a) - 0.5), (b, v, H(b) - 0.5), (b, v, H(b) - 0.88), (a, v, H(a) - 0.88)], dim(STRAW, 1.07), (0, g, 0))
        t.face('panels', [(a, v0, H(a) - 0.86), (b, v0, H(b) - 0.86), (b, v1, H(b) - 0.86), (a, v1, H(a) - 0.86)], UNDER, (0, 0, -1))
    a, b = u0 - 2.05, u1 + 2.05; L = b - a; c = 2.45; un = lambda u: H(min(max(u, u0), u1)) - 0.86
    shop(t.turn((a, vm - c), 0), L, G, lambda x: un(a + x), seed); shop(t.turn((b, vm + c), 180), L, G, lambda x: un(b - x), seed + 1)
    for i in range(4):
        u = u0 + (u1 - u0) * (i + 0.5) / 4
        for v in (v0 + 0.35, v1 - 0.35): t.box('paint', u - 0.08, u + 0.08, v - 0.08, v + 0.08, 4.9, un(u), OCHRE, 'bt')
        S.post(*P(u, v1 - 0.35), 0.12, 8.8)
    S.wall(*ring(a, b, vm - c - 0.05, vm + c + 0.05), top=8.4)


T = {-33.05: [(-19.8, 11.3), (-11.0, 9.95), (-2.2, 11.3), (6.7, 10.0), (15.5, 11.3)], -6.5: [(-19.8, 9.9), (-11.0, 11.25), (-2.2, 10.0), (2.3, 10.4), (6.7, 10.0), (15.6, 11.25), (24.3, 10.0), (28.8, 10.55), (33.3, 9.9)],
     19.8: [(-19.8, 9.9), (-11.0, 11.3), (-2.2, 10.0), (6.7, 11.25), (15.5, 10.0), (19.9, 10.5), (24.3, 9.95), (28.8, 10.5), (33.3, 9.9)], 46.1: [(-19.8, 11.25), (-11.0, 9.95), (-2.2, 11.25), (6.7, 10.0), (11.0, 10.5), (15.5, 10.0), (19.9, 10.5), (24.2, 10.0)],
     72.55: [(-19.8, 9.9), (-11.0, 11.2), (-2.2, 10.0), (2.3, 10.45), (6.7, 9.95), (11.1, 10.5), (15.6, 9.9)], 99.05: [(-19.8, 11.3), (-11.0, 9.9), (-2.2, 11.3), (6.7, 9.95)]}
for i, (m, F) in enumerate(T.items()): tooth(m, F, 10 + 7 * i)
for i, (u0, u1, v0, v1) in enumerate(((-28.5, -11.1, -2.2, 6.7), (-1.95, 15.25, 24.3, 33.3), (24.35, 41.55, 15.4, 24.3), (50.65, 68.0, 6.6, 15.6), (77.1, 94.5, -2.2, 6.7))): spine(u0, u1, v0, v1, seed=70 + 3 * i, ends=(10.35, 9.35 if i == 0 else 8.95, 10.35))
for t, u, s, V in ((W_, -37.6, -1, ((-19.8, 11.3, 11.2), (-11.0, 9.95, 8.9), (-2.2, 11.3, 12.3))), (E_, 103.6, 1, ((-2.2, 11.3, 12.3), (6.7, 9.95, 9.0)))):      # (the two end teeth are wider towards the street)
    e = u + s * 4.2
    for (a, p, p1), (b, q, q1) in zip(V, V[1:]):
        t.face('paint', [(u, a, p), (e, a, p1), (e, b, q1)], dim(STRAW, 1.0 if a < -15 else 0.94), (0, 0, 1)); t.face('paint', [(u, a, p), (e, b, q1), (u, b, q)], dim(STRAW, 1.04 if a < -15 else 0.97), (0, 0, 1))
        t.face('panels', [(u, a, p - 0.36), (e, a, p1 - 0.36), (e, b, q1 - 0.36), (u, b, q - 0.36)], UNDER, (0, 0, -1)); t.face('paint', [(e, a, p1), (e, b, q1), (e, b, q1 - 0.38), (e, a, p1 - 0.38)], dim(STRAW, 1.07), (s, 0, 0))
        t.box('paint', e - 0.08 - s * 0.35, e + 0.08 - s * 0.35, b - 0.4, b - 0.24, 4.9, q1 - 0.36, OCHRE, 'bt'); S.post(*P(e - s * 0.35, b - 0.32), 0.12, 9.0)
    for (v, p, p1), g in ((V[0], -1), (V[-1], 1)): t.face('paint', [(u, v, p), (e, v, p1), (e, v, p1 - 0.38), (u, v, p - 0.38)], dim(STRAW, 1.07), (0, g, 0))


# ---------------------------------------------------------------- the long tables between the teeth
def tables(u0, u1, v0, v1, y, col, seed):
    t = of((u0 + u1) / 2); f = t.small(); r = random.Random(seed); vm = (v0 + v1) / 2; n = max(2, round((u1 - u0) / 2.0)); w = (u1 - u0) / n
    for i in range(n):
        a, b = u0 + w * i, u0 + w * (i + 1); c = dim(r.choice(col), r.uniform(0.95, 1.04))
        for v, g in ((v0, -1), (v1, 1)): t.face('sheet', [(a, v, y), (b, v, y), (b, vm, y + 0.72), (a, vm, y + 0.72)], dim(c, 1.0 if g > 0 else 0.94), (0, g * 0.5, 1))
        f.face('paint', [(a, v0, y - 0.05), (b, v0, y - 0.05), (b, v1, y - 0.05), (a, v1, y - 0.05)], dim(0x9a9a96, 0.96 + 0.05 * (i % 2)), (0, 0, -1))
    for u in (u0, u1): t.face('sheet', [(u, v0, y), (u, v1, y), (u, vm, y + 0.72)], dim(col[0], 0.86), (1 if u == u1 else -1, 0, 0))
    m = round((u1 - u0) / 3.2)
    for i in range(m + 1):
        u = u0 + 0.12 + (u1 - u0 - 0.24) * i / m
        for v in (v0 + 0.5, v1 - 0.5): f.box('paint', u - 0.045, u + 0.045, v - 0.045, v + 0.045, 5.2, y, INK, 'bt')
    d = min(1.15, (v1 - v0) * 0.27); k = round((u1 - u0) / 1.05); cloth = r.choice(AWN)
    for v in (v0 + 0.25 + d / 2, v1 - 0.25 - d / 2):
        t.box('wood', u0 + 0.3, u1 - 0.3, v - d / 2, v + d / 2, G + 0.72, G + 0.8, 0x8faa94, 'b'); t.box('boards', u0 + 0.35, u1 - 0.35, v - d / 2 + 0.08, v + d / 2 - 0.08, 5.1, G + 0.72, 0x9db3a0, 'bt')
        for i in range(k):
            u = u0 + 0.4 + (u1 - u0 - 0.8) * (i + 0.5) / k; q = r.random()
            if q < 0.78: h = r.uniform(0.16, 0.4); f.box('plaster', u - 0.44, u + 0.44, v - d * 0.42, v + d * 0.42, G + 0.8, G + 0.8 + h, r.choice(FRUIT + AWN + (0xf4ede0, 0xf4ede0)), 'b')
    return u0, u1


WHITE, BRN = (0xe9eeee, 0xdce4e6, 0xc3ced2, 0xd3dfe6), (BROWN, 0x9c8276, 0xb39888)
BAYS = [(-27.6, -12.2, [(-20.1, -16.3), (-14.2, -10.3), (-8.7, -4.6)], WHITE), (-1.1, 14.3, [(-20.0, -16.4), (-14.4, -10.5), (-8.6, -4.8), (-0.3, 4.8), (5.8, 10.6), (11.6, 16.3)], WHITE),
        (24.8, 40.8, [(-20.3, -15.7), (-14.7, -10.0), (-9.1, -4.1), (-0.1, 4.8)], WHITE), (51.3, 67.2, [(-20.0, -15.2), (-14.0, -9.2), (-7.9, -3.1)], BRN), (77.9, 93.8, [(-20.0, -15.2), (-13.3, -8.5)], BRN)]
for n, (u0, u1, rows, col) in enumerate(BAYS):
    for i, (a, b) in enumerate(rows): tables(u0, u1, a, b, G + (2.75 if i in (3, 2) and b - a > 4.5 else 2.55), col, n * 11 + i)
    S.wall(*ring(u0 + 0.1, u1 - 0.1, rows[0][0] + 0.3, rows[-1][1] - 0.3), top=8.2)


# ---------------------------------------------------------------- the fruit stalls along the halls' ends, and flowers where the comb is open to the street
def stalls(t, u0, u1, v0, v1, seed, gy=5.35, brollies=True, flowers=4):
    """Stalls against a hall: boards behind, a low brown roof, a sloping counter to the lane (+v), umbrellas over it."""
    f = t.small(); r = random.Random(seed); L = u1 - u0; n = max(1, round(L / 2.5)); w = L / n
    for i in range(n):
        a, b = u0 + w * i, u0 + w * (i + 1); c = dim(BROWN, r.uniform(0.93, 1.06)); cl = r.choice(AWN)
        t.face('sheet', [(a, v0, gy + 2.45), (b, v0, gy + 2.45), (b, v1, gy + 2.15), (a, v1, gy + 2.15)], c, (0, 0.1, 1)); t.face('paint', [(a, v0, gy + 2.4), (b, v0, gy + 2.4), (b, v1, gy + 2.1), (a, v1, gy + 2.1)], 0xcfc0ae, (0, 0, -1))
        t.face('sheet', [(a, v1, gy + 2.15), (b, v1, gy + 2.15), (b, v1 + 0.28, gy + 1.93), (a, v1 + 0.28, gy + 1.93)], cl if i % 2 else 0xfaf4e8, (0, 1, 1))
        t.box('boards', a + 0.03, b - 0.03, v0 + 0.1, v0 + 0.22, 4.9, gy + 2.3, dim(BOARD, r.uniform(0.96, 1.05)), 'bt')
        t.box('boards', a + 0.05, b - 0.05, v1 - 0.55, v1 + 0.35, 4.95, gy + 0.62, r.choice((0x9db3a0, 0xa9bcc4, 0xc9b79a)), 'bt'); T_ = t.turn(((a + b) / 2, v1 - 0.1), 180); m = 3
        for k in range(m):
            for j in range(2):
                x, z = -w / 2 + w * (k + 0.5) / m, -0.28 + 0.52 * j
                if (seed + i) % flowers == 1: bunch(T_.small(), x, z, gy + 0.62 + 0.14 * j, r.choice((0xf0a0b4, 0xf6d26a, 0xffffff, 0xd98acb, 0xf08a6c, 0xb9a0e4)), 0.2, 0.5, i * 6 + k + j)
                else: heap(T_.small(), x, z, w / m * 0.95, 0.5, gy + 0.64 + 0.2 * j, FRUIT[(i * 2 + k // 2 + seed + j) % 9] if r.random() < 0.7 else r.choice(FRUIT), 0.14, seed * 40 + i * 6 + k * 2 + j, n=3, m=2)
        f.box('paint', a - 0.03, a + 0.03, v1 - 0.03, v1 + 0.03, gy + 0.6, gy + 2.1, INK, 'bt')
        if brollies and i % 2 == 0: umbrella(f, a + w * r.uniform(0.4, 0.8), v1 + 0.55, gy, 1.62, r.choice((0x7fcabf, 0xf08f78, 0x7fcabf, 0xf4b8a6, 0xa6d6b0, 0xb8b4e2)), 2.36, 45 + r.uniform(-5, 5))
    for u, g in ((u0, -1), (u1, 1)): t.box('boards', u - 0.05, u + 0.05, v0 + 0.15, v1 - 0.4, 4.9, gy + 2.25, dim(BOARD, 0.97), 'bt')
    q = lambda *p: (lambda z: (z[0] + S.o[0], z[1] + S.o[1]))(t.P(*p)); S.wall(q(u0, v0), q(u0, v1 + 0.35), q(u1, v1 + 0.35), q(u1, v0), q(u0, v0), top=7.6)


for i, (a, b) in enumerate(((-36.7, -24.0), (-23.5, -10.7), (-6.6, 7.9), (9.0, 17.8), (21.3, 33.5), (34.3, 45.1), (51.3, 77.0), (80.1, 99.8))): stalls(of((a + b) / 2), a, b, -28.5, -25.7, 100 + i, brollies=True)
B = S.turn(K['w'], (965.0, 937.0), -29.0, K['wfine']); stalls(B, 2.1, 20.7, -1.7, 1.3, 120); stalls(B, -14.4, -4.8, -1.4, 1.4, 121, flowers=2)
FLOW = (0xf0a0b4, 0xf6d26a, 0xffffff, 0xd98acb, 0xf08a6c, 0xb9a0e4)
for i, (u, v) in enumerate(((-25.0, 11.0), (-20.5, 11.0), (-16.0, 11.0), (-22.5, 16.0), (-17.5, 16.0))):       # the plant sellers
    f = W_.small(); W_.box('wood', u - 1.7, u + 1.7, v - 0.6, v + 0.6, 5.0, 5.75, 0xc9b79a, 'b'); [bunch(f, u - 1.4 + 0.56 * k, v - 0.25 + 0.5 * (k % 2), 5.75, FLOW[(k + i) % 6], 0.22, 0.6, i * 9 + k) for k in range(6)]; S.wall(*ring(u - 1.7, u + 1.7, v - 0.6, v + 0.6), top=6.2)
    if i % 2 == 0: umbrella(f, u, v, 5.35, 1.9, AWN[i % 6], 2.4, 40)
for i, (u, v) in enumerate(((27.5, 8.4), (32.0, 11.0), (36.5, 8.4), (54.0, 1.2), (59.0, 3.2), (64.0, 1.0))):      # umbrellas over loose tables in the two bays that are open
    t = of(u); f = t.small(); umbrella(f, u, v, 5.5, 1.75, (0xf6eed8, 0xc9c0e6, 0xbfe0b0, 0xf4b8a6)[i % 4], 2.4, 22, 8); t.box('wood', u - 1.1, u + 1.1, v - 0.5, v + 0.5, 5.2, 6.25, 0xc9b79a, 'b'); [f.box('plaster', u - 1.0 + 0.5 * k, u - 0.56 + 0.5 * k, v - 0.42, v + 0.42, 6.25, 6.25 + 0.14 + 0.07 * (k % 3), FRUIT[(k * 2 + i) % 9], 'b') for k in range(4)]
for i, (x, z) in enumerate(((931.7, 956.6), (932.6, 958.8), (934.3, 961.6), (936.9, 963.3), (939.7, 964.6), (942.2, 965.8), (944.4, 966.5), (946.9, 967.3), (950.3, 967.8), (953.3, 968.3))):       # the round planters before the first hall
    t = S.turn(K['w'], (x, z), 0, K['wfine']); t.lathe('concrete', 0, 0, [(0.42, 5.0), (0.58, 5.75), (0.5, 5.8), (0.44, 5.66), (0.0, 5.68)], 0xe2dbce, 8, cap=False); [bunch(t.small(), 0.24 * math.cos(2.1 * k), 0.24 * math.sin(2.1 * k), 5.5, FLOW[(i + k) % 6], 0.17, 0.5, i * 3 + k) for k in range(3)]; S.post(x, z, 0.55, 5.9)

for x, z in ((1011.6, 928.4), (1056.3, 899.8)): S.clear((x - 0.6, z - 0.6), (x + 0.6, z - 0.6), (x + 0.6, z + 0.6), (x - 0.6, z + 0.6))          # (two of the map's lamps, in the middle of a kiosk)
hide(S, (1086.6, 884.0), (1048.3, 952.0), (1085.3, 905.9), (1067.4, 928.6), (994.6, 940.2), (1106.3, 864.8), (1102.3, 883.9), (1028.1, 939.0), (1006.2, 953.7), (1014.7, 942.7), (1115.8, 876.2), (1059.8, 891.3), (1037.8, 906.0), (1035.4, 950.0), (1064.6, 898.7), (1091.5, 891.2), (1081.6, 876.5), (1020.8, 928.0), (1069.5, 906.0), (1015.9, 920.7), (1042.7, 913.3), (1096.3, 898.5), (1057.4, 935.3), (1074.4, 913.3), (1052.5, 928.0), (1079.2, 920.7), (1086.6, 883.8), (1047.6, 920.7))
finish(S, K, reach=1.4, rays=18)
