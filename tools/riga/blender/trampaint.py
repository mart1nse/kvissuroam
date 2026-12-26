"""What is painted on Riga's trams, and the shade where their shapes meet: one picture for both (trams.py says how the bodies lie in it and how to run this).

The paint is worked out dot by dot from where each dot lies on the body, with soft edges, so the livery, the rubber round a pane and a door's edge run on from the
look from the side to the one from the front. Then Cycles works out how open each dot of the body is to the light, with the covers, posts, lamps and all that lies
on the roof standing where they stand, and that is laid over the paint.
"""
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import trams as T
from parts import hold, soft
import rolling as R

OUT = os.path.join(T.HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake', 'trams.webp')
SHADE, REACH, SAMPLES = 0.86, 1.1, 96
enc = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
_rng = np.random.default_rng(26)
_sheet = [_rng.random((64, 64)) for _ in range(4)]


def noise(a, b, size, seed=0):
    """Smooth noise 0..1 whose spots are `size` metres across, at any places (a, b)."""
    g = _sheet[seed % 4]
    x, y = np.asarray(a) / size + 11.3 * seed, np.asarray(b) / size + 7.7 * seed
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    f, h = x - i, y - j
    f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    at = lambda i, j: g[j % 64, i % 64]
    return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - h) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * h


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Sheet:
    """A chart being painted: c its colours as light, u v y where each dot lies on the body."""

    def __init__(self, name, skin=None, o=1, end='n'):
        self.ch = T.CH[name] if isinstance(name, str) else name
        A, B = self.ch.grid()
        self.a, self.b, self.ppm = A, B, self.ch.ppm
        self.c = np.zeros((*A.shape, 3))
        if self.ch.at == 'side':
            self.u, self.y = A, B
            self.v = o * width(skin, A, B) if skin else A * 0
        elif self.ch.at == 'front':
            self.v, self.y = A, B
            self.u = skin.back(A, np.clip(B, skin.y0, skin.y1 - 0.02), end)
        elif self.ch.at == 'roof':
            self.u, self.y, self.v = A, *ridge(skin, A, B / T.SLOPE)

    def cov(self, d):
        return np.clip(0.5 - d * self.ppm, 0, 1)

    def fill(self, m, col, k=1.0):
        c = np.array(soft(col) if isinstance(col, int) else col)
        self.c += (c - self.c) * (m * k)[..., None]

    def rr(self, a0, a1, b0, b1, r=0.0, a=None, b=None):
        """How far each dot is outside a square with rounded corners (under 0 inside)."""
        a, b = self.a if a is None else a, self.b if b is None else b
        x, y = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r, np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
        return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r

    def line(self, d, w, col, k=1.0):
        """A line w wide where d is 0; one under a dot is a fainter one."""
        w2 = max(w, 1.0 / self.ppm)
        self.fill(self.cov(np.abs(d) - w2 / 2), col, k * w / w2)

    def ring(self, d, w, col, k=1.0):
        self.line(d + w / 2, w, col, k)


def width(skin, u, y):
    """How wide a body is at (u, y), its rounded ends with it."""
    y = np.clip(y, skin.y0, skin.y1)
    w = np.maximum(skin.W(y), 0.0)
    for e, s, end in ((skin.nose, 1, skin.b), (skin.tail, -1, skin.a)):
        if e:
            x = np.clip(1 - (s * end - e[0](y) - s * u) / e[1](y), 0, 1)
            w = w * np.maximum(0, 1 - x ** e[2]) ** (1 / e[2])
    return w


def ridge(skin, u, k):
    """The roof's place where y less how far out is k."""
    lo, hi = np.full_like(u, 2.4), np.full_like(u, skin.y1)
    for _ in range(26):
        m = (lo + hi) / 2
        up = m - width(skin, u, m) > k
        lo, hi = np.where(up, lo, m), np.where(up, m, hi)
    return lo, width(skin, u, lo)


BLUE, WHITE, INK, RUBBER = T.BLUE, T.WHITE, T.INK, T.RUBBER
SEAM, GREYL = 0x55555c, 0xc9ccd2


def street(s, foot, top, k=1.0):
    """What the street leaves on paint: a grey veil from below, uneven, and faint runs down from every edge."""
    h = np.clip((top - s.y) / (top - foot), 0, 1)
    n = 0.55 + 0.9 * noise(s.a, s.y, 0.55, 1) * noise(s.a, s.y, 0.13, 2)
    s.fill(np.clip(h ** 2.2 * n * 0.55 * k, 0, 0.6), 0x8b8378)
    runs = noise(s.a, s.y * 0.06, 0.035, 3) * noise(s.a, s.y * 0.2, 0.4, 0)
    s.fill(np.clip((runs - 0.42) * 0.5 * k, 0, 0.12), 0x77726c)
    s.c *= (1 + 0.035 * (noise(s.a, s.y, 1.7, 2) - 0.5) * 2)[..., None]


