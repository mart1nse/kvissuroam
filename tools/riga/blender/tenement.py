"""The parts of the fronts of Riga's tenements, made once in Blender with their contact shade baked (24 Dec 2026, Martin: "go for full realism with
blender in terms again of facades, colors, shapes"): masks, shells and keystones over the windows, garlands under them, pilasters, the hanging
ribbons of Art Nouveau, bracketed cornices, iron balconies on consoles, big doorways, arched shop fronts, and what crowns a gable, a turret, an
oriel. A kit, not a model a house: src/world/riga/tenements.js sets copies of them near the car on what tools/riga/tenements.py has composed.

    /path/to/python-with-bpy tools/riga/blender/tenement.py      (bpy==5.3.1, half a minute), then node tools/tartu/partsfar.mjs public/data/riga/bake/tenement

A unit's frame as in tools/tartu/blender/houseparts.py: u along the wall from the thing's middle, v out of the wall, y up from what the unit says; PAINT
takes the copy's own colour. The first seven are what tools/riga/tenements.py names in MARKS, in its order.
Drawn from the street photographs of Alberta, Elizabetes, Strelnieku, Brivibas, Gertrudes and Caka as a whole, after no one house.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'fin', 'blender'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tartu', 'blender'))
import importlib.util                                                                                              # noqa: E402
spec = importlib.util.spec_from_file_location('tartuparts', os.path.join(HERE, '..', '..', 'tartu', 'blender', 'houseparts.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
from build import lathe                                                                                            # noqa: E402
from houseparts import PAINT, bake_units, tube                                                                       # noqa: E402

crown, slope = T.crown, T.slope
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake')
TIN, IRON = 0x74777b, 0x33363a
W1, H1 = 0.56, 1.95                                              # the plastered window's half width and height


def relief(k, u0, u1, y0, y1, n, m, f, col=PAINT, kind='wall'):
    """What stands out of the wall by f(u, y) metres (nothing where it is not over 0), on a net of n by m."""
    P = [(u0 + (u1 - u0) * i / n, y0 + (y1 - y0) * j / m) for j in range(m + 1) for i in range(n + 1)]
    D = [f(*p) for p in P]
    verts = [(u, max(d, 0.0), y) for (u, y), d in zip(P, D)]
    faces, outs = [], []
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i
            q = (a, a + 1, a + n + 2, a + n + 1)
            if max(D[x] for x in q) > 0.004:
                faces.append(q); outs.append((0, 1, 0))
    if faces:
        k.parts[kind].append(('smooth', (verts, faces, outs), col))


bump = lambda u, y, cu, cy, ru, ry, d: d * math.sqrt(max(0.0, 1 - ((u - cu) / ru) ** 2 - ((y - cy) / ry) ** 2))


def ribbon(k, path, w, d, col=PAINT):
    """A band along points (u, y) on the wall, w wide, a low ridge of d."""
    for (u0, y0), (u1, y1) in zip(path[:-1], path[1:]):
        dx, dy = u1 - u0, y1 - y0
        l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l * w / 2, dx / l * w / 2
        for s in (-1, 1):
            k.poly('wall', [[(u0 + s * nx, 0, y0 + s * ny), (u1 + s * nx, 0, y1 + s * ny), (u1, d, y1), (u0, d, y0)]], col, (s * nx * 2 / w, 0.9, s * ny * 2 / w))


def arc(cu, cy, ru, ry, a0, a1, n):
    return [(cu + ru * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def moulding(k, path, w, d, col=PAINT, closed=False):
    """An archivolt along points (u, y): a flat band w wide and d deep, its outer and inner edges."""
    n = len(path)
    for i in range(n - 1):
        (u0, y0), (u1, y1) = path[i], path[i + 1]
        def off(j):
            a, b = path[max(0, j - 1)], path[min(n - 1, j + 1)]
            l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            return -(b[1] - a[1]) / l, (b[0] - a[0]) / l
        p, q = off(i), off(i + 1)
        a, b = (u0 + p[0] * w, y0 + p[1] * w), (u1 + q[0] * w, y1 + q[1] * w)
        k.poly('wall', [[(u0, d, y0), (u1, d, y1), (b[0], d, b[1]), (a[0], d, a[1])]], col, (0, 1, 0))
        k.poly('wall', [[(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], d, b[1]), (a[0], d, a[1])]], col, (p[0] + q[0], 0, p[1] + q[1]))
        k.poly('wall', [[(u0, 0, y0), (u1, 0, y1), (u1, d, y1), (u0, d, y0)]], col, (-p[0] - q[0], 0, -p[1] - q[1]))


# ------------------------------------------------------------------ what crowns a house (tenements.py's MARKS)
def finial(k):
    """A turret's spike of tin: a collar, a ball, a needle with a small star of leaves."""
    lathe(k, 'metal', 0, 0, [(0.2, -0.12), (0.13, 0.05), (0.07, 0.22), (0.15, 0.36), (0.15, 0.48), (0.05, 0.6), (0.035, 1.0), (0.09, 1.08), (0.035, 1.16), (0.001, 1.95)], 7, PAINT)


