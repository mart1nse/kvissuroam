"""Linnanmäki, the amusement park on its rock over the city: the wooden coaster of 1951, Taiga, Ukko, Salama, Tulireki and Pikajuna on their real courses
(OpenStreetMap's, in linnanmaki.json, ODbL), their heights by what the park and the makers give for each (24, 52, 46, 16 and 14 m), the big wheel, the towers
Kingi (75 m), Raketti (60) and Panoraama (53), the round-the-park train, two carousels and the gate's ring.
    <Blender python> tools/hel/blender/linnanmaki.py"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from boats import letters  # noqa: E402

O = (-250.0, 7840.0); S = Site('linnanmaki', O, 40.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small()
WAY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linnanmaki.json')))
G = lambda u, v: M.ground(O[0] + u, O[1] + v)
WHITE, IRON = 0xeeebe4, 0x5c6068


def course(name, keys, ds=2.2, clear=1.6, stretch=1.0):
    """The points along a course every ds metres: (u, v, y); its heights by [metres along, y], level at each of those, never nearer than `clear` over the ground."""
    p = [(x - O[0], z - O[1]) for x, z in WAY[name]]; L = [0.0]
    for a, b in zip(p, p[1:]): L.append(L[-1] + math.dist(a, b))
    n = round(L[-1] / ds); keys = [(s * L[-1] / keys[-1][0], y) for s, y in keys]; out = []; j = 0; q = 0
    for i in range(n):
        s = L[-1] * i / n
        while j < len(p) - 2 and L[j + 1] < s: j += 1
        while q < len(keys) - 2 and keys[q + 1][0] < s: q += 1
        a, b, c, d = p[(j - 1) % (len(p) - 1)], p[j], p[j + 1], p[(j + 2) % (len(p) - 1)]; t = (s - L[j]) / ((L[j + 1] - L[j]) or 1); l = L[j + 1] - L[j]
        cr = lambda a, b, c, d: b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
        near = l < 14 and max(math.dist(a, b), math.dist(c, d)) < 2.5 * l
        u, v = (cr(a[0], b[0], c[0], d[0]), cr(a[1], b[1], c[1], d[1])) if near else (b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t)
        (s0, y0), (s1, y1) = keys[q], keys[q + 1]; e = min(1.0, max(0.0, (s - s0) / (s1 - s0))); out.append((u, v, max(y0 + (y1 - y0) * (0.5 - 0.5 * math.cos(math.pi * e)), G(u, v) + clear)))
    return out


def frames(P, lean=1.0, roll=lambda i: 0.0, closed=True, up=None):
    """At each point: the way to its right and the way up of a train on it, leaned into the bend by its speed (which falls with the height)."""
    n = len(P); top = max(p[2] for p in P) + 1.5; R = []; bank = []
    at = lambda i: P[i % n] if closed else P[min(n - 1, max(0, i))]
    for i in range(n):
        a, b, c = at(i - 2), at(i), at(i + 2); w0, w1 = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(c[1] - b[1], c[0] - b[0]); d = (w1 - w0 + math.pi) % (2 * math.pi) - math.pi
        l = (math.dist(a[:2], b[:2]) + math.dist(b[:2], c[:2])) / 2 or 1; bank.append(max(-1.25, min(1.25, math.atan(2 * (top - b[2]) * d / l) * lean)))
    for i in range(n):
        b = sum(bank[(i + j) % n] if closed else bank[min(n - 1, max(0, i + j))] for j in range(-3, 4)) / 7 + roll(i); a, c = at(i - 1), at(i + 1); t = [c[j] - a[j] for j in range(3)]; l = math.sqrt(sum(q * q for q in t)) or 1; t = [q / l for q in t]
        r = up(i) if up else (-t[1], t[0], 0.0); m = math.sqrt(sum(q * q for q in r)) or 1; r = [q / m for q in r]; w = [r[1] * t[2] - r[2] * t[1], r[2] * t[0] - r[0] * t[2], r[0] * t[1] - r[1] * t[0]]
        w = [-q for q in w] if (w[2] < 0 and not up) else w; R.append(([r[j] * math.cos(b) - w[j] * math.sin(b) for j in range(3)], [w[j] * math.cos(b) + r[j] * math.sin(b) for j in range(3)]))
    return R


def pipe(t, P, R, side, high, r, col, n=3, closed=True, part='paint'):
    q = [tuple(P[i][j] + R[i][0][j] * side + R[i][1][j] * high for j in range(3)) for i in range(len(P))]; t.tube(part, q + [q[0]] if closed else q, r, col, n)


def track(P, R, rail, spine, gauge=0.55, deep=0.75, rs=0.24, closed=True, every=1):
    pipe(T if every == 1 else F, P, R, 0, -deep, rs, spine, 4, closed)
    for s in (-gauge, gauge): pipe(T, P, R, s, 0, 0.085, rail, 3, closed)
    for i in range(0, len(P), every):
        a, b, c = (tuple(P[i][j] + R[i][0][j] * s + R[i][1][j] * h for j in range(3)) for s, h in ((-gauge, 0), (gauge, 0), (0, -deep))); d = tuple(P[(i + 1) % len(P)][j] - P[i][j] for j in range(3)); l = math.sqrt(sum(q * q for q in d)) or 1
        for p, q in ((a, c), (b, c), (a, b)):
            w = [x / l * 0.07 for x in d]
            for o in (1, -1): F.face('paint', [tuple(p[j] - w[j] for j in range(3)), tuple(q[j] - w[j] for j in range(3)), tuple(q[j] + w[j] for j in range(3)), tuple(p[j] + w[j] for j in range(3))], spine, tuple(R[i][1][j] * o + 0.01 for j in range(3)))


POSTS = []


def stands(P, R, col, every=5, deep=0.95, r=0.2, wide=0.13, skip=lambda i: False):
    n = len(P)
    for i in range(0, n, every):
        u, v, y = P[i]; w = R[i][1]
        if skip(i) or w[2] < 0.25: continue
        u, v, y = u - w[0] * deep, v - w[1] * deep, y - w[2] * deep; g = G(u, v); h = y - g
        if h < 1.2: continue
        a, b = P[i - 1], P[(i + 1) % n]; l = math.dist(a[:2], b[:2]) or 1; s = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)
        if h > 11:
            for q in (-1, 1): e = q * h * wide; T.tube('paint', [(u + s[0] * e, v + s[1] * e, G(u + s[0] * e, v + s[1] * e) - 0.5), (u, v, y)], r, col, 3); POSTS.append((u + s[0] * e, v + s[1] * e))
            e = h * wide * 0.5; T.bar('paint', (u - s[0] * e, v - s[1] * e, g + h / 2), (u + s[0] * e, v + s[1] * e, g + h / 2), 0.16, 0.16, col, 'az')
        else: T.tube('paint', [(u, v, g - 0.5), (u, v, y)], r, col, 3); POSTS.append((u, v))


# ---- Taiga (2019): out of its station into a roll, low bends, a second launch up to the top hat, a roll at height, the big loop, S bends and a last roll
SKY = 0x5b9fd2
P = course('taiga', [(0, 36.5), (24, 50), (58, 30), (90, 28.5), (120, 23.5), (151, 27), (162, 33.5), (184, 30), (215, 32.5), (240, 31), (262, 37), (320, 35), (373, 74), (424, 43), (443, 47), (482, 31), (508, 29.5), (536, 41), (566, 33), (604, 36), (640, 45), (690, 33),
                     (735, 30), (779, 52), (806, 30), (838, 47), (862, 39), (890, 41), (922, 39.5), (964, 38.5), (994, 36.5)], 2.4); n = len(P)
span = lambda s0, s1, L=994: (lambda i: (lambda e: 2 * math.pi * (0.5 - 0.5 * math.cos(math.pi * e)))(min(1.0, max(0.0, (i / n * L - s0) / (s1 - s0)))))
r1, r2, r3 = span(8, 46), span(424, 470), span(842, 884); R = frames(P, 1.0, lambda i: r1(i) + r2(i) + r3(i)); track(P, R, SKY, dim(SKY, 0.86)); stands(P, R, 0x4a4d55, 4)
def train(P, R, i, n_, col, seat, w=0.85, h=0.75, l=1.9, step=1, lead=None):
    for c in range(n_):
        a, b = P[(i - c * step) % len(P)], P[(i - c * step + 1) % len(P)]; r, u = R[(i - c * step) % len(P)]; d = [b[j] - a[j] for j in range(3)]; m = math.sqrt(sum(q * q for q in d)); d = [q / m for q in d]
        A = lambda s, y, e: tuple(a[j] + d[j] * s + u[j] * y + r[j] * e for j in range(3)); N = lambda x, y, z: tuple(d[j] * x + u[j] * y + r[j] * z for j in range(3)); s0, s1 = (-l / 2 + 0.05) * (m * step / l if False else 1), l / 2 - 0.05
        for e in (-1, 1): T.face('paint', [A(s0, 0.1, w * e), A(s1, 0.1, w * e), A(s1, h, w * e * 0.92), A(s0, h, w * e * 0.92)], col, N(0, 0, e))
        for s, e in ((s0, -1), (s1, 1)): T.face('paint', [A(s, 0.1, -w), A(s, 0.1, w), A(s, h, w * 0.92), A(s, h, -w * 0.92)], dim(col, 0.9), N(e, 0, 0))
        T.face('paint', [A(s0, h, -w * 0.92), A(s1, h, -w * 0.92), A(s1, h, w * 0.92), A(s0, h, w * 0.92)], seat, N(0, 1, 0))
        for x in (-0.45, 0.35): T.face('paint', [A(x, h, -w * 0.8), A(x, h, w * 0.8), A(x - 0.18, h + 0.75, w * 0.8), A(x - 0.18, h + 0.75, -w * 0.8)], seat, N(1, 0.2, 0)); T.face('paint', [A(x, h, -w * 0.8), A(x, h, w * 0.8), A(x - 0.18, h + 0.75, w * 0.8), A(x - 0.18, h + 0.75, -w * 0.8)], seat, N(-1, -0.2, 0))
train(P, R, round(352 / 994 * n), 5, 0xc85046, 0x3a3c42)
# (its station's hall and the launch's fence)
# ---- Ukko (2011): straight up, over on its back and down through the loop, all on one yellow track with violet legs
at = (58.0, -96.0); D = T.turn(at, 12.0); V = [(-15, 3.0), (-5, 2.2), (8, 2.2), (16, 4.2), (20.5, 9.5), (21.6, 18), (21.6, 27), (21.0, 36), (18, 43.0), (11.5, 46.2), (4.5, 44.0), (1.0, 38), (-2.0, 31.5), (-8, 27.5), (-15.5, 26.5), (-22.0, 22.0), (-24.5, 14.5), (-22, 7.0), (-15, 3.0)]; Q = []
for i in range(len(V) - 1):
    a, b, c, d = V[i - 1] if i else V[-2], V[i], V[i + 1], V[i + 2] if i + 2 < len(V) else V[1]
    for e in range(4): t = e / 4; Q.append(tuple(b[j] + 0.5 * t * (c[j] - a[j] + t * (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j] + t * (3 * (b[j] - c[j]) + d[j] - a[j]))) for j in (0, 1)))
g0 = min(G(*D.P(u, 0)[:2]) for u in (-22, 0, 20)); P = [(*D.P(u, 0.5 * math.sin(u * 0.2)), g0 + y) for u, y in Q]; s_ = D.D((0, 1, 0)); r4 = lambda i: math.pi * min(1.0, max(0.0, (i - 41) / 10.0)); R = frames(P, 0.0, lambda i: 0.0, True, lambda i: s_)
track(P, R, 0xf0c63c, 0xe9bb30, 0.6, 0.85, 0.26)
for u0, u1, y in ((21.6, 27.5, 30), (21.6, 27.5, 16), (12, 19, 42), (-24.6, -30, 15), (-15, -13, 26)):
    for q in (-1, 1): a = D.P(u1, 5.2 * q); T.tube('paint', [(*a, G(*a) - 0.5), (*D.P(u0 + (1.1 if u0 > 0 else -1.0), 0), g0 + y)], 0.24, 0x7c6aa8, 5); POSTS.append(a)
# ---- the red one of 2007 that hangs along a wall of track, Salama (2008), Tulireki, Pikajuna
D = T.turn((13.0, 1.0), 62.0); g0 = G(13, 1); V = [(-11, 2.4), (6, 2.4), (10.5, 5), (11.5, 11), (11.5, 18), (10, 23.6), (5, 25), (-4, 23), (-9, 20.4), (-10.4, 18), (-8, 16.4), (2, 16.6), (6.6, 14.6), (7, 12.4), (3, 10.8), (-6, 11), (-10, 8.6), (-10.6, 5.4), (-11, 2.4)]; Q = []
for i in range(len(V) - 1):
    a, b, c, d = V[i - 1] if i else V[-2], V[i], V[i + 1], V[i + 2] if i + 2 < len(V) else V[1]
    for e in range(3): t = e / 3; Q.append(tuple(b[j] + 0.5 * t * (c[j] - a[j] + t * (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j] + t * (3 * (b[j] - c[j]) + d[j] - a[j]))) for j in (0, 1)))
P = [(*D.P(u, 0), g0 + y) for u, y in Q]; s_ = D.D((0, 1, 0)); R = frames(P, 0.0, lambda i: 0.0, True, lambda i: s_); track(P, R, 0xe88a3a, 0xd97a30, 0.5, 0.6, 0.2)
for u in (-10, -2, 6, 12.5):
    for q in (1,): a = D.P(u, 2.0 * q); T.tube('paint', [(*a, G(*a) - 0.5), (*D.P(u, 1.0), g0 + (19 if u < 0 else 24) + (0 if u != 12.5 else -2))], 0.22, 0x5f6270, 5); POSTS.append(a)
P = course('salama', [(0, 38), (30, 41), (55, 37.5), (85, 40.5), (110, 37), (132, 39.5), (153, 37), (175, 40), (200, 36.8), (217, 36.8), (262, 50.5), (285, 49.5), (305, 42.5), (330, 46.5), (352, 40), (370, 43), (385, 38)], 2.0); R = frames(P, 0.9); track(P, R, 0x8f8ec8, 0x7b79b4, 0.5, 0.6, 0.2, True, 2); stands(P, R, 0x7f8aa0, 5, 0.7, 0.15)
P = course('tulireki', [(0, 40), (22, 35.5), (40, 38.5), (73, 34), (100, 36), (131, 32.5), (170, 34.5), (205, 31.5), (240, 33.5), (285, 31.5), (318, 44.5), (332, 40)], 2.2); R = frames(P, 0.7); track(P, R, 0x9fd0ea, 0x86bcdc, 0.45, 0.5, 0.17, True, 2); stands(P, R, 0xd7dade, 5, 0.6, 0.13)
P = course('pikajuna', [(0, 39), (40, 37.5), (68, 41), (92, 42.5), (114, 41), (150, 37.8), (200, 37.5), (250, 37), (270, 40), (294, 39)], 2.4, 1.0); R = frames(P, 0.8); track(P, R, 0xd9dde2, 0xb9c3d2, 0.45, 0.45, 0.16, True, 2); stands(P, R, 0xb9c3d2, 5, 0.6, 0.12); train(P, R, 34, 6, 0xd4533f, 0x4d4a50, 0.7, 0.6, 1.9)

# ---- the train over the park's heads on its girder, 6 m up
P = course('mono', [(0, 49.6), (90, 49.4), (170, 48.5), (260, 47.5), (340, 46.5), (420, 48.8), (490, 49.6)], 3.0, 5.2); R = frames(P, 0.0); pipe(T, P, R, 0, -0.35, 0.36, 0xdfe3e6, 4); n = len(P)
for i in range(0, n, 5): u, v, y = P[i]; g = G(u, v); T.box('paint', u - 0.16, u + 0.16, v - 0.16, v + 0.16, g - 0.5, y - 0.6, 0xc9ced2, 'bt'); POSTS.append((u, v))
train(P, R, 92, 5, 0x4f9fa0, 0xf0ede6, 0.8, 1.0, 2.8)

# ---- the wooden coaster of 1951: a scenic railway on 200 trestles, a brakeman on every train
DECK, WOOD, HAND = 0xa99c8d, 0x9c8e7e, 0xe4dfd5
P = course('vuori', [(0, 45.6), (30, 45.9), (62, 46.6), (139, 65.0), (160, 64.6), (182, 63.2), (198, 64.0), (216, 54.5), (232, 52), (248, 58.4), (272, 57.6), (296, 50.8), (316, 56.8), (345, 56.0), (372, 56.4), (396, 49.6), (416, 54.2), (445, 52.8), (474, 53.6), (500, 47.6), (518, 50.8), (540, 46.6), (556, 48.8),
                     (580, 44.6), (610, 45.6), (649, 44.6), (697, 45.6)], 3.1, 1.8); n = len(P); R = frames(P, 0.10)
A = lambda i, s, h=0.0: tuple(P[i % n][j] + R[i % n][0][j] * s + R[i % n][1][j] * h for j in range(3)); up_ = lambda i, q: tuple(R[i % n][1][j] * q for j in range(3)); sd = lambda i, q: tuple(R[i % n][0][j] * q for j in range(3))
for i in range(n):
    T.face('wood', [A(i, -0.95), A(i + 1, -0.95), A(i + 1, 0.95), A(i, 0.95)], dim(DECK, 0.96 + 0.05 * (i % 3) / 2), up_(i, 1)); T.face('wood', [A(i, -0.95, -0.4), A(i + 1, -0.95, -0.4), A(i + 1, 0.95, -0.4), A(i, 0.95, -0.4)], dim(WOOD, 0.7), up_(i, -1))
    for s in (-1, 1):
        T.face('wood', [A(i, s, -0.4), A(i + 1, s, -0.4), A(i + 1, s, 0.42), A(i, s, 0.42)], dim(DECK, 1.02), sd(i, s)); T.face('wood', [A(i, s * 0.9, 0), A(i + 1, s * 0.9, 0), A(i + 1, s * 0.9, 0.42), A(i, s * 0.9, 0.42)], dim(DECK, 0.94), sd(i, -s)); T.face('wood', [A(i, s, 0.42), A(i + 1, s, 0.42), A(i + 1, s * 0.9, 0.42), A(i, s * 0.9, 0.42)], HAND, up_(i, 1))
        for h in (0.95, 1.35):
            for o in (1, -1): F.face('paint', [A(i, s * 1.25, h), A(i + 1, s * 1.25, h), A(i + 1, s * 1.25, h + 0.08), A(i, s * 1.25, h + 0.08)], HAND, sd(i, s * o))
        F.bar('paint', A(i, s * 1.25, -0.3), A(i, s * 1.25, 1.4), 0.08, 0.08, HAND, 'az')
        F.tube('paint', [A(i, s * 0.45, 0.06), A(i + 1, s * 0.45, 0.06)], 0.05, 0x77706a, 3)


def plank(t, a, b, w, out, col=WOOD):
    d = [b[j] - a[j] for j in range(3)]; l = math.sqrt(sum(q * q for q in d)) or 1; o = (d[1] * out[2] - d[2] * out[1], d[2] * out[0] - d[0] * out[2], d[0] * out[1] - d[1] * out[0]); m = math.sqrt(sum(q * q for q in o)) or 1; o = [q / m * w / 2 for q in o]
    for e in (1, -1): t.face('wood', [tuple(a[j] - o[j] for j in range(3)), tuple(b[j] - o[j] for j in range(3)), tuple(b[j] + o[j] for j in range(3)), tuple(a[j] + o[j] for j in range(3))], col if e > 0 else dim(col, 0.86), tuple(q * e for q in out))


for i in range(n):                                                                             # (a trestle every 3 m: two posts, a tie every 3 m of height, its crosses)
    g = [G(*A(i, s)[:2]) - 0.3 for s in (-1.05, 1.05)]; g1 = [G(*A(i + 1, s)[:2]) - 0.3 for s in (-1.05, 1.05)]; y = P[i][2] - 0.4; y1 = P[(i + 1) % n][2] - 0.4; t = (P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1], 0.0)
    for j, s in enumerate((-1.05, 1.05)):
        a = A(i, s); T.bar('wood', (a[0], a[1], g[j]), (a[0], a[1], y + 0.02), 0.17, 0.17, WOOD, 'az')
    base = 3.0 * math.ceil((max(g + g1) + 1.2) / 3.0); h = base
    while h < min(y, y1) - 0.8:
        a, b, a1, b1 = (A(i, -1.05), A(i, 1.05), A(i + 1, -1.05), A(i + 1, 1.05)); plank(T, (*a[:2], h), (*b[:2], h), 0.2, t)
        for p, q, s in ((a, a1, -1), (b, b1, 1)):
            plank(T, (*p[:2], h), (*q[:2], h), 0.18, sd(i, s))
            if (i + int(h / 3)) % 2: plank(F, (*p[:2], h), (*q[:2], min(h + 3.0, y1)), 0.13, sd(i, s))
            else: plank(F, (*p[:2], min(h + 3.0, y)), (*q[:2], h), 0.13, sd(i, s))
        h += 3.0
R2_ = [(R[i][0], R[i][1]) for i in range(n)]; train(P, R2_, round(236 / 697 * n), 4, 0xa8483c, 0x6b4a3a, 0.72, 0.85, 2.3)

# ---- the big wheel, 34 m, on the bumper cars' roof
D = T.turn((-280.5 - O[0], 7878.0 - O[1]), -9.0); d = D.small(); c0 = G(-30, 38); r, hub = 15.2, c0 + 19.0; m = 24
ring = lambda q, r, v: (r * math.cos(q), v, hub + r * math.sin(q)); GON = [0xe0675a, 0xf0c84c, 0x5fa8d0, 0x7cb77a, 0xe79a54, 0xa884c0]
for v in (-1.1, 1.1):
    for r_, w in ((r, 0.13), (r - 1.6, 0.08)): D.tube('paint', [ring(2 * math.pi * i / m, r_, v) for i in range(m + 1)], w, WHITE, 4)
    for i in range(m): q = 2 * math.pi * i / m; D.tube('paint', [ring(q, 0.7, v * 0.8), ring(q, r, v)], 0.06, WHITE, 3); d.tube('paint', [ring(q, r - 1.6, v), ring(q + math.pi / m, r, v), ring(q + 2 * math.pi / m, r - 1.6, v)], 0.045, WHITE, 3)
for i in range(m):
    q = 2 * math.pi * i / m; u, _, y = ring(q, r + 0.1, 0); D.bar('paint', (u, -1.15, y), (u, 1.15, y), 0.12, 0.12, WHITE, 'az'); c = GON[i % 6]; D.lathe('paint', u, 0, [(0.35, y - 2.35), (0.95, y - 2.1), (1.0, y - 1.35)], c, 8, True); D.lathe('paint', u, 0, [(1.1, y - 0.35), (0.15, y + 0.12)], c, 8)
    for a in range(4): d.bar('paint', (u + 0.85 * math.cos(a * 1.571 + 0.785), 0.85 * math.sin(a * 1.571 + 0.785), y - 1.4), (u + 0.9 * math.cos(a * 1.571 + 0.785), 0.9 * math.sin(a * 1.571 + 0.785), y - 0.3), 0.06, 0.06, WHITE, 'az')
D.tube('paint', [(0, -2.6, hub), (0, 2.6, hub)], 0.7, 0x5f9cc4, 8)
for v in (-2.6, 2.6):
    for u in (-8.5, 8.5): D.bar('paint', (u, v * 1.9, c0 + 2.0), (0, v, hub), 0.5, 0.5, 0x5f9cc4, 'az')
    D.bar('paint', (-4.6, v * 1.42, c0 + 10.0), (4.6, v * 1.42, c0 + 10.0), 0.3, 0.3, 0x5f9cc4, 'az')
D.lathe('plaster', 0, 0, [(10.4, c0 - 1.0), (10.4, c0 + 3.4), (10.9, c0 + 3.4), (10.9, c0 + 4.0)], 0xe8d9c0, 24); D.lathe('paint', 0, 0, [(10.95, c0 + 3.35), (11.1, c0 + 3.7), (10.95, c0 + 4.05)], 0xd0584a, 24, False)

# ---- the towers
def tower(at, h, r, col, n=12): u, v = at[0] - O[0], at[1] - O[1]; g = G(u, v); T.lathe('paint', u, v, [(r * 3.2, g - 0.5), (r * 3.2, g + 0.6)], 0xb9b5ae, 16); T.lathe('paint', u, v, [(r, g), (r, g + h)], col, n); return u, v, g


u, v, g = tower((-150.2, 7892.8), 71, 1.05, 0xe9e6df)                                         # Kingi: a crown on it, its ring of seats half way up
for i in range(8): a = math.pi * i / 4; T.tube('paint', [(u + 1.05 * math.cos(a), v + 1.05 * math.sin(a), g + 66), (u + 3.0 * math.cos(a), v + 3.0 * math.sin(a), g + 70.5), (u + 3.4 * math.cos(a), v + 3.4 * math.sin(a), g + 75)], 0.14, 0xe2b13c, 4)
for y, r_ in ((70.5, 3.0), (72.6, 3.2)): T.tube('paint', [(u + r_ * math.cos(math.pi * i / 8), v + r_ * math.sin(math.pi * i / 8), g + y) for i in range(17)], 0.2, 0xe2b13c, 4)
for i in range(4): a = math.pi * i / 2 + 0.4; T.bar('paint', (u + 1.2 * math.cos(a), v + 1.2 * math.sin(a), g + 1), (u + 1.2 * math.cos(a), v + 1.2 * math.sin(a), g + 70), 0.22, 0.22, 0x7d5da0, 'az')
T.lathe('paint', u, v, [(1.4, g + 31.6), (3.5, g + 31.4), (3.7, g + 32.4), (3.0, g + 34.2), (1.4, g + 34.6)], 0x7d5da0, 16, False)
u, v, g = tower((-205.8, 7774.0), 0.7, 1.6, 0xd9d6cf)                                          # Raketti: a square mast of lattice
for a in range(4):
    p = lambda i: (u + 0.95 * (1, -1, -1, 1)[i % 4], v + 0.95 * (1, 1, -1, -1)[i % 4]); T.bar('paint', (*p(a), g), (*p(a), g + 60), 0.2, 0.2, WHITE, 'a')
    for j in range(20):
        y = g + 3 * j; T.bar('paint', (*p(a), y + (0 if j % 2 else 3)), (*p(a + 1), y + (3 if j % 2 else 0)), 0.1, 0.1, WHITE, 'az')
T.box('paint', u - 1.5, u + 1.5, v - 1.5, v + 1.5, g + 60, g + 60.8, 0xd0584a, ''); T.box('paint', u - 2.1, u + 2.1, v - 2.1, v + 2.1, g + 2.2, g + 3.6, 0xd0584a, '')
u, v, g = tower((-177.2, 7916.8), 52, 0.8, 0xf0ede6)                                           # Panoraama: a glazed ring that goes round as it climbs
T.lathe('paint', u, v, [(1.2, g + 30.4), (4.3, g + 30.6), (4.6, g + 31.5)], 0xd0584a, 20, False); T.lathe('glass', u, v, [(4.55, g + 31.5), (4.5, g + 33.1)], 0x6f8794, 20, False); T.lathe('paint', u, v, [(4.7, g + 33.1), (4.7, g + 33.5), (1.2, g + 34.3)], WHITE, 20, False)
T.lathe('paint', u, v, [(1.1, g + 50.6), (1.1, g + 52.4)], 0xd0584a, 12); T.tube('paint', [(u, v, g + 52), (u, v, g + 56)], 0.07, WHITE, 4)
for q in ((-150.2, 7892.8, 3.5), (-205.8, 7774.0, 3.2), (-177.2, 7916.8, 2.7)): S.post(*q, 60.0)
S.post(-280.5, 7878.0, 10.6, c0 + 4)

# ---- the old water tank, 65 m across: a plain plastered drum, its roof a garden; a dark coaster runs inside it
u, v = -220.6 - O[0], 7900.4 - O[1]; S.house(4075, -220.6, 7900.4, hide=True, r=60, reach=70)
T.lathe('plaster', u, v, [(33.0, 36.0), (33.0, 42.6), (32.75, 42.7), (32.75, 57.7), (33.1, 57.8), (33.1, 58.5), (32.6, 58.5), (32.6, 58.1)], 0xdcc3a6, 60, False); T.lathe('plaster', u, v, [(32.7, 58.1), (13.0, 58.5)], 0x7f8f5c, 48, False); T.lathe('plaster', u, v, [(13.0, 58.4), (13.0, 61.2), (12.6, 61.5)], 0x6d6c70, 30)
for i in range(30):                                                                            # (its ribs)
    a = 2 * math.pi * i / 30; e = T.turn((u + 32.75 * math.cos(a), v + 32.75 * math.sin(a)), math.degrees(a) - 90); e.box('plaster', -0.35, 0.35, -0.2, 0.35, 42.7, 57.7, 0xe6d3ba, 'bt')
S.wall(*[(O[0] + u + 33 * math.cos(2 * math.pi * i / 20), O[1] + v + 33 * math.sin(2 * math.pi * i / 20)) for i in range(21)], top=58.0, both=True)

# ---- two carousels under striped roofs
for x, z, r, h, cs, rim in ((-173.0, 7926.0, 6.2, 4.6, (0xf0ede6, 0xd0584a), 0xe2b13c), (-207.0, 7940.0, 5.0, 3.8, (0xf0ede6, 0x5f9cc4), 0xe0675a), (-263.0, 7854.0, 7.2, 5.2, (0xf0c84c, 0xe79a54), 0xa8483c)):
    u, v = x - O[0], z - O[1]; g = G(u, v); T.lathe('paint', u, v, [(r * 0.96, g - 0.6), (r * 0.96, g + 0.45)], 0x9a7f66, 16); T.lathe('paint', u, v, [(0.7, g + 0.45), (0.7, g + h)], 0xf0ede6, 10, False)
    for i in range(16):
        a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16; q = lambda t, e: (u + e * math.cos(t), v + e * math.sin(t)); T.face('paint', [(*q(a, r), g + h), (*q(b, r), g + h), (u, v, g + h + 2.6)], cs[i % 2], (math.cos(a), math.sin(a), 1)); T.face('paint', [(*q(a, r), g + h), (*q(b, r), g + h), (*q(b, r), g + h - 0.75), (*q(a, r), g + h - 0.75)], rim if i % 2 else cs[0], (math.cos(a), math.sin(a), 0))
        T.face('paint', [(*q(a, r), g + h - 0.7), (*q(b, r), g + h - 0.7), (u, v, g + h - 0.4)], 0xe3d6c0, (0, 0, -1)); w = r * (0.82 if i % 2 else 0.58); p = q(a, w); T.tube('paint', [(*p, g + 0.45), (*p, g + h - 0.5)], 0.035, 0xe2b13c, 3)
        y = g + 1.15 + 0.35 * math.sin(i * 2.4); c = (0xf0ede6, 0x7a5a44, 0x9b9da2, 0x4a4648)[i * 7 % 4]; e = (-math.sin(a), math.cos(a)); P_ = lambda s, y_: (p[0] + e[0] * s, p[1] + e[1] * s, y + y_)      # (a horse: body, neck, legs)
        T.bar('paint', P_(-0.55, 0.35), P_(0.5, 0.35), 0.34, 0.42, c); T.bar('paint', P_(0.4, 0.45), P_(0.75, 1.0), 0.22, 0.3, c); F.bar('paint', P_(0.7, 1.0), P_(1.05, 0.85), 0.16, 0.2, c)
        for s, o in ((-0.45, -0.25), (0.4, 0.3)): F.bar('paint', P_(s, 0.25), P_(s + o, -0.45), 0.24, 0.12, dim(c, 0.9))
    T.lathe('paint', u, v, [(0.12, g + h + 2.5), (0.3, g + h + 2.9), (0.05, g + h + 3.3)], 0xe2b13c, 8); S.post(x, z, r, g + h)

# ---- the gate on Tivolikuja: a roof of glass on blue steel, sails under it, the park's name round a ring
D = T.turn((-237.5 - O[0], 7711.0 - O[1]), 0.0); d = D.small(); g = max(G(13 + a, -129 + b) for a in (-12, 0, 12) for b in (-10, 0, 10)); BLUE = 0x4d7f9c
for u in (-14, -4.7, 4.7, 14):
    D.bar('paint', (u, -13, g + 8.6), (u, 13, g + 9.8), 0.3, 0.45, BLUE)
    for v in (-12, 12): D.tube('paint', [(u, v, G(12.5 + u, -129 + v) - 0.5), (u, v, g + 9)], 0.2, BLUE, 6); POSTS.append(D.P(u, v))
for i in range(9): v = -13 + 26 * i / 8; D.bar('paint', (-14, v, g + 8.95 + 1.2 * i / 8), (14, v, g + 8.95 + 1.2 * i / 8), 0.14, 0.2, BLUE)
for u in (-9.35, 0, 9.35): D.face('glass', [(u - 4.6, -13, g + 9.0), (u + 4.6, -13, g + 9.0), (u + 4.6, 13, g + 10.2), (u - 4.6, 13, g + 10.2)], 0xa9c3cd, (0, 0, 1)); D.face('sheet', [(u - 4.3, -10, g + 8.0), (u + 4.3, -4, g + 7.2), (u + 4.3, 9, g + 8.6), (u - 4.3, 4, g + 7.4)], 0xe9ddc4, (0, 0, -1)); D.face('sheet', [(u - 4.3, -10, g + 8.0), (u + 4.3, -4, g + 7.2), (u + 4.3, 9, g + 8.6), (u - 4.3, 4, g + 7.4)], 0xefe4cd, (0, 0, 1))
for i in range(24):
    a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
    for o in (1, -1): D.face('paint', [(4.4 * math.cos(a), -9 + 4.4 * math.sin(a), g + 5.0), (4.4 * math.cos(b), -9 + 4.4 * math.sin(b), g + 5.0), (4.4 * math.cos(b), -9 + 4.4 * math.sin(b), g + 6.5), (4.4 * math.cos(a), -9 + 4.4 * math.sin(a), g + 6.5)], 0xe7ecea, (o * math.cos(a), o * math.sin(a), 0))
C5 = (0xd0584a, 0x4f9fa0, 0x7cb77a, 0xe2a13c, 0xa884c0)
for i, ch in enumerate('LINNANMÄKI' * 2):
    a = math.radians(-172 + 18.0 * i); e = D.turn((4.43 * math.cos(a), -9 + 4.43 * math.sin(a)), math.degrees(a) + 90); F2 = e.front((-1, 0), (1, 0), g + 7, g + 5, 0xffffff, part='paint', proud=0.0, yg=lambda s: g); F2.sign(1.0, g + 5.3, ch, 0.9, C5[i % 5], 0.02, o=0.03, font='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', part='paint')

for a, b in POSTS: S.post(O[0] + a, O[1] + b, 0.3, 70.0)
V_ = [(-150.5, 7831.0), (-116.0, 7838.0), (-111.5, 7817.0), (-160.0, 7737.0), (-181.0, 7737.5), (-184.5, 7752.0), (-150.5, 7831.0)]; S.wall(*V_, top=48.0, both=True)          # (the wooden one's fence)
S.clear(*V_[:-1]); S.clear((-382, 7850), (-372, 7826), (-340, 7788), (-312, 7792), (-262, 7816), (-262, 7838), (-306, 7836), (-306, 7900), (-322, 7930), (-346, 7930))
S.clear((-312, 7938), (-268, 7938), (-264, 7980), (-312, 7980))
print('posts', len(POSTS), 'main', len(k.f), 'fine', len(f.f))
k.shade(2.0, 12, 0.6); f.shade(0.6, 8, 0.4)
S.save({'main': k, 'fine': f})
