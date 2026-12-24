"""A garage in the rock at Jakomäki (24 Dec 2026). Helsinki lets old civil defence shelters blasted into its granite to car clubs, who keep their classics in
them by the month; one is told of in Jakomäki, its address is nobody's business. So this mouth is made up, in the real blasted face behind the houses of
Jakomäentie, where the rock stands round a small yard: a concrete portal with a steel blast door swung half open, the lit tunnel behind it with a car under its
dust sheet, a shaft for the air on the top, and those who came early waiting outside. Only small repairs are allowed in there, hence the board on the rock.
    <Blender python> tools/hel/blender/cars_luola.py"""
import math

import numpy as np
from scipy.spatial import Voronoi

from carlife import AMBER, COOL, CYAN, DARK, GLOW, Life, M, PINK, STEEL, WARM, WHITE, WOOD
from hel import dim, mixed
from parts import Face, hold, normal_of
from street import noise

L = Life('cars_luola', (7300.0, 298.0)); R = L.r
DEG = 203.0; T = L.T(7296.6, 302.6, DEG); F = T.small(); FL = 48.08           # (the portal looks NNE over the yard; u to the right hand of whoever stands before it; FL the tunnel's floor)
O, TOP = 2.5, FL + 3.9                                                         # (the opening: half its width, its head)


def pool(x, z, r, col, k=0.35, n=14, oval=1.0, deg=0.0):
    """Light on uneven ground: as the box's own, but laid in squares of a metre, so the slope does not come through it."""
    c = [(((col >> s) & 255) / 255) ** 2.2 * k * GLOW for s in (16, 8, 0)]; a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); R1 = math.ceil(r * max(1, oval)); X0, Z0 = round(x), round(z)
    def K(X, Z): e, w = (X - x) * ca + (Z - z) * sa, -(X - x) * sa + (Z - z) * ca; q = 1 - math.hypot(e / oval, w) / r; return max(0.0, q) ** 2 * (0.6 + 0.4 * max(0, q)); 
    P = lambda X, Z: (*L.S.uv((X, Z)), M.ground(X, Z) + 0.035)
    for i in range(-R1, R1 + 1):
        for j in range(-R1, R1 + 1):
            q = [(X0 + i, Z0 + j), (X0 + i + 1, Z0 + j), (X0 + i + 1, Z0 + j + 1), (X0 + i, Z0 + j + 1)]; k1 = [K(*p) for p in q]
            if max(k1) > 0.004: L.raw('glow', [P(*p) for p in q], [tuple(v * w for v in c) for w in k1])
L.pool = pool


# ---- the light inside, worked out here: the tunnel's faces shine by themselves, each corner as bright as its lamps make it
HY, V0, V1, S1 = FL + 1.8, -4.7, -8.0, 0.4                                    # (from V0 back to V1 everything draws together towards a point at eye's height: eight metres that look like forty)
sc = lambda v: 1.0 if v > V0 else 1 + (S1 - 1) * (V0 - v) / (V0 - V1)
W = lambda u, v, y: (u * sc(v), v, HY + (y - HY) * sc(v))
LAMPS = [(W(0.0, v, FL + 3.72), k) for v, k in ((-0.9, 2.6), (-2.9, 2.4), (-4.9, 1.6), (-6.0, 0.8), (-6.9, 0.4), (-7.6, 0.2))]


def shine(p, n, alb):
    """How bright a face at p (u, v, y) looking along n is, its own colour alb (light, r g b)."""
    e = 0.035 + 0.03 * max(0, 1 + p[1] / 3)
    for (a, b, c), k in LAMPS:
        d = (a - p[0], b - p[1], c - p[2]); q = math.sqrt(sum(x * x for x in d)) or 0.01; e += 1.15 * k * (0.16 + 0.84 * max(0.0, sum(x * y for x, y in zip(d, n)) / q)) / (0.55 + q * q)
    return tuple(min(1.0, a * e * c) for a, c in zip(alb, (1.0, 0.63, 0.36)))


def inside(pts, alb, out, lamp=None, fine=False):
    """A face of the tunnel: pts (u, v, y) before the drawing together, alb its colour (a figure, or one a corner)."""
    q = [W(*p) for p in pts]; d = T.D(out); p = [(*T.P(a, b), c) for a, b, c in q]; p = [(a, c - L.y0, b) for a, b, c in p]; n = normal_of(p); up = n[0] * d[0] + n[1] * d[2] + n[2] * d[1] >= 0
    alb = alb if isinstance(alb, list) else [alb] * len(q); g = lambda h: tuple((((h >> s) & 255) / 255) ** 2.2 for s in (16, 8, 0)); l = math.sqrt(sum(x * x for x in out)); o = tuple(x / l for x in out)
    c = [g(lamp) if lamp is not None else shine(a, o, g(h)) for a, h in zip(q, alb)]
    (L.f if fine else L.k).f.append(Face('lamp', p if up else p[::-1], c if up else c[::-1], n if up else tuple(-x for x in n), lit=True))


def crate(u0, u1, v0, v1, y0, y1, col, skip='b', fine=False):
    for k, pts, o in (('w', [(u0, v0, y0), (u0, v1, y0), (u0, v1, y1), (u0, v0, y1)], (-1, 0, 0)), ('e', [(u1, v0, y0), (u1, v1, y0), (u1, v1, y1), (u1, v0, y1)], (1, 0, 0)), ('n', [(u0, v0, y0), (u1, v0, y0), (u1, v0, y1), (u0, v0, y1)], (0, -1, 0)),
                      ('s', [(u0, v1, y0), (u1, v1, y0), (u1, v1, y1), (u0, v1, y1)], (0, 1, 0)), ('t', [(u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)], (0, 0, 1)), ('b', [(u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0)], (0, 0, -1))):
        if k not in skip: inside(pts, col, o, fine=fine)


def soft(s, t, i, w=1.0):
    """A slow wander between 0 and 1 over the rock."""
    s, t = s / w + 40, t / w + 40; a, b = int(s), int(t); f, g = s - a, t - b; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); return (noise(a, b, i) * (1 - f) + noise(a + 1, b, i) * f) * (1 - g) + (noise(a, b + 1, i) * (1 - f) + noise(a + 1, b + 1, i) * f) * g


# ---- the tunnel: blasted walls, a cast floor with its worn yellow lines, a cable tray, the fat air duct, caged lamps that go away smaller
ARCH = [(-2.72, 0.0), (-2.8, 0.7), (-2.78, 1.5), (-2.68, 2.3), (-2.42, 3.0), (-1.85, 3.62), (-1.0, 4.02), (0.0, 4.15), (1.0, 4.02), (1.85, 3.62), (2.42, 3.0), (2.68, 2.3), (2.78, 1.5), (2.8, 0.7), (2.72, 0.0)]
VS = [0.0, -0.3, -0.62, -0.95, -1.3, -1.6, -1.95, -2.25, -2.6, -2.9, -3.25, -3.6, -3.9, -4.2, -4.5, -4.75, -5.0, -5.25, -5.5, -5.75, -6.0, -6.25, -6.5, -6.75, -7.0, -7.25, -7.5, -7.75, -8.0]
ARCH = [tuple(a + (b - a) * f for a, b in zip(p, q)) for p, q in zip(ARCH, ARCH[1:]) for f in (0.0, 0.5)][::1] + [ARCH[-1]]; ARCH = [p for j, p in enumerate(ARCH) if j in (0, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 16, 17, 18, 20, 21, 22, 23, 24, 25, 26, 28)]
def rough(i, j):
    u, h = ARCH[j]; k = (0.3 * (soft(i * 0.5, j * 0.6, 5) - 0.45) + 0.16 * (noise(i, j, 5) - 0.5)) * (i > 0); a = math.atan2(h - 1.6, u); return (u + k * math.cos(a), VS[i] + 0.12 * (noise(i, j, 9) - 0.5) * (0 < i < len(VS) - 1), FL + max(0.0, h + k * math.sin(a) * (j not in (0, len(ARCH) - 1))))
