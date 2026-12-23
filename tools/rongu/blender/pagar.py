"""Rõngu Pagar and the filling station beside it (Martin, 23 Dec 2026, with street pictures of both: "detaisl these parts, use of course blender
as previously"; the bakery is the town's one star on the map): the blue pub house with its veranda, balcony and spiral stair, the shop with its
canopy, the bakery's hall behind; Terminal's canopy, pumps and hut, its tall price sign; the map board, the direction sign, two trailers.
Measured and set down as tools/rongu/blender/centre.py's:

    FONTS=<folder> /path/to/python-with-bpy tools/rongu/blender/pagar.py [--file pagar] [--samples 48] [--only house]

FONTS holds kaushan-script.ttf and lobster.ttf (open fonts, npm @fontsource/kaushan-script and @fontsource/lobster): the bakery's names are written by brush.
"""
import math
import os
import sys

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, unit                    # noqa: E402
from centre import SANS, HEAVY, label, sheets                     # noqa: E402
from places import box4                                           # noqa: E402
from street import poly                                           # noqa: E402

BRUSH, SCRIPT = (os.path.join(os.environ.get('FONTS', '/usr/share/fonts'), f) for f in ('kaushan-script.ttf', 'lobster.ttf'))
G = Ground('pagar', (-8372.0, 14250.0), (-0.275, 0.9615), 29.82)
PG = At(G, (-8380.3, 14245.2), (-0.275, 0.9615), 29.82)                                                # (s along the highway to the south, r out to the west)
X = At(G, (-8380.3, 14245.2), (0.9615, 0.275), 29.82)                                                  # (the same corner turned: s is -r, r is s, for ridges that run from the road)
SKY, BLUE, PALE, RED, REDD, BARGE, STEEL, GREY = 0xc4def4, 0xa3caee, 0xcfd2d4, 0xbb5a50, 0x8d4a44, 0xe9e6e1, 0xa9adb2, 0xc4c2be
TEAL, TEALD, YELLOW, WOODRED = 0x2f97a0, 0x1f6d76, 0xf0b93e, 0xa56a56


def inv(x, z): dx, dz = x - PG.O[0], z - PG.O[1]; return dx * PG.t[0] + dz * PG.t[1], dx * PG.n[0] + dz * PG.n[1]


