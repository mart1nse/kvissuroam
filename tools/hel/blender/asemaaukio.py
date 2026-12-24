"""The west side of the station square (Asema-aukio, Elielinaukio): the Sokos house (Erkki Huttunen, 1952) with its bands of dark stone and blue awnings, the yellow brick
post office (Postitalo, 1938) with its tall slab, the pink restaurant between the bus stops with its two round gables, the metro's glass entrance.
Outlines off the map, heights off the laser scan, the fronts off street photographs.
    <Blender python> tools/hel/blender/asemaaukio.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import curve, flat, inset, reveal, ring, skin  # noqa: E402
from street import GLASS, awning, near, noise, panes, sign  # noqa: E402

O = (-360.0, 9745.0); S = Site('asemaaukio', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); W = lambda x, z: (x - O[0], z - O[1]); G = M.ground; X = lambda p: (p[0] + O[0], p[1] + O[1])
S.house(423, -380, 9815, hide=True, r=60, reach=80); S.house(386, -395, 9700, hide=True, r=70, reach=90); S.house(380, -314, 9714, hide=True, r=30, reach=40); S.house(409, -283, 9802, hide=True, r=20, reach=20); S.house(389, -251, 9784.5, hide=True, r=12, reach=12)
WHT, RED, BLUE, DARK, FR = 0xf4f2ea, 0xd8413c, 0x4d6dac, 0x4c4a4b, 0x3b3b3e


def ground_of(a, b, L):
    A, B = X(a), X(b); return lambda s: G(A[0] + (B[0] - A[0]) * s / L - (B[1] - A[1]) / L * 0.8, A[1] + (B[1] - A[1]) * s / L + (B[0] - A[0]) / L * 0.8)


# ---- Sokos: five rows of small windows between bands of stone, a storey of glass under blue awnings, shops
STONE = 0x787b7b; WOOD = 0x8a5f43; R0, H = 14.75, 3.55; TOP = 32.7


def sokos(a, b, seed, awn=True):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); gy = ground_of(a, b, L); lo = min(gy(L * i / 8) for i in range(9)); Q = T.front(a, b, TOP, lo - 0.6, STONE, part='stone', proud=0.0, yg=gy, seed=seed, lit=0.5); q = near(F, Q); N = Q.dirs()[0]; n = max(1, round(L / 1.66)); w = L / n
    for e in range(5):
        y = R0 + H * e
        for i in range(n):
            h = noise(i, e, seed); on = h < 0.1; Q.quad('lamp' if on else 'glass', [(w * i, -0.3, y), (w * (i + 1), -0.3, y), (w * (i + 1), -0.3, y + 2.25), (w * i, -0.3, y + 2.25)], dim(0xf0c88c, 0.6 + 2 * h) if on else dim(GLASS, 0.8 + 0.45 * h), N, on)
            s = w * i; Q.box('stone', s - 0.27 if i else 0, s + 0.27, -0.3, 0.0, y, y + 2.25, dim(STONE, 0.94 + 0.08 * noise(i, e, 3)), 'bt'); q.box('paint', s + 0.27, s + 0.33, -0.3, -0.2, y, y + 2.25, 0xb0aea9, 'bt'); q.box('paint', s + w - 0.33, s + w - 0.27, -0.3, -0.2, y, y + 2.25, 0xb0aea9, 'bt'); q.box('paint', s + 0.3, s + w - 0.3, -0.3, -0.2, y + 0.62, y + 0.68, 0xb0aea9, '')
        Q.box('stone', L - 0.27, L, -0.3, 0.0, y, y + 2.25, STONE, 'bt'); m = max(1, round(L / 6.6)); y1 = min(TOP, y + H)
        for i in range(m): p, r = L * i / m, L * (i + 1) / m; Q.quad('stone', [(p, 0.06, y + 2.25), (r, 0.06, y + 2.25), (r, 0.06, y1), (p, 0.06, y1)], dim(STONE, 0.95 + 0.09 * noise(i, e, seed, 1)), N)
        Q.box('stone', 0, L, -0.3, 0.06, y + 2.2, y + 2.25, dim(STONE, 0.9), 'tw'); Q.box('stone', 0, L, -0.3, 0.2, y - 0.16, y, dim(STONE, 1.12), '')
    Q.box('stone', 0, L, -0.6, 0.55, TOP - 0.35, TOP, dim(STONE, 1.1), '')
    n = max(1, round(L / 5.0)); w = L / n                                        # (the storey of glass, the dark band under it with the names, the shops)
    for i in range(n):
        s0, s1 = w * i, w * (i + 1); g = gy((s0 + s1) / 2); panes(Q, s0 + 0.1, s1 - 0.1, 10.75, 14.1, -0.25, 2, seed + i, 0.3, 0x4a525c); q.box('paint', s0 - 0.05, s0 + 0.1, -0.25, 0.04, 10.7, 14.2, FR, 'bt'); q.box('paint', (s0 + s1) / 2 - 0.04, (s0 + s1) / 2 + 0.04, -0.25, -0.12, 10.7, 14.2, FR, 'bt')
        Q.shop((s0 + s1) / 2, w - 0.5, g + 0.05, 9.4, nx=3, frame=FR, depth=0.6, riser=0.2, trans=max(0.4, (7.4 - g) / (9.4 - g)), lit=noise(i, seed, 9) > 0.3); Q.box('stone', s0 - 0.25 if i else 0, s0 + 0.25, -0.6, 0.02, lo - 0.6, 9.5, DARK, 'bt'); Q.quad('stone', [(s0, -0.55, lo - 0.6), (s1, -0.55, lo - 0.6), (s1, -0.55, g + 0.3), (s0, -0.55, g + 0.3)], DARK, N)
    Q.box('stone', L - 0.25, L, -0.6, 0.02, lo - 0.6, 9.5, DARK, 'bt'); Q.box('stone', 0, L, -0.6, 0.3, 9.4, 10.7, 0x504d4c, ''); Q.box('stone', 0, L, -0.3, 0.08, 14.1, 14.6, dim(STONE, 0.9), '')
    if awn:
        for i in range(n): far = seed == 31 and i < 2 or seed == 38; awning(Q, w * i + 0.05, w * (i + 1) - 0.05, 14.45, 13.6 if far else 13.95, 2.9 if far else 1.1, BLUE)
    return Q


SK = [W(*p) for p in ((-343.4, 9837.5), (-349.6, 9775.5), (-410.3, 9781.4), (-416.3, 9784.2), (-419.1, 9790.0), (-418.1, 9795.7), (-373.6, 9859.2), (-359.4, 9848.6))]
fr = [sokos(SK[i], SK[(i + 1) % 8], 31 + i, i not in (2, 3, 4)) for i in range(8)]; se = fr[0]; q = near(F, se)


def tower(Q, s, w, y0, y1, seed):
    """The dark board that stands out over two storeys and more: the name on it, the lit screen under it."""
    m = y0 + (y1 - y0) * 0.5; Q.box('paint', s - w / 2, s + w / 2, 0.1, 0.95, y0, y1, 0x3a3f4c, ''); q = near(F, Q); sign(q, s, m + 1.6, 'SOKOS', w * 0.24, WHT, 0.1, o=0.95, part='lamp', lit=True); c = ((0x4fae62, 0xe8efe0, 0x2f7a45), (0xd9576a, 0xf0d9c8, 0x8a3f58), (0xe9a24a, 0xfbe9c8, 0xa8562f))[seed % 3]
    for i, (p, r, v, h, col) in enumerate(((0.08, 0.92, 0.04, 0.94, c[0]), (0.2, 0.8, 0.12, 0.5, c[1]), (0.3, 0.7, 0.36, 0.72, c[2]), (0.16, 0.84, 0.78, 0.86, c[1]))): Q.quad('lamp', [(s - w / 2 + w * p, 0.96 + 0.01 * i, y0 + (m - y0) * v), (s - w / 2 + w * r, 0.96 + 0.01 * i, y0 + (m - y0) * v), (s - w / 2 + w * r, 0.96 + 0.01 * i, y0 + (m - y0) * h), (s - w / 2 + w * p, 0.96 + 0.01 * i, y0 + (m - y0) * h)], col, Q.dirs()[0], True)


tower(se, 48.5, 5.0, 9.8, 22.2, 0); tower(se, 5.0, 4.6, 9.8, 21.6, 1); tower(fr[1], 47.0, 4.8, 9.8, 21.8, 2)
for s, y, t, h, c in ((57.5, 9.72, 'SOKOS', 0.62, WHT), (37.5, 9.7, 'HESBURGER', 0.55, WHT), (43.0, 9.7, 'COFFEE HOUSE', 0.6, WHT), (56.5, 7.25, 'S-MARKET 24h', 0.55, WHT), (10.5, 9.7, 'CASA LARGO', 0.6, WHT), (28.0, 11.0, 'VAAKUNA', 1.0, WHT), (31.5, 30.15, 'VAAKUNA', 0.62, WHT)): sign(q, s, y, t, h, c, 0.1, o=(0.32 if y < 10 else 0.12) if y != 7.25 else 0.05, part='lamp', lit=True)
n1 = near(F, fr[1])
for s, y, t, h in ((6.0, 7.2, 'S-MARKET 24h', 0.5), (4.0, 9.72, 'SOKOS', 0.62), (27.0, 9.72, 'EMOTION', 0.55), (38.0, 9.72, 'SOKOS HERKKU', 0.5)): sign(n1, s, y, t, h, WHT, 0.1, o=0.32 if y > 9 else 0.05, part='lamp', lit=True)
n7 = near(F, fr[7]); sign(n7, 12.5, 9.72, 'CASA LARGO', 0.6, WHT, 0.1, o=0.32, part='lamp', lit=True)
for Q, s, y, r in ((se, 24.4, 11.45, 0.55), (se, 29.0, 30.45, 0.4)): se_ = [(s + r * math.cos(2 * math.pi * i / 12), 0.14, y + r * math.sin(2 * math.pi * i / 12)) for i in range(12)]; [q.quad('lamp', [se_[0], se_[i], se_[i + 1]], RED, Q.dirs()[0], True) for i in range(1, 11)]
sg = [(22.0 + 13.0 * i / 8, 9.35 - 0.5 * math.sin(math.pi * i / 8)) for i in range(9)]                 # (the hotel's canopy, a shell of wood that hangs over the doors)
for (s0, y0), (s1, y1) in zip(sg, sg[1:]):
    for o0, o1, d0, d1 in ((0.3, 2.4, 0.0, 0.12), (2.4, 4.6, 0.12, 0.42)): se.quad('wood', [(s0, o0, y0 + d0), (s1, o0, y1 + d0), (s1, o1, y1 + d1), (s0, o1, y0 + d1)], dim(WOOD, 0.95), (0, 0, -1))
    se.quad('paint', [(s0, 4.6, y0 + 0.42), (s1, 4.6, y1 + 0.42), (s1, 4.6, 10.1), (s0, 4.6, 10.1)], 0x4a3d36, se.dirs()[0]); se.quad('paint', [(s0, 0.3, 10.1), (s1, 0.3, 10.1), (s1, 4.6, 10.1), (s0, 4.6, 10.1)], 0x6a625c, (0, 0, 1))
for s, out in ((22.0, se.dirs()[2]), (35.0, se.dirs()[1])): se.quad('paint', [(s, 0.3, 9.3), (s, 4.6, 9.75), (s, 4.6, 10.1), (s, 0.3, 10.1)], 0x4a3d36, out)
for i in range(5): q.box('lamp', 23.6 + 2.4 * i - 0.12, 23.6 + 2.4 * i + 0.12, 2.2, 2.44, 8.85, 8.92, 0xfff0d0, 't', True)
[near(F, Q).box('paint', s - 0.05, s + 0.05, 0.3, 0.38, TOP, TOP + 0.85, 0xe2e2de, 'b') for Q in fr for s in [0.5 + 0.7 * i for i in range(int(Q.L / 0.7))]]; flat(T, SK, 32.5, 0x9d9c9a); lv = [(36.3, [5.0] * 8), (40.5, [10.0] * 8), (43.1, [14.0] * 8)]; y0 = 32.5
for e, (y1, d) in enumerate(lv):
    P = inset(SK, [v * (0.55 if i in (3, 4) else 1) for i, v in enumerate(d)]); P = [p for i, p in enumerate(P) if i not in (3, 4)]
    for a, b in zip(P, [*P[1:], P[0]]):
        Q = T.front(a, b, y1, y0, STONE, proud=0.0)
        if Q.L < 1: continue
        panes(Q, 0, Q.L, y0 + 0.5, y1 - 0.75, 0.0, max(1, round(Q.L / 1.8)), 60 + e, 0.14); Q.box('stone', 0, Q.L, -0.1, 0.02, y0, y0 + 0.5, 0x6e6f72, 'b'); Q.box('paint', -0.3, Q.L + 0.3, -0.3, 0.7, y1 - 0.75, y1, 0x74777c, ''); r = near(F, Q); [r.box('paint', s - 0.03, s + 0.03, 0.55, 0.61, y1, y1 + 1.0, 0xb9b8b4, 'b') for s in range(1, int(Q.L), 3)]; r.box('paint', 0, Q.L, 0.55, 0.61, y1 + 0.95, y1 + 1.02, 0xb9b8b4, '')
    flat(T, P, y1, 0x92918f); y0 = y1
r = T.front(SK[0], SK[1], 50, 30, 0, proud=0.0); [sign(r, 29.0 + 2.6 * i, 36.5, c, 2.3, 0xe4e6e6, 0.12, o=-5.0, part='paint') for i, c in enumerate('SOKOS')]; [r.box('paint', 27 + 3 * i - 0.05, 27 + 3 * i + 0.05, -5.3, -5.2, 36.2, 38.6, 0x9a9a98, 'b') for i in range(6)]
for s in (6.0, 40.0, 58.0):                                                     # (flags on the roof's edge)
    p = r.P(s, -0.8, 32.6); T.bar('paint', p, (p[0], p[1], 40.6), 0.12, 0.12, 0xe8e6e0); [T.face('sheet', [(p[0] - 0.42 * j, p[1] + 0.2 * math.sin(1.6 * j), 40.3 - 0.06 * j), (p[0] - 0.42 * (j + 1), p[1] + 0.2 * math.sin(1.6 * (j + 1)), 40.24 - 0.06 * j), (p[0] - 0.42 * (j + 1), p[1] + 0.2 * math.sin(1.6 * (j + 1)), 38.5 - 0.06 * j), (p[0] - 0.42 * j, p[1] + 0.2 * math.sin(1.6 * j), 38.56 - 0.06 * j)], 0xe9ebee, (0, 1, 0)) for j in range(6)]

# ---- the post office: a tall slab of yellow brick with a slit of dark glass at its end, the long low wing to the north, a foot of grey granite
YB = 0xcaa770; FOOT = 0x8f8987; BR = 0x4a3d33


def brick(a, b, top, rows, seed, foot=7.6, foots=None, ends=(1.5, 1.5), lit=0.12):
    """A brick front: rows (y0, y1, pitch, width) of windows in dark frames; foot: how high its granite goes."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); gy = ground_of(a, b, L); lo = min(gy(L * i / 8) for i in range(9)); Q = T.front(a, b, top, lo - 0.6, YB, part='brick', proud=0.0, yg=gy, seed=seed, lit=lit); q = near(F, Q); N = Q.dirs()[0]; u = L - ends[0] - ends[1]
    levels = sorted({lo - 0.6, top, *[v for r in rows for v in r[:2]], *([foot] if foot else [])})
    for y0, y1 in zip(levels, levels[1:]):
        R = next((r for r in rows if r[0] <= y0 + 1e-6 and r[1] >= y1 - 1e-6), None); part, col = ('stone', FOOT) if foot and y1 <= foot + 1e-6 else ('brick', YB)
        if not R:
            n = max(1, round(L / 8))
            for i in range(n): Q.quad(part, [(L * i / n, 0, y0), (L * (i + 1) / n, 0, y0), (L * (i + 1) / n, 0, y1), (L * i / n, 0, y1)], dim(col, 0.96 + 0.07 * noise(i, y0, seed)), N)
            continue
        n = max(1, round(u / R[2])); w = u / n; ed = ends[0]
        for i in range(n + 1):
            s0 = 0 if i == 0 else ed + w * (i - 0.5) + R[3] / 2; s1 = L if i == n else ed + w * (i + 0.5) - R[3] / 2; Q.quad(part, [(s0, 0, y0), (s1, 0, y0), (s1, 0, y1), (s0, 0, y1)], dim(col, 0.97 + 0.06 * noise(i, y0, seed)), N)
    for y0, y1, pitch, wd, *kind in rows:
        n = max(1, round(u / pitch)); w = u / n
        for i in range(n):
            s = ends[0] + w * (i + 0.5); h = noise(i, y0, seed, 2); on = h < lit; s0, s1 = s - wd / 2, s + wd / 2; D = 0.32
            Q.quad('lamp' if on else 'glass', [(s0, -D, y0), (s1, -D, y0), (s1, -D, y1), (s0, -D, y1)], dim(0xf0c88c, 0.6 + 2 * h) if on else dim(GLASS, 0.72 + 0.4 * h), N, on)
            if wd > 1.5 and y0 > 8 and h > 0.42: yb = y1 - (y1 - y0) * (0.35 + 0.5 * noise(i, y0, seed, 3)); Q.quad('paint', [(s0, -D + 0.02, yb), (s1, -D + 0.02, yb), (s1, -D + 0.02, y1), (s0, -D + 0.02, y1)], dim(0xb3b5b8, 0.85 + 0.2 * h), N)      # (a blind let down)
            for sd, out in ((s0, Q.dirs()[1]), (s1, Q.dirs()[2])): Q.quad('brick', [(sd, -D, y0), (sd, 0, y0), (sd, 0, y1), (sd, -D, y1)], dim(YB, 0.88), out)
            Q.quad('brick', [(s0, -D, y1), (s1, -D, y1), (s1, 0, y1), (s0, 0, y1)], dim(YB, 0.7), (0, 0, -1)); Q.quad('stone', [(s0, -D, y0), (s1, -D, y0), (s1, 0.05, y0 - 0.04), (s0, 0.05, y0 - 0.04)], 0x9d948c, (0, 0, 1))
            for p in (s0 + 0.05, s1 - 0.05, *([s0 + wd * j / 3 for j in (1, 2)] if wd > 1.7 else [])): q.box('paint', p - 0.05, p + 0.05, -D, -D + 0.09, y0, y1, BR, 'bt')
            for y in (y0 + 0.05, y1 - 0.05, y0 + (y1 - y0) * 0.64): q.box('paint', s0, s1, -D, -D + 0.09, y - 0.05, y + 0.05, BR, 'lr')
    return Q


