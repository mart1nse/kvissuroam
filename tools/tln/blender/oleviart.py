"""What is painted, carved and leaded in St Olaf's church: the altar's Crucifixion and its white relief, the Lady chapel's altar, the windows, the organ's and the
gallery's carving, the pulpit, the epitaphs. Drawn here by hand after photographs that were only looked at; none is in it.

  python3 tools/tln/blender/oleviart.py    # public/data/tln/bake/halls/olevisteart.webp (1024 px)

R says where in the picture each piece lies (x, y, wide, high in pixels); oleviste.py sets them on its walls."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import ROOT, Sheet, dark, mix, oiled                             # noqa: E402

R = {'cross': (10, 10, 210, 300), 'relief': (10, 326, 210, 150), 'risen': (10, 492, 130, 200), 'win': (236, 10, 130, 480), 'win2': (382, 10, 70, 220), 'winm': (382, 246, 110, 330), 'gable': (468, 10, 250, 220),
     'quat': (734, 10, 128, 84), 'crest': (878, 10, 136, 84), 'lion': (734, 110, 96, 130), 'eagle': (846, 110, 96, 130), 'epi': (508, 246, 120, 170), 'epi2': (644, 256, 120, 160), 'mgab': (156, 506, 210, 180), 'vine': (156, 702, 210, 30),
     'pew': (780, 256, 100, 100), 'rail': (896, 256, 118, 72), 'door': (780, 372, 120, 210), 'cusp': (916, 344, 98, 98), 'pipes': (508, 432, 250, 150), 'shade': (916, 458, 98, 124)}
GREY, BROWN, RED_, GOLD, GLASS = 0xa39f96, 0x5f4331, 0x7a4029, 0xc39a4c, 0xd5e0ea


def cross(s):
    """The altar's picture: the Crucifixion before a night sky, four who mourn under it."""
    w, h = s.at(R['cross']); s.grade(0, 0, w, h * 0.55, 0x15161c, 0x3a3634); s.grade(0, h * 0.55, w, h * 0.68, 0x4a4238, 0x3a2f24); s.grade(0, h * 0.68, w, h, 0x4b3823, 0x2a1d12); q = np.random.default_rng(2)
    for _ in range(40): x, y = q.random() * w, q.random() * h * 0.5; s.ell(x, y, 16 + 26 * q.random(), 5 + 8 * q.random(), mix(0x1a1a20, 0x4b453f, q.random()))
    s.poly([(0, h * 0.6), (40, h * 0.55), (80, h * 0.585), (130, h * 0.56), (w, h * 0.6), (w, h * 0.7), (0, h * 0.7)], 0x2b2c30)
    c = w / 2 + 2; s.rect(c - 5, 18, c + 5, h * 0.78, 0x5a3a22); s.rect(c - 46, 46, c + 46, 56, 0x6b4527); s.rect(c - 11, 20, c + 11, 32, 0xc9b894); s.ell(c, 60, 13, 13, 0xb58a3c)
    skin, lo = 0xd3a67c, 0x9c6f4c                                          # (the figure: arms up and out, the head sunk to a side)
    for g in (-1, 1): s.line([(c + g * 7, 78), (c + g * 22, 66), (c + g * 40, 50)], 6, lo); s.line([(c + g * 7, 76), (c + g * 22, 64), (c + g * 40, 49)], 4, skin)
    s.poly([(c - 12, 74), (c + 12, 74), (c + 9, 100), (c + 7, 118), (c - 7, 118), (c - 9, 100)], lo); s.poly([(c - 11, 74), (c + 7, 74), (c + 4, 100), (c + 2, 118), (c - 6, 118), (c - 8, 100)], skin)
    s.line([(c - 3, 118), (c - 2, 150), (c, 176)], 8, lo); s.line([(c + 4, 118), (c + 6, 146), (c + 1, 176)], 7, lo); s.line([(c - 3, 118), (c - 3, 150), (c - 1, 174)], 4.5, skin); s.poly([(c - 10, 114), (c + 9, 114), (c + 10, 130), (c + 16, 142), (c + 6, 132), (c - 10, 130)], 0xe9e0d0)
    s.ell(c - 3, 63, 6.5, 8, 0x3f281a); s.ell(c - 3, 65, 4.6, 6, 0xc79a72); s.ell(c - 3, 70, 3.6, 3, 0x3f281a)
    def robe(x, y, r, tall, a, b, head, lean=0.0, hood=None):
        """One who stands or kneels: a long robe a, a cloak b."""
        s.poly([(x - r, y), (x - r * 0.85, y - tall * 0.45), (x - r * 0.5 + lean, y - tall * 0.8), (x + r * 0.45 + lean, y - tall * 0.8), (x + r * 0.8, y - tall * 0.4), (x + r, y)], a); s.poly([(x - r, y), (x - r * 0.9, y - tall * 0.5), (x - r * 0.45 + lean, y - tall * 0.79), (x + r * 0.1 + lean, y - tall * 0.7), (x - r * 0.05, y - tall * 0.3), (x - r * 0.3, y)], b)
        for i in range(5): u = x - r * 0.8 + r * 0.4 * i; s.line([(u, y), (x + (u - x) * 0.5 + lean, y - tall * 0.66)], 1.8, dark(a if i > 2 else b, 1.4 if i % 2 else 0.55))
        X, Y = x + lean * 1.2, y - tall * 0.88; s.ell(X, Y, r * 0.36, tall * 0.095, hood or 0x4a3020); s.ell(X + r * 0.07, Y + 1, r * 0.23, tall * 0.07, head)
    robe(40, h - 16, 27, 118, 0x9c2f24, 0x3f5c34, 0xd3a37c, 3); robe(70, h - 12, 21, 112, 0x26355f, 0x1d2747, 0xd6ab86, 5, 0x26355f); robe(w - 32, h - 14, 25, 124, 0x9a5a2a, 0x77401f, 0xcf9f78, -4, 0x7b2a20); robe(c + 14, h - 40, 17, 92, 0x7c2b34, 0x3e5a3a, 0xd9ae88, -5, 0x6b3a20)
    s.ell(c - 8, h - 26, 26, 14, 0x8a6a7a); s.ell(c - 18, h - 38, 14, 16, 0xa06a34); s.ell(c - 26, h - 48, 7, 7, 0xb8803c); s.ell(c + 10, h - 22, 16, 9, 0x6b5468)
