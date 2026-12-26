"""The old runway of the closed Malmi airfield (24 Dec 2026): the summers' cruising nights in Helsinki begin with a pre-party on it, food, swap and a bar terrace,
and street legal cars have raced here two by two over an eighth of a mile. It is a strip to race on (Martin, 26 Dec 2026: src/race/malmistrip.js, dragcourse.js): the pairs go off to the
north, burnt rubber down both lanes, a gate of truss with the light tree and two boards hung in it so that nothing stands in the lanes, the finish's gate 201 m on, its board of the
last pair's times just past it. What changes is the page's (the tree's lamps, what the boards say, the halos in the two start places), the rest is here; a tent like a small hangar with its bar and a band's things
on a stage of pallets, food trailers, a light aeroplane that never left with chairs under its wing, the windsock, and out on the meadow the birdwatchers' round
tower of grey slats that does stand there. Cars in two lines, noses to the middle, the fast ones waiting their turn.
    <Blender python> tools/hel/blender/cars_malmi.py"""
from carlife import AMBER, COOL, CYAN, DARK, LIME, Life, M, PINK, RUBBER, STEEL, WARM, WHITE, WOOD, dim, hold, math, mixed, noise
from parts import soft

L = Life('cars_malmi', (5697.0, 540.0)); D = 188.03
R = L.T(5679.07, 662.98, D); at = lambda s, e: L.xz(R, e, s)                               # (the strip's own frame: s metres down it to the north, e metres to the left of its middle; its edges at 14.5. The names below are of 24 Dec, when it ran south)
S_, N_, E_, W_ = D, D + 180, D + 270, D + 90                                               # (looking down the strip, up it, to its left, to its right)
CREAM, PLUM, ROSE, SKY, MINT = 0xf2e8d5, 0x3a2440, 0xe58fae, 0x9fc9d9, 0x9fd0c2
X = R.small(); ring = lambda r, n, a=0.0: [(r * math.cos(a + 2 * math.pi * i / n), r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]


# ================================================================ shapes the toolbox lacks
def loft(T, rings, col, part='paint', caps=(True, True), near=False):
    """A smooth skin over closed rings of as many points (u, v, y) each."""
    k = (T.fine if near else T.k); n, m = len(rings), len(rings[0]); C = [[sum(p[e] for p in r) / m for e in range(3)] for r in rings]; N = [[[0.0] * 3 for _ in range(m)] for _ in range(n)]; Q = []
    for i in range(n - 1):
        for j in range(m):
            I = ((i, j), (i + 1, j), (i + 1, (j + 1) % m), (i, (j + 1) % m)); a, b, c, d = (rings[r][s] for r, s in I); p, q = [c[e] - a[e] for e in range(3)], [d[e] - b[e] for e in range(3)]
            w = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]; o = [(a[e] + b[e] + c[e] + d[e]) / 4 - (C[i][e] + C[i + 1][e]) / 2 for e in range(3)]
            if sum(w[e] * o[e] for e in range(3)) < 0: w = [-e for e in w]
            for r, s in I: N[r][s] = [N[r][s][e] + w[e] for e in range(3)]
            Q.append(I)
    unit = lambda w: tuple(e / (math.sqrt(sum(g * g for g in w)) or 1) for e in w)
    for I in Q: P = [rings[r][s] for r, s in I]; k._smooth(part, [(*T.P(p[0], p[1]), p[2]) for p in P], [T.D(unit(N[r][s])) for r, s in I], [soft(col(*p) if callable(col) else col) for p in P])
    for e, i, j in ((0, 0, 1), (1, -1, -2)):
        if caps[e]: T.face(part, rings[i], col(*rings[i][0]) if callable(col) else col, [C[i][q] - C[j][q] for q in range(3)])


def flat(part, s0, s1, e0, e1, col, step=1.5, up=0.022):
    """Something thin lying on the strip."""
    n, m = max(1, round((s1 - s0) / step)), max(1, round((e1 - e0) / step))
    for i in range(n):
        for j in range(m): q = [(e0 + (e1 - e0) * b / m, s0 + (s1 - s0) * a / n) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; X.face(part, [(e, s, L.gy(R, e, s) + up) for e, s in q], col, (0, 0, 1))


def stain(s, e, r, dark=0.7, oval=1.4, seed=0):
    """A wet or oily patch: darker in its middle, gone at a ragged edge."""
    n = 14; P = lambda i, k: (lambda p: (*L.S.uv(p), M.ground(*p) + 0.027))(at(s + k * r * oval * (0.75 + 0.4 * noise(i % n, seed, 2)) * math.sin(2 * math.pi * i / n), e + k * r * (0.75 + 0.4 * noise(i % n, seed, 2)) * math.cos(2 * math.pi * i / n)))
    c = lambda q: (q, q, q * 1.03)
    for a, b, x, y in ((0, 0.6, dark, dark + 0.08), (0.6, 1.0, dark + 0.08, 0.96)):
        for i in range(n): q = [P(i, a), P(i + 1, a), P(i + 1, b), P(i, b)][0 if a else 1:]; L.raw('skid', q, [c(x), c(x), c(y), c(y)][0 if a else 1:], [(0.5, 0.5), (0.5, 0.6), (0.6, 0.6), (0.6, 0.5)][0 if a else 1:])


def truss(T, a, b, w=0.36, col=0xb4b9c2, bays=None):
    """A square truss from a to b (u, v, y), upright or level: four chords and a zigzag on each side."""
    up = abs(b[2] - a[2]) > abs(b[0] - a[0]); l = math.dist(a, b); n = bays or max(2, round(l / 0.62)); h = w / 2; O = [(-h, -h), (h, -h), (h, h), (-h, h)]; F = T.small()
    P = lambda t, o: tuple(a[i] + (b[i] - a[i]) * t + ((o[0], o[1], 0) if up else (0, o[1], o[0]))[i] for i in range(3)); hold(0.7)
    for o in O: T.bar('metal', P(0, o), P(1, o), 0.05, 0.05, col, skip='az')
    for i in range(n):
        for j in range(4): p, q = O[j], O[(j + 1) % 4]; F.bar('metal', P(i / n, p if i % 2 else q), P((i + 1) / n, q if i % 2 else p), 0.026, 0.026, dim(col, 0.9), skip='az')
    hold(1.0)


def bale(s, e, deg, y=0.0, col=0xe0bd76):
    T = L.T(*at(s, e), D + deg); g = L.gy(T) + y; hold(0.7); T.box('wood', -0.5, 0.5, -0.24, 0.24, g, g + 0.44, lambda u, v, q: dim(col, 0.86 + 0.2 * noise(int(u * 9), int(q * 9), int(s))), 'b' if not y else ''); hold(1.0); [T.small().box('metal', u - 0.012, u + 0.012, -0.246, 0.246, g, g + 0.446, 0xc06a4a, 'b') for u in (-0.2, 0.2)]


# ================================================================ the gate over both lanes: LÄHTÖ to those who start, KIITORATA to those who come back, the light tree in its middle
GS = 52.0; G = L.T(*at(GS, 0), N_); gy = L.gy(G); top = gy + 6.35
for e in (-8.7, 8.7):
    truss(G, (e, 0, gy), (e, 0, top + 0.2)); G.box('metal', e - 0.55, e + 0.55, -0.55, 0.55, gy - 0.1, gy + 0.05, 0x7b8088, 'b'); L.solid(G, e - 0.4, e + 0.4, -0.4, 0.4, top)
    for s in (1, -1):
        g = L.T(*at(GS, 0), N_ if s > 0 else S_)
        for i in range(4): L.tube(g, [(e - 0.2, 0.25, gy + 1.5 + i * 0.8), (e, 0.25, gy + 1.78 + i * 0.8), (e + 0.2, 0.25, gy + 1.5 + i * 0.8)], (PINK, 0xff7f90, 0xff9a40, 0xffc040)[i], 0.045)
truss(G, (-8.9, 0, top), (8.9, 0, top)); hold(0.35)
for s, word in ((1, 'LÄHTÖ'), (-1, 'KIITORATA')):
    g = L.T(*at(GS, 0), N_ if s > 0 else S_); n = 6
    for i in range(n): g.face('lamp', [(-4.2 + 8.4 * (i + p) / n, 0.3, top + 0.24 + 1.35 * q) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))], lambda u, v, y: mixed(0xf7a8a0, 0xd98fd0, (y - top - 0.24) / 1.35), (0, 1, 0), True)
    L.word(g, 0, 0.32, top + 0.44, word, 0.98 if s > 0 else 0.8, PLUM, font='sans', keep=0.3)
