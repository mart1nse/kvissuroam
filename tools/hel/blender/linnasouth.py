"""Linnanmäki's south side: the ring wall and steps of the south gate with its circus kiosk, the stations of Salama, Tulireki and Pikajuna, the Viking ship, the dragon,
the rapids with their waterfall and boarded bridge, the lorry track, the small rides under the water tank. Sizes from the city's 3D houses and the air photos, looks from
open photographs (Mapillary, Wikimedia Commons) and the park's own, which are only looked at; no other firm's name on anything.
    <Blender python> tools/hel/blender/linnasouth.py          (its panes get their rooms from src/world/landrooms.js)"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from linna import (BLACK, BLUE, BULB, CREAM, FONT, GOLD, GREEN, GREY, IRON, ORANGE, PINK, PLAN, RAINBOW, RED, SCRIPT, SERIF, TAU, TEAL, VIOLET, WARM, WHITE, WOOD, YELLOW, G, around, bench,  # noqa: E402
                   blob, bulbring, bulbs, carpet, ceiling, crate, dim, disc, done, dots, flag, flat, front, gabled, gy, hoop, horse, house, lamppost, low, mixed, planter, pole, posy, rail, skin,
                   slab, stall, swag, table, tent, toycar, treebench, word, zone)

Z = zone('linnasouth', (-252.0, 7935.0)); S, O = Z.S, Z.o; T = Z.at(*O); F = T.small(); R = random.Random(17)
for base, x, q in ((3125, -329.3, 7897.7), (3247, -265.5, 7954.5), (3426, -235.4, 7951.5), (3446, -304.0, 7934.7)): S.house(base, x, q, hide=True)
L = lambda x, q: (x - O[0], q - O[1])
TIMBER, TEALS, MAROON, LILAC, ROSE, SOFFIT = 0x54443a, 0x2f7f7c, 0x9a3a32, 0x6a56b0, 0xf07a98, 0xd8b88a


def steps(K, q):
    """A figure between the ones it is told at (place, figure)."""
    for (a, x), (b, y) in zip(K, K[1:]):
        if q <= b: return x + (y - x) * (q - a) / (b - a)
    return K[-1][1]


def ribbon(t, part, P, w, col, lift=None, out=(0, 0, 1)):
    """A strip along points (u, v, y), w wide; lift: laid that much over the ground instead."""
    n = len(P); E = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; l = math.dist(a[:2], b[:2]) or 1; o = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)
        E.append([(p[0] + o[0] * w * s / 2, p[1] + o[1] * w * s / 2, p[2] if lift is None else gy(t, p[0] + o[0] * w * s / 2, p[1] + o[1] * w * s / 2) + lift) for s in (-1, 1)])
    for i in range(n - 1): t.face(part, [E[i][0], E[i + 1][0], E[i + 1][1], E[i][1]], col[i % len(col)] if isinstance(col, (list, tuple)) else col, out)


def smooth(P, step=1.5, close=True):
    """A smooth line through points (u, v[, y])."""
    from shapes import curve  # noqa: F401
    n = len(P); Q = []
    for i in range(n if close else n - 1):
        p = [P[(i + j) % n] if close else P[min(n - 1, max(0, i + j))] for j in (-1, 0, 1, 2)]; m = max(1, round(math.dist(p[1][:2], p[2][:2]) / step))
        for k in range(m): s = k / m; Q.append(tuple(0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3) for a, b, c, d in zip(*p)))
    return Q + ([] if close else [tuple(P[-1])])


# ---------------------------------------------------------------- the south gate
def southgate():
    """The ring wall of dark red boards, high over the way in and sinking round to the booths; the granite steps with their pink rails; the gate."""
    c = (-248.6, 7972.0); t = Z.at(*c); f = t.small(); TOP = ((0, 43.0), (45, 41.7), (90, 40.5), (135, 39.6), (180, 37.9), (225, 36.4), (270, 35.8), (315, 35.5)); BOT = ((0, 39.5), (45, 38.1), (90, 37.2), (135, 36.7), (180, 35.0), (225, 34.2), (270, 33.9), (315, 33.9))
    P = lambda d, r, y: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), y); n = 63; RD = 0xc4403c; s_ = 0.0
    for i in range(n):
        a, b = 315.0 * i / n, 315.0 * (i + 1) / n; m = -(a + b) / 2; o = (math.cos(math.radians(m)), math.sin(math.radians(m)), 0); l = 13.3 * math.radians(b - a); u = lambda y: 0.55 * (y - 34) / 8
        for r, k in ((13.35, 1), (13.05, -1)):
            q = [P(-a, r, steps(BOT, a)), P(-b, r, steps(BOT, b)), P(-b, r + 0.55, steps(TOP, b)), P(-a, r + 0.55, steps(TOP, a))]; t.face('boards', q, RD if k > 0 else 0xd04c46, (o[0] * k, o[1] * k, 0), uv=[(q[0][2], s_), (q[1][2], s_ + l), (q[2][2], s_ + l), (q[3][2], s_)])
        t.face('paint', [P(-a, 13.0, steps(BOT, a)), P(-b, 13.0, steps(BOT, b)), P(-b, 13.4, steps(BOT, b)), P(-a, 13.4, steps(BOT, a))], 0x5a2622, (0, 0, -1)); t.face('paint', [P(-a, 13.52, steps(TOP, a)), P(-b, 13.52, steps(TOP, b)), P(-b, 14.0, steps(TOP, b)), P(-a, 14.0, steps(TOP, a))], 0xc06a4a, (0, 0, 1)); s_ += l
        if 148 < a < 200:
            g = min(G(c[0] + 13.2 * math.cos(math.radians(-x)), c[1] + 13.2 * math.sin(math.radians(-x))) for x in (a, b)) - 0.4
            for r, k in ((13.3, 1), (13.1, -1)): t.face('boards', [P(-a, r, g), P(-b, r, g), P(-b, r, steps(BOT, b)), P(-a, r, steps(BOT, a))], 0x7a3432, (o[0] * k, o[1] * k, 0))
    t.face('boards', [P(0, 13.05, 39.5), P(0, 13.35, 39.5), P(0, 13.9, 43.0), P(0, 13.6, 43.0)], RD, (0, 1, 0))
    for d in (-1.5, -36.0): p = P(d, 13.2, 0); g = gy(t, *p[:2]); e = t.turn(p[:2], d); e.box('paint', -0.22, 0.22, -0.42, 0.42, g - 0.3, steps(BOT, -d) + 0.4, 0xc43c38, 'bt'); e.box('concrete', -0.3, 0.3, -0.5, 0.5, g - 0.3, g + 0.35, 0x8c8a88, 'b'); Z.post(c[0] + p[0], c[1] + p[1], 0.4, 6)
    p = P(-3.0, 13.75, 0); flag(t, p[0], p[1], 43.0, 4.4, 0xf4f2ec, 2.0, 1.3, cross=0x2a5aa8)
    # the booths under it, the way through between them
    RF, CE = 34.0, 33.3; m = 27; gap = (79.0, 105.0); PK = 0xe8687e
    for i in range(m):
        a, b = 45.0 + 135.0 * i / m, 45.0 + 135.0 * (i + 1) / m; d = (a + b) / 2; o = (math.cos(math.radians(d)), math.sin(math.radians(d)), 0); neg = (-o[0], -o[1], 0)
        t.face('concrete', [P(a, 7.2, RF), P(b, 7.2, RF), P(b, 13.3, RF), P(a, 13.3, RF)], 0x6e7076, (0, 0, 1)); t.face('lamp', [P(a, 7.2, CE), P(b, 7.2, CE), P(b, 13.0, CE), P(a, 13.0, CE)], 0x9a8a88 if gap[0] < d < gap[1] else 0x54505c, (0, 0, -1), True)
        t.face('paint', [P(a, 7.2, CE), P(b, 7.2, CE), P(b, 7.2, RF + 0.05), P(a, 7.2, RF + 0.05)], LILAC, neg); t.face('paint', [P(a, 13.0, CE), P(b, 13.0, CE), P(b, 13.0, RF), P(a, 13.0, RF)], LILAC, o)
        if gap[0] < d < gap[1]:
            for j in range(3): x = 8.4 + 1.7 * j; disc(f, 'lamp', P(d, x, CE - 0.02), (0, 0, -1), 0.13, 0xfff0d0, 6, True) if i % 2 else None
            continue
        for r, k, q in ((7.9, neg, -1), (12.6, o, 1)):
            g = min(gy(t, *P(x, r, 0)[:2]) for x in (a, b)) - 0.3; door = i % 7 == 2; tick = q > 0 and (63 < d < 79 or 105 < d < 121); t.face('panels', [P(a, r, g), P(b, r, g), P(b, r, CE), P(a, r, CE)], PK if door else 0xa39ca8, k); e = r + 0.02 * q
            if tick: t.face('lamp', [P(a + 0.5, e, 30.7), P(b - 0.5, e, 30.7), P(b - 0.5, e, 32.2), P(a + 0.5, e, 32.2)], 0xf0c078, k, True); f.bar('paint', P(a, e + 0.1, 30.64), P(b, e + 0.1, 30.64), 0.3, 0.08, ROSE, 'az')
            else: f.bar('paint', P(a, e + 0.06 * q, 30.6), P(b, e + 0.06 * q, 30.6), 0.05, 0.1, ROSE, 'az')
    for d, k in ((gap[0], 1), (gap[1], -1), (45.0, -1), (180.0, 1)): q = (-math.sin(math.radians(d)) * k, math.cos(math.radians(d)) * k, 0); g = min(gy(t, *P(d, r, 0)[:2]) for r in (7.9, 12.6)) - 0.3; t.face('panels', [P(d, 7.9, g), P(d, 12.6, g), P(d, 12.6, CE), P(d, 7.9, CE)], 0xb0484a if d in gap else 0xa39ca8, q)
    for d in (58.0, 72.0, 112.0, 128.0, 146.0, 164.0): p = P(d, 7.35, 0); t.tube('paint', [(*p[:2], gy(t, *p[:2]) - 0.3), (*p[:2], CE)], 0.13, LILAC, 7)
    for A in ((45, 54, 62, 70, 78.5), (105.5, 118, 131, 144, 157, 169, 180)):
        a = [(c[0] + 12.7 * math.cos(math.radians(d)), c[1] + 12.7 * math.sin(math.radians(d))) for d in A]; b = [(c[0] + 7.8 * math.cos(math.radians(d)), c[1] + 7.8 * math.sin(math.radians(d))) for d in reversed(A)]; S.wall(*a, *b, a[0], top=33.0, both=True)
    e = Z.at(c[0] + 14.05 * math.cos(math.radians(91)), c[1] + 14.05 * math.sin(math.radians(91)), 1.0); word(e, 'Linnanmäki', 0, 0.06, 34.05, 1.25, 0xfff2dc, font=SCRIPT); word(e, 'Linnanmäki', 0.06, 0.03, 33.99, 1.25, 0x3a78c8, font=SCRIPT); bulbs(e.small(), [(-4.6 + 0.46 * i, 0.02, 33.86) for i in range(21)], WARM, 0.08, (0, 1, 0))
    e = Z.at(c[0] + 12.7 * math.cos(math.radians(92)), c[1] + 12.7 * math.sin(math.radians(92)), 2.0); s = e.small(); g = gy(e)
    for k in (-1, 1):
        for x in (2.75, 1.7): e.box('paint', k * x - 0.15, k * x + 0.15, -0.15, 0.15, g - 0.2, g + 2.5, 0x33323a, 'b'); s.lathe('paint', k * x, 0, [(0.09, g + 2.5), (0.2, g + 2.65), (0.22, g + 2.85), (0.1, g + 3.05), (0.16, g + 3.1), (0.0, g + 3.35)], GOLD, 7, False)
        w = s.turn((k * 1.7, 0.1), 90.0 + 22 * k); i = 0
        for i in range(9): h = 2.2 - 0.05 * abs(i - 1) ** 1.4; w.bar('paint', (0.15 + 0.19 * i, 0, g + 0.1), (0.15 + 0.19 * i, 0, g + h), 0.03, 0.03, 0x33323a, 'az')
        for y in (0.2, 1.1, 1.9): w.bar('paint', (0.05, 0, g + y), (1.75, 0, g + y), 0.05, 0.05, 0x33323a, 'z')
        for i in range(5): u, y = 0.3 + 0.3 * i, g + 0.65 + 0.9 * (i % 2); w.box('paint', u - 0.02, u + 0.02, -0.02, 0.02, y, y, IRON) if 0 else [w.face('paint', [(u - 0.12, z, y), (u, z, y - 0.19), (u + 0.12, z, y), (u, z, y + 0.19)], (RED, BLUE, ORANGE, GREEN, YELLOW)[i], (0, z, 0)) for z in (-0.03, 0.03)]
        Z.post(*[p + q for p, q in zip(e.P(k * 2.75, 0), O)], 0.3, 2.6)
    # the steps up
    x0, x1 = -252.0, -246.2; n = 31; t = T; X0, X1 = x0 - O[0], x1 - O[0]
    for i in range(n): z = 7979.2 - 0.58 * i; y = max(G(-249.1, z), G(-249.1, z - 0.58)) + 0.03; t.box('granite', X0, X1, z - 0.6 - O[1], z - O[1], y - 0.35, y, 0xb8a094, 'bnwe'); f_ = F.box('concrete', X0 + 0.1, X1 - 0.1, z - 0.55 - O[1], z - 0.12 - O[1], y, y + 0.006, (0xa8a49c, 0x9c9890)[i % 2], 'bnwes') if i % 2 else None
    K = [(7979.4, 0), (7975.0, 0), (7970.5, 0), (7966.0, 0), (7961.4, 0)]
    for x, side in ((x0 - 0.15, 1), (x1 + 0.15, 1), (-249.1, 0)):
        for (a, _), (b, _) in zip(K, K[1:]):
            ya, yb = max(G(-249.1, a), 29.6), G(-249.1, b); p, q = L(x, a), L(x, b)
            if side: T.bar('concrete', (*p, ya + 0.05), (*q, yb + 0.05), 0.35, 0.4, 0x9c948c, 'az')
            for h, w in ((1.0, 0.09), (0.62, 0.06)): T.bar('paint', (*p, ya + h), (*q, yb + h), w, w, ROSE, 'az')
            for s in (0, 0.5): y = ya + (yb - ya) * s; r = (p[0], p[1] + (q[1] - p[1]) * s); F.bar('paint', (*r, y - 0.2), (*r, y + 1.0), 0.1, 0.1, LILAC, 'az')
        if side:
            for z in (7978.0, 7972.6, 7967.4, 7962.4): p = L(x + (0.55 if x > -249 else -0.55), z); g = G(p[0] + O[0], z); T.tube('paint', [(*p, g - 0.3), (*p, g + 2.7)], 0.09, LILAC, 6); T.lathe('lamp', *p, [(0.05, g + 2.65), (0.27, g + 2.8), (0.33, g + 3.0), (0.25, g + 3.22), (0.0, g + 3.32)], 0xffe2b0, 9, False)
    for x in (-257.0, -254.2, -243.9, -241.2):
        for i in range(5):
            z = 7963.6 + 2.9 * i + (0.8 if x in (-254.2, -241.2) else 0)
            if math.hypot(x - c[0], z - c[1]) < 11.8 and not (z > 7977 or math.hypot(x - c[0], z - c[1]) > 6.9 and z > 7973.5): S.plant(x, z, 5.0 + 1.6 * ((i * 0.37 + abs(x) * 0.13) % 1), 1.7, 16)
    carpet(Z, [(-252.6, 7979.0), (-245.6, 7979.0), (-244.8, 7986.0), (-247.0, 7991.5), (-255.0, 7992.0), (-254.4, 7986.0)], (0xa49c9c,), part='slabs')
    rail(T, [L(*p) for p in ((-245.7, 7961.0), (-240.6, 7962.6), (-237.6, 7966.6), (-236.6, 7971.6))], 1.05, LILAC, 1.7, 2, pick=0.2, stop=True)


def circuskiosk():
    """Kioski Sirkus: a curved sweet stall in pale blue, rose and cream under the ring wall, its scalloped board and a star at the corner."""
    P = [tuple(p) for p in PLAN['sirkus']]; n = len(P); SKY, CR, H = 0x8cc8dc, 0xf6ead0, 36.7; names = {0: 'KIOSKI', 11: 'HATTARA', 13: 'POPCORN', 14: 'SOFTIS', 12: 'SOFTIS', 15: 'POPCORN'}
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; l = math.dist(a, b); show = i == 0 or i >= 11; W = front(Z, a, b, H, (SKY, ROSE)[i % 2] if show else 0xb0a6ae, 'boards', seed=i + 3, foot=33.0); g = 33.85
        if show:
            if l > 1.8: W.shop(l / 2, l - 0.5, g, g + 2.0, max(1, round(l / 1.3)), ROSE, 0.12, 0.85, 0xf4eee6, 0.9, False)
            W.box('paint', -0.05, l + 0.05, 0, 0.2, 35.95, 36.75, CR, 'b')
            for j in range(max(1, round(l / 0.42))):
                m = max(1, round(l / 0.42)); s = l * (j + 0.5) / m
                for y, k in ((35.95, -1), (36.75, 1)): W.kf.face('paint', [(*W.P(s + 0.21 * math.cos(q) * k * -1, 0.205, 0)[:2], y + 0.17 * k * math.sin(q)) for q in (0, 0.8, math.pi / 2, math.pi - 0.8, math.pi)], CR, W.dirs()[0]) if hasattr(W, 'kf') else W.quad('paint', [(s + 0.21 * math.cos(q), 0.205, y + 0.17 * k * math.sin(q)) for q in (0, math.pi / 3, 2 * math.pi / 3, math.pi)], CR, W.dirs()[0])
            if i in names: W.sign(l / 2, 36.2, names[i], 0.32, 0xe03a64, 0.0, 'lamp', 0.215, True, FONT)
        done(W)
    flat(T, [L(*p) for p in P], H, 0x74767c, 'concrete', 9.0); d = math.degrees(math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0])); e = Z.at(P[0][0] + 0.55, P[0][1] - 0.7, d + 180.0); f = e.small()
    e.box('paint', -0.95, 0.95, -0.35, 0.35, 35.7, 38.2, SKY, ''); e.face('paint', [(-0.95, 0.36, 38.2), (0.95, 0.36, 38.2), (0.35, 0.36, 39.1), (-0.35, 0.36, 39.1)], SKY, (0, 1, 0)); e.face('paint', [(-0.95, -0.36, 38.2), (0.95, -0.36, 38.2), (0.35, -0.36, 39.1), (-0.35, -0.36, 39.1)], SKY, (0, -1, 0))
    disc(e, 'lamp', (0, 0.38, 37.1), (0, 1, 0), 0.72, 0xffcf5a, 5, True, math.pi / 2, 0.42); e.lathe('paint', 0, 0, [(0.12, 39.05), (0.24, 39.5), (0.34, 39.5), (0.38, 39.75), (0.22, 39.85), (0.28, 40.05), (0.13, 40.2), (0.0, 40.55)], 0xf8efd8, 8, False); bulbs(f, [(-0.8 + 1.6 * i / 7, 0.38, y) for i in range(8) for y in (35.85, 38.1)], 0xff6a5a, 0.07, (0, 1, 0))
    for x, z in ((-248.0, 7961.6), (-245.0, 7960.6), (-250.8, 7963.4)): table(x, z, 0x3a3a42, None, 3, 0x4a4a52)


# ---------------------------------------------------------------- three stations
def deck(P, y, wall=None, foot=0.5, planks=(0x8a7058, 0x7c644e)):
    """A platform of boards over an outline (map x, z), its sides boarded down to the ground."""
    slab(T, [L(*p) for p in P], y - 0.15, y, 0x86705a, TIMBER, None, toppart='boards')
    if wall is not None:
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            if math.dist(a, b) > 0.05: W = front(Z, a, b, y - 0.15, wall, 'boards', seed=i, foot=min(G(*a), G(*b)) - foot); done(W)


def salama():
    """Salama: a platform in the trees under one big roof with a toothed edge."""
    P = [tuple(p) for p in PLAN['salama']]; N = P[:24] + [(-267.4, 7956.6), (-262.2, 7957.2)] + P[29:]; B = [(-259.6, 7953.4), (-263.0, 7947.6), (-268.6, 7947.4), (-269.9, 7952.8), (-267.2, 7955.8), (-262.6, 7956.8)]; Y, RF = 36.8, 40.6
    slab(T, [L(*p) for p in N], RF, RF + 0.3, 0x74767c, 0x3a3a40, SOFFIT); n = len(N)
    for i in range(n):                                                                               # (its toothed fascia)
        a, b = N[i], N[(i + 1) % n]; l = math.dist(a, b)
        if l < 0.05: continue
        o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); m = max(1, round(l / 0.6)); e = lambda s, k: L(a[0] + (b[0] - a[0]) * s + o[0] * k, a[1] + (b[1] - a[1]) * s + o[1] * k)
        for k in (0.03, -0.03): T.face('paint', [(*e(0, k), RF - 0.35), (*e(1, k), RF - 0.35), (*e(1, k), RF + 0.35), (*e(0, k), RF + 0.35)], TEALS, (o[0] * k, o[1] * k, 0))
    deck(B, Y, 0x5f6a6c); rail(T, [L(*p) for p in (B[4], B[5], B[0], (-261.2, 7950.5))], 1.05, TEALS, 1.5, 3, y=Y)
    for x, z in ((-260.6, 7952.4), (-263.2, 7948.4), (-268.0, 7948.0), (-269.2, 7952.6), (-263.0, 7955.8), (-267.0, 7955.4)): p = L(x, z); T.tube('paint', [(*p, G(x, z) - 0.3), (*p, RF)], 0.16, TEALS, 7)
    house([(-262.4, 7957.4), (-267.6, 7956.8), (-270.3, 7965.4), (-266.5, 7966.4), (-264.0, 7961.2)], 36.6, 0x70767c, 'panels', None, 0x6a6c72, 0.3)
    a, b = (-255.6, 7949.0), (-260.7, 7951.9); g = G(*a); n = 20; e = Z.at(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); l = math.dist(a, b)
    for i in range(n): y = g + (Y - g) * (i + 1) / n; e.box('boards', l * i / n, l * (i + 1) / n, -1.1, 1.1, y - 0.22, y, 0x86705a, 'be')
    for v in (-1.15, 1.15): e.bar('paint', (0, v, g + 0.05), (l, v, Y - 0.1), 0.1, 0.34, TEALS, 'z'); e.bar('paint', (0, v, g + 1.05), (l, v, Y + 1.0), 0.07, 0.07, TEALS, 'z'); [e.small().bar('paint', (l * q, v, g + (Y - g) * q), (l * q, v, g + (Y - g) * q + 1.0), 0.06, 0.06, TEALS, 'az') for q in (0, 0.33, 0.66, 1)]
    S.wall(*B, B[0], top=Y + 1.0, both=True); w = Z.at(-265.9, 7945.4, 180.0); word(w, 'SALAMA', 0, 0.1, RF + 0.55, 1.35, 0xffe04a); word(w, 'SALAMA', 0.07, 0.05, RF + 0.48, 1.35, 0x5a34a8); w.bar('paint', (-3.6, 0, RF + 0.5), (3.6, 0, RF + 0.5), 0.08, 0.1, IRON, '')
    for s in (-1, 1): w.face('lamp', [(s * 3.5, 0.1, RF + 2.3), (s * 4.3, 0.1, RF + 2.3), (s * 3.95, 0.1, RF + 1.55), (s * 3.3, 0.1, RF + 1.4)], 0xffe04a, (0, 1, 0), True); w.face('lamp', [(s * 3.7, 0.1, RF + 1.6), (s * 4.35, 0.1, RF + 1.6), (s * 3.45, 0.1, RF + 0.3)], 0xffe04a, (0, 1, 0), True)


def tulireki():
    """Tulireki: a shingled roof on dark timber, the name in charred letters before flames."""
    P = [tuple(p) for p in PLAN['tulireki']]; Y, RF = 33.0, 35.85; slab(T, [L(*p) for p in P], RF, RF + 0.25, 0x6a5c50, 0x33282a, 0xa87a4a); B = [(-324.9, 7897.4), (-321.5, 7891.0), (-323.3, 7888.9), (-325.4, 7890.6), (-326.3, 7893.4), (-327.0, 7895.4), (-327.9, 7898.6)]; deck(B, Y, TIMBER)
    for x, z in ((-325.4, 7897.8), (-321.0, 7890.0), (-323.0, 7887.2), (-331.6, 7892.0), (-329.2, 7899.4), (-326.6, 7888.4)): p = L(x, z); T.bar('wood', (*p, G(x, z) - 0.3), (*p, RF), 0.28, 0.28, 0x44362e, 'az')
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; l = math.dist(a, b); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); m = max(1, round(l / 0.5))
        for j in range(m): q = L(a[0] + (b[0] - a[0]) * (j + 0.5) / m, a[1] + (b[1] - a[1]) * (j + 0.5) / m); h = 0.35 + 0.18 * ((j * 7 + i) % 3) / 2; F.bar('paint', (q[0], q[1], RF - h), (q[0], q[1], RF + 0.32), 0.3, 0.06, (0x4c3c34, 0x5a4a3e, 0x40322c)[(i + j) % 3], 'a')
    e = Z.at(-319.4, 7893.4, -62.0); rr = random.Random(5); g = RF + 0.25
    for k, (h, col, v) in enumerate(((2.9, 0xc8361a, 0.0), (2.3, 0xf07a1e, 0.05), (1.6, 0xffc23a, 0.1))):
        n = 15
        for i in range(n): u0 = -3.4 + 6.8 * i / n; w = 6.8 / n * 1.35; y = g + 0.35 * h + 0.65 * h * (0.45 + 0.55 * rr.random()) * (1 - 0.35 * abs(2 * i / n - 1)); s = rr.uniform(-0.25, 0.25); [e.face('lamp', [(u0, v * d, g), (u0 + w, v * d, g), (u0 + w * 0.9, v * d, g + (y - g) * 0.45), (u0 + w / 2 + s, v * d, y)], col, (0, d, 0), True) for d in ((1, -1) if k == 0 else (1,))]
    word(e, 'Tulireki', 0, 0.2, g + 0.35, 1.25, 0x2a1a14, False, 0.12, SERIF); e.box('boards', -3.6, 3.6, -0.2, 0.05, g - 0.5, g + 0.12, 0x4a3024, '')
    rail(T, [L(*p) for p in ((-320.4, 7888.0), (-318.2, 7892.0), (-321.6, 7898.6), (-326.6, 7901.6))], 1.05, 0x7a6a5c, 1.5, 2, stop=True); S.wall(*B, B[0], top=Y + 1.0, both=True)


def pikajuna():
    """Pikajuna: eight green barrel roofs one after another along the platform."""
    a, b = (-333.7, 7904.0), (-322.1, 7929.6); l = math.dist(a, b); t = Z.at(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); f = t.small(); n = 8; GRN = (0x86b89a, 0x79ab8c); Y, E = 38.35, 41.6
    for i in range(n):
        u0, u1 = l * i / n, l * (i + 1) / n; w0, w1 = (-4.6, 2.9) if 2 < i < 5 else (-2.6, 2.6); m = 7; A = [(w0 + (w1 - w0) * (1 - math.cos(math.pi * j / m)) / 2, E + 1.25 * math.sin(math.pi * j / m)) for j in range(m + 1)]
        for (v0, y0), (v1, y1) in zip(A, A[1:]): t.face('metal', [(u0 + 0.05, v0, y0), (u1 - 0.05, v0, y0), (u1 - 0.05, v1, y1), (u0 + 0.05, v1, y1)], GRN[i % 2], (0, (v0 + v1) / 2 - (w0 + w1) / 2, 1.2)); t.face('lamp', [(u0, v0, y0 - 0.06), (u1, v0, y0 - 0.06), (u1, v1, y1 - 0.06), (u0, v1, y1 - 0.06)], 0x8a9a7c, (0, (w0 + w1) / 2 - (v0 + v1) / 2, -1.2), True)
        for u in (u0, u1) if i in (2, 4, n - 1) else (u0,): [f.bar('paint', (u, v0, y0), (u, v1, y1), 0.14, 0.12, 0xe8e4d8, 'az') for (v0, y0), (v1, y1) in zip(A, A[1:])]
        for v in (w0, w1): t.bar('paint', (u0, v, E), (u1, v, E), 0.14, 0.26, 0x4a6a8a, 'az'); t.tube('paint', [(u0 + 0.1, v, gy(t, u0 + 0.1, v) - 0.3), (u0 + 0.1, v, E)], 0.09, 0x4a6a8a, 6)
        swag(f, (u0, w1, E - 0.15), (u1, w1, E - 0.15), 0.25, 0.4, WARM, wire=False)
    for v in (-2.6, 2.6): t.tube('paint', [(l, v, gy(t, l, v) - 0.3), (l, v, E)], 0.09, 0x4a6a8a, 6)
    t.box('boards', 0.3, l - 0.3, 1.0, 2.7, min(gy(t, u, 2.0) for u in (0, l / 2, l)) - 0.8, Y, 0x5f7c92, 'b'); rail(t, [(0.3, 2.65), (l - 0.3, 2.65)], 1.05, WHITE, 1.8, 2, y=Y)
    p, q = t.P(0.3, 2.7), t.P(l - 0.3, 2.7); S.wall((q[0] + O[0], q[1] + O[1]), (p[0] + O[0], p[1] + O[1]), top=Y + 1.0, both=True)
    e = t.turn((l * 0.5, 3.0), 0.0); e.box('paint', -2.9, 2.9, -0.06, 0.03, E - 0.1, E + 1.0, 0xb8362e); word(e, 'PIKAJUNA', 0, 0.05, E + 0.12, 0.72, 0xfff0c8); bulbs(e.small(), [(-2.8 + 0.4 * i, 0.05, y) for i in range(15) for y in (E, E + 0.93)], BULB, 0.06, (0, 1, 0))


# ---------------------------------------------------------------- the big rides
def viking():
    """Viikinkilaiva: a clinker-built ship swinging between two pale steel frames, painted shields along its sides, a red star wheel at the hub."""
    x, z = -275.3, 7976.3; t = Z.at(x, z, -16.0); f = t.small(); g = gy(t); PALE, SHIP, H = 0xc4dade, 0xb08040, 14.6; hub = g + H; a = math.radians(26.0); W = 2.1
    for v in (-2.9, 2.9):
        for k in (-1, 1):
            p, q = (7.2 * k, v * 1.08, gy(t, 7.2 * k, v) - 0.4), (0.35 * k, v, hub + 0.3); t.bar('paint', p, q, 0.55, 0.62, PALE, 'a'); f.box('concrete', p[0] - 0.7, p[0] + 0.7, v * 1.08 - 0.7, v * 1.08 + 0.7, p[2] - 0.2, p[2] + 0.6, 0x8c8c8a, 'b'); Z.post(*[m + n for m, n in zip(t.P(p[0], p[1]), O)], 0.5, 6)
            m = lambda s: tuple(p[i] + (q[i] - p[i]) * s for i in range(3)); e = m(0.55); t.bar('paint', (e[0], v, e[2]), (-e[0] * 0.02, v, hub - 5.2), 0.24, 0.26, PALE, 'az')
            for s in (0.12, 0.3, 0.48, 0.66, 0.84): e = m(s); f.bar('paint', (e[0] - 0.36, v * 1.12, e[2]), (e[0] + 0.36, v * 1.12, e[2]), 0.05, 0.1, 0x9fbcc4, '')
        t.box('paint', -0.75, 0.75, v - 0.42, v + 0.42, hub - 0.55, hub + 0.75, PALE); t.bar('paint', (-3.6, v, g + 7.1), (3.6, v, g + 7.1), 0.3, 0.3, PALE, 'az'); rail(f, [(-0.9, v - 0.6), (0.9, v - 0.6), (0.9, v + 0.6), (-0.9, v + 0.6)], 1.0, 0x5a6a74, 0.9, 2, y=hub + 0.75, close=True); f.tube('paint', [(0.6, v, hub + 0.8), (0.6, v, hub + 3.6)], 0.04, 0x3a4a54, 4)
    t.tube('paint', [(0, -3.4, hub), (0, 3.4, hub)], 0.3, 0x5a6a74, 8)
    for k in (-1, 1): disc(t, 'paint', (0, 3.36 * k, hub), (0, k, 0), 1.35, 0xd84a2a, 12, False, 0.2, 0.62); disc(t, 'lamp', (0, 3.4 * k, hub), (0, k, 0), 0.42, 0xffd070, 8, True); bulbs(f, [(1.15 * math.cos(TAU * i / 12 + 0.2), 3.42 * k, hub + 1.15 * math.sin(TAU * i / 12 + 0.2)) for i in range(12)], BULB, 0.07, (0, k, 0))
    # the ship itself, given in its own lengths: s along, w across, d up from the hub (all under it), swung by a
    P = lambda s, w, d: (s * math.cos(a) - d * math.sin(a), w, hub + s * math.sin(a) + d * math.cos(a)); D = lambda s, w, d: (s * math.cos(a) - d * math.sin(a), w, s * math.sin(a) + d * math.cos(a)); n = 14; HL = 6.7
    kl = lambda q: -11.9 + 4.6 * abs(q) ** 2.6; tp = lambda q: -9.75 + 3.4 * abs(q) ** 2.2; bm = lambda q: W * max(0.0, 1 - abs(q) ** 3.2) + 0.07; net = []
    for i in range(n + 1): q = 2 * i / n - 1; s = HL * math.sin(q * 1.35) / math.sin(1.35); net.append([P(s, bm(q) * w, kl(q) + (tp(q) - kl(q)) * h) for w, h in ((-1, 1), (-0.97, 0.62), (-0.74, 0.25), (-0.12, 0.0), (0.12, 0.0), (0.74, 0.25), (0.97, 0.62), (1, 1))])
    skin(t, 'boards', net, lambda i, j: 0x4a3626 if j == 3 else (SHIP, 0xa07234, 0xbc8c48)[(i + j) % 3], lambda i, j: D((i + 0.5 - n / 2) * 0.12, (j - 3) * 0.8, -1.0 if 1 < j < 5 else -0.2))
    for i in range(n):                                                                               # (its inside, its deck)
        q0, q1 = 2 * i / n - 1, 2 * (i + 1) / n - 1; A = [P(HL * math.sin(q * 1.35) / math.sin(1.35), w * bm(q) * 0.96, tp(q) - 0.55) for q, w in ((q0, -1), (q1, -1), (q1, 1), (q0, 1))]; t.face('boards', A, 0x6a4a30, D(0, 0, 1))
        for w in (-1, 1): t.bar('paint', P(HL * math.sin(q0 * 1.35) / math.sin(1.35), w * bm(q0), tp(q0)), P(HL * math.sin(q1 * 1.35) / math.sin(1.35), w * bm(q1), tp(q1)), 0.16, 0.2, 0x7a5228, 'az')
    for i in range(8):
        q = -0.78 + 1.56 * i / 7; s = HL * math.sin(q * 1.35) / math.sin(1.35); c = P(s, 0, tp(q) + 0.05); t.bar('paint', P(s, -bm(q) * 0.85, tp(q) - 0.05), P(s, bm(q) * 0.85, tp(q) - 0.05), 0.4, 0.45, 0xc23a30, '')
        for w in (-1, 1): e = P(s, w * (bm(q) + 0.12), tp(q) - 0.42); disc(t, 'paint', e, (0, w, 0), 0.6, 0xe8d8a8, 10); disc(t, 'paint', (e[0], e[1] + 0.02 * w, e[2]), (0, w, 0), 0.5, (0x2c62b8, 0xb83028, 0x2e8a4a, 0xd8a02c)[i % 4], 4, False, a, 0.42); disc(f, 'lamp', (e[0], e[1] + 0.05 * w, e[2]), (0, w, 0), 0.1, BULB, 6, True)
    for k in (-1, 1):
        p = [P(k * (HL - 0.05), 0, tp(1) - 0.3), P(k * (HL + 0.35), 0, tp(1) + 1.0), P(k * (HL + 0.1), 0, tp(1) + 2.1), P(k * (HL - 0.75), 0, tp(1) + 2.5), P(k * (HL - 1.15), 0, tp(1) + 1.9), P(k * (HL - 0.7), 0, tp(1) + 1.55)]; t.tube('paint', p, 0.2, 0xc89a50, 6)
        for w in (-1, 1): t.bar('paint', P(k * 3.4, w * 1.6, tp(0.42) + 0.1), (0, w * 2.35, hub), 0.16, 0.2, 0xdfe9ea, 'az'); t.bar('paint', P(k * 1.2, w * 1.7, tp(0.1) + 0.1), (0, w * 2.35, hub), 0.12, 0.14, 0xdfe9ea, 'az')
    # painted waves round its pit, the name, the way in
    for v, u0, u1 in ((4.4, -8.6, 8.6), (-4.4, -8.6, 8.6)):
        n = 22
        for i in range(n):
            p, q = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; b0, b1 = gy(t, p, v) - 0.3, gy(t, q, v) - 0.3; h = 1.75 + 0.3 * math.sin(i * 1.9); k = 1 if v > 0 else -1
            for e in (1, -1): t.face('paint', [(p, v + 0.03 * e, b0), (q, v + 0.03 * e, b1), (q, v + 0.03 * e, b1 + h * 0.8), ((p + q) / 2, v + 0.03 * e, (b0 + b1) / 2 + h + 0.25), (p, v + 0.03 * e, b0 + h * 0.8)], (0x2f9c8c, 0x3bb09a, 0x2a8a90)[i % 3], (0, e, 0))
        for m, n_ in (((u0, v), (u1, v)),): A = [t.P(*m), t.P(*n_)]; S.wall(*[(p[0] + O[0], p[1] + O[1]) for p in A], top=g + 1.6, both=True)
    word(t, 'VIIKINKILAIVA', 0, 4.5, g + 2.0, 0.95, 0xf6d88a, font=SERIF); t.bar('wood', (-5.2, 4.42, g + 2.45), (5.2, 4.42, g + 2.45), 0.08, 1.25, 0x5a3a24, ''); [t.bar('paint', (u, 4.4, g - 0.3), (u, 4.4, g + 1.9), 0.14, 0.14, 0x5a3a24, 'z') for u in (-4.6, 4.6)]
    h = Z.at(-265.9, 7971.6, 74.0); y = gy(h); h.box('boards', -1.1, 1.1, -0.9, 0.9, y - 0.3, y + 2.3, 0xa87a4a, 'bt'); [h.face('paint', [(-1.4, k * 1.25, y + 2.2), (1.4, k * 1.25, y + 2.2), (1.4, 0, y + 3.2), (-1.4, 0, y + 3.2)], 0x5a3a28, (0, k, 1.2)) for k in (-1, 1)]; [h.face('boards', [(k * 1.1, -0.9, y + 2.3), (k * 1.1, 0.9, y + 2.3), (k * 1.1, 0, y + 3.1)], 0xa87a4a, (k, 0, 0)) for k in (-1, 1)]; h.box('glass', -0.7, 0.7, 0.9, 0.93, y + 1.0, y + 1.9, 0x3a4a58, 'bn')


def dragon():
    """Lohikäärme: a green and gold dragon lying in a ring on its round deck, red crests on its back, its orange tail high in the air."""
    c = (-265.9, 7909.6); t = Z.at(*c); f = t.small(); Y = 41.45; GR, YL, OR = 0x2f9a4c, 0xe6c83a, 0xf08a28
    t.lathe('paint', 0, 0, [(7.0, 36.6), (7.0, Y - 0.35)], 0xd8d4c8, 28, False); t.lathe('paint', 0, 0, [(7.15, Y - 0.4), (7.15, Y), (6.9, Y + 0.02)], 0x3a8a58, 28, False); hoop(t, 'paint', 0, 0, 7.0, Y + 0.01, 0.6, Y + 0.02, 28, (0x4aa868, 0x3f9c5c)); dots(t, 0, 0, 7.02, 39.6, 7.03, YELLOW, 0.3, 20)
    S.post(*c, 7.0, Y + 0.9)
    ring = [(6.95 * math.cos(TAU * i / 28), 6.95 * math.sin(TAU * i / 28)) for i in range(28)]; rail(T.turn((c[0] - O[0], c[1] - O[1])), ring, 1.05, 0x2f9a5c, 1.6, 2, pick=0.3, y=Y, close=True)
    r = 4.7; n = 54; a0, a1 = math.radians(28), math.radians(352); net = []; m = 8
    for i in range(n + 1):
        s = i / n; a = a0 + (a1 - a0) * s; w = 0.78 * (0.55 + 0.45 * math.sin(math.pi * min(1, s * 1.5 + 0.12))) if s < 0.6 else 0.78 * (1 - 0.62 * ((s - 0.6) / 0.4) ** 1.3); h = Y + 0.35 + w * 0.85 + 0.22 * math.sin(s * TAU * 4.0); net.append([((r + w * math.cos(TAU * j / m)) * math.cos(a), (r + w * math.cos(TAU * j / m)) * math.sin(a), h + w * 1.05 * math.sin(TAU * j / m)) for j in range(m + 1)])
    mid = [tuple(sum(p[k] for p in q[:m]) / m for k in range(3)) for q in net]
    skin(t, 'paint', net, lambda i, j: (YL if (i + j) % 2 else 0x9cc83c) if j in (0, 3, 4, 7) else (GR if (i + j) % 2 else 0x57b048) if j in (1, 2) else 0xe8a03a, lambda i, j: tuple(net[i][j][k] + net[i][j + 1][k] - 2 * mid[i][k] for k in range(3)))
    for i in range(2, n - 6):                                                                        # (its crest of curling waves)
        p, q = net[i][2], net[i + 1][2]; u = 0.55 if i % 2 else 0.2; f_ = 0.28 + 0.12 * (i % 2); tip = (p[0] * 0.7 + q[0] * 0.3, p[1] * 0.7 + q[1] * 0.3, p[2] + 0.55 + f_ * 0.4)
        o = (p[0] - mid[i][0], p[1] - mid[i][1]); [t.face('paint', [(p[0], p[1], p[2] - 0.12), (q[0], q[1], q[2] - 0.12), tip], (0xd8243c, 0xf0506a)[i % 2], (o[0] * 0 + math.cos(a0 + (a1 - a0) * i / n) * k, math.sin(a0 + (a1 - a0) * i / n) * k, 0)) for k in (-1, 1)]
    for i in range(10):                                                                              # (seats on its back, arms to the middle)
        k = 4 + i * 4.3; j = int(k); p = mid[j]; a = math.atan2(p[1], p[0]); e = t.turn((p[0], p[1]), math.degrees(a) + 90); top = net[j][2][2]; e.box('paint', -0.42, 0.42, -0.42, 0.42, top - 0.35, top + 0.12, 0xc8283c); e.bar('paint', (-0.4, 0, top), (-0.5, 0, top + 0.62), 0.8, 0.12, 0xc8283c); e.bar('paint', (0.45, 0, top + 0.1), (0.45, 0, top + 0.45), 0.7, 0.05, 0x5a5a62)
        t.bar('paint', (0.9 * math.cos(a), 0.9 * math.sin(a), Y + 0.55), (3.9 * math.cos(a), 3.9 * math.sin(a), Y + 0.45), 0.16, 0.2, 0xe86a8c, 'az')
    # head and tail
    a = a0 - 0.05; h = t.turn((r * math.cos(a), r * math.sin(a)), math.degrees(a) - 90); t_ = [(-0.9, 0, Y + 1.0), (-0.1, 0, Y + 1.35), (0.45, 0, Y + 2.1), (0.45, 0, Y + 3.0), (0.75, 0, Y + 3.6)]; rad = (0.62, 0.56, 0.46, 0.4, 0.44)
    q = [[(p[0] + k * (0 if j_ else 0) + k * math.cos(TAU * j / 7) * (0.8 if 0 < i < 4 else 0.3), k * math.sin(TAU * j / 7), p[2] + (k * math.cos(TAU * j / 7) * (-0.35 if 0 < i < 4 else -0.9))) for j in range(8) for j_ in (0,)] for i, (p, k) in enumerate(zip(t_, rad))]; skin(h, 'paint', q, lambda i, j: YL if j in (0, 6) else (OR, 0xe06a24)[(i + j) % 2], lambda i, j: tuple(q[i][j][k] - t_[i][k] for k in range(3)))
    blob(h, 'paint', (0.95, 0, Y + 3.7), (0.6, 0.42, 0.42), 0xe8502a, 9, 5); h.bar('paint', (1.2, 0, Y + 3.7), (2.0, 0, Y + 3.55), 0.5, 0.26, 0xe8502a); h.bar('paint', (1.15, 0, Y + 3.4), (1.85, 0, Y + 3.1), 0.44, 0.14, 0xd83a24); h.face('paint', [(1.2, 0.2, Y + 3.5), (1.9, 0.18, Y + 3.38), (1.8, 0.18, Y + 3.18), (1.2, 0.2, Y + 3.42)], 0xf4efe0, (0, 1, 0)); blob(h, 'paint', (2.0, 0, Y + 3.72), (0.2, 0.26, 0.17), 0xf07a30, 6, 4)
    for k in (-1, 1):
        blob(h, 'paint', (1.2, 0.3 * k, Y + 3.98), (0.15, 0.13, 0.17), 0xf6f2e4, 6, 4); disc(h, 'paint', (1.34, 0.32 * k, Y + 4.0), (1, 0.3 * k, 0.1), 0.08, BLACK, 6); h.tube('paint', [(0.75, 0.25 * k, Y + 4.0), (0.4, 0.42 * k, Y + 4.5), (0.0, 0.4 * k, Y + 4.7)], 0.07, YL, 5); h.tube('paint', [(0.4, 0.42 * k, Y + 4.45), (0.55, 0.5 * k, Y + 4.85)], 0.05, YL, 4)
        [h.face('paint', [(0.6, 0.36 * k, Y + 3.8), (-0.25, 0.85 * k, Y + 4.05), (0.2, 0.42 * k, Y + 3.35)], 0x2f62b8, (0.3, e * k, 0)) for e in (1, -1)]
    for i in range(6): s = i / 5; [h.face('paint', [(0.7 - 0.9 * s, 0, Y + 4.1 - 1.9 * s), (0.45 - 0.9 * s, 0, Y + 3.7 - 1.9 * s), (0.0 - 0.75 * s, 0, Y + 4.55 - 1.9 * s)], (0xd8243c, YL)[i % 2], (0, k, 0)) for k in (-1, 1)]
    e = net[n - 1]; p = mid[n - 1]; g = t.turn((p[0], p[1]), math.degrees(a1) + 90); path = [(0, 0, p[2]), (0.7, 0, Y + 1.1), (1.0, 0, Y + 2.2), (0.55, 0, Y + 3.4), (0.75, 0, Y + 4.5), (1.35, 0, Y + 5.2)]; g.tube('paint', path[:3], 0.3, YL, 7); g.tube('paint', path[2:], 0.24, OR, 6)
    for d, l in ((-0.9, 0.9), (0.0, 1.35), (0.8, 1.2), (1.5, 0.85)): [g.face('paint', [(1.2, 0, Y + 4.9), (1.2 + l * math.cos(d + 0.9), 0, Y + 5.0 + l * math.sin(d + 0.9)), (1.45, 0, Y + 5.25)], (OR, 0xf6b03a)[l > 1], (0, k, 0)) for k in (-1, 1)]
    for y, s in ((2.0, 1), (3.0, -1)): [g.face('paint', [(0.9, 0, Y + y), (0.9 + 0.75 * s, 0, Y + y + 0.45), (0.8, 0, Y + y + 0.6)], (0xd8243c, OR)[y > 2], (0, k, 0)) for k in (-1, 1)]
    t.lathe('paint', 0, 0, [(1.0, Y), (1.0, Y + 0.7), (0.7, Y + 0.85), (0.55, Y + 1.5), (0.0, Y + 1.7)], 0x2f7a58, 10, False); bulbring(f, 0, 0, 7.17, Y - 0.2, 44)
    # its gate under a little pagoda roof
    e = Z.at(-257.8, 7910.4, 90.0 - 180.0); y = gy(e)
    for u in (-1.7, 1.7): e.box('paint', u - 0.14, u + 0.14, -0.14, 0.14, y - 0.2, y + 2.9, 0xc02a30, 'b'); e.box('paint', u - 0.24, u + 0.24, -0.24, 0.24, y - 0.2, y + 0.35, 0x2f7a58, 'b')
    pagoda(e, 0, 0, 2.5, 1.2, y + 2.8, 1.1, 0x2f8a58, GOLD); word(e, 'LOHIKÄÄRME', 0, 0.2, y + 2.35, 0.42, 0xffd24a); e.box('paint', -1.6, 1.6, -0.05, 0.14, y + 2.2, y + 2.85, 0xa82228)


def pagoda(t, u, v, a, b, y, h, col, tip=GOLD, under=0xa06a3a):
    """A roof with turned-up corners over a rectangle, half sides a and b."""
    C = [(-a, -b), (a, -b), (a, b), (-a, b)]; rd = max(0.0, a - b) * 0.9
    for i in range(4):
        p, q = C[i], C[(i + 1) % 4]; o = ((q[1] - p[1]), -(q[0] - p[0]), 0); m = 8; f = lambda s, k: (u + (p[0] + (q[0] - p[0]) * s) * (1 - 0.45 * k) , v + (p[1] + (q[1] - p[1]) * s) * (1 - 0.45 * k), y + 0.38 * h * k + 0.42 * h * abs(2 * s - 1) ** 3.0 * (1 - k)); r0 = lambda s: (u + max(-rd, min(rd, (p[0] + (q[0] - p[0]) * s))) * (1 if rd else 0), v, y + h)
        for j in range(m):
            s, e = j / m, (j + 1) / m; t.face('paint', [f(s, 0), f(e, 0), f(e, 1), f(s, 1)], col, (o[0], o[1], 1.5)); t.face('paint', [f(s, 1), f(e, 1), r0(e), r0(s)], dim(col, 1.08), (o[0], o[1], 1.2)); t.face('paint', [f(s, 0), f(e, 0), (*f(e, 0)[:2], f(e, 0)[2] + 0.12), (*f(s, 0)[:2], f(s, 0)[2] + 0.12)], tip, o)
    t.face('lamp', [(u + p[0] * 0.97, v + p[1] * 0.97, y) for p in C], under, (0, 0, -1), True)
    for k in ((-1, 1) if rd > 0.1 else (0,)): t.lathe('paint', u + rd * k, v, [(0.12, y + h - 0.05), (0.2, y + h + 0.15), (0.07, y + h + 0.28), (0.12, y + h + 0.4), (0.0, y + h + 0.75)], tip, 7, False)


def rapids():
    """Hurjakuru: a brown canyon of concrete with a waterfall, rafts like great tyres, its timber roofs and the boarded bridge over it."""
    BR, WT, FOAM = 0x8a6044, 0x4f7f7c, 0xdfeeee; CH = 1.5
    A = [(-258.5, 7927.5, 32.75), (-262, 7925.4, 32.7), (-266, 7924.6, 32.65), (-276, 7924.4, 32.6)]; B = [(-276, 7924.4, 32.6), (-287, 7923.5, 34.9), (-298, 7922.4, 37.2), (-304, 7921.4, 37.3), (-309, 7922.2, 37.3), (-313.4, 7925.4, 37.25), (-314.2, 7930.4, 37.15), (-311.5, 7934.8, 37.0), (-306, 7936.3, 36.4), (-299, 7936.0, 35.6), (-290, 7935.0, 33.8), (-278, 7933.4, 33.1), (-269, 7931.2, 32.85), (-262, 7929.3, 32.75)]
    for K, belt in ((A, 0), (B, 1)):
        C = smooth([L(p[0], p[1]) + (p[2],) for p in K], 2.6, False)
        for i in range(len(C) - 1):
            p, q = C[i], C[i + 1]; l = math.dist(p[:2], q[:2]) or 1; o = (-(q[1] - p[1]) / l, (q[0] - p[0]) / l); e = lambda s, w, y: (s[0] + o[0] * w, s[1] + o[1] * w, y); s = belt and p[0] + O[0] > -299 and p[1] + O[1] < 7924.8 and p[0] + O[0] < -275.5; fall = p[2] - q[2] > 0.2 and not s
            T.face('boards' if s else 'glass', [e(p, -CH, p[2]), e(q, -CH, q[2]), e(q, CH, q[2]), e(p, CH, p[2])], (0x6a5444, 0x5c4a3c)[i % 2] if s else WT, (0, 0, 1))
            if not s: [F.face('paint', [e(p, w, p[2] + 0.02), e(q, w * 0.8 + 0.2, q[2] + 0.02), e(q, w * 0.8 + 0.2 + g, q[2] + 0.02), e(p, w + g * 0.5, p[2] + 0.02)], FOAM, (0, 0, 1)) for w, g in (((-1.3, 0.35), (-0.5, 0.22), (0.35, 0.3), (1.0, 0.2)) if fall else ((-1.35 + 0.5 * (i % 3), 0.14),))]
            for k in (-1, 1):
                g = min(G(p[0] + O[0] + o[0] * k * 1.9, p[1] + O[1] + o[1] * k * 1.9), G(q[0] + O[0] + o[0] * k * 1.9, q[1] + O[1] + o[1] * k * 1.9)) - 0.4; h = 1.0 + 0.25 * math.sin(i * 1.3 + k); hq = 1.0 + 0.25 * math.sin((i + 1) * 1.3 + k)
                T.face('concrete', [e(p, k * CH, p[2] - 0.1), e(q, k * CH, q[2] - 0.1), e(q, k * CH, q[2] + hq), e(p, k * CH, p[2] + h)], (BR, 0x7c563e)[i % 2], (-o[0] * k, -o[1] * k, 0)); T.face('concrete', [e(p, k * CH, p[2] + h), e(q, k * CH, q[2] + hq), e(q, k * 1.85, q[2] + hq), e(p, k * 1.85, p[2] + h)], 0xa07a5c, (0, 0, 1))
                if g < min(p[2] + h, q[2] + hq): T.face('concrete', [e(p, k * 1.85, g), e(q, k * 1.85, g), e(q, k * 1.85, q[2] + hq), e(p, k * 1.85, p[2] + h)], (0x8a6a52, 0x7e604a)[i % 2], (o[0] * k, o[1] * k, 0))
    for K in ([(p[0], p[1]) for p in B[:9]], [(p[0], p[1]) for p in B[8:13]]): S.wall(*K, top=38.0, both=True)
    # the pool under the fall, the fall itself round the terrace over it
    c = (-222.0, 7900.0); pool = [L(c[0] + r * math.cos(math.radians(d)), c[1] + r * math.sin(math.radians(d))) for r, D in ((42.2, range(130, 150, 3)), (47.5, range(148, 128, -4))) for d in D]; flat(T, pool, 32.72, WT, 'glass', 40.0)
    n = 15; Q = lambda i, r: L(c[0] + r * math.cos(math.radians(130.5 + 18.0 * i / n)), c[1] + r * math.sin(math.radians(130.5 + 18.0 * i / n))); H = [(40.95, 41.72), (40.6, 41.98), (38.2, 42.15), (35.4, 42.4), (32.7, 42.75)]
    for i in range(n): a, b = Q(i, 41.6), Q(i + 1, 41.6); d = math.radians(130.5 + 18.0 * (i + 0.5) / n); T.face('drystone', [(*a, 32.3), (*b, 32.3), (*b, 41.0), (*a, 41.0)], 0x8a6a54, (math.cos(d), math.sin(d), 0))
    m = 84; W = [0.5 + 0.22 * math.sin(i * 0.31 + 1) + 0.2 * math.sin(i * 0.83) + 0.5 * (R.random() - 0.5) for i in range(m + 1)]; O_ = [0.12 * R.random() for _ in range(m + 1)]; TORN = {13: 1, 14: 2, 37: 2, 58: 1, 59: 1, 60: 2, 77: 1}
    for i in range(m):                                                                               # (one sheet of water in streaks, torn in places)
        s, e = n * i / m, n * (i + 1) / m; d = math.radians(130.5 + 18.0 * (i + 0.5) / m); o = (math.cos(d), math.sin(d), 0.1); b = max(0.0, min(1.0, W[i]))
        for q, ((y0, r0), (y1, r1)) in enumerate(zip(H, H[1:])):
            if q >= TORN.get(i, 9): continue
            T.face('milk', [(*Q(s, r1 + O_[i] * q), y1), (*Q(e, r1 + O_[i + 1] * q), y1), (*Q(e, r0 + O_[i + 1] * max(0, q - 1)), y0), (*Q(s, r0 + O_[i] * max(0, q - 1)), y0)], mixed(0x6f9aa2, 0xeaf4f4, min(1.0, max(0.0, b * 0.75 + 0.1 * q + 0.12 * math.sin(i * 1.7 + q * 2.1)))), o)
    for i in range(34): p = Q(n * (i + 0.5) / 34, 43.0 + 0.7 * R.random()); r = 0.22 + 0.24 * R.random(); blob(T if i % 2 else F, 'milk', (*p, 32.74), (r * 1.3, r * 1.3, r * 0.7), FOAM, 6, 2, 0.0)
    T.bar('concrete', (*Q(-0.3, 41.6), 41.0), (*Q(n / 2, 41.6), 41.0), 0.7, 0.35, 0x8a7a68, ''); T.bar('concrete', (*Q(n / 2, 41.6), 41.0), (*Q(n + 0.3, 41.6), 41.0), 0.7, 0.35, 0x8a7a68, ''); rail(T, [Q(i, 41.2) for i in range(0, n + 1, 3)], 1.05, IRON, 1.6, 2, y=41.1)
    for i in (0, n): S.wall(*[(p[0] + O[0], p[1] + O[1]) for p in ([Q(j, 41.4) for j in range(0, n + 1, 5)])], top=42.1, both=True) if i == 0 else None
    # rafts
    for x, z, y, seed in ((-262.5, 7926.6, 32.9, 1), (-289.0, 7923.4, 35.45, 2), (-305.0, 7921.6, 37.45, 3), (-285.0, 7934.4, 33.6, 4)):
        p = L(x, z); T.lathe('paint', *p, [(0.9, y - 0.1), (1.4, y), (1.5, y + 0.22), (1.4, y + 0.46), (1.1, y + 0.5)], 0x26262a, 14, False); T.lathe('paint', *p, [(1.18, y + 0.45), (1.22, y + 0.85), (1.1, y + 0.9), (1.0, y + 0.5), (0.35, y + 0.45), (0.3, y + 0.8), (0.0, y + 0.85)], 0xc87a2c, 14, False)
        for i in range(6): a = TAU * (i + 0.5) / 6 + seed; F.box('paint', p[0] + 0.8 * math.cos(a) - 0.2, p[0] + 0.8 * math.cos(a) + 0.2, p[1] + 0.8 * math.sin(a) - 0.2, p[1] + 0.8 * math.sin(a) + 0.2, y + 0.5, y + 0.72, 0x3a2a24, 'b')
    # the roofs over its station
    for name, y0, col, un in (('rapids3', 40.1, 0x8a4a38, 0xb8844c), ('rapids1', 40.1, 0x7a4034, 0xa8784a), ('rapids2', 39.8, 0x84483a, 0xa8784a)):
        P = [tuple(p) for p in PLAN[name]]; slab(T, [L(*p) for p in P], y0, y0 + 0.24, col, 0x4a3a30, un); m = len(P)
        for i in range(m):
            a, b = P[i], P[(i + 1) % m]; l = math.dist(a, b); k = max(1, round(l / 4.2)) if l > 2 else 0
            for j in range(k): q = (a[0] + (b[0] - a[0]) * (j + 0.06) / k, a[1] + (b[1] - a[1]) * (j + 0.06) / k); p = L(*q); T.bar('wood', (*p, min(G(*q), y0 - 3) - 0.3), (*p, y0), 0.24, 0.24, 0x5a4234, 'az')
            if l > 6: T.bar('wood', (*L(*a), y0 - 0.22), (*L(*b), y0 - 0.22), 0.16, 0.3, 0x5a4234, 'az'); swag(F, (*L(*a), y0 - 0.35), (*L(*b), y0 - 0.35), 0.25, 0.5, WARM, wire=False)
    D = [(-311.0, 7919.6), (-297.6, 7913.6), (-296.6, 7916.2), (-300.6, 7920.4), (-309.4, 7920.6)]; deck(D, 37.75, 0x6a4c3a); rail(T, [L(*p) for p in (D[0], D[1], D[2])], 1.05, 0x6a4c3a, 1.6, 2, y=37.75); S.wall(*D, D[0], top=38.8, both=True)
    # the covered bridge: from the dragon over the canyon to the circus kiosk
    K = [((-274.8, 7913.6), (-268.4, 7911.4)), ((-271.4, 7919.0), (-266.4, 7916.6)), ((-266.9, 7929.6), (-261.6, 7928.2)), ((-263.6, 7937.2), (-259.2, 7933.6)), ((-256.4, 7944.0), (-252.2, 7940.0)), ((-251.0, 7950.6), (-246.8, 7946.6))]; HY = [37.4, 36.75, 36.5, 36.5, 36.45, 34.42]; PL = (0x8a6040, 0x7c5638, 0x946a48)
    HY[0] = G(-271.6, 7912.5) + 0.06; HX = [tuple(p) for p in PLAN['hexroof']]
    for i in range(len(K) - 1):
        (a, b), (c_, d) = K[i], K[i + 1]; y, w = HY[i], HY[i + 1]; l = math.dist(a, c_); m = max(1, round(l / 1.2)); mix = lambda p, q, s: (p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s)
        if i == len(K) - 2:
            m = 14
            for j in range(m): s, e = j / m, (j + 1) / m; h, k = y + (w - y) * s - 0.02, y + (w - y) * e - 0.02; A, B, C, D_ = (L(*mix(a, c_, s)), L(*mix(b, d, s)), L(*mix(b, d, e)), L(*mix(a, c_, e))); T.face('boards', [(*A, h), (*B, h), (*C, h), (*D_, h)], PL[j % 3], (0, 0, 1)); T.face('paint', [(*D_, k), (*C, k), (*C, h), (*D_, h)], 0x4a3828, (c_[0] - a[0], c_[1] - a[1], 0))
            m = 0
        for j in range(m): s, e = j / m, (j + 1) / m; T.face('boards', [(*L(*mix(a, c_, s)), y + (w - y) * s), (*L(*mix(b, d, s)), y + (w - y) * s), (*L(*mix(b, d, e)), y + (w - y) * e), (*L(*mix(a, c_, e)), y + (w - y) * e)], PL[(i + j) % 3], (0, 0, 1)); T.face('paint', [(*L(*mix(a, c_, s)), y + (w - y) * s - 0.35), (*L(*mix(b, d, s)), y + (w - y) * s - 0.35), (*L(*mix(b, d, e)), y + (w - y) * e - 0.35), (*L(*mix(a, c_, e)), y + (w - y) * e - 0.35)], 0x3a2c24, (0, 0, -1))
        S.slab([a, b, d, c_], y if abs(y - w) < 0.02 else [(*a, y), (*b, y), (*c_, w)])
        for p, q, k in ((a, c_, -1), (b, d, 1)):
            P0, P1 = (*L(*p), y), (*L(*q), w); T.bar('wood', (P0[0], P0[1], y - 0.18), (P1[0], P1[1], w - 0.18), 0.2, 0.4, 0x6a4830, 'az')
            for h in (0.45, 0.8, 1.1): T.bar('paint', (P0[0], P0[1], y + h), (P1[0], P1[1], w + h), 0.08, 0.14 if h < 1 else 0.09, 0x7a5236, 'az')
            r = max(1, round(math.dist(p, q) / 2.0)); [T.bar('paint', (P0[0] + (P1[0] - P0[0]) * s, P0[1] + (P1[1] - P0[1]) * s, y + (w - y) * s - 0.2), (P0[0] + (P1[0] - P0[0]) * s, P0[1] + (P1[1] - P0[1]) * s, y + (w - y) * s + 1.1), 0.14, 0.14, 0x6a4830, 'a') for s in [x / r for x in range(r)]]
            for s in (0.0, 0.5):
                e = mix(p, q, s); g = min(G(*e), 34.0) if 0 < i < 4 else G(*e); h = y + (w - y) * s
                if h - g > 0.6: T.bar('wood', (*L(*e), g - 0.4), (*L(*e), h - 0.3), 0.3, 0.3, 0x54402f, 'az')
        S.wall(a, c_, top=max(y, w) + 1.1, low=min(y, w) - 0.8, both=True); S.wall(b, d, top=max(y, w) + 1.1, low=min(y, w) - 0.8, both=True)
        if i in (1, len(K) - 2):                                                                                      # (boarded up under the deck where it comes down to the ground, or a car that drove in under it was lifted through it)
            S.wall(a, b, top=y - 0.06, both=True); T.face('net', [(*L(*a), G(*a) - 0.3), (*L(*b), G(*b) - 0.3), (*L(*b), y - 0.3), (*L(*a), y - 0.3)], 0x4a3a2c, (c_[0] - a[0], c_[1] - a[1], 0))
    m = (-262.5, 7934.2); c0 = L(*m); H = [L(*p) for p in HX]; n = len(H); ey, tp_ = 39.5, 41.3
    for i in range(n):
        a, b = H[i], H[(i + 1) % n]; q = ((a[0] + b[0]) / 2 - c0[0], (a[1] + b[1]) / 2 - c0[1]); s = lambda p: (p[0] * 0.35 + c0[0] * 0.65, p[1] * 0.35 + c0[1] * 0.65, tp_ - 0.35); T.face('pantiles', [(*a, ey), (*b, ey), s(b), s(a)], 0x7a5a44, (*q, 9)); T.face('pantiles', [s(a), s(b), (*c0, tp_ + 0.35)], 0x86644c, (*q, 6)); T.face('paint', [(*a, ey - 0.18), (*b, ey - 0.18), (*b, ey + 0.02), (*a, ey + 0.02)], 0x4a3428, (*q, 0)); T.bar('wood', (*a, min(G(a[0] + O[0], a[1] + O[1]), 34.0) - 0.4), (*a, ey), 0.26, 0.26, 0x5a4232, 'az'); swag(F, (*a, ey - 0.2), (*b, ey - 0.2), 0.2, 0.45, WARM, wire=False)
    ceiling(T, [(*p, ey - 0.05) for p in H], (*c0, ey + 0.9), 0xb8844c)
    w = Z.at(-268.9, 7921.6, 58.0); word(w, 'HURJAKURU', 0, 0.1, 38.35, 0.95, (0xffc03a, 0xff9a2a), both=True); w.bar('wood', (-4.0, 0, 38.2), (4.0, 0, 38.2), 0.14, 0.26, 0x5a4232, ''); [w.bar('wood', (u, 0, 36.6), (u, 0, 39.4), 0.2, 0.2, 0x5a4232, '') for u in (-3.9, 3.9)]


def trucks():
    """Rekkaralli: small lorries on a concrete track with a red and yellow kerb, crates and pennants between; its station with cart wheels on the wall."""
    K = [(-318.4, 7905.2), (-314.2, 7900.4), (-307.0, 7898.8), (-302.8, 7901.8), (-299.4, 7905.8), (-297.6, 7909.6), (-303.0, 7910.6), (-309.0, 7910.4), (-315.0, 7909.6)]; C = [L(*p) + (0.0,) for p in K]; Q = smooth(C, 1.2); Q.append(Q[0])
    ribbon(T, 'concrete', Q, 2.3, 0xb8a68c, 0.1); n = len(Q)
    for s, w, col in ((-1.3, 0.34, (0xd8362c, 0xf0c832)), (1.3, 0.34, (0xd8362c, 0xf0c832)), (0.0, 0.1, (0x3c3c40,)), (0.24, 0.05, (0x6a6a70,)), (-0.24, 0.05, (0x6a6a70,))):
        E = []
        for i in range(n): a, b = Q[(i - 1) % (n - 1)], Q[(i + 1) % (n - 1)]; l = math.dist(a[:2], b[:2]) or 1; E.append((Q[i][0] - (b[1] - a[1]) / l * s, Q[i][1] + (b[0] - a[0]) / l * s, 0))
        ribbon(T if abs(s) > 1 else F, 'paint', E, w, col, 0.16)
    for q, col, cab, sd in ((0.03, 0xc02c30, 0xc02c30, 1), (0.3, 0x2c5cae, 0xe8e6dc, 2), (0.55, 0xe8e2d0, 0xe0b030, 3), (0.8, 0x7a7e86, 0x3f8a5a, 4)):
        i = int(q * (n - 1)); a, b = Q[i], Q[(i + 1) % (n - 1)]; e = T.turn((a[0], a[1]), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); y = gy(e) + 0.16
        e.box('paint', -1.35, 1.35, -0.42, 0.42, y + 0.22, y + 0.42, 0x3a3a40); e.box('paint', -1.35, 0.1, -0.5, 0.5, y + 0.42, y + (1.35 if sd != 2 else 0.85), col); e.box('paint', 0.15, 0.85, -0.48, 0.48, y + 0.42, y + 0.8, cab); e.box('glass', 0.2, 0.78, -0.44, 0.44, y + 0.8, y + 1.2, 0x3a4a5a, 'bt'); e.box('paint', 0.15, 0.85, -0.5, 0.5, y + 1.2, y + 1.3, cab); e.box('paint', 0.85, 1.4, -0.36, 0.36, y + 0.42, y + 0.8, cab); e.box('paint', 1.4, 1.45, -0.3, 0.3, y + 0.45, y + 0.76, 0xd8d4c8); e.bar('paint', (1.46, -0.52, y + 0.34), (1.46, 0.52, y + 0.34), 0.1, 0.14, 0xe0e0dc, '')
        for u in (-1.0, -0.6, 1.0): [F.turn((a[0], a[1]), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))).tube('paint', [(u, 0.36 * k, y + 0.2), (u, 0.52 * k, y + 0.2)], 0.2, 0x8a2a28 if sd == 1 else 0x26262a, 8) for k in (-1, 1)]
        for k in (-1, 1): disc(F.turn((a[0], a[1]), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), 'lamp', (1.47, 0.26 * k, y + 0.66), (1, 0, 0), 0.07, 0xfff0c8, 6, True)
    for x, z, r in ((-309.4, 7904.6, 3.4), (-304.4, 7905.4, 2.4), (-313.0, 7905.4, 2.2)): p = L(x, z); hoop(F, 'concrete', *p, r, gy(T, *p) + 0.06, 0.1, gy(T, *p) + 0.1, 12, 0x8a8a8c)
    for i, (x, z, d) in enumerate(((-311.6, 7903.6, 20), (-306.0, 7903.4, -14), (-301.6, 7906.8, 40), (-316.8, 7898.8, 30), (-296.6, 7903.0, 10))): e = Z.at(x, z, d); y = gy(e); crate(e, 'boards', (0, 0, y + 0.42), (1, 0, 0), (0, 1, 0), (0, 0, 1), (0.6, 0.45, 0.45), (0xb8844c, 0xa8743c, 0xc0905a)[i % 3]); e.small().box('boards', -0.65, 0.65, 0.42, 0.47, y + 0.1, y + 0.2, 0x7a5228, 'b')
    for i, (x, z) in enumerate(((-310.2, 7906.4), (-305.0, 7903.6), (-300.4, 7902.8), (-313.6, 7903.0), (-319.8, 7901.4))): p = L(x, z); y = G(x, z); F.tube('paint', [(*p, y - 0.2), (*p, y + 2.3)], 0.035, (0xd8362c, WHITE)[i % 2], 4); F.face('sheet', [(p[0] + 0.03, p[1], y + 2.25), (p[0] + 0.03, p[1], y + 1.75), (p[0] + 0.95, p[1] + 0.05, y + 1.95)], (0xf0c832, 0xd8362c, 0xf4f0e4)[i % 3], (0, 1, 0))
    for i in range(12): a = TAU * i / 12; p = L(-309.4 + 2.6 * math.cos(a), 7904.7 + 1.9 * math.sin(a)); y = G(p[0] + O[0], p[1] + O[1]) + 0.08; F.lathe('paint', *p, [(0.15, y), (0.03, y + 0.4)], 0xf06a24, 6)
    rail(T, [L(*p) for p in ((-320.6, 7903.2), (-315.2, 7898.2), (-306.8, 7896.8), (-300.8, 7899.6), (-296.4, 7905.6), (-294.8, 7910.0))], 1.05, IRON, 1.7, 2, pick=0.22); S.wall((-320.6, 7903.2), (-315.2, 7898.2), (-306.8, 7896.8), (-300.8, 7899.6), (-296.4, 7905.6), (-294.8, 7910.0), top=36.0, both=True)
    # the station: a house of two storeys, grey blue, its red and white gable over the way in, cart wheels
    P = [tuple(p) for p in PLAN['rekkahouse']]; c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); e = Z.at(*c, math.degrees(math.atan2(7911.2 - 7903.0, -280.6 + 285.9))); f = e.small(); g = min(gy(e, u, v) for u in (-4.6, 4.6) for v in (-2.0, 2.0)); BL = 0x7a90a8
    names = lambda W, w: None
    e.box('panels', -4.6, 4.6, -1.9, 1.9, g - 0.4, g + 2.5, 0xc8c4bc, 'bt'); e.box('paint', -5.0, 5.0, -2.3, 2.3, g + 2.5, g + 2.72, 0x9a3a30); e.box('boards', -4.6, 4.6, -1.7, 1.7, g + 2.72, g + 3.4, BL, 'bt'); e.box('lamp', -4.55, 4.55, -1.6, 1.6, g + 3.4, g + 4.6, 0x8a6a48, 'bt'); [e.box('paint', u - 0.12, u + 0.12, v - 0.12, v + 0.12, g + 2.72, g + 4.7, 0xe4ded0, 'bt') for u in (-4.5, -2.3, 2.3, 4.5) for v in (-1.7, 1.7)]
    for k in (-1, 1): e.face('metal', [(-5.1, 2.5 * k, g + 4.6), (5.1, 2.5 * k, g + 4.6), (5.1, 0, g + 5.5), (-5.1, 0, g + 5.5)], 0x4f6f94, (0, k, 2)); e.bar('paint', (-5.1, 2.5 * k, g + 4.6), (5.1, 2.5 * k, g + 4.6), 0.08, 0.26, 0xb83a30, ''); e.face('boards', [(5.0 * k, -2.3, g + 4.6), (5.0 * k, 2.3, g + 4.6), (5.0 * k, 0, g + 5.45)], 0xb83a30, (k, 0, 0))
    for k in (-1, 1):
        e.face('boards', [(-1.9, 2.75 * k, g + 4.5), (1.9, 2.75 * k, g + 4.5), (0, 2.75 * k, g + 5.8)], 0xc03a34, (0, k, 0)); [e.bar('paint', (q * 2.1, 2.78 * k, g + 4.42), (0, 2.78 * k, g + 5.9), 0.12, 0.16, 0xf0eadc, '') for q in (-1, 1)]; [e.face('metal', [(q * 2.1, 2.8 * k, g + 4.45), (0, 2.8 * k, g + 5.9), (0, 0, g + 5.9), (q * 2.1, 0, g + 4.45)], 0x4f6f94, (q, 0, 1.2)) for q in (-1, 1)]; [e.box('wood', q * 1.75 - 0.13, q * 1.75 + 0.13, 2.55 * k - 0.13, 2.55 * k + 0.13, g - 0.4, g + 4.5, 0xd8b0a8, 'bt') for q in (-1, 1)]
        for u in (-3.4, 3.4): f.lathe('paint', u, 0, [(0, 0)], 0, 3) if 0 else [f.bar('paint', (u, 1.98 * k, g + 3.1), (u + 0.62 * math.cos(TAU * i / 8), 1.98 * k, g + 3.1 + 0.62 * math.sin(TAU * i / 8)), 0.05, 0.05, 0x9a3a30, 'az') for i in range(8)]; [f.bar('paint', (u + 0.66 * math.cos(TAU * i / 12), 1.98 * k, g + 3.1 + 0.66 * math.sin(TAU * i / 12)), (u + 0.66 * math.cos(TAU * (i + 1) / 12), 1.98 * k, g + 3.1 + 0.66 * math.sin(TAU * (i + 1) / 12)), 0.09, 0.1, 0x9a3a30, 'az') for u in (-3.4, 3.4) for i in range(12)]
    word(e, 'REKKARALLI', 0, 2.86, g + 4.72, 0.42, 0xffe6b0); h = e.turn((0, 0), 180.0); word(h, 'REKKARALLI', 0, 2.86, g + 4.72, 0.42, 0xffe6b0); a = (e.P(-4.6, -1.9), e.P(4.6, -1.9), e.P(4.6, 1.9), e.P(-4.6, 1.9)); a = [(p[0] + O[0], p[1] + O[1]) for p in a]; S.solid(*c, math.degrees(math.atan2(7911.2 - 7903.0, -280.6 + 285.9)), 4.6, 1.9, g + 5)
    for u0, u1 in ((-3.9, -1.2), (1.2, 3.9)): f.box('glass', u0, u1, 1.9, 1.93, g + 0.9, g + 2.0, 0x33424f, 'bn'); f.box('paint', u0 - 0.08, u1 + 0.08, 1.9, 1.96, g + 0.8, g + 0.92, 0xf0eadc, 'n')


# ---------------------------------------------------------------- the small rides under the water tank
def fenced(c, r, h=1.05, col=IRON, gap=(0, 0), step=20):
    """A round fence about a ride, open between two angles."""
    A = [a for a in range(0, 361, step)]; P = [[]]
    for a in A:
        if gap[0] < a < gap[1]: P.append([]) if P[-1] else None
        else: P[-1].append(L(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))))
    for p in P:
        if len(p) > 1: rail(T, p, h, col, 1.8, 2, pick=0.25, stop=True)


def helicopters():
    """Helikopteri: eight dotted helicopters round a leaning mast with a clown's head."""
    c = (-229.2, 7954.7); t = Z.at(*c); f = t.small(); g = gy(t); PK, BL = 0xd8384a, 0x3f86c4; tx = 0.045; X = lambda h: tx * h
    t.lathe('paint', 0, 0, [(2.7, g - 0.4), (2.7, g + 0.15), (2.62, g + 0.18), (2.62, g + 1.0), (2.72, g + 1.04), (2.72, g + 1.22), (2.4, g + 1.3), (0.4, g + 1.45)], 0xf2cc34, 20, False); t.lathe('paint', 0, 0, [(2.74, g + 1.02), (2.74, g + 1.24)], 0xd83a2c, 20, False); dots(f, 0, 0, 2.63, g + 0.35, 2.63, (WHITE, 0x4a9ad8, PK), 0.13, 26); [around(t, 'HELIKOPTERI', 0, 0, 2.68, g + 0.42, 0.44, 0xe83428, m, 9.5) for m in (60, 240)]; S.post(*c, 2.7, g + 14)
    t.bar('paint', (0, 0, g + 1.2), (X(12.4), 0, g + 12.4), 0.62, 0.62, PK, 'a'); [t.bar('paint', (0.34 * a, 0.34 * b, g + 1.2), (X(12.4) + 0.34 * a, 0.34 * b, g + 12.4), 0.1, 0.1, BL if b > 0 else 0xf0c832, 'a') for a in (-1, 1) for b in (-1, 1)]
    for i in range(22): h = 1.6 + 0.49 * i; [f.bar('paint', (X(h) - 0.3, k * 0.36, g + h), (X(h) + 0.3, k * 0.36, g + h), 0.04, 0.05, BL, 'az') for k in (-1, 1)]
    h = g + 12.4; x = X(12.4); t.box('paint', x - 0.6, x + 0.6, -0.6, 0.6, h, h + 0.35, 0xd83a2c)
    for i in range(4):
        for j in range(4):
            for k in (-1, 1): p, q = x - 0.55 + 0.275 * i, h + 0.35 + 0.42 * j; c_ = (0xf6ecd8, 0xd83a2c)[(i + j) % 2]; t.face('paint', [(p, 0.55 * k, q), (p + 0.275, 0.55 * k, q), (p + 0.275, 0.55 * k, q + 0.42), (p, 0.55 * k, q + 0.42)], c_, (0, k, 0)); t.face('paint', [(x + 0.55 * k, p - x, q), (x + 0.55 * k, p - x + 0.275, q), (x + 0.55 * k, p - x + 0.275, q + 0.42), (x + 0.55 * k, p - x, q + 0.42)], c_, (k, 0, 0))
    for k in (-1, 1): [disc(t, 'paint', (x + e, 0.57 * k, h + 1.45), (0, k, 0), 0.17, WHITE, 8) or disc(t, 'paint', (x + e, 0.58 * k, h + 1.43), (0, k, 0), 0.08, 0x2a5ab0, 6) for e in (-0.25, 0.25)]; blob(t, 'paint', (x, 0.62 * k, h + 1.1), (0.16, 0.16, 0.16), 0xe83428, 7, 4); t.face('paint', [(x - 0.32, 0.57 * k, h + 0.8), (x + 0.32, 0.57 * k, h + 0.8), (x + 0.12, 0.57 * k, h + 0.6), (x - 0.12, 0.57 * k, h + 0.6)], 0x8a1a20, (0, k, 0))
    t.lathe('paint', x, 0, [(0.95, h + 2.02), (0.95, h + 2.1), (0.62, h + 2.12), (0.6, h + 2.6), (0.35, h + 2.85), (0.0, h + 2.9)], 0x2a2a34, 12, False)
    for i in range(8):
        a = TAU * i / 8 + 0.2; H = g + 7.2; o = (math.cos(a), math.sin(a)); cx = X(7.2); p, q = (cx + 0.5 * o[0], 0.5 * o[1], H - 0.6), (cx + 5.0 * o[0], 5.0 * o[1], H + 0.35 * (i % 2)); t.bar('paint', p, q, 0.24, 0.34, 0x3a8ec8, 'az'); t.bar('paint', (cx + 0.4 * o[0], 0.4 * o[1], H - 2.0), (cx + 2.6 * o[0], 2.6 * o[1], H - 0.25), 0.12, 0.14, 0x3a8ec8, 'az'); [f.bar('paint', (p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s, H - 0.55 + 0.6 * s), (p[0] + (q[0] - p[0]) * (s + 0.02), p[1] + (q[1] - p[1]) * (s + 0.02), H - 0.55 + 0.6 * s), 0.27, 0.12, 0xbfe0f0, '') for s in (0.2, 0.32, 0.44, 0.56, 0.68, 0.8)]
        C = ((0xe8f0f0, 0x2f5fae), (0xf0c832, 0x2f7ab8), (0xd8404a, 0xf4efe0), (0x33539c, 0xf0f0ea))[i % 4]; e = t.turn((q[0], q[1]), math.degrees(a) + 90); y = q[2] - 0.9
        blob(e, 'paint', (0, 0, y), (1.0, 0.62, 0.55), C[0], 9, 5, squash=0.85); blob(e, 'glass', (0.45, 0, y + 0.18), (0.62, 0.52, 0.42), 0x4a6a80, 7, 4); e.bar('paint', (-0.7, 0, y + 0.1), (-1.75, 0, y + 0.32), 0.26, 0.28, C[0], 'a'); e.bar('paint', (-1.6, 0, y + 0.2), (-1.95, 0, y + 0.85), 0.08, 0.34, C[1]); [e.bar('paint', (-0.6, 0.66 * k, y - 0.45), (0.65, 0.66 * k, y - 0.45), 0.22, 0.24, C[1], '') for k in (-1, 1)]; e.bar('paint', (0, 0, y + 0.5), (0, 0, y + 0.95), 0.1, 0.1, BL)
        for k in range(3): w = TAU * k / 3 + i; e.bar('paint', (0, 0, y + 0.95), (1.25 * math.cos(w), 1.25 * math.sin(w), y + 1.02), 0.13, 0.04, 0xf0c832, 'a')
        for k in (-1, 1): [disc(e.small(), 'paint', (u, 0.6 * k * (1 - 0.12 * abs(u)), y - 0.1), (0, k, 0), 0.1, C[1], 6) for u in (-0.55, -0.15, 0.2)]
    fenced(c, 6.4, 1.0, IRON, (20, 60))
    for (px, pz, d, txt) in ((-222.3, 7957.5, -28.0, 'LIPUT'), (-221.5, 7964.6, 4.0, 'JÄÄTELÖ')):
        e = Z.at(px, pz, d); y = gy(e) - 0.05; s = e.small(); e.box('boards', -1.9, 1.9, -1.2, 1.2, y - 0.2, y + 1.0, 0xc8302c, 'bt'); e.box('paint', -1.95, 1.95, -1.25, 1.25, y + 1.0, y + 1.1, 0xf4eee0, ''); e.box('glass', -1.8, 1.8, -1.1, 1.1, y + 1.1, y + 2.15, 0x3a4a58, 'bt'); [e.box('paint', u - 0.07, u + 0.07, v - 0.07, v + 0.07, y + 1.1, y + 2.2, 0xf4eee0, 'bt') for u in (-1.85, -0.6, 0.6, 1.85) for v in (-1.15, 1.15)]
        A = [(-2.1 + 4.2 * j / 8, y + 2.2 + 0.75 * math.sin(math.pi * j / 8)) for j in range(9)]
        for (u0, y0), (u1, y1) in zip(A, A[1:]): e.face('paint', [(u0, -1.5, y0), (u1, -1.5, y1), (u1, 1.5, y1), (u0, 1.5, y0)], 0xc8302c, ((u0 + u1) / 2, 0, 2)); [e.face('paint', [(u0, 1.5 * k, y + 2.15), (u1, 1.5 * k, y + 2.15), (u1, 1.5 * k, y1), (u0, 1.5 * k, y0)], 0xf0c040, (0, k, 0)) for k in (-1, 1)]
        word(e, txt, 0, 1.52, y + 2.3, 0.4, 0xd82a24); [disc(s, 'paint', (u, 1.24, y + 0.12), (0, 1, 0), 0.42, 0x2a2a2e, 10) or disc(s, 'paint', (u, 1.26, y + 0.12), (0, 1, 0), 0.3, 0xd8b03a, 8, False, 0, 0.35) for u in (-1.3, 1.3)]; S.solid(px, pz, d, 1.95, 1.25, y + 2.5)


