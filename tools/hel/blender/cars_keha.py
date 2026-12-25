"""The fuel station by Ring III on Niittytie (24 Dec 2026), the classic meeting point: since 2006 hot rods and old Americans have set out from here on summer Wednesdays
for a coffee somewhere down the road. The line stands ready along the forecourt with three home-built rods in it, a giant cup steams in neon on its mast over Ring III, the
canopy glows over old pumps at its real place (the game's map has none), a wall is hung with old wheels, the terrace has just been left and the board says where the ride goes.
    <Blender python> tools/hel/blender/cars_keha.py"""
import math

from carbikes import bike
from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, RUBBER, STEEL, WARM, WHITE, WOOD, dim, hold, mixed
from shapes import skin

L = Life('cars_keha', (3232.0, -3222.0)); TAU = 2 * math.pi; CHROME = 0xdfe3e8
smooth = lambda F, path, r, col, n=6, part='metal': F.tube(part, path, r, col, n)

# ---- a hot rod after a Ford of 1932: rails, a body no wider than its seats, everything else out in the open. Its nose looks along `deg`, as the cars' do
W = [(0.42, 0.45, 0.985), (0.30, 0.52, 1.0), (0.04, 0.63, 1.015), (-0.36, 0.69, 1.02), (-0.78, 0.70, 1.01), (-1.08, 0.68, 0.97), (-1.36, 0.62, 0.87), (-1.58, 0.52, 0.73), (-1.70, 0.38, 0.58)]      # (along it: half its width, its belt)
def wide(u):
    for (a, p, _), (b, q, _) in zip(W, W[1:]):
        if a >= u >= b: return p + (q - p) * (a - u) / (a - b)
    return W[0][1]
def disc(F, u, v, y, r, col, s, part='paint', n=14, r0=0.0):
    q = lambda t, e: (u + e * math.cos(t), v, y + e * math.sin(t))
    for i in range(n if r0 else 1): F.face(part, [q(TAU * i / n, r), q(TAU * (i + 1) / n, r), q(TAU * (i + 1) / n, r0), q(TAU * i / n, r0)] if r0 else [q(TAU * j / n, r) for j in range(n)], col, (0, s, 0))
