"""The painted things inside Riga's landmarks (Martin, 27 Dec 2026: "would you be able to do a realism update to all the insides you are building or already
built"): two pictures of cells that the recipes' faces lie in, painted here stroke by stroke after what photographs of those rooms show (no photograph is in them).
`rigaart` (1024 px): the Nativity Cathedral's saints, bands and lettering, the Blackheads' pictures, damask and parquet, the Opera's ceiling; `rigaware` (1024 by 512):
what lies on the market's stalls, the library's books, the station's boards, coats of arms, coloured windows, Riga Cathedral's carved wood and white blocks.

    /tmp/bv/bin/python tools/riga/blender/art.py        # -> public/data/tiles/rigaart.jpg, rigaware.jpg (sizes in src/world/tilelist.js), art.json beside this file

In a recipe: art('saint2', k, l, s, y, w, h) hangs one on a wall, artface(k, name, pts, N) lays one over any four corners, band(...) repeats one along a line (inside.py)."""
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'tiles'); Z = 4
SERIF, SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
rnd = random.Random(27); npr = np.random.default_rng(27)
def rgb(h): return (h >> 16 & 255, h >> 8 & 255, h & 255)
def mix(a, b, t): return tuple(round(p + (q - p) * t) for p, q in zip(rgb(a) if isinstance(a, int) else a, rgb(b) if isinstance(b, int) else b))
def dk(c, q): c = rgb(c) if isinstance(c, int) else c; return tuple(max(0, min(255, round(p * q))) for p in c)


class Pic:
    """A cell, painted Z times as large; places in its own pixels."""

    def __init__(self, w, h, bg=0xffffff):
        self.w, self.h = w, h; self.im = Image.new('RGB', (w * Z, h * Z), rgb(bg) if isinstance(bg, int) else bg); self.d = ImageDraw.Draw(self.im)
    def c(self, c): return rgb(c) if isinstance(c, int) else c
    def poly(self, P, c): self.d.polygon([(x * Z, y * Z) for x, y in P], self.c(c))
    def oval(self, x, y, a, b, c, line=None, w=1): self.d.ellipse([(x - a) * Z, (y - b) * Z, (x + a) * Z, (y + b) * Z], None if c is None else self.c(c), self.c(line) if line is not None else None, max(1, round(w * Z)))
    def rect(self, x0, y0, x1, y1, c): self.d.rectangle([x0 * Z, y0 * Z, max(x0 * Z, x1 * Z - 1), max(y0 * Z, y1 * Z - 1)], self.c(c))
    def line(self, P, c, w=1): self.d.line([(x * Z, y * Z) for x, y in P], self.c(c), max(1, round(w * Z)), 'curve')
    def text(self, x, y, t, c, size, font=SERIF, anchor='mm', stretch=1.0):
        f = ImageFont.truetype(font, round(size * Z)); w = round(f.getlength(t)) + 8; g = Image.new('L', (w, round(size * Z * 1.7)), 0); ImageDraw.Draw(g).text((w / 2, size * Z * 0.85), t, 255, f, 'mm'); g = g.resize((max(1, round(w * stretch)), g.height)); X = x * Z - (g.width / 2 if anchor == 'mm' else 0); self.im.paste(self.c(c), (round(X), round(y * Z - g.height / 2)), g)
        return g.width / Z
    def soft(self, r): self.im = self.im.filter(ImageFilter.GaussianBlur(r * Z)); self.d = ImageDraw.Draw(self.im)
    def grad(self, stops, x0=0, y0=0, x1=None, y1=None):
        """A stretch of it shaded from top to bottom: [(0..1, colour) ...]."""
        x1, y1 = self.w if x1 is None else x1, self.h if y1 is None else y1; n = round((y1 - y0) * Z); t = np.linspace(0, 1, n); q = np.stack([np.interp(t, [s[0] for s in stops], [self.c(s[1])[i] for s in stops]) for i in range(3)], 1)
        self.im.paste(Image.fromarray(np.repeat(q[:, None, :], round((x1 - x0) * Z), 1).astype(np.uint8)), (round(x0 * Z), round(y0 * Z))); self.d = ImageDraw.Draw(self.im)
    def mottle(self, amount=0.06, size=10, wrap=False):
        """The unevenness of a hand's paint."""
        a = np.asarray(self.im).astype(np.float32); m = np.ones(a.shape[:2], np.float32)
        for s, k in ((size, 0.6), (size / 3, 0.4)):
            n = npr.random((max(2, round(self.h / s)), max(2, round(self.w / s)))).astype(np.float32)
            if wrap: n = np.pad(n, 1, mode='wrap'); g = np.asarray(Image.fromarray(n).resize((round(a.shape[1] * n.shape[1] / (n.shape[1] - 2)), round(a.shape[0] * n.shape[0] / (n.shape[0] - 2))), Image.BICUBIC)); y, x = (g.shape[0] - a.shape[0]) // 2, (g.shape[1] - a.shape[1]) // 2; g = g[y:y + a.shape[0], x:x + a.shape[1]]
            else: g = np.asarray(Image.fromarray(n).resize((a.shape[1], a.shape[0]), Image.BICUBIC))
            m += (g - 0.5) * 2 * amount * k
        self.im = Image.fromarray(np.clip(a * m[..., None], 0, 255).astype(np.uint8)); self.d = ImageDraw.Draw(self.im); return self
    def tiled(self, f):
        """What f(dx, dy) draws, drawn over the edges too, so that the cell goes on into itself."""
        for dx in (-self.w, 0, self.w):
            for dy in (-self.h, 0, self.h): f(dx, dy)
    def done(self): return self.im.resize((self.w, self.h), Image.LANCZOS)


ART, WARE = {}, {}
def cell(sheet, name, wrap=''):
    """wrap: 'x', 'y', 'xy': the ways it repeats."""
    def go(f): p = f(); sheet[name] = (p.done() if isinstance(p, Pic) else p, wrap); return f
    return go


# ---------------------------------------------------------------- the Nativity Cathedral
TURQ, TURQD, REDB, CREAM, GOLD, GOLDD, INK = 0x9cc7cb, 0x5f97a3, 0xa9604f, 0xe6dcc0, 0xd9b45a, 0x9c7430, 0x3a3436
ROBES = ((0x8a3b45, 0x3f6f86), (0x3f5f8c, 0xb98a4a), (0x5d7a56, 0xa8483f), (0x7c4a63, 0xcdbf9b), (0x3d4a66, 0x9c3f3c), (0xe0d6c2, 0x7d9fb0))


def head(p, x, y, r, hair=0x5a4334, beard=1.0, halo=GOLD, ring=0xb0463c, veil=None):
    if halo is not None: p.oval(x, y, r * 2.05, r * 2.05, halo, ring, r * 0.13); p.oval(x, y, r * 1.8, r * 1.8, None, 0xf1dc9a, r * 0.07)
    p.oval(x, y - r * 0.08, r * 1.0, r * 1.16, veil if veil is not None else hair)
    if beard: p.oval(x, y + r * 0.62, r * 0.66, r * (0.55 + 0.3 * beard), hair)
    p.oval(x, y + r * 0.1, r * 0.62, r * 0.86, 0xd9a987); p.oval(x + r * 0.18, y + r * 0.05, r * 0.36, r * 0.66, 0xe8bf9c)
    if beard: p.poly([(x - r * 0.6, y + r * 0.35), (x + r * 0.6, y + r * 0.35), (x + r * 0.3, y + r * 1.15), (x - r * 0.3, y + r * 1.15)], hair); p.oval(x, y + r * 0.36, r * 0.3, r * 0.16, 0xd9a987)
    for s in (-1, 1): p.oval(x + s * r * 0.25, y - r * 0.02, r * 0.1, r * 0.09, 0x3b2a26); p.line([(x + s * r * 0.1, y - r * 0.2), (x + s * r * 0.42, y - r * 0.2)], 0x6b4a3c, r * 0.09)
    p.line([(x, y), (x - r * 0.05, y + r * 0.28)], 0xb98063, r * 0.08)


def cloak(p, x, y0, y1, w0, w1, col, folds=5, seed=0):
    """A standing robe from the shoulders at y0 (half as wide as w0) to the hem at y1."""
    q = random.Random(seed); p.poly([(x - w0 * 0.55, y0), (x + w0 * 0.55, y0), (x + w0, y0 + w0 * 0.9), (x + w1 * 0.94, y0 + (y1 - y0) * 0.6), (x + w1, y1), (x - w1, y1), (x - w1 * 0.94, y0 + (y1 - y0) * 0.6), (x - w0, y0 + w0 * 0.9)], col)
    for i in range(folds):
        t = -0.8 + 1.6 * (i + 0.5) / folds + q.uniform(-0.08, 0.08); a = x + t * w0 * 0.75; b = x + t * w1 * 0.95; ym = y0 + (y1 - y0) * q.uniform(0.15, 0.45); p.line([(a, ym), ((a + b) / 2 + q.uniform(-1, 1), (ym + y1) / 2), (b, y1)], dk(col, 0.68), 1.1); p.line([(a + 1.6, ym + 3), ((a + b) / 2 + 2, (ym + y1) / 2), (b + 1.9, y1)], dk(col, 1.28), 0.9)


def saint(w, h, i, ground=0x8fb6cf, frame=True, gold=False):
    p = Pic(w, h, ground); a, b = ROBES[i % 6]; x = w / 2; r = w * 0.115; hy = h * 0.2
    if gold: p.grad([(0, 0xe9c874), (0.6, 0xd2a650), (1, 0xb0843a)])
    else: p.grad([(0, 0xb4cfe0), (0.72, 0xa9c3cf), (0.74, 0x9fae8a), (1, 0x7f9272)])
    if not gold:
        for s in (-1, 1):                                                 # (his name beside him, a church far off)
            for n in range(3): y = hy - r + n * r * 0.75; p.line([(x + s * w * 0.27, y), (x + s * w * 0.43, y)], 0x8c3a36, 1.2); [p.line([(x + s * w * (0.27 + 0.04 * j), y - 2), (x + s * w * (0.27 + 0.04 * j), y + 2)], 0x8c3a36, 0.9) for j in range(5)]
        p.rect(x + w * 0.3, h * 0.66, x + w * 0.4, h * 0.73, 0xf2ecdf); p.oval(x + w * 0.35, h * 0.65, 2.6, 3.2, 0x7fa08c)
    cloak(p, x, hy + r * 1.1, h * 0.93, w * 0.2, w * 0.25, a, 6, i); p.poly([(x - w * 0.09, hy + r * 1.2), (x + w * 0.09, hy + r * 1.2), (x + w * 0.12, h * 0.9), (x - w * 0.12, h * 0.9)], b)
    for n in range(3): p.line([(x - w * 0.05 + n * w * 0.05, hy + r * 2.2), (x - w * 0.08 + n * w * 0.08, h * 0.89)], dk(b, 0.72), 1.0)
    p.poly([(x - w * 0.2, hy + r * 1.7), (x - w * 0.02, hy + r * 1.1), (x + w * 0.21, h * 0.52), (x + w * 0.1, h * 0.6)], dk(a, 1.18)); p.line([(x - w * 0.02, hy + r * 1.1), (x + w * 0.21, h * 0.52)], dk(a, 0.6), 1.2)
    if i % 3 == 0:                                                        # (a bishop's white stole with crosses)
        p.poly([(x - w * 0.12, hy + r * 1.15), (x + w * 0.12, hy + r * 1.15), (x + w * 0.045, hy + r * 2.6), (x + w * 0.045, h * 0.78), (x - w * 0.045, h * 0.78), (x - w * 0.045, hy + r * 2.6)], 0xf3eee2)
        for y in (hy + r * 2.4, h * 0.5, h * 0.66): p.rect(x - 1.2, y - 4, x + 1.2, y + 4, 0x4a4a5c); p.rect(x - 4, y - 1.2, x + 4, y + 1.2, 0x4a4a5c)
    p.rect(x + w * 0.08, h * 0.4, x + w * 0.21, h * 0.5, 0xa33f3a); p.rect(x + w * 0.1, h * 0.41, x + w * 0.19, h * 0.49, GOLD); p.oval(x + w * 0.09, h * 0.475, w * 0.035, w * 0.03, 0xe0b18d); p.oval(x - w * 0.12, h * 0.42, w * 0.035, w * 0.045, 0xe0b18d)
    if i % 3 == 1: p.rect(x - w * 0.13, h * 0.27, x - w * 0.115, h * 0.41, 0xf3e6bf); p.rect(x - w * 0.17, h * 0.3, x - w * 0.075, h * 0.308, 0xf3e6bf)
    for s in (-1, 1): p.oval(x + s * w * 0.07, h * 0.94, w * 0.055, h * 0.012, 0x6b4334)
    head(p, x, hy, r, (0x6a5040, 0xb9b2a6, 0x43332c)[i % 3], (0.8, 1.2, 0.0)[i % 3], 0xe6c469)
    if frame:                                                             # (the lobed top and the red line round him)
        P = [(0, h * 0.13), (w * 0.12, h * 0.1), (w * 0.2, h * 0.04), (w * 0.5, 0.01 * h), (w * 0.8, h * 0.04), (w * 0.88, h * 0.1), (w, h * 0.13)]; p.poly([(0, 0), *P, (w, 0)], TURQ); p.line(P, REDB, 2.2); p.rect(0, h * 0.12, 2.4, h, REDB); p.rect(w - 2.4, h * 0.12, w, h, REDB); p.rect(0, h - 2.4, w, h, REDB)
    return p.mottle(0.07, 14)


for i in range(6): cell(ART, f'saint{i}')(lambda i=i: saint(84, 224, i))
def icon(i):
    """A field of the icon screen: one or two figures on gold leaf."""
    w, h = 60, 88
    if i < 4: return saint(w, h, (i * 2 + 1) % 6, gold=True, frame=False)
    p = Pic(w, h); p.grad([(0, 0xe9c874), (1, 0xb58a3e)])
    for s in (-1, 1): a, b = ROBES[(i + s + 1) % 6]; x = w * (0.5 + 0.21 * s); cloak(p, x, h * 0.33, h * 0.97, w * 0.15, w * 0.2, a, 4, i + s); p.poly([(x - w * 0.05, h * 0.36), (x + w * 0.07, h * 0.36), (x + w * 0.08, h * 0.9), (x - w * 0.08, h * 0.9)], b); head(p, x, h * 0.23, w * 0.075, (0x5a4334, 0xb0a898)[(i + s) % 2], 0.8, 0xf0d78c)
    return p.mottle(0.07, 12)
for i in range(6): cell(ART, f'icon{i}')(lambda i=i: icon(i))
def feast(i):
    p = Pic(92, 60); p.grad([(0, 0xe6c36e), (1, 0xb98d42)]); q = random.Random(i + 3)
    p.poly([(0, 60), (0, 38), (18, 30), (34, 42), (60, 33), (92, 44), (92, 60)], (0x8a7a55, 0x7d6a58, 0x6d7a5a)[i % 3])
    if i == 1: p.oval(46, 34, 15, 20, 0x6f93b4); p.oval(46, 34, 10, 15, 0xc9dbe6)
    if i == 2: p.rect(20, 26, 72, 40, 0xc7b48f); p.rect(20, 24, 72, 27, 0x8c4a3f)
    for n in range(7): x = 9 + n * 12.3 + q.uniform(-2, 2); y = 24 + abs(n - 3) * 2.4 - (8 if i == 1 and n == 3 else 0); a = ROBES[(n * 2 + i) % 6][n % 2]; cloak(p, x, y + 5, min(58, y + 32), 4.2, 5.4, a, 2, n); head(p, x, y, 3.0, 0x5a4334, 0.6, 0xf2dc98)
    return p.mottle(0.08, 10)
for i in range(3): cell(ART, f'feast{i}')(lambda i=i: feast(i))