def magia():
    """Magia: a black disc with red seats turned out all round its edge, tilted high on a dark arm, a striped counterweight behind it."""
    c = (-210.9, 7962.3); t = Z.at(*c, -150.0); f = t.small(); g = gy(t); DK = 0x3a3c44
    hoop(t, 'concrete', 0, 0, 8.4, g + 0.12, 0.2, g + 0.16, 24, (0xb8b4ac, 0xaca8a0)); t.lathe('paint', 0, 0, [(2.3, g - 0.2), (2.3, g + 0.6), (2.0, g + 0.75), (0.9, g + 0.8)], DK, 16, False); bulbring(f, 0, 0, 2.32, g + 0.45, 24, 0xff5a4a); S.post(*c, 2.6, g + 9)
    hub = (0.6, 0, g + 3.4); t.bar('paint', (-0.6, 0, g + 0.7), hub, 1.1, 1.2, DK, 'a'); t.tube('paint', [(hub[0], -1.0, hub[2]), (hub[0], 1.0, hub[2])], 0.75, 0x54565e, 10); ds = (4.3, 0, g + 6.9); cw = (-4.4, 0, g + 2.6)
    for k in (-1, 1): t.bar('paint', (hub[0], 0.85 * k, hub[2]), (ds[0] - 0.4, 0.35 * k, ds[2] - 0.7), 0.4, 0.8, DK, 'a'); t.bar('paint', (hub[0], 0.85 * k, hub[2]), (cw[0] + 1.4, 0.85 * k, cw[2] + 0.3), 0.4, 0.8, DK, 'a')
    e = t.turn((cw[0], 0)); y = cw[2]; e.box('paint', -1.9, 1.7, -1.35, 1.35, y - 0.8, y + 0.7, BLACK); n = 13
    for i in range(n):                                                                               # (its sides: a dazzle of black and white, a red triangle)
        u0 = -1.9 + 3.6 * i / n
        for k in (-1, 1): h = [(u0, y - 0.75), (u0 + 3.6 / n, y - 0.75), (u0 + 3.6 / n - 0.35 * (1 if i % 4 < 2 else -1) * 0, y + 0.68), (u0 - 0.0, y + 0.68)]; s = 0.32 if i < n / 2 else -0.32; t.face('paint', [(cw[0] + max(-1.9, min(1.7, u0 - s)), 1.37 * k, y - 0.78), (cw[0] + max(-1.9, min(1.7, u0 + 3.6 / n - s)), 1.37 * k, y - 0.78), (cw[0] + max(-1.9, min(1.7, u0 + 3.6 / n + s)), 1.37 * k, y + 0.68), (cw[0] + max(-1.9, min(1.7, u0 + s)), 1.37 * k, y + 0.68)], WHITE if i % 2 else BLACK, (0, k, 0))
        v0 = -1.35 + 2.7 * i / n; [t.face('paint', [(cw[0] + a_, v0, y + 0.72), (cw[0] + a_, v0 + 2.7 / n, y + 0.72), (cw[0] + b_, v0 + 2.7 / n + d_, y + 0.72), (cw[0] + b_, v0 + d_, y + 0.72)], WHITE if (i + j) % 2 else BLACK, (0, 0, 1)) for j, (a_, b_, d_) in enumerate(((-1.9, -0.7, 0.0), (-0.7, 0.5, 0.0), (0.5, 1.7, 0.0)))]
    for k in (-1, 1): t.face('paint', [(cw[0] - 0.45, 1.39 * k, y - 0.45), (cw[0] + 0.45, 1.39 * k, y - 0.45), (cw[0], 1.39 * k, y + 0.4)], 0xe0342c, (0, k, 0)); t.face('paint', [(cw[0] - 0.22, 1.4 * k, y - 0.32), (cw[0] + 0.22, 1.4 * k, y - 0.32), (cw[0], 1.4 * k, y + 0.12)], WHITE, (0, k, 0))
    N = (-math.sin(math.radians(24)), 0.18, math.cos(math.radians(24))); m = math.sqrt(sum(q * q for q in N)); N = tuple(q / m for q in N); A = (math.cos(math.radians(24)), 0, math.sin(math.radians(24))); B = (N[1] * A[2] - N[2] * A[1], N[2] * A[0] - N[0] * A[2], N[0] * A[1] - N[1] * A[0])
    P = lambda r, a, h: tuple(ds[i] + r * (math.cos(a) * A[i] + math.sin(a) * B[i]) + h * N[i] for i in range(3)); n = 20
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; o = tuple(math.cos((a + b) / 2) * A[q] + math.sin((a + b) / 2) * B[q] for q in range(3)); neg = tuple(-q for q in N)
        for r0, r1, col in ((0.0, 0.75, WHITE), (0.75, 1.75, DK), (1.75, 2.0, (YELLOW, BLACK)[i % 2]), (2.0, 4.1, (0x3a3c42, 0x44464e)[i % 2])): t.face('paint', [P(r0, a, 0.02), P(r1, a, 0.02), P(r1, b, 0.02), P(r0, b, 0.02)] if r0 else [P(0, 0, 0.3), P(r1, a, 0.25), P(r1, b, 0.25)], col, N)
        t.face('lamp', [P(0.3, a, -0.35), P(4.1, a, -0.25), P(4.1, b, -0.25), P(0.3, b, -0.35)], 0x3a3c44, neg, True); t.face('paint', [P(4.1, a, -0.27), P(4.1, b, -0.27), P(4.1, b, 0.1), P(4.1, a, 0.1)], 0xc82c30, o)
        for h, w in ((0.0, 0.0),): c_ = (a + b) / 2; q0, q1 = P(3.6, c_, 0.45), P(4.35, c_, 0.45); t.bar('paint', q0, q1, 0.62, 0.3, 0xd82c2c, ''); t.bar('paint', P(3.55, c_, 0.3), P(3.42, c_, 1.65), 0.6, 0.2, 0xd82c2c, 'a'); [f.bar('paint', P(3.65, c_ + 0.06 * k, 1.5), P(4.1, c_ + 0.055 * k, 0.75), 0.09, 0.09, 0x3a3a40, '') for k in (-1, 1)]
    bulbs(f, [P(2.6, TAU * i / 24, -0.33) for i in range(24)], 0xffb45a, 0.09, [tuple(-q for q in N)] * 24); bulbs(f, [P(4.14, TAU * i / 40, -0.08) for i in range(40)], 0xff6a50, 0.07, [tuple(math.cos(TAU * i / 40) * A[q] + math.sin(TAU * i / 40) * B[q] for q in range(3)) for i in range(40)]); fenced(c, 8.7, 1.05, 0x2f3036, (100, 135))
    for i in range(9): a = math.radians(20 + 9.5 * i); S.plant(c[0] + 9.6 * math.cos(a), c[1] + 9.6 * math.sin(a), 2.3, 1.0, 16)
    e = Z.at(-215.9, 7954.6, 205.0); y = gy(e); e.box('paint', -1.6, 1.6, -0.06, 0.06, y + 2.3, y + 3.2, BLACK); [e.bar('paint', (k * 1.5, 0, y - 0.2), (k * 1.5, 0, y + 3.2), 0.12, 0.12, 0xd82c2c, 'a') for k in (-1, 1)]; [word(e.turn((0, 0), q), 'MAGIA', 0, 0.075, y + 2.48, 0.6, 0xff5a44) for q in (0, 180)]


