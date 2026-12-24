"""The Market Square itself (tools/hel/blender/hel.py): the orange and the white market tents with what is sold in them, the Empress's Stone, the Havis Amanda fountain,
the lamps on bent arms, flags, the kiosk, and the sightseeing boats and the Suomenlinna ferry at the quay. Where each thing stands is the city's 5 cm air photo.
A car goes between the rows; the fronts along the north side are kauppatori.py's.

    /tmp/bv/bin/python tools/hel/blender/tori.py
"""
import math
import random

from boats import cruiser, house, hull, rail, rings
from hel import GOLD, IRON, M, RED_GRANITE, WHITE, Kit, Site, dim

S = Site('tori', (470.0, 10178.0), 2.5); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 0, f); R = random.Random(7)
ORANGE, TENT, RED, BLUE, OAK, STEEL = 0xe88a3a, 0xece8e0, 0xc2403c, 0x3f7fb4, 0x9c7b58, 0xb9bcbe
gy = lambda x, z: M.ground(x, z)


def tent(x, z, w, d, col, shut='', sells='', deg=0.0, eave=2.35, peak=3.75, seed=0):
    """A market tent w by d: a pyramid of cloth that sags between its poles, a valance, walls with arched windows on the sides in `shut` (n e s w), tables with
    what is sold on the others."""
    t = S.turn(k, (x, z), deg, f); y = min(gy(x + a * w / 2, z + b * d / 2) for a in (-1, 1) for b in (-1, 1)); a, b = w / 2, d / 2; e, p = y + eave, y + peak; s = t.small(); hi = dim(col, 1.06)
    C = [(-a, -b), (a, -b), (a, b), (-a, b)]; O = [(0, -1), (1, 0), (0, 1), (-1, 0)]; n = 4
    for i, ((u0, v0), (u1, v1)) in enumerate(zip(C, C[1:] + C[:1])):
        o = O[i]
        def at(g, h):                                                                   # (g along the eave, h up to the peak)
            U, V = u0 + (u1 - u0) * g, v0 + (v1 - v0) * g; r = 1 - h; return (U * r, V * r, e + (p - e) * (h ** 1.35) - 0.1 * math.sin(math.pi * g) * r)
        for g in range(n):
            for h0, h1 in ((0, 0.3), (0.3, 0.65), (0.65, 1.0)):
                P = [at(g / n, h0), at((g + 1) / n, h0), at((g + 1) / n, h1), at(g / n, h1)]; P = P if h1 < 1 else P[:3]
                t.face('paint', P, dim(col, 1.02 - 0.04 * ((g + i) % 2)), (o[0] * 0.5, o[1] * 0.5, 1))
            A, B = at(g / n, 0), at((g + 1) / n, 0); t.face('paint', [(A[0], A[1], A[2] - 0.2), *[(A[0] + (B[0] - A[0]) * e_, A[1] + (B[1] - A[1]) * e_, A[2] + (B[2] - A[2]) * e_ - d_) for e_, d_ in ((0.17, 0.3), (0.33, 0.3), (0.5, 0.2), (0.67, 0.3), (0.83, 0.3))], (B[0], B[1], B[2] - 0.2), B, A], hi, (*o, 0))
        ch = 'nesw'[i]; q = lambda g, yy, out=0.0: (u0 + (u1 - u0) * g + o[0] * out, v0 + (v1 - v0) * g + o[1] * out, yy); W = math.hypot(u1 - u0, v1 - v0)
        if ch in shut:
            t.face('paint', [q(0, y), q(1, y), q(1, e), q(0, e)], dim(col, 0.96), (*o, 0)); t.face('paint', [q(0, y, -0.03), q(1, y, -0.03), q(1, e, -0.03), q(0, e, -0.03)], dim(col, 0.8), (-o[0], -o[1], 0)); m = max(1, round(W / 2.3))
            for j in range(m):
                c = (j + 0.5) / m; r = 0.42 / W; A = [q(c - r, y + 0.95, 0.03), q(c + r, y + 0.95, 0.03), *[q(c + r * math.cos(math.pi * i_ / 6), y + 1.6 + 0.42 * math.sin(math.pi * i_ / 6), 0.03) for i_ in range(7)]]
                t.face('glass', A, 0x7d8a92, (*o, 0)); s.bar('paint', q(c, y + 0.95, 0.04), q(c, y + 2.02, 0.04), 0.05, 0.03, WHITE, 'be'); s.bar('paint', q(c - r, y + 1.55, 0.04), q(c + r, y + 1.55, 0.04), 0.05, 0.03, WHITE, 'be')
        elif ch in sells or sells == 'all':
            g0, g1 = 0.06, 0.94; P = [q(g0, y + 0.92, -0.95), q(g1, y + 0.92, -0.95), q(g1, y + 0.92, -0.1), q(g0, y + 0.92, -0.1)]; t.face('wood', P, OAK, (0, 0, 1)); cl = (dim(col, 0.9), 0x7a9a6a, 0xd8d2c4, 0x8c4f4a)[(seed + i) % 4]
            t.face('paint', [q(g0, y + 0.1, -0.1), q(g1, y + 0.1, -0.1), q(g1, y + 0.92, -0.1), q(g0, y + 0.92, -0.1)], cl, (*o, 0)); t.face('paint', [q(g0, y + 0.1, -0.95), q(g1, y + 0.1, -0.95), q(g1, y + 0.92, -0.95), q(g0, y + 0.92, -0.95)], dim(cl, 0.7), (-o[0], -o[1], 0))
            m = int(W / 0.52); K_ = ((0xb9343c, 0x7fae4e, 0xd9c48c, 0x46508a, 0xe08a4a, 0x8f3148), (0xc9b9a2, 0x8a6f58, 0xe4ddd0, 0x6f6259), (0xe2866a, 0xcfd6d8, 0xd8b088, 0x9fb0b8))[seed % 3]
            for j in range(m):                                                          # (low trays in two rows, heaped with berries, peas and new potatoes; knits, fish or carved wood on the others)
                c = g0 + (g1 - g0) * (j + 0.5) / m; e_ = 0.215 / W
                for v0, v1, up in ((-0.86, -0.52, 0.12), (-0.47, -0.16, 0.03)):
                    cc = dim(K_[(j * 3 + seed + (v0 < -0.6)) % len(K_)], R.uniform(0.9, 1.08)); h = y + 0.92 + up; Q = lambda g, o_, yy: q(c + g * e_, yy, o_); a0, b0 = Q(-1, v0, 0), Q(1, v1, 0); s.box('wood', a0[0], b0[0], a0[1], b0[1], y + 0.92, h + 0.07, 0xb99a72, 'bt')
                    tops = [Q(-1, v0, h + 0.06), Q(1, v0, h + 0.06), Q(1, v1, h + 0.06), Q(-1, v1, h + 0.06)]; mid = Q(0, (v0 + v1) / 2, h + 0.06 + R.uniform(0.05, 0.13))
                    for A, B in zip(tops, tops[1:] + tops[:1]): s.face('paint', [A, B, mid], cc, ((A[0] + B[0]) / 2 - mid[0], (A[1] + B[1]) / 2 - mid[1], 0.5))
    for u, v in C: s.bar('metal', (u, v, y), (u, v, e), 0.05, 0.05, STEEL, 'be')
    # what a car meets: the closed walls and the tables
    for i, ch in enumerate('nesw'):
        if ch in shut or ch in sells or sells == 'all': A, B = C[i], C[(i + 1) % 4]; P0, P1 = (S.o[0] + t.P(*A)[0], S.o[1] + t.P(*A)[1]), (S.o[0] + t.P(*B)[0], S.o[1] + t.P(*B)[1]); S.wall(P0, P1, top=y + 1.4, both=True)
    S.clear(*[(x - w / 2 - 0.4, z - d / 2 - 0.4), (x + w / 2 + 0.4, z - d / 2 - 0.4), (x + w / 2 + 0.4, z + d / 2 + 0.4), (x - w / 2 - 0.4, z + d / 2 + 0.4)])


