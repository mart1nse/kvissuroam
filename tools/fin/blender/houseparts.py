"""The parts Hämeenlinna's houses share, made once in Blender with their contact shade baked (Martin, 22 Dec 2026: "go all
in on the city aswell and start doing the whole city, use blender for immersion"): porches, canopies, entrances, balconies,
gutters and downpipes, ladders, chimney caps, window casings, awnings, letter boxes. A kit, not a model a house: the game
(src/world/hml/houseparts.js) sets copies of them on the doors, windows and eaves that src/world/hml/houses.js draws.

    /path/to/python-with-bpy tools/fin/blender/houseparts.py [--samples 48]

Every unit's frame: u along the wall from the thing's middle, +v out of the wall (its face at v 0), y up from the ground
floor (the ground 0.45 m under it) or as said at the unit. PAINT faces take the copy's own colour. One picture of shade
for all of them (512 px), one file: houseparts.bin = count, then a unit after the other: corners, then a corner each
Int16 u, y, v (1/200 m), 0; Int8 normal, 0; Uint8 sRGB colour, 255 or 0 where the copy's colour goes; Uint16 the shade's place.
"""
import hashlib
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                                      # noqa: E402
import bpy                                        # noqa: E402
import build as B                                 # noqa: E402
from build import Kit, lathe, OUT                 # noqa: E402

PAINT = 0xff00ff
CONC, STEEL, DARK, RUNG = 0xb4b1ac, 0x9a9ea2, 0x4a4d52, 0x7f8387
WOOD, ROOF = 0x7d6a5c, 0x63656c
LIT = [0xff, 0xf0, 0xcf]                          # a lamp's glass


def tube(k, kind, path, r, n, col):
    """A pipe along points (u, v, y)."""
    verts, faces, outs = [], [], []
    for j, p in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        t = [b[i] - a[i] for i in range(3)]
        l = math.sqrt(sum(x * x for x in t)) or 1
        t = [x / l for x in t]
        up = (0, 0, 1) if abs(t[2]) < 0.8 else (1, 0, 0)
        s = [t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]]
        l = math.sqrt(sum(x * x for x in s)); s = [x / l for x in s]
        w = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]]
        for i in range(n):
            q = 2 * math.pi * (i + 0.5) / n
            verts.append(tuple(p[c] + r * (math.cos(q) * s[c] + math.sin(q) * w[c]) for c in range(3)))
    for j in range(len(path) - 1):
        m0 = [(path[j][c] + path[j + 1][c]) / 2 for c in range(3)]
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            m = [sum(verts[x][c] for x in f) / 4 for c in range(3)]
            faces.append(f); outs.append(tuple(m[c] - m0[c] for c in range(3)))
    k.parts[kind].append(('smooth', (verts, faces, outs), col))


def lamp(k, u, y):
    k.box('metal', u - 0.045, u + 0.045, 0, 0.05, y - 0.1, y + 0.12, DARK)
    k.box('slats', u - 0.06, u + 0.06, 0.05, 0.17, y - 0.12, y + 0.05, 0xfff0cf)
    k.box('metal', u - 0.08, u + 0.08, 0, 0.19, y + 0.05, y + 0.08, DARK)


def landing(k, w, d, col=CONC):
    """A landing w wide and d deep before the door, down to where any ground is."""
    k.box('wall', -w / 2, w / 2, 0, d, -2.4, -0.03, col)


def step(k):
    """One step 1.6 m wide, its top at y 0, its back at v 0: the game lays as many down to the ground as the house needs."""
    k.box('wall', -0.8, 0.8, -0.05, 0.31, -0.6, 0.0, CONC)
    k.box('wall', -0.8, 0.8, 0.27, 0.325, -0.035, 0.004, 0xc6c3be)


def frame(k, hw, h, col=PAINT, w=0.09, t=0.05):
    for s in (-1, 1):
        k.box('wall', s * hw, s * (hw + w), 0, t, 0, h + w, col)
    k.box('wall', -hw, hw, 0, t, h, h + w, col)