def hiphop():
    """Hiphop: a small yellow drop tower with a ball of studs on top."""
    c = (-193.8, 7961.3); t = Z.at(*c, -20.0); f = t.small(); g = gy(t); H = 8.2; YE, BL = 0xf2c82e, 0x2f62b8; S.post(*c, 1.6, g + 9)
    t.box('paint', -1.9, 1.9, -1.7, 1.7, g - 0.4, g + 0.5, 0xc82c30, 'b'); t.box('paint', -0.75, 0.75, -0.75, 0.75, g + 0.5, g + H, YE, 'bt'); [t.bar('paint', (0.78 * a, 0.78 * b, g + 0.5), (0.78 * a, 0.78 * b, g + H), 0.14, 0.14, BL, 'a') for a in (-1, 1) for b in (-1, 1)]
    for i in range(10):
        for k in (-1, 1): y = g + 1.1 + 0.72 * i; disc(f, 'paint', (0.25 * (1 if i % 2 else -1), 0.76 * k, y), (0, k, 0), 0.24, (0xf08ab0, 0xe8502a, WHITE)[i % 3], 5, False, 0.3, 0.45); disc(f, 'paint', (0.76 * k, 0.25 * (1 if i % 2 else -1), y), (k, 0, 0), 0.24, (0xe8502a, BL, 0xf08ab0)[i % 3], 5, False, 0.3, 0.45)
    t.box('paint', -0.9, 0.9, -0.9, 0.9, g + H, g + H + 0.2, BL); t.box('paint', -1.25, 1.25, -1.05, 1.05, g + H + 0.2, g + H + 1.15, YE)
    for k in (0, 180): e = t.turn((0, 0), k); word(e, 'HIP HOP', 0, 1.07, g + H + 0.4, 0.56, 0xe8302a)
    y = g + H + 2.1; blob(t, 'paint', (0, 0, y), (1.0, 1.0, 1.0), lambda i, j: (0xe8502a, 0xf2b02e, 0xd83a2c)[(i + j) % 3], 14, 8)
    for j in range(5): h = -0.8 + 0.4 * j; r = math.cos(h); m = 14; [blob(f, 'lamp', (1.04 * r * math.cos(TAU * (i + 0.5 * (j % 2)) / m), 1.04 * r * math.sin(TAU * (i + 0.5 * (j % 2)) / m), y + 1.04 * math.sin(h)), (0.08, 0.08, 0.08), (0xffd060, 0xff7a4a)[i % 2], 4, 2) for i in range(m)]
    for k in (1,): s = t.turn((0, 0), 0); s.box('paint', -1.6, 1.6, 0.85, 1.6, g + 3.0, g + 3.5, 0xd82c2c); s.bar('paint', (-1.6, 0.95, g + 3.95), (1.6, 0.95, g + 3.95), 0.18, 0.95, 0xd82c2c); [f.bar('paint', (-1.2 + 0.6 * i, 1.0, g + 4.3), (-1.2 + 0.6 * i, 1.45, g + 3.6), 0.12, 0.08, BLACK, '') for i in range(5)]
    bulbs(f, [(k * 0.8, 0.8, g + 0.9 + 0.5 * i) for i in range(15) for k in (-1, 1)], BULB, 0.055, (0, 1, 0)); fenced(c, 3.6, 1.0, 0x2f62b8, (80, 110))