def disc(k, f, s, y, r, d, col, n=12, to='lit', ry=None): f_ = [(s + r * math.cos(2 * math.pi * i / n), y + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]; poly(k, [f.at(a, d, b) for a, b in f_], col, f.out(0, 1, 0), to)


def sign(k, f, text, s, y, size, col, rim, d, font, swell=0.05, **kw):
    """Letters standing before a plate of their own shape, wider all round by swell (the letters laid over themselves, moved each way)."""
    for i in range(6): a = math.pi * (i + 0.5) / 3; label(k, f, text, s + swell * math.cos(a), y + swell * math.sin(a), size, shade(rim, 1 - 0.004 * i), d + 0.001 * i, 0.0, font, fine=1, **kw)
    label(k, f, text, s, y, size, col, d + 0.05, 0.03, font, rim=shade(col, 0.75), fine=2, **kw)


def petunias(k, s, r, y, seed, R=0.3, cols=(0x9a5fae, 0xb679c2, 0xc99ad0, 0x7d4a97), n=54, pot_=None):
    """A basket spilling over: many small flowers and leaves on a drooping ball."""
    turned(k, [(0.001, y - R * 0.86), (R * 0.72, y - R * 0.45), (R * 0.86, y), (R * 0.62, y + R * 0.55), (0.001, y + R * 0.8)], 8, 0x5f7a4a, s, r, to='trim')
    if pot_: turned(k, [(R * 0.62, y - R * 0.95), (R * 0.8, y - R * 0.1)], 9, pot_, s, r, to='wall')
    for i in range(n):
        a, h = 2 * math.pi * rnd(seed, i, 'a'), 1 - 1.75 * rnd(seed, i, 'h'); q = math.sqrt(max(0.05, 1 - h * h)) * (1.0 + (0.12 if h < 0 else 0)); o = (q * math.cos(a), q * math.sin(a), h); w = R * (0.22 + 0.12 * rnd(seed, i, 'w'))
        c = (s + o[0] * R, r + o[1] * R, y + o[2] * R * 0.95); u = (-math.sin(a), math.cos(a), 0); v = (-h * math.cos(a), -h * math.sin(a), q); tw = 2 * math.pi * rnd(seed, i, 't')
        u, v = [tuple(math.cos(tw) * p + math.sin(tw) * m for p, m in zip(u, v)), tuple(-math.sin(tw) * p + math.cos(tw) * m for p, m in zip(u, v))]
        col = 0x6f8a54 if rnd(seed, i, 'g') < 0.36 else cols[int(rnd(seed, i, 'c') * len(cols))]; P = [tuple(c[j] + w * (e * u[j] + g * v[j]) for j in range(3)) for e, g in ((-1, -0.55), (0, -1), (1, -0.55), (1, 0.55), (0, 1), (-1, 0.55))]
        poly(k, P, shade(col, 0.88 + 0.24 * rnd(seed, i, 'l')), o, 'trim')


# ================================================================== the pub house: boards from foot to eave, deep dark windows, the long red roof
L, D, EAVE = 19.6, 8.6, 6.35
H = lambda r: EAVE - 0.663 * r if r > -4.2 else 9.135 - 0.659 * (-4.2 - r)
XR = lambda s: 9.15 - 0.663 * abs(s - 10.0)                                                            # (the cross gable behind, its ridge at s 10)


def house(k):
    front, south, back, north = box4(0, L, -D, 0); UP = [(1.5, 2.55), (4.2, 5.2), (7.25, 8.25), (10.5, 11.5), (14.05, 15.0)]; U = [(a, b, 3.95, 5.62) for a, b in UP]; small = (17.3, 18.15, 4.88, 5.65)
    LOW = [(4.05, 5.2, 0.35, 2.3), (6.1, 7.5, 0.9, 2.3), (16.9, 17.75, 0.95, 2.2), (1.0, 2.3, 0.9, 2.3), (8.6, 9.9, 0.9, 2.3)]; dr = (14.1, 14.95, 0.25, 2.3)
    lay = upright(SKY, 0xaac3d8, 'pf', 0.16, 0.05); wall(k, front, 0, L, [(0.1, 2.9, lay), (2.9, 3.9, lay), (3.9, 5.67, lay), (5.67, 6.3, lay)], [*U, small, *LOW, dr])
    for i, h in enumerate(U):                                                                          # (set deep, their reveals bright)
        T.hollow(k, front, *h, 0, 0.2, 0xdfd5c6); win(k, front, h, 0x5e5a5c, None, deep=0.24, us=1, ys=(0.3,), seed=('pu', i), d=0.0, pane=T.sky(('pu', i), tone=0x4d5b78), rev=0xe1d8cb)
    win(k, front, small, WHITE, None, deep=0.12, us=2, seed='ps', rev=WHITE)
    for i, h in enumerate(LOW): win(k, front, h, 0x7a6659, None, deep=0.14, us=1 if h[1] - h[0] < 1.2 else 2, ys=(0.75,), seed=('pl', i), rev=SKY)
    door(k, front, dr, 0x8c5f4e, None, 0.1, 0.12, 'pd', style='plain', glass=(0.18, 0.82, 0.35, 0.92), frame=0x7c5546)
    front.block(k, 'wall', 10.8, 12.5, 0, 0.05, 1.45, 2.3, 0x8a5c4c); front.rect(k, 'trim', 10.88, 12.42, 1.53, 2.22, 0.055, 0x9d6d5a); label(k, front, 'RÕNGU PUBI', 11.65, 2.0, 0.11, 0xe9d8c2, 0.05, 0.01, SANS, middle=True, to='trim')
    for i in range(5): front.rect(k, 'trim', 11.0 + 0.1 * rnd('mb', i), 12.0 + 0.3 * rnd('mc', i), 1.62 + i * 0.07, 1.635 + i * 0.07, 0.057, 0xd9c4b0)
    for f, o in ((north, 1), (south, -1)):
        lo = top(lambda s, o=o: H(s - D if o > 0 else -s) - 0.1, 4.4 if o > 0 else 4.2); col = BLUE if o > 0 else PALE; hs = [] if o > 0 else [(1.2, 2.1, 3.45, 5.5), (5.2, 6.3, 4.2, 5.5)]
        wall(k, f, 0, D, [(0.1, 6.3, upright(col, shade(col, 0.86), ('pn', o), 0.16, 0.06)), (6.3, 9.2, upright(col, shade(col, 0.88), ('pn', o), 0.16, 0.06))], hs, lo)
        if hs: door(k, f, hs[0], 0xb9bbbd, None, 0.1, 0.06, 'pbd', style='plain', glass=(0.2, 0.8, 0.5, 0.92), frame=0xd5d6d6); win(k, f, hs[1], WHITE, None, deep=0.1, us=2, seed='pbw', rev=WHITE)
    wall(k, back, 0, L, [(4.4, 6.25, upright(BLUE, shade(BLUE, 0.86), 'pb', 0.16, 0.06))], [])
    for f in (front, north, south): f.block(k, 'stone', 0, f.len, 0, 0.04, -0.6, 0.1, 0x9a958f)
    for f, a in ((front, 0), (front, L - 0.14), (north, D - 0.14), (north, 0), (south, 0)): f.block(k, 'wall', a, a + 0.14, 0, 0.03, 0.1, 6.25, SKY if f is front else shade(BLUE, 1.06) if f is north else PALE)
    kw = dict(col=RED, old=0xa24c44, amt=0.35, tone=0.05, waves=0.21)
    gable(k, 0, L, -D, 0, H(-D) + 0.001, EAVE, -4.2, 9.135, 'tiles', over=0.65, eave=0.38, thick=0.12, trim=BARGE, under=0xe4e2de, verge=0.24, ridge=shade(RED, 0.92), seed='pgr', gutter=BARGE, **kw)
    chimney(k, 8.6, -4.0, 0.75, 0.55, 8.6, 9.75, 0xcfc8be, 0xa7a29c, to='wall')
    for i in range(14):                                                                                # (snow guards: short rails in two rows)
        s = 0.4 + i * 1.44; y = H(-0.55); beam(k, 'trim', (s, -0.55, y + 0.1), (s + 1.05, -0.55, y + 0.1), 0.05, 0.07, shade(RED, 0.8))
        for e in (0.12, 0.9): k.box('trim', s + e - 0.02, s + e + 0.02, -0.63, -0.5, y - 0.02, y + 0.12, shade(RED, 0.7))
    spout(k, -0.12, 0.42, H(0.38), 2.95, BARGE, (0.12, 0.08)); spout(k, L + 0.1, 0.42, H(0.38), 3.5, BARGE, (L - 0.12, 0.08))
    # the bakery's name on the blue gable, its berries, the cooler under it
    n = north; sign(k, n, 'Rõngu', 2.72, 5.78, 0.72, 0x27395e, 0xf0efec, 0.05, BRUSH, 0.055, width=2.2, up=0.1); sign(k, n, 'Pagar', 3.32, 4.92, 0.66, 0x27395e, 0xf0efec, 0.05, BRUSH, 0.055, width=1.95, up=0.1)
    for i, (a, b, r) in enumerate(((2.95, 5.12, 0.2), (2.62, 5.2, 0.14), (2.78, 5.5, 0.14), (3.08, 5.5, 0.13), (3.2, 4.86, 0.1))): disc(k, n, a, b, r + 0.04, 0.06, 0xf0efec); disc(k, n, a, b, r, 0.075, 0xcb6350); disc(k, n, a - r * 0.3, b + r * 0.3, r * 0.3, 0.08, 0xe08a75, 7)
    label(k, n, 'ANNO 1994', 2.75, 4.62, 0.085, 0x50617f, 0.02, 0.015, SANS, up=0.1, to='trim')
    n.block(k, 'wall', 4.95, 5.95, 0.12, 0.5, 2.98, 3.72, 0xdcdad5); disc(k, n, 5.33, 3.35, 0.29, 0.506, 0x5d6066, 14, 'trim'); disc(k, n, 5.33, 3.35, 0.08, 0.512, 0x8d9096, 8, 'trim')
    for a in (5.1, 5.78): n.block(k, 'trim', a, a + 0.04, 0, 0.5, 2.92, 2.98, 0x77787c)
    tube(k, [n.at(5.95, 0.3, 3.5), n.at(6.2, 0.12, 3.62), n.at(6.35, 0.06, 3.9)], 0.03, 0x3c3e44)


def cross(k):
    """The gable that runs back from the ridge over the hall (frame X: s is -r, r is s)."""
    yr = gable(k, 4.2, 12.5, 6.2, 13.8, XR(6.2), XR(13.8), 10.0, 9.15, 'tiles', eave=0.3, thick=0.12, trim=BARGE, under=0xe4e2de, verge=0.22, ridge=shade(RED, 0.92), seed='pxr', ends=(False, True), ov=(0.0, 0.5), col=RED, old=0xa24c44, amt=0.35, tone=0.05, waves=0.21)
    end = Face((12.5, 13.8), (12.5, 6.2)); lo = top(lambda s: yr(13.8 - s) + 0.02, 3.8); h = (3.2, 4.4, 6.1, 7.2)
    wall(k, end, 0, 7.6, [(4.5, 9.2, upright(BLUE, shade(BLUE, 0.86), 'pxe', 0.16, 0.06))], [h], lo); win(k, end, h, WHITE, WHITE, 0.08, 0.08, 2, seed='pxw')
    for f in (Face((8.6, 13.8), (12.5, 13.8)), Face((12.5, 6.2), (8.6, 6.2))): wall(k, f, 0, f.len, [(4.5, 6.55, upright(BLUE, shade(BLUE, 0.86), 'pxs', 0.16, 0.06))], [])


def veranda(k):
    k.box('stone', -3.2, 0, -8.6, 2.45, -0.5, 0.16, 0xa8a29b); k.box('stone', 0, 17.0, 0, 2.45, -0.5, 0.16, 0xa8a29b)
    kw = dict(col=RED, old=0xa24c44, amt=0.3, tone=0.05, waves=0.21, under=0xe9e7e3, trim=RED); P = [(-0.6, 2.42, 2.5), (17.05, 2.42, 2.5), (17.05, 0.0, 2.95), (0.0, 0.0, 2.95)]
    shed(k, P, 'tiles', 0.09, seed='pv1', gutter=BARGE, sides=(1, 1, 0, 0), **kw); shed(k, [(-3.3, -8.6, 2.38), (-3.3, -0.9, 2.38), (0.0, 0.0, 2.95), (0.0, -8.6, 2.95)], 'tiles', 0.09, seed='pv2', gutter=BARGE, sides=(1, 0, 0, 1), **kw)
    A, B, C = (-3.3, -0.9, 2.38), (-0.6, 2.42, 2.5), (0.0, 0.0, 2.95); poly(k, [A, B, C], RED, (-0.4, 0.35, 1), 'wall'); poly(k, [(*p[:2], p[2] - 0.09) for p in (A, B, C)], 0xe9e7e3, (0, 0, -1), 'wall'); quad(k, 'wall', [(*A[:2], A[2] - 0.1), (*B[:2], B[2] - 0.1), B, A], RED, (-0.78, 0.63, 0))
    beam(k, 'wall', (0, 0, 2.93), (-1.95, 0.76, 2.46), 0.14, 0.05, shade(RED, 0.92)); tr = lambda a, b: trough(k, a, b, BARGE); tr((-3.36, -0.86, 2.34), (-0.66, 2.46, 2.45))
    for s in (-0.35, 2.9, 5.8, 8.7, 11.6, 14.4, 16.85): post(k, 'wall', s, 2.2, 0.16, 2.46, 0.13, BARGE); beam(k, 'trim', (s, 2.2, 2.0), (s, 1.75, 2.42), 0.07, 0.07, BARGE)
    for r in (-1.2, -4.8, -8.4): post(k, 'wall', -3.05, r, 0.16, 2.34, 0.13, BARGE)
    beam(k, 'wall', (-0.4, 2.2, 2.36), (17.0, 2.2, 2.36), 0.1, 0.12, BARGE); beam(k, 'wall', (-3.05, -8.5, 2.24), (-3.05, -1.0, 2.24), 0.1, 0.12, BARGE)
    # the red-brown railing, each bay crossed
    n = 12; a, b = -0.35, 16.0; w = (b - a) / n
    for i in range(n + 1): s = a + w * i; post(k, 'wall', s, 2.32, 0.16, 1.2, 0.1, WOODRED)
    beam(k, 'wall', (a, 2.32, 1.17), (b, 2.32, 1.17), 0.14, 0.05, shade(WOODRED, 1.08)); beam(k, 'wall', (a, 2.32, 0.95), (b, 2.32, 0.95), 0.05, 0.09, WOODRED); beam(k, 'wall', (a, 2.32, 0.27), (b, 2.32, 0.27), 0.05, 0.09, WOODRED)
    for i in range(n):
        p, q = a + w * i + 0.05, a + w * (i + 1) - 0.05
        for j, (u, v) in enumerate(((0.33, 0.93), (0.93, 0.33))): r = 2.3 + 0.035 * j; e = 0.045; f = Face((p, r), (q, r)); f.quad(k, 'wall', [(0, 0.015, u - e), (f.len, 0.015, v - e), (f.len, 0.015, v + e), (0, 0.015, u + e)], shade(WOODRED, 1.02 - 0.08 * j)); f.quad(k, 'wall', [(0, -0.015, u - e), (f.len, -0.015, v - e), (f.len, -0.015, v + e), (0, -0.015, u + e)], shade(WOODRED, 0.85), (0, -1, 0))
    for i, s in enumerate((1.6, 4.4, 7.2, 10.1, 13.0)): tube(k, [(s, 2.15, 2.36), (s, 2.15, 2.05)], 0.008, 0x6e6a68, 4); petunias(k, s, 2.15, 1.85, ('vb', i), 0.29)
    for i, s in enumerate((0.9, 3.6, 6.4, 9.2, 12.0, 14.6)): k.box('wall', s - 0.4, s + 0.4, 2.02, 2.24, 0.98, 1.16, 0x8c6a58); petunias(k, s - 0.2, 2.15, 1.25, ('vp', i), 0.17, n=26); petunias(k, s + 0.2, 2.15, 1.26, ('vq', i), 0.17, (0xd88fa6, 0xe3b3c0, 0xc97893), 26)
    for i, s in enumerate((2.0, 5.6, 8.9, 12.6)): k.box('wood', s - 0.7, s + 0.7, 0.75, 1.45, 0.86, 0.91, 0x9c7358); [k.box('wood', s - 0.7, s + 0.7, r, r + 0.28, 0.58, 0.62, 0x94694f) for r in (0.3, 1.62)]; [k.box('trim', s + e - 0.04, s + e + 0.04, 0.35, 1.85, 0.16, 0.86 if j else 0.6, 0x7b5846) for e in (-0.5, 0.5) for j in (0,)]
    f = Face((0, 2.3), (17, 2.3)); sign(k, f, 'Pagari Pubi', 11.65, 3.02, 0.43, 0xe2653f, 0x5b2f2a, 0.0, SCRIPT, 0.05, width=2.75)
    for s in (11.8, 13.0, 14.2): k.box('trim', s - 0.015, s + 0.015, 2.27, 2.3, 2.5, 3.1, 0x77706c)
    f.quad(k, 'lit', [(10.95, 0.06, 3.0), (11.4, 0.06, 3.0), (11.5, 0.06, 3.27), (10.85, 0.06, 3.27)], 0xe2653f); disc(k, f, 11.17, 3.27, 0.33, 0.055, 0xe2653f, 12, ry=0.09); disc(k, f, 11.17, 2.99, 0.38, 0.05, 0x5b2f2a, 12, ry=0.06)
    for e in (-0.1, 0.08): f.quad(k, 'lit', [(11.13 + e, 0.05, 3.36), (11.2 + e, 0.05, 3.36), (11.24 + e, 0.05, 3.6), (11.18 + e, 0.05, 3.6)], 0xe2653f)


def balcony(k):
    """The steel landing at the pub's south end and the spiral stair down from it."""
    P = lambda s, r, y0, y1, w=0.07: post(k, 'wall', s, r, y0, y1, w, STEEL)
    k.box('wall', 17.3, 22.6, 0.05, 2.4, 3.3, 3.4, shade(STEEL, 0.94))
    for s in (17.45, 20.0, 22.45): P(s, 2.3, 0.1, 3.3, 0.1); beam(k, 'wall', (s, 0.1, 3.2), (s, 2.35, 3.2), 0.08, 0.1, STEEL)
    for a, b in (((17.5, 2.3, 1.6), (18.6, 2.3, 3.2)), ((20.0, 2.3, 1.6), (21.1, 2.3, 3.2))): beam(k, 'trim', a, b, 0.05, 0.05, STEEL)
    for path in (((17.35, 0.05), (17.35, 2.35), (22.0, 2.35)), ((22.6, 0.6), (22.6, 0.05))):
        for a, b in zip(path, path[1:]):
            n = max(1, round(math.dist(a, b) / 1.0))
            for i in range(n + 1): t = i / n; P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 3.4, 4.46, 0.045)
            for y in (4.42, 4.08, 3.75, 3.44): beam(k, 'wall' if y > 4.4 else 'trim', (*a, y), (*b, y), 0.04, 0.04, STEEL)
    f = Face((17.35, 2.4), (22.0, 2.4)); f.block(k, 'wall', 1.25, 3.75, 0.0, 0.03, 3.92, 4.5, 0x46454a); label(k, f, 'RÕNGU PAGAR', 2.5, 4.12, 0.17, 0xc8b9a2, 0.03, 0.01, SANS, middle=True, to='trim')
    c, m, R, y0, top_ = 23.05, 1.35, 1.05, 0.15, 3.4; n = 16; a0 = math.pi; turn = -1.45 * math.pi; ang = lambda i: a0 + turn * (1 - i / n); at = lambda a, q: (c + q * math.cos(a), m + q * math.sin(a))
    tube(k, [(c, m, y0 - 0.1), (c, m, 4.5)], 0.06, STEEL, 8, 'wall')
    for i in range(n):
        a, b = ang(i), ang(i + 1); y = y0 + (top_ - y0) * (i + 1) / n; T_ = [at(a, 0.05), at(a, R), at(b, R), at(b, 0.05)]
        poly(k, [(*p, y) for p in T_], shade(STEEL, 1.02), (0, 0, 1), 'wall'); poly(k, [(*p, y - 0.04) for p in T_], shade(STEEL, 0.75), (0, 0, -1), 'wall')
        for p, q in ((T_[0], T_[1]), (T_[2], T_[3])): o = ((p[1] - q[1]), (q[0] - p[0])); quad(k, 'wall', [(*p, y - 0.05), (*q, y - 0.05), (*q, y), (*p, y)], shade(STEEL, 0.9), (o[0], o[1], 0)); quad(k, 'wall', [(*p, y - 0.05), (*q, y - 0.05), (*q, y), (*p, y)], shade(STEEL, 0.82), (-o[0], -o[1], 0))
        p = at(b, R); tube(k, [(*p, y - 0.05), (*p, y + 0.98)], 0.014, STEEL, 4)
    for dy, q, to in ((0.98, 0.026, 'wall'), (0.66, 0.014, 'trim'), (0.34, 0.014, 'trim')): tube(k, [(*at(ang(i), R), y0 + (top_ - y0) * i / n + dy) for i in range(n + 1)], q, STEEL, 5, to)