def urn(k):
    """A stone vase on its foot, 0.95 m."""
    k.box('wall', -0.24, 0.24, -0.24, 0.24, 0, 0.2, PAINT)
    lathe(k, 'wall', 0, 0, [(0.14, 0.2), (0.08, 0.3), (0.24, 0.52), (0.25, 0.64), (0.15, 0.72), (0.2, 0.78), (0.1, 0.88), (0.001, 1.0)], 8, PAINT)


def sun(k):
    """What fills a gable's head: a shell in a wreath, a ribbon falling to each side, a crest over the coping. y 0 the gable's top."""
    cy = -0.72
    def shell(u, y):
        r, a = math.hypot(u, y - cy + 0.12), math.atan2(y - cy + 0.12, u)
        return 0.0 if r > 0.44 or y < cy - 0.2 else 0.07 + 0.07 * abs(math.cos(a * 4.5)) * min(1, r / 0.2) + bump(u, y, 0, cy - 0.12, 0.13, 0.13, 0.09)
    relief(k, -0.45, 0.45, cy - 0.24, cy + 0.36, 14, 8, shell)
    moulding(k, arc(0, cy, 0.5, 0.46, math.pi * 1.2, -math.pi * 0.2, 12)[::1], 0.09, 0.1)
    for s in (-1, 1):
        ribbon(k, [(s * 0.5, cy + 0.02), (s * 0.85, cy + 0.12), (s * 1.18, cy - 0.12), (s * 1.42, cy - 0.5)], 0.16, 0.09)
        ribbon(k, [(s * 1.42, cy - 0.5), (s * 1.34, cy - 0.9), (s * 1.44, cy - 1.3)], 0.12, 0.07)
        relief(k, s * 1.42 - 0.17, s * 1.42 + 0.17, cy - 0.68, cy - 0.34, 4, 4, lambda u, y, s=s: bump(u, y, s * 1.42, cy - 0.51, 0.17, 0.17, 0.12))
    prof = [(-0.5, 0.0), (-0.42, 0.2), (-0.2, 0.24), (0, 0.52), (0.2, 0.24), (0.42, 0.2), (0.5, 0.0)]
    for v, n in ((0.12, 1), (-0.3, -1)):
        k.poly('wall', [[(u, v, y) for u, y in prof]], PAINT, (0, n, 0))
    for (a, b), (c, d) in zip(prof[:-1], prof[1:]):
        k.poly('wall', [[(a, 0.12, b), (c, 0.12, d), (c, -0.3, d), (a, -0.3, b)]], PAINT, (-(d - b), 0, c - a))


def corbel(k):
    """The drop an oriel's foot ends in: a leaf cone and its bud. y 0 where the foot has drawn in to the wall."""
    lathe(k, 'wall', 0, 0.02, [(0.02, -0.62), (0.09, -0.52), (0.06, -0.42), (0.17, -0.22), (0.26, -0.02), (0.3, 0.1)], 8, PAINT)


