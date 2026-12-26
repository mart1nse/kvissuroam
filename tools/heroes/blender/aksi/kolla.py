"""The houses by the bend of Angerja tänav, where the jogger and the two boys turn: the yellow one with its dormers, the white one with the brown
roof and its deck, the grey one, the garage with solar panels before it, and the new white house on the corner. kit.py says where the figures come from.

    /path/to/python-with-bpy tools/heroes/blender/aksi/kolla.py [--samples 48] [--only kollane]
"""
from kit import *                                                   # noqa: F401,F403
from kit import S, Face, Lot, Street, WHITE, beam, chimney, convex, door, dormer, flight, four, gable, lamp, lap, low, on, patch, planks, plaster, post, railing, sheet, shell, shutters, skylight, slope, spout, trough, tube, turned, under, unit, upright, win      # noqa: E402

G = Street((-1762.0, -13280.0))
CREAM, CREAMO, BELT, PALE, MAUVE = 0xf4eab2, 0xe2d397, 0xf0ede6, 0xd6d4d2, 0x8d7680

# ------------------------------------------------------------------ the yellow house
K = Lot(G, (-1783.0, -13259.1), (-1773.4, -13264.1), 23.6); h = K.h


def kollane(k):
    y = gable(k, 0.35, 10.45, -8.75, -0.35, 3.79, 3.79, -4.55, 9.7, 'folds', over=0.35, eave=0.36, trim=BELT, seed='kol', gutter=0xe2ded8, col=PALE, old=0xa9a4a2, cols=0.42, amt=0.6)
    boards = lap(CREAM, CREAMO, 'kol', 0.17, 0.05, 'render', 0.5); foot = plaster(0xa59c94, 0x7f766e, 'kolf', 0.7, 0.2)
    A = [h(2.2, 3.3, 24.9, 26.3, 0.35), h(6.5, 8.3, 24.9, 26.3, 0.35)]
    B = [h(4.0, 4.9, 28.4, 29.9, 0.35), h(5.3, 6.1, 26.2, 27.2, 0.35), h(6.2, 7.0, 26.2, 27.2, 0.35), h(7.1, 7.9, 26.2, 27.2, 0.35)]
    C = [h(2.0, 3.2, 25.0, 26.3, 0.35), h(7.2, 8.4, 25.0, 26.3, 0.35), (4.9, 5.85, 0.35, 2.45)]
    D = [h(4.3, 5.4, 28.7, 29.9, 0.35), h(2.4, 3.3, 25.1, 26.4, 0.35), h(6.7, 7.6, 25.5, 26.5, 0.35)]
    F = four(k, 0.35, 10.45, -8.75, -0.35, y, boards, (A, B, C, D), foot, 0.4, kinks=(-4.55,))
    for i, (f, H) in enumerate(zip(F, (A, B, C, D))):
        for j, q in enumerate(H):
            if q[3] - q[2] > 2: door(k, f, q, 0x7d5f58, BELT, 0.1, seed='kolb', style='panel', glass=(0.25, 0.75, 0.55, 0.85)); lamp(k, f, q[1] + 0.35, q[3] - 0.1); continue
            win(k, f, q, WHITE, BELT, 0.1, us=3 if q[1] - q[0] > 1.5 else 2 if q[1] - q[0] > 0.95 else 1, ys=(0.68,) if q[1] - q[0] > 0.95 else (), seed=('kol', i, j), sill=0xb9b4b0)
        if i % 2: f.block(k, 'wall', 0.02, f.len - 0.02, 0.0, 0.04, 3.62, 3.82, BELT, 0.008)                                              # (the white board between its two storeys)
        for s in (0.0, f.len - 0.11): f.block(k, 'wall', s, s + 0.11, 0, 0.035, 0.38, y(f.at(s, 0, 0)[1]) - 0.02 if not i % 2 else 3.8, BELT, 0.006, flat=True)
    f = F[1]; shutters(k, f, B[0], 0.4, MAUVE); [f.rect(k, 'board', a, b, B[1][2] - 0.02, B[1][3] + 0.02, 0.012, MAUVE) for a, b in ((B[1][1] + 0.09, B[2][0] - 0.09), (B[2][1] + 0.09, B[3][0] - 0.09)) if b > a]
    for w, r in ((1, -0.35), (-1, -8.75)):
        dormer(k, y, 3.3, 7.2, r, r - 2.5 * w, 6.05, 7.25, lap(CREAM, CREAMO, ('kold', w), 0.17, 0.05, 'render', 0.5), (1.2, 2.6, 4.15, 5.3), CREAM, col=0x9b8a84, old=0x6f605c, cols=0.42, trim=BELT, amt=1.0,
               window=lambda f, w=w: win(k, f, (1.2, 2.6, 4.15, 5.3), WHITE, BELT, 0.09, us=4, ys=(), seed=('kolw', w), sill=0xb9b4b0))
    # the lean-to at its north eastern end: open to the garden, firewood inside
    a, b, e = 0.0, 4.7, 1.3; g = low(k, f) + 0.3
    P = lambda s, d, yy: f.at(s, d, yy); shed(k, [P(a, e + 0.15, 1.06), P(b, e + 0.15, 1.06), P(b, 0.0, 1.95), P(a, 0.0, 1.95)], 'folds', 0.09, BELT, col=0x8d8086, old=0x6d6066, cols=0.42, sides=(1, 1, 0, 1), seed='kolv')
    q = Face(P(a, e, 0)[:2], P(b, e, 0)[:2]); wall(k, q, 0, q.len, [(g - 0.3, 1.1, lap(CREAM, CREAMO, 'kolv', 0.17, 0.05, 'render', 0.5))]); q = Face(P(a, 0, 0)[:2], P(a, e, 0)[:2]); quad(k, 'wall', [(*P(a, 0, 0)[:2], g - 0.3), (*P(a, e, 0)[:2], g - 0.3), (*P(a, e, 0)[:2], 1.0), (*P(a, 0, 0)[:2], 1.85)], CREAM, q.out(0, 1, 0))
    for yy in range(5):
        for i in range(9): r_ = 0.05 + 0.13 * i; p = P(b - 0.1, r_ + 0.04, 0); k.box('trim', p[0] - 0.06, p[0] + 0.06, p[1] - 0.06, p[1] + 0.06, g + 0.14 * yy, g + 0.13 + 0.14 * yy, shade(0xb08c70, 0.8 + 0.35 * rnd('kolp', yy, i)))
    chimney(k, 6.42, -4.38, 1.1, 0.5, 9.2, 10.3, 0xbfa79b, 0x9d9894); [k.box('trim', 6.05 + 0.25 * i, 6.17 + 0.25 * i, -4.46, -4.3, 10.3, 10.315, 0x2f2a2c) for i in range(4)]
    for s, r, w in ((0.4, 0.07, 1), (10.4, 0.07, 1), (0.4, -9.17, -1), (10.4, -9.17, -1)): spout(k, s, r, 3.28, low(k, F[0 if w > 0 else 2]) + 0.35, 0xe2ded8, (s, (-0.35 if w > 0 else -8.75) + 0.06 * w), (0, w))
    tube(k, [(8.6, -4.55, 9.7), (8.6, -4.55, 11.6)], 0.018, 0x8b8b90, 5); [beam(k, 'trim', (8.6 - 0.4 + 0.05 * i, -4.55, 10.9 + 0.17 * i), (8.6 + 0.4 - 0.05 * i, -4.55, 10.9 + 0.17 * i), 0.012, 0.012, 0x9a9aa0) for i in range(4)]