BIG = [(403.6, 10153.6), (413.2, 10153.6), (440, 10152.4), (454, 10152.4), (403.6, 10163), (413.8, 10163), (422.6, 10163), (440.4, 10162.6), (454.4, 10162.6), (463.6, 10162.6), (403.6, 10172.8), (413.4, 10172.4), (454.4, 10171.6), (463.6, 10171.6), (472.6, 10171.6), (481.6, 10171.6), (520.6, 10196.4), (531.4, 10196)]
HALF = [(433, 10162.6), (421, 10172.4), (430, 10172.4)]
SMALL = [(461.6, 10154), (471, 10153.6), (472.4, 10163), (482, 10162.4), (502.6, 10153.4), (511.6, 10153.4), (504.4, 10161.6), (513.6, 10161.6), (523, 10162), (531, 10163), (504.4, 10169.4), (513.6, 10169.4), (523, 10169.4), (531, 10172.4), (548.6, 10162), (554.4, 10162), (548.4, 10171), (555, 10170.6), (566, 10168.6), (572.4, 10167.6), (578.6, 10167.6)]
for i, (x, z) in enumerate(BIG): h = (i * 5) % 4; shut = ('n', 'ne', 'nw', 'n')[h]; tent(x, z, 6.9, 6.9, dim(ORANGE, 0.97 + 0.05 * (i % 3)), shut=shut, sells=''.join(c for c in 'nesw' if c not in shut)[: 2 + i % 2], seed=i, deg=R.uniform(-1.5, 1.5))
for i, (x, z) in enumerate(HALF): tent(x, z, 4.6, 5.6, dim(ORANGE, 1.02), sells='sw', seed=i + 3)
for i, (x, z) in enumerate(SMALL): tent(x, z, 4.8, 4.8, (TENT, 0xe7e3da, TENT, 0xdfe5ea)[i % 4], shut=('', 'n', '')[i % 3], sells=('sew', 'se', 'nsw')[i % 3], seed=i + 1, eave=2.25, peak=3.5, deg=R.uniform(-2.5, 2.5))
tent(531, 10180.4, 12.6, 3.2, TENT, shut='n', sells='s', seed=2, peak=3.2); tent(493, 10184.4, 3.2, 3.2, RED, sells='s', seed=4, eave=2.2, peak=3.1); tent(484, 10183.4, 3.2, 3.2, BLUE, sells='s', seed=5, eave=2.2, peak=3.1)