def porch(k):
    """A wooden house's porch: a gabled roof on two posts, boarded gable, railings, a landing with steps."""
    landing(k, 1.9, 1.35)
    frame(k, 0.52, 2.12)
    for s in (-1, 1):
        k.box('wall', s * 0.93 - 0.05, s * 0.93 + 0.05, 1.2, 1.3, -0.03, 2.3, PAINT)
        k.box('wall', s * 0.93 - 0.05, s * 0.93 + 0.05, 0.0, 0.06, -0.03, 2.3, PAINT)
        k.box('wall', s * 0.93 - 0.045, s * 0.93 + 0.045, 0.06, 1.3, 0.86, 0.94, PAINT)
        k.box('wall', s * 0.93 - 0.03, s * 0.93 + 0.03, 0.06, 1.3, 0.1, 0.16, PAINT)
        for i in range(9):
            v = 0.17 + i * 0.125
            k.box('slats', s * 0.93 - 0.018, s * 0.93 + 0.018, v, v + 0.045, 0.16, 0.86, PAINT)
        k.box('wall', s * 0.93 - 0.05, s * 0.93 + 0.05, 0.0, 1.38, 2.3, 2.42, PAINT)
        # the brace between post and beam
        k.poly('wall', [[(s * 0.88, 1.22, 1.95), (s * 0.55, 1.22, 2.32), (s * 0.55, 1.28, 2.32), (s * 0.88, 1.28, 1.95)],
                        [(s * 0.88, 1.28, 1.95), (s * 0.55, 1.28, 2.32), (s * 0.63, 1.28, 2.32), (s * 0.88, 1.28, 2.05)]], PAINT, (0, 0.3, -1))
    k.box('wall', -0.98, 0.98, 1.22, 1.3, 2.3, 2.42, PAINT)
    # its roof: two slopes 0.07 thick, the ridge along v
    e, r, d = 1.2, 3.02, 1.55
    ye = 2.38
    for s in (-1, 1):
        n = (s * (r - ye), 0, e)
        k.poly('metal', [[(s * e, 0, ye), (s * e, d, ye), (0, d, r), (0, 0, r)]], ROOF, (n[0], 0, n[2]))
        k.poly('wall', [[(s * e, 0, ye - 0.07), (s * e, d, ye - 0.07), (0, d, r - 0.07), (0, 0, r - 0.07)]], 0xb9b4aa, (-n[0], 0, -n[2]))
        k.poly('wall', [[(s * e, d, ye - 0.14), (0, d, r - 0.14), (0, d, r + 0.015), (s * e, d, ye + 0.015)]], PAINT, (0, 1, 0))
        k.poly('wall', [[(s * e, 0, ye - 0.07), (s * e, d, ye - 0.07), (s * e, d, ye), (s * e, 0, ye)]], PAINT, (s, 0, 0))
        for i in range(1, 4):                                        # the standing seams
            v = d * i / 4
            k.poly('slats', [[(s * e, v - 0.012, ye + 0.03), (s * e, v + 0.012, ye + 0.03), (0, v + 0.012, r + 0.03), (0, v - 0.012, r + 0.03)]], 0x5b5d63, (0, 0, 1))
    # the gable, boarded
    k.poly('wall', [[(-1.0, 1.26, 2.42), (1.0, 1.26, 2.42), (0, 1.26, r - 0.12)]], PAINT, (0, 1, 0))
    for i in range(-5, 6):
        u = i * 0.16
        k.poly('slats', [[(u - 0.008, 1.265, 2.42), (u + 0.008, 1.265, 2.42), (u + 0.008, 1.265, 2.42 + (1 - abs(u)) * 0.46), (u - 0.008, 1.265, 2.42 + (1 - abs(u)) * 0.46)]], 0x8a857c, (0, 1, 0))
    lamp(k, 0.72, 1.9)


