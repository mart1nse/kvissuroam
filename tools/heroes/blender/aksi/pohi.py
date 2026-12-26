"""The stepped cream house and the blue roofed one north west of the bend of Angerja tänav. kit.py says where the figures come from.

    /path/to/python-with-bpy tools/heroes/blender/aksi/pohi.py [--samples 48]
"""
from kit import *                                                   # noqa: F401,F403
from kit import S, At, Face, Lot, Street, WHITE, beam, box4, chimney, cross, door, flight, four, lamp, lap, low, pitched, planks, plaster, post, quad, railing, rnd, shade, shed, shell, slope, steps, top, tube, turned, under, unit, upright, wall, win      # noqa: E402

from aed import bouncer                                              # noqa: E402

G = Street((-1808.0, -13291.0), 23.0)
CREAM, CREAMO, FELT, FELTO, EDGE = 0xece2cf, 0xd3c8b6, 0x5e5356, 0x463e44, 0x7d6a62

# ------------------------------------------------------------------ the stepped house: two blocks and a glazed room, each lower than the one before
C = Lot(G, (-1820.0, -13277.1), (-1820.0 + 0.788, -13277.1 - 0.616), 22.9); h = C.h
WHT = dict(sill=0xb0a9a0, casw=0.08)


def aste(k):
    kw = dict(gutter=0x6b5f5c, col=FELT, old=FELTO, amt=0.7); white, foot = plaster(CREAM, CREAMO, 'ast', 0.8, 0.4, step=2.2), plaster(0xb5aca2, 0x8f8780, 'astf', 0.8, 0.2)
    # the higher block, its ground floor half in the ground
    y = pitched(k, 6.86, 14.46, -12.0, 0.0, -6.0, 7.2, 5.5, 5.5, 'felt', (), (-11.6, -0.4, 6.95, 14.1), EDGE, 0.16, 0.2, 'asa', **kw); a, b = 6.95, 14.1
    f = Face((a, -0.4), (b, -0.4)); A = [(0.95, 2.95, 4.05, 5.15), (4.65, 7.0, 4.05, 5.15), (1.9, 2.9, 0.05, 2.1), (4.9, 6.7, 0.05, 2.15)]; shell(k, f, y(-0.4) + 0.03, white, foot, 0.3, A)
    for i, q in enumerate(A[:2]): win(k, f, q, WHITE, 0xf4f0e8, us=3, seed=('as', i), **WHT)
    door(k, f, A[2], 0x54443f, 0xd9d0c2, 0.09, seed='asd', glass=(0.2, 0.8, 0.5, 0.86)); door(k, f, A[3], 0x6d5a52, 0xb5a79a, 0.09, seed='asg', leaves=2); lamp(k, f, 1.6, 2.2)
    shed(k, [(7.6, 1.55, 2.35), (14.05, 1.55, 2.35), (14.05, -0.4, 3.75), (7.6, -0.4, 3.75)], 'felt', 0.12, EDGE, under=0xa08a7c, seed='asl', gutter=0x6b5f5c, col=0x6b5850, old=0x54474a); [beam(k, 'wood', (s, 1.35, 2.35), (s, -0.36, 1.55), 0.1, 0.1, 0x7d5f52) for s in (7.8, 10.6, 13.8)]
    f = Face((b, -0.4), (b, -11.6)); B = [h(4.6, 5.7, 27.1, 28.15), h(6.2, 8.5, 27.1, 28.15), h(1.5, 2.8, 24.65, 25.5), h(3.9, 4.8, 24.5, 25.4), h(6.0, 7.0, 23.05, 25.1)]; shell(k, f, 7.2, white, foot, 0.3, B, under(y, f, -6.0))
    for i, q in enumerate(B[:4]): win(k, f, q, WHITE, 0xf4f0e8, us=(1, 4, 2, 1)[i], seed=('at', i), **WHT)
    door(k, f, B[4], 0x54443f, 0xd9d0c2, 0.09, seed='atd'); shed(k, [(15.75, -8.6, 2.45), (15.75, -5.4, 2.45), (14.1, -5.4, 2.95), (14.1, -8.6, 2.95)], 'felt', 0.12, EDGE, under=0xa08a7c, seed='atp', col=0x7d7466, old=0x5f5a50); [post(k, 'wood', 15.6, r, k.ground(15.6, r) - 0.3, 2.4, 0.11, 0x7d5f52) for r in (-8.45, -5.55)]
    k.box('wall', 14.05, 15.7, -8.4, -5.6, k.ground(15, -7) - 0.4, 0.1, 0xaaa19a)
    f = Face((b, -11.6), (a, -11.6)); H = [(1.0, 2.6, 4.0, 5.1), (4.4, 6.0, 4.0, 5.1), (1.0, 2.2, 1.2, 2.2), (4.6, 5.8, 1.2, 2.2)]; shell(k, f, y(-11.6) + 0.03, white, foot, 0.3, H); [win(k, f, q, WHITE, None, us=2, seed=('ab', i), **WHT) for i, q in enumerate(H)]
    f = Face((a, -11.6), (a, -0.4)); shell(k, f, 7.2, white, None, 0.3, (), under(y, f, -6.0), y0=2.6)
    chimney(k, 7.4, -6.0, 1.75, 0.6, 6.7, 7.9, 0xd9cfc2, 0x9b938d, to='wall'); [k.box('trim', 6.72 + 0.4 * i, 6.96 + 0.4 * i, -6.14, -5.86, 7.9, 7.95, 0x2a2628) for i in range(4)]
    # the middle one
    y = pitched(k, 0.3, 7.0, -12.0, 0.0, -6.0, 5.7, 4.0, 4.0, 'felt', (), (-11.6, -0.4, 0.55, 6.95), EDGE, 0.16, 0.2, 'asb', ends=(True, False), **kw); a, b = 0.55, 6.95
    f = Face((a, -0.4), (b, -0.4)); A = [(1.1, 3.0, 2.45, 3.65), (4.2, 6.0, 2.45, 3.65)]; V = [(0.8, 1.5, 0.62, 0.98), (2.9, 3.6, 0.62, 0.98), (5.0, 5.7, 0.62, 0.98)]; shell(k, f, y(-0.4) + 0.03, white, foot, 0.3, A + V)
    [win(k, f, q, WHITE, 0xf4f0e8, us=3, seed=('au', i), **WHT) for i, q in enumerate(A)]; [win(k, f, q, EDGE, None, us=1, seed=('av', i), sill=0xb0a9a0) for i, q in enumerate(V)]
    f = Face((b, -11.6), (a, -11.6)); H = [(1.0, 2.5, 2.4, 3.6), (4.0, 5.5, 2.4, 3.6)]; shell(k, f, y(-11.6) + 0.03, white, foot, 0.3, H); [win(k, f, q, WHITE, None, us=2, seed=('aw', i), **WHT) for i, q in enumerate(H)]
    f = Face((a, -11.6), (a, -0.4)); shell(k, f, 5.7, white, foot, 0.3, (), under(y, f, -6.0))
    # the glazed room at its end
    y = pitched(k, -3.7, 0.6, -10.3, -1.75, -6.0, 4.4, 3.25, 3.25, 'felt', (), (-10.0, -2.05, -3.4, 0.55), EDGE, 0.14, 0.18, 'asc', ends=(True, False), **kw); base = 0.75
    for i, (f, n) in enumerate(((Face((-3.4, -2.05), (0.55, -2.05)), 3), (Face((0.55, -10.0), (-3.4, -10.0)), 3), (Face((-3.4, -10.0), (-3.4, -2.05)), 3))):
        if i == 2: H = [(0.25 + 2.55 * j, 2.6 + 2.55 * j, base, 3.0) for j in range(3)]; lo = under(y, f, -6.0); shell(k, f, 4.4, white, foot, 0.3, H, lo)
        else: H = [(0.2, f.len - 0.2, base, 2.95)]; shell(k, f, y(f.p[1]) + 0.03, white, foot, 0.3, H)
        [win(k, f, q, WHITE, None, deep=0.05, us=2 if i == 2 else 3, ys=(0.3,), seed=('ag', i, j), sill=0xd9d2c8, edge=0.08, bar=0.07) for j, q in enumerate(H)]
    # the white path from its door to the street, the wood rack along its side, green bins
    homes.slab(k, [(8.0, 8.4), (9.9, 8.4), (9.9, -0.4), (8.0, -0.4)], k.ground, 0xe0d9cf, 0.05, seed='asp', w=1.0); r0, r1 = -8.5, 3.2
    slope(k, [(18.1, r1, 1.75), (18.1, r0, 1.75), (16.75, r0, 2.05), (16.75, r1, 2.05)], 'felt', (0.3, 0, 1), 'asr', FELT, FELTO); quad(k, 'wall', [(16.75, r1, 1.99), (16.75, r0, 1.99), (18.1, r0, 1.69), (18.1, r1, 1.69)], 0x5f524e, (0, 0, -1)); quad(k, 'wall', [(16.75, r1, 1.95), (18.1, r1, 1.65), (18.1, r1, 1.75), (16.75, r1, 2.05)], EDGE, (0, 1, 0)); quad(k, 'wall', [(16.75, r1, 1.95), (16.75, r0, 1.95), (16.75, r0, 2.05), (16.75, r1, 2.05)], EDGE, (-1, 0, 0))
    for i in range(5):
        r = r0 + 0.1 + (r1 - r0 - 0.2) * i / 4; g = k.ground(17.4, r) - 0.3; post(k, 'wood', 16.85, r, g, 1.98, 0.09, 0x7d6257); post(k, 'wood', 18.0, r, g, 1.7, 0.09, 0x7d6257)
    n = 26
    for i in range(n):
        a, b = r0 + 0.15 + (r1 - r0 - 0.3) * i / n, r0 + 0.13 + (r1 - r0 - 0.3) * (i + 1) / n; g = k.ground(17.4, (a + b) / 2) + 0.08; t = 1.25 + 0.3 * rnd('asw', i)
        for j in range(int((t - g) / 0.24)): k.box('trim', 17.0, 17.75, a, b, g + 0.24 * j, g + 0.235 + 0.24 * j, shade(0xb89a80, 0.7 + 0.45 * rnd('asx', i, j)))
    for s, r in ((15.2, 2.9), (15.95, 3.1)): g = k.ground(s, r); k.box('trim', s, s + 0.55, r, r + 0.6, g + 0.1, g + 0.95, 0x4f6f5f); k.box('trim', s - 0.03, s + 0.58, r - 0.03, r + 0.66, g + 0.95, g + 1.02, 0x3f5a4e)


