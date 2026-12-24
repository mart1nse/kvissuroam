"""Rõngu's centre and what lies round its junction (Martin, 23 Dec 2026, with 38 street pictures: "and when pervious steps done, the just
a few streetview pics too from rõngu. detaisl these parts, use of course blender as previously"). Measured on the laser flight of 2022, the
air photographs of 2024 (from above and slanted) and those pictures, each one's camera worked out from points whose place the laser gives.
Set down by src/world/rongu/marks.js, a file each:

    /path/to/python-with-bpy tools/rongu/blender/centre.py [--file keskus] [--samples 48] [--only hall]
"""
import math
import sys

import bpy

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, unit                    # noqa: E402
from places import box4, tuft, halfround                          # noqa: E402
from street import poly                                           # noqa: E402

SANS, HEAVY, SLAB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf', '/usr/share/fonts/opentype/inter/Inter-Black.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'


def label(k, f, text, s, y, size, col, d=0.0, depth=0.05, font=SANS, width=None, middle=False, to='lit', rim=None, slant=0.0, up=0.0, both=False, fine=3):
    """Letters on a Face, s and y their foot at the left (or its middle), size a capital's height. up: how much the line climbs a metre. fine: steps a curve."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body, cu.size, cu.resolution_u, cu.shear, cu.extrude = text, size * 1.37, fine, slant, depth / 2
    cu.font = bpy.data.fonts.load(font, check_existing=True); ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); xs = [p.co.x for p in me.vertices]
    g = width / (max(xs) - min(xs)) if width else 1.0; x0 = (min(xs) + max(xs)) / 2 if middle else min(xs)
    for p in me.polygons:
        n = p.normal
        if (n.z < -0.5 and not both) or (depth < 0.02 and n.z < 0.5): continue
        f.quad(k, to, [(s + (me.vertices[i].co.x - x0) * g, d + me.vertices[i].co.z + depth / 2, y + me.vertices[i].co.y + (me.vertices[i].co.x - x0) * g * up) for i in p.vertices], col if abs(n.z) > 0.5 else (rim or shade(col, 0.6)), (n.x, n.z, n.y))
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)


FIELD = (0x8d8588, 0x6f6a70, 0xa39890, 0x8a6a66, 0x5d5a62, 0x9b8078, 0x7c7f86, 0xb0a69c)


def fieldstones(k, f, s0, s1, y0, y1, seed, d=0.0, size=0.42, joint=0.035, mortar=0xb7aca2, proud=0.03, lo=None):
    """A wall of split field stones in pale mortar: each one cut half way to its neighbours, standing a little proud."""
    f.rect(k, 'wall', s0, s1, y0, y1, d, mortar) if lo is None else f.quad(k, 'wall', [(s0, d, y0), (s1, d, y0), (s1, d, lo(s1)), (s0, d, lo(s0))], mortar)
    n, m = max(1, round((s1 - s0) / size)), max(1, round((y1 - y0) / (size * 0.86))); w, h = (s1 - s0) / n, (y1 - y0) / m; C = {}
    for j in range(-1, m + 1):
        for i in range(-1, n + 1): C[i, j] = (s0 + w * (i + 0.5 + 0.5 * (j % 2) - 0.25 + 0.62 * (rnd(seed, i, j) - 0.5)), y0 + h * (j + 0.5 + 0.6 * (rnd(seed, i, j, 1) - 0.5)))
    for j in range(m):
        for i in range(n):
            c = C[i, j]; P = [(s0 + joint, y0 + joint), (s1 - joint, y0 + joint), (s1 - joint, y1 - joint), (s0 + joint, y1 - joint)]
            for a in range(-2, 3):
                for b in range(-2, 3):
                    q = C.get((i + a, j + b))
                    if not q or q is c: continue
                    nx, ny = q[0] - c[0], q[1] - c[1]; l = math.hypot(nx, ny); nx, ny = nx / l, ny / l; e = c[0] * nx + c[1] * ny + l / 2 - joint / 2; out = []
                    for u, v in zip(P, P[1:] + P[:1]):
                        du, dv = u[0] * nx + u[1] * ny - e, v[0] * nx + v[1] * ny - e
                        if du <= 0: out.append(u)
                        if (du < 0) != (dv < 0): t = du / (du - dv); out.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
                    P = out
                    if len(P) < 3: break
                if len(P) < 3: break
            P = [p for z, p in enumerate(P) if math.dist(p, P[z - 1]) > 0.02]
            if len(P) < 3: continue
            if lo and any(p[1] > lo(p[0]) for p in P): continue
            col = shade(FIELD[int(rnd(seed, i, j, 2) * len(FIELD))], 0.85 + 0.3 * rnd(seed, i, j, 3)); mx, my = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); I = [(mx + (x - mx) * 0.86, my + (y - my) * 0.86) for x, y in P]
            f.quad(k, 'stone', [(x, d + proud, y) for x, y in I], col)
            for (a, b), (e, g) in zip(zip(P, P[1:] + P[:1]), zip(I, I[1:] + I[:1])): f.quad(k, 'stone', [(a[0], d + 0.004, a[1]), (b[0], d + 0.004, b[1]), (g[0], d + proud, g[1]), (e[0], d + proud, e[1])], shade(col, 0.84), ((a[0] + b[0]) / 2 - mx, 0.6, (a[1] + b[1]) / 2 - my))


def freewall(k, s0, s1, r0, r1, y0, y1, seed, cap=0xa39a94, **kw):
    """A wall of field stones that stands by itself, a flat stone on its top."""
    for i, f in enumerate(box4(s0, s1, r0, r1)): fieldstones(k, f, 0, f.len, y0, y1, (seed, i), **kw)
    k.box('wall', s0 - 0.05, s1 + 0.05, r0 - 0.05, r1 + 0.05, y1, y1 + 0.07, cap)


# ================================================================== the community centre: ochre boards and glass under a long steel roof, its name along the
# edge, the clock on the frame through it. y 0 at world 30.3 (the laser's heights less 0.23)
OCHRE, OLDOCHRE, STEEL, STEELD, ROOF = 0xd0bb84, 0xa8946c, 0x74757b, 0x5a5b62, 0x4d4a52
K = Ground('keskus', (-8366.0, 14128.0), (0.98507, -0.17217), 30.3)
KOGU = At(K, (-8385.5, 14139.6), (0.98507, -0.17217), 30.3)
EDGE = lambda a: 5.0 - (a + 3.2) * 0.0826                                 # (the long roof's front edge: 9 m deep at one end and 6 at the other)


def stars(k, f, s0, s1, y0, y1, col, d=0.004, pitch=0.98, r=0.36, seed=0):
    """The sheet's pattern: eight slits to a star, in rows set off by half."""
    n, m = max(1, int((s1 - s0) / pitch)), max(1, int((y1 - y0) / (pitch * 0.62)))
    for j in range(m):
        for i in range(n + 1):
            x, y = s0 + (s1 - s0) * (i + 0.5 * (j % 2)) / n, y0 + (y1 - y0) * (j + 0.5) / m
            if not s0 + r < x < s1 - r: continue
            for q in range(8):
                a = math.pi * q / 4; c, s = math.cos(a), math.sin(a); w = 0.028; p0, p1 = (0.13, r * 0.8) if q % 2 else (0.1, r)
                f.quad(k, 'trim', [(x + c * p0 + s * w, d, y + s * p0 - c * w), (x + c * p1 + s * w, d, y + s * p1 - c * w), (x + c * p1 - s * w, d, y + s * p1 + c * w), (x + c * p0 - s * w, d, y + s * p0 + c * w)], col)


