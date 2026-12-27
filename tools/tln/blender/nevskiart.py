"""The painted and gilded surfaces inside Alexander Nevsky's cathedral, one picture (artkit.py says how), after 35 photographs of the church (Wikimedia
Commons, "Interior of the Alexander Nevsky Cathedral, Tallinn"; for looking at only).

  python3 tools/tln/blender/nevskiart.py     # public/data/tln/bake/halls/nevskiart.webp, then nevski.py"""
import math
import os

import numpy as np
from artkit import ROOT, Sheet, dark, mix

# the pieces: x, y, wide, high in the picture's pixels
R = dict(screen=(0, 0, 704, 560), side=(712, 0, 312, 264), kiosk=(712, 272, 150, 330), case=(870, 272, 146, 290), panel=(0, 568, 128, 456), arch=(136, 568, 96, 288), words=(240, 568, 464, 40),
         cloth=(240, 616, 128, 176), floor=(376, 616, 256, 256), carpet=(712, 612, 304, 220), saint0=(240, 800, 40, 200), saint1=(284, 800, 40, 200), saint2=(328, 800, 40, 200), rail=(640, 616, 64, 48),
         candy=(136, 864, 24, 160), banner=(168, 864, 64, 150), door=(512, 880, 90, 140), christ=(712, 840, 200, 100), border=(612, 880, 92, 24), icon=(920, 840, 96, 130), blue=(712, 948, 200, 68))
GOLD, GILT, DEEP, CREAM, OLIVE, RED, WINE, BLUE = 0xa47a38, 0xcba35a, 0x5c3f1c, 0xe6dcc8, 0x9a8a4a, 0x9c4436, 0x7d2f40, 0x3f7f9c
ROBE = ((0x7d2f35, 0x2f4d76), (0xd9ccb4, 0x9a4a4a), (0x35608f, 0x8d3f4d), (0x3d6b5a, 0x7a4a86), (0x5d3f6d, 0xb58a4a), (0x35507f, 0x4d7a5a), (0x9c3b34, 0x3f5a4a), (0x4a5a8a, 0xa8653a))
SKY = ((0x3f7480, 0xb29a62), (0x6f8fae, 0xc7b48e), (0x4a6f8a, 0xa98f5c))


def niche(s, x, y, r, h, foot, k, **a):
    """An icon in a niche with a pointed arch: x its middle, foot its foot, r half its width, h the height of the whole."""
    top = 1.15 * r; p = [(x - r, foot), *s.keel(x, foot - h + top, r, top), (x + r, foot)]
    q = [(x + (a_ - x) * 1.13, foot - (foot - b) * 1.045 + (0 if b < foot else 0)) for a_, b in p]; s.poly(q, GILT, 215); s.poly([(x + (a_ - x) * 1.05, b) for a_, b in p], DEEP, 60)
    keep = s.im.copy(); hold = s.hi.copy(); s.rect(x - r, foot - h, x + r, foot, None, 110); s.saint(x - r, foot - h, x + r, foot, *ROBE[k % 8], sky=SKY[k % 3], seed=k, **a)
    from PIL import Image, ImageDraw
    m = Image.new('L', s.im.size, 0); ImageDraw.Draw(m).polygon(s.q(p), fill=255); keep.paste(s.im, (0, 0), m); s.im.paste(keep); hold.paste(s.hi, (0, 0), m); s.hi.paste(hold)


def carved(s, x0, y0, x1, y1, r=5.0, w=1.0, base=GOLD, up=128):
    s.rect(x0, y0, x1, y1, base, up); s.filled(x0, y0, x1, y1, r, w, mix(base, GILT, 0.75), up + 70)
