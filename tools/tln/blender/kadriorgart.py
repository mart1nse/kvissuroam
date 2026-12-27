"""Kadriorg palace's own picture (artkit.py): the stucco, the ceiling painting, the stove's tiles and the pictures of its rooms, painted by code after
photographs of the real ones, which are for looking at only.

    python3 tools/tln/blender/kadriorgart.py        # public/data/tln/bake/halls/kadriorgart.webp's pieces, named in R

The great hall's walls bear the Empress's initials on blue between two winged figures, its ceiling Diana and Actaeon: here the wood, the grotto with its
fountain, the pool and the huntsman stand, the bathers do not. The portraits and landscapes in the museum's rooms are nobody's and nowhere."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import FONT, ROOT, Sheet, dark, mix, oiled                             # noqa: E402

ITAL = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf'
# (a piece: its left, its top, how wide, how high, in dots of a picture of 1024 by 1024; 8 dots at least between two)
R = dict(ceil=(8, 8, 568, 296), arms=(588, 8, 428, 296), arms2=(8, 316, 428, 296), glass=(448, 316, 168, 296), fan=(628, 316, 388, 194), cap=(628, 522, 104, 90), medal=(744, 522, 90, 90), tile=(846, 522, 90, 90), wood=(948, 522, 68, 90),
         tendril=(8, 624, 128, 256), wreath=(148, 624, 148, 172), sheaf=(308, 624, 88, 112), lady=(408, 624, 120, 160), lord=(540, 624, 120, 160), sea=(672, 624, 204, 136), flowers=(888, 624, 128, 160), farm=(672, 772, 204, 136),
         frieze=(148, 808, 512, 60), hearth=(148, 880, 300, 136), swag=(460, 880, 200, 74), leaves=(460, 966, 556, 24), eggs=(460, 1000, 556, 16), ship=(888, 796, 128, 112), rosette=(8, 892, 124, 124))
WHITE, SHADE, GREY, GOLD, BLUE = 0xf1ede4, 0xdcd7cd, 0xc3c8cc, 0xd2a548, 0x1f3f8a
rnd = np.random.default_rng(1718)


def leafy(s, x, y, r, col, n=60, up=None, seed=0, flat=0.6):
    """A crown of leaves: small dabs, dark below, lit from the upper left."""
    q = np.random.default_rng(seed)
    for a, d, w, t in zip(q.random(n) * 6.283, np.sqrt(q.random(n)), q.random(n), q.random(n)):
        u, v = x + r * d * math.cos(a), y + r * flat * d * math.sin(a); k = 0.62 + 0.5 * (0.5 - 0.35 * d * math.sin(a) - 0.25 * d * math.cos(a)) + 0.25 * w; s.ell(u, v, r * (0.1 + 0.1 * t), r * (0.07 + 0.05 * t), dark(col, k), up)


def ceiling(s):
    """The painting over the great hall: a wood by a pool, a grotto with a fountain, the huntsman who came too far."""
    w, h = s.at(R['ceil']); s.grade(0, 0, w, h * 0.5, 0x8fa4ae, 0xd9c3a4); q = np.random.default_rng(3)
    for _ in range(90): x, y = q.random() * w * 0.62, 20 + q.random() * h * 0.34; s.ell(x, y, 14 + 26 * q.random(), 5 + 9 * q.random(), mix(0xe3cda8, 0xd8a684 if q.random() < 0.5 else 0xb4bcbc, q.random()))
    for i, (c, y) in enumerate(((0x8b9a9c, 0.43), (0x6f8580, 0.47), (0x5a6a4a, 0.52))): s.poly([(0, h * 0.7), *[(x, h * (y + 0.025 * math.sin(x * 0.03 + i * 2) + 0.014 * math.sin(x * 0.11 + i))) for x in range(0, w + 1, 12)], (w, h * 0.7)], c)
    s.poly([(150, h * 0.66), (205, h * 0.56), (300, h * 0.42), (360, h * 0.2), (430, 0), (w, 0), (w, h), (150, h)], 0x4a3822); s.poly([(120, h * 0.68), (215, h * 0.57), (320, h * 0.5), (w, h * 0.42), (w, h * 0.75), (120, h * 0.72)], 0x6d5330)
    for _ in range(260): x, y = 210 + q.random() * (w - 210), h * (0.05 + 0.62 * q.random()); s.ell(x, y, 5 + 14 * q.random(), 3 + 6 * q.random(), dark(0x5a4326, 0.6 + 0.7 * q.random())) if y > h * (0.62 - (x - 150) * 0.0017) else None
    s.poly([(372, h * 0.5), (380, h * 0.3), (410, h * 0.2), (446, h * 0.24), (456, h * 0.5)], 0x1c140d)                                                       # (the grotto)
    for x0, y0, x1, c in ((262, 0.55, 250, 0x3f2d1a), (300, 0.5, 322, 0x523a20), (332, 0.48, 306, 0x36281a), (505, 0.6, 520, 0x2f2215), (70, 0.68, 40, 0x35281a)):
        P = [(x0 + (x1 - x0) * t + 10 * math.sin(t * 4 + x0), h * (y0 + (-0.02 - y0) * t)) for t in np.linspace(0, 1, 12)]
        for a, b, t in zip(P, P[1:], np.linspace(1, 0.35, 12)): s.line([a, b], 13 * t, c); s.line([(a[0] - 3 * t, a[1]), (b[0] - 3 * t, b[1])], 3.4 * t, dark(c, 1.9))
        for t in (4, 7, 9): s.line([P[t], (P[t][0] + 34 * (1 if t % 2 else -1), P[t][1] - 26)], 4, c)
    for i, (x, y, r, c) in enumerate(((250, 18, 62, 0x5c6632), (322, 10, 66, 0x6b6a30), (190, 34, 34, 0x66703c), (505, 26, 74, 0x4b4a26), (555, 90, 50, 0x5a4a24), (38, 74, 54, 0x3f4a26), (18, 130, 46, 0x39401f), (150, 158, 26, 0x56663a), (92, 162, 20, 0x5f7046))): leafy(s, x, y, r, c, 95, None, i)
    s.grade(0, h * 0.68, w, h, 0x8b9a94, 0x1f2a26)                                                                                                                  # (the pool)
    for _ in range(190): x, y = q.random() * w, h * (0.69 + 0.29 * q.random()); s.line([(x, y), (x + 14 + 44 * q.random(), y + 1)], 1.4, dark(0xa9b4aa, 0.35 + 0.9 * q.random() * (1.35 - y / h)))
    s.poly([(0, h * 0.62), (70, h * 0.66), (150, h * 0.675), (260, h * 0.66), (w, h * 0.66), (w, h * 0.715), (330, h * 0.735), (180, h * 0.72), (70, h * 0.73), (0, h * 0.8)], 0x4b2f1c); s.line([(0, h * 0.625), (150, h * 0.675), (270, h * 0.66), (w, h * 0.658)], 4, 0x83673a)
    c = 446                                                                                                                                                        # (the fountain: a carved head over shells, the water)
    for y, r, k in ((52, 13, 0x7a6a52), (70, 21, 0x6b5a44), (92, 17, 0x8a7a5e), (112, 26, 0x5e4d3a), (134, 18, 0x7d6b50), (160, 32, 0x54432f)): s.ell(c, y, r, r * 0.62, dark(k, 0.55)); s.ell(c - 2, y - 2, r * 0.86, r * 0.48, k); s.ell(c - r * 0.3, y - r * 0.2, r * 0.3, r * 0.16, dark(k, 1.5))
    for g in (-1, 1): s.curl(c + g * 26, 86, 13, 0.4, g, 4, 0x8a5a34); s.curl(c + g * 34, 128, 17, 0.4, -g, 5, 0x9a4a2c if g > 0 else 0x6d5a40)
    for i in range(9): x = c - 24 + i * 6; s.line([(x, 166), (x - 1, h * 0.72)], 1.7, mix(0xdfe6e2, 0x8fa3a0, abs(i - 4) / 5))
    s.poly([(c - 12, 140), (c + 6, 140), (c + 15, h * 0.7), (c - 18, h * 0.7)], None); s.line([(c - 4, 122), (c - 14, 150), (c - 16, h * 0.7)], 4.4, 0xd8e2de); s.ell(c - 10, h * 0.72, 40, 6, 0xc9d5d0)
    x, y = 112, h * 0.665                                                                                                                                          # (the huntsman, his staff, the horns that grow on him; his hounds)
    s.line([(x - 27, y + 4), (x - 21, y - 82)], 2, 0x3a2a1a); [s.line([(x + a, y), (x + a * 0.8, y - 26)], 6, 0xb98a5e) for a in (-5, 6)]; s.poly([(x - 13, y - 22), (x + 15, y - 22), (x + 9, y - 56), (x - 8, y - 56)], 0x6b7a5a); s.poly([(x - 9, y - 56), (x + 10, y - 56), (x + 12, y - 36), (x - 3, y - 34)], 0xb4543c)
    s.line([(x - 8, y - 52), (x - 23, y - 46)], 5, 0xc79a6c); s.line([(x + 9, y - 52), (x + 31, y - 47)], 5, 0xc79a6c); s.ell(x, y - 64, 5.5, 7, 0xc99a70); s.ell(x, y - 68, 6.5, 5, 0x3a261a); [s.line([(x + g * 2, y - 70), (x + g * 6, y - 82), (x + g * 11, y - 86)], 1.6, 0x3a2a1a) for g in (-1, 1)]
    for dx, k in ((-42, 0x5a4630), (38, 0x7a6a50), (178, 0x5c4024)): s.ell(x + dx, y - 4, 13, 5, k); s.ell(x + dx + 12, y - 11, 5, 3.6, dark(k, 1.2)); [s.line([(x + dx + a, y - 3), (x + dx + a, y + 6)], 2, dark(k, 0.7)) for a in (-9, -4, 6, 10)]
    for _ in range(150):                                                                                                                                           # (rushes, dark in front)
        x = q.random() * w; x = x if x > 330 or x < 170 else x + 300; y = h * (0.94 + 0.08 * q.random()); d = 24 * (q.random() - 0.5); l = 24 + 38 * q.random(); s.line([(x, y), (x + d * 0.4, y - l * 0.7), (x + d, y - l)], 1.7, dark(0x4c5a34, 0.4 + 0.75 * q.random()))


def wing(s, x, y, g, r, up):
    for i in range(9): a = -1.95 + 0.2 * i; L = r * (1.0 - 0.055 * abs(i - 3)); s.poly([(x, y), (x + g * L * math.cos(a) * 0.55, y + L * math.sin(a) * 0.7), (x + g * L * math.cos(a), y + L * math.sin(a)), (x + g * L * math.cos(a + 0.17) * 0.95, y + L * math.sin(a + 0.17) * 0.95)], mix(WHITE, SHADE, i % 2), up + 5 * (i % 2))


def arms(s, r, two=False):
    """The Empress's initials in gold on blue, a crown over them, a winged figure with a trumpet on a scroll at each side, palms and rays."""
    w, h = s.at(r); s.rect(0, 0, w, h, 0xe9e6df, 110); c, m = w / 2, h * 0.56
    for i in range(38): a = 2 * math.pi * i / 38; L = 128 + 26 * (i % 2); s.poly([(c + 70 * math.cos(a - 0.02), m + 80 * math.sin(a - 0.02)), (c + L * 1.12 * math.cos(a), m + L * math.sin(a)), (c + 70 * math.cos(a + 0.05), m + 80 * math.sin(a + 0.05))], GOLD if i % 2 else 0xe0c07c, 122)
    for g in (-1, 1):
        for t in np.linspace(0, 1, 13):                                      # (palm branches, green)
            x, y = c + g * (30 + 92 * math.sin(t * 1.9)), h - 16 - 150 * t; a = math.atan2(-1, g * 0.6 * math.cos(t * 1.9)); [s.poly([(x, y), (x + 24 * math.cos(a + b) - 3, y + 24 * math.sin(a + b)), (x + 27 * math.cos(a + b), y + 27 * math.sin(a + b)), (x + 24 * math.cos(a + b) + 3, y + 24 * math.sin(a + b) + 3)], dark(0x5f8a5c, 0.85 + 0.3 * (b > 0)), 150) for b in (-0.75, 0.75)]
        X = c + g * 142; s.curl(X + g * 6, h - 40, 34, math.pi / 2, -g, 11, WHITE, 176); s.curl(X - g * 44, h - 26, 18, 0, g, 7, WHITE, 168); s.poly([(X - 52, h - 12), (X + 52, h - 12), (X + 46, h - 24), (X - 46, h - 24)], WHITE, 170)
        wing(s, X + g * 12, h * 0.44, g, 84, 176)
        s.poly([(X - 15, h * 0.42), (X + 15, h * 0.42), (X + 24, h * 0.62), (X + 34 * (1 if g > 0 else 0.7), h - 44), (X - 34 * (1 if g < 0 else 0.7), h - 44), (X - 22, h * 0.62)], WHITE, 205)
        for i in range(6): a = -20 + 8 * i; s.line([(X + a * 0.55, h * 0.46), (X + a, h * 0.66), (X + a * 1.3, h - 46)], 2.6, SHADE, 184 if i % 2 else 220)
        s.line([(X - g * 9, h * 0.45), (X - g * 34, h * 0.41), (X - g * 46, h * 0.3)], 11, WHITE, 214); s.line([(X + g * 12, h * 0.46), (X + g * 26, h * 0.58), (X - g * 4, h * 0.64)], 10, WHITE, 210)
        s.ell(X - g * 2, h * 0.345, 13, 16, WHITE, 222); s.ell(X + g * 3, h * 0.32, 15, 11, SHADE, 212); s.line([(X - g * 12, h * 0.35), (X - g * 64, h * 0.235)], 5, GOLD, 228); s.poly([(X - g * 58, h * 0.262), (X - g * 82, h * 0.235), (X - g * 72, h * 0.16), (X - g * 56, h * 0.235)], GOLD, 232)
    s.ell(c, m, 82, 96, WHITE, 190); s.ell(c, m, 75, 89, SHADE, 160); [s.ell(c + 78.5 * math.cos(a), m + 92.5 * math.sin(a), 5, 5, WHITE, 214) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
    s.ell(c, m, 68, 82, 0x17306e, 96); s.ell(c, m - 3, 65, 78, BLUE, 96)
    if two:                                                                  # (the other wall's: two letters wound into one another)
        for g in (-1, 1): s.curl(c + g * 17, m + 8, 30, math.pi / 2 * (1 - g), g, 6.5, GOLD, 176, 1.1, False); s.line([(c + g * 34, m - 44), (c + g * 6, m - 20), (c - g * 22, m + 44)], 6.5, GOLD, 172); s.curl(c + g * 34, m - 34, 13, 0, -g, 5, GOLD, 176, 1.1, False)
    else:
        P = [(c + 30, m - 40), (c + 8, m - 52), (c - 20, m - 42), (c - 22, m - 20), (c - 2, m - 6), (c - 26, m + 8), (c - 32, m + 34), (c - 8, m + 50), (c + 24, m + 42), (c + 33, m + 24)]; s.line(P, 9, GOLD, 176); s.line([(c - 4, m - 6), (c + 15, m - 7)], 7, GOLD, 176); [s.curl(x, y, 9, a, g, 5, GOLD, 178, 1.0, False) for x, y, a, g in ((c + 27, m - 32, 0, 1), (c + 28, m + 18, 3, -1))]
        for g in (-1, 1): s.curl(c + g * 44, m + 44, 14, 0.5, g, 4, GOLD, 170, 1.1, False)
    y = m - 104; s.poly([(c - 44, y + 8), (c + 44, y + 8), (c + 40, y - 6), (c - 40, y - 6)], GOLD, 222); [s.ell(c + 15 * i, y + 1, 4.5, 4.5, (0xb03a3a, 0x2f58a8)[i % 2], 236) for i in range(-2, 3)]
    for i in range(-2, 3): s.poly([(c + 17 * i - 7, y - 6), (c + 19 * i, y - 34 + 4 * abs(i)), (c + 17 * i + 7, y - 6)], GOLD, 226); s.ell(c + 19 * i, y - 35 + 4 * abs(i), 4.4, 4.4, WHITE, 240)
    s.line([(c - 38, y - 8), (c - 26, y - 36), (c, y - 46), (c + 26, y - 36), (c + 38, y - 8)], 5, GOLD, 230); s.ell(c, y - 50, 6, 6, 0x2f58a8, 240)


def mirror(s):
    """The oval over a fireplace: carved leaves round a looking glass, ribbons, swags; a bust on its top."""
    w, h = s.at(R['glass']); s.rect(0, 0, w, h, 0xd5dade, 100); c, m = w / 2, h * 0.55
    for a in np.linspace(0, 2 * math.pi, 26, endpoint=False): x, y = c + 62 * math.cos(a), m + 86 * math.sin(a); s.curl(x, y, 15, a, 1 if math.cos(a) > 0 else -1, 5, WHITE, 188, 1.1); s.ell(x, y, 5, 5, WHITE, 205)
    s.ell(c, m, 57, 80, WHITE, 196); s.ell(c, m, 50, 73, SHADE, 150); s.ell(c, m, 46, 69, 0x8fa0aa, 100); (a, b), = s.q([(0, 0)]); s.poly([(c - 30, m - 50), (c + 4, m - 66), (c - 14, m + 60), (c - 34, m + 40)], 0xb4c2c8); s.poly([(c + 10, m - 62), (c + 22, m - 56), (c + 10, m + 62), (c + 2, m + 64)], 0xa6b5bd)
    for g in (-1, 1): [s.ell(c + g * (66 - 10 * math.cos(t * 5)), m + 62 + 60 * t, 9 - 4 * t, 7, WHITE, 190 + 20 * (i % 2)) for i, t in enumerate(np.linspace(0, 1, 11))]; s.curl(c + g * 34, m + 98, 15, 0, g, 6, WHITE, 188)
    s.poly([(c - 24, 62), (c + 24, 62), (c + 17, 48), (c - 17, 48)], WHITE, 205); s.poly([(c - 25, 50), (c + 25, 50), (c + 12, 34), (c - 12, 34)], WHITE, 212); s.ell(c, 24, 11, 14, WHITE, 222); s.ell(c + 2, 14, 13, 8, SHADE, 214); s.curl(c, h - 14, 11, 0, 1, 5, WHITE, 190)


def fan(s):
    """The openwork over the garden door's head: white scrolls before the glass."""
    w, h = s.at(R['fan']); s.grade(0, 0, w, h, 0x8fa9b8, 0xb9c9cc); c = w / 2; r = w / 2
    s.ring(c, h, r - 3, 9, WHITE, 180); s.ring(c, h, r * 0.42, 6, WHITE, 176); s.rect(0, h - 9, w, h, WHITE, 180)
    for i in range(6):
        a = math.pi * (i + 0.5) / 6; b = math.pi * i / 6; s.line([(c + r * 0.42 * math.cos(b), h - r * 0.42 * math.sin(b)), (c + r * math.cos(b), h - r * math.sin(b))], 4, WHITE, 172)
        for g in (-1, 1): d = a + g * 0.13; s.curl(c + r * 0.74 * math.cos(d), h - r * 0.74 * math.sin(d), r * 0.115, -a + math.pi / 2 * g, g, 3.6, WHITE, 184, 1.3); s.curl(c + r * 0.53 * math.cos(d), h - r * 0.53 * math.sin(d), r * 0.06, -a, -g, 2.8, WHITE, 180, 1.1, False)
        s.ell(c + r * 0.9 * math.cos(a), h - r * 0.9 * math.sin(a), 7, 7, WHITE, 190)
    for i in range(5): a = math.pi * (i + 0.5) / 5; s.curl(c + r * 0.25 * math.cos(a), h - r * 0.25 * math.sin(a), r * 0.09, -a, 1 if i % 2 else -1, 3, WHITE, 182, 1.2)
    s.poly([(c - 26, h), (c - 20, h - 24), (c, h - 34), (c + 20, h - 24), (c + 26, h)], WHITE, 200)


def stucco(s):
    w, h = s.at(R['cap']); s.rect(0, 0, w, h, 0xe6e2d9, 100); s.rect(0, 0, w, 11, WHITE, 214); s.rect(4, 11, w - 4, 16, SHADE, 170); s.rect(8, h - 7, w - 8, h, WHITE, 180)      # (a pillar's capital: two rows of leaves, the corners' scrolls)
    for n, y, r in ((5, h - 8, 13), (4, h - 30, 14)):
        for i in range(n): x = w / 2 + (i - (n - 1) / 2) * 19; s.poly([(x - r * 0.72, y), (x - r * 0.85, y - 22), (x, y - 32), (x + r * 0.85, y - 22), (x + r * 0.72, y)], WHITE, 178); s.ell(x, y - 27, r * 0.6, 5, WHITE, 214); s.line([(x, y), (x, y - 24)], 2, SHADE, 150)
    for g in (-1, 1): s.curl(w / 2 + g * 36, 27, 13, 0, -g, 5, WHITE, 208, 1.4, False); s.curl(w / 2 + g * 11, 27, 8, 0, g, 4, WHITE, 200, 1.2, False)
    s.ell(w / 2, 12, 9, 8, WHITE, 230)
    w, h = s.at(R['medal']); s.rect(0, 0, w, h, 0xd5dade, 100); s.ell(45, 45, 44, 44, WHITE, 190); s.ell(45, 45, 38, 38, 0xe6e2d9, 140); [s.ell(45 + 41 * math.cos(a), 45 + 41 * math.sin(a), 2.6, 2.6, WHITE, 214) for a in np.linspace(0, 6.283, 32, endpoint=False)]      # (a round relief: figures before a hill)
    s.poly([(8, 60), (30, 48), (56, 54), (82, 46), (80, 66), (45, 83), (14, 70)], WHITE, 160); [(s.poly([(x - 6, y), (x + 6, y), (x + 4, y - 20), (x - 4, y - 20)], WHITE, 200), s.ell(x, y - 24, 4, 5, WHITE, 216)) for x, y in ((28, 64), (44, 68), (60, 62))]; s.line([(52, 45), (66, 36), (72, 24)], 4, WHITE, 186); s.ell(68, 24, 10, 7, WHITE, 180)
    w, h = s.at(R['tendril']); s.rect(0, 0, w, h, GREY, 100); s.rect(0, 0, w, 8, WHITE, 180); s.rect(0, h - 8, w, h, WHITE, 180); s.rect(0, 0, 8, h, WHITE, 180); s.rect(w - 8, 0, w, h, WHITE, 180); s.rect(15, 15, w - 15, h - 15, 0xe9e6df, 116); s.vine(26, 22, w - 26, h - 22, 6, (WHITE, WHITE), 186, 4, WHITE)
    w, h = s.at(R['wreath']); s.rect(0, 0, w, h, 0xe9e6df, 110)                # (the leafy frame of the round window)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 40, endpoint=False)):
        for d, k in ((62, 0), (53, 1)): x, y = 74 + d * math.cos(a), 86 + d * 1.18 * math.sin(a); b = a + math.pi / 2 + (0.6 if k else -0.6); s.poly([(x - 11 * math.cos(b), y - 11 * math.sin(b)), (x - 5 * math.sin(b), y + 5 * math.cos(b)), (x + 11 * math.cos(b), y + 11 * math.sin(b)), (x + 5 * math.sin(b), y - 5 * math.cos(b))], WHITE, 176 + 26 * k + 10 * (i % 2))
    s.ell(74, 86, 47, 56, SHADE, 130); s.ell(74, 86, 43, 52, 0xb4c9d8, 100); s.line([(74, 34), (74, 138)], 3, WHITE, 120); s.line([(31, 86), (117, 86)], 3, WHITE, 120)
    w, h = s.at(R['swag']); s.rect(0, 0, w, h, 0xe9e6df, 110)
    for i, t in enumerate(np.linspace(0, 1, 30)): x, y = 14 + 172 * t, 14 + 4 * 40 * t * (1 - t); r = 5 + 7 * math.sin(math.pi * t); s.ell(x, y, r, r * 0.9, WHITE, 176 + 34 * (i % 3) / 2); s.ell(x + 3, y + r * 0.5, 3.4, 3, WHITE, 214)
    for x in (12, 188): s.curl(x, 13, 10, 0, 1, 4, WHITE, 200); [s.ell(x, 26 + 6 * i, 5 - 0.5 * i, 4, WHITE, 190) for i in range(7)]
    w, h = s.at(R['leaves']); s.rect(0, 0, w, h, WHITE, 100)                   # (mouldings: leaves; eggs)
    for i in range(24): x = (i + 0.5) * w / 24; s.poly([(x - 11, h), (x - 9, 9), (x, 2), (x + 9, 9), (x + 11, h)], WHITE, 170); s.line([(x, 5), (x, h)], 2, SHADE, 128); s.line([(x - 6, 12), (x, h)], 1.4, None, 200); s.line([(x + 6, 12), (x, h)], 1.4, None, 200)
    w, h = s.at(R['eggs']); s.rect(0, 0, w, h, SHADE, 90); [(s.ell((i + 0.5) * w / 34, 7, 5.6, 7.6, WHITE, 210), s.line([(i * w / 34, 1), (i * w / 34, h)], 1.8, WHITE, 190)) for i in range(35)]
    w, h = s.at(R['rosette']); s.rect(0, 0, w, h, WHITE, 110)
    for k, (r, n) in enumerate(((56, 12), (42, 10), (26, 8))): [s.poly([(62 + r * 0.3 * math.cos(a), 62 + r * 0.3 * math.sin(a)), (62 + r * 0.8 * math.cos(a - 0.24), 62 + r * 0.8 * math.sin(a - 0.24)), (62 + r * math.cos(a), 62 + r * math.sin(a)), (62 + r * 0.8 * math.cos(a + 0.24), 62 + r * 0.8 * math.sin(a + 0.24))], WHITE, 150 + 30 * k) for a in np.linspace(0.2 * k, 6.283 + 0.2 * k, n, endpoint=False)]
    s.ell(62, 62, 9, 9, GOLD, 230)


def hearth(s):
    """A fireplace's front: a curved head with two scrolls, a black fender, logs behind it."""
    w, h = s.at(R['hearth']); s.rect(0, 0, w, h, 0xc9c8c4, 150); c = w / 2; s.rect(0, 0, w, 12, 0xdedcd6, 214); s.rect(0, 12, w, 17, 0xb0aeaa, 120)
    P = [(48, h), (48, 62), (62, 46), (92, 44), (c, 34), (w - 92, 44), (w - 62, 46), (w - 48, 62), (w - 48, h)]; s.poly([(x + (6 if x < c else -6 if x > c else 0) * -1, y - 7) for x, y in P], 0xdedcd6, 196); s.poly(P, 0x17130f, 90)
    for g in (-1, 1): s.curl(c + g * 26, 28, 15, 0, g, 6, 0xdedcd6, 206, 1.2); s.curl(c + g * 112, 40, 16, 0, -g, 6, 0xdedcd6, 200, 1.2); s.poly([(c + g * 108, h), (c + g * 112, 66), (c + g * 138, 58), (c + g * 146, h)], 0xd6d4ce, 186); s.curl(c + g * 128, h - 22, 13, 0, g, 5, 0xdedcd6, 206)
    s.ell(c, 28, 9, 11, 0xe6e4de, 220); s.rect(64, 72, w - 64, h, 0x231c17, 96); [s.line([(64, 72 + 11 * i), (w - 64, 72 + 11 * i)], 1.2, 0x120e0b, 80) for i in range(6)]
    for x0, x1, y in ((104, 196, h - 26), (112, 190, h - 38), (98, 170, h - 16)): s.line([(x0, y), (x1, y - 4)], 11, 0x5d4430, 150); s.ell(x0, y, 5.5, 5.5, 0xb08a5c, 160)
    for i in range(23): x = 58 + i * 8; s.line([(x, h), (x, h - 30)], 2, 0x2b2b2c, 190)
    s.line([(56, h - 30), (w - 56, h - 30)], 4, 0x3a3a3b, 200); s.line([(56, h - 4), (w - 56, h - 4)], 4, 0x3a3a3b, 200)


def rooms(s):
    w, h = s.at(R['tile']); s.rect(0, 0, w, h, 0xe9e4d6, 130)                  # (a stove's tile, blue grey on cream)
    for g in (-1, 1):
        for q in (-1, 1): s.curl(45 + g * 21, 45 + q * 21, 14, math.atan2(-q, -g), g * q, 3.4, 0x6f8494); s.ell(45 + g * 45, 45 + q * 45, 12, 12, 0x8fa1ac); s.ell(45 + g * 45, 45 + q * 45, 6, 6, 0xe9e4d6)
        s.line([(45 + g * 6, 45), (45 + g * 38, 45)], 2.4, 0x6f8494); s.line([(45, 45 + g * 6), (45, 45 + g * 38)], 2.4, 0x6f8494); s.ell(45 + g * 38, 45, 4, 4, 0x6f8494); s.ell(45, 45 + g * 38, 4, 4, 0x6f8494)
    s.ell(45, 45, 9, 9, 0x5d7486); s.ell(45, 45, 4, 4, 0xe9e4d6)
    w, h = s.at(R['wood']); s.rect(0, 0, w, h, 0xa87443, 120); s.rect(0, 0, w, 7, 0xb98450, 190); s.rect(0, h - 7, w, h, 0xb98450, 190); s.rect(0, 0, 7, h, 0xb98450, 190); s.rect(w - 7, 0, w, h, 0xb98450, 190); s.filled(11, 11, w - 11, h - 11, 11, 3, 0xbd8a55, 186)      # (carved oak)
    w, h = s.at(R['sheaf']); s.grade(0, 0, w, h * 0.55, 0xb7a988, 0xd8b27e); s.rect(0, h * 0.55, w, h, 0x6b5230); s.poly([(32, 92), (56, 92), (52, 56), (66, 24), (22, 24), (36, 56)], 0xa8772c); [s.line([(44 + a * 0.35, 90), (44 + a * 0.3, 56), (44 + a, 20)], 1.6, dark(0xc89a44, 0.7 + 0.5 * (a % 2))) for a in range(-24, 25, 3)]; s.line([(36, 57), (52, 57)], 4, 0x5a3a1c)
    def person(r, coat, sash, hair, back, gown):
        w, h = s.at(r); s.grade(0, 0, w, h, back, dark(back, 0.5)); c = w / 2
        s.poly([(c - 52, h), (c - 46, 108), (c - 26, 88), (c - 8, 82), (c + 8, 82), (c + 26, 88), (c + 46, 108), (c + 52, h)], coat); [s.line([(c - 44 + 18 * i, h), (c - 30 + 12 * i, 96)], 4, dark(coat, 0.72 if i % 2 else 1.25)) for i in range(6)]
        if gown: s.poly([(c - 18, 84), (c + 18, 84), (c + 10, 100), (c - 10, 100)], 0xd9b394); s.line([(c - 24, 92), (c - 9, 102), (c + 9, 102), (c + 24, 92)], 5, 0xefe6d6); [s.ell(c + a, 82 + 0.05 * (100 - a * a) * 0.1, 2, 2, 0xf1ece0) for a in range(-10, 11, 4)]
        else: s.poly([(c - 9, 82), (c + 9, 82), (c + 5, 112), (c - 5, 112)], 0xefe9dc); s.line([(c - 34, 96), (c + 30, h)], 9, sash); [s.ell(c + 12, 112 + 14 * i, 2.4, 2.4, GOLD) for i in range(3)]
        s.rect(c - 7, 64, c + 7, 86, 0xa87e60); s.rect(c - 7, 64, c + 1, 86, 0xc39a7a); s.ell(c, 45, 23, 27, dark(hair, 0.6)); s.ell(c - 16, 62, 8, 14, dark(hair, 0.75)); s.ell(c + 17, 62, 8, 14, dark(hair, 0.45)); [s.ell(c - 17 + 5 * i, 27 + abs(i - 3) * 4.4, 6, 5, dark(hair, 1.05 - 0.09 * i)) for i in range(7)]; [s.ell(c + g * 18, 48 + 9 * i, 6, 6, dark(hair, 0.95 if g < 0 else 0.6)) for g in (-1, 1) for i in range(4)]
        s.ell(c + 1.5, 50, 14, 19, 0x9a6d50); s.ell(c - 0.5, 50, 13, 18.5, 0xb98a6a); s.ell(c - 2, 49, 11, 17, 0xd2a685); s.ell(c - 3.5, 46, 8, 11, 0xe2bd9d); s.ell(c - 7, 56, 3.6, 3, 0xd49a80)
        [(s.ell(c + e, 47, 3.4, 2.0, 0x8a624a), s.ell(c + e, 47.3, 1.7, 1.5, 0x2f211a), s.line([(c + e - 4, 43.4), (c + e + 3.6, 43)], 1.3, 0x7d5a44)) for e in (-7, 4.6)]; s.poly([(c - 1.4, 46), (c + 1.4, 46), (c + 2.4, 56), (c - 1.8, 56.5)], 0xb5866a); s.line([(c - 1.8, 46), (c - 2, 55)], 1.2, 0xeccbad); s.line([(c - 5, 61.5), (c + 3.6, 61.5)], 1.7, 0x9c5145); s.line([(c - 3.4, 63.6), (c + 2.2, 63.6)], 1.4, 0xc17e6c)
    person(R['lady'], 0x5f7a94, 0, 0x8d8478, 0x55483a, True); person(R['lord'], 0x7a3a34, 0x5f86a8, 0xcfc8bc, 0x3f4640, False)
    q = np.random.default_rng(8)
    w, h = s.at(R['sea']); s.grade(0, 0, w, 74, 0x71838f, 0xc9a77c); [s.ell(q.random() * w, 14 + 44 * q.random(), 20 + 24 * q.random(), 5 + 6 * q.random(), mix(0x9aa0a0, 0xc4a888, q.random())) for _ in range(40)]; s.grade(0, 74, w, h, 0x8a9a94, 0x3f4c4a); [s.line([(x, y), (x + 20, y + 1)], 1.4, dark(0xaebab0, 0.6 + 0.6 * q.random())) for x, y in zip(q.random(80) * w, 76 + q.random(80) * 58)]
    for x, k in ((66, 1.0), (140, 0.62), (172, 0.4)): y = 86; s.poly([(x - 26 * k, y - 8 * k), (x + 28 * k, y - 10 * k), (x + 20 * k, y + 3 * k), (x - 20 * k, y + 3 * k)], 0x4a3524); [(s.line([(x + a * k, y - 8 * k), (x + a * k, y - 58 * k)], 1.8 * k + 0.6, 0x3a2a1c), s.poly([(x + (a - 9) * k, y - 16 * k), (x + (a + 10) * k, y - 16 * k), (x + (a + 8) * k, y - 34 * k), (x + (a - 7) * k, y - 34 * k)], 0xe2d6bc), s.poly([(x + (a - 7) * k, y - 36 * k), (x + (a + 8) * k, y - 36 * k), (x + (a + 6) * k, y - 52 * k), (x + (a - 5) * k, y - 52 * k)], 0xd3c4a6)) for a in (-13, 10)]
    w, h = s.at(R['farm']); s.grade(0, 0, w, 70, 0x9db0bc, 0xead7b4); s.poly([(0, 64), (60, 54), (130, 62), (w, 50), (w, h), (0, h)], 0x7c7a48); s.poly([(0, 92), (90, 80), (w, 96), (w, h), (0, h)], 0x5d5630); s.poly([(70, h), (104, 88), (116, 70), (122, 70), (120, 90), (118, h)], 0xc4a878); s.rect(132, 54, 170, 74, 0xc9b08a); s.poly([(127, 56), (150, 38), (176, 56)], 0x7a5238); s.rect(148, 62, 156, 74, 0x4a3626)
    for i, (x, y, r) in enumerate(((28, 44, 34), (58, 56, 18), (190, 46, 22))): s.line([(x, y + 30), (x + 2, y - 4)], 5, 0x4a3826); leafy(s, x, y, r, 0x6b7440, 70, None, i + 20, 0.8)
    w, h = s.at(R['flowers']); s.grade(0, 0, w, h, 0x3a332c, 0x241d18); s.rect(0, h - 30, w, h, 0x6d5038); s.poly([(46, h - 22), (82, h - 22), (90, h - 48), (80, h - 66), (48, h - 66), (38, h - 48)], 0x8fa3ae); s.line([(44, h - 46), (84, h - 46)], 3, 0xc4d0d4)
    for i in range(30): a, d = q.random() * 6.283, math.sqrt(q.random()); x, y = 64 + 40 * d * math.cos(a), 58 + 38 * d * math.sin(a); s.line([(x, y), (64, h - 64)], 1, 0x4a5a34); leafy(s, x, y, 9, 0x54683c, 6, None, i)
    for i in range(22): a, d = i * 2.4, math.sqrt((i + 0.5) / 22); x, y = 64 + 38 * d * math.cos(a), 56 + 35 * d * math.sin(a); k = (0xd98c86, 0xe9d9c4, 0xc9574e, 0xe3b45c, 0x9d8ab8)[i % 5]; r = 7 + 3 * q.random(); s.ell(x, y, r, r, dark(k, 0.75)); s.ell(x - 1.5, y - 1.5, r * 0.72, r * 0.68, k); s.ell(x - 1, y - 1, r * 0.3, r * 0.28, dark(k, 0.62))
    w, h = s.at(R['ship']); s.grade(0, 0, w, h, 0x2f3a44, 0x59605a); s.ell(64, 60, 44, 40, 0x7d8a86); s.ell(56, 52, 34, 28, 0xb9b8a0); s.poly([(0, 78), (128, 70), (128, 112), (0, 112)], 0x2c3a3a); leafy(s, 24, 40, 24, 0x3f4a30, 60, None, 41, 1.0); leafy(s, 110, 50, 20, 0x48502f, 50, None, 42, 1.0); s.line([(20, 80), (24, 40)], 4, 0x2a2018)
    w, h = s.at(R['frieze']); s.rect(0, 0, w, h, 0xc08a50); s.rect(0, 0, w, 6, 0x7d4f2a); s.rect(0, h - 6, w, h, 0x7d4f2a); x = 8                                     # (old houses in inlaid wood)
    while x < w - 34:
        b, t = 26 + int(q.integers(26)), 22 + int(q.integers(16)); b = min(b, w - 8 - x); k = (0x8a5a30, 0xd6a468, 0x6b4426, 0xb0753c)[int(q.integers(4))]; s.rect(x, h - 8 - t, x + b, h - 8, k); g = int(q.integers(3))
        s.poly([(x - 1, h - 8 - t), (x + b / 2, h - 24 - t), (x + b + 1, h - 8 - t)] if g < 2 else [(x, h - 8 - t), (x, h - 18 - t), (x + b * 0.25, h - 18 - t), (x + b * 0.3, h - 26 - t), (x + b * 0.7, h - 26 - t), (x + b * 0.75, h - 18 - t), (x + b, h - 18 - t), (x + b, h - 8 - t)], dark(k, 0.62 if g < 2 else 1.1))
        for a in np.arange(x + 5, x + b - 5, 8): [s.rect(a, z, a + 4, z + 5, dark(k, 0.5)) for z in range(h - 4 - t, h - 14, 10)]
        x += b + 3


if __name__ == '__main__':
    to = os.environ.get('ART') or os.path.join(ROOT, 'public', 'data', 'tln', 'bake', 'halls', 'kadriorgart.webp')
    s = Sheet(col=0xcfccc4); ceiling(s); arms(s, R['arms']); arms(s, R['arms2'], True); mirror(s); fan(s); stucco(s); hearth(s); rooms(s); s.done(to, noise=2.0)
    oiled(to, [(R[n], m) for n, m in (('lady', (0.5, 0.33)), ('lord', (0.5, 0.33)), ('sea', (0.42, 0.4)), ('farm', (0.45, 0.45)), ('flowers', (0.48, 0.36)), ('ship', (0.46, 0.45)), ('ceil', None))])