def bars(k, half, depth, y1, belly=0.12, step=0.15, col=IRON):
    """An iron railing on three sides: bars that swell out at the foot, a ring in each third, a hand rail."""
    n = round(2 * half / step)
    for i in range(n + 1):
        u = -half + 2 * half * i / n
        pts = [(u, depth, 0.02), (u, depth + belly, 0.28), (u, depth + 0.01, 0.62), (u, depth, y1)] if belly else [(u, depth, 0.02), (u, depth, y1)]
        for a, b in zip(pts[:-1], pts[1:]):
            k.poly('slats', [[(a[0] - 0.011, a[1], a[2]), (a[0] + 0.011, a[1], a[2]), (b[0] + 0.011, b[1], b[2]), (b[0] - 0.011, b[1], b[2])]], col, (0, 1, 0.1))
            k.poly('slats', [[(a[0] - 0.011, a[1] - 0.004, a[2]), (a[0] + 0.011, a[1] - 0.004, a[2]), (b[0] + 0.011, b[1] - 0.004, b[2]), (b[0] - 0.011, b[1] - 0.004, b[2])]], col, (0, -1, -0.1))
    m = max(2, round(depth / step))
    for s in (-1, 1):
        for i in range(m):
            v = 0.04 + (depth - 0.04) * i / m
            for w in (-1, 1):
                k.poly('slats', [[(s * half, v - 0.011, 0.02), (s * half, v + 0.011, 0.02), (s * half, v + 0.011, y1), (s * half, v - 0.011, y1)]], col, (w, 0, 0))
        k.box('metal', s * half - 0.02, s * half + 0.02, 0, depth, y1, y1 + 0.045, col)
    k.box('metal', -half - 0.02, half + 0.02, depth - 0.02, depth + 0.025, y1, y1 + 0.045, col)
    k.box('metal', -half, half, depth - 0.01, depth + 0.012, 0.66, 0.68, col)


def rail(k):
    """The railing of the balcony on an oriel's top: 2.4 m wide, 0.9 deep, y 0 its floor."""
    bars(k, 1.2, 0.86, 0.95, 0.0)


def ball(k):
    """A stone ball on a block."""
    k.box('wall', -0.2, 0.2, -0.2, 0.2, 0, 0.3, PAINT)
    k.box('wall', -0.25, 0.25, -0.25, 0.25, 0.3, 0.37, PAINT)
    lathe(k, 'wall', 0, 0, [(0.08, 0.36), (0.19, 0.46), (0.23, 0.6), (0.17, 0.75), (0.001, 0.82)], 8, PAINT)


def vane(k):
    """A weather vane on its rod."""
    lathe(k, 'metal', 0, 0, [(0.12, -0.1), (0.04, 0.1), (0.03, 1.6), (0.001, 1.9)], 5, IRON)
    lathe(k, 'metal', 0, 0, [(0.001, 0.42), (0.13, 0.54), (0.001, 0.66)], 7, 0xc9a24e)
    for s in (-1, 1):
        k.poly('slats', [[(-0.75, s * 0.008, 1.12), (-0.3, s * 0.008, 1.22), (-0.3, s * 0.008, 1.1), (0.55, s * 0.008, 1.1), (0.75, s * 0.008, 1.3), (0.55, s * 0.008, 1.5), (-0.3, s * 0.008, 1.42), (-0.3, s * 0.008, 1.32)]], IRON, (0, s, 0))


# ------------------------------------------------------------------ round a window of 1.12 by 1.95: y 0 its head
def arch(k):
    """A blind arch over the window: an archivolt on two small impost blocks, a shell in its field, a keystone."""
    moulding(k, arc(0, 0.16, W1 + 0.02, 0.5, math.pi, 0, 10), 0.15, 0.1)
    for s in (-1, 1):
        k.box('wall', s * (W1 - 0.0), s * (W1 + 0.22), 0, 0.14, 0.02, 0.17, PAINT)
    def fan(u, y):
        r, a = math.hypot(u / (W1 + 0.02), (y - 0.16) / 0.5), math.atan2((y - 0.16) / 0.5, u / W1)
        return 0.0 if r > 1.02 or y < 0.15 else 0.028 + 0.03 * abs(math.cos(a * 5)) * r
    relief(k, -W1, W1, 0.16, 0.66, 12, 4, fan)
    k.box('wall', -0.09, 0.09, 0, 0.17, 0.56, 0.9, PAINT)
    k.box('wall', -0.12, 0.12, 0, 0.2, 0.9, 0.96, PAINT)