def sheets(k, f, s0, s1, y0, y1, col, seed, w=1.05, d=0.0, to='wall'):
    n = max(1, round((s1 - s0) / w))
    for i in range(n): f.rect(k, to, s0 + (s1 - s0) * i / n + 0.006, s0 + (s1 - s0) * (i + 1) / n - 0.006, y0, y1, d, shade(col, 0.95 + 0.08 * rnd(seed, i)))
    for i in range(1, n): f.rect(k, 'trim', s0 + (s1 - s0) * i / n - 0.006, s0 + (s1 - s0) * i / n + 0.006, y0, y1, d, shade(col, 0.6))


def kk_house(k):
    boards = upright(OCHRE, OLDOCHRE, 'kk', 0.17, 0.1, amt=0.5); g0, band = 0.12, 3.12
    # the west block, its long side to the side road: a strip of glass under a band of boards, the hall at its back higher
    west, south = Face((0, -21.3), (0, -0.2)), Face((0, -0.2), (11.6, -0.2)); hi = 5.2
    wall(k, west, 2.6, 5.3, [(3.4, 6.27, boards)]); wall(k, west, 0, 2.6, [(1.2, 6.27, boards)]); wall(k, west, 5.3, 21.1, [(band, 4.27, boards)])
    k.box('stone', -0.03, 0.3, -21.3, -18.7, -0.6, 1.2, 0x8f8a88)
    for a, b, y in ((2.6, 5.3, 3.4), (5.3, 21.1, band)):
        T.panes_on(k, west, dense([a, b], 1.32), [0.35, 1.05, y], -0.1, 0x3e4046, T.sky(('kkw', a), 0.08), w=0.05, t=0.07, edge=0.06)
        T.hollow(k, west, a, b, 0.35, y, 0, 0.1, 0x55565c)
    west.rect(k, 'wall', 2.6, 21.1, -0.6, 0.35, 0.0, 0x6d6a70)
    # its front under the roof: a corner of glass, then boards down to the ground
    wall(k, south, 0, 6.45, [(3.13, hi, boards)]); wall(k, south, 6.45, 11.6, [(-0.4, hi, boards)], [(8.9, 9.8, g0, 2.25)])
    T.panes_on(k, south, [0, 1.3, 2.6, 3.9, 5.2, 6.45], [0.35, 1.05, 3.13], -0.1, 0x3a3b41, T.sky('kks', 0.05), w=0.06, t=0.07, edge=0.07); T.hollow(k, south, 0, 6.45, 0.35, 3.13, 0, 0.1, 0x55565c); south.rect(k, 'wall', 0, 6.45, -0.4, 0.35, 0, 0x6d6a70)
    door(k, south, (8.9, 9.8, g0, 2.25), 0x5a4a48, None, style='plain', seed='kkd')
    side = Face((11.6, -0.2), (11.6, -2.2)); wall(k, side, 0, 2.0, [(-0.4, hi, boards)])
    # the long low block: a red-brown door, a strip of windows over a wall of field stones with a bench, the doors, boards to its end
    long = Face((11.6, -2.2), (26.7, -2.2)); X = lambda a: a - 11.6; top_ = 4.18
    wall(k, long, 0, 15.1, [(3.25, top_, boards)]); wall(k, long, X(23.0), 15.1, [(-0.2, 3.25, boards)]); wall(k, long, 0, X(13.0), [(-0.2, 3.25, boards)], [(0.2, 1.15, g0, 2.2)])
    door(k, long, (0.2, 1.15, g0, 2.2), 0x7a4640, 0x4a4046, 0.05, style='plain', seed='kk2')
    fieldstones(k, long, X(13.0), X(18.4), -0.2, 2.25, 'kkf'); long.block(k, 'wall', X(13.0), X(18.4), 0, 0.06, 2.25, 2.31, 0x5c5b60)
    T.panes_on(k, long, dense([X(13.0), X(18.4)], 1.1), [2.31, 3.25], -0.06, 0x3e4046, T.sky('kkr'), w=0.05, t=0.06, edge=0.05)
    long.rect(k, 'wall', X(18.4), X(23.0), 2.95, 3.25, 0.0, 0x47484e)
    T.panes_on(k, long, [X(a) for a in (18.4, 19.35, 20.3, 21.25, 22.1, 23.0)], [g0, 2.2, 2.95], -0.06, 0x3a3b41, T.sky('kkg', 0.12), w=0.07, t=0.07, edge=0.08)
    for a in (20.18, 20.42): long.block(k, 'trim', X(a) - 0.015, X(a) + 0.015, 0.0, 0.05, 0.75, 1.55, 0xc9c9cc, 0.004)
    for s, w, c in ((10.35, 0.42, 0xd8d2c4), (12.05, 0.5, 0xc9cdd0)): f = long if s > 11.6 else south; f.rect(k, 'lit', s - (11.6 if s > 11.6 else 0), s - (11.6 if s > 11.6 else 0) + w, 1.35, 1.95, 0.02, c)
    # a street name, its bench, the machine for parcels
    b = Face((24.6, -2.17), (25.5, -2.17)); b.rect(k, 'lit', 0, 0.9, 2.5, 2.7, 0, 0x2b4f9c); label(k, b, 'Tartu mnt', 0.45, 2.56, 0.09, 0xf0f0f0, 0.002, 0.0, middle=True)
    for a in (13.3, 15.75):
        for r in (-1.72, -1.6, -1.48, -1.36): k.box('wood', a, a + 2.35, r - 0.05, r + 0.05, 0.55, 0.6, 0x9a6f55)
        for y in (0.8, 0.95): k.box('wood', a, a + 2.35, -1.84, -1.8, y, y + 0.11, 0x9a6f55)
        for x in (0.2, 1.1, 2.0): k.box('trim', a + x, a + x + 0.05, -1.85, -1.35, 0.0, 0.55, 0x4f5056); k.box('trim', a + x, a + x + 0.05, -1.88, -1.84, 0.5, 1.05, 0x4f5056)
    k.box('wall', 23.7, 25.3, -2.15, -1.6, 0.0, 2.2, 0xc3c5ca); q = Face((23.7, -1.6), (25.3, -1.6))
    for i in range(5):
        for j in range(6): q.block(k, 'wall', 0.03 + 0.31 * i, 0.32 + 0.31 * i, 0, 0.012, 0.12 + 0.34 * j, 0.44 + 0.34 * j, 0x3a3f49 if (i, j) == (2, 3) else 0xd8dade, 0.005, flat=True)
    # what does not show from the street: the backs, boards with a few windows
    for (a, b), y1, hs in ((((26.7, -2.2), (26.7, -8.1)), 4.18, []), (((26.7, -8.1), (11.6, -8.1)), 4.18, [(1.6, 2.5, 1.2, 2.4), (4.2, 5.1, 1.2, 2.4), (7.4, 9.6, 1.0, 2.6), (11.6, 12.5, 0.1, 2.2)]), (((11.6, -8.1), (11.6, -18.9)), 4.27, [(2.2, 4.4, 1.0, 2.6), (6.2, 8.4, 1.0, 2.6)]), (((11.6, -18.9), (8.8, -18.9)), 4.27, []),
                           (((8.8, -18.9), (8.8, -21.3)), 6.27, []), (((8.8, -21.3), (0, -21.3)), 6.27, [(2.0, 4.6, 1.2, 2.8), (6.2, 7.2, 0.1, 2.2)])):
        f = Face(a, b); wall(k, f, 0, f.len, [(-0.5, 0.1, plaster(0x7a7678, seed='kkp')), (0.1, y1, boards)], hs)
        for i, h in enumerate(hs): (win(k, f, h, 0x45464c, None, us=2, seed=('kkb', y1, i)) if h[2] > 0.5 else door(k, f, h, 0x55565c, None, style='plain', seed=i))


