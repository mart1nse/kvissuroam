"""Linnanmäki's gate and what stands round its first square: the glass and sailcloth roof over the way in with the ring of letters on its mast, the painted house fronts
on both sides of it, the theatre with its turquoise and magenta curved walls and its stage house, the terraces, the fountain with the seated figures, the cup carousel,
the round burger house and the old carousel. Sizes from the city's 3D houses and the air photos, looks from open photographs (Mapillary, Wikimedia Commons) and the
park's own, which are only looked at; no other firm's name on anything.
    <Blender python> tools/hel/blender/linnagate.py          (its panes get their rooms from src/world/landrooms.js)"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from linna import (BLACK, BLUE, BULB, CREAM, GOLD, GREEN, GREY, IRON, ORANGE, PINK, PLAN, RAINBOW, RED, SCRIPT, SERIF, TAU, TEAL, VIOLET, WARM, WHITE, WOOD, YELLOW, G, Turn, along,  # noqa: E402
                   around, blob, bulbring, bulbs, carpet, ceiling, dim, disc, done, front, gy, hoop, horse, lamppost, outline, posy, slab, stall, swag, tent, walls, word, zone)

Z = zone('linnagate', (-265.0, 7755.0)); S, O = Z.S, Z.o; T = Z.at(*O); F = T.small(); R = random.Random(7)
for base, x, q in ((2936, -295.7, 7765.0), (3390, -267.8, 7786.9), (3011, -256.3, 7714.7), (3443, -228.9, 7736.4), (3637, -231.0, 7779.6), (3629, -234.5, 7764.9)): S.house(base, x, q, hide=True)
L = lambda x, q: (x - O[0], q - O[1])
NAVY, SKY, MAG, TURQ, PALE, BROWN, SLATE, GLASS = 0x2c4468, 0x3a8fc4, 0xb8386f, 0x2f8fae, 0xe6e2d4, 0x5a4034, 0x4a4d55, 0x57647a


def tops(w, eave, ridge, kind='gable'):
    """A false front's top line: a gable, a round one, steps."""
    if kind == 'gable': return [(0, eave), (w / 2, ridge), (w, eave)]
    if kind == 'round': return [(w * i / 10, eave + (ridge - eave) * math.sin(math.pi * i / 10) ** 0.7) for i in range(11)]
    if kind == 'steps': return [(0, eave), (w * 0.2, eave), (w * 0.2 + 0.01, (eave + ridge) / 2), (w * 0.35, (eave + ridge) / 2), (w * 0.35 + 0.01, ridge), (w * 0.65 - 0.01, ridge), (w * 0.65, (eave + ridge) / 2), (w * 0.8 - 0.01, (eave + ridge) / 2), (w * 0.8, eave), (w, eave)]
    return eave


def row(a, b, houses, y=None, out=0.3):
    """Painted house fronts side by side along a line (a on the left from the street): (width, eave, ridge, kind of top, colour, trim, part, what is on it)."""
    s = 0.0
    for i, (w, eave, ridge, kind, col, trim, part, what) in enumerate(houses):
        W = front(Z, along(a, b, s), along(a, b, s + w), tops(w, eave, ridge, kind), col, part, out + 0.12 * (i % 2), seed=i + 5); g = min(W.yg(0), W.yg(w), W.yg(w / 2))
        for e in (0.09, w - 0.09): W.box('paint', e - 0.09, e + 0.09, 0, 0.05, g, eave - 0.02, trim, 'bt')
        what(W, w, g, eave); done(W, ends='lr', cap=False)
        if kind in ('gable', 'round', 'steps'): W.copings(trim, 0.16, 0.22, -0.3, 'paint')
        else: W.cornice(-0.05, w + 0.05, eave - 0.3, trim, 0.34, 0.28, 'paint')
        s += w


# ---------------------------------------------------------------- the way in: its roof
A = Z.at(-224.5, 7706.8, -135.0); AF = A.small(); STEEL = 0x8fa3b6; U0, U1 = -7.0, 6.6


def gateroof():
    """Lattice arches with glass between them over 36 m of the way in, its front rim curved up; three cloths drawn to points, each round a mast with its stays."""
    n = 10; m = 8; e = lambda i, j: (U0 + (U1 - U0) * j / m, 1.4 - 37.2 * i / n)
    H = lambda i, j: 41.75 + 1.7 * math.sin(math.pi * j / m) + (1.5 if i == 0 else 0.35 if i == 1 else 0.0)
    for i in range(n + 1):
        P = [(*e(i, j), H(i, j)) for j in range(m + 1)]; Q = [(p[0], p[1], p[2] - 0.75) for p in P]
        A.tube('paint', P, 0.085, STEEL, 5); A.tube('paint', Q, 0.07, STEEL, 4)
        for j in range(m): AF.tube('paint', [P[j], Q[j + 1]] if j % 2 else [Q[j], P[j + 1]], 0.035, STEEL, 3)
        for j in (0, m): A.tube('paint', [(*e(i, j), 40.2), P[j]], 0.09, STEEL, 5)
    for i in range(n):
        for j in range(m):
            if j in (0, 1, m - 2, m - 1) or i in (0, 3, 6, 9): A.face('glass', [(*e(i, j), H(i, j) + 0.1), (*e(i, j + 1), H(i, j + 1) + 0.1), (*e(i + 1, j + 1), H(i + 1, j + 1) + 0.1), (*e(i + 1, j), H(i + 1, j) + 0.1)], 0x8fa8bd, (0, 0, 1))
        for j in (0, 2, 4, 6, 8): AF.tube('paint', [(*e(i, j), H(i, j)), (*e(i + 1, j), H(i + 1, j))], 0.045, STEEL, 3)
    for b, v in enumerate((-5.0, -17.4, -29.6)):                                                      # (the cloths)
        N, K = 16, 4; net = []
        for i in range(N):
            a = TAU * i / N + math.pi / 4; c = abs(math.cos(2 * (a - math.pi / 4))); r = 0.62 + 0.38 * c ** 1.6
            net.append([((U0 + U1) / 2 + 7.4 * r * math.cos(a) * f * 0.92 * 1.2, v + 7.4 * r * math.sin(a) * f, 43.1 - 0.55 * f ** 2 + 2.6 * (1 - f) ** 2.4 + 0.5 * (1 - c) * f) for f in (0.03, 0.25, 0.5, 0.76, 1.0)])
        for i in range(N):
            for q in range(K): p = [net[i][q], net[(i + 1) % N][q], net[(i + 1) % N][q + 1], net[i][q + 1]]; A.face('milk', p, dim(0xf4f0e4, 1.0 - 0.05 * q - 0.05 * (i % 2)), (0, 0, 1)); A.face('lamp', p, dim(0xd8c09a, 0.78 - 0.1 * q - 0.05 * (i % 2)), (0, 0, -1), True)
        um = (U0 + U1) / 2; A.tube('paint', [(um, v, 42.4), (um, v, 50.0 - b)], 0.13, CREAM, 7)
        for su in (-1, 1):
            for sv in (-1, 1): AF.tube('paint', [(um, v, 49.4 - b), (um + su * 6.0, v + sv * 5.4, 42.4)], 0.025, STEEL, 3)


def ring_sign():
    """The mast at the foot of the way in with its ring of letters."""
    u, v = -0.3, 5.0; y = gy(A, u, v); t = A
    t.lathe('concrete', u, v, [(1.15, y - 0.3), (1.05, y + 0.25), (0.75, y + 0.7), (0.62, y + 1.6)], 0xe6dfcd, 14, False); t.lathe('paint', u, v, [(0.6, y + 1.5), (0.52, 40.6), (0.4, 41.0), (0.32, 46.4), (0.05, 46.8)], CREAM, 14, False)
    r, y0, y1 = 3.1, y + 5.0, y + 6.35
    for q, (a, b, side) in enumerate(((y0, y1, False), (y0, y1, True))): hoop(t, 'paint', u, v, r - 0.12 * side, a, r - 0.12 * side, b, 28, (0xdfeee4, 0xf2f0ea), 0.0, inside=side)
    for h in (y0, y1): t.tube('paint', [(u + r * math.cos(TAU * i / 28), v + r * math.sin(TAU * i / 28), h) for i in range(29)], 0.09, CREAM, 5); bulbring(AF, u, v, r + 0.1, h, 56, BULB, 0.06)
    cols = (RED, 0x3f9a4c, 0xe9b52a, 0x2f6fb8)
    for mid in (90.0, -30.0, 210.0): around(t, 'LINNANMÄKI', u, v, r + 0.05, y0 + 0.28, 0.84, cols, mid, 10.6, True)
    for i in range(6): a = TAU * (i + 0.5) / 6; t.tube('paint', [(u + 0.5 * math.cos(a), v + 0.5 * math.sin(a), y0 - 1.5), (u + r * 0.97 * math.cos(a), v + r * 0.97 * math.sin(a), y0 + 0.05)], 0.07, CREAM, 5)
    for h in (0.55, 1.0): AF.tube('paint', [(u + 1.75 * math.cos(TAU * i / 16), v + 1.75 * math.sin(TAU * i / 16), y + h) for i in range(17)], 0.045, PINK, 5)
    for i in range(8): AF.tube('paint', [(u + 1.75 * math.cos(TAU * i / 8), v + 1.75 * math.sin(TAU * i / 8), y), (u + 1.75 * math.cos(TAU * i / 8), v + 1.75 * math.sin(TAU * i / 8), y + 1.0)], 0.05, NAVY, 5)
    p = A.P(u, v); S.post(p[0] + O[0], p[1] + O[1], 1.1, y + 4)


gateroof(); ring_sign()
IN = [(-229.6, 7701.6), (-219.2, 7712.0), (-225.6, 7719.0), (-239.4, 7731.0), (-242.4, 7740.6), (-262.0, 7744.4), (-257.0, 7734.0), (-236.4, 7712.0)]
carpet(Z, [(-226.0, 7698.2), (-216.0, 7708.2), (-227.4, 7719.6), (-237.4, 7709.6)], (0x8f6a58, 0xb9b6ae), 1.15, -135.0, 0.035, 'pavers')      # (the wide steps: brown and grey strips)
for u in (-5.6, 5.7):                                                                                                                   # (pink double rails on blue posts)
    for h in (0.6, 1.0): AF.tube('paint', [(u, 5.5 - 2.4 * i, gy(A, u, 5.5 - 2.4 * i) + h) for i in range(6)], 0.045, PINK, 5)
    for i in range(6): AF.tube('paint', [(u, 5.5 - 2.4 * i, gy(A, u, 5.5 - 2.4 * i) - 0.1), (u, 5.5 - 2.4 * i, gy(A, u, 5.5 - 2.4 * i) + 1.0)], 0.05, NAVY, 5)
