"""The picture on Biķernieki's painted walls (Martin, 24 Dec 2026: "a bit of an artsy vaporwave look ... Still keep realism"): six painted panels of
the high yard wall and five single pieces, one picture of 1024 x 512. Every piece is made up here, by rule and from one seed: bubbles, clouds, arrows,
stars, shards, drips and fades over old concrete, worn as the real wall is (paint flaked off, stains from the coping, a pale foot). Three of the six
have the wall's own earthy palette (brick red with cobalt and chalk white, olive, teal under straw yellow, silver on dirty grey), drawn a little softer than
it is; the others are pastel. They fill the panel to its edges, as painted walls do: no picture in a frame of bare concrete.
No letter, name or tag in it, and none of the real pieces: photographs were looked at for the wear and the mood alone.

    python3 tools/riga/bikernieki/graffiti.py        (Pillow and numpy)  -> public/data/riga/bake/bik-graffiti.jpg

The recipe (blender/graffiti.py) reads CELLS and hull() from here: where each piece lies in the picture and round what outline it is cut."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1024, 512
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'riga', 'bake', 'bik-graffiti.jpg')
PW, PH = 512, 139                                                                 # one panel of the high wall: 4.6 m by the 1.25 m that show
CELLS = {f'gwall{i + 1}': ((i % 2) * PW, (i // 2) * PH, (i % 2 + 1) * PW, (i // 2 + 1) * PH) for i in range(6)}      # x0, y0, x1, y1 in pixels
x = 0
for name, w in (('gravpiece1', 330), ('gravpiece2', 190), ('gravpiece3', 190), ('gravpiece4', 150), ('gravpiece5', 164)): CELLS[name] = (x, 3 * PH, x + w, H); x += w
K = 4                                                                             # painted this many times larger
CREAM, PINK, HOT, LILAC, VIOLET, PERI, CYAN, TEAL, MINT, PEACH, CORAL, LEMON, PLUM, NAVY, SILVER = (
    (245, 238, 228), (240, 170, 203), (226, 100, 168), (198, 172, 232), (138, 110, 200), (158, 178, 238), (146, 218, 230), (84, 176, 186), (170, 226, 200),
    (247, 196, 164), (236, 138, 122), (240, 222, 150), (70, 54, 96), (62, 72, 128), (206, 204, 216))
BRICK, BRICK2, RUSTY, COBALT, COBALT2, OLIVE, STRAW, SOOT = (192, 146, 130), (172, 120, 108), (148, 96, 90), (92, 112, 166), (76, 92, 144), (130, 128, 104), (212, 196, 120), (58, 54, 60)
WALL = (190, 187, 177)                                                            # bare concrete


def field(w, h, cell, rnd, octaves=3, tall=1.0):
    """Smooth noise 0..1, its first grains `cell` pixels wide (and `tall` times as high)."""
    a = np.zeros((h, w), np.float32); s = 0.0
    for o in range(octaves):
        c = max(2.0, cell / 2 ** o); m = Image.fromarray((rnd.random((max(2, int(h / (c * tall)) + 2), max(2, int(w / c) + 2))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        a += np.asarray(m, np.float32) / 255 / 2 ** o; s += 1 / 2 ** o
    return a / s


def concrete(w, h, rnd, base=WALL):
    n = field(w, h, 90 * K, rnd, 4) - 0.5; g = field(w, h, 3 * K, rnd, 2) - 0.5; v = field(w, h, 10 * K, rnd, 2, 9) - 0.5
    return np.clip(np.array(base, np.float32)[None, None] * (1 + 0.26 * n + 0.12 * g + 0.16 * v)[..., None], 0, 255)


class Wall:
    """A piece of wall being painted: lay(mask, colour) puts paint on, 0..1 a pixel; what was painted is remembered for the wear."""

    def __init__(self, w, h, seed, base=WALL):
        self.w, self.h = w * K, h * K; self.r = random.Random(seed); self.n = np.random.default_rng(seed)
        self.bare = concrete(self.w, self.h, self.n, base); self.a = self.bare.copy(); self.cover = np.zeros((self.h, self.w), np.float32)

    def mask(self, draw):
        m = Image.new('L', (self.w, self.h), 0); draw(ImageDraw.Draw(m)); return m

    def lay(self, m, col, strength=1.0):
        q = np.asarray(m, np.float32) / 255 * strength; c = np.array(col, np.float32) if not isinstance(col, np.ndarray) else col
        self.a = self.a * (1 - q[..., None]) + c * q[..., None]; self.cover = np.maximum(self.cover, q)

    def fade(self, top, bottom, side=None):
        """A colour that goes from the top's to the bottom's, unevenly as a can does it, a third towards one side."""
        t = np.linspace(0, 1, self.h, dtype=np.float32)[:, None] + 0.35 * (field(self.w, self.h, 60 * K, self.n, 2) - 0.5); t = np.clip(t * 1.3 - 0.15, 0, 1)[..., None]
        c = np.array(top, np.float32) * (1 - t) + np.array(bottom, np.float32) * t
        if side is not None: s = np.clip(np.linspace(-0.6, 1.3, self.w, dtype=np.float32)[None, :] + 0.3 * (field(self.w, self.h, 80 * K, self.n, 2) - 0.5), 0, 1)[..., None]; c = c * (1 - s) + np.array(side, np.float32) * s
        return c

    def grow(self, m, r):                                                          # (a mask r pixels fatter, its corners round; less than none: thinner)
        g = m.filter(ImageFilter.GaussianBlur(abs(r) * K * 0.9)); return g.point(lambda v, t=(38 if r > 0 else 217): 255 if v > t else 0).filter(ImageFilter.GaussianBlur(K * 0.4))

    def shape(self, m, fill, line=PLUM, wide=2.4, shine=True, shadow=None, halo=None, glow=None):
        """One shape: a halo round it, its shadow, its outline, its colour, a soft light patch and a stroke of white along the top."""
        if halo: self.lay(self.grow(m, wide + halo[1]), halo[0], 0.94)
        if shadow: dx, dy, c = shadow; q = Image.new('L', m.size, 0); q.paste(self.grow(m, wide * 0.8), (int(dx * K), int(dy * K))); self.lay(q, c, 0.92)
        self.lay(self.grow(m, wide), line, 0.95); self.lay(m.filter(ImageFilter.GaussianBlur(K * 0.4)), fill, 0.96)
        inside = np.asarray(m, np.float32) / 255
        if glow is not None:
            q = Image.new('L', m.size, 0); q.paste(self.grow(m, -3), (int(-2 * K), int(-5 * K))); q = np.asarray(q.filter(ImageFilter.GaussianBlur(5 * K)), np.float32) / 255 * inside
            self.lay(Image.fromarray((q * 255).astype(np.uint8)), glow, 0.55)
        if shine:
            up = Image.new('L', m.size, 0); up.paste(m, (int(1.2 * K), int(3.4 * K))); thin = self.grow(m, -2.6); q = np.asarray(thin, np.float32) * (1 - np.asarray(up.filter(ImageFilter.GaussianBlur(K * 0.5)), np.float32) / 255)
            gap = field(self.w, self.h, 26 * K, self.n, 1) > 0.42; self.lay(Image.fromarray((q * gap).astype(np.uint8)), (252, 249, 244), 0.9)

    def drips(self, m, col, n, longest=26):
        """Paint that ran: thin lines down from the lower edge of what m covers."""
        a = np.asarray(m) > 128; d = Image.new('L', m.size, 0); D = ImageDraw.Draw(d); cols = np.flatnonzero(a.any(0))
        for _ in range(n if len(cols) else 0):
            i = int(cols[self.r.randrange(len(cols))]); y = int(np.flatnonzero(a[:, i])[-1]); l = self.r.uniform(6, longest) * K; r = self.r.uniform(0.35, 0.8) * K
            D.line([(i, y - 2 * K), (i, y + l)], fill=255, width=max(1, int(2 * r))); D.ellipse([i - r * 1.4, y + l - r * 1.6, i + r * 1.4, y + l + r * 1.6], fill=255)
        self.lay(d, col, 0.85)

    def mist(self, cx, cy, r, col, s=0.6):
        m = self.mask(lambda D: D.ellipse([(cx - r) * K, (cy - r * 0.6) * K, (cx + r) * K, (cy + r * 0.6) * K], fill=255)).filter(ImageFilter.GaussianBlur(r * 0.38 * K)); self.lay(m, col, s)

    def stars(self, spots, col=(250, 246, 240)):
        def f(D):
            for cx, cy, r in spots: D.polygon([((cx + (r if i % 2 == 0 else r * 0.2) * math.cos(i * math.pi / 4 - math.pi / 2)) * K, (cy + (r if i % 2 == 0 else r * 0.2) * math.sin(i * math.pi / 4 - math.pi / 2)) * K) for i in range(8)], fill=255)
        self.lay(self.mask(f), col, 0.92)

    def strokes(self, paths, col, wide=1.5, s=0.9):
        """Lines sprayed in one go: paths of points, made round."""
        def f(D):
            for p in paths:
                q = smooth(p); r = wide * K / 2; D.line([(a * K, b * K) for a, b in q], fill=255, width=int(2 * r), joint='curve')
                for a, b in (q[0], q[-1]): D.ellipse([a * K - r, b * K - r, a * K + r, b * K + r], fill=255)
        self.lay(self.mask(f).filter(ImageFilter.GaussianBlur(K * 0.35)), col, s)

    def lines(self, paths, col, wide=1.5, s=0.9, soft=0.35):
        """Straight strokes with corners, as a roller's edge or a cap held close gives them."""
        def f(D):
            for p in paths: D.line([(a * K, b * K) for a, b in p], fill=255, width=max(1, int(wide * K)), joint='curve')
        self.lay(self.mask(f).filter(ImageFilter.GaussianBlur(K * soft)), col, s)

    def scrub(self, m, much=0.5):
        """Paint worn off one shape in small specks and patches, its edges first."""
        a = np.asarray(m, np.float32) / 255; n = field(self.w, self.h, 4 * K, self.n, 2) * 0.55 + field(self.w, self.h, 22 * K, self.n, 2) * 0.45; f = (np.clip((n - (0.72 - 0.28 * much)) * 16, 0, 1) * a * 0.85)[..., None]
        self.a = self.a * (1 - f) + (self.bare * 0.45 + np.array((226, 206, 190), np.float32) * 0.55) * f

    def wear(self, flakes=0.5, streaks=1.0, foot=0.5, edges=1.0, film=0.10):
        """Years outdoors: paint off in flakes (most low down and at the joints), rain's dark lines from the coping, a pale dusty foot, a film of grey."""
        w, h = self.w, self.h; yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]; xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        near = np.exp(-np.minimum(xx, 1 - xx) * 26); n = field(w, h, 34 * K, self.n, 4); f = np.clip((n + flakes * (0.10 * yy + 0.10 * near) - (0.80 - 0.10 * flakes)) * 26, 0, 1)
        chips = np.clip((field(w, h, 5 * K, self.n, 2) + 0.10 * yy * flakes - 0.80) * 18, 0, 1); f = np.maximum(f, chips * 0.9)[..., None]
        self.a = self.a * (1 - f) + self.bare * 1.03 * f
        fine = field(w, h, 2 * K, self.n, 1) - 0.5; self.a *= (1 + 0.10 * fine)[..., None]                        # (the concrete's own grain through the paint)
        s = field(w, 4, 9 * K, self.n, 3)[:1]; wide = field(w, 4, 60 * K, self.n, 2)[:1]; run = field(w, 4, 12 * K, self.n, 2)[:1]; s = s + 0.22 * (field(w, h, 7 * K, self.n, 2, 14) - 0.5)
        d = np.clip((s * 0.7 + wide * 0.6 - 0.68) * 2.6, 0, 1) * np.clip(1.1 - yy / (0.12 + 1.0 * run * wide * 1.6), 0, 1) * streaks
        self.a *= (1 - 0.42 * d)[..., None]; self.a += (np.array((74, 72, 52), np.float32) * 0.18 * d[..., None])
        top = np.exp(-yy * 15) * streaks; self.a *= (1 - 0.34 * top * (0.6 + 0.8 * s))[..., None]                 # (always damp under the coping)
        dust = np.clip((yy - 0.55) / 0.45, 0, 1) * foot * (0.55 + 0.7 * (1 - wide)); self.a = self.a * (1 - 0.34 * dust[..., None]) + np.array((186, 182, 170), np.float32) * 0.34 * dust[..., None]
        self.a *= (1 - 0.30 * edges * np.exp(-np.minimum(xx, 1 - xx) * 95))[..., None]
        self.a = self.a * (1 - film) + self.a.mean(2, keepdims=True) * film
        return self

    def done(self): return Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8)).resize((self.w // K, self.h // K), Image.LANCZOS)


def smooth(p, n=10):
    """A round line through points (Catmull-Rom)."""
    q = [p[0]] + list(p) + [p[-1]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for j in range(n): t = j / n; out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [p[-1]]


# shapes, in the panel's pixels: each gives a function that draws it
def E(D, cx, cy, rx, ry): D.ellipse([(cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K], fill=255)
def bubbles(*c): return lambda D: [E(D, x, y, r, r * s) for x, y, r, s in c]
def cloud(cx, cy, r, n=5): return lambda D: [E(D, cx + (i - (n - 1) / 2) * r * 0.78, cy - r * 0.30 * math.sin(math.pi * (i + 0.5) / n) * 1.6, r * (0.52 + 0.30 * math.sin(math.pi * (i + 0.5) / n)), r * (0.50 + 0.26 * math.sin(math.pi * (i + 0.5) / n))) for i in range(n)] + [E(D, cx, cy + r * 0.22, r * n * 0.40, r * 0.36)]


def rope(pts, w0, w1=None, head=0.0):
    """A fat stroke from end to end, as wide as said at each; head: an arrow's head of so many widths at its end."""
    def f(D):
        q = smooth(pts); m = len(q)
        for i, (a, b) in enumerate(q): r = (w0 + ((w1 if w1 is not None else w0) - w0) * i / m) / 2; E(D, a, b, r, r)
        if head:
            (a, b), (c, d) = q[-6], q[-1]; l = math.hypot(c - a, d - b) or 1; ux, uy = (c - a) / l, (d - b) / l; s = head * (w1 or w0) / 2
            D.polygon([((c + ux * s * 1.25) * K, (d + uy * s * 1.25) * K), ((c - uy * s) * K, (d + ux * s) * K), ((c - ux * s * 0.25) * K, (d - uy * s * 0.25) * K), ((c + uy * s) * K, (d - ux * s) * K)], fill=255)
    return f


def poly(*p): return lambda D: D.polygon([(a * K, b * K) for a, b in p], fill=255)


def ground(w, col, low, side=None, rough=0.10, thick=0.93, old=0.35):
    """What is under a piece: the wall rolled over in one colour, patchy, its lower edge uneven."""
    n = field(w.w, w.h, 40 * K, w.n, 3); yy = np.linspace(0, 1, w.h, dtype=np.float32)[:, None]; m = np.clip((n * 0.5 + 1.05 - yy * (0.62 + rough)) * 5 - 1.0, 0, 1); m *= 0.80 + 0.35 * field(w.w, w.h, 12 * K, w.n, 2)
    w.lay(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)), w.fade(col, low, side), thick); ghosts(w, 9, old)


def ghosts(w, n=9, s=0.5):
    """What was painted there before and has faded: clouds of thin colour, dark and pale loops of a line."""
    r = w.r; wd, h = w.w / K, w.h / K
    for _ in range(4): w.mist(r.uniform(20, wd - 20), r.uniform(20, h - 10), r.uniform(26, 60), r.choice((MINT, PINK, LILAC, PERI, PEACH)), 0.30)
    for i in range(n):
        a, b, q, t = r.uniform(10, wd - 10), r.uniform(20, h - 16), r.uniform(12, 40), r.uniform(0, 6); w.strokes([ring(a, b, q * r.uniform(0.7, 1.3), q * r.uniform(0.6, 1.0), t, t + r.uniform(2, 5.4), r.choice((-1, 1)))], r.choice(((74, 70, 84), (90, 84, 96), (232, 228, 222), (150, 116, 170))), r.uniform(1.6, 3.0), s * r.uniform(0.8, 1.35))


def spiral(cx, cy, r, turns=2.2, a0=0.0): return [(cx + r * (1 - i / 26) * math.cos(a0 + turns * 2 * math.pi * i / 26), cy + r * (1 - i / 26) * math.sin(a0 + turns * 2 * math.pi * i / 26)) for i in range(25)]


def panel(i):
    w = Wall(PW, PH, 700 + i * 31); r = w.r; M = w.mask; line = dict(line=PLUM, wide=2.3)
    if i == 1:                                                                     # straw yellow bars laid across each other over teal and violet, smoke at one end
        w.lay(M(poly((-4, -4), (516, -4), (516, 143), (-4, 143))), w.fade((92, 150, 164), (70, 104, 138), side=(98, 104, 118)), 0.95)
        for a, b, q, c, t in ((70, 40, 60, (132, 112, 160), 0.8), (190, 108, 70, (112, 98, 150), 0.8), (330, 40, 66, (86, 168, 172), 0.7), (300, 118, 60, (126, 104, 158), 0.7), (20, 120, 40, (120, 186, 180), 0.6)): w.mist(a, b, q, c, t)
        for a, b, q in ((446, 40, 30), (478, 78, 34), (440, 104, 32), (500, 30, 24), (506, 118, 26)): w.mist(a, b, q, (168, 172, 176), 0.65); w.strokes([ring(a, b, q * 0.7, q * 0.6, r.uniform(0, 3), r.uniform(3.6, 5), 1)], (74, 80, 92), 1.6, 0.5)
        dark = (46, 52, 74); straw = lambda: w.fade(STRAW, (178, 164, 104))
        for p in (((22, 144), (108, 14), (134, 18), (58, 144)), ((166, 144), (184, 84), (176, 6), (206, 0), (214, 76), (200, 144)), ((262, 144), (318, 60), (300, 10), (334, 2), (352, 58), (300, 144))): w.shape(M(poly(*p)), straw(), line=dark, wide=2.4, shine=False)
        for p in (((66, 52), (232, 78), (226, 100), (74, 78)), ((196, 30), (306, 44), (298, 66), (202, 50)), ((236, 112), (398, 78), (404, 102), (246, 134))): w.shape(M(poly(*p)), w.fade((150, 196, 168), (96, 156, 150)), line=dark, wide=2.4, shine=False)
        w.shape(M(rope([(372, 134), (418, 108), (438, 66), (424, 12)], 9, 26)), straw(), line=dark, wide=2.2, shine=False); w.shape(M(rope([(4, 92), (34, 60), (30, 14)], 20, 9)), w.fade((156, 134, 182), (112, 96, 150)), line=dark, wide=2.0, shine=False)
        w.lines([[(100, 24), (60, 86)], [(184, 14), (192, 70)], [(308, 14), (324, 52)], [(84, 64), (150, 74)], [(250, 116), (330, 98)]], (238, 236, 222), 1.6, 0.75); w.lines([[(118, 30), (70, 104), (64, 136)], [(206, 12), (208, 70)], [(340, 14), (346, 54), (306, 120)]], (132, 120, 78), 2.0, 0.6)
    elif i == 2:                                                                   # brick red from end to end, cobalt shards with a chalk edge, black scratches and ochre loops
        w.lay(M(poly((-4, -4), (516, -4), (516, 143), (-4, 143))), w.fade(BRICK, BRICK2, side=(188, 150, 136)), 0.96)
        for _ in range(9): w.mist(r.uniform(0, 512), r.uniform(0, 139), r.uniform(26, 62), r.choice((RUSTY, (206, 164, 146), (180, 126, 112), (168, 112, 100))), 0.42)
        P = (((18, -4), (44, -4), (62, 62), (124, 84), (54, 92), (32, 143), (4, 143), (28, 72)), ((136, -4), (166, -4), (208, 92), (226, 56), (222, 143), (196, 143), (176, 96), (150, 60)), ((264, 26), (322, 14), (366, 80), (342, 143), (314, 143), (330, 92)), ((402, 143), (432, 74), (404, 68), (450, -4), (478, -4), (462, 56), (506, 50), (446, 143)))
        for p in P: w.lines([[(a - 6, b + 4) for a, b in q] for q in (p[2:6], p[-3:])], (226, 220, 212), 3.0, 0.88)
        for p in P: m = M(poly(*p)); w.lay(m.filter(ImageFilter.GaussianBlur(K * 0.6)), w.fade(COBALT2, COBALT), 0.95); w.scrub(m, 0.45)
        for a in (72, 232, 356): w.lines([[(a + 14 * j + r.uniform(-4, 4), (18 if j % 2 else 72) + r.uniform(-10, 14)) for j in range(6)]], SOOT, r.uniform(1.4, 2.4), 0.62, 0.8)
        for a, b in ((84, 112), (116, 118), (268, 108), (376, 112)): w.strokes([ring(a, b, 9, 24, r.uniform(0, 3), r.uniform(5.4, 7), 1)], (204, 164, 92), 1.7, 0.6)
    elif i == 3:                                                                   # swollen silver ovals pressed together, soot lines round them, on dirty grey with dabs of yellow
        w.lay(M(poly((-4, -4), (516, -4), (516, 143), (-4, 143))), w.fade((166, 158, 150), (132, 124, 118), side=(150, 146, 160)), 0.9); ghosts(w, 14, 0.8)
        for a, b, q in ((22, 112, 26), (486, 104, 34), (470, 46, 26)): w.mist(a, b, q, STRAW, 0.75)
        w.strokes([[(6 + 13 * j, 134 - 4 * (j % 3)), (12 + 13 * j + r.uniform(-7, 7), 104 + r.uniform(-8, 8))] for j in range(38)], SOOT, 2.0, 0.55)
        for p, q in ((((44, 36), (40, 80), (58, 122)), (30, 36)), (((90, 20), (88, 60), (96, 100)), (32, 28)), (((132, 30), (136, 70), (134, 116)), (36, 30)), (((196, 30), (222, 58), (190, 106)), (50, 56)), (((262, 24), (256, 76), (276, 116)), (34, 40)), (((318, 112), (306, 66), (330, 24)), (40, 36)), (((366, 26), (378, 66), (368, 110)), (36, 46)), (((424, 34), (414, 78), (430, 112)), (44, 34))):
            w.shape(M(rope(p, *q)), w.fade((216, 212, 212), (166, 160, 168)), line=SOOT, wide=3.2, glow=(232, 230, 230), shine=False)
        w.strokes([[(88, 34), (92, 58)], [(136, 44), (138, 70)], [(196, 74), (214, 78), (206, 98)], [(262, 44), (258, 74)], [(312, 84), (310, 62)], [(372, 50), (376, 74)], [(420, 58), (418, 82)], [(48, 60), (46, 82)]], SOOT, 2.4, 0.85); w.drips(M(rope([(58, 118), (190, 120), (370, 122)], 14)), SOOT, 6, 14)
    elif i == 4:                                                                   # the brick red gone into patches of peach, maroon and olive, cobalt plates on it, most of their paint worn off
        w.lay(M(poly((-4, -4), (516, -4), (516, 143), (-4, 143))), w.fade((204, 162, 142), (190, 144, 126)), 0.95)
        for k in range(15):
            a, b, z = r.uniform(-10, 522), r.uniform(-6, 146), r.uniform(0.8, 1.3); m = M(rope([(a, b), (a + 26 * z * r.choice((-1, 1)), b + r.uniform(-14, 14)), (a + r.uniform(-10, 60), b + r.uniform(-26, 26)), (a + r.uniform(30, 86), b + r.uniform(-30, 30))], 17 * z, 26 * z)).filter(ImageFilter.GaussianBlur(K * 0.9))
            w.lay(m, (OLIVE, RUSTY, (178, 122, 108), OLIVE, (150, 144, 122))[k % 5], 0.88)
            if k % 5 in (0, 3): w.scrub(m, 0.75)
        P = (((66, -4), (104, -4), (92, 50), (134, 62), (70, 136), (82, 82), (40, 74)), ((190, 38), (250, 26), (258, 92), (200, 104)), ((318, -4), (352, -4), (362, 64), (414, 120), (376, 134), (340, 86), (296, 116), (322, 58)), ((452, 24), (476, 20), (486, 143), (458, 143)))
        for p in P: w.lines([[(a - 7, b + 4) for a, b in p[-3:]]], (232, 224, 214), 3.2, 0.9)
        for p in P: m = M(poly(*p)); w.lay(m.filter(ImageFilter.GaussianBlur(K * 0.6)), w.fade(COBALT, COBALT2), 0.95); w.scrub(m, 0.85)
        w.lines([[(214, 56), (218, 84)], [(330, 20), (340, 60)]], (222, 220, 218), 4.0, 0.7); w.lines([[(12, 18), (40, 22)], [(150, 126), (178, 118)], [(420, 14), (436, 12)]], (232, 224, 214), 2.4, 0.6)
    elif i == 0:                                                                     # soft bubbles, pink over lilac, before a mint cloud
        ground(w, (204, 198, 208), (186, 172, 184), thick=0.75, old=0.75); w.shape(M(cloud(120, 62, 46, 5)), w.fade((160, 196, 184), (138, 178, 186)), line=TEAL, wide=1.8, shine=False); w.shape(M(cloud(408, 74, 44, 5)), w.fade(LILAC, PERI), line=VIOLET, wide=1.8, shine=False)
        for k, (c, a, b) in enumerate(((((84, 80, 34, 1.05), (112, 98, 26, 1)), CREAM, PINK), (((168, 62, 33, 1), (156, 100, 27, 0.9), (196, 92, 24, 1)), PINK, HOT), (((250, 82, 40, 1.1),), LILAC, VIOLET),
                                       (((322, 60, 28, 1), (344, 96, 32, 0.95), (300, 98, 20, 1)), PEACH, PINK), (((420, 84, 36, 1.0), (452, 64, 22, 1)), PINK, LILAC))):
            w.shape(M(bubbles(*c)), w.fade(a, b), shadow=(3.5, 4, VIOLET if k % 2 else NAVY), glow=CREAM, **line)
        for a, b, q in ((250, 82, 15), (420, 86, 13), (84, 82, 11)): w.shape(M(bubbles((a, b, q, 1.1))), w.fade((224, 220, 230), (188, 184, 206)), line=PLUM, wide=1.7, shine=False)
        w.stars([(38, 30, 12), (214, 26, 10), (380, 26, 13), (488, 104, 9), (286, 24, 6)]); w.drips(M(bubbles((168, 100, 30, 1), (322, 100, 34, 1))), HOT, 7)
    else:                                                                          # big calm fades: teal hills, a peach moon, a pink patch rolled over at the end
        ground(w, (182, 200, 230), (214, 176, 214)); w.shape(M(bubbles((118, 60, 36, 1.0))), w.fade(LEMON, CORAL), line=CREAM, wide=2.0, shine=False)
        w.lay(M(lambda D: [D.rectangle([70 * K, y * K, 166 * K, (y + t) * K], fill=255) for y, t in ((66, 2.2), (74, 3.0), (83, 4.2))]), (206, 190, 222), 0.95)
        w.shape(M(poly((-6, 146), (40, 92), (86, 74), (142, 104), (196, 84), (252, 116), (300, 146))), w.fade(CYAN, TEAL), line=NAVY, wide=2.0, shine=True); w.shape(M(poly((150, 146), (214, 106), (262, 92), (330, 122), (372, 146))), w.fade(PERI, VIOLET), line=NAVY, wide=2.0)
        w.shape(M(rope([(236, 58), (286, 30), (334, 62), (388, 34)], 24, 20, 2.0)), w.fade(CREAM, PINK), line=PLUM, wide=2.4, shadow=(3.5, 4, TEAL), glow=CREAM); w.shape(M(cloud(330, 100, 30, 4)), w.fade(CREAM, LILAC), line=PLUM, wide=2.0)
        m = M(poly((402, 10), (504, 6), (508, 118), (470, 126), (408, 120))); w.lay(m.filter(ImageFilter.GaussianBlur(1.6 * K)), w.fade(PINK, HOT), 0.92); w.strokes([spiral(454, 62, 26, 2.0, 1)], CREAM, 2.8); w.drips(m, HOT, 8, 16); w.stars([(30, 28, 12), (196, 30, 8), (222, 74, 7)])
    return w.wear(flakes=(0.6, 0.3, 0.4, 0.3, 0.45, 0.7)[i], streaks=(1.0, 0.9, 1.0, 0.9, 1.0, 0.9)[i], foot=0.7, edges=0.5, film=(0.26, 0.14, 0.12, 0.1, 0.1, 0.24)[i]).done()


def ring(cx, cy, rx, ry, a0, a1, way=1):
    """A part of a round line, as an arm draws it: not quite round, its end past its beginning."""
    n = max(4, int(abs(a1 - a0) * 1.6)); return [(cx + rx * (1 + 0.05 * math.sin(3 * a + cx)) * math.cos(a), cy + way * ry * (1 + 0.05 * math.sin(2 * a + cy)) * math.sin(a)) for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))]


