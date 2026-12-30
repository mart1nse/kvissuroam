"""The carved parts of Riga's wooden houses, made once in Blender with their contact shade baked (26 Dec 2026, of Martin's picks for Riga: "wooden
Riga: carved timber houses with gardens"): window cases with fluted pilasters, with a sawn sunburst gable, with a curled head, shutters, the
lace under the eaves and along a gable, its king post and spire, brackets, corner boards, doorways and their carved leaves, glazed verandas with
coloured panes, galleries. A kit, not a model a house: src/world/riga/timber.js sets copies of them near the car on the houses of the kinds timber
and stonetimber.

    /path/to/python-with-bpy tools/riga/blender/timber.py      (bpy==5.3.1, half a minute), then node tools/tartu/partsfar.mjs public/data/riga/bake/timber

A unit's frame as in tenement.py: u along the wall from the thing's middle, v out of the wall, y up from what the unit says; PAINT takes the copy's own
colour. After the street photographs of Kalnciema, Miera, Čaka and Āgenskalns as a whole, after no one house.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tenement import OUT, PAINT, T, TIN, arc, bake_units, bump, crown, lathe, moulding, relief, slope                                  # noqa: E402

W0, H0 = T.W0, T.H0                                              # (the wooden window's half width and height: 0.51, 1.62)
DARK, GLASS, UNDER = 0x4a443f, 0x4c5560, 0xa59f94
# (panes that shine a little: their colour's last figure is 254, as a lamp's glass)
WARM, AMBER, RUBY, LEAF = 0xb8925c, 0xc08a48, 0xa35a4c, 0x7f8f5c
GLOW = (0x54483f, 0x6b5845, 0x836a4c, 0x9c7d54)                    # a lamp somewhere inside, further and nearer
SHINE = (WARM, AMBER, RUBY, LEAF, *GLOW)


def saw(k, pts, v, col=PAINT, back=None, edge=False, kind='wall'):
    """A board sawn to an outline of points (u, y), its face at v; back: its other face at that v; edge: its sawn edge too."""
    k.poly(kind, [[(u, v, y) for u, y in pts]], col, (0, 1, 0))
    if back is None:
        return
    k.poly(kind, [[(u, back, y) for u, y in pts]], col, (0, -1, 0))
    if edge:
        cu, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
            n = (d - b, 0, a - c)
            s = 1 if n[0] * ((a + c) / 2 - cu) + n[2] * ((b + d) / 2 - cy) > 0 else -1
            k.poly(kind, [[(a, back, b), (c, back, d), (c, v, d), (a, v, b)]], col, (n[0] * s, 0, n[2] * s))


def dot(k, u, y, r, v, col=DARK, n=6, ry=None):
    """A sawn hole: dark, on the board's face."""
    k.poly('slats', [[(u + r * math.cos(i * 2 * math.pi / n), v, y + (ry or r) * math.sin(i * 2 * math.pi / n)) for i in range(n)]], col, (0, 1, 0))


def sill(k, hw=W0 + 0.17, d=0.1):
    k.box('wall', -hw, hw, 0, d - 0.01, -0.075, -0.03, PAINT)
    slope(k, hw, -0.03, 0.0, d, TIN)


# ------------------------------------------------------------------ a window of 1.02 by 1.62, y 0 its foot
def pilasters(k):
    """A town front's: two fluted pilasters on blocks, a frieze, a deep cornice on consoles, a sunk panel under the sill."""
    for s in (-1, 1):
        k.box('wall', s * W0, s * (W0 + 0.17), 0, 0.04, 0.12, H0 - 0.06, PAINT)
        k.box('wall', s * (W0 - 0.005), s * (W0 + 0.19), 0, 0.062, -0.03, 0.14, PAINT)
        k.box('wall', s * (W0 - 0.005), s * (W0 + 0.2), 0, 0.07, H0 - 0.08, H0 + 0.02, PAINT)
        for i in range(3):
            u = s * (W0 + 0.045 + i * 0.04)
            k.poly('slats', [[(u - 0.007, 0.045, 0.2), (u + 0.007, 0.045, 0.2), (u + 0.007, 0.045, H0 - 0.14), (u - 0.007, 0.045, H0 - 0.14)]], 0x857d72, (0, 1, 0))
        u = s * (W0 + 0.095)                                       # the console, sawn to a curl
        prof = [(0.0, H0 + 0.02), (0.07, H0 + 0.04), (0.08, H0 + 0.12), (0.15, H0 + 0.17), (0.17, H0 + 0.22), (0.0, H0 + 0.22)]
        for w in (-1, 1):
            k.poly('wall', [[(u + w * 0.05, v, y) for v, y in prof]], PAINT, (w, 0, 0))
        for (a, b), (c, d) in zip(prof[:4], prof[1:5]):
            k.poly('wall', [[(u - 0.05, a, b), (u + 0.05, a, b), (u + 0.05, c, d), (u - 0.05, c, d)]], PAINT, (0, 1, -0.6))
    k.box('wall', -W0 - 0.16, W0 + 0.16, 0, 0.035, H0, H0 + 0.22, PAINT)
    y = crown(k, 'wall', W0 + 0.16, H0 + 0.22, [(0.14, 0.035), (0.19, 0.045)])
    slope(k, W0 + 0.16 + 0.2, y, y + 0.07, 0.205, TIN)
    sill(k, W0 + 0.22, 0.12)
    for s in (-1, 1):                                              # the field under the sill
        k.box('wall', s * (W0 - 0.0), s * (W0 + 0.16), 0, 0.03, -0.5, -0.075, PAINT)
    for a, b in ((-0.14, -0.075), (-0.5, -0.43)):
        k.box('wall', -W0, W0, 0, 0.03, a, b, PAINT)


