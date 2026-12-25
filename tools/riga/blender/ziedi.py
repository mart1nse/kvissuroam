"""The flower market on Tērbatas iela, by the park (26 Dec 2026; Martin's pick "The flower market on Tērbatas, open day and night, glowing"): two rows of glass shops under roofs of green sheet
that lie over one another like wings, each module rising to a tip over the next one, stepped stands full of buckets before them, the park's iron gate between the two. After street photographs:
the outlines are the map's own two houses (bases 640 and 657), which a car goes on meeting as it did, so nothing here stands on the street or out on the pavement.
Made up: the shops' names (what they sell, in Latvian), the wreaths, the cargo bike, which flower stands where.
    <Blender python> tools/riga/blender/ziedi.py"""
import random

from meetkit import *
from citypave import Pave
from flowerkit import KINDS, bouquet, posy, pot, vase, wreath
from squarekit import drape
import warekit

TEAL, SOFFIT, POST, FRAME, SLAT, FLOOR, STAND = 0x2f8577, 0x6a7478, 0x8fa3ad, 0x343c44, 0x465058, 0x6d6a70, 0xe9e2d6
ROOM = 0xf4dcb4
L = Life('ziedi', (1193.5, -121.0), 'riga'); R = L.r

KIND = ('peony', 'tulip', 'blush', 'lilac', 'sun', 'daisy', 'rose', 'cream', 'aster', 'tulipw', 'coral', 'corn', 'lilacw')


def slab(T, P, t=0.24, col=TEAL, seams=None):
    """A roof's plane: P its four corners (u, v, y) over the street's edge from left to right, then the park's from right to left; fascia round it, slats under it, seams on it (near)."""
    lo = [(u, v, y - t) for u, v, y in P]; T.face('paint', P, dim(col, 1.04), (0, 0, 1)); T.face('paint', lo, SOFFIT, (0, 0, -1)); m = [sum(p[i] for p in P) / 4 for i in (0, 1)]
    for i in range(4): a, b = P[i], P[(i + 1) % 4]; c, d = lo[i], lo[(i + 1) % 4]; T.face('paint', [c, d, b, a], dim(col, 0.96 if i == 0 else 0.86), (b[1] - a[1], a[0] - b[0], 0) if (b[1] - a[1]) * ((a[0] + b[0]) / 2 - m[0]) + (a[0] - b[0]) * ((a[1] + b[1]) / 2 - m[1]) > 0 else (a[1] - b[1], b[0] - a[0], 0))
    F = T.small(); w = abs(P[1][0] - P[0][0]); n = max(2, round(w / 0.62)); q = lambda A, B, s: tuple(A[i] + (B[i] - A[i]) * s for i in range(3))
    for i in range(1, n):
        a, b = q(q(P[0], P[1], i / n), q(P[3], P[2], i / n), 0.02), q(q(P[0], P[1], i / n), q(P[3], P[2], i / n), 0.98); F.face('paint', [(a[0] - 0.02, a[1], a[2]), (b[0] - 0.02, b[1], b[2]), (b[0], b[1], b[2] + 0.03), (a[0], a[1], a[2] + 0.03)], dim(col, 1.16), (-1, 0, 0.6)); F.face('paint', [(a[0] + 0.02, a[1], a[2]), (b[0] + 0.02, b[1], b[2]), (b[0], b[1], b[2] + 0.03), (a[0], a[1], a[2] + 0.03)], dim(col, 0.86), (1, 0, 0.6))
    d = abs(P[3][1] - P[0][1]); m = max(3, round(d / 0.24))
    for i in range(m):                                             # (the slats under it, a dark gap between two)
        a, b = q(lo[0], lo[3], (i + 0.12) / m), q(lo[1], lo[2], (i + 0.12) / m); c, e = q(lo[0], lo[3], (i + 0.7) / m), q(lo[1], lo[2], (i + 0.7) / m); F.face('paint', [(x[0], x[1], x[2] - 0.015) for x in (a, b, e, c)], dim(SOFFIT, 1.3), (0, 0, -1))
    return lo


def slats(T, u0, u1, v0, v1, y0, y1, col=SLAT, step=0.16):
    """A dark shutter of lying slats on the line from (u0, v0) to (u1, v1), looking to the left of the way."""
    d = (u1 - u0, v1 - v0); l = math.hypot(*d); o = (d[1] / l, -d[0] / l, 0); F = T.small(); T.face('metal', [(u0, v0, y0), (u1, v1, y0), (u1, v1, y1), (u0, v0, y1)], dim(col, 0.7), o); n = int((y1 - y0) / step)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.2) / n; e = lambda k, h: [(u0 + o[0] * k, v0 + o[1] * k, h), (u1 + o[0] * k, v1 + o[1] * k, h)]; a, b = e(0.045, y), e(0.012, y + step * 0.62); F.face('metal', [a[0], a[1], b[1], b[0]], col, (o[0], o[1], 0.5))


