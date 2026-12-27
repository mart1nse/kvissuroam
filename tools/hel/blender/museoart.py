"""The painted surfaces inside the National Museum of Finland, one picture (tools/tln/blender/artkit.py says how): the four fields of the entrance hall's vault
after Akseli Gallen-Kallela's Kalevala paintings of 1928 (forging the Sampo, its defence, the great pike, the field of vipers), looked at on photographs only and
painted anew with a few hundred strokes; the landscapes in gilt frames, the wall of dark woods of the painted room, an altar cabinet, leaves of old books.

  python3 tools/hel/blender/museoart.py     # public/data/hel/bake/halls/museoart.webp, then in_museo.py"""
import math
import os
import sys

import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
from artkit import ROOT, Sheet, cloud, dark, mix, rgb                      # noqa: E402

# the pieces: x, y, wide, high in the picture's pixels
R = dict(forge=(4, 4, 400, 452), sampo=(412, 4, 400, 452), pike=(4, 464, 400, 452), field=(412, 464, 400, 452), woods=(4, 924, 808, 96), view0=(820, 4, 200, 140), view1=(820, 152, 200, 140), view2=(820, 300, 130, 170), view3=(820, 478, 200, 140),
         altar=(820, 626, 200, 190), leaf0=(820, 824, 60, 84), leaf1=(888, 824, 60, 84), leaf2=(956, 824, 60, 84), cloth=(820, 916, 200, 104))
WIDE, HIGH = 8.4, 9.5                                                       # (a field of the vault, m: across its widest and from its foot up to the round light)


class Field:
    """One of the four, painted in metres: x from its middle, y up from its foot."""
    def __init__(self, s, name, cols, seed):
        self.s = s; W, H = s.at(R[name]); self.k = W / WIDE; self.r = np.random.default_rng(seed); a, b, c = (cloud(W, H, q, seed + i) for i, q in enumerate((((3, 4, 1), (9, 10, .5)), ((5, 5, 1), (16, 14, .6)), ((40, 12, 1), (90, 30, .7)))))
        C = [np.array(rgb(q), np.float32) for q in cols]; t = np.linspace(1, 0, H)[:, None]; m = np.clip((a - 0.5) * 3 + t * 1.6 - 0.3, 0, 1)[..., None]; n = np.clip((b - 0.52) * 4, 0, 1)[..., None] * 0.7; f = (C[0] * m + C[1] * (1 - m)) * (1 - n) + C[2] * n; s.field(f * (0.86 + 0.28 * c[..., None]))
    def P(self, q): return [((x + WIDE / 2) * self.k, (HIGH - y) * self.k) for x, y in q]
    def poly(self, q, col, rim=0.55, w=0.05):
        p = self.P(q); self.s.poly(p, col)
        if rim: self.s.line([*p, p[0]], w * self.k, dark(col, rim))
    def line(self, q, w, col): self.s.line(self.P(q), w * self.k, col)
    def ell(self, x, y, rx, ry, col, rim=0.55):
        (a, b), = self.P([(x, y)]); self.s.ell(a, b, (rx + 0.03) * self.k, (ry + 0.03) * self.k, dark(col, rim)) if rim else None; self.s.ell(a, b, rx * self.k, ry * self.k, col); self.s.ell(a - rx * self.k * 0.2, b - ry * self.k * 0.25, rx * self.k * 0.5, ry * self.k * 0.45, mix(col, 0xfff0d8, 0.18))
    def limb(self, q, w, col):
        self.line(q, w + 0.07, dark(col, 0.5)); self.line(q, w, col); self.line([(x - w * 0.15, y + w * 0.15) for x, y in q], w * 0.3, mix(col, 0xfff0d8, 0.22))
        for x, y in q: self.ell(x, y, w / 2, w / 2, col, 0)
    def man(self, x, y, h, way, cloth, skin, hair, arms, lean=0.0):
        """Somebody at work, seen from behind or bent over: a back, limbs, a head of hair. No face."""
        h *= 1.2; g, X = way, lambda a, b: (x + g * a * h + lean * b * h, y + b * h); self.limb([X(-0.05, 0.3), X(-0.22, 0.12), X(-0.12, -0.1)], 0.13 * h, dark(cloth, 0.8)); self.limb([X(0.08, 0.3), X(0.18, 0.1), X(0.05, -0.1)], 0.14 * h, cloth)
        self.poly([X(-0.16, 0.28), X(-0.2, 0.55), X(-0.13, 0.76), X(0.06, 0.8), X(0.19, 0.66), X(0.16, 0.4), X(0.12, 0.27)], cloth); [self.line([X(-0.12 + 0.07 * i, 0.32), X(-0.1 + 0.06 * i, 0.54), X(-0.04 + 0.03 * i, 0.72)], 0.03, dark(cloth, 0.68 if i % 2 else 1.25)) for i in range(4)]
        self.ell(*X(0.05, 0.9), 0.088 * h, 0.105 * h, hair); self.ell(*X(0.085, 0.885), 0.05 * h, 0.07 * h, mix(skin, hair, 0.3), 0)
        for a, b in arms: self.limb([X(0.1, 0.7), a, b], 0.085 * h, skin)