# ================================================================== the shop: roughcast panels under a wide red roof, its canopy round the corner
SF, SB, SA, SZ = 22.9, 36.5, 29.5, 25.75


def shop(k):
    front, south, back, north = box4(SF, SB, -SZ, 0); Y = lambda s: 6.45 - 0.326 * (SA - s) if s < SA else 6.45 - 0.307 * (s - SA); lo = top(lambda s: Y(SF + s) - 0.08, SA - SF); rough = lambda sd, w=1.46: slabs(GREY, w, 3.6, sd, 0.05, 0.014, 0.6, old=0x96918b)
    dr = (31.95 - SF, 34.35 - SF, 0.45, 2.85); wall(k, front, 0, SB - SF, [(0.1, 3.8, rough('sf')), (3.8, 6.5, rough('sg'))], [dr], lo); front.block(k, 'trim', 0, 13.6, 0, 0.006, 3.79, 3.81, shade(GREY, 0.6))
    SW = [(3.2, 4.4, 1.2, 2.6), (6.4, 7.6, 1.2, 2.6)]; SD = (16.0, 17.1, 0.4, 2.6); wall(k, south, 0, SZ, [(0.1, 4.32, rough('ss', 2.9))], [*SW, SD, (19.0, 20.2, 1.6, 2.5), (22.0, 23.2, 1.6, 2.5)])
    for i, h in enumerate((*SW, (19.0, 20.2, 1.6, 2.5), (22.0, 23.2, 1.6, 2.5))): win(k, south, h, WHITE, None, deep=0.1, us=2, seed=('ssw', i), sill=WHITED)
    door(k, south, SD, 0x8d8f94, None, 0.1, 0.07, 'ssd', style='plain', frame=0x9da0a5)
    wall(k, back, 0, SB - SF, [(0.1, 4.2, rough('sb', 2.7)), (4.2, 6.5, rough('sbb', 2.7))], [(3.0, 5.2, 0.4, 3.0)], top(lambda s: Y(SB - s) - 0.08, SB - SA)); sheets(k, back, 3.0, 5.2, 0.4, 3.0, 0xc9c8c4, 'sbg', 0.6, -0.05); T.hollow(k, back, 3.0, 5.2, 0.4, 3.0, 0, 0.06, GREY)
    wall(k, north, 0, SZ, [(3.0, 4.3, rough('sn', 2.9))], [])
    for f in (front, south, back): f.block(k, 'stone', 0, f.len, 0, 0.03, -0.6, 0.1, 0x8d8882)
    # the glass doors, their letters
    a, b, y0, y1 = dr; T.hollow(k, front, a, b, y0, y1, 0, 0.14, 0x4c4d52); pane = T.sky('sdg', tone=0x3e4a62)
    for i, (p, q) in enumerate(((a, a + 0.85), (a + 0.85, a + 1.32), (a + 1.32, b))):
        kind, u, v = pane(i, 0); front.quad(k, 'glass' if kind == 'glass' else kind, [(p, -0.12, y0), (q, -0.12, y0), (q, -0.12, y1), (p, -0.12, y1)], u if v is None else [u, u, v, v])
        for e in (p, q - 0.06): bar_on(k, front, e, e + 0.06, y0, y1, -0.12, -0.06, 0x4c4d52)
    for y in (y0, y1 - 0.08): bar_on(k, front, a, b, y, y + 0.08, -0.12, -0.05, 0x4c4d52)
    for i, t in enumerate(('AVATUD', 'IGA PÄEV', '7.30-20.00')): label(k, front, t, a + 1.86, 2.02 - i * 0.24, 0.115, 0xe8794a, -0.11, 0.006, SANS, middle=True, to='trim')
    # three posters
    for s0, s1, col, t, sub in ((24.7, 26.2, 0xe5a88c, 'JÄÄTIS', 0x7a4a3c), (26.3, 27.75, 0x5b595b, 'KOHV', 0xe8e4dd), (27.9, 29.2, 0x6aa79f, 'E-POOD', 0xf3e9dc)):
        p, q = s0 - SF, s1 - SF; m = (p + q) / 2; front.block(k, 'wall', p - 0.04, q + 0.04, 0, 0.05, 0.96, 2.94, 0x4a484a); front.rect(k, 'lit', p, q, 1.0, 2.9, 0.056, col)
        for d0, d1, e0, e1 in ((p + 0.1, q - 0.1, 1.1, 1.115), (p + 0.1, q - 0.1, 2.785, 2.8), (p + 0.1, p + 0.115, 1.1, 2.8), (q - 0.115, q - 0.1, 1.1, 2.8)): front.rect(k, 'trim', d0, d1, e0, e1, 0.06, sub)
        if t == 'E-POOD': front.quad(k, 'lit', [(p, 0.058, 1.0), (q, 0.058, 1.0), (q, 0.058, 2.0), (p, 0.058, 1.35)], 0xb55a48); front.quad(k, 'lit', [(p, 0.059, 2.45), (q, 0.059, 2.1), (q, 0.059, 2.9), (p, 0.059, 2.9)], 0x54716c)
        label(k, front, t, m, 1.62, 0.2, sub, 0.062, 0.008, HEAVY, middle=True, to='lit'); [front.rect(k, 'trim', m - w, m + w, y, y + 0.03, 0.062, shade(sub, 0.94)) for w, y in ((0.36, 1.48), (0.28, 1.4), (0.42, 1.24))]
        if t == 'JÄÄTIS': front.quad(k, 'lit', [(m - 0.02, 0.06, 1.95), (m + 0.02, 0.06, 1.95), (m + 0.15, 0.06, 2.3), (m - 0.15, 0.06, 2.3)], 0xc98a58); [disc(k, front, m + e, y, r, 0.064 + 0.003 * j, c) for j, (e, y, r, c) in enumerate(((-0.08, 2.36, 0.12, 0xf6eee4), (0.08, 2.36, 0.12, 0xe9c7b5), (0.0, 2.52, 0.12, 0x9c6a55)))]
        elif t == 'KOHV': front.quad(k, 'lit', [(m - 0.17, 0.06, 1.98), (m + 0.17, 0.06, 1.98), (m + 0.24, 0.06, 2.34), (m - 0.24, 0.06, 2.34)], 0xf0ece4); disc(k, front, m, 2.34, 0.24, 0.063, 0x8a6552, 12, ry=0.05); [disc(k, front, m + 0.42 * math.cos(x), 2.2 + 0.34 * math.sin(x), 0.055, 0.061, 0xf0ece4, 7) for x in [j * math.pi / 5 for j in range(10)]]
        else: front.quad(k, 'lit', [(m - 0.22, 0.064, 1.95), (m + 0.22, 0.064, 1.95), (m + 0.26, 0.064, 2.2), (m - 0.26, 0.064, 2.2)], 0xe9b25b); [front.rect(k, 'lit', m + e - 0.05, m + e + 0.05, 2.2, 2.2 + h, 0.063, c) for e, h, c in ((-0.14, 0.42, 0x4a6a9c), (0.0, 0.3, 0xf0ece4), (0.13, 0.36, 0xd98a4b))]
    # the platform, its two steps, tubs of flowers
    k.box('stone', 28.6, 38.7, 0, 2.55, -0.5, 0.45, 0xb0aba4); k.box('stone', 36.5, 38.7, -14.2, 0, -0.5, 0.45, 0xb0aba4); k.box('stone', 31.4, 38.7, 2.55, 2.9, -0.5, 0.34, 0xa6a19a); quad(k, 'stone', [(26.6, 0.02, 0.24), (28.6, 0.02, 0.45), (28.6, 1.6, 0.45), (26.6, 1.6, 0.24)], 0xb0aba4, (0, 0, 1)); quad(k, 'stone', [(26.6, 1.6, 0.1), (28.6, 1.6, 0.1), (28.6, 1.6, 0.45), (26.6, 1.6, 0.24)], 0xa39e97, (0, 1, 0))
    for i, s in enumerate((34.85, 31.35)): turned(k, [(0.2, 0.45), (0.27, 1.0), (0.3, 1.0)], 10, 0xb7aa99, s, 0.5, to='wall'); petunias(k, s, 0.5, 1.2, ('st', i), 0.36, (0x8f66a8, 0xc9b6d6, 0xe8e2ea, 0xa57bba))


