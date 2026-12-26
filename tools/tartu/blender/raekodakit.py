"""What stands on Tartu's Town Hall Square more than once: geraniums in boxes and baskets, black iron lanterns with a ring of them (raekoda.py, viltune.py)."""
import math
import random

from tartu import M, dim

BLACK, GERAN, LEAF = 0x2f2d36, (0xd9586a, 0xe27f93, 0xcf4a5c, 0xeb9fae), (0x5f8560, 0x7a9c6c, 0x53744f)


def flowers(T, u, v, y, w, d=0.34, h=0.42, seed=1, n=60, cols=GERAN, round_=False):
    """Geraniums in a box or a basket: a soft mound seen from afar, and leaves and blossoms by themselves over it from near."""
    r = random.Random(seed); m = T; K = T.small(); first = len(T.k.f)
    for i in range(6 if not round_ else 8):                                              # (the mound, its shades of green and red mixed)
        a, b = 2 * math.pi * i / (6 if not round_ else 8), 2 * math.pi * (i + 1) / (6 if not round_ else 8); e = lambda a, s, z: (u + w / 2 * s * math.cos(a), v + d * (0.5 if not round_ else 0.5 * w / d) * s * math.sin(a), y + h * z); c = (a + b) / 2; o = (math.cos(c), math.sin(c))
        m.face('plaster', [e(a, 0.7, -0.25), e(b, 0.7, -0.25), e(b, 1.0, 0.25), e(a, 1.0, 0.25)], dim(cols[i % len(cols)], 0.72) if i % 2 else LEAF[i % 3], (*o, -0.3)); m.face('plaster', [e(a, 1.0, 0.25), e(b, 1.0, 0.25), e(0, 0.0, 0.78)], cols[i % len(cols)], (*o, 1.2))
    for g in T.k.f[first:]: g.lift = 0.45                                                # (or the mound stands in its own dark)
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); s = r.uniform(0.35, 1.12); z = 0.95 - 0.75 * s * s + r.uniform(-0.12, 0.12) if i % 3 else r.uniform(-0.45, 0.5); s = s if i % 3 else r.uniform(0.85, 1.15)
        c = (u + w / 2 * s * math.cos(a), v + (d if not round_ else w) / 2 * s * math.sin(a), y + h * z); g = r.uniform(0.04, 0.07); b = r.uniform(0, 6.3); tilt = r.uniform(-0.5, 0.5); x = (math.cos(b) * g, math.sin(b) * g, tilt * g); w_ = (-math.sin(b) * g * 0.7, math.cos(b) * g * 0.7, g * 0.8)
        K.face('sheet', [tuple(c[j] - x[j] - w_[j] for j in range(3)), tuple(c[j] + x[j] - w_[j] for j in range(3)), tuple(c[j] + x[j] + w_[j] for j in range(3)), tuple(c[j] - x[j] + w_[j] for j in range(3))], cols[r.randrange(len(cols))] if i % 5 else LEAF[i % 3], (math.cos(a), math.sin(a), 0.9))


def lantern(S, t, u, v, arms=1, seed=0, h=3.5):
    """The square's black iron lantern with its ring of geraniums; five of them round one post by the hall's corners."""
    x, z = t.P(u, v)[0] + S.o[0], t.P(u, v)[1] + S.o[1]; g = M.ground(x, z); L_ = t.turn((u, v), 0); F = L_.small(); S.post(x, z, 0.16, g + 3)
    L_.lathe('paint', 0, 0, [(0.2, g - 0.1), (0.2, g + 0.16), (0.13, g + 0.24), (0.14, g + 0.62), (0.085, g + 0.78), (0.09, g + 1.0), (0.05, g + 1.12), (0.045, g + h - 0.3), (0.09, g + h - 0.24), (0.035, g + h - 0.12), (0.035, g + h)], BLACK, 8)
    for i in range(arms):
        a = math.radians(45 + 90 * i); r = 0.0 if arms == 1 or i == 4 else 0.72; y = g + h + (0.42 if i == 4 else 0 if arms == 1 else -0.18); x_, z_ = r * math.cos(a), r * math.sin(a)
        if r: F.tube('paint', [(0, 0, y - 0.55), (x_ * 0.5, z_ * 0.5, y - 0.62), (x_ * 0.96, z_ * 0.96, y - 0.4), (x_, z_, y)], 0.022, BLACK, 5)
        L_.lathe('lamp', x_, z_, [(0.09, y + 0.05), (0.17, y + 0.42)], 0xffdfae, 6, False); L_.lathe('paint', x_, z_, [(0.03, y - 0.02), (0.11, y + 0.05)], BLACK, 6, False); L_.lathe('paint', x_, z_, [(0.24, y + 0.41), (0.15, y + 0.55), (0.08, y + 0.6), (0.06, y + 0.7), (0.0, y + 0.76)], BLACK, 6)
        for e in range(6): b = 2 * math.pi * e / 6; F.bar('paint', (x_ + 0.09 * math.cos(b), z_ + 0.09 * math.sin(b), y + 0.05), (x_ + 0.17 * math.cos(b), z_ + 0.17 * math.sin(b), y + 0.42), 0.012, 0.012, BLACK)
    for i, (x_, z_) in enumerate([(0, 0)] if arms == 1 else [(0.55 * math.cos(math.radians(90 * e)), 0.55 * math.sin(math.radians(90 * e))) for e in range(4)]): flowers(L_, x_, z_, g + h - (0.72 if arms == 1 else 0.98), 0.98 if arms == 1 else 0.66, seed=seed * 7 + i, n=64 if arms == 1 else 34, round_=True, h=0.5)