# tables and benches between them
s = T.small()
for i, (x, z) in enumerate(((424, 10154), (430, 10154.6), (424, 10181), (432, 10181), (442, 10181), (452, 10181), (490, 10172), (491, 10178), (540, 10180), (548, 10181), (556, 10180))):
    y = gy(x, z); t = S.turn(k, (x, z), R.uniform(-9, 9), f); t.box('wood', -1.0, 1.0, -0.38, 0.38, y + 0.7, y + 0.76, 0xb88a5c, 'b'); q = t.small()
    for g in (-1, 1): t.box('wood', -1.0, 1.0, g * 0.75 - 0.14, g * 0.75 + 0.14, y + 0.42, y + 0.47, 0xb88a5c, 'b'); q.bar('wood', (-0.7 * g, -0.8, y), (-0.7 * g, 0.8, y + 0.0), 0.06, 0.06, OAK); q.bar('wood', (0.7 * g, -0.3, y + 0.7), (0.7 * g, -0.78, y), 0.07, 0.05, OAK); q.bar('wood', (0.7 * g, 0.3, y + 0.7), (0.7 * g, 0.78, y), 0.07, 0.05, OAK)
    S.post(x, z, 1.1, y + 0.8)

# ------------------------------------------------------------ the Empress's Stone: an obelisk of red granite, its ball and eagle, chains between low posts
x, z = 493.4, 10154.6; y = gy(x, z); t = S.turn(k, (x, z), -1.3, f); G = 0xa88474
for i, w in enumerate((3.0, 2.5, 2.05)): t.box('stone', -w, w, -w, w, y - 0.3 + 0.24 * i, y + 0.24 * (i + 1), dim(0xb9a99c, 0.97 + 0.03 * i), 'b')
t.box('granite', -1.15, 1.15, -1.15, 1.15, y + 0.72, y + 1.35, G, 'b'); t.box('stone', -1.22, 1.22, -1.22, 1.22, y + 1.35, y + 1.55, 0x5c4a46, ''); t.box('granite', -1.0, 1.0, -1.0, 1.0, y + 1.55, y + 3.5, dim(G, 0.9), 'bt'); t.box('stone', -1.3, 1.3, -1.3, 1.3, y + 3.5, y + 3.72, 0x4c4040, ''); t.box('granite', -0.98, 0.98, -0.98, 0.98, y + 3.72, y + 4.5, G, 'b')
def taper(w0, w1, y0, y1, c):
    n = 5
    for j in range(n):
        a0, a1 = w0 + (w1 - w0) * j / n, w0 + (w1 - w0) * (j + 1) / n; b0, b1 = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
        for o in ((0, 1), (0, -1), (1, 0), (-1, 0)): P = lambda e, a, h: (o[0] * a + o[1] * e * a, o[1] * a + o[0] * e * a, h); t.face('granite', [P(-1, a0, b0), P(1, a0, b0), P(1, a1, b1), P(-1, a1, b1)], c, (*o, 0.1))