def bust(i):
    """An evangelist in the round, on gold."""
    p = Pic(96, 96, TURQ); p.oval(48, 48, 47.5, 47.5, REDB); p.oval(48, 48, 45.5, 45.5, 0xd8c08a); p.oval(48, 48, 41, 41, 0xcfa24c); a, b = ROBES[(i * 2 + 1) % 6]
    for n in range(28): t = 2 * math.pi * n / 28; p.oval(48 + 43.3 * math.cos(t), 48 + 43.3 * math.sin(t), 1.5, 1.5, 0x4c7b86 if n % 2 else REDB)
    p.poly([(14, 72), (24, 54), (40, 47), (56, 47), (72, 54), (82, 72), (72, 82), (48, 89), (24, 82)], a); p.poly([(38, 47), (58, 47), (54, 86), (40, 87)], b); [p.line([(24 + n * 9, 58 + abs(n - 2.5) * 3), (28 + n * 7.5, 84)], dk(a, 0.7), 1.2) for n in range(6)]
    p.rect(56, 60, 76, 80, 0xece3cf); [p.line([(58, 63 + n * 3.6), (74, 63 + n * 3.6)], 0x8a7f74, 0.8) for n in range(5)]; p.oval(56, 72, 4, 3.4, 0xdfae88); head(p, 48, 32, 10.5, (0x6a5040, 0xbdb5a8, 0x4a3a30, 0x8a6a4a)[i], 1.0, 0xe9c874); return p.mottle(0.06, 12)
for i in range(4): cell(ART, f'bust{i}')(lambda i=i: bust(i))
@cell(ART, 'seraph')
def seraph():
    p = Pic(84, 96, 0x9cc4d2); c, d = 0x4f86a0, 0x86b4c4
    for s in (-1, 1):
        for P in ([(42, 46), (42 + s * 12, 10), (42 + s * 9, 2), (42 + s * 2, 14)], [(42, 48), (42 + s * 34, 34), (42 + s * 40, 26), (42 + s * 36, 54), (42 + s * 16, 60)], [(42, 56), (42 + s * 14, 88), (42 + s * 6, 95), (42 - s * 2, 82)]):
            p.poly(P, c); q = P[0]
            for t in range(1, len(P)): p.line([q, P[t]], d, 1.4)
    head(p, 42, 46, 9.5, 0x7a5a44, 0, 0xe9c874); return p.mottle(0.06, 12)
@cell(ART, 'mary')
def mary():
    p = Pic(224, 168); p.grad([(0, 0x5f9fb4), (0.55, 0x86bfc6), (1, 0xb7d3c8)])
    for n in range(46): x, y = rnd.uniform(6, 218), rnd.uniform(4, 90); p.poly([(x, y - 2.6), (x + 0.8, y - 0.8), (x + 2.6, y), (x + 0.8, y + 0.8), (x, y + 2.6), (x - 0.8, y + 0.8), (x - 2.6, y), (x - 0.8, y - 0.8)], 0xf0dc9c)
    for s in (-1, 1):
        x = 112 + s * 74; [p.poly([(x, 62), (x + a, 62 + b), (x + a * 0.7 + 4, 62 + b * 0.7 + 7)], 0xc99a86) for a, b in ((-30, -14), (30, -14), (-28, 12), (28, 12), (-6, 28), (6, -26))]; head(p, x, 62, 8, 0x7a5a44, 0, 0xe9c874)
    p.poly([(38, 168), (52, 128), (80, 104), (112, 96), (144, 104), (172, 128), (186, 168)], 0x4a3a5e); [p.line([(60 + n * 15, 122 + abs(n - 3.5) * 5), (52 + n * 17, 168)], 0x352a47, 1.8) for n in range(8)]; p.line([(38, 168), (52, 128), (80, 104)], GOLD, 2.4); p.line([(144, 104), (172, 128), (186, 168)], GOLD, 2.4)
    for s in (-1, 1): p.poly([(112 + s * 44, 118), (112 + s * 70, 92), (112 + s * 66, 80), (112 + s * 38, 104)], 0x4f7a96); p.oval(112 + s * 67, 80, 5, 7, 0xe0b18d)
    head(p, 112, 62, 20, 0x4a3a5e, 0, 0xe9c874, veil=0x4a3a5e); p.oval(112, 134, 23, 23, 0xe2c680, REDB, 1.6); p.poly([(95, 156), (102, 138), (122, 138), (129, 156)], 0xd9b46a); head(p, 112, 129, 8.5, 0x8a6a48, 0, 0xf0d78c); return p.mottle(0.06, 22)
@cell(ART, 'christ')
def christ():
    p = Pic(176, 176, 0x86b8d6); [p.oval(rnd.uniform(0, 176), rnd.uniform(0, 176), rnd.uniform(16, 34), rnd.uniform(8, 16), mix(0x86b8d6, 0xe3eef2, 0.5)) for _ in range(20)]; p.soft(3.0)
    p.poly([(20, 176), (30, 128), (58, 104), (88, 98), (118, 104), (146, 128), (156, 176)], 0x8f3f48); p.poly([(92, 98), (118, 104), (146, 128), (156, 176), (108, 176), (100, 136)], 0x3f658c); [p.line([(36 + n * 14, 128 + abs(n - 4) * 3), (30 + n * 15, 176)], 0x5a3346, 1.6) for n in range(9)]
    p.rect(92, 122, 132, 170, 0xb98a3c); p.rect(95, 125, 129, 167, 0xf0e8d6); [p.line([(99, 131 + n * 5), (125, 131 + n * 5)], 0x7a6a62, 1.2) for n in range(7)]; p.oval(60, 128, 8, 10, 0xe0b18d); p.oval(94, 150, 6, 5, 0xe0b18d)
    head(p, 88, 62, 23, 0x5f4433, 0.9, 0xe9c874); [p.line([(88 + 40 * math.cos(t), 62 + 40 * math.sin(t)), (88 + 47 * math.cos(t), 62 + 47 * math.sin(t))], 0xa33f3a, 4) for t in (-math.pi / 2, 0, math.pi)]; return p.mottle(0.05, 18)
@cell(ART, 'gates')
def gates():
    """The royal doors: gilt openwork with six small icons."""
    p = Pic(84, 132, 0x8d6428); rnd_ = random.Random(5)
    for n in range(150): x, y = rnd_.uniform(0, 84), rnd_.uniform(0, 132); r = rnd_.uniform(2.5, 5); p.oval(x, y, r, r, None, (0xe6c266, 0xf4dd92, 0xbf913e)[n % 3], 1.3)
    for x in (2, 42, 82): p.rect(x - 2.2, 0, x + 2.2, 132, 0xe3bd60); p.rect(x - 0.7, 0, x + 0.7, 132, 0xf8e8b0)
    for y in (2, 46, 88, 130): p.rect(0, y - 2, 84, y + 2, 0xe3bd60)
    for x in (22, 62):
        for y, r in ((26, 11), (67, 11), (109, 11)): p.oval(x, y, r + 2.4, r + 2.4, 0xf0d68a); p.oval(x, y, r, r, 0x7f3f3c if y == 67 else 0x47647c); p.poly([(x - 8, y + 10), (x - 5, y + 1), (x + 5, y + 1), (x + 8, y + 10)], 0xcfa86a); head(p, x, y - 3, 3.2, 0x5a4334, 0.4, 0xf2dc98)
    return p.mottle(0.05, 12)


def cross_(p, x, y, r, c, line):
    p.oval(x, y, r, r, 0xe3dcc4, line, r * 0.12)
    for t in range(4): a = t * math.pi / 2; p.poly([(x, y), (x + r * 0.78 * math.cos(a - 0.42), y + r * 0.78 * math.sin(a - 0.42)), (x + r * 0.78 * math.cos(a + 0.42), y + r * 0.78 * math.sin(a + 0.42))], c)
@cell(ART, 'quatre', 'x')
def quatre():
    """The arches' band: red and blue four-leaved flowers in a lattice on cream, toothed at both edges."""
    p = Pic(96, 64, 0xe4dcc2)
    for i in range(-1, 5):
        for j in range(2): x, y, c = i * 24 + 12 * j, 20 + 24 * j, (0xa9574a, 0x4c8794)[(i + j) % 2]; [p.poly([(x + a, y - 12 + b), (x + 12 + a, y + b), (x + a, y + 12 + b), (x - 12 + a, y + b)], 0xf0ead6) for a, b in ((0, 0),)]; [p.oval(x + 4.6 * math.cos(t * math.pi / 2), y + 4.6 * math.sin(t * math.pi / 2), 4, 4, c) for t in range(4)]; p.oval(x, y, 2.4, 2.4, 0xe9d08a)
    for y, s in ((3, 1), (61, -1)): p.rect(0, y - 3, 96, y + 3, 0x5c4a52); [p.poly([(n * 8, y + 3 * s), (n * 8 + 8, y + 3 * s), (n * 8 + 4, y - 2 * s)], (0xd8b466, 0xa9574a)[n % 2]) for n in range(12)]
    return p.mottle(0.05, 16, True)
@cell(ART, 'panel', 'y')
def panel():
    """A pillar's strip: roundels and scrolls between red lines, on blue-green."""
    p = Pic(56, 112, 0x7fb0b6)
    for dy in (-112, 0, 112):
        p.oval(28, 28 + dy, 18, 18, 0x9fcac6, 0xa9574a, 2); [p.oval(28 + 9 * math.cos(t * math.pi / 3), 28 + dy + 9 * math.sin(t * math.pi / 3), 5.2, 3.4, 0xdce8d8) for t in range(6)]; p.oval(28, 28 + dy, 3.6, 3.6, 0xa9574a)
        for s in (-1, 1): p.line([(28 + s * (3 + 13 * math.sin(t * 0.5)), 56 + dy + t * 6.5) for t in range(8)], 0xd3e2d2, 2.6); [p.oval(28 + s * 15, 66 + dy + t * 14, 4.5, 3, 0xd3e2d2) for t in range(3)]
        p.oval(28, 84 + dy, 6, 6, 0x4a7f90)
    for x in (2.5, 53.5): p.rect(x - 2.5, 0, x + 2.5, 112, 0xa9574a); p.rect(x - 0.6, 0, x + 0.6, 112, 0xe6cf9a)
    return p.mottle(0.05, 14, True)
@cell(ART, 'lilac', 'x')
def lilac():
    """Over the dome's lettering: a lilac band of lozenges, a cross in a ring every other field."""
    p = Pic(160, 72, 0xb3b4d6)
    for i in range(-1, 9): x = i * 20; [p.line([(x, 8), (x + 20, 36), (x, 64)], 0xe8e4ee, 1.6), p.line([(x + 20, 8), (x, 36), (x + 20, 64)], 0xe8e4ee, 1.6)]; p.oval(x + 10, 36, 2.6, 2.6, 0x8a7fb4); p.oval(x, 36, 3.4, 3.4, 0xd8c48c)
    for x, c in ((40, 0x6d7fb8), (120, 0xa9688a)): p.oval(x, 36, 23, 23, 0xc9c6e2, 0xf0ecf2, 2); p.rect(x - 4, 19, x + 4, 53, c); p.rect(x - 17, 32, x + 17, 40, c); [p.oval(x + a * 11, 36 + b * 11, 3.4, 3.4, 0xe8e2d4) for a in (-1, 1) for b in (-1, 1)]
    for y in (3, 69): p.rect(0, y - 3, 160, y + 3, 0xa87a98); p.rect(0, y - 0.8, 160, y + 0.8, 0xe6d39a)
    return p.mottle(0.05, 16, True)
@cell(ART, 'words', 'x')
def words():
    """The lettering round the dome's foot: the Christmas hymn's first words, as they stand there."""
    p = Pic(512, 36, 0x4f86b0); p.rect(0, 0, 512, 2.5, 0xe8e0d0); p.rect(0, 33.5, 512, 36, 0xe8e0d0); t = 'РОЖДЕСТВО ТВОЕ ХРИСТЕ БОЖЕ НАШ ВОЗСИЯ МИРОВИ СВѢТ РАЗУМА'; f = ImageFont.truetype(SERIF, 25 * Z); k = 488 * Z / f.getlength(t); p.text(250, 18, t, 0xf3ead2, 25, SERIF, 'mm', k); p.rect(501, 9, 504, 27, 0xe6c469); p.rect(495, 15, 510, 18, 0xe6c469); return p
@cell(ART, 'key', 'x')
def key():
    p = Pic(48, 48, 0xc9995c); P = [(0, 38), (8, 38), (8, 10), (40, 10), (40, 30), (22, 30), (22, 21), (31, 21)]; p.line(P, 0x7a5140, 4.4); p.line([(8, 38), (48, 38)], 0x7a5140, 4.4); [p.rect(0, y, 48, y + 2.4, 0x9c6e48) for y in (0, 45.6)]; return p.mottle(0.05, 12, True)


def tiled_floor(a, b, joint=0xbfc4c4):
    """Four tiles by four, each its own shade."""
    p = Pic(96, 96, joint); r = random.Random(6)
    for i in range(4):
        for j in range(4): c = dk((a, b)[(i + j) % 2], r.uniform(0.93, 1.05)); p.rect(i * 24 + 0.6, j * 24 + 0.6, i * 24 + 23.4, j * 24 + 23.4, c)
    return p.mottle(0.05, 9, True)
cell(ART, 'tile', 'xy')(lambda: tiled_floor(0xc3d3d2, 0xdfb9b0)); cell(ART, 'path', 'xy')(lambda: tiled_floor(0xc6d6da, 0xcfdcde))
@cell(ART, 'dado', 'x')
def dado():
    """The walls' foot: cream and lilac fields under a red-brown line, a grey ornament in each."""
    p = Pic(112, 72, 0xe3dccb); p.rect(0, 0, 112, 5, 0x9c5a4c); p.rect(0, 6.5, 112, 8, 0xc9a25a); p.rect(0, 62, 112, 72, 0xa9836e); p.rect(5, 14, 107, 57, 0xb7a9bd); p.rect(7, 16, 105, 55, 0xd9d2dc)
    for t in range(8): a = t * math.pi / 4; p.oval(56 + 11 * math.cos(a), 35 + 11 * math.sin(a), 5, 5, 0x9aa3ac); p.oval(56 + 11 * math.cos(a), 35 + 11 * math.sin(a), 2, 2, 0xd9d2dc)
    p.oval(56, 35, 6, 6, 0xa9604f); p.oval(56, 35, 3, 3, 0xe6cf9a)
    for s in (-1, 1): p.line([(56 + s * (20 + t * 3), 35 + 5 * math.sin(t * 0.8)) for t in range(9)], 0x9aa3ac, 2.4)
    return p.mottle(0.05, 16, True)
@cell(ART, 'round')
def round_():
    """In the middle of an arm's vault: a cross in rings on blue."""
    p = Pic(112, 112, 0x9db0a4); p.oval(56, 56, 54, 54, 0xc9a25a); p.oval(56, 56, 52, 52, 0x4f7fa9); p.oval(56, 56, 36, 36, 0x6d9abf, 0xe3dcc4, 1.6)
    for n in range(24): a = n * math.pi / 12; p.oval(56 + 44 * math.cos(a), 56 + 44 * math.sin(a), 3.2, 3.2, (0xe3dcc4, 0xc9a25a)[n % 2])
    cross_(p, 56, 56, 24, 0xa9574a, 0x9c5a4c); return p.mottle(0.05, 16)
