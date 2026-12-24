"""Rõngu's junction and the park on its corner (Martin, 23 Dec 2026, with 38 street pictures: "detaisl these parts, use of course blender as
previously"): the kerbed islands with their block paving, the trough of flowers, the direction boards, the big sign before the maple, white
posts along the pavement, baskets of petunias and flags on the lamps, and the monument to those who fell in the War of Independence.
Measured on the laser flight of 2022, the air photographs of 2024 and those pictures. Set down by src/world/rongu/marks.js:

    /path/to/python-with-bpy tools/rongu/blender/park.py [--samples 48] [--only monument]

The islands' outlines are src/world/rongu/park.json's, which the game lifts the wheels by; the lamps stand where tools/rongu/street.json has them.
"""
import importlib.util
import json
import math
import os
import sys

from centre import EESTI, HEAVY, SANS, label                      # noqa: E402
from homes import *                                               # noqa: F401,F403
from homes import S, At, Face, Ground, unit                 # noqa: E402
from pagar import petunias                                        # noqa: E402
from places import box4, tuft                                     # noqa: E402
from street import bar, poly, turned                              # noqa: E402
import numpy as np                                                # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('figures', os.path.join(HERE, '../../tartu/blender/figures.py'))
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)

K = Ground('park', (-8405.0, 14235.0), (1.0, 0.0), 30.0)
MAP = At(K, (-8405.0, 14235.0), (1.0, 0.0), 30.0)                 # (s east, r south)
L = lambda x, z: (x + 8405.0, z - 14235.0)
PARK = json.load(open(os.path.join(HERE, '../../../src/world/rongu/park.json')))
KERB, PAVE, OLDPAVE, POST = 0xaca59d, 0xb3a393, 0x958a7e, 0xb3b6b9


# ------------------------------------------------------------------ the islands
def rounded(ring, n=3):
    """Its corners cut n times (those marked sharp stay), then points some 0.45 m apart."""
    P = [(*L(p[0], p[1]), len(p) > 2) for p in ring]
    for _ in range(n):
        Q = []
        for i, p in enumerate(P):
            a, b = P[i - 1], P[(i + 1) % len(P)]
            if p[2]: Q.append(p); continue
            Q += [(p[0] + (a[0] - p[0]) * 0.25, p[1] + (a[1] - p[1]) * 0.25, False), (p[0] + (b[0] - p[0]) * 0.25, p[1] + (b[1] - p[1]) * 0.25, False)]
        P = Q
    out = []
    for p, q in zip(P, P[1:] + P[:1]):
        m = max(1, round(math.dist(p[:2], q[:2]) / 0.45)); out += [(p[0] + (q[0] - p[0]) * i / m, p[1] + (q[1] - p[1]) * i / m, p[2] and not i) for i in range(m)]
    far = [out[0]]
    for p in out[1:]:
        if p[2] or math.dist(p[:2], far[-1][:2]) > 0.2: far.append(p)
    return far


def inset(P, d):
    """The ring d further in (P runs either way round)."""
    turn = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else -1; out = []
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % len(P)]; n = []
        for u, v in ((a, p), (p, b)): l = math.dist(u[:2], v[:2]); n.append((-(v[1] - u[1]) / l * turn, (v[0] - u[0]) / l * turn))
        x, y = n[0][0] + n[1][0], n[0][1] + n[1][1]; l = max(0.45, (x * x + y * y) / 2); out.append((p[0] + x / l * d, p[1] + y / l * d))
    return out


def clipped(P, s0, s1, t0, t1):
    for ax, at, w in ((0, s0, 1), (0, s1, -1), (1, t0, 1), (1, t1, -1)):
        out = []
        for a, b in zip(P, P[1:] + P[:1]):
            u, v = (a[ax] - at) * w, (b[ax] - at) * w
            if u >= 0: out.append(a)
            if (u < 0) != (v < 0): t = u / (u - v); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        P = out
        if len(P) < 3: return []
    return [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-3]