def moulding(s, x0, x1, y0, y1): h = y1 - y0; [s.rect(x0, y0 + h * i / 4, x1, y0 + h * (i + 1) / 4, (GILT, GOLD, GILT, DEEP)[i], (230, 170, 205, 90)[i]) for i in range(4)]
def shaft(s, x, y0, y1, w): s.rect(x - w / 2, y0, x + w / 2, y1, GOLD, 200); [s.line([(x - w / 2, y), (x + w / 2, y - w * 0.8)], 1.0, DEEP, 120) for y in np.arange(y0 + 3, y1, 4.0)]; s.rect(x - w * 0.8, y0, x + w * 0.8, y0 + w, GILT, 235); s.rect(x - w * 0.8, y1 - w, x + w * 0.8, y1, GILT, 235)
def doors(s, x, foot, r, h, open_=False):
    """The royal doors: two leaves of openwork under a pointed arch, with small round icons."""
    p = [(x - r, foot), *s.keel(x, foot - h + 1.3 * r, r, 1.3 * r), (x + r, foot)]; s.poly([(x + (a - x) * 1.2, foot - (foot - b) * 1.05) for a, b in p], GILT, 225); s.poly([(x + (a - x) * 1.06, b) for a, b in p], DEEP, 60); s.poly(p, 0x8f6a2a, 120)
    for g in (-1, 1):
        a, b = sorted((x + g * 1.5, x + g * (r - 2)))
        for i in range(4): t = foot - 4 - (h * 0.72) * i / 4; u = foot - 4 - (h * 0.72) * (i + 1) / 4 + 3; s.rect(a, u, b, t, GILT, 210); s.rect(a + 2, u + 2, b - 2, t - 2, DEEP, 90); s.filled(a + 2, u + 2, b - 2, t - 2, 4.0, 1.0, GILT, 200)
        for i in (1, 2): c = (a + b) / 2, foot - 4 - h * 0.72 * (i + 0.5) / 4; s.ell(*c, (b - a) * 0.3, None, GILT, 230); s.ell(*c, (b - a) * 0.22, None, (0x5a7a8a, 0x8a5a4a)[i % 2], 160); s.ell(c[0], c[1] - 1, (b - a) * 0.09, None, 0xc99a74)
    s.line([(x, foot), (x, foot - h * 0.76)], 2.4, GILT, 240); s.ell(x, foot - h * 0.84, r * 0.34, None, GILT, 235); s.ell(x, foot - h * 0.84, r * 0.24, None, 0x4f7a94, 150); s.ell(x, foot - h * 0.85, r * 0.1, None, 0xc99a74)
def crest(s, x0, x1, y0, y1, n):
    """The openwork over the upper tier: crossing ribs in lozenges, a pinnacle over each."""
    s.rect(x0, y0, x1, y1, 0x5a3c16, 60); a = (x1 - x0) / n; h = y1 - y0
    for i in range(n):
        x = x0 + a * i; [s.line(p, 3.4, GILT, 220) for p in ([(x, y1), (x + a, y0 + h * 0.3)], [(x + a, y1), (x, y0 + h * 0.3)])]; s.ell(x + a / 2, y0 + h * 0.65, a * 0.17, None, GILT, 235); s.ell(x + a / 2, y0 + h * 0.65, a * 0.09, None, DEEP, 120)
        s.poly(s.keel(x + a / 2, y0 + h * 0.42, a * 0.36, h * 0.4), GILT, 225); s.poly(s.keel(x + a / 2, y0 + h * 0.42, a * 0.22, h * 0.24), GOLD, 120); [s.ell(x + g * a, y0 + h * 0.36, 3.2, 5.0, GILT, 230) for g in (0, 1)]
    moulding(s, x0, x1, y1 - 6, y1)