@cell(ART, 'angel')
def angel():
    """Between the drum's windows: an angel standing, wings folded, on blue."""
    p = Pic(72, 180); p.grad([(0, 0x5f93bd), (0.8, 0x86b0cc), (1, 0x7fa08c)])
    for s in (-1, 1): p.poly([(36 + s * 6, 46), (36 + s * 22, 34), (36 + s * 31, 62), (36 + s * 28, 128), (36 + s * 18, 104), (36 + s * 10, 74)], 0xc7805e); [p.line([(36 + s * (10 + n * 4), 48 + n * 4), (36 + s * (17 + n * 3), 100 + n * 6)], 0xe6c79a, 1.6) for n in range(4)]
    cloak(p, 36, 48, 168, 14, 17, 0xe9e2d2, 6, 3); p.poly([(24, 56), (36, 50), (52, 96), (48, 118), (38, 92)], 0xc98f5a); p.rect(33, 58, 39, 160, 0xd9b45a); head(p, 36, 33, 9.5, 0x8a5f42, 0, 0xe9c874); return p.mottle(0.06, 14)
@cell(ART, 'soffit', 'x')
def soffit():
    """Under the great arches: grey-green, a cross in a ring in each field between ochre blocks."""
    p = Pic(96, 80, 0x9db0a4); p.rect(0, 0, 96, 9, 0xc39a5c); p.rect(0, 71, 96, 80, 0xc39a5c); [p.rect(n * 12, y, n * 12 + 6, y + 9, 0x7f5f48) for n in range(8) for y in (0, 71)]
    cross_(p, 48, 40, 19, 0x4c8794, 0xa9574a)
    for x in (0, 96): p.poly([(x - 12, 40), (x, 24), (x + 12, 40), (x, 56)], 0xc9d3bf); p.poly([(x - 7, 40), (x, 31), (x + 7, 40), (x, 49)], 0xa9574a)
    for s in (-1, 1): p.line([(48 + s * (22 + t * 2), 40 + 10 * math.sin(t * 0.9)) for t in range(8)], 0xc9d3bf, 2)
    return p.mottle(0.05, 16, True)


# ---------------------------------------------------------------- the House of the Blackheads
def far_town(p, x0, x1, base, k, col, lit):
    """Riga over the river: its four spires between gables."""
    q = random.Random(4); x = x0
    while x < x1: w, h = q.uniform(5, 11) * k, q.uniform(7, 14) * k; c = mix(col, lit, q.uniform(0.0, 0.45)); p.rect(x, base - h, x + w, base, c); p.poly([(x, base - h), (x + w, base - h), (x + w / 2, base - h - w * 0.55)], mix(0x8c5448, lit, q.uniform(0, 0.3))); x += w
    for t, h, w, dome in ((0.2, 38, 6, 1), (0.36, 47, 8, 1), (0.55, 62, 6.5, 0), (0.78, 40, 5, 0)):
        x = x0 + (x1 - x0) * t; h *= k; w *= k; c = mix(col, lit, 0.25); p.rect(x - w / 2, base - h * 0.55, x + w / 2, base, c); g = 0x6d8f7c
        for a, b, e in ((0.55, 0.66, 0.62), (0.66, 0.78, 0.42), (0.78, 0.86, 0.26)): p.oval(x, base - h * a, w * e, h * 0.05, g); p.rect(x - w * e * 0.6, base - h * b, x + w * e * 0.6, base - h * a, mix(g, lit, 0.3))
        p.poly([(x - w * 0.16, base - h * 0.85), (x + w * 0.16, base - h * 0.85), (x, base - h * 1.05)], g)
def ship(p, x, y, k, face=1):
    p.poly([(x - 15 * k, y - 4 * k), (x + 16 * k, y - 5 * k), (x + 11 * k, y + 2 * k), (x - 11 * k, y + 2 * k)], 0x5a4034); p.line([(x - 14 * k, y - 2.4 * k), (x + 14 * k, y - 3 * k)], 0xcfae78, 0.9 * k)
    for m, h in ((-7, 25), (1, 31), (9, 22)):
        p.line([(x + m * k, y - 4 * k), (x + m * k, y - h * k)], 0x4a372e, 0.9 * k)
        for a, b, w in ((0.24, 0.5, 5.6), (0.54, 0.76, 4.4), (0.79, 0.95, 3.0)): p.poly([(x + (m - w) * k, y - h * a * k), (x + (m + w) * k, y - h * a * k), (x + (m + w * 0.8) * k, y - h * b * k), (x + (m - w * 0.8) * k, y - h * b * k)], mix(0xf0e4c8, 0xcdb594, (m + 7) / 20))
    p.poly([(x + 1 * k, y - 31 * k), (x + 1 * k, y - 34 * k), (x - 6 * k * face, y - 32.5 * k)], 0xa8433f)
@cell(ART, 'view')
def view():
    """The great picture of the town from across the river, ships before it."""
    p = Pic(384, 144); p.grad([(0, 0x7f9fbe), (0.35, 0xc3ccd0), (0.52, 0xf0dcb4), (0.6, 0xe6c79a), (0.61, 0xa9a68e), (1, 0x566a6a)])
    for n in range(60): x, y = rnd.uniform(0, 384), rnd.uniform(2, 66); r = rnd.uniform(10, 34); p.oval(x, y, r, r * 0.3, mix(0xf2e6cf, 0x93a7b8, y / 80 * rnd.random()))
    p.soft(2.2); far_town(p, 8, 380, 90, 0.98, 0x9a8478, 0xe9cfa4); p.rect(0, 89, 384, 91, 0x7d7560)
    for n in range(330): y = 92 + 52 * rnd.random() ** 0.8; w = (y - 86) * rnd.uniform(0.2, 0.8); x = rnd.uniform(-10, 394); p.line([(x, y), (x + w, y)], mix((0x7f8d84, 0xd9c79c, 0x4f6468)[n % 3], 0x6d7d7a, 0.3), 0.7 + (y - 90) * 0.02)
    ship(p, 74, 112, 1.25); ship(p, 306, 108, 1.05, -1); ship(p, 206, 101, 0.6); ship(p, 150, 98, 0.42); ship(p, 252, 126, 0.5)
    p.poly([(0, 144), (0, 134), (60, 130), (130, 138), (180, 144)], 0x5a5038); return p.mottle(0.1, 16)
def portrait(i):
    p = Pic(72, 92); p.grad([(0, 0x5f4c42), (1, 0x3f322e)]); p.oval(40, 34, 30, 34, 0x7a6352); p.soft(5); c = (0x7e3236, 0x34486a, 0x5a5644)[i]
    p.poly([(6, 92), (12, 62), (26, 50), (46, 50), (60, 62), (68, 92)], c); [p.line([(16 + n * 11, 64), (12 + n * 12, 92)], dk(c, 0.7), 1.6) for n in range(5)]; p.poly([(29, 49), (43, 49), (40, 74), (33, 74)], 0xe9e0cf); p.line([(14, 60), (54, 90)], 0x7f9fc0 if i != 1 else 0xb8563f, 5)
    for s in (-1, 1): p.oval(36 + s * 11, 34, 7, 13, (0xd8d0c4, 0xb9a488, 0x6a4a38)[i])
    p.oval(36, 21, 13, 9, (0xd8d0c4, 0xb9a488, 0x6a4a38)[i]); p.oval(36, 32, 9.6, 13, 0xe0b594); p.oval(38, 31, 6, 10, 0xeccaa8); [p.oval(36 + s * 4, 30, 1.4, 1.1, 0x3b2a26) for s in (-1, 1)]; p.line([(36, 31), (35, 36)], 0xb98063, 1); p.line([(33, 40), (39, 40)], 0xa85a4c, 1.3); p.oval(48, 66, 4.5, 4.5, GOLD); return p.mottle(0.1, 12)
for i in range(3): cell(ART, f'portrait{i}')(lambda i=i: portrait(i))
def damask(p, a, b):
    def f(dx, dy):
        for x, y in ((24, 24), (72, 72)):
            X, Y = x + dx, y + dy; P = lambda s: [(X, Y - 22), (X + s * 13, Y - 9), (X + s * 9, Y + 3), (X + s * 15, Y + 13), (X, Y + 22)]
            for s in (-1, 1): p.poly(P(s), a); p.oval(X + s * 17, Y - 3, 4, 7, a); p.line([(X, Y + 20), (X + s * 12, Y + 25), (X + s * 24, Y + 14)], a, 2)
            p.oval(X, Y - 4, 4.4, 9, b); p.oval(X, Y + 12, 2.4, 4, b); [p.oval(X + s * 6, Y - 1, 1.8, 5, b) for s in (-1, 1)]
    p.tiled(f)
@cell(ART, 'damask', 'xy')
def damask_(): p = Pic(96, 96, 0xd9d6cf); damask(p, 0xf2f0ea, 0xcbc7bf); return p.mottle(0.03, 12, True)          # (near white: the wall's own colour comes with the face)
@cell(ART, 'parquet', 'xy')
def parquet():
    """Herringbone oak, pale: a floor's own colour comes with the face."""
    p = Pic(128, 128); q = {}; r = random.Random(9)                          # (blocks of 32 by 8 px, on a net of 8)
    g = np.zeros((128, 128, 3), np.float32)
    for y in range(128):
        for x in range(128):
            i, j = x // 8, y // 8; t = (i - j) % 8                        # (a cell of the 8 px net: 4 cells along x, then 4 along y)
            if t < 4: b = ('h', (i - t) % 16, j); along, across = x % 128, y % 8; e = (across in (0,)) or (t == 0 and x % 8 == 0); gr = y
            else: b = ('v', i, (j - (7 - t)) % 16); across = x % 8; e = (across == 0) or (t == 7 and y % 8 == 0); gr = x
            if b not in q: q[b] = r.random()
            g[y, x] = np.array(mix(0xd6c8b6, 0xf4eada, q[b])) * (0.72 if e else 1.0 + 0.03 * math.sin(gr * 2.4 + q[b] * 9))
    p.im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((128 * Z, 128 * Z), Image.NEAREST); return p
@cell(ART, 'coffer', 'xy')
def coffer():
    """A painted wooden ceiling: a square field, a rosette in it, scrolls on the beams."""
    p = Pic(96, 96, 0x6a4638); p.rect(4, 4, 92, 92, 0x4c3029); p.rect(10, 10, 86, 86, 0x8a5f48); p.rect(13, 13, 83, 83, 0x3f5a5c); p.oval(48, 48, 28, 28, 0x4f7070, 0xc9a25a, 2)
    for n in range(8): t = n * math.pi / 4; p.oval(48 + 13 * math.cos(t), 48 + 13 * math.sin(t), 6, 6, 0xcfa85e if n % 2 else 0xb8654f)
    p.oval(48, 48, 7, 7, 0xe6c469)
    for a in (-1, 1):
        for b in (-1, 1): p.line([(48 + a * 32, 48 + b * 18), (48 + a * 31, 48 + b * 31), (48 + a * 18, 48 + b * 32)], 0xcfa85e, 2.4)
    for n in range(8): [p.oval(q[0], q[1], 1.6, 1.6, 0xd8b466) for q in ((n * 12 + 6, 1.5), (1.5, n * 12 + 6), (n * 12 + 6, 94.5), (94.5, n * 12 + 6))]
    return p.mottle(0.05, 12, True)
@cell(ART, 'gilt', 'x')
def gilt():
    """A frieze of gilt scrolls on white: cornices, the Opera's boxes."""
    p = Pic(128, 40, 0xf1ebdf); q = GOLD
    for x0 in (-64, 0, 64, 128):
        for s in (-1, 1): P = [(x0 + 32 + s * (3 + (13 - 0.95 * t) * (1 - math.cos(t * 0.55)) * 1.05), 20 - s * 0 + (12 - 0.8 * t) * math.sin(t * 0.55)) for t in range(12)]; p.line(P, GOLDD, 3.4); p.line(P, 0xe9cc7c, 2.0); [p.oval(P[t][0], P[t][1], 4, 2.4, 0xe0bd66) for t in (2, 5)]
        p.oval(x0 + 32, 20, 5, 8, GOLDD); p.oval(x0 + 32, 19.4, 3.8, 6.8, 0xf0d992); p.oval(x0, 20, 3.4, 3.4, 0xe0bd66)
    for y in (2, 38): p.rect(0, y - 2, 128, y + 2, 0xd9b45a); p.rect(0, y - 0.7, 128, y + 0.5, 0xf6e6b4)
    return p
@cell(ART, 'carpet')
def carpet():
    p = Pic(96, 160, 0x7d2f38); p.rect(4, 4, 92, 156, 0x2f3f58); p.rect(8, 8, 88, 152, 0xb98a52); p.rect(10, 10, 86, 150, 0x8c343c); r = random.Random(2)
    for n in range(22): t = n / 22; [p.oval(x, 16 + t * 134, 2, 2, c) for x, c in ((14, 0xe2cfa0), (82, 0xe2cfa0))]
    for y in (42, 80, 118): p.poly([(48, y - 24), (74, y), (48, y + 24), (22, y)], 0x2f3f58); p.poly([(48, y - 18), (66, y), (48, y + 18), (30, y)], 0xc79a62); p.poly([(48, y - 11), (58, y), (48, y + 11), (38, y)], 0x8c343c); p.oval(48, y, 3.4, 3.4, 0xe9dcb4)
    for n in range(70): x, y = r.uniform(18, 78), r.uniform(18, 142); p.oval(x, y, 1.4, 1.4, (0xe2cfa0, 0x5f7f8c, 0xc79a62)[n % 3])
    return p.mottle(0.08, 9)
@cell(ART, 'sky')
def sky():
    """A ceiling's oval painting: warm clouds with a light in the middle, robed figures lying and flying round its rim."""
    p = Pic(260, 186, 0xd8c1a4); q = random.Random(5)
    for n in range(150): t, r = q.random() * 6.3, q.random() ** 0.6; x, y = 130 + 128 * r * math.cos(t), 93 + 91 * r * math.sin(t); s = q.uniform(9, 26); c = mix(mix(0xf8ead0, 0xb99a7e, r ** 1.6), (0x9aa9b4, 0xd9a48c, 0xefdcc0)[n % 3], 0.4 * q.random()); p.oval(x, y, s, s * 0.62, c)
    p.soft(3.2)
    for n in range(70): t, r = q.random() * 6.3, q.uniform(0.3, 1.0); x, y = 130 + 126 * r * math.cos(t), 93 + 89 * r * math.sin(t); s = q.uniform(3, 9); p.oval(x, y, s, s * 0.55, mix(0xf6e6cc, 0xc3a68a, q.random()))
    p.soft(1.3)
    def figure(x, y, z, turn, col, wings, i):
        c, d = math.cos(turn), math.sin(turn); at = lambda u, v: (x + z * (u * c - v * d), y + z * (u * d + v * c)); o = lambda u, v, a, k: p.oval(*at(u, v), a * z, a * z * 0.9, k); skin, dark = 0xe3b592, 0xb98866
        if wings: [p.poly([at(-2, -4), at(-10 * g - 4, -15), at(-15 * g - 2, -10), at(-9 * g, -1)], k) for g, k in ((1, 0xe9e2d6), (-0.5, 0xc9c0b6))]
        p.poly([at(-4, 0), at(5, -3), at(12, 2), at(20, 1), at(24, 7), at(16, 10), at(9, 9), at(2, 12), at(-7, 8)], col); p.poly([at(3, 0), at(12, 4), at(21, 4), at(14, 8), at(5, 7)], dk(col, 1.28)); [p.line([at(u, 1 + u * 0.1), at(u + 4, 9)], dk(col, 0.68), 0.7 * z) for u in (-2, 3, 8, 14)]
        p.poly([at(-7, 8), at(-15, 12), at(-20, 8), at(-12, 6), at(-4, 1)], dk(col, 0.84)); p.line([at(20, 5), at(28, 8)], skin, 2.4 * z); p.poly([at(-4, 2), at(4, 1), at(5, -7), at(-3, -8)], skin); p.line([at(-2, 1), at(-1, -7)], dark, 0.8 * z); p.line([at(4, -6), at(10, -11), at(15, -10 - i % 3 * 2)], skin, 2.0 * z); p.line([at(-3, -6), at(-10, -3)], skin, 2.0 * z); o(1, -11, 3.1, skin); o(0.4, -12.6, 3.1, (0x8a5a3a, 0x5a4030, 0xc79a5a)[i % 3])
    C = [mix(c, 0xcdb394, 0.3) for c in (0x5f7f94, 0xb5584c, 0x4f7f78, 0xc98a4a, 0x7a5a80, 0xa84a4a, 0x6f8fae, 0xd0a052)]
    for i in range(13): t = 2 * math.pi * i / 13 + 0.12 * q.uniform(-1, 1); r = 0.8 + 0.06 * (i % 2); figure(130 + 126 * r * math.cos(t), 93 + 88 * r * math.sin(t), q.uniform(0.95, 1.2), t + math.pi / 2 + q.uniform(-0.5, 0.5), C[i % 8], i % 3 == 0, i)
    for i, (x, y, z, t) in enumerate(((92, 74, 0.85, 0.4), (166, 66, 0.8, -0.6), (150, 118, 0.85, 2.6), (104, 118, 0.7, 3.4), (128, 88, 0.62, 0.2))): figure(x, y, z, t, C[(i * 3 + 1) % 8], i % 2 == 0, i)
    p.soft(0.45); return p.mottle(0.07, 16)