def ears(k, y1):
    """Side boards with sawn ears above and feet below."""
    for s in (-1, 1):
        saw(k, [(s * u, y) for u, y in ((W0, -0.03), (W0 + 0.12, -0.03), (W0 + 0.12, 0.16), (W0 + 0.16, 0.2), (W0 + 0.12, 0.26), (W0 + 0.12, y1 - 0.42), (W0 + 0.17, y1 - 0.34), (W0 + 0.2, y1 - 0.2), (W0 + 0.17, y1), (W0, y1))], 0.03)
        k.poly('wall', [[(s * (W0 + 0.12), 0, 0.26), (s * (W0 + 0.12), 0.03, 0.26), (s * (W0 + 0.12), 0.03, y1 - 0.42), (s * (W0 + 0.12), 0, y1 - 0.42)]], PAINT, (s, 0, 0))
        dot(k, s * (W0 + 0.12), y1 - 0.2, 0.026, 0.032)


def apron(k, y0=-0.075):
    """Sawn lace under the sill: five drops and their holes."""
    n, w = 5, W0 + 0.12
    pts = [(-w, y0)]
    for i in range(n):
        a, d = -w + 2 * w * i / n, 2 * w / n
        pts += [(a + d * 0.06, y0 - 0.12), (a + d * 0.28, y0 - 0.17), (a + d * 0.36, y0 - 0.24), (a + d * 0.5, y0 - 0.28), (a + d * 0.64, y0 - 0.24), (a + d * 0.72, y0 - 0.17), (a + d * 0.94, y0 - 0.12)]
    pts.append((w, y0))
    saw(k, pts, 0.028)
    for i in range(n):
        u = -w + 2 * w * (i + 0.5) / n
        dot(k, u, y0 - 0.1, 0.035, 0.03, ry=0.05)


def sunburst(k):
    """A villa's: a steep gable of two sawn boards over half a sun, a turned spike on its head, lace under the sill."""
    ears(k, H0 + 0.02)
    k.box('wall', -W0 - 0.17, W0 + 0.17, 0, 0.045, H0, H0 + 0.1, PAINT)
    y0, y1, e = H0 + 0.1, H0 + 0.56, W0 + 0.27
    k.poly('wall', [[(-e + 0.05, 0.03, y0), (e - 0.05, 0.03, y0), (0, 0.03, y1 - 0.02)]], PAINT, (0, 1, 0))
    for i in range(9):                                             # the sun's rays
        a = math.pi * (i + 0.5) / 9
        c, s = math.cos(a), math.sin(a)
        l = 1 / max(abs(c) / (e - 0.13) + s / (y1 - y0 - 0.1), 1e-3)
        k.poly('slats', [[(c * 0.13 + s * 0.006, 0.034, y0 + s * 0.13 - c * 0.006), (c * l + s * 0.02, 0.034, y0 + s * l - c * 0.02), (c * l - s * 0.02, 0.034, y0 + s * l + c * 0.02), (c * 0.13 - s * 0.006, 0.034, y0 + s * 0.13 + c * 0.006)]], 0x9b9184, (0, 1, 0))
    relief(k, -0.13, 0.13, y0, y0 + 0.13, 6, 3, lambda u, y: 0.03 + bump(u, y, 0, y0, 0.125, 0.125, 0.05))
    for s in (-1, 1):
        n = (s * (y1 - y0), 0, e)
        k.poly('metal', [[(s * e, 0, y0 + 0.05), (s * e, 0.14, y0 + 0.05), (0, 0.14, y1 + 0.05), (0, 0, y1 + 0.05)]], TIN, n)
        # (its board, sawn below into waves)
        m = 5
        low = [(s * (e - e * i / m), y0 + (y1 - y0) * i / m - (0.075 if i % 2 else 0.03)) for i in range(m + 1)]
        saw(k, [(s * e, y0 + 0.05)] + low + [(0, y1 + 0.05)], 0.14)
        k.poly('wall', [[(s * e, 0.03, y0 - 0.03), (0, 0.03, y1 - 0.075), (0, 0.14, y1 - 0.075), (s * e, 0.14, y0 - 0.03)]], UNDER, (-n[0], 0, -n[2]))
        lathe(k, 'wall', s * (e - 0.05), 0.09, [(0.001, y0 - 0.17), (0.03, y0 - 0.12), (0.018, y0 - 0.07), (0.035, y0 - 0.01)], 5, PAINT)
    lathe(k, 'wall', 0, 0.1, [(0.03, y1 - 0.1), (0.045, y1 + 0.06), (0.02, y1 + 0.12), (0.042, y1 + 0.18), (0.001, y1 + 0.32)], 6, PAINT)
    sill(k)
    apron(k)