hold(0.6); [G.box('metal', -4.28, 4.28, -0.32, 0.32, q, q + 0.05, 0xece4e8, '') for q in (top + 0.2, top + 1.59)]; [G.box('sheet', *sorted((s * 4.2, s * 4.28)), -0.32, 0.32, top + 0.2, top + 1.6, 0xe9b3c9, '') for s in (-1, 1)]; hold(1.0)
# the tree: two columns, one a lane: two little stage lamps, three ambers, the green, the red; all dark here, the page's lamps lie 3 cm before them (src/race/malmistrip.js has the same figures)
t0 = gy + 3.55; hold(0.4); G.box('metal', -0.5, 0.5, -0.09, 0.09, t0, t0 + 2.55, 0x2a2631, ''); hold(1.0); [G.bar('metal', (s * 0.3, 0, t0 + 2.5), (s * 0.3, 0, top - 0.15), 0.05, 0.05, STEEL) for s in (-1, 1)]; g = G.small()
for s in (-1, 1):
    g.box('metal', s * 0.5 - 0.03, s * 0.5 + 0.03, 0.09, 0.12, t0, t0 + 2.55, 0xf0c94a, 'b')
    for i, (c, r, on) in enumerate(((0xffd9a0, 0.055, 0), (0xffd9a0, 0.055, 0), (0xffb040, 0.15, 0), (0xffb040, 0.15, 0), (0xffb040, 0.15, 0), (0x7dff9a, 0.16, 0), (0xff5a5a, 0.15, 0))):
        y = t0 + (2.38, 2.2, 1.86, 1.47, 1.08, 0.66, 0.25)[i]; hold(0.2)
        for u in ((s * 0.25 - 0.09, s * 0.25 + 0.09) if i < 2 else (s * 0.25,)): g.face('lamp' if on else 'milk', [(u + p, 0.105, y + q) for p, q in ring(r, 10)], c if on else dim(c, 0.5), (0, 1, 0), bool(on))
        hold(0.6); i > 1 and [g.face('sheet', [(s * 0.25 - r - 0.02, 0.09, y + r * 0.7), (s * 0.25 + r + 0.02, 0.09, y + r * 0.7), (s * 0.25 + r - 0.02, 0.26, y + r + 0.03), (s * 0.25 - r + 0.02, 0.26, y + r + 0.03)], 0x3a3642, (0, 0.3, 1))]; hold(1.0)
# a board each side of it: the last races, the last pair (their words are the page's)
for s in (-1, 1):
    a, b = sorted((s * 1.0, s * 8.0)); hold(0.5); G.box('metal', a, b, -0.07, 0.06, gy + 3.85, gy + 6.05, 0x241f2c, ''); hold(1.0)
    for u in (s * 1.6, s * 4.5, s * 7.4): G.bar('metal', (u, 0, gy + 6.0), (u, 0, top - 0.15), 0.05, 0.05, STEEL); G.small().bar('metal', (u, -0.1, gy + 3.85), (u, -0.1, gy + 6.05), 0.05, 0.05, dim(STEEL, 0.8))
L.pool(*at(GS - 4.5, 0), 5.2, 0xffd9b8, 0.1, oval=1.5, deg=D)
for s, e, d, y in ((GS - 0.9, -8.6, 4, 0), (GS - 0.95, -8.65, 1, 0.44), (GS + 0.95, -8.7, -6, 0), (GS - 0.9, 8.7, -3, 0), (GS + 0.9, 8.6, 5, 0), (GS + 0.92, 8.65, 0, 0.44), (GS - 0.2, -9.6, 88, 0), (GS + 0.2, 9.6, 94, 0)): bale(s, e, d, y)

# ---- both lanes: the start's lines in soft paint, the beam's little boxes, rubber laid down by every pair since May, the wet patch where they warm their tyres
SL = 44.0
for e in (-3.7, 3.7):
    flat('line', SL, SL + 0.14, e - 2.6, e + 2.6, 0xf3c9d2); flat('line', SL - 0.5, SL - 0.42, e - 2.6, e + 2.6, 0xcfe3ea)
    for s in (SL - 0.45, SL + 0.05):
        for o in (-2.75, 2.75): hold(0.5); y = L.gy(R, e + o, s); X.box('paint', e + o - 0.07, e + o + 0.07, s - 0.06, s + 0.06, y, y + 0.16, 0xf0c94a, 'b'); X.box('lamp', e + o - 0.02, e + o + 0.02, s - 0.075, s + 0.075, y + 0.09, y + 0.13, 0xff6a5a, 'bt', True); hold(1.0)
    stain(30.5, e, 2.3, 0.62, 1.5, int(e)); L.burn(at(29.5, e), at(43.2, e + 0.05), 0.05, 1.5, 0.34); L.burn(at(32, e + 0.4), at(40, e + 0.34), -0.06, 1.5, 0.5)
    for o in (-0.76, 0.76): L.skid([at(43.6 + 76.0 * i / 26, e + o + 0.05 * math.sin(i * 0.9 + e) + 0.012 * i * (1 if e > 0 else -0.4)) for i in range(27)], 0.3, 0.44)
    L.burn(at(44, e - 0.35), at(63, e - 0.6), 0.05, 1.5, 0.52)
FS = SL + 201.17                                                     # (an eighth of a mile, 660 ft)
flat('line', SL - 7, FS, -0.05, 0.05, 0xe9dccb, 3.5); [flat('line', SL - 12, FS + 24, e - 0.06, e + 0.06, c, 3.5) for e, c in ((7.4, 0xf3c9d2), (-7.4, 0xcfe3ea))]
L.donut(*at(9.0, 4.0), 4.4, 1.7, 0.6, dark=0.45)