def forge(s):
    f = Field(s, 'forge', (0x6a3a30, 0x54332c, 0x8a4a34), 3); rnd = f.r
    for i in range(34):                                                    # (the fire, up out of the furnace)
        a = math.radians(12 + 156 * rnd.random()); l = 1.6 + 2.2 * rnd.random(); c = (0xd9722c, 0xe89a3a, 0xf2c25a, 0xb8482a)[i % 4]; b = a + 0.25 * math.sin(i * 1.7); f.line([(0.1 + 0.3 * math.cos(a), 5.6), (0.1 + l * 0.55 * math.cos(a), 5.6 + l * 0.55 * math.sin(a)), (0.1 + l * math.cos(b), 5.6 + l * math.sin(b))], 0.2 - 0.03 * (i % 4), c)
    f.ell(0.1, 6.0, 0.62, 0.7, 0xf6d878, 0); f.poly([(-1.15, 3.6), (-1.3, 4.8), (-0.8, 5.65), (0.9, 5.7), (1.35, 4.7), (1.2, 3.6)], 0x6f4436); f.poly([(-0.55, 4.3), (-0.45, 5.1), (0.05, 5.4), (0.55, 5.1), (0.65, 4.3)], 0xf0a640); f.ell(0.05, 4.7, 0.35, 0.3, 0xfbe08a, 0); [f.line([(-1.2 + 0.05 * i, 3.75 + 0.36 * i), (1.2 - 0.02 * i, 3.75 + 0.36 * i)], 0.03, 0x4a2a22) for i in range(3)]
    f.man(-2.2, 5.2, 2.3, 1, 0x7d4a34, 0xa8623f, 0x3a2620, [((-1.4, 6.5), (-0.95, 5.9))]); f.man(2.5, 5.0, 2.5, -1, 0x5f5a52, 0xb5714a, 0x55372a, [((1.7, 6.9), (2.1, 7.7)), ((1.6, 6.0), (1.1, 5.5))]); f.poly([(1.6, 7.6), (2.6, 8.1), (2.75, 7.75), (1.75, 7.3)], 0x8a8a84)
    f.man(-1.35, 2.7, 1.75, 1, 0x9a6a48, 0xb87850, 0x6a4a38, [((-0.6, 3.6), (-0.2, 3.3))]); f.man(1.2, 2.5, 1.8, -1, 0x80503c, 0xc08258, 0x3f2c24, [((0.5, 3.5), (0.1, 3.2))]); f.poly([(-0.5, 2.3), (0.5, 2.3), (0.35, 2.75), (0.65, 3.1), (-0.65, 3.1), (-0.35, 2.75)], 0x5a5c5e); f.man(0.0, 0.75, 1.5, 1, 0xa9805a, 0xb87a52, 0xb9a58a, [((0.35, 2.0), (0.1, 2.35))])