def shoproof(k):
    kw = dict(col=RED, old=0xa24c44, amt=0.35, tone=0.05, waves=0.21)
    gable(k, 0, SZ, SF, SB, 4.3, 4.3, SA, 6.45, 'tiles', eave=0.45, thick=0.12, trim=BARGE, under=0xe4e2de, verge=0.26, ridge=shade(RED, 0.92), seed='sr', gutter=RED, ov=(0.35, 0.35), **kw)
    for s in (3.0, 9.0, 15.0): chimney(k, s, 31.4, 0.3, 0.3, 5.6, 6.5, 0xa9a9ab, 0x8b8c90, to='wall')


def canopy(k):
    kw = dict(col=RED, old=0xa24c44, amt=0.3, tone=0.05, waves=0.21, under=0xe6e3de, trim=RED)
    shed(k, [(28.95, 2.45, 3.2), (38.6, 2.45, 3.2), (38.6, -0.02, 3.42), (28.95, -0.02, 3.42)], 'tiles', 0.12, seed='cp1', gutter=RED, sides=(1, 1, 0, 1), **kw); shed(k, [(38.6, 0.0, 3.2), (38.6, -14.2, 3.2), (36.5, -14.2, 3.4), (36.5, 0.0, 3.4)], 'tiles', 0.12, seed='cp2', gutter=RED, sides=(1, 1, 0, 0), **kw)
    beam(k, 'wall', (29.0, 2.2, 2.96), (38.5, 2.2, 2.96), 0.12, 0.16, BARGE); beam(k, 'wall', (38.35, 2.2, 2.96), (38.35, -14.0, 2.96), 0.12, 0.16, BARGE)
    for s, r in ((31.2, 2.2), (34.3, 2.2), (38.3, 2.2), *((38.35, -1.1 - 3.2 * i) for i in range(5))): post(k, 'wall', s, r, 0.45, 2.96, 0.16, BARGE)
    for s, r in ((29.05, 2.3), (38.5, -4.3)): tube(k, [(s, r + 0.16, 3.1), (s, r, 2.8), (s, r, 0.3)], 0.055, REDD, 7, 'wall')
    for i, (s, r) in enumerate(((29.6, 2.5), (34.3, 2.55), (38.55, 2.3), (38.6, -2.7))): tube(k, [(s, r, 3.0), (s, r, 2.7)], 0.008, 0x6e6a68, 4); petunias(k, s, r, 2.5, ('cb', i), 0.32)
    f = Face((29.0, 2.2), (38.5, 2.2)); sign(k, f, 'Pagar.Pood', 2.75, 3.72, 0.66, 0xf0b795, 0x8d3f38, 0.0, SCRIPT, 0.05, width=4.0)
    for s in (3.0, 4.5, 5.6, 6.6): k.box('trim', 29.0 + s - 0.02, 29.0 + s + 0.02, 2.12, 2.15, 3.2, 3.8, 0x8d3f38)
    for s, r in ((37.2, 0.4), (37.6, -1.2)):                                                           # (the coolers on the canopy, dark against the sky)
        k.box('trim', s - 0.55, s + 0.55, r - 0.35, r + 0.35, 3.62, 3.68, 0x5a5c62); [k.box('trim', s + e - 0.03, s + e + 0.03, r - 0.33, r + 0.33, 3.3, 3.62, 0x5a5c62) for e in (-0.5, 0.5)]
        k.box('wall', s - 0.5, s + 0.5, r - 0.3, r + 0.3, 3.68, 4.3, 0x6b6e75); g = Face((s - 0.5, r + 0.3), (s + 0.5, r + 0.3)); disc(k, g, 0.5, 0.31 + 3.68, 0.27, 0.012, 0x3f4147, 14, 'trim')