# ---------------------------------------------------------------- the low floor tram
HWIN = {1: [(0.95, 2.12), (4.27, 6.05), (7.98, 8.72)], -1: [(0.95, 2.12), (2.32, 4.15), (4.27, 6.05), (6.19, 7.74), (7.98, 8.72)]}
MWIN = {1: [(-4.45, -3.36), (-1.55, 1.28), (3.12, 4.45)], -1: [(-4.45, -3.36), (-3.22, -1.70), (-1.56, 0.02), (0.16, 1.70), (1.84, 3.02), (3.16, 4.45)]}


def almond(s):
    """How far each dot is outside the nose's lamp unit: an almond that climbs outwards round the corner."""
    c = np.array(T.on_nose(T.HEAD, 0.80, 0.925)[0]); d = np.array(T.on_nose(T.HEAD, 0.92, 0.925)[0]) - c
    d /= np.linalg.norm(d)
    x = (s.u - c[0]) * d[0] + (np.abs(s.v) - c[1]) * d[1]
    y = s.y - c[2] - x * 0.50
    x = x * 1.12
    r = np.hypot(x, np.abs(y) + 0.22)                     # (two bows that meet in points)
    return np.maximum(r - 0.335, np.abs(x) - 0.262)


def lowpaint(s, o, body):
    y, front = s.y, s.ch.at == 'front'
    s.fill(np.ones_like(y), WHITE)
    s.fill(s.cov(y - T.FOOT), BLUE)
    s.line(y - T.FOOT, 0.012, SEAM, 0.8)
    head = body == 'head'
    # the black over the white, down to a wide dip in the middle of the nose
    dip = np.full_like(y, T.BELT)
    if head:
        dip = 0.90 + (T.BELT - 0.90) * ramp(np.abs(s.v), 0.34, 0.80) if front else T.BELT
    s.fill(s.cov(dip - y), INK)
    s.line(y - dip, 0.012, 0x8d8c90, 0.7)
    if not front:
        ends = (0.46, 10.6) if head else (-4.74, 4.74)
        joints = [1.98, 4.18, 6.12, 7.42, 8.98] if head else [-3.28, -1.62, 0.08, 1.40, 3.06]
        doors = [d for d in (T.HDOORS if head else T.MDOORS)] if o > 0 else []
        free = lambda u, r=0.0: all(abs(u - d) > T.DOOR + 0.05 + r for d in doors)
        for u in joints:
            if free(u):
                s.line(s.a - u, 0.010, 0x2b2b31, 0.75); s.line(s.a - u - 0.009, 0.006, 0xffffff, 0.35)
        for u in np.arange(ends[0] + 0.9, ends[1] - 1.2, 1.55):         # (small round covers in the blue, an orange lamp here and there)
            if free(u, 0.1) and not (head and u > 7.4):
                d = np.hypot(s.a - u, y - 0.50) - 0.052
                s.ring(d, 0.012, 0x1c2a52, 0.8); s.line(np.where(np.abs(s.a - u) < 0.03, y - 0.50, 1.0), 0.012, 0x1c2a52, 0.7)
        for u in ([2.25, 5.15] if head else [-3.9, -0.1, 3.9]):
            if free(u, 0.1):
                d = s.rr(u - 0.065, u + 0.065, 0.575, 0.625, 0.02)
                s.fill(s.cov(d - 0.012), INK, 0.8); s.fill(s.cov(d), 0xe08a3a)
        for d in doors:
            e = s.rr(d - T.DOOR, d + T.DOOR, 0.235, 2.6, 0.07)
            s.ring(e - 0.016, 0.026, RUBBER, 0.95)
            s.fill(s.cov(np.abs(s.a - d) - 0.012) * (y > 0.24), RUBBER)
            for w in (-1, 1):
                s.fill(s.cov(np.abs(s.a - d - w * 0.045) - 0.026) * s.cov(0.26 - y), 0xf4f4f6)
                s.fill(s.cov(s.rr(d + w * 0.36 - 0.26, d + w * 0.36 + 0.26, 0.30, 0.34, 0.015)), 0x1b2747, 0.35)
            q = np.hypot(s.a - d - 0.19, y - 1.02)          # (the button)
            s.fill(s.cov(q - 0.045), INK); s.fill(s.cov(q - 0.030), 0x7fd0a0); s.fill(s.cov(q - 0.014), 0xeef6ee)
            s.fill(s.cov(s.rr(d - T.DOOR + 0.03, d + T.DOOR - 0.03, 0.20, 0.235)), 0xd9b84a, 0.8)          # (its step's bright edge)
    if head:
        al = almond(s)
        near = (s.u > 9.0)
        s.fill(s.cov(al - 0.020) * near, 0x3a3a40); s.fill(s.cov(al) * near, 0xc4c8cf)
        s.fill(np.clip(-al / 0.09, 0, 1) * near * 0.25, 0xffffff)
    if front:
        s.ring(s.rr(-0.33, 0.33, 0.37, 0.59, 0.04) - 0.006, 0.010, 0x1a2440, 0.8)
        for w in (-1, 1):
            s.fill(s.cov(np.hypot(s.v - w * 0.24, y - 0.48) - 0.018), 0x1a2440, 0.8)
        s.line(np.where(np.abs(s.v) < 0.80, y - 1.215, 1.0), 0.008, 0x55555c, 0.8)
        s.ring(s.rr(-0.17, 0.17, 1.265, 1.34, 0.02) - 0.008, 0.01, 0x55555c, 0.7)
    s.fill(s.cov(y - 0.225), 0x25252a)
    street(s, 0.2, 1.15)
    if head:                                              # (the cover over the first wheels: one with the nose, a dark gap behind and over it, its foot dark under a bright line)
        a = np.full_like(y, 9.9) if front else s.u
        gap = s.cov(s.rr(7.80, 14.0, -0.4, 0.640, 0.09, a))
        t = np.clip((8.55 - a) / 0.70, 0, 1)
        lid = y - 0.612 + 0.62 * (1 - np.sqrt(1 - t ** 2.2 * 0.999))
        in_ = s.cov(lid) * s.cov(7.87 - a)
        s.fill(gap * (1 - in_), 0x101013)
        s.fill(in_ * s.cov(y - 0.335), 0x3a3b42); s.line(np.where((in_ > 0.5), y - 0.342, 1.0), 0.020, 0xc3c7ce)