def sampo(s):
    f = Field(s, 'sampo', (0x8a5a34, 0x5a6468, 0xb87a42), 5); rnd = f.r
    for i in range(26): a = math.radians(200 + 140 * i / 25); f.line([(0.2, 6.2), (0.2 + 2.9 * math.cos(a), 6.2 + 2.0 * math.sin(a) + 0.4 * rnd.random())], 0.12, (0xd98a3a, 0xc9662c, 0xe9b85a)[i % 3])
    for g, n in ((1, 11), (-1, 7)):                                         # (the great bird: Louhi over the boat)
        for i in range(n):
            a = math.radians(4 + 82 * i / n); l = 2.6 - 0.9 * abs(i / n - 0.4); q = [(0.9 + g * 0.3 * math.cos(a), 6.6 + 0.3 * math.sin(a)), (0.9 + g * l * math.cos(a - 0.05), 6.6 + l * 0.95 * math.sin(a - 0.05)), (0.9 + g * (l + 0.25) * math.cos(a + 0.04), 6.6 + (l + 0.25) * 0.95 * math.sin(a + 0.04)), (0.9 + g * l * math.cos(a + 0.13), 6.6 + l * 0.95 * math.sin(a + 0.13))]
            f.poly(q, (0xc99a5a, 0x9a6a3c, 0xe0c08a)[i % 3]); f.line([q[0], q[2]], 0.04, 0x5f3f28)
    f.poly([(0.3, 5.5), (0.45, 6.9), (0.9, 7.4), (1.4, 6.9), (1.6, 5.7), (1.0, 5.1)], 0xd08a3c); [f.line([(0.5 + 0.2 * i, 5.6), (0.6 + 0.16 * i, 6.9)], 0.05, 0x8a5228) for i in range(5)]; f.ell(0.85, 7.5, 0.24, 0.28, 0xe0b070); f.poly([(0.65, 7.55), (0.35, 7.35), (0.62, 7.35)], 0xe9c25a)
    [f.poly([(0.5 + 0.35 * i, 5.2), (0.3 + 0.35 * i, 4.6), (0.42 + 0.35 * i, 4.55), (0.62 + 0.35 * i, 5.1)], 0xe9c878) for i in range(4)]
    f.poly([(-3.0, 4.6), (-2.6, 3.7), (-1.0, 3.2), (1.4, 3.3), (2.3, 4.1), (2.5, 4.9), (1.5, 4.1), (-1.0, 4.0), (-2.4, 4.5)], 0x7a4a30); [f.line([(-2.7 + 0.1 * i, 4.35 - 0.22 * i), (-0.8, 3.75 - 0.2 * i), (1.5, 3.85 - 0.2 * i), (2.3 - 0.1 * i, 4.4 - 0.22 * i)], 0.04, 0x4a2c1e) for i in range(3)]
    f.man(-1.9, 4.5, 3.0, 1, 0x4f7596, 0xc58a62, 0xd9d4c6, [((-1.6, 7.6), (-1.0, 8.3)), ((-0.9, 6.6), (-0.3, 6.4))], 0.05); f.line([(-1.0, 8.3), (0.6, 8.6)], 0.11, 0xc9ccc8); f.line([(-1.15, 8.05), (-0.9, 8.5)], 0.12, 0xb98a3a)
    for i in range(7): f.line([(-1.6 + 0.42 * i, 3.9), (-0.7 + 0.32 * i, 6.0)], 0.06, 0xe9d3a2); f.poly([(-0.78 + 0.32 * i, 5.95), (-0.6 + 0.32 * i, 6.4), (-0.6 + 0.32 * i, 5.95)], 0xd6d8d4)
    for i, (x, y, h, c) in enumerate(((-1.4, 3.4, 1.5, 0xb9543a), (-0.5, 3.3, 1.6, 0xd9a878), (0.45, 3.3, 1.5, 0x8a5a48), (1.3, 3.5, 1.4, 0xc98f62), (0.0, 1.1, 1.5, 0x8f7a6a), (-0.7, 1.9, 1.3, 0xa9744f), (0.65, 1.9, 1.3, 0x5f7480))): f.man(x, y, h, 1 if i % 2 else -1, c, 0xcf9468, (0x5a3a2a, 0xb98a4a, 0x3a2a24)[i % 3], [((x + 0.3, y + h * 0.9), (x + 0.1, y + h * 1.1))])
