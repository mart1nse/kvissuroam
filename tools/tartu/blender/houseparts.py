"""The parts the houses of Tartu's centre and Karlova share, made once in Blender with their contact shade baked (Martin,
22 Dec 2026: "include in these areas real life" detail, "use blender to convert"): the boards round a wooden house's
windows, the mouldings, hoods and pediments of the old town's, doorcases and portals, a gateway's stone arch, the tin roofs
over Karlova's doors, steps, iron balconies, eaves' mouldings, gutters and rain pipes, roof ladders, chimney heads,
lanterns, hanging signs, awnings. A kit, not a model a house: src/world/tartu/houseparts.js sets copies of them on the
windows, doors and eaves that src/world/tartu/houses.js draws. The kit and the bake are Hämeenlinna's (tools/fin/blender).

    /path/to/python-with-bpy tools/tartu/blender/houseparts.py [--samples 48]     (pip install bpy==5.3.1, Python 3.13)

A unit's frame: u along the wall from the thing's middle, v out of the wall (its face at v 0), y up from what the unit says.
PAINT takes the copy's own colour. As the photographs of Tähe, Kesk, Salme, Eha, Rüütli, Magasini, Munga and Kompanii have them.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'fin', 'blender'))
from build import lathe                                                                                # noqa: E402
from houseparts import (DARK, PAINT, ROOF, STEEL, awning, bake_units, balc_rail, balc_solid, cap, gutter, ladder,       # noqa: E402
                        pipe, pipeshoe, pipetop, tube)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'tartu', 'bake')
LIT = 0xfff0cf
TIN, TINEDGE = 0x74777b, 0x5e6165
GRANITE, LIME = 0xa39d97, 0xc2bbae
IRON = 0x34363a


def crown(k, kind, hw, y, steps, col=PAINT, ret=True):
    """A moulding across the wall: steps of (depth, height) from y up, each wider by its depth at both ends."""
    for d, h in steps:
        k.box(kind, -hw - (d if ret else 0), hw + (d if ret else 0), 0, d, y, y + h, col)
        y += h
    return y


def slope(k, hw, y0, y1, d, col, lift=0.012):
    """The tin on a moulding's top: from the wall at y1 down to its edge at y0, d out."""
    k.poly('metal', [[(-hw, 0, y1), (hw, 0, y1), (hw, d, y0), (-hw, d, y0)]], col, (0, 0.3, 1))
    k.poly('metal', [[(-hw, d, y0), (hw, d, y0), (hw, d, y0 - lift), (-hw, d, y0 - lift)]], col, (0, 1, 0))
    for s in (-1, 1):
        k.poly('metal', [[(s * hw, 0, y1), (s * hw, d, y0), (s * hw, 0, y0)]], col, (s, 0, 0))


# ------------------------------------------------------------------ wooden windows: an opening 1.02 by 1.62, y 0 its foot
W0, H0 = 0.51, 1.62


def boards(k):
    """The side boards with their ears, the sill on two blocks."""
    for s in (-1, 1):
        k.box('wall', s * W0, s * (W0 + 0.13), 0, 0.03, -0.12, H0, PAINT)
        k.box('wall', s * (W0 + 0.01), s * (W0 + 0.175), 0, 0.036, H0 - 0.2, H0 - 0.02, PAINT)
        k.box('wall', s * (W0 + 0.01), s * (W0 + 0.165), 0, 0.036, -0.16, 0.06, PAINT)
        k.box('wall', s * (W0 - 0.06), s * (W0 + 0.05), 0, 0.045, -0.24, -0.12, PAINT)
    k.box('wall', -W0 - 0.2, W0 + 0.2, 0, 0.085, -0.075, -0.035, PAINT)
    slope(k, W0 + 0.2, -0.035, -0.005, 0.09, TIN)


def casing(k):
    """Karlova's window: a board frame, a frieze over it and a stepped cornice under a strip of tin."""
    boards(k)
    k.box('wall', -W0 - 0.13, W0 + 0.13, 0, 0.032, H0, H0 + 0.16, PAINT)
    k.box('wall', -W0 - 0.02, W0 + 0.02, 0.032, 0.042, H0 + 0.045, H0 + 0.115, PAINT)
    y = crown(k, 'wall', W0 + 0.12, H0 + 0.16, [(0.05, 0.03), (0.085, 0.035), (0.125, 0.035)])
    slope(k, W0 + 0.12 + 0.135, y, y + 0.045, 0.135, TIN)