def drums():
    """Rumpukaruselli: painted drums to sit in, turning round a middle of piano keys under a striped dome."""
    c = (-207.6, 7939.6); t = Z.at(*c); f = t.small(); g = gy(t) + 0.12; S.post(*c, 1.5, g + 3); hoop(t, 'boards', 0, 0, 4.2, g, 0.5, g + 0.02, 20, (0x9a7a58, 0x8a6c4c)); t.lathe('paint', 0, 0, [(4.2, g - 0.5), (4.2, g + 0.01)], 0xc83a5a, 20, False)
    hoop(t, 'paint', 0, 0, 1.25, g, 1.25, g + 0.5, 16, 0x2f8a5a); hoop(t, 'paint', 0, 0, 1.2, g + 0.5, 1.2, g + 1.6, 32, (WHITE, 0xf4f2ea, BLACK, WHITE)); hoop(t, 'paint', 0, 0, 1.42, g + 1.6, 1.42, g + 1.95, 16, (0xd83a4a, 0xf2c82e)); hoop(t, 'paint', 0, 0, 1.42, g + 1.95, 1.2, g + 2.5, 16, (0x2f62b8, 0xd83a2c, WHITE)); hoop(t, 'paint', 0, 0, 1.2, g + 2.5, 0.1, g + 3.1, 16, (0x2f62b8, 0xd83a2c, WHITE)); blob(t, 'lamp', (0, 0, g + 3.25), (0.22, 0.22, 0.22), WARM, 8, 4)
    for i in range(6):
        a = TAU * i / 6 + 0.3; u, v = 3.05 * math.cos(a), 3.05 * math.sin(a); C = ((0x2fae7a, 0x5a8ad0, 0xf08ab0), (0x3f9ad8, 0xf2c82e, 0xf2c82e), (0xf2c82e, 0xd8443c, 0x2fae7a), (0xf08ab0, 0x7a5ac0, 0x3f9ad8))[i % 4]; y = g + 0.15; n = 16
        hoop(t, 'paint', u, v, 0.82, y + 0.1, 0.82, y + 0.8, n, C[0]); hoop(t, 'paint', u, v, 0.92, y, 0.92, y + 0.16, n, C[2]); hoop(t, 'paint', u, v, 0.92, y + 0.78, 0.92, y + 0.94, n, C[2]); hoop(t, 'paint', u, v, 0.92, y + 0.94, 0.74, y + 0.94, n, C[2]); hoop(t, 'paint', u, v, 0.74, y + 0.94, 0.7, y + 0.35, n, 0xb8302c, inside=True); hoop(t, 'paint', u, v, 0.7, y + 0.35, 0.05, y + 0.36, n, 0x8a2a28); t.lathe('paint', u, v, [(0.08, y + 0.35), (0.08, y + 0.9), (0.3, y + 0.92), (0.0, y + 0.96)], 0xd8d8d0, 8, False)
        for j in range(8): b = TAU * j / 8; o = (math.cos(b), math.sin(b), 0); p = lambda d, h: (u + 0.835 * math.cos(b + d), v + 0.835 * math.sin(b + d), y + h); f.face('paint', [p(-0.3, 0.76), p(0.3, 0.76), p(0, 0.18)], C[1], o); disc(f, 'paint', (u + 0.85 * math.cos(b + TAU / 16), v + 0.85 * math.sin(b + TAU / 16), y + 0.3), (math.cos(b + TAU / 16), math.sin(b + TAU / 16), 0), 0.08, (0xf0502a, YELLOW, 0x35c060)[j % 3], 6)
        t.bar('paint', (1.2 * math.cos(a), 1.2 * math.sin(a), g + 0.3), (u * 0.75, v * 0.75, g + 0.25), 0.2, 0.14, WHITE, '')
    fenced(c, 4.9, 1.0, 0x2c2c32, (40, 80))