def lowglass(s, o, body):
    """Red how clear, green how pale, blue how much of the livery's blue."""
    a, y = s.a, s.y
    front = s.ch.at == 'front'
    clear, pale = np.zeros_like(y), np.full_like(y, 0.05)
    dark = lambda m, v, k=1.0: pale.__iadd__((v - pale) * m * k)
    line = lambda d, w, v, k=1.0: dark(s.cov(np.abs(d) - max(w, 1 / s.ppm) / 2), v, k * w / max(w, 1 / s.ppm))
    if front:
        d = s.rr(-0.90, 0.90, 1.44, 2.49, 0.10)
        clear = s.cov(d)
        # (a fringe of fine dots goes over from the black into the clear)
        clear *= 1 - 0.75 * ramp(d, -0.075, -0.005)
        line(s.b - 1.415, 0.010, 0.30, 0.8)
        dark(s.cov(s.rr(-0.58, 0.58, 2.50, 2.77, 0.02)), 0.0)
        s.c = np.stack([clear, pale, clear * 0], -1)
        return
    head = body == 'head'
    wins = (HWIN if head else MWIN)[o]
    doors = (T.HDOORS if head else T.MDOORS) if o > 0 else ()
    for i, (p, q) in enumerate(wins):
        d = s.rr(p + 0.035, q - 0.035, 1.20, 2.385, 0.07)
        c = s.cov(d) * (1 - 0.5 * ramp(d, -0.05, 0.0))
        if q - p > 1.05 and (i + (o > 0)) % 2 == 0:          # (a flap to open along its top, in a pale frame)
            e = s.rr(p + 0.10, q - 0.10, 2.06, 2.355, 0.05)
            f = s.cov(np.abs(e) - 0.011)
            c = c * (1 - f); dark(f, 0.42)
            m = s.cov(np.abs(a - (p + q) / 2) - 0.011) * s.cov(e)
            c = c * (1 - m); dark(m, 0.42)
        clear = np.maximum(clear, c)
    seams = [2.22, 4.21, 6.12, 7.86, 8.88] if head else [-3.29, -1.63, 0.09, 1.38, 3.08]
    for u in seams:
        if all(abs(u - d) > T.DOOR for d in doors):
            line(a - u, 0.013, 0.34)
    line(y - 2.43, 0.012, 0.22)
    if head:                                              # (the cab's window, cut slantwise before the front post)
        lead = 9.98 - (y - 1.42) * 0.52
        d = np.maximum(np.maximum(9.06 - a, a - lead), np.maximum(1.30 - y, y - 2.385))
        clear = np.maximum(clear, s.cov(d) * (1 - 0.5 * ramp(d, -0.05, 0.0)))
        line(np.where(a > 8.9, a - lead - 0.05, 1.0), 0.012, 0.25)
    for d in doors:
        door = s.cov(s.rr(d - T.DOOR, d + T.DOOR, 0.9, 2.60, 0.07))
        clear *= 1 - door
        for w in (-1, 1):
            e = s.rr(*sorted((d + w * 0.085, d + w * (T.DOOR - 0.045))), 1.17, 2.47, 0.06)
            clear = np.maximum(clear, s.cov(e) * (1 - 0.5 * ramp(e, -0.04, 0.0)))
        line(np.abs(s.rr(d - T.DOOR, d + T.DOOR, 0.9, 2.60, 0.07)), 0.014, 0.30)
        for w in (-1, 1):
            m = s.cov(np.abs(a - d - w * 0.045) - 0.027) * s.cov(y - 2.56)
            clear *= 1 - m; dark(m, 0.92)
    s.c = np.stack([clear, pale, clear * 0], -1)