def bulb(T, u, v, y):
    """A small lamp let into the soffit."""
    hold(0.2); T.small().lathe('lamp', u, v, [(0.0, y - 0.03), (0.075, y - 0.012)], 0xffeccb, 6, cap=False); hold(1.0)


def shelves(T, u0, u1, v, y, seed, n=3, step=0.6, lit=True):
    """Steps of flowers along a wall inside, lit by the shop's own light: they keep their colours at night."""
    part = 'lamp' if lit else 'paint'; hold(0.5); q = random.Random(seed)
    for j in range(n):
        h, w = y + 0.3 + 0.52 * j, v + 0.36 - 0.12 * j; T.box('lamp', u0, u1, v, w + 0.17, h - 0.05, h, 0xd8c3a0, 'bn'); m = max(1, int((u1 - u0) / 0.4))
        for i in range(m): vase(T, u0 + (u1 - u0) * (i + 0.5) / m, w, h, KIND[(seed * 3 + i * 5 + j * 4) % len(KIND)], 0.16, 0.21, 6, seed * 100 + i * 7 + j, 0xe8dfd2, part, size=1.15, k=0.92, leaves=4)
    hold(1.0)


def stand(T, u0, u1, y, seed, rows=3):
    """The stepped stand under the canopy's edge: red pots at its foot, white vases above, every step two or three kinds side by side."""
    q = random.Random(seed); hold(0.8); F = T.small()
    for j in range(rows):
        v, h = -0.32 - 0.44 * j, y + (0.0 if j == 0 else 0.05 + 0.31 * j)
        if j: T.box('wood', u0, u1, v - 0.23, v + 0.21, h - 0.04, h, STAND, 'n'); T.box('wood', u0 + 0.03, u1 - 0.03, v - 0.2, v + 0.16, y, h - 0.04, dim(STAND, 0.78), 'btn')
    hold(1.0)
    for j in range(rows):
        v, h = -0.32 - 0.44 * j, y + (0.0 if j == 0 else 0.05 + 0.31 * j); n = max(2, round((u1 - u0) / (0.43 if j else 0.4)))
        for i in range(n):
            u = u0 + (u1 - u0) * (i + 0.5) / n + q.uniform(-0.03, 0.03); k = KIND[(seed * 5 + j * 4 + (i * 2) // 3) % len(KIND)]; s = seed * 1000 + j * 50 + i; mix = 'daisy' if q.random() < 0.18 else None
            if j == 0 and i % 5 == 3: pot(T, u, v, h, q.choice(('daisy', 'aster', 'coral', 'corn')), 0.17, s, k=0.76, keep=0.0)
            else: vase(T, u, v, h, k, 0.27 if j == 0 else 0.33 if j == 1 else 0.38, 0.24, 12 - 2 * j, s, q.choice((0xe58a74, 0xe58a74, 0xdf9a86, 0xf0ebe3)) if j == 0 else q.choice((0xf4f0ea, 0xf0ebe3, 0xdfe6e4)), mix=mix, k=0.76, keep=0.0)


def pavilion(T, W, D, n, floor, names, seed, tips=1.0):
    """n modules over W metres of street, D deep; the turn's u to the right of who looks at it, v towards them, 0 on the map house's wall."""
    m = W / n; F = T.small(); V = -2.35; ceil = 2.62; y = floor
    T.box('concrete', 0, W, -D, 0, y - 0.55, y, FLOOR, 'b'); F.box('stone', -0.02, W + 0.02, -0.16, 0.015, y - 0.5, y + 0.012, 0x8d8a8c, 'bn')
    slats(T, 0, W, -D + 0.06, -D + 0.06, y, y + 3.0)                                    # the park's side: shutters, and the wall inside them
    T.face('lamp', [(0.1, -D + 0.14, y), (W - 0.1, -D + 0.14, y), (W - 0.1, -D + 0.14, y + ceil), (0.1, -D + 0.14, y + ceil)], lambda a, b, c: mixed(0xc9a06c, ROOM, min(1, max(0, (c - y) / 2.2))), (0, 1, 0)); T.face('lamp', [(0, V, y + 0.02), (W, V, y + 0.02), (W, -D + 0.1, y + 0.02), (0, -D + 0.1, y + 0.02)], 0x9c8872, (0, 0, 1)); T.face('lamp', [(0, V, y + ceil), (W, V, y + ceil), (W, -D + 0.1, y + ceil), (0, -D + 0.1, y + ceil)], 0xe8cfa4, (0, 0, -1))
    slats(T, 0, 0, -0.95, -D, y, y + 2.75); slats(T, W, W, -D, -0.95, y, y + 2.75)          # its ends
    for u in (0, W):
        for v in (-0.95, -D): T.box('metal', u - 0.06, u + 0.06, v - 0.06, v + 0.06, y - 0.3, y + 3.0, POST, 'bt')
    for i in range(n):
        a, b = i * m, (i + 1) * m; s = seed * 10 + i; up = 0.12 * (i % 2)
        # the two planes of its roof: the canopy over the stands, and the wing over the shop that rises past the module's end
        lo = [(a - 0.35, 1.15, y + 2.78 + up), (b + 0.3, 1.15, y + 3.42 + up), (b + 0.3, -2.9, y + 3.6 + up), (a - 0.35, -2.9, y + 2.98 + up)]; slab(T, lo, 0.25); hi = [(a - 0.2, -1.55, y + 3.2 + up), (b + 1.25 * tips, -1.2, y + 4.28 + up), (b + 0.95 * tips, -D - 0.75, y + 3.95 + up), (a - 0.2, -D - 0.75, y + 2.86 + up)]; slab(T, hi, 0.25, dim(TEAL, 1.05))
        at = lambda u, v: lo[0][2] + (lo[1][2] - lo[0][2]) * (u - lo[0][0]) / (lo[1][0] - lo[0][0]) + (lo[3][2] - lo[0][2]) * (1.15 - v) / 4.05 - 0.25
        for k in range(5): [bulb(T, a + m * (k + 0.5) / 5, v, at(a + m * (k + 0.5) / 5, v) - 0.02) for v in ((0.55, -1.2) if k % 2 == 0 else (0.55,))]
        # its posts, at the front and in the glass
        for u in ([a + 0.07] if i == 0 else [a]) + ([b - 0.07] if i == n - 1 else []) + [(a + b) / 2]: T.box('metal', u - 0.07, u + 0.07, -0.2, -0.06, y, at(u, -0.1), POST, 'bt'); F.box('stone', u - 0.13, u + 0.13, -0.26, 0.0, y, y + 0.1, 0x9aa3a8, 'b')
        T.box('metal', a, b, V - 0.05, V + 0.05, y + ceil, y + ceil + 0.42, FRAME, 'b')                                      # (the beam the signs hang on)
        # the glass front: a door in the middle of each half, thin frames; panes there are none to see, only what is behind them
        for u in (a + 0.04, a + m * 0.18, a + m * 0.36, (a + b) / 2, a + m * 0.64, a + m * 0.82, b - 0.04): T.box('metal', u - 0.035, u + 0.035, V - 0.04, V + 0.04, y, y + ceil, FRAME, 'bt')
        for h in (0.05, 2.12): F.box('metal', a, b, V - 0.03, V + 0.03, y + h - 0.03, y + h + 0.03, FRAME, 'we')
        for g in (0, 1):                                            # (white tubes along the front, and one inside)
            hold(0.1); u0 = a + m * (0.08 + 0.5 * g); T.box('lamp', u0, u0 + m * 0.34, V + 0.1, V + 0.15, y + ceil + 0.08, y + ceil + 0.13, 0xfff6e6, '', True); T.box('lamp', u0, u0 + m * 0.34, -D + 1.2, -D + 1.3, y + ceil - 0.06, y + ceil - 0.02, 0xfff6e6, 't', True); hold(1.0)
        name = names[i]; T.box('wood', (a + b) / 2 - 1.0, (a + b) / 2 + 1.0, V + 0.05, V + 0.1, y + ceil + 0.03, y + ceil + 0.41, 0x9a6f52, 'n'); L.word(T, (a + b) / 2, V + 0.115, y + ceil + 0.12, name, min(0.21, 1.75 / (len(name) * 0.72)), 0xfff0d6, 'lamp', 'diner', True)
        # flowers: shelves inside on both halves, a counter between them; two stands outside, the way in between
        shelves(T, a + 0.25, a + m * 0.42, -D + 0.3, y, s); shelves(T, a + m * 0.58, b - 0.25, -D + 0.3, y, s + 3); T.box('lamp', a + m * 0.44, a + m * 0.56, -3.6, -3.05, y, y + 0.95, 0xb98a62, 'b'); vase(T, a + m * 0.5, -3.3, y + 0.95, KIND[(s * 7) % 13], 0.2, 0.2, 9, s + 77, part='lamp')
        for u0, u1, k in ((a + 0.3, a + m * 0.40, 0), (a + m * 0.60, b - 0.3, 1)): stand(T, u0, u1, y, s * 2 + k)
        for u, w in ((a + m * 0.40 + 0.22, 0), (a + m * 0.60 - 0.22, 1)): vase(T, u, -0.35, y, KIND[(s * 3 + 6 * w) % 13], 0.62, 0.27, 15, s * 9 + w, 0xf4f0ea, k=0.76, keep=0.0)        # (a tall vase at each side of the way in)
        for u, sg in ((a + (0.07 if i == 0 else 0), 1), ((a + b) / 2, -1)):                         # (bouquets in paper hung on the posts, a wreath over them)
            for j in range(3): bouquet(T, (u + sg * (0.1 + 0.02 * j), -0.02, y + 1.0 + 0.34 * j), (sg * 0.55, 0.75, 0.8), KIND[(s + j * 3) % 13], 0.14, 0.34, s * 40 + j + (50 if sg < 0 else 0), (0xf1e4d2, 0xe9c9d2, 0xdcd2ea)[(s + j) % 3], mix='daisy' if j == 1 else None)
        for u in (a + m * 0.27, a + m * 0.73): wreath(T, u, V + 0.12, y + 2.36, 0.2, s * 2 + (u > (a + b) / 2)); posy(T, u, -1.15, at(u, -1.15) - 0.52, KIND[(s * 2 + 5) % 13], 0.24, 10, s + 5, leaves=10); [F.bar('metal', (u + 0.16 * math.cos(q), -1.15 + 0.16 * math.sin(q), at(u, -1.15) - 0.5), (u, -1.15, at(u, -1.15)), 0.008, 0.008, 0x4a4a50, skip='az') for q in (0.5, 2.6, 4.7)]
        x, z = L.xz(T, (a + b) / 2, 0.6); L.pool(x, z, 2.7, 0xffcf94, 0.2, 14, oval=1.5, deg=math.degrees(math.atan2(T.s, T.c)))


def frame(a, b):
    """The turn and the length of a house's street wall from b's corner to a's: u to the right hand of who stands on the street."""
    d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); return L.T(*a, d), math.dist(a, b)


T1, W1 = frame((1191.55, -122.45), (1159.05, -116.15)); T2, W2 = frame((1224.8, -128.7), (1196.2, -123.35))
pavilion(T1, W1, 5.75, 4, 6.78, ('PEONIJAS', 'ZIEDI 24 H', 'TULPES', 'CERIŅI'), 1); pavilion(T2, W2, 5.8, 4, 6.98, ('ROZES', 'ZIEDI', 'MAIJPUĶĪTES', 'PUŠĶI'), 2)
warekit.hide(L.S, (1175.8, -116.5), (1211.0, -123.2))

# ---- the ground before them: blocks from the shops to the city's own walk (which is laid of the same: tools/riga/repave.py) and through the gate to the park's path;
# the laser scan's trees there had been taken for pines and spruces: they are the old pollarded limes of the photographs, where they stood
CITY = Pave((1140, -150, 1250, -100)); gate = [L.xz(T1, -0.1, 0.05), L.xz(T1, -0.1, -5.8), (1193.6, -117.5), (1196.6, -118.2), L.xz(T2, W2 + 0.1, -5.8), L.xz(T2, W2 + 0.1, 0.05)]
drape(L.S, L.k, [(1155.9, -119.33), (1156.7, -115.7), L.xz(T1, W1, 0.0), *gate, L.xz(T2, 0, 0.0), (1231.7, -130.1), (1231.0, -132.9), (1169.1, -121.88), (1157.8, -119.88)], 0x978d90, 'pavers', 2.4, 0.02, 169.7, (1194.0, -125.0), over=CITY.up)
for T, W, D in ((T1, W1, 5.75), (T2, W2, 5.8)): L.S.clear(*[L.xz(T, u, v) for u, v in ((-3.2, -D - 0.9), (W + 2.2, -D - 0.9), (W + 2.2, 4.4), (-3.2, 4.4))])
L.S.clear((1149.5, -118.5), (1153.5, -118.5), (1153.5, -114.5), (1149.5, -114.5))
for x, z, h in ((1151.5, -117.0, 13.2), (1159.6, -119.0, 13.3), (1165.6, -120.4, 12.5), (1171.6, -121.5, 13.7), (1178.3, -122.8, 12.4), (1184.6, -124.0, 12.6), (1190.6, -125.2, 12.9), (1202.6, -127.6, 12.9), (1209.4, -128.9, 11.8), (1215.4, -130.0, 11.6), (1221.6, -131.2, 12.3)): L.S.plant(x, z, h, 6.4, 0)

# ---- between them: the park's gate, both leaves open; a word in tube over the way through, seen from the street
for T, u, s in ((T1, -0.12, -1), (T2, W2 + 0.12, 1)):
    y = L.gy(T, u, -1.0); F = T.small(); hold(0.8); T.box('metal', u + s * 0.02, u + s * 0.2, -0.75, -0.57, y - 0.1, y + 1.95, 0x3b4247, 'b'); F.lathe('metal', u + s * 0.11, -0.66, [(0.12, y + 1.95), (0.13, y + 2.0), (0.05, y + 2.05), (0.075, y + 2.13), (0.0, y + 2.22)], 0x3b4247, 8)
    for h in (0.18, 1.32): F.box('metal', u + s * 0.1, u + s * 0.13, -2.75, -0.75, y + h, y + h + 0.045, 0x3b4247, '')
    for i in range(14): v = -0.85 - 1.9 * i / 13; h = 1.3 + 0.3 * math.sin(math.pi * i / 13); F.box('metal', u + s * 0.105, u + s * 0.125, v - 0.01, v + 0.01, y + 0.08, y + h, 0x3b4247, 'bt'); F.lathe('metal', u + s * 0.115, v, [(0.022, y + h), (0.0, y + h + 0.09)], 0x3b4247, 4)
    hold(1.0)
B = L.T(1194.0, -122.0, 169.7); y = 7.0 + 3.05; hold(0.8); B.tube('metal', [(-2.05, 0, y - 3.4), (-2.05, 0, y - 0.8), (-1.95, 0, y - 0.55), (-1.4, 0, y - 0.18), (-0.6, 0, y + 0.02), (0.6, 0, y + 0.02), (1.4, 0, y - 0.18), (1.95, 0, y - 0.55), (2.05, 0, y - 0.8), (2.05, 0, y - 3.4)], 0.035, 0x3b4247, 6); hold(1.0); L.neon(B, 0, 0.02, y + 0.1, 'ZIEDI', 0.46, 0xff8fb4, 'diner', solid=0x51394a, halo=0.16)
for i in range(9):                                                                          # (roses climb the arch)
    e = -1.8 + 3.6 * i / 8; h = y - 0.02 - 0.5 * (abs(e) / 1.9) ** 2.2; hold(0.45); sprigs(L.f, (*B.P(e, 0.02), h), (0.26, 0.16, 0.2), 14, (0x7d9d6b, 0x93b37c, 0x6b8a5c), 0.13, 300 + i); posy(B, e, 0.05, h, 'blush' if i % 2 else 'peony', 0.13, 5, 400 + i, leaves=0, body=False); hold(1.0)
x, z = L.xz(B, 0, 0.4); L.pool(x, z, 2.6, 0xff9ab8, 0.14)

# ---- a cargo bike full of flowers by the end of the west row, out of everybody's way against the shutters; loose petals on the paving before the stands
x, z = L.xz(T1, W1 + 0.55, -3.1); L.bike(x, z, 259, 0x6fa79a, 0.05); C = L.T(*L.xz(T1, W1 + 0.62, -1.75), 79); y = L.gy(C); hold(0.7); C.box('wood', -0.45, 0.45, -0.3, 0.3, y + 0.3, y + 0.72, 0xcfa477, 'b'); [C.small().lathe('metal', e, g, [(0.2, y + 0.2), (0.2, y + 0.2)], 0x3b4247, 8) for e, g in ()]; hold(1.0)
for i in range(6): vase(C, -0.3 + 0.3 * (i % 3), -0.14 + 0.28 * (i // 3), y + 0.62, KIND[(i * 5 + 1) % 13], 0.12, 0.2, 9, 900 + i)
q = random.Random(5); hold(0.4)
for T, W in ((T1, W1), (T2, W2)):
    for i in range(170):
        u, v = q.uniform(0, W), 0.1 + 2.6 * q.random() ** 2; X, Z = L.xz(T, u, v); g = M.ground(X, Z) + CITY.up(X, Z) + 0.034; a = q.random() * 3; c, s = 0.04 * math.cos(a), 0.04 * math.sin(a); p = T.P(u, v); L.f.face('sheet', [(p[0] + c, p[1] + s, g), (p[0] - s * 0.7, p[1] + c * 0.7, g + 0.006), (p[0] - c, p[1] - s, g), (p[0] + s * 0.7, p[1] - c * 0.7, g)], q.choice((0xf6c3cf, 0xf2a0bd, 0xfaf1dc, 0xcdb4e6, 0xf6d98a)), (0, 0, 1))
hold(1.0)
L.done()
