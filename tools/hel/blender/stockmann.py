"""Stockmann's department store (Sigurd Frosterus, 1930) between Mannerheimintie, Aleksanterinkatu and Keskuskatu: dark red brick in bays of tall narrow windows, an attic
of bay windows set back behind the cornice, a steep slate roof; and beside it the old house of brick and pale stone with its gables and the round tower on the corner of
Esplanadi. Heights off the laser scan, the outline off the map, the fronts off street photographs.
    <Blender python> tools/hel/blender/stockmann.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import flat, inset  # noqa: E402

O = (-195.0, 10072.0); S = Site('stockmann', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); W = lambda x, z: (x - O[0], z - O[1]); G = M.ground
S.house(441, -195, 10050, hide=True, r=60, reach=60); S.house(441, -178, 10106, hide=True, r=40, reach=60)
BRICK, SPAN, SLATE, COPPER, GLASS, BRONZE, PALE = 0x8f6550, 0x664a40, 0x57565a, 0xa5b7a4, 0x4d5862, 0x4c4a40, 0xb9ada0
# the outline, the house on its left: Mannerheimintie, the three walls to the old house, Keskuskatu, Aleksanterinkatu round its bend
MAIN = [W(*p) for p in ((-243.0, 10043.45), (-204.2, 10098.85), (-186.0, 10086.05), (-180.3, 10085.2), (-151.7, 10084.65), (-152.8, 10017.3), (-195.4, 10018.0), (-212.5, 10022.6))]
OPEN = [1, 0, 0, 0, 1, 1, 1, 1]; TOP, ATTIC, FLAT = 28.5, 33.7, 42.7
IN = inset(MAIN, [1.8 * e for e in OPEN]); RIM = inset(MAIN, [9.2 * e for e in OPEN]); edge = lambda P, i: (P[i], P[(i + 1) % len(P)])


def lay(Q, part, s0, s1, y0, y1, o, col, seed=0, long=8.0):
    """A piece of wall in lengths of some metres, each its own shade."""
    n = max(1, round((s1 - s0) / long)); N = Q.dirs()[0]
    for i in range(n): a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; Q.quad(part, [(a, o, y0), (b, o, y0), (b, o, y1), (a, o, y1)], dim(col, 0.965 + 0.07 * ((i * 3 + seed * 5) % 4) / 3), N)


def bays(a, b, top, seed, way=None, rows=4, attic=True):
    """One street front: shop windows under a bronze brow, broad piers, between them five tall windows a row between fins of brick; way: where the doors are."""
    x = lambda p: (p[0] + O[0], p[1] + O[1]); g0, g1 = G(*x(a)), G(*x(b)); lo = min(g0, g1); Q = T.front(a, b, top, lo - 0.8, BRICK, part='brick', proud=0.0, yg=lambda s: lo, seed=seed); L = Q.L; N, E_, W_ = Q.dirs()
    END = 2.4; n = max(1, round((L - 2 * END + 1.7) / 8.2)); w = (L - 2 * END + 1.7) / n; pier = 1.7; at0 = lambda i: 0 if i == 0 else L if i == n else END - pier / 2 + i * w; SH = 11.7; R0, R1 = 13.4, 25.2; h = (R1 - R0) / rows; gy = lambda s: g0 + (g1 - g0) * s / L
    lay(Q, 'brick', 0, L, 12.5, R0, 0, BRICK, seed); lay(Q, 'brick', 0, L, R1, top - 0.6, 0, BRICK, seed + 1)
    for i in range(n + 1):
        s0, s1 = at0(i) - (pier / 2 if i else 0), at0(i) + (pier / 2 if i < n else 0); s0, s1 = s0 - (END if i == n else 0), s1 + (END if i == 0 else 0); y = gy((s0 + s1) / 2); c = dim(BRICK, 0.98 + 0.05 * ((i * 5 + seed) % 3) / 2)
        for y0, y1 in ((y - 0.6, y + 0.7), (y + 0.7, SH + 0.8), (R0, (R0 + R1) / 2), ((R0 + R1) / 2, R1)): Q.quad('stone' if y1 < y + 1 else 'brick', [(s0, 0, y0), (s1, 0, y0), (s1, 0, y1), (s0, 0, y1)], 0x77716c if y1 < y + 1 else c, N)
        for s, g, out in ((s0, i > 0, W_), (s1, i < n, E_)):
            if not g: continue
            Q.quad('brick', [(s, -0.5, y - 0.6), (s, 0, y - 0.6), (s, 0, SH + 0.8), (s, -0.5, SH + 0.8)], dim(BRICK, 0.85), out); Q.quad('brick', [(s, -0.38, R0), (s, 0, R0), (s, 0, R1), (s, -0.38, R1)], dim(BRICK, 0.85), out)
    for i in range(n):
        s0, s1 = END + i * w, END + (i + 1) * w - pier; y = gy((s0 + s1) / 2); door = way is not None and s0 <= way <= s1; lit = (i * 7 + seed * 3) % 4 != 0; r = 0.1 if door else 0.7
        Q.quad('stone', [(s0, -0.4, y - 0.6), (s1, -0.4, y - 0.6), (s1, -0.4, y + r), (s0, -0.4, y + r)], 0x6d6764, N); Q.shop((s0 + s1) / 2, s1 - s0, y, SH - 1.0, nx=3, frame=BRONZE, depth=0.46, riser=r, trans=0, lit=lit and not door)
        Q.quad('paint', [(s0, -0.42, SH - 1.0), (s1, -0.42, SH - 1.0), (s1, -0.42, SH + 0.8), (s0, -0.42, SH + 0.8)], BRONZE, N)
        for e in range(rows):
            y0 = R0 + h * e; m = y0 + 0.62; c5 = (s1 - s0) / 5
            Q.quad('brick', [(s0, -0.36, y0), (s1, -0.36, y0), (s1, -0.36, m), (s0, -0.36, m)], SPAN, N); 
            for j in range(5): lit2 = (i * 11 + e * 5 + j * 7 + seed) % 13 == 0; Q.quad('glass', [(s0 + c5 * j, -0.38, m), (s0 + c5 * (j + 1), -0.38, m), (s0 + c5 * (j + 1), -0.38, y0 + h), (s0 + c5 * j, -0.38, y0 + h)], 0xc79a5e if lit2 else dim(GLASS, 0.85 + 0.06 * ((i * 3 + e + j * 2) % 5)), N, lit2)
            Q.quad('stone', [(s0, -0.36, m), (s1, -0.36, m), (s1, -0.22, m - 0.05), (s0, -0.22, m - 0.05)], 0x8b7a72, (0, 0, 1))
        Q.quad('brick', [(s0, -0.38, R0), (s1, -0.38, R0), (s1, 0, R0), (s0, 0, R0)], PALE, (0, 0, 1)); Q.quad('brick', [(s0, -0.38, R1), (s1, -0.38, R1), (s1, 0, R1), (s0, 0, R1)], dim(BRICK, 0.6), (0, 0, -1))
        for e in range(1, 5): Q.box('brick', s0 + c5 * e - 0.24, s0 + c5 * e + 0.24, -0.38, -0.05, R0, R1, dim(BRICK, 1.02), 'bt')
    Q.box('paint', 0, L, -0.3, 0.55, SH, SH + 0.42, BRONZE, ''); Q.box('stone', 0, L, 0, 0.14, 12.5, 12.8, 0x86605a, 'b')
    d = max(2, round(L / 1.15)); [Q.box('stone', L * (i + 0.24) / d, L * (i + 0.76) / d, 0, 0.05, top - 2.1, top - 1.1, 0x9d9189, 'bt') for i in range(d)]; Q.box('stone', 0, L, 0, 0.1, R1 + 0.35, R1 + 0.5, 0x86605a, 'b')
    Q.box('stone', -0.4, L + 0.4, -0.2, 0.55, top - 0.6, top - 0.12, 0x7d5a50, 't'); Q.box('paint', -0.45, L + 0.45, -2.0 if attic else -0.4, 0.62, top - 0.12, top, COPPER, 'b')
    if way is not None:                                                       # the canopy of bronze and yellow glass over the doors, the name on it
        Q.box('paint', way - 7, way + 7, 0.3, 4.2, 11.2, 11.75, BRONZE, 'b'); Q.quad('glass', [(way - 7, 0, 11.2), (way + 7, 0, 11.2), (way + 7, 4.1, 11.2), (way - 7, 4.1, 11.2)], 0xe6cf8e, (0, 0, -1), True)
        Q.sign(way, 11.85, 'STOCKMANN', 1.25, 0xf4f3ee, 0.15, o=3.9, part='paint', space=1.05); [Q.box('paint', way - 7 + 14 * i / 8 - 0.04, way - 7 + 14 * i / 8 + 0.04, 0, 4.15, 11.12, 11.2, BRONZE, 't') for i in range(1, 8)]
    return Q


def above(i, seed):
    """The attic set back over a front (bay windows between brick, a row of small windows, a cornice) and the slope of slate over it."""
    a, b = edge(IN, i); Q = T.front(a, b, ATTIC, TOP, BRICK, part='brick', proud=0.0, yg=lambda s: TOP, seed=seed); L = Q.L; N = Q.dirs()[0]; lay(Q, 'brick', 0, L, TOP, ATTIC - 0.5, 0, BRICK, seed)
    n = max(1, round(L / 4.1)); w = L / n; U, D = 0.95, 1.55
    for e in range(n):
        s = w * (e + 0.5); lit = (e * 5 + seed) % 11 == 0; c = 0xc79a5e if lit else dim(GLASS, 1.0 + 0.06 * (e % 3)); y0, y1, y2 = TOP + 0.75, TOP + 2.55, TOP + 2.95; P = [(s - D, 0.02), (s - U, 0.95), (s + U, 0.95), (s + D, 0.02)]
        for (p, o), (q, o1) in zip(P, P[1:]):
            l = math.hypot(q - p, o1 - o); nn = (-(o1 - o) / l, (q - p) / l); O_ = (Q.d[0] * nn[0] + Q.n[0] * nn[1], Q.d[1] * nn[0] + Q.n[1] * nn[1], 0)
            Q.quad('brick', [(p, o, TOP), (q, o1, TOP), (q, o1, y0), (p, o, y0)], dim(BRICK, 0.95), O_); Q.quad('glass', [(p, o, y0), (q, o1, y0), (q, o1, y1), (p, o, y1)], c, O_, lit); Q.quad('paint', [(p, o, y1), (q, o1, y1), (q, o1, y2), (p, o, y2)], 0x6a4c42, O_)
        Q.quad('paint', [(p, o, y2) for p, o in P], 0x55504c, (0, 0, 1))
        for p in (s - U, s + U): Q.box('paint', p - 0.07, p + 0.07, 0.8, 0.99, y0, y1, PALE, 'bt')
    d = max(2, round(L / 1.0)); [Q.box('stone', L * (j + 0.25) / d, L * (j + 0.75) / d, 0, 0.05, ATTIC - 1.55, ATTIC - 0.7, 0xcfc5b8, 'bt') for j in range(d)]
    Q.box('stone', -0.3, L + 0.3, -0.2, 0.42, ATTIC - 0.5, ATTIC - 0.1, 0x7d5a50, 't'); Q.box('paint', -0.34, L + 0.34, -0.6, 0.48, ATTIC - 0.1, ATTIC + 0.02, COPPER, 'b')
    c, d_ = edge(RIM, i); m = max(1, round(L / 7)); mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); o = Q.n; rise, run = FLAT - ATTIC, 7.4
    for e in range(m):
        s, t = e / m, (e + 1) / m
        for r in range(2):
            u, v = r / 2, (r + 1) / 2; pt = lambda q, z: (*mix(mix(a, b, q), mix(c, d_, q), z), ATTIC + rise * z); T.face('plaster', [pt(s, u), pt(t, u), pt(t, v), pt(s, v)], dim(SLATE, 0.95 + 0.08 * ((e * 3 + r * 5) % 4) / 3), (o[0] * rise, o[1] * rise, run))
    T.bar('paint', (*c, FLAT + 0.1), (*d_, FLAT + 0.1), 0.5, 0.3, 0x6a6a6c)


q0 = bays(*edge(MAIN, 0), TOP, 1, way=41.0); bays(*edge(MAIN, 4), TOP, 2); q5 = bays(*edge(MAIN, 5), TOP, 3); bays(*edge(MAIN, 6), TOP, 4); q7 = bays(*edge(MAIN, 7), TOP, 5)
for i in (0, 4, 5, 6, 7): above(i, i + 1)
# its walls over the old house, which the roof comes out to
prof = lambda i, j: [(*MAIN[j], TOP), (*IN[j], TOP), (*IN[j], ATTIC), (*RIM[j], FLAT)]                          # (at corner j the attic and the slope show their section)
for i in (1, 2, 3):
    a, b = edge(MAIN, i); L = math.hypot(b[0] - a[0], b[1] - a[1]); o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); s0 = [0, 1.9, 1.9, 9.6] if i == 1 else [0] * 4; s1 = [L, L - 1.8, L - 1.8, L - 9.2] if i == 3 else [L] * 4
    P = lambda s, y: (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L, y); T.face('brick', [P(s0[0], 26.5), P(s1[0], 26.5), P(s1[0], TOP), P(s0[0], TOP)], BRICK, (*o, 0)); T.face('brick', [P(s0[1], TOP), P(s1[1], TOP), P(s1[2], ATTIC), P(s0[2], ATTIC)], dim(BRICK, 1.02), (*o, 0)); T.face('brick', [P(s0[2], ATTIC), P(s1[2], ATTIC), P(s1[3], FLAT), P(s0[3], FLAT)], BRICK, (*o, 0))
flat(T, RIM, FLAT, 0xa8a7a4)
# what stands on the roof: the halls of light, the white lift tower with its S
t = T.turn(W(-187.0, 10052.0), 0.0); t.box('plaster', -14, 26, -22, 25, FLAT, 46.2, 0xc3c2be, 'bt'); flat(t, [(-14, -22), (26, -22), (26, 25), (-14, 25)], 46.2, 0xb4b3b0); t = T.turn(W(-203.0, 10040.0), -14.0); t.box('glass', -11, 11, -5, 5, FLAT, 45.8, 0xa9c0bb, 'b')
t = T.turn(W(-198.0, 10068.5), -35.0); t.box('plaster', -2.4, 2.4, -2.4, 2.4, FLAT, 59.2, 0xeae8e2, 'b'); t.box('paint', -2.7, 2.7, -2.7, 2.7, 59.2, 59.8, 0x9fb3a2, ''); [t.box('paint', -2.44, 2.44, -2.44, 2.44, y, y + 0.08, 0xc7c5be, 'bt') for y in (47, 49.5, 52, 54.5)]
for a, b in (((-2.4, 2.4), (2.4, 2.4)), ((2.4, 2.4), (2.4, -2.4)), ((2.4, -2.4), (-2.4, -2.4)), ((-2.4, -2.4), (-2.4, 2.4))): t.front(a, b, 59, 50, 0xffffff, proud=0.0).sign(2.4, 53.6, 'S', 3.2, 0x2f8a55, 0.08, part='paint')
T.bar('paint', (*W(-198, 10068.5), 59.8), (*W(-198, 10068.5), 65.0), 0.12, 0.12, 0xdedcd6)
# the name down both sides of the corner on Mannerheimintie, letter under letter
for Q, s in ((q0, 1.2), (q7, q7.L - 1.2)): [Q.sign(s, 24.2 - 1.42 * i, c, 1.05, 0xf4f3ee, 0.16, o=0.02, part='paint') for i, c in enumerate('STOCKMANN')]
# the clock everybody meets under, by the doors on the corner of Aleksanterinkatu and Keskuskatu
cl = T.turn(W(-156.5, 10016.2), 0.0); cy = 9.3
for g_ in (-1, 1):
    disc = [(0.75 * math.cos(2 * math.pi * i / 18), 0.18 * g_, cy + 0.75 * math.sin(2 * math.pi * i / 18)) for i in range(18)]
    for i in range(1, 17): cl.face('paint', [disc[0], disc[i], disc[i + 1]], 0xf5f1e4, (0, g_, 0), True)
    for a, l in ((60, 0.42), (-30, 0.6)): cl.bar('paint', (0, 0.2 * g_, cy), (l * math.cos(math.radians(a)), 0.2 * g_, cy + l * math.sin(math.radians(a))), 0.07, 0.03, 0x2a2a2c)
for i in range(18): a, b = (2 * math.pi * (i + e) / 18 for e in (0, 1)); cl.face('paint', [(0.8 * math.cos(q), v, cy + 0.8 * math.sin(q)) for q, v in ((a, -0.18), (b, -0.18), (b, 0.18), (a, 0.18))], BRONZE, (math.cos(a), 0, math.sin(a)))
cl.bar('paint', (0, 0, cy + 0.8), (0, 0, 11.8), 0.12, 0.12, BRONZE)

# ---- the old house to the south: brick with pale stone, gables, small stone dormers, a tower on the corner
A = [W(*p) for p in ((-204.2, 10098.85), (-183.75, 10128.05), (-151.2, 10127.6), (-151.7, 10084.65), (-180.3, 10085.2), (-186.0, 10086.05))]; EA, RA = 29.3, 34.8
RED, STONE, GREEN, FR = 0xb2705c, 0xe2d6c0, 0x9db39c, 0x5d463c


def old(a, b, n, gables, seed):
    x = lambda p: (p[0] + O[0], p[1] + O[1]); lo = min(G(*x(a)), G(*x(b))); Q = T.front(a, b, EA, lo - 0.8, RED, part='brick', proud=0.0, yg=lambda s: lo, foot=0.9, seed=seed); L = Q.L; w = L / n; fl = [11.8, 15.6, 19.2, 22.6, 25.9]
    for i in range(n):
        s = w * (i + 0.5); Q.shop(s, w - 1.3, lo + 0.5, 10.4, nx=3, frame=FR, lit=(i + seed) % 3 != 0)
        for e, y in enumerate(fl):
            wd = 2.3 if i in gables else 1.55; H = 2.3 if e < 3 else 2.05; Q.win(s, wd, y, y + H, panes=(3 if i in gables else 2, 2), depth=0.22, frame=0xf0e9da, sill=STONE, lit=(i * 7 + e * 3 + seed) % 6 == 0); Q.box('stone', s - wd / 2 - 0.25, s + wd / 2 + 0.25, 0, 0.1, y + H, y + H + 0.38, STONE, 'b')
            [Q.box('stone', s + g * wd / 2 - 0.13 + g * 0.13, s + g * wd / 2 + 0.13 + g * 0.13, 0, 0.07, y, y + H, STONE, 'bt') for g in (-1, 1)] if e in (0, 4) else None
        if i in gables and i < n: Q.box('stone', s - 1.7, s + 1.7, 0, 1.05, 18.6, 18.85, STONE, ''); [Q.box('metal', s - 1.65 + 3.3 * j / 10 - 0.02, s - 1.65 + 3.3 * j / 10 + 0.02, 0.98, 1.02, 18.85, 19.8, 0x3a3436, 'bt') for j in range(11)]; Q.box('metal', s - 1.7, s + 1.7, 0.96, 1.04, 19.8, 19.87, 0x3a3436, '')
    for y, h, p in ((10.7, 0.5, 0.22), (14.6, 0.2, 0.1), (25.2, 0.3, 0.16)): Q.box('stone', 0, L, 0, p, y, y + h, STONE, 'b')
    Q.box('stone', 0, L, 0, 0.42, EA - 0.55, EA - 0.05, STONE, ''); Q.done(); N = Q.dirs()[0]
    for i in range(n):
        s = w * (i + 0.5); g = i in gables; hw, y1, y2 = (2.3, 31.4, 34.6) if g else (0.85, 30.6, 31.7)
        Q.quad('brick' if g else 'stone', [(s - hw, 0.05, EA - 0.05), (s + hw, 0.05, EA - 0.05), (s + hw, 0.05, y1), (s - hw, 0.05, y1)], RED if g else STONE, N); Q.quad('brick' if g else 'stone', [(s - hw, 0.05, y1), (s + hw, 0.05, y1), (s, 0.05, y2)], RED if g else STONE, N)
        for e, out in ((-1, Q.dirs()[2]), (1, Q.dirs()[1])): Q.quad('brick' if g else 'stone', [(s + e * hw, 0.05, EA - 0.1), (s + e * hw, -2.6 if g else -1.4, EA - 0.1), (s + e * hw, -2.6 if g else -1.4, y1), (s + e * hw, 0.05, y1)], dim(RED if g else STONE, 0.9), out); Q.quad('plaster', [(s + e * hw, 0.05, y1), (s, 0.05, y2), (s, -5.6 if g else -2.4, y2), (s + e * hw, -2.6 if g else -1.4, y1)], GREEN, (*[q * 0.6 for q in out[:2]], 0.8)); p, q = Q.P(s + e * (hw + 0.1), 0.05, y1 - 0.1), Q.P(s, 0.05, y2 + 0.12); k.bar('stone', p, q, 0.5, 0.24, STONE)
        Q.quad('glass', [(s - hw * 0.4, 0.09, EA + 0.35), (s + hw * 0.4, 0.09, EA + 0.35), (s + hw * 0.4, 0.09, y1 - 0.2), (s - hw * 0.4, 0.09, y1 - 0.2)], GLASS, N); Q.box('stone', s - hw * 0.4 - 0.15, s + hw * 0.4 + 0.15, 0.05, 0.16, y1 - 0.2, y1 + 0.1, STONE, 'b')
        p = Q.P(s, 0.05, y2); T.lathe('stone', p[0] + 0, p[1] + 0, [(0.22, y2), (0.28, y2 + 0.2), (0.08, y2 + 0.4), (0.16, y2 + 0.75), (0.0, y2 + 1.1)], STONE, 6)
    return Q


o1 = old(A[0], A[1], 7, (2, 4), 21); o2 = old(A[1], A[2], 7, (3,), 22)
q = bays(A[2], A[3], 28.4, 23, attic=False)
R = inset(A, [7.0, 7.0, 3.0, 0, 0, 0])
for i, y0 in ((0, EA), (1, EA), (2, 28.4)):
    (a, b), (c, d) = edge(A, i), edge(R, i); L = math.hypot(b[0] - a[0], b[1] - a[1]); o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); m = max(1, round(L / 6)); mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); dd = 7.0 if i < 2 else 3.0
    for e in range(m): s, t_ = e / m, (e + 1) / m; T.face('plaster', [(*mix(a, b, s), y0), (*mix(a, b, t_), y0), (*mix(c, d, t_), RA), (*mix(c, d, s), RA)], dim(GREEN if i < 2 else 0x8d6b60, 0.95 + 0.08 * ((e * 3) % 4) / 3), (o[0] * (RA - y0), o[1] * (RA - y0), dd))
flat(T, R, RA, 0xa58f86)
for s in (0.18, 0.44, 0.7): p = (A[0][0] + (A[1][0] - A[0][0]) * s, A[0][1] + (A[1][1] - A[0][1]) * s); t = T.turn((p[0] + 5.6, p[1] - 3.9), 55.0); t.box('brick', -1.5, 1.5, -0.45, 0.45, 32.0, 36.6, RED, 'b'); t.box('stone', -1.65, 1.65, -0.6, 0.6, 36.6, 36.9, STONE, '')
tw = (A[1][0] + 1.2, A[1][1] - 1.6); T.lathe('brick', *tw, [(3.0, 11.0), (3.0, 32.6)], RED, 16, False)
for y, r, h in ((10.6, 3.25, 0.7), (18.4, 3.12, 0.25), (25.2, 3.15, 0.35), (32.6, 3.5, 0.7)): T.lathe('stone', *tw, [(2.9, y - 0.05), (r, y), (r, y + h), (2.9, y + h + 0.05)], STONE, 16, False)
T.lathe('stone', *tw, [(1.6, 9.3), (3.1, 10.6)], STONE, 16, False); T.lathe('plaster', *tw, [(3.65, 33.2), (2.5, 36.6), (1.2, 40.6), (0.25, 43.6)], 0x6e6c70, 16, False); T.lathe('paint', *tw, [(0.25, 43.5), (0.4, 43.9), (0.1, 44.4), (0.0, 46.4)], GREEN, 6)
for i in range(7):
    a = math.radians(-22 + 38 * i); c, s = math.cos(a), math.sin(a)
    for y0, y1 in ((13.0, 15.6), (19.6, 22.2), (26.4, 28.6), (29.6, 31.8)): q_ = lambda x, o, y: (tw[0] + c * (3.0 + o) - s * x, tw[1] + s * (3.0 + o) + c * x, y); T.face('stone', [q_(-0.62, 0.02, y0 - 0.2), q_(0.62, 0.02, y0 - 0.2), q_(0.62, 0.02, y1 + 0.3), q_(-0.62, 0.02, y1 + 0.3)], STONE, (c, s, 0)); T.face('glass', [q_(-0.42, 0.05, y0), q_(0.42, 0.05, y0), q_(0.42, 0.05, y1), q_(-0.42, 0.05, y1)], GLASS, (c, s, 0))
ringl = [*MAIN[:1], A[0], A[1], A[2], *MAIN[4:], MAIN[0]]; S.wall(*[(p[0] + O[0], p[1] + O[1]) for p in ringl], top=26.0, both=True); S.clear(*[(p[0] + O[0], p[1] + O[1]) for p in ringl[:-1]])
k.shade(2.4, 24, 0.7, others=[f]); f.shade(0.5, 8, 0.45, others=[k])
S.save({'main': k, 'fine': f})