PA, PB, PC, PD, PE = (W(*p) for p in ((-426.2, 9749.2), (-357.6, 9742.3), (-358.6, 9732.8), (-352.9, 9732.2), (-353.4, 9727.9)))
HI = 45.2; south = brick(PA, PB, HI, [(9.4, 15.6, 2.9, 2.3), *[(18.0 + 3.72 * e, 19.75 + 3.72 * e, 1.72, 0.92) for e in range(7)]], 81, foot=8.6, ends=(2.6, 5.2)); east = brick(PB, PC, HI, [(10.0, 11.2, 9, 0.7)], 82, foot=8.6, ends=(0.5, 5.5))
N = east.dirs()[0]; east.box('glass', 6.6, 8.6, -0.4, 0.02, 9.0, 43.4, 0x47505e, 'lrbt'); eq = near(F, east); [eq.box('paint', 6.6, 8.6, 0.02, 0.1, 9.0 + 1.23 * j - 0.04, 9.0 + 1.23 * j + 0.04, BR, 'lr') for j in range(29)]; [east.box('paint', s - 0.07, s + 0.07, 0, 0.12, 9.0, 43.4, BR, 'bt') for s in (6.6, 7.6, 8.6)]
east.box('paint', 0.8, 5.6, 0.0, 0.08, 9.6, 19.8, 0xa56a52, ''); [sign(eq, 3.2, 13.6 - 0.8 * i, t, 0.42, WHT, 0.02, o=0.08, part='paint') for i, t in enumerate(('Välitämme', 'joka ovelle.'))]; east.box('paint', 2.6, 4.2, 0.08, 0.11, 15.6, 18.4, 0x3d2c2a, '')
east.box('glass', 6.7, 8.5, -0.1, 0.03, 4.3, 7.2, 0x3a4048, 'lrbt'); east.box('paint', 6.4, 8.8, 0, 1.2, 7.3, 7.5, BR, ''); sign(eq, 7.6, 7.75, 'Supermarket', 0.36, WHT, 0.05, o=0.04, part='lamp', lit=True)
for a, b, top, s in ((PC, PD, 41.6, 83), (PD, PE, 41.6, 84), (PE, W(-360.0, 9725.0), 41.6, 85)): brick(a, b, top, [], s, foot=8.6)
flat(T, [PC, PD, PE, W(-358.4, 9728.0)], 41.5, 0x8d857c); back = brick(W(-357.8, 9731.2), W(-427.6, 9735.6), HI, [(33.0 + 3.72 * e, 34.75 + 3.72 * e, 1.72, 0.92) for e in range(3)], 86, foot=None, ends=(3, 3)); brick(W(-427.6, 9736.0), PA, HI, [], 87, foot=9.0)
SL = [PA, PB, PC, W(-357.8, 9731.2), W(-427.6, 9735.6)]; flat(T, SL, HI - 0.1, 0x8f8a86)
for a, b in zip(SL, [*SL[1:], SL[0]]): Q = T.front(a, b, 46, 44, 0, proud=0.0); Q.box('paint', -0.25, Q.L + 0.25, -0.5, 0.3, HI - 0.05, HI + 0.28, 0x4d4743, '')
p = W(-372, 9739); T.box('plaster', p[0] - 14, p[0] + 6, p[1] - 3, p[1] + 3.5, HI, 47.4, 0x9b948c); [T.bar('paint', (p[0] + 9 + dx, p[1] + dz, HI), (p[0] + 9 + dx * 0.25, p[1] + dz * 0.25, 59.5), 0.09, 0.09, 0xc4bfb8) for dx, dz in ((-0.6, -0.6), (0.6, -0.6), (0.6, 0.6), (-0.6, 0.6))]; [F.box('paint', p[0] + 9 - 0.6 + 0.045 * j, p[0] + 9 + 0.6 - 0.045 * j, p[1] - 0.6 + 0.045 * j, p[1] + 0.6 - 0.045 * j, HI + 1.4 * j, HI + 1.4 * j + 0.06, 0xc4bfb8, '') for j in range(10)]; T.bar('paint', (p[0] + 9, p[1], 59.4), (p[0] + 9, p[1], 64), 0.07, 0.07, 0xc4bfb8)
# the wing along Elielinaukio
WA, WB = W(-371.4, 9726.2), W(-379.4, 9647.6); EV = 24.2; wing = brick(WA, WB, EV, [(4.35, 7.5, 3.55, 2.3), (8.7, 11.3, 3.55, 2.15), (12.6, 14.8, 3.55, 2.05), (16.1, 17.95, 3.55, 1.95), (20.0, 21.9, 1.775, 0.85)], 91, foot=4.3, lit=0.16)
wing.box('paint', -0.3, wing.L + 0.3, -0.5, 0.45, EV - 0.2, EV + 0.15, 0x4b4643, ''); wq = near(F, wing); wing.box('stone', 0, wing.L, 0, 0.1, 3.4, 4.25, FOOT, ''); [wing.pipe(s, 4.6, EV - 0.2, 0x6d6460) for s in (20.8, 45.6, 70.4)]
for s0, s1, t in ((2, 12, 'K-Supermarket Postitalo'), (30, 40, 'Kirjakauppa'), (62, 70, 'Elielin Baari')): wing.box('paint', s0, s1, 0, 2.2, 7.75, 8.2, 0x4a403a, ''); sign(wq, (s0 + s1) / 2, 7.82, t, 0.32, WHT, 0.04, o=2.2, part='lamp', lit=True)
sign(wq, 50, 7.85, 'ÅSTRÖMIN PUOTI', 0.42, RED, 0.06, o=0.04, part='lamp', lit=True)
wn = brick(WB, W(-395.8, 9645.8), EV, [(8.7, 11.3, 3.55, 2.15), (12.6, 14.8, 3.55, 2.05), (16.1, 17.95, 3.55, 1.95)], 92, foot=5.4); brick(W(-395.8, 9645.8), W(-392.4, 9679.2), 30.6, [(12.6 + 3.7 * e, 14.6 + 3.7 * e, 3.6, 2.0) for e in range(5)], 93, foot=None)
flat(T, [WA, WB, W(-395.8, 9645.8), W(-392.4, 9679.2), W(-390.5, 9724.5)], EV - 0.1, 0x8f8a86)
for d0, y0, y1 in ((4.6, EV, 27.3), (9.2, 27.3, 30.6)):
    a, b = wing.P(0.0, -d0, 0)[:2], wing.P(wing.L - 0.4, -d0, 0)[:2]; Q = T.front(a, b, y1, y0, 0x55504d, proud=0.0); panes(Q, 0.5, Q.L - 0.5, y0 + 0.7, y1 - 0.7, 0.02, 40, 95 + int(d0), 0.12); Q.quad('plaster', [(0, 0, y0), (Q.L, 0, y0), (Q.L, 0, y1), (0, 0, y1)], 0x55504d, Q.dirs()[0]); Q.box('paint', 0, Q.L, -0.2, 0.5, y1 - 0.25, y1, 0x4b4643, '')
    flat(T, [a, b, W(-395.4, 9646.4), W(-392.6, 9679.0), W(-390.8, 9724.0)], y1, 0x8a8581)