def lowroof(s, body):
    y = s.y
    s.fill(np.ones_like(y), WHITE)
    s.line(y - 2.815, 0.016, 0x3a3a40, 0.9)
    s.fill(ramp(y, 3.10, 3.24), 0xb5b4ba)
    for u in (np.arange(0.5, 10, 1.62) if body == 'head' else np.arange(-4.7, 4.8, 1.566)):
        s.line(s.a - u, 0.010, 0x55555c, 0.6)
    s.line(y - 3.115, 0.012, 0x6b6b72, 0.6)
    if body == 'head':                                    # (the black round the windscreen reaches up over the roof's edge)
        d = np.maximum(y - 3.07, 8.72 + 1.9 * np.maximum(0, y - 2.80) - s.u)
        s.fill(s.cov(d), INK); s.line(d, 0.012, 0x55555c, 0.7)
    n = (noise(s.a, s.b, 0.9, 1) + noise(s.a, s.b, 0.37, 3) * 0.6 + noise(s.a, s.b, 0.13, 2) * 0.35 + noise(s.a, s.b, 0.05, 0) * 0.2) / 2.15
    s.fill(np.clip((n - 0.40) * 0.9, 0, 0.3) * ramp(y, 2.95, 3.3), 0x6f6a66)
    runs = noise(s.a, s.b * 0.08, 0.05, 2) * noise(s.a, s.b * 0.2, 0.5, 1)
    s.fill(np.clip((runs - 0.36) * 0.6, 0, 0.16), 0x6f6a66)


def folds(s):
    k = 0.5 - 0.5 * np.cos((s.a + T.GAP) / (2 * T.GAP) * 9 * 2 * np.pi)
    s.fill(np.ones_like(k), 0x57504a); s.fill(k, 0xb9ae9f)
    s.fill(np.clip((np.abs(s.a) - T.GAP + 0.05) / 0.02, 0, 1), 0x2b2b30)
    s.c *= (0.85 + 0.15 * ramp(s.b, 0.3, 1.0))[..., None]


# ---------------------------------------------------------------- the old four axle tram
def foot(u):
    """How high its blue foot reaches: level, and climbing in a wedge towards its tail."""
    return T.TFOOT + 0.62 * np.clip((-4.3 - u) / 2.6, 0, 1) ** 1.15


LOUVRES = {1: [(1.25, 1.75), (-1.75, -1.25)], -1: [(0.55, 1.05), (1.13, 1.63), (1.71, 2.21)]}


