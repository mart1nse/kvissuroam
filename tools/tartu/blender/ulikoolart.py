"""What the walls of the University's Art Museum are painted with (Martin, 27 Dec 2026: "do a realism update to all the insides you are building or alreaedy
built, use whatever tools needed to get photos or layouts"): the halls of 1868 after Pompeii, one deep blue with red and gilt pavilions, one red under a frieze of
ochre with green posts, and the mummy chamber's yellow walls after Egypt under a ceiling of stars. Painted by code after the museum's own photographs
(muuseum.ut.ee, "permanent exhibition"), which were looked at only: nothing of a photograph is in it.
`python3 tools/tartu/blender/ulikoolart.py` writes public/data/tartu/bake/halls/ulikoolart.webp; ulikoolhall.py reads where the pieces lie (R)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
from PIL import Image
from artkit import ROOT, Sheet, cloud, dark, mix
import numpy as np

# a piece: x, y, w, h in dots (its height is the wall's, 3.5 m)
R = dict(pavilion=(8, 8, 144, 420), blue=(164, 8, 288, 420), red=(464, 8, 216, 420), post=(692, 8, 72, 420), ochre=(776, 8, 240, 420), egypt=(8, 444, 640, 420), stars=(664, 444, 192, 192), coffin=(664, 652, 128, 340), relief=(808, 768, 208, 130))
BLUE, DEEPB, REDP, GILT, PALE, BLACK, GREEN, DGREEN, OCHRE, SAND = 0x24358f, 0x161f52, 0xa8432e, 0xd9a748, 0xe9e0cc, 0x1c1a1f, 0x4f7d66, 0x2f5546, 0xc99232, 0xe0b85f
INK, SKIN, WHITE = 0x2a2422, 0x9c5a3a, 0xefe8d8


def garland(S, x0, x1, y, drop, col, w=2.0, leaf=True):
    p = [(x0 + (x1 - x0) * t, y + drop * 4 * t * (1 - t)) for t in np.linspace(0, 1, 18)]; S.line(p, w * 0.7, col)
    if leaf: [S.ell(a, b + (1.5 if i % 2 else -1.5), w * 1.1, w * 0.8, col) for i, (a, b) in enumerate(p)]


def candle(S, x, y0, y1, col, w=2.2):
    """A slim gilt stand with cups and leaves, from its foot y0 up to y1."""
    S.line([(x, y0), (x, y1)], w, col); n = max(2, round((y0 - y1) / 34))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n; r = 7 - 3 * i / n; S.ell(x, y, r, 2.2, col); S.poly([(x - r * 0.7, y - 2), (x + r * 0.7, y - 2), (x, y - 11)], dark(col, 0.8))
        for g in (-1, 1): S.line([(x, y - 8), (x + g * r, y - 13), (x + g * r * 1.3, y - 9)], 1.4, col)
    S.poly([(x - 8, y0 + 7), (x + 8, y0 + 7), (x + 2, y0 - 6), (x - 2, y0 - 6)], col)


def foot(S, W, H, line):
    """The black breast of the wall, a thin figure in it, a line over it."""
    S.rect(0, H - 104, W, H, BLACK); S.rect(0, H - 108, W, H - 102, line); S.rect(0, H - 14, W, H, dark(REDP, 0.45))
    n = max(1, round(W / 72))
    for i in range(n):
        a, b = W * i / n, W * (i + 1) / n; m = (a + b) / 2
        for x in (a + 5, b - 5): S.line([(x, H - 96), (x, H - 22)], 1, dark(line, 0.8))
        S.line([(m, H - 30), (m, H - 88)], 1.6, GILT); [S.poly([(m - 7, H - y), (m, H - y - 13), (m + 7, H - y), (m, H - y + 5)], dark(GILT, 0.85)) for y in (44, 68)]


def pavilion(S):
    W, H = S.at(R['pavilion']); S.grade(0, 0, W, H, BLUE, 0x1d2c7c); S.rect(0, 0, W, 9, REDP); foot(S, W, H, GILT); top = H - 108
    for x in (6, W - 6): S.line([(x, 9), (x, top)], 9, REDP); S.line([(x, 9), (x, top)], 1.4, GILT)
    # two storeys of a thin gilt pavilion, drawn askew as they are there
    for y in (118, 232):
        S.poly([(18, y), (W - 18, y), (W - 28, y + 9), (28, y + 9)], GILT); S.poly([(22, y + 9), (W - 22, y + 9), (W - 34, y + 15), (34, y + 15)], dark(GILT, 0.62)); [S.rect(26 + 9 * i, y + 2, 30 + 9 * i, y + 6, dark(GILT, 0.7)) for i in range(10)]
    for x, y0, y1 in ((36, 118, 22), (W - 36, 118, 22), (30, 232, 132), (W - 30, 232, 132), (26, top, 246), (W - 26, top, 246)):
        S.line([(x, y0), (x, y1)], 5, GILT); S.line([(x + 1.4, y0), (x + 1.4, y1)], 1.4, dark(GILT, 0.6)); S.rect(x - 6, y1 - 3, x + 6, y1 + 2, dark(GILT, 1.15))
    S.rect(46, 24, W - 46, 112, DEEPB); S.rect(44, 136, W - 44, 228, REDP); S.rect(50, 142, W - 50, 222, BLUE); S.rect(42, 250, W - 42, top, DEEPB); S.ring(W / 2, 60, 13, 2, GILT)
    candle(S, W / 2, 216, 156, GILT); candle(S, W / 2, top - 4, 262, GILT); S.poly([(30, 22), (W / 2, 8), (W - 30, 22)], dark(REDP, 0.9)); S.line([(30, 22), (W / 2, 9), (W - 30, 22)], 2, GILT)
    # a small bronze figure on the upper floor
    x = W / 2; S.ell(x, 80, 4, 5, GILT); S.poly([(x - 6, 86), (x + 6, 86), (x + 4, 101), (x + 7, 116), (x - 7, 116), (x - 4, 101)], GILT); S.line([(x + 5, 88), (x + 15, 80)], 2.2, GILT); S.line([(x - 5, 88), (x - 13, 98)], 2.2, GILT)
    for g in (-1, 1): garland(S, x + g * 16, x + g * 52, 30, 14, 0xb9c4dc, 1.5)


def blue(S):
    W, H = S.at(R['blue']); a = cloud(W, 420, [(6, 9, 1.0), (24, 34, 0.5)], 4)[..., None]; S.field(np.array([31, 46, 132]) * (0.86 + 0.3 * a)); top = H - 108
    S.rect(0, 0, W, 9, REDP); S.rect(0, 9, W, 12, GILT); S.rect(0, 132, W, 140, REDP); S.rect(0, 140, W, 142, GILT); foot(S, W, H, GILT)
    for i in range(24): S.poly([(W * i / 24 + 2, 146), (W * (i + 1) / 24 - 2, 146), (W * (i + 0.5) / 24, 153)], 0x9fb0d8)
    for q in range(3): garland(S, W * q / 3 + 4, W * (q + 1) / 3 - 4, 26, 32, 0xb9c4dc, 2.0)
    for q in (1, 2): S.ell(W * q / 3, 26, 4, 4, GILT)
    candle(S, W / 2, 128, 76, GILT); S.rect(40, 14, 44, 131, dark(REDP, 0.9)); S.rect(W - 44, 14, W - 40, 131, dark(REDP, 0.9))
    # the great field below, a white tendril up each side, a thin frame
    for x in (22, W - 22): S.vine(x - 9, 164, x + 9, top - 10, 1.4, [0xb9c4dc, 0x94a6d0])
    for u0, v0, u1, v1, c, w in ((44, 164, W - 44, top - 12, 0x94a6d0, 1.2), (49, 169, W - 49, top - 17, GILT, 1.0)): S.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], w, c)


def frieze(S, W):
    """The ochre band under the ceiling, garlands on it, a blue line and leaves under it."""
    S.rect(0, 0, W, 104, OCHRE); n = max(1, round(W / 100))
    for i in range(n): garland(S, W * i / n + 3, W * (i + 1) / n - 3, 14, 26, DGREEN, 2.2)
    for i in range(round(W / 9)): x = 4 + 9 * i; S.ell(x, 74 + 3 * math.sin(i * 1.1), 3.0, 1.7, DGREEN)
    S.rect(0, 58, W, 61, PALE); [S.rect(8 * i, 62, 8 * i + 4, 65, PALE) for i in range(round(W / 8) + 1)]
    S.rect(0, 90, W, 97, 0x7d8fb4); S.rect(0, 97, W, 104, DGREEN)


def red(S):
    W, H = S.at(R['red']); a = cloud(W, 420, [(5, 9, 1.0), (22, 40, 0.5)], 9)[..., None]; S.field(np.array([158, 48, 38]) * (0.86 + 0.28 * a)); frieze(S, W); top = H - 108
    S.poly([(W / 2 - 34, 104), (W / 2 - 34, 40), (W / 2, 28), (W / 2 + 34, 40), (W / 2 + 34, 104)], 0x7d8fb4); S.poly([(W / 2 - 29, 104), (W / 2 - 29, 43), (W / 2, 33), (W / 2 + 29, 43), (W / 2 + 29, 104)], dark(OCHRE, 1.12))
    x = W / 2; S.poly([(x - 7, 66), (x + 7, 66), (x + 4, 84), (x + 6, 90), (x - 6, 90), (x - 4, 84)], 0x4c5f8f); S.line([(x - 7, 68), (x - 12, 74), (x - 6, 80)], 1.5, 0x4c5f8f); S.line([(x + 7, 68), (x + 12, 74), (x + 6, 80)], 1.5, 0x4c5f8f)
    foot(S, W, H, DGREEN); b = (20, 122, W - 20, top - 16)
    for k_, c, w in ((0, dark(REDP, 0.45), 9), (0, 0xd98a5a, 1.0), (7, 0xd98a5a, 1.0)): S.line([(b[0] + k_, b[1] + k_), (b[2] - k_, b[1] + k_), (b[2] - k_, b[3] - k_), (b[0] + k_, b[3] - k_), (b[0] + k_, b[1] + k_)], w, c)
    for i in range(24): y = b[1] + (b[3] - b[1]) * (i + 0.5) / 24; [S.ell(q, y, 2, 2, 0xe0a070) for q in (b[0], b[2])]
    for i in range(22): q = b[0] + (b[2] - b[0]) * (i + 0.5) / 22; [S.ell(q, y, 2, 2, 0xe0a070) for y in (b[1], b[3])]


def post(S):
    W, H = S.at(R['post']); S.rect(0, 0, W, H, GREEN); S.rect(12, 14, W - 12, H - 116, BLACK); S.line([(12, 14), (W - 12, 14), (W - 12, H - 116), (12, H - 116), (12, 14)], 2, 0x8fb09c); foot(S, W, H, DGREEN); candle(S, W / 2, H - 132, 34, GILT, 2.6)
    S.rect(0, 0, 3, H - 108, DGREEN); S.rect(W - 3, 0, W, H - 108, DGREEN)


def ochre(S):
    W, H = S.at(R['ochre']); S.rect(0, 0, W, H, WHITE); top = H - 108; S.rect(0, 0, W, 8, DGREEN); S.rect(0, 12, W, 40, 0x5d5f86); S.line([(0, 12), (W, 12)], 2, GILT); S.line([(0, 40), (W, 40)], 3, OCHRE)
    for i in range(3): x = W * (i + 0.5) / 3; S.rect(x - 11, 14, x + 11, 38, OCHRE); S.line([(x - 7, 19), (x + 7, 33)], 2, INK); S.line([(x + 7, 19), (x - 7, 33)], 2, INK)
    for i in range(1, 3): x = W * i / 3; S.poly([(x - 26, 26), (x, 15), (x + 26, 26), (x, 37)], GREEN); [S.line([(x, 34), (x + 9 * math.sin(t), 33 - 13 * math.cos(t))], 1.6, WHITE) for t in (-1, -0.5, 0, 0.5, 1)]
    S.rect(0, 46, W, 52, dark(REDP, 0.6)); S.rect(0, 74, W, 82, GREEN); S.rect(0, 82, W, 92, OCHRE)
    # two birds and flowers over the field
    for x, g, c in ((W * 0.36, 1, 0x67638c), (W * 0.64, -1, 0xb8822e)): S.ell(x, 111, 10, 5, c); S.ell(x + g * 10, 105, 4, 3.6, c); S.poly([(x + g * 13, 104), (x + g * 18, 106), (x + g * 13, 107)], INK); S.poly([(x - g * 8, 109), (x - g * 25, 105), (x - g * 24, 111)], dark(c, 0.8)); S.line([(x, 116), (x, 121)], 1, INK)
    for x in (W * 0.2, W * 0.5, W * 0.8): [S.line([(x, 121), (x + d, 104 + abs(d))], 1.2, DGREEN) for d in (-9, -4, 0, 4, 9)]; [S.ell(x + d, 104 + abs(d), 2.2, 2.2, REDP) for d in (-9, 0, 9)]
    S.line([(24, 122), (W - 24, 122)], 1.6, DGREEN); S.rect(0, 130, W, 142, 0x7fa593); [S.rect(12 * i + 2, 133, 12 * i + 8, 139, dark(REDP, 0.6)) for i in range(20)]
    a = cloud(64, 64, [(5, 5, 1.0)], 3); S.rect(12, 142, W - 12, top, DGREEN); S.rect(34, 142, W - 34, top, OCHRE); S.grade(34, 142, W - 34, top, 0xcf9a38, 0xbd842a); foot(S, W, H, DGREEN)
    for x in (22, W - 22):
        S.grade(x - 6, 52, x + 6, top, 0xe8cc86, 0xd8b569); S.line([(x + 4, 52), (x + 4, top)], 2, dark(OCHRE, 0.75)); S.ell(x - 7, 50, 5, 5, OCHRE); S.ell(x + 7, 50, 5, 5, OCHRE)
        for y in (112, 230): S.rect(x - 7, y, x + 7, y + 14, 0x3f4fa0); [S.rect(x - 7, y + q, x + 7, y + q + 2, REDP) for q in (-7, 18)]


def zigzag(S, W, y, h=14):
    S.rect(0, y, W, y + h, 0xd9d2c0); S.rect(0, y - 3, W, y, 0x38507c); S.rect(0, y + h, W, y + h + 3, 0x38507c)
    for q in (3, 8): S.line([(x, y + q + (3 if i % 2 else 0)) for i, x in enumerate(range(0, W + 6, 6))], 1.2, INK)


def walker(S, x, y, h, robe=WHITE, carry=0, g=1):
    """Somebody who walks to one side, as Egypt drew them: y the ground, h high."""
    P = lambda a, b: (x + g * a * h, y - b * h); L = lambda p, w, c: S.line([P(*q) for q in p], w * h, c)
    L([(-0.02, 0.45), (-0.09, 0.0), (-0.03, 0.0)], 0.05, SKIN); L([(0.02, 0.45), (0.1, 0.0), (0.17, 0.0)], 0.05, SKIN); S.poly([P(-0.07, 0.58), P(0.07, 0.58), P(0.13, 0.26), P(-0.09, 0.26)], robe); S.poly([P(-0.12, 0.8), P(0.12, 0.8), P(0.06, 0.55), P(-0.06, 0.55)], SKIN)
    L([(0.11, 0.78), (0.2, 0.62), (0.3, 0.72)], 0.035, SKIN); L([(-0.11, 0.78), (-0.15, 0.58), (-0.1, 0.44)], 0.035, SKIN); S.ell(*P(0.02, 0.9), 0.055 * h, 0.06 * h, SKIN); S.poly([P(-0.07, 0.97), P(0.03, 0.985), P(0.04, 0.93), P(-0.0, 0.9), P(-0.01, 0.82), P(-0.08, 0.82)], INK); S.line([P(-0.09, 0.79), P(0.09, 0.79)], 0.03 * h, 0x4f7a78)
    if carry == 1: S.ell(*P(0.31, 0.79), 0.07 * h, 0.05 * h, 0x4f7a78); S.poly([P(0.26, 0.82), P(0.36, 0.82), P(0.31, 0.93)], DGREEN)
    if carry == 2: L([(0.3, 0.0), (0.3, 0.95)], 0.018, INK); S.ell(*P(0.3, 0.96), 0.03 * h, None, OCHRE)


def seated(S, x, y, h, g=1):
    P = lambda a, b: (x + g * a * h, y - b * h); q = sorted((x - g * 0.22 * h, x + g * 0.06 * h)); S.rect(q[0], y - 0.3 * h, q[1], y, 0x7a4a2c)
    S.poly([P(-0.16, 0.45), P(0.24, 0.42), P(0.27, 0.05), P(0.17, 0.05), P(0.14, 0.27), P(-0.16, 0.29)], WHITE); S.poly([P(-0.15, 0.78), P(0.09, 0.78), P(0.05, 0.42), P(-0.11, 0.42)], SKIN); S.line([P(0.08, 0.75), P(0.2, 0.58), P(0.33, 0.7)], 0.04 * h, SKIN); S.ell(*P(0.0, 0.9), 0.065 * h, 0.07 * h, SKIN); S.poly([P(-0.1, 0.99), P(0.02, 1.0), P(0.03, 0.93), P(-0.02, 0.89), P(-0.02, 0.78), P(-0.12, 0.78)], INK)


def egypt(S):
    W, H = S.at(R['egypt']); a = cloud(W, 420, [(9, 6, 1.0), (40, 26, 0.6)], 2)[..., None]; S.field(np.array([216, 173, 86]) * (0.86 + 0.26 * a)); S.rect(0, 0, W, 12, 0x38507c); zigzag(S, W, 14); zigzag(S, W, 172); zigzag(S, W, 318)
    # above: a meal, people on chairs on both sides of heaps of fruit
    for i in range(4):
        x0 = W * i / 4; seated(S, x0 + 34, 166, 120, 1); seated(S, x0 + W / 4 - 26, 166, 120, -1); x = x0 + 84; S.rect(x - 22, 118, x + 22, 122, 0x7a4a2c); S.rect(x - 3, 122, x + 3, 166, 0x7a4a2c)
        for q in range(9): S.ell(x - 18 + 4.5 * q, 112 - 5 * (q % 3), 6, 5, (0x5a5f9c, REDP, DGREEN, 0xc99232)[(q + i) % 4])
        S.poly([(x - 12, 100), (x + 12, 100), (x + 7, 74), (x - 7, 74)], (WHITE, 0x4f7a78)[i % 2]); [S.line([(x, 74), (x + d, 52)], 2, DGREEN) for d in (-9, 0, 9)]
        for q in range(4): [S.rect(x0 + 52 + 14 * q, 40 + 9 * j, x0 + 58 + 14 * q, 45 + 9 * j, (INK, 0x38507c, REDP)[(q + j + i) % 3]) if (q * 5 + j * 3 + i) % 4 else S.ell(x0 + 55 + 14 * q, 42 + 9 * j, 3, 3, INK) for j in range(2)]
    # below: people who walk through standing corn, signs over them
    for x in range(3, W, 5): S.line([(x, 312), (x + 1, 212 + 9 * math.sin(x * 0.7))], 1.0, 0xb98f3f); S.ell(x + 1, 210 + 9 * math.sin(x * 0.7), 1.8, 4.5, 0xc49a45)
    for i in range(8): walker(S, W * (i + 0.45) / 8, 312, 112, (WHITE, 0xd9cfb4)[i % 2], i % 3, 1 if i < 5 else -1)
    # the foot: palms in a row, a red line, the dark breast
    S.rect(0, 338, W, 372, 0xd0a552)
    for i in range(20): x = W * (i + 0.5) / 20; c = (DGREEN, REDP, 0x4f7a78)[i % 3]; [S.line([(x, 370), (x + 13 * math.sin(t), 370 - 26 * math.cos(t))], 3.2, c) for t in (-1.2, -0.7, -0.25, 0.25, 0.7, 1.2)]
    S.rect(0, 372, W, 378, REDP); S.rect(0, 378, W, 384, 0x38507c); S.rect(0, 384, W, H, 0x35281e)


def stars(S):
    W, H = S.at(R['stars']); S.rect(0, 0, W, H, 0x1b2a50)
    for j in range(8):
        for i in range(8): x, y = W * (i + 0.5) / 8, H * (j + 0.5) / 8; [S.line([(x, y), (x + 7.5 * math.sin(t * 2 * math.pi / 5), y - 7.5 * math.cos(t * 2 * math.pi / 5))], 1.9, 0xc9ad62) for t in range(5)]


def coffin(S):
    W, H = S.at(R['coffin']); S.rect(0, 0, W, H, 0xc08a34); x = W / 2
    for i in range(9): S.rect(0, 118 + 24 * i, W, 124 + 24 * i, (0x38507c, REDP, DGREEN)[i % 3]); [S.ell(6 + 13 * j, 133 + 24 * i, 4, 5, (WHITE, 0x38507c, INK)[(i + j) % 3]) for j in range(10)]
    S.rect(x - 9, 160, x + 9, H, 0xe0c070); [S.rect(x - 5, 168 + 14 * j, x + 5, 174 + 14 * j, INK if j % 2 else 0x38507c) for j in range(12)]
    S.poly([(8, 100), (14, 26), (40, 4), (W - 40, 4), (W - 14, 26), (W - 8, 100), (W - 34, 112), (W - 38, 40), (38, 40), (34, 112)], 0x25345c); [S.line([(12 + 4 * i, 100), (18 + 4 * i, 30)], 1.2, GILT) for i in range(6)]; [S.line([(W - 12 - 4 * i, 100), (W - 18 - 4 * i, 30)], 1.2, GILT) for i in range(6)]
    S.ell(x, 52, 25, 32, 0xd9a24c); S.rect(x - 28, 14, x + 28, 24, REDP); [(S.ell(x + g * 10, 48, 6, 3, WHITE), S.ell(x + g * 10, 48, 2.6, 2.6, INK), S.line([(x + g * 3, 42), (x + g * 18, 41)], 2, INK)) for g in (-1, 1)]; S.line([(x, 50), (x - 2, 60), (x + 2, 60)], 1.4, 0x9a6a2c); S.line([(x - 7, 68), (x + 7, 68)], 2, 0x8d3f34); S.poly([(x - 4, 82), (x + 4, 82), (x + 3, 104), (x - 3, 104)], INK)
    for i in range(5): S.ring(x, 78, 34 + 6 * i, 3, (0x38507c, REDP, WHITE, DGREEN, GILT)[i]) if False else S.line([(x + (34 + 6 * i) * math.cos(t), 92 + (24 + 5 * i) * math.sin(t)) for t in np.linspace(0.1, math.pi - 0.1, 20)], 3, (0x38507c, REDP, WHITE, DGREEN, GILT)[i])


def relief(S):
    """A cast of a frieze: a horse and people, white on white, by how far each stands out."""
    W, H = S.at(R['relief']); S.rect(0, 0, W, H, 0xe9e5dc, 60); S.rect(0, H - 10, W, H, 0xf4f0e8, 150)
    for x, g in ((40, 1), (92, -1), (176, -1)):
        S.poly([(x - 9, 34), (x + 9, 34), (x + 12, 74), (x + 9, H - 10), (x + 3, H - 10), (x, 80), (x - 5, H - 10), (x - 12, H - 10), (x - 9, 74)], 0xf2eee6, 205); S.ell(x + g * 2, 24, 7, 9, 0xf4f0e8, 215); S.line([(x + g * 8, 38), (x + g * 22, 52), (x + g * 30, 34)], 6, 0xf4f0e8, 220)
        for q in range(4): S.line([(x - 8 + 5 * q, 40), (x - 6 + 6 * q, 78)], 1.6, None, 150)
    S.ell(136, 66, 32, 17, 0xf2eee6, 190); S.poly([(156, 62), (166, 26), (182, 34), (172, 46), (166, 74)], 0xf4f0e8, 200); [S.line([(x, 74), (x + d, 98), (x + d - 4, H - 10)], 7, 0xf2eee6, 185) for x, d in ((112, -8), (122, 6), (152, -4), (160, 9))]


if __name__ == '__main__':
    S = Sheet(1024, 1024, 0x9a7a58)
    for f in (pavilion, blue, red, post, ochre, egypt, stars, coffin): f(S)
    S.end()
    a = np.asarray(S.im, np.float32); g = a @ np.array([0.3, 0.59, 0.11], np.float32); S.im.paste(Image.fromarray(np.clip((g[..., None] + (a - g[..., None]) * 0.84) * 0.8, 0, 255).astype(np.uint8)))      # (old paint: paler and darker than it was laid)
    relief(S)
    S.done(os.path.join(ROOT, 'public', 'data', 'tartu', 'bake', 'halls', 'ulikoolart.webp'), relief=0.6, noise=1.6)
