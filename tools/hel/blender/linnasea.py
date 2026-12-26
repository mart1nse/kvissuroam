"""Linnanmäki's north-east corner: the octopus Mustekala under its rock, Pilotti's little planes on their blue rail, the tower Hypytin, the two rides of 2025 (Keikutin's basket
and Huristin's bus), the summer stage, the sea world's two round houses and the halls of games behind the clown's house. Sizes from the city's 3D houses and the air photos,
looks from open photographs (Mapillary, Wikimedia Commons) and the park's own, which are only looked at; no other firm's name on anything.
    <Blender python> tools/hel/blender/linnasea.py          (its panes get their rooms from src/world/landrooms.js)"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from linna import (BLACK, BLUE, BULB, CREAM, GREEN, GREY, IRON, ORANGE, PINK, RAINBOW, RED, SCRIPT, TAU, TEAL, VIOLET, WARM, WHITE, YELLOW, G, bench, blob, bulbring, bulbs, carpet, ceiling, dim,  # noqa: E402
                   disc, done, flag, flat, front, gabled, gy, hoop, lamppost, mixed, planter, posy, rail, slab, stall, swag, table, walls, word, zone)

Z = zone('linnasea', (-60.0, 7815.0)); S, O = Z.S, Z.o; T = Z.at(*O); F = T.small(); R = random.Random(29)
for base, x, q in ((3363, -17.2, 7789.9), (3369, -33.2, 7810.9), (3586, -60.6, 7805.8), (3606, -59.6, 7790.4), (3671, -70.1, 7841.0), (3732, -73.1, 7800.9), (3768, -70.4, 7794.5)): S.house(base, x, q, hide=True)
L = lambda x, q: (x - O[0], q - O[1])
M = lambda t, u, v: tuple(a + b for a, b in zip(t.P(u, v), O))                       # (a place of a frame on the map)
ROCK, DB = (0x86807a, 0x958e86, 0x7a7570), 0x2f4a9a
RAD = math.radians


def fr(a, b, out=0.0):
    """A frame on the wall from a to b (map x, z; a on the left from outside): u along it from its middle, +v towards the street."""
    t = Z.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); return t.turn((0, out), 0.0)


def rocks(P, r=0.8, step=1.3, wide=0.6, main=False):
    """Boulders along a line of the map, sunk into the ground."""
    for a, b in zip(P, P[1:]):
        n = max(1, round(math.dist(a, b) / step))
        for i in range(n):
            f = (i + 0.5) / n; x, z = a[0] + (b[0] - a[0]) * f + R.uniform(-wide, wide), a[1] + (b[1] - a[1]) * f + R.uniform(-wide, wide); t = Z.at(x, z, R.uniform(0, 180)); q = r * R.uniform(0.6, 1.25)
            blob(t if main else t.small(), 'stone', (0, 0, gy(t) - 0.1 * q), (q, q * R.uniform(0.6, 0.9), q * R.uniform(0.55, 0.85)), ROCK[i % 3], 6, 3, -0.4, squash=0.72)


def sector(c, r0, r1, a0, a1, col, y=None, lift=0.05, n=12, part='concrete', edge=None):
    """A piece of a ring on the map round c, flat at y or laid on the ground; edge: the riser on its outer side."""
    P = lambda r, a: (c[0] + r * math.cos(RAD(a)), c[1] + r * math.sin(RAD(a))); Y = lambda p: G(*p) + lift if y is None else y
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; q = [P(r0, a), P(r1, a), P(r1, b), P(r0, b)]; T.face(part, [(*L(*p), Y(p)) for p in q], col, (0, 0, 1))
        if edge is not None: m = (a + b) / 2; T.face(part, [(*L(*q[1]), Y(q[1])), (*L(*q[2]), Y(q[2])), (*L(*q[2]), min(Y(q[2]) - 0.3, G(*q[2]) - 0.1)), (*L(*q[1]), min(Y(q[1]) - 0.3, G(*q[1]) - 0.1))], edge, (math.cos(RAD(m)), math.sin(RAD(m)), 0))


def spindle(t, part, u0, v, y, prof, n=10, flat_=1.0):
    """A round body lying along u: prof [(along, radius, colour of the piece that begins there)]."""
    for (a, r0, col), (b, r1, _) in zip(prof, prof[1:]):
        for k in range(n):
            p, q = TAU * k / n, TAU * (k + 1) / n; m = (p + q) / 2; W = lambda x, r, g: (u0 + x, v + r * math.cos(g), y + r * flat_ * math.sin(g))
            t.face(part, [W(a, r0, p), W(a, r0, q), W(b, r1, q), W(b, r1, p)] if min(r0, r1) > 1e-3 else [W(a, r0, p), W(b, r1, q), W(b, r1, p)] if r0 < 1e-3 else [W(a, r0, p), W(a, r0, q), W(b, r1, p)], col, ((r0 - r1), math.cos(m) * abs(b - a) + 1e-4, math.sin(m) * abs(b - a)))


def twist(t, path, r, cols, n=5, part='paint'):
    """A plaited rope: a pipe whose pieces go from colour to colour, each a little barrel."""
    for i, (a, b) in enumerate(zip(path, path[1:])): m = tuple((p + q) / 2 for p, q in zip(a, b)); t.tube(part, [a, b], r, cols[i % len(cols)], n)


# ---------------------------------------------------------------- Mustekala
def mustekala():
    """The octopus: its round floor under the rock, five yellow arms full of bulbs, four green cars at the end of each."""
    c = (-52.9, 7782.0); t = Z.at(*c); f = t.small(); g = 36.5; GR, TQ, OC = 0x22a862, 0x74d8cc, 0x2fa89a
    hoop(t, 'pavers', 0, 0, 9.5, g, 5.0, g + 0.03, 32, (0x8f8a86, 0x86817d)); hoop(t, 'concrete', 0, 0, 5.0, g + 0.03, 0.4, g + 0.05, 24, (0x7f7b79, 0x767270)); t.lathe('concrete', 0, 0, [(9.5, g - 1.3), (9.5, g)], 0x8a8480, 32, False)
    S.slab([(c[0] + 9.5 * math.cos(TAU * i / 16), c[1] + 9.5 * math.sin(TAU * i / 16)) for i in range(16)], g); S.post(*c, 5.4, g + 3.0)
    # its middle: a machine drum under waves, the animal's body high on the column
    t.lathe('paint', 0, 0, [(1.5, g), (1.5, g + 0.5), (1.15, g + 0.75), (1.0, g + 2.0)], 0x1d6a5a, 14, False); hoop(t, 'paint', 0, 0, 1.52, g + 0.08, 1.52, g + 0.44, 14, (YELLOW, 0x3ab0a0)); t.lathe('paint', 0, 0, [(1.0, g + 2.0), (0.7, g + 2.4), (0.7, g + 3.1)], OC, 12, False)
    skin_ = lambda i, j: (mixed(OC, 0xe8d24a, 0.35 * (j > 4)), 0xf07a3a, 0x3f9ac0)[(1 if (i * 3 + j * 5) % 7 == 0 else 2 if (i + j) % 5 == 0 else 0)]
    blob(t, 'paint', (0, 0, g + 4.0), (1.55, 1.55, 1.15), skin_, 14, 7); blob(t, 'paint', (0, 0, g + 5.35), (1.25, 1.25, 1.35), skin_, 14, 7)
    for a in (55, 125, 235, 305):
        e = t.turn((1.1 * math.cos(RAD(a)), 1.1 * math.sin(RAD(a))), a); blob(e, 'paint', (0, 0, g + 5.35), (0.3, 0.36, 0.44), WHITE, 8, 5); disc(e, 'paint', (0.31, 0, g + 5.3), (1, 0, 0), 0.2, 0x1c2a4a, 8); disc(f.turn((1.1 * math.cos(RAD(a)), 1.1 * math.sin(RAD(a))), a), 'lamp', (0.33, 0.07, g + 5.4), (1, 0, 0), 0.06, WHITE, 5, True)
    t.tube('paint', [(1.35 * math.cos(RAD(a)), 1.35 * math.sin(RAD(a)), g + 4.55 - 0.18 * math.sin(RAD(a * 3))) for a in range(0, 361, 20)], 0.09, RED, 5)
    for k, a in enumerate((-95, -23, 49, 121, 193)):
        lift = (0.0, 0.7, 1.3, 0.9, 0.3)[k]; e = t.turn((0, 0), a); s = e.small(); H = g + 1.75 + lift; P = [(0.9, 0, g + 3.6), (2.0, 0, g + 4.7 + lift * 0.5), (3.3, 0, g + 5.0 + lift * 0.7), (4.6, 0, g + 4.45 + lift * 0.9), (5.4, 0, g + 3.4 + lift), (5.55, 0, H + 0.4)]
        for i, (p, q) in enumerate(zip(P, P[1:])): e.tube('paint', [p, q], 0.27 - 0.025 * i, (0xf2a028, 0xf6c52e)[i % 2], 7)
        for i in range(24):                                                                     # (bulbs along both sides of the arm)
            f_ = (i // 2 + 0.5) / 12 * (len(P) - 1); j = min(len(P) - 2, int(f_)); p = [P[j][q] + (P[j + 1][q] - P[j][q]) * (f_ - j) for q in range(3)]; w = (-1, 1)[i % 2]; disc(s, 'lamp', (p[0], w * (0.28 - 0.02 * j), p[2]), (0, w, 0), 0.075, (0xfff0b0, 0xffa0c8)[(i // 2) % 2], 5, True)
        e.lathe('paint', 5.55, 0, [(0.2, H - 0.55), (0.42, H - 0.4), (0.42, H + 0.1), (0.24, H + 0.4)], GR, 10, False); disc(s, 'paint', (5.55, 0, H + 0.41), (0, 0, 1), 0.25, YELLOW, 8)
        for i in range(4):
            b = 90 * i + 17 * k; h = e.turn((5.55, 0), b); m = h.small(); h.bar('paint', (0.3, 0, H - 0.2), (1.0, 0, H - 0.35), 0.14, 0.16, 0xf2a028, 'az'); w = h.turn((1.72, 0), 90.0); y = H - 0.75; z = w.small()    # (the car looks along the ring it goes round in)
            pr = [(-0.5, 0.0), (0.3, 0.0), (0.58, 0.1), (0.74, 0.3), (0.76, 0.52), (0.68, 0.74), (0.52, 0.86), (0.34, 0.82)]; bk = [(-0.5, 0.0), (-0.68, 0.24), (-0.74, 0.62), (-0.66, 1.02), (-0.5, 1.08), (-0.46, 0.4)]     # (its outline from the side: nose, back)
            for (a0, h0), (a1, h1) in [*zip(pr, pr[1:]), *zip(bk, bk[1:])]: w.face('paint', [(-0.72, a0, y + h0), (0.72, a0, y + h0), (0.72, a1, y + h1), (-0.72, a1, y + h1)], dim(GR, 0.72 + 0.5 * (h0 + h1) / 2), (0, (h1 - h0) if (a0, h0) in pr[1:] and (a1, h1) in pr else (h0 - h1) if a0 < -0.45 and a1 <= -0.5 else (h1 - h0) + 1e-3 if a1 > -0.5 else 0, (a0 - a1) if (a1, h1) in pr[1:] else (1 if h1 > 1 else -0.2)))
            for q_ in (-0.72, 0.72): w.face('paint', [(q_, a_, y + h_) for a_, h_ in (*pr[:5], (0.7, 0.72), (0.2, 0.62), (-0.35, 0.66), (-0.5, 1.05), (-0.66, 1.0), (-0.74, 0.62), (-0.68, 0.24))], dim(GR, 0.9), (q_, 0, 0))
            z.box('paint', -0.58, 0.58, -0.46, 0.0, y + 0.34, y + 0.5, 0x24262c, 'b'); z.tube('paint', [(-0.66, 0.1, y + 0.8), (-0.6, 0.34, y + 0.98), (0.6, 0.34, y + 0.98), (0.66, 0.1, y + 0.8)], 0.035, BLACK, 4)
            z.face('paint', [(-0.6, 0.755, y + 0.3), (0.6, 0.755, y + 0.3), (0.58, 0.775, y + 0.54), (-0.58, 0.775, y + 0.54)], TQ, (0, 1, 0)); z.face('paint', [(-0.58, 0.775, y + 0.54), (0.58, 0.775, y + 0.54), (0.52, 0.71, y + 0.72), (-0.52, 0.71, y + 0.72)], TQ, (0, 1, 0.3)); disc(z, 'paint', (0, 0.79, y + 0.56), (0, 1, 0.1), 0.12, 0xd050b0, 7)
            for q_ in (-1, 1): [z.bar('paint', (0.08 * q_, 0.79, y + 0.52 - 0.03 * j), (q_ * (0.5 - 0.1 * j), 0.785, y + (0.56, 0.44, 0.35)[j]), 0.02, 0.05, 0xd050b0, 'az') for j in range(3)]
    rail(T, [L(c[0] + 9.2 * math.cos(RAD(a)), c[1] + 9.2 * math.sin(RAD(a))) for a in range(112, 442, 15)], 1.05, 0x3f8a5a, 1.6, 2, y=g)
    # its board by the rock, the kiosk with round panes and a laughing sun
    e = Z.at(-55.6, 7768.6, 0.0); y = gy(e) + 0.7; word(e, 'mustekala', 0, 0.12, y + 0.35, 1.25, 0xffd86a, font=SCRIPT); word(e, 'mustekala', 0.05, 0.06, y + 0.3, 1.25, 0x8a5a1a, False, font=SCRIPT); [e.bar('paint', (-3.6, 0, y + q), (3.6, 0, y + q), 0.07, 0.07, 0x5a5650, 'az') for q in (0.3, 1.35)]; [e.bar('paint', (u, 0, y - 1.4), (u, 0, y + 1.4), 0.07, 0.07, 0x5a5650, 'a') for u in (-3.4, -1.1, 1.1, 3.4)]
    bulbs(e.small(), [(-3.6 + 0.4 * i, 0.08, y + (0.12, 1.75)[j]) for i in range(19) for j in (0, 1)], BULB, 0.06, (0, 1, 0))
    for k, a in enumerate((205, 180, 155, 25, 0, -25)): u = -4.1 if a > 100 else 4.1; e.tube('paint', [(u, 0, y + 0.9), (u + 0.7 * math.cos(RAD(a)), 0.05, y + 0.9 + 0.7 * math.sin(RAD(a))), (u + 1.3 * math.cos(RAD(a)), 0.08, y + 1.05 + 1.1 * math.sin(RAD(a)))], 0.1, 0xf07a3a, 5)
    rocks([(-68, 7772.5), (-62, 7770.4), (-56, 7769.6), (-48, 7770.4), (-42.6, 7774)], 1.3, 1.5, 0.7, True); rocks([(-66, 7770.4), (-57, 7767.4), (-47, 7768.2)], 1.1, 1.9, 0.9)
    k = (-59.8, 7791.6); e = Z.face_to(*k, -50.0, 7800.0); h = gy(e); gabled(e, -1.35, 1.35, -1.15, 1.15, h - 0.4, h + 2.35, h + 3.1, 0x2f8a5a, 0x3a4a44, 'boards', over=0.3, trim=YELLOW); s = e.small(); S.solid(*k, math.degrees(e.a), 1.4, 1.2, h + 3)
    for u in (-0.75, 0.75): disc(e, 'paint', (u, 1.17, h + 1.45), (0, 1, 0), 0.42, YELLOW, 12); disc(e, 'lamp', (u, 1.19, h + 1.45), (0, 1, 0), 0.31, 0xffd890, 12, True); [s.bar('paint', (u - 0.3 * i, 1.2, h + 1.45 - 0.3 * (1 - i)), (u + 0.3 * i, 1.2, h + 1.45 + 0.3 * (1 - i)), 0.03, 0.04, YELLOW, 'az') for i in (0, 1)]
    disc(e, 'lamp', (0, 1.32, h + 2.95), (0, 1, 0), 0.5, 0xffc83a, 14, True, 0, 0.7); disc(e, 'lamp', (0, 1.34, h + 2.95), (0, 1, 0), 0.32, 0xffe07a, 10, True); [disc(s, 'paint', (u, 1.36, h + 3.02), (0, 1, 0), 0.045, 0x5a2a1a, 5) for u in (-0.11, 0.11)]; s.tube('paint', [(-0.16, 1.36, h + 2.88), (0, 1.36, h + 2.8), (0.16, 1.36, h + 2.88)], 0.02, 0x9a3a1a, 3)


# ---------------------------------------------------------------- Pilotti
TRACK = [(-63, 7807.7), (-63.3, 7809.5), (-64.7, 7810.5), (-66.3, 7810), (-66.9, 7808.6), (-67, 7807.5), (-66.5, 7801.2), (-66, 7794.8), (-66.4, 7791.8), (-67.2, 7789.9), (-69.8, 7785.5), (-72.5, 7781.2), (-73.1, 7778.9), (-72.4, 7776.5), (-70.6, 7775.7), (-68.6, 7776),
         (-67.2, 7777.6), (-67.2, 7779.5), (-67.6, 7781.7), (-67.3, 7783.3), (-65.1, 7787), (-63, 7790.5), (-62.5, 7792.6), (-62.5, 7795.4), (-62.8, 7801.5)]


def plane(e, y, C):
    """A fat little aeroplane with two seats: e looks along its flight, y the height of its middle."""
    s = e.small(); PK, GRN = 0xc84a9c, 0x27a050; W = 0xf6f4ee
    spindle(e, 'paint', 0, 0, y, [(0.98, 0.0, C[0]), (0.96, 0.3, C[0]), (0.9, 0.42, W), (0.78, 0.55, W), (0.7, 0.58, GRN), (0.42, 0.63, C[1]), (-0.2, 0.62, W), (-0.75, 0.42, C[1]), (-1.35, 0.12, W), (-1.38, 0.0, W)], 10)
    e.box('paint', -0.1, 0.42, -1.2, 1.2, y - 0.2, y - 0.1, C[1]); s.box('paint', -0.12, 0.44, -1.22, -0.95, y - 0.22, y - 0.08, C[0]); s.box('paint', -0.12, 0.44, 0.95, 1.22, y - 0.22, y - 0.08, C[0]); e.box('paint', -1.35, -1.0, -0.5, 0.5, y + 0.02, y + 0.09, C[1]); e.face('paint', [(-0.85, 0.02, y + 0.3), (-1.4, 0.02, y + 0.12), (-1.5, 0.02, y + 0.78), (-1.2, 0.02, y + 0.8)], C[1], (0, 1, 0)); e.face('paint', [(-0.85, -0.02, y + 0.3), (-1.4, -0.02, y + 0.12), (-1.5, -0.02, y + 0.78), (-1.2, -0.02, y + 0.8)], C[1], (0, -1, 0))
    blob(s, 'paint', (1.03, 0, y), (0.1, 0.13, 0.13), BLACK, 7, 4); [s.box('paint', 1.02, 1.06, k * 0.1, k * 0.68, y - 0.07, y + 0.07, 0xd8dade, '') for k in (-1, 1)]; [s.box('paint', u, u + 0.12, -0.42, 0.42, y + 0.5, y + 0.95, 0x24262c, 'b') for u in (-0.55,)]; s.tube('paint', [(0.35, -0.4, y + 0.55), (0.25, -0.36, y + 0.82), (0.25, 0.36, y + 0.82), (0.35, 0.4, y + 0.55)], 0.03, BLACK, 4)


def pilotti():
    """Little planes under a blue rail that winds over the rock and back, five steel crosses holding it up, a pale blue hut."""
    P = [L(*p) for p in TRACK]; n = len(P); Q = []
    for i in range(n):                                                                         # (the smooth line through its points)
        p = [P[(i + j) % n] for j in (-1, 0, 1, 2)]; m = max(1, round(math.dist(p[1], p[2]) / 1.1))
        for k in range(m): s = k / m; Q.append(tuple(0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3) for a, b, c, d in zip(*p)))
    N = len(Q); g = [gy(T, *q) for q in Q]; Y = [sum(g[(i + j) % N] for j in range(-9, 10)) / 19 + 3.7 for i in range(N)]; Y = [max(y, max(g[(i + j) % N] for j in range(-3, 4)) + 3.0) for i, y in enumerate(Y)]; Y = [sum(Y[(i + j) % N] for j in range(-4, 5)) / 9 for i in range(N)]
    W = [(*q, y) for q, y in zip(Q, Y)]; T.tube('paint', W + [W[0], W[1]], 0.17, DB, 6); [F.tube('paint', [(W[i][0], W[i][1], W[i][2] - 0.17), (W[i][0], W[i][1], W[i][2] - 0.3)], 0.05, 0x9aa0a8, 4) for i in range(0, N, 2)]
    m = 9; COL = ((0xf2c82e, 0xc84a9c), (0xf2c82e, 0x2f8ad0), (0xf07a3a, 0x27a050), (0xf2c82e, 0xd8443c))
    for k in range(m):
        i = round(N * k / m) + 1; p, q = W[i % N], W[(i + 1) % N]; e = T.turn(p[:2], math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))); y = p[2] - 2.05; e.tube('paint', [(-0.15, 0, p[2] - 0.1), (-0.2, 0, p[2] - 0.9), (-0.12, 0, y + 0.4)], 0.12, 0x3a5ab8, 7); plane(e, y, COL[k % 4]); e.small().box('paint', -0.35, 0.2, -0.14, 0.14, p[2] - 0.3, p[2] + 0.24, 0x24262c, '')
    for x, q in ((-70.5, 7778.2), (-68.3, 7785.0), (-65.0, 7792.2), (-64.7, 7801.0), (-65.0, 7808.2)):
        c = L(x, q); near = sorted(W, key=lambda w: math.dist(w[:2], c))[0]; y = sum(w[2] for w in W if math.dist(w[:2], c) < 3.2) / max(1, sum(math.dist(w[:2], c) < 3.2 for w in W)) + 0.42; T.tube('paint', [(*c, gy(T, *c) - 0.3), (*c, y + 0.25)], 0.17, 0xb8bcc0, 8); S.post(x, q, 0.25, y)
        for a in range(4):
            d = 45 + 90 * a + 20; w = min(W, key=lambda w: abs((math.degrees(math.atan2(w[1] - c[1], w[0] - c[0])) - d + 180) % 360 - 180) * 0.05 + math.dist(w[:2], c)); T.tube('paint', [(*c, y + 0.18), ((c[0] + w[0]) / 2, (c[1] + w[1]) / 2, (y + 0.3 + w[2]) / 2 + 0.1), (w[0], w[1], w[2] + 0.12)], 0.1, 0xc8ccd0, 6)
    # the rock it flies over, the pale fence, the hut with its plane
    rocks([(-74.6, 7782.0), (-72.6, 7786.0), (-70.0, 7789.8), (-68.6, 7794.4)], 1.2, 1.4, 0.4, True); rocks([(-69.4, 7780.6), (-69.8, 7784.0), (-66.4, 7787.2), (-64.6, 7789.6)], 1.0, 1.3, 0.5); rocks([(-74.6, 7775.4), (-71.4, 7773.6), (-67.0, 7774.2)], 1.1, 1.4, 0.5, True)
    B = 0x8ab4d8; E_ = [(-61.0, 7788.4), (-60.9, 7793.6), (-61.0, 7804.4)]; W_ = [(-60.4, 7808.2), (-61.6, 7811.0), (-64.6, 7812.0), (-68.0, 7811.2), (-68.7, 7808.0), (-68.4, 7800.6), (-67.9, 7796.0)]
    for K in (E_, W_):
        K = [L(*p) for p in K]; rail(T, K, 1.05, WHITE, 1.5, 2)
        for a, b in zip(K, K[1:]):
            l = math.dist(a, b); q = max(1, round(l / 0.42))
            for i in range(q): s = (i + 0.5) / q; p = (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s); y = gy(T, *p); F.bar('paint', (*p, y + 0.12), (*p, y + 0.98), 0.16, 0.03, (B, WHITE)[i % 2], 'a')
    S.wall(*E_, top=37.6, both=True); S.wall(*W_, top=37.6, both=True); posybed([(-67.0, 7800.4), (-65.2, 7804.6), (-64.6, 7797.0), (-64.8, 7794.8)], 0.55)
    e = Z.at(-60.2, 7806.3, 0.0); h = gy(e); s = e.small()                                         # (its front looks to the path in the east: u along the front there)
    e = Z.at(-60.2, 7806.3, -90.0); s = e.small(); gabled(e, -1.65, 1.65, -1.45, 1.45, h - 0.5, h + 2.45, h + 3.4, 0x9ac4dc, 0x3f5a78, 'boards', over=0.35, trim=WHITE); S.solid(-60.2, 7806.3, 0, 1.5, 1.7, h + 3)
    e.box('lamp', -1.0, 1.0, 1.46, 1.5, h + 1.0, h + 2.0, 0xffd8a0, 'bnwet', True); e.box('paint', -1.15, 1.15, 1.46, 1.75, h + 0.88, h + 1.0, WHITE, 'b'); [e.box('paint', u - 0.05, u + 0.05, 1.46, 1.56, h + 1.0, h + 2.05, WHITE, 'b') for u in (-1.0, 0, 1.0)]; s.box('paint', -1.0, 1.0, 1.5, 1.72, h + 0.72, h + 0.9, 0x5a7a9a, ''); [posy(s, (-0.8 + 0.4 * i, 1.64, h + 0.92), 0.2, (0xf0f0f0, 0xf07aa8, 0xf2c82e), 4) for i in range(5)]
    q = Z.at(-59.4, 7803.2, 25.0); y = gy(q); [q.bar('paint', (u, 0, y - 0.2), (u, 0, y + 2.4), 0.1, 0.1, WHITE, 'a') for u in (-1.15, 1.15)]; spindle(q, 'paint', -0.1, 0, y + 2.75, [(1.5, 0.0, 0x2f62b8), (1.4, 0.3, 0x2f62b8), (0.7, 0.5, 0x3f7ad0), (-0.4, 0.45, 0x2f62b8), (-1.5, 0.12, WHITE), (-1.52, 0.0, WHITE)], 8, 0.9); q.box('paint', 0.2, 0.7, -0.9, 0.9, y + 2.8, y + 2.86, WHITE); word(q, 'PILOTTI', -0.05, 0.53, y + 2.62, 0.36, 0xffe04a); word(q.turn((0, 0), 180.0), 'PILOTTI', 0.05, 0.53, y + 2.62, 0.36, 0xffe04a)


def posybed(P, r=0.5, cols=(0xf07aa8, 0xf2c82e, 0xf4f0ea, 0xb06ad0)):
    for i, p in enumerate(P): t = Z.at(*p, 40 * i); posy(t.small(), (0, 0, gy(t) + 0.05), r, cols[i % 2:] + cols[:i % 2], 7)


# ---------------------------------------------------------------- Hypytin
def hypytin():
    """The jump tower: a riveted shaft in blue and white, a ring of orange seats under black sails, a lantern on top."""
    c = (-81.7, 7831.1); t = Z.at(*c, 20.0); f = t.small(); g = 38.62; BL = 0x1f6ac8; S.post(*c, 1.3, g + 12); n = 12; hoop(t, 'floor', 0, 0, 4.3, g + 0.05, 1.0, g + 0.08, 24, (0x3a3c42, 0x34363c)); t.lathe('concrete', 0, 0, [(4.3, g - 0.5), (4.3, g + 0.05)], 0x5a5c62, 24, False)
    t.lathe('paint', 0, 0, [(1.35, g), (1.35, g + 0.3), (1.0, g + 0.34)], 0xd8d8d4, 12, False); top = g + 11.6; k = 9
    for j in range(k):
        y0, y1 = g + 0.3 + (top - g - 0.3) * j / k, g + 0.3 + (top - g - 0.3) * (j + 1) / k
        for i in range(n):
            a, b = TAU * i / n, TAU * (i + 1) / n; q = lambda a, y, r=1.0: (r * math.cos(a), r * math.sin(a), y); m = (a + b) / 2; o = (math.cos(m), math.sin(m), 0); wide = i % 2 == 0; blue = wide and j % 2 == 0
            t.face('paint', [q(a, y0), q(b, y0), q(b, y1), q(a, y1)], BL if blue else 0xeeefec, o)
            if not wide: [disc(f, 'paint', (1.0 * math.cos(m) * 0.985, 1.0 * math.sin(m) * 0.985, y0 + (y1 - y0) * (h + 0.5) / 4), o, 0.04, 0x8a8e94, 4) for h in range(4)]
    for i in range(n // 2): a = TAU * (2 * i - 0.5 + 1) / n; [t.bar('paint', (1.02 * math.cos(b), 1.02 * math.sin(b), g + 0.3), (1.02 * math.cos(b), 1.02 * math.sin(b), top), 0.07, 0.07, 0xd2d4d2, 'az') for b in (TAU * 2 * i / n, TAU * (2 * i + 1) / n)]
    t.lathe('paint', 0, 0, [(1.0, top), (1.35, top + 0.15), (1.35, top + 0.55), (0.95, top + 0.6), (0.95, top + 1.7), (1.15, top + 1.75)], 0xeeefec, 12, False); hoop(t, 'paint', 0, 0, 0.97, top + 0.8, 0.97, top + 1.4, 12, (BL, 0xeeefec)); rail(t, [(1.3 * math.cos(TAU * i / 8), 1.3 * math.sin(TAU * i / 8)) for i in range(8)], 0.7, 0xc8ccd0, 3, 2, y=top + 0.5, close=True)
    t.lathe('paint', 0, 0, [(1.0, top + 1.75), (1.0, top + 1.95)], 0x24262c, 8, False); t.lathe('lamp', 0, 0, [(0.72, top + 1.95), (0.72, top + 3.0)], 0xffe2a0, 8, False); hoop(t, 'paint', 0, 0, 1.25, top + 3.0, 0.4, top + 3.75, 8, (0x7a2a28, 0x26282e)); t.lathe('paint', 0, 0, [(0.4, top + 3.75), (0.42, top + 3.95), (0.0, top + 4.1)], 0x26282e, 8, False); [t.bar('paint', (0.86 * math.cos(TAU * i / 8), 0.86 * math.sin(TAU * i / 8), top + 1.9), (1.0 * math.cos(TAU * i / 8), 1.0 * math.sin(TAU * i / 8), top + 3.05), 0.08, 0.08, 0x26282e, 'az') for i in range(8)]
    # the ring of seats, half way up its shaft, its sails folded up round it
    y = g + 7.9; BK = 0x2a2624; hoop(t, 'paint', 0, 0, 2.55, y, 1.15, y - 0.05, 16, BK); hoop(t, 'paint', 0, 0, 1.2, y - 0.55, 2.55, y, 16, (BK, 0x3a3634)); hoop(t, 'paint', 0, 0, 2.55, y, 2.55, y + 0.16, 16, 0x4a4442)
    for i in range(16):
        a = TAU * i / 16; e = t.turn((0, 0), math.degrees(a)); s = e.small(); e.box('paint', 2.05, 2.5, -0.33, 0.33, y + 0.16, y + 0.36, 0xf0701e, 'b'); e.box('paint', 1.92, 2.06, -0.33, 0.33, y + 0.16, y + 1.12, 0xf0801e, 'b'); s.tube('paint', [(2.0, -0.26, y + 1.0), (2.4, -0.26, y + 0.85), (2.55, 0, y + 0.62), (2.4, 0.26, y + 0.85), (2.0, 0.26, y + 1.0)], 0.035, BLACK, 4); s.bar('paint', (1.15, 0, y - 0.5), (2.5, 0, y - 0.06), 0.06, 0.1, 0x4a4442, 'az')
    for i in range(4):
        a = TAU * (i + 0.5) / 4; e = t.turn((0, 0), math.degrees(a)); B = [(1.15, -0.55, y + 1.2), (2.35, -1.35, y + 2.0), (2.9, 0.0, y + 1.75), (2.35, 1.35, y + 2.0), (1.15, 0.55, y + 1.2)]; C = [(1.12, -0.4, y + 2.3), (1.7, -0.9, y + 3.0), (2.0, 0.0, y + 3.05), (1.7, 0.9, y + 3.0), (1.12, 0.4, y + 2.3)]
        for j in range(4): o = (B[j][0] + B[j + 1][0], (B[j][1] + B[j + 1][1]) * 0.8, 1.2); q = [B[j], B[j + 1], C[j + 1], C[j]]; e.face('paint', q, (0x2c2826, 0x3a3532)[j % 2], o); e.face('paint', q, 0x1e1c1c, tuple(-x for x in o)); e.small().bar('paint', B[j], B[j + 1], 0.06, 0.06, 0x5a5450, 'az')
    bulbring(f, 0, 0, 2.58, y + 0.08, 32, WARM, 0.05); rail(t, [(4.1 * math.cos(RAD(a)), 4.1 * math.sin(RAD(a))) for a in range(200, 531, 30)], 1.05, 0x9aa0a6, 1.5, 2, pick=0.24, y=g)
    e = Z.face_to(-86.8, 7829.0, -95.0, 7826.0); h = gy(e); e.box('paint', -0.85, 0.85, -0.05, 0.05, h + 0.75, h + 2.5, WHITE, ''); [e.box('paint', *q, 0.05, 0.08, *w, BL, 'bn') for q, w in (((-0.85, 0.85), (h + 2.4, h + 2.52)), ((-0.85, 0.85), (h + 0.72, h + 0.84)), ((-0.85, -0.74), (h + 0.75, h + 2.5)), ((0.74, 0.85), (h + 0.75, h + 2.5)))]; word(e, 'HYPYTIN', 0, 0.07, h + 1.95, 0.27, BL, False); [e.small().box('paint', -0.6, 0.6 - 0.25 * (i % 2), 0.05, 0.06, h + 1.7 - 0.14 * i, h + 1.75 - 0.14 * i, 0x8a9ab0, 'bn') for i in range(5)]; [e.bar('paint', (u, 0, h - 0.2), (u, 0, h + 0.8), 0.1, 0.1, BL, 'a') for u in (-0.7, 0.7)]


# ---------------------------------------------------------------- the sea world
def seaworld():
    """Two drums side by side, the taller of black ribs, the wider of glass over a white ring; a terrace, round benches, letters in blue light."""
    A, a_r, a_y = (-66.5, 7840.0), 11.0, 46.0; B, b_r, b_y = (-78.5, 7843.0), 8.0, 46.5; t = Z.at(*A); f = t.small(); s_ = Z.at(*B); sf = s_.small(); inA = lambda x, z, m=0.0: math.dist((x, z), A) < a_r - m; inB = lambda x, z: math.dist((x, z), B) < b_r
    on = lambda c, r, a: (c[0] + r * math.cos(RAD(a)), c[1] + r * math.sin(RAD(a))); GL, PALE, DARK = 0x5a8a86, 0xb8bab6, 0x24262a
    for i in range(60):
        a, b = 6 * i, 6 * (i + 1); m = a + 3; p = on(A, a_r, m); o = (math.cos(RAD(m)), math.sin(RAD(m)), 0); g = min(G(*on(A, a_r + 0.2, x)) for x in (a, m, b)) - 0.4
        if inB(*p): continue
        q = lambda y0, y1, r=a_r, A_=a, B_=b: [(r * math.cos(RAD(A_)), r * math.sin(RAD(A_)), y0), (r * math.cos(RAD(B_)), r * math.sin(RAD(B_)), y0), (r * math.cos(RAD(B_)), r * math.sin(RAD(B_)), y1), (r * math.cos(RAD(A_)), r * math.sin(RAD(A_)), y1)]; ring = 210 <= m <= 315; glass = 168 <= m <= 330
        y0 = 41.0 if ring else g
        if glass:
            f0 = max(y0, 41.0) if ring else gy(t, *(a_r * c for c in o[:2])) + 0.5
            if not ring: t.face('plaster', q(g, f0), 0x8a8c8a, o)
            t.face('glass', q(f0, 43.4), GL, o); t.face('paint', q(43.4, 43.75, a_r + 0.05), 0xdedfdb, o); t.face('glass', q(43.75, 45.5), GL, o); t.face('paint', q(45.5, a_y + 0.3, a_r + 0.05), 0xdedfdb, o); t.bar('paint', (*(a_r * 1.004 * math.cos(RAD(a)) if j == 0 else a_r * 1.004 * math.sin(RAD(a)) for j in (0, 1)), f0), (a_r * 1.004 * math.cos(RAD(a)), a_r * 1.004 * math.sin(RAD(a)), 45.5), 0.09, 0.12, 0x3a3e42, 'az')
        else: t.face('panels', q(g, 45.6), PALE, o); t.face('paint', q(45.6, a_y + 0.3, a_r + 0.05), 0xdedfdb, o)
    disc_ = lambda e, r, y, col, n=40: e.face('concrete', [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), y) for i in range(n)], col, (0, 0, 1)); disc_(t, 7.5, a_y + 0.12, 0x5e6266); hoop(t, 'concrete', 0, 0, a_r - 0.2, a_y, 7.5, a_y + 0.12, 40, (0x565a5e, 0x595d61)); hoop(t, 'paint', 0, 0, a_r + 0.05, a_y + 0.3, a_r - 0.2, a_y + 0.3, 60, 0xdedfdb); hoop(t, 'paint', 0, 0, a_r - 0.2, a_y, a_r - 0.2, a_y + 0.3, 60, 0xaaaca8, inside=True)
    [t.lathe('paint', u, v, [(0.32, a_y), (0.32, a_y + 0.55), (0.42, a_y + 0.6), (0.0, a_y + 0.75)], 0xe2e4e2, 8, False) for u, v in ((-1.2, 0.0), (1.2, -1.0))]
    # the lower white ring to the north, its row of rooflights
    r = 13.4; ym = 41.0; n = 21; A0, A1 = 210.0, 315.0
    for i in range(n):
        a, b = A0 + (A1 - A0) * i / n, A0 + (A1 - A0) * (i + 1) / n; m = (a + b) / 2; o = (math.cos(RAD(m)), math.sin(RAD(m)), 0); p0, p1 = on((0, 0), r, b), on((0, 0), r, a); g = min(gy(t, *p0), gy(t, *p1)) - 0.4
        W = t.front(p0, p1, ym + 0.3, g, 0xc9cbc8, part='plaster', proud=0.0, yg=lambda s, u=g + 0.4: u, seed=i); l = math.dist(p0, p1)
        if i in (3, 4): W.door(l / 2, 1.7, g + 0.4, g + 2.9, col=0x2f3a40, leaves=2, kind='glass', steps=0)
        elif i % 3 != 2: W.win(l / 2, 1.5, g + 1.3, ym - 0.6, (1, 2), frame=0x3a3e42, curtain=False, lit=False, depth=0.12)
        done(W); t.face('paint', [(*p0, ym + 0.3), (*p1, ym + 0.3), (p1[0] * 0.985, p1[1] * 0.985, ym + 0.3), (p0[0] * 0.985, p0[1] * 0.985, ym + 0.3)], 0xdedfdb, (0, 0, 1)); q = [(c * k, d * k) for (c, d), k in ((p0, 0.985), (p1, 0.985), (p1, a_r / r), (p0, a_r / r))]; t.face('concrete', [(*x, ym + 0.05) for x in q], 0x54585c, (0, 0, 1))
        if i % 1 == 0 and 0 < i < n - 1: e = t.turn(((r - 1.05) * o[0], (r - 1.05) * o[1]), m); e.box('paint', -0.35, 0.35, -0.35, 0.35, ym, ym + 0.42, 0xd8dcda, 'bt'); e.face('lamp', [(-0.35, -0.35, ym + 0.42), (0.35, -0.35, ym + 0.42), (0.35, 0.35, ym + 0.42), (-0.35, 0.35, ym + 0.42)], 0xc8e4e8, (0, 0, 1), True)
    for a, s in ((A0, -1), (A1, 1)): p, q = on((0, 0), r, a), on((0, 0), a_r, a); g = min(gy(t, *p), gy(t, *q)) - 0.4; t.face('plaster', [(*p, g), (*q, g), (*q, ym + 0.3), (*p, ym + 0.3)], 0xb8bab6, (-s * math.sin(RAD(a)), s * math.cos(RAD(a)), 0))
    # the black drum: ribs, one low band of glass to the west
    for i in range(72):
        a, b = 5 * i, 5 * (i + 1); m = a + 2.5; p = on(B, b_r, m); o = (math.cos(RAD(m)), math.sin(RAD(m)), 0); q = lambda y0, y1, r=b_r, a=a, b=b: [(r * math.cos(RAD(a)), r * math.sin(RAD(a)), y0), (r * math.cos(RAD(b)), r * math.sin(RAD(b)), y0), (r * math.cos(RAD(b)), r * math.sin(RAD(b)), y1), (r * math.cos(RAD(a)), r * math.sin(RAD(a)), y1)]
        if inA(*p, 0.1): s_.face('paint', q(a_y, b_y + 0.2), DARK, o); continue
        g = min(G(*on(B, b_r, x)) for x in (a, b)) - 0.4; gl = 118 <= m <= 215; h = 40.7
        if gl and not 178 <= m <= 196: s_.face('paint', q(g, h), DARK, o); s_.face('glass', q(h, h + 1.5), 0x3a4a4c, o); s_.face('paint', q(h + 1.5, b_y + 0.2), DARK, o); s_.bar('paint', (*on((0, 0), b_r * 1.003, a), h), (*on((0, 0), b_r * 1.003, a), h + 1.5), 0.06, 0.08, 0x17181b, 'az') if i % 2 == 0 else None
        else: s_.face('paint', q(g, b_y + 0.2), DARK, o)
        for k in range(3): e = on((0, 0), b_r + 0.03, a + 5 * (k + 0.5) / 3); [sf.bar('paint', (*e, y0), (*e, y1), 0.07, 0.09, 0x33363b, 'az') for y0, y1 in (((g + 0.3, h - 0.02), (h + 1.52, b_y + 0.2)) if gl and not 178 <= m <= 196 else ((g + 0.3, b_y + 0.2),))]
    disc_(s_, b_r - 0.02, b_y, 0x54585c); hoop(s_, 'paint', 0, 0, b_r + 0.04, b_y + 0.2, b_r - 0.15, b_y + 0.2, 48, 0x3a3e42); hoop(s_, 'paint', 0, 0, b_r - 0.15, b_y, b_r - 0.15, b_y + 0.2, 48, 0x2a2c30, inside=True)
    e = Z.at(-81.0, 7846.5, -6.0); e.box('metal', -3.0, 3.0, -1.2, 1.2, b_y + 0.3, b_y + 1.7, 0x9a9ea0, 'b'); [disc(e, 'paint', (u, v, b_y + 1.72), (0, 0, 1), 0.42, 0x2c2e32, 10) for u in (-2.2, -0.75, 0.75, 2.2) for v in (-0.55, 0.55)]; [s_.lathe('paint', u, v, [(0.2, b_y), (0.2, b_y + 0.7), (0.0, b_y + 0.8)], 0xdcdedc, 7, False) for u, v in ((-1.0, -2.2), (2.2, 5.0), (-3.6, -2.0))]
    # its door to the park in the west, the name over it on dark boards among bubbles
    e = Z.at(*on(B, b_r - 0.1, 187.0), 97.0); s = e.small(); g = 39.98; e.box('paint', -1.75, 1.75, 0, 0.4, g - 0.3, g + 2.95, 0x15161a, 'bn'); e.box('glass', -1.45, 1.45, 0.4, 0.43, g + 0.02, g + 2.5, 0x6a9a9a, 'bnwet'); [e.box('paint', u - 0.05, u + 0.05, 0.4, 0.48, g, g + 2.55, 0x3a4a52, 'b') for u in (-1.45, -0.73, 0, 0.73, 1.45)]; e.box('paint', -1.5, 1.5, 0.4, 0.5, g + 2.45, g + 2.58, 0x3a4a52, '')
    y = g + 3.5; e.box('boards', -4.2, 4.2, 0.35, 0.55, y - 0.35, y + 1.35, 0x1c3a4a, ''); word(e, 'MERIMAAILMA', 0, 0.58, y + 0.12, 0.78, 0x58c8f8); [disc(s, 'lamp', (u, 0.57, y + h), (0, 1, 0), q, 0x8ae0f8, 9, True) or disc(s, 'paint', (u, 0.58, y + h), (0, 1, 0), q * 0.72, 0x1c3a4a, 9) for u, h, q in ((-3.9, 0.9, 0.16), (-3.6, 1.12, 0.09), (3.85, 0.95, 0.17), (3.55, 1.15, 0.1), (-3.95, 0.25, 0.1), (3.95, 0.2, 0.11), (-3.0, 1.1, 0.07), (3.1, 1.16, 0.07))]
    for i in range(3): u = (-3.4, 3.4, 0)[i]; s.tube('paint', [(u, 0.2, y + 1.0), (u, 0.4, y + 1.3)], 0.03, 0x2a2c30, 4)
    [e.bar('paint', (u, 0.1, g + 2.9), (u, 0.45, y), 0.1, 0.1, 0x15161a, 'az') for u in (-2.6, 2.6)]
    # a fish of tin over the ring, seen from the stage's yard
    e = Z.at(*on(A, a_r + 0.25, 232.0), 142.0); y = 43.6; X = [(1.7, 0.0), (1.0, 0.62), (0.0, 0.78), (-0.9, 0.42), (-1.35, 0.12), (-2.0, 0.6), (-1.85, 0.0), (-2.0, -0.6), (-1.35, -0.12), (-0.9, -0.42), (0.0, -0.7), (1.0, -0.55)]; [e.face('paint', [(*[X[i][0]], 0.3, y + X[i][1]), (X[j][0], 0.3, y + X[j][1]), (0.0 if abs(X[i][0]) < 1.4 and abs(X[j][0]) < 1.4 or X[i][0] > 0 else -1.45, 0.3, y)], (0xf07a3a, 0xf0903a)[i % 2], (0, 1, 0)) for i, j in ((k, (k + 1) % 12) for k in range(12))]; disc(e, 'paint', (1.0, 0.33, y + 0.15), (0, 1, 0), 0.17, WHITE, 8); disc(e, 'paint', (1.03, 0.34, y + 0.15), (0, 1, 0), 0.08, BLACK, 6); [e.box('paint', u - 0.08, u + 0.1, 0.31, 0.32, y - 0.5, y + 0.6, WHITE, 'bnwet') for u in (0.35, -0.55)]
    C_ = [on(A, a_r, a) for a in range(318, 480, 12)]; S.wall(*C_, top=a_y, both=True); C_ = [on(A, r, a) for a in range(210, 316, 7)]; S.wall(on(A, a_r, 208), *C_, on(A, a_r, 317), top=a_y, both=True); S.wall(*[on(B, b_r, a) for a in range(95, 262, 11)], top=b_y, both=True)
    # the terrace on its boards, the two huts
    P = [(-80.5, 7852.6), (-85.8, 7855.9), (-91.3, 7847.6), (-85.2, 7843.8)]; y = max(G(*p) for p in P) + 0.12; slab(T, [L(*p) for p in P], y - 0.5, y, 0x8a7a66, 0x5a5048, None, toppart='boards'); S.slab(P, y); W = front(Z, P[0], P[1], y + 1.3, 0xe4e2dc, 'plaster', foot=min(G(*P[0]), G(*P[1])) - 0.4); done(W); W = front(Z, P[1], P[0], y + 1.3, 0xd8d6d0, 'plaster', 0.18, foot=y - 0.1); done(W); a, b = L(*P[0]), L(*P[1]); T.bar('concrete', (*a, y + 1.33), (*b, y + 1.33), 0.34, 0.08, 0xe8e6e0, ''); S.wall(P[0], P[1], top=y + 1.3, both=True)
    for i, (x, z) in enumerate(((-86.6, 7848.6), (-84.6, 7851.8), (-88.4, 7850.6))): table(x, z, (0x3f9ab8, 0xf0f0ea, 0xf07a3a)[i], y, 4)
    H = [(-87.8, 7854.3), (-90.0, 7855.8), (-88.8, 7857.7), (-86.5, 7856.2)]; walls(Z, [L(*p) for p in H], 41.5, 0xe0dfda, 'boards', roof=0xdadcda, lip=0.12, trim=0xf0f0ec); S.solid(-88.3, 7856.0, -34, 1.35, 1.15, 41.5)
    e = Z.at(-90.2, 7845.4); g = gy(e); e.lathe('boards', 0, 0, [(1.3, g - 0.3), (1.3, g + 2.3)], 0x4a8aa0, 14, False); e.lathe('paint', 0, 0, [(1.65, g + 2.25), (1.65, g + 2.35), (0.3, g + 3.0), (0.0, g + 3.05)], 0x7a7e82, 14, False); S.post(-90.2, 7845.4, 1.35, g + 3); h = e.turn((0, 0), 100.0); h.box('lamp', -0.55, 0.55, 1.2, 1.28, g + 1.05, g + 1.95, 0xffdca0, 'bnwet', True); h.box('paint', -0.7, 0.7, 1.2, 1.55, g + 0.92, g + 1.04, WHITE, 'b')
    # broad round steps up from the yard, boards from them to the door and to the terrace
    c = (-95.0, 7840.0); yt = 39.98; n = 5
    for i in range(n): r0, r1, y = 2.2 + 0.5 * i, 2.7 + 0.5 * i, yt - 0.14 * (i + 1); sector(c, r0 - 0.02, r1, 62, 298, (0xcac7c0, 0xc0bdb6)[i % 2], y, n=18, edge=0x8a8782)
    sector(c, 0.0, 2.2, 0, 360, 0xb0aea8, yt, n=20, edge=0x8a8782); ring = lambda r, A_: [(c[0] + r * math.cos(RAD(a)), c[1] + r * math.sin(RAD(a))) for a in A_]
    for i in range(n): S.slab(ring(2.7 + 0.5 * i, range(62, 299, 18)), yt - 0.14 * (i + 1))                    # (each under the one before it)
    S.slab(ring(2.2, range(0, 360, 24)), yt)
    for P in ([(-94.6, 7838.0), (-86.6, 7838.0), (-86.6, 7841.6), (-94.6, 7841.6)], [(-97.0, 7841.2), (-94.2, 7841.2), (-94.0, 7846.6), (-96.6, 7846.6)], [(-94.2, 7841.6), (-86.4, 7841.6), (-86.0, 7843.6), (-94.0, 7843.0)]): slab(T, [L(*p) for p in P], yt - 0.14, yt, 0x84735e, 0x5a4c40, None, toppart='boards'); S.slab(P, yt); [T.face('boards', [(*L(*a), min(G(*a), G(*b)) - 0.3), (*L(*b), min(G(*a), G(*b)) - 0.3), (*L(*b), yt - 0.14), (*L(*a), yt - 0.14)], 0x4c4036, (a[1] - b[1], b[0] - a[0], 0)) or T.face('boards', [(*L(*a), min(G(*a), G(*b)) - 0.3), (*L(*b), min(G(*a), G(*b)) - 0.3), (*L(*b), yt - 0.14), (*L(*a), yt - 0.14)], 0x4c4036, (b[1] - a[1], a[0] - b[0], 0)) for a, b in zip(P, P[1:] + P[:1])]
    rail(T, [L(*p) for p in ((-93.6, 7838.1), (-86.8, 7838.1))], 1.05, 0x9aa0a6, 1.5, 3, y=yt); rail(T, [L(*p) for p in ((-97.0, 7843.6), (-96.6, 7846.5), (-94.1, 7846.5), (-94.1, 7843.2), (-88.6, 7843.2))], 1.05, 0x9aa0a6, 1.5, 3, y=yt); S.wall((-93.2, 7838.0), (-86.6, 7838.0), top=yt + 1.0, both=True); S.wall((-97.0, 7843.6), (-96.6, 7846.6), (-94.0, 7846.6), (-94.0, 7843.2), (-88.6, 7843.2), top=yt + 1.0, both=True)
    for x, z in ((-92.2, 7836.4), (-99.4, 7846.4), (-94.6, 7833.8), (-100.6, 7844.0)): planter(x, z, 0.55, (0x4ab8e0, 0xf4f4f0, 0xf07a8a))


# ---------------------------------------------------------------- the stage
def estradi():
    """The summer stage: a sharp three-cornered roof tipped up to the yard, its lights on a truss, teal seats in six rows."""
    A, B, C, D = (-87.1, 7804.8), (-78.2, 7799.9), (-71.1, 7806.4), (-75.2, 7815.6); hi, lo, fl = 45.5, 43.2, 40.95; Y = lambda p: hi - (hi - lo) * max(0.0, min(1.0, ((p[0] - A[0]) * 0.672 - (p[1] - A[1]) * 0.741) / 10.0)); c = ((A[0] + D[0]) / 2, (A[1] + D[1]) / 2)
    K = [A, B, C, D]; K3 = [(*L(*p), Y(p)) for p in K]; T.face('metal', [(u, v, y + 0.35) for u, v, y in K3], 0x4e5256, (0, 0, 1)); m = (sum(p[0] for p in K3) / 4, sum(p[1] for p in K3) / 4, sum(p[2] for p in K3) / 4 - 0.02); ceiling(T, K3, m, 0x6a5a60, 0.4, 0.75)
    for (a, p), (b, q) in zip(zip(K, K3), zip(K[1:] + K[:1], K3[1:] + K3[:1])): l = math.dist(a, b); T.face('paint', [p, q, (q[0], q[1], q[2] + 0.36), (p[0], p[1], p[2] + 0.36)], 0x33363b if (a, b) != (D, A) else 0xd8dad8, (b[1] - a[1], -(b[0] - a[0]), 0))
    ins = lambda p, k=0.94: (c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k); I = [ins(p) for p in K]; slab(T, [L(*p) for p in I], fl - 0.2, fl, 0x4a3e38, 0x2c2a2c, None, 'boards', 'boards'); W = front(Z, I[0], I[3], fl, 0x34302f, 'boards'); done(W); hl = math.dist(I[0], I[3]) / 2; t = fr(I[0], I[3]); s = t.small(); bulbs(s, [(-hl + 0.3 + 0.4 * i, 0.03, fl - 0.12) for i in range(int(2 * hl / 0.4))], (0xffd88a, 0xff9ac8), 0.05, (0, 1, 0))
    for a, b, col in ((I[1], I[0], 0xb4aca4), (I[2], I[1], 0xa39b94), (I[3], I[2], 0xb4aca4)):                                  # (its back and sides of boards, inside and out)
        g = min(G(*a), G(*b)) - 0.4; p, q = (*L(*a),), (*L(*b),); l = math.dist(a, b); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l, 0); o = o if (o[0] * (L(*c)[0] - p[0]) + o[1] * (L(*c)[1] - p[1])) < 0 else tuple(-x for x in o); T.face('boards', [(*p, g), (*q, g), (*q, Y(b)), (*p, Y(a))], 0x5e5a56, o); T.face('panels', [(*p, fl), (*q, fl), (*q, Y(b)), (*p, Y(a))], lambda u, v, y, col=col: dim(col, 1.0 if y > fl + 1 else 0.8), tuple(-x for x in o))
    S.wall(I[0], I[1], I[2], I[3], I[0], top=hi, both=True)
    for p in (ins(A, 0.98), ins(D, 0.98)): T.tube('paint', [(*L(*p), G(*p) - 0.3), (*L(*p), hi)], 0.13, 0xc8ccd0, 7)
    # the truss and its lamps, the loudspeakers, a wall of light, drums
    q = t.turn((0, -0.9), 0.0); qs = q.small(); y = hi - 0.75; [q.bar('paint', (-hl + 0.4, v, y + h), (hl - 0.4, v, y + h), 0.07, 0.07, 0x26282c, 'az') for v, h in ((-0.2, 0.0), (0.2, 0.0), (0, 0.36))]; [qs.bar('paint', (-hl + 0.4 + 0.6 * i, (-0.2, 0.2)[i % 2], y), (-hl + 0.7 + 0.6 * i, 0, y + 0.36), 0.04, 0.04, 0x26282c, 'az') for i in range(int((2 * hl - 0.8) / 0.6))]
    for i in range(9): u = -hl + 1.2 + (2 * hl - 2.4) * i / 8; col = (0xff6ab0, 0x6ac8ff, 0xffd060, 0xb080ff)[i % 4]; q.lathe('paint', u, 0, [(0.12, y - 0.5), (0.17, y - 0.42), (0.17, y - 0.08)], 0x1c1e22, 7, False); disc(q, 'lamp', (u, 0, y - 0.51), (0, -0.3, -1), 0.16, col, 7, True); disc(q, 'lamp', (u, 0.14, y - 0.4), (0, 1, -0.6), 0.13, col, 6, True)
    for u in (-hl + 2.6, hl - 2.6): [q.box('paint', u - 0.36, u + 0.36, 0.25 - 0.05 * j, 0.7 - 0.05 * j, y - 0.45 - 0.36 * j, y - 0.12 - 0.36 * j, 0xe2e2de, '') for j in range(3)]
    for u in (-hl + 0.9, hl - 0.9): q.box('paint', u - 0.42, u + 0.42, -0.4, 0.4, fl, fl + 1.5, 0x1e2024, 'b'); [disc(qs, 'paint', (u, 0.42, fl + h), (0, 1, 0), r, 0x3a3c42, 9) for h, r in ((0.45, 0.3), (1.1, 0.26))]
    q = t.turn((0.6, -5.6), 0.0); q.box('paint', -2.6, 2.6, -0.12, 0.0, fl + 0.9, fl + 3.1, 0x1a1c20, 'b')
    for i in range(12):
        for j in range(6): u0, y0 = -2.5 + 5.0 * i / 12, fl + 1.0 + 2.0 * j / 6; f_ = 0.5 + 0.5 * math.sin(i * 0.55 + j * 0.8); q.face('lamp', [(u0, 0.02, y0), (u0 + 5.0 / 12, 0.02, y0), (u0 + 5.0 / 12, 0.02, y0 + 1 / 3), (u0, 0.02, y0 + 1 / 3)], mixed(mixed(0x8a3ac8, 0xff7ab0, f_), 0xffc87a, j / 9), (0, 1, 0), True)
    word(q, 'LINNANMÄKI', 0, 0.05, fl + 1.75, 0.52, 0xfff4d8); q = t.turn((0.6, -4.0), 0.0).small(); [q.lathe('paint', u, v, [(r, fl + h0), (r, fl + h1), (0.0, fl + h1 + 0.01)], (0xd8443c, 0xc8ccd0, 0xd8443c, 0xd8443c, 0xe8c04a)[i], 10, False) for i, (u, v, r, h0, h1) in enumerate(((0, 0, 0.3, 0.1, 0.62), (0.42, -0.1, 0.18, 0.5, 0.65), (-0.4, 0.05, 0.22, 0.3, 0.7), (-0.15, -0.35, 0.16, 0.65, 0.85), (0.75, 0.1, 0.24, 0.95, 0.97)))]; [q.tube('paint', [(u, 1.6, fl), (u, 1.6, fl + 1.35), (u, 1.9, fl + 1.5)], 0.02, 0x2a2c30, 4) for u in (-1.6, 1.4)]
    H = [(-71.1, 7806.4), (-78.2, 7799.9), (-72.6, 7796.9), (-68.6, 7800.8), (-70.7, 7805.7)]; walls(Z, [L(*p) for p in H], 42.4, 0x5c5a5a, 'boards', roof=0x54585c, lip=0.2, trim=0x3a3c40); S.wall(*H, H[0], top=42.4, both=True)
    # the rows of seats on the slope before it
    e = Z.at(-94.4, 7811.2, -35.0); s = e.small(); TL = 0x1f8a80
    for j in range(6):
        v = 2.0 - 0.82 * j; y = max(gy(e, u, v) for u in (-6, -3, 0, 3, 6)) + 0.12; y = max(y, 39.6 + 0.2 * j); e.box('boards', -6.2, 6.2, v - 0.41, v + 0.41, y - 0.9, y, 0x8a7f72, 'bn'); e.box('paint', -6.0, 6.0, v - 0.3, v - 0.05, y + 0.36, y + 0.42, dim(TL, 0.8), 'b')
        for i in range(21): u = -5.75 + 0.575 * i; s.box('paint', u - 0.23, u + 0.23, v - 0.3, v + 0.12, y + 0.4, y + 0.47, TL, 'b'); s.face('paint', [(u - 0.23, v - 0.28, y + 0.45), (u + 0.23, v - 0.28, y + 0.45), (u + 0.22, v - 0.4, y + 0.86), (u - 0.22, v - 0.4, y + 0.86)], mixed(TL, WHITE, 0.08), (0, 1, 0.3)); s.face('paint', [(u - 0.23, v - 0.3, y + 0.45), (u + 0.23, v - 0.3, y + 0.45), (u + 0.22, v - 0.42, y + 0.86), (u - 0.22, v - 0.42, y + 0.86)], dim(TL, 0.75), (0, -1, -0.3))
    S.solid(-94.4, 7811.2, -35.0, 6.2, 2.6, 41.4); rail(e, [(-6.4, 2.4), (-6.4, -2.6), (6.4, -2.6), (6.4, 2.4)], 1.1, 0x5a5e64, 1.7, 2, y=40.7)
    for x, z in ((-89.4, 7812.4), (-83.6, 7818.0), (-100.4, 7818.6)): planter(x, z, 0.6, (0xf07aa8, 0xf4f0ea, 0xb06ad0))
    e = Z.face_to(-88.2, 7808.0, -96.0, 7820.0); y = gy(e); e.box('paint', -1.1, 1.1, -0.06, 0.06, y + 1.0, y + 2.3, 0x2a3a8a, ''); word(e, 'ESTRADI', 0, 0.08, y + 1.45, 0.38, 0xffe08a, both=True); [e.bar('paint', (u, 0, y - 0.2), (u, 0, y + 2.4), 0.09, 0.09, 0x26282c, 'a') for u in (-1.1, 1.1)]


# ---------------------------------------------------------------- Keikutin
STRAW = (0xc8893e, 0xa86a2a, 0xd89c50)


def scallop(t, u0, u1, v, y, col, d=0.22, w=0.36, out=1, berry=True):
    """A board cut in waves under an eave, strawberries painted on it."""
    n = max(1, round((u1 - u0) / w)); w = (u1 - u0) / n; t.box('paint', u0, u1, v - 0.03, v + 0.03, y, y + 0.12, col, ''); s = t.small()
    for i in range(n):
        u = u0 + w * (i + 0.5); disc(t, 'paint', (u, v + 0.031 * out, y), (0, out, 0), w * 0.52, col, 10); disc(t, 'paint', (u, v - 0.031 * out, y), (0, -out, 0), w * 0.52, dim(col, 0.8), 8)
        if berry and i % 2 == 0: strawberry(s, u, v + 0.045 * out, y + 0.01, w * 0.3, out)


def daisy(s, u, v, y, r, out=1, col=WHITE, n=7):
    for i in range(n): a = TAU * i / n; disc(s, 'paint', (u + r * 0.62 * math.cos(a), v + 0.004 * (i % 2) * out, y + r * 0.62 * math.sin(a)), (0, out, 0), r * 0.36, col, 6)
    disc(s, 'paint', (u, v + 0.012 * out, y), (0, out, 0), r * 0.36, YELLOW, 7)


def strawberry(s, u, v, y, r, out=1):
    s.face('paint', [(u - r * 0.75, v, y + r * 0.45), (u + r * 0.75, v, y + r * 0.45), (u + r * 0.55, v, y - r * 0.3), (u, v, y - r), (u - r * 0.55, v, y - r * 0.3)], 0xd82a34, (0, out, 0)); disc(s, 'paint', (u, v + 0.006 * out, y + r * 0.55), (0, out, 0), r * 0.6, 0x3a8a3a, 5, False, 0, 0.45)


def keikutin():
    """A plaited basket of seats that rocks along its curved rails, a strawberry-pink hut, lamps like flowers, a bed of painted garden tools."""
    c = (-22.3, 7786.7); t = Z.at(*c, 76.0); f = t.small(); g = max(gy(t, u, 0) for u in (-8, -4, 0, 4, 8)) + 0.12; BR, GRN, POST = 0x5c4030, 0x3f7a3a, 0xe6d2a0
    # its bed: a wide trough of brown boards that bends up at both ends, two green rails in it
    n = 16; Y = lambda u: g + 0.42 + 0.028 * u * u; U = [-8.6 + 17.2 * i / n for i in range(n + 1)]
    for a, b in zip(U, U[1:]):
        for w in (-1, 1): t.face('boards', [(a, w * 1.35, g - 0.9), (b, w * 1.35, g - 0.9), (b, w * 1.35, Y(b)), (a, w * 1.35, Y(a))], BR, (0, w, 0)); t.bar('paint', (a, w * 0.85, Y(a) + 0.09), (b, w * 0.85, Y(b) + 0.09), 0.14, 0.18, GRN, 'az'); f.bar('paint', (a, w * 1.38, Y(a) + 0.02), (b, w * 1.38, Y(b) + 0.02), 0.1, 0.1, 0x3f6a44, 'az')
        t.face('boards', [(a, -1.35, Y(a)), (b, -1.35, Y(b)), (b, 1.35, Y(b)), (a, 1.35, Y(a))], 0x4a362a, (0, 0, 1))
    for w in (-1, 1): t.face('boards', [(w * 8.6, -1.35, g - 0.9), (w * 8.6, 1.35, g - 0.9), (w * 8.6, 1.35, Y(8.6)), (w * 8.6, -1.35, Y(8.6))], BR, (w, 0, 0))
    S.solid(*c, 76.0, 8.6, 1.45, g + 3)
    # the basket
    m = 14; hl = 3.75; wd = lambda u: 1.12 * (1 - abs(u / hl) ** 4.5 * 0.55); lo = lambda u: g + 0.72 + 0.05 * u * u; hi = lambda u: g + 1.62 + 0.055 * u * u; X = [-hl + 2 * hl * i / m for i in range(m + 1)]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for w in (-1, 1):
            for j in range(4): p = lambda u, k: (u, w * (wd(u) * (0.82 + 0.18 * math.sin(k * 1.4))), lo(u) + (hi(u) - lo(u)) * k); t.face('paint', [p(a, j / 4), p(b, j / 4), p(b, (j + 1) / 4), p(a, (j + 1) / 4)], STRAW[(i + j) % 2] if (i + j) % 4 else STRAW[2], (0, w, 0.1))
        t.face('paint', [(a, -wd(a) * 0.82, lo(a)), (b, -wd(b) * 0.82, lo(b)), (b, wd(b) * 0.82, lo(b)), (a, wd(a) * 0.82, lo(a))], 0x7a4e24, (0, 0, -1)); t.face('paint', [(a, -wd(a) * 0.9, lo(a) + 0.3), (b, -wd(b) * 0.9, lo(b) + 0.3), (b, wd(b) * 0.9, lo(b) + 0.3), (a, wd(a) * 0.9, lo(a) + 0.3)], 0x8a5a2c, (0, 0, 1))
    for w in (-1, 1): p = lambda v, k: (w * hl, v, lo(hl) + (hi(hl) - lo(hl)) * k); [t.face('paint', [p(v0, j / 4), p(v1, j / 4), p(v1, (j + 1) / 4), p(v0, (j + 1) / 4)], STRAW[(j + q) % 2], (w, 0, 0)) for j in range(4) for q, (v0, v1) in enumerate(((-0.5, -0.17), (-0.17, 0.17), (0.17, 0.5)))]
    N = 40; rim = [(hl * math.copysign(abs(math.cos(TAU * i / N)) ** 0.55, math.cos(TAU * i / N)), 0, 0) for i in range(N + 1)]; rim = [(u, 1.14 * math.copysign(min(1.0, abs(math.sin(TAU * i / N)) ** 0.6), math.sin(TAU * i / N)) if i % (N // 2) else 0.0, hi(u) + 0.02) for i, (u, _, _) in enumerate(rim)]; twist(t, rim, 0.13, STRAW, 6); twist(t, [(u * 1.0, v * 0.93, y - 0.62) for u, v, y in rim], 0.1, STRAW, 5)
    for k in range(6): u = -2.75 + 1.1 * k; t.box('paint', u - 0.12, u + 0.02, -0.95, 0.95, lo(u) + 0.3, hi(u) + 0.35, STRAW[k % 2], 'b'); t.box('paint', u + 0.02, u + 0.45, -0.95, 0.95, lo(u) + 0.3, lo(u) + 0.72, 0x9a6a34, 'b'); f.tube('paint', [(u + 0.2, -0.95, hi(u) + 0.1), (u + 0.55, -0.8, hi(u) + 0.32), (u + 0.55, 0.8, hi(u) + 0.32), (u + 0.2, 0.95, hi(u) + 0.1)], 0.03, 0x3a3630, 4)
    twist(t, [(0.95 * math.cos(TAU / 2 * i / 14), 0, g + 1.9 + (1.7 if 0 < i < 14 else 1.7) * math.sin(TAU / 2 * i / 14) ** 0.8) for i in range(15)], 0.17, STRAW, 7); [twist(t, [(w * 0.95, 0, g + 1.2 + 0.18 * i) for i in range(5)], 0.17, STRAW, 7) for w in (-1, 1)]
    # the fence: green bars bent at their tops between cream posts, daisies on some
    K = [(-26.6, 7780.0), (-25.2, 7786.6), (-24.2, 7792.6), (-22.6, 7798.4), (-18.4, 7798.4), (-17.9, 7794.4)]
    for a, b in zip(K, K[1:]):
        l = math.dist(a, b); q = round(l / 2.2); e = fr(a, b); s = e.small()
        for i in range(q + 1): u = -l / 2 + l * i / q; y = gy(e, u, 0); e.bar('wood', (u, 0, y - 0.2), (u, 0, y + 1.25), 0.13, 0.13, POST, 'a')
        for i in range(round(l / 0.17)):
            u = -l / 2 + 0.17 * (i + 0.5); y = gy(e, u, 0); s.bar('paint', (u, 0, y + 0.12), (u, 0, y + 0.95 + 0.07 * (i % 2)), 0.03, 0.03, 0x58b844, 'az')
            if i % 13 == 6: daisy(s, u, 0.03, y + 0.98, 0.14)
        [s.bar('paint', (-l / 2 + l * i / q, 0, gy(e, -l / 2 + l * i / q, 0) + h), (-l / 2 + l * (i + 1) / q, 0, gy(e, -l / 2 + l * (i + 1) / q, 0) + h), 0.05, 0.05, 0x58b844, 'az') for i in range(q) for h in (0.12, 0.9)]
    S.wall(*K, top=35.4, both=True)
    # the pink hut under its shingles, the name on a wavy board
    k = (-28.0, 7798.6); e = Z.face_to(*k, -33.0, 7796.0); s = e.small(); h = gy(e); PNK = 0xe8667a; gabled(e, -2.1, 2.1, -1.6, 1.6, h - 0.6, h + 2.5, h + 3.7, PNK, 0xa85a38, 'boards', 'pantiles', over=0.5, trim=POST); S.solid(*k, math.degrees(e.a), 2.1, 1.6, h + 3); scallop(e, -2.5, 2.5, 2.12, h + 2.12, 0xf2e2b4); scallop(e.turn((0, 0), 180.0), -2.5, 2.5, 2.12, h + 2.12, 0xf2e2b4)
    [e.bar('wood', (u, 1.62, h - 0.2), (u, 1.62, h + 2.4), 0.2, 0.1, POST, 'a') for u in (-2.05, 2.05)]; e.box('wood', -1.45, -0.35, 1.6, 1.68, h, h + 2.15, POST, 'bn'); e.box('glass', -1.3, -0.5, 1.68, 1.7, h + 0.25, h + 2.0, 0x4a5a48, 'bnwet'); e.box('paint', -0.94, -0.86, 1.7, 1.73, h + 0.2, h + 2.05, 0x5a7a4a, 'bn'); e.box('wood', 0.25, 1.55, 1.6, 1.7, h + 0.95, h + 2.0, POST, 'bn'); e.box('lamp', 0.37, 1.43, 1.7, 1.72, h + 1.07, h + 1.88, 0xffd894, 'bnwet', True); [strawberry(s, u, 1.7, h + y, 0.2) for u, y in ((-2.05, 1.5), (2.05, 1.2), (2.05, 0.4))]
    q = e.turn((0, 2.35), 0.0); y = h + 2.75; w_ = [(-2.0 + 4.0 * i / 16) for i in range(17)]; wv = lambda u: 0.13 * math.sin(u * 2.1); [q.face('paint', [(a, 0, y - 0.35 + wv(a)), (b, 0, y - 0.35 + wv(b)), (b, 0, y + 0.42 + wv(b)), (a, 0, y + 0.42 + wv(a))], 0xf4e6bc, (0, o, 0)) for a, b in zip(w_, w_[1:]) for o in (1, -1)]
    for i, ch in enumerate('KEIKUTIN'): u = -1.45 + 0.415 * i; word(q, ch, u, 0.03, y - 0.2 + wv(u), 0.45, 0x1f6a3a, False)
    strawberry(q, 0.25, 0.04, y + 0.5, 0.26); daisy(q, -1.95, 0.05, y - 0.1, 0.36, n=8); q.small().lathe('lamp', 1.3, -0.35, [(0.1, y - 0.75), (0.1, y - 0.5)], 0xffdc98, 6, False)
    k = (-29.6, 7783.2); e = Z.at(*k, 70.0); h = gy(e); gabled(e, -2.1, 2.1, -1.7, 1.7, h - 0.5, h + 2.3, h + 3.3, 0x8a4a34, 0x6a5044, 'boards', 'pantiles', over=0.35, trim=POST); S.solid(*k, 70.0, 2.1, 1.7, h + 3); e = e.turn((0, 0), 90.0) if False else e; e.box('paint', -0.5, 0.5, 1.7, 1.74, h - 0.1, h + 2.0, 0x4a7a44, 'bn'); scallop(e, -2.4, 2.4, 2.07, h + 1.98, 0xf2e2b4, berry=False)
    k = (-17.0, 7790.6); e = Z.at(*k); h = max(gy(e), 33.3); e.lathe('boards', 0, 0, [(1.35, h - 2.0), (1.35, h + 2.3)], 0x7a2428, 6, False); e.lathe('pantiles', 0, 0, [(1.8, h + 2.2), (0.12, h + 3.9)], 0x5a5e64, 6, False); e.lathe('paint', 0, 0, [(0.12, h + 3.85), (0.16, h + 4.1), (0.0, h + 4.25)], 0x3a3c40, 6, False); S.post(*k, 1.4, h + 3)
    # the lamps like flowers, the round bed of stones with its tools
    for x, z, a in ((-26.9, 7788.4, 200), (-31.6, 7796.6, 20), (-34.6, 7789.8, 320), (-24.4, 7800.4, 120)):
        e = Z.at(x, z, a); s = e.small(); h = gy(e); e.box('wood', -0.13, 0.13, -0.13, 0.13, h - 0.3, h + 0.7, POST, 'b'); e.bar('wood', (0, 0, h + 0.6), (0, 0, h + 4.1), 0.15, 0.15, POST, 'a'); e.tube('paint', [(0, 0, h + 3.5), (0.4, 0, h + 3.85), (0.75, 0, h + 3.7)], 0.03, 0x2f8a4a, 5); [daisy(e, 0, 0.12 * o, h + 4.15, 0.46, o, 0xf4e6bc, 8) for o in (1, -1)]; blob(e, 'lamp', (0, 0.22, h + 4.12), (0.15, 0.15, 0.17), 0xffe2a4, 7, 4); hoop(e, 'paint', 0.78, 0, 0.36, h + 3.5, 0.08, h + 3.62, 8, 0xf2e6c0); e.lathe('lamp', 0.78, 0, [(0.0, h + 3.12), (0.11, h + 3.2), (0.11, h + 3.5)], 0xffe2a4, 7, False); S.post(x, z, 0.16, h + 4)
    k = (-29.4, 7791.8); e = Z.at(*k); s = e.small(); h = gy(e); n = 14
    for i in range(n):
        for j in range(2): a = TAU * (i + 0.5 * j) / n; blob(e if j else s, 'stone', (1.5 * math.cos(a), 1.5 * math.sin(a), h + 0.12 + 0.36 * j), (0.36, 0.36, 0.25), (0x9a928c, 0x8a7a72, 0xa09a94)[(i + j) % 3], 6, 3, squash=0.7)
    e.lathe('lawn', 0, 0, [(1.35, h + 0.45), (0.0, h + 0.75)], 0x4a4230, 12, False); [posy(s, (0.95 * math.cos(2.4 * i), 0.95 * math.sin(2.4 * i), h + 0.55), 0.34, ((0xd83a40, 0x5a9a3a), (0xc83a34,), (0xf0ece0, 0xf2c82e))[i % 3], 5, 0x5a9a3c) for i in range(6)]; S.post(*k, 1.75, h + 1)
    for i, col in enumerate(((0xd8302c, YELLOW), (0x2f6ac0, YELLOW), (0xf2c22c, 0x2f6ac0), (0x4a9a4a, 0xd8302c), (0xd8302c, 0x2f6ac0))): a = TAU * i / 5 + 0.3; p, q = (0.62 * math.cos(a), 0.62 * math.sin(a), h + 0.5), (-0.12 * math.cos(a), -0.12 * math.sin(a), h + 2.6); [e.tube('paint', [tuple(x + (y - x) * j / 6 for x, y in zip(p, q)), tuple(x + (y - x) * (j + 1) / 6 for x, y in zip(p, q))], 0.055, col[j % 2], 5) for j in range(6)]
    y = h + 2.75; b = e.turn((0, 0), 25.0); [b.face('paint', [(-0.75, 0.02 * o, y), (0.25, 0.02 * o, y + 0.1), (0.25, 0.02 * o, y + 0.6), (-0.75, 0.02 * o, y + 0.35)], 0xd8302c, (0, o, 0)) for o in (1, -1)]; b.tube('paint', [(0.25, 0, y + 0.55), (0.55, 0, y + 0.62), (0.75, 0, y + 0.5), (0.7, 0, y + 0.15), (0.45, 0, y + 0.05), (0.25, 0, y + 0.15)], 0.06, 0x2f62b8, 5); [b.tube('paint', [(-0.5 + 0.16 * i, 0, y + 0.4), (-0.52 + 0.18 * i, 0.03, y + 0.85), (-0.48 + 0.15 * i, 0, y + 1.15)], 0.022, 0xc8b890, 3) for i in range(3)]


# ---------------------------------------------------------------- Huristin
def huristin():
    """An old cream and blue bus swinging on two blue arms before a wall of painted vegetables."""
    c = (-29.1, 7804.7); t = Z.at(*c, -51.5); f = t.small(); g = max(gy(t, u, v) for u in (-3, 0, 3) for v in (-1, 1)); CR, BL, ORG, DK = 0xf0e6c4, 0x2f72c8, 0xe88a3c, 0x23408a; y = g + 0.55; hl, w = 3.3, 1.13; Yw, Yr = y + 1.15, y + 2.35
    S.solid(*c, -51.5, 3.6, 1.25, g + 3)
    # its body: blue below, a wave of orange, cream above, open sides between the posts
    t.box('paint', -hl, hl - 0.25, -w, w, y, y + 0.72, BL, 't'); t.box('paint', -hl - 0.02, hl - 0.25, -w - 0.015, w + 0.015, y + 0.72, y + 0.88, ORG, 'bt'); t.box('paint', -hl, hl - 0.25, -w, w, y + 0.88, Yw, CR, 'bt'); t.face('paint', [(-hl, -w, y + 0.4), (hl, -w, y + 0.4), (hl, w, y + 0.4), (-hl, w, y + 0.4)], 0x5a5248, (0, 0, 1))
    for k in (-1, 1):
        [t.bar('paint', (u, k * (w - 0.05), Yw), (u, k * (w - 0.08), Yr), 0.11, 0.09, CR, 'az') for u in (-hl + 0.08, -2.2, -1.1, 0.0, 1.1, 2.15, hl - 0.4)]
        for u in (-2.1, 2.15):                                                              # (the wheels in their arches)
            disc(t, 'paint', (u, k * (w + 0.012), y + 0.08), (0, k, 0), 0.52, 0x1f3f86, 14); disc(t, 'paint', (u, k * (w + 0.03), y), (0, k, 0), 0.44, 0x1c1c20, 14); disc(t, 'paint', (u, k * (w + 0.045), y), (0, k, 0), 0.25, 0xd8d8d4, 10); disc(f, 'paint', (u, k * (w + 0.055), y), (0, k, 0), 0.1, ORG, 7)
        f.tube('paint', [(-hl + 0.1, k * (w + 0.03), y + 0.62), (-1.6, k * (w + 0.03), y + 0.7), (0.6, k * (w + 0.03), y + 0.62), (hl - 0.4, k * (w + 0.03), y + 0.72)], 0.03, 0xe8e8e4, 4)
    for u in (-2.6, -1.65, -0.7, 0.25, 1.2): [t.box('paint', u - 0.1, u + 0.02, v - 0.42, v + 0.42, y + 0.45, y + 1.5, 0x24427f, 'b') or t.box('paint', u + 0.02, u + 0.45, v - 0.42, v + 0.42, y + 0.45, y + 0.85, 0x2a4a8c, 'b') for v in (-0.52, 0.52)]
    t.box('paint', -hl - 0.02, -hl + 0.06, -w, w, Yw, Yr, CR, 'b'); t.box('glass', -hl - 0.04, -hl - 0.025, -0.8, 0.8, Yw + 0.2, Yr - 0.2, 0x4a5a64, 'bnse')
    P = [(-hl - 0.05, Yr), (-hl + 0.1, Yr + 0.2), (hl - 0.5, Yr + 0.24), (hl - 0.12, Yr + 0.1), (hl - 0.05, Yr - 0.02)]; [t.face('paint', [(a, -w, p), (b, -w, q), (b, w, q), (a, w, p)], CR, (b - a if False else (p - q), 0, b - a)) for (a, p), (b, q) in zip(P, P[1:])]; [t.face('paint', [(a, k * w, Yr - 0.06), (b, k * w, Yr - 0.06), (b, k * w, q), (a, k * w, p)], CR, (0, k, 0)) for (a, p), (b, q) in zip(P, P[1:]) for k in (-1, 1)]; t.face('lamp', [(-hl, -w, Yr - 0.06), (hl - 0.1, -w, Yr - 0.06), (hl - 0.1, w, Yr - 0.06), (-hl, w, Yr - 0.06)], 0x8a7450, (0, 0, -1), True)
    for k in (-1, 1): t.tube('paint', [(-hl + 0.3, k * 0.95, Yr + 0.55), (hl - 0.9, k * 0.95, Yr + 0.55)], 0.03, DK, 4); [f.tube('paint', [(u, k * 0.95, Yr + 0.18), (u, k * 0.95, Yr + 0.55)], 0.025, DK, 4) for u in (-2.8, -1.6, -0.4, 0.8, 2.2)]
    [f.tube('paint', [(u, -0.95, Yr + 0.55), (u, 0.95, Yr + 0.55)], 0.025, DK, 4) for u in (-3.0, 2.4)]; t.box('paint', -1.9, -0.7, -0.6, 0.6, Yr + 0.24, Yr + 0.6, 0x9a6a3a, 'b'); t.box('paint', 0.1, 1.2, -0.5, 0.7, Yr + 0.24, Yr + 0.52, 0xc8483c, 'b')
    # its face: a raked screen, the chrome grille with its bars, round lamps, the bumper
    N = [(hl - 0.25, y + 0.05), (hl + 0.1, y + 0.1), (hl + 0.16, y + 0.75), (hl + 0.06, Yw), (hl - 0.14, Yr)]; e = t.turn((0, 0), 0.0); cols = (BL, BL, CR, None)
    for i, ((a, p), (b, q)) in enumerate(zip(N, N[1:])):
        o = (q - p, 0, a - b); t.face('paint' if i < 3 else 'glass', [(a, -w + 0.06 * (i == 3), p), (a, w - 0.06 * (i == 3), p), (b, w - 0.06 * (i == 3), q), (b, -w + 0.06 * (i == 3), q)], (BL, BL, CR, 0x5a6a70)[i], o)
        [t.face('paint', [(hl - 0.25, k * w, p), (a, k * w, p), (b, k * w, q), (hl - 0.25, k * w, q)], (BL, BL, CR, CR)[i], (0, k, 0)) for k in (-1, 1) if i < 3]
    [t.bar('paint', (hl + 0.07, v, Yw), (hl - 0.12, v, Yr), 0.09, 0.09, CR, 'az') for v in (-w + 0.05, 0, w - 0.05)]; t.box('paint', hl + 0.13, hl + 0.22, -0.55, 0.55, y + 0.3, y + 1.0, 0xc8ccd0, 'bw'); [f.box('paint', hl + 0.22, hl + 0.24, -0.48, 0.48, y + 0.36 + 0.1 * i, y + 0.41 + 0.1 * i, 0x3a3e44, 'bw') for i in range(6)]; t.box('paint', hl + 0.12, hl + 0.36, -w - 0.08, w + 0.08, y - 0.05, y + 0.14, 0xd8dadc, ''); f.box('paint', hl + 0.17, hl + 0.19, -w, w, y + 0.7, y + 0.78, ORG, 'bw')
    for k in (-1, 1): e = t.turn((hl + 0.15, k * 0.82), 0.0); disc(e, 'paint', (0.05, 0, y + 0.52), (1, 0, 0), 0.24, 0xe2e4e4, 12); disc(e, 'lamp', (0.08, 0, y + 0.52), (1, 0, 0), 0.18, 0xfff2c8, 10, True); disc(f.turn((hl + 0.15, k * 0.82), 0.0), 'lamp', (0.05, k * 0.1, y + 0.9), (1, 0, 0), 0.06, 0xffa040, 6, True)
    f.box('lamp', hl - 0.2, hl - 0.06, -0.5, 0.5, Yr + 0.12, Yr + 0.32, 0xfff0c0, 'bw', True)
    # the arms
    for u in (-1.75, 1.75): t.box('concrete', u - 0.7, u + 0.7, 1.42, 2.42, g - 0.4, g + 0.18, 0x8a8c8e, 'b'); t.box('paint', u - 0.42, u + 0.42, 1.55, 2.3, g + 0.18, g + 0.34, DK, 'b'); t.bar('paint', (u, 1.92, g + 0.3), (u, 1.92, g + 3.0), 0.42, 0.42, DK, 'a'); spindle(t.turn((u, 0), 90.0), 'paint', 1.92, 0, g + 3.0, [(-0.36, 0.0, DK), (-0.36, 0.42, DK), (0.3, 0.42, DK), (0.3, 0.0, DK)], 12); t.bar('paint', (u, 1.45, g + 3.0), (u, 1.45, g + 1.35), 0.24, 0.3, 0x2c4c9c, ''); t.bar('paint', (u, 1.5, g + 1.4), (u, 1.1, g + 1.4), 0.26, 0.26, DK, 'az'); [disc(f, 'paint', (u + 0.3 * math.cos(TAU * i / 8), 2.31 - 0.68, g + 3.0 + 0.3 * math.sin(TAU * i / 8)), (0, -1, 0), 0.04, 0xa8b0c0, 5) for i in range(8)]
    # the wall of vegetables: green boards cut like leaves, faces on them
    b = t.turn((0.2, 3.35), 180.0); s = b.small(); W_ = 4.9; n = 28; base = min(gy(b, u, 0) for u in (-W_, 0, W_)) - 0.3; Ht = lambda u: g + 3.5 + 0.45 * abs(math.sin(u * 1.35)) + 0.25 * math.sin(u * 0.6); GRS = (0x2f7a3a, 0x3a8a44, 0x2a6e34)
    for i in range(n): a, q = -W_ + 2 * W_ * i / n, -W_ + 2 * W_ * (i + 1) / n; [b.face('paint', [(a, 0, base), (q, 0, base), (q, 0, Ht(q)), (a, 0, Ht(a))], GRS[i % 3] if o > 0 else 0x6a5a48, (0, o, 0)) for o in (1, -1)]
    def smile(u, h, r, col=0x3a1a14): [disc(b, 'paint', (u + k * r * 0.3, 0.05, h + r * 0.22), (0, 1, 0), r * 0.17, WHITE, 8) or disc(s, 'paint', (u + k * r * 0.27, 0.06, h + r * 0.2), (0, 1, 0), r * 0.08, 0x1c1c20, 6) for k in (-1, 1)]; s.tube('paint', [(u + r * 0.5 * math.cos(a), 0.06, h - r * 0.05 + r * 0.4 * math.sin(a)) for a in (3.5, 4.1, 4.71, 5.3, 5.9)], r * 0.045, col, 4)
    disc(b, 'paint', (-2.9, 0.03, g + 1.7), (0, 1, 0), 1.15, 0xd83a24, 18); disc(b, 'paint', (-3.2, 0.036, g + 2.1), (0, 1, 0), 0.5, 0xe8553a, 12); disc(b, 'paint', (-2.9, 0.045, g + 2.75), (0, 1, 0), 0.45, 0x3f9a3a, 5, False, 0, 0.3); smile(-2.9, g + 1.7, 1.1)
    for u, h, l, k in ((-1.35, g + 3.2, 1.9, 0.1), (-0.75, g + 3.4, 2.2, -0.12), (2.0, g + 2.6, 1.7, 0.18)): b.face('paint', [(u - 0.3, 0.03, h), (u + 0.3, 0.03, h), (u + 0.2 + k, 0.03, h - l * 0.55), (u + k * 2, 0.03, h - l), (u - 0.2 + k, 0.03, h - l * 0.55)], 0xf08a24, (0, 1, 0)); disc(b, 'paint', (u, 0.032, h + 0.18), (0, 1, 0), 0.42, 0x5ab04a, 7, False, 0, 0.35); smile(u + 0.02, h - 0.35, 0.5); [s.box('paint', u - 0.16 + 0.1 * j, u + 0.1 + 0.05 * j, 0.034, 0.036, h - 0.85 - 0.28 * j, h - 0.81 - 0.28 * j, 0xc86a14, 'bnwe') for j in range(3)]
    b.face('paint', [(0.75 + 0.62 * math.cos(TAU * i / 14) * (1 + 0.1 * math.sin(3 * TAU * i / 14)), 0.03, g + 0.95 + 0.72 * math.sin(TAU * i / 14)) for i in range(14)], 0xe8c878, (0, 1, 0)); smile(0.75, g + 1.0, 0.65)
    [disc(b, 'paint', (3.6, 0.03, g + 0.7 + 0.42 * j), (0, 1, 0), 0.36 - 0.03 * j, (0xf2d23a, 0xf6de5a)[j % 2], 9) for j in range(6)]; [b.face('paint', [(3.6 + k * 0.1, 0.04, g + 0.2), (3.6 + k * 0.75, 0.04, g + 1.2), (3.6 + k * 0.45, 0.04, g + 2.5), (3.6 + k * 0.2, 0.04, g + 1.2)], 0x6ac05a, (0, 1, 0)) for k in (-1, 1)]; smile(3.6, g + 2.1, 0.45)
    b.face('paint', [(1.0 + 0.85 * math.cos(TAU * i / 14), 0.035, g + 3.0 + 0.36 * math.sin(TAU * i / 14)) for i in range(14)], WHITE, (0, 1, 0)); word(b, 'HERNEET', 1.0, 0.05, g + 2.89, 0.24, 0x24384a, False); [disc(b, 'paint', (0.35 + 0.34 * j, 0.04, g + 2.25 + 0.05 * (j % 2)), (0, 1, 0), 0.2, 0x8ad05a, 9) for j in range(5)]
    p0, p1 = M(b, -W_, 0), M(b, W_, 0); S.wall(p0, p1, top=g + 3.5, both=True)
    # the boards people step on from, the blue rail, the small white hut
    e = t.turn((-0.3, -2.35), 0.0); py = y + 0.12; e.box('boards', -3.6, 3.6, -1.05, 1.05, g - 0.9, py, 0xb09a78, 'b'); rail(e, [(-3.5, 1.0), (-3.5, -0.95), (2.4, -0.95)], 1.0, 0x2f62b8, 1.4, 3, y=py); p = M(e, 0, 0); S.solid(*p, -51.5, 3.6, 1.05, py); [e.box('boards', 2.45, 3.45, -1.35 - 0.3 * i, -1.05 - 0.3 * i, g - 0.9, py - 0.17 * (i + 1), 0xa08a6a, 'bs') for i in range(3)]
    q = Z.at(-34.0, 7808.9, -51.5); h = gy(q); q.box('boards', -1.0, 1.0, -1.0, 1.0, h - 0.5, h + 2.25, 0xe4e2dc, 'b'); q.box('paint', -1.2, 1.2, -1.2, 1.2, h + 2.25, h + 2.42, BL, ''); q.box('glass', -0.7, 0.7, -1.02, -1.0, h + 1.0, h + 1.95, 0x4a5a5c, 'bswet'); S.solid(-34.0, 7808.9, -51.5, 1.0, 1.0, h + 2.4)
    q = Z.face_to(-33.9, 7800.9, -44.0, 7796.0); h = gy(q); [q.bar('paint', (u, 0, h - 0.2), (u, 0, h + 3.0), 0.12, 0.12, BL, 'a') for u in (-1.75, 1.75)]; q.box('paint', -1.95, 1.95, -0.07, 0.07, h + 2.2, h + 3.05, CR, ''); q.box('paint', -1.95, 1.95, -0.09, 0.09, h + 2.12, h + 2.22, ORG, ''); word(q, 'HURISTIN', 0, 0.09, h + 2.42, 0.44, 0x2f62b8, False, both=True); S.post(*M(q, -1.75, 0), 0.1, h + 3); S.post(*M(q, 1.75, 0), 0.1, h + 3)


# ---------------------------------------------------------------- the ground between them
def grounds():
    """Boards over the dry brook, pale round steps, the climbing pipes on their blue floor, the small café under the firs."""
    WD = (0x86766a, 0x7c6c60)
    def bridge(a, b, w=2.9, side=(-1, 1)):
        l = math.dist(a, b); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); o = (-(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2); carpet(Z, [(a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1]), (b[0] - o[0], b[1] - o[1]), (a[0] - o[0], a[1] - o[1])], WD, 0.45, d + 90.0, 0.07, 'boards')
        for k in side: p, q = (a[0] + k * o[0] * 1.04, a[1] + k * o[1] * 1.04), (b[0] + k * o[0] * 1.04, b[1] + k * o[1] * 1.04); rail(T, [L(*p), L(*q)], 1.05, 0x7a6a58, 1.6, 2, r=0.04, pick=0.3); S.wall(p, q, top=max(G(*p), G(*q)) + 1.0, both=True)
    bridge((-59.3, 7824.3), (-57.6, 7811.0)); bridge((-51.5, 7803.1), (-38.0, 7806.6)); bridge((-36.2, 7799.1), (-39.8, 7794.0)); bridge((-35.6, 7788.4), (-30.6, 7788.9)); bridge((-69.3, 7823.9), (-61.4, 7826.4), 2.4, (1,))
    rocks([(-55.4, 7811.4), (-55.6, 7817), (-56.8, 7823.6)], 0.85, 1.2, 0.5); rocks([(-61.4, 7812.4), (-62.0, 7817.6)], 0.8, 1.2, 0.4); rocks([(-43.6, 7796.4), (-41.6, 7799.6), (-40.8, 7802.6)], 0.8, 1.1, 0.8); rocks([(-36.6, 7791.6), (-33.4, 7793.0), (-34.2, 7796.4), (-36.0, 7795.0)], 0.8, 1.1, 0.7); rocks([(-34.4, 7784.2), (-33.8, 7786.4)], 0.8, 1.0, 0.7); rocks([(-49.6, 7806.4), (-44.6, 7808.0), (-46.2, 7811.6)], 1.0, 1.3, 0.8); rocks([(-84.6, 7816.4), (-80.0, 7814.2)], 0.9, 1.2, 0.6); rocks([(-73.4, 7812.2), (-70.6, 7809.4)], 0.9, 1.1, 0.5)
    # the pale steps, each on its own level
    c = (-56.0, 7802.0)
    for i in range(7):
        r0, r1 = 6.0 + 0.9 * i, 6.9 + 0.9 * i; q = [(c[0] + r * math.cos(RAD(a)), c[1] + r * math.sin(RAD(a))) for r, A in ((r0, range(-48, 1, 8)), (r1, range(0, -49, -8))) for a in A]; y = max(G(*p) for p in q[:7]) * 0.5 + 0.5 * max(G(*p) for p in q) + 0.02; sector(c, r0, r1, -48, 0, (0xcfcac0, 0xc4bfb5)[i % 2] if i != 3 else 0x8a8680, y, n=8, edge=0x9a958c); S.slab(q, y)
    carpet(Z, [(-34 + 5.0 * math.cos(TAU * i / 18), 7801.6 + 4.6 * math.sin(TAU * i / 18)) for i in range(18)], (0xb09a86,), lift=0.05, part='pavers'); [sector((-34.0, 7801.6), 4.9 + 0.42 * i, 5.2 + 0.42 * i, 110, 215, 0x9a9690, lift=0.08, n=8) for i in range(4)]; carpet(Z, [(-47.0, 7791.0), (-42.6, 7785.0), (-36.4, 7787.0), (-36.2, 7790.4), (-40.0, 7793.4), (-43.6, 7796.2)], (0x9a9088, 0x8e857d), 1.4, 30.0, part='pavers')
    # climbing pipes
    P = [(-73, 7816), (-70.5, 7813.5), (-65, 7813), (-63.3, 7817), (-64, 7820.5), (-68, 7822), (-72, 7819.5)]; carpet(Z, P, (0x2a3a8a,), lift=0.06, part='floor'); e = Z.at(-67.8, 7817.4, 30.0); g = gy(e); OR = 0xf07a28
    for u, v, h in ((-2.6, -1.0, 2.6), (-0.9, -1.4, 3.1), (0.9, -1.0, 3.1), (2.6, -0.6, 2.4), (-2.2, 1.0, 2.4), (-0.4, 1.4, 2.9), (1.4, 1.2, 2.7)): e.tube('paint', [(u, v, g - 0.4), (u, v, g + h)], 0.055, OR, 5)
    for a, b in (((-2.6, -1.0, 2.5), (-0.9, -1.4, 3.0)), ((-0.9, -1.4, 3.0), (0.9, -1.0, 3.0)), ((0.9, -1.0, 3.0), (2.6, -0.6, 2.3)), ((-2.2, 1.0, 2.3), (-0.4, 1.4, 2.8)), ((-0.4, 1.4, 2.8), (1.4, 1.2, 2.6)), ((-2.6, -1.0, 1.6), (-2.2, 1.0, 1.6)), ((-0.9, -1.4, 2.2), (-0.4, 1.4, 2.2)), ((0.9, -1.0, 1.9), (1.4, 1.2, 1.9)), ((2.6, -0.6, 1.4), (1.4, 1.2, 1.4))): e.tube('paint', [(a[0], a[1], g + a[2]), (b[0], b[1], g + b[2])], 0.05, OR, 5)
    s = e.small(); [s.tube('paint', [(-0.9 + 0.3 * i, -1.4 + 0.07 * i, g + 0.4), (-0.9 + 0.3 * i, -1.4 + 0.07 * i, g + 2.95)], 0.02, 0x3a4aa0, 3) for i in range(1, 6)]; [s.tube('paint', [(-0.9, -1.4, g + 0.5 + 0.4 * i), (0.9, -1.0, g + 0.5 + 0.4 * i)], 0.02, 0x3a4aa0, 3) for i in range(6)]; [disc(e, 'paint', (u, v, g + h), (0, 0, 1), 0.36, col, 8) for u, v, h, col in ((-2.4, 0.0, 1.0, 0x3aa0a0), (0.2, 0.0, 1.5, 0x3aa0a0), (1.9, 0.2, 1.1, 0xf2c82e))]; S.solid(-67.8, 7817.4, 30.0, 2.7, 1.5, g + 3)
    # the small rainbow on the rock
    e = Z.at(-64.6, 7768.4, 10.0); g = gy(e); [e.tube('paint', [((1.9 - 0.2 * i) * math.cos(TAU / 2 * j / 14), 0, g - 0.2 + (1.9 - 0.2 * i) * math.sin(TAU / 2 * j / 14)) for j in range(15)], 0.1, RAINBOW[i], 5) for i in range(6)]
    # the café under the firs
    k = (-38.2, 7812.6); e = Z.face_to(*k, -40.4, 7801.0); s = e.small(); h = max(gy(e, u, v) for u in (-2, 2) for v in (-2, 2)); TT = 0x9a3a34; walls(Z, [L(*p) for p in ((-35.6, 7810.6), (-39.8, 7809.7), (-40.8, 7814.5), (-36.7, 7815.5))], h + 2.7, TT, 'boards', roof=0x4a4c50, lip=0.15, trim=CREAM, over=0.1); S.solid(-38.2, 7812.6, 12.0, 2.2, 2.5, h + 2.7)
    e = fr((-39.8, 7809.7), (-35.6, 7810.6)); e = e.turn((0, 0), 180.0); s = e.small(); e.box('lamp', -1.5, 1.5, 0.02, 0.05, h + 1.0, h + 2.0, 0xffd694, 'bnwet', True); e.box('wood', -1.7, 1.7, 0.0, 0.42, h + 0.88, h + 1.0, CREAM, 'b'); [e.box('wood', u - 0.06, u + 0.06, 0.02, 0.1, h + 1.0, h + 2.05, CREAM, 'b') for u in (-1.55, -0.5, 0.5, 1.55)]
    for i in range(12): a = -1.9 + 3.8 * i / 12; b = a + 3.8 / 12; e.face('sheet', [(a, 0.05, h + 2.45), (b, 0.05, h + 2.45), (b, 1.25, h + 2.05), (a, 1.25, h + 2.05)], (0xf0ece0, TT)[i % 2], (0, 0.3, 1))
    word(e, 'CAFE ONNI', 0, 0.12, h + 2.52, 0.34, 0xffe2a0); [table(x, z, (0xf0ece0, 0x9a3a34)[i % 2], None, 4) for i, (x, z) in enumerate(((-41.8, 7806.4), (-37.4, 7804.4)))]
    for x, z in ((-45.8, 7797.2), (-57.4, 7808.0), (-61.6, 7829.4), (-86.4, 7822.6), (-76.0, 7823.0), (-38.8, 7787.0), (-92.6, 7862.0), (-79.6, 7857.0)): lamppost(Z, x, z)
    for x, z, d in ((-54.6, 7797.6, 20.0), (-71.6, 7825.6, 15.0), (-44.4, 7786.8, 60.0), (-90.2, 7824.6, -35.0)): bench(x, z, d, 0x8a4a34)
    for x, z in ((-55.6, 7794.6), (-41.6, 7791.4), (-75.0, 7824.4), (-83.4, 7823.4)): planter(x, z, 0.6, (0xf07aa8, 0xf2c82e, 0xf4f0ea))
    for x, z, h, w, k in ((-60.8, 7773.6, 11.0, 5.0, 1), (-44.0, 7771.6, 12.5, 5.6, 1), (-52.0, 7766.0, 10.0, 5.0, 1), (-72.6, 7771.4, 9.0, 4.4, 1), (-24.6, 7776.6, 13.0, 5.2, 4), (-15.4, 7797.4, 12.0, 5.0, 4), (-33.6, 7778.4, 11.0, 6.0, 8), (-88.0, 7819.0, 7.0, 3.6, 1), (-99.0, 7852.0, 8.0, 4.5, 1)): S.plant(x, z, h, w, k)
    for a, b in (((-57.4, 7808.0), (-45.8, 7797.2)), ((-76.0, 7823.0), (-86.4, 7822.6)), ((-61.6, 7829.4), (-76.0, 7823.0)), ((-45.8, 7797.2), (-38.8, 7787.0))): swag(T, (*L(*a), G(*a) + 4.0), (*L(*b), G(*b) + 4.0), 0.9, 0.8)
    for i in range(3): x, z = (-97.6 + 1.7 * i, 7829.6 - 1.3 * i); q = Z.at(x, z, 0.0); y = gy(q); flag(q, 0, 0, y, 8.0, 0xf2f2f0, 1.9, 1.2, r=0.05, cross=0x1f4a9a); Z.post(x, z, 0.1, 8.0)


# ---------------------------------------------------------------- the halls of games
def halls():
    """The white ribbed roofs behind the clown's house, red and white awnings along their front: pellets, balloons, the chocolate wheel, basketball."""
    D1 = [(-109.7, 7883.8), (-96.0, 7869.0), (-91.0, 7876.0), (-95.7, 7881.0), (-98.3, 7878.0), (-107.2, 7885.7)]; D2 = [(-94.7, 7870.7), (-88.3, 7865.2), (-84.0, 7870.4), (-91.0, 7876.0)]; D3 = [(-93.5, 7879.5), (-83.3, 7870.3), (-78.5, 7876.0), (-88.6, 7884.8)]; D4 = [(-87.5, 7865.5), (-79.0, 7858.0), (-75.6, 7863.2), (-83.0, 7870.2)]
    for k, (D, top, roof) in enumerate(((D1, 42.0, 0xc6c8c7), (D2, 41.7, 0xbfc1c0), (D3, 42.2, 0xc6c8c7), (D4, 41.8, 0x5c5f63))): walls(Z, [L(*p) for p in D], top, (0xa03a34, 0xa03a34, 0x9d978c, 0x8a3a44)[k], 'boards' if k != 2 else 'panels', roof=roof, roofpart='panels' if k < 3 else 'concrete', lip=0.2, trim=0xdcdcd8)
    for a, b in (((-109.7, 7883.8), (-96.0, 7869.0)), ((-94.7, 7870.7), (-88.3, 7865.2)), ((-87.5, 7865.5), (-79.0, 7858.0)), ((-79.0, 7858.0), (-75.6, 7863.2)), ((-75.6, 7863.2), (-78.5, 7876.0)), ((-78.5, 7876.0), (-88.6, 7884.8))): S.wall(a, b, top=41.8, both=True)
    def game(a, b, name, col, sc, kind, seed):
        t = fr(b, a, 0.75); w = math.dist(a, b); s = t.small(); g = gy(t, 0, 0.75); stall(t, w - 0.1, 1.5, 2.65, col, WHITE, RED, WHITE, None, seed=seed, goods=kind in ('pellets', 'balls')); word(t, name, 0, 0.86, g + 2.95, min(0.5, 1.3 * w / len(name)), sc)
        if kind == 'balloons': [blob(s, 'paint', (-w / 2 + 0.45 + 0.42 * i, -0.45, g + 1.3 + 0.36 * j), (0.17, 0.08, 0.2), RAINBOW[(i + 2 * j) % 7], 6, 4) for i in range(int((w - 0.6) / 0.42)) for j in range(3)]
        if kind == 'wheel':
            c = (0, -0.42, g + 1.85); disc(t, 'lamp', c, (0, 1, 0), 0.85, 0x7a4a2a, 16, True); [t.face('lamp', [(0, -0.4, c[2]), (0.76 * math.cos(TAU * i / 14), -0.4, c[2] + 0.76 * math.sin(TAU * i / 14)), (0.76 * math.cos(TAU * (i + 1) / 14), -0.4, c[2] + 0.76 * math.sin(TAU * (i + 1) / 14))], (0xf4e4c8, 0x8a5030, 0xe0a860, 0xc84a5a)[i % 4], (0, 1, 0), True) for i in range(14)]; disc(t, 'lamp', (0, -0.38, c[2]), (0, 1, 0), 0.2, 0xffd060, 5, True, 0, 0.45); [s.box('paint', -w / 2 + 0.35 + 0.34 * i, -w / 2 + 0.6 + 0.34 * i, -0.5, -0.35, g + 1.0, g + 1.3, (0x6a3a24, 0xb8403c, 0xe8c04a)[i % 3], 'b') for i in range(int((w - 0.6) / 0.34)) if abs(-w / 2 + 0.47 + 0.34 * i) > 0.95]
        if kind == 'hoops':
            for i in range(3): u = -w / 3.4 + w / 3.4 * i; t.box('paint', u - 0.5, u + 0.5, -0.62, -0.57, g + 1.55, g + 2.3, WHITE, 'b'); s.box('paint', u - 0.2, u + 0.2, -0.57, -0.56, g + 1.68, g + 1.98, RED, 'bn'); hoop(s, 'paint', u, -0.33, 0.21, g + 1.7, 0.21, g + 1.74, 10, 0xf0602a); hoop(s, 'net', u, -0.33, 0.21, g + 1.7, 0.13, g + 1.35, 8, WHITE); [blob(s, 'paint', (u - 0.25 + 0.5 * j, -0.2, g + 1.13), (0.13, 0.13, 0.13), (RED, BLUE)[(i + j) % 2], 7, 4) for j in (0, 1)]
    q = lambda f, a=D1[0], b=D1[1]: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); game(q(0.02), q(0.36), 'PELLET', 0x2f6ab8, 0xffe070, 'pellets', 3); game(q(0.38), q(0.68), 'TÄHTIPALLOT', 0x7a4ab0, 0xffe0f4, 'balloons', 5); game(D2[0], D2[1], 'SUKLAAPYÖRÄ', 0x7a4a30, 0xffe2a8, 'wheel', 7); q4 = lambda f: q(f, D4[0], D4[1]); game(q4(0.06), q4(0.94), 'KORIPALLOT', 0xd86a2a, 0xfff0d0, 'hoops', 9)
    s = T.turn(L(-80, 7867), 0.0); T.face('metal', [(*L(-82.8, 7870.0), 42.0), (*L(-75.6, 7863.3), 42.0), (*L(-73.5, 7865.5), 40.9), (*L(-81.0, 7872.3), 40.9)], 0x9ac8a8, (0.5, 0.5, 1)); a, b = L(*D1[0]), L(*D1[1])
    carpet(Z, [(-110.6, 7883.0), (-104.0, 7873.4), (-96.4, 7867.6), (-88.6, 7862.6), (-79.6, 7855.4), (-77.4, 7857.2), (-88.6, 7864.2), (-96.6, 7868.4), (-109.9, 7883.2)], (0xa8988c, 0x9a8a80), 1.3, 40.0, part='pavers')


