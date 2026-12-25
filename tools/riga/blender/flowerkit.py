"""Cut flowers and garden flowers for Riga's recipes (ziedi.py, the wooden quarter's gardens; 26 Dec 2026): blossoms of a few faces that read as their kind from a car, a bucket or a vase
full of them, a bouquet in its paper, a wreath. Everything takes a Turn (hel.py) whose fine kit has the single blossoms and whose own kit the body that is left of them from afar.

A kind is (petals, their foot, how: 'ball' a full head as a rose or a peony, 'star' open petals round an eye, 'cup' a tulip's, 'spire' a branch as lilac's), and the leaves' colour."""
import math
import random

from parts import hold, soft
from riga import dim, mixed

LEAF, STEM, PAPER = 0x7d9d6b, 0x6b8a5c, 0xf1e4d2
KINDS = dict(rose=((0xe2708a, 0xd9566a, 0xf0a3b0), 0xa83e55, 'ball'), blush=((0xf6c3cf, 0xf3d9da, 0xeaa4b6), 0xd98ba0, 'ball'), cream=((0xfaf1dc, 0xf6e6c8, 0xfff8ec), 0xd8c49a, 'ball'), peony=((0xf2a0bd, 0xf7c4d4, 0xe886ab), 0xc9628a, 'ball'),
             sun=((0xf6cf5c, 0xf2b84a, 0xf9de8a), 0xc98a34, 'ball'), coral=((0xf39a7c, 0xf6b48c, 0xea7f68), 0xc4604a, 'ball'), daisy=((0xfbf8f0, 0xf4eee6, 0xffffff), 0xe8bf4c, 'star'), aster=((0xb9a2e0, 0xcbb9ea, 0x9f88cf), 0xf0cf70, 'star'),
             corn=((0x7f9be0, 0x93aee9, 0x6d88cf), 0x5a6aa8, 'star'), tulip=((0xf0785f, 0xf2c65a, 0xf0a0b8), 0xb8524a, 'cup'), tulipw=((0xf7f0e4, 0xf6dce0, 0xf4e3a8), 0xc9b88f, 'cup'), lilac=((0xb99bd8, 0xcdb4e6, 0xa586c9), 0x8a6cb0, 'spire'), lilacw=((0xf4f0f8, 0xe9e2f2, 0xffffff), 0xcfc4dc, 'spire'))
POTS = (0xf0ebe3, 0xf0ebe3, 0xe58a74, 0xdfe6e4, 0xb9c6c9)


def _basis(n):
    l = math.sqrt(sum(q * q for q in n)); n = tuple(q / l for q in n); a = (1, 0, 0) if abs(n[0]) < 0.8 else (0, 1, 0); e = (n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0])
    l = math.sqrt(sum(q * q for q in e)); e = tuple(q / l for q in e); return n, e, (n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0])


def _put(t, part, P, N, C):
    """A face with its corners' own light in their colours: nothing more is worked out for it, and it shares its corners with its neighbours (a third of the figures)."""
    t.k._smooth(part, [(*t.P(x[0], x[1]), x[2]) for x in P], [t.D(x) for x in N], C); f = t.k.f[-1]; f.lit = True; f.uv = [(0.0, 0.0)] * len(f.p)


def head(t, p, n, r, col, foot, how='ball', part='paint', turn=0.0, k=1.0):
    """One blossom of the turn t, its middle at p (u, v, y), looking along n: six faces (a star's five); k: how light it is where it stands."""
    n, e, f = _basis(n); W = lambda a, b, c: (p[0] + e[0] * a + f[0] * b + n[0] * c, p[1] + e[1] * a + f[1] * b + n[1] * c, p[2] + e[2] * a + f[2] * b + n[2] * c); D = lambda a, b, c: tuple(e[i] * a + f[i] * b + n[i] * c for i in range(3)); g = lambda h, m: tuple(q * m * k for q in soft(h)); hi, eye = g(mixed(col, 0xffffff, 0.16), 1.0), g(foot, 1.0)
    if how == 'ball':                                              # (a full head, its rim ruffled: every second petal shorter and higher)
        R = [(r * s * math.cos(turn + i * math.pi / 3), r * s * math.sin(turn + i * math.pi / 3), z) for i in range(6) for s, z in ((1.0, 0.0) if i % 2 == 0 else (0.84, r * 0.26),)]; c = [g(col, 0.62) if i % 2 == 0 else g(col, 0.84) for i in range(6)]
        for i in range(6): a, b = R[i], R[(i + 1) % 6]; _put(t, part, [W(*a), W(*b), W(0, 0, r * 0.7)], [D(a[0] / r, a[1] / r, 0.5), D(b[0] / r, b[1] / r, 0.5), D(0, 0, 1)], [c[i], c[(i + 1) % 6], hi])
    elif how == 'star':
        for i in range(5): d = turn + 2 * math.pi * i / 5; w = 0.46; _put(t, part, [W(0, 0, -r * 0.06), W(r * math.cos(d - w), r * math.sin(d - w), r * 0.1), W(r * math.cos(d + w), r * math.sin(d + w), r * 0.1)], [D(0, 0, 1)] * 3, [eye, hi, g(col, 0.9)])
    else:                                                          # (a tulip: three sides, closed at its top)
        A = [turn + 2 * math.pi * i / 3 for i in range(3)]; X = lambda a, q, z: W(r * q * math.cos(a), r * q * math.sin(a), r * z)
        for a, b in zip(A, A[1:] + A[:1]): N = [D(math.cos(a), math.sin(a), 0.2), D(math.cos(b), math.sin(b), 0.2)]; _put(t, part, [X(a, 0.74, -0.3), X(b, 0.74, -0.3), X((a + b) / 2 if b > a else a + math.pi / 3, 0.3, 0.95)], [*N, D(0, 0, 1)], [g(col, 0.72), g(col, 0.72), hi]); _put(t, part, [X(b, 0.74, -0.3), X(a, 0.74, -0.3), W(0, 0, -r * 0.85)], [N[1], N[0], D(0, 0, -1)], [g(col, 0.72), g(col, 0.72), eye])