def curled(k):
    """A round-shouldered head with two scrolls and a palmette between them; plain ears, a sawn apron."""
    ears(k, H0 + 0.02)
    k.box('wall', -W0 - 0.17, W0 + 0.17, 0, 0.045, H0, H0 + 0.09, PAINT)
    y0 = H0 + 0.09
    top = [(-W0 - 0.2, y0), (-W0 - 0.2, y0 + 0.07), (-0.44, y0 + 0.13), (-0.27, y0 + 0.28), (-0.12, y0 + 0.37), (0, y0 + 0.4), (0.12, y0 + 0.37), (0.27, y0 + 0.28), (0.44, y0 + 0.13), (W0 + 0.2, y0 + 0.07), (W0 + 0.2, y0)]
    saw(k, top, 0.035)
    moulding(k, top[1:-1], 0.05, 0.11)
    for s in (-1, 1):
        moulding(k, arc(s * 0.36, y0 + 0.09, 0.055, 0.055, 0, 2 * math.pi, 7), 0.03, 0.065)
    def palm(u, y):
        r, a = math.hypot(u, y - y0 - 0.02), math.atan2(y - y0 - 0.02, u)
        return 0.0 if r > 0.27 * (0.55 + 0.45 * abs(math.sin(a))) or y < y0 else 0.045 + 0.04 * abs(math.cos(a * 3.5))
    relief(k, -0.22, 0.22, y0, y0 + 0.3, 8, 5, palm)
    sill(k)
    apron(k)


def shutters(k):
    """A pair of shutters, open against the wall: a frame each with two fields of slats and an iron stay."""
    for s in (-1, 1):
        a, b = W0 + 0.14, W0 + 0.14 + 0.5
        k.box('wall', s * a, s * b, 0.03, 0.055, 0.0, H0, PAINT)
        for y0, y1 in ((0.08, 0.74), (0.86, H0 - 0.08)):
            m = 8
            for i in range(m):
                y, h = y0 + (y1 - y0) * i / m, (y1 - y0) / m
                k.poly('slats', [[(s * (a + 0.07), 0.058, y + h * 0.05), (s * (b - 0.07), 0.058, y + h * 0.05), (s * (b - 0.07), 0.07, y + h * 0.3), (s * (a + 0.07), 0.07, y + h * 0.3)]], 0x6c675f, (0, 0.3, -1))
        for y in (0.26, H0 - 0.3):
            k.box('slats', s * (a - 0.03), s * (a + 0.16), 0.055, 0.068, y, y + 0.03, 0x3a3a3c)


# ------------------------------------------------------------------ eaves and gables
def teeth(l, n, y0, d):
    """The lower edge of a lace board l long: n drops, from the end at l/2 back to -l/2."""
    out, w = [], l / n
    for i in range(n - 1, -1, -1):
        a = -l / 2 + i * w
        out += [(a + w * 0.98, y0), (a + w * 0.8, y0 - d * 0.35), (a + w * 0.72, y0 - d * 0.45), (a + w * 0.62, y0 - d * 0.85), (a + w * 0.5, y0 - d), (a + w * 0.38, y0 - d * 0.85), (a + w * 0.28, y0 - d * 0.45), (a + w * 0.2, y0 - d * 0.35), (a + w * 0.02, y0)]
    return out


def lace(k):
    """1.2 m of the sawn board under the eaves' edge, y 0 its top: the pieces join end to end."""
    l, n = 1.2, 6
    saw(k, [(-l / 2, 0), (l / 2, 0), (l / 2, -0.09)] + teeth(l, n, -0.09, 0.17) + [(-l / 2, -0.09)], 0.012, back=-0.012)
    for i in range(n):
        u = -l / 2 + l * (i + 0.5) / n
        for v in (0.0135, -0.0135):
            dot(k, u, -0.12, 0.024, v, ry=0.045)
        dot(k, u + 0.1 if i < n - 1 else u - 0.1, -0.05, 0.016, 0.0135, n=4)