def kk_roof(k):
    def flat(P, y, up=0.09):
        poly(k, [(*p, y) for p in P], ROOF, (0, 0, 1), 'wall')
        for a, b in zip(P, P[1:] + P[:1]):
            f = Face(b, a) if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) > 0 else Face(a, b)
            f.block(k, 'wall', -0.03, f.len + 0.03, -0.14, 0.05, y - 0.02, y + up, 0x3f3d44, 0.008)
    flat([(11.6, -2.2), (26.7, -2.2), (26.7, -8.1), (11.6, -8.1)], 4.18); flat([(0, -4.2), (11.6, -4.2), (11.6, -18.9), (8.8, -18.9), (8.8, -16.0), (0, -16.0)], 4.27); flat([(0, -16.0), (8.8, -16.0), (8.8, -21.3), (0, -21.3)], 6.27)
    boards = upright(OCHRE, OLDOCHRE, 'kkh', 0.17, 0.1, amt=0.5)
    for f in (Face((0, -16.0), (8.8, -16.0)), Face((8.8, -16.0), (8.8, -18.9))): wall(k, f, 0, f.len, [(4.27, 6.27, boards)])
    for s, r, y in ((3.2, -18.8, 6.27), (1.9, -6.4, 4.27), (9.4, -6.8, 4.27), (24.3, -5.6, 4.18)):                    # (roof lights, white)
        k.box('wall', s - 0.75, s + 0.75, r - 0.55, r + 0.55, y, y + 0.32, 0xd6d5d6); k.box('lit', s - 0.62, s + 0.62, r - 0.43, r + 0.43, y + 0.32, y + 0.4, 0xeef0f2)
    for j, r in enumerate((-13.7, -11.6, -9.5)):                                                                       # (three rows of panels to the sun)
        for i in range(8 - 2 * (j == 2)):
            s = 1.5 + 1.08 * i; quad(k, 'glass', [(s, r + 0.7, 4.38), (s + 1.03, r + 0.7, 4.38), (s + 1.03, r - 0.75, 4.82), (s, r - 0.75, 4.82)], shade(0x2c3350, 0.9 + 0.2 * rnd('pv', i, j)), (0, 0.3, 1)); quad(k, 'trim', [(s, r - 0.76, 4.3), (s + 1.03, r - 0.76, 4.3), (s + 1.03, r - 0.76, 4.82), (s, r - 0.76, 4.82)], 0x8a8b90, (0, -1, 0))
    for s, r in ((6.6, -7.2), (17.5, -6.2)): turned(k, [(0.16, 4.2), (0.16, 4.75), (0.26, 4.8), (0.26, 4.95), (0.0, 5.0)], 8, 0x9a9ca2, s, r, to='trim')