def screen(s):
    W, H = s.at(R['screen']); s.rect(0, 0, W, H, GOLD, 128); c = W / 2; base, sp, fr, up, co = H - 58, 0, 262, 100, 78
    # the foot: carved squares; the lower tier, saints in pointed niches; the royal doors
    carved(s, 0, H - 62, W, H, 9, 1.6); moulding(s, 0, W, H - 66, H - 60); moulding(s, 0, W, H - 6, H)
    for i in range(11): x = W * (i + 0.5) / 11; s.rect(x - 24, H - 54, x + 24, H - 12, GILT, 215); s.rect(x - 20, H - 50, x + 20, H - 16, 0x8f6420, 100); s.filled(x - 18, H - 48, x + 18, H - 18, 7, 1.7, GILT, 215)
    carved(s, 0, 262, W, H - 66, 6.0, 1.3)
    xs = [50, 148, 246]; k = 0
    for x in xs:
        for q in (x, W - x): niche(s, q, 0, 38, 184, H - 72, k, angel=x == 148); k += 1
    for x in (5, 99, 197): [shaft(s, q, 286, H - 68, 7) for q in (x, W - x)]
    doors(s, c, H - 8, 44, 268)
    # the frieze between, the upper tier: apostles two and two, Christ enthroned in the middle
    moulding(s, 0, W, 252, 262); carved(s, 0, 222, W, 252, 7, 1.7); s.rect(c - 74, 214, c + 74, 254, GILT, 220); carved(s, c - 70, 218, c + 70, 250, 6, 1.4); s.rect(c - 24, 224, c + 24, 246, GILT, 235); s.grade(c - 20, 227, c + 20, 243, 0x8a9ab0, 0xa07a5a); moulding(s, 0, W, 212, 222)
    carved(s, 0, 84, W, 212, 6, 1.3)
    for x in (47, 139, 231):
        for q in (x, W - x): niche(s, q, 0, 37, 118, 208, k, two=True); k += 1
    a, b = c - 68, c + 68; s.rect(a - 8, 78, b + 8, 212, GILT, 225); s.rect(a - 3, 84, b + 3, 208, DEEP, 80); s.saint(a, 87, b, 205, 0x9c3b34, 0x35507f, sky=(0xb59a9a, 0x8fa0b4), seed=77, throne=True, stand=False); s.rect(a, 87, b, 205, None, 120)
    for x in (5, 93, 185): [shaft(s, q, 92, 210, 6) for q in (x, W - x)]
    moulding(s, 0, W, 66, 82); crest(s, 0, W, 0, 68, 17)


def side(s):
    W, H = s.at(R['side']); s.rect(0, 0, W, H, GOLD, 128); c = W / 2
    carved(s, 0, H - 44, W, H, 8, 1.5); moulding(s, 0, W, H - 50, H - 44); carved(s, 0, 74, W, H - 50, 5.5, 1.2)
    for i, x in enumerate((26, 84)):
        for q in (x, W - x): niche(s, q, 0, 23, 122, H - 54, 20 + i * 3 + (q > c), angel=i == 0)
    for x in (4, 55, 112): [shaft(s, q, 90, H - 50, 5) for q in (x, W - x)]
    doors(s, c, H - 6, 36, 176); moulding(s, 0, W, 64, 74); carved(s, 0, 40, W, 64, 6, 1.4); moulding(s, 0, W, 34, 42)
    s.poly([(c - 70, 66), *s.keel(c, 60, 62, 60), (c + 70, 66)], GILT, 225); s.poly(s.keel(c, 62, 50, 46), 0x8f6420, 100); s.filled(c - 34, 30, c + 34, 62, 6, 1.5, GILT, 215); s.rect(c - 26, 36, c + 26, 58, GILT, 235); s.grade(c - 23, 39, c + 23, 55, 0x9aa6b8, 0xa88a62)
    for g in (-1, 1): crest(s, *sorted((c + g * 74, c + g * W / 2)), 18, 36, 3)