# ------------------------------------------------------------------ the blue roofed one: its dormer over the porch with moss on its roof, its lean-to of glass
B = Lot(G, (-1806.0, -13304.5), (-1798.0, -13297.5), 23.0); hb = B.h
TILE, TILEO, RENDER, RENDERO, BOARD = 0x788fb2, 0x637997, 0xeae5da, 0xd0c8bd, 0xa9aab0


def sinine(k):
    y = pitched(k, 0.0, 10.6, -8.3, 0.1, -4.3, 7.65, 3.4, 3.2, 'tiles', (), (-7.95, -0.25, 0.3, 10.25), 0x64799b, 0.13, 0.17, 'sin', gutter=0x64799b, under_=0xa7a5a8, col=TILE, old=TILEO, amt=0.35)
    white, foot, grey = plaster(RENDER, RENDERO, 'sin', 0.7, 0.4, step=2.0), plaster(0xa9a39d, 0x88817c, 'sinf', 0.8, 0.2), upright(BOARD, 0x8b8c93, 'sinb', 0.18)
    f = Face((0.3, -0.25), (10.25, -0.25)); A = [(6.0, 7.6, 2.0, 3.0), (0.9, 1.85, 0.1, 2.2), (3.9, 5.1, 1.7, 2.8)]; shell(k, f, y(-0.25) + 0.03, white, foot, 0.35, A); win(k, f, A[0], WHITE, None, us=3, seed='si0', sill=0xb0a9a0); door(k, f, A[1], WHITE, None, 0.08, seed='si1', glass=(0.15, 0.85, 0.35, 0.9)); win(k, f, A[2], WHITE, None, us=2, seed='si2', sill=0xb0a9a0)
    f = Face((10.25, -0.25), (10.25, -7.95)); D = [hb(3.6, 4.9, 28.3, 29.6), hb(5.4, 6.0, 25.4, 26.3), hb(2.0, 3.2, 25.2, 26.4)]; lo = under(y, f, -4.3)
    wall(k, f, 0, f.len, [(low(k, f), 0.35, foot), (0.35, 4.0, white)], D[1:], lo); wall(k, f, 0, f.len, [(3.9, 7.65, grey)], D[:1], lo, 0.09); f.block(k, 'wall', 0.45, f.len - 0.45, 0.0, 0.12, 3.83, 3.92, 0x8b8c93, 0.01); win(k, f, D[0], WHITE, 0xf4f2ee, 0.12, us=2, ys=(0.66,), seed='sg0', d=0.09); win(k, f, D[1], WHITE, None, us=1, ys=(0.66,), seed='sg1', sill=0xb0a9a0); win(k, f, D[2], 0xe0dad3, None, us=2, seed='sg2', sill=0xb0a9a0, blind=0.7)
    f = Face((10.25, -7.95), (0.3, -7.95)); H = [(1.0, 2.6, 1.8, 2.9), (6.6, 8.3, 1.75, 2.95)]; shell(k, f, y(-7.95) + 0.03, white, foot, 0.35, H); [win(k, f, q, WHITE, None, us=2 + i, seed=('sb', i), sill=0xb0a9a0) for i, q in enumerate(H)]
    f = Face((0.3, -7.95), (0.3, -0.25)); D = [(2.2, 3.4, 5.1, 6.3), (1.5, 2.8, 1.7, 2.9), (4.8, 6.1, 1.7, 2.9)]; lo = under(y, f, -4.3); wall(k, f, 0, f.len, [(low(k, f), 0.35, foot), (0.35, 4.0, white)], D[1:], lo); wall(k, f, 0, f.len, [(3.9, 7.65, grey)], [(3.2, 4.5, 5.0, 6.3)], lo, 0.09); win(k, f, (3.2, 4.5, 5.0, 6.3), WHITE, 0xf4f2ee, 0.12, us=2, ys=(0.66,), seed='sh0', d=0.09); [win(k, f, q, WHITE, None, us=2, seed=('sh', i), sill=0xb0a9a0) for i, q in enumerate(D[1:])]
    cross(k, lambda r: y(r) + 0.13, 4.0, 7.3, -7.97, 7.1, 5.75, grey, (0.75, 2.55, 4.35, 5.75), BOARD, trim=0x64799b, window=lambda f: win(k, f, (0.75, 2.55, 4.35, 5.75), WHITE, 0xf4f2ee, 0.1, us=3, seed='sd'), seed='sic', col=TILE, old=TILEO, amt=0.35)
    chimney(k, 4.9, -4.3, 1.55, 0.6, 7.0, 8.2, 0xc4ad9c, 0x9b938d); [k.box('trim', 4.3 + 0.36 * i, 4.52 + 0.36 * i, -4.43, -4.17, 8.2, 8.25, 0x2a2628) for i in range(4)]
    # the porch: five sided, white, a mossy roof that rises to its middle
    P = [(6.95, -7.95), (6.95, -9.5), (6.35, -10.25), (4.85, -10.25), (4.25, -9.5), (4.25, -7.95)]; t = 3.2; c = (5.6, -8.9)
    for i in range(5):
        f = Face(P[i], P[i + 1]); H = [(0.25, f.len - 0.2, 0.15, 2.3)] if i == 2 else [(0.18, f.len - 0.18, 1.0, 2.35)] if i in (1, 3) else [(0.35, 1.2, 1.05, 2.35)]; shell(k, f, t, plaster(0xe6e1d8, RENDERO, 'sip', 0.7, 0.4), foot, 0.12, H)
        door(k, f, H[0], 0x4b3f3e, WHITE, 0.06, seed='sip', glass=(0.15, 0.85, 0.5, 0.9), leaves=1) if i == 2 else win(k, f, H[0], WHITE, None, us=1, ys=(0.66,), seed=('siw', i), sill=0xb0a9a0)
        a, b = [(c[0] + (p[0] - c[0]) * 1.13, min(-7.95, c[1] + (p[1] - c[1]) * 1.13)) for p in (P[i], P[i + 1])]; m = [(c[0] + (p[0] - c[0]) * 0.55, min(-7.95, c[1] + (p[1] - c[1]) * 0.55)) for p in (P[i], P[i + 1])]; o = ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1]); g = lambda j: shade(0x7b8a68, 0.85 + 0.3 * rnd('sim', i, j))
        quad(k, 'wall', [(*a, t - 0.02), (*b, t - 0.02), (*m[1], t + 0.42), (*m[0], t + 0.42)], [g(0), g(1), g(2), g(3)] if False else g(0), (o[0], o[1], 1.5)); quad(k, 'wall', [(*m[0], t + 0.42), (*m[1], t + 0.42), (*c, t + 0.6)], g(1), (o[0], o[1], 3)); quad(k, 'wall', [(*a, t - 0.14), (*b, t - 0.14), (*b, t - 0.02), (*a, t - 0.02)], 0xd9d4cb, (*o, 0)); quad(k, 'wall', [(*a, t - 0.14), (*b, t - 0.14), (*c, t - 0.14)], 0xb5aca2, (0, 0, -1))
    g = k.ground(5.6, -10.9); [k.box('wall', 4.8 - 0.12 * i, 6.4 + 0.12 * i, -10.6 - 0.32 * i, -10.2, g - 0.4, 0.1 - 0.17 * i, shade(0xb3aaa2, 1 - 0.04 * i)) for i in range(3)]
    # its lean-to of glass on white posts, a stack of boards under a tarpaulin along its back
    a, b, r0, r1 = 0.0, 3.35, -0.25, 2.8; Q = [(a, r1, 2.5), (b, r1, 2.5), (b, r0, 2.92), (a, r0, 2.92)]; quad(k, 'clear', Q, 0xdfe6ea, (0, 0.14, 1)); quad(k, 'clear', [(p[0], p[1], p[2] - 0.012) for p in reversed(Q)], 0xd0d8dd, (0, -0.14, -1))
    for i in range(5): s = a + 0.04 + (b - a - 0.08) * i / 4; beam(k, 'wall', (s, r1, 2.46), (s, r0, 2.88), 0.05, 0.08, 0xf0eeea)
    for i in range(4): r = r0 + 0.05 + (r1 - r0 - 0.1) * i / 3; z = 2.92 - 0.42 * (r - r0) / (r1 - r0) - 0.05; beam(k, 'wall', (a, r, z), (b, r, z), 0.06, 0.07, 0xf0eeea)
    for s in (a + 0.05, (a + b) / 2, b - 0.05): post(k, 'wall', s, r1 - 0.05, k.ground(s, r1) - 0.3, 2.44, 0.09, 0xf0eeea)
    homes.slab(k, [(a, r1), (b, r1), (b, r0), (a, r0)], k.ground, 0xb3a89f, 0.06, seed='sil', w=0.7); g = k.ground(1.6, 1.3) + 0.06; k.box('wood', 0.9, 2.3, 0.9, 1.7, g + 0.7, g + 0.74, 0x9b7a66); [k.box('trim', s, s + 0.06, r, r + 0.06, g, g + 0.7, 0x7d5f52) for s in (0.95, 2.2) for r in (0.95, 1.6)]
    g = min(k.ground(7.6, -9.8), k.ground(12, -9.8)) + 0.05; n = 7; col = 0xa9b8a5
    for i in range(3): k.box('wood', 7.5, 12.2, -10.1 + 0.02 * i, -9.3, g + 0.17 * i, g + 0.16 + 0.17 * i, shade(0xb79a82, 0.92 + 0.12 * rnd('sit', i)))
    for i in range(n):
        a, b = 7.4 + 4.9 * i / n, 7.4 + 4.9 * (i + 1) / n; z = lambda j: g + 0.6 + 0.07 * rnd('siz', j); cc = shade(col, 0.88 + 0.24 * rnd('siy', i)); quad(k, 'wall', [(b, -10.2, z(i + 1)), (a, -10.2, z(i)), (a, -9.2, z(i) + 0.05), (b, -9.2, z(i + 1) + 0.05)], cc, (0, 0, 1))
        for r, o, e in ((-10.2, -1, 0), (-9.2, 1, 0.05)): quad(k, 'wall', [(a, r + 0.03 * o, g + 0.16 * rnd('sir', i, r)), (b, r + 0.03 * o, g + 0.16 * rnd('sir', i + 1, r)), (b, r, z(i + 1) + e), (a, r, z(i) + e)], shade(cc, 0.86), (0, o, 0))