def casing_gable(k):
    """The same with a little gable for its head, and a cut-out apron under the sill."""
    boards(k)
    k.box('wall', -W0 - 0.13, W0 + 0.13, 0, 0.032, H0, H0 + 0.1, PAINT)
    y0, y1, e = H0 + 0.1, H0 + 0.4, W0 + 0.24
    k.poly('wall', [[(-e, 0.04, y0), (e, 0.04, y0), (0, 0.04, y1)]], PAINT, (0, 1, 0))
    for s in (-1, 1):
        n = (s * (y1 - y0), 0, e)
        k.poly('wall', [[(s * e, 0, y0 + 0.055), (s * e, 0.115, y0 + 0.055), (0, 0.115, y1 + 0.055), (0, 0, y1 + 0.055)]], TIN, n)
        k.poly('wall', [[(s * e, 0.115, y0 - 0.01), (0, 0.115, y1 - 0.01), (0, 0.115, y1 + 0.055), (s * e, 0.115, y0 + 0.055)]], PAINT, (0, 1, 0))
        k.poly('wall', [[(s * e, 0.04, y0 - 0.01), (0, 0.04, y1 - 0.01), (0, 0.115, y1 - 0.01), (s * e, 0.115, y0 - 0.01)]], PAINT, (-n[0], 0, -n[2]))
        k.poly('wall', [[(s * e, 0, y0 - 0.01), (s * e, 0.115, y0 - 0.01), (s * e, 0.115, y0 + 0.055), (s * e, 0, y0 + 0.055)]], PAINT, (s, 0, 0))
    lathe(k, 'slats', 0, 0.05, [(0.05, y0 + 0.09), (0.05, y0 + 0.19)], 6, PAINT)
    for i in range(8):                                                             # the apron: boards with pointed feet
        u = -0.49 + i * 0.14
        k.poly('slats', [[(u - 0.062, 0.024, -0.12), (u + 0.062, 0.024, -0.12), (u + 0.062, 0.024, -0.36), (u, 0.024, -0.42), (u - 0.062, 0.024, -0.36)]], PAINT, (0, 1, 0))


# ------------------------------------------------------------------ plastered windows: an opening 1.12 by 1.95, y 0 its foot
W1, H1 = 0.56, 1.95


def surround(k):
    """The old town's window: a moulded plaster frame in two steps, a sill under tin on two small consoles."""
    for d, a, b in ((0.05, 0.0, 0.17), (0.075, 0.1, 0.17)):
        for s in (-1, 1):
            k.box('wall', s * (W1 + a), s * (W1 + b), 0, d, -0.02, H1 + b, PAINT)
        k.box('wall', -W1 - a, W1 + a, 0, d, H1 + a, H1 + b, PAINT)
    k.box('wall', -W1 - 0.24, W1 + 0.24, 0, 0.13, -0.11, -0.02, PAINT)
    slope(k, W1 + 0.25, -0.02, 0.02, 0.145, TIN)
    for s in (-1, 1):
        k.box('wall', s * (W1 + 0.02), s * (W1 + 0.16), 0, 0.09, -0.25, -0.11, PAINT)


def hood(k):
    """A straight hood for the better floor's windows, y 0 the frame's top: a frieze, two consoles, a cornice under tin."""
    k.box('wall', -W1 - 0.14, W1 + 0.14, 0, 0.035, 0, 0.16, PAINT)
    for s in (-1, 1):
        u = s * (W1 + 0.19)
        k.box('wall', u - 0.055, u + 0.055, 0, 0.13, 0.02, 0.16, PAINT)
        k.box('wall', u - 0.05, u + 0.05, 0, 0.085, -0.1, 0.02, PAINT)
        k.box('wall', u - 0.045, u + 0.045, 0, 0.05, -0.2, -0.1, PAINT)
    y = crown(k, 'wall', W1 + 0.18, 0.16, [(0.09, 0.035), (0.14, 0.04), (0.19, 0.045)])
    slope(k, W1 + 0.18 + 0.2, y, y + 0.06, 0.2, TIN)


def pediment(k):
    """A pediment on two consoles, y 0 the frame's top."""
    k.box('wall', -W1 - 0.14, W1 + 0.14, 0, 0.035, 0, 0.12, PAINT)
    for s in (-1, 1):
        u = s * (W1 + 0.19)
        k.box('wall', u - 0.055, u + 0.055, 0, 0.13, -0.02, 0.12, PAINT)
        k.box('wall', u - 0.05, u + 0.05, 0, 0.08, -0.16, -0.02, PAINT)
    y = crown(k, 'wall', W1 + 0.18, 0.12, [(0.1, 0.03), (0.16, 0.045)])
    e, r = W1 + 0.18 + 0.17, y + 0.36
    k.poly('wall', [[(-e, 0.05, y), (e, 0.05, y), (0, 0.05, r)]], PAINT, (0, 1, 0))
    for s in (-1, 1):
        n = (s * (r - y), 0, e)
        k.poly('wall', [[(s * e, 0, y + 0.075), (s * e, 0.18, y + 0.075), (0, 0.18, r + 0.075), (0, 0, r + 0.075)]], TIN, n)
        k.poly('wall', [[(s * e, 0.17, y), (0, 0.17, r), (0, 0.17, r + 0.07), (s * e, 0.17, y + 0.07)]], PAINT, (0, 1, 0))
        k.poly('wall', [[(s * e, 0.05, y), (0, 0.05, r), (0, 0.17, r), (s * e, 0.17, y)]], PAINT, (-n[0], 0, -n[2]))
        k.poly('wall', [[(s * e, 0, y), (s * e, 0.17, y), (s * e, 0.17, y + 0.07), (s * e, 0, y + 0.07)]], PAINT, (s, 0, 0))


