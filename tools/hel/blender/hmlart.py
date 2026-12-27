"""The painted and carved surfaces inside Hämeenlinna's sights, one picture for all of them (tools/tln/blender/artkit.py says how): the Antwerp cabinet of
Vanaja Church, its three carved fields and the small row under them; the altar picture of Hämeenlinna Church, an angel among dark rocks at dusk; the arched one on
Vanaja's wall; what hangs in the Art Museum (made up, nobody's work); a cell's posters, rug and books in the old prison. Looked at on photographs only and painted
anew; no face on anybody.

  python3 tools/hel/blender/hmlart.py       # public/data/hml/bake/halls/hmlart.webp, then the recipes that read R"""
import math
import os
import sys

import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
from artkit import ROOT, Sheet, cloud, dark, mix, rgb                      # noqa: E402

# the pieces: x, y, wide, high in the picture's pixels
R = dict(left=(4, 4, 204, 384), right=(4, 396, 204, 384), middle=(216, 4, 216, 610), row=(4, 788, 428, 64), angel=(440, 4, 228, 466), garden=(440, 478, 204, 338),
         a0=(676, 4, 168, 168), a1=(852, 4, 168, 168), a2=(676, 180, 168, 168), a3=(852, 180, 168, 168), a4=(676, 356, 168, 112), a5=(852, 356, 168, 112), a6=(652, 478, 120, 160), a7=(780, 478, 120, 160), a8=(908, 478, 112, 160),
         a9=(652, 646, 180, 120), a10=(840, 646, 180, 120), a11=(440, 824, 204, 196), a12=(652, 860, 180, 160), a13=(840, 860, 180, 160), rug=(4, 860, 200, 60), books=(212, 860, 220, 60), notes=(4, 928, 200, 92), times=(212, 928, 220, 92),
         **{f'p{i}': (652 + 61 * i, 774, 56, 78) for i in range(6)})
OAK, LIT, DEEP, GOLD = 0x7d4e2d, 0x9a6a3e, 0x2a1910, 0xb8842c
rnd = np.random.default_rng(12)


# ---------------------------------------------------------------- carved oak
def carved(s, x, y, h, col=OAK, lean=0.0, bow=0.0, arm=None, cloak=None):
    """Somebody in heavy robes cut out of oak, their foot at x, y; bow: how far they bend or kneel."""
    P = lambda a, b: (x + (a + lean * b + bow * b * b) * h, y - b * h * (1 - 0.35 * abs(bow))); col = mix(col, (LIT, 0x7a4a2a, OAK)[int(rnd.integers(3))], 0.4)
    s.poly([P(-0.2, -0.01), P(-0.19, 0.4), P(-0.17, 0.8), P(0.0, 1.03), P(0.17, 0.8), P(0.2, 0.4), P(0.22, -0.01)], DEEP, 40)
    s.poly([P(-0.17, 0.0), P(-0.15, 0.3), P(-0.115, 0.55), P(-0.14, 0.76), P(-0.05, 0.84), P(0.05, 0.84), P(0.14, 0.76), P(0.115, 0.55), P(0.16, 0.28), P(0.19, 0.0)], col, 178)
    for i in range(6): a = -0.13 + 0.053 * i; q = a * 0.72 + 0.03 * math.sin(i * 2.3 + x); s.line([P(a * 1.12, 0.02), P(a + 0.02 * math.sin(i + y), 0.26), P(q, 0.52), P(q * 0.8, 0.74)], max(1.4, 0.022 * h), dark(col, 1.3 if i % 2 else 0.6), 232 if i % 2 else 104)
    if cloak is not None: s.poly([P(-0.15, 0.78), P(0.02, 0.8), P(0.13, 0.5), P(0.09, 0.3), P(-0.02, 0.42), P(-0.15, 0.36)], cloak, 205); [s.line([P(-0.12 + 0.05 * i, 0.74), P(-0.03 + 0.04 * i, 0.44)], 0.018 * h, dark(cloak, 0.6), 130) for i in range(3)]
    if arm: s.line([P(0.1 * (1 if arm[0] > 0 else -1), 0.7), P(arm[0] * 0.6, arm[1] - 0.05), P(*arm)], 0.07 * h, dark(col, 1.15), 225); s.ell(*P(*arm), 0.035 * h, None, 0xb8957c, 235)
    s.ell(*P(0, 0.925), 0.082 * h, 0.092 * h, mix(col, 0x3a2416, 0.45), 200); s.ell(*P(0.012, 0.912), 0.05 * h, 0.066 * h, 0xb08c72, 228); s.ell(*P(0, 0.965), 0.07 * h, 0.045 * h, dark(col, 0.8), 215)