# ---- the finish: its chequers, a lighter gate that says so, a lamp each side for whoever wins (lit by the page)
for i in range(24):
    for j in range(2): e = -7.4 + 14.8 * i / 24; flat('line', FS + 0.5 * j, FS + 0.5 * j + 0.5, e, e + 14.8 / 24, 0xf2ece4 if (i + j) % 2 else 0x3a3440, 9, 0.024)
Y = L.T(*at(FS + 1.2, 0), N_); fy = L.gy(Y); ft = fy + 5.5
for e in (-8.9, 8.9):
    truss(Y, (e, 0, fy), (e, 0, ft + 0.2), 0.3, 0xb4b9c2, 7); Y.box('metal', e - 0.5, e + 0.5, -0.5, 0.5, fy - 0.1, fy + 0.05, 0x7b8088, 'b'); L.solid(Y, e - 0.35, e + 0.35, -0.35, 0.35, ft)
    hold(0.6); Y.box('metal', e - 0.36, e + 0.36, 0.1, 0.24, fy + 3.45, fy + 4.17, 0x2a2631, 'b'); hold(1.0); L.tube(Y, [(e, 0.2, fy + 0.5), (e, 0.2, fy + 3.2)], PINK if e > 0 else CYAN, 0.04)
truss(Y, (-9.05, 0, ft), (9.05, 0, ft), 0.3, 0xb4b9c2, 22); hold(0.4)
for s in (1, -1):
    g = L.T(*at(FS + 1.2, 0), N_ if s > 0 else S_)
    for i in range(4): g.face('lamp', [(-3.0 + 6.0 * (i + p) / 4, 0.26, ft + 0.2 + 1.2 * q) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))], lambda u, v, y: mixed(0xa8dcea, 0xf0a9c4, (y - ft - 0.2) / 1.2), (0, 1, 0), True)
    L.word(g, 0, 0.28, ft + 0.36, 'MAALI', 0.88, PLUM, font='sans', keep=0.3)
hold(0.6); Y.box('metal', -3.08, 3.08, -0.27, 0.27, ft + 1.4, ft + 1.45, 0xece4e8, ''); hold(1.0)

# ---- the board past the finish: the last pair's times and speeds, as the page has them
B = L.T(*at(FS + 11.0, 12.8), N_ - 6); by = L.gy(B); b0, b1 = by + 1.7, by + 4.3
for s in (-1, 1): truss(B, (s * 2.2, -0.25, by), (s * 2.2, -0.25, b1), 0.3); L.solid(B, s * 2.2 - 0.2, s * 2.2 + 0.2, -0.45, -0.05, b1)
hold(0.5); B.box('metal', -2.75, 2.75, -0.1, 0.08, b0, b1, 0x2a2633, ''); hold(1.0); L.tube(B, [(-2.68, 0.11, b0 + 0.07), (2.68, 0.11, b0 + 0.07), (2.68, 0.11, b1 - 0.07), (-2.68, 0.11, b1 - 0.07), (-2.68, 0.11, b0 + 0.07)], PINK, 0.022)
L.halo(B, 0, 0.12, (b0 + b1) / 2, 3.6, 1.7, 0xffb74f, 0.07); L.pool(*L.xz(B, 0, 2.2), 3.0, 0xffa65a, 0.16, oval=1.4, deg=N_)

# ================================================================ the tent, a little hangar of striped cloth, its bar lit, the band out for a smoke
TS, TE = 110.0, -20.6; T = L.T(*at(TS, TE), E_); a, b, H = 6.4, 4.4, 5.3; n = 14; F = T.small(); q = [L.gy(T, u * 0.8, v * 0.8) for u in range(-8, 9) for v in range(-6, 8)]; lo, ty = min(q), max(q) + 0.05
hold(0.6)
for i in range(11): u = -a + 2 * a * i / 11; T.box('boards', u + 0.01, u + 2 * a / 11 - 0.01, -b, b + 0.9, lo - 0.1, ty, dim(0xc09a72, 0.9 + 0.2 * noise(i, 11)), 'b')      # (a floor of boards)
hold(1.0)
arch = lambda i, k=1.0: (-a * k * math.cos(math.pi * i / n), H * k * math.sin(math.pi * i / n) ** 0.82)
for j in range(8):
    v0, v1 = -b + 2 * b * j / 8, -b + 2 * b * (j + 1) / 8
    for i in range(n):
        (p, q), (r, s) = arch(i), arch(i + 1); m = math.pi * (i + 0.5) / n; o = (-math.cos(m), 0, math.sin(m)); hold(0.6); T.face('metal', [(p, v0, ty + q - 0.05), (r, v0, ty + s - 0.05), (r, v1, ty + s - 0.05), (p, v1, ty + q - 0.05)], (0xe9dfd2, 0xd99bb0)[j % 2], o)
        if j % 2 == 0:
            (p, q), (r, s) = arch(i, 0.985), arch(i + 1, 0.985); hold(0.4); T.face('plaster', [(p, v0, ty + q - 0.05), (r, v0, ty + s - 0.05), (r, v1 + 2 * b / 8, ty + s - 0.05), (p, v1 + 2 * b / 8, ty + q - 0.05)], lambda u, v, y: mixed(0xffd9a6, 0xb98a9a, min(1, max(0, (y - ty) / H))), tuple(-e for e in o))
hold(0.6)
for s, c in ((-1, 0xd3c6bd), (1, 0xf0c79a)): T.face('metal' if s < 0 else 'plaster', [(arch(i)[0], -b + 0.02 * s, ty + arch(i)[1] - 0.05) for i in range(n + 1)], c, (0, s, 0))
hold(1.0)
for v in (-1.5, 1.4, b): F.tube('metal', [(arch(i, 0.98 if v < b else 1.0)[0], v, ty + arch(i, 0.98 if v < b else 1.0)[1]) for i in range(n + 1)], 0.05, 0xb9bec6, 5)
hold(0.5)
for i in range(n):                                               # (a board round the mouth, bulbs on it)
    (p, q), (r, s), (e, f), (g, h) = arch(i), arch(i + 1), arch(i + 1, 1.09), arch(i, 1.09); T.face('paint', [(p, b + 0.03, ty + q), (r, b + 0.03, ty + s), (e, b + 0.03, ty + f), (g, b + 0.03, ty + h)], 0x5a3a5c, (0, 1, 0)); T.face('paint', [(g, b + 0.03, ty + h), (e, b + 0.03, ty + f), (e, b - 0.2, ty + f), (g, b - 0.2, ty + h)], 0x8a5a7c, (p + r, 0, 2)); T.face('sheet', [(p, b - 0.02, ty + q), (r, b - 0.02, ty + s), (e, b - 0.02, ty + f), (g, b - 0.02, ty + h)], 0x4a3048, (0, -1, 0))