def rod(x, z, deg, col, kind='coupe', wheels=0xc23a3a, flame=None, trim=0xeadfc8):
    T = L.T(x, z, deg + 90); F = T.small(); y = L.gy(T); tall = 1.44 if kind == 'coupe' else 1.2; hold(0.6)
    ring = lambda u, w, t: [(u, s * w * e, y + h) for s, e, h in ((-1, 0.9, 0.47), (-1, 0.985, 0.6), (-1, 1.0, t - 0.2), (-1, 0.97, t - 0.05), (-1, 0.86, t), (-1, 0.45, t + 0.03), (1, 0.0, t + 0.04), (1, 0.45, t + 0.03), (1, 0.86, t), (1, 0.97, t - 0.05), (1, 1.0, t - 0.2), (1, 0.985, 0.6), (1, 0.9, 0.47))]
    G = [ring(*w) for w in W]; pit = kind == 'roadster'; out = lambda i, j: (0.1, (-1, -1, -1, -0.7, -0.2, 0, 0, 0.2, 0.7, 1, 1, 1)[j], (0.0, 0, 0.1, 0.7, 1, 1, 1, 1, 0.7, 0.1, 0, 0)[j])
    skin(T, 'paint', G, lambda i, j: None if pit and i in (2, 3) and 4 <= j <= 7 else col, out)
    T.face('paint', G[0], dim(col, 0.8), (1, 0, 0)); T.face('paint', G[-1], col, (-1, 0, 0)); T.box('metal', -1.6, 0.4, -0.5, 0.5, y + 0.45, y + 0.48, 0x2a2b31, 'wenst')
    if pit:                                                         # (the cockpit: a rolled bench, the dash, a wheel, a low screen)
        hold(0.5); T.box('paint', -0.76, 0.03, -0.58, 0.58, y + 0.48, y + 0.5, 0x3a2e33, 'bwens'); T.face('paint', [(0.03, -0.6, y + 0.5), (0.03, 0.6, y + 0.5), (0.03, 0.6, y + 1.0), (0.03, -0.6, y + 1.0)], 0x3a2e33, (-1, 0, 0))
        for s in (-1, 1): T.face('paint', [(0.03, s * 0.6, y + 0.5), (-0.77, s * 0.61, y + 0.5), (-0.77, s * 0.61, y + 1.01), (0.03, s * 0.56, y + 1.0)], dim(trim, 0.8), (0, -s, 0))
        T.box('paint', -0.74, -0.24, -0.56, 0.56, y + 0.5, y + 0.72, trim, 'bs')
        for i in range(9): F.box('paint', -0.80, -0.66, -0.56 + 0.1245 * i, -0.56 + 0.1245 * i + 0.115, y + 0.72, y + 1.1, dim(trim, 1.0 - 0.05 * (i % 2)), 'b')
        F.box('metal', 0.0, 0.03, -0.3, 0.3, y + 0.86, y + 0.98, CHROME, 'e'); F.tube('metal', [(0.02, 0.28, y + 0.86), (-0.2, 0.28, y + 0.96)], 0.016, CHROME, 5); F.tube('paint', [(-0.2 + 0.055 * math.cos(TAU * i / 12), 0.28 + 0.17 * math.sin(TAU * i / 12), y + 0.965 + 0.16 * math.cos(TAU * i / 12)) for i in range(13)], 0.014, 0x2a2024, 4)
        hold(0.9); q = [(0.22, -0.5, y + 1.0), (0.22, 0.5, y + 1.0), (0.1, 0.47, y + 1.24), (0.1, -0.47, y + 1.24)]; [F.face('glass', q, 0x9fb6c4, (s, 0, 0.3)) for s in (1, -1)]; F.tube('metal', q + q[:1], 0.014, CHROME, 5)
    else:                                                           # (the chopped roof: panes let into it all the round)
        P = [(1, -0.8), (1, 0.8), (0.95, 0.95), (0.8, 1), (-0.22, 1), (-0.36, 1), (-0.78, 0.98), (-0.93, 0.9), (-1, 0.55), (-1, -0.55), (-0.93, -0.9), (-0.78, -0.98), (-0.36, -1), (-0.22, -1), (0.8, -1), (0.95, -0.95)]
        H = [(0.99, 0.57, 0.65), (1.05, 0.555, 0.645), (1.32, 0.45, 0.575), (1.40, 0.38, 0.5), (1.435, 0.22, 0.3), (1.445, 0.0, 0.0)]; R = [[(-0.34 + a * e - 0.03 * k, b * w, y + h) for k, (h, e, w) in enumerate(H)] for a, b in P]; pane = {0, 3, 8, 13}
        up = lambda i, j: ((P[i][0] + P[(i + 1) % 16][0]) / 2 * (1 - j / 5), (P[i][1] + P[(i + 1) % 16][1]) / 2 * (1 - j / 5), j / 5 + 0.05); skin(T, 'paint', R, lambda i, j: None if j == 1 and i in pane else col, up, closed=True); skin(F, 'glass', R, lambda i, j: 0x39424f if j == 1 and i in pane else None, up, closed=True)
        for i in sorted(pane): q = [R[i][1], R[(i + 1) % 16][1], R[(i + 1) % 16][2], R[i][2]]; F.tube('metal', q + q[:1], 0.009, CHROME, 4)
    for s in (-1, 1):                                               # (rails, pipes, the door's line and handle, lamps before and behind)
        T.bar('metal', (1.62, s * 0.36, y + 0.46), (0.4, s * 0.42, y + 0.46), 0.05, 0.13, 0x2a2b31); T.bar('metal', (0.4, s * 0.42, y + 0.46), (-1.75, s * 0.44, y + 0.5), 0.05, 0.13, 0x2a2b31)
        for i in range(4): F.tube('metal', [(1.04 - 0.17 * i, s * 0.2, y + 0.7), (1.0 - 0.17 * i, s * 0.4, y + 0.68), (0.92 - 0.17 * i, s * 0.5, y + 0.54), (0.7 - 0.16 * i, s * 0.56, y + 0.42)], 0.026, CHROME, 5)
        F.tube('metal', [(0.74, s * 0.56, y + 0.42), (0.1, s * 0.62, y + 0.38), (-0.86, s * 0.64, y + 0.38)], 0.042, CHROME, 7); F.bar('metal', (-1.7, s * 0.46, y + 0.52), (-1.8, s * 0.52, y + 0.68), 0.02, 0.02, CHROME); F.lathe('metal', -1.8, s * 0.53, [(0.03, y + 0.62), (0.062, y + 0.65), (0.062, y + 0.75), (0.03, y + 0.78)], CHROME, 8); hold(0.2); F.face('lamp', [(-1.866, s * 0.53 + 0.05 * math.cos(TAU * i / 10), y + 0.7 + 0.05 * math.sin(TAU * i / 10)) for i in range(10)], 0xff5a4f, (-1, 0, 0), True); hold(0.9)
        F.lathe('metal', 1.32, s * 0.45, [(0.02, y + 0.5), (0.016, y + 0.72)], CHROME, 6); D = [(0.02, 1.17), (0.085, 1.22), (0.1, 1.31)]
        for (a, p), (b, q) in zip(D, D[1:]):
            for i in range(10): t0, t1 = TAU * i / 10, TAU * (i + 1) / 10; f = lambda r, u, t: (u, s * 0.45 + r * math.cos(t), y + 0.8 + r * math.sin(t)); m = (t0 + t1) / 2; F.face('metal', [f(a, p, t0), f(a, p, t1), f(b, q, t1), f(b, q, t0)], CHROME, (-0.4, math.cos(m), math.sin(m)))
        hold(0.3); F.face('milk', [(1.312, s * 0.45 + 0.092 * math.cos(TAU * i / 10), y + 0.8 + 0.092 * math.sin(TAU * i / 10)) for i in range(10)], 0xfff6dc, (1, 0, 0)); hold(0.6)
        v = lambda u, e=0.004: s * (wide(u) + e); F.tube('paint', [(0.06, v(0.06, 0.001), y + 1.0), (0.06, v(0.06, 0.001), y + 0.5), (-0.62, v(-0.62, 0.001), y + 0.5), (-0.62, v(-0.62, 0.001), y + 1.0)], 0.005, dim(col, 0.45), 3); F.bar('metal', (-0.44, v(-0.44, 0.02), y + 0.86), (-0.56, v(-0.56, 0.02), y + 0.86), 0.014, 0.014, CHROME)
        if flame:                                                   # (flames licking back from the cowl, an edge of one colour round the other)
            for (c0, c1, tip, h) in ((0.95, 0.9, -0.85, 0.09), (0.83, 0.74, -0.3, 0.1), (0.7, 0.66, -1.2, 0.1), (0.57, 0.56, -0.45, 0.075)):
                for k, c in ((1.0, flame[0]), (0.55, flame[1])):
                    n = 9; q = lambda t: (0.42 + (tip - 0.42) * t * (0.8 + 0.2 * k), c0 + (c1 - c0) * t + 0.035 * math.sin(t * 7), h * k * (1 - t) ** 0.7 * (1 + 0.35 * math.sin(t * 9)))
                    for i in range(n): (u0, m0, w0), (u1, m1, w1) = q(i / n), q((i + 1) / n); F.face('paint', [(u0, v(u0, 0.012 + 0.004 * (k < 1)), y + m0 - w0 / 2), (u1, v(u1, 0.012 + 0.004 * (k < 1)), y + m1 - w1 / 2), (u1, v(u1, 0.012 + 0.004 * (k < 1)), y + m1 + w1 / 2), (u0, v(u0, 0.012 + 0.004 * (k < 1)), y + m0 + w0 / 2)][: 4 if w1 > 0.002 else 3], c, (0, s, 0.05))
        for u, r, w, o in ((1.42, 0.315, 0.16, 0.74), (-1.27, 0.385, 0.27, 0.86)):
            L.wheel(F, u, s * o, y + r, r, w, CHROME, 0); disc(F, u, s * (o + w / 2 + 0.008), y + r, r * 0.88, 0xefe9dc, s, r0=r * 0.7); disc(F, u, s * (o + w * 0.3), y + r, r * 0.64, wheels, s, n=12)
            for i in range(6): t = TAU * i / 6; disc(F, u + r * 0.46 * math.cos(t), s * (o + w * 0.3 + 0.003), y + r + r * 0.46 * math.sin(t), r * 0.075, 0x2a2b31, s, n=6)
            disc(F, u, s * (o + w * 0.42), y + r, r * 0.27, CHROME, s, 'metal', 10)
    F.tube('metal', [(1.42, -0.7, y + 0.33), (1.42, -0.5, y + 0.25), (1.42, 0.5, y + 0.25), (1.42, 0.7, y + 0.33)], 0.03, CHROME, 6); T.bar('metal', (-1.27, -0.75, y + 0.385), (-1.27, 0.75, y + 0.385), 0.09, 0.09, 0x2a2b31); F.bar('metal', (1.46, -0.5, y + 0.4), (1.46, 0.5, y + 0.4), 0.05, 0.05, 0x2a2b31); F.tube('metal', [(1.32, -0.45, y + 0.6), (1.32, 0.45, y + 0.6)], 0.014, CHROME, 5)
    E = [(-0.22, 0.46), (-0.25, 0.66), (-0.27, 0.9), (-0.23, 1.0), (-0.1, 1.055), (0, 1.065), (0.1, 1.055), (0.23, 1.0), (0.27, 0.9), (0.25, 0.66), (0.22, 0.46)]          # (the shell of the radiator, its bars)
    skin(T, 'paint', [[(u, a * k, y + 0.46 + (h - 0.46) * k) for a, h in E] for u, k in ((1.17, 0.97), (1.3, 1.0), (1.36, 0.97))], col, lambda i, j: (0, E[j][0] + E[j + 1][0], 0.3 + (E[j][1] - 0.8) * 2)); T.face('paint', [(1.34, a * 0.9, y + 0.46 + (h - 0.46) * 0.93) for a, h in E], 0x26262c, (1, 0, 0)); T.face('metal', [(1.18, a * 0.96, y + 0.46 + (h - 0.46) * 0.96) for a, h in E], 0x2a2b31, (-1, 0, 0))
    for i in range(-4, 5): F.box('metal', 1.34, 1.352, i * 0.047 - 0.008, i * 0.047 + 0.008, y + 0.49, y + 1.0 - 0.012 * abs(i) ** 1.4, CHROME, 'bwt')
    F.box('metal', 0.5, 1.1, -0.17, 0.17, y + 0.4, y + 0.78, 0x8b6a4a if kind == 'coupe' else 0x6f7f8f, 'b'); F.box('metal', 0.52, 1.0, -0.09, 0.09, y + 0.78, y + 0.9, 0xb9bec6, 'b')            # (the V8: heads, three carburettors, fan and hoses)
    for s in (-1, 1): F.bar('metal', (0.48, s * 0.2, y + 0.83), (1.08, s * 0.2, y + 0.83), 0.13, 0.1, CHROME)
    for i in range(3): F.lathe('metal', 0.6 + 0.16 * i, 0, [(0.045, y + 0.9), (0.04, y + 0.98), (0.07, y + 0.985), (0.075, y + 1.05), (0.03, y + 1.07)], CHROME, 9)
    F.lathe('metal', 1.13, 0, [(0.05, y + 0.6), (0.05, y + 0.7)], 0x55565e, 7); F.tube('paint', [(1.05, 0.05, y + 0.86), (1.14, 0.06, y + 0.95), (1.2, 0.06, y + 0.94)], 0.028, RUBBER, 6); F.lathe('metal', 0.44, -0.12, [(0.05, y + 0.72), (0.05, y + 0.9), (0.03, y + 0.95)], CHROME, 7)
    skin(T, 'paint', [[(-1.74 + a, v, y + 0.62 + b) for a, b in ((0.06, -0.12), (-0.07, -0.1), (-0.1, 0.0), (-0.06, 0.08), (0.06, 0.1))] for v in (-0.42, 0.42)], dim(col, 0.96), (-1, 0, 0.2)); hold(1.0)          # (the tank across its tail)
    for v in (-0.42, 0.42): T.face('paint', [(-1.74 + a, v, y + 0.62 + b) for a, b in ((0.06, -0.12), (-0.07, -0.1), (-0.1, 0.0), (-0.06, 0.08), (0.06, 0.1))], dim(col, 0.9), (0, v, 0))
    L.solid(T, -1.86, 1.76, -0.98, 0.98, y + tall)