# ------------------------------------------------------------------ doors: y 0 the ground floor's line
def doorcase(k):
    """Karlova's street door (1.4 by 2.65): a wide board frame on plinth blocks, a frieze with a lozenge, a hood on two brackets."""
    hw, h = 0.7, 2.65
    for s in (-1, 1):
        k.box('wall', s * hw, s * (hw + 0.17), 0, 0.045, -0.3, h, PAINT)
        k.box('wall', s * (hw + 0.045), s * (hw + 0.125), 0.045, 0.06, 0.45, h - 0.2, PAINT)
        k.box('wall', s * (hw - 0.005), s * (hw + 0.19), 0, 0.07, -0.3, 0.32, PAINT)
        # the bracket
        u = s * (hw + 0.09)
        k.box('wall', u - 0.05, u + 0.05, 0, 0.07, h - 0.02, h + 0.3, PAINT)
        k.box('wall', u - 0.045, u + 0.045, 0, 0.2, h + 0.18, h + 0.3, PAINT)
        k.box('wall', u - 0.04, u + 0.04, 0, 0.13, h + 0.08, h + 0.18, PAINT)
    k.box('wall', -hw - 0.17, hw + 0.17, 0, 0.045, h, h + 0.3, PAINT)
    k.poly('slats', [[(-0.24, 0.05, h + 0.15), (0, 0.05, h + 0.07), (0.24, 0.05, h + 0.15), (0, 0.05, h + 0.23)]], PAINT, (0, 1, 0))
    y = crown(k, 'wall', hw + 0.2, h + 0.3, [(0.17, 0.035), (0.23, 0.04), (0.28, 0.045)])
    slope(k, hw + 0.2 + 0.3, y, y + 0.09, 0.3, TIN)


def tinroof(k):
    """The gabled tin roof over a Karlova house's door, 1.95 m wide on two sawn brackets, y 0 where its brackets meet the door's head."""
    e, d, ye, r = 1.08, 1.0, 0.3, 0.86
    for s in (-1, 1):
        u = s * 0.92
        k.box('wall', u - 0.045, u + 0.045, 0, 0.09, -0.62, 0.3, PAINT)
        k.box('wall', u - 0.045, u + 0.045, 0, 0.9, 0.2, 0.3, PAINT)
        n = 5                                                                       # the bracket, sawn to a curve
        pts = [(0.09 + 0.72 * math.sin(math.pi / 2 * i / n), -0.56 + 0.76 * (1 - math.cos(math.pi / 2 * i / n))) for i in range(n + 1)]
        for (v0, y0), (v1, y1) in zip(pts, pts[1:]):
            for w in (-1, 1):
                k.poly('wall', [[(u + w * 0.035, v0, y0), (u + w * 0.035, v1, y1), (u + w * 0.035, v1 - 0.09, y1 + 0.07), (u + w * 0.035, v0 - 0.02, y0 + 0.11)]], PAINT, (w, 0, 0))
            k.poly('wall', [[(u - 0.035, v0, y0), (u + 0.035, v0, y0), (u + 0.035, v1, y1), (u - 0.035, v1, y1)]], PAINT, (0, 0.5, -1))
        m = (s * (r - ye), 0, e)
        k.poly('metal', [[(s * e, 0, ye), (s * e, d, ye), (0, d, r), (0, 0, r)]], TIN, m)
        k.poly('wall', [[(s * e, 0, ye - 0.05), (s * e, d, ye - 0.05), (0, d, r - 0.05), (0, 0, r - 0.05)]], 0xa59f94, (-m[0], 0, -m[2]))
        k.poly('wall', [[(s * e, d, ye - 0.13), (0, d, r - 0.13), (0, d, r + 0.012), (s * e, d, ye + 0.012)]], PAINT, (0, 1, 0))
        k.poly('metal', [[(s * e, 0, ye - 0.06), (s * e, d, ye - 0.06), (s * e, d, ye), (s * e, 0, ye)]], TINEDGE, (s, 0, 0))
        for i in range(1, 3):
            v = d * i / 3
            k.poly('slats', [[(s * e, v - 0.011, ye + 0.022), (s * e, v + 0.011, ye + 0.022), (0, v + 0.011, r + 0.022), (0, v - 0.011, r + 0.022)]], 0x84878b, (0, 0, 1))
    k.box('wall', -0.96, 0.96, 0.8, 0.9, 0.24, 0.33, PAINT)
    k.poly('wall', [[(-0.86, 0.86, 0.33), (0.86, 0.86, 0.33), (0, 0.86, r - 0.1)]], PAINT, (0, 1, 0))
    for i in range(-4, 5):                                                          # sunbeams in its gable
        a = math.pi / 2 + i * 0.3
        c, s = math.cos(a), math.sin(a)
        l = 0.36 if abs(i) < 2 else 0.3
        k.poly('slats', [[(c * 0.12 - s * 0.008, 0.866, 0.34 + s * 0.05), (c * 0.12 + s * 0.008, 0.866, 0.34 + s * 0.05), (c * l * 1.5 + s * 0.012, 0.866, 0.34 + s * l), (c * l * 1.5 - s * 0.012, 0.866, 0.34 + s * l)]], 0x8b8378, (0, 1, 0))


