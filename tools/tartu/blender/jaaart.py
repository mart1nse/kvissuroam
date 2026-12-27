"""What is painted on the walls of the Ice Age Centre in Äksi (Martin, 27 Dec 2026: "do a realism update to all the insides you are building or alreaedy built,
use whatever tools needed to get photos or layouts"): the storm behind the mammoth, the autumn steppe behind the elk and the cave lion, the Arctic behind the
polar bear with the map under its feet, the children's walls. Painted by code after photographs of the house (visittartu.com, "Ice Age Centre"), which were
looked at only: nothing of a photograph is in it.
`python3 tools/tartu/blender/jaaart.py` writes public/data/tartu/bake/halls/jaaart.webp; jaaaeg.py reads where the pieces lie (R)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
import numpy as np
from PIL import ImageFont
from artkit import ROOT, Sheet, cloud, dark, mix

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# a piece: x, y, w, h in dots
R = dict(storm=(8, 8, 1008, 520), steppe=(8, 540, 620, 340), arctic=(640, 540, 376, 180), strokes=(640, 732, 180, 180), beasts=(832, 732, 184, 180),
         world=(8, 892, 376, 124), card=(396, 892, 232, 124), screen=(640, 924, 180, 92), rock=(832, 924, 184, 92))
rnd = np.random.default_rng(12); U = rnd.uniform
col = lambda a, b, t: np.asarray(a, np.float32) + (np.asarray(b, np.float32) - np.asarray(a, np.float32)) * np.clip(t, 0, 1)[..., None]
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rgb = lambda c: (c >> 16 & 255, c >> 8 & 255, c & 255)


def lay(S, n, a):
    """A piece out of numbers; what is drawn next lies on it."""
    S.at(R[n]); S.field(a)


def mid(S, x, y, s, h, c):
    """Letters with their middle at x."""
    S.text(x - ImageFont.truetype(FONT, round(h * 13.7)).getlength(s) / 20, y, s, h, c, font=FONT)


def grass(S, n, foot, count, tones, tall, lean=0.3):
    W, H = R[n][2:]
    for i in range(count):
        t = (i / count) ** 0.8; y = foot + (H - foot) * t + 4; h = tall * (0.25 + 0.95 * t) * U(0.6, 1.2); x = U(0, W); c = dark(tones[int(U(0, len(tones)))], U(0.55, 1.2)); g = U(-lean, lean) * h
        S.poly([(x - 0.4 - 0.7 * t, y), (x + 0.4 + 0.7 * t, y), (x + g, y - h)], c)


def storm(S):
    """Great dark clouds with a lit rim standing over a dark plain, rain far off on the left."""
    w, h = 1008, 520; X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); f = cloud(w, h, [(3, 2, 1.0), (7, 4, 0.6), (15, 9, 0.35), (34, 20, 0.2), (80, 44, 0.11)], 5, wrap=False); g = cloud(w, h, [(5, 3, 1.0), (13, 8, 0.6), (31, 18, 0.35), (70, 40, 0.2)], 11, wrap=False)
    f = (f - f.min()) / np.ptp(f); g = (g - g.min()) / np.ptp(g); sky = col((38, 46, 56), (92, 104, 112), step(0.1, 0.95, Y) * 0.9 + 0.18 * g)
    for cx, cy, r, s in ((0.30, 0.46, 0.30, 1.0), (0.66, 0.36, 0.34, 1.12), (0.93, 0.56, 0.24, 0.9), (0.06, 0.24, 0.26, 0.8)):
        d = np.hypot((X - cx) * 1.35, (Y - cy) * (1.0 + 0.55 * (Y > cy))) / r; body = 1 - d + (f - 0.5) * 1.35; m = step(0.0, 0.16, body); up = np.clip((cy - Y) / r * 0.8 + (cx - X) / r * 0.35 + (g - 0.45) * 1.5, -0.6, 1.0); rim = step(0.34, 0.02, body) * step(-0.2, 0.5, up)
        lit = col((46, 53, 62), (150, 160, 162), 0.42 * step(-0.45, 0.95, up) + 0.75 * rim * s); sky = sky * (1 - m[..., None]) + lit * m[..., None]
    low = step(0.60, 0.80, Y); sky = col((0, 0, 0), (1, 1, 1), 1 - low)[..., :1] * sky + low[..., None] * col((120, 126, 118), (150, 150, 132), g); hill = 0.80 + 0.018 * np.sin(X * 11) + 0.012 * np.sin(X * 29 + 1); land = step(0.0, 0.006, Y - hill)
    far = 0.775 + 0.03 * np.abs(np.sin(X * 6.1 + 0.6)) * -1 + 0.012 * g; m = step(0, 0.006, Y - far); sky = sky * (1 - m[..., None]) + m[..., None] * col((66, 76, 82), (84, 92, 92), g); ground = col((86, 88, 62), (46, 50, 38), (Y - 0.8) / 0.2) * (0.75 + 0.5 * f[..., None]); lay(S, 'storm', sky * (1 - land[..., None]) + ground * land[..., None])
    grass(S, 'storm', 420, 5200, (0x6d6f48, 0x8a8552, 0x55603f, 0x9a8c58), 26)


def steppe(S):
    """Heavy lilac clouds, hills far off, the red and ochre of an autumn plain."""
    w, h = 620, 340; X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); f = cloud(w, h, [(3, 5, 1.0), (7, 12, 0.6), (17, 26, 0.3), (44, 50, 0.16)], 21, wrap=False); f = (f - f.min()) / np.ptp(f); sky = col((104, 108, 122), (214, 204, 196), 0.65 * step(0.0, 0.5, Y) + 0.95 * (f - 0.45)); sky = col(sky[..., :], (232, 200, 164), 0.55 * step(0.32, 0.48, Y))
    for top, amp, fr, c0, c1 in ((0.42, 0.055, 7, (104, 96, 124), (128, 114, 134)), (0.48, 0.045, 11, (92, 74, 88), (126, 92, 92)), (0.53, 0.02, 9, (134, 84, 58), (110, 66, 46))):
        e = top - amp * (np.sin(X * fr + top * 20) * 0.6 + np.sin(X * fr * 2.3 + 1) * 0.3); m = step(0, 0.008, Y - e); sky = sky * (1 - m[..., None]) + m[..., None] * col(c0, c1, f)
    p = step(0.55, 0.60, Y); sky = sky * (1 - p[..., None]) + p[..., None] * (col((166, 98, 56), (112, 68, 40), (Y - 0.55) / 0.45) * (0.7 + 0.6 * f[..., None])); lay(S, 'steppe', sky)
    grass(S, 'steppe', 196, 5600, (0xb56a36, 0xc98a44, 0x9a4e30, 0xd8a45c, 0x84502f, 0x8d7a3e), 30)


def arctic(S):
    w, h = 376, 180; X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); f = cloud(w, h, [(4, 4, 1.0), (11, 9, 0.5), (30, 20, 0.25)], 31, wrap=False); f = (f - f.min()) / np.ptp(f); a = col((172, 192, 186), (222, 230, 220), 0.6 * Y + 0.5 * f)
    for i, top in enumerate((0.52, 0.64, 0.78)): e = top - 0.05 * np.abs(((X * (5 + 2 * i) + 0.3 * i) % 1) - 0.5) * 2 + 0.03 * (f - 0.5); m = step(0, 0.01, Y - e); a = a * (1 - m[..., None]) + m[..., None] * col([(150, 178, 180), (184, 206, 206), (120, 158, 168)][i], (232, 240, 238), 0.8 * f)
    lay(S, 'arctic', a); W, H = R['arctic'][2:]; mid(S, W * 0.5, 30, 'ARKTIKA', 20, 0x3f6672); mid(S, W * 0.5, 56, 'MAAILMA PÕHJAPOOLNE SERV', 12, 0x54767e)


def children(S):
    """White boards with slanting strokes of pale blue; white boards drawn with outlines of beasts over patches of yellow and blue."""
    W, H = S.at(R['strokes']); S.rect(0, 0, W, H, 0xf1f4f5)
    for j in range(4):
        for i in range(4):
            a = (0.9, -0.55, 1.25, 0.35)[(i * 3 + j) % 4]
            for _ in range(26): x, y, l = 45 * i + U(0, 45), 45 * j + U(0, 45), U(5, 17); x1, y1 = x + l * math.cos(a), y + l * math.sin(a); x1, y1 = min(max(x1, 45 * i), 45 * i + 45), min(max(y1, 45 * j), 45 * j + 45); S.line([(x, y), (x1, y1)], U(0.7, 1.9), mix(0x9fcbe0, 0xffffff, U(0, 0.45)))
    for q in (45, 90, 135): S.rect(q, 0, q + 0.8, H, 0x5d6870)
    W, H = S.at(R['beasts']); S.rect(0, 0, W, H, 0xf3f3ee); S.poly([(0, 0), (60, 0), (74, 34), (40, 62), (0, 48)], 0xc4b640); S.poly([(100, H), (112, 96), (150, 74), (W, 84), (W, H)], 0x7fb2d2); S.poly([(20, 120), (70, 108), (88, 140), (30, 152)], 0xc4b640); I = 0x3a3d42
    S.line([(18, 88), (22, 62), (40, 48), (66, 48), (80, 60), (90, 58), (96, 66), (84, 74), (80, 92)], 1.6, I); [S.line([(x, 88), (x + 1, 116), (x + 8, 116)], 1.6, I) for x in (22, 36, 66, 78)]; [S.line([(x, 52), (x - 4, 62)], 0.9, I) for x in range(30, 76, 4)]
    for x, y, r in ((130, 108, 17), (160, 126, 14), (126, 150, 13), (164, 160, 15)): S.line([(x - r, y), (x, y - r * 0.45), (x + r * 0.7, y), (x + r * 1.1, y - r * 0.35), (x + r * 1.1, y + r * 0.35), (x + r * 0.7, y), (x, y + r * 0.45), (x - r, y)], 1.4, I); S.ell(x - r * 0.62, y - 1, 1.4, None, I); [S.line([(x - r * 0.2 + q, y - r * 0.25), (x - r * 0.05 + q, y + r * 0.25)], 0.8, I) for q in (0, 4, 8)]


def rest(S):
    w, h = 376, 124; X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); f = cloud(w, h, [(5, 3, 1.0), (13, 6, 0.6), (30, 14, 0.35), (70, 30, 0.2)], 41, wrap=False); f = (f - f.min()) / np.ptp(f); sea = step(0.50, 0.53, f); lay(S, 'world', col((226, 232, 226), (92, 140, 160), sea) * (0.95 + 0.1 * f[..., None])); W, H = R['world'][2:]; S.line([(0, 88), (W, 74)], 5, 0xd9793a); S.line([(60, H), (150, 0)], 2, 0xb04f86)
    W, H = S.at(R['card']); S.grade(0, 0, W, H, 0xf2f3f1, 0xdfe2e1); mid(S, W * 0.5, 26, 'TERE TULEMAST!', 14, 0x2f4a66); mid(S, W * 0.5, 42, 'Welcome', 9, 0x4a6076); S.grade(76, 56, 156, 112, 0x5f9fd0, 0xdfe8ec); S.poly([(76, 112), (96, 84), (112, 96), (130, 76), (156, 100), (156, 112)], 0xf2f6f8)
    for x in (14, 168):
        S.rect(x, 58, x + 50, 108, 0xe7dfca)
        for q in range(7): S.rect(x + 5, 64 + 6 * q, x + 5 + U(26, 40), 65.6 + 6 * q, 0x6d6a62)
    W, H = S.at(R['screen']); S.grade(0, 0, W, H, 0x4a3a9a, 0x8f5fc4); S.poly([(0, H), (0, 60), (30, 34), (56, 54), (92, 22), (126, 50), (150, 38), (W, 58), (W, H)], 0xcfc4f2); S.poly([(0, H), (0, 76), (46, 60), (100, 72), (W, 66), (W, H)], 0x7a86d8)
    w, h = 184, 92; f = cloud(w, h, [(6, 4, 1.0), (14, 9, 0.7), (34, 20, 0.5), (70, 40, 0.35)], 51, wrap=False); f = (f - f.min()) / np.ptp(f); lay(S, 'rock', col((92, 68, 50), (188, 150, 112), f))


if __name__ == '__main__':
    S = Sheet(1024, 1024, 0x30343a)
    for f in (storm, steppe, arctic, children, rest): f(S)
    S.end(); S.done(os.path.join(ROOT, 'public', 'data', 'tartu', 'bake', 'halls', 'jaaart.webp'), relief=0.4, noise=1.4)
