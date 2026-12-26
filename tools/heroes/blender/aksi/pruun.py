"""The brown roofed house of Angerja tänav with its panels, its wing, its terrace, and the long barn and the shed beside it. kit.py says where the figures come from.

    /path/to/python-with-bpy tools/heroes/blender/aksi/pruun.py [--samples 48] [--only pruun]
"""
from kit import *                                                   # noqa: F401,F403
from kit import S, At, Face, Lot, Street, WHITE, beam, box4, chimney, dish, door, dormer, flight, four, gable, lamp, low, panels, patch, pitched, planks, plaster, post, quad, railing, rnd, shade, shed, shell, skylight, slope, top, tube, turned, under, unit, upright, wall, win      # noqa: E402

G = Street((-1757.0, -13238.0), 24.0)
TILE, TILEO, RENDER, RENDERO, FRAME = 0x875f56, 0x674b47, 0xeae5df, 0xd2cbc5, 0xefece7

# ------------------------------------------------------------------ the long barn
K = Lot(G, (-1761.7, -13238.0), (-1748.4, -13248.1), 24.4); h = K.h
SHEET, SHEETO = 0x948884, 0x6f6462


def pikk(k):
    y = gable(k, 0.3, 16.4, -8.1, 0.0, 2.64, 2.64, -4.1, 7.3, 'folds', over=0.3, eave=0.3, trim=0xb9b0a8, seed='pik', gutter=0x8b8684, col=SHEET, old=SHEETO, cols=0.42, amt=0.9); f_ = lambda r: 7.3 - (abs(r + 4.1)) * 1.1366
    white, foot, board = plaster(RENDER, RENDERO, 'pik', 0.9, 0.6, step=2.0), plaster(0x9d9793, 0x7d7774, 'pikf', 0.7, 0.2), upright(0x7d5a4e, 0x5f443c, 'pikb', 0.16)
    A = [(3.0, 4.0, 1.2, 2.0), (6.4, 7.4, 1.2, 2.0), (9.2, 10.2, 0.05, 2.05)]; f = Face((0.3, 0.0), (16.4, 0.0)); shell(k, f, y(0.0) + 0.03, white, foot, 0.35, A)
    for i, q in enumerate(A): door(k, f, q, 0x6d5048, 0xcfc8c0, 0.09, seed='pikd') if i == 2 else win(k, f, q, WHITE, None, us=2, seed=('pik', i), sill=0xb9b4b0)
    f = Face((16.4, 0.0), (16.4, -8.1)); B = [h(3.2, 4.1, 24.5, 26.6), h(5.7, 6.8, 25.9, 27.0)]; lo = under(y, f, -4.1); wall(k, f, 0, f.len, [(low(k, f), 0.35, foot), (0.35, 3.3, white), (3.3, 7.4, upright(0x5f4f4c, 0x4a3f40, 'pikn', 0.16))], B, lo); door(k, f, B[0], 0xc9c0b6, 0xb0a79e, 0.08, seed='pikn'); win(k, f, B[1], WHITE, None, us=2, seed='pikn', sill=0xb9b4b0)
    f = Face((16.4, -8.1), (0.3, -8.1)); C = [(2.4, 3.4, 1.2, 2.0), (6.0, 7.0, 1.2, 2.0), (11.0, 12.0, 1.2, 2.0)]; shell(k, f, y(-8.1) + 0.03, white, foot, 0.35, C); [win(k, f, q, WHITE, None, us=2, seed=('pikc', i), sill=0xb9b4b0) for i, q in enumerate(C)]
    f = Face((0.3, -8.1), (0.3, 0.0)); D = [h(2.6, 6.0, 24.45, 27.0), h(3.3, 4.8, 29.2, 30.0)]; lo = under(y, f, -4.1); wall(k, f, 0, f.len, [(low(k, f), 0.35, foot), (0.35, 2.7, white), (2.7, 7.4, board)], D, lo)
    door(k, f, D[0], 0x7a5648, 0x5f443c, 0.12, 0.12, 'pikg', leaves=2); door(k, f, D[1], 0xcdbfae, 0xb5a595, 0.07, 0.04, 'pikh', leaves=2, handle=0); f.block(k, 'wall', 0, f.len, 0.0, 0.05, 2.64, 2.78, 0x8d6a5c, 0.01)
    panels(k, [(0.75, -1.72, f_(-1.72)), (16.45, -1.72, f_(-1.72)), (16.45, -3.93, f_(-3.93)), (0.75, -3.93, f_(-3.93))], 15, 2, 'piks', 0.11)
    chimney(k, 12.6, -7.0, 0.5, 0.5, 3.2, 5.3, 0xa8705f, 0x8f8c8a)
    for i in range(4):                                                                                              # (a stack of boards under a blue sheet at its foot)
        g = k.ground(15.3, 0.7); k.box('wood', 14.4, 16.2, 0.25, 1.15, g + 0.16 * i, g + 0.15 + 0.16 * i, shade(0xb79a82, 0.9 + 0.2 * rnd('pw', i)))
    g = k.ground(15.3, 0.7) + 0.66; C_ = [(14.3, 0.15), (16.3, 0.15), (16.3, 1.25), (14.3, 1.25)]; quad(k, 'wall', [(*p, g + 0.03 * (i % 3)) for i, p in enumerate(C_)], 0x6088b0, (0, 0, 1))
    for i, (p, q) in enumerate(zip(C_, C_[1:] + C_[:1])): quad(k, 'wall', [(p[0], p[1], g - 0.32 - 0.08 * rnd('ps', i)), (q[0], q[1], g - 0.3 - 0.08 * rnd('pt', i)), (q[0], q[1], g + 0.03 * ((i + 1) % 4 % 3)), (p[0], p[1], g + 0.03 * (i % 3))], shade(0x6088b0, 0.86), ((p[0] + q[0]) / 2 - 15.3, (p[1] + q[1]) / 2 - 0.7, 0))