# ---- the line that is ready to go: noses to the way out, a gap where the lane crosses
X = 3236.4
rod(X, -3244.8, 180, 0x24242c, 'roadster', 0xc23a3a, (0xf0762e, 0xffd25a)); rod(X + 0.1, -3239.1, 181, 0x8d3a34, 'coupe', 0xe9d9a8); rod(X + 0.1, -3209.4, 179, 0x6fb0a4, 'coupe', 0xeadfc8, trim=0xeadfc8)
for z, c, d in ((-3233.0, 'belair #a3161c', 180), (-3227.0, 'mustang #17402a', 179), (-3214.7, 'kupla #e4dfcf', 180.5), (-3203.5, 'belair #7fa9c4', 181)): L.car(X + 0.05, z, d, c)
def away(t): return (X - (0 if t < 0.35 else 32.0 * (t - 0.35) ** 1.6), -3248.0 - 28.0 * (t if t < 0.35 else 0.35 + (t - 0.35) * 0.72))      # (how the last one left: straight on, then round to Niittytie)
for e in (-0.72, 0.72):
    q = []
    for i in range(31): (a0, b0), (a1, b1) = away(i / 30), away(i / 30 + 0.01); l = math.hypot(a1 - a0, b1 - b0); q.append((a0 - (b1 - b0) / l * e, b0 + (a1 - a0) / l * e))
    L.skid(q, 0.24, 0.45)

