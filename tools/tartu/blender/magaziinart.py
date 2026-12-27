"""What stands on the shelves of Magaziin in Kvissentali, and what hangs on its walls (Martin, 27 Dec 2026: "do a realism update to all the insides you are
building or alreaedy built, use whatever tools needed to get photos or layouts"): one shelf's length of each kind of goods, the red rail with its price tags,
two offers, three grey pictures. Painted by code after the chain's own photographs of its other shops (magaziin.ee/kauplused), which were looked at only:
nothing of a photograph is in it, and no maker's name.
`python3 tools/tartu/blender/magaziinart.py` writes public/data/tartu/bake/halls/magaziinart.webp; magaziin.py reads where the pieces lie (R)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
import numpy as np
from artkit import ROOT, Sheet, dark, mix

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
KINDS = ('soap', 'shampoo', 'candles', 'jars', 'toys', 'boxes', 'boots', 'cushions', 'towels', 'flowers', 'mugs', 'vases', 'gloves', 'party', 'tubs', 'sweets', 'lanterns', 'tools')
R = {n: (8 + 508 * (i % 2), 8 + 88 * (i // 2), 500, 80) for i, n in enumerate(KINDS)}                # (a shelf 2.4 m long and 0.38 high)
R |= dict(rail=(8, 806, 500, 14), offer=(8, 834, 130, 182), offer2=(152, 834, 130, 182), view1=(296, 834, 220, 130), view2=(530, 806, 230, 158), view3=(774, 806, 242, 158), pallet=(296, 978, 460, 38))
rnd = np.random.default_rng(12); U = rnd.uniform; pick = lambda C: C[int(U(0, len(C)))]
STRONG = (0xc4313a, 0x2f62b0, 0x3f8f56, 0xe0a92e, 0xd9628c, 0x7a4f9c, 0x35a0a8, 0xe07a34); SOFT = (0xb9a58c, 0xd8cdbb, 0x8d8f96, 0x6f5a55, 0xa56a6e, 0x7f8f86, 0xe4ded2); W, H = 500, 80


def back(S): S.grade(0, 0, W, H, 0x8f8d8b, 0xd6d3cd)
def solid(S, x0, y0, x1, y1, c, m=0.3):
    """One thing with a lit and a shaded side."""
    w = x1 - x0; S.rect(x0, y0, x1, y1, dark(c, 0.74)); S.rect(x0, y0, x0 + w * 0.72, y1, c); S.rect(x0 + w * 0.12, y0 + 1, x0 + w * 0.26, y1 - 1, mix(c, 0xffffff, m))
def bottle(S, x, w, h, c, cap, label=True, neck=0.4):
    y = H - h; solid(S, x, y + h * 0.24, x + w, H, c); a = x + w * (0.5 - neck / 2); S.poly([(x, y + h * 0.25), (a, y + h * 0.13), (a + w * neck, y + h * 0.13), (x + w, y + h * 0.25)], c); solid(S, a, y, a + w * neck, y + h * 0.14, cap)
    if label: S.rect(x + 1, H - h * 0.55, x + w - 1, H - h * 0.18, mix(c, 0xffffff, 0.75)); S.rect(x + 2.5, H - h * 0.46, x + w - 3, H - h * 0.38, dark(c, 0.8)); S.rect(x + 2.5, H - h * 0.32, x + w * 0.6, H - h * 0.27, dark(c, 1.1))


def row(S, w, one, C, run=(4, 8), gap=1.5):
    """Goods of one kind side by side, several of the same colour together, as a shop sets them out."""
    x = 3
    while x < W - w * 0.6:
        c, h = pick(C), U(0.8, 1.0)
        for _ in range(int(U(*run))):
            if x > W - w * 0.6: break
            one(x, w, h, c); x += w + gap
        x += U(0, 4)


def goods(S):
    P = {n: S for n in KINDS}
    def go(n): S.at(R[n]); back(S)
    go('soap'); row(S, 19, lambda x, w, h, c: bottle(S, x, w, 66 * h, c, dark(c, 0.55) if h > 0.9 else 0xf0efec), (0xe8e4da, 0x3d74bc, 0x5aa564, 0xe2b13a, 0xd8d5ce, 0x4fa7b8, 0xc76aa0))
    go('shampoo'); row(S, 13, lambda x, w, h, c: bottle(S, x, w, 58 * h, c, 0x2f2f33 if h > 0.9 else 0xf4f2ee, neck=0.7), (0x3f8f5c, 0x8a3b45, 0xe9e2d2, 0xb58a4c, 0x4b86a8, 0xd77a9a, 0x35363c))
    go('candles'); row(S, 21, lambda x, w, h, c: (solid(S, x, H - 60 * h ** 2.4, x + w, H, c, 0.22), S.ell(x + w / 2, H - 60 * h ** 2.4, w / 2, 3, mix(c, 0xffffff, 0.35)), S.line([(x + w / 2, H - 60 * h ** 2.4), (x + w / 2, H - 60 * h ** 2.4 - 5)], 1, 0x3a3634)), (0xb03038, 0xe08a3a, 0xf0e6d0, 0xe7c255, 0x6f9a62, 0x7c4c6a, 0xd8d2c6), (3, 6))
    go('jars'); row(S, 24, lambda x, w, h, c: (S.rect(x, H - 52 * h, x + w, H, 0xa9b6b8), S.rect(x + 2, H - 50 * h, x + w - 2, H - 2, 0xc9d3d3), S.rect(x + 4, H - 48 * h, x + 7, H - 5, 0xf3f7f7), S.rect(x + w - 6, H - 48 * h, x + w - 3, H - 4, 0x8b9a9d), S.rect(x - 0.5, H - 60 * h, x + w + 0.5, H - 52 * h, c)), (0xb8353c, 0xd9d7d0, 0xc9a24a, 0x3f7a4c), (5, 9), 2)
    S.at(R['toys']); back(S); x = 2
    while x < W - 24:
        t, c = int(U(0, 4)), pick(STRONG)
        if t == 0: S.ell(x + 15, H - 17, 14, 17, dark(c, 0.85)); S.ell(x + 15, H - 45, 13, 12, c); [S.ell(x + 15 + g * 10, H - 55, 5, 5, dark(c, 0.8)) for g in (-1, 1)]; S.ell(x + 15, H - 41, 6, 5, mix(c, 0xffffff, 0.6)); [S.ell(x + 15 + g * 5, H - 48, 1.5, None, 0x222222) for g in (-1, 1)]; x += 32
        elif t == 1: h = U(40, 66); S.rect(x, H - h, x + 34, H, c); S.rect(x + 3, H - h + 12, x + 31, H - 10, mix(c, 0xffffff, 0.75)); S.ell(x + 17, H - h * 0.45, 9, 8, pick(STRONG)); S.rect(x + 3, H - h + 3, x + 24, H - h + 9, 0xf6e9b0); x += 36
        elif t == 2: S.rect(x, H - 22, x + 40, H - 7, c); S.poly([(x + 8, H - 22), (x + 13, H - 34), (x + 28, H - 34), (x + 34, H - 22)], dark(c, 0.8)); S.poly([(x + 11, H - 23), (x + 14, H - 32), (x + 27, H - 32), (x + 30, H - 23)], 0xbcd2dc); [(S.ell(x + a, H - 6, 6, 6, 0x2a2a2d), S.ell(x + a, H - 6, 2.5, None, 0xc9c9c9)) for a in (9, 31)]; x += 43
        else: r = U(13, 20); S.ell(x + r, H - r, r, r, dark(c, 0.8)); S.ell(x + r - 1.5, H - r - 2, r * 0.85, None, c); S.line([(x + 2, H - r), (x + 2 * r - 2, H - r)], 3, 0xf2efe6); S.ell(x + r * 0.7, H - r * 1.45, r * 0.22, None, mix(c, 0xffffff, 0.7)); x += 2 * r + 3
    go('boxes'); row(S, 42, lambda x, w, h, c: (solid(S, x, H - 64 * h, x + w, H, c, 0.12), S.rect(x + 5, H - 44 * h, x + w - 7, H - 14, mix(c, 0xffffff, 0.8)), S.ell(x + w / 2, H - 29 * h, 9, 8, dark(c, 0.7)), S.rect(x + 5, H - 58 * h, x + 30, H - 51 * h, 0xf5f2ea)), STRONG + SOFT, (2, 4))
    go('boots'); row(S, 25, lambda x, w, h, c: [(S.poly([(x + o, H - 58), (x + o + 13, H - 58), (x + o + 13, H - 20), (x + o + 23, H - 12), (x + o + 23, H - 3), (x + o, H - 3)], dark(c, 0.62 if o else 1.0)), S.rect(x + o, H - 4, x + o + 23, H, 0x2f3034), S.rect(x + o, H - 58, x + o + 13, H - 54, mix(c, 0xffffff, 0.35)), S.line([(x + o + 3, H - 52), (x + o + 3, H - 16)], 1.6, mix(c, 0xffffff, 0.45 if not o else 0.15))) for o in (4, 0)], (0x2f62b0, 0xc4313a, 0x8a4f94, 0x3f8f56, 0x33363e, 0xd9628c), (3, 6), 3)
    go('cushions'); row(S, 56, lambda x, w, h, c: [(S.poly([(x, H - 36 * j - 1), (x + 4, H - 36 * j - 19), (x, H - 36 * j - 35), (x + w / 2, H - 36 * j - 32), (x + w, H - 36 * j - 35), (x + w - 4, H - 36 * j - 19), (x + w, H - 36 * j - 1), (x + w / 2, H - 36 * j - 4)], dark(c, 0.78 + 0.1 * j)), S.ell(x + w * 0.45, H - 36 * j - 20, 19, 9, dark(c, 1.02 + 0.08 * j)), [S.line([(x + 10 + 9 * q, H - 36 * j - 30), (x + 14 + 9 * q, H - 36 * j - 6)], 0.8, mix(c, 0xffffff, 0.3)) for q in range(5)]) for j in range(2)], SOFT, (1, 3), 1)
    go('towels'); row(S, 46, lambda x, w, h, c: [(S.rect(x, H - 9 * j - 9, x + w, H - 9 * j, dark(c, 0.95 if j % 2 else 0.86)), S.line([(x, H - 9 * j - 1), (x + w, H - 9 * j - 1)], 1.2, dark(c, 0.55)), S.line([(x + 1, H - 9 * j - 7.5), (x + w - 1, H - 9 * j - 7.5)], 1, mix(c, 0xffffff, 0.35))) for j in range(int(7.4 * h))], SOFT + (0x3f6f9a, 0x9a3f48, 0x4f8f8a), (1, 3), 2)
    S.at(R['flowers']); back(S)
    for i in range(17):
        x = 15 + 29.4 * i; c = pick((0xe9d36a, 0xf2efe6, 0xd98aa8, 0xb3506a, 0xe39a50, 0xa58ac4)); S.poly([(x - 9, H - 22), (x + 9, H - 22), (x + 6, H), (x - 6, H)], pick((0xb0704c, 0xe8e6e0, 0x8f9598)))
        for _ in range(26): a = U(-2.7, -0.4); r = U(12, 42); S.line([(x, H - 20), (x + r * 0.45 * math.cos(a), H - 22 + r * math.sin(a))], 1.4, dark(0x55803f, U(0.6, 1.2)))
        for _ in range(9): a = U(-2.6, -0.5); r = U(26, 46); p, q = x + r * 0.42 * math.cos(a), H - 22 + r * math.sin(a); S.ell(p, q, 5, 4.6, dark(c, 0.85)); S.ell(p - 0.8, q - 1, 3.4, 3, c); S.ell(p, q, 1.3, None, 0xd89a2c)
    go('mugs'); row(S, 21, lambda x, w, h, c: [(S.ring(x + w - 1, H - 26 * j - 12, 6, 2.4, dark(c, 0.8)), solid(S, x, H - 26 * j - 23, x + w - 3, H - 26 * j, c), S.ell(x + (w - 3) / 2, H - 26 * j - 23, (w - 3) / 2, 2.2, dark(c, 0.5)), S.rect(x + 2, H - 26 * j - 14, x + w - 6, H - 26 * j - 10, mix(c, 0x2f62b0, 0.4))) for j in range(3 if h > 0.86 else 2)], (0xf0eee8, 0xe8e3d6, 0xc4313a, 0x3d6a9c, 0xf0eee8, 0x5c5f66), (4, 8), 4)
    go('vases'); row(S, 26, lambda x, w, h, c: (S.poly([(x + 7, H - 66 * h), (x + w - 7, H - 66 * h), (x + w - 9, H - 50 * h), (x + w, H - 26 * h), (x + w - 5, H), (x + 5, H), (x, H - 26 * h), (x + 9, H - 50 * h)], dark(c, 0.8)), S.poly([(x + 8, H - 65 * h), (x + 15, H - 65 * h), (x + 14, H - 50 * h), (x + 17, H - 26 * h), (x + 14, H - 1), (x + 6, H - 1), (x + 1, H - 26 * h), (x + 10, H - 50 * h)], c), S.line([(x + 5, H - 28 * h), (x + 7, H - 10)], 2, mix(c, 0xffffff, 0.6))), (0xf2f0ea, 0xefece4, 0x3a3b40, 0xc9b79a, 0x7f98a0), (3, 5), 4)
    go('gloves'); row(S, 23, lambda x, w, h, c: (S.rect(x + 3, 4, x + w - 3, 16, 0xf3f1ea), S.rect(x + 5, 7, x + w - 8, 11, pick(STRONG)), S.ell(x + w / 2, 6, 1.6, None, 0x55565a), S.rect(x + 4, 16, x + w - 5, 27, dark(c, 0.6)), S.rect(x + 3, 27, x + w - 4, 50, c), [S.rect(x + 3 + 4.1 * q, 48, x + 6.4 + 4.1 * q, 66 - abs(q - 1.5) * 3, dark(c, 1.0 - 0.09 * q)) for q in range(4)], S.poly([(x + w - 5, 30), (x + w - 1, 40), (x + w - 3, 47), (x + w - 6, 42)], dark(c, 0.75))), STRONG + (0x2f3136, 0x2f3136, 0xd8d3c8), (3, 6), 2)
    S.at(R['party']); back(S); x = 3
    while x < W - 22:
        c, t = pick(STRONG + (0xe9b8cc, 0x9ad0c4)), int(U(0, 3)); S.rect(x, 3, x + 24, 14, 0xf4f1ea); S.rect(x + 3, 6, x + 18, 10, c)
        if t == 0: [S.ell(x + 12 + 7 * math.cos(a), 34 + 9 * math.sin(a), 6, 7.5, dark(pick(STRONG), 1.1)) for a in np.arange(0, 6.2, 1.05)]; S.rect(x + 4, 54, x + 20, 74, mix(c, 0xffffff, 0.5))
        elif t == 1: S.rect(x, 14, x + 24, 72, mix(c, 0xffffff, 0.35)); [S.rect(x + 3 + 5 * q, 18, x + 6 + 5 * q, 68, pick(STRONG)) for q in range(4)]
        else: S.poly([(x + 12, 16), (x + 23, 58), (x + 1, 58)], c); [S.line([(x + 12 - 3 * q, 18 + 12 * q), (x + 12 + 3 * q, 22 + 12 * q)], 2.6, 0xf6e6a8) for q in range(1, 4)]; S.ell(x + 12, 16, 4, None, 0xf3efe4)
        x += 27
    go('tubs'); row(S, 74, lambda x, w, h, c: [(S.poly([(x, H - 26 * j - 25), (x + w, H - 26 * j - 25), (x + w - 6, H - 26 * j - 1), (x + 6, H - 26 * j - 1)], dark(c, 0.92 - 0.06 * j)), S.rect(x - 1, H - 26 * j - 26, x + w + 1, H - 26 * j - 21, mix(c, 0xffffff, 0.3)), [S.line([(x + 14 + 12 * q, H - 26 * j - 19), (x + 15 + 11 * q, H - 26 * j - 4)], 1.2, dark(c, 0.7)) for q in range(5)]) for j in range(3 if h > 0.88 else 2)], (0x3f88c0, 0xd9628c, 0x4fae9c, 0x55585f, 0xd8d2c6, 0xe07a34), (1, 2), 5)
    go('sweets'); row(S, 30, lambda x, w, h, c: (solid(S, x, H - 50 * h, x + w, H, c, 0.15), S.ell(x + w * 0.4, H - 30 * h, 10, 8, mix(c, 0xf3dca0, 0.7)), S.rect(x + 4, H - 46 * h, x + w - 6, H - 41 * h, 0xf0d79a), S.rect(x + 4, H - 14, x + w - 9, H - 11, 0xf0d79a)), (0x4a2436, 0x3a2f7a, 0xc9982e, 0x7a2a30, 0x5a3a24, 0x2f5f8a), (3, 6))
    go('lanterns'); row(S, 34, lambda x, w, h, c: (S.poly([(x + 4, H - 52 * h), (x + w / 2, H - 68 * h), (x + w - 4, H - 52 * h)], dark(c, 0.85)), S.ring(x + w / 2, H - 70 * h, 4, 1.4, dark(c, 0.6)), S.rect(x + 3, H - 52 * h, x + w - 3, H, c), S.rect(x + 7, H - 46 * h, x + w - 7, H - 7, 0x8a98a0), S.rect(x + 8, H - 45 * h, x + 13, H - 8, 0xc4d0d4), S.rect(x + w / 2 - 4, H - 24, x + w / 2 + 4, H - 7, 0xf0e2bc), S.line([(x + w / 2, H - 46 * h), (x + w / 2, H - 7)], 1.4, dark(c, 0.9))), (0xf0eee8, 0xf0eee8, 0x3a3b40, 0x9a6a48), (2, 4), 4)
    go('tools'); row(S, 28, lambda x, w, h, c: (S.rect(x, 3, x + w - 1, 66, 0xe6e2d8), S.rect(x, 3, x + w - 1, 13, c), S.poly([(x + 8, 18), (x + 14, 18), (x + 14, 40), (x + 8, 40)], c), S.rect(x + 9.5, 40, x + 12.5, 61, 0x6d7278), S.rect(x + 18, 20, x + 22, 60, 0x55595f), S.ell(x + 20, 22, 5, 4, 0x55595f)), (0xc4313a, 0x2f62b0, 0xe0a92e, 0x33363e), (3, 5), 2)


def rest(S):
    w, h = S.at(R['rail']); S.grade(0, 0, w, h, 0xd23a40, 0xa8242c); [(S.rect(12 + 41 * i, 2.5, 34 + 41 * i, h - 2.5, 0xf6f4ee), S.rect(15 + 41 * i, 5, 27 + 41 * i, 8.5, 0x3a3a3c)) for i in range(12)]
    for n, bg, fg, t in (('offer', 0xf6f3ec, 0xc4262e, '4.99'), ('offer2', 0xf0cf3a, 0x2b2b2e, '1.49')):
        w, h = S.at(R[n]); S.rect(0, 0, w, h, fg if n == 'offer' else bg); S.rect(5, 5, w - 5, h - 5, bg); [S.rect(16, 18 + 11 * i, 16 + U(60, 98), 23 + 11 * i, 0x5d5a58) for i in range(3)]; S.text(17, 112, t, 32, fg, 0.92, SANS); [S.rect(16, 136 + 9 * i, 16 + U(40, 90), 139 + 9 * i, 0x9d9890) for i in range(3)]
    X = lambda w, h: np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
    for n, f in (('view1', lambda x, y: 0.75 - 0.5 * (y > 0.62 + 0.09 * np.sin(x * 9) + 0.03 * np.sin(x * 31)) + 0.12 * y), ('view2', lambda x, y: 0.25 + 0.6 * np.exp(-((x - 0.62) ** 2 * 9 + (y - 0.4) ** 2 * 14)) + 0.08 * np.sin(18 * x + 9 * y)), ('view3', lambda x, y: 0.3 + 0.45 * np.abs(np.sin(7 * x + 2 * np.sin(5 * y))) * (0.4 + y * 0.6))):
        w, h = S.at(R[n]); a = np.clip(f(*X(w, h)), 0.05, 0.95); S.field(np.repeat((a * 235 + 8)[:, :, None], 3, 2))
    w, h = S.at(R['pallet']); S.rect(0, 0, w, h, 0x4a3a2c); [S.rect(0, y, w, y + 7, dark(0xb8935f, k)) for y, k in ((0, 1.05), (31, 0.85))]; [S.rect(x, 7, x + 34, 31, dark(0xb8935f, 0.8)) for x in (0, 142, 284, 426)]


if __name__ == '__main__':
    S = Sheet(1024, 1024, 0x9a9690); goods(S); rest(S); S.done(os.path.join(ROOT, 'public', 'data', 'tartu', 'bake', 'halls', 'magaziinart.webp'), relief=0.0, noise=1.4)