def canopy(k):
    """A brick house's door: a flat canopy on two tie rods, a landing with one step, a steel handrail."""
    landing(k, 1.7, 1.15)
    frame(k, 0.5, 2.1, 0x5a4a40)
    k.box('wall', -0.95, 0.95, 0, 1.05, 2.42, 2.52, 0x7b7672)
    k.box('metal', -0.98, 0.98, 1.05, 1.08, 2.38, 2.56, PAINT)
    for s in (-1, 1):
        k.box('metal', s * 0.95, s * 0.98, 0, 1.08, 2.38, 2.56, PAINT)
        tube(k, 'slats', [(s * 0.8, 0.02, 3.05), (s * 0.8, 0.95, 2.54)], 0.012, 4, DARK)
    k.box('metal', -0.95, 0.95, 0, 1.05, 2.52, 2.55, ROOF)
    tube(k, 'metal', [(0.78, 0.12, -0.03), (0.78, 0.12, 0.9), (0.78, 1.08, 0.9), (0.78, 1.08, -0.03)], 0.02, 6, STEEL)
    tube(k, 'metal', [(0.78, 0.14, 0.45), (0.78, 1.06, 0.45)], 0.014, 4, STEEL)
    k.box('wall', -0.46, 0.46, 0.18, 0.72, -0.03, -0.012, 0x4b4744)             # the doormat
    lamp(k, -0.72, 1.95)


def stairdoor(k):
    """A block's entrance: a concrete canopy on a post, a screen wall, the bell panel, a grating, a bin."""
    k.box('wall', -1.7, 1.7, 0, 1.7, -2.4, -0.02, CONC)
    k.box('wall', -1.65, 1.65, 0, 1.65, 2.62, 2.8, 0xc9c6c0)
    k.box('metal', -1.68, 1.68, 1.65, 1.68, 2.58, 2.86, PAINT)
    for s in (-1, 1):
        k.box('metal', s * 1.65, s * 1.68, 0, 1.68, 2.58, 2.86, PAINT)
    lathe(k, 'metal', 1.4, 1.42, [(0.045, -0.02), (0.045, 2.62)], 8, DARK)
    k.box('wall', -1.62, -1.5, 0, 1.45, -0.02, 2.62, PAINT)
    frame(k, 0.88, 2.36, 0x54585e, 0.08, 0.07)
    k.box('metal', -0.03, 0.03, 0.0, 0.03, 0.0, 2.36, 0x54585e)
    for s in (-1, 1):
        k.box('metal', s * 0.1 - 0.012, s * 0.1 + 0.012, 0.05, 0.075, 0.8, 1.35, STEEL)
    k.box('metal', 1.06, 1.24, 0, 0.04, 1.2, 1.62, STEEL)                                # the bells
    for i in range(5):
        k.box('slats', 1.09, 1.21, 0.04, 0.045, 1.25 + i * 0.07, 1.29 + i * 0.07, 0xe8e4d8)
    k.box('slats', -0.7, 0.7, 0.25, 0.95, -0.02, -0.01, DARK)
    k.box('metal', -0.35, 0.35, 0.55, 0.85, 2.57, 2.62, 0xfff0cf)                       # the light in the canopy
    lathe(k, 'metal', 1.25, 0.45, [(0.15, -0.02), (0.17, 0.05), (0.17, 0.62), (0.11, 0.7)], 10, 0x5c6b5e)


W = 3.0                                          # a balcony's width in its unit: the game stretches it to the wall's column


def balc_solid(k):
    """The sixties' and seventies' balcony: side walls from floor to floor (2.8 m), a panel for a railing."""
    k.box('wall', -W / 2, W / 2, 0, 1.45, -0.18, 0.0, 0xb8b5af)
    for s in (-1, 1):
        k.box('wall', s * (W / 2 - 0.14), s * W / 2, 0, 1.38, 0.0, 2.62, 0xc4c1bb)
    k.box('wall', -W / 2 + 0.16, W / 2 - 0.16, 1.36, 1.43, 0.09, 1.02, PAINT)
    for i in range(1, 9):                                                                # the panel's ribs
        u = -W / 2 + 0.16 + (W - 0.32) * i / 9
        k.box('slats', u - 0.012, u + 0.012, 1.43, 1.436, 0.09, 1.02, 0x77716a)
    tube(k, 'metal', [(-W / 2 + 0.14, 1.39, 1.1), (W / 2 - 0.14, 1.39, 1.1)], 0.025, 6, STEEL)
    # what stands on it: a chair and a flower box
    k.box('wall', 0.5, 0.95, 0.5, 0.95, 0.38, 0.43, 0xd9d4c8)
    k.box('wall', 0.5, 0.95, 0.5, 0.55, 0.43, 0.9, 0xd9d4c8)
    k.box('wall', -1.1, -0.2, 1.2, 1.35, 0.8, 0.98, 0x7a6a58)
    for i in range(6):
        lathe(k, 'slats', -1.02 + i * 0.15, 1.27, [(0.07, 0.98), (0.09, 1.06), (0.001, 1.16)], 5, [0x5f7f4e, 0x6c8a55, 0xb8566a][i % 3])


