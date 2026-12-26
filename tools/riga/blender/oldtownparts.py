"""What hangs on the walls of Riga's Old Town, made once in Blender with its contact shade baked (26 Dec 2026, Martin, of twenty ideas for the city: "hanging iron signs,
small neon", "window boxes, geraniums", "open gateways into lit courtyards"): sixteen iron signs on scrolled brackets, nine small neons, four window boxes, and a gateway's
stone arch with its low iron gate and its lantern. A kit, not a model a house: src/world/riga/oldtown.js sets copies near the car where tools/riga/oldtown.py says.

    /path/to/python-with-bpy tools/riga/blender/oldtownparts.py      (bpy==5.3.1, a minute), then node tools/tartu/partsfar.mjs public/data/riga/bake/oldtown

A unit's frame as in tools/tartu/blender/houseparts.py: u along the wall from the thing's middle, v out of the wall, y up. A sign's y 0 is its arm, a neon's its middle, a window
box's the sill it stands under, a gateway's the ground. PAINT takes the copy's own colour; NEON too, and shines in it. What the signs show is what a trade has always hung
out (a pretzel, a boot, a key, a mug); no word on them, and the neon says only BARS, KAFE, VINS and ALUS: no firm's name.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tartu', 'blender'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'fin', 'blender'))
from build import lathe                                                                                            # noqa: E402
from houseparts import PAINT, bake_units, tube                                                                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake')
IRON, GOLD, CREAM, NIGHT, LAMP = 0x2b2a31, 0xd9a94a, 0xefe4d0, 0x221d2b, 0xfff0cf
NEON = 0x01fe01                                                  # (a tube of light in the copy's colour: 100 for the last figure of its colour, src/world/partkit.js `neon`)
AT = 0.56                                                        # m from the wall to a sign's middle


# ------------------------------------------------------------------------------------------- iron and what hangs on it
def circle(cv, cy, r, a0, a1, n, u=0.0):
    return [(u, cv + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def scroll(cv, cy, r, a0, turns, n, u=0.0):
    """A volute that closes in."""
    return [(u, cv + r * (1 - 0.72 * i / n) * math.cos(math.radians(a0 + 360 * turns * i / n)), cy + r * (1 - 0.72 * i / n) * math.sin(math.radians(a0 + 360 * turns * i / n))) for i in range(n + 1)]


def bracket(k, form=0, reach=1.0, hooks=(0.36, 0.76), drop=0.1):
    """A smith's bracket: a plate on the wall, an arm, its scrolls, two hooks the sign hangs from."""
    k.box('metal', -0.035, 0.035, 0, 0.016, -0.42, 0.3, IRON)
    for y in (-0.4, 0.28): lathe(k, 'metal', 0, 0.02, [(0.0001, y - 0.018), (0.022, y), (0.0001, y + 0.018)], 6, GOLD)
    tube(k, 'metal', [(0, 0.0, 0.0), (0, reach * 0.5, 0.012), (0, reach, 0.0)], 0.014, 5, IRON)
    lathe(k, 'metal', 0, reach, [(0.0001, -0.05), (0.028, -0.01), (0.022, 0.03), (0.0001, 0.075)], 6, GOLD)
    if form == 0:                                                 # (an S under the arm, a small one over it)
        tube(k, 'metal', [(0, 0.012, -0.38)] + [(0, 0.03 + 0.3 * (1 - math.cos(t * math.pi / 2)), -0.38 + 0.36 * math.sin(t * math.pi / 2)) for t in (0.25, 0.5, 0.75, 1.0)], 0.011, 5, IRON)
        tube(k, 'metal', scroll(0.12, 0.115, 0.1, -90, 1.15, 14), 0.0095, 4, IRON)
        tube(k, 'metal', scroll(0.34, 0.085, 0.072, -90, -1.15, 12), 0.0085, 4, IRON)
    elif form == 1:                                               # (a hoop with a leaf)
        tube(k, 'metal', [(0, 0.012, 0.26), (0, 0.2, 0.25), (0, 0.45, 0.16), (0, 0.7, 0.015)], 0.011, 5, IRON)
        tube(k, 'metal', scroll(0.2, 0.105, 0.085, 90, 1.2, 14), 0.009, 4, IRON)
        for a, b in ((0.5, 0.17), (0.6, 0.12)): leaf(k, 0, a, b, 0.09, 40, GOLD)
    else:                                                         # (a plain stay, as a workshop's)
        tube(k, 'metal', [(0, 0.012, -0.36), (0, reach * 0.62, -0.01)], 0.011, 5, IRON)
        tube(k, 'metal', scroll(reach * 0.36, -0.1, 0.06, 45, 1.1, 10), 0.008, 4, IRON)
    for v in hooks: tube(k, 'metal', circle(v, -drop * 0.42, drop * 0.42, 90, 420, 7), 0.006, 4, IRON)


def leaf(k, u, v, y, l, deg, col):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    P = lambda a, b: (u, v + a * c - b * s, y + a * s + b * c)
    q = [P(0, 0), P(l * 0.5, l * 0.24), P(l, 0), P(l * 0.5, -l * 0.24)]
    for sg in (-1, 1): k.poly('metal', [[(p[0] + sg * 0.004, p[1], p[2]) for p in q]], col, (sg, 0, 0))


def plate(k, pts, t, col, kind='wall', rim=None, cv=0.0, cy=0.0, s=1.0, edge=None):
    """A flat iron cut-out in the plane of the bracket (points v, y), t thick; with a rim: a narrower one in another colour stands proud of it."""
    P = [(cv + v * s, cy + y * s) for v, y in pts]
    for sg in (-1, 1): k.poly(kind, [[(sg * t / 2, v, y) for v, y in P]], col, (sg, 0, 0))
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    for (v0, y0), (v1, y1) in zip(P, P[1:] + P[:1]):
        n = (0, (y1 - y0) * (1 if area > 0 else -1), -(v1 - v0) * (1 if area > 0 else -1))
        k.poly(kind, [[(-t / 2, v0, y0), (t / 2, v0, y0), (t / 2, v1, y1), (-t / 2, v1, y1)]], edge or col, n)