def canopy(s, x0, x1, y0, y1):
    """The fretwork over a scene: a small gable of beams with curls under it."""
    m = (x0 + x1) / 2; s.filled(x0, y0, x1, y1, 7, 1.7, 0x9a6236, 215)
    for i in range(3): [s.line([(m, y0 + (y1 - y0) * (0.22 + 0.24 * i)), (m + e * (x1 - x0) * 0.46, y0 + (y1 - y0) * (0.55 + 0.24 * i))], 3.4, (0xa8693a, 0x7a4a28)[i % 2], 236) for e in (-1, 1)]
    for i in range(9): x = x0 + (x1 - x0) * (i + 0.5) / 9; s.ring(x, y1, (x1 - x0) / 19, 1.8, 0xa56c3e, 225); s.ell(x, y1 + 4, 1.6, 2.6, 0xb27a48, 230)
def niches(s, x, w, y0, y1, n):
    """A post of small canopies, a little statue under each."""
    s.rect(x, y0, x + w, y1, 0x6d4326, 150); h = (y1 - y0) / n
    for i in range(n):
        y = y0 + h * i; s.rect(x + 2, y + h * 0.3, x + w - 2, y + h * 0.86, DEEP, 60); s.filled(x + 1, y + 2, x + w - 1, y + h * 0.3, 4.5, 1.3, 0xa56c3e, 220); s.rect(x, y + h * 0.86, x + w, y + h * 0.93, 0x9a6236, 225); [s.line([(x + w * q, y + h * 0.93), (x + w * 0.5, y + h)], 1.4, 0x8a5630, 200) for q in (0.1, 0.35, 0.65, 0.9)]
        carved(s, x + w * 0.34, y + h * 0.85, h * 0.5, LIT); carved(s, x + w * 0.68, y + h * 0.85, h * 0.47, LIT)
def ground(s, W, H, y): s.poly([(0, H), (0, y + 6), *[(x, y + 4 * math.sin(x * 0.09) + 3 * math.sin(x * 0.23)) for x in range(0, W + 9, 9)], (W, H)], 0x70492c, 165); [s.line([(x, y + 8 + 9 * q), (x + 16, y + 6 + 9 * q)], 1.6, 0x94623a, 205) for x, q in zip(rnd.random(16) * W, rnd.random(16))]
def field_(s, name):
    W, H = s.at(R[name]); s.rect(0, 0, W, H, DEEP, 40); s.filled(0, 0, W, H * 0.45, 8, 1.6, 0x5d3a22, 120); return W, H
def left(s):
    """The cross carried."""
    W, H = field_(s, 'left'); canopy(s, 34, W - 34, H * 0.2, H * 0.4); niches(s, 2, 30, H * 0.26, H * 0.62, 1); niches(s, W - 32, 30, H * 0.26, H * 0.62, 1); g = H * 0.9
    for x, h in ((58, 118), (96, 128), (150, 122)): carved(s, x, H * 0.72, h * 0.8, 0x74482a)
    s.line([(66, H * 0.44), (128, H * 0.72)], 15, 0x3a2214, 60); s.line([(66, H * 0.44), (128, H * 0.72)], 11, 0xb28654, 240); s.line([(48, H * 0.7), (146, H * 0.58)], 9, 0xa27646, 225); ground(s, W, H, g)
    carved(s, 34, g + 4, 142, OAK, 0.03, 0, (0.3, 0.62)); carved(s, 84, g + 8, 128, LIT, 0.12, 0.3, (0.32, 0.7), 0x9a6a3c); carved(s, 134, g + 10, 112, LIT, -0.05, -0.2, None, 0x86552f); carved(s, 176, g + 4, 140, 0x7a4c2c, -0.04, 0, (-0.34, 0.75)); s.line([(158, H * 0.52), (192, H * 0.62)], 3, 0xb5552f, 230); s.line([(6, H * 0.5), (42, H * 0.6)], 3, 0xb5552f, 230)