def small(name):
    """The single pieces on the pale low walls: most are lines alone on the bare concrete. Gives the picture and what of it is painted."""
    x0, y0, x1, y1 = CELLS[name]; n = x1 - x0; h = y1 - y0; w = Wall(n, h, 900 + sum(map(ord, name)), base=(199, 203, 196)); M = w.mask
    if name == 'gravpiece1':                                                       # violet ovals in outline, one before the other, a magenta blob with lilac lines in it, a small blue dot
        w.mist(76, 54, 54, LILAC, 0.5); w.strokes([ring(38, 58, 24, 22, 0.4, 6.0, 1), ring(38, 58, 17, 14, 2.6, 5.6, 1), ring(70, 48, 21, 27, 2.4, 7.4, -1), ring(72, 50, 13, 18, 3.4, 6.4, -1), ring(106, 56, 26, 24, 2.7, 8.2, 1), ring(108, 58, 17, 15, 0.2, 3.4, 1), ring(134, 66, 13, 13, 4.2, 8.0, -1)], VIOLET, 2.2, 0.85)
        w.strokes([[(12, 86), (40, 90), (88, 86), (142, 88)], ring(94, 34, 9, 8, 0, 5.6, 1)], (178, 120, 206), 1.6, 0.8); m = M(bubbles((184, 40, 20, 1.1), (212, 30, 16, 1), (232, 50, 19, 1.05), (204, 64, 21, 0.9), (178, 66, 13, 1))); w.shape(m, w.fade((230, 96, 176), (196, 62, 150)), line=(170, 48, 138), wide=1.4, shine=False)
        w.strokes([ring(184, 46, 11, 14, 2.8, 5.6, 1), ring(212, 34, 14, 10, 3.2, 6.0, 1), ring(236, 54, 11, 13, 4.4, 7.4, 1), ring(204, 68, 15, 9, 3.4, 5.8, 1)], (222, 178, 226), 2.0, 0.9); w.drips(m, (196, 62, 150), 5, 14); w.shape(M(bubbles((288, 48, 5.5, 1.05))), PERI, line=(92, 130, 214), wide=1.0, shine=False)
        w.wear(flakes=0.35, streaks=0.18, foot=0.2, edges=0.4, film=0.05)
    elif name == 'gravpiece2':                                                     # bubbles in thin blue and violet lines, each with a second line inside
        w.mist(64, 50, 46, PERI, 0.4); w.strokes([ring(36, 50, 24, 25, 0.2, 5.8, 1), ring(36, 50, 16, 16, 3.0, 5.4, 1), ring(76, 56, 25, 22, 2.8, 8.6, -1), ring(78, 58, 16, 13, 0.4, 2.8, 1), ring(62, 26, 11, 9, 2.6, 7.2, 1)], (120, 124, 208), 2.2, 0.85)
        w.strokes([ring(118, 48, 24, 26, 2.3, 7.6, 1), ring(120, 48, 15, 17, 3.2, 5.8, 1), ring(154, 58, 22, 20, 3.6, 9.2, -1), ring(156, 60, 13, 11, 0.6, 2.9, 1), [(20, 84), (76, 88), (130, 84), (176, 86)]], (150, 112, 186), 2.1, 0.85); w.wear(flakes=0.4, streaks=0.18, foot=0.2, edges=0.0, film=0.05)
    elif name == 'gravpiece3':                                                     # salmon bubbles, white round them, a crooked arrow
        w.mist(100, 60, 60, PEACH, 0.4)
        for c, z in (([(30, 54, 19, 1.1), (50, 40, 15, 1)], 0), ([(148, 52, 21, 1.0), (170, 40, 13, 1.1), (166, 66, 12, 0.9)], 0), ([(88, 60, 18, 0.9), (112, 58, 16, 1)], 1)):
            w.shape(M(bubbles(*c)), w.fade((240, 150, 124), (222, 98, 86)) if not z else w.fade(PEACH, (240, 150, 124)), line=(248, 240, 232), wide=2.2, glow=PEACH, shine=False)
        w.shape(M(rope([(82, 62), (92, 34), (106, 50), (122, 24)], 14, 13, 2.0)), w.fade((240, 156, 128), (214, 92, 84)), line=(120, 50, 62), wide=1.8, shine=False)
        w.strokes([ring(148, 52, 12, 12, 2.6, 5.4, 1), ring(32, 54, 11, 12, 2.6, 5.4, 1)], CREAM, 1.8, 0.85); w.drips(M(bubbles((34, 60, 12, 1), (100, 62, 14, 1), (152, 60, 14, 1))), (214, 98, 88), 6, 14); w.wear(flakes=0.4, streaks=0.18, foot=0.2, edges=0.0, film=0.05)
    elif name == 'gravpiece4':                                                     # nearly black violet, red sprayed round it, lines scratched through
        m = M(bubbles((24, 46, 16, 1.7), (48, 44, 20, 1.6), (76, 48, 22, 1.45), (104, 44, 20, 1.6), (126, 48, 15, 1.7))); w.shape(m, w.fade((74, 64, 92), (58, 50, 70)), line=(186, 82, 104), wide=2.2, shine=False)
        w.strokes([ring(40, 48, 17, 18, 2.8, 7.6, 1), ring(74, 42, 15, 13, 3.6, 8.8, -1), ring(108, 52, 18, 16, 2.4, 7.0, 1), [(20, 30), (58, 24), (98, 30), (130, 26)]], (150, 130, 168), 1.5, 0.75); w.wear(flakes=0.75, streaks=0.18, foot=0.2, edges=0.0, film=0.05)
    else:                                                                          # swollen shapes in a rust red line, the bare wall a little paler in them, an ochre streak down the last
        fat = [[(10, 18), (28, 16), (30, 44), (44, 74), (30, 86), (12, 85), (14, 52)], [(33, 20), (54, 16), (64, 32), (58, 48), (70, 66), (56, 86), (38, 82), (42, 56), (32, 40)], [(66, 20), (80, 20), (84, 44), (92, 22), (104, 22), (108, 56), (98, 80), (84, 72), (74, 84), (64, 58)],
               [(106, 16), (128, 17), (126, 44), (140, 66), (124, 80), (108, 84), (104, 50)], [(130, 20), (152, 14), (155, 48), (152, 82), (134, 86), (142, 62), (130, 46)]]
        for f in fat:
            q = smooth(f + f[:1], 8); m = M(poly(*q)); w.shape(m, w.fade((214, 212, 208), (198, 198, 192)), line=(166, 86, 80), wide=2.2, shine=False)
        w.mist(144, 40, 16, (226, 160, 96), 0.55); w.strokes([[(141, 22), (144, 46), (141, 66)]], (226, 158, 92), 3.2, 0.7); w.strokes([ring(50, 36, 7, 8, 0.4, 5.4, 1), [(16, 30), (20, 46), (17, 60)], [(78, 40), (86, 56), (95, 40)], [(113, 32), (118, 48), (114, 64)]], (166, 86, 80), 1.7, 0.8)
        w.strokes([[(8, 17), (22, 11), (34, 15)], [(12, 24), (24, 20)]], (160, 74, 64), 3.0, 0.7); w.wear(flakes=0.45, streaks=0.22, foot=0.25, edges=0.0, film=0.06)
    c = w.cover[::K, ::K] > 0.3; return w.done(), c


def hull(name, margin=5, most=9):
    """The outline a single piece is cut out of the picture by, in its cell's pixels: round all its paint, few corners."""
    c = small(name)[1]; h, n = c.shape; yy, xx = np.nonzero(c); out = []
    for i in range(most):
        a = 2 * math.pi * (i + 0.5) / most; d = xx * math.cos(a) + yy * math.sin(a); out.append((math.cos(a), math.sin(a), d.max() + margin))
    p = []
    for i in range(most):                                                          # (where each of these lines meets the next one)
        a, b, c0 = out[i]; q, r, s = out[(i + 1) % most]; k = a * r - b * q; p.append((min(n - 2, max(2, (c0 * r - s * b) / k)), min(h - 2, max(2, (a * s - q * c0) / k))))
    return p


def picture():
    S = Image.new('RGB', (W, H), WALL)
    for i in range(6): S.paste(panel(i), CELLS[f'gwall{i + 1}'][:2])
    for n in CELLS:
        if n.startswith('grav'): S.paste(small(n)[0], CELLS[n][:2])
    return S


if __name__ == '__main__':
    os.makedirs(os.path.dirname(OUT), exist_ok=True); picture().save(OUT, quality=88, subsampling=0); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