def dot(k, v, y, r, col, u=0.02, n=8):
    for sg in (-1, 1): k.poly('wall', [[(sg * u, v + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]], col, (sg, 0, 0))


def ball(k, u, v, y, r, col, n=7, kind='wall', flat=1.0):
    lathe(k, kind, u, v, [(0.0001, y - r * flat), (r * 0.8, y - r * 0.6 * flat), (r, y), (r * 0.8, y + r * 0.6 * flat), (0.0001, y + r * flat)], n, col)


def disc(k, r, col, rim=GOLD, cy=-0.45, t=0.03, n=18):
    ring = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    plate(k, ring, t, col, cv=AT, cy=cy)
    tube(k, 'metal', circle(AT, cy, r, 0, 360, n), 0.017, 5, rim)


def mug(k):
    bracket(k, 0)
    y = -0.62
    lathe(k, 'wall', 0, AT, [(0.13, y), (0.15, y + 0.02), (0.15, y + 0.05), (0.135, y + 0.07), (0.135, y + 0.36), (0.148, y + 0.38)], 10, 0xe0a13c)
    for q in range(5):
        a = 2 * math.pi * q / 5
        ball(k, 0.075 * math.cos(a), AT + 0.075 * math.sin(a), y + 0.41, 0.075, 0xf7f0e2, 6, flat=0.75)
    ball(k, 0, AT, y + 0.45, 0.08, 0xfdf8ee, 6, flat=0.8)
    lathe(k, 'wall', 0, AT + 0.142, [(0.03, y + 0.25), (0.03, y + 0.16), (0.0001, y + 0.13)], 5, 0xf7f0e2)
    tube(k, 'metal', [(0, AT + 0.13, y + 0.32), (0, AT + 0.24, y + 0.32), (0, AT + 0.27, y + 0.2), (0, AT + 0.23, y + 0.09), (0, AT + 0.13, y + 0.08)], 0.019, 5, 0xc98a2e)
    for q in (y + 0.12, y + 0.31): lathe(k, 'metal', 0, AT, [(0.139, q - 0.012), (0.144, q), (0.139, q + 0.012)], 10, GOLD)


def pretzel(k):
    bracket(k, 1)
    n, y = 30, -0.47
    P = []
    for i in range(n + 1):
        t = i / n * 2 * math.pi
        v = 0.235 * math.sin(t) * (1.0 + 0.12 * math.cos(2 * t)) if False else 0.0
        P.append(t)
    # (one rope: from the left foot over the right lobe, through the middle, the left lobe, down to the right foot)
    pts = [(-0.13, -0.17), (-0.04, -0.07), (0.04, 0.01), (0.13, 0.12), (0.2, 0.17), (0.255, 0.1), (0.24, -0.04), (0.15, -0.16), (0.0, -0.215), (-0.15, -0.16), (-0.24, -0.04), (-0.255, 0.1), (-0.2, 0.17), (-0.13, 0.12), (-0.04, 0.01), (0.04, -0.07), (0.13, -0.17)]
    fine = []
    for a, b, c, d in zip([pts[0]] + pts[:-2], pts[:-1], pts[1:], pts[2:] + [pts[-1]]):
        for t in (0, 1 / 3, 2 / 3):
            f = lambda p0, p1, p2, p3: 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
            fine.append((f(a[0], b[0], c[0], d[0]), f(a[1], b[1], c[1], d[1])))
    m = len(fine)
    tube(k, 'wall', [((0.028 if i < m * 0.22 else -0.028 if i > m * 0.78 else 0.0), AT + v, y + q) for i, (v, q) in enumerate(fine)], 0.036, 6, 0xc98a3e)
    r = random.Random(3)
    for i in range(4, m - 4, 3):
        v, q = fine[i]
        for sg in (-1, 1): k.box('slats', sg * 0.03, sg * 0.046, AT + v - 0.009, AT + v + 0.009, y + q + r.uniform(-0.015, 0.01), y + q + r.uniform(0.01, 0.02), 0xfaf3e6)


def key(k):
    bracket(k, 2)
    y = -0.5
    tube(k, 'metal', circle(AT - 0.19, y, 0.1, 0, 360, 14), 0.022, 6, GOLD)
    tube(k, 'metal', circle(AT - 0.19, y, 0.042, 0, 360, 9), 0.012, 5, GOLD)
    tube(k, 'metal', [(0, AT - 0.09, y), (0, AT + 0.31, y)], 0.022, 7, GOLD)
    for v in (-0.06, 0.02): lathe_v(k, AT + v, y, 0.036, 0.018, GOLD)
    plate(k, [(0, 0), (0.14, 0), (0.14, -0.13), (0.1, -0.13), (0.1, -0.07), (0.075, -0.07), (0.075, -0.13), (0.03, -0.13), (0.03, -0.09), (0, -0.09)], 0.026, GOLD, 'metal', cv=AT + 0.15, cy=y - 0.01)
    for v in (0.36, 0.76): tube(k, 'metal', [(0, v, -0.08), (0, v, y + (0.115 if v < 0.5 else 0.02))], 0.005, 4, IRON)


def lathe_v(k, v, y, r, w, col, n=8):
    ring = lambda q, a: (r * q * math.cos(a), v, y + r * q * math.sin(a))
    V, F, O = [], [], []
    for j, (q, d) in enumerate(((0.6, -w), (1, -w * 0.5), (1, w * 0.5), (0.6, w))):
        for i in range(n):
            a = 2 * math.pi * i / n
            V.append((r * q * math.cos(a), v + d, y + r * q * math.sin(a)))
    for j in range(3):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); O.append((math.cos(a), (-0.5, 0, 0.5)[j], math.sin(a)))
    k.parts['metal'].append(('smooth', (V, F, O), col))