def core():
    """Matka maan ytimeen: a climbing yard between the dragon and the drums: a big creature of boards with its blue hands up, a timber tower, steel slides, a barrel to crawl through."""
    c = (-226.0, 7945.6); t = Z.at(*c); f = t.small(); g = max(gy(t), gy(t, 0, -1.5)) + 0.05; GB, PK, PP, HB = 0x8a8690, 0xe07a94, 0xf0c4c8, 0x38b0e8; A = lambda r, d, y: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), y); carpet(Z, [(-230.4, 7943.0), (-219.6, 7944.4), (-219.4, 7948.8), (-229.0, 7949.4)], (0x6a6258,), lift=0.05, part='floor')
    for i in range(8):                                                                          # (its skirt of boards, open between them; its body, its hood)
        a, b = 45 * i, 45 * (i + 1); m = a + 22.5; o = (math.cos(math.radians(m)), math.sin(math.radians(m)), 0.5)
        for k in range(4): d0, d1 = a + 11.25 * k + 1.2, a + 11.25 * (k + 1) - 1.2; t.face('boards', [A(2.05, d0, g - 0.3), A(2.05, d1, g - 0.3), A(1.15, d1, g + 1.55), A(1.15, d0, g + 1.55)], (PP, 0xf4e6e4)[k % 2], o); t.face('boards', [A(2.03, d0, g - 0.3), A(2.03, d1, g - 0.3), A(1.13, d1, g + 1.55), A(1.13, d0, g + 1.55)], 0x6a5054, tuple(-x for x in o))
        t.face('boards', [A(1.2, a, g + 1.5), A(1.2, b, g + 1.5), A(1.0, b, g + 2.5), A(1.0, a, g + 2.5)], PK, o); t.face('boards', [A(1.35, a, g + 2.4), A(1.35, b, g + 2.4), A(0.75, b, g + 2.95), A(0.75, a, g + 2.95)], GB, (o[0], o[1], 1.2)); t.face('boards', [A(0.82, a, g + 2.9), A(0.82, b, g + 2.9), A(0.85, b, g + 3.7), A(0.85, a, g + 3.7)], 0xe8c8a8 if 45 < m < 135 else GB, o); t.face('boards', [A(1.1, a, g + 3.62), A(1.1, b, g + 3.62), A(0.2, b, g + 5.1), A(0.2, a, g + 5.1)], GB, (o[0], o[1], 0.7)); t.bar('paint', A(1.24, a, g + 1.55), A(1.24, b, g + 1.55), 0.1, 0.12, 0xb84a68, 'az')
    t.lathe('paint', 0, 0, [(0.24, g + 5.05), (0.28, g + 5.3), (0.0, g + 5.35)], 0xe8c86a, 8, False)
    for k in (-1, 1): disc(t, 'paint', (0.3 * k, 0.86, g + 3.36), (0, 1, 0), 0.17, WHITE, 9); disc(t, 'paint', (0.3 * k, 0.875, g + 3.34), (0, 1, 0), 0.08, BLACK, 6); t.bar('wood', (0.95 * k, 0, g + 2.6), (2.15 * k, -0.4 + 0.1 * k, g + 3.7), 0.24, 0.24, GB, 'a'); h = t.turn((2.2 * k, -0.4 + 0.1 * k), 0.0); [h.box('paint', *q, -0.05, 0.05, *w, HB, '') for q, w in (((-0.32, 0.32), (g + 3.6, g + 4.05)), ((-0.32, -0.16), (g + 4.05, g + 4.5)), ((-0.09, 0.07), (g + 4.05, g + 4.6)), ((0.14, 0.3), (g + 4.05, g + 4.5)), ((-0.5, -0.32) if k > 0 else (0.32, 0.5), (g + 3.7, g + 3.95)))]
    f.tube('paint', [(0.3 * math.cos(a), 0.88, g + 3.16 + 0.14 * math.sin(a)) for a in (3.4, 4.0, 4.71, 5.4, 6.0)], 0.03, 0xa83a4a, 4); [disc(f, 'paint', (*A(1.12 - 0.09 * 0, 90, 0)[:2], g + h), (0, 1, 0.2), 0.09, YELLOW, 7) for h in (1.8, 2.15)]; S.post(*c, 1.9, g + 3)
    # the timber tower: a six-cornered deck, a hut on it, steps
    e = Z.at(-221.8, 7945.0, 8.0); s = e.small(); h = max(gy(e, 0, 1), gy(e)) - 0.1; WDC = 0xb89a70; H = [(1.25 * math.cos(math.radians(a)), 1.25 * math.sin(math.radians(a))) for a in range(0, 360, 60)]; slab(e, H, h + 1.6, h + 1.75, 0xc0a47c, 0xa08660, None, 'boards', 'boards'); [e.bar('wood', (*p, h - 0.5), (*p, h + 2.7), 0.16, 0.16, WDC, 'a') for p in H]
    for a, b in list(zip(H, H[1:] + H[:1]))[2:] + [(H[0], H[1])]: [s.bar('wood', (*a, h + y), (*b, h + y), 0.06, 0.1, WDC, 'az') for y in (2.15, 2.6)]; s.bar('wood', (*a, h + 0.1), (*b, h + 1.6), 0.09, 0.09, 0x9a7e58, 'az')
    e.box('boards', -0.5, 0.6, -2.4, -1.15, h + 1.6, h + 3.3, 0xc8a87a, 'b'); e.box('boards', -0.65, 0.75, -2.55, -1.0, h + 3.3, h + 3.42, HB, ''); [e.box('boards', -0.75, 0.75, 1.0 + 0.55 * i, 1.5 + 0.55 * i, h + 1.35 - 0.4 * i, h + 1.43 - 0.4 * i, 0xc8ae86, '') for i in range(4)]; [e.bar('wood', (k * 0.8, 0.95, h + 1.5), (k * 0.8, 3.2, h - 0.15), 0.08, 0.22, WDC, 'az') for k in (-1, 1)]; S.solid(-221.8, 7945.4, 8.0, 1.4, 2.4, h + 3)
    # the steel slides down the bank, the barrel, a fence, the name
    k = Z.at(-219.6, 7940.4); y = gy(k); k.box('boards', -0.7, 0.7, -0.7, 0.7, y - 0.4, y + 1.7, 0x8a6a4a, 'b'); k.box('paint', -0.9, 0.9, -0.9, 0.9, y + 1.7, y + 1.85, 0x7a4a34, '')
    for x0, z0, x1, z1 in ((-220.6, 7940.4, -222.3, 7943.6), (-219.2, 7941.2, -219.6, 7944.8)): P = [(x0, z0), (x0 * 0.7 + x1 * 0.3, z0 * 0.7 + z1 * 0.3), (x0 * 0.35 + x1 * 0.65, z0 * 0.35 + z1 * 0.65), (x1, z1)]; T.tube('metal', [(*L(*p), max(G(*p), 38.6) + q) for p, q in zip(P, (0.95, 0.75, 0.55, 0.45))], 0.42, 0xc8d0d6, 9)
    a, b = (-230.0, 7938.7), (-230.4, 7941.2); T.tube('boards', [(*L(*a), G(*a) + 0.62), (*L(*b), G(*b) + 0.62)], 0.72, 0xb8855a, 12); T.tube('paint', [(*L(*a), G(*a) + 0.62), (*L(*b), G(*b) + 0.62)], 0.6, 0x4a3024, 10); rail(T, [L(*p) for p in ((-229.4, 7937.6), (-225.4, 7938.2), (-221.4, 7938.2))], 1.0, 0x6a4c3a, 1.6, 2, stop=True)
    e = Z.at(-229.0, 7949.6, 200.0); e = Z.at(-227.6, 7950.0, 8.0); y = gy(e); e.box('boards', -1.9, 1.9, -0.06, 0.06, y + 1.6, y + 2.25, 0x7a5a3a, ''); word(e, 'MATKA MAAN YTIMEEN', 0, 0.08, y + 1.82, 0.22, 0xffe08a, both=True); [e.bar('wood', (u, 0, y - 0.2), (u, 0, y + 2.4), 0.13, 0.13, 0x5a4230, 'a') for u in (-1.75, 1.75)]