# ---- the canopy at its real place: a slab with round corners on four posts down its middle, light under it, old pumps between the posts
x, z = 3224.5, -3252.2; T = L.T(x, z, 180); F = T.small(); g = [M.ground(x + a, z) for a in (-8, 0, 8)]; y = max(g); a, b, r = 9.0, 3.75, 1.5; h0, h1 = y + 4.65, y + 5.3
O = [(sx * (a - r) + r * math.cos(t), sy * (b - r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in (math.radians(t0 + 90 * i / 5) for i in range(6))]; n = len(O); hold(0.6)
R = lambda o, e: [(u * (1 + o / a), v * (1 + o / b), e) for u, v in O]
for i in range(n):
    j = (i + 1) % n; nrm = (O[i][0] / a, O[i][1] / b)
    for (o0, e0), (o1, e1), c in (((-0.12, h0), (0, h0 + 0.08), 0xd9d2c4), ((0, h0 + 0.08), (0, h1 - 0.1), 0xf3e9d6), ((0, h1 - 0.1), (-0.1, h1), 0xe58f7a)): p, q = R(o0, e0), R(o1, e1); T.face('paint', [p[i], p[j], q[j], q[i]], c, (O[i][0] + O[j][0], (O[i][1] + O[j][1]) * 2, 0.01))
T.face('concrete', R(-0.1, h1), 0x8d8a92, (0, 0, 1)); T.face('paint', R(-0.12, h0), 0xfbf3e4, (0, 0, -1)); hold(1.0)
for e, c in ((h0 + 0.17, PINK), (h1 - 0.17, CYAN)): p = R(0.05, e); L.tube(T, p + p[:1], c, 0.028, 5)
hold(0.15)
for u in (-6.6, -3.3, 0.0, 3.3, 6.6):
    for v in (-2.3, 2.3): T.box('lamp', u - 0.75, u + 0.75, v - 0.28, v + 0.28, h0 - 0.035, h0 + 0.01, 0xfff1d6, 't', True)
hold(0.6)
for u in (-6.9, -2.3, 2.3, 6.9): T.lathe('paint', u, 0, [(0.16, y - 0.3), (0.16, h0 - 0.75), (0.24, h0 - 0.4), (0.62, h0 - 0.08), (0.8, h0)], 0xf3e9d6, 12, cap=False); F.lathe('paint', u, 0, [(0.165, y + 0.2), (0.165, y + 1.1)], 0xe58f7a, 12, cap=False); L.post(T, u, 0, 0.22, 4)
for u in (-4.6, 4.6): T.box('concrete', u - 3.0, u + 3.0, -0.5, 0.5, y - 0.35, y + 0.15, 0xb9b4ab, 'b'); L.solid(T, u - 3.0, u + 3.0, -0.5, 0.5, y + 0.5)
hold(1.0)
for u, c in ((-5.4, 0xd9584f), (-3.8, 0x5f9ea8), (3.8, 0xe2b75a), (5.4, 0xd9584f)):       # (the pumps stand on the islands: carlife's own, lifted by the kerb)
    up, M.ground = M.ground, (lambda f, k: lambda q, w: f(q, w) * 0 + k)(M.ground, y + 0.05); L.pump(*L.xz(T, u, 0), 180, c); M.ground = up
T.box('metal', -4.3, 4.3, -0.08, 0.08, h1 + 0.9, h1 + 2.0, 0x2c2944, ''); [T.box('metal', e - 0.05, e + 0.05, -0.05, 0.05, h1, h1 + 0.9, 0x55565e, 'tb') for e in (-3.4, 0, 3.4)]
for s in (0, 180): t = L.T(x, z, 180 + s); L.neon(t, 0, 0.09, h1 + 1.12, 'BENSAA JA KAHVIA', 0.68, AMBER, halo=0.2); L.tube(t, [(-4.22, 0.12, h1 + 0.98), (4.22, 0.12, h1 + 0.98), (4.22, 0.12, h1 + 1.92), (-4.22, 0.12, h1 + 1.92), (-4.22, 0.12, h1 + 0.98)], PINK)
for u in (-5.4, 0, 5.4): L.pool(*L.xz(T, u, 0), 5.0, 0xfff0d8, 0.26, 16)

# ---- the cup over Ring III: a round sign on a mast, steam in three waves, both sides alike
x, z = 3254.4, -3233.6; T = L.T(x, z, 126); y = L.gy(T); c = y + 9.6; hold(0.6); T.lathe('metal', 0, 0, [(0.4, y - 0.3), (0.4, y + 0.2), (0.17, y + 0.4), (0.12, c - 1.9)], 0xe7e3da, 10); L.post(T, 0, 0, 0.3, 8)
for i in range(28): p, q = TAU * i / 28, TAU * (i + 1) / 28; T.face('metal', [(2.05 * math.cos(p), -0.12, c + 2.05 * math.sin(p)), (2.05 * math.cos(q), -0.12, c + 2.05 * math.sin(q)), (2.05 * math.cos(q), 0.12, c + 2.05 * math.sin(q)), (2.05 * math.cos(p), 0.12, c + 2.05 * math.sin(p))], 0x3d3a58, (math.cos(p), 0, math.sin(p)))
for s in (0, 180):
    t = L.T(x, z, 126 + s); hold(0.7); t.face('metal', [(2.05 * math.cos(TAU * i / 28), 0.12, c + 2.05 * math.sin(TAU * i / 28)) for i in range(28)], 0x2c2944, (0, 1, 0)); hold(1.0); L.halo(t, 0, 0.13, c, 2.0, 2.0, AMBER, 0.14, 18)
    L.tube(t, [(1.93 * math.cos(TAU * i / 32), 0.17, c + 1.93 * math.sin(TAU * i / 32)) for i in range(33)], PINK, 0.05, 5); cup = [(-0.95, -0.25), (-0.88, -0.72), (-0.68, -1.02), (-0.4, -1.15), (0.4, -1.15), (0.68, -1.02), (0.88, -0.72), (0.95, -0.25), (-0.95, -0.25)]; L.tube(t, [(a - 0.12, 0.17, c + b) for a, b in cup], CREAM, 0.055, 5)
    L.tube(t, [(0.8, 0.17, c - 0.4), (1.12, 0.17, c - 0.36), (1.2, 0.17, c - 0.6), (1.05, 0.17, c - 0.82), (0.7, 0.17, c - 0.86)], CREAM, 0.05, 5); L.tube(t, [(-1.1, 0.17, c - 1.3), (0.86, 0.17, c - 1.3)], AMBER, 0.05, 5)
    for i, a in enumerate((-0.62, -0.12, 0.38)): L.tube(t, [(a + 0.13 * math.sin(k * 0.85 + i), 0.17, c - 0.02 + (1.15 + 0.2 * (i == 1)) * k / 10) for k in range(11)], (CYAN, 0xbff3f2, CYAN)[i], 0.045, 5)
    t.box('metal', -1.6, 1.6, 0.0, 0.1, c - 3.2, c - 2.2, 0x2c2944, ''); L.neon(t, 0, 0.1, c - 3.05, 'KAHVI', 0.7, AMBER, r=0.034, halo=0.2)
L.pool(x, z, 6.0, PINK, 0.16, 18)

# ---- the shop's end wall hung with old wheels, a jack and drums under them; the pages of the notice board; cloth along the strip
T = L.T(3232.08, -3233.0, 271); F = T.small(); y = L.gy(T); hold(0.6); T.box('wood', -3.6, 3.6, 0.0, 0.04, y + 0.3, y + 2.95, 0xa98a6a, 'n')
for j in range(3):
    for i in range(8 - (j == 1)):
        u, h, k = -3.15 + 0.9 * i + 0.45 * (j == 1), y + 0.68 + 0.86 * j, (i * 5 + j * 3) % 7; r = 0.36 + 0.02 * (k % 3); w = 0.17; L.wheel(F, u, 0.15, h, r, w, (CHROME, 0xc23a3a, CHROME, 0xe9d9a8, 0x5f9ea8, CHROME, 0x3f4350)[k], (0, 5, 8, 0, 6, 10, 4)[k], 0.3 * k)
        if k in (0, 3, 4): disc(F, u, 0.15 + w / 2 + 0.008, h, r * 0.88, 0xefe9dc, 1, r0=r * 0.7)
        if k in (0, 3): disc(F, u, 0.15 + w * 0.3, h, r * 0.63, (0xc23a3a, 0, 0, 0x6fb0a4)[k], 1, n=12); disc(F, u, 0.15 + w * 0.42, h, r * 0.3, CHROME, 1, 'metal', 10)
hold(1.0); L.neon(T, 0, 0.05, y + 3.02, 'VANTEITA', 0.4, CYAN, halo=0.16, solid=mixed(CYAN, 0x232838, 0.72)); L.pool(*L.xz(T, 0, 1.5), 2.6, WARM, 0.25, 14, 1.5, 271); L.solid(T, -3.6, 3.6, 0.0, 0.28, y + 3); L.tyres(3232.9, -3228.9, 4)
T = L.T(3251.3, -3211.0, 92); F = T.small(); lo, y = L.foot(T, -1.5, 1.5, 0, 0); hold(0.8)
for s in (-1, 1): T.box('wood', s * 1.42 - 0.06, s * 1.42 + 0.06, -0.06, 0.06, lo - 0.3, y + 2.35, 0x7a5a44, 'b')
T.box('wood', -1.36, 1.36, -0.05, 0.03, y + 0.85, y + 2.1, 0xc9a27a, ''); [T.face('boards', [(-1.7, 0, y + 2.62), (1.7, 0, y + 2.62), (1.7, s * 0.5, y + 2.3), (-1.7, s * 0.5, y + 2.3)], 0xb5566b, (0, s * 0.5, 1)) for s in (-1, 1)]; [T.face('boards', [(-1.7, 0, y + 2.6), (1.7, 0, y + 2.6), (1.7, s * 0.5, y + 2.28), (-1.7, s * 0.5, y + 2.28)], 0x8a4a56, (0, -s * 0.5, -1)) for s in (-1, 1)]
hold(0.5); F.box('paint', -1.3, 1.3, 0.03, 0.045, y + 1.82, y + 2.06, 0x3d4a72, ''); L.word(F, 0, 0.05, y + 1.87, 'KAHVIAJELUT', 0.15, 0xf6ecd8)
for i, (u, h, w, e, c) in enumerate(((-1.05, 1.36, 0.34, 0.42, 0xf6f1e4), (-0.62, 1.3, 0.38, 0.5, 0xf3d9a4), (-0.62, 0.92, 0.36, 0.3, 0xf6f1e4), (-1.08, 0.94, 0.3, 0.36, 0xf0b7c6), (0.98, 1.28, 0.5, 0.48, 0xf6f1e4), (0.86, 0.9, 0.3, 0.32, 0xa9d3cf), (1.18, 0.93, 0.24, 0.28, 0xf3d9a4))): F.box('paint', u - w / 2, u + w / 2, 0.03, 0.036 + 0.002 * i, y + h, y + h + e, c, 'n'); [F.box('paint', u - w * 0.38, u + w * (0.38 - 0.16 * (q % 2)), 0.036, 0.0385 + 0.002 * i, y + h + e * (0.72 - 0.15 * q), y + h + e * (0.76 - 0.15 * q), 0x6b6470, 'n') for q in range(4)]; F.box('paint', u - 0.015, u + 0.015, 0.03, 0.06, y + h + e - 0.05, y + h + e - 0.02, 0xd23b42, '')
F.box('paint', -0.36, 0.64, 0.03, 0.04, y + 0.9, y + 1.76, 0xdfe9d9, 'n'); F.tube('paint', [(-0.2, 0.05, y + 1.02), (-0.05, 0.05, y + 1.2), (0.1, 0.05, y + 1.18), (0.18, 0.05, y + 1.38), (0.36, 0.05, y + 1.42), (0.42, 0.05, y + 1.62)], 0.012, 0xd23b42, 4); F.face('paint', [(0.14, 0.042, y + 0.98), (0.56, 0.042, y + 0.96), (0.52, 0.042, y + 1.2), (0.3, 0.042, y + 1.26)], 0x9fc6d6, (0, 1, 0)); disc(F, 0.42, 0.055, y + 1.62, 0.035, 0x2b2d36, 1, n=8); disc(F, -0.2, 0.055, y + 1.02, 0.035, 0x2b2d36, 1, n=8)      # (the evening's road on a map)
hold(0.2); T.box('lamp', -1.2, 1.2, 0.2, 0.26, y + 2.3, y + 2.34, 0xffe2b0, 't', True); hold(1.0); L.solid(T, -1.5, 1.5, -0.1, 0.1, y + 2.3); L.pool(*L.xz(T, 0, 0.9), 2.0, WARM, 0.3, 12, 1.2, 92)
L.banner((3251.8, -3255.6), (3251.6, -3246.4), 1.15, 'KAHVIAJELU KLO 18', 0.62, 0xf6efe2, 0x8a3f5c, sag=0.06); L.flags(3252.8, -3224.8, 6.4, (PINK, WHITE, CYAN)); L.flags(3253.4, -3219.6, 6.4, (AMBER, WHITE, PINK), 0.62); L.flags(3252.4, -3202.6, 6.4, (CYAN, WHITE, AMBER), 0.4)

# ---- the terrace on the brick house's corner: tables somebody has just left, cups and a pot on them, the word on the wall
BR = 0x9a5f4a; WALL = -3199.58
def coffee(x, z, y, n=3, s=0):
    F = L.T(x, z, 25 * s).small(); y = M.ground(x, z) + y; hold(0.45); F.lathe('paint', 0, 0, [(0.085, y), (0.095, y + 0.03), (0.06, y + 0.17), (0.055, y + 0.19), (0.012, y + 0.215)], (0xc23a3a, 0x3f7f8f, 0xe2b75a)[s % 3], 10); F.tube('paint', [(0.07, 0, y + 0.08), (0.14, 0, y + 0.16)], 0.014, (0xc23a3a, 0x3f7f8f, 0xe2b75a)[s % 3], 5)
    for i in range(n): a = 1.3 + 1.9 * i + s; F.lathe('paint', 0.3 * math.cos(a), 0.24 * math.sin(a), [(0.03, y), (0.042, y + 0.075), (0.036, y + 0.075), (0.03, y + 0.02)], (0xf6f1e4, 0xa9d3cf, 0xf0b7c6)[(i + s) % 3], 8)
    F.lathe('paint', -0.28, 0.02, [(0.06, y), (0.11, y + 0.012), (0.105, y + 0.015)], 0xf6f1e4, 9); F.lathe('paint', -0.28, 0.02, [(0.055, y + 0.012), (0.05, y + 0.05), (0.02, y + 0.065)], 0xc98a4a, 7); hold(1.0)
for i, (x, z, d) in enumerate(((3220.4, -3202.0, 4), (3225.2, -3202.1, 176), (3230.6, -3188.6, 88), (3230.7, -3185.0, 92), (3230.5, -3181.4, 90))): L.picnic(x, z, d, BR); coffee(x + 0.1, z, 0.76, 3 - i % 2, i)
L.parasol(3225.3, -3203.5, 0xe58f9e, 0xf6ecd8, 1.5); L.parasol(3230.6, -3186.8, 0x5f9ea8, 0xf6ecd8, 1.45); L.chair(3218.9, -3200.6, 200, 0xd9a24a); L.chair(3227.2, -3203.9, 40, 0x5f9ea8); L.rubbish(3228.4, -3199.0, 0x8a3f5c)
T = L.T(3221.4, WALL, 180); y = M.ground(3222.8, -3201); L.neon(T, 0, 0.03, y + 2.72, 'KAHVILA', 0.7, PINK, halo=0.18, solid=mixed(PINK, 0x2a2030, 0.72)); L.pool(3222.8, -3201.4, 3.0, WARM, 0.18, 14, 1.5, 0)
L.lights([(3218.6, -3205.0), (3228.2, -3204.8), (3228.9, -3193.4), (3232.6, -3189.8), (3232.8, -3178.8)], 3.6, 0.35, step=0.6); L.aframe(3228.9, -3206.6, 160, [('KAHVI', 0.17, 0xf6e6c4), ('PULLA', 0.17, 0xf0b7c6), ('SANTSIKUPPI', 0.1, 0xbfe3dc)])

# ---- the bays along the strip, motorcycles by the terrace, what came on a trailer; tools beside the rod that never quite runs
L.row((3247.0, -3241.0), (3246.3, -3192.0), 2.7, 90, ['w123 #d8c59c', '', 'amazon #9fb6c4', 'saab96 #b52d0c', '', 'mustang #0c0c0e', 'kupla #7fa6c2', '', '', 'volvo240 #6b1a1c', 'escort2 #e0b01c', '', 'hiace #9a6a3c', 'amazon #e4dfd0', '', 'datsun100a #d8a13a', 'w123 #23392c', ''], 2.5)
for i, (c, k) in enumerate(((0x7d2f3a, 'cruiser'), (0x26303f, 'cruiser'), (0x4f7f8f, 'tour'), (0xd08a3a, 'naked'))): bike(L, 3231.0, -3196.6 + 1.3 * i, 8 + 3 * (i % 2), c, k, lamp=i == 0)
L.car(3226.4, -3274.0, 6, 'hiace #2f5f95'); L.flatbed(3231.0, -3274.4, 94); L.tyres(3233.8, -3277.4, 4); L.tyres(3234.5, -3277.2, 3)
F = L.T(3234.5, -3240.3, 80); L.cabinet(F, 0, 0, L.gy(F)); L.jack(3234.6, -3238.3, 100); L.chair(3234.2, -3243.6, 268, 0xc97a8a); L.cooler(3234.1, -3244.8, 90, 0xe2b75a); coffee(3234.1, -3244.8, 0.39, 2, 1)
L.done()
