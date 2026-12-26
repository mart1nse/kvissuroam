"""The cream house west of Angerja tänav, with its wing and its terrace on arches. kit.py says where the figures come from.

    /path/to/python-with-bpy tools/heroes/blender/aksi/laane.py [--samples 48]
"""
from kit import *                                                   # noqa: F401,F403
from kit import S, At, Face, Lot, Street, WHITE, beam, box4, chimney, dish, door, flight, lamp, low, patch, pitched, planks, plaster, post, quad, railing, rnd, shade, shed, shell, slope, top, tube, turned, under, unit, wall, win      # noqa: E402

G = Street((-1800.0, -13225.0), 24.0)
L = Lot(G, (-1804.8, -13215.8), (-1804.8 + 0.763, -13215.8 - 0.647), 24.2); h = L.h
CREAM, CREAMO, FELT, FELTO, BROWN, EDGE = 0xefe8d8, 0xd6cdbd, 0x65555a, 0x4b3f45, 0x7d5c4a, 0xd9d2c8


def maja(k):
    y = pitched(k, 0.0, 8.2, -18.5, 0.0, -6.7, 7.0, 4.0, 5.2, 'felt', (), (-17.9, -0.35, 0.3, 7.6), EDGE, 0.16, 0.2, 'laa', gutter=0x8b8684, col=FELT, old=FELTO, amt=0.7)
    white, foot = plaster(CREAM, CREAMO, 'laa', 0.8, 0.4, step=2.2), plaster(0xb5aca2, 0x8f8780, 'laaf', 0.8, 0.2)
    f = Face((0.3, -0.35), (7.6, -0.35)); A = [(5.75, 6.65, 1.4, 2.8), (1.6, 2.1, 0.7, 1.05), (3.0, 3.5, 0.7, 1.05)]; shell(k, f, y(-0.35) + 0.03, white, foot, 0.35, A)
    win(k, f, A[0], BROWN, None, us=1, ys=(0.6,), seed='la0', sill=0xb0a9a0); [win(k, f, q, WHITE, None, us=1, seed=('laz', i), sill=0xb0a9a0) for i, q in enumerate(A[1:])]
    f.block(k, 'wall', f.len - 0.32, f.len + 0.02, 0.0, 0.42, low(k, f), y(-0.35) - 0.25, 0xf2ece0, 0.01)                                                              # (the white fin at its right hand corner)
    f = Face((7.6, -0.35), (7.6, -11.3)); B = [h(7.2, 9.2, 27.4, 28.5), h(2.8, 3.55, 24.75, 25.6), h(3.85, 4.6, 24.75, 25.6), h(7.3, 8.1, 24.6, 25.6), h(8.4, 9.2, 24.6, 25.6)]
    shell(k, f, 7.0, white, foot, 0.35, B, under(y, f, -6.7)); [win(k, f, q, WHITE, 0xf6f2ea, 0.09, us=2 if i == 0 else 1, seed=('lab', i), sill=0xb0a9a0) for i, q in enumerate(B)]
    for p, q in (((7.6, -11.3), (6.2, -11.3)), ((6.2, -13.1), (7.6, -13.1))): u = Face(p, q); shell(k, u, y(p[1]) + 0.05, white, foot, 0.35)
    f = Face((6.2, -11.3), (6.2, -13.1)); D = [(0.45, 1.4, 0.35, 2.45)]; shell(k, f, 6.0, white, foot, 0.3, D, under(y, f)); door(k, f, D[0], 0x4f3c36, 0xb5a79a, 0.08, 0.1, 'lad', glass=(0.2, 0.8, 0.55, 0.88)); lamp(k, f, 0.25, 2.3)
    for i in range(3): k.box('wall', 6.2, 7.75 + 0.3 * i, -12.95, -11.45, k.ground(7.6, -12.2) - 0.4, 0.33 - 0.15 * i, shade(0xaaa19a, 1 - 0.04 * i))
    shed(k, [(8.55, -13.25, 2.62), (8.55, -11.15, 2.62), (6.9, -11.15, 3.05), (6.9, -13.25, 3.05)], 'felt', 0.12, BROWN, seed='lap', col=FELT, old=FELTO); [post(k, 'wood', 8.42, r, k.ground(8.4, r) - 0.3, 2.6, 0.11, BROWN) for r in (-13.1, -11.3)]
    f = Face((7.6, -13.1), (7.6, -17.9)); B = [(1.0, 3.0, 3.35, 4.6)]; B = [(1.0, 3.0, 2.35, 3.55)]; shell(k, f, 6.0, white, foot, 0.35, B, under(y, f)); win(k, f, B[0], WHITE, 0xf6f2ea, 0.09, us=(0.3, 0.7), seed='lae', sill=0xb0a9a0)
    f = Face((7.6, -17.9), (0.3, -17.9)); C = [(1.2, 2.7, 1.1, 2.4), (4.4, 5.9, 1.1, 2.4)]; shell(k, f, y(-17.9) + 0.03, white, foot, 0.35, C); [win(k, f, q, WHITE, None, us=2, seed=('lac', i), sill=0xb0a9a0) for i, q in enumerate(C)]
    f = Face((0.3, -17.9), (0.3, -0.35)); W = f.len - 9.1 + 0.35; D = [(W + 0.8, W + 2.6, 4.75, 5.75), (W + 3.6, W + 4.6, 2.82, 4.95), (W + 5.6, W + 7.0, 3.55, 4.8), (W + 1.6, W + 2.5, 0.35, 2.35), (W + 4.4, W + 6.4, 0.9, 2.2)]
    shell(k, f, 7.0, white, foot, 0.35, D, under(y, f, -6.7)); win(k, f, D[0], BROWN, None, us=2, seed='lw0', sill=0xb0a9a0); door(k, f, D[1], WHITE, None, 0.08, seed='lw1', glass=(0.12, 0.88, 0.1, 0.9)); win(k, f, D[2], WHITE, None, us=2, seed='lw2', sill=0xb0a9a0); door(k, f, D[3], BROWN, None, 0.08, seed='lw3'); win(k, f, D[4], WHITE, None, us=2, seed='lw4', sill=0xb0a9a0)
    chimney(k, 4.4, -8.2, 0.62, 2.1, 6.2, 7.7, 0xcbbcae, 0x9b938d, to='wall'); chimney(k, 3.05, -14.5, 0.85, 0.85, 4.6, 6.0, 0xcbbcae, 0x9b938d, to='wall')
    for i in range(4): k.box('trim', 4.24, 4.56, -9.05 + 0.48 * i, -8.78 + 0.48 * i, 7.7, 7.75, 0x2a2628)
    tube(k, [(4.4, -7.0, 7.7), (4.4, -7.0, 9.1)], 0.018, 0x9a9aa0, 5)
    for i, w in enumerate((0.42, 0.34, 0.28)): tube(k, [(4.4 - w, -7.0, 9.0 - 0.22 * i), (4.4 + w, -7.0, 9.0 - 0.22 * i)], 0.01, 0xa9a9ae, 4)
    # the terrace on arches of boards on its south western side
    a, r0, r1, t = -2.2, -8.7, -0.9, 2.8; planks(k, [(a, r0), (0.3, r0), (0.3, r1), (a, r1)], t, 0x9d7a64, (0, 1), seed='lat', skirt=0.2); railing(k, [(0.25, r1 + 0.03), (a + 0.05, r1 + 0.03), (a + 0.05, r0 + 0.05)], t, 0xb08d70, 1.0, 1.3, (0.25, 0.45, 0.65, 0.82), seed='lar')
    for f, n in ((Face((a, r0), (a, r1)), 3), (Face((a, r1), (0.3, r1)), 1)):
        for i in range(n + 1): s, r, _ = f.at(f.len * i / n, -0.1, 0); post(k, 'wood', s, r, k.ground(s, r) - 0.3, t - 0.16, 0.18, 0x94705b)
        for i in range(n):
            u, v = f.len * i / n + 0.09, f.len * (i + 1) / n - 0.09; c, w, m = (u + v) / 2, (v - u) / 2, 8; z = lambda x: 1.55 + 0.98 * math.sqrt(max(0, 1 - ((x - c) / w) ** 2))
            for j in range(m):
                x0, x1 = u + (v - u) * j / m, u + (v - u) * (j + 1) / m; col = shade(0xb08d70, 0.94 + 0.12 * rnd('laq', i, j)); f.quad(k, 'board', [(x0, 0.0, z(x0)), (x1, 0.0, z(x1)), (x1, 0.0, t - 0.17), (x0, 0.0, t - 0.17)], col); f.quad(k, 'board', [(x1, -0.08, z(x1)), (x0, -0.08, z(x0)), (x0, -0.08, t - 0.17), (x1, -0.08, t - 0.17)], shade(col, 0.8), f.out(0, -1, 0))
                f.quad(k, 'wood', [(x0, 0.0, z(x0)), (x1, 0.0, z(x1)), (x1, -0.08, z(x1)), (x0, -0.08, z(x0))], shade(col, 0.75), f.out(0, 0, -1))
    dish(k, (0.1, -9.6, 5.35), (-0.6, 0.7, 0.35))
    g = lambda s, r: k.ground(s, r) + 0.04; homes.slab(k, [(-6.2, 2.2), (0.3, 1.2), (0.3, -8.9), (-6.2, -8.9)], k.ground, 0xb3a79e, 0.04, seed='las', w=0.9); homes.slab(k, [(4.4, 5.2), (7.4, 5.2), (7.4, -0.3), (4.4, -0.3)], k.ground, 0xb0a49b, 0.05, seed='lav', w=1.0)
    x = 1.4; k.box('wood', -4.9, -3.9, -5.2, -3.5, g(-4.4, -4.4) + 0.7, g(-4.4, -4.4) + 0.74, 0xa07a62); [k.box('trim', s, s + 0.06, r, r + 0.06, g(-4.4, -4.4), g(-4.4, -4.4) + 0.7, 0x7d5f52) for s in (-4.86, -4.0) for r in (-5.15, -3.6)]
    for s in (-5.45, -3.65): k.box('wood', s, s + 0.3, -5.1, -3.6, g(-4.4, -4.4) + 0.41, g(-4.4, -4.4) + 0.45, 0xa07a62); [k.box('trim', s + 0.03, s + 0.27, r, r + 0.05, g(-4.4, -4.4), g(-4.4, -4.4) + 0.41, 0x7d5f52) for r in (-4.95, -3.8)]