def propellers():
    """Propelli: a circus drum in green, white and yellow diamonds, a rider on one wheel on top, pink pedal frames under butterfly wings."""
    c = (-189.8, 7931.5); t = Z.at(*c); f = t.small(); g = gy(t); PK, GR, YE = 0xe860a0, 0x2f9a5a, 0xf2cc40; S.post(*c, 2.2, g + 7); hoop(t, 'concrete', 0, 0, 6.6, g + 0.08, 0.2, g + 0.12, 20, (0xa8a4a0, 0x9c9894))
    def diamonds(r0, y0, r1, y1, n, A, B):
        hoop(t, 'paint', 0, 0, r0, y0, r1, y1, n * 2, A)
        for i in range(n): a = TAU * (i + 0.5) / n; w = TAU / n / 2; q = lambda d, s: ((r0 + (r1 - r0) * s + 0.02) * math.cos(a + d), (r0 + (r1 - r0) * s + 0.02) * math.sin(a + d), y0 + (y1 - y0) * s); o = (math.cos(a), math.sin(a), 0); t.face('paint', [q(-w, 0.5), q(0, 0.02), q(w, 0.5), q(0, 0.98)], B, o); disc(f, 'paint', tuple(p + 0.03 * k for p, k in zip(q(0, 0.5), o)), o, 0.2, YE, 5, False, math.pi / 2, 0.45)
    diamonds(2.0, g + 0.15, 2.0, g + 1.5, 10, WHITE, GR); t.lathe('paint', 0, 0, [(2.12, g), (2.12, g + 0.18), (2.0, g + 0.2)], PK, 20, False); t.lathe('paint', 0, 0, [(2.0, g + 1.5), (2.15, g + 1.55), (2.15, g + 1.75), (1.05, g + 1.85)], PK, 20, False); diamonds(1.05, g + 1.85, 0.95, g + 4.2, 8, WHITE, GR); t.lathe('paint', 0, 0, [(0.95, g + 4.2), (1.3, g + 4.4), (1.3, g + 4.7), (0.9, g + 4.8), (0.75, g + 5.6), (1.1, g + 5.75), (1.1, g + 5.9), (0.0, g + 6.0)], YE, 16, False); bulbring(f, 0, 0, 1.33, g + 4.55, 20); bulbring(f, 0, 0, 2.18, g + 1.65, 28)
    y = g + 6.0; n = 16; A = [(0.62 * math.cos(TAU * i / n), 0, y + 0.66 + 0.62 * math.sin(TAU * i / n)) for i in range(n + 1)]; t.tube('paint', A, 0.05, YE, 4); [f.bar('paint', A[i], (0, 0, y + 0.66), 0.03, 0.03, 0xd8d8d0, 'az') for i in range(0, n, 2)]; t.bar('paint', (0, 0, y + 0.66), (0, 0, y + 1.55), 0.06, 0.06, 0x8a8a90)
    blob(t, 'paint', (0, 0, y + 1.95), (0.2, 0.26, 0.42), GR, 7, 5); blob(t, 'paint', (0, 0, y + 2.55), (0.18, 0.18, 0.21), 0xf0c8a0, 7, 5); t.lathe('paint', 0, 0, [(0.3, y + 2.68), (0.17, y + 2.72), (0.15, y + 3.0), (0.0, y + 3.02)], PK, 8, False); [t.tube('paint', [(0, 0.2 * k, y + 2.15), (0.1, 0.65 * k, y + 2.3), (0, 0.95 * k, y + 2.65)], 0.06, WHITE, 5) for k in (-1, 1)]; [t.tube('paint', [(0, 0.12 * k, y + 1.65), (0.3 * k, 0.16 * k, y + 1.2), (0.12 * k, 0.12 * k, y + 0.72)], 0.08, 0xf4f2ea, 5) for k in (-1, 1)]; [blob(f, 'paint', (0, 0.95 * k + 0.0, y + 2.85), (0.09, 0.09, 0.09), (RED, YE)[k > 0], 5, 3) for k in (-1, 1)]
    for i in range(8):
        a = TAU * i / 8 + 0.2; o = (math.cos(a), math.sin(a)); u, v = 5.1 * o[0], 5.1 * o[1]; h = g + 0.9 + (0.0, 0.9, 1.8, 0.5)[i % 4]; t.bar('paint', (1.0 * o[0], 1.0 * o[1], g + 3.5), (u, v, h + 2.2), 0.18, 0.24, GR, 'az'); f.bar('paint', (1.0 * o[0], 1.0 * o[1], g + 2.6), (3.4 * o[0], 3.4 * o[1], (g + 3.0 + h + 2.2) / 2), 0.12, 0.12, PK, 'az'); e = t.turn((u, v), math.degrees(a) + 90)
        e.tube('paint', [(-0.1, 0, h + 2.3), (-0.1, 0, h + 0.55), (0.3, 0, h), (1.1, 0, h + 0.05)], 0.055, PK, 5); e.tube('paint', [(0.25, -0.62, h), (0.25, 0.62, h), (1.15, 0.5, h + 0.05), (1.15, -0.5, h + 0.05), (0.25, -0.62, h)], 0.045, PK, 4); [e.box('paint', -0.18, 0.2, 0.38 * k - 0.22, 0.38 * k + 0.22, h + 0.45, h + 0.55, YE) or e.bar('paint', (-0.2, 0.38 * k, h + 0.5), (-0.3, 0.38 * k, h + 1.05), 0.42, 0.07, YE) for k in (-1, 1)]
        C = ((0xf0a040, 0xf8ecd8), (0xe86aa0, 0x5ab080))[i % 2]                                       # (its wings)
        for k in (-1, 1):
            for j in range(3): d0, d1 = j / 3, (j + 1) / 3; w0, w1 = (0.62 + 0.2 * math.sin(math.pi * d0)), (0.62 + 0.2 * math.sin(math.pi * d1)); p = [(-w0, 1.25 * k * d0, h + 2.35 + 0.3 * math.sin(2.6 * d0)), (w0, 1.25 * k * d0, h + 2.3 + 0.3 * math.sin(2.6 * d0)), (w1, 1.25 * k * d1, h + 2.3 + 0.3 * math.sin(2.6 * d1)), (-w1, 1.25 * k * d1, h + 2.35 + 0.3 * math.sin(2.6 * d1))]; e.face('paint', p, C[j % 2], (0, 0, 1)); e.face('lamp', [(q[0], q[1], q[2] - 0.03) for q in p], dim(C[j % 2], 0.42), (0, 0, -1), True)
    fenced(c, 6.9, 1.05, GR, (200, 240)); e = Z.at(-196.0, 7928.2, 160.0); y = gy(e); word(e, 'PROPELLI', 0, 0, y + 2.3, 0.55, 0xff7ab0, both=True); [e.bar('paint', (k * 1.6, -0.05, y - 0.2), (k * 1.6, -0.05, y + 3.0), 0.1, 0.1, GR, '') for k in (-1, 1)]; e.bar('paint', (-1.6, -0.05, y + 2.2), (1.6, -0.05, y + 2.2), 0.08, 0.08, GR, '')