CAT = [(-0.26, -0.2), (-0.17, -0.2), (-0.15, -0.06), (-0.08, 0.0), (0.05, 0.0), (0.09, -0.06), (0.09, -0.2), (0.17, -0.2), (0.17, 0.02), (0.22, 0.08), (0.27, 0.08), (0.3, 0.12), (0.27, 0.18), (0.27, 0.25), (0.23, 0.21), (0.19, 0.21),
       (0.14, 0.25), (0.14, 0.17), (0.09, 0.15), (0.0, 0.19), (-0.1, 0.17), (-0.2, 0.09), (-0.24, 0.17), (-0.22, 0.29), (-0.27, 0.33), (-0.31, 0.24), (-0.3, 0.1), (-0.25, 0.0), (-0.24, -0.08)]


def cat(k):
    bracket(k, 0, hooks=(0.4, 0.78))
    plate(k, CAT, 0.024, 0x1e1c24, 'metal', cv=AT + 0.01, cy=-0.52, s=1.12)
    for v in (0.225, 0.262): dot(k, AT + 0.01 + v * 1.12, -0.52 + 0.16 * 1.12, 0.014, 0xf5c84c, 0.0135, 6)
    tube(k, 'metal', [(0, 0.2, -0.752), (0, 0.98, -0.752)], 0.011, 5, GOLD)
    for v in (0.4, 0.78): tube(k, 'metal', [(0, v, -0.08), (0, v, -0.33)], 0.005, 4, IRON)


BOOT = [(-0.17, 0.26), (0.03, 0.29), (0.04, 0.03), (0.09, -0.04), (0.2, -0.08), (0.255, -0.13), (0.26, -0.2), (0.0, -0.2), (-0.02, -0.17), (-0.05, -0.17), (-0.06, -0.24), (-0.17, -0.24), (-0.175, -0.1), (-0.14, 0.02)]


def boot(k):
    bracket(k, 1)
    plate(k, BOOT, 0.07, 0x8d5534, cv=AT, cy=-0.42, s=1.05)
    plate(k, [(-0.185, 0.24), (0.045, 0.272), (0.045, 0.2), (-0.18, 0.16)], 0.082, 0xb77a4c, cv=AT, cy=-0.42, s=1.05)
    plate(k, [(-0.065, -0.205), (-0.065, -0.25), (-0.18, -0.25), (-0.18, -0.205)], 0.08, 0x3a2620, cv=AT, cy=-0.42, s=1.05)
    plate(k, [(0.27, -0.185), (0.27, -0.21), (-0.01, -0.21), (-0.01, -0.185)], 0.08, 0x3a2620, cv=AT, cy=-0.42, s=1.05)
    for sg in (-1, 1): k.poly('metal', [[(sg * 0.038, AT + 0.05, -0.42 - 0.02), (sg * 0.038, AT + 0.12, -0.42 - 0.05), (sg * 0.038, AT + 0.1, -0.42 - 0.1), (sg * 0.038, AT + 0.03, -0.42 - 0.07)]], GOLD, (sg, 0, 0))


FISH = [(-0.33, 0.13), (-0.24, 0.03), (-0.13, 0.09), (0.0, 0.135), (0.13, 0.12), (0.25, 0.06), (0.33, 0.0), (0.27, -0.06), (0.13, -0.12), (0.0, -0.13), (-0.13, -0.09), (-0.24, -0.03), (-0.33, -0.13), (-0.29, 0.0)]


def fish(k):
    bracket(k, 0)
    y = -0.42
    plate(k, FISH, 0.03, 0x7fa3b8, cv=AT, cy=y)
    plate(k, [(-0.08, 0.1), (0.1, 0.125), (0.02, 0.2), (-0.1, 0.19)], 0.024, GOLD, 'metal', cv=AT, cy=y); plate(k, [(-0.02, -0.12), (0.09, -0.12), (0.0, -0.19)], 0.024, GOLD, 'metal', cv=AT, cy=y)
    dot(k, AT + 0.24, y + 0.025, 0.02, 0xf5ead0, 0.017); dot(k, AT + 0.243, y + 0.025, 0.01, 0x1c1a20, 0.0185, 6)
    for i in range(4):
        for j in range(3): dot(k, AT - 0.12 + i * 0.075 + (j % 2) * 0.037, y - 0.05 + j * 0.05, 0.021, (0x9fc0cf, 0x6b8fa6, 0xb7d1da)[(i + j) % 3], 0.017, 5)
    tube(k, 'metal', [(0, AT + 0.19, y + 0.09), (0, AT + 0.165, y), (0, AT + 0.19, y - 0.085)], 0.018, 4, 0x5d7f95)


def grapes(k):
    bracket(k, 1)
    r = random.Random(5)
    y = -0.27
    for j, n in enumerate((4, 5, 4, 3, 2, 1)):
        for i in range(n):
            a = 2 * math.pi * i / n + j
            q = 0.02 + 0.034 * (n - 1) * 0.72
            ball(k, q * math.cos(a) * 0.8, AT + q * math.sin(a), y - j * 0.07 + r.uniform(-0.01, 0.01), 0.056, (0x6d3f7e, 0x7f4c90, 0x593269)[(i + j) % 3], 6)
    for a, l in ((25, 0.19), (155, 0.19), (80, 0.14)): leaf(k, 0.0, AT, y + 0.06, l, a, 0x6f9152)
    tube(k, 'metal', [(0, AT, y), (0, AT, -0.02)], 0.01, 4, 0x6d5138)
    tube(k, 'metal', scroll(AT + 0.17, y - 0.03, 0.06, 120, -1.3, 10), 0.006, 4, 0x6f9152)