def kk_canopy(k):
    A, B, C, D = (-3.2, EDGE(-3.2)), (31.9, EDGE(31.9)), (31.9, -4.15), (-3.2, -4.15); y0, y1 = 5.27, 5.77; n = 17
    lerp2 = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for i in range(n):
        a, b, c, d = lerp2(A, B, i / n), lerp2(A, B, (i + 1) / n), lerp2(D, C, (i + 1) / n), lerp2(D, C, i / n)
        quad(k, 'wall', [(*a, y1), (*b, y1), (*c, y1), (*d, y1)], shade(ROOF, 0.96 + 0.08 * rnd('kc', i)), (0, 0, 1)); quad(k, 'wall', [(*a, y0 + 0.06), (*b, y0 + 0.06), (*c, y0 + 0.06), (*d, y0 + 0.06)], 0x9d9ca2, (0, 0, -1))
        if i: k.box('trim', a[0] - 0.02, a[0] + 0.02, D[1] + 0.05, a[1] - 0.05, y1, y1 + 0.035, shade(ROOF, 1.12)); k.box('trim', a[0] - 0.05, a[0] + 0.05, D[1] + 0.05, a[1] - 0.15, y0 - 0.06, y0 + 0.06, 0x7f8087)
    front, back = Face(A, B), Face(C, D); sheets(k, front, 0, front.len, y0, y1, STEEL, 'kf', 2.05); sheets(k, back, 0, back.len, y0, y1, STEEL, 'kb', 2.05)
    front.quad(k, 'wall', [(0, -0.12, y0), (front.len, -0.12, y0), (front.len, 0, y0), (0, 0, y0)], STEELD, (0, 0, -1)); front.quad(k, 'wall', [(0, -0.12, y0), (front.len, -0.12, y0), (front.len, -0.12, y0 + 0.1), (0, -0.12, y0 + 0.1)], STEELD, (0, -1, 0))
    front.block(k, 'trim', -0.02, front.len + 0.02, -0.1, 0.03, y1, y1 + 0.05, STEELD, 0.006)
    # its name on the edge: under the sheet, on two thin rails
    s = lambda a: (a + 3.2) / (31.9 + 3.2) * front.len
    label(k, front, 'RÕNGU KOGUKONNAKESKUS', s(14.55), 4.44, 0.68, 0xe9e7e6, -0.02, 0.07, HEAVY, s(30.15) - s(14.55), rim=0x8f8f94, both=True)
    for y in (4.58, 5.0): front.block(k, 'trim', s(14.3), s(30.4), -0.07, -0.03, y, y + 0.03, 0x6d6e74, 0.004)
    for a in range(15, 31, 3): front.block(k, 'trim', s(a), s(a) + 0.03, -0.07, -0.03, 4.55, y0, 0x6d6e74, 0.004)
    # its two ends: sheets of steel cut in stars, the one to the side road held off the ground
    east, west = Face(B, C), Face(D, A)
    for f, lo, hole, inn in ((east, -0.3, 0x43454d, 0x9da1ab), (west, 1.98, 0x43454d, 0xc5bfc4)):
        sheets(k, f, 0, f.len, lo, y1, STEEL, ('ke', lo), 1.05); stars(k, f, 0.1, f.len - 0.1, lo + 0.45, y1 - 0.25, hole)
        g = Face(f.at(f.len, -0.1, 0)[:2], f.at(0, -0.1, 0)[:2]); g.rect(k, 'wall', 0, g.len, lo, y0, 0, shade(STEELD, 1.05)); stars(k, g, 0.1, g.len - 0.1, lo + 0.45, y1 - 0.25, inn)
        for q in (0, f.len): p = f.at(q, -0.05, 0); post(k, 'wall', p[0], p[1], -0.4, y1, 0.14, STEELD)
        quad(k, 'wall', [f.at(0, 0, lo), f.at(f.len, 0, lo), f.at(f.len, -0.1, lo), f.at(0, -0.1, lo)], STEELD, (0, 0, -1))
    for a in (7.2, 17.3): post(k, 'wall', a, -0.05 if a < 11 else -0.5, -0.2, y0 + 0.06, 0.15, STEEL)
    # the clock's frame, through the roof
    s0, s1, r0, r1, yt = 27.4, 29.3, -2.75, -0.6, 9.97; w = 0.16
    for a in (s0, s1):
        for r in (r0, r1): post(k, 'wall', a, r, -0.2, yt, w, STEEL)
    for y in (7.95, 9.97 - w):
        for r in (r0, r1): k.box('wall', s0, s1, r - w / 2, r + w / 2, y, y + w, STEEL)
        for a in (s0, s1): k.box('wall', a - w / 2, a + w / 2, r0, r1, y, y + w, STEEL)
    for f in (Face((s0 - 0.08, r1 + 0.09), (s1 + 0.08, r1 + 0.09)),):
        f.block(k, 'wall', 0, f.len, -0.1, 0.0, 7.95, yt + 0.02, 0x9a9ca3, 0.01); c, m = f.len / 2, 8.96
        for i in range(12):
            a = math.pi * i / 6; x, y = math.sin(a), math.cos(a); l, h = (0.62, 0.84), 0.035 if i % 3 else 0.055
            f.quad(k, 'trim', [(c + x * l[0] + y * h, 0.012, m + y * l[0] - x * h), (c + x * l[1] + y * h, 0.012, m + y * l[1] - x * h), (c + x * l[1] - y * h, 0.012, m + y * l[1] + x * h), (c + x * l[0] - y * h, 0.012, m + y * l[0] + x * h)], 0x2f3036)
        for a, l, h in ((math.radians(172), 0.46, 0.05), (math.radians(150), 0.7, 0.035)):
            x, y = math.sin(a), math.cos(a); f.quad(k, 'trim', [(c - x * 0.1 + y * h, 0.02, m - y * 0.1 - x * h), (c + x * l + y * h, 0.02, m + y * l - x * h), (c + x * l - y * h, 0.02, m + y * l + x * h), (c - x * 0.1 - y * h, 0.02, m - y * 0.1 + x * h)], 0x2a2b31)
    # between its legs the case with the news
    f = Face((s0 + 0.1, r1), (s1 - 0.1, r1)); f.block(k, 'wall', 0, f.len, -0.09, 0.04, 0.6, 2.55, 0xb9bbc0, 0.02); f.rect(k, 'lit', 0.07, f.len - 0.07, 0.68, 2.47, 0.045, 0xe4e4e2)
    for i, (x, y, a, b, c) in enumerate(((0.2, 1.75, 0.36, 0.5, 0xc9b8a4), (0.64, 1.7, 0.42, 0.58, 0x9fb3c4), (1.14, 1.8, 0.32, 0.45, 0xd9d0c0), (0.24, 1.0, 0.4, 0.55, 0xd7d9de), (0.72, 1.05, 0.3, 0.42, 0xc48f86))): f.rect(k, 'lit', x, x + a, y, y + b, 0.05, c)
    # a rack for bicycles beside it
    for i in range(3): x = 30.1 + 0.42 * i; tube(k, [(x, -0.2, 0.0), (x, -0.2, 0.75), (x, 0.55, 0.75), (x, 0.55, 0.0)], 0.022, 0x55575e, 5)