def tiib(k):
    y = pitched(k, -6.5, 0.32, -17.0, -9.1, -13.9, 5.1, 4.4, 4.1, 'felt', (), (-16.7, -9.4, -6.2, 0.3), EDGE, 0.16, 0.2, 'lat', ends=(True, False), gutter=0x8b8684, col=FELT, old=FELTO, amt=0.7)
    white, foot = plaster(CREAM, CREAMO, 'lat', 0.8, 0.4, step=2.2), plaster(0xb5aca2, 0x8f8780, 'latf', 0.8, 0.2)
    f = Face((-6.2, -9.4), (0.3, -9.4)); A = [(2.3, 3.7, 2.55, 3.65), (4.6, 5.5, 0.2, 2.25)]; shell(k, f, y(-9.4) + 0.03, white, foot, 0.35, A); win(k, f, A[0], WHITE, 0xf6f2ea, 0.09, us=2, seed='lta', sill=0xb0a9a0); door(k, f, A[1], BROWN, 0xd9d0c2, 0.09, seed='ltd', glass=(0.2, 0.8, 0.5, 0.86))
    f = Face((0.3, -16.7), (-6.2, -16.7)); C = [(1.4, 2.8, 1.9, 3.1), (4.0, 5.2, 1.9, 3.1)]; shell(k, f, y(-16.7) + 0.03, white, foot, 0.35, C); [win(k, f, q, WHITE, None, us=2, seed=('ltc', i), sill=0xb0a9a0) for i, q in enumerate(C)]
    f = Face((-6.2, -16.7), (-6.2, -9.4)); D = [(1.7, 3.1, 2.1, 2.9), (4.6, 5.9, 1.9, 3.1)]; shell(k, f, 5.1, white, foot, 0.35, D, under(y, f, -13.9)); [win(k, f, q, WHITE, None, us=2, seed=('ltd', i), sill=0xb0a9a0) for i, q in enumerate(D)]