# ------------------------------------------------------------------ the shed at its end
M = Lot(G, (-1770.5, -13237.2), (-1764.5, -13241.9), 24.3)


def kuur(k):
    shed(k, [(7.75, -4.15, 2.43), (-0.15, -4.15, 2.43), (-0.15, 0.2, 2.92), (7.75, 0.2, 2.92)], 'eternit', 0.12, 0x77605a, col=0x8b8380, old=0x6a6462, seed='kuu', amt=1.0)
    lay, F = upright(0x82584b, 0x5d423b, 'kuu', 0.16, 0.24), box4(0.1, 7.5, -4.0, -0.1); roof = lambda r: 2.78 + 0.1126 * r; H = [(2.9, 3.75, 0.02, 1.95), (0.7, 1.4, 1.1, 1.7), (5.0, 7.0, 0.02, 2.0)]
    shell(k, F[0], roof(-0.1), lay, holes=H); shell(k, F[1], 2.8, lay, lo=under(roof, F[1])); shell(k, F[2], roof(-4.0), lay); shell(k, F[3], 2.8, lay, lo=under(roof, F[3]))
    f = F[0]; f.quad(k, 'wall', [(H[0][0], -0.3, 0), (H[0][1], -0.3, 0), (H[0][1], -0.3, 1.95), (H[0][0], -0.3, 1.95)], 0x2c2527); T.hollow(k, f, *H[0], 0.0, 0.3, 0x4d3a36); win(k, f, H[1], 0xb9aca2, None, us=2, seed='kuu'); door(k, f, H[2], 0x74503f, 0x5d423b, 0.08, seed='kuud', leaves=2)
    P = [(H[0][1] + 0.03, 0.02, 0.02), (H[0][1] + 0.75, 0.42, 0.02)]; q = Face(P[0][:2], P[1][:2]); [q.block(k, 'board', 0.13 * i, 0.13 * i + 0.12, -0.03, 0.0, 0.05, 1.9, shade(0x7d5548, 0.9 + 0.2 * rnd('kd', i)), 0.004) for i in range(6)]                 # (its door stands open)
    for i in range(6):
        for j in range(8): a = 0.5 + 0.13 * j - 0.02 * (i % 2); g = k.ground(0.9, 0.3); k.box('trim', a, a + 0.12, 0.05, 0.42, g + 0.13 * i, g + 0.125 + 0.13 * i, shade(0xb99a80, 0.75 + 0.4 * rnd('kp', i, j)))


# ------------------------------------------------------------------ the brown house: its tall roof with the panels, the balcony cut into it, the balcony at its end over a glazed porch, the terrace's roof
P = Lot(G, (-1747.6, -13217.2), (-1747.6 + 0.7855, -13217.2 - 0.619), 25.0); hp = P.h