def kk_wall(k):
    freewall(k, 26.75, 36.9, -2.75, -2.25, -0.4, 2.62, 'kkw')
    k.box('wall', 35.2, 35.75, -2.2, -1.72, 0.3, 1.25, 0x85878d); k.box('trim', 35.24, 35.71, -2.16, -1.76, 1.25, 1.29, 0x5b5c62)
    for x in (31.0, 33.4):                                               # (two lamps in the paving before it)
        k.box('trim', x - 0.1, x + 0.1, -1.95, -1.75, 0.2, 0.34, 0x4c4d54)


# ------------------------------------------------------------------ the market: two stalls of red boards on the paving by the highway's car park
RED, REDD, SHINGLE = 0x97403f, 0x7b3336, 0x47434a
STALL1 = At(K, (-8345.45, 14104.0), (0.648, 0.761), 30.98)
STALL2 = At(K, (-8337.86, 14096.13), (0.648, 0.761), 31.13)


def stall(seed):
    def make(k):
        S0, S1, R, e, yr = -4.75, 4.75, 2.85, 2.28, 3.22; k0 = (yr - e) / R; ws = 4.1                                                        # (roof ends, half its width, eave and ridge over the paving)
        for w in (1, -1):
            slope(k, [(S1, R * w, e), (S0, R * w, e), (S0, 0, yr), (S1, 0, yr)] if w < 0 else [(S0, R, e), (S1, R, e), (S1, 0, yr), (S0, 0, yr)], 'felt', (0, w * k0, 1), (seed, w), col=SHINGLE, rows=0.34, cols=0.95, tone=0.16, old=0x5a5752)
            a, b = (S0, S1) if w > 0 else (S1, S0); quad(k, 'wood', [(a, R * w, e - 0.1), (b, R * w, e - 0.1), (b, 0, yr - 0.1), (a, 0, yr - 0.1)], 0x7d4a45, (0, 0, -1))
            quad(k, 'wood', [(a, R * w, e - 0.14), (b, R * w, e - 0.14), (b, R * w, e), (a, R * w, e)], REDD, (0, w, 0))
            for i in range(9): x = S0 + 0.3 + (S1 - S0 - 0.6) * i / 8; beam(k, 'wood', (x, R * 0.98 * w, e - 0.2), (x, 0, yr - 0.2), 0.07, 0.11, 0x86443f, ends=False)
        for s, o in ((S0, -1), (S1, 1)):                                    # (the gables: boards to the eaves, red bargeboards with a pale edge)
            for w in (1, -1):
                for t, h, c, d in ((0.0, 0.2, RED, 0.03), (0.012, 0.05, 0xc9a7a0, 0.034)):
                    P = [(s + d * o, R * 1.02 * w, e + 0.02 - h - t * 0), (s + d * o, 0, yr + 0.05 - h), (s + d * o, 0, yr + 0.05), (s + d * o, R * 1.02 * w, e + 0.02)]; quad(k, 'wood', P, c, (o, 0, 0))
            x = s - 0.62 * o; f = Face((x, -2.2), (x, 2.2)) if o < 0 else Face((x, 2.2), (x, -2.2))
            H = lambda q: yr - 0.12 - abs(q - 2.2) * k0
            wall(k, f, 0.0, 4.4, [(2.1, 3.2, lap(RED, REDD, (seed, o), 0.13, 0.1))], lo=top(H, 2.2)); g = Face(f.at(4.4, -0.05, 0)[:2], f.at(0, -0.05, 0)[:2]); wall(k, g, 0, 4.4, [(2.1, 3.2, lap(REDD, None, (seed, o, 1), 0.13, 0.1))], lo=top(H, 2.2))
            # the lattice between its two ways in
            for d, n in ((0.0, 1), (-0.05, -1)):
                for p, q in ((1.55, 1.63), (2.77, 2.85)): f.quad(k, 'wood', [(p, d, 0.1), (q, d, 0.1), (q, d, 2.1), (p, d, 2.1)], RED, (0, n, 0))
                for u, v in ((0.05, 0.82), (2.02, 2.1)): f.quad(k, 'wood', [(1.55, d, u), (2.85, d, u), (2.85, d, v), (1.55, d, v)], shade(RED, 0.95), (0, n, 0))
                for j in range(1, 6): f.quad(k, 'trim', [(1.55, d + 0.003 * n, 0.05 + 0.13 * j), (2.85, d + 0.003 * n, 0.05 + 0.13 * j), (2.85, d + 0.003 * n, 0.062 + 0.13 * j), (1.55, d + 0.003 * n, 0.062 + 0.13 * j)], shade(RED, 0.5), (0, n, 0))
            for i in range(-8, 10):
                for sg in (1, -1):                                       # (slats aslant, cut to the panel)
                    L = []; b0 = 1.63 + 0.19 * i if sg > 0 else 1.63 + 0.19 * i
                    for y in (0.82, 2.02): L.append((b0 + (y - 0.82) if sg > 0 else b0 + (2.02 - y), y))
                    (x0, y0), (x1, y1) = L
                    cut = lambda x, X0=x0, Y0=y0, X1=x1, Y1=y1: Y0 + (Y1 - Y0) * (x - X0) / (X1 - X0); lo_, hi_ = max(min(x0, x1), 1.63), min(max(x0, x1), 2.77)
                    if hi_ - lo_ < 0.03: continue
                    for d, n in ((-0.012 - 0.012 * (sg > 0), 1), (-0.036, -1)): f.quad(k, 'trim', [(lo_, d, cut(lo_) - 0.028), (hi_, d, cut(hi_) - 0.028), (hi_, d, cut(hi_) + 0.028), (lo_, d, cut(lo_) + 0.028)], shade(RED, 0.92 + 0.1 * (sg > 0)), (0, n, 0))
        # posts and the counters along both sides, with a way in at the middle of each
        for w in (1, -1):
            for x in (-ws, -1.45, -0.45, 0.45, 1.45, ws) if w > 0 else (-ws, -2.1, -0.45, 0.45, 2.1, ws): post(k, 'wood', x, 2.12 * w, -0.1, 2.32 + 0.1, 0.12, REDD)
            for a, b in ((-ws, -0.45), (0.45, ws)):
                for r, o in ((2.18 * w, w), (1.42 * w, -w)):
                    f = Face((a, r), (b, r)) if o > 0 else Face((b, r), (a, r)); wall(k, f, 0, b - a, [(0.06, 0.84, lap(RED, REDD, (seed, w, a, o), 0.13, 0.12))])
                for x, o in ((a, -1), (b, 1)): quad(k, 'wood', [(x, 1.42 * w, 0.06), (x, 2.18 * w, 0.06), (x, 2.18 * w, 0.84), (x, 1.42 * w, 0.84)], REDD, (o, 0, 0))
                k.box('wood', a - 0.12, b + 0.12, min(1.34 * w, 2.42 * w), max(1.34 * w, 2.42 * w), 0.84, 0.9, 0x3b3438); k.box('trim', a + 0.2, b - 0.2, min(2.2 * w, 2.3 * w), max(2.2 * w, 2.3 * w), 0.5, 0.55, 0x43393d)
        beam(k, 'wood', (-ws, 2.12, 2.2), (ws, 2.12, 2.2), 0.12, 0.14, REDD); beam(k, 'wood', (-ws, -2.12, 2.2), (ws, -2.12, 2.2), 0.12, 0.14, REDD)
        k.box('wood', -2.6, 2.6, -0.32, 0.32, 0.42, 0.48, 0x5d4a46)
        for x in (-2.3, 0, 2.3): k.box('wood', x - 0.05, x + 0.05, -0.28, 0.28, 0, 0.42, 0x4c3d3c)
    return make