def paved(k, ring, lift, seed, size=(0.42, 0.21)):
    """Blocks in running bond over a ring, each its own tone, along its longest way."""
    a, b = max(((p, q) for p in ring for q in ring), key=lambda e: math.dist(e[0][:2], e[1][:2])); l = math.dist(a[:2], b[:2]); c, s = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    P = [((p[0] - a[0]) * c + (p[1] - a[1]) * s, -(p[0] - a[0]) * s + (p[1] - a[1]) * c) for p in ring]; back = lambda x, y: (a[0] + x * c - y * s, a[1] + x * s + y * c); w, h = size
    for j in range(math.floor(min(p[1] for p in P) / h), math.ceil(max(p[1] for p in P) / h)):
        for i in range(math.floor(min(p[0] for p in P) / w) - 1, math.ceil(max(p[0] for p in P) / w)):
            q = clipped(P, (i + 0.5 * (j % 2)) * w, (i + 1 + 0.5 * (j % 2)) * w, j * h, (j + 1) * h)
            if len(q) < 3: continue
            col = shade(mix(PAVE, OLDPAVE, min(1, 1.5 * noise((seed, 3), i * 0.5, j * 0.4) * rnd(seed, i, j))), 0.9 + 0.2 * rnd(seed, i, j, 1)); X = [back(*p) for p in q]      # noqa: F405
            poly(k, [(*p, k.ground(*p) + lift) for p in X], col, (0, 0, 1), 'stone')