def relief(s):
    """The white field over it, cut to a pointed arch where it is set: two who sit under a cross."""
    w, h = s.at(R['relief']); s.rect(0, 0, w, h, 0xe3e0d8, 110); s.line([(w / 2, 10), (w / 2, h * 0.7)], 3, 0xe9e6de, 150)
    for g in (-1, 1):
        x = w / 2 + g * 32; s.poly([(x - 26, h - 10), (x - 22, h - 48), (x - 12, h - 80), (x + 10, h - 82), (x + 20, h - 50), (x + 30, h - 10)], 0xeeebe4, 190); s.ell(x - g * 2, h - 92, 9, 11, 0xf1eee8, 215); s.line([(x - g * 8, h - 72), (x - g * 24, h - 64), (x - g * 26, h - 84)], 6, 0xefece5, 215)
        for i in range(6): s.line([(x - 20 + 8 * i, h - 12), (x - 12 + 4 * i, h - 46), (x - 8 + 3 * i, h - 72)], 2, None, 120 if i % 2 else 235)
        s.ell(w / 2 + g * 82, h - 26, 13, 11, 0xe9e5dc, 170)
def risen(s):
    """The Lady chapel's picture: the risen one in white in the light, dark figures under him."""
    w, h = s.at(R['risen']); s.grade(0, 0, w, h, 0x6b5a44, 0x33261c); c = w * 0.5
    for i in range(12): t = i / 11; s.ell(c + 3, h * 0.36, 58 - 40 * t, 74 - 48 * t, mix(0x7d6648, 0xf0d9a4, t))
    s.poly([(c - 9, h * 0.62), (c - 14, h * 0.45), (c - 9, h * 0.3), (c + 9, h * 0.3), (c + 15, h * 0.42), (c + 7, h * 0.62)], 0xeee6d6); s.line([(c + 8, h * 0.32), (c + 20, h * 0.2)], 5, 0xe8dcc8); s.line([(c - 8, h * 0.33), (c - 20, h * 0.42)], 5, 0xe8dcc8); s.ell(c, h * 0.255, 6, 8, 0x6b4a30); s.ell(c, h * 0.26, 4.4, 6, 0xd9ad86)
    [s.line([(c - 8 + 4 * i, h * 0.6), (c - 6 + 3 * i, h * 0.34)], 1.4, 0xb7a98f if i % 2 else 0xffffff) for i in range(5)]
    for x, y, r, k in ((26, 0.8, 24, 0x7a3426), (60, 0.88, 26, 0x4a4a34), (100, 0.76, 24, 0x8d3a2a), (112, 0.92, 20, 0x3a3f52)): s.ell(x, h * y, r, r * 0.8, dark(k, 0.7)); s.ell(x - 3, h * y - 4, r * 0.75, r * 0.6, k); s.ell(x + 4, h * y - r * 0.9, 6, 7, 0xb98a62)