@cell(ART, 'stucco', 'x')
def stucco():
    """A ceiling's cove: scrolls of white plaster on cream, touched with gold."""
    w, h = 220, 92; p = Pic(w, h, 0xe9dcc0); p.rect(0, 0, w, 9, 0xf6efe0); p.rect(0, 9, w, 11, 0xb8a47c); p.rect(0, h - 12, w, h, 0xf6efe0); p.rect(0, h - 14, w, h - 12, 0xb8a47c); W, S, G = 0xfaf5ea, 0xc3ae88, 0xd2ab5c
    for i in range(20): x = 5.5 + 11 * i; p.oval(x, 4.8, 3.6, 3.4, S); p.oval(x - 0.6, 4.2, 3.0, 2.8, W); p.oval(x, h - 6, 4.2, 4.6, S); p.oval(x - 0.6, h - 6.8, 3.4, 3.8, W)
    def scroll(x, y, g, m):
        for c, d, k in ((S, 1.4, 6.4), (W, 0, 5.0)): p.line([(x + d + m * (24 * math.cos(t) * (1 - t / 9)), y + d + g * 24 * math.sin(t) * (1 - t / 9)) for t in np.linspace(-0.4, 7.4, 60)], c, k)
        for t in np.arange(0.2, 5.6, 0.8): r = 27 * (1 - t / 9); X, Y = x + m * r * math.cos(t), y + g * r * math.sin(t); a = math.atan2(g * math.sin(t), m * math.cos(t)); p.poly([(X, Y), (X + 9 * math.cos(a + 0.7), Y + 9 * math.sin(a + 0.7)), (X + 11 * math.cos(a), Y + 11 * math.sin(a)), (X + 8 * math.cos(a - 0.6), Y + 8 * math.sin(a - 0.6))], S); p.poly([(X, Y), (X + 8 * math.cos(a + 0.6), Y + 8 * math.sin(a + 0.6)), (X + 9.6 * math.cos(a), Y + 9.6 * math.sin(a)), (X + 6.6 * math.cos(a - 0.4), Y + 6.6 * math.sin(a - 0.4))], W)
        for t in np.linspace(0, 6.28, 7)[:-1]: p.oval(x + 5.4 * math.cos(t), y + 5.4 * math.sin(t), 3.6, 3.6, G)
        p.oval(x, y, 3.4, 3.4, W)
    def all_(dx, dy):
        if dy: return
        scroll(55 + dx, 46, 1, 1); scroll(165 + dx, 46, 1, -1)
        for x in (0, 110): p.oval(x + dx, 46, 13, 24, S); p.oval(x + dx, 45.4, 11.6, 22.4, W); p.oval(x + dx, 45.4, 8, 17, 0xd9c39a); p.oval(x + dx, 45.4, 4.5, 11, G if x else W)
    p.tiled(all_); p.soft(0.35); return p.mottle(0.05, 20, True)
@cell(ART, 'stencil', 'y')
def stencil():
    """A flat pillar of old gold with a dark stencilled vine."""
    w, h = 52, 150; p = Pic(w, h, 0xb98f45); D = 0x3f3a30; p.rect(0, 0, 3.4, h, 0x5e6a63); p.rect(w - 3.4, 0, w, h, 0x5e6a63); p.rect(5, 0, 6, h, D); p.rect(w - 6, 0, w - 5, h, D)
    def one(dx, dy):
        if dx: return
        for g in (-1, 1):
            p.line([(26 + g * 13 * math.sin(t), 75 * t / math.pi + dy) for t in np.linspace(0, 2 * math.pi, 50)], D, 2.6)
            for y in (18, 57, 93, 132): p.poly([(26 + g * 3, y + dy), (26 + g * 15, y - 9 + dy), (26 + g * 17, y + 2 + dy), (26 + g * 10, y + 8 + dy)], D)
        for y in (0, 75, 150): p.poly([(26, y - 15 + dy), (33, y + dy), (26, y + 15 + dy), (19, y + dy)], D); p.oval(26, y + dy, 3, 3, 0xd8b468)
        for y in (37.5, 112.5): p.oval(26, y + dy, 6.5, 6.5, D); p.oval(26, y + dy, 3.6, 3.6, 0xd8b468)
    p.tiled(one); return p.mottle(0.08, 12, True)
def rider(i):
    """A king on his horse, as they hang in gold frames round the great hall."""
    w, h = 124, 150; p = Pic(w, h); p.grad([(0, 0x5f6468), (0.45, 0xa08f78), (0.62, 0x6f6450), (1, 0x3d3529)]); q = random.Random(i + 11)
    for n in range(26): x, y = q.uniform(0, w), q.uniform(0, h * 0.5); p.oval(x, y, q.uniform(8, 22), q.uniform(4, 9), mix(0x4d5358, 0xc2ab8c, q.random()))
    p.soft(3); p.poly([(0, h), (0, h * 0.7), (w * 0.35, h * 0.76), (w, h * 0.66), (w, h)], 0x4a4030); p.poly([(0, 0), (w * 0.2, 0), (w * 0.12, h * 0.4), (0, h * 0.55)], 0x34372d); m = 1 if i == 0 else -1; X = lambda x: w / 2 + m * x; H = (0x3d302a, 0xc9bfae)[i]; L = dk(H, 1.35 if i == 0 else 1.12); K = dk(H, 0.66); Q = lambda P, c: p.poly([(X(x), y) for x, y in P], c); C = (0x2f4a78, 0x8f3a34)[i]
    Q([(-33, 78), (-44, 92), (-47, 122), (-40, 118), (-34, 96)], K); [p.line([(X(a), 98), (X(b), 116), (X(c), 137)], K if n % 2 else H, 6 if n < 2 else 5) for n, (a, b, c) in enumerate(((-24, -30, -24), (-18, -16, -10)))]     # (tail, hind legs)
    p.line([(X(22), 96), (X(36), 100), (X(38), 114)], H, 5.5); p.line([(X(16), 98), (X(22), 116), (X(20), 136)], K, 5.5); p.oval(X(-3), 88, 31, 16.5, H); p.oval(X(-18), 84, 15, 14, H); p.oval(X(-4), 82, 22, 7, L)
    Q([(14, 92), (12, 74), (26, 50), (38, 46), (36, 60), (30, 82), (26, 96)], H); Q([(26, 52), (33, 41), (48, 53), (49, 60), (43, 61), (34, 57)], H); Q([(32, 44), (33, 36), (37, 44)], H); p.line([(X(14), 72), (X(20), 58), (X(29), 45)], K, 5); p.line([(X(46), 57), (X(24), 72), (X(8), 66)], 0xb98a45, 1.4)
    Q([(-15, 74), (13, 74), (15, 86), (-17, 88)], 0x8a3a35); Q([(-15, 85), (15, 83), (15, 86), (-17, 88)], GOLD); p.line([(X(0), 72), (X(8), 88), (X(4), 104)], 0x2b2624, 6.5); p.line([(X(4), 104), (X(11), 106)], 0x2b2624, 4)
    Q([(-10, 76), (-9, 48), (0, 42), (9, 47), (11, 76)], C); Q([(-9, 46), (-24, 62), (-30, 84), (-14, 78), (-8, 60)], dk(C, 0.72)); Q([(-3, 44), (3, 44), (4, 74), (-3, 74)], 0xd8c79c); p.line([(X(-7), 48), (X(9), 74)], 0xd9b45a, 2.4); p.line([(X(7), 50), (X(18), 60), (X(24), 66)], C, 5); p.line([(X(23), 65), (X(27), 63)], 0xe0b28e, 3.4)
    p.oval(X(0), 36, 7.6, 9, 0x5a4334 if i == 0 else 0xb9aa92); p.oval(X(1.5), 35.5, 5, 6.6, 0xe3b592); p.oval(X(0), 28.5, 14, 3.2, 0x24211f); p.oval(X(0), 25.5, 8, 4.6, 0x24211f); p.line([(X(-4), 24), (X(-12), 20), (X(-16), 24)], 0xe9e2d2, 3)
    p.soft(0.4); return p.mottle(0.1, 12)
for i in range(2): cell(ART, f'rider{i}')(lambda i=i: rider(i))


# ---------------------------------------------------------------- the Opera
@cell(ART, 'mosaic', 'xy')
def mosaic():
    """The foyer's old tiled floor: octagons of cream with a rosette, dark squares between, a terracotta line."""
    p = Pic(96, 96, 0xa9604f)
    for dx in (-96, 0, 96):
        for dy in (-96, 0, 96):
            for x, y in ((24, 24), (72, 24), (24, 72), (72, 72)):
                X, Y = x + dx, y + dy; p.poly([(X + 21.5 * math.cos(math.pi / 8 + n * math.pi / 4) * 1.06, Y + 21.5 * math.sin(math.pi / 8 + n * math.pi / 4) * 1.06) for n in range(8)], 0xe3d8c2)
                q = 0x5f7580 if (x == y) else 0x9c5a4c
                for n in range(8): a = n * math.pi / 4; p.oval(X + 9 * math.cos(a), Y + 9 * math.sin(a), 3.6, 3.6, q)
                p.oval(X, Y, 4.6, 4.6, 0xc9a25a); p.oval(X, Y, 15, 15, None, q, 1.1)
            for x, y in ((0, 0), (48, 0), (0, 48), (48, 48)): X, Y = x + dx, y + dy; p.poly([(X - 8, Y), (X, Y - 8), (X + 8, Y), (X, Y + 8)], 0x3f4650); p.oval(X, Y, 2.6, 2.6, 0xd9c49a)
    return p.mottle(0.05, 14, True)


# ---------------------------------------------------------------- the market, the library, the station, the two old churches
def heap(cols, size, n, seed, ground=0x6a5a44, shine=0.35, shape='o'):
    """A tray seen from above: things of one kind, heaped."""
    p = Pic(64, 64, ground); r = random.Random(seed); T = [(r.uniform(0, 64), r.uniform(0, 64), r.uniform(0.8, 1.15), r.uniform(0, 6.3), cols[r.randrange(len(cols))]) for _ in range(n)]
    def f(dx, dy):
        for x, y, s, a, c in T:
            x += dx; y += dy; q = size * s
            if x < -14 or x > 78 or y < -14 or y > 78: continue
            if shape == 'o': p.oval(x + q * 0.12, y + q * 0.2, q * 1.06, q * 1.06, dk(c, 0.5)); p.oval(x, y, q, q, c); p.oval(x - q * 0.3, y - q * 0.32, q * 0.36, q * 0.3, mix(c, 0xffffff, shine))
            else:
                e, w = (q * 2.1, q * 0.55) if shape == 'l' else (q * 1.5, q * 0.95); X = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); O = lambda e, w, du=0, dv=0: [X(du + e * math.cos(t * 0.524), dv + w * math.sin(t * 0.524)) for t in range(12)]; p.poly(O(e * 1.05, w * 1.12, 0.6, 0.9), dk(c, 0.5)); p.poly(O(e, w), c); p.poly(O(e * 0.7, w * 0.25, 0, -w * 0.35), mix(c, 0xffffff, shine))
    p.tiled(f); return p
for name, a in dict(apples=((0xc9463c, 0xd9704a, 0xb9c25a, 0xd8453a), 5.0, 90, 1), oranges=((0xe8923a, 0xf0a648, 0xe08a34), 5.2, 90, 2), greens=((0x5f8f45, 0x7fa856, 0x4a7a3c, 0x93b864), 6.0, 110, 3, 0x3f5a32, 0.15, 'e'), tomatoes=((0xcf4238, 0xd9503f, 0xc23a34), 4.2, 120, 4), roots=((0xe08a44, 0xd97f3c, 0xc9a070, 0xb98a5c), 4.2, 90, 5, 0x5a4636, 0.2, 'l'), berries=((0x8a2f4a, 0x4a3f78, 0xb8383f, 0x6a2f5a), 2.7, 260, 6), loaves=((0xb87a44, 0xc98f56, 0xa0663a, 0xd9ab72), 8.0, 40, 7, 0x6a4a34, 0.22, 'e'), nuts=((0xb98f64, 0xa67a50, 0xd0ac7c, 0x8a5f40), 2.9, 220, 11), blooms=((0xe58fb0, 0xf3e6ee, 0xe9c25a, 0xb884c9, 0xd8566a), 4.4, 120, 12, 0x4f7a4a, 0.35)).items(): cell(WARE, name, 'xy')(lambda a=a: heap(*a))
@cell(WARE, 'jars', 'x')
def jars():
    p = Pic(128, 64, 0x6d5a4c); r = random.Random(3)
    for y in (30, 62):
        x = 1
        while x < 126: w = min(127 - x, r.uniform(7, 11)); h = r.uniform(17, 26); c = (0xb8563f, 0xd9a94a, 0x5f8a5a, 0xe6dcc6, 0x7a4a78, 0xc98a5a, 0x4f7f9c)[r.randrange(7)]; p.rect(x, y - h, x + w - 1, y, c); p.rect(x, y - h, x + w - 1, y - h + 3.4, 0xe2ded6 if r.random() < 0.5 else 0x8a3f3a); p.rect(x + 1, y - h * 0.62, x + w - 2, y - h * 0.25, mix(c, 0xffffff, 0.6)); x += w
        p.rect(0, y, 128, y + 2, 0xcfc2ae)
    return p
@cell(WARE, 'books', 'x')
def books():
    """Two shelves of books, every back its own."""
    p = Pic(256, 96, 0x3a302b); r = random.Random(8); C = (0x7a3f3c, 0x3f5670, 0xd9cdb6, 0x4f6a52, 0xa9763f, 0xe9e2d4, 0x5a4a66, 0xb8564a, 0x2f3a48, 0xc9a86a, 0x8fa3b0, 0x6b4a38)
    for y in (45, 93):
        x = 0
        while x < 255.5:
            w = min(256 - x, r.uniform(3.2, 8.5)); h = r.uniform(30, 42); c = C[r.randrange(12)]
            if r.random() < 0.05: x += w; continue
            p.rect(x, y - h, x + w - 0.5, y, c); p.rect(x, y - h, x + 0.8, y, dk(c, 1.25)); p.rect(x + w - 1.1, y - h, x + w - 0.5, y, dk(c, 0.6)); b = mix(c, 0xf3ead6, 0.75) if sum(rgb(c)) < 420 else dk(c, 0.5)
            if r.random() < 0.7: p.rect(x + 1.2, y - h * 0.82, x + w - 1.6, y - h * 0.6, b)
            if r.random() < 0.5: p.rect(x + 1.0, y - h * 0.2, x + w - 1.4, y - h * 0.15, b)
            x += w
        p.rect(0, y, 256, y + 3, 0xe9e4da)
    return p