# ------------------------------------------------------------------ the white house with the brown roof, its deck
V = Lot(G, (-1767.0, -13288.0), (-1756.7, -13279.0), 23.3); hv = V.h
BROWN, BROWNO, DECK = 0x62504c, 0x4d4040, 0x8f6252


def valge(k):
    y = gable(k, 0.3, 13.4, -8.7, -0.3, 3.38, 3.38, -4.5, 5.9, 'tiles', over=0.3, eave=0.3, trim=WHITE, seed='val', gutter=0x5b4440, col=BROWN, old=BROWNO, amt=0.5)
    skin = lap(0xeae6e0, 0xd5cfc8, 'val', 0.17, 0.05, 'render', 0.5); foot = plaster(0x9d9793, 0x7d7774, 'valf', 0.7, 0.2)
    A = [hv(3.5, 4.4, 24.5, 25.6), hv(5.8, 6.4, 24.6, 25.6), hv(8.9, 9.8, 23.6, 25.7), hv(11.4, 12.6, 24.9, 26.1)]; B = [hv(3.6, 4.6, 24.8, 26.4), hv(4.9, 6.0, 24.8, 26.4)]
    C = [hv(3.6, 5.1, 25.2, 26.35), hv(6.9, 7.7, 25.1, 26.35), hv(10.2, 11.6, 25.0, 26.3), hv(5.6, 6.6, 24.0, 25.9)]; D = [hv(3.7, 4.9, 24.9, 26.2)]
    F = four(k, 0.3, 13.4, -8.7, -0.3, y, skin, (A, B, C, D), foot, 0.35, kinks=(-4.5,))
    for i, (f, H) in enumerate(zip(F, (A, B, C, D))):
        for j, q in enumerate(H):
            if (i, j) in ((0, 2), (2, 3)): door(k, f, q, 0xb2504a if i == 0 else 0xded9d2, WHITE, 0.1, seed=('vald', i), style='panel', glass=(0.2, 0.8, 0.5, 0.88)); lamp(k, f, q[1] + 0.35, q[3] - 0.15); continue
            win(k, f, q, WHITE, 0xf0ede8, 0.09, us=2 if q[1] - q[0] > 0.95 else 1, seed=('val', i, j), sill=0xb9b4b0)
        for s in (0.0, f.len - 0.12): f.block(k, 'wall', s, s + 0.12, 0, 0.035, 0.33, y(f.at(s, 0, 0)[1]) - 0.02, 0xf0ede8, 0.006, flat=True)
        if i % 2: q = f.len / 2; f.block(k, 'trim', q - 0.25, q + 0.25, 0.0, 0.03, 4.25, 4.6, 0xb9b4b0, 0.006); [f.block(k, 'trim', q - 0.21, q + 0.21, 0.03, 0.045, 4.3 + 0.07 * n, 4.34 + 0.07 * n, 0x9a9592, 0.0) for n in range(4)]
    # the narrow deck before its door and the wide one at its end, on posts where the ground falls
    y0 = 0.3; P, Q = [(8.4, -0.3), (13.4, -0.3), (13.4, 1.2), (8.4, 1.2)], [(13.4, -7.2), (16.0, -7.2), (16.0, 1.2), (13.4, 1.2)]
    planks(k, P, y0, DECK, (1, 0), seed='vp'); planks(k, Q, y0, DECK, (0, 1), seed='vq')
    for p, q in (((8.4, 1.2), (16.0, 1.2)), ((16.0, 1.2), (16.0, -7.2)), ((8.4, -0.3), (8.4, 1.2)), ((16.0, -7.2), (13.4, -7.2))): beam(k, 'wood', (*p, y0 - 0.2), (*q, y0 - 0.2), 0.05, 0.19, shade(DECK, 0.8))
    for s, r in ((8.5, 1.1), (11.0, 1.1), (13.5, 1.1), (15.9, 1.1), (15.9, -1.0), (15.9, -3.0), (15.9, -5.0), (15.9, -7.1)): g = k.ground(s, r); post(k, 'wood', s, r, min(g, y0) - 0.3, y0 - 0.02, 0.12, shade(DECK, 0.7))
    railing(k, [(13.5, 1.15), (15.95, 1.15), (15.95, -7.15), (13.45, -7.15)], y0, DECK, seed='vr'); planks(k, [(8.7, 1.2), (10.1, 1.2), (10.1, 1.55), (8.7, 1.55)], y0 - 0.16, DECK, (1, 0), seed='vt', skirt=0.3)
    chimney(k, 5.2, -4.6, 0.6, 0.5, 5.6, 6.75, 0xa8705f, 0x8f8c8a)
    k.box('wood', 14.25, 15.05, -4.6, -2.9, y0 + 0.68, y0 + 0.73, 0x8d6a58); [k.box('trim', a, a + 0.07, b, b + 0.07, y0, y0 + 0.68, 0x7a5a4a) for a in (14.3, 14.93) for b in (-4.5, -3.07)]          # (a table and two benches)
    for a in (13.75, 15.25): k.box('wood', a, a + 0.3, -4.6, -2.9, y0 + 0.41, y0 + 0.45, 0x8d6a58); [k.box('trim', a + 0.04, a + 0.26, b, b + 0.06, y0, y0 + 0.41, 0x7a5a4a) for b in (-4.4, -3.16)]