# ================================================================== the bakery's hall behind: white panels, green window frames, flat dark roofs
def hall(k):
    PANEL, GREEN, FELT = 0xefeee8, 0x3f6156, 0x6c6a70; roof = lambda s: 4.95 + (s - 4.65) * 0.0754; pan = lambda sd, w=1.2, c=PANEL: slabs(c, w, 6, sd, 0.04, 0.012, 0.72, old=shade(c, 0.9))
    # the low part by the yard: a steel door, two gates numbered, the thin canopy over the ledge
    f = Face((0, -20.85), (0, -8.6)); sh = lambda r: r + 20.85; d1, g2, w1, g1 = (sh(-19.3), sh(-18.2), 0.3, 2.45), (sh(-17.0), sh(-15.5), 0.3, 2.5), (sh(-15.4), sh(-14.7), 0.7, 2.3), (sh(-13.3), sh(-11.8), 0.3, 2.65)
    wall(k, f, 0, f.len, [(0.0, 4.5, pan('hl', 1.2, 0xe2e6e8))], [d1, g2, w1, g1]); door(k, f, d1, 0x7a6b66, GREEN, 0.08, 0.06, 'hd1', style='plain', to='wall'); win(k, f, w1, WHITE, GREEN, 0.09, 0.08, 1, seed='hw1')
    for i, (h, n) in enumerate(((g2, '2'), (g1, '1'))): T.hollow(k, f, *h, 0, 0.16, 0x5a5558); [f.rect(k, 'wall', h[0], h[1], h[2] + 0.44 * j + 0.01, min(h[3], h[2] + 0.44 * (j + 1)) - 0.01, -0.14, shade(0x5d5250, 0.94 + 0.12 * rnd('hg', i, j))) for j in range(6) if h[2] + 0.44 * j < h[3] - 0.05]; f.rect(k, 'wall', *h, -0.15, 0x37322f); casing(k, f, h, 0.09, 0, 0.025, 0x54565a, False); label(k, f, n, h[1] + 0.3 if n == '2' else h[0] - 0.55, 1.25, 0.32, 0x4a4c52, 0.004, 0.006, SANS, to='trim')
    f.block(k, 'wall', 0.4, 10.4, 0, 1.05, 2.62, 2.72, 0x54565a); f.block(k, 'stone', 0, 10.6, 0, 1.25, -0.5, 0.28, 0xa29d97); [f.block(k, 'trim', s, s + 0.05, 0, 0.95, 2.72, 2.95, 0x54565a) for s in (1.2, 4.0, 6.8, 9.6)]
    e = Face((4.65, -20.85), (0, -20.85)); wall(k, e, 0, 4.65, [(0.0, 4.5, pan('he', 1.2, 0xe2e6e8))], [])
    for g in (f, e): g.block(k, 'wall', -0.05, g.len + 0.05, 0, 0.05, 4.42, 4.6, 0xb9bbbd)
    slope(k, [(4.65, -20.85, 4.5), (0, -20.85, 4.5), (0, -8.6, 4.5), (4.65, -8.6, 4.5)], 'felt', (0, 0, 1), 'hf1', col=FELT, amt=0.3)
    # the long side: windows framed in green, a glazed green door, the grey brick end
    f = Face((4.65, -42.2), (4.65, -8.6)); at = lambda a, b, y0=0.9, y1=2.5: (a + 42.2, b + 42.2, y0, y1); W = [at(-33.3, -32.1, 1.9, 2.5), at(-31.45, -30.6), at(-30.4, -29.7), at(-26.3, -25.5), at(-25.2, -24.4), at(-23.2, -22.4)]; gd = at(-28.15, -27.35, 0.12, 2.3)
    wall(k, f, 5.7, 21.35, [(0.0, 4.95, pan('hn'))], [*W, gd]); wall(k, f, 21.35, 33.6, [(4.4, 4.95, pan('hu'))], [])
    for i, h in enumerate(W): win(k, f, h, WHITE, GREEN, 0.1, 0.09, 1, (0.7,) if i else (), seed=('hnw', i))
    door(k, f, gd, 0x5f8a78, GREEN, 0.1, 0.07, 'hgd', style='plain', glass=(0.16, 0.84, 0.12, 0.92), to='wall')
    for s in (5.75, 11.2, 21.2): f.block(k, 'trim', s, s + 0.09, 0, 0.05, 0.0, 4.9, GREEN)
    f.block(k, 'wall', 5.7, 33.6, 0, 0.06, 4.86, 5.04, 0x63656a); [f.block(k, 'wall', a, a + 0.85, 0.02, 0.34, 0.75, 1.35, 0xdcdad5) for a in (22.2, 8.0)]; f.block(k, 'wall', 13.0, 16.4, 0, 0.9, -0.4, 0.12, 0x9d9892)
    BR = 0xa39c95; end = [Face((4.65, -42.2), (4.65, -36.5)), Face((19.9, -42.2), (4.65, -42.2)), Face((4.65, -36.5), (6.4, -36.5))]; line = [lambda s: 6.05, lambda s: max(6.05, roof(19.9 - s) + 0.1), lambda s: 6.05]
    T.plain(k, end[0], 0, 5.7, 0.0, 6.05, 0.05, BR, [], 'brick', 0.05, 'hb0', 2.0); gt = [(2.0, 4.6, 0.6, 3.4), (8.0, 9.1, 0.6, 2.8)]; T.plain(k, end[1], 0, 15.25, 0.0, 6.1, 0.0, BR, gt, 'brick', 0.05, 'hb1', 2.0); end[2].rect(k, 'brick', 0, 1.75, 4.9, 6.05, 0.0, BR)
    for i, h in enumerate(gt): T.hollow(k, end[1], *h, 0, 0.12, BR); sheets(k, end[1], *h, 0x8a5f52 if i else 0xb9bbbd, ('hbg', i), 0.5, -0.1)
    for g in end[:2]: g.block(k, 'wall', -0.05, g.len + 0.05, -0.05, 0.1, 6.05, 6.18, 0x85807b)
    f = Face((19.9, -8.6), (19.9, -42.2)); SW = [(18.6 + 2.6 * i, 20.2 + 2.6 * i, 1.5, 2.7) for i in range(5)]; wall(k, f, 0, 33.6, [(0.0, 6.05, pan('hs', 2.4))], SW); f.block(k, 'wall', 0, 33.6, 0, 0.06, 5.95, 6.15, 0x63656a)
    for i, h in enumerate(SW): win(k, f, h, WHITE, None, deep=0.1, us=2, seed=('hsw', i), sill=WHITED)
    slope(k, [(4.65, -42.2, 4.98), (4.65, -8.6, 4.98), (19.9, -8.6, 6.12), (19.9, -42.2, 6.12)], 'felt', (-0.075, 0, 1), 'hf2', col=FELT, amt=0.3)
    for s, r, w in ((9.0, -17.5, 1.4), (13.0, -17.5, 1.4), (12.6, -26.0, 1.6), (16.5, -22.0, 1.4)): y = roof(s); k.box('wall', s - w / 2, s + w / 2, r - w / 2, r + w / 2, y - 0.2, y + 0.35, 0xc4c5c6); k.box('glass', s - w / 2 + 0.1, s + w / 2 - 0.1, r - w / 2 + 0.1, r + w / 2 - 0.1, y + 0.35, y + 0.42, 0xa9bccb)
    for i in range(9):                                                                                 # (the sun panels, tilted south on their frames)
        s0, r, y = 7.4 + 1.35 * i, -35.2, roof(7.4 + 1.35 * i); quad(k, 'glass', [(s0 + 1.0, r - 2.0, y + 0.2), (s0 + 1.0, r + 2.0, y + 0.2), (s0, r + 2.0, y + 0.68), (s0, r - 2.0, y + 0.68)], [0x3b4668, 0x3b4668, 0x4b5a80, 0x4b5a80], (0.45, 0, 1)); quad(k, 'wall', [(s0, r - 2.0, y), (s0, r + 2.0, y), (s0, r + 2.0, y + 0.68), (s0, r - 2.0, y + 0.68)], 0x8b8e95, (-1, 0, 0))
        for e in (-1.0, 0.0, 1.0): quad(k, 'trim', [(s0 + 1.0, r + e - 0.02, y + 0.212), (s0 + 1.0, r + e + 0.02, y + 0.212), (s0, r + e + 0.02, y + 0.692), (s0, r + e - 0.02, y + 0.692)], 0xb8bdc6, (0.45, 0, 1))
    # between the houses: the low link, grey boards before it
    f = Face((L, -0.7), (SF, -0.7)); wall(k, f, 0, f.len, [(0.1, 4.2, upright(0xb5b3b1, 0x9b9a99, 'lk', 0.16, 0.05))], [(1.0, 1.95, 0.25, 2.3)]); door(k, f, (1.0, 1.95, 0.25, 2.3), 0x8a8f96, None, 0.1, 0.07, 'lkd', style='plain', frame=0x9da0a5)
    slope(k, [(SF, -SZ, 4.25), (L, -SZ, 4.25), (L, -0.6, 4.25), (SF, -0.6, 4.25)], 'felt', (0, 0, 1), 'hf3', col=FELT, amt=0.3); f.block(k, 'wall', 0, f.len, 0, 0.1, 4.12, 4.3, 0x8d9095); g = Face((SF, -SZ), (L, -SZ)); wall(k, g, 0, g.len, [(0.0, 4.25, pan('lke'))], [])
    for i, r in enumerate((-19.0, -20.6, -22.2)): k.box('wall', 21.2, 22.2, r - 0.6, r + 0.6, 4.6, 5.5, 0xd2d3d3); disc(k, Face((22.2, r + 0.6), (22.2, r - 0.6)), 0.6, 5.05, 0.36, 0.01, 0x55585e, 12, 'trim'); k.box('trim', 21.2, 22.2, r - 0.55, r + 0.55, 4.25, 4.6, 0x7c7f85)