# ------------------------------------------------------------------ behind them: the trampoline with its black net, bags of wood on their pallets
T_ = Lot(G, (-1815.7, -13306.0), (-1814.7, -13306.0), 22.5)
K_ = Lot(G, (-1824.1, -13301.5), (-1823.26, -13300.95), 22.5)


def batuut(k):
    R, n, h = 2.1, 24, k.ground(0, 0) + 0.8; bouncer(k, R, h, n, 6, 0x3d3c47)
    A, B = [[((R + 0.04) * math.cos(2 * math.pi * i / 12), (R + 0.04) * math.sin(2 * math.pi * i / 12), y) for i in range(12)] for y in (h + 0.02, h + 1.75)]
    for i in range(12): j = (i + 1) % 12; quad(k, 'clear', [A[i], A[j], B[j], B[i]], 0x3f3f49, (A[i][0] + A[j][0], A[i][1] + A[j][1], 0)); tube(k, [B[i], B[j]], 0.012, 0x33333c, 4)
    for i in range(0, 12, 2): tube(k, [(A[i][0], A[i][1], h - 0.6), (A[i][0] * 1.02, A[i][1] * 1.02, h + 1.8)], 0.024, 0x4a4a55, 5, 'wall')
    for i, (s, r) in enumerate(((3.1, 1.2), (2.9, 2.2), (2.2, 3.0))):                                       # (three old tyres round young bushes on the grass by it)
        g = k.ground(s, r); homes.turned(k, [(0.34, g - 0.02), (0.36, g + 0.08), (0.34, g + 0.18), (0.24, g + 0.2), (0.2, g + 0.12)], 12, 0x3a3940, s, r, to='wall')


