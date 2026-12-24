"""Vanaja, where Hämeenlinna built lorries and buses: the first left on 1 August 1945, the last at the end of 1971. The long assembly hall by the edge of town (the map has none of it: its wall, windows,
doors and roof are made here, on the air photo's own lines), the factory's name in tall letters on its roof, the gate with its bar up, and two bonneted lorries
of the fifties come home for an evening: a green one on the stone where the works keep a vehicle on show, a red one at the door it was built behind, a bare
chassis waiting for its cab. The old hands' own cars stand in the lot. The lorries are no real make's.
    <Blender python> tools/hel/blender/cars_vanaja.py"""
import math

from carlife import AMBER, CREAM, CYAN, DARK, Life, M, RUBBER, STEEL, WARM, WHITE, WOOD
from hel import dim, mixed
from parts import hold, soft
from shapes import flat, skin

L = Life('cars_vanaja', (5512.0, 2840.0), 'hml')
at = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
CHROME, BLACK = 0xd6d8dc, 0x26262c


def spin(T, part, c, ax, prof, col, n=12, lit=False):
    """A round thing about a level axis through c (u, v, y): ax 'u' or 'v', prof [(radius, how far along it)...]."""
    for (r0, o0), (r1, o1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, o1 - o0) or 1; nr, no = (o1 - o0) / l, (r0 - r1) / l; no = -no if prof[-1][1] < prof[0][1] and nr < 0 else no; nr = abs(nr)
        for k in range(n):
            A = [2 * math.pi * (k + e) / n for e in (0, 1)]; f = lambda r, o, a: (*T.P(*((c[0] + o, c[1] + r * math.cos(a)) if ax == 'u' else (c[0] + r * math.cos(a), c[1] + o))), c[2] + r * math.sin(a))
            g = lambda a: T.D((no, nr * math.cos(a), nr * math.sin(a)) if ax == 'u' else (nr * math.cos(a), no, nr * math.sin(a))); q = [(r0, o0, A[0]), (r0, o0, A[1]), (r1, o1, A[1]), (r1, o1, A[0])]
            if r1 < 1e-4: q = q[:3]
            elif r0 < 1e-4: q = [q[0], q[2], q[3]]
            m = len(T.k.f); T.k._smooth(part, [f(*e) for e in q], [g(e[2]) for e in q], [soft(col)] * len(q)); [setattr(e, 'lit', lit) for e in T.k.f[m:]]