# ================================================================== Terminal: the canopy over its pumps, the coffee hut, the price sign
def mark(k, f, s, y, R, d, col, to='lit'):
    """The firm's sign: a ring, and a leaf that leaves it to the upper right."""
    n = 22; a0, a1 = math.radians(62), math.radians(62 + 322); at = lambda i, q: (s + q * math.cos(a0 + (a1 - a0) * i / n), d, y + q * math.sin(a0 + (a1 - a0) * i / n))
    for i in range(n): w0, w1 = [R * (0.8 - 0.1 * math.sin(math.pi * j / n)) for j in (i, i + 1)]; f.quad(k, to, [at(i, R), at(i + 1, R), at(i + 1, w1), at(i, w0)], col)
    P = [(-0.34, -0.62), (-0.02, -0.5), (0.22, -0.1), (0.36, 0.34), (1.12, 0.84), (0.42, 0.74), (0.04, 0.5), (-0.2, 0.06)]; m = (0.05, 0.1)
    for i in range(len(P)): p, q = P[i], P[(i + 1) % len(P)]; f.quad(k, to, [(s + m[0] * R, d, y + m[1] * R), (s + p[0] * R, d, y + p[1] * R), (s + q[0] * R, d, y + q[1] * R)], col)


def station(k):
    a, b, p, q, lo, hi = -15.0, -4.8, -48.5, -39.0, 4.42, 5.25; F = box4(a, b, p, q)
    k.box('wall', a + 0.05, b - 0.05, p + 0.05, q - 0.05, lo + 0.04, hi - 0.12, 0xdcdcd8); slope(k, [(a, q, hi - 0.1), (b, q, hi - 0.1), (b, p, hi - 0.1), (a, p, hi - 0.1)], 'folds', (0, 0, 1), 'tcr', col=0xb9c3cb, amt=0.2, tone=0.04)
    for i, f in enumerate(F):
        n = f.len; f.block(k, 'wall', -0.06, n + 0.06, 0.0, 0.07, lo, hi, 0xe9e8e3); f.rect(k, 'lit', -0.07, n + 0.07, lo + 0.1, hi - 0.16, 0.076, TEAL)
        for s0, s1 in ((-0.07, n * 0.24), (n + 0.07, n * 0.76)): P = [(s0, 0.08, lo + 0.1), (s1, 0.08, hi - 0.16), (s0, 0.08, hi - 0.16)]; f.quad(k, 'lit', P, 0xe9e8e3)
        f.rect(k, 'trim', -0.07, n + 0.07, lo + 0.02, lo + 0.06, 0.077, YELLOW)
        if i in (0, 1, 3): disc(k, f, n / 2, (lo + hi) / 2 + 0.02, 0.74, 0.1, 0xe9e8e3, 20); disc(k, f, n / 2, (lo + hi) / 2 + 0.02, 0.74, -0.02, 0xd0cfca, 20); mark(k, f, n / 2, (lo + hi) / 2 + 0.02, 0.6, 0.115, TEAL)
    for s in (-12.4, -7.4):
        for r in (-46.2, -41.4): g = k.ground(s, r); [post(k, 'wall', s + e, r, g - 0.3, lo + 0.05, 0.13, 0xe6e5e1) for e in (-0.14, 0.14)]
        k.box('stone', s - 0.62, s + 0.62, -47.0, -40.6, -0.6, 0.14, 0xb2ada6)
        for r in (-44.9, -42.7):
            k.box('wall', s - 0.3, s + 0.3, r - 0.52, r + 0.52, 0.14, 1.5, 0xe4e3df); k.box('wall', s - 0.32, s + 0.32, r - 0.54, r + 0.54, 1.5, 2.02, TEAL); k.box('wall', s - 0.31, s + 0.31, r - 0.53, r + 0.53, 0.14, 0.42, 0x54575e)
            for o in (1, -1):
                f = Face((s - 0.3, r + 0.52), (s - 0.3, r - 0.52)) if False else Face((s + 0.3 * o, r + 0.52 * o), (s + 0.3 * o, r - 0.52 * o)); f.rect(k, 'lit', 0.2, 0.84, 1.62, 1.92, 0.024, 0x2b3a3f); f.rect(k, 'trim', 0.28, 0.76, 1.05, 1.4, 0.006, 0x6d7278)
                for j in range(3): c = (0x3c8f5a, 0x2f3136, 0xc95c4c)[j]; f.block(k, 'trim', 0.2 + 0.24 * j, 0.32 + 0.24 * j, 0.0, 0.1, 0.72, 1.0, c); tube(k, [f.at(0.26 + 0.24 * j, 0.08, 0.95), f.at(0.24 + 0.26 * j, 0.24, 0.5), f.at(0.2 + 0.28 * j, 0.1, 0.62)], 0.018, 0x35363c, 5)
        k.box('trim', s - 0.2, s + 0.2, -40.95, -40.7, 0.14, 0.75, TEALD)
    for s, r in ((-9.9, -44.0), (-9.9, -42.0), (-13.8, -44.0), (-6.0, -43.0)): k.box('lit', s - 0.35, s + 0.35, r - 0.2, r + 0.2, lo, lo + 0.05, 0xf6f0e4)