def leads(s, w, h, top, cw, ch, seed, edge=0):
    """Leaded panes: small squares on edge of old glass, no two alike, daylight behind, trees in their lower part."""
    q = np.random.default_rng(seed); s.grade(0, 0, w, h, 0xdfe9f3, 0xb9c9bd)
    for _ in range(60): x, y = q.random() * w, h * (0.55 + 0.45 * q.random()); s.ell(x, y, 6 + 10 * q.random(), 8 + 14 * q.random(), mix(0xa9bfa4, 0xcddad6, q.random()))
    for j in range(int(h / ch) + 2):
        for i in range(int(w / cw) + 2):
            x, y = i * cw + (cw / 2 if j % 2 else 0), j * ch / 2 * 1.0 * 2 / 2; k = q.random()
            if k < 0.42: s.poly([(x, y - ch / 2), (x + cw / 2, y), (x, y + ch / 2), (x - cw / 2, y)], mix(0xf4f7f6, 0xa9bccb, q.random()) if k > 0.03 else 0xe6cf8f)
    for i in range(-int(h / ch * 1.0) - 2, int(w / cw) + 2): s.line([(i * cw, 0), (i * cw + h * cw / ch, h)], 1.0, 0x5d6670); s.line([(i * cw + h * cw / ch, 0), (i * cw, h)], 1.0, 0x5d6670)
def window(s, n, lights, head, cw, seed, stripe=False):
    w, h = s.at(R[n]); leads(s, w, h, head, cw, cw * 1.35, seed); d = 0x34383e
    if stripe: [s.rect(x0, head, x1, h, None) or [s.rect(x0, y, x1, y + 9, (0xd9b45a, 0x9c4a42, 0x5a7ab0, 0x6a9a6a)[int((y / 12) % 4)]) for y in range(int(head) + 4, h - 8, 26)] for x0, x1 in ((4, 10), (w - 10, w - 4))]
    a = w / lights
    for i in range(1, lights): s.line([(a * i, head), (a * i, h)], 5, d)
    for y in np.arange(head + 18, h, (h - head) / max(2, round((h - head) / 52))): s.line([(0, y), (w, y)], 2.6, d)
    for i in range(lights): x = a * (i + 0.5); s.line([(x - a / 2, head + 10), (x - a * 0.36, head - a * 0.42), (x, head - a * 0.9), (x + a * 0.36, head - a * 0.42), (x + a / 2, head + 10)], 5, d)          # (each light ends in a point, a wheel of loops over them)
    if lights > 1:
        for x, y, r in ((w / 2, head * 0.42, w * 0.2), (w * 0.24, head * 0.72, w * 0.13), (w * 0.76, head * 0.72, w * 0.13)):
            s.ring(x, y, r + 3, 5, d); [s.ring(x + r * 0.52 * math.cos(t), y + r * 0.52 * math.sin(t), r * 0.5, 3.6, d) for t in np.arange(4) * math.pi / 2 + math.pi / 4]
    s.line([(1, 0), (1, h)], 5, d); s.line([(w - 1, 0), (w - 1, h)], 5, d); s.line([(0, h - 1), (w, h - 1)], 5, d)