def barge(k):
    """1.2 m of a gable's board, its length along v (a copy is tipped to the roof's slope), its two faces to u and -u, y 0 the roof's edge."""
    l, n = 1.2, 4
    low = [(-l / 2, 0.05), (l / 2, 0.05), (l / 2, -0.16)] + teeth(l, n, -0.16, 0.2) + [(-l / 2, -0.16)]
    for s in (-1, 1):
        k.poly('wall', [[(s * 0.02, v, y) for v, y in low]], PAINT, (s, 0, 0))
        k.poly('wall', [[(s * 0.034, v, y) for v, y in ((-l / 2, 0.05), (l / 2, 0.05), (l / 2, -0.02), (-l / 2, -0.02))]], PAINT, (s, 0, 0))
        k.poly('wall', [[(s * 0.02, v, -0.02) if s2 == 0 else (s * 0.034, v, -0.02) for s2, v in ((0, -l / 2), (0, l / 2), (1, l / 2), (1, -l / 2))]], PAINT, (0, 0, -1))
        for i in range(n):
            v = -l / 2 + l * (i + 0.5) / n
            k.poly('slats', [[(s * 0.0225, v + 0.032 * math.cos(q * math.pi / 3), -0.2 + 0.06 * math.sin(q * math.pi / 3)) for q in range(6)]], DARK, (s, 0, 0))
            k.poly('slats', [[(s * 0.0225, v + l / n / 2 + 0.02 * math.cos(q * math.pi / 2), -0.1 + 0.03 * math.sin(q * math.pi / 2)) for q in range(4)]], DARK, (s, 0, 0))
    k.poly('metal', [[(-0.045, -l / 2, 0.052), (0.045, -l / 2, 0.052), (0.045, l / 2, 0.052), (-0.045, l / 2, 0.052)]], TIN, (0, 0, 1))


def peak(k):
    """What fills a gable's head, for a slope of 1 in 1.25 (a copy is drawn out to its own): the king post with its spire and drop, a collar beam, sawn
    rays between them. y 0 the ridge, v 0 the gable boards' face."""
    t, h = 0.8, 1.05
    k.box('wall', -0.05, 0.05, -0.05, 0.05, -h - 0.12, 0.1, PAINT)
    lathe(k, 'wall', 0, 0, [(0.05, 0.1), (0.075, 0.14), (0.03, 0.22), (0.06, 0.32), (0.028, 0.42), (0.02, 0.75), (0.045, 0.8), (0.001, 1.02)], 6, PAINT)
    lathe(k, 'wall', 0, 0, [(0.001, -h - 0.42), (0.05, -h - 0.33), (0.025, -h - 0.25), (0.06, -h - 0.17), (0.05, -h - 0.12)], 6, PAINT)
    hw = h / t
    k.box('wall', -hw + 0.12, hw - 0.12, -0.035, 0.035, -h, -h + 0.1, PAINT)
    for s in (-1, 1):
        # (a sawn quarter of a wheel either side of the post)
        for i in range(5):
            a = math.pi * (0.08 + 0.42 * (i + 0.5) / 5)
            c, q = math.cos(a), math.sin(a)
            l = min((h - 0.16) / (c * t + q) if c * t + q > 0 else 9, 0.98)
            p = [(s * (c * 0.2 + q * 0.02), -h + 0.1 + q * 0.2 - c * 0.02), (s * (c * l + q * 0.055), -h + 0.1 + q * l - c * 0.055), (s * (c * (l + 0.05)), -h + 0.1 + q * (l + 0.05)), (s * (c * l - q * 0.055), -h + 0.1 + q * l + c * 0.055), (s * (c * 0.2 - q * 0.02), -h + 0.1 + q * 0.2 + c * 0.02)]
            saw(k, p, 0.016, back=-0.016)
        r0, r1 = 0.2, 0.27
        A = [math.pi * 0.5 * i / 5 for i in range(6)]
        saw(k, [(s * r1 * math.cos(a), -h + 0.1 + r1 * math.sin(a)) for a in A] + [(s * r0 * math.cos(a), -h + 0.1 + r0 * math.sin(a)) for a in A[::-1]], 0.026, back=-0.026)
        r0, r1 = 0.52, 0.575
        A = [math.pi * (0.03 + 0.47 * i / 6) for i in range(7)]
        saw(k, [(s * r1 * math.cos(a), -h + 0.1 + r1 * math.sin(a)) for a in A] + [(s * r0 * math.cos(a), -h + 0.1 + r0 * math.sin(a)) for a in A[::-1]], 0.024, back=-0.024)