SKIP = At(K, (-8331.8, 14092.6), (0.625, 0.78), 31.27)


def skips(k):
    """The yellow skip and the green box for sorted glass beside the stalls."""
    def tub(s, r, L, W, h, col, seed, lean=0.32, lid=None):
        A = [(s - L / 2, r - W / 2), (s + L / 2, r - W / 2), (s + L / 2, r + W / 2), (s - L / 2, r + W / 2)]; B = [(s - L / 2 + lean, r - W / 2 + 0.05), (s + L / 2 - lean, r - W / 2 + 0.05), (s + L / 2 - lean, r + W / 2 - 0.05), (s - L / 2 + lean, r + W / 2 - 0.05)]
        for i in range(4):
            j = (i + 1) % 4; o = ((A[i][0] + A[j][0]) / 2 - s, (A[i][1] + A[j][1]) / 2 - r, -0.1); quad(k, 'wall', [(*B[i], 0.12), (*B[j], 0.12), (*A[j], h), (*A[i], h)], shade(col, 0.9 + 0.1 * (i % 2)), o)
            quad(k, 'trim', [(*A[i], h - 0.12), (*A[j], h - 0.12), (*A[j], h + 0.02), (*A[i], h + 0.02)], shade(col, 1.1), o); a, b = ((A[i][0] + A[j][0] + B[i][0] + B[j][0]) / 4, (A[i][1] + A[j][1] + B[i][1] + B[j][1]) / 4)
        for x in (-0.3, 0.3): f = Face((s + x * L, r + W / 2 + 0.01), (s + x * L + 0.09, r + W / 2 + 0.01)); f.rect(k, 'trim', 0, 0.09, 0.2, h, 0.0, shade(col, 0.75))
        poly(k, [(*p, h - 0.25 if lid is None else h) for p in A], lid if lid is not None else 0x6b5a4c, (0, 0, 1), 'wall'); poly(k, [(*p, 0.12) for p in B], shade(col, 0.6), (0, 0, -1), 'wall')
        for x in (-1, 1): k.box('wood', s + x * L * 0.25 - 0.06, s + x * L * 0.25 + 0.06, r - W / 2, r + W / 2, -0.1, 0.12, 0x7b6455)
    tub(0, 0, 2.7, 1.5, 1.2, 0xc99a3f, 's1'); tub(1.5, -2.5, 2.2, 1.35, 1.45, 0x2f7a5c, 's2', 0.05, 0x2b6b52)
    k.box('wall', 0.9, 1.7, -1.55, -1.0, 0.15, 1.05, 0x4a5f55); k.box('trim', 0.86, 1.74, -1.6, -0.95, 1.05, 1.12, 0x3f5249)