for i in range(2 * n + 1): m = math.pi * i / (2 * n); hold(0.15); F.lathe('lamp', -a * 1.045 * math.cos(m), b + 0.08, [(0.0, ty - 0.06 + 1.045 * H * math.sin(m) ** 0.82), (0.055, ty + 1.045 * H * math.sin(m) ** 0.82), (0.0, ty + 0.06 + 1.045 * H * math.sin(m) ** 0.82)], (0xffd59a, 0xffb0c4)[i % 2], 5, cap=False)
hold(1.0)
# the word on its frame over the mouth
hold(0.5); wy = ty + H * 1.09 + 0.15; [F.bar('metal', (u, b - 0.15, ty + H * 0.98), (u, b - 0.15, wy + 0.95), 0.06, 0.06, 0x6b6c75) for u in (-3.0, -1.0, 1.0, 3.0)]; [F.bar('metal', (-3.6, b - 0.13, q), (3.6, b - 0.13, q), 0.05, 0.05, 0x6b6c75) for q in (wy + 0.08, wy + 0.82)]; hold(1.0)
hold(0.4); T.box('metal', -3.75, 3.75, b - 0.24, b - 0.12, wy - 0.16, wy + 1.24, 0x2e2740, ''); hold(1.0); L.neon(T, 0, b - 0.1, wy + 0.02, 'LÄHTÖLUPA', 0.92, CYAN, halo=0.1, solid=0x35506a); L.tube(T, [(-3.7, b - 0.08, wy - 0.12), (3.7, b - 0.08, wy - 0.12), (3.7, b - 0.08, wy + 1.2), (-3.7, b - 0.08, wy + 1.2), (-3.7, b - 0.08, wy - 0.12)], PINK, 0.026)
for p, q in (((-a, b), (-a, -b)), ((-a, -b), (a, -b)), ((a, -b), (a, b))): L.S.wall(L.xz(T, *p), L.xz(T, *q), top=ty + 4.0, both=True)
L.pool3(T, 0, 0.2, ty + 0.015, 6.0, 4.2, 0xffd9a0, 0.26); L.pool(*L.xz(T, 0, b + 2.4), 4.6, 0xffc98a, 0.3, oval=1.5, deg=E_); L.pool(*L.xz(T, 0, b + 3.2), 5.4, CYAN, 0.07, oval=1.4, deg=E_)
# the bar, right hand half
hold(0.65); T.box('boards', 0.4, 5.0, -1.7, -1.1, ty - 0.1, ty + 1.05, 0x7fa8b4, 'b'); T.box('wood', 0.3, 5.1, -1.8, -0.95, ty + 1.05, ty + 1.12, WOOD, ''); hold(1.0); L.tube(T, [(0.45, -1.05, ty + 0.98), (4.95, -1.05, ty + 0.98)], PINK, 0.02); L.solid(T, 0.3, 5.1, -1.8, -0.95, ty + 1.12)
for q in (1.25, 1.75, 2.25):
    T.box('wood', 0.7, 4.7, -3.75, -3.45, ty + q, ty + q + 0.05, 0x9a744f, ''); r = L.r
    for i in range(13): u = 0.85 + i * 0.3; c = (0x7fae8a, 0xd9945a, 0xc9d9dc, 0x9a4a55, 0xe8cf7a)[int(noise(i, q * 4) * 5) % 5]; h = 0.2 + 0.09 * noise(i, q, 3); hold(0.5); F.lathe('glass' if i % 3 else 'paint', u, -3.6, [(0.045, ty + q + 0.05), (0.045, ty + q + 0.05 + h * 0.65), (0.017, ty + q + 0.05 + h)], c, 5); hold(1.0)
[T.box('wood', u, u + 0.06, -3.75, -3.45, ty, ty + 2.6, 0x8a6646, 'b') for u in (0.64, 4.7)]; L.halo(T, 2.7, -3.9, ty + 1.8, 2.6, 1.2, 0xffc27a, 0.2)
for u, c in ((0.9, 0xd9c36a), (1.25, 0xe6d9b0)): F.lathe('metal', u, -1.4, [(0.05, ty + 1.12), (0.05, ty + 1.45), (0.03, ty + 1.5)], 0xd6d8dc, 7); F.bar('paint', (u, -1.36, ty + 1.45), (u, -1.28, ty + 1.68), 0.04, 0.03, c)
for i, u in enumerate((1.9, 2.15, 3.3, 4.4)): F.lathe('milk', u, -1.2 + 0.08 * (i % 2), [(0.033, ty + 1.12), (0.04, ty + 1.24)], (0xf0c060, 0xffe9b0, 0xf0c060, 0xd98a7a)[i], 7)
for u in (1.2, 2.3, 3.4, 4.3): F.lathe('paint', u, -0.45 + 0.1 * noise(u, 1), [(0.2, ty), (0.03, ty + 0.04), (0.03, ty + 0.68), (0.17, ty + 0.7), (0.17, ty + 0.77), (0.0, ty + 0.78)], 0xc8566a, 9)
# the stage of pallets, left: a kit, a double bass on its stand, an amplifier, the microphone
hold(0.7); T.box('wood', -5.2, -0.9, -3.7, -0.7, ty - 0.1, ty + 0.3, 0xb8946a, 'b'); hold(1.0); L.solid(T, -5.2, -0.9, -3.7, -0.7, ty + 0.9); sy = ty + 0.3; L.halo(T, -3.0, -4.2, ty + 1.7, 2.4, 1.5, PINK, 0.22)
def drum(u, v, y, r, h, col, upright=True):
    hold(0.5)
    if upright: F.lathe('paint', u, v, [(r, y), (r, y + h)], col, 12); F.lathe('milk', u, v, [(r * 0.98, y + h + 0.005), (0.0, y + h + 0.01)], 0xf6f0e4, 12, cap=False)
    else: P = ring(r, 14); [F.face('paint', [(u + p[0], v, y + p[1]), (u + q[0], v, y + q[1]), (u + q[0], v - h, y + q[1]), (u + p[0], v - h, y + p[1])], col, (p[0], 0, p[1])) for p, q in zip(P, P[1:] + P[:1])]; F.face('milk', [(u + p, v + 0.005, y + q) for p, q in P], 0xf6f0e4, (0, 1, 0)); F.face('paint', [(u + p * 0.45, v + 0.01, y + q * 0.45) for p, q in P], 0xd9566a, (0, 1, 0))
    hold(1.0)