def oldpaint(s, o, end=None):
    y, u = s.y, s.u
    front = s.ch.at == 'front'
    f = foot(u) if not front else np.full_like(y, T.TFOOT if end == 'n' else 1.335)
    s.fill(np.ones_like(y), WHITE)
    s.fill(s.cov(y - f), BLUE)
    s.fill(s.cov(T.TBELT - y), BLUE)
    s.line(y - f, 0.010, 0x24304f, 0.55)
    s.line(y - T.TBELT, 0.022, 0x9fa3ab, 0.9); s.line(y - T.TBELT + 0.018, 0.010, 0x2c3554, 0.6)
    if not front:
        for x in np.arange(-6.05, 6.2, 1.5575):              # (its plates, screwed on: a joint under every post)
            s.line(np.where(y < 1.5, s.a - x, 1.0), 0.010, 0x3a3f4c, 0.6)
        for a, b in LOUVRES[o]:
            d = s.rr(a, b, 1.03, 1.30, 0.015)
            k = 0.5 + 0.5 * np.cos((y - 1.03) / 0.045 * 2 * np.pi)
            s.fill(s.cov(d) * k ** 2, 0x4d5058, 0.85)
        for a, b in ((4.35, 4.95), (-5.2, -4.7)) if o < 0 else ():
            s.ring(s.rr(a, b, 0.80, 0.98, 0.02), 0.009, 0x55555c, 0.8)
        for x in (-5.72, -2.0, 2.0, 5.78) if o < 0 else (-1.0, 1.0):
            s.fill(s.cov(s.rr(x - 0.05, x + 0.05, 0.80, 0.85, 0.01)), 0xe08a3a)
        for a, b in T.TWIN[o]:                            # (the black rubber round a window)
            s.fill(s.cov(s.rr(a, b, T.TSILL + 0.012, T.THEAD - 0.012, 0.10) - 0.020), RUBBER)
        for d in T.TDOORS if o > 0 else ():
            e = s.rr(d - T.TD, d + T.TD, 0.38, 2.46, 0.01)
            s.fill(s.cov(e - 0.018), 0x24304f, 0.7); s.fill(s.cov(e), 0xf0f0f2)
            for i in range(5):
                s.line(np.where(e < 0, s.a - d + T.TD - i * T.TD / 2, 1.0), 0.016, RUBBER, 0.8)
            for i in range(4):
                x = d - T.TD + (i + 0.5) * T.TD / 2
                for b0, b1 in ((0.60, 1.27), (1.40, 2.34)):
                    p = s.rr(x - 0.10, x + 0.10, b0, b1, 0.09)
                    s.fill(s.cov(p - 0.018), RUBBER); s.fill(s.cov(p), 0x3b4048)
        s.line(y - 2.52, 0.018, 0x24304f, 0.7); s.line(y - 2.545, 0.010, 0xa9b9e2, 0.5)
    else:
        s.line(y - 0.82, 0.03, 0x1c2747, 0.75)
        s.line(np.where(np.abs(s.v) < 0.98, y - 0.665, 1.0), 0.012, 0xa9b9e2, 0.5)
        if end == 'n':
            for w in (-1, 1):
                q = np.hypot(s.v - w * 0.63, y - 1.02)
                s.fill(s.cov(q - 0.175), 0x55555c, 0.35)
                s.fill(s.cov(s.rr(w * 0.63 - 0.14, w * 0.63 + 0.14, 1.27, 1.32, 0.02)), 0xd99544)
                s.ring(s.rr(-0.24, 0.24, 1.30, 1.42, 0.02), 0.010, 0x8d8c90, 0.8)
        else:
            s.ring(s.rr(-0.36, 0.36, 0.90, 1.26, 0.03), 0.012, 0x1c2747, 0.7)
            for x in range(6):
                s.line(np.where(np.abs(s.v) < 0.30, y - 0.98 - 0.04 * x, 1.0), 0.016, 0x1c2747, 0.6)
    band = (y > T.TSILL) & (y < T.THEAD)
    s.fill(s.cov(y - 0.37), 0x1c2747, 0.7)
    street(s, 0.34, 1.35, 1.25)
    s.c[band] *= 0.98


def oldglass(s, o, end=None):
    a, y = s.a, s.y
    front = s.ch.at == 'front'
    clear, pale, blue = np.zeros_like(y), np.full_like(y, 1.0), np.ones_like(y)

    def pane(d, bars=()):
        nonlocal clear, pale, blue
        rim, fr, c = s.cov(d - 0.022), s.cov(d), s.cov(d + 0.030)
        pale += (0.03 - pale) * rim; blue *= 1 - rim
        pale += (0.62 - pale) * fr
        clear = np.maximum(clear * (1 - rim), c)
        pale += (0.05 - pale) * c
        for e, v in bars:
            m = s.cov(e) * c
            clear *= 1 - m; pale += (v - pale) * m
    if front:
        if end == 'n':
            pane(s.rr(-0.575, 0.575, T.TSILL + 0.02, T.THEAD - 0.015, 0.09))
            for w in (-1, 1):
                pane(s.rr(*sorted((w * 0.68, w * 1.6)), T.TSILL + 0.02, T.THEAD - 0.015, 0.09))
        else:
            pane(s.rr(-0.60, 0.60, T.TSILL + 0.02, T.THEAD - 0.015, 0.09))
            for w in (-1, 1):
                pane(s.rr(*sorted((w * 0.71, w * 1.6)), T.TSILL + 0.02, T.THEAD - 0.015, 0.09))
    else:
        for p, q in T.TWIN[o]:
            pane(s.rr(p, q, T.TSILL + 0.012, T.THEAD - 0.012, 0.10), [(np.abs(y - 2.11) - 0.016, 0.66), (np.maximum(np.abs(a - (p + q) / 2) - 0.014, 2.11 - y), 0.66)])
        pane(s.rr(6.02, 7.6, T.TSILL + 0.02, T.THEAD - 0.015, 0.09)); pane(s.rr(-7.6, -6.05, T.TSILL + 0.02, T.THEAD - 0.015, 0.09))
        if o < 0:
            pane(s.rr(5.52, 5.90, T.TSILL + 0.012, T.THEAD - 0.012, 0.08))
        for d in T.TDOORS if o > 0 else ():
            e = s.rr(d - T.TD, d + T.TD, 0.38, 2.46)
            m = s.cov(e)
            clear *= 1 - m; blue *= 1 - m; pale += (0.95 - pale) * m
            for i in range(4):
                x = d - T.TD + (i + 0.5) * T.TD / 2
                p = s.rr(x - 0.10, x + 0.10, 1.40, 2.34, 0.09)
                m = s.cov(p - 0.018); pale += (0.03 - pale) * m
                clear = np.maximum(clear, s.cov(p))
    s.c = np.stack([clear, pale, blue], -1)