def lorry(x, z, deg, col, roof=CREAM, disc=0xe9dfc8, load=None, bare=False, sign='KULJETUS'):
    """A bonneted lorry of the fifties, 7 m long, its nose the way deg looks: a round bonnet between swept wings, a split windscreen, a bed of planks. bare: its
    frame, wheels and engine alone. It is made on a level floor and then laid on the ground its axles stand on."""
    T = L.T(x, z, deg + 90); F = T.small(); marks = (len(L.k.f), len(L.f.f)); R, front, back = 0.47, 2.25, -1.8; S = (-1, 1)
    # the frame, its springs and axles, the tank
    hold(0.5)
    for s in S: T.box('metal', -3.5, 2.95, *sorted((s * 0.34, s * 0.44)), 0.66, 0.84, 0x4a3f3c if bare else 0x3b3c44, ''); [F.bar('metal', (c - 0.62, s * 0.52, 0.66), (c, s * 0.52, 0.5), 0.07, 0.05, BLACK) or F.bar('metal', (c, s * 0.52, 0.5), (c + 0.62, s * 0.52, 0.66), 0.07, 0.05, BLACK) for c in (front, back)]
    for u in (-3.3, -2.3, -0.9, 0.2, 1.4, 2.85): F.box('metal', u - 0.05, u + 0.05, -0.34, 0.34, 0.68, 0.8, 0x4a3f3c if bare else 0x3b3c44, 'we')
    T.bar('metal', (front, -0.9, R), (front, 0.9, R), 0.09, 0.09, BLACK, 'az'); T.bar('metal', (back, -0.9, R), (back, 0.9, R), 0.13, 0.13, BLACK, 'az'); spin(F, 'metal', (back, 0, R), 'v', [(0.05, -0.2), (0.2, -0.08), (0.2, 0.08), (0.05, 0.2)], BLACK, 10); F.tube('metal', [(back, 0, R + 0.03), (0.9, 0, 0.74)], 0.045, 0x55565e, 6)
    # the wheels, the back ones in pairs
    for c, w in ((front, 0.2), (back, 0.46)):
        for s in S:
            v = s * (0.9 if c == front else 0.8); spin(T, 'paint', (c, v, R), 'v', [(0.29, -w / 2), (0.41, -w / 2), (R, -w / 2 + 0.05), (R, w / 2 - 0.05), (0.41, w / 2), (0.29, w / 2)], RUBBER, 16)
            q = [(0.3, 0.0), (0.27, -0.05), (0.18, 0.02), (0.09, 0.05), (0.08, 0.1), (0.0, 0.11)] if c == front else [(0.3, 0.0), (0.27, -0.03), (0.2, -0.15), (0.12, -0.15), (0.11, 0.0), (0.0, 0.02)]; o = v + s * w / 2
            spin(T, 'paint', (c, 0, R), 'v', [(r, o + s * (e - 0.03)) for r, e in q], disc, 14); hold(0.3)
            for i in range(6): a = 1.047 * i; F.face('paint', [(c + r * math.cos(a + d), o + s * (0.01 if c == front else -0.1), R + r * math.sin(a + d)) for r, d in ((0.2, -0.17), (0.255, -0.17), (0.255, 0.17), (0.2, 0.17))], BLACK, (0, s, 0))
            hold(0.5)
    if bare:                                                         # (its engine, radiator and steering, a board across the frame to sit on)
        T.box('metal', 1.75, 2.55, -0.2, 0.2, 0.62, 1.12, 0x7f8f86, ''); F.box('paint', 1.8, 2.5, -0.12, 0.12, 1.12, 1.24, 0x5f7f6f, 'b'); F.box('metal', 1.45, 1.75, -0.17, 0.17, 0.66, 1.0, 0x6f7f78, ''); T.box('metal', 2.78, 2.88, -0.36, 0.36, 0.8, 1.42, 0x55565e, ''); F.box('metal', 2.88, 2.9, -0.31, 0.31, 0.86, 1.36, BLACK, 'w')
        for i in range(4): F.tube('metal', [(1.85 + i * 0.19, 0.2, 1.0), (1.85 + i * 0.19, 0.3, 0.96), (1.7, 0.32, 0.7)], 0.03, 0x9b7a62, 5)
        F.tube('metal', [(1.7, -0.34, 0.9), (1.1, -0.36, 1.45)], 0.022, BLACK, 5); F.tube('paint', [(1.1 + 0.2 * math.cos(a) * 0.6, -0.36 + 0.2 * math.sin(a), 1.45 + 0.2 * math.cos(a) * 0.8) for a in (0.785 * i for i in range(9))], 0.014, BLACK, 4); T.box('wood', -2.9, -0.5, -0.55, 0.55, 0.84, 0.89, WOOD, ''); T.box('wood', 0.6, 0.95, -0.6, 0.6, 0.84, 0.9, dim(WOOD, 0.9), '')
    else:
        sec = [(1.28, 0.74, 1.63), (1.75, 0.68, 1.62), (2.3, 0.585, 1.57), (2.7, 0.50, 1.50), (2.95, 0.44, 1.42), (3.04, 0.41, 1.36)]                 # (the bonnet: where, half its width, its top)
        half = lambda u: next((a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(sec, sec[1:]) if u <= b[0]), 0.41) if u > 1.28 else 0.74
        q = lambda w, h: [(w * math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)), 0.98 + (h - 0.98) * math.sin(a) ** 0.72) for a in (math.pi * i / 10 for i in range(11))]
        hold(0.4); skin(T, 'paint', [[(u, w, 0.74), *[(u, v, y) for v, y in q(w, h)], (u, -w, 0.74)] for u, w, h in sec], col, lambda i, j: (0, sec[i][1] * math.cos(math.pi * (j - 0.5) / 11), 0.2 + math.sin(math.pi * (j - 0.5) / 11)))
        G = [(v * 1.0, y) for v, y in q(0.41, 1.36)]; T.face('metal', [(3.04, 0.41, 0.74), *[(3.04, v, y) for v, y in G[:6]], (3.04, 0, 0.74)], BLACK, (1, 0, 0)); T.face('metal', [(3.04, 0, 0.74), *[(3.04, v, y) for v, y in G[5:]], (3.04, -0.41, 0.74)], BLACK, (1, 0, 0))
        F.tube('metal', [(3.05, 0.41, 0.72), *[(3.05, v, y) for v, y in G], (3.05, -0.41, 0.72)], 0.03, CHROME, 5)
        for i in range(9): v = -0.32 + 0.08 * i; F.box('metal', 3.04, 3.085, v - 0.014, v + 0.014, 0.76, 1.32 - 1.4 * abs(v) ** 2.6, CHROME, 'wb')
        F.tube('metal', [(1.3, 0, 1.645), (2.3, 0, 1.585), (2.95, 0, 1.435), (3.07, 0, 1.36)], 0.014, CHROME, 4); F.lathe('metal', 3.0, 0, [(0.035, 1.4), (0.035, 1.47), (0.0, 1.5)], CHROME, 6)
        for s in S:                                                  # (louvres in its sides)
            for i in range(7): u = 1.55 + 0.11 * i; F.box('paint', u, u + 0.05, *sorted((s * (half(u) + 0.004), s * (half(u) - 0.03))), 1.02, 1.3, dim(col, 0.62), 'b')
        # the wings, from before the wheel over it and down into the running board
        th = [math.radians(a) for a in (-14, 6, 26, 46, 66, 86, 106, 126)]; way = [(front + 0.62 * math.cos(a), R + 0.02 + 0.62 * math.sin(a), math.cos(a), math.sin(a)) for a in th] + [(1.62, 0.83, 0.55, 0.84), (1.38, 0.69, 0.42, 0.9), (1.16, 0.62, 0.1, 1.0)]
        for s in S:
            net = []
            for u, y, nu, ny in way: v0 = min(0.6, half(max(1.3, u)) - 0.03); net.append([(u + nu * o, s * (v0 + (1.1 - v0) * t), y + ny * o) for t, o in ((0, 0), (0.26, 0.055), (0.6, 0.055), (0.87, 0.0), (1.0, -0.09), (1.0, -0.2))])
            skin(T, 'paint', net, dim(col, 0.96), lambda i, j, s=s: (way[i][2] * (1 - j / 5), s * (0.1 + j / 4), way[i][3] * (1 - j / 5.2)))
            T.box('paint', 0.06, 1.2, *sorted((s * 0.8, s * 1.1)), 0.54, 0.6, dim(col, 0.9), ''); T.face('metal', [(1.16, s * 0.6, 0.5), (2.9, s * 0.46, 0.5), (2.9, s * 0.46, 1.1), (1.16, s * 0.6, 1.1)], BLACK, (0, s, 0))
            spin(F, 'metal', (2.74, s * 0.72, 1.2), 'u', [(0.0, -0.2), (0.09, -0.15), (0.125, -0.04), (0.135, 0.02), (0.12, 0.035)], CHROME, 12); hold(0.2); spin(F, 'lamp', (2.74, s * 0.72, 1.2), 'u', [(0.12, 0.034), (0.0, 0.055)], 0xfff0c8, 12, True); hold(0.4); F.bar('metal', (2.72, s * 0.72, 1.1), (2.68, s * 0.72, 0.98), 0.05, 0.05, dim(col, 0.8)); F.lathe('lamp', 2.5, s * 0.98, [(0.03, 1.1), (0.04, 1.14), (0.0, 1.18)], 0xffb04a, 6)
        F.tube('metal', [(3.02, -1.08, 0.6), (3.24, -0.98, 0.6), (3.3, -0.6, 0.6), (3.3, 0.6, 0.6), (3.24, 0.98, 0.6), (3.02, 1.08, 0.6)], 0.075, roof, 6); T.face('metal', [(3.03, -0.45, 0.5), (3.03, 0.45, 0.5), (3.03, 0.42, 0.76), (3.03, -0.42, 0.76)], dim(col, 0.8), (1, 0, 0)); [F.bar('metal', (2.9, s * 0.39, 0.7), (3.28, s * 0.39, 0.62), 0.06, 0.08, BLACK) for s in S]
        # the cab: rings of points from its foot to its roof, the split screen's middle standing a little forward
        lev = [(0.60, 1.30, 0.10, 0.96), (1.1, 1.32, 0.08, 1.0), (1.56, 1.30, 0.08, 1.0), (1.66, 1.27, 0.09, 0.985), (2.1, 1.13, 0.14, 0.93), (2.24, 1.06, 0.2, 0.88), (2.33, 0.92, 0.33, 0.74), (2.37, 0.72, 0.5, 0.42), (2.38, 0.61, 0.6, 0.0)]
        def loop(y, a, b, w): h = [(a + 0.06, 0), (a + 0.055, 0.035), (a - 0.05, w * 0.8), (a - 0.15, w * 0.95), (a - 0.28, w), (b + 0.3, w), (b + 0.1, w * 0.98), (b, w * 0.86), (b, w * 0.45), (b, 0)]; return [(u, v, y) for u, v in h] + [(u, -v, y) for u, v in h[-2:0:-1]]
        P = [loop(*e) for e in lev]; N = len(P[0]); G = [[P[j][i] for j in range(len(P))] for i in range(N)]; hole = {i for a in (1, 4, 8) for i in (a, (N - 1 - a) % N)}
        skin(T, 'paint', G, lambda i, j: None if j == 3 and i in hole else col if j < 2 else roof, lambda i, j: (G[i][j][0] + G[(i + 1) % N][j][0] - 1.4, G[i][j][1] + G[(i + 1) % N][j][1], (lev[j][0] - 1.7) * (j > 3) * 2), closed=True)
        for i in hole: e = (i + 1) % N; q4 = [G[i][3], G[e][3], G[e][4], G[i][4]]; T.face('glass', q4, 0x3f4c5c, (q4[0][0] + q4[1][0] - 1.4, q4[0][1] + q4[1][1], 0)); F.tube('metal', [*q4, q4[0]], 0.013, 0x4a4b52 if i in (4, N - 5) else BLACK, 4)
        F.box('metal', 1.12, 1.36, -0.72, 0.72, 2.12, 2.15, roof, '')
        for s in S:
            hold(0.4); [F.box('paint', u - 0.006, u + 0.006, *sorted((s * 0.99, s * 1.004)), 0.66, 1.62, dim(col, 0.45), 'tb') for u in (0.4, 1.03)]; F.box('metal', 0.46, 0.6, *sorted((s * 1.0, s * 1.03)), 1.42, 1.45, CHROME, ''); F.box('metal', 1.0, 1.06, *sorted((s * 1.0, s * 1.02)), 0.86, 0.94, dim(col, 0.8), ''); F.box('metal', 1.0, 1.06, *sorted((s * 1.0, s * 1.02)), 1.34, 1.42, dim(col, 0.8), '')
            F.tube('metal', [(1.1, s * 0.98, 1.75), (1.28, s * 1.2, 1.82), (1.28, s * 1.2, 1.95)], 0.012, BLACK, 4); F.box('metal', 1.26, 1.29, s * 1.2 - 0.07, s * 1.2 + 0.07, 1.84, 2.08, BLACK, 'w'); F.box('metal', 0.08, 1.3, *sorted((s * 1.0, s * 1.012)), 1.565, 1.59, CHROME, 'b')
        if sign: [L.word(F, 0.72, s * 1.004, 1.18, sign, 0.1, 0xf3ead2, back=s < 0, keep=0.4) for s in S]
        # the bed: planks and stakes, a rack behind the cab
        T.box('wood', -3.62, -0.08, -1.1, 1.1, 0.98, 1.05, dim(WOOD, 0.85), ''); hold(0.6)
        for u in (-3.3, -2.45, -1.6, -0.75, -0.2): F.box('wood', u - 0.05, u + 0.05, -1.08, 1.08, 0.84, 0.98, dim(WOOD, 0.62), 'tb')
        for i in range(3):
            y = 1.07 + 0.165 * i; tone = lambda n, i=i: dim(WOOD, 0.88 + 0.09 * ((i * 3 + n) % 4))
            for s in S: T.box('wood', -3.62, -0.08, *sorted((s * 1.06, s * 1.1)), y, y + 0.15, tone(s + 1), '')
            T.box('wood', -3.62, -3.58, -1.06, 1.06, y, y + 0.15, tone(2), '')
        for i in range(6): y = 1.07 + 0.165 * i; T.box('wood', -0.12, -0.08, -1.06, 1.06, y, y + 0.13, dim(WOOD, 0.84 + 0.1 * ((i * 5) % 3)), '')
        for s in S:
            [F.box('metal', u - 0.03, u + 0.03, *sorted((s * 1.1, s * 1.125)), 0.9, 1.6 if u > -3.5 else 1.58, dim(col, 0.75), '') for u in (-3.56, -2.7, -1.82, -0.95, -0.14)]; F.box('metal', -0.13, -0.07, *sorted((s * 1.0, s * 1.06)), 1.05, 2.06, dim(col, 0.75), ''); hold(0.3); F.box('lamp', -3.66, -3.62, *sorted((s * 0.78, s * 0.94)), 0.84, 0.92, 0xff5a4f, 'e', True); hold(0.6)
            for c, d in zip(range(7), range(1, 8)): a, b = (math.radians(12 + 22.3 * e) for e in (c, d)); T.face('metal', [(back + 0.56 * math.cos(a), s * 0.56, R + 0.5 * math.sin(a)), (back + 0.56 * math.cos(a), s * 1.06, R + 0.5 * math.sin(a)), (back + 0.56 * math.cos(b), s * 1.06, R + 0.5 * math.sin(b)), (back + 0.56 * math.cos(b), s * 0.56, R + 0.5 * math.sin(b))], BLACK, (math.cos(a), 0, math.sin(a)))
        spin(T, 'metal', (-0.75, 0.78, 0.68), 'u', [(0.0, -0.42), (0.2, -0.42), (0.2, 0.42), (0.0, 0.42)], dim(col, 0.8), 12); T.box('wood', -1.05, -0.45, -1.0, -0.6, 0.5, 0.86, dim(WOOD, 0.75), '')
        hold(0.7)
        if load == 'churns':
            for i, (u, v) in enumerate(((-0.42, -0.6), (-0.42, -0.2), (-0.42, 0.2), (-0.44, 0.62), (-0.84, -0.42), (-0.82, 0.02), (-0.86, 0.44), (-3.2, 0.7))): T.lathe('metal', u, v, [(0.16, 1.05), (0.17, 1.4), (0.1, 1.53), (0.085, 1.6), (0.11, 1.63), (0.11, 1.68)], dim(0xc3c9cd, 0.94 + 0.04 * (i % 4)), 9)
            for i, (u, w) in enumerate(((-1.7, 0.7), (-2.5, 0.62))): T.box('wood', u - 0.36, u + 0.36, -w / 2 + 0.3 * i, w / 2 + 0.3 * i, 1.05, 1.55 - 0.1 * i, dim(WOOD, 1.0 - 0.1 * i), '')
        elif load == 'timber':
            for i in range(9): T.box('wood', -3.95, -0.25, -0.92 + (i % 5) * 0.38 + (0.12 if i > 4 else 0), -0.6 + (i % 5) * 0.38 + (0.12 if i > 4 else 0), 1.05 + 0.13 * (i // 5), 1.17 + 0.13 * (i // 5), dim(0xd9b98c, 0.92 + 0.1 * ((i * 7) % 4) / 3), '')
    hold(1.0)
    # down onto the ground
    g = [(L.gy(T, u, -0.9) + L.gy(T, u, 0.9)) / 2 + y for u, y in ((back, 0.0), (front, 0.0))]; return T, marks, g


def lay(T, marks, g, up=0.0):
    """The lorry made since `marks`, on the ground heights g under its axles, `up` over them, and what a car meets of it."""
    for K, n in zip((L.k, L.f), marks):
        for f in K.f[n:]: f.p = [(a, b + up + g[0] + (g[1] - g[0]) * (((a - T.o[0]) * T.c + (c - T.o[1]) * T.s) + 1.8) / 4.05, c) for a, b, c in f.p]
    L.solid(T, -3.65, 3.3, -1.1, 1.1, max(g) + up + 2.3)


# ---- the assembly hall: 128 m of wall to the yard, its north end, its roof as far as the air photo has it and on past the map's edge
A, W = (5537.0, 2814.0), 67.6; H = L.T(*A, W); HF = H.small(); FOOT, SILL, HEAD, TOP, BAY, N = -6.3, -3.35, 1.0, 3.5, 6.7, 19; OPEN, SHUT = 6, (1, 5, 11, 16)
WALL, BRICK, FRAME = 0xf6ead0, 0xc48a72, 0x86a394


def bay(T, F, s, w, kind, seed, lit=False):
    """One bay of a wall in the frame T, from s on, w wide: its foot of brick, plaster over it, and a tall window of steel bars, a folding door, or nothing."""
    m = s + w / 2; e0, e1 = (s + 0.85, s + w - 0.85) if kind == 'window' else (m - 2.6, m + 2.6); hold(0.8); tone = lambda u, v, y: dim(WALL, 0.97 if y < SILL + 0.1 else 0.93 if y > TOP - 0.8 else 1.0)
    T.box('brick', s - 0.22, s + 0.22, -0.02, 0.16, FOOT, TOP, dim(BRICK, 1.02), 'bnt')
    if kind == 'plain': T.face('brick', [(s, 0, FOOT), (s + w, 0, FOOT), (s + w, 0, SILL), (s, 0, SILL)], BRICK, (0, 1, 0)); T.face('plaster', [(s, 0, SILL), (s + w, 0, SILL), (s + w, 0, TOP), (s, 0, TOP)], tone, (0, 1, 0)); hold(1.0); return
    y0, y1 = (SILL, HEAD) if kind == 'window' else (FOOT, -0.55)
    for a, b in ((s, e0), (e1, s + w)): T.face('brick', [(a, 0, FOOT), (b, 0, FOOT), (b, 0, SILL), (a, 0, SILL)], BRICK, (0, 1, 0)); T.face('plaster', [(a, 0, SILL), (b, 0, SILL), (b, 0, y1), (a, 0, y1)], tone, (0, 1, 0))
    if kind == 'window': T.face('brick', [(e0, 0, FOOT), (e1, 0, FOOT), (e1, 0, SILL), (e0, 0, SILL)], BRICK, (0, 1, 0))
    T.face('plaster', [(s, 0, y1), (s + w, 0, y1), (s + w, 0, TOP), (s, 0, TOP)], tone, (0, 1, 0)); d = -0.2
    for a, o in ((e0, 1), (e1, -1)): T.face('plaster', [(a, d, y0), (a, 0, y0), (a, 0, y1), (a, d, y1)], dim(WALL, 0.85), (o, 0, 0))
    T.face('plaster', [(e0, d, y1), (e1, d, y1), (e1, 0, y1), (e0, 0, y1)], dim(WALL, 0.75), (0, 0, -1))
    if kind == 'window':
        T.box('concrete', e0 - 0.1, e1 + 0.1, d, 0.1, y0 - 0.12, y0, 0xc4bdb0, 'n'); cols, rows = 6, 5; X, Y = (lambda i: e0 + (e1 - e0) * i / cols), (lambda j: y0 + (y1 - y0) * j / rows)
        if lit: hold(0.25); [T.face('lamp', [(X(i), d, Y(j)), (X(i + 2), d, Y(j)), (X(i + 2), d, Y(j + 1)), (X(i), d, Y(j + 1))], mixed(0xffdf9e, 0xe09a58, 0.12 * ((i * 3 + j * 5 + seed) % 7)), (0, 1, 0), True) for i in range(0, cols, 2) for j in range(rows)]; hold(0.8)
        else: [T.face('glass', [(X(i), d, Y(0)), (X(i + 2), d, Y(0)), (X(i + 2), d, y1), (X(i), d, y1)], (0x5b6b7c, 0x6c7b88, 0x4f5f72)[(i // 2 + seed) % 3], (0, 1, 0)) for i in range(0, cols, 2)]
        for i in range(cols + 1): F.box('metal', X(i) - 0.03, X(i) + 0.03, d, d + 0.05, y0, y1, FRAME, 'nbt')
        for j in range(rows + 1): F.box('metal', e0, e1, d, d + 0.045, Y(j) - 0.03, Y(j) + 0.03, FRAME, 'nwe')
    elif kind == 'door':
        g = min(L.gy(T, e0), L.gy(T, e1)); n = 4; k = (e1 - e0) / n
        for i in range(n):
            a, b = e0 + k * i + 0.02, e0 + k * (i + 1) - 0.02; T.face('metal', [(a, d, g - 0.2), (b, d, g - 0.2), (b, d, y1), (a, d, y1)], dim(0x6f8f82, 0.94 + 0.05 * (i % 2)), (0, 1, 0)); [F.box('metal', q - 0.05, q + 0.05, d, d + 0.05, g, y1, dim(0x6f8f82, 0.8), 'nbt') for q in (a + 0.05, b - 0.05)]; [F.box('metal', a, b, d, d + 0.05, q - 0.06, q + 0.06, dim(0x6f8f82, 0.8), 'nwe') for q in (g + 0.1, g + 2.0, y1 - 0.1)]
            hold(0.25 if lit else 0.8); [F.box('lamp' if lit else 'glass', a + 0.18 + j * (k - 0.4) / 2 + 0.03, a + 0.18 + (j + 1) * (k - 0.4) / 2 - 0.03, d, d + 0.02, g + 2.2 + q * 0.75, g + 2.85 + q * 0.75, 0xffd99a if lit else 0x55647a, 'nwebt', lit) for j in range(2) for q in range(3)]; hold(0.8)
    hold(1.0)


kinds = ['open' if i == OPEN else 'door' if i in SHUT else 'window' for i in range(N)]
for i, k in enumerate(kinds): bay(H, HF, BAY * i, BAY, k, i, i in (4, 5, 7, 8, 11, 12, 15))
LW = BAY * N; hold(0.8); H.box('brick', LW - 0.22, LW + 0.22, -0.02, 0.16, FOOT, TOP, BRICK, 'bnt'); H.box('metal', -0.35, LW + 0.35, -0.3, 0.32, TOP - 0.05, TOP + 0.5, 0xf0ede4, 'b'); H.box('metal', 0, LW, 0.16, 0.2, TOP - 0.16, TOP - 0.05, 0xd9d4c8, 'n')
for s in (13.4, 53.6, 87.1, 120.6): HF.tube('metal', [(s + 0.4, 0.3, TOP - 0.1), (s + 0.4, 0.12, TOP - 0.6), (s + 0.4, 0.12, FOOT + 0.7)], 0.06, 0x8f9a97, 6)
NL = 107.0; NW = L.T(A[0] + 0.9245 * NL, A[1] - 0.3811 * NL, 157.6); NF = NW.small()          # (the north wall: its far end to its corner)
for i in range(4): bay(NW, NF, NL - BAY * (i + 1), BAY, ('window', 'plain', 'plain', 'door')[i], i + 30, i == 0)
hold(0.8); NW.face('brick', [(0, 0, FOOT), (NL - BAY * 4, 0, FOOT), (NL - BAY * 4, 0, SILL), (0, 0, SILL)], BRICK, (0, 1, 0)); NW.face('plaster', [(0, 0, SILL), (NL - BAY * 4, 0, SILL), (NL - BAY * 4, 0, TOP), (0, 0, TOP)], WALL, (0, 1, 0)); NW.box('metal', -0.35, NL + 0.35, -0.3, 0.32, TOP - 0.05, TOP + 0.5, 0xf0ede4, 'b'); hold(1.0)
L.word(NW, NL - BAY * 2, 0.02, -1.0, 'KUORMA-AUTOT', 1.15, 0x4f7f74, 'paint', 'slim', keep=0.5); L.word(NW, NL - BAY * 2, 0.02, -2.75, 'LINJA-AUTOT', 1.15, 0xb0604f, 'paint', 'slim', keep=0.5)
C = [A, (A[0] + 0.9245 * NL, A[1] - 0.3811 * NL), (5638.0, 2911.0), (A[0] + 0.3811 * LW, A[1] + 0.9245 * LW)]; flat(L.S.turn(L.k, L.o), [(p[0], p[1]) for p in C], TOP + 0.1, 0x8a8994, 'concrete', 22.0, to=lambda a, b: L.S.uv((a, b)))
L.S.wall(C[1], C[0], top=TOP, both=True); L.S.wall(C[3], C[2], top=TOP, both=True); d = BAY * OPEN + BAY / 2; HX = lambda s, v=0.0: L.xz(H, s, v); L.S.wall(HX(0), HX(d - 2.6), top=TOP, both=True); L.S.wall(HX(d + 2.6), HX(LW), top=TOP, both=True)
SW = L.T(*C[3], -22.4); hold(0.8); SW.face('plaster', [(0, 0, FOOT), (52, 0, FOOT), (52, 0, TOP), (0, 0, TOP)], WALL, (0, 1, 0)); SW.box('metal', -0.3, 52, -0.3, 0.3, TOP - 0.05, TOP + 0.5, 0xf0ede4, 'b'); hold(1.0)
for s, v in ((14, -9), (31, -14), (47, -7), (66, -16), (84, -9), (101, -18)): H.box('metal', s, s + 2.4, v - 1.1, v, TOP + 0.1, TOP + 0.75, 0xc9ced2, 'b')

# ---- behind the open door: a lit bay of the line, its bench and racks, a chain hoist
u0, u1, dp = d - 5.2, d + 5.2, 7.5; Y = lambda s, v: L.gy(H, s, v) + 0.02; hold(0.3)
for i in range(4):
    for j in range(3): a, b, p, r = u0 + (u1 - u0) * i / 4, u0 + (u1 - u0) * (i + 1) / 4, -dp * j / 3, -dp * (j + 1) / 3; H.face('concrete', [(a, p, Y(a, p)), (b, p, Y(b, p)), (b, r, Y(b, r)), (a, r, Y(a, r))], 0xb3aca2, (0, 0, 1))
top = 1.2; hold(0.6)
for a, b, o in (((u0, 0), (u0, -dp), (1, 0, 0)), ((u1, 0), (u1, -dp), (-1, 0, 0)), ((u0, -dp), (u1, -dp), (0, 1, 0)), ((u0, -0.21), (d - 2.6, -0.21), (0, -1, 0)), ((d + 2.6, -0.21), (u1, -0.21), (0, -1, 0))):
    for lo, hi, c in ((FOOT, -3.9, 0x8fb0a2), (-3.9, top, 0xf0e4c8)): H.face('plaster', [(*a, lo), (*b, lo), (*b, hi), (*a, hi)], c, o)
H.face('plaster', [(u0, 0, top), (u1, 0, top), (u1, -dp, top), (u0, -dp, top)], 0xd8cdb6, (0, 0, -1)); H.face('plaster', [(d - 2.6, -0.21, -0.55), (d + 2.6, -0.21, -0.55), (d + 2.6, -0.21, top), (d - 2.6, -0.21, top)], 0xe0d4ba, (0, -1, 0)); hold(0.15)
for v in (-2.2, -5.2): [H.box('lamp', c - 1.3, c + 1.3, v - 0.07, v + 0.07, top - 0.3, top - 0.22, 0xfff0cf, 't', True) for c in (d - 2.4, d + 2.4)]
hold(0.6); H.box('metal', u0, u1, -4.1, -3.9, top - 0.62, top - 0.36, 0xe0b04a, ''); HF.box('metal', d + 2.2, d + 2.7, -4.15, -3.85, top - 1.0, top - 0.62, 0xc05a4c, ''); HF.tube('metal', [(d + 2.45, -4, top - 1.0), (d + 2.45, -4, -3.1)], 0.02, STEEL, 4); hold(1.0)
b = -dp + 0.5; y = Y(d - 3, b); H.box('wood', d - 4.9, d - 1.2, b - 0.35, b + 0.35, y + 0.86, y + 0.93, WOOD, ''); H.box('wood', d - 4.8, d - 1.3, b - 0.3, b + 0.25, y - 0.1, y + 0.86, dim(WOOD, 0.6), 'bt'); [L.shelf(H, d + e, b, Y(d + e, b), 1.9, 2.0, w) for e, w in ((0.6, 'boxes'), (3.4, 'tyres'))]; L.cabinet(H, d + 4.6, -4.6, Y(d + 4.6, -4.6), 0x5f86a8)
L.pool3(H, d, -3.4, Y(d, -4) + 0.05, 4.2, 3.0, 0xffe3b0, 0.1); L.pool(*HX(d, 3.4), 5.2, 0xffd9a0, 0.28, 18, 1.1, W); hold(0.5); [H.box('metal', d + s * 3.35 - 0.75, d + s * 3.35 + 0.75, 0.2, 0.28, Y(d, 0) + 0.05, -0.6, dim(0x6f8f82, 0.95), 'b') for s in (-1, 1)]; hold(1.0)          # (its leaves pushed aside)
for i in (*SHUT, OPEN): s = BAY * (i + 0.5); hold(0.2); H.box('lamp', s - 0.2, s + 0.2, 0.1, 0.42, 0.02, 0.1, 0xffe2b0, 't', True); hold(1.0); H.lathe('metal', s, 0.28, [(0.34, 0.08), (0.12, 0.26), (0.05, 0.4)], 0x4f6f62, 8); L.pool(*HX(s, 1.6), 2.8, WARM, 0.26)

# ---- the name on the roof, on its scaffold, turned towards the gate
B = L.T(5551.6, 2832.0, 80); BF = B.small(); y, h, wide = TOP + 0.1, 3.1, 26.6
L.neon(B, 0, 0.12, y + 1.5, 'AUTOTEHDAS', h, AMBER, 'sans', r=0.06, halo=0.1, solid=0xb5473f)
for e in (1.35, 3.05, 4.75): B.bar('metal', (-wide / 2, 0, y + e), (wide / 2, 0, y + e), 0.08, 0.08, 0x55565e)
for i in range(8):
    u = -wide / 2 + wide * i / 7; B.box('metal', u - 0.05, u + 0.05, -0.05, 0.05, y, y + 4.9, 0x55565e, 'b'); BF.bar('metal', (u, -2.2, y), (u, 0, y + 3.9), 0.07, 0.07, 0x55565e)
    if i < 7: BF.bar('metal', (u, 0, y), (u + wide / 7, 0, y + 1.5), 0.05, 0.05, 0x55565e)

# ---- the gate: a keeper's hut, the bar up, mesh to the office's corner and to the bushes
P0, P1 = (5490.6, 2821.6), (5501.6, 2817.2); L.fence([P0, (5487.6, 2829.3)], 1.9, wire=True); L.fence([(5510.6, 2815.6), (5517.0, 2814.4), (5523.8, 2811.4)], 1.9, wire=True)
K = L.T(5506.6, 2816.2, 158); KF = K.small(); lo, y = L.foot(K, -1.7, 1.7, -1.4, 1.4); hold(0.6); K.box('concrete', -1.8, 1.8, -1.5, 1.5, lo - 0.3, y + 0.12, 0xa8a39c); K.box('boards', -1.6, 1.6, -1.3, 1.3, y + 0.12, y + 2.6, 0xdccfae, 'b')
K.box('boards', -1.612, 1.612, -1.312, 1.312, y + 0.12, y + 0.95, 0x7f9f8c, 'bt'); K.box('metal', -1.95, 1.95, -1.7, 1.75, y + 2.6, y + 2.78, 0x6f8f82, ''); hold(0.25)
for a, e, c in ((-1.3, 0.5, 1), ): K.box('lamp', a, e, 1.3, 1.33, y + 1.1, y + 2.1, 0xffe0a4, 'nwebt', True)
K.box('lamp', 1.6, 1.63, -0.7, 0.8, y + 1.1, y + 2.1, 0xffd592, 'wnsbt', True); K.box('lamp', -1.63, -1.6, -0.7, 0.8, y + 1.1, y + 2.1, 0xffd592, 'ensbt', True); hold(0.8)
for a in (-1.3, -0.7, -0.1, 0.5): KF.box('metal', a - 0.03, a + 0.03, 1.3, 1.36, y + 1.07, y + 2.13, WHITE, 'n')
for s in (1.6, -1.63): [KF.box('metal', s - 0.02, s + 0.05, v - 0.03, v + 0.03, y + 1.07, y + 2.13, WHITE, '') for v in (-0.7, 0.05, 0.8)]
K.box('wood', 0.75, 1.5, 1.3, 1.34, y + 0.14, y + 2.1, 0x7a5a48, 'nb'); hold(1.0); L.neon(K, 0, 1.76, y + 2.83, 'PORTTI', 0.42, CYAN); L.solid(K, -1.7, 1.7, -1.4, 1.4, y + 2.6); L.pool(*L.xz(K, 0, 3.0), 3.2, WARM, 0.3)
for p in (P0, P1): u, v = L.S.uv(p); g = M.ground(*p); L.k.box('brick', u - 0.32, u + 0.32, v - 0.32, v + 0.32, g - 0.3, g + 2.3, BRICK); L.k.box('concrete', u - 0.4, u + 0.4, v - 0.4, v + 0.4, g + 2.3, g + 2.42, 0xd9d2c4, ''); L.S.post(*p, 0.42, g + 2.3); hold(0.15); L.f.lathe('lamp', u, v, [(0.05, g + 2.42), (0.19, g + 2.55), (0.21, g + 2.7), (0.13, g + 2.84), (0.0, g + 2.88)], 0xfff0cc, 9, cap=False); hold(1.0); L.pool(*p, 2.6, WARM, 0.25)
G = L.T(5503.2, 2816.5, 158); g = L.gy(G); hold(0.5); G.box('metal', -0.16, 0.16, -0.16, 0.16, g - 0.1, g + 1.15, 0xd9a24a, 'b'); q = lambda t: (0.1 + 2.0 * t, 0.0, g + 1.0 + 8.6 * t)          # (the bar stands up)
for i in range(8): G.bar('paint', q(i / 8), q((i + 1) / 8), 0.09, 0.09, 0xc8504a if i % 2 else WHITE)
G.bar('metal', (0.0, 0, g + 0.95), (-0.28, 0, g + 0.1), 0.2, 0.16, 0x55565e); hold(1.0); L.post(G, 0, 0, 0.25, 1.2)

# ---- the lorries
S0 = (5455.0, 2792.6); q = L.T(*S0, -58 + 90); g = max(L.gy(q, u, v) for u in (-4.4, 0, 4.4) for v in (-2, 0, 2)) + 0.3
q.box('concrete', -4.5, 4.5, -2.0, 2.0, g - 1.2, g, 0xb9b2a6, 'b'); q.box('stone', -4.62, 4.62, -2.12, 2.12, g - 0.14, g - 0.02, 0xa9a29a, 'b'); L.solid(q, -4.6, 4.6, -2.1, 2.1, g)
T, m, _ = lorry(*S0, -58, 0x6f9f84, load='churns', sign='MAITO'); lay(T, m, (g, g))
for u, v, dg in ((4.9, 2.7, 35), (4.9, -2.7, -35), (-4.6, 3.0, 150), (0.6, 3.4, 90)):          # (lamps in the grass, and their light up its sides)
    x, z = L.xz(q, u, v); t = q.turn((u, v), 0).small(); y = M.ground(x, z); t.box('metal', -0.14, 0.14, -0.14, 0.14, y - 0.05, y + 0.18, DARK, 'b'); hold(0.15); t.box('lamp', -0.1, 0.1, -0.1, 0.1, y + 0.18, y + 0.2, 0xfff2d0, 'b', True); hold(1.0); L.pool(x, z, 2.2, 0xfff0c8, 0.3)
t = q.turn((4.52, 0), -90); L.word(t.small(), 0, 0.02, g - 0.52, 'TEHTY TÄÄLLÄ', 0.3, 0xf0dcae, 'metal', 'serif', keep=0.6)          # (on the end that looks at the street)
T, m, g = lorry(*HX(d, 2.1), W, 0xb9584c, disc=0xd0685a, load='timber'); lay(T, m, g); L.pool(*HX(d, 8.6), 3.4, 0xfff0c8, 0.34, 16, 1.0, W)
T, m, g = lorry(5561.4, 2889.0, W - 90, 0, bare=True, disc=0xd0685a); lay(T, m, g)

# ---- the yard: the siding's rails let into it, axles and springs on pallets, drums, crates, big tyres
for o in (-0.76, 0.76):
    R0 = [(5511.4, 2831.4), (5519.2, 2841.6), (5528.4, 2854.2), (5538.6, 2869.0), (5546.2, 2881.4), (5552.6, 2893.2)]
    for i, (a, c) in enumerate(zip(R0, R0[1:])):
        def off(j, o=o): p, r = R0[max(0, j - 1)], R0[min(len(R0) - 1, j + 1)]; l = math.hypot(r[0] - p[0], r[1] - p[1]); return (R0[j][0] - (r[1] - p[1]) / l * o, R0[j][1] + (r[0] - p[0]) / l * o)
        p, r = off(i), off(i + 1)
        for k in range(3): e, f = at(p, r, k / 3), at(p, r, (k + 1) / 3); L.f.bar('metal', (*L.S.uv(e), M.ground(*e) + 0.01), (*L.S.uv(f), M.ground(*f) + 0.01), 0.07, 0.05, 0x8a7a70, skip='az')


def axles(s, v, n, turn=0.0):
    """Axles with their hubs, side by side on two sleepers, along the hall's wall."""
    x, z = HX(s, v); T = L.T(x, z, W + turn); F = T.small(); y = L.gy(T); [T.box('wood', -0.25 * n, 0.25 * n, q - 0.09, q + 0.09, y - 0.05, y + 0.14, dim(WOOD, 0.7), 'b') for q in (-0.55, 0.55)]
    for i in range(n):
        u = (i - (n - 1) / 2) * 0.46; c = (0x8f9a97, 0xb0604a, 0x7f8f86)[i % 3]; T.bar('metal', (u, -0.95, y + 0.24), (u, 0.95, y + 0.24), 0.11, 0.13, c); spin(F, 'metal', (u, 0, y + 0.27), 'v', [(0.06, -0.2), (0.17, -0.07), (0.17, 0.07), (0.06, 0.2)], c, 8)
        for e in (-1, 1): spin(F, 'metal', (u, e * 0.95, y + 0.24), 'v', [(0.17, -e * 0.06), (0.17, e * 0.06), (0.08, e * 0.07), (0.07, e * 0.18), (0.0, e * 0.19)], dim(c, 0.85), 9)
    L.solid(T, -0.24 * n, 0.24 * n, -1.1, 1.1, y + 0.45)


axles(58.0, 1.7, 5); axles(61.6, 1.7, 5); axles(65.0, 1.8, 4); L.pallets(*HX(68.6, 1.4), W + 4, 7); L.pallets(*HX(70.2, 1.5), W - 3, 4); L.drums(*HX(33.2, 1.0), W, 4)
for i, n in enumerate((3, 4, 2)): x, z = HX(27.8 + 1.15 * i, 1.0); L.tyres(x, z, n, 0.5, 0.25)
L.engine(*HX(50.4, 2.6), W + 40, 0x7f8f86); L.engine(*HX(52.2, 2.2), W - 20, 0x9b8a76)
for i, (s, v, w, h, c) in enumerate(((75.4, 1.3, 1.5, 1.2, WOOD), (77.2, 1.2, 1.3, 0.9, 0xa8906f), (75.7, 1.3, 1.1, 0.8, 0xc4a57e))):          # (crates, one on another)
    T = L.T(*HX(s, v), W + 5 * i); y = L.gy(T) + (1.2 if i == 2 else 0); T.box('wood', -w / 2, w / 2, -w / 2, w / 2, y - 0.02, y + h, c, 'b'); F = T.small(); [F.box('wood', *sorted((e * (w / 2 - 0.1), e * w / 2)), w / 2, w / 2 + 0.03, y, y + h, dim(c, 0.8), 'n') for e in (-1, 1)]; [F.box('wood', -w / 2, w / 2, w / 2, w / 2 + 0.03, q, q + 0.1, dim(c, 0.8), 'n') for q in (y + 0.02, y + h - 0.12)]
    if i < 2: L.solid(T, -w / 2, w / 2, -w / 2, w / 2, y + h + (0.8 if i == 0 else 0))

# ---- the small shop at the yard's end, its doors lit, and the coffee before it
E, F1 = (5539.0, 2888.6), (5523.8, 2895.2); y = max(M.ground(*E), M.ground(*F1)); L.doors(at(E, F1, 0.06), at(E, F1, 0.94), y, 3, 3.1, 0xc9d4c6, 0x6f8f82, lamps=False, lit=(0, 2))
K = L.T(*at(E, F1, 0.5), math.degrees(math.atan2(F1[1] - E[1], F1[0] - E[0]))); hold(0.6); K.box('metal', -2.1, 2.1, 0.0, 0.24, y + 3.36, y + 4.06, 0x3f5a54, 'b'); hold(1.0); L.neon(K, 0, 0.24, y + 3.48, 'KORJAAMO', 0.46, AMBER, halo=0.05)
for u in (-4.9, 4.9): hold(0.2); K.box('lamp', u - 0.24, u + 0.24, 0.12, 0.34, y + 3.5, y + 3.56, 0xffe2b0, 't', True); hold(1.0); K.box('metal', u - 0.3, u + 0.3, 0.0, 0.38, y + 3.56, y + 3.66, DARK, ''); L.pool(*L.xz(K, u, 1.5), 2.6, WARM, 0.26)
L.lights([(5522.6, 2888.4), (5528.6, 2880.6), (5536.8, 2882.2)], h=3.7); L.barrel(5529.4, 2886.2); L.reel(5526.6, 2885.0); L.boombox(5526.6, 2885.0, 200, y=M.ground(5526.6, 2885.0) + 0.72); L.picnic(5532.6, 2884.4, 60)
L.chair(5528.2, 2883.9, 330); L.chair(5530.6, 2887.6, 140, 0xc97a8a); L.chair(5527.6, 2887.2, 220, 0xd9a24a); L.cooler(5525.6, 2886.2, 30); L.moped(5523.6, 2886.6, 100, 0x4f8fb0); L.moped(5522.6, 2885.2, 108, 0xc0574f); L.moped(5521.9, 2883.8, 96, 0x6f8f72)
L.flood(5497.4, 2858.6, 250, 9.0, 2, WARM, 11, 0.2); L.rubbish(5509.8, 2819.6)

# (a board fence from the hall's far corner, before the edge of the map)
Z = L.T(*C[3], W); ZF = Z.small(); hold(0.7)
for i in range(9): u = 2.9 * i; g = min(L.gy(Z, u), L.gy(Z, u + 2.9)); Z.box('boards', u, u + 2.82, -0.05, 0.05, g - 0.3, g + 2.5, dim(0x9fb0a0, 0.94 + 0.04 * (i * 5 % 4)), 'b'); ZF.box('wood', u - 0.08, u + 0.06, -0.09, 0.09, g - 0.3, g + 2.62, 0x7f8a80, 'b')
L.S.wall(L.xz(Z, 0, 0), L.xz(Z, 26.0, 0), top=-2.5, both=True); hold(1.0)
L.aframe(5490.0, 2817.0, 205, [('VANHAT', 0.11, 0xf6ecd8), ('KUORMURIT', 0.09, 0xf6ecd8), ('TO 17-20', 0.1, 0xffd27a), ('KAHVIA!', 0.11, 0xf2a9b8)], 0x3f5a54, 1.15)
L.burn((5497.0, 2822.5), (5513.5, 2846.5), 1.2); L.burn((5524.0, 2861.0), (5541.0, 2866.5), -3.0)

# ---- the old hands' cars: the lot before the gate, the yard's west side, a few that came right up to the lorry
L.row((5464.2, 2806.4), (5491.6, 2799.6), 3.0, -14, ['volvo240 #14233f', 'saab96 #b52d0c', '', 'kupla #86b596', 'datsun100a #d8a13a', 'amazon #9fb6c4', '', 'lada #6f93ad', 'w123 #d8c59c'], 3.0)
L.row((5463.6, 2826.4), (5485.0, 2818.0), 3.1, 158, ['hiace #2f5f95', '', 'volvo240 #6b1a1c', 'saab900 #1f2f45', '', 'lada #d09a34'], 3.0)
L.row((5489.6, 2885.0), (5498.6, 2906.0), 3.3, -67, ['saab96 #4f6b3a', 'volvo240 #e6e4dc', '', 'hiace #9a6a3c', 'amazon #650f13'], 3.0)
L.car(5467.2, 2797.8, 112, 'amazon #2f3f50'); L.car(5466.6, 2791.9, 74, 'datsun100a #8fb0a0'); L.chair(5461.9, 2797.2, 60); L.chair(5462.6, 2795.7, 85, 0xd9a24a); L.cooler(5461.3, 2798.6, 20)
L.car(5539.6, 2849.0, 228, 'saab96 #d9a441'); L.car(5538.2, 2857.4, 285, 'kupla #e4dfcf')
L.done()