def middle(s):
    """Three crosses over a crowd, the mourners before them."""
    W, H = field_(s, 'middle'); [s.line([(x, 0), (x, H * 0.24)], 2.4, 0x7a4a28, 190) for x in range(40, W - 34, 9)]; canopy(s, 40, W - 40, H * 0.02, H * 0.16); niches(s, 2, 36, H * 0.1, H * 0.58, 3); niches(s, W - 38, 36, H * 0.1, H * 0.58, 3); m = W / 2
    for x, h, c in ((m - 36, 0.24, 0x9a4a2a), (m + 40, 0.24, 0x9a4a2a), (m, 0.19, 0x8a6a3a)):
        s.line([(x, H * (h - 0.02)), (x, H * 0.6)], 7, c, 200); s.line([(x - (30 if x == m else 17), H * h), (x + (30 if x == m else 17), H * h)], 6, 0xa88448, 215); y = H * h                        # (a body on each, pale and bare)
        for e in (-1, 1): s.line([(x, y + 14), (x + e * 14, y + 5), (x + e * (27 if x == m else 16), y - 1)], 5, 0xb09a86, 235)
        s.poly([(x - 9, y + 8), (x + 9, y + 8), (x + 6, y + 40), (x - 6, y + 40)], 0xb9a28c, 238); s.poly([(x - 9, y + 36), (x + 10, y + 34), (x + 8, y + 52), (x - 7, y + 50)], 0xd6c6a8, 246); [s.line([(x + e * 3, y + 48), (x + e * 5, y + 72), (x + e, y + 98)], 5.5, 0xb09a86, 232) for e in (-1, 1)]; s.ell(x + 2, y + 1, 6.5, 8, 0x4a3020, 235); s.ell(x + 2, y + 3, 4.4, 6, 0xb39a84, 244)
    for i, (x, y, h) in enumerate(((58, 0.60, 100), (92, 0.57, 92), (128, 0.58, 96), (160, 0.6, 102), (76, 0.72, 116), (112, 0.7, 108), (146, 0.72, 118))): carved(s, x, H * y, h, (OAK, 0x74482a, LIT)[i % 3], 0.02 * (i % 3 - 1), 0, (0.24, 0.9) if i in (3, 6) else None)
    s.line([(150, H * 0.42), (150, H * 0.72)], 3, 0xc2a070, 235); g = H * 0.93; ground(s, W, H, g)
    carved(s, 32, g + 4, 176, OAK, 0.0, 0, (0.2, 0.55)); carved(s, 78, g + 12, 138, LIT, 0.1, -0.14, None, 0x8d5c34); carved(s, 122, g + 6, 156, LIT, -0.02, 0.05, (0.18, 0.6)); carved(s, 158, g + 10, 142, 0x94603a, 0.08, 0, (0.25, 0.62), 0x7d4c2a); carved(s, 194, g + 4, 154, OAK, -0.03, 0)
def right(s):
    """The mourning."""
    W, H = field_(s, 'right'); canopy(s, 34, W - 34, H * 0.2, H * 0.4); niches(s, 2, 30, H * 0.26, H * 0.62, 1); niches(s, W - 32, 30, H * 0.26, H * 0.62, 1); s.ell(W * 0.52, H * 0.5, 60, 44, 0x5a3820, 90)
    for i, x in enumerate((62, 88, 116, 144)): carved(s, x, H * (0.74 + 0.02 * (i % 2)), 118, (0x74482a, OAK)[i % 2])
    g = H * 0.9; ground(s, W, H, g); carved(s, 104, g - 4, 122, LIT, 0, 0, None, 0x94603a); carved(s, 142, g - 2, 120, OAK, -0.05, -0.1)
    s.line([(82, H * 0.7), (100, H * 0.78), (128, H * 0.83), (164, H * 0.89)], 15, 0xa8927e, 236); s.line([(96, H * 0.75), (92, H * 0.86)], 6, 0xb09a86, 240); s.ell(78, H * 0.685, 9, 11, 0x5a3a26, 236); s.ell(80, H * 0.69, 6, 8, 0xb39a84, 246); s.poly([(110, H * 0.76), (136, H * 0.8), (132, H * 0.87), (108, H * 0.84)], 0xd0bf9f, 246)
    carved(s, 34, g + 6, 150, 0xa86a34, 0.04, 0.12, (0.26, 0.5), 0xb5743a); s.ring(28, H * 0.55, 14, 2.4, GOLD, 235); carved(s, 178, g + 6, 138, 0x7a4c2c, -0.03, 0, (-0.2, 0.62))
def row(s):
    """The small scenes under the great ones, and the gilt ledge over them."""
    W, H = s.at(R['row']); s.rect(0, 0, W, H, DEEP, 40); s.rect(0, 0, W, 4, GOLD, 230); n = 6
    for i in range(n):
        x0, x1 = W * i / n, W * (i + 1) / n; s.rect(x0, 0, x0 + 3, H, 0x8a5630, 215); s.rect(x1 - 3, 0, x1, H, 0x8a5630, 215); s.filled(x0 + 4, 5, x1 - 4, 18, 6, 1.5, 0xa56c3e, 225); [s.line([(x0 + 6 + 5 * j, 18), (x0 + 6 + 5 * j, 40)], 1.3, 0x6d4326, 130) for j in range(int((x1 - x0 - 12) / 5))]
        for j in range(4): carved(s, x0 + 13 + 15.5 * j, H - 3 + (j % 2) * 2, 36 + 5 * (j % 2), (OAK, LIT, 0x7a4a2a)[(i + j) % 3], 0, 0.1 * ((i + j) % 3 - 1))


# ---------------------------------------------------------------- the two altar pictures
def wash(s, name, top, mid, low, seed, k=0.24):
    """A dark old canvas: three tones down it with the strokes of a wide brush."""
    W, H = s.at(R[name]); t = np.linspace(0, 1, H)[:, None, None]; a, b, c = (np.array(rgb(q), np.float32) for q in (top, mid, low)); f = np.where(t < 0.45, a + (b - a) * t / 0.45, b + (c - b) * (t - 0.45) / 0.55); n = cloud(W, H, ((4, 7, 1), (12, 16, .6), (40, 24, .35)), seed)[..., None]; s.field(f * (1 - k + 2 * k * n)); return W, H
