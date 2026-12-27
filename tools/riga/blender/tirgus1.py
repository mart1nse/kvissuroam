"""The Central Market, its first two halls (tools/riga/blender/tirguskit.py): the one at the corner by the bridges, which a car can drive through from the canal to
the market between its stalls, the next one, and the low house and the yard between them.

    /tmp/bv/bin/python tools/riga/blender/tirgus1.py
"""
import math

from riga import Kit, Site, dim, mixed
from tirguskit import AWN, FRAME, FRUIT, PALE, SHEET, bunch, end, finish, heap, roof, side, stencil
from warekit import hide, solid

S = Site('tirgus1', (936.0, 905.0), 5.0); K = {n: Kit(S.y0) for n in ('h1', 'h1fine', 'h1infine', 'h2', 'h2fine')}
V0, V1 = 1.25, 75.05                                                                    # the two end walls' own planes along each hall
A = S.turn(K['h1'], (896.86, 884.91), -29.06, K['h1fine']); B = S.turn(K['h2'], (943.26, 858.79), -30.39, K['h2fine'])
WINS = [17.6, 21.4, 25.2, 29.0]; WINM = [47.9, 51.8, 55.7, 59.6, 63.5]                  # (a window every 3.9 m: those towards the canal, those towards the market)

# ---- the hall by the street, open from end to end
end(A, V0, -1, 5.2, through=True, seed=3); end(A, V1, 1, 5.25, through=True, seed=4)
side(A, -1, 7.0, 69.3, 5.2, items=[('blind', 9.6), ('win', 13.7), *[('win', v) for v in WINS], ('bay', 32.0, 45.2), *[('win', v) for v in WINM], ('win', 67.2)], seed=5, pipes=(7.5, 31.6, 45.6, 68.9))
side(A, 1, 7.0, 69.3, 5.3, seed=6, plain=11.6)
roof(A, V0 + 2.2, V1 - 2.2, lights=[(s, v, v + 4.4, 4) for s in (-1, 1) for v in (13.0, 27.5, 44.5, 59.0)])

# ---- the next one
end(B, V0, -1, 5.5, through=True, seed=7); end(B, V1, 1, 5.4, through=True, seed=8)
side(B, -1, 7.0, 69.3, 5.5, items=[('win', v) for v in (10.5, 14.4, 18.3, 22.2, 52.0, 55.9, 59.8, 63.7)], seed=9, pipes=(7.5, 68.9)); side(B, 1, 7.0, 69.3, 5.6, seed=10, plain=11.9)
roof(B, V0 + 2.2, V1 - 2.2, lights=[(s, v, v + 1.9, 2) for s in (-1, 1) for v in (9.0, 17.0, 25.0, 33.0, 41.0, 49.0, 57.0, 65.0)])

# ---- the low house beside the first hall and the shed behind it
CREAM, GY = dim(PALE, 0.98), 5.3; u0, u1 = 18.6, 25.1
F = A.front((u1, 6.4), (u0, 6.4), 13.35, GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=21); L = F.L
F.door(L / 2, 3.0, GY + 0.05, GY + 3.1, col=0x6f8f95, kind='plank', leaves=2, depth=0.3)
for s in (1.3, L - 1.3): stencil(F, s, 1.1, 9.4, 11.6, nx=2, ny=4)
stencil(F, L / 2, 2.2, 9.4, 11.6, nx=4, ny=4); F.plinth(0.9, 0xb9b0a8, 0.08); F.string(0, L, 8.8, dim(CREAM, 1.03)); F.cornice(0, L, 12.55, dim(CREAM, 1.04), 0.45, 0.4); F.done()
F = A.front((u1, 70.4), (u1, 6.4), [(0, 12.35), (27.5, 12.35), (27.51, 13.5), (36.9, 13.5), (36.91, 13.2), (64.0, 13.2)], GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=22)
for s in (3.0, 7.4, 11.8, 16.2, 44.5, 48.9, 53.3, 57.7): stencil(F, s, 1.9, 9.2, 11.2, nx=4, ny=4)
for s in (5.2, 14.0, 46.7, 55.5): F.door(s, 2.6, GY + 0.05, GY + 2.9, col=0x7fa3a6, kind='plank', depth=0.25)
F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
F = A.front((u0, 70.4), (u1, 70.4), 12.35, GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=23); stencil(F, F.L / 2, 2.0, 8.8, 11.0, nx=4, ny=4); F.door(F.L / 2, 2.6, GY + 0.05, GY + 2.9, col=0x7fa3a6, kind='plank', depth=0.25); F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
TAR = 0x8f979d
for v0, v1, y in ((6.4, 33.6, 12.9), (33.6, 42.9, 13.3), (42.9, 70.4, 12.05)):
    n = max(1, round((v1 - v0) / 7))
    for i in range(n): a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; A.face('paint', [(u0, a, y), (u1, a, y), (u1, b, y), (u0, b, y)], dim(TAR, 0.97 + 0.05 * (i % 2)), (0, 0, 1))