def ouevalge(k):
    """(a unit of its own: a unit's corners reach 16 m from its middle)"""
    # the concrete yard before it, the hoop at its edge, black pots along it, two children's bicycles
    yard(k, [(-7.4, 9.8), (9.5, 6.3), (8.4, -0.28), (-0.3, -0.28), (-4.0, 0.86), (-7.2, 5.5)], 0xb9b2ab, seed='vy')
    hoop(k, (4.55, 7.95), (-0.25, -1.0)); [planter(k, s, r, seed=i) for i, (s, r) in enumerate(((8.05, 7.2), (-0.4, 8.75), (-7.0, 10.3)))]
    bike(k, (8.2, 5.3), 0.4, 0x4f9ab0); bike(k, (7.6, 4.5), 0.9, 0xd98a4f)


def yard(k, P, col, cell=(3.4, 3.0), lift=0.045, seed=0):
    """Cast concrete in slabs over the convex outline P, following the ground, a dark joint between two."""
    S0, S1, R0, R1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); n, m = max(1, round((S1 - S0) / cell[0])), max(1, round((R1 - R0) / cell[1])); g = 0.012
    c = [sum(p[i] for p in P) / len(P) for i in (0, 1)]; w = 1 if (P[1][0] - P[0][0]) * (c[1] - P[0][1]) - (P[1][1] - P[0][1]) * (c[0] - P[0][0]) > 0 else -1
    h = lambda p, up=lift: (*p, k.ground(*p) + up); t = homes.worn(col, shade(col, 0.82), seed, 0.8); f = Face((0, 0), (1, 0))
    def cut_(q, d):
        for a, b in zip(P, P[1:] + P[:1]): q = convex(q, lambda p, a=a, b=b: w * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])))
        return [p for j, p in enumerate(q) if math.dist(p, q[j - 1]) > 1e-3]
    for i in range(n * 2):
        for j in range(m * 2):                                                                                  # (each slab in four, so it lies as the ground does and is worn unevenly)
            a, b, c_, d = (S0 + (S1 - S0) * i / n / 2 + (g if not i % 2 else 0), S0 + (S1 - S0) * (i + 1) / n / 2 - (g if i % 2 else 0), R0 + (R1 - R0) * j / m / 2 + (g if not j % 2 else 0), R0 + (R1 - R0) * (j + 1) / m / 2 - (g if j % 2 else 0))
            q = cut_([(a, c_), (b, c_), (b, d), (a, d)], 0); v = 0.96 + 0.08 * rnd(seed, i // 2, j // 2)
            if len(q) > 2: k.parts['wall'] += [('quads', [[h(q[0]), h(q[x]), h(q[x + 1])]], [shade(t(f, p[0], p[1]), v) for p in (q[0], q[x], q[x + 1])], (0, 0, 1)) for x in range(1, len(q) - 1)]
    for a, b in zip(P, P[1:] + P[:1]):
        l = max(1, round(math.dist(a, b) / 1.6)); E = [(a[0] + (b[0] - a[0]) * x / l, a[1] + (b[1] - a[1]) * x / l) for x in range(l + 1)]; o = ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1], 0)
        for p, q in zip(E, E[1:]): quad(k, 'wall', [h(p, -0.15), h(q, -0.15), h(q), h(p)], shade(col, 0.85), o)