def island(n):
    ring = rounded(PARK['islands'][n]); lift = PARK['lift']

    def fn(k):
        A, B, C = [p[:2] for p in ring], inset(ring, 0.03), inset(ring, 0.15); g = [k.ground(*p) for p in A]; N = len(A)
        for i in range(N):                                                     # (stones of a metre: a dark joint after every second step)
            j = (i + 1) % N; col = shade(KERB, 0.9 + 0.2 * rnd('kerb', n, i // 2)); t = 0.02 if i % 2 else 0.0; m = lambda P, y: (P[i][0] + (P[j][0] - P[i][0]) * (1 - t), P[i][1] + (P[j][1] - P[i][1]) * (1 - t), g[i] + (g[j] - g[i]) * (1 - t) + y); u = lambda P, y: (*P[i], g[i] + y)
            o = (A[i][0] - C[i][0], A[i][1] - C[i][1])
            quad(k, 'wall', [u(A, -0.12), m(A, -0.12), m(A, lift - 0.035), u(A, lift - 0.035)], [shade(col, 0.8), shade(col, 0.8), col, col], (*o, 0)); quad(k, 'wall', [u(A, lift - 0.035), m(A, lift - 0.035), m(B, lift), u(B, lift)], shade(col, 1.03), (*o, 0.12))      # noqa: F405
            quad(k, 'wall', [u(B, lift), m(B, lift), m(C, lift), u(C, lift)], shade(col, 1.06), (0, 0, 1))                                                                                                                                                              # noqa: F405
            if t: quad(k, 'trim', [m(A, -0.1), (*A[j], g[j] - 0.1), (*A[j], g[j] + lift - 0.04), m(A, lift - 0.04)], shade(KERB, 0.45), (*o, 0)); quad(k, 'trim', [m(B, lift - 0.006), (*B[j], g[j] + lift - 0.006), (*C[j], g[j] + lift - 0.006), m(C, lift - 0.006)], shade(KERB, 0.45), (0, 0, 1))      # noqa: F405
        paved(k, C, lift - 0.004, ('p', n))
        for i in range(N):                                                     # (weeds behind the stones)
            if rnd('weed', n, i) < 0.2: tuft(k, *C[i], g[i] + lift - 0.01, 0.06 + 0.08 * rnd('weed', n, i, 1), 0xa6b476 if rnd('weed', n, i, 2) < 0.6 else 0xbdb07a, 5, ('weed', n, i), 0.012, 0.8)
        if n == 5: trough(k, *L(-8398.55, 14211.2), lift)
    x, z = [sum(p[i] for p in ring) / len(ring) for i in (0, 1)]; s = [f(p[i] for p in ring) for i in (0, 1) for f in (min, max)]
    return unit(f'island{n}', MAP, fn, (x, z, 0.2), (s[0] - 1, s[1] + 1, s[2] - 1, s[3] + 1), kinds=('house',))


def gaps(k):
    """Where a crossing goes through an island: the same blocks, level with the road."""
    for i, ring in enumerate(PARK['gaps']): paved(k, [(p[0], p[1]) for p in (L(*q) for q in ring)], 0.012, ('g', i))


def trough(k, s, r, lift):
    """A concrete trough of geraniums at the island's end."""
    a = math.atan2(-0.92, 0.61); c, d = math.cos(a), math.sin(a); g = k.ground(s, r) + lift; P = lambda x, y, h: (s + x * c - y * d, r + x * d + y * c, g + h); W, D, H, col = 0.72, 0.3, 0.44, 0xa79d92
    for x0, y0, x1, y1 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        o = (P((x0 + x1) / 2, (y0 + y1) / 2, 0)[0] - s, P((x0 + x1) / 2, (y0 + y1) / 2, 0)[1] - r, 0)
        quad(k, 'stone', [P(x0 * W * 0.93, y0 * D * 0.9, 0), P(x1 * W * 0.93, y1 * D * 0.9, 0), P(x1 * W, y1 * D, H), P(x0 * W, y0 * D, H)], [shade(col, 0.82), shade(col, 0.82), col, col], o)      # noqa: F405
        quad(k, 'stone', [P(x0 * W, y0 * D, H), P(x1 * W, y1 * D, H), P(x1 * (W - 0.06), y1 * (D - 0.06), H), P(x0 * (W - 0.06), y0 * (D - 0.06), H)], shade(col, 1.08), (0, 0, 1))                      # noqa: F405
    poly(k, [P(x * 0.66, y * 0.24, H - 0.04) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0x6b5a4c, (0, 0, 1), 'trim')
    for i in range(16):
        x, y = -0.6 + 1.2 * ((i * 0.618) % 1), -0.2 + 0.4 * rnd('tr', i); p = P(x, y, H - 0.03); tuft(k, p[0], p[1], p[2], 0.24 + 0.14 * rnd('tr', i, 1), 0x7a9a55, 6, ('tr', i), 0.045, 0.85)
    for i in range(18):
        p = P(-0.64 + 1.28 * rnd('fl', i), -0.27 + 0.54 * rnd('fl', i, 1), H + 0.14 + 0.2 * rnd('fl', i, 2)); q = 0.045; k.box('trim', p[0] - q, p[0] + q, p[1] - q, p[1] + q, p[2] - q, p[2] + q, (0xc8505a, 0xeee6e0, 0xd8727a)[i % 3])


# ------------------------------------------------------------------ signs: the blue boards at the corner, the big one before the maple
BLUE, WHITE_, RIM = 0x3767b0, 0xf0f0ee, 0xd9dadd


def arrow(k, f, s, y, way, d, col=WHITE_, n=0.5):
    """An arrow: way (across, up) one of the eight ways, n long."""
    l = math.hypot(*way); a, b = way[0] / l, way[1] / l; P = lambda u, v: (s + a * u - b * v, d, y + b * u + a * v); w = 0.035
    f.quad(k, 'trim', [P(-n / 2, -w), P(n * 0.35, -w), P(n * 0.35, w), P(-n / 2, w)], col)
    for e in (1, -1): f.quad(k, 'trim', [P(n / 2 + 0.03, 0), P(n * 0.12, e * 0.2), P(n * 0.0, e * 0.2), P(n * 0.33, 0)], col)


WAY = At(K, (-8397.7, 14193.8), (0.6, -0.8), 30.0)


def ways(k):
    f, b = Face((0, 0), (5.0, 0)), Face((5.0, -0.09), (0, -0.09)); g = max(k.ground(s, 0) for s in (0.5, 4.5)); y = g + 1.98
    for s in (0.28, 2.15, 2.72, 4.6): post(k, 'wall', s, -0.06, k.ground(s, 0) - 0.4, y + 1.38, 0.075, POST)                       # noqa: F405
    for s0, s1, rows, top in ((0, 2.46, (('VALGA', '45'), ('PUKA', '11')), ('VILJANDI', '61')), (2.54, 5.0, (('TARTU', ''), ('ELVA', '')), ('RÕNGU KESKKOOL', None))):
        pale = top[1] is None
        for y0, y1, c in ((y, y + 0.9, BLUE), (y + 0.92, y + 1.4, 0xcfdcee if pale else BLUE)):
            f.block(k, 'wall', s0, s1, 0, 0.03, y0, y1, WHITE_); f.rect(k, 'lit', s0 + 0.03, s1 - 0.03, y0 + 0.03, y1 - 0.03, 0.034, c); b.rect(k, 'wall', 5 - s1, 5 - s0, y0, y1, 0.0, 0x9ea2a7)
        for i, (t, n) in enumerate(rows):
            h = y + 0.53 - 0.4 * i; label(k, f, t, s0 + (0.68 if not pale else 0.12), h, 0.235, WHITE_, 0.036, 0.006, SANS, to='trim')
            if n: label(k, f, n, s1 - 0.5, h, 0.235, WHITE_, 0.036, 0.006, SANS, to='trim')
        if pale: label(k, f, top[0], s0 + 0.1, y + 1.07, 0.17, 0x2b4f8f, 0.036, 0.006, SANS, width=s1 - s0 - 0.24, to='trim'); arrow(k, f, s1 - 0.35, y + 0.45, (0, 1), 0.037)
        else: label(k, f, top[0], s0 + 0.62, y + 1.06, 0.215, WHITE_, 0.036, 0.006, SANS, to='trim'); label(k, f, top[1], s1 - 0.46, y + 1.06, 0.215, WHITE_, 0.036, 0.006, SANS, to='trim'); arrow(k, f, s0 + 0.32, y + 1.16, (-1, 0), 0.037, n=0.42); arrow(k, f, s0 + 0.34, y + 0.45, (-1, 0), 0.037)


BIG = At(K, (-8396.05, 14341.0), (1.0, 0.03), 30.0)


def big(k):
    """The sign for all ways of the junction, black arrows on white."""
    W, H = 3.7, 2.05; f, b = Face((0, 0), (W, 0)), Face((W, -0.09), (0, -0.09)); y = max(k.ground(0, 0), k.ground(W, 0)) + 1.45; INK = 0x2e2f35
    for s in (0.42, 1.02, 2.98, 3.5): post(k, 'wall', s, -0.06, k.ground(s, 0) - 0.4, y + H - 0.1, 0.08, POST)                                                      # noqa: F405
    f.block(k, 'wall', 0, W, 0, 0.035, y, y + H, 0xe9e9e6); b.rect(k, 'wall', 0, W, y, y + H, -0.055 + 0.055, 0x9ea2a7)
    for s0, s1, y0, y1 in ((0.03, W - 0.03, 0.03, 0.05), (0.03, W - 0.03, H - 0.05, H - 0.03), (0.03, 0.05, 0.03, H - 0.03), (W - 0.05, W - 0.03, 0.03, H - 0.03)): f.rect(k, 'trim', s0, s1, y + y0, y + y1, 0.037, INK)
    plate = lambda s0, s1, y0, y1, c, d=0.039: f.rect(k, 'lit', s0, s1, y + y0, y + y1, d, c)
    word = lambda t, s, h, size, c, d=0.043: label(k, f, t, s, y + h, size, c, d, 0.0, SANS, to='trim', fine=2)
    plate(0.86, 2.72, 1.55, 1.97, BLUE); plate(0.9, 1.2, 1.63, 1.85, 0xc33b45, 0.041); word('3', 1.0, 1.67, 0.14, WHITE_); plate(1.24, 1.84, 1.63, 1.85, 0x3f8a5b, 0.041); word('E264', 1.28, 1.675, 0.13, WHITE_); word('JÕHVI', 1.9, 1.78, 0.135, WHITE_); word('TARTU', 1.9, 1.59, 0.135, WHITE_)
    word('PUIESTEE tn', 0.1, 1.15, 0.125, INK); plate(0.12, 1.2, 0.18, 0.62, BLUE); word('VILJANDI', 0.17, 0.42, 0.14, WHITE_); plate(0.2, 0.5, 0.22, 0.38, 0xe6b84a, 0.041); word('52', 0.25, 0.245, 0.11, INK)
    plate(2.5, 3.6, 0.62, 1.08, BLUE); word('OTEPÄÄ', 2.56, 0.87, 0.14, WHITE_); plate(2.62, 2.92, 0.67, 0.83, 0xe6b84a, 0.041); word('71', 2.67, 0.695, 0.11, INK); word('100 m', 1.95, 0.12, 0.12, INK)
    line = lambda a, b, w=0.05: (lambda l: f.quad(k, 'trim', [(a[0] - (b[1] - a[1]) / l * w / 2, 0.041, y + a[1] + (b[0] - a[0]) / l * w / 2), (a[0] + (b[1] - a[1]) / l * w / 2, 0.041, y + a[1] - (b[0] - a[0]) / l * w / 2), (b[0] + (b[1] - a[1]) / l * w / 2, 0.041, y + b[1] - (b[0] - a[0]) / l * w / 2), (b[0] - (b[1] - a[1]) / l * w / 2, 0.041, y + b[1] + (b[0] - a[0]) / l * w / 2)], INK))(math.dist(a, b))
    tip = lambda p, a: f.quad(k, 'trim', [(p[0] + math.cos(a) * 0.11, 0.041, y + p[1] + math.sin(a) * 0.11), (p[0] + math.cos(a + 2.5) * 0.12, 0.041, y + p[1] + math.sin(a + 2.5) * 0.12), (p[0], 0.041, y + p[1]), (p[0] + math.cos(a - 2.5) * 0.12, 0.041, y + p[1] + math.sin(a - 2.5) * 0.12)], INK)
    M = (1.84, 0.84)
    line((1.84, 0.1), (1.84, 1.38), 0.075); tip((1.84, 1.4), math.pi / 2); line(M, (2.34, 0.84)); tip((2.36, 0.84), 0.0); line((1.84, 0.8), (1.55, 0.62)); line((1.55, 0.62), (1.42, 0.42)); tip((1.41, 0.4), -2.15); line((1.6, 0.84), M); line((1.6, 0.84), (1.46, 0.98)); tip((1.45, 0.99), 2.35)


NAME = At(K, (-8401.16, 14209.9), (0.25, -1.0), 30.0)


def named(k):
    """The street's name over the crossing's sign, the road's number under it, seen from the junction."""
    f, b = Face((-0.05, 0.05), (0.85, 0.05)), Face((0.85, 0.02), (-0.05, 0.02)); g = k.ground(0, 0) + PARK['lift']; y = g + 3.02
    f.block(k, 'wall', 0, 0.9, -0.02, 0.0, y, y + 0.2, 0xeceae6); b.rect(k, 'wall', 0, 0.9, y, y + 0.2, 0, 0xeceae6); label(k, f, 'TARTU mnt', 0.45, y + 0.055, 0.1, 0x35353b, 0.003, 0.0, HEAVY, middle=True, to='trim', fine=2)
    k.box('trim', -0.04, 0.04, -0.03, 0.03, y - 0.45, y + 0.2, POST)


# ------------------------------------------------------------------ along the pavement and up the lamps
def markers(P):
    def fn(k):
        for x, z in P:
            s, r = L(x, z); g = k.ground(s, r); turned(k, [(0.062, g - 0.1), (0.06, g + 0.62)], 8, 0xe9e7e4, s, r, to='wall'); turned(k, [(0.062, g + 0.62), (0.062, g + 0.8)], 8, 0x35353c, s, r, to='trim'); turned(k, [(0.06, g + 0.8), (0.058, g + 0.93), (0.02, g + 0.965), (0.0, g + 0.968)], 8, 0xe9e7e4, s, r, to='wall')
    return fn


BASKETS = [(-8402.22, 14228.03, 95), (-8409.95, 14260.1, 100), (-8394.97, 14197.2, 163), (-8412.06, 14293.58, 87), (-8378.35, 14215.7, 300), (-8354.27, 14175.55, 312), (-8370.0, 14168.7, 108), (-8378.71, 14180.06, 198)]      # (the tall road lamps and the way their arms point)
FLAGGED = [(-8394.97, 14197.2, 5.9, 0.0), (-8409.95, 14260.1, 5.9, 1.4), (-8414.6, 14216.8, 2.75, 0.4), (-8435.7, 14217.5, 2.75, 0.4), (-8455.4, 14217.8, 2.75, 0.2)]


def basket(k, x, z, bear, i):
    """A bowl of petunias on a bracket up a road lamp, on the side away from its arm."""
    a = math.radians(bear); s, r = L(x, z); o = (-math.sin(a), math.cos(a)); g = k.ground(s, r); y = g + 3.05; p = (s + o[0] * 0.42, r + o[1] * 0.42)
    tube(k, [(s + o[0] * 0.08, r + o[1] * 0.08, y + 0.52), (p[0], p[1], y + 0.55)], 0.016, 0x6f7278, 5); tube(k, [(p[0], p[1], y + 0.55), (p[0], p[1], y + 0.1)], 0.008, 0x6f7278, 4)                     # noqa: F405
    petunias(k, p[0], p[1], y, ('bk', i), 0.34, (0xd9a9c9, 0xeadfe6, 0xc77fae, 0xb765a0), 60)


def pennants(k, x, z, h, a, i):
    """Two small flags on slanting staffs: the municipality's blue and the national one."""
    s, r = L(x, z); g = k.ground(s, r) + h
    for w, cols in ((1, (0x3f74bb,) * 3), (-1, EESTI)):
        c, d = math.cos(a) * w, math.sin(a) * w; q = lambda t, y: (s + c * t, r + d * t, g + y); tube(k, [q(0.05, 0), q(0.62, 0.62)], 0.012, 0xe2e0dc, 5)                                                    # noqa: F405
        n = 5; P = lambda u, v: (q(0.62 - 0.4 * v + 0.62 * u / n, 0.6 - 0.4 * v - 0.32 * (u / n) ** 1.4)[0] - d * 0.07 * math.sin(u * 1.4 + i), q(0.62 - 0.4 * v + 0.62 * u / n, 0)[1] + c * 0.07 * math.sin(u * 1.4 + i), g + 0.6 - 0.4 * v - 0.32 * (u / n) ** 1.4)
        for u in range(n):
            for j in range(3):
                for o in (1, -1): quad(k, 'trim', [P(u, (j + 1) / 3), P(u + 1, (j + 1) / 3), P(u + 1, j / 3), P(u, j / 3)], shade(cols[j], 0.94 + 0.12 * math.cos(u * 1.4 + i)), (-d * o, c * o, 0.1))      # noqa: F405


def hung(name, *spots):
    """A unit of the lamps that stand within 16 m of one another."""
    P = [L(*p) for p in spots]; s0, s1, r0, r1 = [f(p[i] for p in P) for i in (0, 1) for f in (min, max)]; at = lambda e: any(math.dist(e[:2], p) < 0.5 for p in spots)

    def fn(k):
        for i, e in enumerate(BASKETS):
            if at(e): basket(k, *e, i)
        for i, e in enumerate(FLAGGED):
            if at(e): pennants(k, *e, i)
    return unit(name, MAP, fn, ((s0 + s1) / 2, (r0 + r1) / 2, 4), (s0 - 1, s1 + 1, r0 - 1, r1 + 1))


# ------------------------------------------------------------------ the monument: a tapered pillar of grey granite on two steps, a cloaked woman on it
STONE = At(K, (-8427.07, 14243.49), (-0.832, -0.555), 30.2)
GRAN = (0xaba6a2, 0xa29d9a, 0xb3aeaa, 0x9c9895)


def cloaked(P):
    """The figure that stands on it: a cloak that falls from the hood to the ground in one line, wide at the foot, the arms under it."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    b = F.capsule(P, (0, 0, -0.35), (0, 0, 0.62), 0.6, 0.315, (1, 0.74, 1)); b = F.melt(b, F.capsule(P, (0, 0, 0.55), (0, 0, 1.4), 0.315, 0.3, (1, 0.76, 1)), 0.12)
    b = F.melt(b, F.capsule(P, (-0.13, 0, 1.46), (0.13, 0, 1.46), 0.17), 0.14); b = F.melt(b, F.ball(P, (0, 0.03, 1.8), (0.175, 0.19, 0.3)), 0.16)
    b = F.melt(b, F.capsule(P, (-0.2, 0.08, 1.24), (0.06, 0.2, 1.04), 0.08, 0.06), 0.1); b = F.melt(b, F.capsule(P, (0.2, 0.08, 1.24), (-0.06, 0.2, 1.08), 0.08, 0.06), 0.1)
    b = F.cut(b, F.ball(P, (0, 0.235, 1.82), (0.07, 0.06, 0.12)), 0.03); b = F.melt(b, F.ball(P, (0, 0.16, 1.82), (0.058, 0.045, 0.095)), 0.02)
    return b + 0.011 * np.sin(x * 19 + 0.8 * np.sin(z * 2 + y * 4)) * np.clip(1.2 - z, 0, 1)


def carved(P):
    """The robed one in relief on the pillar's front, hands crossed before it."""
    b = F.capsule(P, (0, 0, 0.1), (0, 0, 1.25), 0.27, 0.22, (1, 0.5, 1)); b = F.melt(b, F.capsule(P, (-0.17, 0, 1.42), (0.17, 0, 1.42), 0.1, 0.1, (1, 0.8, 1)), 0.08)
    b = F.melt(b, F.ball(P, (0, 0.03, 1.72), (0.1, 0.11, 0.14)), 0.05); b = F.melt(b, F.capsule(P, (0, 0, 1.5), (0, 0, 1.62), 0.07), 0.04)
    for w in (1, -1): b = F.melt(b, F.melt(F.capsule(P, (w * 0.25, 0.02, 1.38), (w * 0.27, 0.08, 1.05), 0.075, 0.065), F.capsule(P, (w * 0.27, 0.08, 1.05), (-w * 0.06, 0.16, 0.98), 0.065, 0.045), 0.03), 0.03)
    return b + 0.012 * np.sin(P[..., 0] * 30 + 1.2 * np.sin(P[..., 2] * 4)) * np.clip(1.0 - P[..., 2], 0, 1)


def monument(k):
    y = 0.43; g = k.ground(0, 0)
    for h, y0, y1, n in ((1.68, g - 0.4, y, 3), (1.2, y, 0.62, 2)):                                    # (its steps, long stones with open joints)
        w = 2 * h / n
        for i in range(n): bar(k, -h + i * w + 0.004, -h + (i + 1) * w - 0.004, -h, h, y0, y1, GRAN[(i + n) % 4], 0.02, 'stone')
    Y0, Y1, H0, H1 = 0.62, 3.39, 0.97, 0.76; half = lambda y: H0 + (H1 - H0) * (y - Y0) / (Y1 - Y0); N = 9
    ring = lambda q, y: [(q, q), (q, -q), (-q, -q), (-q, q)]
    for j in range(4):                                                                                  # (the panels, 12 cm back from the ribs)
        a, b = Y0 + (Y1 - Y0) * j / 4, Y0 + (Y1 - Y0) * (j + 1) / 4; A, B = ring(half(a) - 0.12, a), ring(half(b) - 0.12, b)
        for i in range(4): e = (i + 1) % 4; quad(k, 'stone', [(*A[i], a), (*A[e], a), (*B[e], b), (*B[i], b)], shade(GRAN[(j + i) % 4], 1.0), (A[i][0] + A[e][0], A[i][1] + A[e][1], 0.1))      # noqa: F405
    for u in (1, -1):
        for v in (1, -1):                                                                               # (four ribs with split edges at the corners)
            P = []
            for j in range(N + 1):
                y = Y0 + (Y1 - Y0) * j / N; h = half(y); c = h - 0.36; e = lambda i, m=0.022: (rnd('rib', u, v, i, j) - 0.5) * 2 * m
                P.append([(u * (c + e(0)), v * (h - 0.13), y), (u * (c + 0.02 + e(1)), v * (h - 0.02), y), (u * (c + 0.07), v * h, y), (u * (h - 0.05), v * h, y), (u * h, v * (h - 0.05), y), (u * h, v * (c + 0.07), y), (u * (h - 0.02), v * (c + 0.02 + e(2)), y), (u * (h - 0.13), v * (c + e(3)), y)])
            for j in range(N):
                for i in range(7):
                    q = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]]; m = [sum(p[z] for p in q) / 4 for z in range(3)]; h = half(m[2]) - 0.2
                    o = {0: (-u, v, 0), 1: (-u * 0.8, v, 0), 2: (0, v, 0.07), 3: (u, v, 0.07), 4: (u, 0, 0.07), 5: (u, -v * 0.8, 0), 6: (u, -v, 0)}[i]
                    quad(k, 'stone', q, shade(GRAN[(int(2 + u) + j // 4) % 4], (0.86 if i in (0, 1, 5, 6) else 1.0) + 0.1 * (rnd('rb', u, v, i, j) - 0.5)), o)                                                                 # noqa: F405
    bar(k, -0.8, 0.8, -0.8, 0.8, 3.38, 3.76, GRAN[2], 0.02, 'stone'); bar(k, -0.55, 0.55, -0.48, 0.48, 3.76, 3.94, GRAN[0], 0.02, 'stone')
    F.cast(k, 'stone', [(0xa8a29d, cloaked)], 2200, lambda p: (p[0], p[1], 3.92 + p[2] * 1.03), 0.022, ((-0.56, -0.42, 0.0), (0.56, 0.46, 2.16)))
    lean = (H0 - H1) / (Y1 - Y0); F.cast(k, 'stone', [(0xa59f9b, carved)], 1500, lambda p: (p[0] * 1.2, half(0.86 + p[2] * 1.2) - 0.14 + p[1] * 0.9, 0.86 + p[2] * 1.2), 0.018, ((-0.4, -0.02, -0.05), (0.4, 0.3, 1.92)))
    f = Face((-half(0.72) + 0.3, half(0.72) - 0.02), (half(0.72) - 0.3, half(0.72) - 0.02)); f.block(k, 'stone', 0.03, f.len - 0.03, -0.12, 0.0, 0.62, 0.84, GRAN[1])


PARKED = [*(island(i) for i in range(6)), unit('gaps', MAP, gaps, (4.5, -10.0, 0.1), (-3, 13, -28, 2)), unit('ways', WAY, ways, (2.5, 0, 2.4), (-1, 6, -2, 2)), unit('big', BIG, big, (1.85, 0, 2.2), (-1, 5, -2, 2)),
          unit('named', NAME, named, (0.4, 0, 3.0), (-1, 2, -1, 1)), unit('postsa', MAP, markers([(-8407, 14342), (-8407.6, 14334), (-8408.4, 14325)]), (-2.7, 98.5, 0.5), (-5, 0, 88, 109)),
          unit('postsb', MAP, markers([(-8409.2, 14316), (-8409.8, 14306), (-8409.8, 14296)]), (-4.6, 71, 0.5), (-7, -2, 59, 83)),
          hung('lampa', (-8394.97, 14197.2), (-8378.71, 14180.06)), hung('lampb', (-8402.22, 14228.03), (-8414.6, 14216.8)), hung('lampc', (-8378.35, 14215.7)), hung('lampd', (-8354.27, 14175.55), (-8370.0, 14168.7)),
          hung('lampe', (-8409.95, 14260.1)), hung('lampf', (-8412.06, 14293.58)), hung('lampg', (-8435.7, 14217.5), (-8455.4, 14217.8)),
          unit('monument', STONE, monument, (0, 0, 2.6), (-4, 4, -4, 4))]

FILES = {'park': PARKED}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