sg_ = T.front(WA, WB, 40, 20, 0, proud=0.0); sign(sg_, 33.0, EV + 0.35, 'POSTITALO', 2.0, 0xe9ebec, 0.16, o=-0.5, part='paint', space=1.08); [sg_.box('paint', 24.5 + 2.1 * i - 0.05, 24.5 + 2.1 * i + 0.05, -0.75, -0.65, EV, EV + 2.4, 0x6e6864, 'b') for i in range(9)]; [T.lathe('metal', *sg_.P(6.0 + 2.4 * i, -2.2, 0)[:2], [(0.3, EV), (0.3, EV + 1.9), (0.42, EV + 1.95), (0.42, EV + 2.3)], 0xc7c9c9, 9) for i in range(4)]
# its west wing, the cross wing, the low hall in the court
ww = brick(W(-439.6, 9650.1), W(-430.9, 9736.3), 31.3, [(8.6, 11.2, 3.55, 2.1), *[(12.9 + 3.7 * e, 14.9 + 3.7 * e, 3.55, 1.95) for e in range(4)]], 96, foot=8.2); brick(W(-409.6, 9647.1), W(-439.6, 9650.1), 31.3, [(12.9 + 3.7 * e, 14.9 + 3.7 * e, 3.55, 1.95) for e in range(4)], 97, foot=8.2)
for a, b, top, y0 in ((W(-419.0, 9736.0), W(-425.0, 9650.0), 31.3, 9.0), (W(-392.4, 9679.2), W(-419.1, 9681.9), 31.3, 9.0), (W(-420.6, 9697.4), W(-391.6, 9694.4), 31.3, 12.0)): brick(a, b, top, [(12.9 + 3.7 * e, 14.9 + 3.7 * e, 3.55, 1.95) for e in range(4)], 98, foot=None)
flat(T, [W(-439.6, 9650.1), W(-430.9, 9736.3), W(-419.0, 9736.0), W(-425.0, 9650.0)], 31.2, 0x8f8a86); flat(T, [W(-392.4, 9679.2), W(-419.1, 9681.9), W(-420.6, 9697.4), W(-391.6, 9694.4)], 31.2, 0x8f8a86); flat(T, [W(-391.0, 9694.0), W(-420.5, 9697.0), W(-419.0, 9735.0), W(-389.0, 9726.0)], 14.6, 0x9a958f)