taper(0.82, 0.46, y + 4.5, y + 9.3, G); t.box('stone', -0.46, 0.46, -0.46, 0.46, y + 9.3, y + 9.36, G, 'b'); t.lathe('paint', 0, 0, [(0.05, y + 9.36), (0.3, y + 9.5), (0.42, y + 9.8), (0.3, y + 10.1), (0.05, y + 10.22)], GOLD, 12); q = t.small()
for g in (-1, 1):                                                                       # (the double headed eagle)
    q.face('paint', [(0, 0, y + 10.2), (g * 0.3, 0, y + 10.3), (g * 0.95, 0, y + 11.15), (g * 0.55, 0, y + 11.1), (0, 0, y + 10.95)], GOLD, (0, 1, 0)); q.face('paint', [(0, 0, y + 10.2), (g * 0.3, 0, y + 10.3), (g * 0.95, 0, y + 11.15), (g * 0.55, 0, y + 11.1), (0, 0, y + 10.95)], GOLD, (0, -1, 0)); q.tube('paint', [(0, 0, y + 10.9), (g * 0.14, 0, y + 11.25), (g * 0.3, 0, y + 11.25)], 0.06, GOLD, 5)
q.lathe('paint', 0, 0, [(0.05, y + 10.2), (0.16, y + 10.5), (0.13, y + 10.95), (0.03, y + 11.05)], GOLD, 7)
P = [(4.1 * a, 4.1 * b) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]
for i, (u, v) in enumerate(P):
    t.lathe('stone', u, v, [(0.26, y - 0.1), (0.24, y + 0.8), (0.2, y + 0.98), (0.08, y + 1.08)], G, 10); a, b = (u, v), P[(i + 1) % 8]; q.tube('metal', [(a[0] + (b[0] - a[0]) * e / 6, a[1] + (b[1] - a[1]) * e / 6, y + 0.82 - 0.3 * math.sin(math.pi * e / 6)) for e in range(7)], 0.035, IRON, 4)
g = [(S.o[0] + t.P(4.2 * a, 4.2 * b)[0], S.o[1] + t.P(4.2 * a, 4.2 * b)[1]) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))]; S.wall(*g, top=y + 1.1); S.clear(*g[:4])