def oldroof(s):
    y = s.y
    s.fill(np.ones_like(y), BLUE)
    s.fill(ramp(y, 2.86, 2.99), 0x5b6a93, 0.8)
    s.line(y - 2.705, 0.020, 0x1c2747, 0.7); s.line(y - 2.725, 0.010, 0xa9b9e2, 0.5)
    for u in np.arange(-5.45, 5.6, 1.5575):
        s.line(s.a - u, 0.012, 0x24304f, 0.5)
    n = (noise(s.a, s.b, 0.9, 1) + noise(s.a, s.b, 0.37, 3) * 0.6 + noise(s.a, s.b, 0.13, 2) * 0.35 + noise(s.a, s.b, 0.05, 0) * 0.2) / 2.15
    s.fill(np.clip((n - 0.38) * 1.0, 0, 0.36) * ramp(y, 2.7, 2.95), 0x6f675f)
    runs = noise(s.a, s.b * 0.08, 0.05, 2) * noise(s.a, s.b * 0.2, 0.5, 1)
    s.fill(np.clip((runs - 0.34) * 0.6, 0, 0.16), 0x6f6a66)


# ---------------------------------------------------------------- together
def painted():
    """{chart: (its colours, is it glass)}: paint as light, glass as it is told apart."""
    hold(R.SOFT)
    out = {}

    def one(name, f, skin, o=1, end='n', *more):
        s = Sheet(name, skin, o, end); f(s, *more); out[name] = s.c
    for o, l in ((1, 'R'), (-1, 'L')):
        one('SKIRTH' + l, lowpaint, T.HEAD, o, 'n', o, 'head'); one('GLASSH' + l, lowglass, T.HEAD, o, 'n', o, 'head')
        one('SKIRTM' + l, lowpaint, T.MID, o, 'n', o, 'mid'); one('GLASSM' + l, lowglass, T.MID, o, 'n', o, 'mid')
        one('SIDET' + l, oldpaint, T.OLD, o, 'n', o); one('GLASST' + l, oldglass, T.OLD, o, 'n', o)
    one('ROOFH', lowroof, T.HEAD, 1, 'n', 'head'); one('ROOFM', lowroof, T.MID, 1, 'n', 'mid'); one('ROOFT', oldroof, T.OLD)
    one('LFOOT', lowpaint, T.HEAD, 1, 'n', 0, 'head'); one('LSCREEN', lowglass, T.HEAD, 1, 'n', 0, 'head')
    one('TFRONT', oldpaint, T.OLD, 1, 'n', 0, 'n'); one('TBACK', oldpaint, T.OLD, 1, 't', 0, 't')
    one('TSCREEN', oldglass, T.OLD, 1, 'n', 0, 'n'); one('TWINDOW', oldglass, T.OLD, 1, 't', 0, 't')
    one('BELLOWS', folds, None)
    return out