def kiosk(s):
    """An icon in a carved case against a pillar: grey-green and gold, a pointed gable over it."""
    W, H = s.at(R['kiosk']); c = W / 2; PALE = 0xa6a58c; s.rect(0, 0, W, H, 0xb9b3a4, 128); s.vine(4, 2, 34, 120, 1.0, (0x9a946c, 0xb08a5a)); s.vine(W - 34, 2, W - 4, 120, 1.0, (0x9a946c, 0xb08a5a))
    s.rect(10, 128, W - 10, H, PALE, 150); s.rect(4, H - 20, W - 4, H, dark(PALE, 0.8), 190); s.rect(4, H - 104, W - 4, H - 92, dark(PALE, 1.1), 215); s.rect(26, H - 86, W - 26, H - 28, dark(PALE, 0.85), 110); s.rect(c - 22, H - 78, c + 22, H - 36, DEEP, 90); s.filled(c - 20, H - 76, c + 20, H - 38, 9, 2.0, GOLD, 200)
    s.poly(s.keel(c, 124, 66, 96), GILT, 220); s.poly(s.keel(c, 124, 54, 74), PALE, 130); s.poly(s.keel(c, 124, 42, 56), GILT, 215); s.poly(s.keel(c, 124, 34, 44), 0x7a5f2a, 90); s.ell(c, 104, 13, 14, GILT, 240); s.filled(c - 30, 90, c + 30, 122, 7, 1.6, GOLD, 200)
    s.line([(c, 28), (c, 4)], 4, GILT, 235); s.line([(c - 9, 13), (c + 9, 13)], 4, GILT, 235); moulding(s, 2, W - 2, 122, 134)
    s.rect(18, 140, W - 18, H - 104, GILT, 225); s.rect(24, 146, W - 24, H - 110, 0x8f6420, 110); s.filled(24, 146, W - 24, H - 110, 6, 1.5, GILT, 215); s.rect(38, 160, W - 38, H - 124, DEEP, 70); s.saint(41, 163, W - 41, H - 127, 0x35507f, 0x9c3b34, sky=(0x5f8ab0, 0xc7a46a), seed=31, throne=True, stand=True); s.rect(41, 163, W - 41, H - 127, None, 110)
    for x in (13, W - 13): shaft(s, x, 138, H - 104, 9)


def case(s):
    """A tall icon case of dark carved wood."""
    W, H = s.at(R['case']); c = W / 2; WOOD, LIT = 0x3a2519, 0x6b4a30; s.rect(0, 0, W, H, 0xaaa193, 128); s.rect(8, 60, W - 8, H, WOOD, 150); s.poly([(2, 66), *s.keel(c, 62, W * 0.42, 60), (W - 2, 66)], WOOD, 200); s.poly(s.keel(c, 64, W * 0.31, 42), LIT, 110); s.filled(c - 30, 36, c + 30, 62, 8, 1.8, LIT, 215)
    s.rect(0, 62, W, 76, LIT, 215); s.rect(2, H - 82, W - 2, H - 70, LIT, 215); s.rect(18, H - 62, W - 18, H - 14, dark(WOOD, 0.7), 100); s.filled(20, H - 60, W - 20, H - 16, 11, 2.2, LIT, 200); s.rect(0, H - 12, W, H, WOOD, 200)
    s.rect(24, 84, W - 24, H - 90, 0xa8803a, 220); s.rect(30, 90, W - 30, H - 96, 0x2a1c14, 80); s.saint(34, 94, W - 34, H - 100, 0x8a7a4a, 0x7d2f35, sky=(0xc9b070, 0x9a7f42), seed=8); s.rect(34, 94, W - 34, H - 100, None, 110)
    for x in (14, W - 14): s.rect(x - 7, 80, x + 7, H - 84, LIT, 190); [s.line([(x - 7, y), (x + 7, y - 9)], 2.0, dark(WOOD, 0.8), 110) for y in range(90, H - 86, 9)]


def panel(s):
    """A pillar's side: a gold vine on cream, a round medal with a cross at its foot, a border of leaves."""
    W, H = s.at(R['panel']); s.rect(0, 0, W, H, 0xd6cfc0); s.rect(5, 0, W - 5, H, 0xb9b184); [s.poly([(x + g * 5, y), (x, y + 7), (x - g * 5, y)], CREAM) for x, g in ((11, 1), (W - 11, -1)) for y in range(2, H, 14)]; [s.ell(x, y + 10, 2, None, 0x8d7a3a) for x in (11, W - 11) for y in range(2, H, 14)]
    s.rect(18, 0, W - 18, H, 0xe9e0cd); s.line([(19, 0), (19, H)], 1.5, 0xb08a4a); s.line([(W - 19, 0), (W - 19, H)], 1.5, 0xb08a4a); s.vine(24, 6, W - 24, H - 116, 3.0, (0xb9924a, 0x9c9a62), flower=0xc77f5a)
    c, y = W / 2, H - 60; s.ell(c, y, 45, None, 0x9a8a4a); s.ell(c, y, 41, None, CREAM); s.ell(c, y, 37, None, 0xcdb98a); s.ell(c, y, 34, None, 0xdccfae)
    for a in (0, 1, 2, 3): t = a * math.pi / 2; p = lambda r, o: (c + r * math.cos(t) - o * math.sin(t), y + r * math.sin(t) + o * math.cos(t)); s.poly([p(3, -4), p(26, -7), p(32, 0), p(26, 7), p(3, 4)], 0xb07a2e); s.poly([p(8, -2), p(24, -3.5), p(27, 0), p(24, 3.5), p(8, 2)], 0xe0b860); s.ell(*p(18, 16 if a % 2 else 16), 3.4, None, OLIVE)
    s.ell(c, y, 7, None, RED); s.ell(c, y, 3.5, None, 0xe0b860)