def pike(s):
    f = Field(s, 'pike', (0x9a8f7c, 0x7d7466, 0xb39c7e), 7)
    f.poly([(-3.4, 5.6), (-2.6, 6.5), (-0.8, 7.0), (1.2, 6.7), (2.5, 6.2), (3.4, 6.9), (3.2, 6.0), (3.6, 5.1), (2.5, 5.5), (1.2, 5.1), (-0.8, 4.95), (-2.5, 5.1)], 0x7d9090); f.poly([(-3.2, 5.55), (-2.4, 5.15), (-0.8, 5.0), (1.2, 5.15), (2.4, 5.55), (1.0, 5.6), (-1.0, 5.45)], 0xd9d0b8, 0)
    [f.line([(-2.0 + 0.36 * i, 6.55 - 0.05 * abs(i - 4)), (-1.85 + 0.36 * i, 6.1), (-1.95 + 0.36 * i, 5.75)], 0.045, 0x55686a) for i in range(11)]; [f.ell(-1.7 + 0.5 * i, 6.3 + 0.1 * (i % 2), 0.09, 0.07, 0xc9cbb0, 0) for i in range(8)]; f.line([(-3.4, 5.62), (-2.5, 5.75), (-2.1, 5.6)], 0.06, 0x3a3f3e); f.ell(-2.55, 6.05, 0.13, 0.13, 0xe9d9a0); f.ell(-2.55, 6.05, 0.05, 0.05, 0x1f1c1a, 0)
    for i, (x, y, h, g, c, k) in enumerate(((-2.3, 6.4, 2.0, 1, 0x6f6252, 0x8a7a68), (0.2, 6.9, 1.9, -1, 0x9a6a4a, 0xd0c4ae), (1.8, 6.5, 1.9, -1, 0x5f7a86, 0x55402f), (-1.0, 6.9, 1.8, 1, 0xc9bba0, 0x3f2f26), (-1.7, 3.4, 1.9, 1, 0xb0805a, 0x5a4030), (1.6, 3.3, 1.9, -1, 0xe0d2b4, 0x8a5a38), (0.2, 3.0, 1.9, 1, 0x8f8a80, 0xd9d2c2), (-0.5, 1.6, 1.5, 1, 0xa57a58, 0x4a342a), (0.35, 0.8, 1.6, -1, 0xcabfa8, 0xb99a6a))):
        f.man(x, y, h, g, c, 0xc99a74, k, [((x + g * 0.45, y + h * 0.75), (x + g * 0.75, y + h * (0.35 if y > 6 else 0.95)))])
    f.poly([(-0.6, 3.9), (0.9, 3.7), (1.15, 4.6), (0.3, 5.0), (-0.75, 4.7)], 0x9a6a3c); [f.line([(-0.45 + 0.24 * i, 4.0), (-0.5 + 0.27 * i, 4.65)], 0.03, 0xf0e2b8) for i in range(6)]; f.line([(-2.6, 3.0), (2.9, 4.9)], 0.1, 0x8a6a48)