# ------------------------------------------------------------ Havis Amanda's fountain: a kerbed ring, the red granite basin, four sea lions, the bronze on her pillar
x, z = 324.6, 10161.0; y = gy(x, z); t = S.turn(k, (x, z), 0, f); q = t.small(); BR = 0x6f7a6c; RG = 0xa06a5c; n = 40
t.lathe('stone', 0, 0, [(8.4, y - 0.4), (8.4, y + 0.16), (8.1, y + 0.18)], 0x9a7468, n, False); t.lathe('setts', 0, 0, [(8.1, y + 0.18), (6.0, y + 0.22)], 0xa8a29c, n, False)
t.lathe('granite', 0, 0, [(6.1, y), (6.1, y + 0.3), (5.75, y + 0.42), (5.6, y + 0.62), (5.85, y + 0.86), (5.9, y + 1.02), (5.3, y + 1.06), (5.2, y + 0.7)], RG, n, False)
t.face('glass', [(5.25 * math.cos(2 * math.pi * i / 24), 5.25 * math.sin(2 * math.pi * i / 24), y + 0.84) for i in range(24)], 0x5c7f8c, (0, 0, 1))
t.lathe('granite', 0, 0, [(1.7, y + 0.5), (1.5, y + 1.1), (1.05, y + 1.3), (0.95, y + 2.3), (1.05, y + 2.4)], RG, 12); t.lathe('paint', 0, 0, [(0.7, y + 2.3), (1.0, y + 2.55), (2.0, y + 2.75), (2.05, y + 2.85), (0.6, y + 2.9), (0.5, y + 3.5), (0.62, y + 3.6)], BR, 16)
t.figure(0, 0, y + 3.6, 2.0, BR, turn=200, seed=3, part='paint')
for i in range(4):
    a = math.radians(45 + 90 * i); c, d = math.cos(a), math.sin(a); t.lathe('granite', 6.0 * c, 6.0 * d, [(1.35, y), (1.3, y + 0.35), (1.05, y + 0.5), (1.1, y + 0.95), (1.15, y + 1.06)], RG, 14)
    W_ = lambda r, h: (r * c, r * d, y + h); q.tube('paint', [W_(6.9, 1.1), W_(6.4, 1.32), W_(5.9, 1.5), W_(5.6, 1.85), W_(5.45, 2.2)], 0.3, BR, 8); q.tube('paint', [W_(5.45, 2.18), W_(5.2, 2.38), W_(4.95, 2.42)], 0.17, BR, 7)
    for g in (-1, 1): q.bar('paint', (6.0 * c - g * 0.2 * d, 6.0 * d + g * 0.2 * c, y + 1.4), (5.7 * c - g * 0.75 * d, 5.7 * d + g * 0.75 * c, y + 1.1), 0.24, 0.1, BR)
    q.tube('glass', [W_(4.95, 2.4), W_(4.3, 2.55), W_(3.6, 2.2), W_(3.1, 1.5), W_(2.85, 0.85)], 0.05, 0xdfeaf0, 5); b = a + math.pi / 4; V_ = lambda r, h: (r * math.cos(b), r * math.sin(b), y + h); q.tube('paint', [V_(1.2, 1.3), V_(1.75, 1.5), V_(2.1, 1.35)], 0.22, BR, 7); q.tube('glass', [V_(2.1, 1.4), V_(2.7, 1.75), V_(3.4, 1.5), V_(3.9, 0.85)], 0.045, 0xdfeaf0, 5)
W_ = [(x + 6.2 * math.cos(-2 * math.pi * i / 16), z + 6.2 * math.sin(-2 * math.pi * i / 16)) for i in range(17)]; S.wall(*W_, top=y + 1.6); S.clear(*[(x + 8.6 * math.cos(2 * math.pi * i / 12), z + 8.6 * math.sin(2 * math.pi * i / 12)) for i in range(12)])

# ------------------------------------------------------------ lamps on bent arms, flags, the kiosk on the pier
def lamp(x, z, deg=0.0, arms=1):
    y = gy(x, z); t = S.turn(k, (x, z), deg, f); q = t.small(); c = 0x9fb0a8; t.lathe('metal', 0, 0, [(0.16, y), (0.14, y + 1.1), (0.09, y + 1.25), (0.06, y + 7.6)], c, 7)
    for g in ((1,) if arms == 1 else (1, -1)):
        p = [(g * 0.75 * (1 - math.cos(math.pi * e / 7)), 0, y + 7.6 + 0.8 * math.sin(math.pi * e / 7)) for e in range(8)]; t.tube('metal', p, 0.045, c, 5); u = p[-1][0]; q.lathe('metal', u, 0, [(0.05, y + 7.6), (0.12, y + 7.5), (0.42, y + 7.3), (0.42, y + 7.24)], c, 10); q.lathe('lamp', u, 0, [(0.36, y + 7.25), (0.3, y + 7.08), (0.02, y + 6.98)], 0xfff0cf, 10)
    S.post(x, z, 0.2, y + 7)