def cup(k):
    bracket(k, 2)
    y = -0.62
    lathe(k, 'wall', 0, AT, [(0.0001, y), (0.1, y + 0.004), (0.2, y + 0.03), (0.205, y + 0.042), (0.0001, y + 0.03)], 14, CREAM)
    lathe(k, 'wall', 0, AT, [(0.07, y + 0.03), (0.1, y + 0.06), (0.145, y + 0.14), (0.155, y + 0.22), (0.145, y + 0.222), (0.0001, y + 0.205)], 14, CREAM)
    lathe(k, 'wall', 0, AT, [(0.138, y + 0.212), (0.0001, y + 0.214)], 12, 0x5b3a2a)
    lathe(k, 'wall', 0, AT, [(0.1525, y + 0.17), (0.158, y + 0.19), (0.158, y + 0.205)], 14, 0xb9566a)
    tube(k, 'wall', [(0, AT + 0.14, y + 0.19), (0, AT + 0.22, y + 0.18), (0, AT + 0.22, y + 0.1), (0, AT + 0.13, y + 0.09)], 0.014, 5, CREAM)
    for v in (-0.05, 0.05): tube(k, 'metal', [(0, AT + v + 0.025 * math.sin(t * 5.2), y + 0.26 + t * 0.2) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)], 0.0085, 4, 0xf7f2ea)
    for v in (0.36, 0.76): tube(k, 'metal', [(0, v, -0.08), (0, v, y + 0.035)], 0.005, 4, IRON)


def book(k):
    bracket(k, 0)
    y = -0.6
    for sg in (-1, 1):                                            # (open towards both ends of the street: two leaves a side)
        P = lambda u, v, q: (sg * u, AT + v, y + q)
        for s in (-1, 1):
            k.poly('wall', [[P(0.012, 0, 0), P(0.055, s * 0.21, 0.01), P(0.055, s * 0.21, 0.3), P(0.012, 0, 0.29)]], 0xf4ead6, (sg, -s * 0.2, 0))
            k.poly('wall', [[P(0.0, 0, -0.02), P(0.045, s * 0.23, -0.01), P(0.045, s * 0.23, 0.32), P(0.0, 0, 0.31)]], 0x7a2f3c, (-sg, 0, 0))
            for i in range(6): k.poly('slats', [[P(0.0165 + 0.006, s * 0.03, 0.245 - i * 0.038), P(0.047 + 0.006, s * 0.18, 0.252 - i * 0.038), P(0.047 + 0.006, s * 0.18, 0.243 - i * 0.038), P(0.0165 + 0.006, s * 0.03, 0.236 - i * 0.038)]], 0x8d7a68, (sg, 0, 0))
        k.poly('wall', [[P(0.03, 0.03, 0.31), P(0.03, 0.055, 0.31), P(0.03, 0.055, -0.09), P(0.03, 0.0425, -0.07), P(0.03, 0.03, -0.09)]], 0xc8453c, (sg, 0, 0))
    k.box('wall', -0.05, 0.05, AT - 0.235, AT + 0.235, y - 0.03, y - 0.01, 0x7a2f3c)
    for v in (0.36, 0.76): tube(k, 'metal', [(0, v, -0.08), (0, v, y + 0.31)], 0.005, 4, IRON)


ROOSTER = [(-0.3, 0.12), (-0.25, 0.24), (-0.16, 0.27), (-0.12, 0.18), (-0.1, 0.08), (0.0, 0.05), (0.07, 0.1), (0.09, 0.2), (0.14, 0.25), (0.2, 0.22), (0.21, 0.18), (0.27, 0.155), (0.21, 0.14), (0.2, 0.06), (0.17, -0.05), (0.09, -0.13), (0.05, -0.15),
           (0.05, -0.25), (0.1, -0.27), (-0.01, -0.27), (0.02, -0.25), (0.02, -0.155), (-0.07, -0.13), (-0.16, -0.06), (-0.21, 0.02), (-0.28, 0.0)]


def rooster(k):
    bracket(k, 1)
    y = -0.46
    plate(k, ROOSTER, 0.026, 0xcf7a35, cv=AT, cy=y, s=1.05)
    plate(k, [(0.1, 0.22), (0.105, 0.29), (0.135, 0.265), (0.15, 0.3), (0.17, 0.262), (0.2, 0.28), (0.195, 0.215)], 0.03, 0xc53a35, cv=AT, cy=y, s=1.05)
    plate(k, [(0.19, 0.14), (0.225, 0.13), (0.215, 0.07), (0.19, 0.09)], 0.03, 0xc53a35, cv=AT, cy=y, s=1.05)
    plate(k, [(-0.1, 0.02), (0.06, 0.02), (0.05, -0.05), (-0.04, -0.09), (-0.12, -0.05)], 0.032, GOLD, cv=AT, cy=y, s=1.05)
    plate(k, [(-0.29, 0.11), (-0.245, 0.21), (-0.17, 0.235), (-0.21, 0.13), (-0.24, 0.03)], 0.032, 0x5b7f6a, cv=AT, cy=y, s=1.05)
    dot(k, AT + 0.165 * 1.05, y + 0.195 * 1.05, 0.011, 0x1c1a20, 0.016, 6)
    tube(k, 'metal', [(0, 0.24, y - 0.29), (0, 0.9, y - 0.29)], 0.011, 5, IRON)
    for v in (0.3, 0.86): tube(k, 'metal', [(0, v if v > 0.5 else 0.3, -0.02), (0, v, y - 0.29)], 0.006, 4, IRON)