def gable(s):
    """The altar's gable: a wheel of tracery between two slopes, bars at its sides; the wall shows through."""
    w, h = s.at(R['gable']); s.rect(0, 0, w, h, 0xcfc9bb, 60); c = w / 2; r = 46; y = h * 0.56; g_ = 0xb1ada3
    for i in range(1, 9):
        for g in (-1, 1): x = c + g * (r + 6 + i * 9); s.line([(x, h), (x, h - max(0, (1 - abs(x - c) / c)) * h)], 3.4, g_, 200)
    s.ring(c, y, r + 7, 8, g_, 225); s.ring(c, y, r * 0.42, 5, g_, 215); s.ell(c, y, 6, 6, g_, 235)
    for i in range(8): t = i * math.pi / 4; s.line([(c + r * 0.42 * math.cos(t), y + r * 0.42 * math.sin(t)), (c + r * math.cos(t), y + r * math.sin(t))], 3.6, g_, 205); s.ring(c + r * 0.74 * math.cos(t + 0.39), y + r * 0.74 * math.sin(t + 0.39), r * 0.27, 3.4, g_, 215)
    for g in (-1, 1): s.line([(c, 4), (c + g * (c - 4), h - 2)], 13, g_, 215); s.line([(c, 4), (c + g * (c - 4), h - 2)], 4, 0xc3bfb4, 250); [s.ell(c + g * (c - 4) * t - g * 0, 4 + (h - 6) * t - 9, 5.5, 5.5, g_, 235) for t in np.linspace(0.08, 0.94, 11)]
    s.ring(c, y - r - 26, 13, 4, g_, 215); s.line([(c - 60, h - 3), (c + 60, h - 3)], 9, g_, 225)
def stonework(s):
    w, h = s.at(R['quat']); s.rect(0, 0, w, h, 0x8d8a83, 60); s.rect(0, 0, w, 9, GREY, 210); s.rect(0, h - 9, w, h, GREY, 210)                       # (the gallery's front: fish bladders and rings between two rails)
    for i in range(2):
        x = w * (0.25 + 0.5 * i); s.ring(x, h / 2, 29, 5, GREY, 215); [s.ring(x + 13 * math.cos(t), h / 2 + 13 * math.sin(t), 13, 4, GREY, 205) for t in (0.8, 0.8 + 2.094, 0.8 + 4.189)]
        for g in (-1, 1): s.curl(x + 32, h / 2 + g * 22, 11, math.pi / 2, g, 4, GREY, 205, 0.7, False)
    s.rect(w - 4, 0, w, h, GREY, 220); s.rect(0, 0, 4, h, GREY, 220)
    for n, wild in (('lion', True), ('eagle', False)):                                                                                                  # (the pulpit's sides: a beast's head with wings in a pointed field)
        w, h = s.at(R[n]); g_ = 0xb6b2a8; s.rect(0, 0, w, h, g_, 170); s.poly([(14, h - 14), (14, 44), (26, 24), (w / 2, 10), (w - 26, 24), (w - 14, 44), (w - 14, h - 14)], dark(g_, 0.82), 70); c = w / 2
        for g in (-1, 1): [s.poly([(c + g * 6, 62 + 5 * i), (c + g * (30 - 3 * i), 34 + 11 * i), (c + g * (32 - 4 * i), 46 + 12 * i), (c + g * 8, 72 + 5 * i)], g_, 165 + 12 * i) for i in range(4)]; s.curl(c + g * 16, h - 34, 13, 0.0, g, 4.5, g_, 200)
        s.ell(c, 66, 17 if wild else 11, 19 if wild else 15, g_, 205); [s.ell(c + 15 * math.cos(t), 66 + 17 * math.sin(t), 6, 6, g_, 180) for t in np.arange(10) * 0.628] if wild else s.poly([(c - 4, 66), (c + 4, 66), (c, 84)], g_, 245)
        s.ell(c, 70, 10, 12, g_, 240) if wild else None; [s.ell(c + g * 6, 62, 2.6, 2.2, dark(g_, 0.45), 90) for g in (-1, 1)]; s.ell(c, 76, 4, 3, dark(g_, 0.5), 110) if wild else None
    w, h = s.at(R['cusp']); s.rect(0, 0, w, h, dark(GREY, 0.96), 80); s.ring(w / 2, h / 2, 44, 7, GREY, 200); [s.ring(w / 2 + 21 * math.cos(t), h / 2 + 21 * math.sin(t), 20, 5, GREY, 215) for t in np.arange(4) * math.pi / 2]; [s.ell(w / 2 + a * 41, h / 2 + b * 41, 8, 8, GREY, 190) for a in (-1, 1) for b in (-1, 1)]
    for n, bird in (('epi', True), ('epi2', False)):                                                                                                      # (white marble with a coat of arms)
        w, h = s.at(R[n]); s.rect(0, 0, w, h, 0xcfccc6, 190); s.rect(9, 9, w - 9, h - 9, 0xe2dfd9, 110); c = w / 2; s.poly([(c - 22, 52), (c + 22, 52), (c + 21, 82), (c, 100), (c - 21, 82)], 0xeae8e2, 200); s.poly([(c - 16, 57), (c + 16, 57), (c + 15, 80), (c, 92), (c - 15, 80)], 0xdedbd4, 150); s.line([(c - 15, 72), (c + 15, 72)], 5, None, 210)
        s.ell(c, 42, 9, 10, 0xeae8e2, 225); [s.ell(c + a, 28 - (3 - abs(a) / 4) * 1.5, 3, 4, 0xe9e6e0, 220) for a in (-9, 0, 9)]
        for g in (-1, 1):
            s.curl(c + g * 30, 36, 12, 0.4, g, 3.6, 0xe9e6e0, 200); s.curl(c + g * 36, 100, 11, 2.0, -g, 3.6, 0xe9e6e0, 200)
            if bird: s.poly([(c + g * 26, 60), (c + g * 40, 50), (c + g * 44, 62), (c + g * 38, 84), (c + g * 44, 98), (c + g * 34, 98), (c + g * 28, 82)], 0xeae8e2, 210)
        for i in range(5 if bird else 4): l = (74, 60, 84, 66, 50)[i]; y = h - 48 + i * 8; [s.rect(x, y, x + q, y + 3.4, 0x77736c, 90) for x, q in zip(np.arange(c - l / 2, c + l / 2, 7), (5, 4, 6, 5, 3, 6, 5, 4, 5, 6, 4, 5, 5))]