for i, (x, z) in enumerate(((396, 10181), (428, 10183.4), (447, 10158), (476, 10180), (497, 10165), (518, 10183), (541, 10176), (562, 10178), (585, 10176), (396, 10147), (428, 10147), (460, 10147), (520, 10147), (552, 10150.8), (584, 10150.8))): lamp(x, z, (0, 180, 90)[i % 3], 1 + (z < 10152))
for i, (x, z) in enumerate(((398, 10186.4), (402, 10186.4), (406, 10186.4), (556, 10184), (560, 10184), (564, 10184))):
    y = gy(x, z); u = S.uv((x, z)); T.tube('metal', [(*u, y), (*u, y + 9.5)], 0.06, 0xeeeeea, 6); c = (0xc8324a, WHITE, 0xe8c040)[i % 3]; P = lambda e, g: (u[0] + 0.06 + 1.0 * e, u[1] + 0.2 * math.sin(e * 6 + i) * e, y + 9.3 - 3.4 * g - 0.2 * e)
    for a, b in ((0, 0.33), (0.33, 0.66), (0.66, 1)):
        for d in (1, -1): T.face('paint', [P(a, 0), P(b, 0), P(b, 1), P(a, 1)], c, (0, d, 0))
x, z = 557.0, 10189.0; y = gy(x, z)
if y > 0.8:
    t = S.turn(k, (x, z), 0, f); t.lathe('paint', 0, 0, [(1.7, y), (1.7, y + 0.95)], 0xb23240, 18, False); t.lathe('glass', 0, 0, [(1.68, y + 0.95), (1.68, y + 2.2)], 0x55626c, 18, False); t.lathe('paint', 0, 0, [(1.72, y + 2.2), (1.72, y + 2.6)], WHITE, 18, False); t.lathe('metal', 0, 0, [(1.72, y + 2.62), (2.5, y + 2.7), (2.5, y + 2.82), (0.3, y + 3.15)], 0xe6e6e2, 18); S.post(x, z, 1.8, y + 3); [t.small().bar('paint', (1.7 * math.cos(a), 1.7 * math.sin(a), y + 0.95), (1.7 * math.cos(a), 1.7 * math.sin(a), y + 2.2), 0.07, 0.07, WHITE, 'be') for a in (2 * math.pi * i / 9 for i in range(9))]

# ------------------------------------------------------------ boats at the quay
cruiser(S.turn(k, (418, 10195.2), 0.0, f), 27, 6.4, WHITE, stripe=0xe8c040)
cruiser(S.turn(k, (452, 10194.6), 180.0, f), 22, 5.6, WHITE, stripe=0x3f6fa0, seats=0x9c4a44)
t = S.turn(k, (595.5, 10197.5), 90, f)                                                   # (the Suomenlinna ferry: a double-ended white boat with an open car deck under its bridge)
hull(t, 33, 9.0, 2.3, WHITE, [(0.18, 0x6a2f2c), (0.42, 0x2f5f8a)], bow=0.24, rake=1.0, sheer=0.3); house(t, -9.5, 9.5, 8.0, 2.25, 4.9, WHITE, front=0.4, back=0.4, win=(3.2, 4.3), gap=1.55, w=1.1); house(t, -3.2, 3.2, 6.4, 5.0, 7.4, WHITE, front=0.6, back=0.6, win=(5.9, 7.0), w=None, gap=1.0)
rail(t, [(9.3, -3.9), (-9.3, -3.9), (-9.3, 3.9), (9.3, 3.9), (9.3, -3.9)], 5.0, 1.0); t.tube('metal', [(0, 0, 7.5), (0, 0, 11.5)], 0.08, 0xd8dadb, 6); t.box('metal', -1.0, 1.0, 1.6, 2.6, 7.4, 9.0, 0x3a3d44, 'b'); rings(t, 24, 4.06, 3.0, 3)
cruiser(S.turn(k, (571.5, 10199.0), 90.0, f), 25, 6.0, WHITE, stripe=0x2f7a6a, hullcol=0x37475a)
k.shade(1.0, 16, 0.6, others=[f]); f.shade(0.5, 8, 0.5, others=[k])
S.save({'main': k, 'fine': f})