drum(-3.3, -2.0, sy + 0.3, 0.29, 0.4, 0xc8566a, False); drum(-3.62, -2.25, sy + 0.62, 0.16, 0.2, 0xc8566a); drum(-3.05, -2.25, sy + 0.62, 0.16, 0.2, 0xc8566a); drum(-2.75, -2.6, sy + 0.4, 0.19, 0.14, 0xd6d8dc); drum(-3.95, -2.7, sy + 0.12, 0.22, 0.4, 0xc8566a); drum(-3.3, -3.1, sy, 0.16, 0.5, 0x33303a)
for u, v, h, r in ((-4.15, -2.1, 1.25, 0.23), (-2.5, -2.15, 1.15, 0.25), (-2.45, -2.75, 0.85, 0.17)): F.bar('metal', (u, v, sy), (u, v, sy + h), 0.02, 0.02, STEEL); F.lathe('metal', u, v, [(r, sy + h), (0.05, sy + h + 0.04), (0.0, sy + h + 0.05)], 0xe0bf62, 10, cap=False)
bx = [(0.0, 0.0), (0.2, 0.02), (0.31, 0.14), (0.33, 0.32), (0.24, 0.48), (0.17, 0.58), (0.2, 0.74), (0.25, 0.88), (0.21, 1.02), (0.08, 1.1)]; bx = bx + [(-p, q) for p, q in bx[:0:-1]]; Q = lambda p, d: (-1.75 + p[0], -2.3 - 0.16 * p[1] + d, sy + 0.12 + p[1]); hold(0.6)
F.face('wood', [Q(p, 0.1) for p in bx], 0xb5683a, (0, 1, 0.15)); F.face('wood', [Q(p, -0.1) for p in bx], 0x8a4a2a, (0, -1, 0)); [F.face('wood', [Q(p, 0.1), Q(q, 0.1), Q(q, -0.1), Q(p, -0.1)], 0x8a4a2a, (p[0] + q[0], 0, p[1] + q[1] - 1.1)) for p, q in zip(bx, bx[1:] + bx[:1])]
F.bar('wood', Q((0, 0.75), 0.14), Q((0, 1.78), 0.1), 0.05, 0.05, 0x33262a); F.bar('wood', Q((0, 0.36), 0.12), Q((0, 0.52), 0.13), 0.14, 0.03, 0xd9b48a); F.bar('metal', Q((0, -0.12), 0), Q((0, 0.02), 0), 0.02, 0.02, STEEL); F.lathe('wood', *Q((0, 1.8), 0.08)[:2], [(0.05, sy + 1.82), (0.06, sy + 1.96), (0.02, sy + 2.04)], 0x6a3a2a, 6); hold(1.0)
hold(0.5); F.box('paint', -4.95, -4.3, -3.4, -3.05, sy, sy + 0.55, 0x5f8f8c, 'b'); F.face('plaster', [(-4.88, -3.04, sy + 0.05), (-4.37, -3.04, sy + 0.05), (-4.37, -3.04, sy + 0.42), (-4.88, -3.04, sy + 0.42)], 0xd9cba6, (0, 1, 0)); hold(1.0)
for u, v in ((-2.9, -1.2), (-1.5, -1.1)): F.bar('metal', (u, v, sy), (u, v, sy + 1.45), 0.02, 0.02, STEEL); F.lathe('metal', u, v, [(0.14, sy), (0.02, sy + 0.03)], DARK, 8); F.bar('metal', (u, v, sy + 1.43), (u, v + 0.12, sy + 1.5), 0.05, 0.06, 0x33343b)
L.speakers(*L.xz(T, -5.3, 1.6), E_ - 12, 2)
# the terrace before it
for ds, e, c in ((-4.4, -13.6, ROSE), (-0.2, -12.9, SKY), (4.2, -13.8, 0xe9c46a)):
    L.parasol(*at(TS + ds, e), c); L.reel(*at(TS + ds, e), 0.5, 0.74)
    for i in range(3): q = 2.1 * i + ds; cx, cz = at(TS + ds + 1.05 * math.sin(q), e + 1.05 * math.cos(q)); L.chair(cx, cz, D + 90 + math.degrees(q) + (14, -20, 6)[i], (0x5f9ea8, 0xb86f86, 0xc9a24d)[(i + int(ds > 0)) % 3])
L.lights([at(TS - 7.6, -15.4), at(TS - 5.0, -10.6), at(TS + 1.5, -10.8), at(TS + 7.4, -11.2), at(TS + 7.8, -15.6)], h=3.7, cols=(WARM, 0xffc0a8)); L.aframe(*at(TS - 7.0, -11.6), E_ - 25, [('TÄNÄÄN', 0.135, 0xffd2a0), ('ROCK', 0.21, 0xf4a6bd), ('KLO 20', 0.17, 0xf4f0e6)])

# ================================================================ something to eat, across the strip
L.trailer(*at(78.5, 17.4), W_, 'LETTUJA', 0xe9b3c4, CREAM, PINK); L.trailer(*at(86.2, 17.7), W_ - 4, 'BURGERI', 0xa7d3cf, CREAM, AMBER); hold(0.5)
for s, e, d in ((78.5, 17.4, W_), (86.2, 17.7, W_ - 4)): C = L.T(*at(s, e), d); y = max(L.gy(C, u, v) for u in (-2.2, 2.2) for v in (-1.05, 1.05)); C.box('metal', -1.35, 0.9, 0.66, 0.74, y + 2.74, y + 3.28, 0x33293f, '')       # (a dark board behind each name)
hold(1.0)
for s, e, d in ((77.6, 12.6, 6), (81.8, 12.0, -8), (86.6, 12.8, 3), (90.6, 12.2, 82)): L.picnic(*at(s, e), D + d)
L.lights([at(74.6, 15.0), at(75.4, 10.6), at(83.8, 10.2), at(92.6, 10.8), at(92.0, 15.4)], h=3.8, cols=(WARM, 0xffd0a0)); L.rubbish(*at(82.4, 15.6)); L.flags(*at(73.6, 17.4), 6.8, (ROSE, CREAM, SKY), D / 57 + 0.5); L.flags(*at(94.2, 17.6), 6.8, (SKY, CREAM, 0xf0c76a), D / 57 + 0.6)
for s, c in ((95.6, 0x8fb8c4), (97.0, 0xd99bb0)):                 # (and what else a crowd needs)
    C = L.T(*at(s, 21.2), W_); y = L.gy(C); hold(0.6); C.box('paint', -0.55, 0.55, -0.55, 0.55, y, y + 2.1, c, 'b'); C.box('paint', -0.6, 0.6, -0.6, 0.6, y + 2.1, y + 2.3, WHITE, 'b'); C.small().box('paint', -0.4, 0.4, 0.55, 0.57, y + 0.12, y + 1.95, mixed(c, 0xffffff, 0.45), 'bs'); [C.small().box('metal', -0.25, 0.25, 0.57, 0.575, y + 1.6 + 0.07 * i, y + 1.63 + 0.07 * i, 0x55565e, 'swe') for i in range(3)]; C.small().box('metal', 0.24, 0.34, 0.57, 0.6, y + 1.0, y + 1.06, STEEL, 's'); hold(1.0); L.solid(C, -0.6, 0.6, -0.6, 0.6, y + 2.2)