for v, w, d, h in ((14.0, 1.6, 2.2, 1.1), (24.0, 1.0, 1.0, 1.4), (38.0, 1.8, 1.8, 1.2), (52.0, 1.4, 2.4, 1.0), (62.0, 1.0, 1.0, 1.3)): A.box('paint', 21.8 - w / 2, 21.8 + w / 2, v - d / 2, v + d / 2, 12.0, 13.3 + h * 0.6, 0xc3ccd0, 'b')
F = A.front((35.4, 29.0), (u1, 29.0), [(0, 10.1), (10.3, 12.7)], GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=24)
F.door(5.1, 3.4, GY + 0.05, GY + 3.4, col=0x6f8f95, kind='plank', depth=0.3); F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
F = A.front((u1, 48.5), (35.4, 48.5), [(0, 12.7), (10.3, 10.1)], GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=25); F.door(5.1, 3.4, GY + 0.05, GY + 3.4, col=0x6f8f95, kind='plank', depth=0.3); F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
for i in range(4): a, b = 28.7 + 5.05 * i, 28.7 + 5.05 * (i + 1); A.face('paint', [(u1, a, 12.85), (35.5, a, 10.2), (35.5, b, 10.2), (u1, b, 12.85)], dim(SHEET, 0.96 + 0.06 * (i % 2)), (0.25, 0, 1))