def shades(sets=None, shown=lambda f: f.part != 'glass', samples=SAMPLES, reach=REACH):
    """How open each dot of the picture is, by Cycles, with everything standing round it; under 0 where no shape shows it. sets: the kits that stand together,
    [[(kit, where along u)...]...]; shown: which of their faces take part."""
    import bpy
    W, S = T.Chart.wide, T.Chart.tall
    total = np.full((S, W), -1.0, np.float32)
    for kits in sets or ([(T.lowhead(2), T.JOINT), (T.lowmid(2), 0.0)], [(T.tatra(2), 0.0)]):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.seed = 'CYCLES', 'CPU', samples, 26
        sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = reach
        img = bpy.data.images.new('ao', W, S, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
        img.pixels.foreach_set(np.zeros(W * S * 4, np.float32))
        mat = bpy.data.materials.new('m'); mat.use_nodes = True
        node = mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image = img; mat.node_tree.nodes.active = node
        obs = []
        for k, shift in kits:
            for lit in (True, False):
                fs = [f for f in k.f if bool(f.uv) == lit and shown(f)]
                V, F, N, UV = [], [], [], []
                for f in fs:
                    b = len(V)
                    V += [(p[0] + shift, -p[2], p[1]) for p in f.p]; F.append(tuple(range(b, b + len(f.p))))
                    if lit:
                        N += [(q[0], -q[2], q[1]) for q in f.smooth or [f.n] * len(f.p)]; UV += [(u, 1 - v) for u, v in f.uv]
                me = bpy.data.meshes.new('s'); me.from_pydata(V, [], F)
                ob = bpy.data.objects.new('s', me); sc.collection.objects.link(ob)
                if lit:
                    me.polygons.foreach_set('use_smooth', [True] * len(F))
                    me.normals_split_custom_set(N)
                    l = me.uv_layers.new(name='uv'); l.data.foreach_set('uv', [q for p in UV for q in p])
                    me.materials.append(mat); obs.append(ob)
        bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
        bpy.ops.object.select_all(action='DESELECT')
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        sc.render.bake.margin, sc.render.bake.use_clear = 5, True
        bpy.ops.object.bake(type='AO')
        px = np.zeros(W * S * 4, np.float32); img.pixels.foreach_get(px)
        px = px.reshape(S, W, 4)[::-1]
        got = px[..., 3] > 0.5
        total[got] = px[..., 0][got]
    return total


def together(ao=None):
    S = T.SIZE
    pic = np.ones((S, S, 3)); own = np.zeros((S, S), bool)
    for name, c in painted().items():
        ch = T.CH[name]
        box = (slice(ch.y, ch.y + ch.h), slice(ch.x, ch.x + ch.w))
        if ch.glass:
            pic[box] = np.clip(c, 0, 1)
        else:
            k = 1.0
            if ao is not None and name != 'BELLOWS':
                a = ao[box]; seen = a >= 0
                if name in ('SKIRTHR', 'SKIRTMR'):        # (nor what a door's posts shut in: the simpler forms have the posts in the paint)
                    u = ch.grid()[0]
                    seen = seen & np.all([np.abs(u - d) > 0.11 for d in (T.HDOORS if name == 'SKIRTHR' else T.MDOORS)], axis=0)
                if seen.any():                            # (what no shape shows takes the nearest dot's)
                    i = ndimage.distance_transform_edt(~seen, return_distances=False, return_indices=True)
                    a = ndimage.gaussian_filter(a[tuple(i)], 0.7)
                    k = (1 - SHADE * (1 - np.clip(a, 0, 1)))[..., None]
            pic[box] = enc(np.clip(c * k, 0, 1))
        own[box] = True
    return whole(pic, own, T.SPOTS)


def whole(pic, own, spots):
    """The picture in bytes: a white spot for what no chart shows, and every dot of nobody's the nearest one's."""
    for part, (x, y) in spots.items():
        box = (slice(y - 14, y + 14), slice(x - 14, x + 14))
        pic[box] = (1, 0, 0) if part == 'glass' else (1, 1, 1); own[box] = True
    i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)
    return (pic[tuple(i)] * 255 + 0.5).astype(np.uint8)


def view(pic, to):
    """Both trams, to look at before the game has them."""
    blue = ((0.85, 0.85, 0.87), soft(BLUE), None)
    studio(pic, to, T.SPOT, [(T.lowhead(2), T.JOINT, 0, 1, blue), (T.lowmid(2), 0, 0, 1, blue), (T.mirrored(T.lowhead(2)), -T.JOINT, 0, -1, blue), (T.tatra(2), 6, -9.0, 1, blue), (T.tatra(2), -8.9, -9.0, 1, blue)],
           {'front': ((21.5, 4.4, 1.7), (14.4, 0.2, 1.6), 40), 'side': ((8, 13, 1.8), (8, 0, 1.7), 26), 'joint': ((7.8, 5.2, 1.5), (4.6, 0.6, 1.5), 32), 'roof': ((14, 8, 7), (5, 0, 2.6), 32),
            'old': ((18.2, -4.2, 1.7), (11.4, -8.8, 1.5), 40), 'oldside': ((6, 0.0, 2.4), (6, -9, 1.5), 26), 'oldtail': ((-20.5, -4.6, 1.9), (-13, -8.8, 1.6), 36), 'oldnear': ((8.6, -4.4, 1.5), (9.6, -8.0, 1.1), 26)})