def balc_rail(k):
    """The fifties' balcony: a thin slab, a railing of upright bars in front of a sheet at the sides."""
    k.box('wall', -W / 2, W / 2, 0, 1.15, -0.14, 0.0, 0xbdb9b0)
    k.box('metal', -W / 2, W / 2, 1.1, 1.14, 0.98, 1.02, DARK)
    k.box('metal', -W / 2, W / 2, 1.1, 1.13, 0.1, 0.13, DARK)
    for i in range(24):
        u = -W / 2 + 0.02 + (W - 0.04) * i / 23
        k.poly('slats', [[(u - 0.009, 1.12, 0.1), (u + 0.009, 1.12, 0.1), (u + 0.009, 1.12, 1.0), (u - 0.009, 1.12, 1.0)]], DARK, (0, 1, 0))
        k.poly('slats', [[(u - 0.009, 1.115, 0.1), (u + 0.009, 1.115, 0.1), (u + 0.009, 1.115, 1.0), (u - 0.009, 1.115, 1.0)]], DARK, (0, -1, 0))
    for s in (-1, 1):
        k.box('metal', s * (W / 2 - 0.03), s * W / 2, 0, 1.14, 0.1, 1.02, PAINT)
    k.box('wall', -0.9, -0.3, 0.15, 0.5, 0.0, 0.42, 0x8c7a66)
    lathe(k, 'wall', 0.8, 0.6, [(0.13, 0.0), (0.17, 0.3), (0.15, 0.31)], 8, 0xa8644a)
    lathe(k, 'slats', 0.8, 0.6, [(0.16, 0.3), (0.24, 0.55), (0.14, 0.8), (0.001, 0.92)], 7, 0x64824f)


def balc_glass(k):
    """The later blocks' balcony: a deep slab, a panel, and glazing over it to the floor above (its bars; the panes slid open)."""
    k.box('wall', -W / 2, W / 2, 0, 1.6, -0.2, 0.0, 0xc6c4c0)
    k.box('metal', -W / 2, W / 2, 1.6, 1.63, -0.24, 0.04, 0x8f9296)
    k.box('wall', -W / 2 + 0.04, W / 2 - 0.04, 1.52, 1.57, 0.06, 0.98, PAINT)
    for s in (-1, 1):
        k.box('wall', s * (W / 2 - 0.09), s * (W / 2 - 0.04), 0, 1.57, 0.06, 0.98, PAINT)
        k.box('metal', s * (W / 2 - 0.08), s * (W / 2 - 0.03), 1.5, 1.56, 0.98, 2.66, 0x8f9296)
        k.box('metal', s * (W / 2 - 0.08), s * (W / 2 - 0.03), 0, 0.05, 0.98, 2.66, 0x8f9296)
    k.box('metal', -W / 2 + 0.03, W / 2 - 0.03, 1.48, 1.58, 0.98, 1.03, 0x8f9296)
    k.box('metal', -W / 2 + 0.03, W / 2 - 0.03, 1.48, 1.58, 2.6, 2.68, 0x8f9296)
    for i in range(1, 5):
        u = -W / 2 + W * i / 5
        k.box('slats', u - 0.012, u + 0.012, 1.52, 1.54, 1.03, 2.6, 0xaab0b6)
    # panes folded to one side, their edges bright
    for i in range(3):
        k.box('slats', W / 2 - 0.2 - i * 0.05, W / 2 - 0.19 - i * 0.05, 1.0, 1.52, 1.05, 2.58, 0xb9c4cc)
    k.box('wall', -1.1, -0.65, 0.4, 0.85, 0.4, 0.45, 0x55504a)
    k.box('wall', -1.1, -0.65, 0.4, 0.45, 0.45, 0.9, 0x55504a)