# ---------------------------------------------------------------- inside the first hall: a street of stalls under the airship's roof
def inside():
    k = K['h1infine']; t = S.turn(k, (896.86, 884.91), -29.06); W, FL, i0, i1 = 18.1, 5.42, V0 + 0.62, V1 - 0.62; CR, IRON = 0xf3ead6, 0x8fb0ad; P = lambda u, v: A_(u, v)
    A_ = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); E = [(-2.05, 5.12), (2.05, 5.12)]
    # the floor: pale slabs, a darker street down the middle; the two thresholds slope up to it
    for i in range(18):
        for j, (a, b, c) in enumerate(((-W, -8.4, 0xe6ddd0), (-8.4, -2.75, 0xdfd5c8), (-2.75, 2.75, 0xcbbdb4), (2.75, 8.4, 0xdfd5c8), (8.4, W, 0xe6ddd0))): v0, v1 = i0 + (i1 - i0) * i / 18, i0 + (i1 - i0) * (i + 1) / 18; t.face('slabs', [(a, v0, FL), (b, v0, FL), (b, v1, FL), (a, v1, FL)], dim(c, 0.97 + 0.05 * ((i + j) % 2)), (0, 0, 1))
    S.slab([P(-W, i0 - 0.05), P(W, i0 - 0.05), P(W, i1 + 0.05), P(-W, i1 + 0.05)], FL)
    for g, vi, vo, gy in ((-1, i0, -0.6, 5.16), (1, i1, 76.9, 5.24)):
        t.face('granite', [(-2.15, vi, FL), (2.15, vi, FL), (2.15, vi + g * 1.0, FL), (-2.15, vi + g * 1.0, FL)], 0xb9aca6, (0, 0, 1)); q = vi + g * 1.0; t.face('granite', [(-2.15, q, FL), (2.15, q, FL), (2.9, vo, gy), (-2.9, vo, gy)], 0xb0a39d, (0, 0, 1))
        for s in (-1, 1): t.face('granite', [(s * 2.15, q, FL), (s * 2.9, vo, gy), (s * 2.15, q, gy - 0.2)], 0xa3968f, (s, 0, 0.2))
        S.slab([P(-2.15, vi + g * -0.6), P(2.15, vi + g * -0.6), P(2.9, vo), P(-2.9, vo)], [(*P(-2.15, q), FL), (*P(2.15, q), FL), (*P(0, vo), gy)], FL)
    # the shell from within: two long walls with their lit windows, two ends with the great arch, the roof's lining and its arches of steel
    SKYA, SKYB = 0xf6c3a6, 0xcdbbe0; glow = lambda u, v, y: mixed(0xd9bd9c, 0xb7a0a6, min(1, max(0, (y - 6.0) / 9))) if y < 15 else mixed(0xb7a0a6, 0x9a8ca2, min(1, (y - 15) / 9))        # (lit of its own: the stalls' light below, the evening under the roof)
    for h in (-1, 1):
        for i in range(8): v0, v1 = i0 + (i1 - i0) * i / 8, i0 + (i1 - i0) * (i + 1) / 8; [t.face('lamp', [(h * W, v0, y0), (h * W, v1, y0), (h * W, v1, y1), (h * W, v0, y1)], glow, (-h, 0, 0), lit=True) for y0, y1 in ((FL, 7.4), (7.4, 13.4))]
        for v in (13.7, *WINS, 38.6, *WINM, 67.2): t.face('lamp', [(h * (W - 0.03), v - 0.9, 7.5), (h * (W - 0.03), v + 0.9, 7.5), (h * (W - 0.03), v + 0.9, 11.4), (h * (W - 0.03), v - 0.9, 11.4)], lambda u, v_, y: SKYA if y < 9 else SKYB, (-h, 0, 0), lit=True); [t.box('paint', h * (W - 0.03) - 0.04, h * (W - 0.03) + 0.04, v + d - 0.04, v + d + 0.04, 7.5, 11.4, FRAME, 'bt') for d in (-0.9, 0, 0.9)]; t.box('paint', h * W - 0.08, h * W + 0.08, v - 0.9, v + 0.9, 9.4, 9.5, FRAME, '')
        t.box('plaster', h * W - 0.25, h * W + 0.25, i0, i1, 13.0, 13.4, dim(CR, 0.93), 'b')
    R = [(-17.9, 13.4), (-16.6, 14.0), (-12.7, 19.45), (-6.95, 23.4), (0.0, 24.8), (6.95, 23.4), (12.7, 19.45), (16.6, 14.0), (17.9, 13.4)]
    for (a, ya), (b, yb) in zip(R, R[1:]):
        for i in range(8): v0, v1 = i0 + (i1 - i0) * i / 8, i0 + (i1 - i0) * (i + 1) / 8; t.face('lamp', [(a, v0, ya), (b, v0, yb), (b, v1, yb), (a, v1, ya)], glow, (-(a + b) / 2, 0, -12), lit=True)
    for s, va, vb in ((s, v, v + 4.4) for s in (-1, 1) for v in (13.0, 27.5, 44.5, 59.0)): q = lambda e, v: (s * (16.6 - 3.9 * e - 0.1), v, 14.0 + 5.45 * e - 0.08); t.face('lamp', [q(0.3, va), q(0.3, vb), q(0.86, vb), q(0.86, va)], SKYB, (-s * 5.4, 0, -3.9), lit=True)
    for n in range(9):                                                                  # (the arches: two chords and the lattice between)
        v = i0 + 2.6 + (i1 - i0 - 5.2) * n / 8; O = [(a, y - 0.12) for a, y in R[1:-1]]; I = [(a * 0.94, y - 1.15) for a, y in R[1:-1]]; I[0], I[-1] = (-16.4, 13.1), (16.4, 13.1)
        for c, w in ((O, 0.2), (I, 0.16)):
            for p, q in zip(c, c[1:]): t.bar('paint', (p[0], v, p[1]), (q[0], v, q[1]), 0.22, w, IRON, 'az')
        for p, q, a, b in zip(O, O[1:], I, I[1:]):
            for j in range(3): x = lambda c, d, f: (c[0] + (d[0] - c[0]) * f, v, c[1] + (d[1] - c[1]) * f); t.bar('paint', x(a, b, j / 3), x(p, q, (j + 0.5) / 3), 0.07, 0.07, dim(IRON, 0.95), 'az'); t.bar('paint', x(p, q, (j + 0.5) / 3), x(a, b, (j + 1) / 3), 0.07, 0.07, dim(IRON, 0.95), 'az')
        for s in (-1, 1): t.box('paint', s * 17.0 - 0.18, s * 17.0 + 0.18, v - 0.15, v + 0.15, FL, 14.0, IRON, 'bt')
    for g, vi in ((-1, i0), (1, i1)):
        z = vi + 0.0 * g; w = lambda *p: t.face('lamp', [(a, z, y) for a, y in p], glow, (0, -g, 0), lit=True)
        w((-W, FL), (-2.15, FL), (-2.15, 13.4), (-W, 13.4)); w((2.15, FL), (W, FL), (W, 13.4), (2.15, 13.4)); w((-2.15, 8.6), (2.15, 8.6), (2.15, 13.4), (-2.15, 13.4))
        for (a, ya), (b, yb) in zip(R, R[1:]): w((a, 13.4), (b, 13.4), (b, yb), (a, ya)) if ya > 13.41 and yb > 13.41 else w((a, 13.4), (b, 13.4), (b, yb) if yb > 13.41 else (a, ya))
        n = 20; C = [(-12.3 * math.cos(math.pi * i / n), 13.6 + 9.2 * math.sin(math.pi * i / n)) for i in range(n + 1)]; z2 = z - g * 0.05
        for (a, ya), (b, yb) in zip(C, C[1:]):
            for f0, f1 in ((0, 0.3), (0.3, 1.0)): t.face('lamp', [(a, z2, 13.6 + (ya - 13.6) * f0), (b, z2, 13.6 + (yb - 13.6) * f0), (b, z2, 13.6 + (yb - 13.6) * f1), (a, z2, 13.6 + (ya - 13.6) * f1)], lambda u, v_, y: mixed(SKYA, SKYB, min(1, max(0, (y - 13.6) / 7))), (0, -g, 0), lit=True)
        top = lambda a: 13.6 + 9.2 * math.sqrt(max(0, 1 - (a / 12.3) ** 2))
        for p in (2.6, 6.2, 9.8):
            for s in (-1, 1): t.box('plaster', s * p - 0.36, s * p + 0.36, z - g * 0.42, z, 13.5, top(p), CR, 'bt')
        for a in (-11.2, -8.6, -7.4, -4.9, -3.8, -1.3, 0, 1.3, 3.8, 4.9, 7.4, 8.6, 11.2): t.box('paint', a - 0.045, a + 0.045, z - g * 0.14, z - g * 0.05, 13.6, top(a), FRAME, 'bt')
        for y in (14.9, 16.2, 17.5, 18.8, 20.1, 21.4): a = 12.3 * math.sqrt(1 - ((y - 13.6) / 9.2) ** 2); t.box('paint', -a, a, z - g * 0.14, z - g * 0.05, y - 0.045, y + 0.045, FRAME, 'we')
        t.box('plaster', -12.6, 12.6, z - g * 0.5, z, 13.1, 13.6, dim(CR, 0.95), 'b')
    # the stalls: islands along the street, a cross street twice; each row in a pastel of its own
    X = [(2.75, 5.85), (9.3, 12.3), (15.2, 17.8)]; Y = [(8.6, 24.4), (30.6, 45.9), (52.1, 67.8)]; r = 0; FRONT = (0xf4ede0, 0xd9e9e3, 0xf5e0d4, 0xe6eaf0, 0xf4ead0, 0xefe6e4)
    for s in (-1, 1):
        for xi, (x0, x1) in enumerate(X):
            for yi, (v0, v1) in enumerate(Y):
                a, b = sorted((s * x0, s * x1)); r += 1; c = FRONT[(r * 5 + yi) % 6]; aw = AWN[(r + yi * 2) % 6]; vm = (v0 + v1) / 2
                t.box('plaster', a, b, v0, v1, FL, FL + 0.92, c, 'bt'); t.box('stone', a - 0.06, b + 0.06, v0 - 0.06, v1 + 0.06, FL + 0.92, FL + 0.98, 0xf4f0e8, '')
                n = round((v1 - v0) / 3.1)
                for i in range(n + 1):
                    for u in (a + 0.12, b - 0.12): t.box('paint', u - 0.04, u + 0.04, v0 + 0.1 + (v1 - v0 - 0.2) * i / n - 0.04, v0 + 0.1 + (v1 - v0 - 0.2) * i / n + 0.04, FL + 0.98, FL + 2.75, 0xf2eee4, 'bt')
                t.box('paint', a + 0.05, b - 0.05, v0, v1, FL + 2.62, FL + 3.05, dim(aw, 0.98), 'b'); t.box('lamp', a + 0.4, b - 0.4, v0 + 0.4, v1 - 0.4, FL + 2.6, FL + 2.62, 0xf3cf9c, 'nsewt', lit=True)
                for e, g in ((a, -1), (b, 1)):                                          # (a striped edge of cloth over each side)
                    m = round((v1 - v0) / 0.62)
                    for i in range(m): p, q = v0 + (v1 - v0) * i / m, v0 + (v1 - v0) * (i + 1) / m; t.face('sheet', [(e, p, FL + 3.02), (e, q, FL + 3.02), (e + g * 0.55, q, FL + 2.62), (e + g * 0.55, p, FL + 2.62)], aw if i % 2 else 0xfaf4e8, (g, 0, 1.3))
                for side_, g in ((a, -1), (b, 1)):
                    if xi == 2 and g == s: continue
                    m = round((v1 - v0) / (0.86 if xi == 0 else 1.3)); T = t.turn((side_ - g * 0.46, vm), 90 * g + 0); L = v1 - v0
                    for i in range(m):
                        x = -L / 2 + L * (i + 0.5) / m; kind = (r + i // 5) % 4 if xi else (r + i // 6) % 3
                        if xi == 0 and kind == 2: bunch(T, x, 0, FL + 0.95, (0xf0a0b4, 0xf6d26a, 0xffffff, 0xd98acb, 0xf08a6c)[(i * 3 + r) % 5], 0.24, 0.62, i)
                        elif xi == 0 or kind == 1: heap(T, x, 0, L / m * 0.94, 0.8, FL + 1.0, FRUIT[(i * 5 + r) % 9], 0.2, r * 40 + i)
                        else: T.box('paint', x - L / m * 0.46, x + L / m * 0.46, -0.36, 0.36, FL + 0.98, FL + 1.34, 0xf6f2ea if i % 2 else 0xdfe9ec, 'b')
                t.box('plaster', (a + b) / 2 - 0.35, (a + b) / 2 + 0.35, v0 + 0.8, v1 - 0.8, FL + 0.98, FL + 1.9, dim(c, 0.9), 'b')
                S.wall(*[P(*p) for p in ((a, v1), (b, v1), (b, v0), (a, v0), (a, v1))], top=FL + 3.0)
    for v in [i0 + 6 + (i1 - i0 - 12) * i / 8 for i in range(9)]:                        # the lamps on their long rods
        for u in (-7.5, 0, 7.5): y = 12.4 if u else 13.2; t.box('metal', u - 0.02, u + 0.02, v - 0.02, v + 0.02, y, 23.0 if not u else 21.6, 0x7f8c8e, 'bt'); t.lathe('paint', u, v, [(0.55, y - 0.35), (0.12, y)], 0x9fc4be, 8, cap=False); t.box('lamp', u - 0.3, u + 0.3, v - 0.3, v + 0.3, y - 0.36, y - 0.3, 0xffe8c2, '', lit=True)
    # what holds a car: the long walls and both ends beside their portals (from within), the portals' own cheeks
    for h in (-1, 1): S.wall(*[P(h * W, v) for v in ((i1, i0) if h > 0 else (i0, i1))][::-1], top=13.0)
    for g, vi, vo in ((-1, i0, V0 - 0.9), (1, i1, V1 + 0.9)):
        for h in (-1, 1):
            p = [P(h * W, vi), P(h * 2.15, vi)]; S.wall(*(p if g * h < 0 else p[::-1]), top=13.0); p = [P(h * 2.15, vi - 0.0), P(h * 2.15, vo)]; S.wall(*(p if g * h < 0 else p[::-1]), top=13.0)
    c = P(0, (i0 + i1) / 2)
    for vi in (i0 + 0.6, i1 - 0.6): S.free(*P(0, vi), -29.06, 2.1, 3.4)
    S.free(*c, -29.06, W - 0.2, (i1 - i0) / 2)                                             # (the map holds the house for solid ground: within the walls it gives way)


inside()
R = 18.4                                                                                # (from outside: the open hall beside its two portals, the next one the same (from inside it is tirgusin.py's), the low house and its shed)
solid(S, A, (-2.15, V0), (-R, V0), (-R, V1), (-2.15, V1), gap=True); solid(S, A, (2.15, V1), (R, V1), (R, V0), (2.15, V0), gap=True)
solid(S, B, (-2.15, V0), (-R, V0), (-R, V1), (-2.15, V1), gap=True); solid(S, B, (2.15, V1), (R, V1), (R, V0), (2.15, V0), gap=True); solid(S, A, (u0, 6.4), (u0, 70.4), (u1, 70.4), (u1, 6.4)); solid(S, A, (u1, 29.0), (u1, 48.5), (35.4, 48.5), (35.4, 29.0))
hide(S, (917.6, 917.4), (960.4, 892.6), (921.5, 883.6))
finish(S, K, own=('h1infine',))