def hut(k):
    a, b, p, q = -4.8, -0.6, -49.0, -39.5; west, south, east, north = box4(a, b, p, q); rib = lambda sd: upright(TEAL, TEALD, sd, 0.13, 0.07, to='wall', joint=0.02)
    w = (0.7, 2.75, 0.75, 2.15); wall(k, west, 0, 4.2, [(0.0, 3.1, rib('tw'))], [w]); win(k, west, w, WHITE, None, deep=0.1, us=2, seed='tww', rev=WHITE)
    west.rect(k, 'lit', 0.15, 4.05, 2.42, 2.98, 0.012, TEALD); label(k, west, 'COFFEE TERMINAL', 0.3, 2.56, 0.29, 0xf2f1ec, 0.02, 0.04, HEAVY, width=3.6)
    wall(k, south, 0, south.len, [(0.0, 3.1, rib('ts'))], []); wall(k, east, 0, 4.2, [(0.0, 3.1, rib('te'))], [])
    N = [(0.6, 2.0, 0.15, 2.45), (2.2, 3.6, 0.15, 2.45), (4.6, 5.7, 0.15, 2.45), (6.4, 8.6, 0.9, 2.3)]; wall(k, north, 0, north.len, [(0.0, 3.1, slabs(0x2f5d5e, 1.2, 4, 'tn', 0.05, old=0x274c4e))], N)
    for i, h in enumerate(N): win(k, north, h, 0x3a4a4d, None, deep=0.1, us=2 if i != 2 else 1, seed=('tnw', i), blind=0)
    north.rect(k, 'lit', 0.4, 6.0, 2.55, 2.95, 0.01, TEALD); label(k, north, 'KOHV  ·  POOD', 3.2, 2.65, 0.2, 0xf2f1ec, 0.014, 0.02, HEAVY, middle=True)
    slope(k, [(a - 0.1, q + 0.1, 3.18), (b + 0.1, q + 0.1, 3.18), (b + 0.1, p - 0.1, 3.18), (a - 0.1, p - 0.1, 3.18)], 'folds', (0, 0, 1), 'thr', col=0xd3d6d8, amt=0.2)
    for f in (west, south, east, north): f.block(k, 'wall', -0.1, f.len + 0.1, 0, 0.1, 3.05, 3.22, 0xe3e2de)
    c = box4(-3.0, -0.2, -55.0, -49.1); [wall(k, f, 0, f.len, [(0.0, 2.65, rib(('tc', i)))], []) for i, f in enumerate(c)]; k.box('wall', -3.1, -0.1, -55.1, -49.0, 2.65, 2.75, 0xd6d8d9); k.box('stone', -4.9, 0.0, -55.2, -39.2, -0.6, 0.12, 0xaaa59f)
    for s in (-1.9, -2.8): k.box('wall', s, s + 0.55, -39.0, -38.5, -0.1, 0.95, 0x4a6f8c if s < -2 else 0x3f7f5f); k.box('wall', s - 0.02, s + 0.57, -39.02, -38.45, 0.95, 1.02, 0x3a4a52)   # (two bins)


SIGN = At(G, (-8360.9, 14221.3), (-0.968, -0.25), 30.02)                                                # (read from the north, its foot at the grass)


def tower(k):
    """The price sign, 2.4 m wide and 11 m high, the same on both sides, its top cut aslant."""
    w, d, y0 = 2.4, 0.42, 0.35; k.box('stone', -0.35, w + 0.35, -0.75, 0.33, -0.7, 0.3, 0xb0aba4); k.box('stone', -0.1, w + 0.1, -0.5, 0.08, 0.3, y0, 0x9d9892)
    for o, f in ((1, Face((0, 0), (w, 0))), (-1, Face((w, -d), (0, -d)))):
        t0, t1 = (11.75, 11.0) if o > 0 else (11.0, 11.75); C = [(s, 11.75 + (11.0 - 11.75) * (0.5 * x + 0.5 * x * x)) for s, x in ((w * i / 6, i / 6) for i in range(7))]; C = C if o > 0 else [(w - s, y) for s, y in C][::-1]
        N = 8; curve = lambda s: 8.25 + 0.22 * math.cos(math.pi * (s / w)) * o
        for i in range(6): (s0, u), (s1, v) = C[i], C[i + 1]; f.quad(k, 'lit', [(s0, 0, curve(s0)), (s1, 0, curve(s1)), (s1, 0, v), (s0, 0, u)], YELLOW)
        for i in range(N): s0, s1 = w * i / N, w * (i + 1) / N; foot = lambda s: 0.62 + 0.55 * (1 - s / w) ** 2 if o > 0 else 0.62 + 0.55 * (s / w) ** 2; f.quad(k, 'lit', [(s0, 0, foot(s0)), (s1, 0, foot(s1)), (s1, 0, curve(s1)), (s0, 0, curve(s0))], 0x1f7f88); f.quad(k, 'lit', [(s0, 0, y0), (s1, 0, y0), (s1, 0, foot(s1)), (s0, 0, foot(s0))], YELLOW)
        mark(k, f, w / 2 - 0.05, 9.95, 0.66, 0.012, 0x1f7f88); label(k, f, 'Terminal', w / 2, 8.72, 0.3, 0x1f7f88, 0.004, 0.02, HEAVY, middle=True, width=1.75)
        for i, (n, p) in enumerate((('95', '1.714'), ('98', '1.714'), ('D', '1.614'), ('D', '1.444'))):
            y = 7.0 - i * 1.0; f.block(k, 'wall', 0.72, 2.24, 0, 0.03, y, y + 0.68, 0x24302f); label(k, f, p, 1.48, y + 0.13, 0.42, 0x9dfbb0, 0.03, 0.012, SANS, middle=True, width=1.32); label(k, f, n, 0.38, y + 0.2, 0.27, 0xd8e8e8, 0.004, 0.012, SANS, middle=True)
        for t, y, z, ww in (('COFFEE', 3.2, 0.24, 1.3), ('TERMINAL', 2.86, 0.24, 1.72), ('Rõngu', 1.95, 0.27, 1.05)): label(k, f, t, w / 2, y, z, 0xf2f1ec, 0.004, 0.014, SANS, middle=True, width=ww)
        for s, c in ((0.75, 0xd05a50), (1.35, 0xf2f1ec)): f.block(k, 'wall', s, s + 0.42, 0, 0.015, 1.28, 1.58, c, 0.05, flat=True)
    for s, o, y1 in ((0, -1, 11.75), (w, 1, 11.0)): f = Face((s, 0), (s, -d)) if o > 0 else Face((s, -d), (s, 0)); f.rect(k, 'wall', 0, d, y0, 8.25 - 0.22 * o, 0, TEALD); f.rect(k, 'wall', 0, d, 8.25 - 0.22 * o, y1, 0, shade(YELLOW, 0.92))
    for i in range(6): s0, s1 = w * i / 6, w * (i + 1) / 6; h = lambda s: 11.75 - 0.75 * (0.5 * s / w + 0.5 * (s / w) ** 2); quad(k, 'wall', [(s0, 0, h(s0)), (s1, 0, h(s1)), (s1, -d, h(s1)), (s0, -d, h(s0))], shade(YELLOW, 1.05), (0.3, 0, 1))


