"""Linnanmäki, the amusement park on its rock over the city: the wooden coaster of 1951, Taiga, Ukko, Salama, Tulireki and Pikajuna on their real courses
(OpenStreetMap's, in linnanmaki.json, ODbL), their heights by what the park and the makers give for each (24, 52, 46, 16 and 14 m), the big wheel, the towers
Kingi (75 m), Raketti (60) and Panoraama (53), the round-the-park train and the old water tank; colours, legs, trains and cabins by the park's own and open
photographs (Mapillary, Wikimedia Commons), which are only looked at. The rest of the park: linnagate.py, linnayard.py, linnasouth.py, linnaeast.py.
    <Blender python> tools/hel/blender/linnanmaki.py"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raketti  # noqa: E402
from linna import (BLACK, BULB, CREAM, FONT, GOLD, GREEN, IRON, M, RED, SCRIPT, TAU, WARM, WHITE, YELLOW, around, barrel, blob, bulbring, bulbs, dim, disc, flag, hoop, mast,  # noqa: E402
                   outline, rail, word, zone)

O = (-250.0, 7840.0); Z = zone('linnanmaki', O); S, k, f = Z.S, Z.k, Z.f; T = Z.at(*O); F = T.small()
WAY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linnanmaki.json')))
G = lambda u, v: M.ground(O[0] + u, O[1] + v)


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


def lowdown(P, wide=1.2):
    """Where a track lies so near the ground that a car would meet it: a wall along it from both sides."""
    n = len(P); i = 0; near = [p[2] - 1.0 - G(p[0], p[1]) < 1.2 for p in P]
    while i < n - 1:
        if not near[i]: i += 1; continue
        j = i + 1
        while j + 1 < n and near[j] and j - i < 4: j += 1
        a, b = P[i], P[j]; S.wall((O[0] + a[0], O[1] + a[1]), (O[0] + b[0], O[1] + b[1]), top=min(a[2], b[2]) + 0.1, low=min(a[2], b[2]) - 2.6, half=0.5, both=True); i = j


def track(P, R, rail, spine, gauge=0.55, deep=0.75, rs=0.24, closed=True, every=1):
    lowdown(P)
    pipe(T if every == 1 else F, P, R, 0, -deep, rs, spine, 4, closed)
    for s in (-gauge, gauge): pipe(T, P, R, s, 0, 0.085, rail, 3, closed)
    for i in range(0, len(P), every):
        a, b, c = (tuple(P[i][j] + R[i][0][j] * s + R[i][1][j] * h for j in range(3)) for s, h in ((-gauge, 0), (gauge, 0), (0, -deep))); d = tuple(P[(i + 1) % len(P)][j] - P[i][j] for j in range(3)); l = math.sqrt(sum(q * q for q in d)) or 1
        for p, q in ((a, c), (b, c), (a, b)):
            w = [x / l * 0.07 for x in d]
            F.face('net', [tuple(p[j] - w[j] for j in range(3)), tuple(q[j] - w[j] for j in range(3)), tuple(q[j] + w[j] for j in range(3)), tuple(p[j] + w[j] for j in range(3))], spine, tuple(R[i][1][j] + 0.01 for j in range(3)))      # ('net': one face, seen from both sides)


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
SKY = 0x4a9ad6
P = course('taiga', [(0, 36.5), (24, 50), (58, 30), (90, 28.5), (120, 23.5), (151, 27), (162, 33.5), (184, 30), (215, 32.5), (240, 31), (262, 37), (320, 35), (373, 74), (424, 43), (443, 47), (482, 31), (508, 29.5), (536, 41), (566, 33), (594, 44.4), (650, 46.6), (690, 33),
                     (735, 30), (779, 52), (806, 30), (838, 47), (862, 39), (890, 41), (922, 39.5), (964, 38.5), (994, 36.5)], 2.4); n = len(P)
span = lambda s0, s1, L=994: (lambda i: (lambda e: 2 * math.pi * (0.5 - 0.5 * math.cos(math.pi * e)))(min(1.0, max(0.0, (i / n * L - s0) / (s1 - s0)))))
r1, r2, r3 = span(8, 46), span(424, 470), span(842, 884); R = frames(P, 1.0, lambda i: r1(i) + r2(i) + r3(i)); track(P, R, SKY, dim(SKY, 0.86)); stands(P, R, 0x2b3142, 4, r=0.24)
def train(P, R, i, n_, col, seat, w=0.85, h=0.75, l=1.9, step=1, lead=None):
    for c in range(n_):
        a, b = P[(i - c * step) % len(P)], P[(i - c * step + 1) % len(P)]; r, u = R[(i - c * step) % len(P)]; d = [b[j] - a[j] for j in range(3)]; m = math.sqrt(sum(q * q for q in d)); d = [q / m for q in d]
        A = lambda s, y, e: tuple(a[j] + d[j] * s + u[j] * y + r[j] * e for j in range(3)); N = lambda x, y, z: tuple(d[j] * x + u[j] * y + r[j] * z for j in range(3)); s0, s1 = (-l / 2 + 0.05) * (m * step / l if False else 1), l / 2 - 0.05
        for e in (-1, 1): T.face('paint', [A(s0, 0.1, w * e), A(s1, 0.1, w * e), A(s1, h, w * e * 0.92), A(s0, h, w * e * 0.92)], col, N(0, 0, e))
        for s, e in ((s0, -1), (s1, 1)): T.face('paint', [A(s, 0.1, -w), A(s, 0.1, w), A(s, h, w * 0.92), A(s, h, -w * 0.92)], dim(col, 0.9), N(e, 0, 0))
        T.face('paint', [A(s0, h, -w * 0.92), A(s1, h, -w * 0.92), A(s1, h, w * 0.92), A(s0, h, w * 0.92)], seat, N(0, 1, 0))
        for x in (-0.45, 0.35): T.face('paint', [A(x, h, -w * 0.8), A(x, h, w * 0.8), A(x - 0.18, h + 0.75, w * 0.8), A(x - 0.18, h + 0.75, -w * 0.8)], seat, N(1, 0.2, 0)); T.face('paint', [A(x, h, -w * 0.8), A(x, h, w * 0.8), A(x - 0.18, h + 0.75, w * 0.8), A(x - 0.18, h + 0.75, -w * 0.8)], seat, N(-1, -0.2, 0))
train(P, R, round(352 / 994 * n), 6, 0xd9482e, 0x23242a)
# ---- Ukko (2011): straight up in its tall cage, over on its back, twisting down into the short cage and through its station again, all one yellow track
at = (58.0, -96.0); D = T.turn(at, 12.0); V = [(-15, 3.0), (-5, 2.2), (8, 2.2), (16, 4.2), (20.5, 9.5), (21.6, 18), (21.6, 27), (21.0, 36), (18, 43.0), (11.5, 46.2), (4.5, 44.0), (1.0, 38), (-2.0, 31.5), (-8, 27.5), (-15.5, 26.5), (-22.0, 22.0), (-24.5, 14.5), (-22, 7.0), (-15, 3.0)]; Q = []
for i in range(len(V) - 1):
    a, b, c, d = V[i - 1] if i else V[-2], V[i], V[i + 1], V[i + 2] if i + 2 < len(V) else V[1]
    for e in range(4): t = e / 4; Q.append(tuple(b[j] + 0.5 * t * (c[j] - a[j] + t * (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j] + t * (3 * (b[j] - c[j]) + d[j] - a[j]))) for j in (0, 1)))
g0 = min(G(*D.P(u, 0)[:2]) for u in (-22, 0, 20)); P = [(*D.P(u, 0.5 * math.sin(u * 0.2)), g0 + y) for u, y in Q]; s_ = D.D((0, 1, 0)); r4 = lambda i: math.pi * min(1.0, max(0.0, (i - 41) / 10.0)); R = frames(P, 0.0, lambda i: 0.0, True, lambda i: s_)
track(P, R, 0xf0c63c, 0xe9bb30, 0.6, 0.85, 0.26)
def cage(D, u0, u1, w, y1, col, bays, lean, blue=False):
    """One of its two towers: a frame of uprights to each side of the track, crossed bars in it, beams over the top, two round legs leaning on it from outside."""
    y0 = min(G(*D.P(a, b)) for a in (u0, u1) for b in (-w, w)) - 0.6; h = y1 - y0; m = 4; g = D.small()
    for q in (-1, 1):
        for i in range(m): u = u0 + (u1 - u0) * i / (m - 1); D.box('paint', u - 0.19, u + 0.19, q * w - 0.17, q * w + 0.17, y0, y1, col, 'b')
        for j in range(bays + 1): y = y0 + 1.5 + (h - 1.6) * j / bays; D.box('paint', u0, u1, q * w - 0.1, q * w + 0.1, y - 0.12, y + 0.12, col, 'we')
        for j in range(bays):
            for i in range(m - 1):
                a, b = u0 + (u1 - u0) * i / (m - 1), u0 + (u1 - u0) * (i + 1) / (m - 1); y, z = y0 + 1.5 + (h - 1.6) * j / bays, y0 + 1.5 + (h - 1.6) * (j + 1) / bays; g.bar('paint', (a, q * w, y if (i + j) % 2 else z), (b, q * w, z if (i + j) % 2 else y), 0.09, 0.09, col, 'az')
        for u in (u0, u1): S.post(O[0] + D.P(u, q * w)[0], O[1] + D.P(u, q * w)[1], 0.4, y1)
    for i in range(m): u = u0 + (u1 - u0) * i / (m - 1); D.box('paint', u - 0.17, u + 0.17, -w, w, y1 - 0.3, y1, col, '')
    e = u1 if lean > 0 else u0
    for q in (-1, 1): a = D.P(e + lean, q * (w + 1.6)); T.tube('paint', [(*a, G(*a) - 0.5), (*D.P(e, q * w), y0 + h * 0.84)], 0.27, dim(col, 1.12), 6); POSTS.append(a); D.bar('paint', (e + lean * 0.55, q * (w + 0.9), y0 + h * 0.38), (e, q * w, y0 + h * 0.38), 0.16, 0.16, col, 'az')
    if blue: D.box('paint', e + 0.2 * (1 if lean > 0 else -1), e + 0.34 * (1 if lean > 0 else -1), -w, w, y1 - 4.6, y1 - 0.2, 0x2f5fa8, ''); r = D.turn((e - 0.36, 0), 90.0); word(r, 'UKKO', 0, 0, y1 - 3.2, 1.35, 0xf6d24a)


cage(D, 19.6, 24.2, 2.1, g0 + 47.5, 0x4b4d54, 9, 9.0); cage(D, -27.4, -22.6, 2.1, g0 + 25.0, 0x4b4d54, 5, -6.0, True)
for c in range(3):                                                                              # (its train hangs on the way over the top)
    i = 43 + 2 * c
    a, b = P[i % len(P)], P[(i + 1) % len(P)]; r, u = R[i % len(P)]; d = [b[j] - a[j] for j in range(3)]; m = math.sqrt(sum(q * q for q in d)); d = [q / m for q in d]; A = lambda s, y, e: tuple(a[j] + d[j] * s + u[j] * y + r[j] * e for j in range(3))
    for e in (-1, 1): T.bar('paint', A(-0.8, 0.45, e * 0.75), A(0.8, 0.45, e * 0.75), 0.75, 0.7, YELLOW if c % 2 else 0xd9dbe0); T.bar('paint', A(-0.55, 0.9, e * 0.75), A(-0.65, 1.7, e * 0.75), 0.9, 0.22, BLACK)
# ---- Kirnu (2007), wound up in one wall under its blue portals; Salama (2008), Tulireki, Pikajuna
D = T.turn((13.1, 0.6), 75.0); g0 = G(13, 1); V = [(-11, 2.4), (6, 2.4), (10.5, 5), (11.5, 11), (11.5, 18), (10, 23.6), (5, 25), (-4, 23), (-9, 20.4), (-10.4, 18), (-8, 16.4), (2, 16.6), (6.6, 14.6), (7, 12.4), (3, 10.8), (-6, 11), (-10, 8.6), (-10.6, 5.4), (-11, 2.4)]; Q = []
for i in range(len(V) - 1):
    a, b, c, d = V[i - 1] if i else V[-2], V[i], V[i + 1], V[i + 2] if i + 2 < len(V) else V[1]
    for e in range(3): t = e / 3; Q.append(tuple(b[j] + 0.5 * t * (c[j] - a[j] + t * (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j] + t * (3 * (b[j] - c[j]) + d[j] - a[j]))) for j in (0, 1)))
P = [(*D.P(u, 0), g0 + y) for u, y in Q]; s_ = D.D((0, 1, 0)); R = frames(P, 0.0, lambda i: 0.0, True, lambda i: s_); track(P, R, 0xf07a22, 0xe26a18, 0.62, 0.8, 0.12)
for s in (-0.62, 0.62): pipe(T, P, R, s, -0.8, 0.1, 0xe26a18, 3)                                  # (a box of four rails)
PORTAL = 0x2747a6; Y = g0 + 27.4
for u in (-8.6, 8.8):
    for q in (-1, 1):
        a, b = D.P(u, 5.0 * q), D.P(u, 2.9 * q); T.tube('paint', [(*a, G(*a) - 0.5), (*b, Y)], 0.42, PORTAL, 9); POSTS.append(a)
        for e in (0.33, 0.67): p = [a[j] + (b[j] - a[j]) * e for j in (0, 1)]; T.lathe('paint', *p, [(0.5, g0 + (Y - g0) * e - 0.12), (0.5, g0 + (Y - g0) * e + 0.12)], dim(PORTAL, 1.15), 9)
    D.tube('paint', [(u, -3.3, Y), (u, 3.3, Y)], 0.42, PORTAL, 9); D.tube('paint', [(u, 0, Y), (u, 0, Y - 2.0)], 0.32, PORTAL, 7)
    for q in (-1, 1): disc(D, 'paint', (u, 3.31 * q, Y), (0, q, 0), 0.5, dim(PORTAL, 1.15), 9)
D.tube('paint', [(-12.2, 0, Y), (12.6, 0, Y)], 0.36, PORTAL, 8)
for i in (15, 31):                                                                              # (its cars: a sun on each side of the four that sit back to back)
    a, b = P[i], P[i + 1]; e = D.turn((D.c * (a[0] - D.o[0]) + D.s * (a[1] - D.o[1]), -D.s * (a[0] - D.o[0]) + D.c * (a[1] - D.o[1])), 0.0)
    for q in (-1, 1):
        for o in (1, -1): disc(e, 'paint', (0, q * 1.25, a[2] + 0.2), (0, o, 0), 1.25, 0xf4b423, 12, star=0.72)
        e.box('paint', -0.75, 0.75, q * 1.5, q * 2.5, a[2] - 0.75, a[2] - 0.45, BLACK, ''); e.box('paint', -0.14, 0.14, q * 1.5, q * 2.5, a[2] - 0.45, a[2] + 0.75, 0xe07b20, '')
P = course('salama', [(0, 38), (30, 41), (55, 37.5), (85, 40.5), (110, 37), (132, 39.5), (153, 37), (175, 40), (200, 36.8), (217, 36.8), (262, 50.5), (285, 49.5), (305, 42.5), (330, 46.5), (352, 40), (370, 43), (385, 38)], 2.0); R = frames(P, 0.9); track(P, R, 0x5a55c4, 0x4a46ae, 0.5, 0.6, 0.2, True, 2); stands(P, R, 0x2f7f7c, 5, 0.7, 0.17); train(P, R, 52, 4, 0xc4337e, 0x2b2a33, 0.7, 0.6, 1.7)
P = course('tulireki', [(0, 40), (22, 35.5), (40, 38.5), (73, 34), (100, 36), (131, 32.5), (170, 34.5), (205, 31.5), (240, 33.5), (285, 31.5), (318, 44.5), (332, 40)], 2.2); R = frames(P, 0.7); track(P, R, 0x3f86cc, 0x3576b8, 0.45, 0.5, 0.17, True, 2); stands(P, R, 0x2c7c84, 5, 0.6, 0.14); train(P, R, 100, 7, 0xd43a2a, 0xf0b42c, 0.62, 0.6, 1.6)
P = course('pikajuna', [(0, 39), (40, 37.5), (68, 41), (92, 42.5), (114, 41), (150, 37.8), (200, 37.5), (250, 37), (270, 40), (294, 39)], 2.4, 1.0); R = frames(P, 0.8); track(P, R, 0xd9dde2, 0xb9c3d2, 0.45, 0.45, 0.16, True, 2); stands(P, R, 0xb9c3d2, 5, 0.6, 0.12); train(P, R, 34, 6, 0xd4392f, 0x3a3a42, 0.7, 0.6, 1.9)

# ---- the train over the park's heads on its girder, 6 m up
P = course('mono', [(0, 49.6), (90, 49.4), (170, 48.5), (260, 47.5), (340, 46.5), (420, 48.8), (490, 49.6)], 3.0, 5.2); R = frames(P, 0.0); pipe(T, P, R, 0, -0.35, 0.34, 0x2a2d36, 4); n = len(P)
for i in range(0, n, 5): u, v, y = P[i]; g = G(u, v); T.box('paint', u - 0.17, u + 0.17, v - 0.17, v + 0.17, g - 0.5, y - 0.6, 0x262830, 'bt'); POSTS.append((u, v))
for i in range(n):                                                                              # (the rail its wheels run on, and its row of bulbs)
    a, b = P[i], P[(i + 1) % n]; r = R[i][0]; F.bar('paint', (a[0], a[1], a[2] + 0.02), (b[0], b[1], b[2] + 0.02), 0.24, 0.1, 0x4c7f9c, 'az')
CARS = (0xcf3f97, 0xc64fa8, 0xe07a2c, 0xeda32a, 0xf2c62c)


def ride(i0, back=1):
    """The train of the round trip: five cars with a pointed nose at each end, green skirts, red cloth roofs with a toothed edge."""
    for c in range(5):
        i = (i0 - c * back) % n; a, b = P[i], P[(i + 1) % n]; d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); y = (a[2] + b[2]) / 2 + 0.05; e = T.turn(m, d); g = e.small(); col = CARS[c]; L = 1.42
        e.box('paint', -L, L, -0.95, 0.95, y - 0.15, y + 0.3, 0x3f9a3c, 't')
        H = [(-L, y + 1.0, 0.92), (L, y + 1.0, 0.92)]; nose = 1 if c == 0 else -1 if c == 4 else 0
        e.box('paint', -L, L, -0.92, 0.92, y + 0.3, y + 1.0, col, 'bt'); e.box('paint', -L, L, -0.8, 0.8, y + 0.75, y + 0.76, 0x5a3a4c, 'b')
        for q in (-0.75, 0.55): e.bar('paint', (q, 0, y + 0.76), (q - 0.12, 0, y + 1.45), 1.5, 0.12, dim(col, 0.8))
        if nose:                                                                                # (drawn out to a wedge)
            x0, x1 = nose * L, nose * (L + 1.15)
            for s in (-1, 1): e.face('paint', [(x0, s * 0.92, y + 0.3), (x1, s * 0.3, y + 0.35), (x1, s * 0.3, y + 0.55), (x0, s * 0.92, y + 1.0)], col, (nose * 0.5, s, 0.1)); e.face('paint', [(x0, s * 0.95, y - 0.15), (x1 * 0.96, s * 0.34, y - 0.1), (x1, s * 0.3, y + 0.35), (x0, s * 0.95, y + 0.3)], 0x3f9a3c, (nose * 0.5, s, -0.1))
            e.face('paint', [(x0, -0.92, y + 1.0), (x0, 0.92, y + 1.0), (x1, 0.3, y + 0.55), (x1, -0.3, y + 0.55)], dim(col, 1.08), (nose * 0.6, 0, 1)); e.face('paint', [(x1, -0.3, y + 0.55), (x1, 0.3, y + 0.55), (x1, 0.3, y + 0.0), (x1, -0.3, y + 0.0)], 0xf0e8d8, (nose, 0, 0))
            for s in (-1, 1): disc(e, 'lamp', (x1 + 0.01 * nose, s * 0.16, y + 0.42), (nose, 0, 0), 0.08, 0xfff0c8, 6, True)
        for q in (-1.2, 1.2):
            for s in (-1, 1): g.bar('paint', (q, s * 0.85, y + 1.0), (q, s * 0.85, y + 2.35), 0.05, 0.05, WHITE, 'az')
        z = y + 2.35
        for s in (-1, 1):
            e.face('paint', [(-L, 0, z + 0.28), (L, 0, z + 0.28), (L, s * 1.1, z), (-L, s * 1.1, z)], 0xd3352f, (0, s * 0.25, 1))
            for w in range(9): x = -L + 2 * L * w / 9; e.face('paint', [(x, s * 1.1, z), (x + 2 * L / 9, s * 1.1, z), (x + L / 9, s * 1.1, z - 0.2)], 0xd3352f if w % 2 else 0xf0ede4, (0, s, 0))
        e.face('paint', [(-L, -1.1, z - 0.02), (L, -1.1, z - 0.02), (L, 1.1, z - 0.02), (-L, 1.1, z - 0.02)], 0x9a2a26, (0, 0, -1))


ride(92); ride(24)

# ---- the wooden coaster of 1951: a scenic railway on 200 trestles, a brakeman on every train
DECK, WOOD, HAND = 0x9a8672, 0x877462, 0xd8cfbf
P = course('vuori', [(0, 45.6), (30, 45.9), (62, 46.6), (139, 65.0), (160, 64.6), (182, 63.2), (198, 64.0), (216, 54.5), (232, 52), (248, 58.4), (272, 57.6), (296, 50.8), (316, 56.8), (345, 56.0), (372, 56.4), (396, 49.6), (416, 54.2), (445, 52.8), (474, 53.6), (500, 47.6), (518, 50.8), (540, 46.6), (556, 48.8),
                     (580, 44.6), (610, 45.6), (649, 44.6), (697, 45.6)], 3.1, 1.8); n = len(P); R = frames(P, 0.10)
A = lambda i, s, h=0.0: tuple(P[i % n][j] + R[i % n][0][j] * s + R[i % n][1][j] * h for j in range(3)); up_ = lambda i, q: tuple(R[i % n][1][j] * q for j in range(3)); sd = lambda i, q: tuple(R[i % n][0][j] * q for j in range(3))
for i in range(n):
    T.face('wood', [A(i, -0.95), A(i + 1, -0.95), A(i + 1, 0.95), A(i, 0.95)], dim(DECK, 0.96 + 0.05 * (i % 3) / 2), up_(i, 1)); T.face('wood', [A(i, -0.95, -0.4), A(i + 1, -0.95, -0.4), A(i + 1, 0.95, -0.4), A(i, 0.95, -0.4)], dim(WOOD, 0.7), up_(i, -1))
    for s in (-1, 1):
        T.face('wood', [A(i, s, -0.4), A(i + 1, s, -0.4), A(i + 1, s, 0.42), A(i, s, 0.42)], dim(DECK, 1.02), sd(i, s)); T.face('wood', [A(i, s * 0.9, 0), A(i + 1, s * 0.9, 0), A(i + 1, s * 0.9, 0.42), A(i, s * 0.9, 0.42)], dim(DECK, 0.94), sd(i, -s)); T.face('wood', [A(i, s, 0.42), A(i + 1, s, 0.42), A(i + 1, s * 0.9, 0.42), A(i, s * 0.9, 0.42)], HAND, up_(i, 1))
        for h in (0.95, 1.35):
            F.face('net', [A(i, s * 1.25, h), A(i + 1, s * 1.25, h), A(i + 1, s * 1.25, h + 0.08), A(i, s * 1.25, h + 0.08)], HAND, sd(i, s))
        F.tube('paint', [A(i, s * 1.25, -0.3), A(i, s * 1.25, 1.4)], 0.05, HAND, 3)
        F.face('paint', [A(i, s * 0.41, 0.07), A(i + 1, s * 0.41, 0.07), A(i + 1, s * 0.49, 0.07), A(i, s * 0.49, 0.07)], 0x8a837c, up_(i, 1))


def plank(t, a, b, w, out, col=WOOD):
    d = [b[j] - a[j] for j in range(3)]; l = math.sqrt(sum(q * q for q in d)) or 1; o = (d[1] * out[2] - d[2] * out[1], d[2] * out[0] - d[0] * out[2], d[0] * out[1] - d[1] * out[0]); m = math.sqrt(sum(q * q for q in o)) or 1; o = [q / m * w / 2 for q in o]
    t.face('net', [tuple(a[j] - o[j] for j in range(3)), tuple(b[j] - o[j] for j in range(3)), tuple(b[j] + o[j] for j in range(3)), tuple(a[j] + o[j] for j in range(3))], col, tuple(out))


for i in range(n):                                                                             # (a trestle every 3 m: two posts, a tie every 3 m of height, its crosses)
    g = [G(*A(i, s)[:2]) - 0.3 for s in (-1.05, 1.05)]; g1 = [G(*A(i + 1, s)[:2]) - 0.3 for s in (-1.05, 1.05)]; y = P[i][2] - 0.4; y1 = P[(i + 1) % n][2] - 0.4; t = (P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1], 0.0)
    for j, s in enumerate((-1.05, 1.05)):
        a = A(i, s); T.tube('net', [(a[0], a[1], g[j]), (a[0], a[1], y + 0.02)], 0.115, WOOD, 3)
    base = 3.0 * math.ceil((max(g + g1) + 1.2) / 3.0); h = base
    while h < min(y, y1) - 0.8:
        a, b, a1, b1 = (A(i, -1.05), A(i, 1.05), A(i + 1, -1.05), A(i + 1, 1.05)); plank(T, (*a[:2], h), (*b[:2], h), 0.2, t)
        for p, q, s in ((a, a1, -1), (b, b1, 1)):
            plank(T, (*p[:2], h), (*q[:2], h), 0.18, sd(i, s))
            if (i + int(h / 3)) % 2: plank(F, (*p[:2], h), (*q[:2], min(h + 3.0, y1)), 0.13, sd(i, s))
            else: plank(F, (*p[:2], min(h + 3.0, y)), (*q[:2], h), 0.13, sd(i, s))
        h += 3.0
R2_ = [(R[i][0], R[i][1]) for i in range(n)]; train(P, R2_, round(236 / 697 * n), 4, 0xd0622a, 0x2a2628, 0.72, 0.85, 2.3)
for i in range(0, n):                                                                          # (its bulbs along both rails, all the way round)
    for s in (-1, 1): bulbs(T, [A(i, s * 1.31, 1.42)], WARM, 0.1, sd(i, s))
i = round(118 / 697 * n); a, b = P[i], P[i + 8]; e = T.turn(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
for q, flip in ((2.0, 0.0), (-2.0, 180.0)):                                                     # (its name on the first hill, letter by letter up and over)
    w = e.turn((0, q), flip); L = 'VUORISTORATA'
    for j, ch in enumerate(L): x = (j - 5.5) * 1.55; word(w, ch, x, 0.12, max(P[i][2], P[i + 8][2]) - 7.6 - 0.035 * x * x, 1.55, 0xff5a48)


# ---- the big wheel Rinkeli, 34 m: green legs set with bulbs, pale blue rims, 24 round cabins under caps of their own colour (its bumper cars' hall is linnayard.py's)
D = T.turn((-280.5 - O[0], 7878.0 - O[1]), -9.0); d = D.small(); c0 = G(-30, 38); r, hub = 15.2, c0 + 19.0; m = 24; LEG, RIM = 0x1f9a80, 0x9cc7dc
ring = lambda q, r, v: (r * math.cos(q), v, hub + r * math.sin(q)); GON = [(0xc8252e, 0xf2ede4), (0x2f74b8, 0xf2ede4), (0x1f7f5c, 0xf2ede4)]
for v in (-1.1, 1.1):
    for r_, w in ((r, 0.12), (r - 1.6, 0.07), (r * 0.62, 0.05)): D.tube('paint', [ring(TAU * i / m, r_, v) for i in range(m + 1)], w, RIM, 4)
    for i in range(m): q = TAU * i / m; D.tube('paint', [ring(q, 0.9, v * 1.3), ring(q, r, v)], 0.055, RIM, 3); d.tube('paint', [ring(q, r - 1.6, v), ring(q + math.pi / m, r, v), ring(q + TAU / m, r - 1.6, v)], 0.045, RIM, 3)
    s = 1 if v > 0 else -1; bulbs(D, [ring(TAU * i / 72, r, v + 0.13 * s) for i in range(72)], WARM, 0.12, (0, s, 0)); bulbs(D, [ring(TAU * (i % 24) / 24 + (0.02 if i > 23 else 0), 3.2 + 1.9 * (i // 24), v * 1.12 + 0.06 * s) for i in range(120)], (0xffe2b0, 0xff9a8c), 0.085, (0, s, 0))
    y = v * 1.55; D.tube('paint', [(0, y, hub), (0, y + 0.9 * s, hub)], 1.25, WHITE, 14); disc(D, 'lamp', (0, y + 0.93 * s, hub), (0, s, 0), 1.0, 0xff7f78, 14, True); bulbs(D, [(1.14 * math.cos(TAU * i / 14), y + 0.94 * s, hub + 1.14 * math.sin(TAU * i / 14)) for i in range(14)], WARM, 0.1, (0, s, 0))
for i in range(m):
    q = TAU * i / m; u, _, y = ring(q, r + 0.1, 0); D.bar('paint', (u, -1.15, y), (u, 1.15, y), 0.12, 0.12, RIM, 'az'); c, w = GON[i % 3]
    D.lathe('paint', u, 0, [(0.12, y - 2.5), (0.6, y - 2.38), (0.95, y - 2.0), (1.02, y - 1.55), (1.0, y - 1.4)], c, 8, True); D.lathe('paint', u, 0, [(1.03, y - 1.42), (1.03, y - 1.3)], w, 8, False); D.lathe('paint', u, 0, [(1.18, y - 0.42), (0.95, y - 0.16), (0.12, y + 0.14)], c, 8, False); D.lathe('paint', u, 0, [(0.1, y - 0.4), (1.17, y - 0.41)], dim(c, 0.7), 8, False)
    for a in range(4): d.bar('paint', (u + 0.9 * math.cos(a * 1.571 + 0.785), 0.9 * math.sin(a * 1.571 + 0.785), y - 1.4), (u + 0.95 * math.cos(a * 1.571 + 0.785), 0.95 * math.sin(a * 1.571 + 0.785), y - 0.3), 0.06, 0.06, w, 'az')
    for a in range(8): b = TAU * (a + 0.5) / 8; disc(d, 'paint', (u + 0.97 * math.cos(b), 0.97 * math.sin(b), y - 1.78), (math.cos(b), math.sin(b), -0.25), 0.13, w, 6)
D.tube('paint', [(0, -2.9, hub), (0, 2.9, hub)], 0.55, 0x45474f, 8); D.box('paint', -2.3, 2.3, 1.7, 3.2, hub - 2.25, hub - 2.1, 0x5a5c64, ''); rail(D, [(-2.3, 3.2), (2.3, 3.2)], 1.0, IRON, 0.6, 2, y=hub - 2.1)
for v in (-2.6, 2.6):
    s = 1 if v > 0 else -1
    for g in (-1, 1):
        D.bar('paint', (g * 9.2, v * 1.95, c0 + 1.0), (g * 0.8, v, hub - 1.2), 0.62, 0.8, LEG, 'az')
        for e in range(16): h = (e + 0.5) / 16; p = (g * (9.2 - 8.4 * h), v * (1.95 - 0.95 * h) + 0.34 * s, c0 + 1.0 + (hub - 2.2 - c0) * h); bulbs(D, [(p[0] - 0.16, p[1], p[2]), (p[0] + 0.16, p[1], p[2])], BULB, 0.09, (0, s, 0.1))
    D.bar('paint', (-4.9, v * 1.46, c0 + 9.6), (4.9, v * 1.46, c0 + 9.6), 0.3, 0.4, LEG, 'az')

# ---- the towers
u, v = -150.2 - O[0], 7892.8 - O[1]; g = G(u, v)                                               # Kingi: a white shaft of ribs with a ladder at each corner, a gold ring of seats half way up (its castle: linnaeast.py)
SHAFT = 0xeae6da; plan = [ON for i in range(8) for ON in ((1.32, TAU * (i + 0.12) / 8), (1.32, TAU * (i + 0.6) / 8), (1.08, TAU * (i + 0.68) / 8), (1.08, TAU * (i + 1.04) / 8))]
for i in range(len(plan)):
    (r0, a0), (r1, a1) = plan[i], plan[(i + 1) % len(plan)]; p, q = (u + r0 * math.cos(a0), v + r0 * math.sin(a0)), (u + r1 * math.cos(a1), v + r1 * math.sin(a1)); m_ = ((p[0] + q[0]) / 2 - u, (p[1] + q[1]) / 2 - v)
    for y0, y1 in ((g, g + 24), (g + 24, g + 48), (g + 48, g + 71.5)): T.face('paint', [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], SHAFT if r0 == r1 and r0 > 1.2 else dim(SHAFT, 0.72), (*((m_[0], m_[1])), 0))
for i in range(4):                                                                             # (the ladders its ring climbs)
    a = TAU * i / 4 + 0.27; e = T.turn((u + 1.32 * math.cos(a), v + 1.32 * math.sin(a)), math.degrees(a))
    for s in (-0.28, 0.28): e.box('paint', 0.1, 0.24, s - 0.05, s + 0.05, g + 9, g + 70, 0xd9cfae, 'bt')
    for j in range(76): F_ = e.small(); F_.face('net', [(0.16, -0.28, g + 9.4 + 0.8 * j), (0.16, 0.28, g + 9.4 + 0.8 * j), (0.16, 0.28, g + 9.5 + 0.8 * j), (0.16, -0.28, g + 9.5 + 0.8 * j)], 0xcfc4a2, (1, 0, 0))
T.lathe('paint', u, v, [(1.35, g + 70.6), (2.5, g + 71.0), (2.6, g + 71.4), (2.6, g + 73.6), (2.35, g + 74.2), (0.5, g + 75.0)], 0xeceae2, 16); T.lathe('lamp', u, v, [(2.63, g + 72.0), (2.63, g + 72.3)], 0xffd27a, 16, False); bulbring(T, u, v, 2.64, g + 73.2, 16, 0xff5a4a, 0.12); T.tube('paint', [(u, v, g + 74.8), (u, v, g + 78)], 0.05, IRON, 4)
yb = g + 33.0; BR = 0x8c4a2c                                                                    # (the ring: a brown band with its name in gold, a gold rail over it, the seats' wheel under it)
T.lathe('paint', u, v, [(1.55, yb + 0.35), (2.95, yb + 0.35), (3.05, yb + 0.6), (3.05, yb + 1.9), (2.95, yb + 2.05), (1.55, yb + 2.05)], BR, 20, False); T.lathe('paint', u, v, [(3.1, yb + 1.8), (3.18, yb + 1.95), (3.1, yb + 2.1)], GOLD, 20, False)
for i in range(3): around(T, 'Kingi', u, v, 3.09, yb + 0.85, 0.72, 0xffcf52, 30 + 120 * i, 9.5, font=SCRIPT)
T.tube('paint', [(u + 3.0 * math.cos(TAU * i / 20), v + 3.0 * math.sin(TAU * i / 20), yb + 2.9) for i in range(21)], 0.05, GOLD, 4); T.lathe('paint', u, v, [(1.5, yb - 0.5), (3.7, yb - 0.25), (3.9, yb + 0.1), (3.1, yb + 0.35)], 0x5a3320, 20, False); T.tube('paint', [(u + 3.85 * math.cos(TAU * i / 20), v + 3.85 * math.sin(TAU * i / 20), yb - 0.05) for i in range(21)], 0.13, 0xc98a34, 5)
bulbring(T, u, v, 4.0, yb + 0.05, 40, WARM, 0.09)
for i in range(20):
    a = TAU * i / 20; e = F.turn((u, v), math.degrees(a)); e.bar('paint', (3.0, 0, yb + 2.05), (3.0, 0, yb + 2.9), 0.05, 0.05, GOLD, 'az'); e.bar('paint', (1.6, 0, yb - 0.55), (3.9, 0, yb - 0.1), 0.1, 0.16, 0x7a4526, 'a'); e.box('paint', 3.95, 4.5, -0.45, 0.45, yb - 0.55, yb - 0.4, BLACK, ''); e.box('paint', 3.93, 4.08, -0.42, 0.42, yb - 0.4, yb + 0.5, 0x3a2420, ''); e.bar('paint', (4.45, -0.2, yb - 0.45), (4.55, -0.2, yb - 0.95), 0.1, 0.1, 0x7a4526)
u, v = -205.8 - O[0], 7774.0 - O[1]; g = G(u, v)                                               # Raketti: a white square mast of lattice round four violet pipes, a magenta box flaring over it
MAG = 0x8e2f83; mast(T, u, v, 1.9, g, g + 57.5, 0xf0eef0, 1.9, 0.1, 0.05)
for i in range(4): a = TAU * i / 4; T.tube('paint', [(u + 0.42 * math.cos(a), v + 0.42 * math.sin(a), g), (u + 0.42 * math.cos(a), v + 0.42 * math.sin(a), g + 57)], 0.25, 0xa0559c, 6)
for w0, w1, y0, y1 in ((1.25, 1.35, 55.6, 56.0), (1.35, 2.15, 56.0, 58.6), (2.15, 1.75, 58.6, 59.6)):
    for i in range(4): c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]; e = T.turn((u, v), 90.0 * i); e.face('paint', [(-w0, w0, g + y0), (w0, w0, g + y0), (w1, w1, g + y1), (-w1, w1, g + y1)], MAG if y0 < 58 else dim(MAG, 1.12), (0, 1, (w0 - w1) / (y1 - y0)))
T.box('paint', u - 1.75, u + 1.75, v - 1.75, v + 1.75, g + 59.5, g + 59.6, dim(MAG, 0.9)); flag(T, u, v, g + 59.6, 5.0, 0xe3dff0, 2.2, 1.3)
for i in range(4): e = T.turn((u, v), 90.0 * i); word(e, 'RAKETTI', 0, 2.0, g + 57.15, 0.62, 0xffd0f0); bulbs(e, [(-2.1 + 0.42 * j, 2.17, g + 58.62) for j in range(11)], 0xffb8ec, 0.09, (0, 1, 0)); bulbs(e, [(0.99 * s, 0.99, g + 3 + 2.4 * j) for j in range(23) for s in (-1, 1)], 0xe9a0ff, 0.09, (0, 1, 0))
# (its carriage moves and takes a car up: raketti.py. Here what stands: the low walls round its foot on the three sides without the car's deck, the floor the deck
#  leaves behind, a ramp up to it from the north and the south with lit arrows, and arrows up the mast)
for i in (0, 2, 3): e = T.turn((u, v), 90.0 * i); a, b = ((-1.6, 2.6), (-2.6, 1.6), (-2.6, 2.6))[(0, 2, 3).index(i)]; e.box('paint', a, b, 2.45, 2.6, g - 0.4, g + 1.1, 0xe8e4ec, 'b'); e.box('paint', a - 0.05, b + 0.05, 2.4, 2.65, g + 1.1, g + 1.22, MAG, '')
e = T.turn((raketti.DECK[0] - O[0], raketti.DECK[1] - O[1])); h, R, y0, y1, lo = raketti.HALF, raketti.HALF + 2.8, raketti.PIT, raketti.REST, raketti.REST - 0.62; W = lambda P: [(raketti.DECK[0] + a, raketti.DECK[1] + b) for a, b in P]
e.box('paint', -h - 0.02, h, -h - 0.02, h + 0.02, y0 - 0.7, y0, 0x2f2b38, 'b'); S.slab(W([(-h, -h), (h, -h), (h, h), (-h, h)]), y0)
# (a ramp from the north and one from the south; the ground falls away to the west, so a low wall there from end to end)
e.box('paint', -h - 0.32, -h - 0.1, -R, R, lo - 1.0, y1 + 0.5, 0xe8e4ec, 'b'); e.box('paint', -h - 0.36, -h - 0.06, -R - 0.04, R + 0.04, y1 + 0.5, y1 + 0.6, MAG, ''); S.solid(*W([(-h - 0.21, 0)])[0], 0, 0.13, R, y1 + 0.6)
for P in ([(h, -h), (-h, -h), (-h, -R), (h, -R)], [(-h, h), (h, h), (h, R), (-h, R)]):
    P = [tuple(q + (0.03 if q > 0 else -0.03) * (abs(q) == h) for q in p) for p in P]; Q = [(*p, y1 if i < 2 else lo) for i, p in enumerate(P)]; n = ((P[2][0] + P[3][0]) - (P[0][0] + P[1][0]), (P[2][1] + P[3][1]) - (P[0][1] + P[1][1])); l = math.hypot(*n); n = (n[0] / l, n[1] / l)
    e.face('concrete', Q, 0x8d8798, (0.2 * n[0], 0.2 * n[1], 1)); S.slab(W(P), [(*w, q[2]) for w, q in zip(W(P[:3]), Q)])
    r = e.turn((0, 0), math.degrees(math.atan2(-n[0], n[1])))                                # (v outwards here)
    for j in range(3): m = h + 0.75 + 0.75 * j; Y = lambda v_: y1 + (lo - y1) * (v_ - h) / (R - h) + 0.02; [r.face('lamp', [(0, m - 0.45, Y(m - 0.45)), (s * 1.3, m, Y(m)), (s * 1.3, m + 0.22, Y(m + 0.22)), (0, m - 0.23, Y(m - 0.23))], (0xff7ae6, 0xc65bd8, 0x8a4ab8)[j], (0, 0.2, 1), True) for s in (-1, 1)]
for s in (-1, 1): e.face('concrete', [(h, s * h, y1), (h, s * R, lo), (h, s * R, lo - 0.6), (h, s * h, lo - 0.6)], 0x8d8798, (1, 0, 0))
e = T.turn((u, v), 90.0)
for j in range(12): y = g + 5.5 + 4.2 * j; [e.face('lamp', [(0, 1.02, y + 0.8), (s * 0.7, 1.02, y), (s * 0.7, 1.02, y - 0.3), (0, 1.02, y + 0.5)], dim(0xff7ae6, 0.55 + 0.04 * j), (0, 1, 0), True) for s in (-1, 1)]
S.solid(raketti.MAST[0] + 0.5, raketti.MAST[1], 0, 2.1, 2.6, g + 1.22); S.clear(*W([(-R - 1.5, -R - 9), (h + 1, -R - 9), (h + 1, R + 9), (-R - 1.5, R + 9)]))
u, v = -177.2 - O[0], 7916.8 - O[1]; g = G(u, v)                                               # Panoraama: a smooth white shaft, a round cabin that turns as it climbs, its blue and white bowl lettered in red
T.lathe('paint', u, v, [(1.25, g - 0.3), (1.05, g + 3), (1.0, g + 46.5)], 0xe9ecec, 14, False)
for s in (-1, 1): T.bar('paint', (u + 1.08 * s, v + 0.25, g + 2), (u + 1.08 * s, v + 0.25, g + 46), 0.1, 0.14, 0xb9c0c4, 'az')
for j in range(55): F.box('paint', u + 1.0, u + 1.22, v + 0.1, v + 0.5, g + 2.5 + 0.8 * j, g + 2.56 + 0.8 * j, 0x8a5a4a, 'w')
T.lathe('paint', u, v, [(1.02, g + 46.5), (1.75, g + 47.4), (1.8, g + 48.0), (1.8, g + 50.4), (1.4, g + 51.3), (0.3, g + 51.7)], 0xf2f0ea, 14); T.tube('paint', [(u + 1.95 * math.cos(TAU * i / 14), v + 1.95 * math.sin(TAU * i / 14), g + 49.0) for i in range(15)], 0.04, IRON, 3); bulbring(T, u, v, 1.83, g + 47.8, 14, 0xbfe4ff, 0.11); T.tube('paint', [(u, v, g + 51.6), (u, v, g + 54)], 0.06, WHITE, 4)
yb = g + 30.6; B2, C2 = 0x3f86b8, 0xefe8d6; n = 28
for i in range(n):
    a, b = TAU * i / n, TAU * (i + 1) / n; m_ = (a + b) / 2; q = lambda r, t, y: (u + r * math.cos(t), v + r * math.sin(t), y)
    T.face('paint', [q(1.5, a, yb - 0.35), q(1.5, b, yb - 0.35), q(4.1, b, yb + 0.95), q(4.1, a, yb + 0.95)], B2 if (i // 2) % 2 else C2, (math.cos(m_), math.sin(m_), -2.0))
for j in range(2): around(T, 'LINNANMÄKI', u, v, 4.16, yb + 1.12, 0.6, 0xff5548, 90 + 180 * j, 13.5)
T.lathe('paint', u, v, [(4.1, yb + 0.95), (4.14, yb + 1.0), (4.14, yb + 1.85), (4.25, yb + 1.95)], C2, 28, False); T.lathe('glass', u, v, [(4.25, yb + 1.95), (4.62, yb + 3.55)], 0x6f93a8, 28, False); T.lathe('paint', u, v, [(4.66, yb + 3.5), (4.74, yb + 3.65), (4.7, yb + 3.95), (1.1, yb + 4.5)], 0x9cc4de, 28, False); bulbring(T, u, v, 4.76, yb + 3.7, 42, WARM, 0.09)
T.lathe('lamp', u, v, [(4.0, yb + 1.96), (4.0, yb + 2.1)], 0xffdf9e, 28, False)
for i in range(14): a = TAU * i / 14; F.bar('paint', (u + 4.28 * math.cos(a), v + 4.28 * math.sin(a), yb + 1.95), (u + 4.65 * math.cos(a), v + 4.65 * math.sin(a), yb + 3.55), 0.09, 0.09, 0xdfe6ea, 'az')
for q in ((-150.2, 7892.8, 3.5), (-177.2, 7916.8, 2.7)): S.post(*q, 60.0)
S.post(*raketti.MAST, 1.3, raketti.FOOT + 59.6)
S.post(-280.5, 7878.0, 10.6, c0 + 4)

# ---- the old water tank, 65 m across: a drum of brown-red brick in two stages, piers round its foot, a garden on its roof; Linnunrata, the dark coaster, runs inside it
u, v = -220.6 - O[0], 7900.4 - O[1]; S.house(4075, -220.6, 7900.4, hide=True, r=60, reach=70); BRICK = 0x9c4e3c; H1, H2 = 44.2, 58.0
barrel(T, 'brick', u, v, 33.0, 33.6, H1, BRICK, 72, (38.5,)); hoop(T, 'concrete', u, v, 33.25, H1, 33.25, H1 + 0.35, 72, 0xb9b0a4); hoop(T, 'concrete', u, v, 33.25, H1 + 0.35, 32.4, H1 + 0.42, 72, 0xb9b0a4)
barrel(T, 'brick', u, v, 32.4, H1 + 0.4, H2, dim(BRICK, 0.97), 72, (51.0,)); hoop(T, 'concrete', u, v, 32.62, H2, 32.62, H2 + 0.5, 72, 0xcfc8bb); hoop(T, 'concrete', u, v, 32.62, H2 + 0.5, 32.0, H2 + 0.52, 72, 0xcfc8bb); hoop(T, 'concrete', u, v, 32.0, H2 - 0.6, 32.0, H2 + 0.52, 72, 0xbab3a8, inside=True)
T.lathe('lawn', u, v, [(32.0, H2 - 0.2), (24, H2 + 0.1), (12.9, H2 + 0.35)], 0x6f8447, 48, False); T.lathe('plaster', u, v, [(12.9, H2), (12.9, 61.0), (12.6, 61.2)], 0x55545a, 36); T.box('plaster', u - 2.5, u + 2.5, v - 2.0, v + 2.0, 61.2, 63.9, 0xe4e2dc); mast(T, u + 5.5, v + 1.0, 0.9, 61.2, 72.0, 0xb9bcc2, 1.6, 0.05, 0.03, sides=3)
for i in range(3): a = TAU * i / 3; T.box('paint', u + 5.5 + 0.6 * math.cos(a) - 0.15, u + 5.5 + 0.6 * math.cos(a) + 0.15, v + 1 + 0.6 * math.sin(a) - 0.15, v + 1 + 0.6 * math.sin(a) + 0.15, 69.4, 71.4, 0xe6e6e6, '')
bulbs(T, [(u + 5.5, v + 1.0, 72.2)], 0xff4a3c, 0.16)
for i in range(36):                                                                            # (its piers, a lamp on the ledge over every third)
    a = TAU * i / 36; e = T.turn((u + 33.0 * math.cos(a), v + 33.0 * math.sin(a)), math.degrees(a) - 90); e.box('brick', -0.42, 0.42, -0.2, 0.55, 33.6, H1 - 1.2, dim(BRICK, 1.05), 'bn' + 't'); e.face('concrete', [(-0.48, 0.62, H1 - 1.25), (0.48, 0.62, H1 - 1.25), (0.48, 0, H1 - 0.7), (-0.48, 0, H1 - 0.7)], 0xb9b0a4, (0, 1, 1))
    if i % 3 == 0: e.lathe('lamp', 0, 0.35, [(0.12, H1 + 0.45), (0.22, H1 + 0.7), (0.1, H1 + 0.95)], 0xffdca0, 6)
S.wall(*[(O[0] + u + 33 * math.cos(TAU * i / 20), O[1] + v + 33 * math.sin(TAU * i / 20)) for i in range(21)], top=58.0, both=True)
# (Linnunrata's way in, to the west: a grey spaceship's bow over the doors, its name on the brick)
a = math.radians(-97.0); e = T.turn((u + 33.0 * math.cos(a), v + 33.0 * math.sin(a)), -97.0 - 90.0); y = G(u + 35 * math.cos(a), v + 35 * math.sin(a)); d = e.small(); HULL = 0xc9cdd4
e.box('paint', -5.2, 5.2, -0.4, 0.5, y - 0.4, y + 3.4, 0x2a2c34, 'bn')
# (the doors: blue ribs round a lit lock, bars of light, a hatch with hazard stripes, a chart of the planets)
for s in (-1, 1): e.box('paint', s * 1.2, s * 1.75, 0.5, 0.95, y - 0.3, y + 2.75, 0x2a62c8, 'bn'); e.box('paint', s * 2.0, s * 4.9, 0.5, 0.62, y + 0.15, y + 2.7, 0xe8e6e0, 'bn'); [e.box('paint', s * a_, s * b_, 0.62, 0.68, y + c_, y + d_, 0x3a78d8, 'bn') for a_, b_, c_, d_ in ((2.15, 3.1, 0.35, 0.95), (3.7, 4.75, 0.35, 0.95), (2.15, 3.1, 1.2, 1.95), (3.7, 4.75, 1.2, 1.95), (2.15, 4.75, 2.15, 2.55))]; [d.face('paint', [(s * (3.28 + 0.12 * (i % 2)), 0.64, y + 0.35 + 0.2 * i), (s * (3.46 + 0.12 * (i % 2)), 0.64, y + 0.35 + 0.2 * i), (s * (3.4 + 0.12 * (1 - i % 2)), 0.64, y + 0.55 + 0.2 * i), (s * (3.22 + 0.12 * (1 - i % 2)), 0.64, y + 0.55 + 0.2 * i)], (0xf0c62e, 0x22242a)[i % 2], (0, 1, 0)) for i in range(9)]
e.box('paint', -1.75, 1.75, 0.5, 0.95, y + 2.5, y + 2.95, 0x2a62c8, 'bn'); e.face('lamp', [(-1.2, 0.52, y), (1.2, 0.52, y), (1.2, 0.52, y + 2.5), (-1.2, 0.52, y + 2.5)], lambda a_, b_, c_: 0x142a5a if c_ < y + 1 else 0x2a68b8, (0, 1, 0), True)
for i in range(11): [d.face('lamp', [(s * 0.86, 0.54, y + 0.45 + 0.16 * i), (s * 1.12, 0.54, y + 0.45 + 0.16 * i), (s * 1.12, 0.54, y + 0.51 + 0.16 * i), (s * 0.86, 0.54, y + 0.51 + 0.16 * i)], 0xf4f8ff, (0, 1, 0), True) for s in (-1, 1)]
for r_ in (0.2, 0.42, 0.64): d.tube('lamp', [(r_ * math.cos(TAU * i / 14), 0.55, y + 1.5 + r_ * 1.15 * math.sin(TAU * i / 14)) for i in range(15)], 0.012, 0x7af0d0, 3); [d.box('lamp', r_ * math.cos(r_ * 9) - 0.05, r_ * math.cos(r_ * 9) + 0.05, 0.54, 0.57, y + 1.45 + r_ * 1.15 * math.sin(r_ * 9), y + 1.55 + r_ * 1.15 * math.sin(r_ * 9), 0xc8fff0, 'bn', True)]
e.box('paint', -0.7, 0.7, 0.5, 0.85, y, y + 0.62, 0xdad8d2, 'bn'); [d.face('lamp', [(u_ - 0.17, 0.87, y + 0.42), (u_ + 0.17, 0.87, y + 0.42), (u_ + 0.17, 0.87, y + 0.6), (u_ - 0.17, 0.87, y + 0.6)], (0xff9a4a, 0xffe07a, 0xe87ad8)[j_], (0, 1, 0), True) for j_, u_ in enumerate((-0.42, 0, 0.42))]
for s in (-1, 1): e.face('paint', [(0, 4.6, y + 3.9), (s * 5.6, 0.3, y + 3.3), (s * 4.6, 0.3, y + 5.2), (0, 2.2, y + 6.2)], HULL if s > 0 else dim(HULL, 0.88), (s * 0.7, 1, 0.8)); e.face('paint', [(0, 4.6, y + 3.9), (s * 5.6, 0.3, y + 3.3), (0, 0.3, y + 3.2)], 0x3a3d48, (0, 0.1, -1)); e.bar('paint', (s * 4.6, 0.8, y - 0.3), (s * 3.2, 3.0, y + 3.7), 0.2, 0.2, BLACK)
e.face('paint', [(0, 2.2, y + 6.2), (4.6, 0.3, y + 5.2), (0, 0.1, y + 6.4)], dim(HULL, 1.05), (0.1, 0.2, 1)); e.face('paint', [(0, 2.2, y + 6.2), (-4.6, 0.3, y + 5.2), (0, 0.1, y + 6.4)], dim(HULL, 1.05), (-0.1, 0.2, 1))
for s in (-1, 1):
    N = (s * 0.7, 1, 0.8); at_ = lambda a, b: tuple((0, 4.6, y + 3.9)[j] * (1 - a) * (1 - b) + (s * 5.6, 0.3, y + 3.3)[j] * a * (1 - b) + (s * 4.6, 0.3, y + 5.2)[j] * a * b + (0, 2.2, y + 6.2)[j] * (1 - a) * b + (0, 0.05, 0.05)[j] for j in range(3))
    e.face('paint', [at_(0.1, 0.12), at_(0.46, 0.12), at_(0.2, 0.85)], 0xd8433a, N); e.face('lamp', [at_(0.5, 0.15), at_(0.86, 0.15), at_(0.6, 0.85)], 0xffce3a, N, True)
    e.face('paint', [(s * 6.4, 0.2, y + 2.6), (s * 7.4, 0.9, y + 2.6), (s * 6.9, 0.4, y + 6.4)], 0x8fa3b8, (0, 1, 0.1)); e.face('paint', [(s * 5.9, 0.9, y + 2.6), (s * 6.4, 0.2, y + 2.6), (s * 6.9, 0.4, y + 6.4)], 0xa9bacb, (-s, 1, 0.1))
    e.box('paint', s * 5.4, s * 7.6, 0.0, 0.9, y + 2.2, y + 2.7, 0x55606e, '')
word(e, 'LINNUNRATA', -0.6, 0.42, y + 8.3, 1.7, (0xff7ab0, 0xff6f8e, 0xff7a66, 0xff8f4a, 0xffa53c, 0xffb934, 0xffc92f, 0xffd22e, 0xffdc30, 0xffe338), font='/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf'); word(e, 'eXtra', 4.3, 0.42, y + 6.6, 1.15, (0x9fd4f0, 0xffb02e, 0x9fd4f0, 0x9fd4f0, 0x9fd4f0), font='/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf')
rail(T, [(u + 36.2 * math.cos(math.radians(q)), v + 36.2 * math.sin(math.radians(q))) for q in range(-62, 215, 5)], 1.1, 0x3fa9a4, 2.0, 2, stop=True)

for a, b in POSTS: S.post(O[0] + a, O[1] + b, 0.3, 70.0)
V_ = [(-150.5, 7831.0), (-116.0, 7838.0), (-111.5, 7817.0), (-160.0, 7737.0), (-181.0, 7737.5), (-184.5, 7752.0), (-150.5, 7831.0)]; S.wall(*V_, top=48.0, both=True)          # (the wooden one's fence)
S.clear(*V_[:-1]); S.clear((-382, 7850), (-372, 7826), (-340, 7788), (-312, 7792), (-262, 7816), (-262, 7838), (-306, 7836), (-306, 7900), (-322, 7930), (-346, 7930))
S.clear((-312, 7938), (-268, 7938), (-264, 7980), (-312, 7980))
print('posts', len(POSTS), 'main', len(k.f), 'fine', len(f.f))
k.shade(2.0, 12, 0.6); f.shade(0.6, 8, 0.4)
S.save({'main': k, 'fine': f})