# ---- the restaurant: plaster of a pale pink, two gables with round heads, a slate roof with the name on it, red awnings
PK = 0xe6cfc2; ROOF = 0x6d7278; VA = [W(*p) for p in ((-320.4, 9723.8), (-299.2, 9723.4), (-299.6, 9710.2), (-304.4, 9704.9), (-325.6, 9703.8), (-331.4, 9707.8))]; EAV, RID = 12.2, 15.3; WR = 0xa83a48


def inn(a, b, seed, cols, gables=(), arch=None, top=EAV):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); gy = ground_of(a, b, L); lo = min(gy(L * i / 4) for i in range(5)); Q = T.front(a, b, top, lo - 0.5, PK, proud=0.0, yg=gy, seed=seed, lit=0.55)
    for s, w in cols:
        for y0, y1 in ((5.15, 6.9), (8.7, 10.4)): Q.win(s, w, y0, y1, panes=(3, 2), trans=0.7, frame=0x7a4a42, depth=0.2, sill=dim(PK, 1.05), curtain=False); awning(Q, s - w / 2 - 0.12, s + w / 2 + 0.12, y1 + 0.12, y1 - 0.62, 0.75, WR)
    if arch: Q.door(arch, 1.7, lo + 0.1, 7.6, head='round', rise=0.85, col=0x9c8a72, light=0.32, depth=0.3, case=0.18, cc=dim(PK, 1.06))
    for m, w in gables:                                                        # (a gable: its wall stands a little out, a round head over the eaves in a grey rim)
        A = curve(m, w / 2, EAV - 0.1, EAV + 1.7, EAV + 4.0, 12); B = curve(m, w / 2 + 0.28, EAV - 0.1, EAV + 1.7, EAV + 4.35, 12); C = [(p[0], EAV - 0.1) for p in A]; ring(Q, 'plaster', A, C, 0.22, PK); ring(Q, 'paint', B, A, 0.3, ROOF); reveal(Q, 'paint', B, -3.4, 0.3, ROOF, False)
        [Q.box('plaster', *z, 0, 0.22, lo - 0.5, EAV - 0.1, PK, 'bt') for z in ((m - w / 2, m - w / 2 + 0.45), (m + w / 2 - 0.45, m + w / 2))]
        for d in (-0.62, 0, 0.62): Q.box('glass', m + d - 0.2, m + d + 0.2, 0.18, 0.25, EAV + 0.6, EAV + 1.7, 0x3f4652, 'bt')
    Q.plinth(0.55, 0xa79a90, 0.06); Q.done(); Q.mould(0, L, EAV - 0.35, [(0.0, 0), (0.12, 0.08), (0.35, 0.3), (0.42, 0.35), (0.42, 0.5), (0.0, 0.55)], dim(PK, 0.98), 'plaster') if not gables else None
    return Q