def key(k):
    """A keystone of three wedges over the frame and a short straight hood."""
    for u0, u1, h, d in ((-0.1, 0.1, 0.46, 0.13), (0.12, 0.3, 0.36, 0.08), (-0.3, -0.12, 0.36, 0.08)):
        t = lambda u: u * 1.22
        k.poly('wall', [[(u0, d, 0.0), (u1, d, 0.0), (t(u1), d, h), (t(u0), d, h)]], PAINT, (0, 1, 0))
        k.poly('wall', [[(t(u0), 0, h), (t(u1), 0, h), (t(u1), d, h), (t(u0), d, h)]], PAINT, (0, 0, 1))
        k.poly('wall', [[(u0, 0, 0), (u1, 0, 0), (u1, d, 0), (u0, d, 0)]], PAINT, (0, 0, -1))
        for u, s in ((u0, -1), (u1, 1)):
            k.poly('wall', [[(u, 0, 0), (u, d, 0), (t(u), d, h), (t(u), 0, h)]], PAINT, (s, 0, 0))
    y = crown(k, 'wall', W1 + 0.1, 0.46, [(0.08, 0.05), (0.15, 0.05)])
    slope(k, W1 + 0.1 + 0.16, y, y + 0.05, 0.16, TIN)


def mask(k):
    """A woman's face with her hair flowing to both sides, under a drip moulding that rises over her: Art Nouveau's own keystone."""
    c = 0.42
    def face(u, y):
        d = bump(u, y, 0, c, 0.17, 0.25, 0.2)
        d = max(d, bump(u, y, 0, c - 0.02, 0.035, 0.09, 0.24))                       # the nose
        d -= 0.035 * math.exp(-(((abs(u) - 0.075) / 0.035) ** 2 + ((y - c - 0.045) / 0.03) ** 2))      # the eyes
        d -= 0.03 * math.exp(-((u / 0.06) ** 2 + ((y - c + 0.125) / 0.012) ** 2))
        hair = max(bump(u, y, 0, c + 0.13, 0.27, 0.22, 0.17), bump(abs(u), y, 0.25, c - 0.03, 0.13, 0.3, 0.13), bump(abs(u), y, 0.42, c - 0.16, 0.2, 0.12, 0.09)) + 0.012 * math.sin(abs(u) * 60 + y * 30)
        return max(d, hair if hair > 0.02 else 0)
    relief(k, -0.6, 0.6, 0.04, 0.78, 16, 11, face)
    path = [(-W1 - 0.2, 0.12), (-W1 - 0.2, 0.42), (-0.44, 0.52), (-0.3, 0.76), (0, 0.86), (0.3, 0.76), (0.44, 0.52), (W1 + 0.2, 0.42), (W1 + 0.2, 0.12)]
    moulding(k, path, 0.08, 0.13)


def swag(k):
    """A garland under the sill, two rosettes and the ends falling from them: y 0 its middle, 1.1 m wide."""
    path = arc(0, 0.16, 0.42, 0.34, math.pi, 2 * math.pi, 8)
    tube(k, 'wall', [(u, 0.03, y) for u, y in path], 0.075, 5, PAINT)
    for s in (-1, 1):
        relief(k, s * 0.42 - 0.13, s * 0.42 + 0.13, 0.04, 0.3, 4, 4, lambda u, y, s=s: bump(u, y, s * 0.42, 0.17, 0.13, 0.13, 0.11))
        ribbon(k, [(s * 0.46, 0.08), (s * 0.52, -0.12), (s * 0.48, -0.28)], 0.11, 0.05)


def pilaster(k):
    """A pilaster a storey high (3.9 m): its foot, a sunk field, a capital of leaves and a block."""
    H = 3.9
    k.box('wall', -0.24, 0.24, 0, 0.08, 0.3, H - 0.62, PAINT)
    k.box('wall', -0.3, 0.3, 0, 0.13, 0.0, 0.3, PAINT)
    for s in (-1, 1):
        k.box('wall', s * 0.15, s * 0.2, 0.08, 0.105, 0.45, H - 0.8, PAINT)
    relief(k, -0.29, 0.29, H - 0.64, H - 0.16, 8, 4, lambda u, y: 0.1 + 0.13 * max(0.0, (y - H + 0.64) / 0.48) ** 1.5 * (0.8 + 0.2 * abs(math.cos(u * 16))) if abs(u) < 0.29 else 0.05)
    k.box('wall', -0.33, 0.33, 0, 0.24, H - 0.16, H - 0.05, PAINT)