def bracket(k):
    """A carved knee under the eaves, 0.6 out and 0.8 down: y 0 the soffit."""
    prof = [(0.0, 0.0), (0.6, 0.0), (0.6, -0.08), (0.5, -0.1), (0.46, -0.2), (0.34, -0.22), (0.26, -0.32), (0.2, -0.34), (0.17, -0.5), (0.1, -0.56), (0.09, -0.7), (0.05, -0.78), (0.0, -0.8)]
    for w in (-1, 1):
        k.poly('wall', [[(w * 0.05, v, y) for v, y in prof]], PAINT, (w, 0, 0))
        k.poly('slats', [[(w * 0.055, 0.2 + 0.06 * math.cos(i * math.pi / 3), -0.16 + 0.06 * math.sin(i * math.pi / 3)) for i in range(6)]], DARK, (w, 0, 0))
    for (a, b), (c, d) in zip(prof[2:-1], prof[3:]):
        k.poly('wall', [[(-0.05, a, b), (0.05, a, b), (0.05, c, d), (-0.05, c, d)]], PAINT, (0, max(0.2, b - d), -abs(a - c) - 0.01))
    k.poly('wall', [[(-0.05, 0.6, 0), (0.05, 0.6, 0), (0.05, 0.6, -0.08), (-0.05, 0.6, -0.08)]], PAINT, (0, 1, 0))


def corner(k):
    """The board on a wall's corner, 3 m: a block, a sunk field, a small capital."""
    H = 3.0
    k.box('wall', -0.11, 0.11, 0, 0.035, 0.0, H, PAINT)
    k.box('wall', -0.135, 0.135, 0, 0.055, 0.0, 0.28, PAINT)
    k.box('wall', -0.135, 0.135, 0, 0.06, H - 0.22, H - 0.12, PAINT)
    k.box('wall', -0.16, 0.16, 0, 0.085, H - 0.12, H - 0.03, PAINT)
    for s in (-1, 1):
        k.box('wall', s * 0.065, s * 0.09, 0.035, 0.05, 0.4, H - 0.34, PAINT)


# ------------------------------------------------------------------ doors: y 0 the ground floor's line
def doorway(k):
    """A street door's frame, 1.4 by 2.65 inside: half columns, coloured lights over the leaves, a sawn gable on two carved knees."""
    hw, h = 0.7, 2.65
    for s in (-1, 1):
        k.box('wall', s * hw, s * (hw + 0.2), 0, 0.05, -0.3, h, PAINT)
        k.box('wall', s * (hw - 0.005), s * (hw + 0.22), 0, 0.09, -0.3, 0.34, PAINT)
        lathe(k, 'wall', s * (hw + 0.1), 0.06, [(0.06, 0.34), (0.05, 0.45), (0.065, 0.6), (0.05, 0.75), (0.05, 1.9), (0.07, 2.05), (0.05, 2.2), (0.075, 2.38)], 6, PAINT)
        k.box('wall', s * (hw - 0.005), s * (hw + 0.23), 0, 0.12, 2.38, 2.5, PAINT)
        u = s * (hw + 0.1)
        prof = [(0.0, 2.5), (0.1, 2.52), (0.13, 2.62), (0.3, 2.72), (0.34, 2.84), (0.5, 2.88), (0.5, 2.96), (0.0, 2.96)]
        for w in (-1, 1):
            k.poly('wall', [[(u + w * 0.05, v, y) for v, y in prof]], PAINT, (w, 0, 0))
        for (a, b), (c, d) in zip(prof[:6], prof[1:7]):
            k.poly('wall', [[(u - 0.05, a, b), (u + 0.05, a, b), (u + 0.05, c, d), (u - 0.05, c, d)]], PAINT, (0, 0.6, -1))
    k.box('wall', -hw - 0.2, hw + 0.2, 0, 0.05, h, h + 0.31, PAINT)
    e, d, y0, y1 = 1.12, 0.6, 2.96, 3.5
    for s in (-1, 1):
        n = (s * (y1 - y0), 0, e)
        k.poly('metal', [[(s * e, 0, y0 + 0.06), (s * e, d, y0 + 0.06), (0, d, y1 + 0.06), (0, 0, y1 + 0.06)]], TIN, n)
        k.poly('wall', [[(s * e, 0, y0), (s * e, d, y0), (0, d, y1), (0, 0, y1)]], UNDER, (-n[0], 0, -n[2]))
        low = [(s * (e - e * i / 7), y0 + (y1 - y0) * i / 7 - (0.13 if i % 2 else 0.05)) for i in range(8)]
        saw(k, [(s * e, y0 + 0.06)] + low + [(0, y1 + 0.06)], d + 0.005, back=d - 0.02)
    saw(k, [(-0.7, y0), (0.7, y0), (0, y1 - 0.16)], 0.35)
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        c, s = math.cos(a), math.sin(a)
        l = 1 / (abs(c) / 0.6 + s / (y1 - y0 - 0.24))
        k.poly('slats', [[(c * 0.09, 0.354, y0 + 0.02 + s * 0.09), (c * l + s * 0.022, 0.354, y0 + 0.02 + s * l - c * 0.022), (c * l - s * 0.022, 0.354, y0 + 0.02 + s * l + c * 0.022)]], 0x9b9184, (0, 1, 0))
    lathe(k, 'wall', 0, d, [(0.03, y1 - 0.2), (0.045, y1 + 0.08), (0.02, y1 + 0.16), (0.045, y1 + 0.23), (0.001, y1 + 0.42)], 6, PAINT)