def ship(k):
    """A Hanseatic cog under one square sail."""
    bracket(k, 0)
    y = -0.6
    plate(k, [(-0.27, 0.1), (-0.27, 0.03), (-0.2, -0.05), (-0.1, -0.09), (0.12, -0.09), (0.22, -0.04), (0.29, 0.07), (0.31, 0.13), (0.2, 0.05), (-0.16, 0.04), (-0.18, 0.1)], 0.05, 0x7d5337, cv=AT, cy=y)
    plate(k, [(-0.24, 0.015), (0.245, 0.02), (0.23, 0.0), (-0.22, -0.005)], 0.056, GOLD, 'metal', cv=AT, cy=y)
    tube(k, 'metal', [(0, AT, y), (0, AT, y + 0.42)], 0.01, 5, 0x6b4a34)
    for sg in (-1, 1):
        q = [(sg * 0.02, AT - 0.17, y + 0.34), (sg * 0.02, AT + 0.17, y + 0.34), (sg * 0.055, AT + 0.18, y + 0.2), (sg * 0.03, AT + 0.15, y + 0.09), (sg * 0.03, AT - 0.15, y + 0.09), (sg * 0.055, AT - 0.18, y + 0.2)]
        k.poly('wall', [[q[0], q[1], q[2], q[5]], [q[5], q[2], q[3], q[4]]], CREAM, (sg, 0, 0))
        c = lambda v0, v1, y0, y1: k.poly('wall', [[(sg * 0.058, AT + v0, y + y0), (sg * 0.058, AT + v1, y + y0), (sg * 0.058, AT + v1, y + y1), (sg * 0.058, AT + v0, y + y1)]], 0xb8433f, (sg, 0, 0))
        c(-0.02, 0.02, 0.12, 0.31); c(-0.09, 0.09, 0.2, 0.235)
    plate(k, [(0, 0.36), (0.13, 0.4), (0, 0.44)], 0.012, 0xb8433f, cv=AT, cy=y)
    for i in range(3): tube(k, 'metal', [(0, AT - 0.27 + 0.19 * i + 0.19 * t, y - 0.125 + 0.022 * math.sin(t * math.pi)) for t in (0, 0.25, 0.5, 0.75, 1)], 0.009, 4, 0x6f9fc0)


def sun(k):
    bracket(k, 2)
    y = -0.44
    n = 16
    plate(k, [((0.29 if i % 2 == 0 else 0.185) * math.cos(math.pi * i / n + 0.02), (0.29 if i % 2 == 0 else 0.185) * math.sin(math.pi * i / n + 0.02)) for i in range(2 * n)], 0.018, GOLD, 'metal', cv=AT, cy=y)
    lathe_v2(k, AT, y, 0.16, 0xf0c765)
    for sg in (-1, 1):
        for v in (-0.055, 0.055): k.poly('wall', [[(sg * 0.045, AT + v - 0.022, y + 0.035), (sg * 0.045, AT + v, y + 0.052), (sg * 0.045, AT + v + 0.022, y + 0.035), (sg * 0.045, AT + v, y + 0.024)]], 0x5b3a20, (sg, 0, 0))
        k.poly('wall', [[(sg * 0.044, AT - 0.055, y - 0.05), (sg * 0.044, AT, y - 0.075), (sg * 0.044, AT + 0.055, y - 0.05), (sg * 0.044, AT, y - 0.092)]], 0x8d4a2c, (sg, 0, 0))


def lathe_v2(k, v, y, r, col, n=14):
    """A face that swells to both sides."""
    for sg in (-1, 1):
        V, F, O = [(sg * 0.046, v, y)], [], []
        for q, d in ((0.62, 0.04), (1.0, 0.012)):
            for i in range(n):
                a = 2 * math.pi * i / n
                V.append((sg * d, v + r * q * math.cos(a), y + r * q * math.sin(a)))
        for i in range(n):
            j = (i + 1) % n
            F.append((0, 1 + i, 1 + j)); O.append((sg, 0, 0)); F.append((1 + i, 1 + n + i, 1 + n + j, 1 + j)); O.append((sg, 0.2 * math.cos(2 * math.pi * i / n), 0.2 * math.sin(2 * math.pi * i / n)))
        k.parts['wall'].append(('smooth', (V, F, O), col))


def mortar(k):
    bracket(k, 0)
    y = -0.66
    lathe(k, 'metal', 0, AT, [(0.0001, y), (0.12, y), (0.12, y + 0.025), (0.06, y + 0.05), (0.06, y + 0.075), (0.13, y + 0.14), (0.17, y + 0.27), (0.182, y + 0.285), (0.165, y + 0.295), (0.12, y + 0.18), (0.0001, y + 0.16)], 14, GOLD)
    lathe(k, 'metal', 0, AT, [(0.143, y + 0.165), (0.158, y + 0.175), (0.158, y + 0.19)], 14, 0x7e9f86)
    tube(k, 'metal', [(0.02, AT - 0.05, y + 0.18), (0.0, AT + 0.11, y + 0.42)], 0.02, 6, 0xc5923a)
    ball(k, 0, AT + 0.118, y + 0.432, 0.033, 0xc5923a, 7, 'metal')
    tube(k, 'metal', [(0, AT, -0.02), (0, AT, y + 0.29)], 0.006, 4, IRON)