def ponies():
    """Hepparata: horses riding along a rail under a long cream veranda and round through the green."""
    a, b = (-170.6, 7920.6), (-176.0, 7936.4); l = math.dist(a, b); t = Z.at(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); f = t.small(); n = 6; CR = 0xf0e2c0; tops = [gy(t, l * i / n, 0) for i in range(n + 1)]; h = max(tops) + 2.75
    for v in (-1.15, 1.15):
        for i in range(n + 1): u = l * i / n; t.box('paint', u - 0.09, u + 0.09, v - 0.09, v + 0.09, tops[i] - 0.3, h, WHITE, 'bt')
        for i in range(n):
            u0, u1 = l * i / n + 0.09, l * (i + 1) / n - 0.09; m = 8; A = [(u0 + (u1 - u0) * j / m, h - 0.75 + 0.5 * math.sin(math.pi * j / m)) for j in range(m + 1)]
            for k in (-1, 1): [t.face('boards', [(p[0], v + 0.04 * k, p[1]), (q[0], v + 0.04 * k, q[1]), (q[0], v + 0.04 * k, h), (p[0], v + 0.04 * k, h)], CR, (0, k, 0)) for p, q in zip(A, A[1:])]
    for k in (-1, 1): t.face('paint', [(-0.4, 1.6 * k, h - 0.05), (l + 0.4, 1.6 * k, h - 0.05), (l + 0.4, 0, h + 0.75), (-0.4, 0, h + 0.75)], 0x7a4a3a, (0, k, 2)); t.bar('paint', (-0.4, 1.6 * k, h - 0.05), (l + 0.4, 1.6 * k, h - 0.05), 0.06, 0.2, WHITE, ''); t.face('boards', [(l / 2 + (l / 2 + 0.05) * k, -1.2, h), (l / 2 + (l / 2 + 0.05) * k, 1.2, h), (l / 2 + (l / 2 + 0.05) * k, 0, h + 0.62)], CR, (k, 0, 0))
    t.face('lamp', [(0, -1.2, h - 0.02), (l, -1.2, h - 0.02), (l, 1.2, h - 0.02), (0, 1.2, h - 0.02)], 0xc8a878, (0, 0, -1), True); word(t.turn((l / 2, 0), 0), 'HEPPARATA', 0, 1.35, h - 0.02, 0.62, 0xff8a4a); word(t.turn((l / 2, 0), 180), 'HEPPARATA', 0, 1.35, h - 0.02, 0.62, 0xff8a4a)
    K = [(-170.8, 7919.4), (-172.0, 7924.0), (-174.4, 7931.6), (-176.4, 7937.8), (-174.0, 7941.4), (-169.6, 7940.0), (-167.6, 7934.0), (-167.4, 7927.0), (-165.6, 7921.0), (-167.6, 7917.4)]; Q = smooth([L(*p) + (0.0,) for p in K], 1.4); Q.append(Q[0]); m = len(Q) - 1
    for s in (-0.22, 0.22): F.tube('paint', [(q[0] + s * (Q[(i + 1) % m][1] - Q[i - 1][1]) / 2.8, q[1] - s * (Q[(i + 1) % m][0] - Q[i - 1][0]) / 2.8, G(q[0] + O[0], q[1] + O[1]) + 0.28) for i, q in enumerate(Q)], 0.045, 0x5a5c62, 4)
    [F.bar('paint', (q[0], q[1], G(q[0] + O[0], q[1] + O[1]) - 0.1), (q[0], q[1], G(q[0] + O[0], q[1] + O[1]) + 0.25), 0.5, 0.1, 0x4a4c52, 'a') for q in Q[:-1:2]]
    for i in range(9):
        j = round((i + 0.3) * m / 9) % m; p, q = Q[j], Q[(j + 1) % m]; y = G(p[0] + O[0], p[1] + O[1]); horse(T, p[0], p[1], y + 1.05, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), (0x8a5a34, 0xf0ece0, 0xd8c8a8, 0x4a342a)[i % 4], (RED, 0x2f62b8, 0xd8a02c)[i % 3], (0x3a2a20, 0x2a2a2a, 0xf0e8d8)[i % 3], 0.9, None, False); F.bar('paint', (p[0], p[1], y + 0.28), (p[0], p[1], y + 0.95), 0.08, 0.2, 0x5a5c62)
        if i % 4 == 1: [disc(F.turn((p[0], p[1]), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))), 'paint', (u, 0.155 * k, y + 1.08 + w), (0, k, 0), 0.05, 0x3a2a22, 5) for k in (-1, 1) for u, w in ((-0.3, 0.03), (-0.12, -0.06), (0.1, 0.05), (0.28, -0.03))]
    for x, z in ((-170.6, 7930.4), (-171.6, 7936.6), (-168.8, 7923.4)): p = L(x, z); y = G(x, z); T.lathe('paint', *p, [(0.12, y - 0.1), (0.1, y + 0.75), (0.14, y + 0.8)], 0xf0e8d4, 7, False); T.lathe('paint', *p, [(0.55, y + 0.75), (0.5, y + 1.0), (0.28, y + 1.22), (0.0, y + 1.3)], 0xd83a30, 10, False); T.lathe('lamp', *p, [(0.1, y + 0.74), (0.5, y + 0.76)], WARM, 8, False); dots(F, *p, 0.46, y + 1.06, 0.4, WHITE, 0.08, 7)
    rail(T, [L(*p) for p in ((-178.2, 7936.0), (-178.0, 7940.6), (-174.2, 7943.4), (-168.4, 7942.0), (-165.6, 7934.2), (-165.4, 7927.2), (-163.6, 7921.2), (-166.4, 7915.8), (-169.6, 7916.6))], 1.0, 0x2f7a5a, 1.7, 2, pick=0.25, stop=True)