y = gy(A, 0, -13.2)                                                                                                                     # (the wrought-iron arch)
for u in (-6.2, 6.0): A.bar('metal', (u, -13.2, y - 0.4), (u, -13.2, y + 4.6), 0.2, 0.2, BLACK, 'a'); blob(A, 'paint', (u, -13.2, y + 4.85), (0.24, 0.24, 0.24), GOLD, 8, 5)
for r, h in ((0.0, 4.2), (0.75, 5.0)): AF.tube('metal', [(-6.1 + 12.0 * i / 16, -13.2, y + h + 0.9 * math.sin(math.pi * i / 16)) for i in range(17)], 0.05, BLACK, 5)
for i in range(1, 24): q = -6.1 + 12.0 * i / 24; b = 0.9 * math.sin(math.pi * i / 24); AF.tube('metal', [(q, -13.2, y + 4.2 + b), (q, -13.2, y + 5.0 + b)], 0.022, BLACK, 3)
word(A, 'LINNANMÄKI', 0.0, -13.12, y + 5.25, 0.55, GOLD, True, 0.0, SERIF, True)
for u, w in ((-10.5, 5.0),):                                                                                                            # (the rockery in its red granite)
    g = gy(A, u, 3.0); A.box('stone', u - w / 2, u + w / 2, -0.4, 5.4, g - 1.0, g + 0.65, 0x7a4a42, 'b')
    for i in range(14): blob(AF, 'stone' if i % 3 else 'paint', (u + R.uniform(-w / 2 + 0.5, w / 2 - 0.5), R.uniform(0.2, 4.8), g + 0.7), (R.uniform(0.3, 0.7), R.uniform(0.3, 0.6), R.uniform(0.25, 0.6)), R.choice((0x8d8a86, 0x77756f)) if i % 3 else R.choice((0x4f7d43, 0x6a944c, 0xc05a7c)), 7, 4)
    p = A.P(u, 2.5); S.solid(p[0] + O[0], p[1] + O[1], -135.0, w / 2, 2.9, g + 0.65)


# ---------------------------------------------------------------- the fronts along the way in
def win(W, s, w, y0, y1, col=WHITE, panes=(2, 2), **o): W.win(s, w, y0, y1, panes, frame=col, case=o.pop('case', 0.1), cc=o.pop('cc', col), curtain=False, lit=False, depth=0.12, **o)
def shopwin(W, s, w, y0, y1, col=NAVY, nx=2, riser=0.5): W.shop(s, w, y0, y1, nx, col, 0.16, riser, None, 0.8, False)


def turquoise(W, w, g, e):
    win(W, w / 2, 1.5, g + 4.0, g + 6.3, 0xeaa83a, (3, 4)); win(W, w / 2, w - 1.3, g + 1.0, g + 2.6, 0xeaa83a, (6, 2)); W.band(0.1, w - 0.1, g + 3.2, 0.18, 0.1, 0x1f4a63, 'paint')
    for s in (0.5, w - 0.5): W.lantern(s, g + 2.9, NAVY)


def porch(W, w, g, e):
    win(W, w / 2, 1.7, g + 4.4, g + 6.4, WHITE, (2, 2), head='round', rise=0.5); W.door(w / 2, 1.5, g, g + 2.4, col=0x8a3434, leaves=2, light=0.25, kind='panel', case=0.12, cc=WHITE); W.zone(g - 0.4, g + 0.9, 0x9a4a40, 'boards')
    W.box('paint', 0.2, w - 0.2, 0, 1.1, g + 3.3, g + 3.5, WHITE, '')
    for i in range(round((w - 0.4) / 0.22)): s = 0.3 + i * 0.22; W.box('paint', s, s + 0.06, 1.0, 1.06, g + 3.5, g + 4.2, WHITE, 'bt')
    W.box('paint', 0.2, w - 0.2, 0.96, 1.1, g + 4.2, g + 4.28, WHITE, '')
    for s in (0.3, w - 0.3): W.box('paint', s - 0.07, s + 0.07, 0.94, 1.08, g - 0.2, g + 3.3, WHITE, 'bt')


def pinkhouse(W, w, g, e):
    for s in (0.35, w - 0.35, w / 2): W.pilaster(s - 0.16, s + 0.16, g + 4.0, e - 0.35, SKY, 0.09, 'paint')
    W.zone(g - 0.4, g + 3.2, 0x7a3f6a, 'boards'); shopwin(W, w * 0.34, w * 0.5, g, g + 2.7, WHITE, 3); W.door(w * 0.8, 1.2, g, g + 2.4, col=SKY, leaves=1, light=0.3, case=0.1, cc=WHITE)
    for s in (w * 0.27, w * 0.73): win(W, s, 1.1, g + 4.7, g + 6.2, WHITE, (2, 3), hood='tri', hc=SKY)


def greenhouse(W, w, g, e):
    for s in (w * 0.28, w * 0.72): win(W, s, 1.2, g + 4.7, g + 6.1, 0xe8d9a8, (2, 2))
    W.band(0.1, w - 0.1, g + 4.1, 0.2, 0.08, 0xd8b04a, 'paint'); shopwin(W, w * 0.36, w * 0.56, g, g + 2.7, 0xe8d9a8, 3); W.door(w * 0.82, 1.1, g, g + 2.4, col=0xd8b04a, leaves=1, light=0.4, kind='glass', case=0.08, cc=0xe8d9a8)


def lilac(W, w, g, e):
    win(W, w / 2, 1.6, g + 4.7, g + 6.3, TEAL, (3, 2)); W.box('paint', 0.3, w - 0.3, 0, 0.9, g + 4.2, g + 4.34, 0x7c5a44, ''); shopwin(W, w * 0.34, w * 0.5, g, g + 2.7, TEAL, 2); W.door(w * 0.8, 1.1, g, g + 2.4, col=TEAL, leaves=1, light=0.3, case=0.1, cc=WHITE)


def orange_blue(W, w, g, e):                                                    # (blue with an orange bay window and a yellow door)
    a, b = w * 0.52, w - 0.5; W.box('boards', a, b, 0, 0.75, g + 0.0, g + 3.1, ORANGE, 'b'); N = W.dirs()[0]
    W.quad('glass', [(a + 0.2, 0.76, g + 1.0), (b - 0.2, 0.76, g + 1.0), (b - 0.2, 0.76, g + 2.7), (a + 0.2, 0.76, g + 2.7)], GLASS, N)
    for i in range(5): s = a + 0.2 + (b - a - 0.4) * i / 4; W.box('paint', s - 0.04, s + 0.04, 0.75, 0.81, g + 1.0, g + 2.7, WHITE, 'bt')
    W.door(w * 0.25, 1.4, g, g + 2.4, col=YELLOW, leaves=2, light=0.2, kind='panel', case=0.12, cc=WHITE)
    for s in (w * 0.25, w * 0.72): win(W, s, 1.3, g + 4.1, g + 5.8, WHITE, (2, 3))


def limehouse(W, w, g, e):
    for s in (w * 0.22, w * 0.5, w * 0.78): win(W, s, 1.0, g + 4.1, g + 5.7, 0x3d4a3a, (2, 2))
    shopwin(W, w * 0.36, w * 0.52, g, g + 2.7, 0x3d4a3a, 3); W.door(w * 0.8, 1.3, g, g + 2.4, col=0x3d5a40, leaves=2, light=0.3, kind='glass', case=0.1, cc=WHITE); W.awning(0.3, w - 0.3, g + 3.2, YELLOW, 1.0, 0.4, WHITE)


def brownhouse(W, w, g, e):
    for s in (w * 0.3, w * 0.7): win(W, s, 1.2, g + 4.2, g + 5.7, 0xc9a86a, (2, 3))
    shopwin(W, w / 2, w - 1.2, g, g + 2.8, 0xc9a86a, 4); W.band(0.1, w - 0.1, g + 3.2, 0.5, 0.1, 0x3a2a24, 'paint'); W.sign(w / 2, g + 3.3, 'LIPUT', 0.32, 0xffd98a, 0.02, 'lamp', 0.1, True)


B0, B1 = (-230.5, 7703.0), (-266.0, 7739.0); at = lambda e: along(B0, B1, e)                          # (the long wing's wall, from the street in)
row(at(17.6), at(0.25), [(3.6, 41.5, 43.2, 'steps', 0x7c6aa8, TEAL, 'boards', lilac), (3.7, 41.4, 42.9, 'gable', 0x3e5a48, 0xd8b04a, 'boards', greenhouse), (4.0, 41.6, 42.6, 'round', 0xd88a9c, WHITE, 'plaster', pinkhouse), (2.9, 40.6, 42.4, 'gable', 0xb8bdc2, WHITE, 'boards', porch), (3.15, 40.6, 42.9, 'gable', 0x2a9cc4, 0x1f4a63, 'boards', turquoise)])
W = front(Z, at(50.6), at(17.6), 41.4, SKY, 'boards'); g0 = 35.2                                                        # (the arcade's long blue wall)
YA = lambda e: 34.0 + 1.25 * min(1.0, max(0.0, (e - 14) / 26))                                                        # (its floor rises with the way in)
for i in range(8):
    s = 2.0 + i * 4.05; e = 50.6 - s; g = YA(e)
    if i in (1, 4, 6): W.door(s, 2.4, g, g + 2.5, col=NAVY, leaves=2, light=0.3, kind='glass', case=0.1, cc=MAG)
    else: shopwin(W, s, 3.4, g, g + 2.7, NAVY, 3, 0.6)
    if i > 1 and i % 2: win(W, s, 1.5, g + 4.6, g + 6.0, WHITE, (2, 2))
done(W); W.cornice(0, 33, 41.05, WHITE, 0.4, 0.3, 'paint')
for s, txt, col in ((26.2, 'ELÄMYSKINO', YELLOW), (14.5, 'PELIT', 0xff8a6a)):                                            # (a strip of film and a board over the arcade)
    W.box('paint', s - 2.9, s + 2.9, 0.02, 0.3, 39.3, 40.6, BLACK if s > 20 else MAG, ''); W.sign(s, 39.65, txt, 0.55, col, 0.02, 'lamp', 0.3, True)
    for i in range(14):
        for h in (39.38, 40.4): W.box('paint', s - 2.75 + i * 0.42, s - 2.6 + i * 0.42, 0.3, 0.32, h, h + 0.12, WHITE, 'b')