def drop(k):
    """The wreath and hanging ribbons at the head of an upright band (Art Nouveau): y 0 the wreath's middle, 2 m down."""
    moulding(k, arc(0, 0, 0.17, 0.17, 0, 2 * math.pi, 10), 0.1, 0.1)
    for u, y in ((-0.13, -1.5), (0, -1.95), (0.13, -1.5)):
        ribbon(k, [(u * 0.8, -0.24), (u, y)], 0.085, 0.06)
        relief(k, u - 0.075, u + 0.075, y - 0.13, y + 0.05, 3, 3, lambda a, b, u=u, y=y: bump(a, b, u, y - 0.04, 0.075, 0.09, 0.08))


def bracket(k):
    """2.6 m of a cornice on four brackets: a frieze, the brackets, a deep corona, its gutter's edge. y 0 the wall's top; the pieces join end to end."""
    hw = 1.3
    prof = [(0.0, -0.62), (0.05, -0.62), (0.05, -0.5), (0.1, -0.46), (0.1, -0.2), (0.5, -0.17), (0.5, -0.05), (0.58, 0.02), (0.58, 0.1), (0.0, 0.16)]
    for (a, b), (c, d) in zip(prof[:-1], prof[1:]):
        n = (0, (d - b) or 0.0, -(c - a))
        k.poly('metal' if b >= 0.1 else 'wall', [[(-hw, a, b), (hw, a, b), (hw, c, d), (-hw, c, d)]], TIN if b >= 0.1 else PAINT, n if abs(n[1]) + abs(n[2]) else (0, 1, 0))
    for i in range(4):
        u = -hw + 0.325 + i * 0.65
        k.box('wall', u - 0.09, u + 0.09, 0.08, 0.44, -0.3, -0.18, PAINT)
        k.box('wall', u - 0.08, u + 0.08, 0.08, 0.27, -0.42, -0.3, PAINT)


def balcony(k):
    """An iron balcony on two stone consoles, 2.2 m wide, 0.95 deep: y 0 its floor."""
    k.box('wall', -1.12, 1.12, 0, 0.98, -0.13, 0.0, PAINT)
    k.box('wall', -1.06, 1.06, 0, 0.92, -0.2, -0.13, PAINT)
    for s in (-1, 1):
        u = s * 0.78
        pts = [(0.03, -0.98), (0.14, -0.86), (0.2, -0.6), (0.42, -0.42), (0.74, -0.34), (0.8, -0.2)]
        for (v0, y0), (v1, y1) in zip(pts[:-1], pts[1:]):
            k.poly('wall', [[(u - 0.1, v0, y0), (u + 0.1, v0, y0), (u + 0.1, v1, y1), (u - 0.1, v1, y1)]], PAINT, (0, y1 - y0, -(v1 - v0)))
        for w in (-1, 1):
            k.poly('wall', [[(u + w * 0.1, 0, -0.98)] + [(u + w * 0.1, v, y) for v, y in pts] + [(u + w * 0.1, 0, -0.2)]], PAINT, (w, 0, 0))
    bars(k, 1.05, 0.92, 0.98, 0.14)