def leaves(k):
    """The two leaves of that door and the lights over them, 1.4 by 2.65: sunk fields, a carved lozenge, a brass knob.
    (A corner is kept in steps of 5 mm: what lies on something stands a whole step off it at least, or the two are one plane and flicker.)"""
    for s in (-1, 1):
        k.box('wall', s * 0.012, s * 0.69, 0.004, 0.03, 0.0, 2.08, PAINT)
        for y0, y1 in ((0.12, 0.62), (0.74, 1.24)):
            k.box('wall', s * 0.11, s * 0.59, 0.03, 0.045, y0, y1, PAINT)
        u, y = s * 0.35, 0.99
        k.poly('slats', [[(u - 0.17, 0.055, y), (u, 0.055, y - 0.19), (u + 0.17, 0.055, y), (u, 0.055, y + 0.19)]], 0x7b7268, (0, 1, 0))
        k.poly('slats', [[(u - 0.09, 0.06, y), (u, 0.06, y - 0.1), (u + 0.09, 0.06, y), (u, 0.06, y + 0.1)]], PAINT, (0, 1, 0))
        k.poly('slats', [[(s * 0.13, 0.04, 1.38), (s * 0.57, 0.04, 1.38), (s * 0.57, 0.04, 1.95), (s * 0.13, 0.04, 1.95)]], WARM, (0, 1, 0))
        k.box('slats', s * 0.34, s * 0.36, 0.03, 0.05, 1.38, 1.95, PAINT)
        k.box('slats', s * 0.13, s * 0.57, 0.03, 0.05, 1.65, 1.67, PAINT)
    k.box('slats', 0.05, 0.085, 0.03, 0.09, 1.0, 1.14, 0xb99a58)
    k.box('wall', -0.7, 0.7, 0, 0.05, 2.08, 2.17, PAINT)
    for i, c in enumerate((RUBY, AMBER, LEAF, AMBER, RUBY)):
        a = -0.68 + i * 0.274
        k.poly('slats', [[(a + 0.015, 0.02, 2.18), (a + 0.25, 0.02, 2.18), (a + 0.25, 0.02, 2.62), (a + 0.015, 0.02, 2.62)]], c, (0, 1, 0))
        k.box('slats', a - 0.012, a + 0.012, 0.0, 0.04, 2.17, 2.64, PAINT)