def field(s):
    f = Field(s, 'field', (0x8a8660, 0x757650, 0x9c9468), 9); rnd = f.r
    for i in range(12): x = -0.5 + 0.38 * i; f.line([(-1.4 + 0.42 * i, 6.7 - 0.12 * i), (-0.75 + 0.22 * i, 4.4), (-0.2 + 0.08 * i, 2.2)], 0.2, (0x4a332a, 0x5f4234)[i % 2]); f.line([(-1.3 + 0.42 * i, 6.7 - 0.12 * i), (-0.67 + 0.22 * i, 4.4), (-0.13 + 0.08 * i, 2.2)], 0.05, 0x8a6048)
    for i in range(15): x, y = -3.0 + 0.42 * i, 7.75 + 0.25 * math.sin(i * 2.1); f.poly([(x - 0.3, y - 0.75), (x + 0.28, y - 0.7), (x + 0.33, y + 0.4), (x + 0.05, y + 0.95), (x - 0.3, y + 0.5)], (0xd99a34, 0xb8762a, 0xe6b84e, 0x3a342c)[i % 4]); [f.line([(x - 0.2 + 0.1 * z, y - 0.6 + 0.3 * rnd.random()), (x - 0.18 + 0.1 * z, y + 0.35)], 0.04, (0xf0cc6a, 0x5a3f22)[z % 2]) for z in range(5)]; f.line([(x, y - 1.05), (x + 0.02, y)], 0.07, 0xe4ddcc)
    for i in range(22): f.ell(1.5 + 0.42 * (i % 6) + 0.2 * (i // 6 % 2), 7.0 - 0.36 * (i // 6), 0.24, 0.2, (0xa8a79c, 0xc2c0b2, 0x8c8b84, 0xb5ab96)[(i * 3 + i // 6) % 4])
    W = 0xe6d9bc                                                            # (the white horse, going all out to the left)
    for q in ([(-1.7, 5.2), (-2.3, 4.75), (-2.9, 4.95)], [(-1.9, 5.2), (-2.6, 5.35), (-2.75, 4.9)], [(0.1, 5.2), (0.7, 4.6), (1.2, 4.7)], [(-0.1, 5.1), (0.25, 4.4), (0.0, 3.95)]): f.limb(q, 0.24, W)
    f.poly([(-2.2, 5.3), (-2.05, 6.1), (-1.6, 6.35), (-0.6, 6.15), (0.2, 6.2), (0.55, 5.7), (0.35, 5.1), (-0.5, 5.0), (-1.5, 4.95)], W); f.poly([(-2.1, 5.7), (-2.75, 6.75), (-2.5, 7.0), (-2.1, 6.9), (-1.5, 6.25)], W); f.poly([(-2.45, 6.95), (-2.95, 6.75), (-3.45, 6.2), (-3.3, 6.0), (-2.75, 6.25)], W); f.poly([(-2.5, 6.95), (-2.4, 7.25), (-2.3, 6.95)], W)
    [f.line([(-2.45 + 0.13 * i, 7.0 - 0.1 * i), (-2.0 + 0.13 * i, 6.95 - 0.1 * i)], 0.08, 0xc9a86a) for i in range(7)]; [f.line([(0.5, 5.9), (1.1, 6.05 - 0.08 * i), (1.6, 5.55 - 0.1 * i)], 0.08, (0xf0e4c8, 0xc9ae78)[i % 2]) for i in range(4)]; f.line([(-1.95, 6.3), (-1.75, 5.2)], 0.12, 0x7a3a28); f.line([(-1.9, 5.8), (0.6, 5.3), (0.3, 3.4)], 0.07, 0x6a3f28)
    for x, y, g in ((-1.4, 4.3, 1), (0.9, 4.3, -1), (-0.6, 3.4, 1), (1.3, 5.1, 1), (-2.6, 4.2, -1)): f.line([(x + g * 0.16 * z, y + 0.13 * math.sin(z * 1.5)) for z in range(6)], 0.08, 0x2f3326)
    f.poly([(0.05, 3.3), (0.6, 3.55), (0.75, 3.35), (0.2, 3.05)], 0x8a5a38); f.man(0.0, 0.9, 2.3, 1, 0xc9ccc4, 0xc08a62, 0xe3dcc8, [((0.5, 2.6), (0.45, 3.2))]); f.poly([(-0.35, 1.5), (0.35, 1.5), (0.3, 2.0), (-0.3, 2.0)], 0x5f7a9a)


def view(s, name, sky, far, near, water=False, birch=False, seed=0):
    """A landscape of the old kind: a wide evening sky, far shores, dark trees before them."""
    W, H = s.at(R[name]); r = np.random.default_rng(seed); s.grade(0, 0, W, H * 0.55, *sky); c = cloud(W, H, ((3, 6, 1), (8, 14, .5)), seed); y = H * 0.52; s.grade(0, y, W, H, mix(sky[1], far, 0.4) if water else mix(far, near, 0.4), near)
    [s.line([(x0, 6 + q * H * 0.4), (x0 + W * 0.35, 4 + q * H * 0.4)], 3.5, mix(sky[1], 0xfff0d8, 0.35)) for q, x0 in zip(r.random(7), r.random(7) * W * 0.8)]
    for k, col in ((0.0, mix(far, sky[1], 0.45)), (0.06, far)): p = [(x, y + H * k - H * 0.09 * (0.5 + 0.5 * math.sin(x * 0.05 + k * 60 + seed)) - 2 * r.random()) for x in range(0, W + 6, 5)]; s.poly([(0, y + H * k + 4), *p, (W, y + H * k + 4)], col)
    for i in range(16 if not birch else 7):
        x = r.random() * W; x = x * 0.3 if i % 2 else W - x * 0.35; h = H * (0.35 + 0.35 * r.random()); b = H * (0.72 + 0.22 * r.random())
        if birch: s.line([(x, b), (x + 2, b - h)], 2.4, 0xd9d2c2); [s.ell(x + 12 * r.random() - 6, b - h * (0.5 + 0.55 * r.random()), 7, 5, mix(near, 0xb9a24a, r.random() * 0.7)) for _ in range(9)]
        else: [s.poly([(x - h * 0.16 * (1 - q), b - h * q), (x + h * 0.16 * (1 - q), b - h * q), (x, b - h * (q + 0.36))], dark(near, 0.6 + 0.2 * q)) for q in (0.05, 0.25, 0.45, 0.64)]
    if water: [s.line([(q * W, y + H * (0.1 + 0.3 * z)), (q * W + 22, y + H * (0.1 + 0.3 * z))], 1.0, mix(sky[1], 0xffffff, 0.3)) for q, z in zip(r.random(20), r.random(20))]
def woods(s):
    """The painted room's walls: dark woods, water and far hills, blue-green all of it, its ends alike."""
    W, H = s.at(R['woods']); c = cloud(W, H, ((8, 3, 1), (24, 8, .6)), 21); t = np.linspace(0, 1, H)[:, None]; a, b, d = (np.array(rgb(q), np.float32) for q in (0x8f9f90, 0x4a6460, 0x24332e)); f = np.where(t[..., None] < 0.5, a + (b - a) * t[..., None] * 2, b + (d - b) * (t[..., None] - 0.5) * 2); s.field(f * (0.78 + 0.45 * c[..., None])); r = np.random.default_rng(4)
    s.poly([(0, 46), *[(x, 40 - 9 * math.sin(2 * math.pi * x * 3 / W) - 5 * math.sin(2 * math.pi * x * 7 / W)) for x in range(0, W + 1, 8)], (W, 46), (W, 60), (0, 60)], 0x54706a); [s.line([(x, 58 + 6 * q), (x + 40, 58 + 6 * q)], 1.2, 0xa9b8a4) for x, q in zip(r.random(16) * (W - 40), r.random(16))]
    for i in range(46):
        x, h, b = 14 + r.random() * (W - 28), 34 + 34 * r.random(), 74 + 22 * r.random(); c_ = mix(0x1f2e28, 0x3f5a4c, r.random())
        if i % 3: s.line([(x, b), (x + 3 * r.random(), b - h)], 1.8, dark(c_, 0.8)); [s.ell(x + 26 * r.random() - 13, b - h * (0.55 + 0.5 * r.random()), 9, 6, mix(c_, 0x6f8a68, 0.5 * r.random())) for _ in range(8)]
        else: [s.poly([(x - h * 0.2 * (1 - q), b - h * q), (x + h * 0.2 * (1 - q), b - h * q), (x, b - h * (q + 0.4))], dark(c_, 0.8 + 0.3 * q)) for q in (0.05, 0.25, 0.45, 0.62)]
def altar(s):
    W, H = s.at(R['altar']); G, D = 0xb98a42, 0x5a3a22; s.rect(0, 0, W, H, D, 90)
    for i, (x0, x1) in enumerate(((2, 48), (52, 148), (152, 198))):
        s.rect(x0, 2, x1, H - 2, G, 200); s.rect(x0 + 4, 6, x1 - 4, H - 6, (0x8c3a2e, 0x7a5a2a, 0x2f5548)[i], 100)
        for j in range(2):
            y0, y1 = 10 + j * 90, 92 + j * 90
            for z in range(1 if i != 1 else (1 if j == 0 else 3)): n = 1 if i != 1 or j == 0 else 3; w = (x1 - x0 - 12) / n; s.saint(x0 + 6 + w * z, y0, x0 + 6 + w * (z + 1), y1, (0x9c3b34, 0x35507f, 0xb58a4a, 0x3d6b5a)[(i + j + z) % 4], (0x35507f, 0xd9ccb4, 0x7a4a3a)[(i * 2 + j + z) % 3], sky=(0xd6b05c, 0xa87a34), seed=i * 5 + j * 3 + z)
            s.filled(x0 + 6, y0 - 2, x1 - 6, y0 + 8, 5, 1.2, 0xe0b866, 235)
def leaf(s, i):
    W, H = s.at(R[f'leaf{i}']); s.rect(0, 0, W, H, 0xddcfa8); c = (0xb3261f, 0x2f5f9a, 0x3f7a4a)[i]; s.rect(8, 10, 30, 34, c); s.curl(19, 22, 8, 0.5, 1, 2.0, 0xe9c25a); s.vine(2, 8, 9, H - 6, 1.2, (c, 0x8a7a3a)); [s.line([(34 if y < 36 else 12, y), (W - 8 - (i * 7 + y) % 11, y)], 1.5, 0x5a4634) for y in range(13, H - 8, 6)]
def cloth(s):
    W, H = s.at(R['cloth']); s.rect(0, 0, W, H, 0x8a2f2c); s.rect(5, 5, W - 5, H - 5, 0xc9a25a); s.rect(8, 8, W - 8, H - 8, 0x2f4458); [s.curl(22 + 26 * i, 24 + 28 * j, 10, 0.5 + math.pi * ((i + j) % 2), 1 if (i + j) % 2 else -1, 2, (0xc9a25a, 0xb8543a, 0xd9ccb0)[(i + j) % 3]) for i in range(7) for j in range(3)]


if __name__ == '__main__':
    s = Sheet(col=0x6a5a48); forge(s); sampo(s); pike(s); field(s); woods(s); altar(s); cloth(s); [leaf(s, i) for i in range(3)]
    view(s, 'view0', (0x7f98a8, 0xe9cf9a), 0x5f7a7a, 0x2f3a2c, True, seed=1); view(s, 'view1', (0x9ab0bc, 0xeadfc2), 0x7a8a68, 0x4a4a2a, False, True, 2); view(s, 'view2', (0x6a7a8a, 0xd98f5a), 0x4a4a4c, 0x2a2622, True, seed=3); view(s, 'view3', (0xa9b0a8, 0xd9c49a), 0x6a6a4a, 0x3a3524, False, seed=4)
    s.done(os.environ.get('ART') or os.path.join(ROOT, 'public', 'data', 'hel', 'bake', 'halls', 'museoart.webp'), noise=3.0)