v0 = inn(VA[0], VA[1], 41, [(7.0 + 2.45 * i, 1.65) for i in range(4)], gables=((2.3, 4.2), (18.9, 4.2)), arch=18.9); vq = near(F, v0)
v0.box('paint', 1.4, 3.2, 0.0, 0.26, 4.2, 6.9, 0x5a3d38, 'b'); v0.box('glass', 1.6, 3.0, 0.26, 0.28, 5.0, 6.7, 0x4b4a50, ''); v0.box('paint', 0.9, 3.7, 0.2, 1.5, 7.1, 7.25, ROOF, ''); v0.box('glass', 1.7, 2.9, 0.2, 0.27, 9.0, 10.7, 0x4d5664, 'b'); v0.box('paint', 17.5, 20.3, 0.22, 0.3, 8.0, 12.0, 0x4a2a2e, ''); vq.box('paint', 18.0, 19.8, 0.3, 0.32, 9.9, 11.6, 0x9a4a3f, ''); [sign(vq, 18.9, 9.4 - 0.36 * i, t, 0.2, 0xf0dcb8, 0.02, o=0.3, part='paint') for i, t in enumerate(('LIVE-MUSIIKKIA', 'JOKA VIIKKO'))]
sign(vq, 10.7, 11.05, '·VLTAVA·', 0.5, 0xb98a56, 0.05, o=0.02, part='paint'); [sign(vq, 0.55, 10.6 - 0.62 * i, c, 0.46, 0xe0b066, 0.05, o=0.24, part='lamp', lit=True) for i, c in enumerate('RAVINTOLA')]; sign(T.front(VA[0], VA[1], 20, 10, 0, proud=0.0), 10.6, 13.0, 'RAVINTOLA', 1.15, 0xfff4e0, 0.12, o=-0.75, part='lamp', lit=True, space=1.1)
for s in (8.2, 10.65, 13.1): F.lathe('lamp', *v0.P(s, 0.2, 0)[:2], [(0.05, 7.7), (0.11, 7.8), (0.05, 8.05)], 0xffe6b8, 6)
v1 = inn(VA[1], VA[2], 42, [(2.6 + 2.7 * i, 1.4) for i in range(4)]); inn(VA[2], VA[3], 43, [(3.4, 1.3)]); v3 = inn(VA[3], VA[4], 44, [(2.4 + 2.75 * i, 1.4) for i in range(7)]); inn(VA[4], VA[5], 45, [(3.4, 1.3)]); v5 = inn(VA[5], VA[0], 46, [(2.4 + 2.7 * i, 1.45) for i in range(6)])
sign(T.front(VA[5], VA[0], 20, 10, 0, proud=0.0), 9.5, 13.0, 'RESTAURANT', 1.0, 0xfff4e0, 0.12, o=-0.8, part='lamp', lit=True)
VR = inset(VA, [3.6, 2.6, 2.0, 3.6, 2.0, 3.6])
for i in range(6): (a, b), (c, d) = (VA[i], VA[(i + 1) % 6]), (VR[i], VR[(i + 1) % 6]); l = math.hypot(b[0] - a[0], b[1] - a[1]); o = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); T.face('plaster', [(*a, EAV), (*b, EAV), (*d, RID), (*c, RID)], ROOF, (o[0] * 3, o[1] * 3, 3)); T.bar('paint', (*c, RID), (*d, RID), 0.25, 0.2, dim(ROOF, 1.1)); [F.bar('paint', tuple(a[j] + (b[j] - a[j]) * e / round(l / 0.9) for j in (0, 1)) + (EAV + 0.03,), tuple(c[j] + (d[j] - c[j]) * e / round(l / 0.9) for j in (0, 1)) + (RID + 0.03,), 0.05, 0.05, dim(ROOF, 0.85)) for e in range(1, round(l / 0.9))]
flat(T, VR, RID, dim(ROOF, 0.95)); T.box('plaster', *(W(-313, 0)[0] + d for d in (-0.8, 0.8)), *(W(0, 9714)[1] + d for d in (-0.6, 0.6)), RID, RID + 1.5, 0xb59a8c)
te = W(-324.5, 9721.8)                                                           # (its terrace: a pergola with a red cloth, plants in boxes)
tt = T.turn((VA[5][0] + (VA[0][0] - VA[5][0]) * 0.62, VA[5][1] + (VA[0][1] - VA[5][1]) * 0.62), math.degrees(math.atan2(VA[0][1] - VA[5][1], VA[0][0] - VA[5][0]))); gt = G(-327.5, 9719.5)
[tt.bar('paint', (u, 3.4, gt), (u, 3.4, 7.0), 0.1, 0.1, 0x4a3b36) for u in (-6, -3, 0, 3, 6)]; tt.bar('paint', (-6, 3.4, 7.0), (6, 3.4, 7.0), 0.12, 0.12, 0x4a3b36); tt.face('plaster', [(-6.2, 0.05, 7.6), (6.2, 0.05, 7.6), (6.2, 3.6, 7.0), (-6.2, 3.6, 7.0)], WR, (0, 0.6, 3.5)); tt.face('plaster', [(-6.2, 0.05, 7.55), (6.2, 0.05, 7.55), (6.2, 3.6, 6.95), (-6.2, 3.6, 6.95)], dim(WR, 0.7), (0, -0.6, -3.5))
for i in range(5): tt.box('wood', -5.8 + 2.4 * i, -3.9 + 2.4 * i, 3.3, 3.75, gt - 0.2, gt + 0.62, 0x6b5144, 'b'); S.post(*[round(v, 2) for v in X(tt.P(-4.85 + 2.4 * i, 3.5))], 0.8, gt + 0.7)
# the roof over the bus stops north of it
cb = [W(*p) for p in ((-322.2, 9632.5), (-314.0, 9632.5), (-314.0, 9703.0), (-322.2, 9703.0))]; y = 7.7; GR = 0x8fb3a4
for i in range(9): z = cb[0][1] + 70.5 * i / 9; z1 = cb[0][1] + 70.5 * (i + 1) / 9; T.box('paint', cb[0][0], cb[1][0], z + 0.05, z1 - 0.05, y - 0.12, y, 0xdfe6e2, ''); T.box('paint', cb[0][0] - 0.12, cb[0][0], z, z1, y - 0.35, y + 0.08, GR, ''); T.box('paint', cb[1][0], cb[1][0] + 0.12, z, z1, y - 0.35, y + 0.08, GR, '')
for i in range(10): z = cb[0][1] + 1.0 + 68.5 * i / 9; [T.box('paint', x - 0.09, x + 0.09, z - 0.09, z + 0.09, 3.6, y - 0.12, 0x5f7d73, 'bt') for x in (cb[0][0] + 1.6, cb[1][0] - 1.6)]; T.box('paint', cb[0][0] + 0.2, cb[1][0] - 0.2, z - 0.07, z + 0.07, y - 0.32, y - 0.12, 0x5f7d73, 't'); [S.post(x + O[0], z + O[1], 0.15, y) for x in (cb[0][0] + 1.6, cb[1][0] - 1.6)]; F.box('lamp', (cb[0][0] + cb[1][0]) / 2 - 0.8, (cb[0][0] + cb[1][0]) / 2 + 0.8, z - 0.1, z + 0.1, y - 0.42, y - 0.33, 0xfff1d6, 't', True) if i % 2 else None