def veranda(k):
    """A glazed porch, 2.7 wide and 1.7 deep: a boarded foot, small panes with a row of coloured ones over them, a door, a gabled tin roof with
    sawn boards. y 0 the floor; the steps before it are houseparts.js's."""
    hw, d, y1 = 1.3, 1.65, 2.35
    k.box('wall', -hw - 0.06, hw + 0.06, 0, d + 0.06, -1.6, -0.02, 0x9b958d)
    post = 0.055
    def side(at, l0, l1, n):
        """a glazed side: at(p, o, y) a point p along it, o out of it"""
        def quad(a, b, c, e, o, col, kind='wall'):
            n0 = at(0, 1, 0); z = at(0, 0, 0)
            k.poly(kind, [[at(a, o, c), at(b, o, c), at(b, o, e), at(a, o, e)]], col, tuple(n0[i] - z[i] for i in range(3)))
        step = (l1 - l0) / n
        for i in range(n):
            a, b = l0 + i * step, l0 + (i + 1) * step
            quad(a, b, 0.0, 0.8, 0.0, PAINT)                        # the boarded foot, or the door's lower half
            quad(a + 0.1, b - 0.1, 0.12, 0.68, 0.012, PAINT)
            quad(a + 0.09, b - 0.09, 0.11, 0.69, 0.006, 0x8b8378, 'slats')
            m = 3
            for j in range(m):                                      # the panes and the coloured lights over them
                p, q = a + step * j / m, a + step * (j + 1) / m
                for t, (lo, hi) in enumerate(((0.8, 1.16), (1.16, 1.52), (1.52, 1.88))):
                    quad(p, q, lo, hi, -0.03, GLOW[max(0, min(3, t + 1 - round(abs(p + q - l0 - l1) / (l1 - l0) * 1.6) + (i * 5 + j * 3 + t) % 2))], 'slats')
                quad(p, q, 1.95, 2.25, -0.03, (RUBY, AMBER, LEAF)[(i + j) % 3], 'slats')
                if j:
                    quad(p - 0.012, p + 0.012, 0.8, 2.25, 0.0, PAINT, 'slats')
            for y in (1.16, 1.52):
                quad(a, b, y - 0.012, y + 0.012, 0.0, PAINT, 'slats')
            quad(a, b, 1.88, 1.95, 0.012, PAINT)
            quad(a, b, 0.78, 0.85, 0.03, PAINT)
            quad(a, b, 2.25, y1, 0.012, PAINT)
        for i in range(n + 1):
            a = l0 + i * step
            quad(a - post, a + post, 0.0, y1, 0.03, PAINT)
    side(lambda p, o, y: (p, d + o, y), -hw, hw, 3)
    for s in (-1, 1):
        side(lambda p, o, y, s=s: (s * (hw + o), p, y), 0.0, d, 2)
    k.box('slats', 0.26, 0.29, d + 0.03, d + 0.08, 0.98, 1.1, 0xb99a58)
    e, r, D = hw + 0.28, 3.28, d + 0.32                             # the roof
    ye = y1 - 0.02
    for s in (-1, 1):
        n = (s * (r - ye), 0, e)
        k.poly('metal', [[(s * e, 0, ye), (s * e, D, ye), (0, D, r), (0, 0, r)]], TIN, n)
        k.poly('wall', [[(s * e, 0, ye - 0.05), (s * e, D, ye - 0.05), (0, D, r - 0.05), (0, 0, r - 0.05)]], UNDER, (-n[0], 0, -n[2]))
        for i in range(1, 4):
            v = D * i / 4
            k.poly('slats', [[(s * e, v - 0.011, ye + 0.025), (s * e, v + 0.011, ye + 0.025), (0, v + 0.011, r + 0.025), (0, v - 0.011, r + 0.025)]], 0x84878b, (0, 0, 1))
        low = [(s * (e - e * i / 8), ye + (r - ye) * i / 8 - (0.2 if i % 2 else 0.1)) for i in range(9)]
        saw(k, [(s * e, ye + 0.02)] + low + [(0, r + 0.02)], D + 0.005, back=D - 0.02)
        m = 5                                                       # lace along its eaves
        for i in range(m):
            a, w = D * i / m, D / m
            for f in (0.0, 0.004):
                k.poly('wall', [[(s * (e - f), a, ye + 0.01), (s * (e - f), a + w, ye + 0.01), (s * (e - f), a + w, ye - 0.08), (s * (e - f), a + w * 0.7, ye - 0.13), (s * (e - f), a + w * 0.5, ye - 0.21), (s * (e - f), a + w * 0.3, ye - 0.13), (s * (e - f), a, ye - 0.08)]], PAINT, (s if f == 0 else -s, 0, 0))
    k.poly('wall', [[(-hw - 0.05, d + 0.03, y1), (hw + 0.05, d + 0.03, y1), (0, d + 0.03, r - 0.16)]], PAINT, (0, 1, 0))
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        c, s = math.cos(a), math.sin(a)
        l = 1 / (abs(c) / (hw - 0.12) + s / (r - y1 - 0.26))
        k.poly('slats', [[(c * 0.14, d + 0.034, y1 + 0.03 + s * 0.14), (c * l + s * 0.03, d + 0.034, y1 + 0.03 + s * l - c * 0.03), (c * l - s * 0.03, d + 0.034, y1 + 0.03 + s * l + c * 0.03)]], 0x9b9184, (0, 1, 0))
    lathe(k, 'wall', 0, D, [(0.001, r - 0.42), (0.04, r - 0.34), (0.035, r + 0.08), (0.02, r + 0.16), (0.05, r + 0.24), (0.001, r + 0.52)], 6, PAINT)