def gutter(k):
    """A metre of half-round gutter: its middle at v 0.07 out from the eaves' board, its rim at y 0. Stretched along u."""
    n, r = 6, 0.065
    pts = [(0.075 - r * math.cos(math.pi * i / n), -r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    q = [[(-0.5, a[0], a[1]), (0.5, a[0], a[1]), (0.5, b[0], b[1]), (-0.5, b[0], b[1])] for a, b in zip(pts, pts[1:])]
    for i, f in enumerate(q):
        a = math.pi * (i + 0.5) / n
        k.poly('metal', [f], PAINT, (0, -math.cos(a), -math.sin(a)))
        k.poly('slats', [f], 0x4a4a4c, (0, math.cos(a), math.sin(a)))


def pipe(k):
    """A metre of downpipe, 90 mm, 0.1 off the wall, from y 0 up. Stretched along y."""
    lathe(k, 'metal', 0, 0.1, [(0.045, 0.0), (0.045, 1.0)], 8, PAINT)


def pipetop(k):
    """The swan neck: from under the gutter (v 1, y 0) in to the wall (v 0.1, y -0.45). Stretched along v to the eaves' reach."""
    tube(k, 'metal', [(0, 1.0, 0.0), (0, 1.0, -0.1), (0, 0.1, -0.36), (0, 0.1, -0.5)], 0.045, 8, PAINT)


def pipeshoe(k):
    """Its foot: a bend out over the ground (y 0), and the clip over it."""
    tube(k, 'metal', [(0, 0.1, 0.5), (0, 0.1, 0.22), (0, 0.16, 0.12), (0, 0.3, 0.06)], 0.046, 8, PAINT)
    k.box('metal', -0.06, 0.06, 0.0, 0.16, 0.42, 0.45, DARK)


def ladder(k):
    """2.4 m of the ladder every Finnish house has up its wall and on over its roof: 0.15 m off it, eight rungs."""
    for s in (-1, 1):
        k.box('metal', s * 0.2 - 0.02, s * 0.2 + 0.02, 0.13, 0.16, 0.0, 2.4, RUNG)
        k.box('slats', s * 0.2 - 0.012, s * 0.2 + 0.012, 0.0, 0.14, 1.1, 1.13, RUNG)
    for i in range(8):
        k.box('slats', -0.2, 0.2, 0.132, 0.158, 0.15 + i * 0.3, 0.176 + i * 0.3, RUNG)


def cap(k):
    """A chimney's sheet-metal cap, over a head 0.8 by 0.6 (its top at y 0): a skirt, four legs, a low roof. Stretched to fit."""
    k.box('metal', -0.45, 0.45, -0.35, 0.35, -0.14, 0.02, 0x3c3e42)
    for u in (-0.36, 0.36):
        for v in (-0.26, 0.26):
            k.box('slats', u - 0.02, u + 0.02, v - 0.02, v + 0.02, 0.02, 0.24, 0x3c3e42)
    p = [(-0.5, -0.4), (0.5, -0.4), (0.5, 0.4), (-0.5, 0.4)]
    for i in range(4):
        a, b = p[i], p[(i + 1) % 4]
        o = (a[0] + b[0], a[1] + b[1], 1.6)
        k.poly('metal', [[(a[0], a[1], 0.24), (b[0], b[1], 0.24), (0, 0, 0.38)]], 0x4a4d52, o)
    k.poly('metal', [[(a, b, 0.235) for a, b in p]], 0x2c2e31, (0, 0, -1))


def casing(k):
    """A wooden house's window boards round an opening 1 by 1 (from u -0.5, y 0): sides, a head with its drip board, a sill."""
    for s in (-1, 1):
        k.box('wall', s * 0.5, s * 0.62, 0, 0.032, -0.02, 1.02, PAINT)
    k.box('wall', -0.66, 0.66, 0, 0.04, 1.0, 1.1, PAINT)
    k.poly('wall', [[(-0.7, 0.0, 1.13), (0.7, 0.0, 1.13), (0.7, 0.085, 1.1), (-0.7, 0.085, 1.1)]], PAINT, (0, 0.2, 1))
    k.poly('wall', [[(-0.7, 0.085, 1.075), (0.7, 0.085, 1.075), (0.7, 0.085, 1.1), (-0.7, 0.085, 1.1)]], PAINT, (0, 1, 0))
    k.box('wall', -0.66, 0.66, 0, 0.055, -0.07, -0.02, PAINT)


def awning(k):
    """A shop's awning 3 m wide: cloth out 1.1 m from y 2.95 down to 2.45, its valance, its arms."""
    n = 6
    for i in range(n):
        a, b = -1.5 + 3.0 * i / n, -1.5 + 3.0 * (i + 1) / n
        c = PAINT if i % 2 == 0 else 0xe9e4d8
        k.poly('wall', [[(a, 0.02, 2.95), (b, 0.02, 2.95), (b, 1.1, 2.45), (a, 1.1, 2.45)]], c, (0, 0.5, 1))
        k.poly('wall', [[(a, 0.02, 2.94), (b, 0.02, 2.94), (b, 1.1, 2.44), (a, 1.1, 2.44)]], c, (0, -0.5, -1))
        k.poly('wall', [[(a, 1.1, 2.45), (b, 1.1, 2.45), (b, 1.1, 2.24), (a, 1.1, 2.24)]], c, (0, 1, 0))
    for s in (-1, 1):
        tube(k, 'slats', [(s * 1.42, 0.02, 2.4), (s * 1.42, 1.06, 2.44)], 0.014, 4, STEEL)


def boxes(k):
    """A street's letter boxes on their rack: five in the post's colours and the owners', a board roof over them. y 0 the ground."""
    for u in (-0.95, 0.95):
        k.box('wall', u - 0.05, u + 0.05, -0.05, 0.05, -0.3, 1.32, WOOD)
    k.box('wall', -1.1, 1.1, -0.04, 0.04, 0.72, 0.8, WOOD)
    k.box('wall', -1.15, 1.15, -0.16, 0.34, 1.3, 1.335, 0x5a5550)
    for i, c in enumerate((0x4f6a55, 0x8a8f94, 0x3d4d63, 0x9b4a40, 0x5c5f63)):
        u = -0.82 + i * 0.41
        k.box('metal', u - 0.17, u + 0.17, -0.05, 0.29, 0.82, 1.1, c)
        k.poly('metal', [[(u - 0.18, -0.06, 1.17), (u + 0.18, -0.06, 1.17), (u + 0.18, 0.31, 1.1), (u - 0.18, 0.31, 1.1)]], c, (0, 0.2, 1))
        k.box('slats', u - 0.12, u + 0.12, 0.29, 0.293, 1.02, 1.05, 0x1e2022)
        k.box('slats', u - 0.06, u + 0.06, 0.29, 0.293, 0.9, 0.95, 0xf2edd9)


# (name, recipe, where the ground lies under it for the shade: None no ground near, whether a wall stands at v 0)
UNITS = [('porch', porch, -0.45, True), ('canopy', canopy, -0.45, True), ('stairdoor', stairdoor, -0.3, True),
         ('balcSolid', balc_solid, None, True), ('balcRail', balc_rail, None, True), ('balcGlass', balc_glass, None, True),
         ('gutter', gutter, None, True), ('pipe', pipe, None, True), ('pipetop', pipetop, None, True), ('pipeshoe', pipeshoe, 0.0, True),
         ('ladder', ladder, None, True), ('cap', cap, None, False), ('casing', casing, None, True), ('awning', awning, None, True), ('boxes', boxes, 0.0, False), ('step', step, -0.16, False)]
STEP = 12.0                                      # metres between two units laid out for the bake


def byte(v):
    """linear light to sRGB, as the game's program reads it back"""
    v = min(1, max(0, v))
    return v * 12.92 if v < 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def bake_units(units, name='houseparts', out_dir=OUT, size=512, flush=False, alphas=None):
    """These units into <out_dir>/<name>.bin and -ao.png, with a line in its manifest.json (tools/tartu/blender/houseparts.py
    bakes Tartu's own set with it). flush: what lies flat on the wall behind it is left out. A face of the lamps' colour has
    254 for the last figure of its colour, not 255: the game may light it. alphas: that figure for other colours, by (r, g, b)."""
    B.OUT = out_dir
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    made, solid = [], []
    for i, (unit, fn, ground, wall) in enumerate(units):
        k = Kit(); fn(k)
        x = i * STEP
        obs = []
        for kind in ('wall', 'metal', 'slats'):
            if not k.parts[kind]:
                continue
            ob = B.make_object(f'{unit}-{kind}', k.parts[kind], -1e9 if ground is None else ground)
            if flush and wall:
                bm = bmesh.new(); bm.from_mesh(ob.data)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > 0.9 and all(v.co.y > -0.004 for v in f.verts)], context='FACES')
                bm.to_mesh(ob.data); bm.free()
            ob.location = (x, 0, 0)
            obs.append((kind, ob))
        made.append((unit, x, obs))
        if ground is not None:
            bpy.ops.mesh.primitive_plane_add(size=10, location=(x, 0, ground)); solid.append(bpy.context.active_object)
        if wall:
            bpy.ops.mesh.primitive_plane_add(size=10, location=(x, 0.002, 0), rotation=(math.pi / 2, 0, 0)); solid.append(bpy.context.active_object)
    # one shade picture for all of them; what is too fine for it reads one open spot
    obs = [ob for _, _, l in made for kind, ob in l if kind != 'slats']
    bpy.context.view_layer.update()
    img = B.bake_ao(obs, size, name, 0.9)
    lit = B.open_spot(img)
    for _, _, l in made:
        for kind, ob in l:
            if kind == 'slats':
                layer = ob.data.uv_layers.new(name='bake')
                for d in layer.data: d.uv = lit
    out = bytearray(struct.pack('<I', len(made)))
    tris = {}
    for unit, x, l in made:
        rows = []
        for kind, ob in l:
            me = ob.data
            me.calc_loop_triangles()
            uv, col = me.uv_layers['bake'].data, me.color_attributes['col'].data
            for t in me.loop_triangles:
                for li in t.loops:
                    n, p, c, q = me.corner_normals[li].vector, me.vertices[me.loops[li].vertex_index].co, col[li].color, uv[li].uv
                    paint = c[0] > 0.99 and c[1] < 0.01 and c[2] > 0.99
                    rgb = [255 if paint else round(byte(v) * 255) for v in (c[0], c[1], c[2])]
                    rows.append(struct.pack('<hhhh bbbb BBBB HH', round(p.x * 200), round(p.z * 200), round(-p.y * 200), 0,
                                            round(n.x * 127), round(n.z * 127), round(-n.y * 127), 0,
                                            *rgb, 0 if paint else (alphas or {}).get(tuple(rgb), 254 if rgb == LIT else 255),
                                            round(min(1, max(0, q.x)) * 65535), round(min(1, max(0, q.y)) * 65535)))
        tris[unit] = len(rows) // 3
        out += struct.pack('<I', len(rows)) + b''.join(rows)
    open(os.path.join(out_dir, f'{name}.bin'), 'wb').write(out)
    man = os.path.join(out_dir, 'manifest.json')
    all_ = json.load(open(man)) if os.path.exists(man) else {}
    all_[name] = {'units': tris, 'bin': len(out), 'ao': os.path.getsize(img), 'aoSize': size, 'hash': hashlib.sha1(bytes(out) + open(img, 'rb').read()).hexdigest()[:12]}
    json.dump(all_, open(man, 'w'), indent=1)
    print(all_[name])


if __name__ == '__main__':
    bake_units(UNITS)