def folds(s, P, pts, col, n=7, w=2.4):
    """A robe: its shape, light and dark folds down it."""
    s.poly([P(*q) for q in pts], col); x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts); y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
    for i in range(n): x = x0 + (x1 - x0) * (i + 0.6) / n; u = (x0 + x1) / 2 + (x - (x0 + x1) / 2) * 0.45; s.line([P(x, y0 + 0.03 * (y1 - y0)), P((x + u) / 2 + 0.012 * math.sin(i * 3), (y0 + y1) / 2), P(u, y1 - 0.1 * (y1 - y0))], w, dark(col, 1.16 if i % 2 else 0.74))
def angel(s):
    """After the photographs of the altarpiece: a pale figure with wings by a dark tomb in the rocks, three women bent low before it, a burning evening sky behind."""
    W, H = wash(s, 'angel', 0x4a3a34, 0x7d4a30, 0x241b16, 5); P = lambda a, b: (a * W, (1 - b) * H)
    for i in range(30): x, y = rnd.random() * 0.5 - 0.05, 0.56 + 0.3 * rnd.random(); s.line([P(x, y), P(x + 0.28, y + 0.03 * rnd.random())], 6 + 5 * rnd.random(), mix((0xd98a4a, 0xb8603a, 0xe0a868)[i % 3], 0x5a4038, 0.35 + 0.5 * abs(y - 0.68) / 0.18 * 0.6))
    s.poly([P(0, 0.52), P(0.14, 0.56), P(0.24, 0.52), P(0.4, 0.5), P(0.4, 0.42), P(0, 0.4)], 0x3d302c); s.poly([P(1.02, 0.96), P(0.72, 0.9), P(0.62, 0.76), P(0.66, 0.6), P(0.52, 0.48), P(0.56, 0.3), P(0.7, 0.18), P(1.02, 0.12)], 0x2c241f); s.poly([P(0.7, 0.66), P(0.92, 0.7), P(1.02, 0.6), P(1.02, 0.26), P(0.74, 0.24), P(0.66, 0.44)], 0x15110f)
    for i in range(26): x, y = 0.6 + 0.42 * rnd.random(), 0.2 + 0.7 * rnd.random(); s.line([P(x, y), P(x + 0.07, y - 0.03)], 3, mix(0x4a3b30, 0x1d1714, rnd.random()))
    for i in range(60): x, y = 0.6 + 0.42 * rnd.random(), 0.78 + 0.22 * rnd.random(); s.ell(*P(x, y), 9 * rnd.random() + 4, None, mix(0x2f3020, 0x4a4428, rnd.random()))
    s.poly([P(0, 0.2), P(0.3, 0.17), P(0.62, 0.2), P(1, 0.16), P(1, 0), P(0, 0)], 0x2b2a1c); [s.line([P(q, 0.02 + 0.14 * z), P(q + 0.03, 0.05 + 0.14 * z)], 1.8, 0x55542f) for q, z in zip(rnd.random(50), rnd.random(50))]
    for k in range(8): r = 0.17 - 0.018 * k; s.ell(*P(0.4, 0.62), r * W, r * W * 1.25, mix(0x7d4a30, 0xf0d9a4, 0.1 + 0.08 * k))
    for e, l in ((-1, 1.0), (1, 0.86)):
        for i in range(9): a = 0.5 + 0.17 * i; s.line([P(0.4 + e * 0.05, 0.6), P(0.4 + e * (0.05 + 0.2 * l * math.cos(a - 0.5) * 0.8), 0.6 + 0.12 * math.sin(a) - 0.026 * i), P(0.4 + e * (0.05 + 0.24 * l * math.cos(a - 0.5) * 0.85), 0.6 + 0.09 * math.sin(a) - 0.045 * i)], 5.5, mix(0xefe4c8, 0xa88a68, i / 9))
    Q = lambda a, b: P(0.4 + a, 0.24 + b); folds(s, Q, [(-0.12, 0.0), (-0.09, 0.2), (-0.075, 0.33), (-0.04, 0.39), (0.04, 0.39), (0.08, 0.32), (0.075, 0.18), (0.13, 0.0)], 0xeadfbf, 8); s.line([Q(0.06, 0.35), Q(0.16, 0.42), Q(0.2, 0.5)], 8, 0xe6d6b4); s.ell(*Q(0.205, 0.515), 3.6, 4.4, 0xd9ae88); s.line([Q(-0.06, 0.35), Q(-0.12, 0.26), Q(-0.05, 0.21)], 8, 0xe0d0ac); s.ell(*Q(0, 0.43), 10, 12, 0xb88a4e); s.ell(*Q(0.008, 0.425), 6.5, 9, 0xe0b890)
    for x, y, h, c, d in ((0.66, 0.13, 0.27, 0x5c2f2b, -1), (0.82, 0.12, 0.24, 0x33404e, -1), (0.2, 0.08, 0.2, 0x4a3a2a, 1)):
        q = lambda a, b, x=x, y=y, h=h, d=d: P(x + d * a * h * 1.6, y + b * h); folds(s, q, [(-0.42, 0), (-0.38, 0.3), (-0.2, 0.62), (0.05, 0.76), (0.2, 0.66), (0.24, 0.4), (0.42, 0)], c, 7); s.ell(*q(0.17, 0.82), 10, 11, dark(c, 1.25)); s.line([q(0.12, 0.62), q(0.36, 0.56), q(0.42, 0.7)], 6, dark(c, 1.3)); s.ell(*q(0.43, 0.74), 3.4, None, 0xc49a78)