def lawn(k):
    """The strip of grass by the hall: the county's map board, the lamp's pole, rings of concrete with flowers in them."""
    OR = 0xe5a24c; f = Face((-5.9, -23.55), (-5.9, -20.75)); y = 0.0; f.block(k, 'wall', 0, 2.8, -0.03, 0.03, y + 0.85, y + 2.9, OR); f.rect(k, 'lit', 0.12, 1.75, y + 1.0, y + 2.55, 0.034, 0xdfe6da); f.rect(k, 'trim', 1.85, 2.7, y + 1.0, y + 2.55, 0.034, 0xf0e2c4)
    label(k, f, 'TARTUMAA', 0.14, y + 2.65, 0.15, 0x4b4348, 0.034, 0.006, SANS, to='trim')
    for i in range(16): s, h, r = 0.25 + 1.3 * rnd('mp', i), y + 1.15 + 1.2 * rnd('mq', i), 0.06 + 0.12 * rnd('mr', i); disc(k, f, s, h, r, 0.036 + 0.0008 * i, (0xb9cfa6, 0xc9d8b6, 0x9fc3cf, 0xe7dcc0)[i % 4], 7, 'trim', r * 0.7)
    for i in range(7): f.rect(k, 'trim', 1.92, 2.3 + 0.35 * rnd('ml', i), y + 1.1 + 0.2 * i, y + 1.14 + 0.2 * i, 0.036, 0x8b7a6b)
    for s in (0.35, 2.45): p = f.at(s, -0.06, 0); post(k, 'wall', p[0], p[1], -0.5, 2.95, 0.07, 0xb9bcbf)
    s, r = -5.65, -24.6; turned(k, [(0.15, -0.4), (0.14, 2.0), (0.1, 8.7)], 9, 0x9d9184, s, r, to='wall'); tube(k, [(s, r, 8.4), (s - 0.35, r + 0.1, 8.95), (s - 1.1, r + 0.3, 9.2)], 0.035, 0x9a9c9f, 6, 'wall'); k.box('wall', s - 1.6, s - 1.05, r + 0.2, r + 0.45, 9.12, 9.26, 0xc4c5c6); k.box('trim', s - 0.4, s + 0.4, r - 0.04, r + 0.04, 8.1, 8.18, 0x77706a)
    for i, (x, z, q) in enumerate(((-8352.8, 14249.0, 0.85), (-8347.1, 14251.0, 0.8), (-8345.2, 14251.6, 0.8), (-8353.0, 14252.4, 0.75), (-8349.7, 14253.5, 0.75), (-8346.9, 14254.2, 0.7), (-8350.6, 14249.5, 0.6))):
        s, r = inv(x, z); g = k.ground(s, r); turned(k, [(q, g - 0.2), (q, g + 0.42), (q - 0.09, g + 0.42), (q - 0.09, g + 0.3), (0.001, g + 0.33)], 16, 0xaaa59e, s, r, to='wall')
        for j in range(5): a = 2.4 * j; petunias(k, s + 0.36 * q * math.cos(a), r + 0.36 * q * math.sin(a), g + 0.42, ('rg', i, j), 0.17, ((0xe0b04f, 0xe8c777), (0xd77f8b, 0xe7a9b0), (0xd9724f, 0xe39a72))[i % 3], 22)


ROAD = At(G, (-8378.55, 14217.3), (0.02, -1.0), 30.05)                                                  # (read from the east)


def arrows(k):
    """The blue direction boards on four posts at the junction."""
    f, b = Face((0, 0), (5.2, 0)), Face((5.2, -0.09), (0, -0.09)); BL, W_ = 0x3f6fae, 0xf0f0ee
    for s in (0.45, 1.75, 3.4, 4.75): post(k, 'wall', s, -0.06, -0.5, 4.0, 0.075, 0xb3b6b9)
    for y, t, way in ((3.42, 'OTEPÄÄ   18', -1), (2.82, 'VILJANDI   61', 1)):
        f.block(k, 'wall', 0, 5.2, 0, 0.03, y, y + 0.55, W_); f.rect(k, 'lit', 0.035, 5.165, y + 0.035, y + 0.515, 0.034, BL); b.rect(k, 'wall', 0, 5.2, y, y + 0.55, -0.055, 0x9ea2a7); label(k, f, t, 2.6, y + 0.16, 0.24, W_, 0.034, 0.008, SANS, middle=True, to='trim')
        x = 0.35 if way < 0 else 4.85; o = way; f.rect(k, 'trim', *sorted((x, x - o * 0.5)), y + 0.245, y + 0.305, 0.037, W_)
        for e in (1, -1): f.quad(k, 'trim', [(x, 0.037, y + 0.275), (x - o * 0.2, 0.037, y + 0.275 + e * 0.17), (x - o * 0.12, 0.037, y + 0.275 + e * 0.2), (x + o * 0.09, 0.037, y + 0.275)], W_)


def trailers(k):
    """The two that are let out by the hour beside the sign, white covers with teal leaves."""
    for i, (x, z) in enumerate(((-8367.1, 14223.4), (-8364.2, 14224.2))):
        s, r = inv(x, z); g = k.ground(s, r); a, b, p, q = s - 1.55, s + 1.55, r - 0.75, r + 0.75; k.box('wall', a, b, p, q, g + 0.42, g + 0.82, TEAL if i else 0xe3e2de)
        C = [(q, 0.82), (q, 1.42), (q - 0.12, 1.66), (q - 0.35, 1.78), (p + 0.35, 1.78), (p + 0.12, 1.66), (p, 1.42), (p, 0.82)]; c = 0xebeae5 if i else 0x63b0b3
        for u, v in zip(C, C[1:]): quad(k, 'wall', [(a, u[0], g + u[1]), (b, u[0], g + u[1]), (b, v[0], g + v[1]), (a, v[0], g + v[1])], c, (0, v[1] - u[1] if False else (u[0] + v[0]) / 2 - r, 0.5 if u[1] != v[1] else 6))
        for e, o in ((a, -1), (b, 1)): poly(k, [(e, y, g + h) for y, h in C], shade(c, 0.95), (o, 0, 0), 'wall'); f = Face((e, q), (e, p)) if o > 0 else Face((e, p), (e, q)); mark(k, f, 0.75, g + 1.28, 0.24, 0.006, TEAL if i else 0xf0f0ec, 'trim')
        for w, f in ((1, Face((a, q), (b, q))), (-1, Face((b, p), (a, p)))):
            for j in range(9): u = 0.25 + 0.32 * j; h = g + 0.98 + 0.28 * rnd('tl', i, j); m = 0.13; f.quad(k, 'trim', [(u - m, 0.004, h), (u, 0.004, h - 0.08), (u + m, 0.004, h + 0.06), (u, 0.004, h + 0.12)], (TEAL, 0x8fc7c4, YELLOW)[j % 3] if i else (0xeef0ec, 0x2f868c, YELLOW)[j % 3])
            for e in (0.1, 0.72): c_ = f.at(s - a + e - 0.4, 0.05, 0); wheel(k, c_[0], c_[1], g + 0.3, 0.3, w)
        tube(k, [(a, r, g + 0.5), (a - 1.15, r, g + 0.46)], 0.04, 0x8f9297, 6, 'wall'); k.box('trim', a - 1.02, a - 0.96, r - 0.03, r + 0.03, g, g + 0.48, 0x77797e)


def wheel(k, s, r, y, R, w):
    n = 12; at = lambda i, q, d: (s + q * math.cos(2 * math.pi * i / n), r + d * w, y + q * math.sin(2 * math.pi * i / n))
    for i in range(n): a = 2 * math.pi * (i + 0.5) / n; quad(k, 'trim', [at(i, R, -0.1), at(i + 1, R, -0.1), at(i + 1, R, 0.08), at(i, R, 0.08)], 0x45444a, (math.cos(a), 0, math.sin(a)))
    poly(k, [at(i, R, 0.08) for i in range(n)], 0x3b3a40, (0, w, 0), 'trim'); poly(k, [at(i, R * 0.6, 0.085) for i in range(n)], 0xc9cacc, (0, w, 0), 'trim')


PAGAR = [unit('house', PG, house, (9.8, -4.0, 4.5), (-6, 24, -12, 6)), unit('cross', X, cross, (9.0, 10.0, 7.5), (4, 14, 4, 16), kinds=('house',)), unit('veranda', PG, veranda, (7.0, 0.5, 1.6), (-5, 19, -10, 5), kinds=('house',)),
         unit('balcony', PG, balcony, (20.4, 1.2, 2.6), (16, 26, -2, 5), kinds=('house',)), unit('shop', PG, shop, (30.0, -11.0, 2.5), (22, 42, -28, 6)), unit('shoproof', X, shoproof, (12.0, 29.6, 5.4), (0, 1, 28, 29), kinds=('house',)),
         unit('canopy', PG, canopy, (35.0, -3.0, 3.0), (28, 41, -16, 5), kinds=('house',)), unit('hall', PG, hall, (11.0, -26.0, 3.0), (-3, 24, -45, -8)), unit('station', PG, station, (-10.0, -43.7, 3.0), (-18, -2, -52, -36)),
         unit('hut', PG, hut, (-2.6, -46.0, 1.6), (-6, 2, -57, -37)), unit('tower', SIGN, tower, (1.2, -0.2, 6.0), (-2, 5, -3, 3)), unit('lawn', PG, lawn, (-2.0, -26.0, 1.6), (-8, 6, -38, -19)),
         unit('arrows', ROAD, arrows, (2.6, 0, 2.2), (-1, 6, -2, 2)), unit('trailers', PG, trailers, (-25, -14.0, 1.0), (-29, -21, -18, -10))]

FILES = {'pagar': PAGAR}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