def arch(s):
    """The arches' undersides: a paler gold with vines, round flowers between; an edge of small teeth."""
    W, H = s.at(R['arch']); s.rect(0, 0, W, H, 0xdccda4); s.rect(12, 0, W - 12, H, 0xd9c48c)
    for y in range(0, H, 12): [s.poly([(a, y), (b, y + 6), (a, y + 12)], c_) for a, b, c_ in ((0, 7, 0x9c5a4a), (W, W - 7, 0x9c5a4a))]; [s.ell(x, y + 6, 1.8, None, 0x5a8a94) for x in (10, W - 10)]
    s.vine(15, 34, W - 15, H - 34, 2.6, (0xa87d34, 0xb8954a), flower=0xb5683f)
    for y in (0, H): s.ell(W / 2, y, 26, None, 0xa87d34); s.ell(W / 2, y, 23, None, 0xe3d6b2); s.ell(W / 2, y, 16, None, 0x9c5a4a); s.ell(W / 2, y, 12, None, 0xd9b25c); [s.ell(W / 2 + 8 * math.cos(t), y + 8 * math.sin(t), 3, None, 0x8d5a2a) for t in np.arange(0.4, 6.4, math.pi / 2)]


def words(s):
    """The band of letters round the pillars: a line of the Beatitudes, red on ochre."""
    W, H = s.at(R['words']); s.rect(0, 0, W, H, 0x8f5a34); s.rect(0, 4, W, H - 4, 0xd2a86c); s.rect(0, 6.5, W, H - 6.5, 0xc99a5c); x = 8.0; t = 'БЛАЖЕНИ КРОТЦЫИ ЯКО ТІИ НАСЛѢДЯТЪ ЗЕМЛЮ ·'
    w = s.text(-4000, 0, t, 15.5, 0) ; s.text(x, H - 9.5, t, 15.5, 0x8a3226, (W - 12) / w)


def cloth(s):
    """The pillars below the band: painted hangings, pale, with small figures, gathered along the top."""
    W, H = s.at(R['cloth']); s.rect(0, 0, W, H, 0xd9d4c4); [s.grade(x, 0, x + 16, H, (0xe2ddcf, 0xcac4b2)[i % 2], (0xcac4b2, 0xe2ddcf)[i % 2], True) for i, x in enumerate(range(0, W, 16))]
    for j in range(6):
        for i in range(4): x, y = 16 + i * 32 + (16 if j % 2 else 0), 34 + j * 26; c = (0x9a8a4a, 0xa8623f, 0x6f8a8a)[(i + j) % 3]; [s.ell(x % W + a, y + b, 3.0, None, c) for a, b in ((0, -4), (0, 4), (-4, 0), (4, 0))]; s.ell(x % W, y, 1.8, None, 0xe9dcae)
    [s.poly([(x, 0), (x + 16, 13), (x + 32, 0)], 0xe9e4d6) for x in range(0, W, 32)]; [s.line([(x + 32 * t, 13 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 8)], 2.2, 0xb58d3f) for x in range(0, W, 32)]; [s.ell(x, 3, 3.6, None, 0x9c4436) for x in range(0, W + 1, 32)]; s.rect(0, H - 14, W, H, 0xb09c66); [s.ell(x, H - 7, 3, None, 0x9c4436) for x in range(8, W, 16)]