def pruun(k):
    CUT = (5.2, 7.25, -3.65, 0.2); y = pitched(k, 0.0, 13.25, -11.3, 0.2, -5.65, 9.6, 2.3, 1.6, 'tiles', [CUT], (-9.7, -0.8, 0.7, 12.4), 0x6b4a42, seed='pru', col=TILE, old=TILEO, amt=0.6, gutter=0x6b5049, under_=0xb7a79a); Y = lambda r: y(r) + 0.14
    white, foot = plaster(RENDER, RENDERO, 'pru', 0.7, 0.5, step=2.2), plaster(0x9d9793, 0x7d7774, 'pruf', 0.7, 0.2)
    A = [(1.4, 3.2, 0.95, 2.25), (8.3, 10.1, 0.95, 2.25)]
    B = [(1.85, 3.0, 3.5, 5.05), (3.3, 4.45, 3.5, 5.05), (4.75, 5.9, 3.5, 5.05), (6.2, 7.35, 3.5, 5.05), (3.4, 4.4, 0.1, 2.2)]; C = [(1.0, 2.1, 1.1, 2.3)]
    D = [hp(4.4, 6.0, 30.0, 31.2, 1.7), hp(6.7, 7.9, 30.0, 31.2, 1.7), hp(6.9, 8.5, 26.9, 28.2, 1.7), hp(3.5, 5.1, 25.1, 27.6, 1.7)]
    F = four(k, 0.7, 12.4, -9.7, -0.8, y, white, (A, B, C, D), foot, 0.4, only=(1, 2, 3), kinks=(-5.65,))
    for s0, s1 in ((0.7, CUT[0]), (CUT[1], 12.4)): f = Face((s0, -0.8), (s1, -0.8)); shell(k, f, y(-0.8) + 0.03, white, foot, 0.4, [(q[0] - s0 + 0.7, q[1] - s0 + 0.7, *q[2:]) for q in A if s0 < q[0] + 0.7 < s1])
    for i, (f, H) in enumerate(zip(F, (A, B, C, D))):
        for j, q in enumerate(H):
            if (i, j) == (3, 3): door(k, f, q, 0x6d4a40, 0xb7a79a, 0.12, 0.12, 'prud', style='panel', leaves=2, glass=(0.2, 0.8, 0.5, 0.86)); lamp(k, f, q[1] + 0.35, 2.3); arch(k, f, q, 0xb7a79a); continue
            w = q[1] - q[0]; win(k, f, q, FRAME, None, deep=0.13, us=3 if w > 1.7 else 2 if w > 1.05 else 1, seed=('pru', i, j), sill=0xb0a59c)
    # the panels: right under the ridge, further down at its left, two over the right hand roof windows
    for (s0, s1, r0, r1), n, m in (((0.12, 13.12, -3.72, -5.5), 15, 4), ((0.12, 5.0, -1.72, -3.76), 6, 3), ((10.0, 12.6, -2.72, -3.72), 3, 2)): panels(k, patch([(0, 0.2, Y(0.2)), (1, 0.2, Y(0.2)), (1, -5.65, 9.6), (0, -5.65, 9.6)], s0, s1, r0, r1), n, m, ('prs', s0, r0), 0.1)
    for i, (s0, s1, r0, r1) in enumerate(((8.9, 9.9, -2.17, -2.95), (8.75, 9.7, -0.35, -1.25), (11.25, 12.2, -0.4, -1.25))): skylight(k, patch([(0, 0.2, Y(0.2)), (1, 0.2, Y(0.2)), (1, -5.65, 9.6), (0, -5.65, 9.6)], s0, s1, r0, r1), 0x6f5a55, ('prw', i))
    # the glass let into the roof, a hand deeper than the tiles, and the door in the recess under it with its wooden deck
    s0, s1, r0, r1 = CUT; m = -1.05; d = 0.26; f = Face((s0, m), (s1, m)); Z = lambda r: Y(r) - d; n = 1.3675
    quad(k, 'glass', [(s0, m, Z(m)), (s1, m, Z(m)), (s1, r0, Z(r0)), (s0, r0, Z(r0))], 0x9fb0c8, (0, n, 1))
    for s in (s0 + 0.05, s0 + 0.72, s1 - 0.72, s1 - 0.05): beam(k, 'wall', (s, m, Z(m) + 0.03), (s, r0, Z(r0) + 0.03), 0.09, 0.09, 0xe6e0d8)
    for u in (0.02, 0.36, 0.5, 0.98): r = m + (r0 - m) * u; beam(k, 'wall', (s0, r, Z(r) + 0.035), (s1, r, Z(r) + 0.035), 0.09, 0.09, 0xe6e0d8)
    for r in (m + (r0 - m) * 0.43,): quad(k, 'wall', [(s0 + 0.76, r + 0.16, Z(r + 0.16) + 0.04), (s1 - 0.76, r + 0.16, Z(r + 0.16) + 0.04), (s1 - 0.76, r - 0.16, Z(r - 0.16) + 0.04), (s0 + 0.76, r - 0.16, Z(r - 0.16) + 0.04)], 0xf0ece6, (0, n, 1))
    for s, o in ((s0, 1), (s1, -1)):
        for i in range(3): a, b = m + (r0 - m) * i / 3, m + (r0 - m) * (i + 1) / 3; quad(k, 'wall', [(s, a, Z(a)), (s, b, Z(b)), (s, b, Y(b)), (s, a, Y(a))], 0x6b4a42, (o, 0, 0))
        g = low(k, f); quad(k, 'wall', [(s, m, g), (s, -0.8, g), (s, -0.8, Y(-0.8)), (s, m, Y(m))], RENDER, (o, 0, 0)); quad(k, 'wall', [(s, -0.8, Y(-0.8) - 0.16), (s, r1, Y(r1) - 0.16), (s, r1, Y(r1)), (s, -0.8, Y(-0.8))], 0x6b4a42, (o, 0, 0))
    quad(k, 'wall', [(s0, r0, Z(r0)), (s1, r0, Z(r0)), (s1, r0, Y(r0)), (s0, r0, Y(r0))], 0x6b4a42, (0, 1, 0)); q = (0.35, 1.7, 0.4, 2.55); wall(k, f, 0, f.len, [(low(k, f), 0.35, foot), (0.35, Z(m), white)], [q]); door(k, f, q, 0xe2dcd4, 0xb7a79a, 0.08, seed='prc', leaves=2, glass=(0.1, 0.9, 0.12, 0.9)); lamp(k, f, 1.9, 2.3)
    P_ = [(s0 + 0.03, m), (s1 - 0.03, m), (s1 - 0.03, 1.15), (s0 + 0.03, 1.15)]; planks(k, P_, 0.37, 0xa88168, (1, 0), seed='prp', skirt=0.3); flight(k, (s0 + 0.35, 1.15, 0.37), (s0 + 0.35, 1.75, k.ground(s0 + 0.35, 1.8)), 1.3, 2, 0xa88168)
    # the roof's low corner that runs on past the gable
    shed(k, [(13.25, 0.2, 1.6), (14.4, 0.2, 1.6), (14.4, -2.1, Y(-2.1)), (13.25, -2.1, Y(-2.1))], 'tiles', 0.14, 0x6b4a42, seed='prl', col=TILE, old=TILEO, amt=0.6, sides=(1, 1, 1, 0)); post(k, 'wood', 14.2, -0.1, k.ground(14.2, -0.1) - 0.3, 1.6, 0.14, 0x7d5f52)
    # the balcony at its end, its breast hung with the roof's own tiles, the glazed porch under it
    a, b, r0, r1 = 12.4, 14.5, -9.4, -2.1; k.box('wall', a, b - 0.06, r0 + 0.06, r1 - 0.06, 3.1, 3.4, 0xb7a79a); k.box('wall', a, b - 0.2, r0 + 0.2, r1 - 0.2, 3.4, 3.44, 0x9b918c)
    for f in (Face((b, r1), (b, r0)), Face((a, r1), (b, r1)), Face((b, r0), (a, r0))):
        slope(k, [f.at(0, 0.03, 3.0), f.at(f.len, 0.03, 3.0), f.at(f.len, 0, 4.55), f.at(0, 0, 4.55)], 'tiles', f.out(0, 1, 0.02), ('prb', f.len), TILE, TILEO, amt=0.6); f.rect(k, 'wall', 0, f.len, 3.4, 4.55, -0.14, 0xd9d2cb) if False else quad(k, 'wall', [f.at(0, -0.14, 3.4), f.at(f.len, -0.14, 3.4), f.at(f.len, -0.14, 4.55), f.at(0, -0.14, 4.55)], RENDERO, f.out(0, -1, 0)); f.block(k, 'wall', -0.04, f.len + 0.04, -0.19, 0.06, 4.55, 4.61, 0x6b4a42, 0.01)
    for f, n in ((Face((b - 0.3, r1 - 0.2), (b - 0.3, r0 + 0.2)), 6), (Face((a, r1 - 0.2), (b - 0.3, r1 - 0.2)), 2), (Face((b - 0.3, r0 + 0.2), (a, r0 + 0.2)), 2)):
        g = low(k, f); wall(k, f, 0, f.len, [(g, 0.35, foot)]); win(k, f, (0, f.len, 0.35, 3.1), 0x54443f, None, deep=0.03, us=n, ys=(0.3,), seed=('prq', n, f.p[1]), edge=0.09, bar=0.08)
    # the terrace beside it under grey sheet on posts
    a, b, r0, r1 = 14.5, 18.7, -9.8, -1.5; shed(k, [(b, r1, 3.0), (b, r0, 3.0), (a, r0, 3.55), (a, r1, 3.55)], 'folds', 0.09, 0x7d6258, under=0xa08a7c, seed='prt', col=0xb6b2ae, old=0x8f8b8c, cols=0.6, gutter=0x8b898e)
    for r in [r0 + 0.2 + (r1 - r0 - 0.4) * i / 4 for i in range(5)]: post(k, 'wood', b - 0.2, r, k.ground(b - 0.2, r) - 0.3, 2.95, 0.14, 0x7d5f52); beam(k, 'wood', (a + 0.05, r, 3.36), (b - 0.05, r, 2.84), 0.08, 0.14, 0x8a6a5b)
    beam(k, 'wood', (b - 0.2, r0 + 0.1, 2.82), (b - 0.2, r1 - 0.1, 2.82), 0.12, 0.16, 0x7d5f52); homes.slab(k, [(a, r1), (b, r1), (b, r0), (a, r0)], k.ground, 0xb3a89f, 0.05, seed='prv', w=0.8)
    g = k.ground(16.6, -5.6) + 0.05; k.box('wood', 16.1, 17.0, -6.6, -4.6, g + 0.7, g + 0.75, 0x9b7a66); [k.box('trim', s, s + 0.07, r, r + 0.07, g, g + 0.7, 0x7d5f52) for s in (16.15, 16.88) for r in (-6.5, -4.77)]
    for s in (15.6, 17.15): k.box('wood', s, s + 0.32, -6.6, -4.6, g + 0.42, g + 0.46, 0x9b7a66); [k.box('trim', s + 0.03, s + 0.29, r, r + 0.06, g, g + 0.42, 0x7d5f52) for r in (-6.4, -4.86)]
    chimney(k, 3.6, -8.2, 0.75, 0.6, 5.6, 8.9, 0xe0dad3, 0x8f8c8a, to='wall'); tube(k, [(13.1, -5.65, 9.6), (13.1, -5.65, 11.7)], 0.02, 0x8b8b90, 5)
    tube(k, [(12.75, -5.65, 11.45), (13.45, -5.65, 11.45)], 0.01, 0x9a9aa0, 4); tube(k, [(12.85, -5.65, 11.2), (13.35, -5.65, 11.2)], 0.01, 0x9a9aa0, 4)