def spire(t, p, n, r, cols, R, part='paint', k=1.0):
    """A branch of lilac: two tufts and a small one, each on the last."""
    n = _basis(n)[0]
    for j, (d, s) in enumerate(((0.0, 1.0), (1.0, 0.8), (1.8, 0.48))): head(t, tuple(p[i] + n[i] * r * d for i in range(3)), n, r * s, dim(R.choice(cols), 0.92 + 0.06 * j), 0, 'ball', part, R.random() * 6, k)


def posy(t, u, v, y, kind, r=0.24, n=13, seed=0, part='paint', leaves=6, high=0.62, size=1.0, mix=None, body=True, k=1.0, keep=0.35):
    """Flowers held together, their heads on a dome r wide over (u, v, y): what stands in a vase, what a paper is wrapped round. mix: a second kind among them; k: how light it is
    where they stand; keep: how much of a pastel they become."""
    R = random.Random(seed * 7919 + 13); f = t.small(); cols, foot, how = KINDS[kind]; e = r * math.sqrt(math.pi / n) * 0.78 * size; m = 5; hold(keep); L_ = 'sheet' if part == 'paint' else part
    if body:                                                       # (what is left from afar, and the green between the heads: a low cone in the flowers' own shade)
        P = [(u + r * 0.9 * math.cos(2 * math.pi * i / m + seed), v + r * 0.9 * math.sin(2 * math.pi * i / m + seed)) for i in range(m)]; c = mixed(cols[0], LEAF, 0.72); lo, hi = (tuple(q * w * k for q in soft(c)) for w in (0.55, 0.85))
        for a, b in zip(P, P[1:] + P[:1]): _put(t, part, [(*a, y + 0.01), (*b, y + 0.01), (u, v, y + r * high * 0.95)], [(a[0] - u, a[1] - v, 0.1), (b[0] - u, b[1] - v, 0.1), (0, 0, 1)], [lo, lo, hi])
    for i in range(n):
        a = 2.39996 * i + seed; q = math.sqrt((i + 0.4) / n); x, z, h = u + r * q * math.cos(a), v + r * q * math.sin(a), y + r * high * (1.1 - q * q * 0.95) + R.uniform(-0.025, 0.025); w = 0.5 if (KINDS[mix] if mix and i % 3 == 1 else KINDS[kind])[2] == 'cup' else 0.9; N = (math.cos(a) * q * w, math.sin(a) * q * w, 1.0); d = k * (1.06 - 0.3 * q * q)
        C, F, H = KINDS[mix] if mix and i % 3 == 1 else (cols, foot, how)
        if H == 'spire': spire(f, (x, z, h - e * 0.3), N, e * 0.95, C, R, part, d)
        else: head(f, (x, z, h + (e * 0.7 if H == 'cup' else 0)), N, e * R.uniform(0.86, 1.14), dim(R.choice(C), R.uniform(0.94, 1.04)), F, H, part, R.random() * 6, d)
    for i in range(leaves):
        a = 6.283 * (i + R.random() * 0.6) / leaves; c, s = math.cos(a), math.sin(a); g, w = r * R.uniform(1.05, 1.38), r * 0.24; C = tuple(q * k * R.uniform(0.75, 1.0) for q in soft(LEAF)); _put(f, L_, [(u + c * r * 0.4 - s * w, v + s * r * 0.4 + c * w, y + 0.03), (u + c * r * 0.4 + s * w, v + s * r * 0.4 - c * w, y + 0.03), (u + c * g, v + s * g, y + r * R.uniform(0.0, 0.7))], [(c * 0.5, s * 0.5, 0.8)] * 3, [C] * 3)
    hold(1.0)