def kotid(k):
    for i in range(4):
        a = 1.08 * i; g = k.ground(a + 0.5, 0.5); c = (0xc9666c, 0xd88a8c, 0xc9666c, 0xdca09c)[i]; h = 1.05 + 0.1 * rnd('kt', i)
        for s in (a + 0.04, a + 0.44, a + 0.86): k.box('wood', s, s + 0.1, 0.0, 1.0, g, g + 0.11, 0xa58c78)
        k.box('wood', a, a + 1.0, 0.0, 1.0, g + 0.11, g + 0.14, 0xb39a84)
        for j in range(7):                                                                             # (bags in seven layers, white ends to red print, slack at their corners)
            y = g + 0.14 + h * j / 7; d = 0.03 * rnd('kd', i, j); q = shade(c if (j + i) % 3 else 0xe6d9d6, 0.92 + 0.14 * rnd('kc', i, j)); k.box('wall', a + 0.02 + d, a + 0.98 - d, 0.02 + d, 0.98 - d, y + 0.008, y + h / 7, q)
        S.poly(k, [(a + 0.03, 0.03, g + 0.15 + h), (a + 0.97, 0.03, g + 0.15 + h), (a + 0.97, 0.97, g + 0.15 + h), (a + 0.03, 0.97, g + 0.15 + h)], 0xdedbdb, (0, 0, 1), 'wall')

UNITS = [unit('aste', C.at, aste, (7.0, -4.5, 3.0), (-4.5, 19, -13, 9)), unit('sinine', B.at, sinine, (6.0, -4.0, 3.0), (-1.5, 13, -12, 4)), unit('batuut', T_.at, batuut, (0.3, 0.3, 1.0), (-3, 4, -3, 4)), unit('kotid', K_.at, kotid, (2.1, 0.5, 0.6), (-1, 5.5, -1, 2))]

if __name__ == '__main__': S.main(UNITS, 'lm-aksipohi')