def hoop(k, at, way, top_=2.75):
    """A basketball hoop on a pole of its own: board, ring, net."""
    l = math.hypot(*way); d = (way[0] / l, way[1] / l); x = (-d[1], d[0]); g = k.ground(*at) + 0.04; P = lambda a, b, y: (at[0] + d[0] * a + x[0] * b, at[1] + d[1] * a + x[1] * b, g + y)
    for a, b, y0, y1 in ((-0.55, 0.55, 0.0, 0.18),): [quad(k, 'wall', [P(u[0], u[1], y0), P(v[0], v[1], y0), P(v[0], v[1], y1), P(u[0], u[1], y1)], 0x35343a, (d[0] * (u[0] + v[0]) + x[0] * (u[1] + v[1]), d[1] * (u[0] + v[0]) + x[1] * (u[1] + v[1]), 0)) for u, v in (((-0.5, -0.35), (-0.5, 0.35)), ((0.3, -0.35), (0.3, 0.35)), ((-0.5, -0.35), (0.3, -0.35)), ((-0.5, 0.35), (0.3, 0.35)))]; quad(k, 'wall', [P(-0.5, -0.35, y1), P(0.3, -0.35, y1), P(0.3, 0.35, y1), P(-0.5, 0.35, y1)], 0x413f47, (0, 0, 1))
    tube(k, [P(0, 0, 0.18), P(0, 0, top_ - 0.7), P(0.4, 0, top_ - 0.05)], 0.045, 0x3a3940, 8, 'wall')
    for a, o in ((0.52, 1), (0.48, -1)): quad(k, 'wall', [P(a, -0.6, top_ - 0.25), P(a, 0.6, top_ - 0.25), P(a, 0.6, top_ + 0.55), P(a, -0.6, top_ + 0.55)], 0xe9e7e6 if o > 0 else 0xb9b7ba, (d[0] * o, d[1] * o, 0))
    for (b0, b1, y0, y1) in ((-0.6, 0.6, -0.25, -0.2), (-0.6, 0.6, 0.5, 0.55), (-0.6, -0.55, -0.25, 0.55), (0.55, 0.6, -0.25, 0.55), (-0.28, 0.28, 0.32, 0.36), (-0.28, 0.28, -0.05, -0.01), (-0.28, -0.24, -0.05, 0.36), (0.24, 0.28, -0.05, 0.36)): quad(k, 'trim', [P(0.525, b0, top_ + y0), P(0.525, b1, top_ + y0), P(0.525, b1, top_ + y1), P(0.525, b0, top_ + y1)], 0xc2504a, (*d, 0))
    R = [(0.78 + 0.225 * math.cos(2 * math.pi * i / 12), 0.225 * math.sin(2 * math.pi * i / 12)) for i in range(13)]; tube(k, [P(a, b, top_) for a, b in R], 0.012, 0xd2603f, 5); tube(k, [P(0.52, 0, top_), P(0.56, 0, top_)], 0.02, 0xd2603f, 5)
    for i in range(12):
        for t in (1, -1): a, b = R[i], R[(i + t) % 12]; m = lambda q, s_: (0.78 + (q[0] - 0.78) * s_, q[1] * s_); tube(k, [P(*a, top_), P(*m(b, 0.7), top_ - 0.2), P(*m(a, 0.52), top_ - 0.42)], 0.005, 0xe6e3e0, 3)


def planter(k, s, r, seed=0):
    g = k.ground(s, r) + 0.03; turned(k, [(0.15, g), (0.21, g + 0.42), (0.17, g + 0.42), (0.16, g + 0.36), (0.001, g + 0.37)], 10, 0x3f3d44, s, r, to='wall')
    for i in range(26):
        a, u = 2 * math.pi * rnd('pl', seed, i), 0.25 + 0.75 * rnd('pm', seed, i); c = (s + 0.2 * u * math.cos(a), r + 0.2 * u * math.sin(a), g + 0.42 + 0.34 * (1 - u * u) + 0.06 * rnd('pn', seed, i)); d = (math.cos(a + 1.3), math.sin(a + 1.3)); col = homes.mix(0x4f7a52, 0x7fa05f, rnd('po', seed, i))
        for o in (1, -1): quad(k, 'trim', [(c[0] - d[0] * 0.09, c[1] - d[1] * 0.09, c[2] - 0.08), (c[0] + d[0] * 0.09, c[1] + d[1] * 0.09, c[2] - 0.08), (c[0] + d[0] * 0.05 + math.cos(a) * 0.05, c[1] + d[1] * 0.05 + math.sin(a) * 0.05, c[2] + 0.12), (c[0] - d[0] * 0.05 + math.cos(a) * 0.05, c[1] - d[1] * 0.05 + math.sin(a) * 0.05, c[2] + 0.12)], col, (math.cos(a) * o, math.sin(a) * o, 0.4 * o))