def clock(k):
    bracket(k, 0, reach=0.98)
    y = -0.44
    disc(k, 0.25, 0xf6efdf, IRON, y, 0.09, 20)
    tube(k, 'metal', circle(AT, y, 0.272, 0, 360, 20), 0.012, 5, GOLD)
    for sg in (-1, 1):
        for i in range(12):
            a = math.pi * i / 6
            c, s = math.cos(a), math.sin(a)
            r0, r1, w = (0.17 if i % 3 == 0 else 0.19), 0.222, (0.011 if i % 3 == 0 else 0.006)
            k.poly('wall', [[(sg * 0.048, AT + c * r0 - s * w, y + s * r0 + c * w), (sg * 0.048, AT + c * r1 - s * w, y + s * r1 + c * w), (sg * 0.048, AT + c * r1 + s * w, y + s * r1 - c * w), (sg * 0.048, AT + c * r0 + s * w, y + s * r0 - c * w)]], 0x2a2830, (sg, 0, 0))
        for a, l, w in ((62, 0.12, 0.011), (-40 if sg > 0 else 220, 0.185, 0.0075)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.poly('wall', [[(sg * 0.05, AT - s * w - c * 0.03, y + c * w - s * 0.03), (sg * 0.05, AT + c * l, y + s * l), (sg * 0.05, AT + s * w - c * 0.03, y - c * w - s * 0.03)]], 0x2a2830, (sg, 0, 0))


def lampsign(k):
    """A hexagonal lantern with amber panes instead of a picture."""
    bracket(k, 1)
    y0, y1 = -0.72, -0.3
    for i in range(6):
        a, b = math.pi * i / 3, math.pi * (i + 1) / 3
        P = lambda r, q, y: (r * math.cos(q), AT + r * math.sin(q), y)
        k.poly('slats', [[P(0.115, a, y0), P(0.115, b, y0), P(0.165, b, y1), P(0.165, a, y1)]], LAMP, (math.cos((a + b) / 2), math.sin((a + b) / 2), -0.1))
        tube(k, 'metal', [P(0.118, a, y0), P(0.169, a, y1)], 0.009, 4, IRON)
    lathe(k, 'metal', 0, AT, [(0.0001, y0 - 0.07), (0.03, y0 - 0.045), (0.02, y0 - 0.02), (0.125, y0 - 0.006), (0.128, y0 + 0.008)], 6, IRON)
    lathe(k, 'metal', 0, AT, [(0.2, y1 - 0.012), (0.2, y1 + 0.006), (0.09, y1 + 0.13), (0.05, y1 + 0.15), (0.06, y1 + 0.18), (0.0001, y1 + 0.25)], 6, IRON)


# ------------------------------------------------------------------------------------------- neon
def board(k, w, h, r=0.05):
    P = []
    for cx, cy, a in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
        P += [(cx + r * math.cos(math.radians(a + q)), cy + r * math.sin(math.radians(a + q))) for q in (0, 45, 90)]
    k.poly('wall', [[(u, 0.075, y) for u, y in P]], NIGHT, (0, 1, 0))
    for (u0, y0), (u1, y1) in zip(P, P[1:] + P[:1]): k.poly('wall', [[(u0, 0.045, y0), (u1, 0.045, y1), (u1, 0.075, y1), (u0, 0.075, y0)]], NIGHT, (y1 - y0, 0, -(u1 - u0)))
    for u in (-w * 0.7, w * 0.7): k.box('metal', u - 0.02, u + 0.02, 0, 0.05, -0.03, 0.03, IRON)


def glow(k, path, r=0.0125, col=NEON, close=False):
    P = [(u, 0.105, y) for u, y in path]
    tube(k, 'slats', P + ([P[0], P[1]] if close else []), r, 5, col)


arc_ = lambda cu, cy, ru, ry, a0, a1, n: [(cu + ru * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
LETTERS = {                                                      # (single strokes in a box 0.62 wide and 1 high)
    'A': [[(0, 0), (0.31, 1), (0.62, 0)], [(0.12, 0.36), (0.5, 0.36)]], 'B': [[(0, 0), (0, 1)], [(0, 1)] + arc_(0.28, 0.76, 0.24, 0.24, 90, -90, 6) + [(0, 0.52)], [(0.28, 0.52)] + arc_(0.3, 0.26, 0.28, 0.26, 90, -90, 6) + [(0, 0)]],
    'R': [[(0, 0), (0, 1)], [(0, 1)] + arc_(0.3, 0.74, 0.27, 0.26, 90, -90, 6) + [(0, 0.48)], [(0.26, 0.48), (0.6, 0)]], 'S': [arc_(0.31, 0.75, 0.27, 0.25, 40, 230, 7) + arc_(0.31, 0.26, 0.28, 0.26, 60, -140, 7)],
    'K': [[(0, 0), (0, 1)], [(0.56, 1), (0.03, 0.46), (0.6, 0)]], 'F': [[(0, 0), (0, 1), (0.55, 1)], [(0, 0.53), (0.44, 0.53)]], 'E': [[(0.56, 1), (0, 1), (0, 0), (0.58, 0)], [(0, 0.53), (0.46, 0.53)]],
    'V': [[(0, 1), (0.31, 0), (0.62, 1)]], 'I': [[(0.1, 0), (0.1, 1)]], 'N': [[(0, 0), (0, 1), (0.58, 0), (0.58, 1)]], 'L': [[(0, 1), (0, 0), (0.52, 0)]], 'U': [[(0, 1), (0, 0.3)] + arc_(0.3, 0.28, 0.3, 0.28, 180, 360, 7) + [(0.6, 1)]],
}
WIDE = {'I': 0.2, 'L': 0.56, 'F': 0.58, 'E': 0.6}


def word(text, long=()):
    def f(k):
        h, gap = 0.27, 0.17
        ws = [WIDE.get(c, 0.62) for c in text]
        W = (sum(ws) + gap * (len(ws) - 1)) * h
        board(k, W / 2 + 0.1, h / 2 + 0.115)
        u = -W / 2
        for i, c in enumerate(text):
            for s in LETTERS[c]: glow(k, [(u + a * h, (b - 0.5) * h - 0.015) for a, b in s])
            if i in long: glow(k, [(u + 0.02 + (0 if c != 'I' else -0.03), h * 0.62), (u + ws[i] * h - 0.02 + (0 if c != 'I' else 0.03), h * 0.62)], 0.0095)
            u += (ws[i] + gap) * h
        glow(k, [(-W / 2, -h / 2 - 0.062), (W / 2, -h / 2 - 0.062)], 0.0085, 0xfff0cf)
    return f


def nGlass(k):
    board(k, 0.27, 0.34, 0.1)
    glow(k, [(-0.17, 0.2), (0.17, 0.2), (0.0, -0.02)], close=True); glow(k, [(0, -0.02), (0, -0.24)]); glow(k, [(-0.1, -0.245), (0.1, -0.245)])
    glow(k, [(-0.105, 0.125), (0.105, 0.125)], 0.008, 0xfff0cf); glow(k, [(0.03, 0.1), (0.15, 0.29)], 0.008, 0xfff0cf)


def nCup(k):
    board(k, 0.3, 0.3, 0.1)
    glow(k, [(-0.17, 0.02), (-0.15, -0.12), (-0.09, -0.17), (0.05, -0.17), (0.11, -0.12), (0.13, 0.02)], close=True); glow(k, arc_(0.13, -0.055, 0.075, 0.06, 80, -80, 6)); glow(k, [(-0.2, -0.225), (0.16, -0.225)])
    for u in (-0.09, -0.02, 0.05): glow(k, [(u + 0.018 * math.sin(t * 6.3), 0.07 + t * 0.15) for t in (0, 0.25, 0.5, 0.75, 1)], 0.008, 0xfff0cf)


def nMoon(k):
    board(k, 0.3, 0.3, 0.12)
    glow(k, arc_(-0.02, 0, 0.2, 0.2, 60, 300, 14) + arc_(0.065, 0, 0.15, 0.185, 290, 70, -1 * -10), close=True)
    s = [((0.085 if i % 2 == 0 else 0.034) * math.sin(math.pi * i / 5) + 0.13, (0.085 if i % 2 == 0 else 0.034) * math.cos(math.pi * i / 5) + 0.05) for i in range(10)]
    glow(k, s, 0.0085, 0xfff0cf, True)


def nHeart(k):
    board(k, 0.3, 0.29, 0.12)
    P = [(0.0115 * 16 * math.sin(t) ** 3, 0.0125 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.02) for t in [2 * math.pi * i / 26 for i in range(26)]]
    glow(k, P, close=True); glow(k, [(u * 0.62, y * 0.62 + 0.008) for u, y in P], 0.0085, 0xfff0cf, True)


def nNote(k):
    board(k, 0.27, 0.31, 0.1)
    for u in (-0.1, 0.1): glow(k, arc_(u - 0.035, -0.17, 0.05, 0.036, 0, 360, 9), close=True)
    glow(k, [(-0.085, -0.16), (-0.085, 0.16), (0.115, 0.21), (0.115, -0.16)]); glow(k, [(-0.085, 0.09), (0.115, 0.14)], 0.009, 0xfff0cf)


# ------------------------------------------------------------------------------------------- window boxes
def flowerbox(seed, blooms, leaves, hang=0.0, many=30, w=0.54):
    """A box of old boards on two iron arms under a window 1.1 m wide, full to the brim."""
    def f(k):
        r = random.Random(seed)
        k.box('wall', -w, w, 0.05, 0.25, -0.215, -0.03, PAINT); k.box('wall', -w - 0.012, w + 0.012, 0.038, 0.262, -0.045, -0.022, PAINT)
        for u in (-w * 0.72, w * 0.72): tube(k, 'metal', [(u, 0.0, -0.34), (u, 0.13, -0.27), (u, 0.262, -0.23), (u, 0.268, -0.11)], 0.008, 4, IRON)
        def sprig(u, v, y, s, c, out):
            t = r.random() * 3.1
            a, b = math.cos(t) * s, math.sin(t) * s
            k.poly('slats', [[(u - a, v - b, y - s * 0.35), (u + b * 0.6, v - a * 0.6, y + s * 0.2), (u + a, v + b, y - s * 0.25), (u - b * 0.6, v + a * 0.6, y + s * 0.1)]], c, out)
        for i in range(int(many * 1.35)):
            u, v = r.uniform(-w, w), r.uniform(0.05, 0.27)
            y = r.uniform(-0.02, 0.15) * (1 - abs(u / w) ** 4 * 0.4)
            if hang and i % 2: v, y = r.uniform(0.25, 0.31), r.uniform(-hang, 0.04)
            sprig(u, v, y, r.uniform(0.05, 0.085), leaves[i % len(leaves)], (r.uniform(-0.3, 0.3), 1, 0.7))
        for i in range(many):
            u, v = r.uniform(-w * 0.97, w * 0.97), r.uniform(0.12, 0.31)
            y = r.uniform(0.08, 0.235) - max(0, v - 0.24) * 1.2
            if hang and i % 2: v, y = r.uniform(0.28, 0.345), r.uniform(-hang * 0.9, 0.1)
            q = r.uniform(0.03, 0.046)
            c = blooms[int(r.random() ** 1.5 * len(blooms))]
            n = 5
            ring = [(u + q * math.cos(2 * math.pi * j / n + i), v + 0.35 * q, y + q * math.sin(2 * math.pi * j / n + i)) for j in range(n)]
            k.poly('slats', [[ring[j], ring[(j + 1) % n], (u, v + q * 0.85, y + q * 0.25)] for j in range(n)], c, (0, 1, 0.35))
    return f


GREEN, FRESH = (0x4f7a4a, 0x628f53, 0x3f6540, 0x6f9c5c), (0x6d9a58, 0x85ad66, 0x5a8a4e, 0x7fa262)


# ------------------------------------------------------------------------------------------- a gateway
HW, SPRING, RISE = 1.4, 2.0, 1.3                                 # half its width, where its arch begins, how much that rises: src/world/riga/oldtown.js looks in through the same shape


def gateway(k):
    """The stone arch round an open gateway: jambs of quoins, wedges, a keystone, two worn stones that kept the carts' hubs off."""
    e = lambda a, o: ((HW + o) * math.cos(a), SPRING + (RISE + o) * math.sin(a))
    y, i = -0.35, 0
    for s in (-1, 1):
        y, i = -0.35, 0
        while y < SPRING - 0.02:
            h = min(0.36, SPRING - y)
            w = 0.36 if i % 2 else 0.25
            k.box('wall', s * HW, s * (HW + w), -0.02, 0.085 if i % 2 else 0.075, y + 0.006, y + h - 0.006, PAINT)
            y += h; i += 1
        lathe(k, 'wall', s * (HW + 0.1), 0.2, [(0.17, -0.3), (0.165, 0.16), (0.13, 0.36), (0.06, 0.47), (0.0001, 0.5)], 9, 0x9a949c)
    n = 13
    for j in range(n):
        a, b = math.pi * (j + 0.018) / n, math.pi * (j + 0.982) / n
        o = 0.34 if j % 2 == 0 else 0.26
        mid, d = j == n // 2, 0.08 if j % 2 else 0.09
        if mid: o, d = 0.44, 0.15
        q = [e(a, 0), e((a + b) / 2, 0), e(b, 0), e(b, o), e((a + b) / 2, o), e(a, o)]
        k.poly('wall', [[(u, d, y) for u, y in q]], PAINT, (0, 1, 0))
        for (u0, y0), (u1, y1) in zip(q, q[1:] + q[:1]):
            m = ((u0 + u1) / 2 - sum(p[0] for p in q) / 6, 0, (y0 + y1) / 2 - sum(p[1] for p in q) / 6)
            k.poly('wall', [[(u0, -0.02, y0), (u1, -0.02, y1), (u1, d, y1), (u0, d, y0)]], PAINT, m)


def grille(k):
    """Its two low iron gates, shut: one looks in over them, and nobody drives in."""
    for s in (-1, 1):
        a, b = s * 0.03, s * (HW - 0.03)
        for y in (0.13, 0.86): k.box('metal', min(a, b), max(a, b), 0.0, 0.026, y - 0.017, y + 0.017, IRON)
        for u in (a, b): k.box('metal', u - 0.022, u + 0.022, -0.008, 0.034, 0.04, 1.2 if u == b else 1.08, IRON)
        lathe(k, 'metal', b, 0.013, [(0.0001, 1.17), (0.036, 1.21), (0.0001, 1.26)], 6, GOLD)
        n = 9
        for i in range(1, n):
            t = i / n
            u, top = a + (b - a) * t, 0.98 + 0.14 * t * t
            tube(k, 'metal', [(u, 0.013, 0.13), (u, 0.013, top)], 0.0115, 4, IRON)
            k.poly('metal', [[(u - 0.02, 0.013, top - 0.01), (u, 0.013, top + 0.075), (u + 0.02, 0.013, top - 0.01)]], GOLD, (0, 1, 0)); k.poly('metal', [[(u - 0.02, 0.012, top - 0.01), (u, 0.012, top + 0.075), (u + 0.02, 0.012, top - 0.01)]], GOLD, (0, -1, 0))
        for t in (0.25, 0.72):
            c = a + (b - a) * t
            tube(k, 'metal', [(c + 0.13 * math.cos(q), 0.03, 0.5 + 0.13 * math.sin(q)) for q in [2 * math.pi * i / 12 for i in range(13)]], 0.009, 4, IRON)


def archlamp(k):
    """The iron lantern on the keystone."""
    tube(k, 'metal', [(0, 0.02, 0.36), (0, 0.2, 0.42), (0, 0.38, 0.34), (0, 0.4, 0.24)], 0.014, 5, IRON)
    y0, y1, V = -0.12, 0.16, 0.4
    for i in range(6):
        a, b = math.pi * i / 3, math.pi * (i + 1) / 3
        P = lambda r, q, y: (r * math.cos(q), V + r * math.sin(q), y)
        k.poly('slats', [[P(0.075, a, y0), P(0.075, b, y0), P(0.12, b, y1), P(0.12, a, y1)]], LAMP, (math.cos((a + b) / 2), math.sin((a + b) / 2), -0.1))
        tube(k, 'metal', [P(0.077, a, y0), P(0.123, a, y1)], 0.007, 4, IRON)
    lathe(k, 'metal', 0, V, [(0.0001, y0 - 0.05), (0.02, y0 - 0.03), (0.08, y0 - 0.004), (0.083, y0 + 0.006)], 6, IRON)
    lathe(k, 'metal', 0, V, [(0.15, y1 - 0.01), (0.15, y1 + 0.004), (0.06, y1 + 0.085), (0.0001, y1 + 0.12)], 6, IRON)


UNITS = [(n, f, None, True) for n, f in (
    ('mug', mug), ('pretzel', pretzel), ('key', key), ('cat', cat), ('boot', boot), ('fish', fish), ('grapes', grapes), ('cup', cup), ('book', book), ('rooster', rooster), ('ship', ship), ('sun', sun), ('mortar', mortar), ('clock', clock), ('lampsign', lampsign),
    ('nBars', word('BARS', (1,))), ('nKafe', word('KAFE')), ('nVins', word('VINS', (1,))), ('nAlus', word('ALUS')), ('nGlass', nGlass), ('nCup', nCup), ('nMoon', nMoon), ('nHeart', nHeart), ('nNote', nNote),
    ('boxRed', flowerbox(1, (0xc92f45, 0xd9485a, 0xb52438, 0xe57a86), GREEN)), ('boxPink', flowerbox(2, (0xe0709f, 0xf0a3c0, 0xcf5490, 0xf6d3df), FRESH, 0.3, 36)), ('boxWhite', flowerbox(3, (0xf7f1ea, 0xfaf6f2, 0xb79ad6, 0x8f78c4), GREEN, 0.18)),
    ('gateway', gateway), ('grille', grille), ('archlamp', archlamp))]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bake_units(UNITS, 'oldtown', OUT, flush=True, size=1024, alphas={(0x01, 0xfe, 0x01): 100})
    from soften import soften
    soften(OUT, 'oldtown')
    # (the shade picture evened and at half its size: a fifth of the file, and at three centimetres a dot the same shade)
    import cv2
    a = cv2.imread(os.path.join(OUT, 'oldtown-ao.png'), 0)
    cv2.imwrite(os.path.join(OUT, 'oldtown-ao.png'), cv2.resize(cv2.medianBlur(a, 3), (512, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_PNG_COMPRESSION, 9])