# ------------------------------------------------------------------ in its garden: sheets on a line; and the blue letter box at the gate by the bend
D = Lot(G, (-1823.0, -13238.8), (-1822.33, -13238.06), 22.8)


def aed(k):
    g0, g1 = k.ground(-5.0, 0), k.ground(0.4, 0); L = 5.4; y = lambda s: (g0 if s < -2.5 else g1) + 1.75
    for s, g in ((-5.0, g0), (0.4, g1)): tube(k, [(s, 0, g - 0.2), (s, 0, g + 1.85)], 0.035, 0xb9bcc4, 6, 'wall'); tube(k, [(s, -0.45, g + 1.8), (s, 0.45, g + 1.8)], 0.022, 0xb9bcc4, 5, 'wall')
    for r in (-0.4, 0.0, 0.4): tube(k, [(-5.0, r, g0 + 1.8), (-2.3, r, (g0 + g1) / 2 + 1.72), (0.4, r, g1 + 1.8)], 0.006, 0xe9e6e2, 3)
    top_ = lambda s: (g0 + 1.8) + (g1 - g0) * (s + 5.0) / 5.4 - 0.08 * (1 - ((s + 2.3) / 2.7) ** 2)
    for i, (a, b, h, c) in enumerate(((-4.6, -2.95, 1.25, 0xc6d4ea), (-2.85, -1.1, 1.3, 0xd2dcee), (-1.0, -0.1, 0.75, 0xe9e4e0))):
        n = 6; P = lambda j, u: (a + (b - a) * j / n, 0.4 * (i - 1) + (0.03 + 0.05 * u) * math.sin(j * 1.9 + i), top_(a + (b - a) * j / n) - h * u)
        for j in range(n):
            for u in (0, 1):
                q = [P(j, (u + 1) / 2), P(j + 1, (u + 1) / 2), P(j + 1, u / 2), P(j, u / 2)]; quad(k, 'wall', q, shade(c, 0.94 + 0.1 * rnd('sht', i, j)), (0, 1, 0)); quad(k, 'wall', [(p[0], p[1] - 0.012, p[2]) for p in q], shade(c, 0.86), (0, -1, 0))