@cell(WARE, 'departures')
def departures():
    p = Pic(288, 128, 0x14202e); p.rect(0, 0, 288, 18, 0x24405c); p.text(8, 9, 'Atiešana', 0xf3f3ee, 11, SANS, 'l'); p.text(72, 9, 'Departures', 0xa9c0d2, 9, SANS, 'l'); p.text(262, 9, '14:32', 0xf6d264, 11, SANS)
    for i, (t, w, c, n) in enumerate((('14:36', 'Aizkraukle', '5', 3), ('14:40', 'Tukums II', '8', 2), ('14:44', 'Jelgava', '6', 4), ('14:51', 'Skulte', '2', 1), ('14:58', 'Sigulda', '3', 9), ('15:05', 'Ogre', '5', 7), ('15:12', 'Daugavpils', '4', 10))): y = 28 + i * 15; p.rect(0, y - 7.5, 288, y + 7.5, 0x1b2a3b if i % 2 else 0x14202e); p.text(8, y, t, 0xf6d264, 10.5, SANS, 'l'); p.text(52, y, w, 0xf3f3ee, 10.5, SANS, 'l'); p.text(192, y, str(n), 0xf3f3ee, 10.5, SANS); p.text(226, y, 'laikā' if i != 4 else '+5 min', 0x8fd39a if i != 4 else 0xf09a72, 9, SANS, 'l')
    return p
def poster(i):
    p = Pic(64, 92, (0xe9d9c0, 0xc9dbe4, 0xe6c6cf)[i]); a = ((0x5f8f8a, 0xd98a5a), (0x4a6a94, 0xf0c96a), (0x8a5a8a, 0xf3e6d8))[i]
    if i == 0: p.oval(32, 40, 19, 19, a[1]); p.poly([(0, 60), (20, 42), (36, 56), (50, 46), (64, 58), (64, 76), (0, 76)], a[0])
    if i == 1: [p.rect(6 + n * 9, 54 - n % 3 * 12, 13 + n * 9, 74, mix(a[0], 0xffffff, 0.12 * (n % 4))) for n in range(6)]; p.oval(46, 22, 9, 9, a[1])
    if i == 2: [p.oval(32 + 15 * math.cos(n), 40 + 15 * math.sin(n), 9, 9, mix(a[0], a[1], n / 7)) for n in range(7)]
    p.rect(6, 80, 46, 83, 0x4a4448); p.rect(6, 86, 34, 88, 0x7a7276); return p
for i in range(3): cell(WARE, f'poster{i}')(lambda i=i: poster(i))
@cell(WARE, 'times')
def times():
    p = Pic(64, 92, 0xf4efe0); p.rect(0, 0, 64, 9, 0x2f5478); r = random.Random(7)
    for c in range(4):
        for n in range(20): p.rect(4 + c * 15, 14 + n * 3.8, 4 + c * 15 + r.uniform(5, 12), 15.6 + n * 3.8, 0x5a5558 if r.random() < 0.85 else 0xb8463f)
    return p
def shield(i):
    """A family's arms on an oval board, gilt round it (invented ones)."""
    a, b = ((0x9c3a3c, 0xe6c469), (0x3a5a88, 0xf0ead8), (0x3f6a4c, 0xe6c469), (0x2f2f38, 0xe9d6a0), (0xe6c469, 0x9c3a3c), (0xe9e4d6, 0x3a5a88))[i]; p = Pic(56, 76, 0x5a463c); p.oval(28, 38, 27, 37, 0xb98f42); p.oval(28, 38, 23.5, 33.5, 0x3f3434); S = [(12, 22), (44, 22), (44, 40), (38, 52), (28, 60), (18, 52), (12, 40)]; p.poly(S, a)
    if i % 3 == 0: p.poly([(12, 40), (28, 28), (44, 40), (44, 46), (28, 34), (12, 46)], b); p.oval(28, 48, 4, 4, b)
    if i % 3 == 1: p.rect(25, 22, 31, 59, b); p.rect(12, 34, 44, 40, b)
    if i % 3 == 2: p.poly([(28, 24), (32, 34), (42, 35), (34, 42), (37, 53), (28, 46), (19, 53), (22, 42), (14, 35), (24, 34)], b)
    p.line(S + S[:1], 0xe9cc7c, 1.8); p.poly([(20, 21), (22, 10), (28, 16), (34, 10), (36, 21)], 0xd9d2c4); [p.line([(12 - 3 * s, 20), (8, 32), (10, 46)] if s else [(44, 20), (48, 32), (46, 46)], a, 3.4) for s in (0, 1)]; return p.mottle(0.05, 10)
for i in range(6): cell(WARE, f'shield{i}')(lambda i=i: shield(i))
def pane(i):
    """A light of a painted window: one tall figure under a canopy, a small scene at his feet, leading between the colours."""
    r = random.Random(40 + i); p = Pic(56, 208, 0x3a4056); B = ((0x8fb8f0, 0xa9cdf6, 0x7aa4e6), (0xf0b070, 0xf6cf8c, 0xe89a78), (0x8fd0b0, 0xb6e2c4, 0x74bca6), (0xc4a6ee, 0xdcc4f6, 0xa988e0))[i]; a, b = ((0xe0564e, 0xfbf0cf), (0x4f82dc, 0xf3cc66), (0xd9504a, 0x5f8fe0), (0x3f9a78, 0xf3cc66))[i]
    for x in range(8):
        for y in range(27): c = B[r.randrange(3)] if 0 < x < 7 else (0xf6d870, 0xe4675c, 0x7fb0f0)[(y + x) % 3]; p.rect(x * 7 + 0.5, y * 7.75 + 0.5, x * 7 + 6.7, y * 7.75 + 7.4, mix(c, 0xffffff, r.uniform(0, 0.35)))
    p.poly([(9, 74), (9, 38), (28, 6), (47, 38), (47, 74), (43, 74), (43, 42), (28, 17), (13, 42), (13, 74)], 0xfbeeb4)
    cloak(p, 28, 62, 146, 13, 16, a, 6, i); p.poly([(21, 64), (35, 64), (38, 140), (18, 140)], b); [p.line([(23 + 5 * n, 74), (21 + 7 * n, 138)], dk(b, 0.75), 1) for n in range(3)]; p.poly([(15, 74), (24, 63), (42, 108), (34, 118)], dk(a, 1.2)); head(p, 28, 50, 7.4, 0x7a5540, 0.7 if i != 3 else 0, 0xfdeb96, 0x8a5a3a)
    for x, y in ((14, 92), (43, 86)): p.oval(x, y, 3.2, 3.6, 0xf6d3b0)
    p.rect(7, 150, 49, 153, 0xfbeeb4); p.rect(8, 156, 48, 200, dk(B[2], 0.85))
    for n, x in enumerate((15, 24, 33, 41)): c = (0xe0564e, 0xf3cc66, 0x5f8fe0, 0xfbf0cf)[(n + i) % 4]; cloak(p, x, 176, 198, 4.5, 5.5, c, 2, n); p.oval(x, 172, 3, 3.6, 0xf6d3b0); p.oval(x, 171, 4.4, 4.4, None, 0xfdeb96, 1)
    [p.rect(0, y, 56, y + 1.1, 0x33374a) for y in (52, 104, 154)]; return p
for i in range(4): cell(WARE, f'pane{i}')(lambda i=i: pane(i))
@cell(WARE, 'epitaph')
def epitaph():
    p = Pic(64, 80); p.grad([(0, 0x8a96a8), (0.5, 0xd9c49a), (0.55, 0x8a7a5a), (1, 0x5a4a3a)]); p.rect(30.5, 10, 33.5, 52, 0x5a4030); p.rect(20, 18, 44, 21, 0x5a4030); p.poly([(29, 20), (35, 20), (34, 44), (30, 44)], 0xe6c4a4); p.oval(32, 18, 3, 3.6, 0xd9ac88)
    for x, c in ((10, 0x3f5670), (18, 0x8c343c), (46, 0x4a5a44), (55, 0x2f2f38)): cloak(p, x, 48, 78, 4.5, 6, c, 3, x); p.oval(x, 45, 2.8, 3.6, 0xe0b594); p.oval(x, 49, 4, 1.8, 0xf0ead8)
    return p.mottle(0.08, 10)


def acanthus(p, x, y, r, m, g, C, turns=7.2, k=5.0):
    """A scroll of leaves wound up round (x, y), m to the right or left, g down or up; C: shade, leaf, light, its flower."""
    R = lambda t: r * (1 - t / (turns + 1.8)); q = lambda t, d=0.0, o=0.0: (x + o + m * (R(t) + d) * math.cos(t), y + o + g * (R(t) + d) * math.sin(t))
    def leaf(t, long_, fat, side, c):                                         # (one curling leaf off the stem: out and round, back under itself)
        out = [q(t + long_ * a, side * R(t) * fat * math.sin(math.pi * a ** 0.8) ** 0.8) for a in np.linspace(0, 1, 9)]; in_ = [q(t + long_ * a, side * R(t) * fat * 0.28 * math.sin(math.pi * a)) for a in np.linspace(1, 0, 7)]; p.poly(out + in_, c)
    for o, c in ((r * 0.05, C[0]), (0, C[1])):
        for t in np.linspace(-0.5, turns, 90): a = q(t, 0, o); e = k * (0.55 - 0.32 * abs(t / turns - 0.3)); p.oval(*a, e, e, c)
    for i, t in enumerate(np.arange(-0.3, turns - 1.6, 0.78)):
        leaf(t, 1.05, 0.5, 1, C[0]); leaf(t + 0.05, 0.92, 0.38, 1, C[1]); leaf(t + 0.12, 0.6, 0.2, 1, C[2])
        if i % 2 and R(t) > r * 0.45: leaf(t + 0.3, 0.8, 0.34, -1, C[0]); leaf(t + 0.34, 0.66, 0.24, -1, C[1])
    for t in np.linspace(0, 6.28, 7)[:-1]: p.oval(x + r * 0.17 * math.cos(t), y + r * 0.17 * math.sin(t), r * 0.11, r * 0.11, C[3])
    p.oval(x, y, r * 0.1, r * 0.1, C[2])
def beads(p, y, h, w, n, c, s, l):
    for i in range(n): x = w * (i + 0.5) / n; p.oval(x, y, w / n * 0.44, h, s); p.oval(x - 0.4, y - 0.5, w / n * 0.36, h * 0.8, c); p.oval(x - 0.8, y - 0.9, w / n * 0.16, h * 0.36, l)
OR = (0x9a7430, 0xd7ac50, 0xf3dc98, 0xe6c26c)


# ---------------------------------------------------------------- Riga Cathedral: its carved wood, its organ's gallery, its glass and white walls
OAK = (0x4e3a22, 0x8a6a3c, 0xb8935a, 0xdcbc80)
@cell(WARE, 'niches', 'x')
def niches():
    """A side of the pulpit: apostles carved in round niches, columns between them, a cornice and a foot."""
    w, h = 132, 104; p = Pic(w, h, OAK[1]); p.rect(0, 0, w, 5, OAK[3]); p.rect(0, 5, w, 7, OAK[0]); [p.rect(i * 6 + 1, 7, i * 6 + 4, 11, OAK[2]) for i in range(22)]; p.rect(0, 12, w, 13.4, OAK[0]); p.rect(0, 92, w, 93.2, OAK[0]); p.rect(0, 93.2, w, 98, OAK[2]); p.rect(0, 98, w, h, OAK[3])
    for i, x in enumerate((33, 99)):
        p.poly([(x + 21 * math.cos(t), 39 - 21 * math.sin(t)) for t in np.linspace(0, math.pi, 16)] + [(x - 21, 90), (x + 21, 90)], OAK[2]); p.poly([(x + 18 * math.cos(t), 40 - 18 * math.sin(t)) for t in np.linspace(0, math.pi, 16)] + [(x - 18, 89), (x + 18, 89)], 0x3a2a1a)
        for t in np.linspace(0.3, 2.84, 7): p.line([(x, 41), (x + 16 * math.cos(t), 40 - 16 * math.sin(t))], 0x6a4f2c, 1.2)
        cloak(p, x, 42, 86, 9, 11, OAK[2], 5, i); p.poly([(x - 9, 50), (x - 1, 42), (x + 10, 66), (x + 5, 72)], OAK[3]); p.oval(x, 35, 5, 6, OAK[2]); p.oval(x + 0.8, 34.4, 3.4, 4.4, OAK[3]); p.oval(x, 41, 3.8, 3.4, OAK[1]); p.rect(x - 14, 84.5, x + 14, 89, OAK[2])
        if i: p.line([(x - 12, 40), (x - 12, 84)], OAK[3], 1.6); p.line([(x - 15.5, 47), (x - 8.5, 47)], OAK[3], 1.6)
        else: p.rect(x + 6, 58, x + 13, 67, OAK[3])
    for x in (0, 66, 132): p.rect(x - 5.5, 17, x + 5.5, 88, OAK[2]); p.rect(x - 3.6, 21, x - 0.4, 84, OAK[3]); p.rect(x + 2.6, 21, x + 4.4, 84, OAK[1]); p.rect(x - 7, 14, x + 7, 19, OAK[3]); p.rect(x - 7, 85, x + 7, 91, OAK[3]); p.oval(x, 52, 4.5, 6, OAK[1]); p.oval(x, 51, 3, 4, OAK[3])
    p.soft(0.25); return p.mottle(0.08, 9, True)
TEAL, TEALD, TEALL = 0x4b8480, 0x2f5c5c, 0x79aaa2
@cell(WARE, 'gallery', 'x')
def gallery():
    """The front of the organ's galleries: arms in gilt frames on blue green panels, little columns between them, a painted rail and foot."""
    w, h = 152, 72; p = Pic(w, h, TEALD); p.rect(0, 0, w, 3, OR[1]); p.rect(0, 3, w, 9, TEAL); [p.poly([(x, 4), (x + 5, 8), (x + 10, 4)], OR[2]) for x in range(1, w, 12)]; p.rect(0, 9, w, 11, OR[0]); p.rect(0, 61, w, 63, OR[1]); p.rect(0, 63, w, 70, TEAL); [p.oval(x + 6, 66.5, 3.4, 1.7, OR[1]) for x in range(0, w, 12)]; p.rect(0, 70, w, h, OR[0])
    for i in range(3):
        x = 25.33 + 50.67 * i; p.rect(x - 19, 14, x + 19, 58, TEAL); p.line([(x - 19, 14), (x + 19, 14), (x + 19, 58), (x - 19, 58), (x - 19, 14)], OR[0], 1.2); O = [(x - 13, 20), (x - 6, 17), (x + 6, 17), (x + 13, 20), (x + 15, 36), (x + 13, 52), (x + 6, 56), (x - 6, 56), (x - 13, 52), (x - 15, 36)]; p.poly(O, 0x3a3230); p.line(O + O[:1], OR[2], 1.8)
        c, d = ((0xa8483f, OR[2]), (0xe9e2cc, 0xa8483f), (0x3f5f8c, OR[2]))[i]; p.poly([(x - 8, 25), (x + 8, 25), (x + 7, 42), (x, 50), (x - 7, 42)], c); p.poly([(x - 8, 34), (x, 28), (x + 8, 34), (x + 8, 38), (x, 32), (x - 8, 38)], d) if i % 2 else p.rect(x - 1.6, 26, x + 1.6, 47, d); p.oval(x, 22, 3.6, 2.6, OR[1])
        for z in (x + 25.33, x - 25.33): p.rect(z - 3.4, 12, z + 3.4, 60, OR[0]); p.rect(z - 2.2, 14, z + 0.8, 58, OR[2]); p.oval(z, 36, 4.2, 3, OR[1])
    p.soft(0.25); return p.mottle(0.07, 9, True)