# ================================================================ the aeroplane that stayed: high wing, one propeller, no letters on it; chairs in its shade
A = L.T(*at(35.5, 22.6), W_ + 14); ay = L.gy(A); BODY = [(3.25, 0.30, 1.05, 1.62), (3.1, 0.44, 0.93, 1.72), (2.5, 0.52, 0.85, 1.80), (1.75, 0.55, 0.8, 1.86), (1.12, 0.56, 0.78, 2.46), (-0.35, 0.56, 0.8, 2.46), (-1.35, 0.44, 0.92, 2.12), (-2.4, 0.3, 1.1, 1.86), (-3.9, 0.13, 1.34, 1.76), (-4.55, 0.04, 1.45, 1.7)]
oval = lambda v, w, y0, y1: [((abs(math.cos(t)) ** 0.7) * math.copysign(w, math.cos(t)), v, ay + (y0 + y1) / 2 + (abs(math.sin(t)) ** 0.75) * math.copysign((y1 - y0) / 2, math.sin(t))) for t in (2 * math.pi * i / 12 for i in range(12))]
hold(0.8); loft(A, [oval(*q) for q in BODY], lambda u, v, y: CREAM if y > ay + 1.2 else mixed(0xd97a8a, 0x8a5a86, min(1, max(0, (2.4 - v) / 6))))
wing = lambda u, k, dy: [(u, 0.45 + (v - 0.45) * k, ay + 2.52 + dy + (y - 2.52) * k) for v, y in ((1.22, 2.52), (0.95, 2.63), (0.35, 2.66), (-0.42, 2.5), (0.35, 2.46), (0.95, 2.45))]
loft(A, [wing(u, k, 0.03 * abs(u) / 2) for u, k in ((-5.45, 0.45), (-5.15, 0.8), (-2.6, 1.0), (0, 1.0), (2.6, 1.0), (5.15, 0.8), (5.45, 0.45))], lambda u, v, y: 0xd97a8a if abs(u) > 4.4 else 0xf6eedf)
loft(A, [[(u, v, ay + 1.62 + o) for v, o in ((-3.55, 0.0), (-3.9, 0.05), (-4.55, 0.0), (-3.9, -0.04))] for u in (-1.6, 0, 1.6)], CREAM); loft(A, [[(o, v, ay + y) for v, o in ((p, 0.0), ((p + q) / 2, 0.045), (q, 0.0), ((p + q) / 2, -0.045))] for y, p, q in ((1.6, -3.1, -4.65), (2.1, -3.7, -4.72), (2.95, -4.25, -4.85))], 0xd97a8a); hold(1.0)
G2 = 0x3f4c58; a_ = A.small(); a_.face('glass', [(-0.47, 1.76, ay + 1.9), (0.47, 1.76, ay + 1.9), (0.44, 1.19, ay + 2.42), (-0.44, 1.19, ay + 2.42)], G2, (0, 1, 0.8))
for s in (-1, 1):
    for q in ([(1.62, 1.72), (1.12, 2.3), (0.45, 2.3), (0.45, 1.72)], [(0.35, 1.72), (0.35, 2.3), (-0.4, 2.3), (-0.55, 1.72)], [(-0.68, 1.75), (-0.55, 2.26), (-0.85, 2.18), (-1.2, 1.85)]): a_.face('glass', [(s * (0.575 if v > -0.5 else 0.56 + 0.1 * (v + 0.5)), v, ay + y) for v, y in q], G2, (s, 0, 0.1))
    A.bar('metal', (s * 0.52, 0.55, ay + 0.95), (s * 2.7, 0.55, ay + 2.5), 0.05, 0.14, CREAM, skip='az'); A.bar('metal', (s * 0.4, 0.1, ay + 0.9), (s * 1.12, -0.05, ay + 0.3), 0.05, 0.16, CREAM, skip='az')
    a_.lathe('lamp', s * 5.5, 0.5, [(0.0, ay + 2.55), (0.06, ay + 2.6), (0.0, ay + 2.66)], (0xff6a6a, 0x8dffb0)[s > 0], 6, cap=False)
for u, v, r in ((-1.18, -0.05, 0.22), (1.18, -0.05, 0.22), (0, 2.45, 0.19)): L.wheel(a_, u, v, ay + r, r, 0.14, 0xe3e0d8, 4, math.pi / 2)
A.bar('metal', (0, 2.45, ay + 0.3), (0, 2.5, ay + 0.95), 0.07, 0.07, STEEL); a_.tube('metal', [(0.18, 2.75, ay + 0.95), (0.2, 2.7, ay + 0.78), (0.2, 2.5, ay + 0.72)], 0.035, 0x7b8088, 6)
hold(0.6); loft(A, [[(p, v, ay + 1.34 + q) for p, q in ring(r, 8)] for v, r in ((3.24, 0.15), (3.42, 0.11), (3.52, 0.03))], 0xd97a8a, near=True)
for s in (-1, 1): a_.face('sheet', [(s * 0.05, 3.36, ay + 1.30), (s * 0.05 + 0.05, 3.33, ay + 1.38), (s * 0.95 + 0.02, 3.35, ay + 1.34 + s * 0.42 + 0.06), (s * 0.95 - 0.02, 3.37, ay + 1.34 + s * 0.42 - 0.07)], 0x3a3642, (0, 1, 0))
hold(1.0); L.solid(A, -0.6, 0.6, -4.4, 3.3, ay + 2.2); [L.post(A, s * 1.18, -0.05, 0.25, 0.9) for s in (-1, 1)]
p1, p2, p3, p4 = L.xz(A, -5.2, 0.4), L.xz(A, -2.6, 1.1), L.xz(A, 2.6, 1.1), L.xz(A, 5.2, 0.4); L.lights([(*p1, 2.5), (*p2, 2.42), (*p3, 2.42), (*p4, 2.5)], sag=0.22, posts=False, step=0.5, cols=(WARM, 0xffb9a0))
for u, v, d, c in ((2.4, 1.7, 14, 0x5f9ea8), (3.4, 1.5, -22, 0xc9a24d), (4.2, 0.6, -70, 0xb86f86)): L.chair(*L.xz(A, u, v), W_ + 14 + d, c)
bx_, bz_ = L.xz(A, 3.2, 0.3); L.cooler(bx_, bz_, 30, 0xc05a4c); L.boombox(bx_, bz_, W_, y=M.ground(bx_, bz_) + 0.39); L.grill(*L.xz(A, -2.6, 2.4))

# ---- the windsock, limp in the evening, and the low lamps along the strip's edges
wx, wz = at(62.0, 19.5); K = L.T(wx, wz, W_ - 30); y = L.gy(K); K.lathe('metal', 0, 0, [(0.11, y - 0.2), (0.09, y + 0.3), (0.05, y + 6.2)], 0xf1ede4, 7); L.post(K, 0, 0, 0.15, 3); hold(0.45)
SOCK = [(0.12, 6.0, 0.42), (0.62, 5.93, 0.39), (1.1, 5.76, 0.35), (1.55, 5.5, 0.31), (1.95, 5.16, 0.27), (2.25, 4.76, 0.23)]
for i in range(5): loft(K, [[(p * 1.0, v + q * (0.15 + 0.13 * j), y + h + q * (1 - 0.08 * j)) for p, q in ring(r, 10)] for j, (v, h, r) in list(enumerate(SOCK))[i:i + 2]], (0xf08a4a, 0xf6efe2)[i % 2], 'sheet', (False, False))
hold(1.0); L.k.lathe('lamp', *L.S.uv((wx, wz)), [(0.0, y + 6.2), (0.08, y + 6.28), (0.0, y + 6.38)], 0xff5a50, 6)
for i in range(13):
    for e in (-15.0, 15.0): lx, lz = at(-6 + i * 22, e); u, v = L.S.uv((lx, lz)); y = M.ground(lx, lz); L.f.lathe('paint', u, v, [(0.12, y), (0.1, y + 0.05), (0.035, y + 0.08), (0.035, y + 0.24)], 0xe8a13c, 6); hold(0.15); L.f.lathe('lamp', u, v, [(0.06, y + 0.24), (0.06, y + 0.32), (0.0, y + 0.37)], (0xfff0c8, 0xbfe6ff)[i % 2 == 0], 6); hold(1.0); L.pool(lx, lz, 1.3, (0xffe2a8, 0xa8dcff)[i % 2 == 0], 0.2, 8)