def gallery(k):
    """A wooden balcony, 2.4 wide and 1.05 deep: two carved knees, a railing of sawn boards, turned posts and a sawn arch up to its own small roof. y 0 its floor."""
    hw, d, H = 1.2, 1.05, 2.5
    k.box('wall', -hw, hw, 0, d, -0.1, 0.0, UNDER)
    k.box('wall', -hw - 0.02, hw + 0.02, d - 0.02, d + 0.03, -0.2, 0.02, PAINT)
    for s in (-1, 1):
        k.box('wall', s * hw - 0.02, s * hw + 0.02, 0, d, -0.2, 0.02, PAINT)
        u = s * 0.95
        prof = [(0.0, -0.1), (0.85, -0.1), (0.85, -0.2), (0.7, -0.24), (0.62, -0.4), (0.4, -0.46), (0.3, -0.66), (0.14, -0.74), (0.1, -0.98), (0.0, -1.04)]
        for w in (-1, 1):
            k.poly('wall', [[(u + w * 0.055, v, y) for v, y in prof]], PAINT, (w, 0, 0))
        for (a, b), (c, q) in zip(prof[2:-1], prof[3:]):
            k.poly('wall', [[(u - 0.055, a, b), (u + 0.055, a, b), (u + 0.055, c, q), (u - 0.055, c, q)]], PAINT, (0, 0.4, -1))
        lathe(k, 'wall', s * (hw - 0.06), d - 0.05, [(0.06, 0.0), (0.06, 0.95), (0.04, 1.05), (0.055, 1.3), (0.04, 1.6), (0.045, 1.95), (0.065, 2.05), (0.065, H)], 6, PAINT)
        # the railing at its side
        for i in range(4):
            v, w = 0.04 + i * 0.24, 0.2
            for f in (0.0, 0.012):
                k.poly('wall', [[(s * (hw - f), v + p * w, y) for p, y in ((0.0, 0.08), (1.0, 0.08), (0.8, 0.3), (1.0, 0.5), (0.8, 0.7), (1.0, 0.88), (0.0, 0.88), (0.2, 0.7), (0.0, 0.5), (0.2, 0.3))]], PAINT, (s if f == 0 else -s, 0, 0))
        k.box('wall', s * hw - 0.04, s * hw + 0.03, 0, d, 0.88, 0.95, PAINT)
        # the sawn arch's half
        A = [math.pi * 0.5 * i / 5 for i in range(6)]
        saw(k, [(s * (hw - 0.06), H), (s * (hw - 0.06), H - 0.55)] + [(s * (hw - 0.1 - 0.9 * math.sin(a)), H - 0.55 + 0.42 * (1 - math.cos(a)) + 0.03 * (i % 2)) for i, a in enumerate(A)] + [(0, H - 0.12), (0, H)], d - 0.04, back=d - 0.07)
        dot(k, s * (hw - 0.26), H - 0.2, 0.06, d - 0.037)
    n = 9
    for i in range(n):
        a, w = -hw + 0.13 + i * (2 * hw - 0.26) / n, (2 * hw - 0.26) / n * 0.86
        saw(k, [(a + p * w, y) for p, y in ((0.0, 0.08), (1.0, 0.08), (0.8, 0.3), (1.0, 0.5), (0.8, 0.7), (1.0, 0.88), (0.0, 0.88), (0.2, 0.7), (0.0, 0.5), (0.2, 0.3))], d, back=d - 0.02)
        dot(k, a + w / 2, 0.5, 0.035, d + 0.002)
    k.box('wall', -hw, hw, d - 0.05, d + 0.03, 0.88, 0.95, PAINT)
    k.box('wall', -hw - 0.02, hw + 0.02, d - 0.09, d + 0.0, H, H + 0.12, PAINT)
    for s in (-1, 1):
        k.box('wall', s * hw - 0.05, s * hw + 0.02, 0, d, H, H + 0.12, PAINT)
    e, D = hw + 0.2, d + 0.24
    k.poly('metal', [[(-e, 0, H + 0.5), (e, 0, H + 0.5), (e, D, H + 0.14), (-e, D, H + 0.14)]], TIN, (0, 0.35, 1))
    k.poly('wall', [[(-e, 0, H + 0.44), (e, 0, H + 0.44), (e, D, H + 0.09), (-e, D, H + 0.09)]], UNDER, (0, -0.35, -1))
    l = 2 * e
    saw(k, [(-e, H + 0.16), (e, H + 0.16), (e, H + 0.06)] + teeth(l, 12, H + 0.06, 0.14) + [(-e, H + 0.06)], D, back=D - 0.02)
    for s in (-1, 1):
        k.poly('wall', [[(s * e, 0, H + 0.5), (s * e, D, H + 0.14), (s * e, D, H + 0.06), (s * e, 0, H + 0.36)]], PAINT, (s, 0, 0))


UNITS = [('plain', T.casing, None, True), ('pilasters', pilasters, None, True), ('sunburst', sunburst, None, True), ('curled', curled, None, True), ('shutters', shutters, None, True),
         ('lace', lace, None, False), ('barge', barge, None, False), ('peak', peak, None, False), ('bracket', bracket, None, True), ('corner', corner, None, True),
         ('doorway', doorway, -0.3, True), ('leaves', leaves, None, True), ('veranda', veranda, -0.4, True), ('gallery', gallery, None, True)]


def shine(path):
    """The panes' last figure of colour 254, as a lamp's glass has it: the game lights them a little."""
    want = {(c >> 16 & 255, c >> 8 & 255, c & 255) for c in SHINE}
    b, o, n = bytearray(open(path, 'rb').read()), 4, 0
    for _ in range(struct.unpack_from('<I', b, 0)[0]):
        m = struct.unpack_from('<I', b, o)[0]
        for i in range(m):
            q = o + 4 + i * 20 + 12
            if tuple(b[q:q + 3]) in want and b[q + 3] == 255:
                b[q + 3] = 254; n += 1
        o += 4 + m * 20
    open(path, 'wb').write(b)
    print('panes', n // 3)


if __name__ == '__main__':
    bake_units(UNITS, 'timber', OUT, flush=True)
    from soften import soften
    soften(OUT, 'timber')
    shine(os.path.join(OUT, 'timber.bin'))