def studio(pic, to, spot, stands, looks, size=(1280, 720)):
    """Kits in a small studio. stands [(kit, u, v, which way round, (the glass's plain colour, the livery's first, its second or None))...]; looks {name: (the
    camera's u, v, y, what it looks at, its lens in mm)}."""
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'CYCLES', 'CPU', 20, True
    sc.render.resolution_x, sc.render.resolution_y, sc.view_settings.view_transform = *size, 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.62, 0.70, 0.85, 1); bg.inputs[1].default_value = 0.75
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy, sun.data.angle = 2.6, 0.03; sun.rotation_euler = (math.radians(50), 0, math.radians(35)); sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=200)
    path = os.path.join(to, 'atlas.png'); Image.fromarray(pic).save(path)
    img = bpy.data.images.load(path)

    def mat(name, rough, glass=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
        t = n.nodes.new('ShaderNodeTexImage'); t.image = img
        if glass:
            r = n.nodes.new('ShaderNodeSeparateColor'); n.links.new(t.outputs[0], r.inputs[0])
            a = n.nodes.new('ShaderNodeMix'); a.data_type = 'RGBA'; n.links.new(r.outputs[1], a.inputs[0]); a.inputs[6].default_value = (0.012, 0.012, 0.014, 1)
            plain, first, second = glass
            c = n.nodes.new('ShaderNodeValToRGB'); e = c.color_ramp.elements; n.links.new(r.outputs[2], c.inputs[0]); e[0].color, e[1].color = (*plain, 1), (*first, 1)
            if second:
                e.new(0.214).color = (*second, 1)            # (a half, as the picture is read here)
            n.links.new(c.outputs[0], a.inputs[7])
            d = n.nodes.new('ShaderNodeMix'); d.data_type = 'RGBA'; n.links.new(r.outputs[0], d.inputs[0]); n.links.new(a.outputs[2], d.inputs[6]); d.inputs[7].default_value = (0.05, 0.055, 0.06, 1)
            n.links.new(d.outputs[2], b.inputs[0]); img.colorspace_settings.name = 'sRGB'
        else:
            c = n.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'col'
            x = n.nodes.new('ShaderNodeMix'); x.data_type, x.blend_type = 'RGBA', 'MULTIPLY'; x.inputs[0].default_value = 1
            n.links.new(t.outputs[0], x.inputs[6]); n.links.new(c.outputs[0], x.inputs[7]); n.links.new(x.outputs[2], b.inputs[0])
        return m
    M = {'gloss': mat('p', 0.22), 'matt': mat('m', 0.75)}

    for k, u, v, turn, livery in stands:
        T.plainuv(k, spot)
        if livery not in M:
            M[livery] = mat('g', 0.03, livery)
        for part in dict.fromkeys(f.part for f in k.f):
            V, F, N, C, U = [], [], [], [], []
            for f in (f for f in k.f if f.part == part):
                b = len(V); V += [(turn * p[0] + u, turn * -p[2] - v, p[1]) for p in f.p]; F.append(tuple(range(b, b + len(f.p))))
                N += [(turn * q[0], turn * -q[2], q[1]) for q in f.smooth or [f.n] * len(f.p)]; C += [(*c, 1) for c in f.c]; U += [(a, 1 - b) for a, b in f.uv]
            me = bpy.data.meshes.new(part); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.normals_split_custom_set(N)
            me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', [q for c in C for q in c])
            me.uv_layers.new(name='uv').data.foreach_set('uv', [q for p in U for q in p])
            me.materials.append(M[livery if part in ('glass', 'screen') else 'matt' if part in ('matt', 'truckmatt', 'folds') else 'gloss'])
            sc.collection.objects.link(bpy.data.objects.new(part, me))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    for name, (c, t, mm) in looks.items():
        if ONLY and name not in ONLY:
            continue
        a, b = Vector((c[0], -c[1], c[2])), Vector((t[0], -t[1], t[2]))
        cam.location, cam.data.lens, cam.rotation_euler = a, mm, (b - a).to_track_quat('-Z', 'Y').to_euler()
        sc.render.image_settings.file_format, sc.render.filepath = 'JPEG', os.path.join(to, name + '.jpg')
        bpy.ops.render.render(write_still=True)


ONLY = ()


def main(args):
    global ONLY
    if 'view' in args:
        ONLY = [a for a in args[args.index('view') + 2:] if a != 'plain']
        return view(np.array(Image.open(OUT).convert('RGB')) if os.path.exists(OUT) and 'plain' not in args else together(), args[args.index('view') + 1])
    quick = 'quick' in args
    ao = None
    if not quick:
        ao = shades()
        if '--keep' in args:
            np.save('/tmp/trams-ao.npy', ao)
    pic = together(ao)
    im = Image.fromarray(pic)
    to = args[args.index('to') + 1] if 'to' in args else OUT
    im.save(to, quality=93, method=6) if to.endswith('.webp') else im.save(to)
    print(to, os.path.getsize(to) // 1024, 'KB', flush=True)