# ------------------------------------------------------------------ the three flags by the car park
FLAGS = At(K, (-8380.0, 14165.6), (0.75, 0.66), 30.25)


def flagpole(k, s, r, y0, h, cols, seed, way=1, w=1.65, hh=1.05, sag=0.35, pole=0xd9dadd):
    """A white pole and its flag, blowing: cols its stripes from the top down."""
    turned(k, [(0.055, y0 - 0.3), (0.05, y0 + h * 0.6), (0.032, y0 + h), (0.0, y0 + h + 0.02)], 7, pole, s, r, to='wall'); turned(k, [(0.0, y0 + h), (0.06, y0 + h + 0.05), (0.0, y0 + h + 0.1)], 6, 0xc9b27a, s, r, to='trim')
    n, m = 7, len(cols); P = lambda i, j: (s + way * w * i / n * (0.94 - 0.1 * j / m), r + 0.13 * math.sin(i * 1.15 + rnd(seed) * 6 + 0.5 * j / m) * (i / n) ** 0.6, y0 + h - 0.12 - hh * j / m - sag * (i / n) ** 1.6)
    for i in range(n):
        for j in range(m):
            for o in (1, -1): quad(k, 'trim', [P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), P(i, j)], shade(cols[j], 0.92 + 0.14 * math.cos(i * 1.15 + rnd(seed) * 6)), (0, o, 0))


EESTI = (0x2f6fb8, 0x26262b, 0xe9e8e6)


def flags(k):
    for i, c in enumerate(((0x2a57a4,) * 3, EESTI, (0x2a57a4, 0xd9b95c, 0x2a57a4))): flagpole(k, -2.0 + 2.0 * i, 0, 0, 7.6, c, ('fl', i), -1)


KESKUS = [unit('house', KOGU, kk_house, (13, -9, 2), (-6, 34, -25, 8)), unit('roof', KOGU, kk_roof, (13, -9, 4), (-6, 34, -25, 8)), unit('canopy', KOGU, kk_canopy, (14, 0, 5), (-6, 36, -8, 10)), unit('wall', KOGU, kk_wall, (32, -2.5, 1.3), (24, 40, -6, 3)),
          unit('stall1', STALL1, stall('s1'), (0, 0, 1.5), (-7, 7, -5, 5)), unit('stall2', STALL2, stall('s2'), (0, 0, 1.5), (-7, 7, -5, 5)), unit('skips', SKIP, skips, (0, -1, 0.6), (-4, 5, -5, 3)), unit('flags', FLAGS, flags, (0, 0, 3), (-5, 5, -3, 3))]

FILES = {'keskus': KESKUS}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