def arch(k, f, h_, col):
    """A flat arch of plaster over an opening."""
    a, b, y1 = h_[0] - 0.12, h_[1] + 0.12, h_[3] + 0.12; n = 8; m, l = (a + b) / 2, (b - a) / 2
    p = [(m + l * math.cos(math.pi * i / n), y1 + 0.32 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i in range(n): f.quad(k, 'wall', [(m, 0.03, y1), (p[i][0], 0.03, p[i][1]), (p[i + 1][0], 0.03, p[i + 1][1])], col); f.quad(k, 'wall', [(p[i][0], 0.0, p[i][1]), (p[i + 1][0], 0.0, p[i + 1][1]), (p[i + 1][0], 0.03, p[i + 1][1]), (p[i][0], 0.03, p[i][1])], shade(col, 0.9), (p[i][0] - m, 0, 0.6))


# ------------------------------------------------------------------ its wing towards the street, and the garden wall from it to the barn
W = Lot(G, (-1757.9, -13232.8), (-1757.9 + 0.619, -13232.8 + 0.7855), 25.0)


def tiib(k):
    y = gable(k, 0.3, 11.35, -7.55, -0.3, 2.606, 2.606, -3.925, 7.5, 'tiles', eave=0.3, thick=0.13, trim=0x6b4a42, under=0xb7a79a, seed='tii', gutter=0x6b5049, ends=(True, False), ov=(0.3, 0.0), col=TILE, old=TILEO, amt=0.6); Y = lambda r: y(r) + 0.13
    white, foot = plaster(RENDER, RENDERO, 'tii', 0.7, 0.5, step=2.2), plaster(0x9d9793, 0x7d7774, 'tiif', 0.7, 0.2); E_ = 9.0
    f = Face((0.3, -0.3), (E_, -0.3)); A = [(0.9, 2.2, 0.95, 2.15), (4.9, 6.2, 0.95, 2.15)]; shell(k, f, y(-0.3) + 0.03, white, foot, 0.4, A); [win(k, f, q, FRAME, None, deep=0.12, us=2, seed=('ti', i), sill=0xb0a59c) for i, q in enumerate(A)]
    f = Face((E_, -7.55), (0.3, -7.55)); C = [(1.6, 2.9, 0.95, 2.15), (4.6, 5.9, 0.95, 2.15)]; shell(k, f, y(-7.55) + 0.03, white, foot, 0.4, C); [win(k, f, q, FRAME, None, deep=0.12, us=2, seed=('tj', i), sill=0xb0a59c) for i, q in enumerate(C)]
    f = Face((0.3, -7.55), (0.3, -0.3)); D = [(2.95, 4.3, 3.75, 5.2), (1.2, 2.5, 0.95, 2.25), (4.75, 6.05, 0.95, 2.25)]; shell(k, f, 7.5, white, foot, 0.4, D, under(y, f, -3.925)); [win(k, f, q, FRAME, None, deep=0.12, us=2, seed=('tk', i), sill=0xb0a59c) for i, q in enumerate(D)]
    dormer(k, Y, 3.2, 4.6, -0.9, -2.246, 4.9, 5.24, white, (0.22, 1.18, 3.72, 4.6), RENDER, 'tiles', trim=0x6b4a42, col=TILE, old=TILEO, amt=0.6)
    chimney(k, 6.3, -0.75, 0.55, 0.55, 2.5, 6.6, 0xa39a96, 0x7d7a80, to='wall'); chimney(k, 2.4, -4.1, 0.5, 0.45, 6.9, 8.3, 0xe0dad3, 0x8f8c8a, to='wall'); dish(k, (0.12, -7.35, 3.05), (-0.75, -0.6, 0.35))
    q = [(-6.45, -0.02), (0.3, -0.02)]; f = Face((-6.45, 0.05), (0.3, 0.05)); u = Face((0.3, -0.17), (-6.45, -0.17)); n = 4                                                  # (the garden wall, its coping, stepped with the ground)
    for i in range(n):
        a, b = f.len * i / n, f.len * (i + 1) / n; g = min(k.ground(*f.at(a, 0, 0)[:2]), k.ground(*f.at(b, 0, 0)[:2])); t = max(k.ground(*f.at(a, 0, 0)[:2]), k.ground(*f.at(b, 0, 0)[:2])) + 1.95
        if i == 2: door(k, f, (a + 0.3, a + 1.25, t - 1.95, t - 0.1), 0x7d5f52, 0xb7a79a, 0.08, 0.06, 'tw'); wall(k, f, a, b, [(g - 0.4, t, white)], [(a + 0.3, a + 1.25, t - 1.95, t - 0.1)])
        else: wall(k, f, a, b, [(g - 0.4, t, white)])
        wall(k, u, f.len - b, f.len - a, [(g - 0.4, t, white)]); f.block(k, 'wall', a - 0.02, b + 0.02, -0.28, 0.06, t, t + 0.07, 0x8d5a4c, 0.012); f.block(k, 'wall', a - 0.02, b + 0.02, -0.28, -0.22, t, t + 0.07, 0x8d5a4c, 0.0)
        for s, o in ((a, -1), (b, 1)): f.quad(k, 'wall', [(s, 0, t - 0.4), (s, -0.22, t - 0.4), (s, -0.22, t), (s, 0, t)], RENDERO, (o, 0, 0))


UNITS = [unit('pikk', K.at, pikk, (8.35, -4.0, 3.2), (-1, 18, -10, 2.5)), unit('kuur', M.at, kuur, (3.8, -2.0, 1.4), (-1, 9, -5.5, 1.5)), unit('pruun', P.at, pruun, (9.0, -5.0, 4.0), (-1, 20, -12.5, 2)), unit('tiib', W.at, tiib, (2.4, -3.7, 3.4), (-7.5, 9, -9, 1.5))]

if __name__ == '__main__': S.main(UNITS, 'lm-aksipruun')