rock = lambda i, j: mixed(mixed(0xb4acb2, 0x6b6670, soft(i * 0.6, j * 0.7, 2)), (0xa8705a, 0xe4dfda)[int(noise(i // 3, j // 3, 7) * 2)], 0.7 * max(0, soft(i * 0.45, j * 0.5, 3) - 0.45))
for i in range(len(VS) - 1):
    for j in range(len(ARCH) - 1):
        q = [rough(i, j), rough(i, j + 1), rough(i + 1, j + 1), rough(i + 1, j)]; m = [(ARCH[j][k] + ARCH[j + 1][k]) / 2 for k in (0, 1)]; c = rock(i, j)
        for t in ((0, 1, 2), (0, 2, 3)):                            # (each rock face turned its own way, or it would be a plastered pipe)
            a = [q[k] for k in t]; e, g = [[a[k][x] - a[0][x] for x in range(3)] for k in (1, 2)]; n = (e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]); s = -1 if n[0] * m[0] + n[2] * (m[1] - 1.6) > 0 else 1
            inside(a, dim(c, 0.84 + 0.3 * noise(i, j, t[1])), tuple(x * s for x in n))
    a, b = VS[i], VS[i + 1]; U = (-2.9, -1.02, -0.92, 0.0, 0.92, 1.02, 2.9); wear = noise(i, 4, 4) > 0.24
    for j, (p, r) in enumerate(zip(U, U[1:])): inside([(p, a, FL), (r, a, FL), (r, b, FL), (p, b, FL)], 0xd8b45a if j in (1, 4) and wear else (0x8f8a88, 0x99938e)[(i + j) % 2], (0, 0, 1))
for j in range(len(ARCH) - 1):                                        # (the rock between the first ring and the concrete before it)
    a, b = rough(0, j), rough(0, j + 1); o = lambda p: (p[0] * 1.32, 0.0, FL + 1.6 + (p[2] - FL - 1.6) * 1.32); inside([a, b, o(b), o(a)], dim(rock(0, j), 0.7), (0, 1, 0))
inside([(-2.8, V1, FL), (2.8, V1, FL), (2.4, V1, FL + 3.1), (-2.4, V1, FL + 3.1)], 0x000000, (0, 1, 0), lamp=0x4a2a1c); inside([(-2.4, V1 + 0.01, FL + 3.1), (2.4, V1 + 0.01, FL + 3.1), (1.0, V1 + 0.01, FL + 4.1), (-1.0, V1 + 0.01, FL + 4.1)], 0, (0, 1, 0), lamp=0x6b3a22)
for (a, b, y), k in LAMPS[:5]:                                       # (a lamp in its cage)
    s = sc(b); u0, v0 = a, b; hold(0.2); T.box('lamp', u0 - 0.11 * s, u0 + 0.11 * s, v0 - 0.2 * s, v0 + 0.2 * s, y + 0.02, y + 0.16 * s + 0.02, 0xffe7b8, 't', True); hold(1.0)
    for e in (-0.14, 0.0, 0.14): F.bar('metal', (u0 - 0.15 * s, v0 + e * s, y - 0.02), (u0 + 0.15 * s, v0 + e * s, y - 0.02), 0.016 * s, 0.016 * s, DARK, skip='az')
for i in range(len(VS) - 1):
    a, b = VS[i], VS[i + 1]; inside([(-2.35, a, FL + 2.62), (-1.95, a, FL + 2.62), (-1.95, b, FL + 2.62), (-2.35, b, FL + 2.62)], 0x7d828a, (0, 0, -1)); inside([(-1.95, a, FL + 2.62), (-1.95, b, FL + 2.62), (-1.95, b, FL + 2.74), (-1.95, a, FL + 2.74)], 0xa9afb6, (1, 0, 0))
    for k, (e, c) in enumerate(((0.0, 0x3a3a44), (0.1, 0xb0453c), (0.2, 0x3a3a44))): inside([(-1.94 - e * 0.2, a, FL + 2.76 + e * 0.6), (-1.94 - e * 0.2, b, FL + 2.76 + e * 0.6), (-1.96 - e * 0.2, b, FL + 2.81 + e * 0.6), (-1.96 - e * 0.2, a, FL + 2.81 + e * 0.6)], c, (1, 0, 0.3), fine=True)
    if i: 
        for k in range(7):                                           # (the duct, a ring of brighter seam at each joint)
            t0, t1 = 2 * math.pi * k / 7, 2 * math.pi * (k + 1) / 7; P = lambda v, t: (1.72 + 0.3 * math.cos(t), v, FL + 3.08 + 0.3 * math.sin(t)); m = (t0 + t1) / 2; inside([P(a, t0), P(a, t1), P(b, t1), P(b, t0)], 0xb7bdc2 if i % 2 else 0x9ea5ab, (math.cos(m), 0, math.sin(m)))

# ---- one that sleeps under its dust sheet, and far in, small, somebody's lamps coming out
SHEET = [(0.0, 0.62), (0.05, 0.8), (0.16, 0.88), (0.3, 0.95), (0.4, 1.3), (0.52, 1.43), (0.66, 1.42), (0.76, 1.26), (0.86, 1.0), (0.96, 0.92), (1.0, 0.66)]; N = len(SHEET)
def cloth(i, j):
    if i in (0, N + 1): u, v, y = cloth(1 if i == 0 else N, j); return (u * 1.02, v + (0.1 if i == 0 else -0.1), FL + 0.05)
    t, h = SHEET[i - 1]; a = (j - 5) / 5; s = -1 if a < 0 else 1; a = abs(a); r = 0.62 + 0.22 * (h < 1.05); u, y = ((0.0, h + 0.015), (r * 0.55, h), (r, h * 0.965 - 0.02), (0.86, min(h, 0.8)), (0.9, 0.42), (0.95, 0.05))[round(a * 5)]
    k = 0.05 * math.sin(i * 2.4 + j) * (a > 0.75); return (-1.62 + s * (u + k), -0.95 - 4.15 * t, FL + y)
for i in range(N + 1):
    for j in range(10):
        q = [cloth(i, j), cloth(i, j + 1), cloth(i + 1, j + 1), cloth(i + 1, j)]; e, g = [q[2][x] - q[0][x] for x in range(3)], [q[3][x] - q[1][x] for x in range(3)]; n = [e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]]; m = (sum(p[0] for p in q) / 4 + 1.62, 0, sum(p[2] for p in q) / 4 - FL - 0.4)
        s = 1 if n[0] * m[0] + n[2] * m[2] + (n[1] * (1 if i == 0 else -1 if i == N else 0)) >= 0 else -1; inside(q, dim(0xf2ece4 if j % 2 else 0xb4636a, 1.0 if i % 3 else 0.9), tuple(x * s for x in n))
x = 0.9; v = -7.35
for p in ([(x - 0.86, 0.25), (x + 0.86, 0.25), (x + 0.9, 0.8), (x - 0.9, 0.8)], [(x - 0.86, 0.8), (x + 0.86, 0.8), (x + 0.6, 1.4), (x - 0.6, 1.4)]): inside([(a, v, FL + b) for a, b in p], 0x2a2024, (0, 1, 0), lamp=0x1d1418)
for s in (-1, 1): inside([(x + s * 0.62 + 0.17 * math.cos(math.pi * k / 4), v + 0.02, FL + 0.66 + 0.17 * math.sin(math.pi * k / 4)) for k in range(8)][:4], 0, (0, 1, 0), lamp=0xfff4d6); inside([(x + s * 0.62 + 0.17 * math.cos(math.pi * k / 4), v + 0.02, FL + 0.66 + 0.17 * math.sin(math.pi * k / 4)) for k in (3, 4, 5, 6)], 0, (0, 1, 0), lamp=0xfff4d6); inside([(x + s * 0.62 + 0.17 * math.cos(math.pi * k / 4), v + 0.02, FL + 0.66 + 0.17 * math.sin(math.pi * k / 4)) for k in (0, 3, 6, 7)], 0, (0, 1, 0), lamp=0xfff4d6)
crate(2.05, 2.6, -0.75, -0.3, FL, FL + 0.42, 0xa56a48); crate(2.1, 2.5, -0.7, -0.35, FL + 0.42, FL + 0.78, 0x6f8f72, fine=True); crate(-2.62, -2.3, -0.62, -0.3, FL, FL + 0.5, 0xc8a24a)


# ---- the rock: broken along its joints into blocks (cells round scattered points, each its own plane), one skin from the yard's edge up, over the top and back to the hill's
# (the way it goes on the ground, west to east; and where its top comes back to the ground at the cliff's edge, by the fence that stands there)
FOOT = [(7282.6, 309.6), (7285.6, 308.0), (7288.4, 305.9), (7291.0, 303.2), tuple(L.xz(T, 3.4, 0.15)), tuple(L.xz(T, -3.4, 0.15)), (7303.2, 305.0), (7306.6, 306.2), (7310.0, 307.2), (7313.6, 307.6)]
EDGE = [(7280.4, 310.6), (7284.0, 312.6), (7287.4, 313.9), (7291.0, 314.7), (7294.4, 315.0), (7301.0, 313.6), (7304.4, 312.7), (7307.4, 311.9), (7310.6, 311.1), (7314.2, 310.1)]
arc = np.cumsum([0] + [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(FOOT, FOOT[1:])]); S = arc[-1]; MID = (arc[4] + arc[5]) / 2; TT, CT = 6.4, 8.0
along = lambda s, P: (float(np.interp(s, arc, [p[0] for p in P])), float(np.interp(s, arc, [p[1] for p in P])))
def out(s):
    a, b = along(max(0, s - 0.9), FOOT), along(min(S, s + 0.9), FOOT); l = math.hypot(b[0] - a[0], b[1] - a[1]); return ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
def crest(s): return 53.0 + 1.1 * math.exp(-((s - MID) / 8) ** 2) + 0.4 * math.sin(s * 0.9) * math.sin(s * 0.37 + 1)
def Q(s, t, d):
    """The skin's point (x, z, y): s along the rock, t up its face (to TT) and then back over its top, d out of it."""
    n = out(min(S, max(0, s))); x, z = along(s, FOOT); lean = 0.95 if abs(s - MID) > 4 else 0.45; g = M.ground(x, z) - 0.7; w = min(1.0, max(0.0, min(s, S - s) / 3.4)); w = w * w * (3 - 2 * w); h = g + 0.9 + (crest(s) - g - 0.9) * w; d *= 0.3 + 0.7 * w      # (it dies away into the hill at both ends) - (0.45 if abs(s - MID) < 3.6 else 0)
    if t < TT + 1.5: d = min(d, max(0.0, abs(s - MID) - 3.7) * 0.35)                # (nothing leans through the portal)
    if t <= TT: e = max(0.0, t) / TT; k = d - lean * e ** 1.4; return (x + n[0] * k, z + n[1] * k, g + (h - g) * e)
    e = min(1.0, (t - TT) / CT); X, Z = along(s, EDGE); a, b = x - n[0] * lean, z - n[1] * lean; p, q = a + (X - a) * e, b + (Z - b) * e; g = M.ground(p, q); f = min(1, e * 1.25)
    return (p, q, max(h + (M.ground(X, Z) - h) * f, g + 0.12 - 0.5 * (1 - w)) + d * (0.8 - 0.6 * e) - 0.5 * max(0, e - 0.86) / 0.14)

R2 = np.random.default_rng(11); near = lambda s: 1 + 0.6 * min(1, max(0, abs(s - MID) - 6) / 9)
def scatter(ds, dt, t0, t1, jit, grow=True):
    P = []; t = t0; j = 0
    while t < t1:
        s = -2.2 + (j % 2) * ds / 2
        while s < S + 2.2: k = near(s) if grow else 1; P.append((s + R2.uniform(-jit, jit) * ds * k, t + R2.uniform(-jit, jit) * dt)); s += ds * k
        t += dt; j += 1
    return P
SKEW = np.array([[1, 0.28], [-0.2, 1]])                                         # (the joints fall to the west)
big = np.array(scatter(2.5, 1.9, -2, TT + 1, 0.42)); tilt = R2.normal(0, 1, (len(big), 3)); P = []
for q in scatter(0.62, 0.5, -1.5, TT - 0.2, 0.44): P.append(q)                 # (splinters ...)
P = np.array(P + scatter(1.5, 1.4, TT + 0.4, TT + CT + 2.6, 0.4, False)); small = R2.normal(0, 1, (len(P), 3)); whole = R2.random(len(P)) < 0.5
home = [int(np.argmin((((big - q) @ SKEW) ** 2 * (1, 1.6)).sum(1))) for q in P]
def depth(i, s, t):
    """How far block i's own plane stands out at (s, t): the great block's, and for a chipped splinter its own on top of that."""
    q = P[i]; top = q[1] > TT; g, m = tilt[home[i]], small[i]; a = big[home[i]]
    if top: return 0.28 * (soft(s, t, 3, 3.4) - 0.5) + 0.05 * m[0] * (q[1] < TT + 5)
    return 0.3 * g[0] + 0.11 * g[1] * (s - a[0]) + 0.15 * g[2] * (t - a[1]) + (0 if whole[i] else -0.05 + 0.07 * m[0] + 0.2 * m[1] * (s - q[0]) + 0.24 * m[2] * (t - q[1]))
VD = Voronoi(P); hole = lambda p: abs(p[0] - MID) < 3.12 and p[1] < TT and Q(p[0], p[1], 0)[2] < FL + 4.75
live = {i for i, p in enumerate(P) if -0.2 < p[0] < S + 0.2 and -0.3 < p[1] < TT + CT + 0.4 and not hole(p)}
GREY, DEEP, PALE, ROSE, RUSTY, MOSS, HEATH = 0x9a9298, 0x625d68, 0xb9b0ac, 0xb09088, 0x9c7458, 0x838c5c, 0x94796a
def stone(s, t, up=0.0):
    """The rock's colour there: grey with a rosy vein, rust and seeping water down the face, moss and heather where it lies flat."""
    c = mixed(mixed(GREY, PALE, soft(s, t, 1, 1.7)), ROSE, 0.8 * max(0, soft(s + t * 0.5, t, 2, 2.6) - 0.45) / 0.55)
    if t <= TT:
        c = mixed(c, RUSTY, 0.75 * max(0, soft(s, t * 0.22, 6, 0.9) - 0.52) / 0.48); c = mixed(c, DEEP, min(0.85, 1.9 * max(0, soft(s + 9, t * 0.12, 7, 0.75) - 0.5))); c = mixed(c, DEEP, 0.4 * max(0, 1 - t / 1.6)); c = mixed(c, MOSS, 0.55 * max(0, (t - TT + 0.9) / 0.9))
        return mixed(c, MOSS, min(0.7, max(0, up - 0.45) * 2))
    k = soft(s, t, 4, 2.2); return mixed(c, MOSS if k > 0.5 else HEATH, min(0.85, abs(k - 0.5) * 3.4) * min(1, 0.4 + (t - TT) / 2))
at = {}; where = {}
def corner(i, v):
    if (i, v) not in at: p = VD.vertices[v]; at[i, v] = w = Q(p[0], p[1], depth(i, p[0], p[1])); u = uvy(w); where[u] = (p[0], p[1])
    return at[i, v]
uvy = lambda p: (*L.S.uv((p[0], p[1])), p[2])
LIT = (((7307.2, 301.6, 49.2), 4.6, 0xffb070, 0.5), ((*L.xz(T, 0, 0.4), 54.0), 3.4, 0xff9ac8, 0.45), ((*L.xz(T, 3.6, 1.2), 50.6), 2.0, 0xffcf90, 0.5), ((*L.xz(T, -3.6, 1.2), 50.6), 2.0, 0xffcf90, 0.5), ((7303.4, 309.2, 55.6), 4.0, 0x9fe6ee, 0.25))        # (what the fire, the name and the lamps lay on it)
def rockface(q, n, up, k):
    """One face of it, each corner in its own place's colour."""
    def c(u, v, y):
        h = dim(stone(*where[u, v, y], up), k)
        for (a, b, e), r, hue, w in LIT: h = mixed(h, hue, w * math.exp(-((u + L.o[0] - a) ** 2 + (v + L.o[1] - b) ** 2 + (y - e) ** 2) / r ** 2))
        return h
    L.k.face('granite', q, c, n)
hold(0.75)
for i in sorted(live):
    g = VD.regions[VD.point_region[i]]
    if -1 in g or len(g) < 3: continue
    c = [corner(i, v) for v in g]; n = [0, 0, 0]
    for a, b in zip(c, c[1:] + c[:1]): n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    N3 = out(min(S, max(0, P[i][0]))); o = (N3[0], N3[1], 0.25) if P[i][1] <= TT else (0, 0, 1); s = 1 if sum(a * b for a, b in zip(n, o)) > 0 else -1; l = math.sqrt(sum(a * a for a in n)) or 1; k = 1 if whole[i] else 0.94 + 0.14 * noise(i, 1, 1)
    for a in range(1, len(c) - 1, 2): rockface([uvy(c[k]) for k in ([0, a, a + 1] + ([a + 2] if a + 2 < len(c) else []))], tuple(s * x for x in n), s * n[2] / l if P[i][1] <= TT else 0, k)
meet = {}
for (i, j), (a, b) in zip(VD.ridge_points, VD.ridge_vertices):
    for v in (a, b): meet.setdefault(v, set()).update((int(i), int(j)))
    if a < 0 or i not in live or j not in live: continue
    q = [corner(i, a), corner(i, b), corner(j, b), corner(j, a)]
    if max(math.dist(q[0], q[3]), math.dist(q[1], q[2])) < 0.012: continue
    s, t = (P[i] + P[j]) / 2; n = out(min(S, max(0, s))); n = (n[0], n[1], 0.2) if t <= TT else (0, 0, 1); di, dj = (depth(e, *((VD.vertices[a] + VD.vertices[b]) / 2)) for e in (i, j)); hi, lo = (i, j) if di > dj else (j, i)
    A, B = Q(*P[hi], 0), Q(*P[lo], 0); l = math.dist(A, B) or 1; w = min(1.6, abs(di - dj) * 7); rockface([uvy(p) for p in q], tuple(x * 0.6 + w * (e - d) / l for x, d, e in zip(n, A, B)), 0.9 if B[2] > A[2] + 0.2 and w > 0.8 else 0, 0.86)
for v, c in meet.items():
    c = [i for i in c if i in live]
    if v < 0 or len(c) < 3: continue
    q = [uvy(corner(i, v)) for i in c[:3]]
    if max(math.dist(q[0], q[1]), math.dist(q[1], q[2])) > 0.02: n = out(min(S, max(0, P[c[0]][0]))); rockface(q, (n[0], n[1], 0.3) if P[c[0]][1] <= TT else (0, 0, 1), 0, 0.86)
hold(1.0)
face_at = lambda s, t, o=0.0: (lambda i: uvy(Q(s, t, depth(i, s, t) + o)))(int(np.argmin(((P - (s, t)) ** 2).sum(1))))

# ---- what is on the rock: the halves of the drill holes, pale streaks where water has run out of a joint for sixty years, bolts with their plates, dry grass at its foot
def strip(s, t0, t1, w0, w1, mid, edge, o=0.03, part='paint', wob=0.0, step=0.3, jump=9.0):
    """A strip lying on the rock from t0 down to t1, w0 wide at its head and w1 at its foot; it breaks off where the rock steps by more than jump."""
    if not 3.0 < s < S - 3.0: return
    n = max(2, round((t0 - t1) / step)); N3 = out(s); rows = []
    for k in range(n + 1): e = k / n; w = w0 + (w1 - w0) * e; a = s + wob * (noise(int(s * 9), k, 2) - 0.5); q = t0 + (t1 - t0) * e; rows.append([face_at(a - w, q, o), face_at(a, q, o + (0.02 if wob else 0)), face_at(a + w, q, o)])
    d = lambda p: p[0] * N3[0] + p[1] * N3[1]
    for r, q in zip(rows, rows[1:]):
        if max(abs(d(r[1]) - d(q[1])), abs(d(r[0]) - d(r[2])), abs(d(q[0]) - d(q[2]))) > jump: continue
        for j in (0, 1): U = {tuple(r[j]): (edge, mid)[j], tuple(r[j + 1]): (mid, edge)[j], tuple(q[j]): (edge, mid)[j], tuple(q[j + 1]): (mid, edge)[j]}; L.f.face(part, [r[j], r[j + 1], q[j + 1], q[j]], lambda u, v, y: U[u, v, y], (N3[0], N3[1], 0.1))
hold(0.8)
for e in (-13.4, -12.5, -11.6, -10.7, -8.6, -7.7, -6.8, -5.3, -4.5, 4.3, 5.1, 6.0, 6.9, 7.8, 9.6, 10.5): k = noise(int(e * 7), 1, 3); strip(MID + e, TT * (0.74 + 0.2 * k), TT * (0.2 + 0.35 * noise(int(e * 7), 2, 3)), 0.04, 0.04, 0x4b4650, 0x8d868b, o=0.012, part='stone', step=0.16, jump=0.07)
for e, t0, n, long in ((-6.5, 5.3, 7, 3.2), (-10.2, 4.7, 5, 2.6), (-3.95, 5.8, 5, 3.4), (4.2, 5.9, 7, 3.8), (8.5, 4.9, 6, 3.0), (11.6, 4.5, 4, 2.0)):
    for k in range(n): h = long * (0.35 + 0.65 * noise(k, int(e * 5), 4)); strip(MID + e + 0.2 * (k - n / 2) + 0.34 * (noise(k, int(e * 3), 1) - 0.5), t0 + 0.45 * (noise(k, int(e * 3), 2) - 0.4), t0 - h, 0.03 + 0.04 * noise(k, int(e * 3), 6), 0.005, 0xefe9e4, 0xc9c1c1, o=0.02, wob=0.03, step=0.2, jump=0.2)
for a, t in ((-4.4, 5.2), (-4.7, 3.6), (-4.3, 2.1), (4.2, 5.0), (4.6, 3.3), (4.2, 1.9), (-7.0, 4.4), (-7.4, 2.6), (6.9, 4.3), (7.2, 2.5), (-2.4, 6.1), (0.2, 6.2), (2.6, 6.0), (-10.0, 3.6), (10.2, 3.4)):
    p = face_at(MID + a, t, 0.05); N3 = out(MID + a); q = L.S.turn(L.k, (p[0] + L.o[0], p[1] + L.o[1]), math.degrees(math.atan2(-N3[0], N3[1])), L.f).small(); q.box('metal', -0.13, 0.13, -0.06, 0.02, p[2] - 0.13, p[2] + 0.13, 0x8f7a6c, 'n'); q.box('metal', -0.045, 0.045, 0.02, 0.09, p[2] - 0.045, p[2] + 0.045, 0xb9a08c, 'n'); q.box('metal', -0.02, 0.02, 0.09, 0.2, p[2] - 0.02, p[2] + 0.02, 0x6f625c, 'n')
def lump(x, z, r, col, sink=0.3):
    """A loose stone: a box knocked out of shape."""
    a = R.uniform(0, 6.28); q = [(sx * r * R.uniform(0.6, 1.1), sz * r * R.uniform(0.5, 0.9), (-sink if sy < 0 else R.uniform(0.5, 1.0)) * r) for sy in (-1, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; y = min(M.ground(x + i * r * 0.7, z + j * r * 0.7) for i in (-1, 1) for j in (-1, 1)); u, v = L.S.uv((x, z)); c, s = math.cos(a), math.sin(a)
    q = [(u + a1 * c - b1 * s, v + a1 * s + b1 * c, y + h) for a1, b1, h in q]; g = L.f if r < 0.24 else L.k; m = [sum(p[i] for p in q) / 8 for i in range(3)]
    for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        for h in ((0, 1, 2), (0, 2, 3)): w = [q[f[i]] for i in h]; e = [sum(p[i] for p in w) / 3 - m[i] for i in range(3)]; g.face('granite', w, dim(col, R.uniform(0.9, 1.1)), tuple(e))
hold(0.75)
for k in range(120):                                                 # (what came down and was kicked aside, most of it at the east end where the bank begins)
    s = R.choice((R.uniform(0.8, MID - 5.2), R.uniform(MID + 5.0, S - 0.5), R.uniform(S - 9, S))); r = R.choice((0.09, 0.12, 0.14, 0.18, 0.22, 0.3, 0.42)); x, z = along(s, FOOT); N3 = out(s); d = R.uniform(0.15, 0.45) + r * 0.6 + R.uniform(0, 0.9) * (r < 0.25); lump(x + N3[0] * d, z + N3[1] * d, r, mixed(GREY, (ROSE, DEEP, PALE)[k % 3], R.uniform(0, 0.6)))
for k in range(150):                                                 # (heather and grass over the brow)
    s = R.uniform(0.6, S - 0.6); q = R.uniform(TT + 0.15, TT + 3.6) if k % 3 else R.uniform(TT + 0.1, TT + 0.8)
    if abs(s - MID) < 4 and q < TT + 1.2: continue
    if soft(s, q, 4, 2.2) < 0.42 and k % 4: continue
    u, v, y = face_at(s, q); c = R.choice((0xa79a62, 0x8f9a5c, 0xa8788a, 0x7f8c55))
    for b in range(3): a = R.uniform(0, 6.28); h = R.uniform(0.14, 0.42); w = R.uniform(0.05, 0.25); e = 0.05; L.f.face('sheet', [(u - e * math.sin(a), v + e * math.cos(a), y - 0.05), (u + e * math.sin(a), v - e * math.cos(a), y - 0.05), (u + w * math.cos(a), v + w * math.sin(a), y + h)], dim(c, R.uniform(0.85, 1.1)), (math.cos(a), math.sin(a), 0.2))
for w, c in ((0.0, 0x55555e), (0.12, 0xb0705a)): L.f.tube('metal', [face_at(MID + 5.6 + w + 0.12 * math.sin(k * 1.7), TT + 1.6 - k * 0.55, 0.07) for k in range(11)], 0.03, c, 5)          # (the shaft's cables down the rock)
for k in range(110):                                                 # (tufts, never on the way in)
    s = R.uniform(0.5, S - 0.3); x, z = along(s, FOOT); N3 = out(s); d = R.uniform(0.35, 1.1); x, z = x + N3[0] * d, z + N3[1] * d
    if abs(s - MID) < 4.6: continue
    u, v = L.S.uv((x, z)); y = M.ground(x, z); c = R.choice((0xb8ad74, 0x9aa365, 0xc7b684, 0x87935a))
    for b in range(4): a = R.uniform(0, 6.28); h = R.uniform(0.18, 0.5); e = 0.03; w = R.uniform(0.05, 0.2); L.f.face('sheet', [(u - e * math.sin(a), v + e * math.cos(a), y - 0.02), (u + e * math.sin(a), v - e * math.cos(a), y - 0.02), (u + w * math.cos(a), v + w * math.sin(a), y + h)], dim(c, R.uniform(0.85, 1.1)), (math.cos(a), math.sin(a), 0.2))
hold(1.0)

# ---- the portal: a frame of board-marked concrete, stained under its lamps, a step's worth of ramp before it
def cast(u, v, y): return dim(mixed(0xb9b3aa, 0x8f8a88, 0.35 * noise(int(u * 3), int(y * 0.7), 3) + (0.3 if y < FL + 0.5 else 0)), 0.94 + 0.08 * (int((y - FL) / 0.34) % 2))
J = [FL - 0.6, FL + 0.34, FL + 1.02, FL + 1.7, FL + 2.38, FL + 3.06, FL + 3.4]; G = 0.7
for s in (-1, 1):
    for a, b in zip(J, J[1:]): T.box('concrete', s * O, s * 3.45, -0.5, G, a, b, cast, 'b' if a > FL else 'b')
    T.face('concrete', [(s * O, G, FL + 3.4), (s * (O - 0.5), G, TOP), (s * 3.45, G, TOP), (s * 3.45, G, FL + 3.4)], cast, (0, 1, 0)); T.face('concrete', [(s * O, G, FL + 3.4), (s * (O - 0.5), G, TOP), (s * (O - 0.5), -0.5, TOP), (s * O, -0.5, FL + 3.4)], 0x9d968e, (-s, 0, -1)); T.face('concrete', [(s * 3.45, G, FL + 3.4), (s * 3.45, G, TOP), (s * 3.45, -0.5, TOP), (s * 3.45, -0.5, FL + 3.4)], cast, (s, 0, 0))
T.box('concrete', -3.45, 3.45, -0.5, G, TOP, FL + 5.15, cast, ''); T.box('concrete', -3.6, 3.6, -0.5, G + 0.14, FL + 5.15, FL + 5.32, 0xa8a29a, ''); T.box('concrete', -3.45, 3.45, -0.6, G, FL - 0.7, FL, 0x918c86, 'b')
A0 = [L.gy(T, u, G + 1.5) + 0.02 for u in (-3.45, 3.45)]; T.face('concrete', [(-3.45, G, FL), (3.45, G, FL), (3.45, G + 1.5, A0[1]), (-3.45, G + 1.5, A0[0])], lambda u, v, y: mixed(0x9a958f, 0x5f5c62, 0.5 * (abs(abs(u) - 0.75) < 0.4)), (0, 0, 1))
for s, q in ((-3.45, A0[0]), (3.45, A0[1])): T.face('concrete', [(s, G, FL), (s, G, FL - 0.6), (s, G + 1.5, q - 0.3), (s, G + 1.5, q)], 0x8d8882, (s, 0, 0))
F.box('metal', -O, O, G + 0.02, G + 0.3, FL - 0.02, FL + 0.012, 0x55555e, 'b'); [F.box('metal', -O + 0.05 + i * 0.25, -O + 0.17 + i * 0.25, G + 0.04, G + 0.28, FL + 0.012, FL + 0.016, 0x2c2c33, 'bnswe') for i in range(20)]                    # (the drain's grate)
L.word(T, 0.0, G + 0.012, FL + 4.5, 'VÄESTÖNSUOJA', 0.36, 0x4a4750, keep=0.6); L.word(F, 0.0, G + 0.012, FL + 4.12, 'VSS 4', 0.2, 0x8a4a40, font='slim', keep=0.7)
for u, w, h in ((-1.9, 0.09, 0.9), (-1.2, 0.05, 0.6), (0.7, 0.07, 0.8), (2.2, 0.1, 1.1), (2.9, 0.05, 1.5), (-3.0, 0.08, 1.7)): F.face('stone', [(u - w, G + 0.008, FL + 5.14), (u + w, G + 0.008, FL + 5.14), (u + w * 0.3, G + 0.008, FL + 5.14 - h), (u - w * 0.3, G + 0.008, FL + 5.14 - h)], lambda a, b, y: mixed(0xa89a90, 0x6b5a54, max(0, min(1, (y - FL - 3.6) / 1.5))), (0, 1, 0))
for s in (-1, 1):                                                    # (a bulkhead lamp in its cage on each side, its light down the concrete)
    c = s * 2.98; F.lathe('metal', c, G + 0.04, [(0.0, FL + 2.9), (0.001, FL + 2.9)], DARK, 4); F.box('metal', c - 0.13, c + 0.13, G, G + 0.06, FL + 2.62, FL + 3.0, 0x55555e, 'n'); hold(0.2); F.box('lamp', c - 0.09, c + 0.09, G + 0.06, G + 0.18, FL + 2.67, FL + 2.95, 0xffdf9e, 'n', True); hold(1.0)
    for e in (-0.05, 0.05): F.bar('metal', (c + e, G + 0.2, FL + 2.64), (c + e, G + 0.2, FL + 2.98), 0.014, 0.014, DARK, skip='az')
    F.bar('metal', (c - 0.1, G + 0.2, FL + 2.81), (c + 0.1, G + 0.2, FL + 2.81), 0.014, 0.014, DARK, skip='az'); L.halo(T, c, G + 0.02, FL + 2.7, 0.75, 1.5, WARM, 0.32)

# ---- the blast door: two leaves of steel a hand and a half thick; one swung back against the rock with its inside to the yard, one half open
BW, BH, BD = 2.62, 4.02, 0.3; ENAMEL, OUTER = 0x93a89c, 0xb2ad9f
def leaf(side, deg):
    """A door leaf on its hinge at u = side * 2.72, `deg` open; its frame runs from the hinge along x to its free edge, its outside to +v when shut."""
    D = T.turn((side * 2.78, G + 0.16), side * -deg); X = lambda a: -side * a; q = D.small(); y0, y1 = FL + 0.07, FL + 0.07 + BH; hold(0.8)
    worn = lambda u, v, y: mixed(OUTER, 0x8a5f48, 0.55 * max(0, 1 - (y - y0) / 0.9) * noise(int(u * 4), int(y * 5), 1) + 0.25 * (noise(int(u * 3 + 9), int(y * 2), 6) > 0.8)); inner = lambda u, v, y: mixed(ENAMEL, 0x7c6a58, 0.4 * max(0, 1 - (y - y0) / 0.8))
    n = 4                                                            # (its skin in plates, so that its dirt has somewhere to lie)
    for i in range(n):
        for j in range(6): a, b = X(BW * i / n), X(BW * (i + 1) / n); c, d = y0 + BH * j / 6, y0 + BH * (j + 1) / 6; D.face('metal', [(a, BD, c), (b, BD, c), (b, BD, d), (a, BD, d)], worn, (0, 1, 0)); D.face('metal', [(a, 0.1, c), (b, 0.1, c), (b, 0.1, d), (a, 0.1, d)], inner, (0, -1, 0))
    for a in (0.0, BW): D.face('metal', [(X(a), 0.0, y0), (X(a), BD, y0), (X(a), BD, y1), (X(a), 0.0, y1)], 0x7e857f, (X(1) if a else X(-1), 0, 0))
    for e, o in ((y0, -1), (y1, 1)): D.face('metal', [(X(0), 0, e), (X(BW), 0, e), (X(BW), BD, e), (X(0), BD, e)], 0x7e857f, (0, 0, o))
    for a in (0.0, BW / 2 - 0.06, BW - 0.12): D.box('metal', X(a), X(a + 0.12), 0.0, 0.1, y0, y1, ENAMEL, 's')
    for j in range(5): e = y0 + (BH - 0.14) * j / 4; D.box('metal', X(0.12), X(BW - 0.12), 0.0, 0.1, e, e + 0.14, dim(ENAMEL, 0.95), 's')
    for j in (0.45, 1.5, 2.6, 3.6): q.box('metal', X(BW - 0.42), X(BW + 0.09), -0.05, 0.02, y0 + j, y0 + j + 0.09, 0xc9ccd0, ''); q.box('metal', X(BW - 0.5), X(BW - 0.32), -0.07, 0.03, y0 + j - 0.05, y0 + j + 0.14, 0x55555e, '')         # (its bolts)
    c = (X(BW * 0.66), y0 + 1.42); q.tube('metal', [(c[0] + 0.27 * math.cos(math.pi * i / 6), -0.2, c[1] + 0.27 * math.sin(math.pi * i / 6)) for i in range(13)], 0.022, 0xc0483c, 5); [q.bar('metal', (c[0], -0.2, c[1]), (c[0] + 0.27 * math.cos(t), -0.2, c[1] + 0.27 * math.sin(t)), 0.022, 0.022, 0xc0483c, skip='az') for t in (0.5, 2.6, 4.7)]; q.bar('metal', (c[0], -0.22, c[1]), (c[0], 0.1, c[1]), 0.06, 0.06, 0x8d9299)
    for y in (y0 + 0.35, y0 + BH / 2, y1 - 0.75): D.lathe('metal', X(-0.02), BD / 2 - 0.02, [(0.13, y), (0.13, y + 0.4)], 0x6b6f76, 10); D.box('metal', X(-0.1), X(0.5), BD, BD + 0.05, y + 0.08, y + 0.32, 0x7a7e84, 'n')
    # (the hazard stripes along its foot on the outside, chipped away where barrows and bumpers met them)
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    chips = unary_union([Polygon([(R.uniform(0, BW) + 0.13 * R.uniform(0.3, 1.0) * math.cos(t) * k, 0.12 + 1.0 * R.random() ** 1.6 + 0.12 * math.sin(t) * k) for t in (0, 1.1, 2.3, 3.4, 4.6, 5.5)]).buffer(0).buffer(0.02) for k in (0.5, 1, 1.6) for _ in range(3)]); band = box(0.06, 0.1, BW - 0.06, 0.92); hold(0.5)
    for i in range(-2, 9):
        g = Polygon([(i * 0.34, 0.1), (i * 0.34 + 0.34, 0.1), (i * 0.34 + 0.34 + 0.6, 0.92), (i * 0.34 + 0.6, 0.92)]).intersection(band)
        if g.is_empty: continue
        from shapely import constrained_delaunay_triangles as cut
        for t in cut(g.difference(chips)).geoms: q.face('paint', [(X(a), BD + 0.012, y0 + b) for a, b in list(t.exterior.coords)[:3]], 0xe0b23c if i % 2 else 0x33323a, (0, 1, 0))
    hold(1.0); L.solid(D, *sorted((X(0), X(BW))), 0, BD, y1); return D, X, y0

D, X, y0 = leaf(-1, 66); q = D.small()
def brush(F2, pts, w, col, v, n=(0, 1, 0)):
    """A stroke of a broad brush through pts (u, y), its ends ragged."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        l = math.hypot(c - a, d - b); e, g = -(d - b) / l * w / 2, (c - a) / l * w / 2; o, r = (c - a) / l * w * 0.42, (d - b) / l * w * 0.42; F2.face('paint', [(a + e - o * 0.6, v, b + g - r * 0.6), (a - e - o, v, b - g - r), (c - e + o * 0.7, v, d - g + r * 0.7), (c + e + o, v, d + g + r)], col, n)
hold(0.5); m = X(BW / 2) - 0.5; brush(q, [(m + 0.62, y0 + 3.1), (m, y0 + 1.98), (m + 1.0, y0 + 1.98)], 0.17, 0xf0ece0, BD + 0.014); brush(q, [(m + 0.7, y0 + 2.5), (m + 0.68, y0 + 1.5)], 0.17, 0xf0ece0, BD + 0.018)       # (the number by hand, and what ran)
for a, b, h in ((0.05, 1.9, 0.3), (0.5, 1.9, 0.5), (0.66, 1.42, 0.62), (0.73, 1.42, 0.3), (0.95, 1.9, 0.2)): q.box('paint', m + a - 0.012, m + a + 0.012, BD, BD + 0.013, y0 + b - h, y0 + b, 0xe6e0d2, 'n')
hold(1.0); leaf(1, 152)
L.S.wall(L.xz(T, 3.45, G), L.xz(T, O, G), top=FL + 5, both=True); L.S.wall(L.xz(T, -O, G), L.xz(T, -3.45, G), top=FL + 5, both=True)
# (the boom that shuts the way in: what a car meets there)
for u in (-O + 0.16, O - 0.16): T.box('metal', u - 0.07, u + 0.07, -0.02, 0.12, FL, FL + 1.12, 0x55565e, 'b')
hold(0.5)
for i in range(10): a, b = -O + 0.1 + (2 * O - 0.2) * i / 10, -O + 0.1 + (2 * O - 0.2) * (i + 1) / 10; T.box('paint', a, b, 0.0, 0.09, FL + 0.93, FL + 1.04, 0xd4453c if i % 2 else WHITE, 'b' if i % 2 else '')
hold(1.0); L.S.wall(L.xz(T, O, 0.05), L.xz(T, -O, 0.05), top=FL + 4, both=True)

# ---- what the club added: the name in tube on the lintel, cables, a fuse box, the board by the door, an old heater
L.neon(T, 0.0, G - 0.1, FL + 5.52, 'LUOLA', 1.25, PINK, font='slant', r=0.034, halo=0.1); L.word(T, 0.0, G - 0.07, FL + 5.52, 'LUOLA', 1.25, 0xb03c78, 'lamp', 'slant', True, keep=0.3); [T.box('metal', u - 0.03, u + 0.03, G - 0.2, G - 0.13, FL + 5.3, FL + 6.5, DARK) for u in (-2.0, -0.7, 0.7, 2.0)]; T.bar('metal', (-2.3, G - 0.16, FL + 5.8), (2.3, G - 0.16, FL + 5.8), 0.05, 0.05, DARK)
F.tube('paint', [(1.62, G - 0.12, FL + 5.7), (2.3, G + 0.05, FL + 5.36), (3.2, G + 0.17, FL + 5.3), (3.3, G + 0.04, FL + 4.6), (3.26, G + 0.03, FL + 2.0)], 0.022, 0x2f2f38, 5); F.box('metal', 3.06, 3.42, G, G + 0.16, FL + 1.35, FL + 1.95, 0x9aa39f, 'n'); hold(0.15); F.box('lamp', 3.2, 3.26, G + 0.16, G + 0.18, FL + 1.82, FL + 1.88, 0xff5a4f, 'n', True); hold(1.0); L.word(F, 3.24, G + 0.165, FL + 1.52, '230 V', 0.075, 0x4a3a30, keep=0.6)
s = MID + 8.3; N3 = out(s); q = [face_at(s + i, j, 0.06) for i in (-0.5, 0.0, 0.5) for j in (2.7, 3.7)]; e = max((a + L.o[0]) * N3[0] + (b + L.o[1]) * N3[1] for a, b, _ in q); x, z = q[2][0] + L.o[0], q[2][1] + L.o[1]; e -= x * N3[0] + z * N3[1]; B = L.T(x + N3[0] * e, z + N3[1] * e, math.degrees(math.atan2(-N3[0], N3[1]))); y = q[2][2]; b = B.small()        # (the board, wedged to the rock's furthest corner)
hold(0.5); B.box('wood', -0.72, 0.72, 0.0, 0.04, y - 0.3, y + 0.85, 0xe9dfc4, ''); [B.box('wood', u - 0.05, u + 0.05, -0.4, 0.0, y + v, y + v + 0.08, 0x8a7358, 's') for u in (-0.5, 0.5) for v in (-0.1, 0.55)]; hold(1.0)
for i, (w, h) in enumerate((('EI', 0.2), ('HITSAUSTA', 0.17), ('MOOTTORI SEIS', 0.115))): L.word(b, 0.0, 0.046, y + 0.53 - i * 0.32 + 0.03 * i, w, h, 0xb0382f if i < 2 else 0x3a3a44, font='slim', keep=0.5)
# light out of the mouth over the ramp and the yard, widest and faintest at its far end; between the two leaves
c = [((WARM >> s) & 255) / 255 for s in (16, 8, 0)]; warm = [q ** 2.2 for q in c]
def beam(v): return (-1.5 - 0.10 * (v - G), 2.3 + 0.34 * (v - G))
BV = [G + 0.05, 1.7, 2.6, 4.0, 5.6, 7.6, 10.0, 12.6]; K = [0.2, 0.2, 0.18, 0.14, 0.1, 0.06, 0.025, 0.0]
for i in range(len(BV) - 1):
    for j in range(6):
        def P3(v, t): a, b = beam(v); u = a + (b - a) * t; x, z = L.xz(T, u, v); y = M.ground(x, z) + 0.03 if v > G + 1.5 else FL + (A0[0] + (A0[1] - A0[0]) * (u + 3.45) / 6.9 - FL) * (v - G) / 1.5 + 0.015; return (*L.S.uv((x, z)), y)
        e = lambda k, t: tuple(x * k * 0.62 * min(1, 4.2 * t * (1 - t) * 1.6) for x in warm); t0, t1 = j / 6, (j + 1) / 6; L.raw('glow', [P3(BV[i], t0), P3(BV[i], t1), P3(BV[i + 1], t1), P3(BV[i + 1], t0)], [e(K[i], t0), e(K[i], t1), e(K[i + 1], t1), e(K[i + 1], t0)])
L.pool(*L.xz(T, 0, 3.6), 5.4, PINK, 0.07)

# ---- on the top: the shaft that breathes for the shelter, its louvres lit from below, a car drawn in tube on its roof; an old mushroom beside it
VX, VZ = 7303.4, 309.9; T2 = L.T(VX, VZ, 196); f2 = T2.small(); g = min(L.gy(T2, a, b) for a in (-1.4, 1.4) for b in (-0.9, 0.9)); y = 53.3; t = y + 4.1; conc = lambda u, v, q: mixed(mixed(0xb3ada5, 0x837d7d, 0.4 * noise(int(u * 2), int(q * 1.5), 4)), 0x8c6550, 0.5 * max(0, 1 - abs(q - y - 1.7) / 0.7) * (noise(int(u * 5), 3, 1) > 0.55))
for a, b in zip([g - 0.3, y, y + 0.7, y + 1.4, y + 2.1], [y, y + 0.7, y + 1.4, y + 2.1, y + 2.3]): T2.box('concrete', -1.35, 1.35, -0.85, 0.85, a, b, conc, 'bt')
hold(0.25); T2.box('lamp', -1.1, 1.1, -0.6, 0.6, y + 2.3, t - 0.25, 0xb8702e, 'bt', True); hold(0.8)
for a in (-1.35, 1.17):
    for b in (-0.85, 0.67): T2.box('concrete', a, a + 0.18, b, b + 0.18, y + 2.3, t - 0.25, conc, 'bt')
for i in range(7): q = y + 2.34 + i * 0.21; [T2.face('metal', [(-1.17, s * 0.62, q + 0.17), (1.17, s * 0.62, q + 0.17), (1.17, s * 0.83, q), (-1.17, s * 0.83, q)], 0x8e9a98, (0, s, 0.6)) for s in (1, -1)]; [T2.face('metal', [(s * 1.12, -0.67, q + 0.17), (s * 1.12, 0.67, q + 0.17), (s * 1.33, 0.67, q), (s * 1.33, -0.67, q)], 0x8e9a98, (s, 0, 0.6)) for s in (1, -1)]
T2.box('concrete', -1.6, 1.6, -1.1, 1.1, t - 0.25, t, 0xa39d95, ''); hold(1.0); CW, CH = 4.3, 1.5; CY = t + 0.3; C = lambda a, b: ((a - 0.5) * CW, 0.62, CY + b * CH); hold(0.15)
wheel = lambda c, r, n=12: [C(c + r * math.cos(2 * math.pi * i / n) * CH / CW, 0.16 + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
for path, c, r in (([C(*p) for p in ((0.1, 0.2), (0.02, 0.24), (0.0, 0.4), (0.05, 0.56), (0.16, 0.66), (0.27, 0.72), (0.34, 0.92), (0.44, 1.02), (0.56, 1.02), (0.67, 0.93), (0.8, 0.74), (0.92, 0.55), (0.98, 0.38), (0.98, 0.24), (0.9, 0.2))], CYAN, 0.05), ([C(0.3, 0.2), C(0.7, 0.2)], CYAN, 0.05),
                   ([C(*p) for p in ((0.33, 0.7), (0.38, 0.9), (0.49, 0.94), (0.49, 0.69), (0.33, 0.7))], WHITE, 0.028), ([C(*p) for p in ((0.53, 0.69), (0.53, 0.94), (0.63, 0.87), (0.73, 0.7), (0.53, 0.69))], WHITE, 0.028), (wheel(0.2, 0.19), AMBER, 0.045), (wheel(0.8, 0.19), AMBER, 0.045)): T2.tube('lamp', path, r, mixed(c, 0xffffff, 0.25), 5)
hold(1.0)
for u in (-1.3, 0.0, 1.3): f2.bar('metal', (u, 0.55, t), (u, 0.55, t + 1.5), 0.05, 0.05, DARK, skip='a'); f2.bar('metal', (u, 0.55, t + 1.2), (u, -0.7, t), 0.04, 0.04, DARK, skip='az')
f2.bar('metal', (-2.1, 0.55, t + 0.62), (2.1, 0.55, t + 0.62), 0.05, 0.05, DARK)
L.halo(T2, 0, 0.5, t + 1.0, 3.4, 1.9, CYAN, 0.05)
f2.bar('metal', (1.0, -0.8, t), (1.0, -0.8, t + 2.2), 0.05, 0.05, 0x6b6c75, skip='a'); hold(0.15); f2.lathe('lamp', 1.0, -0.8, [(0.05, t + 2.2), (0.09, t + 2.28), (0.05, t + 2.4)], 0xff5a4f, 7); hold(1.0)
for i in range(8): f2.bar('metal', (-1.36, 0.1, y + 0.3 * i + 0.1), (-1.36, 0.45, y + 0.3 * i + 0.1), 0.03, 0.03, 0x6b5a50, skip='az')
u, v = L.S.uv((7290.6, 309.4)); y = 53.2; L.k.lathe('metal', u, v, [(0.34, y - 1.6), (0.34, y + 0.95), (0.62, y + 1.0), (0.66, y + 1.12), (0.4, y + 1.36), (0.0, y + 1.46)], 0x8a9a92, 12)

# ---- those who came early: a bench against the rock with its thermos and mugs, chairs round a drum of fire, bulbs from the rock to two poles
B0 = (7305.4, 303.9); T3 = L.T(*B0, 197); f3 = T3.small(); g = L.gy(T3) + 0.02
for v in (-0.12, 0.1): T3.box('wood', -0.95, 0.95, v - 0.09, v + 0.09, g + 0.42, g + 0.47, dim(WOOD, 0.95 + v), '')
T3.box('wood', -0.95, 0.95, -0.3, -0.26, g + 0.62, g + 0.84, 0xa88a68, '')
for u in (-0.75, 0.75): T3.box('concrete', u - 0.1, u + 0.1, -0.2, 0.18, g - 0.3, g + 0.42, 0xa8a39c, 'b'); f3.bar('metal', (u, -0.22, g + 0.2), (u, -0.3, g + 0.86), 0.05, 0.05, 0x55565e, skip='az')
f3.lathe('metal', -0.5, 0.0, [(0.05, g + 0.47), (0.05, g + 0.7), (0.035, g + 0.72)], 0x3f6f58, 8); f3.lathe('metal', -0.5, 0.0, [(0.045, g + 0.72), (0.04, g + 0.79)], 0xd6d8dc, 8)
for u, v, c in ((-0.28, 0.05, 0xf0ece0), (-0.1, -0.08, 0xc0574f)): f3.lathe('paint', u, v, [(0.036, g + 0.47), (0.04, g + 0.55), (0.034, g + 0.55), (0.03, g + 0.5)], c, 8, cap=False)
L.S.solid(*B0, 17, 1.0, 0.35, g + 0.5); L.boombox(*L.xz(T3, 0.5, -0.02), 197, y=g + 0.47, col=0xa3a0bb)
L.barrel(7307.2, 300.9, 0x7d6a60); L.chair(7305.6, 300.2, 300, 0x5f9ea8); L.chair(7306.4, 302.3, 205, 0xc97a8a); L.chair(7308.9, 301.9, 125, 0xb7a25c); L.cooler(7309.6, 300.6, 40, 0xb0574e); L.reel(7309.4, 303.6, 0.5, 0.66)
def hook(s, t): u, v, y = face_at(s, t, 0.08); x, z = u + L.o[0], v + L.o[1]; return (x, z, y - M.ground(x, z))
L.lights([hook(MID + 5.0, 5.4), (7307.4, 297.6), (7312.2, 302.2), hook(MID + 10.6, 4.6)], h=3.9, sag=0.5, posts=(1, 2))
L.moped(7310.9, 304.6, 120, 0x3f8f9a); L.tyres(7302.3, 303.0, 4); L.tyres(7302.9, 302.4, 2); L.jack(7297.0, 283.7, 200); L.engine(7291.6, 301.2, 40, 0x8d9299); L.pallets(7290.2, 301.9, 28, 3); L.rubbish(7304.0, 303.4, 0x6f7f8c)

# ---- what the wheels left: tracks out of the mouth and round to the lane, oil under where one always stands
for e in (-0.68, 0.68):
    q = []
    for i in range(23): a = i / 22; q.append(L.xz(T, e + 0.1 + 3.6 * a ** 2.4, G + 1.6 + 8.0 * a)); 
    L.skid(q, 0.19, 0.62)
    L.skid([L.xz(T, e - 0.3 - 2.2 * (i / 14) ** 2, G + 1.6 + 6.4 * i / 14) for i in range(15)], 0.17, 0.7)
def spill(x, z, r, dark=0.55):
    n = 9; p = [(x + r * (0.75 + 0.4 * noise(i, x)) * math.cos(2 * math.pi * i / n), z + r * (0.75 + 0.4 * noise(i, z)) * math.sin(2 * math.pi * i / n)) for i in range(n)]; g3 = lambda a: (*L.S.uv(a), M.ground(*a) + 0.028)
    for i in range(n): L.raw('skid', [g3((x, z)), g3(p[i]), g3(p[(i + 1) % n])], [(dark, dark, dark * 1.08)] * 3, [(0.5, 0), (0.3, 1), (0.6, 1)])
for x, z, r in ((7299.6, 288.9, 0.3), (7300.1, 289.6, 0.16), (7313.0, 288.4, 0.3), (7285.0, 302.2, 0.2)): spill(x, z, r)

# ---- the cars: one with its nose to the door inside, five along the house's wall looking across the yard, two by the way in, one under the cliff
wall = lambda a, b: (7288 + 0.4745 * a + 0.88 * b, 296 - 0.88 * a + 0.4745 * b)
x, z = L.xz(T, 1.5, -3.0); L.car(x, z, DEG + 1.5, 'kupla #86b596', lift=FL - M.ground(x, z))
for i, c in enumerate(('saab96 #b52d0c', 'amazon #9fb6c4', '', 'w123 #d8c59c', 'datsun100a #d8a13a', 'lada #6f93ad')):
    if c: x, z = wall(6.6 + 2.95 * i, 6.9 + 0.35 * (i % 2)); L.car(x, z, 298.4 + (3.5, -4, 0, 2, -5, 3)[i], c)
L.car(7313.7, 287.0, 31, 'volvo240 #14233f'); L.car(7317.4, 281.2, 35, 'hiace #9a6a3c'); L.car(7284.4, 303.9, 97, 'escort2 #eeeeea')

# ---- the rock's own walls for a car, and a floor over its top for whoever comes over the hill
W3 = [L.xz(T, 3.45, G)] + [tuple(a + b * 0.25 for a, b in zip(along(s, FOOT), out(s))) for s in np.arange(arc[4] - 0.7, 0.5, -2.2)]; L.S.wall(*W3, top=53.4, both=True)
W4 = [L.xz(T, -3.45, G)] + [tuple(a + b * 0.25 for a, b in zip(along(s, FOOT), out(s))) for s in np.arange(arc[5] + 0.7, S - 0.5, 2.2)]; L.S.wall(*W4, top=53.4, both=True)
QS = [float(q) for q in np.linspace(3.2, S - 3.2, 10)]; ROW = [[(float(p[0]), float(p[1]), float(p[2])) for p in (Q(s, TT + 0.05, 0), Q(s, TT + CT * 0.45, 0), Q(s, TT + CT * 0.95, 0))] for s in QS]
for a, b in zip(ROW, ROW[1:]):
    for i in (0, 1):
        for q in ((a[i], b[i], b[i + 1]), (a[i], b[i + 1], a[i + 1])): L.S.slab([(x, z) for x, z, _ in q], q)
L.done()