def vase(t, u, v, y, kind, h=0.36, r=0.24, n=12, seed=0, pot=None, part='paint', mix=None, size=1.0, k=1.0, leaves=6, keep=0.35):
    """A bucket or a tall white vase of cut flowers; its height with them is about h + 0.6 r."""
    R = random.Random(seed * 31 + 5); pot = R.choice(POTS) if pot is None else pot; q = r * (0.5 if h > 0.3 else 0.6); hold(0.7); A = [6.2832 * i / 6 for i in range(6)]; c = [tuple(e * k * w for e in soft(pot)) for w in (0.62, 0.92, 1.0)]; D = [(q * 0.66, 0.0), (q * 1.0, h)]
    for a, b in zip(A, A[1:] + A[:1]):
        X = lambda g, j: (u + D[j][0] * math.cos(g), v + D[j][0] * math.sin(g), y + D[j][1]); N = lambda g: (math.cos(g), math.sin(g), -0.12); _put(t, part, [X(a, 0), X(b, 0), X(b, 1), X(a, 1)], [N(a), N(b), N(b), N(a)], [c[0], c[0], c[2], c[2]])
    hold(1.0); posy(t, u, v, y + h, kind, r, n, seed, part, leaves, mix=mix, size=size, k=k, keep=keep)


def bouquet(t, p, n, kind, r=0.17, l=0.36, seed=0, paper=PAPER, part='paint', mix=None, ribbon=0xd98a9c, k=1.0):
    """Flowers in a cone of paper, held at p, looking along n (u, v, y): ten heads over the paper's cut edge."""
    R = random.Random(seed * 17 + 3); f = t.small(); n, e, g = _basis(n); W = lambda a, b, c: tuple(p[i] + e[i] * a + g[i] * b + n[i] * c for i in range(3)); m = 6; hold(0.45); cols, foot, how = KINDS[kind]; hi, lo = (tuple(q * w * k for q in soft(paper)) for w in (1.0, 0.72))
    for i in range(m):
        a, b = 6.283 * i / m, 6.283 * (i + 1) / m; h = 1.1 if i % 2 else 0.94; O = tuple(e[j] * math.cos((a + b) / 2) + g[j] * math.sin((a + b) / 2) for j in range(3)); _put(f, 'sheet', [W(0.03 * math.cos(a), 0.03 * math.sin(a), 0), W(0.03 * math.cos(b), 0.03 * math.sin(b), 0), W(r * 1.1 * math.cos(b), r * 1.1 * math.sin(b), l * h), W(r * 1.1 * math.cos(a), r * 1.1 * math.sin(a), l * h)], [O] * 4, [lo, lo, hi, hi])
    for i in range(10):
        a = 2.39996 * i; q = r * 1.02 * math.sqrt((i + 0.3) / 10); C, F, H = KINDS[mix] if mix and i % 2 else (cols, foot, how); w = q / r; N = tuple(n[j] + 0.8 * w * (e[j] * math.cos(a) + g[j] * math.sin(a)) for j in range(3)); head(f, W(q * math.cos(a), q * math.sin(a), l * 1.0 + r * (0.5 - 0.42 * w * w)), N, r * 0.46, dim(R.choice(C), R.uniform(0.94, 1.05)), F, 'ball' if H == 'spire' else H, part, R.random() * 6, k * (1.05 - 0.25 * w))
    f.face('sheet', [W(-0.07, -0.045, l * 0.34), W(0.07, -0.045, l * 0.34), W(0.05, -0.04, l * 0.18), W(-0.05, -0.04, l * 0.18)], ribbon, g); hold(1.0)


def wreath(t, u, v, y, r=0.24, seed=0, kinds=('daisy', 'corn', 'sun'), out=1):
    """A midsummer wreath hung on the plane v: leaves in a ring, field flowers on it."""
    R = random.Random(seed + 91); f = t.small(); m = 10; hold(0.5)
    for i in range(m):
        a, b = 6.283 * i / m, 6.283 * (i + 1.25) / m
        for s, w in ((0.82, 0.13), (1.12, 0.2)): f.face('sheet', [(u + r * math.cos(a), v + out * 0.03, y + r * math.sin(a)), (u + r * (s + w) * math.cos((a + b) / 2), v + out * 0.06, y + r * (s + w) * math.sin((a + b) / 2)), (u + r * s * math.cos(b), v + out * 0.02, y + r * s * math.sin(b))], dim(LEAF, R.uniform(0.85, 1.15)), (0, out, 0.2))
        C, F, H = KINDS[kinds[i % len(kinds)]]; head(f, (u + r * R.uniform(0.92, 1.05) * math.cos(a), v + out * 0.07, y + r * math.sin(a)), (0.2 * math.cos(a), out, 0.2 * math.sin(a)), 0.05, R.choice(C), F, H, 'paint', R.random() * 6)
    hold(1.0)


def pot(t, u, v, y, kind, r=0.16, seed=0, clay=0xc98a6c, h=None, k=1.0, part='paint', keep=0.35):
    """A plant in a clay pot: leaves with a few blossoms over them."""
    h = r * 1.1 if h is None else h; hold(0.7); t.small().lathe(part, u, v, [(r * 0.6, y), (r * 0.82, y + h * 0.78), (r * 0.95, y + h * 0.78), (r * 0.95, y + h)], clay, 6, cap=False); hold(1.0); posy(t, u, v, y + h * 0.95, kind, r * 1.35, 8, seed, part, leaves=9, high=0.9, size=0.85, k=k, keep=keep)
