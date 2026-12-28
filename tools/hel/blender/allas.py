"""The South Harbour's edge by Katajanokka: the SkyWheel, 40 m, with its white and blue cabins, and the sea pools of Allas (Huttunen-Lipasti-Pakkanen, 2016): a
building of wood with terraces stepping up its roof, a hall with solar panels, the summer stage, and the floating deck with its two warm pools and the saunas. Off the
air photo of 2023 and the map's outlines, the wheel off street photographs.
    <Blender python> tools/hel/blender/allas.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import vault  # noqa: E402

O = (700.0, 10235.0); S = Site('allas', O, 2.4); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); W = lambda x, z: (x - O[0], z - O[1]); G = M.ground
for b, x, z, r in ((218, 692, 10227, 60), (222, 735, 10234, 60), (225, 679, 10239, 12), (237, 735, 10246, 25), (249, 756.6, 10278, 12), (258, 759, 10262, 12), (-380, 655, 10252, 12), (275, 779, 10272, 8), (264, 775, 10286, 8)): S.house(b, x, z, hide=True, r=r, reach=r)
WHITE, WOOD, PLANK, GLASS, BLUE, IRON = 0xf1f2f2, 0xc79d6b, 0xb9a88f, 0x55666e, 0x2c6fb4, 0x3a3c40


# ---- the wheel's stand: its axle, four legs to each side, the deck with a ramp up from the street and one down to the square. The rims, the cabins and the gondola
# a car rides round on turn, and are a file of their own (skywheel.py; src/world/hel/skywheel.js). u down the harbour (south), v to the west
at = W(769.6, 10275.8); D = T.turn(at, 90.0); d = D.small(); c0 = 2.9; hub = c0 + 21.4; DECK = c0 + 0.75; LANE = 4.0; FOOT = {1: (17.0, 2.45), -1: (17.4, 2.1)}          # (FOOT: a ramp's end from the wheel's middle, the ground there)
D.tube('paint', [(0, -3.4, hub), (0, 3.4, hub)], 0.62, WHITE, 10)
for v in (-3.2, 3.2):
    for u in (-9.6, -4.9, 4.9, 9.6): D.bar('paint', (u, v * (2.1 if abs(u) > 6 else 1.7), c0 + 0.7), (0, v, hub), 0.42, 0.42, WHITE, 'az')
    for y, w in ((c0 + 7.4, 6.6), (c0 + 14.0, 3.4)): d.bar('paint', (-w, v * (1 + 0.95 * (hub - y) / 21), y), (w, v * (1 + 0.95 * (hub - y) / 21), y), 0.2, 0.2, WHITE, 'az')
n = 12
for i in range(n): p, q = -11.5 + 23.0 * i / n, -11.5 + 23.0 * (i + 1) / n; D.box('boards', p, q, -8.0, 8.0, c0 - 1.3, DECK, dim(PLANK, 0.86 + 0.06 * (i % 3)), 'b')
NEON = 0x7fe8ff
for o in (1, -1):
    f1, g1 = FOOT[o]; m = 6
    for i in range(m):                                                                       # (the ramp in planks across, solid down to the ground at its sides)
        a, b = 8.0 + (f1 - 8.0) * i / m, 8.0 + (f1 - 8.0) * (i + 1) / m; h0, h1 = DECK + (g1 - DECK) * i / m, DECK + (g1 - DECK) * (i + 1) / m
        D.face('boards', [(-LANE, o * a, h0), (LANE, o * a, h0), (LANE, o * b, h1), (-LANE, o * b, h1)], dim(PLANK, 0.86 + 0.07 * (i % 2)), (0, 0, 1))
        for e in (-1, 1): D.face('paint', [(e * LANE, o * a, h0 - 1.5), (e * LANE, o * b, h1 - 1.5), (e * LANE, o * b, h1), (e * LANE, o * a, h0)], 0x6f7682, (e, 0, 0))
    for e in (-1, 1):                                                                         # (a line of light and a rail along each side, posts between)
        L0, L1 = (e * LANE, o * 7.9, DECK), (e * LANE, o * (f1 - 0.6), DECK + (g1 - DECK) * (f1 - 0.6 - 8) / (f1 - 8)); d.bar('lamp', (L0[0], L0[1], L0[2] + 0.06), (L1[0], L1[1], L1[2] + 0.06), 0.07, 0.07, NEON)
        for h in (0.5, 1.0): D.bar('paint', (L0[0], L0[1], L0[2] + h), (L1[0], L1[1], L1[2] + h), 0.06, 0.06, WHITE)
        for i in range(6): t = i / 5; y = L0[2] + (L1[2] - L0[2]) * t; d.box('paint', e * LANE - 0.04, e * LANE + 0.04, o * (7.9 + (f1 - 8.5) * t) - 0.04, o * (7.9 + (f1 - 8.5) * t) + 0.04, y - 0.1, y + 1.0, WHITE, 'b')
        for h in (0.5, 1.0): D.bar('paint', (e * LANE, o * 7.9, DECK + h), (e * 11.4, o * 7.9, DECK + h), 0.05, 0.05, WHITE)
        for i in range(5): u = e * (LANE + (11.4 - LANE) * i / 4); d.box('paint', u - 0.04, u + 0.04, o * 7.9 - 0.04, o * 7.9 + 0.04, DECK, DECK + 1.05, WHITE, 'b')
for e in (-1, 1):
    for h in (0.5, 1.0): D.bar('paint', (e * 11.4, -7.9, DECK + h), (e * 11.4, 7.9, DECK + h), 0.05, 0.05, WHITE)
    for i in range(8): v = -7.9 + 15.8 * i / 7; d.box('paint', e * 11.4 - 0.04, e * 11.4 + 0.04, v - 0.04, v + 0.04, DECK, DECK + 1.05, WHITE, 'b')
for o in (1, -1):                                                                             # (arrows of light up each ramp, and a line where the gondola comes down)
    for j in range(3):
        v = 14.6 - 2.3 * j; y = lambda v_: DECK + (FOOT[o][1] - DECK) * (v_ - 8) / (FOOT[o][0] - 8) + 0.03
        for e in (-1, 1): d.face('lamp', [(0, o * (v - 0.9), y(v - 0.9)), (e * 1.1, o * v, y(v)), (e * 1.1, o * (v + 0.34), y(v + 0.34)), (0, o * (v - 0.56), y(v - 0.56))], dim(NEON, 0.55), (0, 0, 1))
    d.box('lamp', -3.3, 3.3, o * 1.62 - 0.05, o * 1.62 + 0.05, DECK, DECK + 0.02, dim(NEON, 0.6), 'b')
K = T.turn(W(784.6, 10286.5), 90.0); kk = K.small()                                           # (the ticket booth, beside the ramp from the street)
K.box('boards', -1.7, 1.7, -1.3, 1.3, 1.7, 5.0, WOOD, 'b'); K.box('paint', -2.1, 2.1, -1.7, 1.7, 5.0, 5.2, IRON, ''); K.box('lamp', -1.2, 1.2, -1.36, -1.3, 3.2, 4.4, 0xb98a52, 'sb'); kk.box('boards', -1.4, 1.4, -1.6, -1.3, 3.05, 3.15, PLANK); kk.box('paint', -0.05, 0.05, -1.4, -1.34, 3.2, 4.4, IRON, 'sb')

# ---- the house of the pools: wood and glass, terraces that step up over it from its north point
A = T.turn(W(693.5, 10197.4), 78.18); a = A.small()                                           # (u down the harbour, v to the sea)
w0, w1 = 15.1, 26.2; g = 2.35
LEV = [(-6.0, 2.0, 3.4), (2.0, 13.0, 6.0), (13.0, 27.0, 7.6), (27.0, 64.0, 9.2)]               # (from, to, floor of that terrace)
for i, (u0, u1, y) in enumerate(LEV):
    if i == 0: continue
    n = max(1, round((u1 - u0) / 5.5))
    for j in range(n):
        p, q = u0 + (u1 - u0) * j / n, u0 + (u1 - u0) * (j + 1) / n
        for e in range(3): A.box('boards', p, q, w0 * e / 3, w0 * (e + 1) / 3, y - 0.3, y, dim(PLANK, 0.96 + 0.03 * ((j + e) % 3)), 'nsweb')
        for v, o in ((0.0, -1), (w0, 1)):                                                      # (its long sides: glass low down between posts of wood, boards over it)
            if o > 0 and p > 43: continue
            hi = max(g + 0.2, min(y - 1.0, g + 3.1)); A.face('glass', [(p, v, g - 0.4), (q, v, g - 0.4), (q, v, hi), (p, v, hi)], dim(GLASS, 0.95 + 0.1 * (j % 2)), (0, o, 0)); A.face('boards', [(p, v, hi), (q, v, hi), (q, v, y + 0.02), (p, v, y + 0.02)], dim(WOOD, 0.96 + 0.05 * (j % 2)), (0, o, 0))
            for s in range(4): u = p + (q - p) * s / 4; a.box('wood', u - 0.09, u + 0.09, v - 0.02, v + 0.22 * o, g - 0.3, y, WOOD, 'b')
            if y > 7 and hi < y - 2.4: A.face('glass', [(p + 0.6, v + 0.03 * o, y - 2.2), (q - 0.6, v + 0.03 * o, y - 2.2), (q - 0.6, v + 0.03 * o, y - 0.6), (p + 0.6, v + 0.03 * o, y - 0.6)], GLASS, (0, o, 0))
            a.bar('metal', (p, v, y + 1.05), (q, v, y + 1.05), 0.05, 0.05, 0x8d9296); a.face('glass', [(p, v, y + 0.1), (q, v, y + 0.1), (q, v, y + 0.95), (p, v, y + 0.95)], 0xaebfc4, (0, o, 0))
for (u0, y0), (u1, y1), v0, v1 in (((-7.0, 2.3), (2.0, 6.0), 2.0, 12.5), ((10.8, 6.0), (13.0, 7.6), 0.3, w0 - 0.3), ((24.8, 7.6), (27.0, 9.2), 0.3, w0 - 0.3)):       # (the flights between them)
    n = round((y1 - y0) / 0.32)
    for s in range(n): p, q = u0 + (u1 - u0) * s / n, u0 + (u1 - u0) * (s + 1) / n; h = y0 + (y1 - y0) * (s + 1) / n; A.box('boards', p, u1, v0, v1, h - (y1 - y0) / n, h, dim(PLANK, 0.92 + 0.12 * (s % 2)), 'be')
A.face('boards', [(2.0, 0, g - 0.4), (2.0, w0, g - 0.4), (2.0, w0, 6.0), (2.0, 0, 6.0)], WOOD, (-1, 0, 0)); A.face('boards', [(64.0, 0, g - 0.4), (64.0, w0, g - 0.4), (64.0, w0, 9.2), (64.0, 0, 9.2)], WOOD, (1, 0, 0)); A.box('glass', 64.0, 64.05, 1.0, w0 - 1.0, g, 5.6, GLASS, 'wb')
A.box('boards', 28.5, 33.0, 5.0, 13.6, 9.2, 12.0, WOOD); A.box('paint', 28.1, 33.4, 4.6, 14.0, 12.0, 12.25, IRON, ''); A.box('glass', 33.0, 33.05, 5.6, 13.0, 9.4, 11.6, GLASS, 'wb')                    # (the bar on the top terrace)
for j in range(3): A.box('boards', 44.0 + 6.5 * j, 50.5 + 6.5 * j, w0, w1, 5.6, 5.9, dim(PLANK, 0.97 + 0.03 * (j % 2)), 'b')
A.box('glass', 44.0, 63.5, w0, w1 - 0.4, g - 0.4, 5.6, GLASS, 'tbn')                          # (the lower wing to the sea, tables on its roof)
for u in range(8): a.box('wood', 44.0 + 2.75 * u - 0.1, 44.0 + 2.75 * u + 0.1, w1 - 0.45, w1 - 0.15, g - 0.3, 5.6, WOOD, 'tb')
a.bar('metal', (44, w1, 6.95), (63.5, w1, 6.95), 0.05, 0.05, 0x8d9296); a.face('glass', [(44, w1, 6.0), (63.5, w1, 6.0), (63.5, w1, 6.85), (44, w1, 6.85)], 0xaebfc4, (0, 1, 0))
par = [(4.5, 4.0, 6.0), (7.5, 9.5, 6.0), (17.0, 4.0, 7.6), (20.5, 10.5, 7.6), (37.0, 3.2, 9.2), (37.0, 11.6, 9.2), (44.0, 4.4, 9.2), (47.0, 20.5, 5.9), (53.0, 18.0, 5.9), (53.0, 23.5, 5.9), (59.0, 20.5, 5.9)]
for i, (u, v, y) in enumerate(par):                                                          # (parasols, tables under them)
    c = (0xf4f0e6, 0xe9e2d2)[i % 2]; A.lathe('paint', u, v, [(1.75, y + 2.2), (0.9, y + 2.6), (0.0, y + 2.85)], c, 8, False); A.lathe('paint', u, v, [(0.0, y + 2.55), (1.72, y + 2.18)], dim(c, 0.86), 8, False); a.lathe('paint', u, v, [(0.04, y), (0.04, y + 2.6)], IRON, 5); a.lathe('wood', u, v, [(0.55, y + 0.7), (0.55, y + 0.75)], WOOD, 8)
    for e in range(4): q = e * math.pi / 2 + 0.6; a.box('wood', u + math.cos(q) - 0.2, u + math.cos(q) + 0.2, v + math.sin(q) - 0.2, v + math.sin(q) + 0.2, y, y + 0.45, WOOD, 'b')
A.face('paint', [(45.0, -0.04, 6.3), (54.6, -0.04, 6.3), (54.6, -0.04, 8.2), (45.0, -0.04, 8.2)], BLUE, (0, -1, 0))


def word(t, s, u, v, y, h, col, step, way=1):
    """Letters of light board on a side that looks to -v (way 1: read towards -u) or +v (way -1)."""
    GL = {'A': [(0, 0, .5, 1), (.5, 1, 1, 0), (.2, .4, .8, .4)], 'L': [(0, 1, 0, 0), (0, 0, .8, 0)], 'S': [(1, 1, 0, .9), (0, .9, 0, .55), (0, .55, 1, .45), (1, .45, 1, .08), (1, .08, 0, 0)], ' ': []}
    for i, ch in enumerate(s):
        for x0, y0, x1, y1 in GL[ch]: p = lambda x, y_: (u - way * (i * step + x * step * 0.7), v, y + h * y_); t.bar('paint', p(x0, y0), p(x1, y1), 0.06, h * 0.17, col)


word(A, 'ALLAS', 54.0, -0.1, 6.65, 1.2, WHITE, 1.85)

# ---- the long hall behind it: boards, a roof with solar panels, a deck of seats on its far half
P0, P1 = W(699.6, 10213.1), W(757.4, 10253.3); L = math.hypot(P1[0] - P0[0], P1[1] - P0[1]); B = T.turn(P0, math.degrees(math.atan2(P1[1] - P0[1], P1[0] - P0[0]))); b = B.small(); H = 7.2
n = 12
for i in range(n):
    p, q = L * i / n, L * (i + 1) / n
    for v, o in ((0.0, 1), (-9.1, -1)):
        B.face('boards', [(p, v, g - 0.4), (q, v, g - 0.4), (q, v, H), (p, v, H)], dim(WOOD, 0.95 + 0.06 * (i % 2)), (0, o, 0))
        B.box('glass', p + 0.7, q - 0.7, v, v + 0.05 * o, g + 0.5, g + 3.2, GLASS, 'n' if o > 0 else 's'); b.box('paint', p + 0.6, q - 0.6, v, v + 0.09 * o, g + 3.2, g + 3.35, IRON, ''); b.box('paint', (p + q) / 2 - 0.05, (p + q) / 2 + 0.05, v, v + 0.09 * o, g + 0.5, g + 3.2, IRON, '')
    far = i >= 7; B.box('boards' if far else 'plaster', p, q, -9.4, 0.3, H, H + 0.25, dim(PLANK, 0.96 + 0.04 * (i % 2)) if far else 0x8f9294, 'b')
    if not far and i > 0:
        for v in (-6.6, -3.2): B.face('glass', [(p + 0.2, v + 1.1, H + 0.4), (q - 0.2, v + 1.1, H + 0.4), (q - 0.2, v - 1.1, H + 1.0), (p + 0.2, v - 1.1, H + 1.0)], 0x2c3a55, (0, 0.3, 1)); b.box('metal', p + 0.2, q - 0.2, v - 1.12, v - 1.06, H + 0.25, H + 1.0, 0x9a9da0, '')
    if far:
        for v in (-7.6, -5.2, -2.8): b.box('wood', p + 0.5, q - 0.9, v - 0.25, v + 0.25, H + 0.25, H + 0.7, WOOD, 'b')
for u, o in ((0, -1), (L, 1)): B.face('boards', [(u, -9.1, g - 0.4), (u, 0, g - 0.4), (u, 0, H), (u, -9.1, H)], dim(WOOD, 0.94), (o, 0, 0))
for v in (-9.3, 0.2): b.bar('metal', (L * 7 / n, v, H + 1.3), (L, v, H + 1.3), 0.05, 0.05, 0x8d9296); b.face('glass', [(L * 7 / n, v, H + 0.3), (L, v, H + 0.3), (L, v, H + 1.2), (L * 7 / n, v, H + 1.2)], 0xaebfc4, (0, 1 if v > 0 else -1, 0))

# ---- the summer stage: five ribs of canvas over a black box
q = W(727.0, 10270.0); s0, s1 = -7.6, 7.6; T.box('paint', q[0] - 7.9, q[0] + 7.9, q[1] - 7.4, q[1] - 6.6, 2.2, 8.4, 0x23304e, 'b'); T.box('boards', q[0] - 7.6, q[0] + 7.6, q[1] - 6.6, q[1] + 6.4, 2.2, 3.4, 0x4a4642, 'b')
for i in range(5):
    x = q[0] - 6.1 + 3.05 * i; prof = [(-1.5, 7.6), (-1.1, 8.3), (0.0, 8.65), (1.1, 8.3), (1.5, 7.6)]; vault(T, 'paint', (x, q[1] - 7.0), (x, q[1] + 6.8), prof, 0xc9ced4 if i % 2 else 0xdfe2e4, ends='ab', endcol=0xb4b9bf)
for x in (q[0] - 7.7, q[0] + 7.7):
    for z in (q[1] - 0.2, q[1] + 6.6): T.box('paint', x - 0.16, x + 0.16, z - 0.16, z + 0.16, 2.2, 7.7, IRON)

# ---- the deck on the water: planks, the warm pool of 27 metres, a smaller one, a pool of the sea between them; saunas, chairs
Y = 0.95; X0, X1, Z0, Z1 = 630.5, 668.0, 10194.0, 10275.5; POOLS = [(637.0, 664.0, 10256.0, 10272.0, 0x4fc0de), (633.5, 649.8, 10233.4, 10251.0, 0x63cbe2), (633.5, 649.8, 10212.4, 10221.6, None)]
nx, nz = 13, 27; inside = lambda x, z: any(p[0] - 0.01 < x < p[1] + 0.01 and p[2] - 0.01 < z < p[3] + 0.01 for p in POOLS)
from shapely.geometry import Polygon, box as sbox  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
hole = unary_union([sbox(p[0], p[2], p[1], p[3]) for p in POOLS])
for i in range(nx):
    for j in range(nz):
        cell = sbox(X0 + (X1 - X0) * i / nx, Z0 + (Z1 - Z0) * j / nz, X0 + (X1 - X0) * (i + 1) / nx, Z0 + (Z1 - Z0) * (j + 1) / nz).difference(hole)
        for h in getattr(cell, 'geoms', [cell]):
            if h.is_empty or h.area < 0.05: continue
            x0, z0, x1, z1 = h.bounds; xs, zs = sorted({x0, x1, *[v for p in POOLS for v in p[:2] if x0 < v < x1]}), sorted({z0, z1, *[v for p in POOLS for v in p[2:4] if z0 < v < z1]})
            for xa, xb in zip(xs, xs[1:]):
                for za, zb in zip(zs, zs[1:]):
                    if h.contains(sbox(xa, za, xb, zb).centroid): p, r_ = W(xa, za), W(xb, zb); T.face('boards', [(p[0], p[1], Y), (r_[0], p[1], Y), (r_[0], r_[1], Y), (p[0], r_[1], Y)], dim(0xcbbfae, 0.96 + 0.06 * ((i * 5 + j * 3) % 4) / 3), (0, 0, 1))
p, q = W(X0, Z0), W(X1, Z1); T.box('plaster', p[0], q[0], p[1], q[1], -1.0, Y - 0.02, 0x8f8a84, 'tb')
for x0, x1, z0, z1, c in POOLS:
    p, q = W(x0, z0), W(x1, z1)
    if c:
        T.box('paint', p[0], q[0], p[1], q[1], Y - 0.35, Y - 0.32, c, 'nsweb'); T.mould([(p[0], q[1]), (q[0], q[1]), (q[0], p[1]), (p[0], p[1])], [(0.5, Y), (0.5, Y + 0.12), (0, Y + 0.12), (0, Y - 0.35)], 0xeceae4)
        for i in range(1, 6 if x1 - x0 > 20 else 3): z = p[1] + (q[1] - p[1]) * i / (6 if x1 - x0 > 20 else 3); F.box('paint', p[0] + 0.6, q[0] - 0.6, z - 0.06, z + 0.06, Y - 0.32, Y - 0.27, 0x2f7fae, 'b')
        for x in (p[0] + 1.0, q[0] - 1.0): F.tube('metal', [(x, p[1] - 0.3, Y + 0.1), (x, p[1] - 0.3, Y + 0.95), (x, p[1] + 0.35, Y + 0.95), (x, p[1] + 0.35, Y - 0.3)], 0.03, 0xc9ced2, 5)
    else: T.mould([(p[0], p[1]), (q[0], p[1]), (q[0], q[1]), (p[0], q[1])], [(0, -1.0), (0, Y)], 0x6f6a66)
for z0, z1 in ((10197.7, 10201.5), (10203.8, 10207.6), (10210.4, 10211.9)):                    # (the saunas: boards, black roofs)
    p, q = W(637.7, z0), W(649.5, z1); T.box('boards', p[0], q[0], p[1], q[1], Y, Y + 3.0, WOOD); T.box('paint', p[0] - 0.3, q[0] + 0.3, p[1] - 0.3, q[1] + 0.3, Y + 3.0, Y + 3.2, 0x44484f, ''); T.box('glass', q[0], q[0] + 0.05, p[1] + 0.5, q[1] - 0.4, Y + 0.4, Y + 2.6, GLASS, 'wb')
import random  # noqa: E402
R = random.Random(16)
for _ in range(70):                                                                           # (deck chairs, some with a towel)
    x, z = R.uniform(X0 + 1, X1 - 1.4), R.uniform(10209, 10255)
    if inside(x - 1, z) or inside(x + 1, z) or inside(x, z - 1) or inside(x, z + 1) or (x < 651 and z < 10213): continue
    c = R.choice([0xf2efe6, WOOD, 0x6fb5cf, 0xe6a08e, 0xf0cf7c]); u, v = W(x, z); s = R.choice([0, 90, 90, 180]); t = F.turn((u, v), s + R.uniform(-8, 8)); t.box('wood', -0.95, 0.35, -0.32, 0.32, Y + 0.28, Y + 0.34, c, 'b'); t.bar('wood', (0.35, 0, Y + 0.31), (0.95, 0, Y + 0.75), 0.64, 0.05, c)
    for e in (-0.8, 0.3): t.box('wood', e - 0.03, e + 0.03, -0.3, 0.3, Y, Y + 0.28, WOOD, 'tb')
for z in (10206.0, 10250.0): p, q = W(X1 - 0.2, z), W(676.5, z); T.bar('boards', (p[0], p[1], Y + 0.05), (q[0], q[1], 2.45), 2.2, 0.12, PLANK); [F.bar('metal', (p[0], p[1] + e, Y + 1.1), (q[0], q[1] + e, 3.5), 0.05, 0.05, 0x8d9296) for e in (-1.1, 1.1)]
for i in range(16): z = Z0 + 1 + (Z1 - Z0 - 2) * i / 15; p = W(X1 - 0.15, z); F.lathe('metal', p[0], p[1], [(0.04, Y), (0.04, Y + 1.05)], 0x8d9296, 5)

w = lambda u, v: (O[0] + A.P(u, v)[0], O[1] + A.P(u, v)[1]); h = lambda u, v: (O[0] + B.P(u, v)[0], O[1] + B.P(u, v)[1]); e = lambda u, v: (O[0] + D.P(u, v)[0], O[1] + D.P(u, v)[1])
S.wall(w(-7, 0), w(-7, w0), w(64, w0), w(64, 0), w(-7, 0), top=9.6, both=True); S.wall(w(44, w0), w(44, w1), w(63.5, w1), w(63.5, w0), top=6.5, both=True); S.wall(h(0, -9.1), h(0, 0), h(L, 0), h(L, -9.1), h(0, -9.1), top=H + 0.3, both=True)
S.wall((719.1, 10262.6), (719.1, 10276.4), (734.9, 10276.4), (734.9, 10262.6), (719.1, 10262.6), top=8.5, both=True)
S.clear(w(-8, -1), w(-8, w0 + 1), w(43, w0 + 1), w(43, w1 + 1), w(65, w1 + 1), w(65, -1)); S.clear(h(-1, -10), h(-1, 1), h(L + 1, 1), h(L + 1, -10)); S.clear(e(-13, -10), e(-13, 10), e(13, 10), e(13, -10)); S.clear((774, 10255.2), (796, 10266), (796, 10284), (777, 10292)); S.clear((746, 10270), (757, 10270), (757, 10292), (746, 10292))       # (the hedge before the ramp from the street, the quay's fence before the other)
S.slab([e(-11.5, -8), e(-11.5, 8), e(11.5, 8), e(11.5, -8)], DECK)
for o in (1, -1):                                                                             # (up and down: no wall across the two ramps, one beside each)
    f1, g1 = FOOT[o]; p = lambda u, v, y: (*e(u, v), y); S.slab([e(-LANE, o * 7.5), e(LANE, o * 7.5), e(LANE, o * f1), e(-LANE, o * f1)], (p(0, o * 8, DECK), p(0, o * f1, g1 - 0.02), p(LANE, o * 8, DECK)), top=DECK)
    for s_ in (-1, 1): S.wall(e(s_ * 11.4, o * 7.9), e(s_ * LANE, o * 7.9), top=DECK + 1.0, both=True); S.wall(e(s_ * LANE, o * 7.9), e(s_ * LANE, o * (f1 - 0.6)), top=DECK + 0.7, both=True)
for s_ in (-1, 1): S.wall(e(s_ * 11.4, -7.9), e(s_ * 11.4, 7.9), top=DECK + 1.0, both=True)
for u, v in ((9.6, 6.72), (4.9, 5.44)):
    for s_ in (-1, 1): S.post(*e(u * s_, v), 0.34, 16.0); S.post(*e(u * s_, -v), 0.34, 16.0)
S.solid(784.6, 10286.5, 0, 1.4, 1.8, 5.2)
for x, z, hx, hz in ((756.6, 10277.8, 2.5, 3.9), (759.2, 10262.6, 2.6, 2.8), (779, 10272, 3.1, 5.9), (775.1, 10285.8, 4.6, 4.4)): S.free(x, z, 0, hx, hz)
k.shade(2.4, 24, 0.7); f.shade(0.5, 8, 0.4)
S.save({'main': k, 'fine': f})