def bike(k, at, way, col, R=0.24):
    """A child's bicycle on its stand."""
    c, d = math.cos(way), math.sin(way); g = k.ground(*at) + 0.045; P = lambda a, y, b=0.0: (at[0] + a * c - (b + y * 0.12) * d, at[1] + a * d + (b + y * 0.12) * c, g + y)
    for a in (0.0, 0.82):
        tube(k, [P(a + R * math.cos(2 * math.pi * i / 14), R + R * math.sin(2 * math.pi * i / 14)) for i in range(15)], 0.022, 0x35343a, 5); [tube(k, [P(a + R * math.cos(math.pi * i / 4), R + R * math.sin(math.pi * i / 4)), P(a - R * math.cos(math.pi * i / 4), R - R * math.sin(math.pi * i / 4))], 0.003, 0xb0b0b6, 3) for i in range(4)]
    for q, w, e in (([P(0.0, R), P(0.34, 0.22), P(0.7, 0.55)], 0.016, col), ([P(0.0, R), P(0.2, 0.52), P(0.7, 0.6)], 0.014, col), ([P(0.34, 0.22), P(0.2, 0.52), P(0.17, 0.62)], 0.015, col), ([P(0.82, R), P(0.7, 0.55), P(0.67, 0.74)], 0.015, shade(col, 0.8)), ([P(0.62, 0.78, -0.22), P(0.67, 0.75), P(0.62, 0.78, 0.22)], 0.012, 0x3a3940), ([P(0.34, 0.22, 0.05), P(0.24, 0.01, 0.16)], 0.01, 0x77757a), ([P(0.36, 0.12, 0.1), P(0.32, 0.32, -0.1)], 0.01, 0x77757a)): tube(k, q, w, e, 6)
    quad(k, 'trim', [P(0.05, 0.63, -0.07), P(0.32, 0.65, -0.025), P(0.32, 0.65, 0.025), P(0.05, 0.63, 0.07)], 0x35343a, (0, 0, 1))


# ------------------------------------------------------------------ the grey one between them
L = Lot(G, (-1763.8, -13259.9), (-1763.8 + 0.878, -13259.9 - 0.479), 23.7); hl = L.h


def hall(k):
    y = gable(k, 0.3, 9.5, -8.8, -3.7, 2.51, 3.13, -5.9, 5.6, 'felt', over=0.3, eave=0.2, trim=0xd9d5d0, seed='hal', gutter=None, col=0xa59b94, old=0x857b76, amt=0.9)
    shed(k, [(0.0, 0.0, 2.78), (9.8, 0.0, 2.78), (9.8, -3.55, 2.9), (0.0, -3.55, 2.9)], 'felt', 0.16, 0xd9d5d0, seed='halk', col=0x5f585c, old=0x4b454a, gutter=0x77757a)
    pale, dark = plaster(0xdcd7d1, 0xbdb6b0, 'hal', 0.8, 0.5, step=2.0), upright(0x6b5a55, 0x54454a, 'halb', 0.16); grey = plaster(0xaaa6a6, 0x8d898b, 'halg', 0.8, 0.5, step=2.0); foot = plaster(0x9d9793, 0x7d7774, 'half', 0.7, 0.2)
    roof = lambda r: y(r) if r < -3.6 else 2.72 - 0.034 * (r + 0.2) * -1
    A = [hl(0.9, 1.7, 24.9, 25.7)]; f = Face((0.3, -0.3), (9.5, -0.3)); shell(k, f, 2.72, pale, foot, 0.3, A); win(k, f, A[0], 0xaebfa4, None, deep=0.08, us=2, seed='halw', sill=0xb9b4b0)
    f = Face((9.5, -0.3), (9.5, -8.8)); H = [hl(0.45, 1.15, 25.2, 26.1), hl(1.4, 2.2, 24.05, 26.05), hl(5.4, 6.1, 25.2, 26.0)]; lo = under(roof, f, -5.9, -3.7); g = low(k, f)
    wall(k, f, 0, 3.4, [(g, 0.3, foot), (0.3, 3.0, pale)], H, lo); wall(k, f, 3.4, f.len, [(g, 0.3, foot), (0.3, 3.0, grey), (3.0, 5.7, dark)], H, lo)
    win(k, f, H[0], WHITE, 0xeeebe6, 0.07, seed='hr', sill=0xb9b4b0); door(k, f, H[1], 0x54464a, 0xcfcac4, 0.08, seed='hrd'); win(k, f, H[2], WHITE, None, seed='hr2', sill=0xb9b4b0); lamp(k, f, 2.35, 2.2)
    q = f.at(1.5, 0.45, 0); k.box('trim', q[0] - 0.3, q[0] + 0.3, q[1] - 0.45, q[1] + 0.45, k.ground(*q[:2]) - 0.02, k.ground(*q[:2]) + 0.02, 0x5d5054)                                      # (its door mat)
    f = Face((9.5, -8.8), (0.3, -8.8)); shell(k, f, y(-8.8) + 0.03, grey, foot, 0.3)
    f = Face((0.3, -8.8), (0.3, -0.3)); H = [hl(1.7, 2.3, 25.0, 25.65), hl(6.7, 7.4, 24.1, 26.0)]; lo = under(roof, f, -5.9, -3.7); wall(k, f, 0, f.len, [(low(k, f), 0.3, foot), (0.3, 5.7, pale)], H, lo); win(k, f, H[0], WHITE, None, seed='hl', sill=0xb9b4b0); door(k, f, H[1], 0x54464a, 0xcfcac4, 0.08, seed='hld')
    for i, (s, r) in enumerate(((9.95, 0.45), (10.5, 0.2), (10.1, 1.05))): g = k.ground(s, r); turned(k, [(0.0, g), (0.27, g), (0.3, g + 0.3), (0.3, g + 0.6), (0.27, g + 0.9), (0.24, g + 0.92), (0.0, g + 0.92)], 12, 0x6d86a8, s, r, to='wall')     # (blue barrels at its corner)