@cell(WARE, 'quarry', 'y')
def quarry():
    """A light of the side aisles' windows: small clear diamonds in lead, a border of turquoise and orange glass."""
    w, h = 48, 96; p = Pic(w, h, 0xf2efe2); r = random.Random(5)
    def f(dx, dy):
        if dx: return
        for j in range(-1, 9):
            for i in range(-1, 5): x, y = 4 + i * 10 + (5 if j % 2 else 0), 6 + j * 12 + dy; q = random.Random(i * 31 + j % 8); p.poly([(x + 5, y - 12), (x + 10, y), (x + 5, y + 12), (x, y)], mix(0xf6f2e4, (0xdfeef0, 0xf3e6c8, 0xffffff)[q.randrange(3)], 0.7)); p.line([(x + 5, y - 12), (x + 10, y), (x + 5, y + 12), (x, y), (x + 5, y - 12)], 0x9a9a94, 0.7)
    p.tiled(f)
    for e in (0, w - 7):
        p.rect(e, 0, e + 7, h, 0x6a6f70)
        for j in range(12): p.rect(e + 0.7, j * 8 + 0.6, e + 6.3, j * 8 + 7.6, (0x8fd6d0, 0xf6c07a, 0x9adcd6, 0xe98a72)[j % 4])
    return p
@cell(WARE, 'retable')
def retable():
    """The altar's back: dark carved gables, gilt edges, the Lamb in the middle and the four who wrote about it."""
    w, h = 104, 104; D, M = 0x3f2a20, 0x5c3f2c; p = Pic(w, h, 0xd9d2c4); p.poly([(0, h), (0, 52), (8, 40), (16, 52), (22, 52), (22, 40), (34, 24), (52, 2), (70, 24), (82, 40), (82, 52), (88, 52), (96, 40), (104, 52), (104, h)], D)
    for x in (2, 14, 20, 84, 90, 102): p.rect(x - 1.4, 44, x + 1.4, h, OR[1]); p.poly([(x - 2.4, 45), (x, 36), (x + 2.4, 45)], OR[2])
    p.line([(24, 42), (52, 6), (80, 42)], OR[1], 2); [p.oval(24 + 28 * t, 42 - 36 * t - 2, 1.8, 1.8, OR[2]) for t in np.linspace(0, 1, 7)]; [p.oval(80 - 28 * t, 42 - 36 * t - 2, 1.8, 1.8, OR[2]) for t in np.linspace(0, 1, 7)]
    O = [(52, 18), (76, 52), (52, 88), (28, 52)]; p.poly(O, OR[0]); p.poly([(52, 22), (73, 52), (52, 84), (31, 52)], M); p.oval(52, 52, 15, 15, OR[1]); p.oval(52, 52, 13, 13, 0x7a5a30); p.oval(50, 54, 8, 5, 0xf0e6cc); p.oval(59, 48, 3.2, 3, 0xf0e6cc); p.line([(46, 58), (46, 63)], 0xf0e6cc, 1.4); p.line([(54, 58), (54, 63)], 0xf0e6cc, 1.4); p.line([(56, 64), (60, 38)], OR[2], 1.2); p.rect(56, 38, 66, 43, 0xf6eeda)
    for x, y in ((30, 78), (74, 78), (36, 32), (68, 32)): p.oval(x, y, 5.4, 5.4, OR[1]); p.oval(x, y, 4, 4, 0x7a5a30); p.oval(x, y - 1, 1.6, 2, OR[3]); p.oval(x, y + 2, 2.6, 1.6, OR[2])
    for x in (8, 96): p.poly([(x - 4, h - 4), (x - 4, 62), (x, 54), (x + 4, 62), (x + 4, h - 4)], 0x2a1c16); cloak(p, x, 68, 98, 2.8, 3.4, OR[1], 2, x); p.oval(x, 64, 2, 2.6, OR[2])
    p.rect(0, 92, w, 94, OR[1]); p.rect(22, 94, 82, h, M); [p.rect(24 + i * 6, 96, 28 + i * 6, 102, OR[0]) for i in range(10)]; p.soft(0.2); return p.mottle(0.07, 8)
@cell(WARE, 'carve', 'x')
def carve():
    """Dark wood carved with gilt leaves: the frames of the memorials, the crests of the stalls."""
    w, h = 120, 40; p = Pic(w, h, 0x4a3426); p.rect(0, 0, w, 3, OR[1]); p.rect(0, 37, w, 40, OR[1])
    for x0 in (0, 60):
        for g in (-1, 1): acanthus(p, x0 + 30 + g * 14, 20, 12, g, g, (0x2c1e16, OR[0], OR[2], OR[1]), k=3)
        p.oval(x0 + 60, 20, 4, 6, OR[1]); p.oval(x0, 20, 4, 6, OR[1])
    p.soft(0.25); return p.mottle(0.06, 9, True)
@cell(WARE, 'blocks', 'xy')
def blocks():
    """A white wall marked out as big blocks of stone, the brush's streaks in it."""
    p = Pic(96, 80, 0xf4f0e6); J = 0xd6cfc2
    for j in range(4): p.rect(0, j * 20 + 19, 96, j * 20 + 19.9, J); [p.rect(x, j * 20, x + 0.8, j * 20 + 19, J) for x in ((24, 72) if j % 2 else (0, 48))]
    return p.mottle(0.035, 14, True)


# ---------------------------------------------------------------- the National Opera's hall: its boxes, its ceiling, the wall round its stage
@cell(ART, 'parapet', 'x')
def parapet():
    """The rings' fronts: gilt figures, vases and garlands in relief on ivory, a green field between two of them."""
    w, h = 232, 96; p = Pic(w, h, 0xefe7d2); p.rect(0, 0, w, 12, 0xd2a648); beads(p, 6, 5, w, 24, OR[1], OR[0], OR[2]); p.rect(0, 12, w, 15, 0xf7f1e2); p.rect(0, 80, w, 83, 0xb8944c); p.rect(0, 83, w, 96, 0xd2a648); beads(p, 89.5, 4, w, 30, OR[1], OR[0], OR[2])
    for x0 in (0, 116):
        p.rect(x0 + 5, 19, x0 + 111, 77, 0xc9a254); p.rect(x0 + 6.5, 20.5, x0 + 109.5, 75.5, 0xb9c7b2 if x0 else 0xf4eedf); m = x0 + 58
        for g in (-1, 1): acanthus(p, m + g * 33, 48, 17, g, 1 if g > 0 else -1, OR, k=4.2)
        if x0: p.poly([(m - 9, 30), (m + 9, 30), (m + 6, 44), (m + 11, 54), (m + 4, 66), (m + 7, 73), (m - 7, 73), (m - 4, 66), (m - 11, 54), (m - 6, 44)], OR[0]); p.poly([(m - 7, 31), (m + 6, 31), (m + 4, 44), (m + 8, 54), (m + 2, 65), (m - 3, 65), (m - 9, 54), (m - 5, 44)], OR[1]); p.oval(m, 27, 7, 5, OR[2]); p.oval(m - 5, 25, 4, 4, OR[1]); p.oval(m + 5, 25, 4, 4, OR[1])
        else:                                                                  # (a lyre in a garland)
            for d, c, z in ((1.3, OR[0], 3.6), (0, OR[1], 3.2)):
                for e in (-1, 1): p.line([(m + d + e * (4 + 9 * math.sin(a * 2.9)) , 70 + d - 40 * a) for a in np.linspace(0, 1, 12)], c, z); p.oval(m + d + e * 8, 29 + d, 3.4, 3.4, c)
                p.line([(m - 9 + d, 34 + d), (m + 9 + d, 34 + d)], c, z); p.oval(m + d, 69 + d, 9, 4, c)
            for e in (-4, 0, 4): p.line([(m + e, 35), (m + e, 66)], OR[1], 1)
            p.oval(m, 26, 3, 3, OR[2]); p.oval(m, 68, 4, 1.6, OR[2])
        for x in (x0 + 2, x0 + 114): p.oval(x, 48, 1.8, 24, 0xd9b45a)
    p.soft(0.3); return p.mottle(0.05, 14, True)
RB = (0xc8a48c, 0xb98a70, 0xd9b8a0, 0xa8705c)
@cell(ART, 'scroll')
def scroll_():
    """A field of the ceiling: rosy brown arabesques on ivory, a green edge."""
    w, h = 232, 96; p = Pic(w, h, 0xb4c0a8); p.rect(5, 5, w - 5, h - 5, 0xcfa85a); p.rect(7, 7, w - 7, h - 7, 0xf3ecd9)
    for g in (-1, 1):
        acanthus(p, 116 + g * 42, 48, 27, g, g, RB, k=3.4); acanthus(p, 116 + g * 88, 48, 17, g, -g, RB, k=2.8); p.line([(116 + g * 4, 48), (116 + g * 18, 40)], RB[1], 3)
        for y in (20, 76): p.oval(116 + g * 66, y, 4, 4, 0xa8705c); p.oval(116 + g * 66, y, 1.8, 1.8, 0xe6c26c)
    p.poly([(116 + 13 * math.sin(a * 6.283) * (1 - 0.3 * math.cos(a * 6.283)), 48 - 27 * math.cos(a * 6.283)) for a in np.linspace(0, 1, 30)], RB[1]); p.oval(116, 47, 7, 10, 0xe6c26c); p.oval(116, 47, 4, 6.5, 0xb4c0a8); p.soft(0.3); return p.mottle(0.05, 14)
@cell(ART, 'grotesk', 'y')
def grotesk():
    """The wall beside the stage: brown gold leaves climbing on white."""
    w, h = 72, 112; p = Pic(w, h, 0xf3eee0); C = (0xc4a878, 0xa87c40, 0xcfa25a, 0xb98a3e)
    def f(dx, dy):
        if dx: return
        p.line([(36, dy), (36, 112 + dy)], C[1], 2.4)
        for g in (-1, 1): acanthus(p, 36 + g * 16, 30 + dy, 13, -g, 1, C, k=3); acanthus(p, 36 + g * 15, 88 + dy, 11, -g, -1, C, k=2.8)
        for y, r in ((8, 8), (59, 10)): [p.oval(36 + r * 0.62 * math.cos(a * 1.0472), y + dy + r * 0.62 * math.sin(a * 1.0472), r * 0.42, r * 0.42, C[a % 2]) for a in range(6)]; p.oval(36, y + dy, r * 0.5, r * 0.5, 0xe6c26c)
    p.tiled(f); p.rect(0, 0, 3, h, 0xcfa85a); p.rect(w - 3, 0, w, h, 0xcfa85a); p.soft(0.3); return p.mottle(0.05, 12, True)
@cell(ART, 'medal')
def medal():
    """A head from the side in a gilt ring on pale green."""
    p = Pic(80, 80, 0xb4c0a8); p.rect(2, 2, 78, 78, 0xcfa85a); p.rect(4.5, 4.5, 75.5, 75.5, 0xeee6d0); p.oval(40, 40, 33, 33, 0xb8904a); p.oval(39.4, 39.4, 31, 31, 0xe9cf8c); p.oval(40, 40, 27, 27, 0xc9ac74); c = 0xead8ac
    p.poly([(30, 62), (34, 50), (30, 42), (29, 30), (35, 22), (45, 20), (51, 25), (52, 32), (56, 39), (52, 41), (53, 46), (50, 51), (44, 52), (45, 57), (54, 63), (40, 67)], 0x9a7a44); p.poly([(29, 61), (33, 49), (29, 41), (28, 29), (34, 21), (44, 19), (50, 24), (51, 31), (55, 38), (51, 40), (52, 45), (49, 50), (43, 51), (44, 56), (53, 62), (39, 66)], c)
    for t in range(9): p.oval(30 + t * 2.2, 27 - 5 * math.sin(t / 8 * 3.0) + t * 0.2, 2.8, 2.8, 0xc3a060)
    p.oval(47, 32, 1.2, 0.9, 0x8a6a3c); p.soft(0.3); return p.mottle(0.05, 10)
@cell(ART, 'egg', 'x')
def egg():
    """A gilt moulding of leaves and beads (the frame of the stage, the ceiling's fields)."""
    p = Pic(96, 28, 0xc79a40); beads(p, 3.5, 3, 96, 16, OR[2], OR[0], 0xfdf0c4)
    for i in range(-1, 9): x = 12 * i; p.poly([(x, 25), (x + 6, 8), (x + 12, 25), (x + 6, 21)], OR[0]); p.poly([(x + 1, 23.5), (x + 6, 8.5), (x + 8, 19)], OR[2]); p.poly([(x + 6, 8.5), (x + 11, 23.5), (x + 7, 20)], OR[1])
    p.rect(0, 26, 96, 28, OR[0]); return p


# ---------------------------------------------------------------- St Peter's
OK_ = (0x3a2418, 0x5e3b26, 0x7d5236, 0x9a6a45)
@cell(WARE, 'rood')
def rood():
    """The middle of the oak altar: a pale panel under a pointed gable, a dark cross with lobed ends on it."""
    w, h = 72, 112; p = Pic(w, h, OK_[1])
    for x in (4, 10, 62, 68): p.rect(x - 2.2, 30, x + 2.2, h, OK_[2]); p.rect(x + 1.2, 30, x + 2.2, h, OK_[0])
    p.poly([(12, h), (12, 44), (36, 4), (60, 44), (60, h)], OK_[0]); a = [(15, h - 14)] + [(36 - 21 * math.cos(t), 47 - 25 * math.sin(t) ** 0.9) for t in np.linspace(0, math.pi, 17)] + [(57, h - 14)]; p.poly(a, 0xb0793f); p.line(a, OK_[3], 1.8)
    for t in np.linspace(0, 1, 8): [p.oval(36 + e * (24 - 24 * t) , 42 - 38 * t, 2.6, 2.6, OK_[3]) for e in (-1, 1)]
    for y in (40, 58, 76): p.line([(18, y + 6), (54, y + 6)], 0x9c6832, 0.7)
    C = 0x33201a; p.rect(33.4, 34, 38.6, 88, C); p.rect(22, 48, 50, 53, C)
    for x, y in ((36, 33), (36, 90), (21, 50.5), (51, 50.5)): [p.oval(x + dx, y + dy, 3, 3, C) for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0))]
    p.oval(36, 50.5, 5, 5, C); p.oval(36, 50.5, 2, 2, OK_[3]); p.rect(0, h - 13, w, h, OK_[2]); [p.rect(3 + i * 8, h - 10.5, 9 + i * 8, h - 2, OK_[1]) for i in range(9)]; p.soft(0.2); return p.mottle(0.08, 9)