def floor(s):
    """Tiles laid on the slant, white with brown and dark red, a few ochre and blue ones: 4 m, sixteen tiles across a side."""
    W, H = s.at(R['floor']); n = 8; a = W / n; s.rect(0, 0, W, H, 0x9d9284); rnd = np.random.default_rng(9); T = {}
    for i in range(-n, 2 * n + 1):
        for j in range(-n, 2 * n + 1):
            x, y = (i + j) * a / 2, (i - j) * a / 2
            if not (-a < x < W + a and -a < y < H + a): continue
            key = (round(x % W), round(y % H)); c = T.get(key)
            if c is None: u = rnd.random(); c = T[key] = mix((0xe9e2d4 if (i % 2 == 0) == (j % 2 == 0) else (0x7a3a2c if (i // 2 + j) % 3 == 0 else 0x8f7a60) if u < 0.95 else 0xb98a4a), 0x9a8f80, 0.12 * rnd.random())
            h = a / 2 - 0.55; s.poly([(x, y - h), (x + h, y), (x, y + h), (x - h, y)], c)


def carpet(s):
    W, H = s.at(R['carpet']); c, y = W / 2, H / 2; s.rect(0, 0, W, H, 0x7a1f2a); s.rect(5, 5, W - 5, H - 5, 0xd3bd94); s.rect(8, 8, W - 8, H - 8, 0x8a2430)
    [s.ell(x, q, 2.6, None, 0xd3bd94) for x in range(16, W - 8, 11) for q in (15, H - 15)]; [s.ell(x, q, 2.6, None, 0xd3bd94) for q in range(26, H - 18, 11) for x in (15, W - 15)]; s.rect(22, 22, W - 22, H - 22, 0xd3bd94); s.rect(24, 24, W - 24, H - 24, 0x7a1f2a); s.filled(28, 28, W - 28, H - 28, 11, 1.6, 0xb9605a)
    for r, k in ((1.0, 0xe3d5b8), (0.93, 0x8a2430), (0.86, 0xe3d5b8), (0.62, 0x7a1f2a), (0.57, 0xd3bd94), (0.52, 0x94303a), (0.3, 0xe3d5b8), (0.26, 0x8a2430)): s.ell(c, y, W * 0.40 * r, H * 0.42 * r, k)
    for i in range(24): t = i * math.pi / 12; s.ell(c + W * 0.40 * 0.74 * math.cos(t), y + H * 0.42 * 0.74 * math.sin(t), 6, 5, 0x94303a if i % 2 else 0x5a7a6a)
    for i in range(12): t = i * math.pi / 6; s.ell(c + W * 0.40 * 0.41 * math.cos(t), y + H * 0.42 * 0.41 * math.sin(t), 5, 4, 0xe3c98a)
    [s.poly([(c + g * 2, y + 12), (c + g * 18, y - 8), (c + g * 16, y + 4), (c + g * 6, y + 16)], 0xe3c98a) for g in (-1, 1)]; s.ell(c, y + 3, 6, 11, 0xe3c98a)


def glass(s, i, robe, cloak):
    W, H = s.at(R[f'saint{i}']); s.rect(0, 0, W, H, 0x2a2430); s.grade(2, 2, W - 2, H - 2, 0xbfe0f0, 0xf0e6b8); [s.rect(2, y, W - 2, y + 7, c) for y, c in ((6, 0x5f9ad0), (18, 0xe0b850), (H - 36, 0xc0523f), (H - 24, 0x4f8fc0), (H - 12, 0xe8cf70))]
    s.saint(3, 26, W - 3, H - 34, robe, cloak, sky=(0xd3ecf6, 0xf3ecc9), seed=40 + i, stand=False, halo=0xffd85a)
    for y in range(10, H, 17): s.line([(0, y), (W, y)], 0.7, 0x2a2430)
    for x in (0.7, W - 0.7): s.line([(x, 0), (x, H)], 1.4, 0x2a2430)


def small(s):
    W, H = s.at(R['rail']); s.rect(0, 0, W, H, 0xe6dcc4, 140); s.rect(0, 0, W, 6, 0xf0e8d6, 215); s.rect(0, H - 7, W, H, 0xcfc4aa, 200)                 # (a low balustrade: cream, gilt grilles)
    for x in (5, 34): s.rect(x, 11, x + 25, H - 12, 0xb58d3f, 200); s.rect(x + 2, 13, x + 23, H - 14, 0x5f4a20, 80); [s.line([(x + 2 + a, 13), (x + 2 + a, H - 14)], 1.5, 0xd9b25c, 200) for a in (5.2, 10.5, 15.7)]; [s.line([(x + 2, q), (x + 23, q)], 1.5, 0xd9b25c, 200) for q in (20, 27)]
    W, H = s.at(R['candy']); s.rect(0, 0, W, H, 0xe8e4dc)
    for i, y in enumerate(range(-24, H + 24, 16)): s.poly([(0, y + 12), (W, y), (W, y + 8), (0, y + 20)], (0x4f93b8, 0xb8455a)[i % 2])
    W, H = s.at(R['banner']); s.rect(0, 0, W, H, 0x4a1f28); s.filled(2, 2, W - 2, H - 40, 9, 1.4, 0xb58d5a); s.ell(W / 2, 44, 25, 32, 0xc9a25a); s.saint(W / 2 - 19, 18, W / 2 + 19, 70, 0x9c3b34, 0x35507f, seed=12); [s.poly([(x, H - 40), (x + 21, H - 40), (x + 10, H)], c) for x, c in ((0, 0x5a2630), (21, 0x6a2f38), (42, 0x5a2630))]; [s.line([(x, 0), (x, H - 38)], 2, 0xc9a25a) for x in (1, W - 1)]
    W, H = s.at(R['door']); s.rect(0, 0, W, H, 0x7a4f30, 128); [s.line([(x, 0), (x, H)], 0.8, dark(0x7a4f30, 0.85)) for x in range(3, W, 5)]                                        # (a leaf of the west door: raised and carved panels)
    for y0, y1 in ((8, 62), (70, 86), (94, H - 8)): s.rect(9, y0, W - 9, y1, 0x5f3c24, 80); s.rect(14, y0 + 5, W - 14, y1 - 5, 0x94643f, 190); s.filled(20, y0 + 8, W - 20, y1 - 8, 10, 2.2, 0xa87850, 225)
    W, H = s.at(R['border']); s.rect(0, 0, W, H, 0xa8704a); s.rect(0, 3, W, H - 3, 0xdcc79c); [s.curl(12 + 23 * i, H / 2, 8, 0.5 + math.pi * (i % 2), 1 if i % 2 else -1, 1.5, (0xa8562f, 0x8a7a3a)[i % 2]) for i in range(4)]
    W, H = s.at(R['icon']); s.rect(0, 0, W, H, 0xc49a48, 200); s.filled(1, 1, W - 1, H - 1, 6, 1.4, GILT, 235); s.rect(11, 11, W - 11, H - 11, 0x4a2f18, 80); s.saint(14, 14, W - 14, H - 14, 0x35507f, 0x7d2f35, sky=(0xd9b968, 0xb58d42), seed=3); s.rect(14, 14, W - 14, H - 14, None, 110)
    W, H = s.at(R['blue']); s.rect(0, 0, W, H, 0x33788a); rnd = np.random.default_rng(4); [s.ell(rnd.random() * W, rnd.random() * H, 0.8 + rnd.random(), None, 0xd9c27a) for _ in range(46)]           # (the domes' sky with its small gold stars)


if __name__ == '__main__':
    s = Sheet(col=0x8a7a5a); screen(s); side(s); kiosk(s); case(s); panel(s); arch(s); words(s); cloth(s); carpet(s); small(s); floor(s)
    for i, c in enumerate(((0xb8323a, 0x8a2430), (0x2f6fc0, 0x9c2f3a), (0xc9b83a, 0x4f8a4a))): glass(s, i, *c)
    s.done(os.environ.get('ART') or os.path.join(ROOT, 'public', 'data', 'tln', 'bake', 'halls', 'nevskiart.webp'))