def arcade():
    """The arcade before the long wing: a flat roof with a magenta edge on round blue posts, baskets of flowers between them."""
    Q = [(-237.8, 7710.6), (-235.5, 7712.9), (-245.8, 7723.4), (-256.2, 7734.0), (-262.4, 7744.5), (-266.6, 7743.0), (-266.0, 7739.0)]
    slab(T, [L(*p) for p in Q], 38.55, 39.2, SLATE, MAG, 0x8f7450, 'paint'); edge = [(-235.9, 7713.0), (-246.0, 7723.3), (-256.3, 7733.9), (-262.2, 7743.9)]; n = 0
    for a, b in zip(edge, edge[1:]):
        l = math.dist(a, b); m = max(1, round(l / 4.9))
        for i in range(m + (b == edge[-1])):
            p = along(a, b, l * i / m); u, v = L(*p); y = G(*p); T.lathe('paint', u, v, [(0.2, y - 0.3), (0.2, y + 0.3), (0.14, y + 0.4), (0.13, 38.3), (0.22, 38.55)], NAVY, 10, False); Z.post(*p, 0.2, 4.2); n += 1
            if i < m:
                q = along(a, b, l * (i + 0.5) / m); u, v = L(*q); posy(F, (u, v, 37.72), 0.4, (RED, 0xe8485c, PINK), 13); F.lathe('paint', u, v, [(0.06, 37.4), (0.24, 37.5), (0.33, 37.7)], WOOD, 8, False)
                F.tube('paint', [(u, v, 38.0), (u, v, 38.55)], 0.02, BLACK, 3)
    d = [L(*p) for p in edge]; bulbs(F, [(a[0] + (b[0] - a[0]) * i / 24, a[1] + (b[1] - a[1]) * i / 24, 38.5) for a, b in zip(d, d[1:]) for i in range(24)], BULB, 0.06)
    for i, e in enumerate((21.0, 30.0, 38.5)):                                                                           # (prize stalls against its wall)
        p, q = at(e), at(e + 1); t = Z.at(p[0] + 0.95, p[1] + 0.95, -45.0); stall(t, 3.4, 1.7, 2.75, (0xe9b52a, 0xc8483c, 0x3a9a86)[i], WHITE, (RED, YELLOW, BLUE)[i], WHITE, None, seed=i, awn=0.6)


arcade()
E0, E1 = (-226.9, 7717.0), (-239.0, 7730.6)                                                                             # (the east wing's side of the way in)
row(E0, E1, [(6.2, 40.6, 42.6, 'gable', 0x2f6fae, WHITE, 'boards', orange_blue), (6.4, 40.4, 41.9, 'steps', 0xa8b83e, 0x3d4a3a, 'boards', limehouse), (5.6, 40.8, 42.2, 'round', 0x6a4a3a, 0xc9a86a, 'boards', brownhouse)])
W = front(Z, (-235.5, 7733.8), (-242.3, 7740.8), 41.1, 0x3a6a8a, 'boards', 0.15); g = W.yg(5); shopwin(W, 2.8, 4.2, g, g + 2.8, WHITE, 3); W.door(6.6, 1.8, g, g + 2.5, col=RED, leaves=2, kind='glass', case=0.1); win(W, 5.0, 3.6, g + 4.0, g + 5.4, WHITE, (4, 1)); done(W); W.cornice(0, 9.7, 40.8, MAG, 0.35, 0.3, 'paint')
W = front(Z, (-217.4, 7725.2), (-225.1, 7718.3), 41.9, 0xe0708c, 'panels', 0.1); g = W.yg(5)                             # (towards the street: pink sheet with yellow corners)
for s in (0.2, 10.1): W.box('paint', s - 0.2, s + 0.2, 0, 0.12, g - 0.4, 41.9, YELLOW, 'b')
W.box('paint', 1.6, 8.7, 0, 0.16, g + 4.0, g + 6.3, WHITE, ''); W.sign(5.15, g + 4.7, 'Tivoli', 1.0, RED, 0.02, 'lamp', 0.17, True, SCRIPT); done(W); W.copings(YELLOW, 0.14, 0.12, -0.3, 'paint')


def teller(W, w, g, e):                                                          # (dark green with a white balcony)
    win(W, w * 0.5, 1.8, g + 3.9, g + 5.9, WHITE, (2, 2)); W.box('paint', 0.5, w - 0.5, 0, 0.9, g + 3.3, g + 3.46, WHITE, '')
    for i in range(round((w - 1.0) / 0.24)): s = 0.55 + i * 0.24; W.box('paint', s, s + 0.06, 0.82, 0.88, g + 3.46, g + 4.2, WHITE, 'bt')
    W.box('paint', 0.5, w - 0.5, 0.78, 0.92, g + 4.2, g + 4.3, WHITE, ''); shopwin(W, w * 0.36, w * 0.5, g, g + 2.7, RED, 2); W.door(w * 0.78, 1.2, g, g + 2.4, col=RED, leaves=1, light=0.3, case=0.1, cc=WHITE)


def lilac2(W, w, g, e):
    win(W, w / 2, 1.5, g + 4.0, g + 5.6, TEAL, (2, 2), hood='tri', hc=TEAL); W.awning(0.2, w - 0.2, g + 3.5, 0x7c5a44, 1.0, 0.7, None); shopwin(W, w / 2, w - 1.0, g, g + 2.7, RED, 3)


def pink2(W, w, g, e):
    win(W, w / 2, 1.0, g + 4.1, g + 5.6, WHITE, (2, 2))
    for s in (w / 2 - 0.85, w / 2 + 0.85): W.box('boards', s - 0.3, s + 0.3, 0, 0.06, g + 4.05, g + 5.65, BLUE, '')
    W.zone(g - 0.4, g + 3.0, 0xb8352f, 'boards'); shopwin(W, w * 0.34, w * 0.44, g, g + 2.6, WHITE, 2); W.door(w * 0.78, 1.2, g, g + 2.4, col=WHITE, leaves=1, light=0.4, kind='glass', case=0.08); W.awning(0.2, w - 0.2, g + 3.3, RED, 1.1, 0.45, WHITE)


def candy(W, w, g, e):                                                          # (green and white stripes between two red turrets)
    n = 12
    for i in range(0, n, 2): W.box('paint', 0.9 + (w - 1.8) * i / n, 0.9 + (w - 1.8) * (i + 1) / n, 0, 0.03, g + 3.0, e - 0.1, 0x3f9a4c, 'b')
    W.box('paint', 0.8, w - 0.8, 0, 0.18, g + 3.5, g + 4.5, WHITE, ''); W.sign(w / 2, g + 3.75, 'CARAMELLI', 0.46, RED, 0.02, 'lamp', 0.18, True); W.zone(g - 0.4, g + 2.95, 0xb8352f, 'boards'); shopwin(W, w * 0.32, w * 0.32, g, g + 2.6, WHITE, 2); shopwin(W, w * 0.72, w * 0.3, g, g + 2.6, WHITE, 2)
    for s in (0.45, w - 0.45):
        u, v, _ = W.P(s, 0.25, 0); t = Turn(Z.k, (0, 0), 0.0, Z.f); t.lathe('paint', u, v, [(0.62, g - 0.4), (0.62, e + 0.3), (0.8, e + 0.45), (0.8, e + 0.6)], RED, 12, False)
        for j in range(3): t.lathe('paint', u, v, [(0.65, g + 1.6 + j * 1.8), (0.65, g + 1.78 + j * 1.8)], WHITE, 12, False)
        hoop(t, 'lamp', u, v, 0.5, e + 0.6, 0.5, e + 1.4, 8, (0xffdc96, 0xf6b45a), 0, True); t.lathe('paint', u, v, [(0.74, e + 1.4), (0.36, e + 2.2), (0.1, e + 3.0), (0.02, e + 3.8)], 0x3f9a4c, 12, True); blob(t, 'paint', (u, v, e + 3.9), (0.12, 0.12, 0.12), GOLD, 6, 4)


def starhouse(W, w, g, e):
    N = W.dirs()[0]; disc(Turn(Z.k, (0, 0), 0.0, Z.f), 'lamp', W.P(w / 2, 0.1, g + 5.1), (N[0], N[1], 0), 1.15, 0x4f9ae8, 5, True, 0.0, 0.45); shopwin(W, w * 0.36, w * 0.46, g, g + 2.6, RED, 2); W.door(w * 0.78, 1.2, g, g + 2.4, col=BLUE, leaves=1, light=0.3, case=0.1, cc=WHITE); W.awning(0.2, w - 0.2, g + 3.3, BLUE, 1.0, 0.45, WHITE)


def roundboard(W, w, g, e):
    N = W.dirs()[0]; t = Turn(Z.k, (0, 0), 0.0, Z.f)
    for i in range(7): W.box('paint', 0.2 + i * (w - 0.4) / 7, 0.2 + (i + 0.5) * (w - 0.4) / 7, 0, 0.03, g + 3.4, e, YELLOW, 'b')
    disc(t, 'paint', W.P(w / 2, 0.08, g + 5.0), (N[0], N[1], 0), 0.9, RED, 14); disc(t, 'lamp', W.P(w / 2, 0.12, g + 5.0), (N[0], N[1], 0), 0.7, 0xffe2a0, 14, True); shopwin(W, w / 2, w - 0.7, g, g + 2.7, WHITE, 2)


row((-242.3, 7740.8), (-225.2, 7757.7), [(4.7, 41.3, 41.3, '', 0x3c5648, WHITE, 'boards', teller), (3.9, 41.2, 43.0, 'gable', 0x9a86c4, TEAL, 'boards', lilac2), (4.0, 41.5, 42.6, 'steps', 0xe08aa4, WHITE, 'boards', pink2), (4.9, 41.4, 42.6, 'round', WHITE, RED, 'boards', candy), (3.9, 41.0, 42.8, 'gable', 0xf0c23a, RED, 'boards', starhouse), (2.6, 41.4, 42.6, 'round', 0xe58ab0, RED, 'boards', roundboard)], out=0.35)