def garden(s):
    """The arched picture on Vanaja's north wall: somebody kneeling at night in a garden, a light falling on them."""
    W, H = wash(s, 'garden', 0x33393f, 0x3a3630, 0x211d17, 8); P = lambda a, b: (a * W, (1 - b) * H)
    for i in range(16): t = i / 16; s.poly([P(0.16 + 0.1 * t, 1.0), P(0.42 - 0.08 * t, 1.0), P(0.76 - 0.16 * t, 0.2), P(0.34 + 0.12 * t, 0.2)], mix(0x3a3a36, 0xb8a578, 0.12 + 0.6 * t * t))
    for i in range(70): x, y = rnd.random(), 0.5 + 0.5 * rnd.random(); (x < 0.2 or x > 0.7) and s.ell(*P(x, y), 6 + 9 * rnd.random(), None, mix(0x1c2119, 0x3d4430, rnd.random()))
    for x, w in ((0.08, 9), (0.88, 12)): s.line([P(x, 0.1), P(x + 0.02, 0.45), P(x - 0.02, 0.8)], w, 0x2b2119)
    s.poly([P(0, 0.24), P(0.35, 0.2), P(0.7, 0.24), P(1, 0.2), P(1, 0), P(0, 0)], 0x2e291c); s.poly([P(0.62, 0.18), P(0.66, 0.4), P(0.82, 0.44), P(0.98, 0.36), P(1, 0.16)], 0x4d4538)
    q = lambda a, b: P(0.5 + a, 0.14 + b); folds(s, q, [(-0.2, 0), (-0.19, 0.12), (-0.09, 0.3), (0.0, 0.36), (0.1, 0.32), (0.12, 0.18), (0.18, 0.0)], 0x8f3a34, 8); folds(s, q, [(-0.21, 0.0), (-0.2, 0.14), (-0.1, 0.31), (-0.03, 0.34), (-0.06, 0.16), (-0.02, 0.0)], 0x35507a, 5); s.line([q(0.06, 0.3), q(0.17, 0.25), q(0.2, 0.33)], 9, 0xa24a40); s.ell(*q(0.2, 0.35), 5, None, 0xd0a684); s.ell(*q(0.02, 0.41), 13, 15, 0x5a3a26); s.ell(*q(0.045, 0.415), 8, 11, 0xd0a684); s.ring(*q(0.02, 0.42), 19, 1.4, 0xe9cf8a)


# ---------------------------------------------------------------- what hangs in the museum
def scratch(s, name, base, ink, pale, seed):
    """A square of one strong colour, scored all over."""
    W, H = s.at(R[name]); r = np.random.default_rng(seed); n = cloud(W, H, ((6, 6, 1), (30, 30, .6), (80, 80, .5)), seed)[..., None]; s.field(np.array(rgb(base), np.float32) * (0.82 + 0.3 * n))
    for i in range(130): x, y, a = r.random() * W, r.random() * H, r.random() * 6.3; q = [(x + 9 * j * math.cos(a + 0.55 * math.sin(j * 0.9 + i)), y + 9 * j * math.sin(a + 0.55 * math.sin(j * 0.9 + i))) for j in range(5)]; s.line(q, 1.0 + 0.8 * r.random(), mix(base, (ink, pale)[i % 2], 0.35 + 0.35 * r.random()))
    [s.line([(0, y), (W, y + 2)], 5, ink) for y in (1, H - 3)]; [s.line([(x, 0), (x, H)], 5, ink) for x in (1, W - 2)]
