"""Kumu's own picture (artkit.py): what hangs, stands and is written in its halls, painted by code after photographs of the rooms, which are for looking at only.

    python3 tools/tln/blender/kumuart.py        # public/data/tln/bake/halls/kumuart.webp's pieces, named in R

None of it is a real painting: the great bright canvases, the landscapes, the faces and the posters are nobody's, only of the kinds that hang there."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import ROOT, Sheet, dark, mix, oiled                                   # noqa: E402

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# (a piece: its left, its top, how wide, how high, in dots of a picture of 1024 by 1024; 8 dots at least between two)
R = {**{f'big{i}': (8 + 256 * i, 8, 240, 320) for i in range(4)}, **{f'land{i}': (8 + 168 * i, 338, 160, 112) for i in range(6)}, **{f'face{i}': (8 + 92 * i, 460, 84, 108) for i in range(11)},
     **{f'post{i}': (8 + 92 * i, 578, 84, 120) for i in range(5)}, **{f'print{i}': (468 + 92 * i, 578, 84, 84) for i in range(4)}, 'still0': (836, 578, 84, 108), 'still1': (928, 578, 88, 108),
     'sign': (8, 708, 352, 128), 'shop': (370, 708, 176, 128), 'film': (556, 708, 224, 126), 'park': (790, 708, 160, 208), 'wide0': (8, 846, 300, 150), 'wide1': (318, 846, 300, 150), 'plan': (628, 846, 152, 150)}
SKINS = (0xd9b08c, 0xcda07c, 0xe2bd9d, 0xc4946e)


def leafy(s, x, y, r, col, n=50, seed=0, flat=0.7):
    q = np.random.default_rng(seed)
    for i in range(n):
        a, d = q.random() * 6.283, math.sqrt(q.random()); h = 1.0 - 0.3 * d * math.sin(a); s.ell(x + r * d * math.cos(a), y + r * flat * d * math.sin(a), r * (0.1 + 0.12 * q.random()), None, dark(col, h * (0.62 + 0.6 * q.random())))


def big(s, i):
    """The great bright canvases of the hall under the terrace: flames, a chevron, petals, waves; each stripe of them runs from dark to light."""
    w, h = s.at(R[f'big{i}'])
    P = ((0xd8262f, 0xf0572a, 0xf79a2b, 0xf9c94e, 0x7a2b8a, 0xe0479a, 0x3b1d5e, 0x1f9a94), (0xb3203c, 0xe8443a, 0xf58a3c, 0x2b1a4a, 0x6b3fa0, 0xf4c6b0, 0x159a9c, 0xd0306f), (0xe03a5a, 0xf4a23a, 0x7b2f96, 0xf0d060, 0x2a7f9a, 0xef6f8f, 0x4a1d50, 0xf26a30), (0x8e1f45, 0xd93b34, 0xf1833a, 0x5a2a80, 0x2e9c8c, 0xf6bf5a, 0xe8588a, 0x251640))[i]
    def stripe(a, b, c, d, n=7):                                           # (between two lines of as many points, from the colour c to d)
        q = lambda t: [(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(a, b)]
        for j in range(n): s.poly(q(j / n) + q(min(1.0, (j + 1.3) / n))[::-1], mix(c, d, j / (n - 1)))
    s.rect(0, 0, w, h, P[4]); T = np.linspace(0, 1, 15)
    if i == 0:                                                             # (feathers sweeping up to the right, a scarlet body with a jagged edge under them)
        f = lambda e: [(w * t, h * (0.84 - 1.2 * e) + 60 * (1 - t) ** 2 - 74 * t + 13 * math.sin(5 * t + 9 * e)) for t in T]
        for j in range(12): stripe(f(j / 12), f((j + 1.15) / 12), dark(P[(j * 3) % 8], 0.72), P[(j * 3 + 1 + j % 2) % 8])
        teeth = [(w * t, h * (0.6 + 0.05 * (k % 2)) - 16 * math.sin(3 * t)) for k, t in enumerate(T)]; stripe(teeth, [(x, y + h * 0.3) for x, y in teeth], P[1], P[0]); s.rect(0, h * 0.88, w, h, dark(P[0], 0.8))
        teeth = [(w * (0.12 + 0.66 * t), h * (0.7 + 0.04 * (k % 2))) for k, t in enumerate(T)]; stripe(teeth, [(x * 0.9 + 8, h * (0.93 + 0.02 * math.sin(k))) for k, (x, y) in enumerate(teeth)], P[5], dark(P[4], 0.9)); stripe([(w * (0.2 + 0.44 * t), h * (0.77 - 0.03 * math.sin(3.1 * t))) for t in T], [(w * (0.24 + 0.36 * t), h * 0.87) for t in T], P[3], P[1])
    elif i == 1:                                                           # (a great V of wings)
        for g in (-1, 1):
            f = lambda e: [(w / 2 + g * w * 0.54 * t, h * (1.5 * e - 0.2) + 150 * (1 - t) ** 1.5 - 62 * t) for t in T]
            for j in range(13): c, d = P[(j * 3) % 8], P[(j * 5 + 2) % 8]; stripe(f(j / 13), f((j + 1.1) / 13), dark(c, 0.8 if g > 0 else 0.62), mix(c, d, 0.6))
        [s.ell(w / 2, h * 0.34, 17 - 3 * j, 74 - 11 * j, mix(P[3], P[5], j / 4)) for j in range(5)]
    elif i == 2:                                                           # (petals round an eye)
        X, Y = w * 0.56, h * 0.44
        for r in range(5, 0, -1):
            for j in range(9 + r):
                a = j * 2 * math.pi / (9 + r) + r * 0.7; L, B = 52 * r, 15 + 9 * r; e = (math.cos(a), math.sin(a)); n = (-e[1], e[0]); c, d = P[(j * 2 + r) % 8], P[(j + r * 3) % 8]
                q = lambda g: [(X + e[0] * L * t + n[0] * g * B * math.sin(math.pi * t ** 1.4), Y + e[1] * L * t * 1.1 + n[1] * g * B * math.sin(math.pi * t ** 1.4)) for t in T]
                stripe(q(-1), q(1), dark(c, 0.62), mix(c, d, 0.35), 5)
        [s.ell(X, Y, 20 - 4 * j, 22 - 4 * j, mix(P[6], P[3], j / 4)) for j in range(5)]
    else:                                                                  # (hills like waves, a sun)
        f = lambda e: [(w * t, h * (1.25 * e - 0.1) - 26 * math.sin(3.6 * t + 6 * e) - 26 * t) for t in T]
        for j in range(12): stripe(f(j / 12), f((j + 1.15) / 12), dark(P[(j * 3 + 1) % 8], 0.66), mix(P[(j * 3 + 1) % 8], P[(j * 5) % 8], 0.3))
        [s.ell(w * 0.68, h * 0.21, 38 - 7 * j, None, mix(P[1], P[5], j / 4)) for j in range(5)]


def land(s, r, i, tall=False):
    """A landscape: 0 coast, 1 lake wood, 2 bright hills, 3 snow, 4 town roofs, 5 rye."""
    w, h = s.at(r); q = np.random.default_rng(20 + i); sky = ((0x9db3bf, 0xe6d3ae), (0x8aa3a8, 0xd9d2b0), (0x3f7fb0, 0xf2a45a), (0xb3bccb, 0xe9dfe0), (0x6f86a0, 0xe8b98c), (0x7fa0b8, 0xefe0b4))[i % 6]; y0 = h * (0.5, 0.42, 0.4, 0.5, 0.36, 0.45)[i % 6]
    s.grade(0, 0, w, y0 + 4, *sky); [s.ell(q.random() * w, y0 * 0.75 * q.random(), 12 + 18 * q.random(), 3 + 4 * q.random(), mix(sky[1], 0xffffff, 0.35 * q.random())) for _ in range(16)]
    if i % 6 == 0:
        s.grade(0, y0, w, h, 0x7f979a, 0x4d6668); [s.line([(x, y), (x + 14, y + 0.6)], 1.2, dark(0xb9c8c4, 0.7 + 0.5 * q.random())) for x, y in zip(q.random(70) * w, y0 + 4 + q.random(70) * (h - y0))]; s.poly([(0, h), (0, h * 0.72), (w * 0.3, h * 0.78), (w * 0.52, h)], 0xb8a07c); [s.ell(w * x, h * y, 6 * k, 4 * k, dark(0x6e6a62, 0.8 + 0.4 * q.random())) for x, y, k in ((0.1, 0.8, 1.6), (0.22, 0.86, 1.1), (0.4, 0.94, 0.9), (0.62, 0.7, 0.8))]; s.poly([(w * 0.7, y0 + 2), (w * 0.72, y0 - 22), (w * 0.83, y0 + 1)], 0xeee3cc); s.poly([(w * 0.66, y0 + 1), (w * 0.84, y0 + 1), (w * 0.8, y0 + 6), (w * 0.69, y0 + 6)], 0x4a3628)
    elif i % 6 == 1:
        s.poly([(0, y0 + 6), (w * 0.4, y0 - 5), (w, y0 + 3), (w, h * 0.6), (0, h * 0.6)], 0x4c6040); [leafy(s, w * (0.04 + 0.09 * j), y0 - 2, 11 + 5 * q.random(), 0x55693f, 26, j) for j in range(12)]; s.grade(0, h * 0.58, w, h, 0x90a3a0, 0x46585a); [s.line([(x, y), (x + 20, y)], 1.4, dark(0x64785a, 0.7 + 0.8 * q.random())) for x, y in zip(q.random(60) * w, h * 0.6 + q.random(60) * h * 0.38)]; leafy(s, w * 0.12, h * 0.8, 20, 0x3f5030, 60, 90); leafy(s, w * 0.9, h * 0.9, 16, 0x4a5a34, 50, 91)
    elif i % 6 == 2:
        for j, c in enumerate((0x3a6fa8, 0x7a5fb0, 0x2f8f86, 0xe07a3a, 0x9aa83a, 0xc9483f)): y = y0 + (h - y0) * j / 6; s.poly([(0, h), *[(w * t, y - 9 * math.sin(4.1 * t + 1.7 * j)) for t in np.linspace(0, 1, 15)], (w, h)], c)
        [s.ell(q.random() * w, y0 + q.random() * (h - y0), 3 + 4 * q.random(), 2 + 2 * q.random(), (0xf2c14e, 0xe8583a, 0x3fa08c, 0xf4e2b0, 0x6a4a9a)[int(q.integers(5))]) for _ in range(90)]; s.ell(w * 0.74, y0 * 0.55, 10, None, 0xfbe39a)
    elif i % 6 == 3:
        s.grade(0, y0, w, h, 0xdfe3ea, 0xb9c3d4); [s.poly([(w * x, y0 + 8), (w * x - 7 * k, y0 + 10), (w * x, y0 - 26 * k), (w * x + 7 * k, y0 + 10)], dark(0x44584e, 0.8 + 0.4 * q.random())) for x, k in ((0.08, 1.1), (0.16, 0.8), (0.24, 1.2), (0.72, 0.9), (0.8, 1.3), (0.92, 1.0))]; s.poly([(w * 0.42, h), (w * 0.46, h * 0.7), (w * 0.5, y0 + 6), (w * 0.53, y0 + 6), (w * 0.54, h * 0.7), (w * 0.6, h)], 0x9fb0c8); s.rect(w * 0.55, y0 - 4, w * 0.68, y0 + 10, 0x7a4f3a); s.poly([(w * 0.53, y0 - 4), (w * 0.61, y0 - 16), (w * 0.7, y0 - 4)], 0xeceff4)
    elif i % 6 == 4:
        s.poly([(0, y0), (w, y0 - 4), (w, h), (0, h)], 0x6f7a5c)
        for j in range(16): x = w * (j * 0.618 % 1); y = y0 + 6 + j * 4; b = 20 + 12 * q.random(); s.rect(x - b / 2, y, x + b / 2, h, dark((0xd9b48c, 0xc98f6a, 0xe3cfa8, 0xa9b0a4)[j % 4], 0.75 + 0.3 * q.random())); s.poly([(x - b / 2 - 2, y), (x, y - 14), (x + b / 2 + 2, y)], dark(0xa84f36, 0.7 + 0.5 * q.random())); [s.rect(x + a, y + 8, x + a + 4, y + 14, 0x3a4450) for a in (-7, 3)]
        s.rect(w * 0.6, y0 - 14, w * 0.68, y0 + 22, 0xe6dcc6); s.poly([(w * 0.59, y0 - 14), (w * 0.64, 4), (w * 0.69, y0 - 14)], 0x3f5a56)
    else:
        s.poly([(0, y0), (w, y0 - 4), (w, h), (0, h)], 0xc9a24a); [s.line([(x, y), (x + 3, y - 10)], 1.2, dark(0xdfbf66, 0.65 + 0.6 * q.random())) for x, y in zip(q.random(260) * w, y0 + 8 + q.random(260) * (h - y0))]; [leafy(s, w * (0.1 + 0.16 * j), y0 - 3, 10 + 6 * q.random(), 0x5a6f46, 24, 50 + j) for j in range(6)]; [s.poly([(w * x - 7, h * y), (w * x, h * y - 17), (w * x + 7, h * y)], 0xa8803a) for x, y in ((0.3, 0.72), (0.52, 0.8), (0.7, 0.7), (0.86, 0.86))]


def face(s, i):
    """A likeness of nobody."""
    w, h = s.at(R[f'face{i}']); q = np.random.default_rng(300 + i); back = (0x4a3a2c, 0x39403a, 0x5a4636, 0x2f3540, 0x6a5a44, 0x43332e, 0x51584a, 0x2e2a28, 0x7a6248, 0x3c4a50, 0x57402e)[i]; coat = (0x2c2a30, 0x7a3230, 0x3f5a78, 0x22262a, 0x9a8a72, 0x35503f, 0x5a2f4a, 0x1f2a44, 0xd9cdb8, 0x7a5a34, 0x26221f)[i]; hair = (0x3a2a1e, 0x8a7a64, 0x5a3a22, 0xb9b4aa, 0x241c18, 0xa06a34, 0x4a3426, 0x6e6258, 0x7a4a26, 0xcfc8ba, 0x2f241c)[i]; gown = i in (1, 4, 6, 8); skin = SKINS[i % 4]
    s.grade(0, 0, w, h, back, dark(back, 0.55)); c = w / 2 + (i % 3 - 1) * 2; t = (i % 2) * 2 - 1
    s.poly([(c - 37, h), (c - 33, 80), (c - 18, 68), (c + 18, 68), (c + 33, 80), (c + 37, h)], coat); [s.line([(c - 30 + 12 * j, h), (c - 20 + 8 * j, 76)], 2.6, dark(coat, 0.7 if j % 2 else 1.3)) for j in range(6)]
    if gown: s.poly([(c - 17, 67), (c + 17, 67), (c + 9, 84), (c - 9, 84)], skin); s.line([(c - 19, 70), (c - 8, 84), (c + 8, 84), (c + 19, 70)], 3.4, 0xeee6d8)
    else: s.poly([(c - 8, 66), (c + 8, 66), (c + 3, 88), (c - 3, 88)], 0xece6da); s.poly([(c - 5, 70), (c + 5, 70), (c + 2, 78), (c - 2, 78)], dark(coat, 0.6))
    s.rect(c - 6, 54, c + 6, 70, dark(skin, 0.72)); s.ell(c, 39, 17, 21, dark(hair, 0.75)); [s.ell(c - 13 + 4.4 * j, 24 + abs(j - 3) * 3.2, 5, 4, dark(hair, 0.75 + 0.1 * j)) for j in range(7)]
    if gown: [s.ell(c + g * 15, 44 + 5 * j, 4.4, 4, dark(hair, 0.8 - 0.06 * j)) for g in (-1, 1) for j in range(4)]
    s.ell(c, 42, 12.4, 16.4, dark(skin, 0.78)); s.ell(c - t * 1.6, 41.4, 10.4, 14.8, skin); s.ell(c - t * 3.4, 38, 6, 8.6, dark(skin, 1.09))
    [(s.ell(c + e, 40, 2.7, 1.5, dark(skin, 0.7)), s.ell(c + e, 40.2, 1.3, 1.2, 0x2a201a), s.line([(c + e - 3.2, 36.8), (c + e + 3, 36.6)], 1.1, dark(hair, 0.8))) for e in (-5.2, 4.8)]; s.line([(c - t, 40), (c - t * 1.8, 47), (c + t, 47.6)], 1.2, dark(skin, 0.72)); s.line([(c - 3.6, 51.6), (c + 3.4, 51.6)], 1.5, 0x96504a)
    if i in (0, 3, 7, 10): s.poly([(c - 11, 46), (c + 11, 46), (c + 8, 60), (c, 66), (c - 8, 60)], dark(hair, 0.9)); s.ell(c, 51, 5, 1.8, 0x96504a); s.line([(c - 7, 49), (c, 47.6), (c + 7, 49)], 2.2, dark(hair, 1.05))


def posters(s):
    K = ((0x20242a, 0xf0ece2, 0xd8463a), (0xe9e4d8, 0x20242a, 0x3f6fa0), (0xc8d4d0, 0x1d2b33, 0xe08a3a), (0x3a6f8f, 0xf4f0e4, 0xf2c14e), (0xd9583f, 0xf6ead2, 0x2a2230))
    for i, (a, b, c) in enumerate(K):
        w, h = s.at(R[f'post{i}']); s.rect(0, 0, w, h, a); s.text(7, 16, ('KUMU', 'NÄITUS', 'GRAAFIKA', 'SKULPTUUR', 'MAAL')[i], (14, 13, 10, 8.6, 14)[i], b, 1.0, SANS); s.text(6, h - 14, ('10.–28.', '6. korrus', 'suur saal', 'sisehoov', 'B-tiib')[i], 7, b, 1.0, SANS)
        if i == 0: [s.rect(12 + 16 * x, 30 + 18 * y, 24 + 16 * x, 44 + 18 * y, mix(b, c, 0.5 * ((x + y) % 3))) for x in range(4) for y in range(4)]
        elif i == 1: s.ell(w / 2, 62, 27, None, c); s.ell(w / 2 + 8, 56, 12, None, 0xe9b27a)
        elif i == 2: [s.line([(8, 34 + 7 * j), (w - 8, 28 + 7 * j + 5 * math.sin(j))], 2, c if j % 3 == 0 else b) for j in range(10)]
        elif i == 3: s.poly([(20, 100), (28, 50), (42, 30), (56, 54), (64, 100)], b); s.ell(42, 34, 9, 11, c)
        else: [s.poly([(10 + 14 * j, 98), (18 + 14 * j, 32 + 9 * (j % 3)), (24 + 14 * j, 98)], (b, c, 0xf2b04e)[j % 3]) for j in range(5)]
    for i in range(4):                                                     # (prints in black and white)
        w, h = s.at(R[f'print{i}']); s.rect(0, 0, w, h, 0xece8de); q = np.random.default_rng(500 + i); s.rect(11, 9, w - 11, h - 14, 0xd6d0c2)
        if i == 0: [s.line([(12, 14 + 4 * j), (w - 12, 14 + 4 * j + 6 * math.sin(j * 0.9))], 1.1, 0x35322e) for j in range(14)]; s.ell(44, 38, 14, None, 0x2b2926)
        elif i == 1: [s.rect(14 + 11 * j, 62 - 7 * ((j * 5) % 6), 22 + 11 * j, 69, dark(0x3a3733, 0.8 + 0.25 * (j % 3))) for j in range(5)]
        elif i == 2: leafy(s, 42, 34, 19, 0x4a4742, 80, 7); s.line([(42, 68), (42, 40)], 3.4, 0x2b2926)
        else: s.ell(42, 32, 10, 13, 0x5a5650); s.poly([(22, 69), (30, 48), (54, 48), (62, 69)], 0x3a3733)


def words(s):
    w, h = s.at(R['sign']); s.rect(0, 0, w, h, 0xb9bcb8); [s.line([(w * j / 3, 0), (w * j / 3, h)], 1.2, 0x8c908d) for j in (1, 2)]; s.line([(0, 0), (w, 0)], 3, 0x8c908d)
    T = lambda x, y, q, z, c=0x24282a: s.text(x, y, q, z, c, 1.0, SANS)
    T(118, 24, 'Näitused', 21); T(119, 43, 'Exhibitions', 8.5, 0x3a3f41); T(118, 68, 'Kassa', 21); T(119, 87, 'Ticket office', 8.5, 0x3a3f41); T(264, 68, 'Info', 21); T(265, 87, 'Information', 8.5, 0x3a3f41)
    [s.rect(118 + 20 * j, 110, 134 + 20 * j, 124, 0x24282a) for j in range(3)]; [s.ell(126 + 20 * j, 114, 2, None, 0xdfe0dc) for j in range(3)]; [s.rect(124 + 20 * j, 116.5, 128 + 20 * j, 122, 0xdfe0dc) for j in range(3)]; s.poly([(322, 16), (338, 16), (338, 32)], 0x24282a)
    w, h = s.at(R['shop']); s.rect(0, 0, w, h, 0xe6e8ea); T(66, 30, 'Pood', 27); T(114, 60, 'Shop', 13); T(84, 82, 'avatud · open', 8, 0x4a5054); T(90, 97, '11:00–18:00', 8, 0x4a5054)
    w, h = s.at(R['film']); s.grade(0, 0, w, h, 0x5d7488, 0x93a3a8); s.grade(0, 66, w, h, 0x6a7d72, 0x39463f); s.poly([(0, 70), (60, 56), (130, 66), (w, 52), (w, 84), (0, 84)], 0x4a5a50); s.line([(20, 84), (w - 14, 76)], 3, 0xb4c0c4); T(38, 108, 'Jõgi, mis oli siin enne meid', 8.5, 0xf4f4ee)
    w, h = s.at(R['plan']); s.rect(0, 0, w, h, 0x2c3238); T(10, 18, 'KUMU', 16, 0xf0ede4); [T(10, 42 + 17 * j, t, 7.4, 0xd9d6cc) for j, t in enumerate(('7  Kaasaegne kunst', '6  Eesti kunst 1945–91', '5  Eesti kunst kuni 1945', '3  Suur saal · B-tiib', '2  Kassa · Pood', '1  Auditoorium · Kohvik'))]
    for n, (i, r) in enumerate((('still0', 0), ('still1', 1))):
        w, h = s.at(R[i]); q = np.random.default_rng(40 + n); s.grade(0, 0, w, h, (0x3a332c, 0x8a9a94)[n], (0x241d18, 0x5f6a62)[n]); s.rect(0, h - 26, w, h, (0x6d5038, 0xcbb48c)[n]); s.poly([(30, h - 16), (56, h - 16), (60, h - 40), (52, h - 50), (34, h - 50), (26, h - 40)], (0x8fa3ae, 0xb0523a)[n])
        for j in range(18): a, d = j * 2.4, math.sqrt((j + 0.5) / 18); x, y = 43 + 27 * d * math.cos(a), 38 + 23 * d * math.sin(a); c = (0xd98c86, 0xe9d9c4, 0xc9574e, 0xe3b45c, 0x9d8ab8)[(j + n) % 5]; s.ell(x + 2, y + 3, 7, None, 0x4f6040); s.ell(x, y, 6, 5.6, dark(c, 0.8)); s.ell(x - 1, y - 1, 4, 3.8, c)


def park(s):
    """A wood's edge with a hound, high as a door."""
    w, h = s.at(R['park']); s.grade(0, 0, w, h * 0.5, 0xcfc79c, 0x9aa06a); s.grade(0, h * 0.5, w, h, 0x6a6a3c, 0x38371f); [leafy(s, x, y, r, c, 90, j) for j, (x, y, r, c) in enumerate(((20, 40, 46, 0x4d5a2c), (138, 30, 52, 0x3f4e28), (120, 84, 34, 0x5a6a34), (14, 100, 30, 0x46522a)))]; s.line([(24, 150), (20, 60), (34, 8)], 10, 0x3f3222); s.line([(140, 146), (136, 40)], 13, 0x46382a); s.poly([(60, h), (76, 150), (84, 118), (92, 118), (94, 150), (110, h)], 0xb9a878)
    s.grade(0, 168, w, h, 0x7a7440, 0x4a4526); k, x, y = 0x8a4f28, 80, 158                                                       # (the hound: haunch, body, chest, neck, head and muzzle, ears, legs, tail)
    s.line([(x - 20, y - 2), (x - 31, y - 10), (x - 34, y - 20)], 3.4, dark(k, 0.8)); [s.line([(x + a, y + 2), (x + a + b, y + 13), (x + a + c, y + 26)], 5, dark(k, d)) for a, b, c, d in ((-13, -4, -2, 0.62), (12, 1, -1, 0.62), (-18, -3, -5, 0.95), (16, 2, 3, 1.0))]
    s.poly([(x - 24, y - 6), (x - 16, y - 12), (x + 4, y - 10), (x + 18, y - 14), (x + 24, y - 4), (x + 20, y + 8), (x + 2, y + 5), (x - 14, y + 7), (x - 24, y + 3)], k); s.poly([(x + 10, y - 10), (x + 21, y - 32), (x + 31, y - 28), (x + 25, y - 2)], dark(k, 1.08)); s.ell(x + 27, y - 32, 8, 7, dark(k, 1.12)); s.poly([(x + 30, y - 37), (x + 44, y - 31), (x + 43, y - 26), (x + 30, y - 26)], dark(k, 1.05)); s.ell(x + 43, y - 30, 2, None, 0x1c1512); s.poly([(x + 19, y - 37), (x + 26, y - 36), (x + 25, y - 20), (x + 19, y - 22)], dark(k, 0.62)); s.ell(x + 30, y - 34, 1.2, None, 0x1c1512); s.poly([(x + 20, y - 8), (x + 26, y - 6), (x + 22, y + 6)], 0xe0cda8)


if __name__ == '__main__':
    to = os.environ.get('ART') or os.path.join(ROOT, 'public', 'data', 'tln', 'bake', 'halls', 'kumuart.webp'); s = Sheet(col=0xbfbdb6)
    for i in range(4): big(s, i)
    for i in range(6): land(s, R[f'land{i}'], i)
    land(s, R['wide0'], 0); land(s, R['wide1'], 4)
    for i in range(11): face(s, i)
    posters(s); words(s); park(s); s.done(to, noise=1.6)
    oiled(to, [*[(R[f'land{i}'], (0.5, 0.45)) for i in range(6)], *[(R[f'face{i}'], (0.5, 0.36)) for i in range(11)], (R['wide0'], (0.5, 0.45)), (R['wide1'], (0.5, 0.45)), (R['park'], (0.5, 0.5)), (R['still0'], (0.5, 0.4)), (R['still1'], (0.5, 0.4))])