@cell(WARE, 'tracery')
def tracery():
    """A wing of it: two narrow arches with a rose over them, a small figure under each, all cut through dark oak."""
    w, h = 56, 112; p = Pic(w, h, OK_[1]); p.rect(0, 0, 3, h, OK_[2]); p.rect(w - 3, 0, w, h, OK_[2]); p.poly([(5, h - 16), (5, 34), (28, 8), (51, 34), (51, h - 16)], OK_[0])
    for x in (17, 39):
        p.poly([(x - 9, h - 16)] + [(x - 9 * math.cos(t), 52 - 15 * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(x + 9, h - 16)], 0x24150f); p.line([(x - 9, h - 16)] + [(x - 9 * math.cos(t), 52 - 15 * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(x + 9, h - 16)], OK_[3], 1.8); cloak(p, x, 64, 90, 3.6, 4.6, OK_[3], 3, x); p.oval(x, 59.5, 2.8, 3.4, OK_[3]); p.rect(x - 7, 91, x + 7, h - 16, OK_[2])
    p.oval(28, 30, 9.4, 9.4, OK_[3]); p.oval(28, 30, 7.8, 7.8, 0x24150f); [p.oval(28 + 3.9 * math.cos(a * 1.5708), 30 + 3.9 * math.sin(a * 1.5708), 2.7, 2.7, OK_[2], 0x24150f, 0.8) for a in range(4)]
    for t in np.linspace(0, 1, 7): [p.oval(28 + e * (24 - 24 * t), 33 - 28 * t, 2.4, 2.4, OK_[3]) for e in (-1, 1)]
    p.rect(0, h - 15, w, h, OK_[2]); [p.rect(3 + i * 9, h - 12, 9 + i * 9, h - 2, OK_[1]) for i in range(6)]; p.soft(0.2); return p.mottle(0.08, 9)
@cell(WARE, 'stone')
def stone_():
    """A grave stone set in the wall: worn letters round a coat of arms."""
    w, h = 56, 84; p = Pic(w, h, 0xb5aea2); p.rect(3, 3, w - 3, h - 3, 0xa39b8f); p.rect(4.5, 4.5, w - 4.5, h - 4.5, 0xbbb4a8)
    for i in range(6): y = 11 + i * 4.6; p.line([(9, y), (47 - (i * 7) % 11, y)], 0x8c8478, 1.1)
    p.poly([(18, 42), (38, 42), (38, 56), (28, 66), (18, 56)], 0x968e82); p.poly([(20, 44), (36, 44), (36, 55), (28, 63), (20, 55)], 0xc4bdb0); p.line([(20, 47), (28, 55), (36, 47)], 0x968e82, 2.4); [p.oval(28 + e * 13, 52, 4, 8, None, 0x968e82, 1.4) for e in (-1, 1)]
    for i in range(2): y = 71 + i * 5; p.line([(12, y), (44, y)], 0x8c8478, 1.1)
    p.soft(0.3); return p.mottle(0.12, 12)


# ---------------------------------------------------------------- the market and the station
def slab(p, x, y, a, b, turn, c, r, fat=None):
    """A cut of something on a tray: an uneven outline with its shade under it; fat: the colour of its rim and its grain."""
    P = [(a * (0.88 + 0.2 * r.random()) * math.cos(t), b * (0.86 + 0.24 * r.random()) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]]; T = lambda k=1.0, e=0.0: [(x + e * 0.6 + k * (u * math.cos(turn) - v * math.sin(turn)), y + e + k * (u * math.sin(turn) + v * math.cos(turn))) for u, v in P]
    p.poly(T(1.06, 0.9), dk(c, 0.42)); p.poly(T(), fat if fat is not None else c); p.poly(T(0.84), c)
    if fat is not None:
        for _ in range(3): u, w = r.uniform(-0.5, 0.5) * a, r.uniform(-0.5, 0.5) * b; p.line([(x + (u - a * 0.2) * math.cos(turn) - w * math.sin(turn), y + (u - a * 0.2) * math.sin(turn) + w * math.cos(turn)), (x + (u + a * 0.22) * math.cos(turn) - (w + 0.8) * math.sin(turn), y + (u + a * 0.22) * math.sin(turn) + (w + 0.8) * math.cos(turn))], mix(c, fat, 0.55), 0.5)
    else: p.oval(x - a * 0.25, y - b * 0.35, a * 0.4, b * 0.22, mix(c, 0xffffff, 0.35))
def rod(p, x, y, a, b, turn, c):
    """Something long and round: a sausage, a loaf, a cucumber."""
    d = (math.cos(turn) * a, math.sin(turn) * a)
    for e, w, q in ((0.8, 2.15, dk(c, 0.42)), (0, 2.0, c), (-b * 0.35, 0.6, mix(c, 0xffffff, 0.38))): p.line([(x - d[0], y - d[1] + e), (x + d[0], y + d[1] + e)], q, b * w); [p.oval(x + z * d[0], y + z * d[1] + e, b * w / 2, b * w / 2, q) for z in (-1, 1)]
def swimmer(p, x, y, a, turn, c, belly=0xe9eef0):
    """A fish on its side."""
    X = lambda u, v: (x + a * (u * math.cos(turn) - v * math.sin(turn)), y + a * (u * math.sin(turn) + v * math.cos(turn))); O = lambda k, e=0.0: [X(k * math.cos(t), e + 0.24 * k * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
    p.poly([(q[0] + 0.5, q[1] + 1.1) for q in O(1.04)], 0x7f929c); p.poly([X(-0.86, 0), X(-1.28, -0.22), X(-1.18, 0), X(-1.28, 0.22)], dk(c, 0.75)); p.poly(O(1.0), belly); p.poly([X(math.cos(t), 0.24 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 9)] + [X(0.9, 0.03), X(-0.9, 0.03)], c); p.line([X(-0.8, 0.02), X(0.6, 0.0)], mix(c, 0xffffff, 0.5), 0.6); p.oval(*X(0.76, -0.04), 0.9, 0.9, 0x20262b)
def tag(p, x, y, r, w=9):
    p.rect(x - w / 2 + 0.6, y - 5.2, x + w / 2 + 0.6, y + 0.9, 0x5a5552); p.rect(x - w / 2, y - 6, x + w / 2, y, (0xffffff, 0xfff3b0, 0xffffff)[r.randrange(3)]); p.rect(x - w / 2 + 1.2, y - 5, x + w / 2 - 2.6, y - 4, 0x555a66); p.rect(x - w / 2 + 1.2, y - 3.2, x + 1.2, y - 1, 0xb5333a)
def case_(name, bed, kinds, seed, w=160, h=60):
    """A stretch of a glass counter as one looks down into it: steel trays side by side, a card with its price stuck in each."""
    @cell(ART, name, 'x')
    def go():
        p = Pic(w, h, bed); r = random.Random(seed); n = len(kinds); q = w / n
        for i, f in enumerate(kinds):
            x0, x1 = i * q + 1.2, (i + 1) * q - 1.2; g = f(None, 0, 0, 0, 0, r) or 0xf3f1ec; p.rect(x0 - 0.8, 1.2, x1 + 0.8, h - 1.2, 0x8e969a); p.rect(x0, 2, x1, h - 2, 0xd6dbdd); p.rect(x0 + 1.4, 3.4, x1 - 1.4, h - 3.4, g); p.rect(x0 + 1.4, 3.4, x1 - 1.4, 5.2, dk(g, 0.72)); big = Pic(w, h); big.im = p.im.copy(); big.d = ImageDraw.Draw(big.im); f(big, x0 + 1.4, 5, x1 - 1.4, h - 3.4, r)
            m = Image.new('L', p.im.size, 0); ImageDraw.Draw(m).rectangle([(x0 + 1.4) * Z, 3.4 * Z, (x1 - 1.4) * Z, (h - 3.4) * Z], 255); p.im.paste(big.im, (0, 0), m); p.d = ImageDraw.Draw(p.im); tag(p, (x0 + x1) / 2 + r.uniform(-2, 2), h * 0.52 + r.uniform(-3, 3), r)
        return p
def cuts(c, fat, a, b, ground=0xf1eeea):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return ground
        for j in range(int((y1 - y0) / (b * 1.25)) + 1):
            for i in range(int((x1 - x0) / (a * 1.5)) + 2): slab(p, x0 + (i + 0.5 * (j % 2)) * a * 1.5 + r.uniform(-1, 1), y0 + (j + 0.4) * b * 1.25 + r.uniform(-0.8, 0.8), a, b, r.uniform(-0.35, 0.35), tuple(round(v * r.uniform(0.93, 1.07)) for v in rgb(c)), r, fat)
    return f
def rods(c, a, b, ground=0xf1eeea, slope=0.12):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return ground
        for j in range(int((y1 - y0) / (b * 1.7)) + 1):
            for i in range(int((x1 - x0) / (a * 2.2)) + 2): rod(p, x0 + (i + 0.35 * (j % 3)) * a * 2.25, y0 + (j + 0.6) * b * 1.7, a, b, slope + r.uniform(-0.08, 0.08), tuple(round(v * r.uniform(0.9, 1.08)) for v in rgb(c)))
    return f
def mince(c):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return dk(c, 0.7)
        for _ in range(260): x, y = r.uniform(x0, x1), r.uniform(y0, y1); a = r.uniform(0, 3.1); p.line([(x, y), (x + 2.6 * math.cos(a), y + 2 * math.sin(a))], mix(dk(c, r.uniform(0.75, 1.12)), 0xf3d8d2, r.random() * 0.35), 1.5)
    return f
def shoal(cols, a, slope=1.1, ice=True):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return 0xdfe9ee
        for _ in range(150 if ice else 0): x, y = r.uniform(x0, x1), r.uniform(y0, y1); q = r.uniform(0.8, 2.2); p.poly([(x - q, y), (x, y - q * 0.8), (x + q, y + 0.3), (x + 0.2, y + q)], (0xffffff, 0xc4d5df, 0xeef5f8)[r.randrange(3)])
        for i in range(int((x1 - x0) / (a * 0.5)) + 2):
            for j in range(int((y1 - y0) / (a * 1.7)) + 1): swimmer(p, x0 + (i + 0.5 * (j % 2)) * a * 0.62, y0 + (j + 0.55) * a * 1.75, a, slope + r.uniform(-0.09, 0.09), cols[r.randrange(len(cols))])
    return f
def fillets(c, line):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return 0xe3ebee
        for j in range(3):
            y = y0 + (y1 - y0) * (j + 0.5) / 3; p.poly([(x0 + 1, y - 6), (x1 - 4, y - 7), (x1 - 1, y), (x1 - 5, y + 7), (x0 + 1, y + 5)], dk(c, 0.45)); p.poly([(x0 + 1, y - 7), (x1 - 4, y - 8), (x1 - 1, y - 1), (x1 - 5, y + 6), (x0 + 1, y + 4)], c)
            for i in range(int((x1 - x0) / 3.2)): x = x0 + 2 + i * 3.2; p.line([(x, y - 6.4), (x + 2.6, y - 1.4), (x, y + 3.6)], line, 0.7)
    return f
def rounds(cols, a, rind=0xc98f4a, ground=0xefe6d4, holes=False):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return ground
        for j in range(int((y1 - y0) / (a * 1.5)) + 1):
            for i in range(int((x1 - x0) / (a * 2.1)) + 1):
                x, y, c = x0 + (i + 0.55 + 0.4 * (j % 2)) * a * 2.1, y0 + (j + 0.6) * a * 1.5, cols[r.randrange(len(cols))]; p.oval(x + 0.4, y + a * 0.42, a * 1.02, a * 0.78, dk(rind, 0.5)); p.oval(x, y + a * 0.3, a, a * 0.75, rind); p.oval(x, y, a, a * 0.75, dk(c, 0.92)); p.oval(x, y, a * 0.93, a * 0.68, c)
                if holes or r.random() < 0.4: t = r.uniform(0, 5); p.poly([(x, y), (x + a * math.cos(t), y + 0.75 * a * math.sin(t)), (x + a * math.cos(t + 0.8), y + 0.75 * a * math.sin(t + 0.8))], dk(c, 0.6)); [p.oval(x + r.uniform(-0.5, 0.5) * a, y + r.uniform(-0.35, 0.35) * a, 0.7, 0.5, dk(c, 0.8)) for _ in range(4 if holes else 0)]
    return f
def blocks_(cols, w, h, ground=0xf3efe6, top=0.4):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return ground
        for j in range(int((y1 - y0) / (h * 1.12)) + 1):
            for i in range(int((x1 - x0) / (w * 1.1)) + 1): x, y, c = x0 + i * w * 1.1 + r.uniform(0, 1), y0 + j * h * 1.12, cols[r.randrange(len(cols))]; p.rect(x + 0.6, y + 0.8, x + w + 0.6, y + h + 0.8, dk(c, 0.5)); p.rect(x, y, x + w, y + h, dk(c, 0.86)); p.rect(x, y, x + w, y + h * top, mix(c, 0xffffff, 0.2)); p.rect(x + w * 0.2, y + h * (top + 0.15), x + w * 0.75, y + h * 0.85, mix(c, 0xffffff, 0.55))
    return f
def bowls(cols, a=9.0, ground=0xe9e4dc):
    def f(p, x0, y0, x1, y1, r):
        if p is None: return ground
        for j in range(3):
            for i in range(int((x1 - x0) / (a * 2)) + 1):
                x, y, c = x0 + (i + 0.6) * a * 2.05, y0 + (j + 0.55) * a * 2.0, cols[(i + j * 2) % len(cols)]; p.oval(x + 0.6, y + 1.4, a, a * 0.92, 0x8d8780); p.oval(x, y, a, a * 0.92, 0xffffff); p.oval(x, y, a * 0.82, a * 0.74, dk(c, 0.7))
                for _ in range(26): t, q = r.uniform(0, 6.3), a * 0.7 * math.sqrt(r.random()); d = dk(cols[r.randrange(len(cols))] if r.random() < 0.3 else c, r.uniform(0.8, 1.2)); p.oval(x + q * math.cos(t), y + 0.9 * q * math.sin(t), 1.5, 1.2, d)
    return f
case_('casemeat', 0x9aa1a5, (cuts(0xb5443f, 0xf0d6cc, 7.5, 4.6), rods(0xa5503c, 6.5, 2.3), cuts(0xd8877e, 0xf3e0d8, 6.2, 4.4), mince(0xc25a50), cuts(0x9c3030, 0xe6b9ae, 8.5, 5.4), rods(0x7c3a2c, 9.5, 2.9, 0xe9e2da, 0.02)), 5)
case_('casefish', 0xb9c8d0, (shoal((0x5f7482, 0x7a8f9c), 8.5), fillets(0xe58a5e, 0xf6cdb4), shoal((0xb0843f, 0xc29a55), 6.0, 1.45, False), shoal((0x8a8f6a, 0x6f7a62), 10.5, 0.95), fillets(0xe9dccf, 0xffffff), shoal((0x4d6470, 0x8ba0aa), 5.2, 1.2)), 6)
case_('casecheese', 0xc9c2b4, (rounds((0xf0cf74, 0xf4dc98), 6.4), blocks_((0xf6efd8, 0xfaf6ea), 11, 9), rounds((0xf7f0dc, 0xf2e4bc), 5.0, 0xe9dcc0), rounds((0xeec25e, 0xf0cf74), 9.0, 0xb8703c, holes=True), blocks_((0xe9b94e, 0xf0d58a, 0xc98a4a), 9, 11), bowls((0xfaf7f0, 0xf6f1e4), 9.5)), 7)
case_('casedeli', 0xb8b0a6, (bowls((0x7fa856, 0xd9563f, 0xf0e2c0)), blocks_((0xd19a55, 0xc4823f, 0xdfb274), 10, 7, 0xefe6d8, 0.6), bowls((0xe0a03c, 0x9a4a5a, 0x6f9a5a)), rounds((0xd9a45c, 0xe6bc7a), 5.4, 0x9a6233), cuts(0xc97a4a, 0x8f4a2a, 6.4, 4.4), bowls((0xf0ead8, 0xe58aa0, 0x8fb06a))), 8)
@cell(ART, 'back', 'x')
def back():
    """The wall behind a butcher: white tiles, a steel rail, sausages in bunches and hams on their hooks."""
    p = Pic(160, 72, 0xe9e7e1); r = random.Random(14)
    for i in range(17): p.rect(i * 10 - 0.35, 0, i * 10 + 0.35, 72, 0xcfccc4)
    for j in range(8): p.rect(0, j * 10 - 0.35, 160, j * 10 + 0.35, 0xcfccc4)
    p.rect(0, 10, 160, 12.4, 0x8d959a); p.rect(0, 10, 160, 10.9, 0xd9dfe2); x = 6
    for i in range(12):
        k = (0, 1, 0, 2, 0, 0, 1, 2, 0, 1, 0, 0)[i]; x = 7 + i * 13.3; c = (0x9a3f30, 0xb35f46, 0x7a3024, 0xc27a52)[r.randrange(4)]; p.line([(x, 11), (x, 16)], 0x6c7276, 0.9)
        if k == 0:
            for e in (-1, 1):
                for q in range(3): y = 18 + q * 11 + r.uniform(0, 2); rod(p, x + e * (2.6 + 0.5 * q), y + 4, 4.6, 1.9, 1.571 + e * 0.1, c)
        elif k == 1: slab(p, x, 30, 13, 6.4, 1.571, 0xb06a48, r, 0xe0b48a); p.rect(x - 1.4, 15, x + 1.4, 20, 0xe9dcc8)
        else: rod(p, x, 33, 14, 3.4, 1.571, 0x6f2f26); [p.line([(x - 3.6, 22 + 5 * q), (x + 3.6, 23.4 + 5 * q)], 0xd9c7b0, 0.7) for q in range(5)]
    p.rect(0, 62, 160, 72, 0xc7ccd0); p.rect(0, 62, 160, 63, 0xf3f5f6); return p
@cell(ART, 'aquarium')
def aquarium():
    p = Pic(128, 64, 0x6fa6b8); r = random.Random(9); p.grad([(0, 0xbfe3e6), (0.15, 0x7fb9c6), (0.8, 0x4a8296), (1, 0x3c6673)])
    for _ in range(40): x = r.uniform(0, 128); p.oval(x, r.uniform(54, 64), 3, 2, (0x8a8a72, 0x6f7462, 0xa39c82)[r.randrange(3)])
    for i in range(13): swimmer(p, r.uniform(10, 118), r.uniform(18, 54), r.uniform(8, 14), (0 if i % 3 else math.pi) + r.uniform(-0.15, 0.15), (0x5f6a52, 0x7a6f4a, 0x59646a)[i % 3], 0xc9c7a4)
    for _ in range(50): x = r.choice((22, 24, 96, 98)) + r.uniform(-2, 2); p.oval(x, r.uniform(4, 58), 0.7, 0.7, 0xe3f4f6)
    p.rect(0, 0, 128, 4, 0xe9f7f8); return p
def menu(i):
    p = Pic(60, 84, 0x2e3436); p.rect(0, 0, 60, 84, 0x6a4a34); p.rect(3, 3, 57, 81, 0x2f3638); r = random.Random(30 + i); p.text(30, 12, ('Pusdienas', 'Kafija', 'Uzkodas')[i], (0xf6d58a, 0xf0b0a0, 0xa9d8c0)[i], 9.5); p.line([(12, 19), (48, 19)], 0xd9d4c8, 0.7)
    for n, (t, c) in enumerate((('zupa', '4,20'), ('zivs', '8,90'), ('salāti', '5,50'), ('pīrāgi', '1,40'), ('kūka', '3,60'), ('tēja', '2,00'))) if i != 1 else enumerate((('melnā', '2,20'), ('latte', '3,40'), ('kakao', '3,20'), ('tēja', '2,00'), ('sula', '2,80'), ('kūka', '3,60'))): p.text(8, 27 + n * 9, t, 0xe9e6de, 7, SANS, 'l'); p.text(45, 27 + n * 9, c, 0xf6d58a, 7, SANS)
    return p
for i in range(3): cell(WARE, f'menu{i}')(lambda i=i: menu(i))
@cell(ART, 'terrazzo', 'xy')
def terrazzo():
    """Poured stone in slabs of a metre and a half, chips in it."""
    p = Pic(96, 96, 0xd2cabd); r = random.Random(21); T = [(r.uniform(0, 96), r.uniform(0, 96), r.uniform(0.5, 1.3), (0xb1a596, 0xe9e2d6, 0x9c9286, 0xc2a48c, 0xf3eee4)[r.randrange(5)]) for _ in range(620)]
    p.tiled(lambda dx, dy: [p.oval(x + dx, y + dy, s, s * 0.8, c) for x, y, s, c in T if -3 < x + dx < 99 and -3 < y + dy < 99])
    for a in (0, 48): p.rect(a, 0, a + 0.8, 96, 0x9a9084); p.rect(0, a, 96, a + 0.8, 0x9a9084)
    return p.mottle(0.05, 24, True)
@cell(WARE, 'ways')
def ways_():
    """The market's hanging sign: slate blue, white frames, what lies which way."""
    p = Pic(120, 60, 0x43505f); p.rect(1, 1, 119, 59, 0xe3e6e6); p.rect(2.4, 2.4, 117.6, 57.6, 0x43505f)
    for i, (t, c, e) in enumerate((('KONTROLSVARI', None, 1), ('VETERINĀRS', 0xc07a45, -1), ('ADMINISTRĀCIJA', 0xc07a45, -1))):
        y = 11.5 + i * 18.4; p.rect(5, y - 7.6, 115, y + 7.6, 0xd9dedf); p.rect(6, y - 6.6, 114, y + 6.6, 0x43505f); p.text(20 if c else 12, y, t, 0xf1f3f2, 7.6, SERIF, 'l'); c and p.rect(9, y - 4, 17, y + 4, c); p.poly([(104 + 4 * e * -1, y), (104 + 3 * e, y - 4), (104 + 3 * e, y + 4)] if e < 0 else [(108, y + 3), (100, y + 3), (104, y - 4)], 0xf1f3f2)
    return p
@cell(ART, 'magazines', 'x')
def magazines():
    """A kiosk's rack: covers in rows, one over another."""
    p = Pic(144, 72, 0x5a5148); r = random.Random(17)
    for j in range(4):
        y = 18 * (j + 1); x = 1
        while x < 143:
            w = r.uniform(9, 12); w = min(w, 143 - x); a, b = [(0xd9564a, 0x3f6f9c, 0xf0c050, 0x5f9a7a, 0xe9e2d6, 0x8a5a94, 0xe58fa0, 0x2f3f55, 0xf3a65a)[r.randrange(9)] for _ in range(2)]; p.rect(x, y - 16.5, x + w - 0.8, y - 1, a); p.rect(x + 0.8, y - 15.6, x + w * 0.8, y - 12.4, mix(a, 0xffffff, 0.75)); t = r.randrange(3)
            if t == 0: p.oval(x + w / 2, y - 7, 2.8, 3.4, mix(b, 0xffffff, 0.3)); p.rect(x + w / 2 - 3.6, y - 4, x + w / 2 + 3.6, y - 1, b)
            elif t == 1: p.rect(x + 1, y - 11.4, x + w - 1.8, y - 4, b); p.poly([(x + 1, y - 4), (x + w * 0.4, y - 9), (x + w - 1.8, y - 4)], mix(b, 0, 0.35))
            else: p.oval(x + w / 2, y - 7, 3.6, 3.6, b)
            [p.rect(x + 1, y - 3.4 + 1.3 * q, x + w * r.uniform(0.4, 0.75), y - 2.8 + 1.3 * q, mix(a, 0xffffff if sum(rgb(a)) < 420 else 0, 0.6)) for q in range(1 if t == 0 else 2)]; x += w
        p.rect(0, y - 1.2, 144, y, 0xc9c2b6)
    return p
@cell(WARE, 'crazy', 'xy')
def crazy():
    """The ticket hall's floor: broken red brown stones laid as they came, thin pale joints between them."""
    S = 96 * Z; r = np.random.default_rng(12); n = 7; P = np.array([((i + 0.5 + r.uniform(-0.42, 0.42)) * S / n, (j + 0.5 + r.uniform(-0.42, 0.42)) * S / n) for i in range(n) for j in range(n)]); C = np.array([mix((0x86615a, 0x7a564f, 0x916d62, 0x6f5049, 0x9a7a6c)[r.integers(5)], 0x8c8078, r.uniform(0, 0.4)) for _ in P], np.float32)
    y, x = np.mgrid[0:S, 0:S].astype(np.float32); a = np.full((S, S), 1e9, np.float32); b = a.copy(); k = np.zeros((S, S), np.int16)
    for m, (u, v) in enumerate(P):
        dx = np.abs(x - u); dy = np.abs(y - v); d = np.hypot(np.minimum(dx, S - dx), np.minimum(dy, S - dy)); near = d < a; b = np.where(near, a, np.minimum(b, d)); k = np.where(near, m, k); a = np.where(near, d, a)
    e = np.clip((b - a - 3.0) / 5.0, 0, 1)[..., None]; q = C[k] * e + np.array(rgb(0xb3a79c), np.float32) * (1 - e); p = Pic(96, 96); p.im = Image.fromarray(q.astype(np.uint8)); p.d = ImageDraw.Draw(p.im); return p.mottle(0.12, 9, True)
@cell(WARE, 'marble', 'xy')
def marble():
    """Pale grey marble in slabs, clouds and thin veins in it."""
    p = Pic(128, 64, 0xe0dfdb)
    def f(dx, dy):
        q = random.Random(6)
        for i in range(15):
            x, y, a = q.uniform(0, 128), q.uniform(0, 64), q.uniform(0.5, 1.1); L = [(x, y)]
            for _ in range(q.randrange(4, 11)): a += q.uniform(-0.5, 0.5); x += 5 * math.cos(a); y += 5 * math.sin(a); L.append((x, y))
            p.line([(u + dx, v + dy) for u, v in L], mix(0xe0dfdb, 0x8f9298, q.uniform(0.15, 0.6)), q.uniform(0.4, 1.8))
    p.tiled(f); p.soft(0.5); p.mottle(0.09, 26, True); p.d = ImageDraw.Draw(p.im); [p.rect(a, 0, a + 0.7, 64, 0xb9b8b4) for a in (0, 64)]; p.rect(0, 0, 128, 0.7, 0xb9b8b4); return p
@cell(WARE, 'signs')
def signs():
    """The blue band over the way to the platforms: white pictures of what lies that way."""
    p = Pic(280, 22, 0x1f3566); W = 0xf2f4f8; x = 10
    def box_(c=W): p.rect(x - 7, 4, x + 7, 18, c)
    for t in 'atbsk1ltwcp2a':
        if t == 'a': p.poly([(x - 6, 11), (x, 5), (x, 9), (x + 6, 9), (x + 6, 13), (x, 13), (x, 17)], W)
        elif t in '12': box_(0xe0b04e if t == '1' else 0x5fa0c8); p.text(x, 11, t, 0x1f3566, 11, SANS)
        else:
            box_(); D = 0x1f3566
            if t == 't': p.rect(x - 4, 6, x + 4, 14, D); p.rect(x - 3, 7, x + 3, 10, W); p.line([(x - 4, 17), (x - 2, 14)], D, 1.2); p.line([(x + 4, 17), (x + 2, 14)], D, 1.2)
            elif t == 'b': p.rect(x - 5, 8, x + 5, 15, D); p.rect(x - 1, 8, x - 0.3, 15, W); p.line([(x + 1, 11), (x + 4, 11)], W, 0.8)
            elif t == 's': p.poly([(x - 5, 16), (x - 5, 14), (x - 2, 14), (x - 2, 11), (x + 1, 11), (x + 1, 8), (x + 5, 8), (x + 5, 16)], D)
            elif t == 'k': p.rect(x - 4, 8, x + 2, 14, D); p.oval(x + 3, 11, 2, 2, None, D, 0.9); p.rect(x - 5, 15, x + 4, 16, D)
            elif t == 'l': p.rect(x - 4, 5, x + 4, 17, D); p.poly([(x - 2, 10), (x, 7), (x + 2, 10)], W); p.poly([(x - 2, 12), (x, 15), (x + 2, 12)], W)
            elif t == 'w': [(p.oval(x + e, 6.6, 1.4, 1.4, D), p.rect(x + e - 1.8, 8.4, x + e + 1.8, 13, D), p.rect(x + e - 1, 13, x + e + 1, 17, D)) for e in (-3, 3)]
            elif t == 'c': p.rect(x - 4, 8, x + 4, 15, D); p.rect(x - 2, 6, x + 2, 7, D); p.rect(x - 1.4, 10, x + 1.4, 13, W)
            else: p.oval(x, 11, 4.6, 4.6, D); p.text(x, 11, 'i', W, 8, SANS)
        x += 21.5
    return p
@cell(WARE, 'clothes', 'x')
def clothes():
    """A dress shop's rail behind its window."""
    p = Pic(120, 60, 0xf0d9b8); r = random.Random(4); p.grad([(0, 0xfbe8c8), (1, 0xd9b48c)]); p.rect(0, 11, 120, 12.4, 0x7a7f84); p.rect(0, 55, 120, 60, 0xb08a68); x = 2
    while x < 114: w = r.uniform(4.5, 7.5); h = r.uniform(20, 36); c = (0xd9566a, 0x3f4a5a, 0xf0e8dc, 0xe58fa0, 0x5f9a8a, 0x2f3540, 0xe8b24a, 0x8a6aa0, 0x5f86b0)[r.randrange(9)]; p.poly([(x + w * 0.3, 13), (x + w * 0.7, 13), (x + w, 17), (x + w * 0.9, 13 + h), (x, 13 + h), (x, 17)], c); p.line([(x + w * 0.65, 18), (x + w * 0.6, 11 + h)], dk(c, 0.8), 0.8); x += w * 0.86
    return p
@cell(ART, 'ticket')
def ticket():
    """A ticket machine: its lit screen, the slot, the plate over it."""
    p = Pic(52, 104, 0xd8d4cc); p.rect(0, 0, 52, 14, 0x2f5f7f); p.text(26, 7.5, 'BIĻETES', 0xffffff, 8.5, SANS); p.rect(5, 20, 47, 52, 0x222a30); p.rect(7, 22, 45, 50, 0xe6eef2); p.rect(7, 22, 45, 28, 0x2f6f94)
    for i in range(6): p.rect(9 + 12 * (i % 3), 31 + 9 * (i // 3), 19 + 12 * (i % 3), 38 + 9 * (i // 3), (0xf0c050, 0x5f9ac0, 0x6fae84)[i % 3])
    p.rect(30, 57, 46, 72, 0x9aa1a5); [p.oval(33 + 4.6 * (i % 3), 60 + 3.8 * (i // 3), 1.4, 1.2, 0x4a4f54) for i in range(9)]; p.rect(7, 58, 25, 62, 0x3a4046); p.rect(7, 66, 25, 68, 0x4fae74); p.rect(9, 78, 43, 92, 0x4a4f55); p.rect(11, 80, 41, 90, 0x23272b); p.rect(0, 98, 52, 104, 0x7a7f82); return p


# ---------------------------------------------------------------- the two sheets
def sheet(cells, W, H, name, pad=4):
    S = Image.new('RGB', (W, H), (128, 122, 116)); at = {}; shelves = []; y0 = 0                      # (tallest first onto shelves)
    for n, (im, wrap) in sorted(cells.items(), key=lambda q: (-q[1][0].height, -q[1][0].width, q[0])):
        w, h = im.width + 2 * pad, im.height + 2 * pad; s = next((s for s in shelves if s[2] >= h and s[1] + w <= W and s[2] - h < 60), None) or next((s for s in shelves if s[2] >= h and s[1] + w <= W), None)
        if s is None: s = [y0, 0, h]; shelves.append(s); y0 += h; assert y0 <= H, f'{name}: no room for {n} ({y0} of {H})'
        a = np.pad(np.asarray(im), ((pad, pad), (0, 0), (0, 0)), mode='wrap' if 'y' in wrap else 'edge'); a = np.pad(a, ((0, 0), (pad, pad), (0, 0)), mode='wrap' if 'x' in wrap else 'edge'); S.paste(Image.fromarray(a), (s[1], s[0]))
        x, y = s[1] + pad, s[0] + pad; at[n] = [round(q, 5) for q in (x / W, 1 - (y + im.height) / H, (x + im.width) / W, 1 - y / H)] + [round(im.width / im.height, 4)]; s[1] += w
    f = os.path.join(OUT, name + '.jpg'); S.save(f, quality=86, subsampling=0); print(name, S.size, 'used', y0, 'of', H, os.path.getsize(f) // 1024, 'KB', len(at), 'cells'); return at


if __name__ == '__main__':
    json.dump(dict(rigaart=sheet(ART, 1024, 1024, 'rigaart'), rigaware=sheet(WARE, 1024, 512, 'rigaware')), open(os.path.join(HERE, 'art.json'), 'w'), separators=(',', ':'))