def squares(s, name):
    """Grey, white, ochre, red and blue fields inside one round-cornered outline."""
    W, H = s.at(R[name]); r = np.random.default_rng(4); [s.rect(x, y, x + 26, y + 26, mix(0xc9c3b6, (0xa8b0b4, 0xb8a894)[int(r.integers(2))], r.random())) for x in range(0, W, 26) for y in range(0, H, 26)]; O = [(W / 2 + (W * 0.44) * abs(math.cos(t)) ** 0.75 * math.copysign(1, math.cos(t)) * (1 + 0.06 * math.sin(t)), H / 2 + (H * 0.45) * abs(math.sin(t)) ** 0.75 * math.copysign(1, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 60)]; s.poly(O, 0xe3e1d8)
    for q, c in (((0.3, 0.27, 0.64, 0.68), 0x99a0a4), ((0.32, 0.07, 0.66, 0.16), 0x9c3438), ((0.66, 0.16, 0.88, 0.36), 0xd69a3a), ((0.13, 0.17, 0.3, 0.33), 0x2b333f), ((0.29, 0.68, 0.63, 0.78), 0xdcae2a), ((0.1, 0.65, 0.28, 0.74), 0x9c3438), ((0.64, 0.7, 0.88, 0.79), 0x2c3a5c), ((0.3, 0.88, 0.66, 0.94), 0x2c3a5c)): s.rect(q[0] * W, q[1] * H, q[2] * W, q[3] * H, c)
    s.line([*O, O[0]], 3.4, 0x23262c)
def stripes(s, name):
    W, H = s.at(R[name]); s.rect(0, 0, W, H, 0xdfe3dc); [s.rect(0, y, W, y + 5, (0xb9c8bb, 0xe6b522)[(y // 10) % 3 == 1]) for y in range(0, H, 10)]
    for i in range(4): x = 12 + 44 * i; s.poly([(x, H), (x + 30, H), (x + 74, 0), (x + 44, 0)], 0xe9ebe4); [s.line([(x + 30 * q, H * (1 - q) - 4 * z), (x + 30 * q + 28, H * (1 - q) - 4 * z)], 1.2, 0x55585c) for q in (0.2, 0.5, 0.8) for z in range(5)]
    for i in range(3): y = 26 + 40 * i; s.ell(W - 24, y, 16, None, 0x3a3b40); [s.line([(W - 36 + 8 * j, y + 14), (W - 24 + 8 * j, y - 14)], 3, 0xe6e6e0) for j in range(3)]
def branches(s, name, base, ink, seed):
    """Branches that spread from the foot, small lights among them."""
    W, H = s.at(R[name]); r = np.random.default_rng(seed); n = cloud(W, H, ((4, 4, 1), (12, 12, .6)), seed)[..., None]; s.field(np.array(rgb(base), np.float32) * (0.7 + 0.5 * n))
    def go(x, y, a, l, w):
        if l < 9: s.ell(x, y, 3.4, None, mix(ink, 0xf0d890, 0.5 + 0.4 * r.random())); return
        q = (x + l * math.cos(a), y + l * math.sin(a)); s.line([(x, y), q], w, ink); [go(*q, a + e * (0.28 + 0.3 * r.random()), l * (0.72 + 0.1 * r.random()), w * 0.7) for e in (-1, 1)]
    go(W / 2, H + 4, -math.pi / 2, H * 0.27, 7)
def lands(s, name, bands, seed, sun=None):
    """Wide soft fields of colour one over another, as water and shores at evening."""
    W, H = s.at(R[name]); y = np.linspace(0, len(bands) - 1.001, H); n = cloud(W, H, ((3, 5, 1), (9, 20, .7)), seed); f = np.clip(y[:, None] + (n - 0.5) * 1.1, 0, len(bands) - 1.001); C = np.array([rgb(q) for q in bands], np.float32); i = f.astype(int); t = np.clip((f - i - 0.35) / 0.3, 0, 1)[..., None]; s.field((C[i] * (1 - t) + C[i + 1] * t) * (0.93 + 0.14 * cloud(W, H, ((50, 12, 1), (20, 40, .6)), seed + 1)[..., None]))
    if sun: s.ell(W * sun[0], H * sun[1], sun[2], None, sun[3])
def forest(s, name, seed):
    """Birch stems in the snow, blue shade between them."""
    W, H = s.at(R[name]); r = np.random.default_rng(seed); s.grade(0, 0, W, H * 0.7, 0xc3cdd4, 0xe9dccb); s.grade(0, H * 0.66, W, H, 0xf0efee, 0xc3cfdf)
    for i in range(24): x, z = W * r.random(), r.random(); w = 1.5 + 6 * z; s.line([(x, H * (0.68 + 0.28 * z)), (x + 5 * r.random() - 2, -4)], w, mix(0x9aa3ab, 0xf2ece2, 0.3 + 0.6 * z)); [s.line([(x - w * 0.4, y), (x + w * 0.2, y + 1)], 1.2, 0x3a3a3c) for y in r.random(int(3 + 8 * z)) * H * 0.7]; s.poly([(x - w, H * (0.68 + 0.28 * z)), (x + w, H * (0.68 + 0.28 * z)), (x + 30 + w, H * (0.76 + 0.3 * z)), (x + 26, H * (0.76 + 0.3 * z))], 0xaebed4)
def still(s, name):
    """A jug, pears and a cloth on a table."""
    W, H = s.at(R[name]); s.grade(0, 0, W, H * 0.6, 0x4c5a55, 0x6f7a6a); s.grade(0, H * 0.6, W, H, 0xb58a5a, 0x7a5232); s.poly([(W * 0.1, H * 0.62), (W * 0.62, H * 0.6), (W * 0.7, H * 0.84), (W * 0.3, H * 0.95), (W * 0.06, H * 0.82)], 0xe9e2d0)
    s.poly([(W * 0.5, H * 0.78), (W * 0.46, H * 0.55), (W * 0.52, H * 0.38), (W * 0.5, H * 0.24), (W * 0.68, H * 0.24), (W * 0.66, H * 0.38), (W * 0.74, H * 0.55), (W * 0.7, H * 0.78)], 0x3f6a86); s.line([(W * 0.67, H * 0.28), (W * 0.82, H * 0.4), (W * 0.72, H * 0.58)], 5, 0x3f6a86); s.line([(W * 0.51, H * 0.4), (W * 0.5, H * 0.7)], 5, 0x86aec4)
    for x, y, c in ((0.24, 0.72, 0xc9a23a), (0.36, 0.78, 0xb5622f), (0.85, 0.78, 0x9aa04a)): s.ell(W * x, H * y, 13, 12, dark(c, 0.7)); s.ell(W * x - 2, H * y - 2, 11, 10, c); s.ell(W * x - 5, H * y - 5, 4, 3.5, mix(c, 0xffffff, 0.45)); s.line([(W * x, H * y - 11), (W * x + 3, H * y - 18)], 2, 0x4a3420)
def rings(s, name, base, cols, seed):
    W, H = s.at(R[name]); r = np.random.default_rng(seed); n = cloud(W, H, ((5, 5, 1), (40, 40, .5)), seed)[..., None]; s.field(np.array(rgb(base), np.float32) * (0.88 + 0.22 * n))
    for i in range(9): x, y, q = W * (0.15 + 0.7 * r.random()), H * (0.15 + 0.7 * r.random()), 12 + 30 * r.random(); c = cols[i % len(cols)]; s.ell(x, y, q, None, mix(c, base, 0.25)); s.ring(x, y, q * 0.72, 2.4, mix(c, 0xffffff, 0.35)); s.ring(x, y, q * 0.4, 3.4, dark(c, 0.6))


# ---------------------------------------------------------------- small things
def rug(s):
    W, H = s.at(R['rug']); r = np.random.default_rng(9); [s.rect(x, 0, x + 5, H, mix((0xb5473a, 0x3f5f86, 0xe2d6b8, 0x4d7a56, 0xd9a03a, 0x2f2f3a)[int(r.integers(6))], 0xcfc4ae, 0.2), 120 + 60 * (x // 5 % 2)) for x in range(0, W, 5)]; [s.line([(0, y), (W, y)], 0.7, 0x6a6258, 90) for y in range(2, H, 4)]
def books(s):
    W, H = s.at(R['books']); s.rect(0, 0, W, H, 0x241c16); x = 1; r = np.random.default_rng(2)
    while x < W - 4: w = 4 + 6 * r.random(); h = H * (0.62 + 0.34 * r.random()); c = (0x8a3a30, 0x2f4a6a, 0xd9cfb8, 0x4a6a4a, 0xc99a3a, 0x3a3330, 0x7a5a7a, 0xb8b0a4)[int(r.integers(8))]; s.rect(x, H - h, x + w, H, c, 170); s.rect(x + 1, H - h * 0.85, x + w - 1, H - h * 0.74, mix(c, 0xf0e2b8, 0.6)); s.line([(x + w, H - h), (x + w, H)], 0.8, 0x1c1512, 90); x += w + 0.6
def notes(s):
    """A board of papers: lines that nobody can read."""
    W, H = s.at(R['notes']); s.rect(0, 0, W, H, 0xb9966a); r = np.random.default_rng(6)
    for x, y, w, h in ((8, 8, 44, 60), (58, 12, 36, 50), (100, 6, 52, 36), (100, 48, 24, 36), (130, 46, 60, 40), (160, 8, 32, 32), (10, 72, 40, 16)): s.rect(x + 1, y + 1, x + w + 1, y + h + 1, 0x7f6544); s.rect(x, y, x + w, y + h, (0xf4f0e4, 0xe9e2c8, 0xdbe4e6, 0xf0dcc8)[int(r.integers(4))]); s.rect(x + 4, y + 4, x + w * 0.7, y + 7, 0x3a4550); [s.line([(x + 4, q), (x + w * (0.55 + 0.35 * r.random()), q)], 1, 0x8a8a86) for q in range(int(y + 12), int(y + h - 3), 4)]; s.ell(x + w / 2, y + 2, 1.8, None, 0xb8402f)
def times(s):
    """The station's board: rows of lights that say no names."""
    W, H = s.at(R['times']); s.rect(0, 0, W, H, 0x14202c); s.rect(0, 0, W, 12, 0x24486a); r = np.random.default_rng(7)
    for j in range(8): y = 18 + j * 9; s.rect(6, y, 24, y + 4, 0xf0d060); s.rect(34, y, 34 + 40 + 60 * r.random(), y + 4, 0xe6eaec); s.rect(150, y, 160, y + 4, 0xe6eaec); s.rect(176, y, 188 + 22 * r.random(), y + 4, (0xe6eaec, 0xf0d060)[j % 3 == 1])
def posters(s):
    for i in range(6):
        W, H = s.at(R[f'p{i}'])
        if i == 0: s.grade(0, 0, W, H * 0.62, 0x5a8ab0, 0xe9c79a); s.rect(0, H * 0.6, W, H, 0x3a6a8a); s.poly([(6, H * 0.62), (22, H * 0.34), (34, H * 0.56), (44, H * 0.44), (W, H * 0.62)], 0x3f4f5a)
        if i == 1: s.rect(0, 0, W, H, 0xb5362c); s.poly([(8, 56), (14, 40), (36, 36), (50, 46), (50, 56)], 0xf0e6d0); s.ell(17, 57, 6, None, 0x1f1c1c); s.ell(42, 57, 6, None, 0x1f1c1c); s.rect(8, 8, 48, 16, 0xf0e6d0)
        if i == 2: s.rect(0, 0, W, H, 0x23222c); [s.line([(28, 40), (28 + 40 * math.cos(q), 40 + 40 * math.sin(q))], 3, (0xe0a83a, 0xc24a3a)[int(q * 3) % 2]) for q in np.arange(0, 6.3, 0.39)]; s.ell(28, 40, 11, None, 0xf0e2c0)
        if i == 3: s.rect(0, 0, W, H, 0xe6ded0); s.rect(5, 6, W - 5, 50, 0x5d7a4a); s.ell(28, 28, 13, None, 0xe9c23a); [s.line([(8, q), (W - 10, q)], 1.4, 0x6a665e) for q in (57, 62, 67)]
        if i == 4: s.grade(0, 0, W, H, 0x2c3a5c, 0x9a5a6a); [s.poly([(q, H), (q + 8, H), (q + 8, H - 14 - 24 * abs(math.sin(q))), (q, H - 14 - 24 * abs(math.sin(q)))], 0x1a2030) for q in range(0, W, 9)]; s.ell(40, 18, 7, None, 0xf0e2c0)
        if i == 5: s.rect(0, 0, W, H, 0xd9e2e4); s.poly([(28, 10), (46, 34), (38, 34), (38, 64), (18, 64), (18, 34), (10, 34)], 0x2f6a8a)


if __name__ == '__main__':
    s = Sheet(col=0x7a6a58)
    for f in (left, middle, right, row, angel, garden, rug, books, notes, times, posters): f(s)
    scratch(s, 'a0', 0xe6e6e2, 0x2c3036, 0xffffff, 1); scratch(s, 'a1', 0xe0a52a, 0x5a3c10, 0xf6d98a, 2); scratch(s, 'a2', 0xc4201e, 0x4a0c10, 0xf0785a, 3); squares(s, 'a3'); stripes(s, 'a4'); lands(s, 'a5', (0xd9c4a0, 0xc98a5a, 0x5a6a80, 0x2f4358, 0x6f8a90), 3, (0.7, 0.3, 9, 0xf0dca0))
    branches(s, 'a6', 0x7d8a72, 0x33261e, 5); forest(s, 'a7', 6); lands(s, 'a8', (0x2a3f5a, 0x41708a, 0x9cc0b8, 0xe6d8b4), 8); lands(s, 'a9', (0xb8cbd6, 0xe2d2b4, 0x6a8a62, 0x3d5a44), 11); rings(s, 'a10', 0x8f2f28, (0xe0a040, 0x2f3f5a, 0xe6d8c0), 7); still(s, 'a12'); lands(s, 'a13', (0xe6c23a, 0xe9d680, 0x4f7a60, 0x23383c, 0x9a3a34), 14)
    W, H = s.at(R['a11']); s.rect(0, 0, W, H, 0xe9d23a); [s.poly([(q, H), (q + 26, H * 0.4), (q + 60, H * 0.1), (q + 74, H * 0.5), (q + 66, H)], c) for q, c in ((-16, 0x1f2430), (44, 0x3a5a44), (92, 0x5a2f4a), (134, 0x24303c))]; [s.line([(rnd.random() * W, H * rnd.random()), (rnd.random() * W, H * rnd.random())], 2.2, (0xf2efe4, 0xd04a3a)[i % 2]) for i in range(26)]
    s.done(os.environ.get('ART') or os.path.join(ROOT, 'public/data/hml/bake/halls/hmlart.webp'), relief=1.0, noise=2.6, only=None)