M = Lot(G, (-1798.2, -13260.8), (-1797.9, -13261.75), 23.0)


def kast(k):
    g = k.ground(0, 0); post(k, 'wood', 0, 0, g - 0.3, g + 1.0, 0.08, 0x8a7360); k.box('wood', -0.18, 0.18, -0.05, 0.05, g + 0.9, g + 0.98, 0x8a7360); W, H = 0.2, 0.2; n = 8; blue = 0x5d86ad
    arc = [(-W / 2 * math.cos(math.pi * i / n), g + 0.98 + H + W / 2 * math.sin(math.pi * i / n)) for i in range(n + 1)]; P = [(-W / 2, g + 0.98)] + arc + [(W / 2, g + 0.98)]
    for (a, y), (b, z) in zip(P, P[1:]): quad(k, 'trim', [(-0.23, a, y), (0.23, a, y), (0.23, b, z), (-0.23, b, z)], blue, (0, a + b, max(0.0, (y + z) / 2 - g - 1.2) * 4 + 0.001))
    for s, o in ((-0.23, -1), (0.23, 1)): S.poly(k, [(s, a, y) for a, y in P], shade(blue, 0.85), (o, 0, 0), 'trim')
    k.box('trim', 0.232, 0.24, -0.06, 0.06, g + 1.2, g + 1.22, 0xe9ecef); k.box('trim', -0.05, 0.05, W / 2, W / 2 + 0.012, g + 1.05, g + 1.22, 0xc9545a)

UNITS = [unit('maja', L.at, maja, (3.0, -8.5, 3.2), (-7, 13, -19.5, 6)), unit('tiib', L.at, tiib, (-3.0, -13.0, 2.4), (-8, 1, -18, -8)), unit('aed', D.at, aed, (-2.3, 0.0, 1.0), (-6, 1.5, -1.5, 1.5)), unit('kast', M.at, kast, (0.0, 0.0, 0.7), (-1, 1, -1, 1))]

if __name__ == '__main__': S.main(UNITS, 'lm-aksilaane')