# ------------------------------------------------------------------ the garage behind it, its panels on the ground
M = Lot(G, (-1759.6, -13252.4), (-1753.5, -13257.0), 23.9)


def garaaz(k):
    y = lambda r: 2.55 - 0.0667 * r
    shed(k, [(-0.15, 0.2, 2.39), (7.75, 0.2, 2.39), (7.75, -4.7, 2.72), (-0.15, -4.7, 2.72)], 'felt', 0.14, 0x6f5650, col=0x575055, old=0x443f45, seed='gar', gutter=0x5b5054)
    red, pale = upright(0x7d5349, 0x5d3f3a, 'gar', 0.15), upright(0xb9a292, 0x97816f, 'garp', 0.15); F = box4(0.15, 7.45, -4.35, -0.15); H = [(0.7, 3.2, 0.05, 2.1), (4.4, 6.9, 0.05, 2.1)]; roof = lambda r: 2.26 - 0.0667 * r
    shell(k, F[0], roof(-0.15), red); shell(k, F[1], 2.7, pale, lo=under(roof, F[1])); shell(k, F[2], roof(-4.35), red, holes=H); shell(k, F[3], 2.7, red, lo=under(roof, F[3]))
    for i, q in enumerate(H): door(k, F[2], q, 0x8b6a5e, 0x5d4842, 0.1, 0.09, ('gard', i), leaves=2)
    w = (1.6, 2.4, 1.0, 1.7)
    for i in range(2):                                                                                              # (two rows of panels leaning on frames before the sunny wall)
        P = [(0.0, 1.9 - 0.02 * i, 0), (2.6, 1.9 - 0.02 * i, 0)]
        if i: break
        a, b = k.ground(0, 1.9) + 0.25, k.ground(0, 0.8) + 1.65; panels(k, [(0.0, 1.95, a), (2.6, 1.95, a), (2.6, 0.75, b), (0.0, 0.75, b)], 2, 2, 'garsol', 0.03)
        for s in (0.15, 1.3, 2.45): tube(k, [(s, 0.75, b), (s, 0.7, a - 0.4)], 0.022, 0x9a9aa0, 5); tube(k, [(s, 1.95, a), (s, 1.95, a - 0.45)], 0.022, 0x9a9aa0, 5)


# ------------------------------------------------------------------ the new white house on the corner: an L under black sheet, its deck in the angle
U = Lot(G, (-1761.97, -13308.06), (-1761.97 + 0.9166, -13308.06 - 0.3997), 23.0); hu = U.h
BLACK, BLACKO, RENDER, NEWDECK, STEP = 0x3a393f, 0x2c2b31, 0xf0eeec, 0xc9a88f, 0x7d5a50