# ---- the way down to the metro: dark bronze and glass, a deep brown eave
c = [W(*p) for p in ((-287.6, 9807.9), (-278.4, 9807.9), (-278.4, 9796.7), (-287.6, 9796.7))]; BZ = 0x5a463a; g0 = 3.9
for i in range(4):
    a, b = c[i], c[(i + 1) % 4]; Q = T.front(a, b, 7.2, g0 - 0.3, BZ, proud=0.0, seed=70 + i, lit=0.8); q = near(F, Q); n = round(Q.L / 1.55); w = Q.L / n; Q.box('stone', 0, Q.L, -0.3, 0.05, g0 - 0.3, 4.5, 0x6e625a, 'b'); panes(Q, 0.05, Q.L - 0.05, 4.5, 7.1, -0.05, n, 170 + i, 0.8, 0x5f6c78)
    [Q.box('paint', w * j - 0.06, w * j + 0.06, -0.1, 0.08, 4.4, 7.2, BZ, 'bt') for j in range(n + 1)]; q.box('paint', 0, Q.L, -0.05, 0.05, 6.35, 6.45, BZ, ''); Q.box('plaster', -1.0, Q.L + 1.0, -0.2, 1.0, 7.1, 8.05, BZ, ''); Q.box('paint', -1.05, Q.L + 1.05, 0.95, 1.06, 7.15, 7.25, 0xa58a5c, '')
    sign(q, Q.L * 0.6, 7.42, 'RAUTATIENTORI · JÄRNVÄGSTORGET', 0.24, 0xf2ead8, 0.02, o=1.0, part='paint') if i != 1 else None
    if i in (0, 1, 3): s = Q.L * 0.14; Q.box('lamp', s - 0.45, s + 0.45, 1.0, 1.08, 7.15, 8.0, 0xe25a2f, '', True); sign(q, s, 7.32, 'M', 0.5, WHT, 0.02, o=1.08, part='lamp', lit=True)