def portal(k):
    """A great street door's frame, 1.4 by 2.9 inside: half columns on high feet, a broken arch with a cartouche, a step of mouldings."""
    hw, h = 0.7, 2.9
    for s in (-1, 1):
        k.box('wall', s * hw, s * (hw + 0.12), 0, 0.09, -0.3, h, PAINT)
        u = s * (hw + 0.3)
        k.box('wall', u - 0.2, u + 0.2, 0, 0.34, -0.3, 0.62, PAINT)
        k.box('wall', u - 0.23, u + 0.23, 0, 0.37, 0.62, 0.69, PAINT)
        lathe(k, 'wall', u, 0.17, [(0.17, 0.69), (0.14, 0.8), (0.135, 2.5), (0.15, 2.56), (0.2, 2.78)], 8, PAINT)
        k.box('wall', u - 0.22, u + 0.22, 0, 0.38, 2.78, 2.9, PAINT)
    k.box('wall', -hw - 0.5, hw + 0.5, 0, 0.2, h, h + 0.26, PAINT)
    y = crown(k, 'wall', hw + 0.36, h + 0.26, [(0.28, 0.05), (0.38, 0.06), (0.44, 0.05)])
    slope(k, hw + 0.36 + 0.45, y, y + 0.04, 0.45, TIN)
    for s in (-1, 1):                                                              # the arch's two broken halves
        moulding(k, [(s * (hw + 0.4 - 0.85 * t), y + 0.03 + 0.62 * math.sin(t * 1.35)) for t in (0, 0.25, 0.5, 0.75, 1.0)][::s], 0.16, 0.3)
    relief(k, -0.34, 0.34, y + 0.02, y + 0.95, 8, 10, lambda u, q: max(bump(u, q, 0, y + 0.46, 0.33, 0.45, 0.3), bump(u, q, 0, y + 0.46, 0.22, 0.32, 0.36) - 0.06))


def shoparch(k):
    """A shop window's stone arch, 2.0 m wide and 2.75 high inside: quoins up to the springing, a flat arch of wedges, a keystone. y 0 the pavement."""
    hw, h = 1.0, 2.75
    for s in (-1, 1):
        for i in range(5):
            w = 0.26 if i % 2 else 0.34
            k.box('wall', s * hw, s * (hw + w), 0, 0.07, 0.02 + i * 0.44, 0.42 + i * 0.44, PAINT)
    pts = arc(0, 2.2, hw, h - 2.2, math.pi, 0, 10)
    moulding(k, pts, 0.26, 0.09)
    # (what the arch leaves of the painted square window over it)
    for i in range(10):
        (u0, y0), (u1, y1) = pts[i], pts[i + 1]
        k.poly('wall', [[(u0, 0.02, y0), (u1, 0.02, y1), (u1, 0.02, h + 0.02), (u0, 0.02, h + 0.02)]], PAINT, (0, 1, 0))
    k.box('wall', -0.13, 0.13, 0, 0.2, h - 0.06, h + 0.36, PAINT)


def jframe(k):
    """Art Nouveau's window frame: a moulding that comes down from the head as two ears, rounded shoulders, a sill on a leaf. y 0 the window's foot."""
    p = [(-W1 - 0.02, 0.75), (-W1 - 0.02, H1 - 0.12), (-W1 + 0.1, H1 + 0.02), (W1 - 0.1, H1 + 0.02), (W1 + 0.02, H1 - 0.12), (W1 + 0.02, 0.75)]
    moulding(k, p, 0.13, 0.075)
    for s in (-1, 1):
        relief(k, s * (W1 + 0.09) - 0.1, s * (W1 + 0.09) + 0.1, 0.5, 0.78, 3, 4, lambda u, y, s=s: bump(u, y, s * (W1 + 0.09), 0.66, 0.1, 0.14, 0.1))
        k.poly('wall', [[(s * W1, 0.012, H1 - 0.13), (s * (W1 - 0.12), 0.012, H1 + 0.02), (s * W1, 0.012, H1 + 0.02)]], PAINT, (0, 1, 0))
    k.box('wall', -W1 - 0.16, W1 + 0.16, 0, 0.14, -0.1, -0.01, PAINT)
    slope(k, W1 + 0.17, -0.01, 0.03, 0.15, TIN)


UNITS = [('finial', finial, None, False), ('urn', urn, None, False), ('sun', sun, None, True), ('corbel', corbel, None, True), ('rail', rail, None, True), ('ball', ball, None, False), ('vane', vane, None, False),
         ('arch', arch, None, True), ('key', key, None, True), ('mask', mask, None, True), ('swag', swag, None, True), ('pilaster', pilaster, None, True), ('drop', drop, None, True),
         ('bracket', bracket, None, True), ('balcony', balcony, None, True), ('portal', portal, -0.3, True), ('shoparch', shoparch, 0.0, True), ('jframe', jframe, None, True),
         ('surround', T.surround, None, True), ('hood', T.hood, None, True), ('pediment', T.pediment, None, True), ('cornice', T.cornice, None, True)]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bake_units(UNITS, 'tenement', OUT, flush=True)
    from soften import soften
    soften(OUT, 'tenement')