Z = L.T(*at(6.0, -17.0), N_ - 25); y = L.gy(Z); hold(0.5); Z.box('metal', -1.1, 1.1, -0.12, 0.12, y + 0.25, y + 1.05, 0x33303a, ''); [Z.box('metal', u - 0.04, u + 0.04, -0.04, 0.04, y - 0.1, y + 0.25, STEEL, 'b') for u in (-0.8, 0.8)]
for s in (0, 180): z = L.T(*at(6.0, -17.0), N_ - 25 + s); z.face('lamp', [(-1.02, 0.13, y + 0.33), (1.02, 0.13, y + 0.33), (1.02, 0.13, y + 0.97), (-1.02, 0.13, y + 0.97)], 0xd9525a, (0, 1, 0), True); L.word(z, 0, 0.145, y + 0.45, '18-36', 0.42, 0xfff4e6, 'lamp', lit=True, keep=0.2)
hold(1.0); L.solid(Z, -1.1, 1.1, -0.15, 0.15, y + 1.05)

# ================================================================ the birdwatchers' tower on the meadow: a drum of grey slats on a deck, open all round at eye height, a winding stair; tonight the speaker's
cx, cz = 5714.3, 630.5; V = L.T(cx, cz, math.degrees(math.atan2(-(5710.9 - cx), 632.2 - cz))); vy = L.gy(V); v_ = V.small(); GREY = 0xa39c94; n = 40; hold(0.75)
for i in range(n):
    t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); k = dim(GREY, 0.82 + 0.36 * noise(i, 7)); door = abs((t - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < 0.24
    for y0, y1 in ((0.15, 2.35), (3.65, 5.9)):
        if door and y1 > 3: y1, y0 = 5.9, 5.0
        w = 0.155; V.face('wood', [(2.55 * c - e * s * w, 2.55 * s + e * c * w, vy + q) for e, q in ((-1, y0), (1, y0), (1, y1), (-1, y1))], k, (c, s, 0)); v_.face('wood', [(2.5 * c - e * s * w, 2.5 * s + e * c * w, vy + q) for e, q in ((-1, y0), (1, y0), (1, y1), (-1, y1))], dim(k, 0.75), (-c, -s, 0))
    if i % 5 == 0: v_.bar('wood', (2.45 * c, 2.45 * s, vy), (2.45 * c, 2.45 * s, vy + 5.85), 0.12, 0.12, dim(GREY, 0.75), skip='az')
for q, r, c in ((1.1, 2.48, 0xb3a58f), (3.45, 2.66, 0x8d857d), (4.5, 2.48, 0xb3a58f), (5.88, 2.7, 0x7d766f)): V.lathe('wood', 0, 0, [(0.0, vy + q - 0.12), (r, vy + q - 0.12), (r, vy + q), (0.0, vy + q)] if q != 3.45 else [(r, vy + q - 0.1), (r + 0.06, vy + q + 0.05), (r - 0.25, vy + q + 0.05)], c, 20, cap=False)
for i in range(17):                                              # (the stair, once round its post and up to the door)
    t = math.pi / 2 - 2.5 + i * 0.29; y = vy + 0.26 * (i + 1); q0, q1 = [(0.08 * math.cos(b), 3.6 + 0.08 * math.sin(b)) for b in (t, t + 0.36)], [(1.0 * math.cos(b), 3.6 + 1.0 * math.sin(b)) for b in (t + 0.36, t)]; hold(0.7); V.face('metal', [(*p, y) for p in (*q0, *q1)], 0xa9afb7, (0, 0, 1)); v_.face('metal', [(*p, y - 0.04) for p in (*q0, *q1)], 0x7b8088, (0, 0, -1)); v_.bar('metal', (1.0 * math.cos(t), 3.6 + 1.0 * math.sin(t), y), (1.0 * math.cos(t), 3.6 + 1.0 * math.sin(t), y + 1.0), 0.025, 0.025, STEEL, skip='az')
hold(1.0); V.tube('metal', [(math.cos(t), 3.6 + math.sin(t), vy + 0.26 * (i + 1) + 1.0) for i in range(17) for t in (math.pi / 2 - 2.5 + i * 0.29,)], 0.03, 0xb4b9c2, 4); V.lathe('metal', 0, 3.6, [(0.07, vy - 0.1), (0.07, vy + 5.6)], 0xa9afb7, 7)
L.S.post(cx, cz, 2.6, vy + 5.5); L.post(V, 0, 3.6, 1.0, 4.5); hold(0.2); v_.lathe('lamp', 0, 0, [(0.0, vy + 3.05), (0.16, vy + 3.12), (0.0, vy + 3.3)], 0xffd9a0, 8); hold(1.0); L.pool3(V, 0, 0, vy + 1.13, 2.4, 2.4, 0xffc98a, 0.4)
for q in (0.5, 1.25, 2.4): c, s = math.cos(q), math.sin(q); loft(V, [[(2.72 * c + d * c - r * s * p, 2.72 * s + d * s + r * c * p, vy + 5.45 + r * h) for p, h in ring(1.0, 8)] for d, r in ((0.0, 0.07), (0.25, 0.1), (0.5, 0.26))], 0xc9c6c0, 'sheet', (True, False), True)        # (horns on its rim: the speaker's voice)

# (its ramp of boards, down to the path to the north east)
U = L.T(cx + 2.6 * 0.72, cz - 2.6 * 0.69, 180 + 46); hold(0.7)
for i in range(9): h0, h1 = 1.1 - 0.12 * i, 1.1 - 0.12 * (i + 1); y0, y1 = max(vy + h0, L.gy(U, 0, i * 1.1) + 0.05), max(vy + h1, L.gy(U, 0, i * 1.1 + 1.1) + 0.05); U.face('boards', [(-0.75, i * 1.1, y0), (0.75, i * 1.1, y0), (0.75, i * 1.1 + 1.1, y1), (-0.75, i * 1.1 + 1.1, y1)], dim(0xb3a58f, 0.92 + 0.14 * noise(i, 4)), (0, 0, 1)); [U.small().face('wood', [(o * 0.75, i * 1.1, y0), (o * 0.75, i * 1.1 + 1.1, y1), (o * 0.75, i * 1.1 + 1.1, y1 - 0.14), (o * 0.75, i * 1.1, y0 - 0.14)], 0x8d857d, (o, 0, 0)) for o in (-1, 1)]; [U.small().bar('wood', (o * 0.75, i * 1.1, L.gy(U, o * 0.75, i * 1.1) - 0.05), (o * 0.75, i * 1.1, y0 + 0.95), 0.07, 0.07, 0x8d857d, skip='az') for o in (-1, 1) if i % 2 == 0]
for o in (-1, 1): U.bar('metal', (o * 0.75, 0, vy + 2.05), (o * 0.75, 8.8, max(vy + 0.14, L.gy(U, 0, 8.8) + 0.05) + 0.95), 0.04, 0.05, 0xb4b9c2)
hold(1.0)

# ---- the low rope on its stakes that keeps walkers off the meadow
for e, s0, s1 in ((-15.7, -8, 30), (15.6, -8, 29), (15.8, 126, 146)):
    m = round((s1 - s0) / 4.6); P = [at(s0 + (s1 - s0) * i / m, e + 0.25 * noise(i, e)) for i in range(m + 1)]
    for i, (x, z) in enumerate(P):
        u, v = L.S.uv((x, z)); y = M.ground(x, z); hold(0.7); L.f.lathe('wood', u, v, [(0.075, y - 0.05), (0.07, y + 0.62)], dim(0x9a8468, 0.85 + 0.3 * noise(i, e, 2)), 6); hold(1.0)
        if i: (x0, z0), n = P[i - 1], 5; u0, v0 = L.S.uv((x0, z0)); y0 = M.ground(x0, z0); r = lambda t: (u0 + (u - u0) * t, v0 + (v - v0) * t, y0 + (y - y0) * t + 0.52 - 0.3 * (1 - (2 * t - 1) ** 2)); [L.f.bar('wood', r(j / n), r((j + 1) / n), 0.025, 0.025, 0xc9b592, skip='az') for j in range(n)]

# ---- light over the start, the timekeeper's table, tyres and tools where the next pair wait
L.flood(*at(38.0, -16.2), E_, 8.5, 2, COOL, 10, 0.1); L.flood(*at(58.0, 16.6), W_, 8.5, 2, 0xffe6c4, 10, 0.11); L.flood(*at(98.5, -17.5), E_ - 10, 8.5, 2, 0xffe6c4, 9, 0.1); L.flood(*at(FS - 6, -16.8), E_, 8.5, 2, COOL, 9, 0.1)
L.gazebo(*at(45.6, 11.8), W_, 3.0, 0xa991cf, 0x8f7ab8); Q = L.T(*at(45.6, 11.2), W_); y = L.gy(Q); hold(0.6); Q.box('wood', -0.95, 0.95, -0.35, 0.35, y + 0.72, y + 0.76, 0xd9d2c4, ''); [Q.small().bar('metal', (s * 0.8, e * 0.28, y), (s * 0.8, -e * 0.28, y + 0.72), 0.03, 0.03, STEEL, skip='az') for s in (-1, 1) for e in (-1, 1)]
for u, c in ((-0.45, 0xbfe6ff), (0.2, 0xffd0a0)): q = Q.small(); q.face('sheet', [(u - 0.2, -0.05, y + 0.78), (u + 0.2, -0.05, y + 0.78), (u + 0.2, 0.03, y + 1.06), (u - 0.2, 0.03, y + 1.06)], 0x33303a, (0, 1, 0)); hold(0.2); q.face('lamp', [(u - 0.18, -0.06, y + 0.8), (u + 0.18, -0.06, y + 0.8), (u + 0.18, 0.015, y + 1.04), (u - 0.18, 0.015, y + 1.04)], c, (0, -1, 0), True); hold(0.6)
hold(1.0); L.solid(Q, -0.95, 0.95, -0.35, 0.35, y + 0.8); L.chair(*at(45.3, 12.5), W_ + 8, 0x5f9ea8); L.speakers(*at(48.6, 12.8), W_ + 30, 2)
L.tyres(*at(30.2, -13.2), 4); L.tyres(*at(31.0, -13.4), 2); L.jack(*at(27.6, -8.4), 40); L.cones([at(SL - 2, 0.0), at(SL - 5, 0.0), at(26, -7.4), at(26, 7.4), at(20, 7.6), at(20, -7.6)]); L.cabinet(L.T(*at(28.4, 13.4), W_), 0, 0, L.gy(R, 13.4, 28.4), 0xc8566a); L.tyres(*at(29.6, 13.2), 3)
L.drums(*at(31.4, -8.7), 20, 1, (0x5a86a8,)); L.bike(*at(94.6, 13.4), S_ + 200, 0x7a2b40); L.moped(*at(95.9, 13.2), S_ + 212, 0x7fc0c4); L.barrel(*at(69.6, -14.6)); [L.chair(*at(s, e), D + d, c) for s, e, d, c in ((68.6, -15.6, 300, 0xb86f86), (70.6, -15.8, 250, 0x5f9ea8), (71.0, -14.0, 170, 0xc9a24d))]

# ================================================================ the cars: the fast ones one behind the other for their turn, the rest in two lines, noses to the middle
for s, e, d, c in ((33.0, -10.9, -2, 'evo6 #c80d14'), (26.6, -10.7, 3, 'delta #f0efe9'), (20.2, -11.0, -1, 'escort2 #e0b01c'), (34.0, 10.8, 2, 'r32 ~3a3e44'), (27.6, 11.0, -3, 'm3 ~8a1420'), (21.2, 10.7, 1, 'supra #d4500f')): L.car(*at(s, e), S_ + d, c)
for s, c in ((62.2, 'belair #7fa9c4'), (65.4, 'mustang #17402a'), (68.6, 'belair #a3161c'), (75.4, 'v940 #14233f'), (78.4, 'v940 #f1f1ec'), (84.6, 'e36 #5a2f94'), (87.4, 'e36 #b01217'), (90.4, 'm3 ~c9ccd0')): L.car(*at(s, -11.4 + 0.5 * noise(s, 1)), E_ + 7 * noise(s, 2) - 3.5, c)
for s, c in ((63.6, 'mustang #0c0c0e'), (66.8, 'belair #2f9c9a'), (70.0, 'escort2 #eeeeea'), (100.8, 'evo6 #1c3f8f'), (103.8, 'r32 #e9ebec'), (109.6, 'delta #b80f14'), (112.6, 'v940 #5a1418')): L.car(*at(s, 11.5 + 0.5 * noise(s, 3)), W_ + 7 * noise(s, 4) - 3.5, c)
for s, e, d, c in ((123.4, -11.6, E_ + 24, 'mustang #8f1216'), (128.0, -11.0, E_ - 28, 'belair #0d0d0f')): L.car(*at(s, e), d, c)      # (two old friends beside the tent, bonnets together)
L.under(*at(34.0, 10.8), S_ + 2 - 180, CYAN, 0.55); L.under(*at(100.8, 11.5 + 0.5 * noise(100.8, 3)), W_ - 180, PINK, 0.5)
for s, e, r in ((65.0, -11.0, 0.5), (78.0, -12.0, 0.45), (87.0, -10.8, 0.55), (66.4, 11.6, 0.5), (103.4, 11.2, 0.5), (33.0, -9.7, 0.4), (72.6, -11.2, 0.6), (95.0, 11.4, 0.45)): stain(s, e, r, 0.66, 1.2, int(s))
L.done()