def uus(k):
    A, B, C, D, W, E, T_ = 4.42, -6.62, -6.83, 6.66, 0.3, 3.66, 6.35                                               # (the roof's outline: r from B to A, s from C to D; how far in its walls stand; its eaves and its ridges)
    X, Z = -3.41, -3.31                                                                                             # (where the two ridges meet)
    y = {'ne': lambda s, r: E + (T_ - E) * r / Z, 'nw': lambda s, r: E + (T_ - E) * (r - B) / (Z - B), 'sw': lambda s, r: E + (T_ - E) * (s - C) / (X - C), 'in': lambda s, r: E + (T_ - E) * s / X}
    P = {'ne': [(0, 0), (D, 0), (D, Z), (X, Z)], 'nw': [(D, B), (C, B), (X, Z), (D, Z)], 'sw': [(C, B), (C, A), (X, A), (X, Z)], 'in': [(0, A), (0, 0), (X, Z), (X, A)]}
    for n, way in (('ne', (1, 0)), ('nw', (-1, 0)), ('sw', (0, 1)), ('in', (0, -1))):
        sheet(k, P[n], way, y[n], BLACK, BLACKO, 0.5, seed=('uus', n)); S.poly(k, [(*p, y[n](*p) - 0.15) for p in P[n]], 0x4a474d, (0, 0, -1), 'wall')
    edge = lambda a, b, ya, yb: beam(k, 'wall', (*a, ya - 0.17), (*b, yb - 0.17), 0.035, 0.185, 0x35333a)
    for a, b in (((0, 0), (D, 0)), ((D, B), (C, B)), ((C, B), (C, A)), ((0, A), (0, 0))): edge(a, b, E, E)
    for a, b, ya, yb in (((D, 0), (D, Z), E, T_), ((D, Z), (D, B), T_, E), ((C, A), (X, A), E, T_), ((X, A), (0, A), T_, E)): edge(a, b, ya, yb)
    for a, b in (((D + 0.02, Z), (X, Z)), ((X, Z), (X, A + 0.02))): beam(k, 'wall', (*a, T_ - 0.03), (*b, T_ - 0.03), 0.26, 0.07, 0x45424a)
    beam(k, 'wall', (0.0, 0.0, E + 0.0), (X, Z, T_ + 0.0), 0.2, 0.02, 0x2c2a30); beam(k, 'wall', (C, B, E - 0.02), (X, Z, T_ - 0.02), 0.2, 0.06, 0x45424a)             # (the valley, the hip)
    for a, b in (((0.12, 0.065), (D - 0.02, 0.065)), ((D - 0.02, B - 0.065), (C + 0.02, B - 0.065)), ((C - 0.065, B + 0.02), (C - 0.065, A - 0.02)), ((0.065, A - 0.02), (0.065, 0.12))): trough(k, (*a, E - 0.03), (*b, E - 0.03), 0x45434a)
    white, grey = plaster(RENDER, 0xd9d5d2, 'uus', 0.5, 0.35, step=2.2), plaster(0x8f8d92, 0x75737a, 'uusf', 0.6, 0.2)
    a, b, c, d, i = A - W, B + W, C + W, D - W, -W; hr, hs = lambda f: under(lambda r: T_ - 0.15 - abs(r - Z) * (T_ - E) / 3.31, f, Z), top(lambda s: T_ - 0.15 - abs(c + s - X) * (T_ - E) / 3.41, X - c); eave = E + W * 0.8 - 0.12
    f = Face((i, i), (d, i)); H = [hu(0.6, 1.2, 23.9, 25.7, 0.0), hu(5.0, 5.7, 23.7, 26.1, 0.0)]; shell(k, f, eave, white, grey, 0.6, H); win(k, f, H[0], 0x3f3d44, None, deep=0.12, seed='un0'); win(k, f, H[1], 0x3f3d44, None, deep=0.12, us=1, ys=(0.3,), seed='un1')
    f = Face((d, i), (d, b)); H = [(0.9, 2.5, -0.8, 0.42), (4.2, 5.0, -0.72, -0.22), (1.7, 2.6, 4.6, 5.9)]; shell(k, f, T_, white, grey, 0.7, H, hr(f)); win(k, f, H[0], 0x3f3d44, None, deep=0.5, us=1, seed='uk', rev=0x5b595f, pane=lambda i_, j_: ('wall', 0x2b2a30, None)); win(k, f, H[1], 0x3f3d44, None, seed='uk1'); vent(k, f, H[2])
    f = Face((d, b), (c, b)); H = [(1.4, 2.6, 1.5, 2.8), (4.6, 5.4, 1.9, 2.8), (8.2, 10.0, 0.9, 2.9)]; shell(k, f, eave, white, grey, 0.45, H); [win(k, f, q, 0x3f3d44, None, deep=0.12, us=2 if q[1] - q[0] > 1 else 1, seed=('ub', n), sill=0x55535a) for n, q in enumerate(H)]
    f = Face((c, b), (c, a)); H = [(1.6, 2.6, 0.12, 2.3), (4.4, 6.0, 1.4, 2.8), (7.4, 8.6, 1.4, 2.8)]; shell(k, f, eave, white, grey, 0.35, H); door(k, f, H[0], 0x4a474d, None, deep=0.14, seed='ud', style='plain', glass=(0.62, 0.86, 0.12, 0.9)); lamp(k, f, 3.0, 2.2); [win(k, f, q, 0x3f3d44, None, deep=0.12, us=2, seed=('us', n), sill=0x55535a) for n, q in enumerate(H[1:])]
    f = Face((c, a), (i, a)); H = [hu(3.1, 4.7, 23.8, 25.9), hu(2.2, 2.8, 27.6, 28.3)]; shell(k, f, T_, white, grey, 0.45, H, hs); win(k, f, H[0], 0x3f3d44, None, deep=0.12, us=3, seed='ug', sill=0x55535a); vent(k, f, H[1])
    f = Face((i, a), (i, i)); H = [(0.7, 2.2, 0.62, 3.1)]; shell(k, f, eave, white, grey, 0.6, H); win(k, f, H[0], 0x3f3d44, None, deep=0.12, us=2, seed='ut')
    skylight(k, [(0.0 + z, r, y['in'](z, r)) for z, r in ((-1.2, 1.8), (-1.2, 1.0), (-2.3, 1.0), (-2.3, 1.8))], 0x55535a, 'u0'); skylight(k, [(s, r, y['ne'](s, r)) for s, r in ((3.0, -1.2), (3.8, -1.2), (3.8, -2.3), (3.0, -2.3))], 0x55535a, 'u1')
    for s, r in ((D - 0.4, 0.065), (0.065, A - 0.3)): w = (1, 0) if s < 1 else (0, 1); spout(k, s, r, E - 0.02, 0.6 if s < 1 else k.ground(s, 0.4), 0x45434a, (s - 0.32 if s < 1 else s, r if s < 1 else r - 0.32), w)
    chimney(k, X + 0.1, -0.6, 0.55, 0.55, 5.9, 7.2, 0x55525a, 0x3f3d44, to='wall')
    # the deck in its angle, its steps down to the garden, chairs on it
    Q = [(-0.3, -0.3), (5.5, -0.3), (5.5, 1.6), (2.1, 3.7), (-0.3, 4.3)]; yd = 0.55; planks(k, Q, yd, NEWDECK, (1, 0), seed='ud')
    for p, q in zip(Q[1:-1], Q[2:]): beam(k, 'wood', (*p, yd - 0.2), (*q, yd - 0.2), 0.045, 0.2, shade(NEWDECK, 0.8))
    for s, r in ((5.4, 0.0), (5.4, 1.55), (3.8, 2.55), (2.1, 3.6), (0.4, 4.05)): post(k, 'wood', s, r, k.ground(s, r) - 0.3, yd - 0.02, 0.12, shade(NEWDECK, 0.7))
    g = k.ground(7.2, 0.6); n = max(4, round((yd - g) / 0.2)); flight(k, (5.5, 0.62, yd), (5.5 + 0.34 * n, 0.62, g), 1.35, n, STEP)
    for s, w in ((1.7, 0.1), (2.9, -0.12), (4.2, 0.05)): chair(k, s, 0.35, yd, w)