def glassroof(k):
    """An old town door's canopy: an iron frame with a shallow curved tin roof, scrolls under it, 1.9 m wide, y 0 the door's head."""
    hw, d, n = 0.95, 0.95, 6
    arc = [(-hw + 2 * hw * i / n, 0.16 + 0.24 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (u0, y0), (u1, y1) in zip(arc, arc[1:]):
        m = (-(y1 - y0), 0, u1 - u0)
        k.poly('metal', [[(u0, 0, y0), (u1, 0, y1), (u1, d, y1), (u0, d, y0)]], TIN, m)
        k.poly('metal', [[(u0, 0, y0 - 0.03), (u1, 0, y1 - 0.03), (u1, d, y1 - 0.03), (u0, d, y0 - 0.03)]], 0xb9b6ae, (-m[0], 0, -m[2]))
        k.poly('metal', [[(u0, d, y0 - 0.05), (u1, d, y1 - 0.05), (u1, d, y1 + 0.01), (u0, d, y0 + 0.01)]], IRON, (0, 1, 0))
        k.poly('slats', [[(u0, d - 0.01, 0.12), (u0 + 0.03, d - 0.01, 0.12), (u0 + 0.03, d - 0.01, y0), (u0, d - 0.01, y0)]], IRON, (0, 1, 0))
    k.box('metal', -hw, hw, d - 0.03, d, 0.1, 0.13, IRON)
    for s in (-1, 1):
        u = s * (hw - 0.05)
        k.box('metal', u - 0.015, u + 0.015, 0, d, 0.1, 0.13, IRON)
        k.box('metal', u - 0.02, u + 0.02, 0, 0.03, -0.75, 0.13, IRON)
        pts = [(u, 0.03 + 0.78 * math.sin(math.pi / 2 * i / 6), -0.68 + 0.78 * (1 - math.cos(math.pi / 2 * i / 6))) for i in range(7)]
        tube(k, 'metal', pts, 0.014, 4, IRON)
        ring = [(u, 0.2 + 0.13 * math.cos(a * math.pi / 4), -0.08 + 0.13 * math.sin(a * math.pi / 4)) for a in range(9)]
        tube(k, 'slats', ring, 0.01, 4, IRON)


def portal(k):
    """The old town's doorway (1.4 by 2.9): flat pilasters on blocks, an architrave, a cornice, a stone threshold."""
    hw, h = 0.7, 2.9
    for s in (-1, 1):
        k.box('wall', s * hw, s * (hw + 0.27), 0, 0.09, -0.3, h, PAINT)
        k.box('wall', s * (hw + 0.06), s * (hw + 0.21), 0.09, 0.105, 0.5, h - 0.3, PAINT)
        k.box('wall', s * (hw - 0.01), s * (hw + 0.3), 0, 0.13, -0.3, 0.34, PAINT)
        k.box('wall', s * (hw - 0.01), s * (hw + 0.3), 0, 0.12, h - 0.16, h - 0.08, PAINT)
        k.box('wall', s * (hw - 0.02), s * (hw + 0.32), 0, 0.15, h - 0.08, h, PAINT)
    k.box('wall', -hw - 0.27, hw + 0.27, 0, 0.1, h, h + 0.13, PAINT)
    k.box('wall', -hw - 0.27, hw + 0.27, 0, 0.08, h + 0.13, h + 0.36, PAINT)
    y = crown(k, 'wall', hw + 0.27, h + 0.36, [(0.13, 0.04), (0.2, 0.05), (0.27, 0.055)])
    slope(k, hw + 0.27 + 0.28, y, y + 0.08, 0.28, TIN)


def gatearch(k):
    """The stone arch round a yard's gateway, 2.7 m wide and 3.1 to its crown: dressed blocks, a keystone, two guard stones."""
    r, top = 1.35, 3.1
    ys = top - r
    n = 11
    for s in (-1, 1):
        for i in range(5):
            y0, y1 = -0.9 + (ys + 0.9) * i / 5, -0.9 + (ys + 0.9) * (i + 1) / 5 - 0.025
            w = 0.38 if i % 2 else 0.27
            k.box('wall', s * r, s * (r + w), 0, 0.07, y0, y1, PAINT)
        lathe(k, 'wall', s * (r - 0.06), 0.12, [(0.18, -0.9), (0.16, 0.05), (0.1, 0.25), (0.001, 0.31)], 8, GRANITE)
    for i in range(n):
        a0, a1 = math.pi * i / n + 0.008, math.pi * (i + 1) / n - 0.008
        key = i == n // 2
        r1, d = r + (0.46 if key else 0.38 if i % 2 else 0.29), 0.12 if key else 0.07
        P = [(math.cos(a) * q, ys + math.sin(a) * q) for a, q in ((a0, r), (a0, r1), (a1, r1), (a1, r))]
        k.poly('wall', [[(u, d, y) for u, y in P]], PAINT, (0, 1, 0))
        m = ((P[0][0] + P[2][0]) / 2, (P[0][1] + P[2][1]) / 2)
        for j in range(4):
            a, b = P[j], P[(j + 1) % 4]
            k.poly('wall', [[(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], d, b[1]), (a[0], d, a[1])]], PAINT, ((a[0] + b[0]) / 2 - m[0], 0, (a[1] + b[1]) / 2 - m[1]))


def step(k):
    """One worn granite step 1.7 m wide, its top at y 0, its back at v 0: as many down to the pavement as the house needs."""
    k.box('wall', -0.85, 0.85, -0.03, 0.33, -0.5, -0.03, GRANITE)
    k.poly('wall', [[(-0.85, -0.03, 0), (0.85, -0.03, 0), (0.85, 0.3, 0), (-0.85, 0.3, 0)]], 0xb3ada6, (0, 0, 1))
    k.poly('wall', [[(-0.85, 0.3, 0), (0.85, 0.3, 0), (0.85, 0.33, -0.03), (-0.85, 0.33, -0.03)]], 0xbcb6af, (0, 1, 1))
    for s in (-1, 1):
        k.poly('wall', [[(s * 0.85, -0.03, 0), (s * 0.85, 0.3, 0), (s * 0.85, 0.33, -0.03), (s * 0.85, -0.03, -0.03)]], GRANITE, (s, 0, 0))


def porch(k):
    """A garden house's porch: a tin gable on two turned posts, a boarded landing, a balustrade at its sides."""
    k.box('wall', -1.05, 1.05, 0, 1.35, -1.6, -0.06, 0x9b958d)
    k.box('wall', -1.08, 1.08, 0, 1.38, -0.06, -0.01, 0x8b7f73)
    for s in (-1, 1):
        lathe(k, 'wall', s * 0.95, 1.25, [(0.065, -0.01), (0.065, 0.55), (0.045, 0.62), (0.05, 1.7), (0.065, 1.76), (0.065, 2.25)], 8, PAINT)
        k.box('wall', s * 0.95 - 0.05, s * 0.95 + 0.05, 0, 0.05, -0.01, 2.25, PAINT)
        k.box('wall', s * 0.95 - 0.04, s * 0.95 + 0.04, 0.05, 1.2, 0.8, 0.87, PAINT)
        k.box('wall', s * 0.95 - 0.03, s * 0.95 + 0.03, 0.05, 1.2, 0.1, 0.16, PAINT)
        for i in range(8):
            v = 0.13 + i * 0.135
            k.box('slats', s * 0.95 - 0.018, s * 0.95 + 0.018, v, v + 0.05, 0.16, 0.8, PAINT)
        k.box('wall', s * 0.95 - 0.05, s * 0.95 + 0.05, 0, 1.36, 2.25, 2.37, PAINT)
        e, d, ye, r = 1.24, 1.55, 2.33, 3.0
        m = (s * (r - ye), 0, e)
        k.poly('metal', [[(s * e, 0, ye), (s * e, d, ye), (0, d, r), (0, 0, r)]], TIN, m)
        k.poly('wall', [[(s * e, 0, ye - 0.06), (s * e, d, ye - 0.06), (0, d, r - 0.06), (0, 0, r - 0.06)]], 0xa59f94, (-m[0], 0, -m[2]))
        k.poly('wall', [[(s * e, d, ye - 0.14), (0, d, r - 0.14), (0, d, r + 0.012), (s * e, d, ye + 0.012)]], PAINT, (0, 1, 0))
        k.poly('metal', [[(s * e, 0, ye - 0.07), (s * e, d, ye - 0.07), (s * e, d, ye), (s * e, 0, ye)]], TINEDGE, (s, 0, 0))
        for i in range(1, 4):
            v = d * i / 4
            k.poly('slats', [[(s * e, v - 0.011, ye + 0.025), (s * e, v + 0.011, ye + 0.025), (0, v + 0.011, r + 0.025), (0, v - 0.011, r + 0.025)]], 0x84878b, (0, 0, 1))
    k.box('wall', -1.0, 1.0, 1.2, 1.3, 2.25, 2.37, PAINT)
    k.poly('wall', [[(-1.0, 1.26, 2.37), (1.0, 1.26, 2.37), (0, 1.26, 2.88)]], PAINT, (0, 1, 0))
    k.box('metal', -0.07, 0.07, 0.62, 0.76, 2.12, 2.27, LIT)


# ------------------------------------------------------------------ along a wall, a metre each, stretched
def belt(k):
    """A wooden house's belt between its floors: a board, a drip board over it under tin. y 0 its foot, 0.2 high."""
    k.box('wall', -0.5, 0.5, 0, 0.035, 0, 0.16, PAINT)
    k.box('wall', -0.5, 0.5, 0, 0.075, 0.16, 0.19, PAINT)
    k.poly('metal', [[(-0.5, 0, 0.225), (0.5, 0, 0.225), (0.5, 0.085, 0.19), (-0.5, 0.085, 0.19)]], TIN, (0, 0.3, 1))


def cornice(k):
    """The moulding under a plastered house's eaves, y 0 its top: a band, a run of steps out to 0.26."""
    y = -0.46
    for d, h in ((0.05, 0.13), (0.075, 0.05), (0.13, 0.08), (0.17, 0.07), (0.23, 0.08), (0.27, 0.05)):
        k.box('wall', -0.5, 0.5, 0, d, y, y + h, PAINT)
        y += h


def string(k):
    """The string course over an old town house's ground floor, y 0 its foot, 0.22 high."""
    y = 0.0
    for d, h in ((0.05, 0.08), (0.1, 0.05), (0.14, 0.045)):
        k.box('wall', -0.5, 0.5, 0, d, y, y + h, PAINT)
        y += h
    k.poly('metal', [[(-0.5, 0, y + 0.045), (0.5, 0, y + 0.045), (0.5, 0.15, y), (-0.5, 0.15, y)]], TIN, (0, 0.3, 1))


# ------------------------------------------------------------------ what hangs on a wall or stands on a roof
def balcony(k):
    """An old town balcony, 2.5 m wide: a stone slab with a moulded edge on three consoles, a wrought railing. y 0 its floor."""
    hw, d = 1.25, 0.95
    k.box('wall', -hw, hw, 0, d, -0.12, 0, LIME)
    k.box('wall', -hw + 0.04, hw - 0.04, 0, d - 0.04, -0.18, -0.12, LIME)
    for u in (-0.95, 0, 0.95):
        k.box('wall', u - 0.08, u + 0.08, 0, 0.62, -0.32, -0.18, LIME)
        k.box('wall', u - 0.07, u + 0.07, 0, 0.36, -0.48, -0.32, LIME)
        k.box('wall', u - 0.06, u + 0.06, 0, 0.16, -0.64, -0.48, LIME)
    for y0, y1 in ((0.94, 0.98), (0.8, 0.82), (0.08, 0.1)):
        k.box('metal', -hw + 0.04, hw - 0.04, d - 0.07, d - 0.04, y0, y1, IRON)
        for s in (-1, 1):
            k.box('metal', s * (hw - 0.07), s * (hw - 0.04), 0, d - 0.04, y0, y1, IRON)
    bar = lambda a, b, p: k.poly('slats', [[a, b, (b[0], b[1], p[1]), (a[0], a[1], p[1])]], IRON, p[2])
    for i in range(17):
        u = -hw + 0.055 + (2 * hw - 0.11) * i / 16
        for sg in (-1, 1):
            bar((u - 0.01, d - 0.055, 0.1), (u + 0.01, d - 0.055, 0.1), (0, 0.94, (0, sg, 0)))
        if i % 4 == 2:                                                               # a ring between the bars
            tube(k, 'slats', [(u + 0.055 * math.cos(a * math.pi / 3), d - 0.05, 0.45 + 0.13 * math.sin(a * math.pi / 3)) for a in range(7)], 0.009, 3, IRON)
    for s in (-1, 1):
        for i in range(6):
            v = 0.06 + i * 0.145
            for sg in (-1, 1):
                bar((s * (hw - 0.055), v - 0.01, 0.1), (s * (hw - 0.055), v + 0.01, 0.1), (0, 0.94, (sg, 0, 0)))


def lantern(k):
    """A wrought lantern on its arm, y 0 the arm: six panes, a tin hat."""
    k.box('metal', -0.05, 0.05, 0, 0.025, -0.2, 0.14, IRON)
    tube(k, 'metal', [(0, 0.02, 0.08), (0, 0.22, 0.13), (0, 0.42, 0.08)], 0.013, 5, IRON)
    tube(k, 'slats', [(0, 0.02, -0.15), (0, 0.12, -0.12), (0, 0.16, 0), (0, 0.24, 0.1)], 0.009, 4, IRON)
    lathe(k, 'metal', 0, 0.42, [(0.075, -0.3), (0.115, -0.04)], 6, LIT)
    lathe(k, 'metal', 0, 0.42, [(0.14, -0.045), (0.05, 0.05), (0.012, 0.09)], 6, IRON)
    lathe(k, 'metal', 0, 0.42, [(0.03, -0.36), (0.085, -0.3)], 6, IRON)
    for i in range(6):
        a = math.pi * 2 * i / 6
        tube(k, 'slats', [(0.078 * math.cos(a), 0.42 + 0.078 * math.sin(a), -0.3), (0.118 * math.cos(a), 0.42 + 0.118 * math.sin(a), -0.04)], 0.007, 3, IRON)


def sign(k):
    """A shop's sign hung out from the wall, y 0 its bracket: an iron arm with a scroll, a round-cornered board, a lamp over it."""
    k.box('metal', -0.03, 0.03, 0, 0.02, -0.3, 0.08, IRON)
    tube(k, 'metal', [(0, 0.01, 0.02), (0, 0.92, 0.02)], 0.013, 5, IRON)
    tube(k, 'slats', [(0, 0.02, -0.26), (0, 0.13, -0.22), (0, 0.2, -0.1), (0, 0.34, 0.0)], 0.01, 4, IRON)
    y1, y0, a, b, c = -0.08, -0.72, 0.24, 0.88, 0.09
    o = [(a + c, y0), (b - c, y0), (b, y0 + c), (b, y1 - c), (b - c, y1), (a + c, y1), (a, y1 - c), (a, y0 + c)]
    for s in (-1, 1):
        k.poly('wall', [[(s * 0.02, v, y) for v, y in o]], PAINT, (s, 0, 0))
        q = [(v + (0.56 - v) * 0.16, y + (-0.4 - y) * 0.16) for v, y in o]
        k.poly('slats', [[(s * 0.024, v, y) for v, y in q]], 0xefe8d8, (s, 0, 0))
        k.poly('slats', [[(s * 0.027, 0.36, -0.3), (s * 0.027, 0.76, -0.3), (s * 0.027, 0.76, -0.36), (s * 0.027, 0.36, -0.36)]], PAINT, (s, 0, 0))
        k.poly('slats', [[(s * 0.027, 0.42, -0.42), (s * 0.027, 0.7, -0.42), (s * 0.027, 0.7, -0.45), (s * 0.027, 0.42, -0.45)]], PAINT, (s, 0, 0))
        k.poly('slats', [[(s * 0.027, 0.46, -0.5), (s * 0.027, 0.66, -0.5), (s * 0.027, 0.66, -0.53), (s * 0.027, 0.46, -0.53)]], PAINT, (s, 0, 0))
    for i in range(8):
        p, q = o[i], o[(i + 1) % 8]
        k.poly('wall', [[(-0.02, p[0], p[1]), (0.02, p[0], p[1]), (0.02, q[0], q[1]), (-0.02, q[0], q[1])]], IRON, (0, (p[0] + q[0]) / 2 - 0.56, (p[1] + q[1]) / 2 + 0.4))
    for v in (0.36, 0.76):
        k.box('slats', -0.006, 0.006, v - 0.006, v + 0.006, y1, 0.02, IRON)


def stack(k):
    """A brick chimney's head, over a stack 0.8 by 0.6 (its top at y 0): two courses out, a slab, two flues. Stretched to fit."""
    k.box('wall', -0.45, 0.45, -0.35, 0.35, -0.3, -0.16, 0x9a6250)
    k.box('wall', -0.5, 0.5, -0.4, 0.4, -0.16, -0.02, 0x8f5a4a)
    k.box('wall', -0.47, 0.47, -0.37, 0.37, -0.02, 0.05, 0x8d8983)
    for u in (-0.2, 0.2):
        lathe(k, 'wall', u, 0, [(0.12, 0.05), (0.11, 0.24)], 8, 0x55504c)
        lathe(k, 'wall', u, 0, [(0.11, 0.24), (0.085, 0.24), (0.08, 0.1)], 8, 0x26231f)


# ------------------------------------------------------------------ the new houses' (23 Dec 2026: Kvissentali, Ihaste, Raadi)
def slab(k):
    """A new house's roof over its door, 1.9 m wide, y 0 its underside: a thin slab with a sheet's edge, a light let into it."""
    hw, d = 0.95, 1.05
    k.box('metal', -hw, hw, 0, d, 0.0, 0.13, PAINT)
    k.box('metal', -hw - 0.02, hw + 0.02, 0, d + 0.02, 0.13, 0.155, 0x4b4d50)
    k.poly('wall', [[(-hw + 0.05, 0, -0.004), (hw - 0.05, 0, -0.004), (hw - 0.05, d - 0.05, -0.004), (-hw + 0.05, d - 0.05, -0.004)]], 0xd9d4ca, (0, 0, -1))
    lathe(k, 'metal', 0, 0.55, [(0.06, -0.012), (0.001, -0.012)], 8, LIT)


def rail(k):
    """The railing before a glass door upstairs, a metre wide, y 0 its foot: a flat rail, thin bars."""
    k.box('metal', -0.5, 0.5, 0.05, 0.09, 0.98, 1.02, IRON)
    k.box('metal', -0.5, 0.5, 0.06, 0.08, 0.06, 0.09, IRON)
    for i in range(10):
        u = -0.47 + 0.94 * i / 9
        k.box('slats', u - 0.007, u + 0.007, 0.063, 0.077, 0.09, 0.98, IRON)
    for s in (-1, 1):
        k.box('metal', s * 0.5 - 0.02 * (s > 0), s * 0.5 + 0.02 * (s < 0), 0, 0.09, 0.98, 1.02, IRON)
        k.box('metal', s * 0.5 - 0.02 * (s > 0), s * 0.5 + 0.02 * (s < 0), 0, 0.09, 0.06, 0.09, IRON)


def sill(k):
    """A window's sheet of metal sill, a metre wide, y 0 the opening's foot."""
    k.poly('metal', [[(-0.5, 0, 0.012), (0.5, 0, 0.012), (0.5, 0.085, -0.012), (-0.5, 0.085, -0.012)]], PAINT, (0, 0.2, 1))
    k.poly('metal', [[(-0.5, 0.085, -0.045), (0.5, 0.085, -0.045), (0.5, 0.085, -0.012), (-0.5, 0.085, -0.012)]], PAINT, (0, 1, 0))
    k.poly('metal', [[(-0.5, 0, -0.045), (0.5, 0, -0.045), (0.5, 0.085, -0.045), (-0.5, 0.085, -0.045)]], PAINT, (0, 0, -1))
    for s in (-1, 1):
        k.poly('metal', [[(s * 0.5, 0, -0.045), (s * 0.5, 0.085, -0.045), (s * 0.5, 0.085, -0.012), (s * 0.5, 0, 0.012)]], PAINT, (s, 0, 0))


def shelf(k):
    """The head or the foot of a box round a window, a metre wide: y 0 its middle."""
    k.box('wall', -0.5, 0.5, 0, 0.26, -0.03, 0.03, PAINT)


def fin(k):
    """One side of that box, a metre high, y 0 its foot."""
    k.box('wall', -0.03, 0.03, 0, 0.26, 0, 1, PAINT)


def updown(k):
    """A lamp by a new house's door that shines up and down the wall, y 0 its middle."""
    k.box('metal', -0.045, 0.045, 0, 0.02, -0.09, 0.09, PAINT)
    lathe(k, 'metal', 0, 0.075, [(0.048, -0.12), (0.048, 0.12)], 10, PAINT)
    lathe(k, 'metal', 0, 0.075, [(0.001, 0.112), (0.042, 0.112)], 10, LIT)
    lathe(k, 'metal', 0, 0.075, [(0.042, -0.112), (0.001, -0.112)], 10, LIT)


def pump(k):
    """A heat pump's box by a wall's foot, 0.95 m wide, y 0 the ground: on two feet, a fan behind its rings."""
    for s in (-1, 1):
        k.box('metal', s * 0.33 - 0.03, s * 0.33 + 0.03, 0.08, 0.5, 0, 0.16, 0x55585b)
    k.box('metal', -0.475, 0.475, 0.12, 0.46, 0.16, 0.9, 0xd8d6cf)
    c, y = -0.1, 0.53
    ring = lambda r, v: [(c + r * math.cos(a * math.pi / 8), v, y + r * math.sin(a * math.pi / 8)) for a in range(16)]
    k.poly('metal', [ring(0.31, 0.464)], 0x35373a, (0, 1, 0))
    k.poly('slats', [ring(0.07, 0.472)], 0xb9b8b2, (0, 1, 0))
    for r in (0.16, 0.24, 0.31):
        tube(k, 'slats', ring(r, 0.474) + ring(r, 0.474)[:1], 0.007, 3, 0xc9c7c0)
    k.box('slats', 0.29, 0.42, 0.46, 0.466, 0.3, 0.34, 0x8b8d8e)


def flue(k):
    """A new house's chimney: a steel pipe 1.1 m up from y 0, a collar at the roof, a hat."""
    lathe(k, 'metal', 0, 0, [(0.19, -0.05), (0.13, 0.12)], 10, 0x6a6d70)
    lathe(k, 'metal', 0, 0, [(0.115, -0.3), (0.115, 0.98)], 12, 0xaeb1b3)
    lathe(k, 'metal', 0, 0, [(0.07, 0.98), (0.07, 1.04)], 8, 0x3a3b3d)
    lathe(k, 'metal', 0, 0, [(0.16, 1.04), (0.001, 1.11)], 12, 0x9a9da0)


UNITS = [('casing', casing, None, True), ('casingGable', casing_gable, None, True), ('surround', surround, None, True), ('hood', hood, None, True), ('pediment', pediment, None, True),
         ('doorcase', doorcase, -0.3, True), ('tinroof', tinroof, None, True), ('glassroof', glassroof, None, True), ('portal', portal, -0.3, True), ('gatearch', gatearch, -0.6, True),
         ('step', step, -0.17, False), ('porch', porch, -0.45, True), ('belt', belt, None, True), ('cornice', cornice, None, True), ('string', string, None, True),
         ('balcony', balcony, None, True), ('balcSolid', balc_solid, None, True), ('balcRail', balc_rail, None, True), ('lantern', lantern, None, True), ('sign', sign, None, True),
         ('awning', awning, None, True), ('gutter', gutter, None, True), ('pipe', pipe, None, True), ('pipetop', pipetop, None, True), ('pipeshoe', pipeshoe, 0.0, True),
         ('ladder', ladder, None, True), ('cap', cap, None, False), ('stack', stack, None, False),
         ('slab', slab, None, True), ('rail', rail, None, True), ('sill', sill, None, True), ('shelf', shelf, None, True), ('fin', fin, None, True), ('updown', updown, None, True),
         ('pump', pump, 0.0, True), ('flue', flue, None, False)]

if __name__ == '__main__':
    bake_units(UNITS, 'houseparts', OUT, flush=True)
    from soften import soften
    soften(OUT)