flat(T, [(c[0][0] - 1, c[0][1] + 1), (c[1][0] + 1, c[1][1] + 1), (c[2][0] + 1, c[2][1] - 1), (c[3][0] - 1, c[3][1] - 1)], 8.05, 0x6e6058); T.box('plaster', c[0][0] + 1.6, c[1][0] - 1.6, c[2][1] + 1.6, c[0][1] - 1.6, 8.05, 8.6, 0x7a6a60)
# the lift's small house by the station's west wing
# the little house of glass before the station's west wing, the way down to the metro: bronze posts, a copper lid
c = W(-250.9, 9784.6); a0, a1, b0, b1 = c[0] - 2.0, c[0] + 2.0, c[1] - 1.15, c[1] + 1.15
T.box('stone', a0, a1, b0, b1, 3.5, 4.25, 0x8d8078, 'b'); T.box('glass', a0 + 0.05, a1 - 0.05, b0 + 0.05, b1 - 0.05, 4.25, 6.9, 0x7d8a8c, 'bt'); T.box('paint', a0 - 0.12, a1 + 0.12, b0 - 0.12, b1 + 0.12, 6.9, 7.2, 0x57483d, ''); T.box('paint', a0 - 0.3, a1 + 0.3, b0 - 0.3, b1 + 0.3, 7.2, 7.42, 0x7fb8a4, '')
for i in range(5):
    x = a0 + (a1 - a0) * i / 4
    for z in (b0, b1): T.box('paint', x - 0.06, x + 0.06, z - 0.06, z + 0.06, 4.2, 6.9, 0x57483d, 'bt')
for z in (b0 + 1.15,):
    for x in (a0, a1): T.box('paint', x - 0.06, x + 0.06, z - 0.06, z + 0.06, 4.2, 6.9, 0x57483d, 'bt')
F.box('lamp', a0 + 0.3, a1 - 0.3, c[1] - 0.12, c[1] + 0.12, 6.72, 6.82, 0xffe9c4, '', True)
S.bare(-430, 9770, -338, 9865); S.bare(-442, 9640, -350, 9756); S.bare(-334, 9700, -296, 9727); S.bare(-292, 9793, -274, 9812); S.bare(-254, 9781, -247, 9788)
k.shade(2.2, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