def toytrain():
    """Muksupuksu: a toy steam train on its way round the tank's foot, its green station of boards with white eaves."""
    c = (-220.6, 7900.4); A = [L(c[0] + 35.0 * math.cos(math.radians(d)), c[1] + 35.0 * math.sin(math.radians(d))) for d in range(8, 256, 4)]; n = len(A)
    for s in (-0.26, 0.26): F.tube('paint', [L(c[0] + (35.0 + s) * math.cos(math.radians(d)), c[1] + (35.0 + s) * math.sin(math.radians(d))) + (G(c[0] + 35.0 * math.cos(math.radians(d)), c[1] + 35.0 * math.sin(math.radians(d))) + 0.13,) for d in range(8, 256, 4)], 0.035, 0x6a6058, 3)
    for i in range(0, 248 * 35 // 40): d = math.radians(8 + i * 40 / 35); p = L(c[0] + 35.0 * math.cos(d), c[1] + 35.0 * math.sin(d)); y = G(p[0] + O[0], p[1] + O[1]); F.turn(p, math.degrees(d)).box('boards', -0.45, 0.45, -0.09, 0.09, y - 0.05, y + 0.1, 0x6a4c38, 'bns')
    at = lambda d: (lambda e: (e, e.small()))(Z.at(c[0] + 35.0 * math.cos(math.radians(d)), c[1] + 35.0 * math.sin(math.radians(d)), d + 90)); GR, YE, RD = 0x2f9a50, 0xf2c02e, 0xd83028
    t, f = at(58.0); y = gy(t) + 0.16                                                              # (the engine, nose along +u)
    t.box('paint', -1.35, 1.45, -0.42, 0.42, y + 0.25, y + 0.5, BLACK); t.tube('paint', [(-0.35, 0, y + 0.95), (0.95, 0, y + 0.95)], 0.36, GR, 10); t.tube('paint', [(0.95, 0, y + 0.95), (1.3, 0, y + 0.95)], 0.38, 0xf4f2ea, 10); disc(t, 'paint', (1.31, 0, y + 0.95), (1, 0, 0), 0.3, YE, 10); disc(t, 'paint', (1.33, 0, y + 0.95), (1, 0, 0), 0.1, RD, 6); [f.tube('paint', [(u, 0, y + 0.95), (u + 0.06, 0, y + 0.95)], 0.385, YE, 10) for u in (0.0, 0.5, 0.92)]
    t.box('paint', -1.3, -0.35, -0.5, 0.5, y + 0.5, y + 1.05, GR, 'bt'); [t.box('paint', u - 0.05, u + 0.05, v - 0.05, v + 0.05, y + 1.05, y + 1.65, YE, 'bt') for u in (-1.25, -0.4) for v in (-0.45, 0.45)]; t.box('paint', -1.45, -0.2, -0.6, 0.6, y + 1.65, y + 1.75, RD); t.lathe('paint', 1.05, 0, [(0.12, y + 1.25), (0.13, y + 1.5), (0.24, y + 1.85), (0.2, y + 1.95), (0.1, y + 1.95)], RD, 9, False); t.lathe('paint', 0.3, 0, [(0.17, y + 1.25), (0.17, y + 1.42), (0.0, y + 1.55)], RD, 8, False); blob(t, 'paint', (1.32, 0, y + 1.5), (0.16, 0.16, 0.16), YE, 7, 4); disc(t, 'lamp', (1.5, 0, y + 1.5), (1, 0, 0), 0.13, 0xfff0c8, 8, True)
    for k in (-1, 1): [disc(t, 'paint', (u, 0.46 * k, y + r), (0, k, 0), r, RD, 10) for u, r in ((-0.85, 0.28), (-0.2, 0.28), (0.55, 0.2), (1.0, 0.2))]
    t.face('paint', [(1.45, -0.45, y + 0.5), (1.45, 0.45, y + 0.5), (1.85, 0.35, y + 0.05), (1.85, -0.35, y + 0.05)], RD, (1, 0, 0.8))
    for i in range(3):
        t, f = at(58.0 - 5.6 * (i + 1)); y = gy(t) + 0.16; C = ((YE, RD), (RD, YE), (0x3f8ac8, YE))[i]; t.box('paint', -1.3, 1.3, -0.5, 0.5, y + 0.25, y + 0.85, C[0], 'b'); t.box('paint', -1.35, 1.35, -0.53, 0.53, y + 0.8, y + 0.88, C[1]); [t.box('paint', u - 0.05, u + 0.05, v - 0.05, v + 0.05, y + 0.88, y + 1.65, C[1], 'bt') for u in (-1.2, 0, 1.2) for v in (-0.45, 0.45)]; t.box('paint', -1.45, 1.45, -0.62, 0.62, y + 1.65, y + 1.75, C[0]); [disc(f, 'paint', (u, 0.51 * k, y + 0.2), (0, k, 0), 0.2, RD, 8) for u in (-0.8, 0.8) for k in (-1, 1)]; [f.box('paint', u - 0.18, u + 0.18, -0.42, 0.42, y + 0.8, y + 1.1, C[1]) for u in (-0.65, 0.55)]
    e = Z.at(c[0] + 33.75 * math.cos(math.radians(36.0)), c[1] + 33.75 * math.sin(math.radians(36.0)), -54.0); s = e.small(); w, d = 5.2, 0.5; y = gy(e, 0, 1); BB = 0x3a9a34         # (the station, against the tank's wall, its boards upright)
    e.face('boards', [(-w, d, y - 0.4), (w, d, y - 0.4), (w, d, y + 3.1), (-w, d, y + 3.1)], BB, (0, 1, 0), uv=[(y - 0.4, 0), (y - 0.4, 2 * w), (y + 3.1, 2 * w), (y + 3.1, 0)]); [s.bar('paint', (-w + 0.3 * i, d + 0.02, y + 0.05), (-w + 0.3 * i, d + 0.02, y + 3.0), 0.05, 0.05, 0x46aa40, 'az') for i in range(36)]
    for k in (-1, 1): e.face('boards', [(w * k, -0.9, y - 0.4), (w * k, d, y - 0.4), (w * k, d, y + 3.1), (w * k, -0.9, y + 3.9)], BB, (k, 0, 0)); e.bar('paint', ((w + 0.5) * k, -0.9, y + 3.95), ((w + 0.5) * k, 3.0, y + 2.55), 0.1, 0.22, WHITE, '')
    e.face('metal', [(-w - 0.5, 3.0, y + 2.6), (w + 0.5, 3.0, y + 2.6), (w + 0.5, -0.9, y + 4.0), (-w - 0.5, -0.9, y + 4.0)], 0x6a6e76, (0, 1, 2)); e.face('lamp', [(-w - 0.5, 3.0, y + 2.5), (w + 0.5, 3.0, y + 2.5), (w + 0.5, d, y + 3.36), (-w - 0.5, d, y + 3.36)], 0xd8c8a0, (0, -1, -2), True); e.bar('paint', (-w - 0.5, 3.02, y + 2.55), (w + 0.5, 3.02, y + 2.55), 0.08, 0.26, WHITE, '')
    for u in (-w, -1.8, 1.8, w): e.box('paint', u - 0.1, u + 0.1, 2.5, 2.7, y - 0.3, y + 2.65, 0x2f3a5a, 'bt'); [e.box('paint', u - 0.11, u + 0.11, 2.49, 2.71, y + q, y + q + 0.25, (YE, BLACK)[int(q * 4) % 2], 'bt') for q in (0.5, 0.75, 1.0)]
    e.box('paint', -0.62, 0.62, d, d + 0.06, y, y + 2.25, WHITE, 'n'); e.box('paint', -0.48, 0.48, d + 0.05, d + 0.09, y, y + 2.1, 0xd8304a, 'n')
    for u in (-3.6, -2.0, 2.0, 3.6): e.box('paint', u - 0.62, u + 0.62, d, d + 0.05, y + 0.85, y + 2.1, WHITE, 'n'); e.box('glass', u - 0.5, u + 0.5, d + 0.05, d + 0.08, y + 0.97, y + 1.98, 0x3a4a58, 'n'); s.bar('paint', (u, d + 0.1, y + 0.97), (u, d + 0.1, y + 1.98), 0.05, 0.05, WHITE, '')
    word(e, 'MUKSUPUKSU', 0, 3.0, y + 2.75, 0.55, 0xffe04a)


# ---------------------------------------------------------------- the lower street: tents, games, pagodas, huts
def lowstreet():
    t = Z.at(-230.0, 7972.6, 22.0); f = t.small(); RD = 0xd03a34; s = 2.7                              # (Namipyörä: two rows of peaked tents)
    for i in range(3):
        for j in range(2):
            u, v = (i - 1) * s, (j - 0.5) * s; g = gy(t, u, v); y = 36.1; n = 8; C = [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)]
            for k in range(4):
                a, b = C[k], C[(k + 1) % 4]; o = (a[0] + b[0], a[1] + b[1])
                for q in range(4): m0, m1 = q / 4, (q + 1) / 4; p = lambda m, h: (u + (a[0] + (b[0] - a[0]) * m) * (1 - h), v + (a[1] + (b[1] - a[1]) * m) * (1 - h), y + 1.25 * h ** 0.75); col = (RD, 0xf6f0e6)[(q + k + i + j) % 2]; t.face('sheet', [p(m0, 0), p(m1, 0), p(m1, 0.5), p(m0, 0.5)], col, (*o, 2)); t.face('sheet', [p(m0, 0.5), p(m1, 0.5), p(0.5, 1)], col, (*o, 2))
                if (k == 0 and j == 0) or (k == 2 and j == 1) or (k == 1 and i == 2) or (k == 3 and i == 0): [t.face('sheet', [(u + a[0] + (b[0] - a[0]) * q / 6, v + a[1] + (b[1] - a[1]) * q / 6, y), (u + a[0] + (b[0] - a[0]) * (q + 1) / 6, v + a[1] + (b[1] - a[1]) * (q + 1) / 6, y), (u + a[0] + (b[0] - a[0]) * (q + 0.5) / 6, v + a[1] + (b[1] - a[1]) * (q + 0.5) / 6, y - 0.42)], (RD, 0xf6f0e6)[q % 2], (*o, 0)) for q in range(6)]; bulbs(f, [(u + a[0] + (b[0] - a[0]) * q / 6, v + a[1] + (b[1] - a[1]) * q / 6, y + 0.03) for q in range(6)], BULB, 0.05, (*o, 0))
            for p in C[:3:2]: t.tube('paint', [(u + p[0], v + p[1], g - 0.3), (u + p[0], v + p[1], y)], 0.05, WHITE, 5)
    t.lathe('paint', 0, 0, [(3.0, gy(t) - 0.2), (3.0, gy(t) + 0.9), (2.7, gy(t) + 0.95), (2.6, gy(t) + 0.6)], 0x2f62b8, 14, False); hoop(t, 'paint', 0, 0, 2.6, gy(t) + 0.75, 1.0, gy(t) + 0.95, 24, RAINBOW); t.lathe('paint', 0, 0, [(1.0, gy(t) + 0.95), (0.5, gy(t) + 1.6), (0.0, gy(t) + 2.4)], YELLOW, 10, False); e = t.turn((0, s + 0.05), 0); word(e, 'NAMIPYÖRÄ', 0, 0.05, 36.2, 0.62, 0xffe04a); word(t.turn((0, -s - 0.05), 180), 'NAMIPYÖRÄ', 0, 0.05, 36.2, 0.62, 0xffe04a); S.post(-230.0, 7972.6, 3.0, 35.0)
    for i in range(3):                                                                               # (red parasols by the wall)
        for j in range(2): e = Z.at(-222.0 + 3.4 * i - 0.7 * j, 7975.2 + 1.25 * i + 2.6 * j, 20.0); g = gy(e); tent(e, 0, 0, 1.6, g + 2.4, g + 2.95, (0xc83a34, 0xd84a40), 8, 0.2, 0xc83a34); e.tube('paint', [(0, 0, g), (0, 0, g + 2.9)], 0.04, WHITE, 5); table(-222.0 + 3.4 * i - 0.7 * j + 0.5, 7975.2 + 1.25 * i + 2.6 * j + 0.2, WHITE, None, 3, 0xc83a34)
    for name, col, sign, stripe in (('pagoda1', 0xa8302c, 'POPCORN', None), ('pagoda2', 0xc83a34, 'HATTARA', 0xf4ece0)):   # (two stalls with turned-up roofs)
        P = PLAN[name]; c = (sum(p[0] for p in P[:4]) / 4, sum(p[1] for p in P[:4]) / 4); a, b = P[0], P[1]; l, w = math.dist(P[0], P[1]), math.dist(P[1], P[2]); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); d = d if l > w else d + 90; l, w = max(l, w), min(l, w); d = (d + 90) % 180 - 90; e = Z.at(*c, d + 180.0); g = gy(e); h = l / 2 - 0.55; v = w / 2 - 0.5
        e.box('boards', -h, h, -v, v, g - 0.8, g + 2.75, 0xd84a3c if stripe is None else 0xf0e4cc, 'bt'); [e.box('paint', u - 0.12, u + 0.12, q - 0.12, q + 0.12, g - 0.8, g + 2.8, 0x2f7a5a, 'bt') for u in (-h, 0, h) for q in (-v, v)]; e.box('lamp', -h + 0.15, h - 0.15, v, v + 0.03, g + 1.05, g + 2.2, 0xf0c078, 'n'); e.box('paint', -h, h, v, v + 0.4, g + 0.95, g + 1.05, 0xf4ece0, 'n'); [e.box('paint', u - 0.05, u + 0.05, v + 0.03, v + 0.08, g + 1.05, g + 2.2, 0x2f7a5a, 'n') for u in (-h * 0.66, -h * 0.33, h * 0.33, h * 0.66)]
        pagoda(e, 0, 0, l / 2 + 0.25, w / 2 + 0.25, g + 2.75, 1.5, col, stripe or GOLD); e.box('paint', -1.5, 1.5, w / 2 + 0.2, w / 2 + 0.28, g + 2.35, g + 2.95, 0x2f7a5a); word(e, sign, 0, w / 2 + 0.3, g + 2.46, 0.36, 0xffe04a); S.solid(*c, d, h, v, g + 3.5); [e.small().lathe('lamp', u, w / 2 + 0.2, [(0.05, g + 2.72), (0.2, g + 2.55), (0.2, g + 2.35), (0.05, g + 2.2)], 0xff6a4a, 7, False) for u in (-h, h)]
    e = Z.at(-185.2, 7908.6, 104.0); stall(e, 7.6, 3.6, 2.9, 0x3f8ac0, WHITE, 0x2f62b8, WHITE, 'ONGINTA', 0xffe04a, seed=4); S.solid(-185.2, 7908.6, 104.0, 3.8, 1.8, 44.5); s = e.small(); g = gy(e, 0, 2.5); s.lathe('paint', 0, 2.9, [(0.95, g), (1.0, g + 0.6), (0.85, g + 0.6), (0.8, g + 0.45)], 0x2f7ac0, 12, False); s.lathe('glass', 0, 2.9, [(0.0, g + 0.46), (0.82, g + 0.45)], 0x4a9ac0, 10, False); [blob(s, 'paint', (0.5 * math.cos(i * 1.3), 2.9 + 0.5 * math.sin(i * 1.3), g + 0.52), (0.13, 0.08, 0.08), (0xf08a2a, YELLOW, 0xe83a4a)[i % 3], 5, 3) for i in range(5)]
    gabled(Z.at(-172.8, 7908.3, 32.0), -2.1, 2.1, -1.7, 1.7, G(-172.8, 7908.3) - 0.3, G(-172.8, 7908.3) + 2.5, G(-172.8, 7908.3) + 3.9, 0x58b0c8, 0x3a6a9a); e = Z.at(-172.8, 7908.3, 32.0); word(e, 'VESILEIKKI', 0, 1.8, G(-172.8, 7908.3) + 1.95, 0.36, 0xfff0c8); e.box('lamp', -1.5, 1.5, 1.7, 1.73, G(-172.8, 7908.3) + 0.95, G(-172.8, 7908.3) + 1.8, 0xf0c078, 'n'); S.solid(-172.8, 7908.3, 32.0, 2.1, 1.7, 44.5)
    gabled(Z.at(-180.6, 7931.4, 107.0), -3.0, 3.0, -1.9, 1.9, 39.4, 43.0, 44.7, 0x7a5ac0, 0x5a4a8a); e = Z.at(-180.6, 7931.4, 107.0); word(e, 'CAFE HEPO-KATTI', 0, 1.95, 42.35, 0.36, 0xffe6b0); e.box('lamp', -2.4, 2.4, 1.9, 1.93, 41.2, 42.2, 0xf0c078, 'n'); S.solid(-180.6, 7931.4, 107.0, 3.0, 1.9, 44.5); [table(x, z, WHITE, None, 3, 0x7a5ac0) for x, z in ((-184.4, 7934.6), (-186.6, 7938.4), (-190.4, 7941.8), (-187.0, 7943.4))]
    stall(Z.at(-248.4, 7952.9, 27.0), 3.2, 2.2, 2.7, 0xe8a0b0, WHITE, 0xe86a8c, WHITE, 'KARKIT', 0xffe04a, seed=8); S.solid(-248.4, 7952.9, 27.0, 1.6, 1.1, 37.0); stall(Z.at(-244.7, 7954.7, 27.0), 3.4, 2.2, 2.6, 0xd83a34, WHITE, 0xd83a34, WHITE, 'VOHVELIT', 0xfff0c8, seed=9); S.solid(-244.7, 7954.7, 27.0, 1.7, 1.1, 37.0)
    for i, (x, z) in enumerate(((-236.8, 7962.2), (-233.6, 7966.0), (-216.6, 7972.2), (-206.0, 7975.4), (-197.6, 7968.4), (-187.4, 7966.6), (-241.0, 7955.4), (-255.6, 7913.0), (-252.4, 7921.0))): lamppost(Z, x, z)
    for i, (x, z) in enumerate(((-203.4, 7973.6), (-199.4, 7965.8), (-190.0, 7967.4), (-184.6, 7965.6), (-237.8, 7960.8))): t = Z.at(x, z, 10.0 * i); g = gy(t); t.tube('paint', [(0, 0, g - 0.3), (0, 0, g + 5.2)], 0.05, WHITE, 5); t.face('sheet', [(0.05, 0, g + 5.1), (0.85, 0.05, g + 5.1), (0.85, 0.05, g + 2.5), (0.05, 0, g + 2.9)], (0xe8432f, 0xf2c82e, 0x3f8ac8, 0x3aa85a, 0xe860a0)[i % 5], (0, 1, 0))
    for x, z, r in ((-204.4, 7969.8, 1.0), (-214.4, 7974.6, 0.9), (-232.4, 7963.4, 0.9), (-198.4, 7974.0, 0.9), (-178.6, 7967.0, 0.9), (-242.4, 7958.0, 0.8)): planter(x, z, r, (PINK, 0xf4d84a, 0xf2f0ea) if x < -205 else (0xe8504a, 0xf2f0ea, 0xf2a03a))
    for x, z, d in ((-201.6, 7971.8, 190), (-207.0, 7974.0, 186), (-183.6, 7967.8, 175), (-239.0, 7960.6, 40), (-190.0, 7944.6, 200), (-203.0, 7945.8, 195), (-257.8, 7916.8, 70), (-255.8, 7920.6, 66)): bench(x, z, d)


for part in (southgate, circuskiosk, salama, tulireki, pikajuna, viking, dragon, rapids, trucks, helicopters, magia, hiphop, drums, core, propellers, ponies, toytrain, lowstreet): part()
S.clear((-338, 7886), (-318, 7884), (-296, 7900), (-276, 7898), (-257, 7900), (-250, 7922), (-222, 7936), (-196, 7926), (-184, 7904), (-168, 7904), (-163, 7940), (-178, 7946), (-180, 7974), (-212, 7981), (-236, 7977), (-238, 7994), (-262, 7994), (-290, 7985), (-292, 7968), (-272, 7966), (-272, 7946), (-318, 7940))
Z.save()