def woodwork(s):
    w, h = s.at(R['crest']); s.rect(0, 0, w, h, 0x33251c, 60); k = 0x583f2f                                                                              # (the organ's carving: small gables with a flower on each, gilded points)
    for i in range(4): x = w * (i + 0.5) / 4; s.poly([(x - 17, h), (x - 15, 44), (x, 10), (x + 15, 44), (x + 17, h)], k, 150); s.poly([(x - 9, h), (x - 9, 54), (x, 34), (x + 9, 54), (x + 9, h)], 0x2a1e17, 60); s.ring(x, 62, 7, 2.6, k, 200); s.ell(x, 9, 3.6, 5, GOLD, 220); [s.ell(x + g * a, b, 2.6, 2.6, dark(k, 1.25), 220) for g in (-1, 1) for a, b in ((5, 20), (9, 31), (13, 42))]
    s.rect(0, h - 8, w, h, k, 200); s.rect(0, h - 11, w, h - 9, GOLD, 210)
    w, h = s.at(R['mgab']); k = RED_; s.rect(0, 0, w, h, dark(k, 0.8), 70); c = w / 2                                                                      # (the Lady altar's gable: a flower of three leaves, crockets up both slopes)
    for t in (-math.pi / 2, math.pi / 6, math.pi * 5 / 6): x, y = c + 27 * math.cos(t), h * 0.6 + 27 * math.sin(t); s.ring(x, y, 24, 6, dark(k, 1.1), 215); [s.curl(x + 9 * math.cos(t + a), y + 9 * math.sin(t + a), 10, t + a, 1, 3, dark(k, 1.15), 190, 0.8, False) for a in (-1.2, 1.2)]
    s.ell(c, h * 0.6, 9, 9, dark(k, 1.2), 235); s.filled(16, h - 40, c - 34, h - 8, 9, 2.6, dark(k, 1.1), 170); s.filled(c + 34, h - 40, w - 16, h - 8, 9, 2.6, dark(k, 1.1), 170)
    for g in (-1, 1): s.line([(c, 3), (c + g * (c - 3), h - 2)], 13, dark(k, 1.05), 200); s.line([(c, 3), (c + g * (c - 3), h - 2)], 4, dark(k, 1.25), 245)
    w, h = s.at(R['vine']); s.rect(0, 0, w, h, dark(k, 0.85), 80); s.rect(0, 0, w, 3, dark(k, 1.2), 200); s.rect(0, h - 3, w, h, dark(k, 1.2), 200); [s.curl(w * (i + 0.5) / 9, h / 2, 10, math.pi * (i % 2), 1 if i % 2 else -1, 3.2, dark(k, 1.2), 205) for i in range(9)]
    w, h = s.at(R['pew']); k = 0x6e4831; s.grade(0, 0, w, h, dark(k, 1.08), dark(k, 0.88)); s.rect(0, 0, w, h, None, 160); s.rect(12, 12, w - 12, h - 12, dark(k, 0.74), 80); s.ring(w / 2, h / 2, 30, 6, dark(k, 1.08), 190); [s.ring(w / 2 + 14 * math.cos(t), h / 2 + 14 * math.sin(t), 13, 4, dark(k, 1.1), 200) for t in np.arange(4) * math.pi / 2]
    [s.line([(12, y), (w - 12, y)], 1, dark(k, 0.7)) for y in ()]; [s.ell(a, b, 5, 5, dark(k, 1.1), 200) for a in (20, w - 20) for b in (20, h - 20)]
    w, h = s.at(R['rail']); k = 0x4a3026; s.rect(0, 0, w, h, 0x1d1512, 40); s.rect(0, 0, w, 9, k, 200); s.rect(0, h - 9, w, h, k, 200)                       # (the rail round the altar: a pierced front)
    for i in range(3): x = w * (i + 0.5) / 3; s.ring(x, h / 2, 17, 5, k, 210); [s.line([(x - 17, h / 2 + g * 24), (x, h / 2), (x + 17, h / 2 + g * 24)], 4, k, 190) for g in (-1, 1)]; s.ell(x, h / 2, 5, 5, dark(k, 1.3), 235); s.rect(x + w / 6 - 3, 0, x + w / 6 + 3, h, k, 215)
    w, h = s.at(R['door']); k = 0x6c3d27; s.grade(0, 0, w, h, dark(k, 1.05), dark(k, 0.85)); s.rect(0, 0, w, h, None, 150)
    for a in (0, 1):
        for y0, y1 in ((12, 62), (74, 128), (140, h - 14)): x = 8 + a * (w / 2 - 2); s.rect(x, y0, x + w / 2 - 14, y1, dark(k, 0.72), 90); s.rect(x + 5, y0 + 5, x + w / 2 - 19, y1 - 5, dark(k, 1.05), 185)
    s.line([(w / 2, 0), (w / 2, h)], 2.6, dark(k, 0.4), 40); [s.ell(w / 2 + g * 7, 118, 2.6, 5, 0xb08a4a, 235) for g in (-1, 1)]
    w, h = s.at(R['pipes']); s.rect(0, 0, w, h, 0x1c1512, 30); n = 25; a = w / n                                                                            # (a flat of pipes: round tin, a mouth low on each, longest in the middle)
    for i in range(n):
        x = a * (i + 0.5); [s.rect(x - a * 0.46 + a * 0.92 * j / 7, 0, x - a * 0.46 + a * 0.92 * (j + 1) / 7, h, k_) for j, k_ in enumerate((0x5b5f63, 0x8f9498, 0xcfd3d6, 0xf0f2f3, 0xc3c7ca, 0x8d9195, 0x4e5256))]; y = h - 26 - 9 * abs(math.sin(i * 0.9)); s.poly([(x - 2.8, y), (x, y - 9), (x + 2.8, y)], 0x3a3d40, 60); s.rect(x - 2.8, y, x + 2.8, y + 3, 0x24262a, 40)
    w, h = s.at(R['shade']); s.grade(0, 0, w, h, 0x9b1420, 0x6b0c16); s.rect(0, h - 14, w, h, GOLD); [s.line([(x, h - 14), (x, h)], 1.4, 0x8a6424) for x in range(2, w, 5)]; [s.line([(x, 0), (x + 5 * math.sin(x), h - 16)], 5, dark(0x86111b, 0.7 if (x // 14) % 2 else 1.25)) for x in range(6, w, 14)]; s.rect(w / 2 - 2, 26, w / 2 + 2, 62, GOLD); s.rect(w / 2 - 11, 36, w / 2 + 11, 40, GOLD)      # (the red cloth with its gold fringe)


if __name__ == '__main__':
    to = os.environ.get('ART') or os.path.join(ROOT, 'public', 'data', 'tln', 'bake', 'halls', 'olevisteart.webp'); s = Sheet(col=0xb9b4aa)
    cross(s); relief(s); risen(s); window(s, 'win', 3, 118, 9.4, 3); window(s, 'win2', 1, 40, 9.4, 4); window(s, 'winm', 2, 92, 9.4, 5, True); gable(s); stonework(s); woodwork(s); s.done(to, noise=2.0)
    oiled(to, [(R['cross'], (0.5, 0.42)), (R['risen'], (0.5, 0.4))])