def vent(k, f, h):
    """A dark louvre in a gable."""
    f.block(k, 'wall', h[0], h[1], -0.02, 0.03, h[2], h[3], 0x4a474d, 0.008); n = int((h[3] - h[2] - 0.1) / 0.09)
    for i in range(n): f.block(k, 'trim', h[0] + 0.05, h[1] - 0.05, 0.03, 0.045, h[2] + 0.06 + 0.09 * i, h[2] + 0.1 + 0.09 * i, 0x5f5c63, 0.0)


def chair(k, s, r, y, way, col=0x54525a):
    """A garden chair: a woven seat and back on four legs."""
    c, d = math.cos(way), math.sin(way); P = lambda a, b, h_: (s + a * c - b * d, r + a * d + b * c, y + h_)
    for a, b in ((-0.25, -0.25), (0.25, -0.25), (0.25, 0.25), (-0.25, 0.25)): tube(k, [P(a, b, 0), P(a, b, 0.42 if b > 0 else 0.86)], 0.016, shade(col, 0.8), 5)
    for q, o in (([P(-0.27, -0.25, 0.42), P(0.27, -0.25, 0.42), P(0.27, 0.27, 0.44), P(-0.27, 0.27, 0.44)], (0, 0, 1)), ([P(-0.27, -0.25, 0.42), P(0.27, -0.25, 0.42), P(0.27, -0.32, 0.88), P(-0.27, -0.32, 0.88)], (-d, c, 0)), ([P(-0.27, -0.27, 0.42), P(0.27, -0.27, 0.42), P(0.27, -0.34, 0.88), P(-0.27, -0.34, 0.88)], (d, -c, 0))): quad(k, 'trim', q, col, o)
    for a in (-0.27, 0.27): beam(k, 'trim', P(a, -0.25, 0.62), P(a, 0.25, 0.62), 0.045, 0.02, shade(col, 0.9))


UNITS = [unit('kollane', K.at, kollane, (5.4, -4.4, 4.0), (-1, 13, -10, 1.5)), unit('valge', V.at, valge, (7.8, -3.2, 2.6), (-1, 17, -10, 3)), unit('ouevalge', V.at, ouevalge, (1.0, 5.0, 0.6), (-8, 10, -1, 11)),
         unit('hall', L.at, hall, (4.9, -4.5, 2.4), (-1, 11.5, -10, 1.5)),
         unit('garaaz', M.at, garaaz, (3.8, -1.6, 1.3), (-1, 8.5, -5.5, 3)), unit('uus', U.at, uus, (0.0, -1.2, 2.8), (-8, 8.5, -8, 6))]

if __name__ == '__main__': S.main(UNITS, 'lm-aksikoll')