# ---------------------------------------------------------------- the two wings behind the fronts
near = lambda a, b, p, q: min(math.dist(a, p), math.dist(a, q)) < 0.8 and min(math.dist(b, p), math.dist(b, q)) < 0.8
P = outline(Z, 'eastwing'); W = walls(Z, P, 41.1, 0x8d99a8, 'panels', None, SLATE, trim=0x5a6a7c, skip=range(99))
hidden = [(E0, E1), ((-235.5, 7733.8), (-242.3, 7740.8)), ((-217.4, 7725.2), (-225.2, 7718.2)), ((-242.3, 7740.8), (-225.2, 7757.7)), ((-258.5, 7803.7), (-270.6, 7803.9))]                 # (the last: the terraces stand before it with a front of their own)
for i, (a, b) in enumerate(W):
    a, b = (a[0] + O[0], a[1] + O[1]), (b[0] + O[0], b[1] + O[1]); l = math.dist(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if l < 0.3 or any(abs((q[0] - p[0]) * (m[1] - p[1]) - (q[1] - p[1]) * (m[0] - p[0])) / math.dist(p, q) < 0.9 and min(math.dist(m, p), math.dist(m, q)) < math.dist(p, q) for p, q in hidden): continue
    w = front(Z, a, b, 41.35, (0xd9799a, 0x6f93b8)[i % 2], 'panels'); g = w.yg(l / 2)
    if l > 2.4 and i % 2: win(w, l / 2, 1.4, g + 3.6, g + 5.0, WHITE, (2, 1))
    done(w)
NW0, NW1 = (-245.0, 7688.5), (-280.5, 7724.5)                                                                          # (the long wing from the lower road: ochre frames, blue doors, blue sheet over them)
LW = [L(-245.2, 7688.4), L(-230.3, 7702.9), L(-266.2, 7739.1), L(-280.5, 7724.6)]; slab(T, LW, 41.0, 41.25, SLATE)
W = front(Z, NW0, NW1, 41.5, 0x3c6890, 'panels', foot=27.6); W.zone(27.6, 34.6, 0xd2b070, 'brick')
for i in range(8):
    s = 3.4 + i * 6.2; g = W.yg(s)
    if i == 3: W.door(s, 2.6, g, g + 2.7, col=0x2f5f96, leaves=2, kind='glass', case=0.12, cc=WHITE)
    else: W.door(s, 3.9, g, g + 3.3, col=0x2f5f96, leaves=1, kind='plank', depth=0.3)
    W.win(s, 5.0, 35.2, 36.3, (5, 1), frame=0x2a3f58, case=0.0, sill=0xd2b070, lit=False, curtain=False); W.win(s, 5.0, 38.6, 39.8, (5, 1), frame=0x2a3f58, case=0.0, sill=None, lit=False, curtain=False)
    W.box('brick', s + 2.75, s + 3.45, 0, 0.18, 27.6, 34.6, 0xc9a563, 'bt')
W.band(0, 50.6, 34.45, 0.3, 0.2, 0xe2c88c, 'concrete'); done(W); W.copings(0x2a3f58, 0.2, 0.12, -0.3, 'paint')
W = front(Z, (-230.4, 7703.0), (-245.0, 7688.5), 41.5, 0xcc5270, 'panels', foot=28.4)                                    # (its end by the street: raspberry red)
for i in range(3): win(W, 4.5 + i * 5.8, 2.4, W.yg(4.5 + i * 5.8) + 4.6, W.yg(4.5 + i * 5.8) + 6.2, WHITE, (3, 1))
W.box('paint', 0, 0.4, 0, 0.12, 28.4, 41.5, YELLOW, 'b'); done(W); W.copings(YELLOW, 0.2, 0.14, -0.3, 'paint')
W = front(Z, (-280.5, 7724.5), (-266.2, 7739.1), 41.5, 0x3c6890, 'panels', foot=38.9); done(W)

# ---------------------------------------------------------------- the theatre and what is round it
C = (-268.4, 7753.2); CU, CV = L(*C); t = Z.at(*C)
H1 = lambda a: 40.6 + 3.0 * (a + 268) / 227                                                                            # (the turquoise wall's top, rising to the right)
def arc(r, a0, a1, y0, y1, cols, n, part='paint', inside=True, th=0.0):
    """A curved wall in ribs, its top along y1(angle)."""
    y0f = y0 if callable(y0) else (lambda a: y0); y1f = y1 if callable(y1) else (lambda a: y1)
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; p, q = [(r * math.cos(math.radians(w)), r * math.sin(math.radians(w))) for w in (a, b)]; m = math.radians((a + b) / 2); s = -1 if inside else 1
        t.face(part, [(*p, y0f(a)), (*q, y0f(b)), (*q, y1f(b)), (*p, y1f(a))], cols[i % len(cols)], (s * math.cos(m), s * math.sin(m), 0))
        if th:
            k = (r + th) / r; t.face('paint', [(*p, y1f(a)), (*q, y1f(b)), (q[0] * k, q[1] * k, y1f(b)), (p[0] * k, p[1] * k, y1f(a))], WHITE, (0, 0, 1))


arc(7.05, -268, -41, 38.6, H1, (TURQ, dim(TURQ, 0.86)), 56, th=0.35); arc(7.4, -268, -41, 39.2, H1, (dim(TURQ, 0.8),), 20, inside=False)
arc(10.9, -262, -58, 39.1, 44.6, (MAG, dim(MAG, 0.86)), 60, th=0.3); arc(11.2, -262, -58, 39.1, 44.6, (dim(MAG, 0.8),), 20, inside=False)
n = 14                                                                                                                # (under them: doors and panes between white-headed posts, a magenta edge)
for i in range(n):
    a, b = -266 + 223 * i / n, -266 + 223 * (i + 1) / n; m = math.radians((a + b) / 2); g = 35.3; r = 7.0
    p, q = [(r * math.cos(math.radians(w)), r * math.sin(math.radians(w))) for w in (a, b)]; W = t.front(q if True else p, p, 38.7, g - 0.5, NAVY, part='paint', proud=0.0, yg=lambda s: g, seed=i, lit=0.0) if False else t.front(p, q, 38.7, g - 0.5, NAVY, part='paint', proud=0.0, yg=lambda s: g, seed=i, lit=0.0)
    l = math.dist(p, q)
    if i in (2, 5, 8, 11): W.door(l / 2, 1.5, g, g + 2.5, col=NAVY, leaves=2, kind='glass', case=0.06, cc=MAG)
    else: W.shop(l / 2, l - 0.3, g, g + 2.75, 2, NAVY, 0.12, 0.45, None, 0.8, False)
    W.done((), ends='', cap=False)
hoop(t, 'paint', 0, 0, 5.75, 38.0, 5.75, 38.75, 40, (MAG,), math.radians(-266), inside=True, span=math.radians(222)); hoop(t, 'concrete', 0, 0, 7.05, 38.75, 5.75, 38.75, 28, (SLATE,), math.radians(-266), span=math.radians(222))
hoop(t, 'lamp', 0, 0, 5.75, 38.02, 7.05, 38.02, 28, (0x8f7450,), math.radians(-266), True, True, math.radians(222)); bulbring(t.small(), 0, 0, 5.7, 38.1, 90, BULB, 0.05)
for i in range(8):
    a = math.radians(-258 + 206 * i / 7); u, v = 5.95 * math.cos(a), 5.95 * math.sin(a); t.lathe('paint', u, v, [(0.12, 34.9), (0.12, 38.0)], NAVY, 9, False); p = t.P(u, v)
    blob(t.small(), 'lamp', (u * 0.95, v * 0.95, 37.6), (0.17, 0.17, 0.17), 0xfff0cc, 8, 5)
for i, ch in enumerate('PEACOCK'):                                                                                    # (its red letters, read from the square)
    a = -186 + 14.2 * i; e = t.turn((6.98 * math.cos(math.radians(a)), 6.98 * math.sin(math.radians(a))), a + 90.0); word(e, ch, 0, 0, 39.35, 1.05, 0xff4a3a, True, 0.12)
e = t.turn((10.84 * math.cos(math.radians(-112)), 10.84 * math.sin(math.radians(-112))), -112 + 90.0); disc(e, 'lamp', (0, 0.06, 43.9), (0, 1, 0), 0.72, 0xfff6e0, 20, True); disc(e, 'paint', (0, 0.03, 43.9), (0, 1, 0), 0.84, WHITE, 20)
for a, l in ((0.6, 0.42), (2.1, 0.6)): e.bar('paint', (0, 0.09, 43.9), (l * math.sin(a), 0.09, 43.9 + l * math.cos(a)), 0.06, 0.04, BLACK)
slab(T, [L(*p) for p in PLAN['main'][:5]] + [(CU + 10.9 * math.cos(math.radians(a)), CV + 10.9 * math.sin(math.radians(a))) for a in range(-60, -245, -20)] + [L(-271.8, 7762.8), L(-273.7, 7764.9), L(-283.4, 7776.5), L(-305.9, 7753.7), L(-300.8, 7749.7), L(-285.8, 7734.4), L(-287.9, 7732.3), L(-282.5, 7726.7)], 39.1, 39.25, SLATE)
slab(T, [(CU + r * math.cos(math.radians(a)), CV + r * math.sin(math.radians(a))) for r, A_ in ((7.3, range(-41, -269, -19)), (10.8, range(-262, -40, 18))) for a in A_], 39.2, 39.3, dim(SLATE, 0.9))
slab(T, [L(*p) for p in [(-273.7, 7764.9)] + PLAN['main'][32:33] + PLAN['main'][35:47]], 42.9, 43.05, SLATE)

# its walls: the court by the square, the terraces' back, the south and the west, the stage house, the lower road
W = front(Z, (-264.9, 7773.2), (-273.7, 7764.9), 43.5, PALE, 'panels'); g = W.yg(6)
W.shop(5.4, 8.6, g, g + 3.3, 6, 0x2a4a7c, 0.2, 0.3, None, 0.76, False); W.door(10.9, 1.6, g, g + 2.6, col=0x2a4a7c, kind='glass'); done(W); W.box('paint', 0.0, 12.1, 0, 2.2, g + 3.55, g + 3.95, BLACK, ''); W.sign(5.4, g + 4.2, 'CARUZELLO', 0.7, 0xff5a48, 0.05, 'lamp', 0.05, True, SERIF)
for s in (0.4, 6.0, 11.7): W.box('paint', s - 0.08, s + 0.08, 1.9, 2.06, g - 0.2, g + 3.55, BLACK, 'bt')
W.copings(0x6a6d74, 0.14, 0.12, -0.3, 'paint')
W = front(Z, (-260.5, 7768.3), (-264.9, 7773.2), 43.5, PALE, 'panels'); W.shop(3.2, 4.4, g, g + 3.3, 3, 0x2a4a7c, 0.2, 0.3, None, 0.76, False); done(W); W.copings(0x6a6d74, 0.14, 0.12, -0.3, 'paint')
for a, b in (((-268.7, 7760.1), (-269.1, 7763.2)), ((-269.1, 7763.2), (-271.8, 7762.8)), ((-271.8, 7762.8), (-273.7, 7764.9))): W = front(Z, b, a, 43.0, 0xd9dcd6, 'panels'); done(W)
for a, b in (((-262.7, 7748.2), (-260.9, 7746.1)), ((-260.9, 7746.1), (-262.4, 7744.5))): 
    W = front(Z, a, b, 39.3, NAVY, 'paint'); l = math.dist(a, b); g = W.yg(l / 2); n = max(3, round(l / 0.42)); done(W, 'lr'); W.band(0, l, g + 0.55, 0.1, 0.06, MAG, 'paint'); W.box('paint', -0.06, l + 0.06, -0.3, 0.1, 39.22, 39.42, MAG, 'b')
    for i in range(n): W.box('paint', l * i / n, l * (i + 0.5) / n, 0, 0.03, g + 0.7, 39.2, TURQ, 'btw')
    if l > 2.5:                                                                                                       # (a peacock's fan in lamps on it)
        for r, c in ((1.05, 0x2f9c8c), (0.8, 0x2f6fb2), (0.52, 0xe0ae3a)): W.quad('lamp', [(l / 2 + r * math.cos(math.pi * q / 10), 0.05 + (1.1 - r) * 0.06, g + 1.35 + r * math.sin(math.pi * q / 10)) for q in range(11)], dim(c, 0.8), W.dirs()[0], True)
        for q in range(9): x = math.pi * (q + 0.5) / 9; W.box('lamp', l / 2 + 1.22 * math.cos(x) - 0.05, l / 2 + 1.22 * math.cos(x) + 0.05, 0.03, 0.07, g + 1.3 + 1.22 * math.sin(x), g + 1.4 + 1.22 * math.sin(x), BULB, 'w', True)
for i in (0, 1, 2, 3, 4, 49, 50, 51, 52, 53, 54, 55): b, a = PLAN['main'][i], PLAN['main'][(i + 1) % 56]; W = front(Z, a, b, 39.3, 0x3a6a8a if i < 5 else 0xe6dfcb, 'boards' if i < 5 else 'panels', -0.05); done(W)


def terraces():
    """Two floors of terraces round the south-east corner: brown edges, white columns, glass rails, panes with blue bars behind them."""
    out = PLAN['peacockroof']; Q = [L(*p) for p in out]; top, mid = 43.3, 39.6; t = T
    slab(t, Q, top - 0.55, top, SLATE, BROWN, 0x86705a, 'paint'); slab(t, Q, mid - 0.5, mid, 0x8a7a68, BROWN, 0x7a6650, 'paint', 'floor')
    IN = [(-260.5, 7768.3), (-252.6, 7776.1), (-252.1, 7800.7), (-255.5, 7800.8), (-258.5, 7803.7), (-270.6, 7803.9)]
    for i, (a, b) in enumerate(zip(IN, IN[1:])):
        l = math.dist(a, b); W = front(Z, b, a, 43.5 if i == 4 else 42.8, NAVY, 'paint'); n = max(1, round(l / 3.4)); g = W.yg(l / 2)
        for j in range(n):
            s = l * (j + 0.5) / n; W.shop(s, l / n - 0.35, g, 38.6, 3, 0x2a4a7c, 0.12, 0.25, None, 0.78, False); W.shop(s, l / n - 0.35, mid, 42.4, 3, 0x2a4a7c, 0.12, 0.25, None, 0.78, False)
        done(W)
    EDGE = [(-259.0, 7767.3), (-250.3, 7775.3), (-250.2, 7788.0), (-249.9, 7808.8), (-270.3, 7809.2)]; f = t.small()
    for a, b in zip(EDGE, EDGE[1:]):
        l = math.dist(a, b); n = round(l / 4.1)
        for i in range(n + 1):
            p = along(a, b, l * i / n); u, v = L(*p); y = G(*p); t.box('paint', u - 0.13, u + 0.13, v - 0.13, v + 0.13, y - 0.4, top - 0.55, WHITE, 'bt')
            if i < n:
                q = along(a, b, l * (i + 1) / n); w = L(*q)
                f.tube('paint', [(u, v, mid + 1.05), (*w, mid + 1.05)], 0.035, 0xd8dade, 4); c = (0.0, 0.0, 1.0); d = (w[1] - v, -(w[0] - u), 0)
                for s in (1, -1): f.face('glass', [(u, v, mid + 0.1), (*w, mid + 0.1), (*w, mid + 0.95), (u, v, mid + 0.95)], 0x9fb4bd, (d[0] * s, d[1] * s, 0))
                if i % 3 != 1:                                                                                       # (screens of glass between the columns below, in wood)
                    for s in (1, -1): f.face('glass', [(u, v, y + 0.35), (*w, G(*q) + 0.35), (*w, G(*q) + 1.35), (u, v, y + 1.35)], 0x9fb4bd, (d[0] * s, d[1] * s, 0))
                    f.bar('wood', (u, v, y + 1.4), (*w, G(*q) + 1.4), 0.12, 0.07, 0x9a7a58); f.bar('wood', (u, v, y + 0.25), (*w, G(*q) + 0.25), 0.1, 0.12, 0x9a7a58)
        d = [L(*a), L(*b)]; bulbs(f, [(d[0][0] + (d[1][0] - d[0][0]) * i / (n * 5), d[0][1] + (d[1][1] - d[0][1]) * i / (n * 5), top - 0.62) for i in range(n * 5)], WARM, 0.055)
    t.box('concrete', *(q for x in (-250.6,) for q in (x - O[0] - 0.8, x - O[0] + 0.8)), 7774.6 - O[1], 7776.6 - O[1], 35.4, 45.2, 0xefece2, 'b')
    for i in range(9):                                                                                               # (tables)
        p = (-251.4 + R.uniform(-0.2, 0.2), 7778.5 + i * 3.2) if i < 7 else (-262 + (i - 7) * 5, 7806.6); u, v = L(*p); y = G(*p) + 0.05
        f.lathe('paint', u, v, [(0.04, y), (0.04, y + 0.72), (0.42, y + 0.73), (0.42, y + 0.77)], 0x9a7a58, 8)
        for a in range(3): w = TAU * a / 3 + i; f.box('paint', u + 0.75 * math.cos(w) - 0.2, u + 0.75 * math.cos(w) + 0.2, v + 0.75 * math.sin(w) - 0.2, v + 0.75 * math.sin(w) + 0.2, y + 0.4, y + 0.46, 0x3f6f9a, '')
    S.wall((-250.2, 7778.0), (-249.9, 7808.8), top=39.0, both=True); S.wall((-249.9, 7808.8), (-270.3, 7809.2), top=39.0, both=True)


terraces()
M_ = PLAN['main']
for i in range(39, 46):
    b, a = M_[i], M_[i + 1]; l = math.dist(a, b)
    if -270.8 < min(a[0], b[0]) and max(a[0], b[0]) < -258 and abs((a[1] + b[1]) / 2 - 7803.8) < 0.5: print('left to the terraces', i, a, b); continue      # (the terraces' own front stands there)
    W = front(Z, a, b, 43.5, 0xc9cbc6, 'panels'); g = W.yg(l / 2)
    if l > 6:
        for j in range(int(l // 6)): s = l * (j + 0.5) / int(l // 6); W.door(s, 2.2, W.yg(s), W.yg(s) + 2.4, col=0x5a6a78, kind='plank', leaves=2) if j % 2 else win(W, s, 2.6, W.yg(s) + 1.4, W.yg(s) + 2.8, 0x5a6470, (3, 1))
    done(W); W.copings(0x6a6d74, 0.14, 0.12, -0.3, 'paint')
Q = [M_[46], M_[47], M_[48], M_[49]]; HQ = [43.6, 51.4, 51.4, 44.4]                                                    # (the stage house, its roof rising to the back)
c = [L(*p) for p in Q]; T.face('concrete', [(*p, h) for p, h in zip(c, HQ)][:3], SLATE, (0, 0, 1)); T.face('concrete', [(*c[0], HQ[0]), (*c[2], HQ[2]), (*c[3], HQ[3])], SLATE, (0, 0, 1))
for i in range(4):
    b, a = Q[i], Q[(i + 1) % 4]; l = math.dist(a, b); hb, ha = HQ[i], HQ[(i + 1) % 4]; W = front(Z, a, b, [(0, ha + 0.5), (l, hb + 0.5)], 0xe9dfc2, 'panels', foot=38.8 if i == 3 else None)
    if i != 3:
        W.zone(26.0, 31.2 if i == 2 else 35.6, 0xb0ada2, 'concrete'); g = W.yg(l / 2)
        for j in range(1, round(l / 6)): W.box('paint', l * j / round(l / 6) - 0.06, l * j / round(l / 6) + 0.06, 0, 0.05, 31.2, min(ha, hb), dim(0xe9dfc2, 0.82), 'bt')
        if i == 2:
            for s in (6.0, 12.0): W.door(s, 3.6, W.yg(s), W.yg(s) + 3.0, col=0x4a6a8a, kind='plank', leaves=1)
            W.door(22.0, 5.4, W.yg(22), W.yg(22) + 4.6, col=0x8a8f96, kind='plank', leaves=1)
    if i == 1: W.box('paint', l / 2 - 7.6, l / 2 + 7.6, 0.1, 0.35, 48.0, 48.15, IRON, ''); W.sign(l / 2, 48.3, 'Linnanmäki', 1.9, 0x5fa8ff, 0.1, 'lamp', 0.12, True, SCRIPT)
    done(W); W.copings(0xb8a888, 0.16, 0.14, -0.3, 'paint')
W = front(Z, (-287.0, 7735.6), (-305.9, 7753.7), 39.6, 0xe6dfcb, 'panels', foot=26.5); l = 26.2                          # (offices and the way in to the sea's own house, by the lower road)
for j in range(3): W.win(4.6 + j * 8.4, 7.2, 35.4, 36.9, (6, 1), frame=0x2a3f68, case=0.0, sill=0x8a6a9a, lit=False, curtain=False); W.win(4.6 + j * 8.4, 7.2, 32.0, 33.2, (6, 1), frame=0x2a3f68, case=0.0, sill=None, lit=False, curtain=False)
W.zone(26.5, 31.4, 0x2f4f86, 'panels')
for s in (4.0, 12.5, 21.0): W.door(s, 3.4, W.yg(s), W.yg(s) + 2.7, col=0x244070, kind='plank', leaves=2)
done(W); W.copings(0x8a6a9a, 0.3, 0.2, -0.3, 'paint')
W = front(Z, (-280.4, 7724.6), (-288.2, 7732.6), 41.8, 0x24406c, 'panels', 0.5, foot=27.5); g = W.yg(5); l = W.L if hasattr(W, 'L') else 11.2
for s in (2.0, 9.2):                                                                                                 # (two tall lit pictures of the sea)
    for j in range(8):
        h = g + 3.2 + j * 1.05; W.box('lamp', s - 0.9, s + 0.9, 0.0, 0.06, h, h + 1.0, (0x1f6f9c, 0x2f93b4, 0x2a7fae, 0x46a89c)[j % 4], 'bt', True)
        N = W.dirs()[0]; disc(Turn(Z.f, (0, 0), 0.0, Z.f), 'lamp', W.P(s + R.uniform(-0.5, 0.5), 0.1, h + 0.5), (N[0], N[1], 0), R.uniform(0.18, 0.34), R.choice((0xf0903c, 0xffc84a, 0xf2f0ea, 0xe86a5a)), 5, True, R.random())
W.sign(5.6, g + 8.3, 'MERIMAAILMA', 0.62, 0xeaf6ff, 0.05, 'lamp', 0.02, True); c = W.P(5.6, 0.1, g + 5.6); N = W.dirs()[0]; q = Turn(Z.k, (0, 0), 0.0, Z.f)
for i in range(22):                                                                                                  # (a shark's jaw round the hole in the wall)
    a, b = TAU * i / 22, TAU * (i + 1) / 22; r = 1.5; P2 = lambda w, r: (5.6 + r * math.cos(w), 0.16, g + 5.6 + r * 0.92 * math.sin(w))
    W.quad('paint', [P2(a, r), P2(b, r), P2(b, r + 0.42), P2(a, r + 0.42)], 0xf2efe6, N); W.quad('paint', [P2(a, r), P2(b, r), P2((a + b) / 2, r - 0.4)], WHITE, N)
W.door(5.6, 3.4, g, g + 2.8, col=0x1f3a60, leaves=2, kind='glass', case=0.14, cc=SKY); done(W, 'lr'); W.box('paint', 3.0, 8.2, 0, 1.9, g + 3.05, g + 3.4, SKY, ''); W.copings(SKY, 0.2, 0.14, -0.3, 'paint')
f = F                                                                                                               # (on the roofs: vents, coolers, tanks, white roof lights)
for Pp in ([(-277, 7779.5), (-273, 7782), (-268, 7782)], [(-279, 7781), (-275, 7785), (-268, 7785)], [(-278, 7800), (-277.6, 7792), (-272, 7787)], [(-274, 7790), (-270, 7795), (-259, 7795)], [(-275, 7793), (-270, 7799), (-263, 7799)], [(-266, 7777), (-265.6, 7791)]):
    f.tube('paint', [(*L(*p), 43.6) for p in Pp], 0.38, 0xe9e9e4, 7)
for x, q in ((-262, 7785.5), (-262, 7791.3)): f.lathe('paint', *L(x, q), [(2.1, 43.0), (2.1, 45.0), (1.9, 45.2)], 0xa9c4cf, 16)
f.box('metal', *(x - O[0] for x in (-283, -277)), *(q - O[1] for q in (7783.5, 7791)), 43.5, 44.7, 0xb4b8ba, ''); f.box('metal', *(x - O[0] for x in (-294, -286)), *(q - O[1] for q in (7752, 7759)), 39.6, 40.8, 0x9a9ea2, '')
for x, q, y in ((-241, 7698.5, 41.2), (-243, 7702, 41.2), (-246, 7705, 41.2), (-251, 7708, 41.2), (-257, 7716, 41.2), (-260.5, 7718, 41.2), (-263, 7723, 41.2), (-267, 7726.5, 41.2), (-270, 7730, 41.2), (-284, 7741, 39.2), (-291, 7748, 39.2), (-233, 7734, 41.1), (-234, 7740, 41.1), (-230, 7744, 41.1)):
    u, v = L(x, q); f.box('milk', u - 0.4, u + 0.4, v - 0.4, v + 0.4, y, y + 0.45, 0xf2f2ee)
q = [L(-259, 7709.5), L(-250, 7712.5), L(-251.3, 7717.5)]; T.face('glass', [(*p, 42.3) for p in q], 0x9fb4c4, (0, 0, 1))
for a, b in zip(q, q[1:] + q[:1]): d = (b[1] - a[1], -(b[0] - a[0])); T.face('paint', [(*a, 41.2), (*b, 41.2), (*b, 42.3), (*a, 42.3)], WHITE, (d[0], d[1], 0)); T.face('paint', [(*a, 41.2), (*b, 41.2), (*b, 42.3), (*a, 42.3)], WHITE, (-d[0], -d[1], 0))


# ---------------------------------------------------------------- the square
def fountain():
    """The round granite basin with its bronze: seated figures, a knee drawn up, a ball on the hand."""
    t = Z.at(-268.0, 7752.4); y = gy(t); BR = 0x3f5a54
    t.lathe('granite', 0, 0, [(2.05, y - 0.4), (2.05, y + 0.62), (2.2, y + 0.62), (2.2, y + 0.8), (1.75, y + 0.8), (1.75, y + 0.55)], 0x8a4f44, 22, False); t.lathe('glass', 0, 0, [(1.76, y + 0.62), (0.01, y + 0.63)], 0x4f7486, 18, False); t.lathe('granite', 0, 0, [(0.8, y + 0.5), (0.72, y + 1.25)], 0x7a463c, 14)
    for i in range(3):
        a = TAU * i / 3 + 0.5; e = t.turn((0.42 * math.cos(a), 0.42 * math.sin(a)), math.degrees(a)); h = y + 1.25
        blob(e, 'paint', (0.0, 0, h + 0.18), (0.3, 0.27, 0.22), BR, 9, 5); blob(e, 'paint', (0.06, 0, h + 0.62), (0.21, 0.26, 0.38), BR, 9, 6); blob(e, 'paint', (0.2, 0, h + 1.16), (0.17, 0.15, 0.2), BR, 9, 6)
        e.tube('paint', [(0.1, 0.14, h + 0.15), (0.58, 0.16, h + 0.5), (0.52, 0.14, h + 0.0)], 0.1, BR, 6); e.tube('paint', [(0.1, -0.14, h + 0.15), (0.62, -0.18, h + 0.12), (0.72, -0.16, h - 0.4)], 0.1, BR, 6)
        e.tube('paint', [(0.1, 0.26, h + 0.85), (0.32, 0.36, h + 0.58), (0.55, 0.2, h + 0.62)], 0.066, BR, 5); e.tube('paint', [(0.1, -0.26, h + 0.85), (0.38, -0.4, h + 0.75), (0.5, -0.3, h + 1.02)], 0.066, BR, 5); blob(e, 'paint', (0.52, -0.3, h + 1.2), (0.17, 0.17, 0.17), 0x6f8f80, 8, 5)
    Z.post(-268.0, 7752.4, 2.2, 0.8)
    for i in range(9):                                                                                               # (pots of red and pink flowers by the curved wall)
        a = math.radians(-250 + 24 * i); u, v = CU + 5.0 * math.cos(a), CV + 5.0 * math.sin(a); g = G(O[0] + u, O[1] + v); F.lathe('paint', u, v, [(0.24, g), (0.36, g + 0.5), (0.33, g + 0.5)], BLACK, 9); posy(F, (u, v, g + 0.6), 0.42, ((0xd8485c, PINK, 0xf2e6e0)[i % 3], RED, (0xd8485c, PINK, YELLOW)[i % 3]), 13)


def cups():
    """The cup carousel: a low shingle roof with twelve sides and its steeper cap, bulbs along its edge, blue and white cups round a coffee pot."""
    t = Z.at(-243.9, 7761.4); s = t.small(); y = gy(t, 0, 0) + 0.45; N = 12; a0 = math.pi / 12; SH, WO = 0x4c4640, 0x5a4030; e = y + 3.2
    hoop(t, 'boards', 0, 0, 7.7, y - 1.0, 7.7, y, 24, (0x4a3a34,)); hoop(t, 'paint', 0, 0, 7.7, y, 0.01, y, 24, (0x3a6aa8, 0x4577b4)); hoop(t, 'paint', 0, 0, 8.75, e, 8.75, e + 0.32, N, (WHITE,), a0)
    hoop(t, 'pantiles', 0, 0, 8.8, e + 0.3, 3.1, e + 2.0, N, (SH, dim(SH, 0.92)), a0); hoop(t, 'paint', 0, 0, 2.9, e + 1.9, 2.9, e + 2.5, N, (WHITE,), a0); hoop(t, 'pantiles', 0, 0, 3.4, e + 2.45, 0.12, e + 4.9, N, (SH, dim(SH, 0.92)), a0); t.lathe('paint', 0, 0, [(0.12, e + 4.8), (0.26, e + 5.1), (0.05, e + 5.4), (0.02, e + 6.2)], GOLD, 8)
    for i in range(N):
        a = a0 + TAU * i / N; b = a0 + TAU * (i + 1) / N; u, v = 8.2 * math.cos(a), 8.2 * math.sin(a); g = gy(t, u, v); t.box('wood', u - 0.13, u + 0.13, v - 0.13, v + 0.13, g - 0.3, e + 0.05, WO, 'bt')
        s.bar('paint', (u, v, e), (0, 0, e + 1.15), 0.12, 0.16, 0xd8d2c4)
        swag(s, (u, v, e - 0.05), (0.5 * math.cos(a), 0.5 * math.sin(a), e + 0.6), 0.5, 0.75, WARM, 0.055, False); w = (8.2 * math.cos(b), 8.2 * math.sin(b)); gb = gy(t, *w)
        if i not in (4, 5):                                                                                          # (its fence of white pickets, boxes of flowers before it)
            for h in (0.35, 0.95): s.bar('paint', (u, v, g + h), (*w, gb + h), 0.07, 0.05, WHITE)
            for j in range(1, 14): f = j / 14; p = (u + (w[0] - u) * f, v + (w[1] - v) * f); q = g + (gb - g) * f; s.bar('paint', (*p, q + 0.15), (*p, q + 1.02), 0.07, 0.03, WHITE, 'a')
            m = a + (b - a) / 2; p = (8.55 * math.cos(m), 8.55 * math.sin(m)); k = s.turn(p, math.degrees(m) - 90); q = gy(k); k.box('wood', -1.5, 1.5, -0.18, 0.2, q - 0.1, q + 0.42, 0x7c5a44)
            for j in range(5): posy(k, (-1.2 + j * 0.6, 0.02, q + 0.42), 0.32, ((0xd8485c, PINK, YELLOW, WHITE)[(i + j) % 4], (RED, 0xf2e6e0)[j % 2]), 7)
    bulbs(t, [(8.8 * math.cos(a0 + TAU * (i + j / 9) / N) if j == 0 else 8.8 * (math.cos(a0 + TAU * i / N) * (1 - j / 9) + math.cos(a0 + TAU * (i + 1) / N) * j / 9), 8.8 * math.sin(a0 + TAU * (i + j / 9) / N) if j == 0 else 8.8 * (math.sin(a0 + TAU * i / N) * (1 - j / 9) + math.sin(a0 + TAU * (i + 1) / N) * j / 9), e - 0.03) for i in range(N) for j in range(9)], BULB, 0.07)
    CB = 0x3a62b0; ceiling(t, [(8.75 * math.cos(a0 + TAU * i / N), 8.75 * math.sin(a0 + TAU * i / N), e + 0.02) for i in range(N)], (0, 0, e + 1.2), 0xb09a80)
    t.lathe('paint', 0, 0, [(1.0, y), (1.05, y + 0.12), (0.62, y + 0.2), (0.86, y + 0.75), (0.92, y + 1.3), (0.7, y + 2.0), (0.5, y + 2.6), (0.56, y + 2.75), (0.3, y + 3.05), (0.1, y + 3.15), (0.17, y + 3.3), (0.02, y + 3.45)], WHITE, 14, False)      # (the pot)
    t.tube('paint', [(0.8, 0, y + 0.8), (1.35, 0, y + 1.3), (1.5, 0, y + 2.2), (1.75, 0, y + 2.45)], 0.12, WHITE, 6); t.tube('paint', [(-0.6, 0, y + 2.3), (-1.25, 0, y + 2.35), (-1.35, 0, y + 1.6), (-0.85, 0, y + 1.0)], 0.09, CB, 6)
    for h in (0.5, 1.0, 1.9): t.lathe('paint', 0, 0, [(0.76 + 0.17 * (h == 1.0) - 0.0 * h, y + h), (0.80 + 0.13 * (h == 1.0) - 0.04 * (h > 1.5), y + h + 0.12)], CB, 14, False)
    for i in range(10): a = TAU * i / 10; disc(s, 'paint', (0.93 * math.cos(a), 0.93 * math.sin(a), y + 1.45), (math.cos(a), math.sin(a), 0.1), 0.17, CB, 6)
    for i in range(9):
        ring = i % 3; a = TAU * i / 9 + 0.2; r = 5.6 if ring else 3.4; u, v = r * math.cos(a), r * math.sin(a); k = t.turn((u, v), 40 * i)
        k.lathe('paint', 0, 0, [(1.05, y + 0.02), (1.15, y + 0.12), (0.5, y + 0.16), (0.58, y + 0.3), (0.86, y + 0.62), (0.95, y + 1.05), (0.99, y + 1.05), (0.92, y + 0.55), (0.6, y + 0.42), (0.01, y + 0.4)], WHITE, 14, False)
        k.lathe('paint', 0, 0, [(0.965, y + 0.93), (0.985, y + 1.02)], CB, 14, False); k.lathe('paint', 0, 0, [(1.12, y + 0.105), (1.16, y + 0.125)], CB, 14, False)
        for j in range(7): w = TAU * j / 7; disc(k.small(), 'paint', (0.925 * math.cos(w), 0.925 * math.sin(w), y + 0.76), (math.cos(w), math.sin(w), -0.2), 0.13, CB, 6)
        k.small().tube('paint', [(0.9, 0, y + 0.9), (1.25, 0, y + 0.86), (1.2, 0, y + 0.52), (0.82, 0, y + 0.5)], 0.055, WHITE, 5); k.lathe('paint', 0, 0, [(0.05, y + 0.4), (0.05, y + 0.95), (0.3, y + 0.97), (0.3, y + 1.0)], GOLD, 8)
    for d in (0, 45): S.solid(-243.9, 7761.4, d, 7.4, 3.4, y + 1.0); S.solid(-243.9, 7761.4, d, 3.4, 7.4, y + 1.0)
    word(Z.face_to(-236.6, 7756.2, -228.0, 7750.0), 'KAHVIKUPIT', 0, 0.4, e + 0.36, 0.55, (0xff6a4a, 0xffd25a, 0x7ac8ff), True, 0.0, both=True)


def burger():
    """The round burger house: cream boards, a terrace all round on its upper floor, a low ribbed cone of a roof with its lantern."""
    t = Z.at(-231.0, 7782.0); s = t.small(); y = 36.5; CR = 0xeee2c4; mid, top = 39.2, 43.0
    n = 20
    for i in range(n):                                                                                              # (two floors of panes in boards)
        for r, a_, b_ in ((9.9, y, mid - 0.3), (9.0, mid, top)):
            a, b = -TAU * i / n, -TAU * (i + 1) / n; p, q = (r * math.cos(a), r * math.sin(a)), (r * math.cos(b), r * math.sin(b)); W = t.front(p, q, b_, a_ - (1.0 if a_ == y else 0), CR, part='boards', proud=0.0, yg=lambda s_: a_, seed=i, lit=0.0); l = math.dist(p, q)
            if i % 5 == 0 and a_ == y: W.door(l / 2, 1.7, y, y + 2.3, col=RED, leaves=2, kind='glass', case=0.1, cc=WHITE)
            else: W.shop(l / 2, l - 0.75, a_ + 0.05, b_ - 0.3, 2, WHITE, 0.14, 0.5 if a_ == y else 0.3, None, 0.75, False)
            W.done((), ends='', cap=False)
    big = lambda a: 1.0 if math.cos(a - math.radians(-42)) > 0.2 else 0.0                                              # (wider towards the square's far side)
    for i in range(32):
        a, b = TAU * i / 32, TAU * (i + 1) / 32; r0, r1 = 11.7 + 1.3 * big(a), 11.7 + 1.3 * big(b); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); m = (a + b) / 2; o = (math.cos(m), math.sin(m), 0)
        t.face('floor', [(8.9 * ca, 8.9 * sa, mid), (8.9 * cb, 8.9 * sb, mid), (r1 * cb, r1 * sb, mid), (r0 * ca, r0 * sa, mid)], 0x9a8468, (0, 0, 1)); t.face('lamp', [(9.8 * ca, 9.8 * sa, mid - 0.45), (9.8 * cb, 9.8 * sb, mid - 0.45), (r1 * cb, r1 * sb, mid - 0.45), (r0 * ca, r0 * sa, mid - 0.45)], 0x7c6a56, (0, 0, -1), True); t.face('paint', [(r0 * ca, r0 * sa, mid - 0.45), (r1 * cb, r1 * sb, mid - 0.45), (r1 * cb, r1 * sb, mid + 0.05), (r0 * ca, r0 * sa, mid + 0.05)], (RED, WHITE)[i % 2], o)
        for k_ in (1, -1): s.face('glass', [(r0 * ca, r0 * sa, mid + 0.12), (r1 * cb, r1 * sb, mid + 0.12), (r1 * cb, r1 * sb, mid + 1.0), (r0 * ca, r0 * sa, mid + 1.0)], 0xa9bcc4, (o[0] * k_, o[1] * k_, 0))
        s.tube('paint', [(r0 * ca, r0 * sa, mid + 1.05), (r1 * cb, r1 * sb, mid + 1.05)], 0.04, WHITE, 4); bulbs(s, [(r0 * ca + (r1 * cb - r0 * ca) * j / 3, r0 * sa + (r1 * sb - r0 * sa) * j / 3, mid - 0.5) for j in range(3)], BULB, 0.06)
        if i % 2 == 0: r = r0 - 0.25; g = gy(t, r * ca, r * sa); t.lathe('paint', r * ca, r * sa, [(0.13, g - 0.3), (0.13, mid - 0.4)], WHITE, 8, False); t.lathe('paint', (r - 0.4 * (r0 < 12) - 0.9 * (r0 > 12)) * ca, (r - 0.4 * (r0 < 12) - 0.9 * (r0 > 12)) * sa, [(0.1, mid), (0.1, top + 0.1)], WHITE, 7, False)
    hoop(t, 'paint', 0, 0, 11.9, top, 11.9, top + 0.42, 32, (WHITE,)); hoop(t, 'lamp', 0, 0, 11.9, top + 0.02, 8.9, top + 0.02, 24, (0x94795a, 0x8a7052), lit=True, inside=True); hoop(t, 'metal', 0, 0, 12.0, top + 0.38, 1.7, 47.0, 32, (0x5a5450, 0x4e4945))
    for i in range(32): a = TAU * i / 32; s.bar('paint', (12.0 * math.cos(a), 12.0 * math.sin(a), top + 0.44), (1.7 * math.cos(a), 1.7 * math.sin(a), 47.06), 0.07, 0.06, 0x6a6460)
    hoop(t, 'lamp', 0, 0, 1.45, 47.0, 1.45, 47.9, 10, (0xffdc96, 0xf0b868), 0, True)
    for i in range(10): a = TAU * i / 10; t.tube('paint', [(1.5 * math.cos(a), 1.5 * math.sin(a), 46.9), (1.5 * math.cos(a), 1.5 * math.sin(a), 48.0)], 0.07, BROWN, 4)
    hoop(t, 'metal', 0, 0, 2.0, 47.95, 0.08, 49.1, 16, (0x5a5450, 0x4e4945)); t.tube('paint', [(0, 0, 49.0), (0, 0, 50.4)], 0.05, GOLD, 5); bulbring(t, 0, 0, 12.05, top + 0.2, 80, BULB, 0.07)
    for mid_ in (-155.0, 25.0): around(t, 'Lintsiburger', 0, 0, 12.0, top - 1.35, 1.0, (0xff5a4a, 0xffc83a, 0x6ad06a, 0x5ab4ff, 0xff8ac0), mid_, 5.0, True, SCRIPT)
    k = Z.at(-217.0, 7787.0, 30.0); g = gy(k); ST = 0xb0a898; k.lathe('stone', 0, 0, [(0.85, g - 0.4), (0.85, g + 0.7), (0.7, g + 0.8)], 0x8f8a80, 10); h = g + 0.8                    # (the strong man of stone with his globe)
    for e in (-1, 1): k.tube('stone', [(e * 0.22, 0, h), (e * 0.3, 0.12, h + 0.6), (e * 0.18, 0, h + 1.15)], 0.17, ST, 7); k.tube('stone', [(e * 0.4, 0, h + 2.0), (e * 0.95, 0.1, h + 2.1), (e * 0.55, 0.05, h + 2.85)], 0.13, ST, 7)
    blob(k, 'stone', (0, 0, h + 1.65), (0.5, 0.33, 0.62), ST, 10, 6); blob(k, 'stone', (0, 0.05, h + 2.4), (0.21, 0.22, 0.27), ST, 9, 6); blob(k, 'lamp', (0, 0.05, h + 3.35), (0.55, 0.55, 0.55), 0xffe9bc, 12, 8); Z.post(-217.0, 7787.0, 0.8, 1.5)


def carousel():
    """The old carousel: a rounding board of shields with bulbs, horses, a giraffe and an elephant under a grey ridged tent."""
    t = Z.at(-188.2, 7778.6); s = t.small(); y = gy(t) + 0.3; N = 16; RR = 5.4; e = y + 3.0; Y1 = 0xf2c23a
    hoop(t, 'boards', 0, 0, RR, y - 1.9, RR, y, 24, (0x7a5438, 0x6c4a32)); hoop(t, 'wood', 0, 0, RR, y, 0.1, y, 24, (0xa8845c,)); tent(t, 0, 0, RR + 0.25, e + 1.05, e + 2.9, (0xb4b8bc, 0x9ea3a8), 24, hollow=0.05, tip=0.2, under=0xc8a078)
    for i in range(N):                                                                                               # (its shields: turquoise and green in turn, gold round them)
        a = TAU * i / N; b = TAU * (i + 1) / N; m = (a + b) / 2; k = t.turn(((RR + 0.2) * math.cos(m), (RR + 0.2) * math.sin(m)), math.degrees(m) - 90); w = (RR + 0.2) * math.tan(math.pi / N); c = (0x2f93b4, 0x3f8f58)[i % 2]
        k.face('paint', [(-w, 0, e + 0.15), (w, 0, e + 0.15), (w, 0.12, e + 1.05), (-w, 0.12, e + 1.05)], RED, (0, 1, -0.1)); k.face('paint', [(-w * 0.86, 0.05, e + 0.28), (0, 0.02, e + 0.02), (w * 0.86, 0.05, e + 0.28), (w * 0.8, 0.15, e + 1.12), (0, 0.17, e + 1.38), (-w * 0.8, 0.15, e + 1.12)], GOLD, (0, 1, -0.1))
        k.face('paint', [(-w * 0.7, 0.085, e + 0.36), (0, 0.06, e + 0.16), (w * 0.7, 0.085, e + 0.36), (w * 0.66, 0.17, e + 1.04), (0, 0.19, e + 1.24), (-w * 0.66, 0.17, e + 1.04)], c, (0, 1, -0.1)); disc(k, 'paint', (0, 0.16, e + 0.72), (0, 1, -0.1), 0.3, (0xf0e4c6, 0x8fc0d8)[i % 2], 10); disc(k.small(), 'paint', (0, 0.175, e + 0.66), (0, 1, -0.1), 0.17, (0xb8653a, 0x4a7a4a)[i % 2], 5, a0=i, star=0.5)
        blob(k, 'paint', (w, 0.1, e + 0.55), (0.12, 0.12, 0.2), CREAM, 7, 4); blob(k, 'paint', (w, 0.1, e + 1.15), (0.16, 0.12, 0.12), Y1, 6, 4)
        bulbs(k, [(w * 0.92 * math.cos(q), 0.2, e + 0.7 + 0.68 * math.sin(q)) for q in [TAU * j / 12 for j in range(12)]], (BULB, 0xff8a6a, 0xffd25a), 0.05, (0, 1, 0))
    t.lathe('paint', 0, 0, [(1.35, y), (1.35, y + 0.6), (1.2, y + 0.7), (1.2, e), (1.9, e + 0.7)], 0x3a7a6a, 12, False); bulbring(t, 0, 0, 1.24, y + 1.2, 12, BULB, 0.07); bulbring(t, 0, 0, 1.24, y + 2.4, 12, 0xff9a6a, 0.07); hoop(t, 'paint', 0, 0, 1.23, y + 1.35, 1.23, y + 2.25, 12, (GOLD, 0x3a62b0))
    n = 0
    for r, m, off in ((4.5, 9, 0.0), (3.1, 7, 0.3)):
        for i in range(m):
            a = TAU * (i + off) / m; u, v = r * math.cos(a), r * math.sin(a); h = y + 1.0 + 0.22 * math.sin(i * 2.1 + r); n += 1
            if n in (4,): k = t.turn((u, v), math.degrees(a) + 90); blob(k, 'paint', (0, 0, y + 1.05), (0.62, 0.36, 0.42), 0x9aa0a6, 10, 6); blob(k, 'paint', (0.62, 0, y + 1.35), (0.28, 0.26, 0.28), 0x9aa0a6, 9, 5); k.tube('paint', [(0.82, 0, y + 1.3), (1.0, 0, y + 0.95), (0.95, 0, y + 0.6)], 0.08, 0x9aa0a6, 6); [k.tube('paint', [(p, q, y), (p, q, y + 0.85)], 0.12, 0x9aa0a6, 6) for p in (-0.35, 0.35) for q in (-0.2, 0.2)]; [disc(k, 'paint', (0.5, q * 0.33, y + 1.4), (0.2, q, 0), 0.26, 0x8a9096, 8) for q in (-1, 1)]; k.box('paint', -0.3, 0.3, -0.38, 0.38, y + 1.3, y + 1.52, RED)
            elif n == 8: k = t.turn((u, v), math.degrees(a) + 90); blob(k, 'paint', (0, 0, y + 1.1), (0.45, 0.2, 0.26), 0xe0b060, 9, 5); k.tube('paint', [(0.3, 0, y + 1.2), (0.6, 0, y + 2.1)], 0.1, 0xe0b060, 6); blob(k, 'paint', (0.74, 0, y + 2.16), (0.22, 0.1, 0.12), 0xe0b060, 8, 4); [k.tube('paint', [(p, q, y), (p, q, y + 1.0)], 0.055, 0xe0b060, 5) for p in (-0.3, 0.3) for q in (-0.12, 0.12)]; k.box('paint', -0.2, 0.2, -0.22, 0.22, y + 1.24, y + 1.42, BLUE)
            else: horse(t, u, v, h, math.degrees(a) + 90, (0xf2ede2, 0x7a4a30, 0xf2ede2, 0xb8884e, 0x3a3230, 0xd8cdbc)[n % 6], (RED, GREEN, Y1, BLUE)[n % 4], (0x3a2a24, 0xe8dcc0)[n % 2], 1.0, (y, e + 0.6))
    for i in range(12):
        a = TAU * (i + 0.5) / 12; u, v = 7.4 * math.cos(a), 7.4 * math.sin(a); g = gy(t, u, v); w = (7.4 * math.cos(a + TAU / 12), 7.4 * math.sin(a + TAU / 12)); s.box('paint', u - 0.1, u + 0.1, v - 0.1, v + 0.1, g - 0.2, g + 1.2, RED); blob(s, 'lamp', (u, v, g + 1.36), (0.16, 0.16, 0.16), 0xfff0cc, 7, 5)
        if i not in (2,):
            for h in (0.4, 0.95): s.bar('paint', (u, v, g + h), (*w, gy(t, *w) + h), 0.07, 0.05, BLUE)
            for j in range(1, 10): f = j / 10; p = (u + (w[0] - u) * f, v + (w[1] - v) * f); q = g + (gy(t, *w) - g) * f; s.bar('paint', (*p, q + 0.15), (*p, q + 0.98), 0.05, 0.03, BLUE, 'a')
    k = t; blob(k, 'paint', (0, 0, e + 3.35), (0.2, 0.2, 0.4), 0x5a8a74, 8, 5); blob(k, 'paint', (0, 0, e + 3.9), (0.14, 0.14, 0.16), 0x5a8a74, 7, 4); [k.face('paint', [(0, 0, e + 3.5), (q * 0.75, 0.1, e + 4.1), (q * 0.6, 0.1, e + 3.3)], 0x5a8a74, (0, r_, 0)) for q in (-1, 1) for r_ in (-1, 1)]
    for d in (0, 45): S.solid(-188.2, 7778.6, d, 4.9, 2.3, y + 1.0); S.solid(-188.2, 7778.6, d, 2.3, 4.9, y + 1.0)


fountain(); cups(); burger(); carousel()
stall(Z.face_to(-253.4, 7759.6, -262.0, 7757.0), 3.6, 2.2, 2.7, NAVY, WHITE, 0x3a6ab8, WHITE, 'ONNI', seed=9); p = (-253.4, 7759.6); S.solid(*p, 15.0, 1.2, 1.9, G(*p) + 2.6)
stall(Z.face_to(-226.6, 7760.6, -232.0, 7756.0), 4.2, 2.6, 2.8, SKY, WHITE, MAG, WHITE, 'KAHVILA', seed=11); p = (-226.6, 7760.6); S.solid(*p, 50.0, 2.1, 1.4, G(*p) + 2.6)
for x, q in ((-247.0, 7748.6), (-259.6, 7752.0), (-256.8, 7764.4), (-243.6, 7773.6), (-245.6, 7790.0), (-245.8, 7803.6), (-221.4, 7764.6), (-214.6, 7779.0), (-199.0, 7770.6), (-197.0, 7787.6)): lamppost(Z, x, q)
for x, q, a in ((-258.0, 7756.2, 20), (-251.4, 7746.4, -45), (-246.6, 7781.0, 90), (-246.6, 7795.0, 90)):                                    # (pale blue benches)
    t = Z.at(x, q, a).small(); y = gy(t)
    for i in range(4): t.box('wood', -1.3, 1.3, -0.24 + i * 0.13, -0.14 + i * 0.13, y + 0.42, y + 0.47, 0x9cc4dc, '')
    for e in (-1.05, 1.05): t.box('metal', e - 0.05, e + 0.05, -0.22, 0.24, y, y + 0.42, IRON, 'b')
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
yard = Polygon([(-237.4, 7709.6), (-227.4, 7719.6), (-239.0, 7730.6), (-235.5, 7733.8), (-224.6, 7758.4), (-217.0, 7766.0), (-213.6, 7780.0), (-216.0, 7796.0), (-228.0, 7806.0), (-249.0, 7809.4), (-249.6, 7775.0), (-259.0, 7766.4), (-265.0, 7773.4), (-274.0, 7765.0), (-268.6, 7762.4), (-276.0, 7753.0), (-268.0, 7745.6), (-262.4, 7746.0), (-267.0, 7739.6)])
taken = unary_union([Polygon(PLAN[n]).buffer(0.02) for n in ('longwing', 'eastwing', 'main', 'peacockroof')] + [Polygon([(-231.0 + 9.8 * math.cos(TAU * i / 24), 7782.0 + 9.8 * math.sin(TAU * i / 24)) for i in range(24)])] + [Polygon([(-243.9 + 7.6 * math.cos(TAU * i / 24), 7761.4 + 7.6 * math.sin(TAU * i / 24)) for i in range(24)])])
carpet(Z, yard.difference(taken), (0xa8685c, 0xb4b0a8), 2.2, 45.0, 0.03, 'pavers')
S.clear(*[(-226.0, 7696.0), (-214.0, 7708.0), (-225.6, 7719.0), (-239.4, 7731.0), (-236.0, 7734.0), (-223.6, 7758.4), (-216.0, 7766.0), (-213.0, 7780.0), (-215.0, 7796.0), (-228.0, 7806.0), (-248.6, 7811.0), (-272.0, 7811.0), (-272.0, 7803.0), (-259.0, 7774.0), (-274.0, 7765.0), (-277.0, 7753.0), (-268.0, 7740.0), (-231.0, 7703.0)])
S.clear(*[(-188.2 + 8.0 * math.cos(TAU * i / 12), 7778.6 + 8.0 * math.sin(TAU * i / 12)) for i in range(12)])
Z.save()