for f_ in (mustekala, pilotti, hypytin, seaworld, estradi, keikutin, huristin, grounds, halls):
    n0 = len(Z.k.f), len(Z.f.f); f_(); print(f'{f_.__name__:12s} main {len(Z.k.f) - n0[0]:6d} fine {len(Z.f.f) - n0[1]:6d}')
S.clear((-62, 7772), (-42, 7772), (-42, 7793), (-62, 7793)); S.clear((-75, 7774), (-59, 7774), (-58, 7812), (-75, 7812)); S.clear((-101, 7808), (-87, 7798), (-68, 7796), (-68, 7812), (-76, 7819), (-98, 7821)); S.clear((-101, 7825), (-52, 7825), (-52, 7860), (-101, 7860)); S.clear((-37, 7779), (-16, 7779), (-16, 7800), (-24, 7812), (-37, 7812), (-37, 7795)); S.clear((-52, 7792), (-37, 7792), (-37, 7808), (-52, 7808)); S.clear((-43, 7808), (-34, 7808), (-34, 7817), (-43, 7817)); S.clear((-74, 7812), (-55, 7809), (-55, 7826), (-74, 7826)); S.clear((-112, 7884), (-96, 7866), (-78, 7855), (-72, 7865), (-77, 7878), (-89, 7888))
Z.save()
