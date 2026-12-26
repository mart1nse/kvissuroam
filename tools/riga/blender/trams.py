"""Riga's two trams, made whole again in Blender (Martin, 26 Dec 2026, pinned on a picture of one: "trams could use perhaps some more detail and blendered
look? with shades etc"). lines.py takes the shapes from here; what is painted on them, and the shade where they meet, is one picture for all of them.

    /tmp/bv/bin/python tools/riga/blender/trams.py            (bpy 5.3.1, some two minutes on four cores: the shade is Cycles')
                                                              writes public/data/riga/bake/trams.webp; then lines.py for the shapes
    ... trams.py quick                                        the picture without the shade, for a look at the paint
    ... trams.py view <dir>                                   both trams in a small studio, to look at

  thead ttail tmid     the low floor tram by the section: its nose with the joint at u 0, the same as its other end (its doors on the other side, for it
                       stands turned round), the middle with both joints at u +-5.2. Doors to the right alone, as in the street
  tatra                the old four axle tram, two of them a set

u along the way with the nose along + u, v to its right, y up from the rails' tops. Three forms each: `fine` 2 near by, 1, and 0 from afar.

How it is made. A body is one smooth skin (`Skin`: how wide it is at each height, how far each height of the nose stands back, how round it is seen from above),
so light runs over it as over pressed sheet and bent glass. Nothing thinner than a hand is a shape on it: the livery's edges, the joints between the plates, the
rubber round a pane, handles, louvres, road dirt are in the picture, a centimetre a dot, laid on by the place of each point (`Chart`: a flat look at one part of
the body). What stands proud or lies deep is a shape: the covers over the wheels and the dark gap round them, the bellows fold by fold, the door posts, lamps,
wipers, mirrors, the old tram's windows with their frames, its folding doors, wheels and springs, all that lies on the roofs.
In a chart of glass the red is how clear the pane is (none: black glass, or what stands before it), the green how pale what is not clear is, the blue how much of
that is the livery's blue. Shapes and colours after street photographs of 2019 to 2024, for looking at only; no operator's name, number or mark, no maker's badge.
"""
import math
import os
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolling as R  # noqa: E402  (its parts.py, its livery's colours)
from parts import Face, Kit, hold, normal_of, soft, srgb  # noqa: E402

BLUE, WHITE, INK, DARK = R.BLUE, R.WHITE, 0x1d1d22, 0x3a393e
STEEL, RUST, RUBBER = 0x8d8c90, 0x6e5f55, 0x26262a
SIZE = 2048                                               # (the picture's side; a phone takes it at half)
WHITE3 = (1.0, 1.0, 1.0)


# ---------------------------------------------------------------- the picture: flat looks at the bodies
class Chart:
    """A piece of the picture: x, y its corner in dots, a0 a1 and b0 b1 what of the body it shows in metres (across, and up), ppm dots a metre; `see` a point
    (u, v, y) as it lies in it, `at` the point of the body that a place in it shows. wide, tall: the whole picture's sides, for all of them."""
    wide = tall = SIZE

    def __init__(self, x, y, a0, a1, b0, b1, ppm, see, at, glass=False):
        self.x, self.y, self.a0, self.a1, self.b0, self.b1, self.ppm, self.see, self.at, self.glass = x, y, a0, a1, b0, b1, ppm, see, at, glass
        self.w, self.h = math.ceil((a1 - a0) * ppm), math.ceil((b1 - b0) * ppm)
        assert x >= 0 and y >= 0 and x + self.w <= Chart.wide and y + self.h <= Chart.tall, (x, y, self.w, self.h)

    def uv(self, p):
        a, b = self.see(p)
        a, b = min(self.a1, max(self.a0, a)), min(self.b1, max(self.b0, b))
        return ((self.x + (a - self.a0) * self.ppm) / Chart.wide, (self.y + (self.b1 - b) * self.ppm) / Chart.tall)

    def grid(self):
        a = self.a0 + (np.arange(self.w) + 0.5) / self.ppm
        b = self.b1 - (np.arange(self.h) + 0.5) / self.ppm
        return np.meshgrid(a, b)


SIDE, FRONT = (lambda p: (p[0], p[2])), (lambda p: (p[1], p[2]))
SLOPE = math.sqrt(0.5)
ROOF = lambda p: (p[0], (p[2] - abs(p[1])) * SLOPE)       # (the roof unrolled: seen from 45 degrees over its edge, from the side's top to the ridge)


# ---------------------------------------------------------------- the bodies
class Skin:
    """One smooth body from u a to b. prof [(height, half width)...] from the sill to the ridge; at a rounded end, of each height: `tip` how far it stands
    back from the end, `deep` over what length it rounds in, `n` how square it is seen from above (2 an ellipse). ends: which are rounded, ((tip, deep, n), None)
    the nose alone. lean (from, to): the straight side runs to `to` at the height of the doors; higher up, where the end stands further back, its last columns
    from `from` on lean back with it."""

    def __init__(self, a, b, prof, nose=None, tail=None, lean=None):
        self.a, self.b, self.y0, self.y1 = a, b, prof[0][0], prof[-1][0]
        f = lambda q: PchipInterpolator(*zip(*q))
        self.W = f(prof)
        self.nose, self.tail = (nose and (f(nose[0]), f(nose[1]), nose[2])), (tail and (f(tail[0]), f(tail[1]), tail[2]))
        self.lean, self.ua, self.ub = lean, -lean[1] if tail else a, lean[1] if nose else b

    def point(self, c, y, o):
        """The skin's point at a column: ('u', metres) along its straight side, ('n' or 't', degrees) round its nose or tail from the side to the middle."""
        y = min(self.y1, max(self.y0, y))
        w = max(0.0, float(self.W(y)))
        if c[0] == 'u':
            u = c[1]
            for e, s, end in ((self.nose, 1, self.b), (self.tail, -1, self.a)):
                if e and s * u > self.lean[0]:
                    u -= s * max(0.0, self.lean[1] - (s * end - float(e[0](y)) - float(e[1](y)))) * (s * u - self.lean[0]) / (self.lean[1] - self.lean[0])
            return (u, o * w, y)
        tip, deep, n = self.nose if c[0] == 'n' else self.tail
        t, d, q = float(tip(y)), float(deep(y)), math.radians(c[1])
        s, k = math.sin(q), math.cos(q)
        r = (abs(k) ** n + abs(s) ** n) ** (-1 / n)
        x = d * (1 - r * s)
        return ((self.b - t - x) if c[0] == 'n' else (self.a + t + x), o * w * r * k, y)

    def normal(self, c, y, o):
        e, h = 0.6, 0.006
        y = min(self.y1 - h - 1e-4, max(self.y0 + h, y))
        P = lambda c, y: np.array(self.point(c, y, o))
        du = np.array((1.0, 0, 0)) if c[0] == 'u' else (P((c[0], c[1] + e), y) - P((c[0], c[1] - e), y)) * (1 if c[0] == 'n' else -1)
        n = np.cross(du, P(c, y + h) - P(c, y - h))
        l = np.linalg.norm(n)
        if l < 1e-12:
            return (0.0, 0.0, 1.0)
        n = n / l
        # (outwards: to its own side, and at an end where it has hardly any side, the way that end looks)
        way = 0 if c[0] == 'u' else 1 if c[0] == 'n' else -1
        out = n[1] * o * 0.6 + n[0] * way + max(0.0, n[2]) * 0.2 if way else n[1] * o + max(0.0, n[2]) * 0.2
        return tuple(n if out > 0 else -n)

    def back(self, v, y, end='n'):
        """How far along u the rounded end stands at (v, y), for a list of places."""
        tip, deep, n = self.nose if end == 'n' else self.tail
        s = np.clip(np.abs(v) / np.maximum(self.W(y), 1e-3), 0, 1)
        x = deep(y) * (1 - (1 - s ** n) ** (1 / n))
        return self.b - tip(y) - x if end == 'n' else self.a + tip(y) + x

    def round(self, steps, end='n'):
        return [(end, 90.0 * i / steps) for i in range(steps + 1)] if end == 'n' else [(end, 90.0 - 90.0 * i / steps) for i in range(steps + 1)]


def put(k, part, pts, nors, uvs, col=WHITE3):
    """A face of the skin: its points once each, the way round its normals look."""
    seen = []
    for i, p in enumerate(pts):
        if all(math.dist(p, pts[j]) > 1e-5 for j in seen):
            seen.append(i)
    if len(seen) < 3:
        return
    p = [(pts[i][0], pts[i][2] - k.y0, pts[i][1]) for i in seen]
    m = [(nors[i][0], nors[i][2], nors[i][1]) for i in seen]
    uv = [uvs[i] for i in seen]
    n = normal_of(p)
    if n == (0.0, 0.0, 0.0):
        return
    if sum(n[i] * sum(q[i] for q in m) for i in range(3)) < 0:
        p.reverse(); m.reverse(); uv.reverse()
        n = tuple(-x for x in n)
    k.f.append(Face(part, p, [col] * len(p), n, m, lit=True, uv=uv))


def lay(k, skin, cols, rows, pick, sides=(-1, 1), low=None):
    """The skin over a grid: pick(column, next, y, next y, side) says a cell's part and its chart, or nothing. low(u): where the skin ends below."""
    down = low or (lambda u: -9.0)
    for o in sides:
        P, N = [], []
        for c in cols:
            u = skin.point(c, rows[0], o)[0]
            ys = [max(y, min(down(u), rows[-1])) for y in rows]
            P.append([skin.point(c, y, o) for y in ys]); N.append([skin.normal(c, y, o) for y in ys])
        for i in range(len(cols) - 1):
            for j in range(len(rows) - 1):
                what = pick(cols[i], cols[i + 1], rows[j], rows[j + 1], o)
                if not what:
                    continue
                part, chart = what
                q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
                put(k, part, q, [N[i][j], N[i + 1][j], N[i + 1][j + 1], N[i][j + 1]], [chart.uv(p) for p in q])


# ---------------------------------------------------------------- shapes of Blender's
def obj(make, bevel=0.0, steps=2, sub=0):
    """A Blender object: `make(bmesh)` its cage, its edges rounded, turned smooth."""
    import bmesh
    import bpy
    me = bpy.data.meshes.new('t'); bm = bmesh.new(); make(bm); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
    if bevel:
        m = ob.modifiers.new('b', 'BEVEL'); m.width, m.segments, m.limit_method, m.angle_limit, m.harden_normals = bevel, steps, 'ANGLE', math.radians(35), False
    if sub:
        ob.modifiers.new('s', 'SUBSURF').levels = sub
    for f in me.polygons:
        f.use_smooth = True
    m = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = False
    return ob


def take(k, part, ob, col):
    """Its faces into the kit, and the object away again."""
    import bpy
    k.mesh(part, ob, col)
    me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)


def block(k, part, u0, u1, v0, v1, y0, y1, col, bevel=0.03, steps=2, lean=(0.0, 0.0), skip_under=True):
    """A box with rounded edges; lean: how far its top is drawn in along u and v."""
    import bmesh
    from mathutils import Matrix, Vector

    def make(bm):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector(((u0 + u1) / 2, -(v0 + v1) / 2, (y0 + y1) / 2))) @ Matrix.Diagonal((u1 - u0, abs(v1 - v0), y1 - y0, 1)))
        for p in bm.verts:
            if p.co.z > (y0 + y1) / 2:
                p.co.x += lean[0] * (1 if p.co.x < (u0 + u1) / 2 else -1); p.co.y += lean[1] * (1 if p.co.y < -(v0 + v1) / 2 else -1)
        if skip_under:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9], context='FACES')
    take(k, part, obj(make, bevel, steps), col)


def plain(k, part, u0, u1, v0, v1, y0, y1, col, skip='b'):
    k.box(part, u0, u1, v0, v1, y0, y1, col, skip)


def turned(k, part, c, axis, prof, col, n=16, up=(0, 0, 1)):
    """A round thing lying along `axis` (u, v, y) with its middle line through c: prof [(radius, how far out)...], smooth but where two rings share a place."""
    a = np.array(axis, float); a /= np.linalg.norm(a)
    s = np.cross(a, np.array(up, float)); s /= np.linalg.norm(s); t = np.cross(s, a)
    C = soft(col)
    for (r0, x0), (r1, x1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, x1 - x0)
        if l < 1e-6:
            continue
        nr, nx = (x1 - x0) / l, (r0 - r1) / l
        for i in range(n):
            q = [2 * math.pi * (i + e) / n for e in (0, 1)]
            d = [s * math.cos(e) + t * math.sin(e) for e in q]
            pts = [np.array(c) + a * x0 + d[0] * r0, np.array(c) + a * x0 + d[1] * r0, np.array(c) + a * x1 + d[1] * r1, np.array(c) + a * x1 + d[0] * r1]
            nor = [d[e] * nr + a * nx for e in (0, 1, 1, 0)]
            keep = [0, 1, 2, 3] if min(r0, r1) > 1e-5 else ([0, 1, 2] if r1 < 1e-5 else [0, 2, 3])
            k._smooth(part, [tuple(pts[e]) for e in keep], [tuple(nor[e]) for e in keep], [C] * len(keep))


def flatpoly(k, part, pts, col, out, uv=None, lit=False):
    """A flat shape of many corners, all round its middle."""
    m = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
    mu = uv and tuple(sum(q[i] for q in uv) / len(uv) for i in range(2))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        k.face(part, [m, pts[i], pts[j]], col, out, lit=lit, uv=uv and [mu, uv[i], uv[j]])


def rounded(a0, a1, b0, b1, r, n=3):
    """The outline of a square with rounded corners, from its lower left the way round."""
    out = []
    for ca, cb, q in ((a1 - r, b0 + r, -90), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90), (a0 + r, b0 + r, 180)):
        out += [(ca + r * math.cos(math.radians(q + 90 * i / n)), cb + r * math.sin(math.radians(q + 90 * i / n))) for i in range(n + 1)]
    return out


def plainuv(k, spot):
    """Every face that no chart shows reads one spot of the picture."""
    for f in k.f:
        if f.uv is None:
            f.uv = [spot[f.part if f.part in spot else 'paint']] * len(f.p)
    return k


# ---------------------------------------------------------------- the low floor tram
JOINT, GAP = R.JOINT, 0.46                                # (how far its joints are from the middle's middle; half a bellows)
LW = 1.24
LPROF = [(0.2, 1.195), (0.3, 1.222), (0.5, 1.238), (0.7, 1.24), (1.12, 1.24), (2.0, 1.234), (2.6, 1.222), (2.8, 1.21), (2.96, 1.18), (3.1, 1.115), (3.2, 1.025), (3.28, 0.9), (3.34, 0.72), (3.375, 0.45), (3.385, 0.0)]
LTIP = [(0.2, 0.10), (0.34, 0.02), (0.6, 0.0), (0.68, 0.03), (0.95, 0.06), (1.4, 0.16), (2.0, 0.37), (2.5, 0.60), (2.8, 0.80), (3.0, 0.98), (3.14, 1.18), (3.26, 1.5), (3.34, 2.0), (3.385, 2.7)]
LDEEP = [(0.2, 1.35), (0.7, 1.5), (1.4, 1.62), (2.8, 1.75), (3.2, 1.9), (3.385, 2.0)]
NOSE = 10.5                                               # (its tip from the joint)
HEAD = Skin(GAP + 0.04, NOSE, LPROF, nose=(LTIP, LDEEP, 2.75), lean=(4.0, 8.6))
MID = Skin(-JOINT + GAP + 0.04, JOINT - GAP - 0.04, LPROF)
SILL, FOOT, BELT, SCREEN, EDGE = 0.2, 0.655, 1.12, 1.38, 2.80            # (heights: its lower edge, the blue's top, the glass's foot at the side and in front, the glass's top)
HDOORS, MDOORS = (6.95, 3.35), (2.2, -2.45)
DOOR = 0.76                                               # (half a door)
ARCH = (1.28, 1.92)                                       # (the body's arch by a joint: where its top ends and where it is down)
TURN = 48.0                                               # (degrees round the nose where the look from the side gives way to the one from the front)


def arch(u, a, b, top=0.63):
    """The lower edge of the body beside an opening whose top is level to u a and is down to the sill at b."""
    t = (u - a) / (b - a)
    return top if t <= 0 else SILL if t >= 1 else SILL + (top - SILL) * math.sqrt(1 - t * t)


def headlow(u):
    return arch(u, *ARCH)


def midlow(u):
    return arch(JOINT - abs(u), *ARCH)


def lowrows(fine):
    return ([SILL, 0.3, 0.42, 0.55, 0.63, FOOT, 0.86, BELT, SCREEN, 1.7, 2.05, 2.4, EDGE, 2.9, 3.0, 3.1, 3.19, 3.26, 3.32, 3.36, 3.385] if fine > 1
            else [SILL, 0.34, FOOT, BELT, SCREEN, 2.1, EDGE, 3.0, 3.16, 3.28, 3.385] if fine else [SILL, FOOT, BELT, SCREEN, EDGE, 3.1, 3.385])


def ell(a, b, n):
    """Columns down a quarter of an arch, closer where it falls."""
    return [('u', a + (b - a) * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]


def head_columns(fine):
    if not fine:
        return [('u', GAP + 0.04), ('u', HEAD.ub), *HEAD.round(3)]
    n = 6 if fine > 1 else 3
    return [('u', GAP + 0.04), *ell(ARCH[0], ARCH[1], n), ('u', 7.8), ('u', 8.2), ('u', HEAD.ub)] + [c for c in HEAD.round(15 if fine > 1 else 6)]


def covers(k, c, fine, part, dark):
    """The cover over the wheels under a joint, its middle at u c: a rounded blue lid over a dark foot, a bright line between, seen all round through a gap."""
    L, y0, y1, w = 1.6, 0.13, 0.575, 1.2
    ends = [math.sin(math.pi / 2 * i / 7) for i in range(-7, 8)] if fine > 1 else [-1, -0.9, -0.62, 0.62, 0.9, 1] if fine else [-1, -0.8, 0.8, 1]
    top = lambda t: y0 + (y1 - y0) * (1 - abs(t) ** 7) ** (1 / 2.6)
    wide = lambda t: w * (1 - 0.055 * abs(t) ** 6)
    rows = [(0.0, 0.965, DARK), (0.30, 0.985, DARK), (0.305, 1.0, 0xb9bcc2), (0.345, 1.0, 0xb9bcc2), (0.35, 1.0, BLUE), (0.78, 0.99, BLUE), (0.93, 0.965, BLUE), (1.0, 0.90, BLUE)] if fine > 1 else [(0.0, 0.97, DARK), (0.32, 1.0, DARK), (0.321, 1.0, BLUE), (1.0, 0.95, BLUE)]
    for o in (-1, 1):
        at = lambda t, i: (c + L * t, o * wide(t) * rows[i][1], y0 + (top(t) - y0) * rows[i][0])

        def looks(t, i):                                  # (which way the lid faces: on its rows of paint outwards, over its upper edge upwards)
            e, q = 0.02, min(1, max(-1, t))
            f = lambda t, h: np.array((c + L * t, o * wide(t) * (1 - 0.10 * max(0.0, (h - 0.72) / 0.28) ** 2), y0 + (top(t) - y0) * h))
            q = min(0.985, max(-0.985, q)); h = rows[i][0]
            n = np.cross(f(q + e * 0.5, h) - f(q - e * 0.5, h), f(q, h + 0.02) - f(q, h - 0.02)); n /= np.linalg.norm(n)
            return tuple(n if n[1] * o > 0 else -n)
        for i in range(len(ends) - 1):
            for j in range(len(rows) - 1):
                col = rows[j + 1][2] if rows[j + 1][0] - rows[j][0] > 0.01 else rows[j][2]
                q = [(ends[i], j), (ends[i + 1], j), (ends[i + 1], j + 1), (ends[i], j + 1)]
                p = [at(*e) for e in q]
                keep = [e for e in range(4) if all(math.dist(p[e], p[g]) > 1e-4 for g in range(e))]
                if len(keep) > 2:
                    k._smooth(part if col == BLUE else dark, [p[e] for e in keep], [looks(*q[e]) for e in keep], [soft(col)] * len(keep))
            A, B = at(ends[i], len(rows) - 1), at(ends[i + 1], len(rows) - 1)
            k.face(part, [A, B, (B[0], o * 0.8, B[2]), (A[0], o * 0.8, A[2])], BLUE, (0, 0, 1))
    k.box(dark, c - L + 0.12, c + L - 0.12, -1.08, 1.08, 0.16, 0.5, INK, 'b')
    if fine:
        for a in (c - 0.93, c + 0.93):
            for o in (-1, 1):
                turned(k, dark, (a, o * 1.0, 0.3), (0, o, 0), [(0.3, 0.0), (0.3, 0.12), (0.27, 0.13), (0.0, 0.11)], RUST, 14 if fine > 1 else 8)


def outline(d=0.0):
    """The gangway's outline across the tram, `d` in from the body's skin, from under one side over the roof to under the other."""
    half = [(0.34, 1.10), (0.62, 1.20), (1.3, 1.215), (2.2, 1.205), (2.72, 1.185), (2.98, 1.12), (3.14, 1.0), (3.24, 0.82), (3.29, 0.5), (3.30, 0.0)]
    pts = [(-w, y) for y, w in half] + [(w, y) for y, w in reversed(half[:-1])]
    out = []
    for i, (v, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        t = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*t)
        out.append((v + t[1] / l * d, y - t[0] / l * d))
    return out


def bellows(k, c, fine, spot):
    """The folds between two sections, standing over the joint at u c."""
    if fine > 1:
        n = 9
        for i in range(2 * n):
            a, b = c - GAP + 2 * GAP * i / (2 * n), c - GAP + 2 * GAP * (i + 1) / (2 * n)
            A, B = outline(0.0 if i % 2 else 0.075), outline(0.075 if i % 2 else 0.0)
            for j in range(len(A) - 1):
                p = [(a, *A[j]), (a, *A[j + 1]), (b, *B[j + 1]), (b, *B[j])]
                m = [sum(q[e] for q in p) / 4 for e in (1, 2)]
                ridge, deep = 0xb9ae9f, 0x57504a
                col = lambda u, v, y, a=a, b=b, i=i: (ridge if i % 2 else deep) if abs(u - a) < 1e-6 else (deep if i % 2 else ridge)
                k.face('folds', p, col, ((-0.6 if i % 2 == 0 else 0.6), m[0], m[1] - 1.6 if m[1] > 2.9 else 0.0))
    else:
        A = outline(0.03)
        A = A if fine else [A[i] for i in (0, 4, 7, 11, 14, 18)]
        for j in range(len(A) - 1):
            p = [(c - GAP, *A[j]), (c - GAP, *A[j + 1]), (c + GAP, *A[j + 1]), (c + GAP, *A[j])]
            m = [sum(q[e] for q in p) / 4 for e in (1, 2)]
            f = len(k.f)
            k.face('folds', p, 0xffffff, (0, m[0], m[1] - 1.6 if m[1] > 2.9 else 0.0))
            for q in k.f[f:]:
                q.uv = [BELLOWS.uv((e[0] - c, 0, e[1])) for e in q.p]; q.lit = True; q.c = [WHITE3] * len(q.p)
    k.box('folds', c - GAP, c + GAP, -1.05, 1.05, 0.4, 0.46, INK, 't')


def frame(k, u, way, fine):
    """A body's open end at u, looking along `way`: a dark rim, and its floor and what is in it dark."""
    A = outline(-0.03 if fine > 1 else 0.0)[1:-1]
    B = outline(0.1)[1:-1]
    for j in range(len(A) - 1):
        k.face('matt', [(u, *A[j]), (u, *A[j + 1]), (u, *B[j + 1]), (u, *B[j])], RUBBER, (way, 0, 0))
        if fine > 1:
            p = [(u, *A[j]), (u, *A[j + 1]), (u - way * 0.05, *A[j + 1]), (u - way * 0.05, *A[j])]
            m = [sum(q[e] for q in p) / 4 for e in (1, 2)]
            k.face('matt', p, RUBBER, (0, m[0], m[1] - 1.6 if m[1] > 2.9 else 0.0))


def well(k, u0, u1, fine):
    """The dark behind an opening in the skin over the wheels, from the joint at u0 to the body at u1: deep enough for the cover that turns into it on the inside of a bend."""
    ink, way = 0x141418, 1 if u0 > u1 else -1
    for o in (-1, 1):
        k.face('matt', [(u0, o * 0.72, 0.12), (u1, o * 0.72, 0.12), (u1, o * 0.72, 0.68), (u0, o * 0.72, 0.68)], ink, (0, o, 0), lit=True)
        k.face('matt', [(u1, o * 0.72, 0.12), (u1, o * 1.2, 0.2), (u1, o * 1.2, 0.68), (u1, o * 0.72, 0.68)], ink, (way, 0, 0), lit=True)
        k.face('matt', [(u0, o * 0.72, 0.67), (u1, o * 0.72, 0.67), (u1, o * 1.2, 0.67), (u0, o * 1.2, 0.67)], ink, (0, 0, -1), lit=True)


def roofkit(k, list_, fine):
    """What lies on the low floor tram's roof: low grey cases with ribs, cables between them."""
    for a, b, w, y, col in list_:
        if fine > 1:
            block(k, 'matt', a, b, -w, w, 3.33, y, col, 0.035, 2, (0.05, 0.05))
            n = max(2, round((b - a) / 0.42))
            for i in range(n):                            # (slats over the coolers, ribs over the rest)
                u = a + 0.14 + (b - a - 0.28) * (i + 0.5) / n
                k.box('matt', u - 0.13, u + 0.13, -w + 0.16, w - 0.16, y - 0.005, y + 0.02, R.dim(col, 0.72), 'b')
        else:
            k.box('matt', a, b, -w, w, 3.33, y, col, 'b')
    if fine > 1:
        ends = sorted(q for a, b, *_ in list_ for q in (a, b))
        for a, b in zip(ends[1::2], ends[2::2]):
            if b - a > 0.1:
                for v in (-0.34, -0.26, 0.42):
                    k.tube('matt', [(a - 0.02, v, 3.44), ((a + b) / 2, v, 3.405), (b + 0.02, v, 3.44)], 0.018, DARK, 5)


def halfbow(k, u, y0, y1, way, fine):
    """A jointed half pantograph on a roof, folded towards `way`, its two carbons on the wire."""
    knee, top = (u + way * 0.95, y0 + (y1 - y0) * 0.45), (u - way * 0.18, y1)
    if fine > 1:
        block(k, 'matt', u - 0.75, u + 0.75, -0.5, 0.5, y0, y0 + 0.1, 0x6b6a70, 0.02, 1)
        for o in (-1, 1):
            for e in (-0.62, 0.62):
                turned(k, 'matt', (u + e, o * 0.42, y0 + 0.08), (0, 0, 1), [(0.05, 0), (0.07, 0.03), (0.045, 0.06), (0.07, 0.09), (0.04, 0.13)], 0x7b5a4a, 8, up=(1, 0, 0))
        k.tube('matt', [(u - way * 0.55, 0, y0 + 0.24), (knee[0], 0, knee[1])], 0.042, 0x5d5c62, 8)
        k.tube('matt', [(u - way * 0.3, 0, y0 + 0.2), (knee[0] - way * 0.08, 0, knee[1] - 0.12)], 0.016, 0x5d5c62, 5)
        for o in (-1, 1):
            k.tube('matt', [(knee[0], o * 0.05, knee[1]), (top[0], o * 0.36, top[1] - 0.1)], 0.02, 0x5d5c62, 6)
            k.tube('matt', [(top[0] - 0.17, o * 0.36, top[1] - 0.1), (top[0] + 0.17, o * 0.36, top[1] - 0.1)], 0.014, 0x5d5c62, 5)
        k.tube('matt', [(knee[0], -0.12, knee[1]), (knee[0], 0.12, knee[1])], 0.05, 0x4a494f, 8)
        for e in (-0.15, 0.15):
            k.tube('matt', [(top[0] + e, -0.84, top[1] - 0.17), (top[0] + e, -0.66, top[1] - 0.04), (top[0] + e, -0.5, top[1]), (top[0] + e, 0.5, top[1]), (top[0] + e, 0.66, top[1] - 0.04), (top[0] + e, 0.84, top[1] - 0.17)], 0.02, 0x3a393e, 5)
    else:
        k.bar('matt', (u - way * 0.55, 0, y0 + 0.1), (knee[0], 0, knee[1]), 0.08, 0.08, 0x5d5c62, 'az')
        k.bar('matt', (knee[0], 0, knee[1]), (top[0], 0, top[1]), 0.06, 0.06, 0x5d5c62, 'az')
        k.box('matt', top[0] - 0.16, top[0] + 0.16, -0.78, 0.78, top[1] - 0.05, top[1], 0x3a393e, '')


def on_nose(skin, v, y, out=0.0, end='n'):
    """A place on a rounded end and which way it looks there."""
    way = 1 if end == 'n' else -1
    f = lambda v, y: np.array((float(skin.back(np.array(v), np.array(y), end)), v, y))
    n = np.cross(f(v + 0.01, y) - f(v - 0.01, y), f(v, y + 0.01) - f(v, y - 0.01)); n /= np.linalg.norm(n)
    n = n if n[0] * way > 0 else -n
    return tuple(f(v, y) + n * out), tuple(n)


def lowhead(fine):
    """The low floor tram's end: the joint at u 0, the nose at 10.5, doors to its right (+ v)."""
    hold(R.SOFT)
    k = Kit(0.0, 321)

    def pick(c, d, y, z, o):
        front = c[0] == 'n' and c[1] >= TURN - 0.01
        if y >= EDGE - 1e-6:
            return 'paint', ROOFH
        if front:
            return ('paint', LFOOT) if z <= SCREEN + 1e-6 else ('screen', LSCREEN)
        if y >= BELT - 1e-6:
            return 'glass', GLASSH[o]
        return 'paint', SKIRTH[o]
    cols, rows = head_columns(fine), lowrows(fine)
    lay(k, HEAD, cols, [y for y in rows if y <= FOOT], pick, low=headlow if fine else None)
    lay(k, HEAD, [c for c in cols if c[0] != 'u' or c[1] in (GAP + 0.04, 7.8, 8.2, HEAD.ub)], [y for y in rows if y >= FOOT], pick)
    k.face('matt', [(0.6, -1.1, SILL + 0.02), (NOSE - 1.1, -1.1, SILL + 0.02), (NOSE - 1.1, 1.1, SILL + 0.02), (0.6, 1.1, SILL + 0.02)], INK, (0, 0, -1))
    roofkit(k, [(1.0, 3.6, 0.72, 3.60, 0xa9a8ae), (3.9, 6.3, 0.72, 3.56, 0xb6b5ba), (6.6, 7.7, 0.62, 3.52, 0x9b9aa0)], fine)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    well(k, 0.52, ARCH[1] + 0.02, fine)
    if fine > 1:
        frame(k, GAP + 0.04, -1, fine)
        for a in (8.95, 7.1):                             # (the feet of its first wheels under the cover's edge)
            for o in (-1, 1):
                turned(k, 'matt', (a, o * 0.80, 0.3), (0, o, 0), [(0.3, -0.05), (0.3, 0.08), (0.0, 0.08)], RUST, 12)
    for d in HDOORS:
        posts(k, HEAD, d, fine)
    lamps(k, fine)
    return k


def posts(k, skin, d, fine):
    """What stands out of a closed door: the two white edges where its leaves meet, a rail of rubber each side."""
    if fine < 2:
        return
    for u, w, col, part in ((d - 0.045, 0.028, 0xf4f4f6, 'paint'), (d + 0.045, 0.028, 0xf4f4f6, 'paint'), (d, 0.014, RUBBER, 'matt')):
        ys = [0.3, 0.7, 1.12, 1.9, 2.55]
        for y, z in zip(ys, ys[1:]):
            q = [(skin.point(('u', 0), e, 1)[1], e) for e in (y, z)]
            out = 0.02 if part == 'paint' else 0.008
            P = lambda u, i, e: (u, q[i][0] + e, q[i][1])
            k.face(part, [P(u - w, 0, out), P(u + w, 0, out), P(u + w, 1, out), P(u - w, 1, out)], col, (0, 1, 0))
            if part == 'paint':
                for s in (-1, 1):
                    k.face(part, [P(u + s * w, 0, out), P(u + s * w, 1, out), P(u + s * w, 1, -0.005), P(u + s * w, 0, -0.005)], col, (s, 0, 0))


def lamps(k, fine):
    """The nose's lamps, its wiper, mirrors, coupling and sign."""
    n = 14 if fine > 1 else 8
    for o in (-1, 1):
        for v, y, r in ((0.83, 0.985, 0.075), (0.70, 0.845, 0.055)):
            p, w = on_nose(HEAD, o * v, y, -0.004)
            turned(k, 'paint', p, w, [(r + 0.022, 0.0), (r + 0.018, 0.016), (r + 0.002, 0.012)], 0xd6d8dc, n)
            f = len(k.f)
            turned(k, 'lamp', p, w, [(r + 0.002, 0.006), (r * 0.7, 0.016), (0.0, 0.021)], 0xf6f1e2, n)
            for q in k.f[f:]:
                q.lit = True
        p, w = on_nose(HEAD, o * 0.80, 0.475, -0.004)     # (the round lamps in the blue: lit red when it is the end)
        turned(k, 'matt', p, w, [(0.075, 0.0), (0.072, 0.012), (0.058, 0.01)], INK, n)
        f = len(k.f)
        turned(k, 'red', p, w, [(0.058, 0.006), (0.04, 0.014), (0.0, 0.018)], 0x8e2f33, n)
        for q in k.f[f:]:
            q.lit = True
    p, w = on_nose(HEAD, 0.0, 1.30, 0.012)
    q = [on_nose(HEAD, v, y, 0.012)[0] for v, y in ((-0.12, 1.285), (0.12, 1.285), (0.12, 1.32), (-0.12, 1.32))]
    k.face('red', q, 0x8e2f33, w, lit=True)
    m = 8 if fine > 1 else 4 if fine else 2               # (the sign lies on the bent glass: in upright strips, or its middle would be in it)
    for i in range(m):
        v0, v1 = -0.52 + 1.04 * i / m, -0.52 + 1.04 * (i + 1) / m
        s = [on_nose(HEAD, v, y, 0.008 if fine > 1 else 0.03)[0] for v, y in ((v0, 2.52), (v1, 2.52), (v1, 2.74), (v0, 2.74))]
        k.face('sign', s, 0x111114, (1, 0, 0.5), lit=True)
    for o in (-1, 1):                                     # (its mirrors, dark pods on short arms high beside the front posts)
        if fine > 1:
            block(k, 'matt', 9.16, 9.33, *sorted((o * 1.33, o * 1.53)), 2.16, 2.52, INK, 0.05, 3, skip_under=False)
            k.tube('matt', [(9.24, o * 1.18, 2.58), (9.24, o * 1.36, 2.60), (9.24, o * 1.43, 2.5)], 0.022, INK, 6)
        else:
            k.box('matt', 9.16, 9.33, *sorted((o * 1.33, o * 1.53)), 2.16, 2.52, INK, '')
    if fine > 1:
        # one long wiper: two arms from under the glass to a blade that stands upright
        a, b, c = on_nose(HEAD, 0.12, 1.26, 0.03)[0], on_nose(HEAD, -0.42, 1.98, 0.05)[0], [on_nose(HEAD, -0.42, y, 0.022)[0] for y in (1.5, 1.8, 2.1, 2.42)]
        k.tube('matt', [a, b], 0.014, INK, 5); k.tube('matt', [on_nose(HEAD, 0.2, 1.27, 0.03)[0], b], 0.01, INK, 5)
        k.tube('matt', c, 0.013, INK, 5)
        turned(k, 'matt', on_nose(HEAD, 0.14, 1.26, -0.01)[0], on_nose(HEAD, 0.14, 1.26)[1], [(0.04, 0), (0.035, 0.04), (0, 0.045)], INK, 8)
        for u in (0.9, 7.95):                             # (little round eyes high on its sides)
            for o in (-1, 1):
                turned(k, 'matt', (u, o * 1.215, 2.6), (0, o, 0), [(0.075, 0.0), (0.06, 0.045), (0.0, 0.06)], INK, 10)
        # the guard under its nose, set back and bent as the nose is
        plan = [(NOSE - 1.5, 0.98), (NOSE - 0.75, 0.86), (NOSE - 0.42, 0.62), (NOSE - 0.30, 0.3)]
        plan += [(u, -v) for u, v in reversed(plan)]
        for (u0, v0), (u1, v1) in zip(plan, plan[1:]):
            k.face('matt', [(u0 - 0.06, v0 * 0.96, 0.13), (u1 - 0.06, v1 * 0.96, 0.13), (u1, v1, 0.26), (u0, v0, 0.26)], INK, (v0 - v1, u1 - u0, -0.2))
    k.shade(1.0, 24 if fine > 1 else 12, 0.75, others=[beside(True)])


_beside = {}


def beside(head):
    """What stands next to a section and shades it: its other half's bellows and a piece of the next body."""
    if head not in _beside:
        q = Kit(0.0, 5)
        q.box('matt', -1.4, 0.4, -1.12, 1.12, 0.4, 3.2, INK, '')
        _beside[head] = q
    return _beside[head]


def lowmid(fine):
    """The low floor tram's middle with its two bellows and what stands under them, which turn half way with the next section (lines.js bends them)."""
    hold(R.SOFT)
    k = Kit(0.0, 322)
    a, b = MID.a, MID.b

    def pick(c, d, y, z, o):
        return ('paint', ROOFM) if y >= EDGE - 1e-6 else ('glass', GLASSM[o]) if y >= BELT - 1e-6 else ('paint', SKIRTM[o])
    n = 6 if fine > 1 else 3
    half = [('u', JOINT - q[1]) for q in ell(ARCH[0], ARCH[1], n)]
    cols = [('u', a), *[('u', -q[1]) for q in half], *reversed(half), ('u', b)] if fine else [('u', a), ('u', b)]
    rows = [y for y in lowrows(fine) if y != SCREEN]
    lay(k, MID, cols, [y for y in rows if y <= FOOT], pick, low=midlow if fine else None)
    lay(k, MID, [cols[0], cols[-1]], [y for y in rows if y >= FOOT], pick)
    k.face('matt', [(a, -1.1, SILL + 0.02), (b, -1.1, SILL + 0.02), (b, 1.1, SILL + 0.02), (a, 1.1, SILL + 0.02)], INK, (0, 0, -1))
    roofkit(k, [(-4.3, -1.9, 0.72, 3.60, 0xa9a8ae), (2.0, 4.3, 0.72, 3.56, 0xb6b5ba)], fine)
    halfbow(k, 0.15, 3.36, 5.47, 1, fine)
    for c in (-JOINT, JOINT):
        bellows(k, c, fine, None)
        covers(k, c, fine, 'truck', 'truckmatt')
    if fine:
        for s in (-1, 1):
            well(k, s * (JOINT - GAP - 0.06), s * (JOINT - ARCH[1] - 0.02), fine)
            if fine > 1:
                frame(k, s * (JOINT - GAP - 0.04), s, fine)
        for d in MDOORS:
            posts(k, MID, d, fine)
    if fine > 1:
        for u in (-4.2, 4.2):
            for o in (-1, 1):
                turned(k, 'matt', (u, o * 1.215, 2.6), (0, o, 0), [(0.075, 0.0), (0.06, 0.045), (0.0, 0.06)], INK, 10)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


def mirrored(k):
    """The same with its left for its right."""
    q = Kit(0.0, 323)
    for f in k.f:
        g = Face(f.part, [(u, y, -v) for u, y, v in reversed(f.p)], list(reversed(f.c)), (f.n[0], f.n[1], -f.n[2]), f.smooth and [(a, b, -c) for a, b, c in reversed(f.smooth)], f.lit, f.uv and list(reversed(f.uv)))
        q.f.append(g)
    return q


# ---------------------------------------------------------------- the old four axle tram
TPROF = [(0.34, 1.12), (0.5, 1.195), (0.75, 1.24), (1.1, 1.25), (1.5, 1.248), (2.0, 1.225), (2.46, 1.19), (2.62, 1.155), (2.76, 1.07), (2.88, 0.93), (2.97, 0.72), (3.03, 0.42), (3.05, 0.0)]
TTIP = [(0.34, 0.20), (0.46, 0.07), (0.60, 0.0), (0.80, 0.0), (0.84, 0.09), (1.2, 0.11), (1.56, 0.15), (2.0, 0.33), (2.44, 0.52), (2.50, 0.45), (2.66, 0.44), (2.78, 0.56), (2.90, 0.85), (2.99, 1.3), (3.05, 2.1)]
TREAR = [(0.34, 0.18), (0.46, 0.06), (0.60, 0.0), (0.80, 0.0), (0.84, 0.07), (1.56, 0.13), (2.44, 0.33), (2.52, 0.33), (2.7, 0.44), (2.85, 0.72), (2.97, 1.2), (3.05, 2.0)]
TDEEP = [(0.34, 0.85), (1.0, 0.95), (2.0, 0.93), (2.44, 0.85), (2.66, 0.9), (3.05, 1.1)]
OLD = Skin(-7.0, 7.0, TPROF, nose=(TTIP, TDEEP, 2.35), tail=(TREAR, TDEEP, 2.45), lean=(2.0, 5.62))
TFOOT, TBELT, TSILL, THEAD, TEDGE = 0.74, 1.50, 1.585, 2.405, 2.66       # (the blue foot's top, the white's top, the windows' foot and head, where the look from the side ends)
TDOORS = (4.93, 0.0, -4.93)
TD = 0.67                                                 # (half a door)
TRUCK = 3.2
TWIN = {1: [(2.55, 4.05), (0.85, 2.35), (-2.35, -0.85), (-4.05, -2.55)], -1: [(-5.42 + 1.5575 * i, -5.42 + 1.5575 * i + 1.42) for i in range(7)]}
TOPEN = {1: (2.12, 4.12, -4.12, -2.12), -1: (1.95, 4.45, -4.45, -1.95)}   # (the openings over its wheels, by side)
PANE = (63.0, 57.0)                                       # (degrees round its front: the middle pane from there, the side pane to there)


def oldlow(o):
    """The old tram's lower edge: square openings with rounded corners over its wheels."""
    a0, a1, b0, b1 = TOPEN[o]

    def low(u):
        for a, b in ((a0, a1), (b0, b1)):
            if a < u < b:
                t = min(u - a, b - u) / 0.24
                return 0.70 if t >= 1 else 0.46 + 0.24 * math.sqrt(1 - (1 - t) ** 2)
        return OLD.y0
    return low


def hole(k, skin, o, cu, cy, box, r, chart, depth, frame_, fine=True):
    """A window sunk in the skin: the skin round it (cu, cy: the cell it stands in), its reveal, a metal frame, the pane."""
    u0, u1, y0, y1 = box
    P = lambda u, y, d=0.0: (u, o * (float(skin.W(y)) - d), y)
    N = lambda y: skin.normal(('u', 0.0), y, o)
    ring = rounded(u0, u1, y0, y1, r, 3)
    mu, my = (u0 + u1) / 2, (y0 + y1) / 2
    m = len(ring) // 4
    # each corner's bow to the cell's corner, and between two bows the strip to the cell's side
    corner = [(cu[1], cy[0]), (cu[1], cy[1]), (cu[0], cy[1]), (cu[0], cy[0])]
    for q in range(4):
        a = ring[q * m:(q + 1) * m]
        for i in range(m - 1):
            pts = [a[i], a[i + 1], corner[q]]
            put(k, 'paint', [P(*p) for p in pts], [N(p[1]) for p in pts], [chart.uv(P(*p)) for p in pts])
        b = ring[((q + 1) * m) % len(ring)]
        pts = [a[-1], b, corner[(q + 1) % 4], corner[q]]
        put(k, 'paint', [P(*p) for p in pts], [N(p[1]) for p in pts], [chart.uv(P(*p)) for p in pts])
    inner = rounded(u0 + 0.03, u1 - 0.03, y0 + 0.03, y1 - 0.03, max(0.02, r - 0.03), 3)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        p, q = ring[i], ring[j]
        out = (mu - (p[0] + q[0]) / 2, 0, (my - (p[1] + q[1]) / 2) * 1.6)
        k.face('matt', [P(*p), P(*q), P(*q, depth), P(*p, depth)], RUBBER, out)
        s, t = inner[i], inner[j]
        k.face('paint', [P(*p, depth), P(*q, depth), P(*t, depth - 0.006), P(*s, depth - 0.006)], frame_, (0, o, 0))
    g = GLASST[o]
    c = [P(mu, my, depth + 0.004)] + [P(*p, depth + 0.004) for p in inner]
    for i in range(1, len(c)):
        j = i + 1 if i + 1 < len(c) else 1
        put(k, 'glass', [c[0], c[i], c[j]], [N(my)] * 3, [g.uv(q) for q in (c[0], c[i], c[j])])


def folding(k, d, fine):
    """A door of the old tram, on its right: sunk in the side, four white leaves standing a little against one another, two tall panes in each."""
    W = lambda y: float(OLD.W(y))
    y0, y1, deep = 0.38, 2.46, 0.05
    a, b = d - TD, d + TD
    ys = [y0, 0.75, 1.1, 1.5, 2.0, y1]
    for y, z in zip(ys, ys[1:]):                          # (the jambs)
        for u, s in ((a, 1), (b, -1)):
            k.face('matt', [(u, W(y), y), (u, W(z), z), (u, W(z) - deep - 0.03, z), (u, W(y) - deep - 0.03, y)], RUBBER, (s, 0, 0))
    k.face('matt', [(a, W(y1), y1), (b, W(y1), y1), (b, W(y1) - deep - 0.03, y1), (a, W(y1) - deep - 0.03, y1)], RUBBER, (0, 0, -1))
    k.face('matt', [(a, W(y0) + 0.02, y0), (b, W(y0) + 0.02, y0), (b, W(y0) - deep - 0.05, y0), (a, W(y0) - deep - 0.05, y0)], 0xb9b2a2, (0, 0, 1))
    k.face('matt', [(a, W(y0) + 0.02, y0), (b, W(y0) + 0.02, y0), (b, W(y0) + 0.02, y0 - 0.06), (a, W(y0) + 0.02, y0 - 0.06)], 0x9d978a, (0, 1, 0))
    w = 2 * TD / 4
    for i in range(4):
        e = (0.0, 0.022) if i % 2 == 0 else (0.022, 0.0)  # (folded a little: each leaf at an angle to the next)
        at = lambda u, y, p=0.0, i=i, e=e: (u, W(y) - deep + e[0] + (e[1] - e[0]) * (u - a - w * i) / w + p, y)
        q0, q1 = a + w * i + 0.006, a + w * (i + 1) - 0.006
        for y, z in zip(ys, ys[1:]):
            k.face('paint', [at(q0, y + (0.02 if y == y0 else 0)), at(q1, y + (0.02 if y == y0 else 0)), at(q1, z), at(q0, z)], 0xf2f2f4, (0.2 * (-1) ** i, 1, 0))
        for lo, hi in ((0.60, 1.27), (1.40, 2.34)):
            for part, r, out, col in (('matt', 0.018, 0.014, RUBBER), ('glass', 0.0, 0.019, 0xffffff)):
                p = rounded(q0 + 0.065 - r, q1 - 0.065 + r, lo - r, hi + r, (q1 - q0) / 2 - 0.066 + r, 3)
                f = len(k.f)
                flat = lambda u, y: (u, (at(u, lo)[1] * (hi - y) + at(u, hi)[1] * (y - lo)) / (hi - lo) + out + 0.008, y)       # (glass is flat, the leaf a little bowed)
                flatpoly(k, part, [flat(u, y) for u, y in p], col, (0, 1, 0), lit=part == 'glass')
                if part == 'glass':
                    for t in k.f[f:]:
                        t.uv = [SPOT['glass']] * len(t.p); t.c = [WHITE3] * len(t.p)


def truck(k, c, fine):
    """The old tram's bogie: wheels dusty from the street, their springs, the magnet brake hung between them just over the rail."""
    r = 0.35
    for u in (c - 0.95, c + 0.95):
        for o in (-1, 1):
            f = o * 0.80
            turned(k, 'matt', (u, f, r), (0, o, 0), [(r + 0.03, -0.05), (r + 0.028, -0.02), (r, -0.015), (r - 0.004, 0.075), (r - 0.05, 0.08), (r - 0.07, 0.045), (0.13, 0.03), (0.12, 0.085), (0.0, 0.09)] if fine > 1 else [(r + 0.02, -0.04), (r, 0.075), (0.0, 0.06)], RUST, 18 if fine > 1 else 10)
        k.tube('matt', [(u, -0.8, r), (u, 0.8, r)], 0.06, DARK, 6)
    k.box('matt', c - 1.15, c + 1.15, -0.72, 0.72, 0.3, 0.62, INK, 't')
    if fine > 1:
        for o in (-1, 1):
            block(k, 'matt', c - 1.2, c + 1.2, *sorted((o * 0.9, o * 1.0)), 0.40, 0.52, 0x5a5048, 0.02, 1, skip_under=False)
            block(k, 'matt', c - 0.5, c + 0.5, *sorted((o * 0.72, o * 0.82)), 0.03, 0.17, 0x6c5d50, 0.015, 1, skip_under=False)
            for u in (c - 0.33, c + 0.33):
                k.tube('matt', [(u, o * 0.93, 0.18), (u, o * 0.93, 0.42)], 0.02, STEEL, 5)
                turned(k, 'matt', (u * 1.0, o * 0.95, 0.5), (0, 0, 1), [(0.075, 0.0), (0.09, 0.03), (0.07, 0.05), (0.09, 0.08), (0.07, 0.10), (0.09, 0.13), (0.07, 0.16)], 0x9a8468, 10, up=(1, 0, 0))


def tatra(fine):
    hold(R.SOFT)
    k = Kit(0.0, 331)
    rows = ([0.34, 0.42, 0.5, 0.62, TFOOT, 0.80, 0.84, 1.1, TBELT, TSILL, 1.8, 2.1, THEAD, 2.48, 2.56, TEDGE, 2.76, 2.85, 2.93, 2.99, 3.03, 3.05] if fine > 1
            else [0.34, 0.5, TFOOT, 0.84, TBELT, TSILL, THEAD, 2.5, TEDGE, 2.85, 2.98, 3.05] if fine else [0.34, TFOOT, TSILL, THEAD, TEDGE, 2.93, 3.05])

    def pick(o):
        def pick_(c, d, y, z, _):
            end = c[0] if c[0] != 'u' else d[0]
            if c[0] == 'u' and d[0] == 'u':
                end = 'u'
            deg = min(c[1], d[1]) if end != 'u' and c[0] == d[0] else 0.0
            if y >= TEDGE - 1e-6:
                return 'paint', ROOFT
            band = TSILL - 1e-6 <= y and z <= THEAD + 1e-6
            if end != 'u' and deg >= 40.0 - 0.01:
                ch = {'n': (TFRONT, TSCREEN), 't': (TBACK, TWINDOW)}[end]
                return ('screen' if end == 'n' else 'glass', ch[1]) if band else ('paint', ch[0])
            if band and (end != 'u' or fine < 2):
                return 'glass', GLASST[o]
            return 'paint', SIDET[o]
        return pick_
    n = 18 if fine > 1 else 9 if fine else 3
    tail, nose = OLD.round(n, 't'), OLD.round(n, 'n')
    if not fine:
        tail, nose = [('t', 90.0), ('t', 40.0), ('t', 0.0)], [('n', 0.0), ('n', 40.0), ('n', 90.0)]
    for o in (-1, 1):
        low = oldlow(o)
        cuts = {OLD.ua, OLD.ub}
        for a, b in ((TOPEN[o][0], TOPEN[o][1]), (TOPEN[o][2], TOPEN[o][3])):
            m = 5 if fine > 1 else 2
            cuts |= {a + 1e-4, b - 1e-4} | {a + 0.24 * (1 - math.cos(math.pi / 2 * i / m)) for i in range(m + 1)} | {b - 0.24 * (1 - math.cos(math.pi / 2 * i / m)) for i in range(m + 1)}
        cells = []                                        # (the cells its windows stand in, its doors' openings)
        if fine > 1:
            for a, b in TWIN[o]:
                cells.append((a - 0.06, b + 0.06)); cuts |= {a - 0.06, b + 0.06}
        doors = [(d - TD, d + TD) for d in TDOORS] if o > 0 and fine > 1 else []
        for a, b in doors:
            cuts |= {a, b}
        inside = lambda u, l: any(a - 1e-6 <= u <= b + 1e-6 for a, b in l)
        cols = [('u', u) for u in sorted(cuts)]
        cols = [c for i, c in enumerate(cols) if i == 0 or c[1] - cols[i - 1][1] > 5e-5]
        f = pick(o)

        def pick2(c, d, y, z, _):
            if c[0] == 'u' and d[0] == 'u':
                m = (c[1] + d[1]) / 2
                if inside(m, cells) and TSILL - 1e-6 <= y and z <= THEAD + 1e-6:
                    return None
                if inside(m, doors) and z <= 2.48 + 1e-6 and y >= 0.42 - 1e-6:
                    return None
            return f(c, d, y, z, _)
        rows_ = [y if y != 2.48 or fine < 2 else 2.46 for y in rows]
        f2 = (lambda c, d, y, z, _: pick2(c, d, y, 2.48 if z == 2.46 else z, _)) if fine > 1 else f
        lay(k, OLD, [*tail, *cols[1:-1], *nose], [y for y in rows_ if y <= TFOOT], f2, (o,), low if fine else None)
        keep = {e for l in (cells, doors) for q in l for e in q}
        lay(k, OLD, [*tail, *[c for c in cols[1:-1] if c[1] in keep], *nose], [y for y in rows_ if y >= TFOOT], f2, (o,))
        for a, b in (TWIN[o] if fine > 1 else []):
            hole(k, OLD, o, (a - 0.06, b + 0.06), (TSILL, THEAD), (a, b, TSILL + 0.012, THEAD - 0.012), 0.10, SIDET[o], 0.035, 0xc3c6ca)
        if fine:
            for a, b in ((TOPEN[o][0], TOPEN[o][1]), (TOPEN[o][2], TOPEN[o][3])):
                k.face('matt', [(a - 0.05, o * 1.02, 0.36), (b + 0.05, o * 1.02, 0.36), (b + 0.05, o * 1.02, 0.78), (a - 0.05, o * 1.02, 0.78)], 0x141418, (0, o, 0), lit=True)
    k.face('matt', [(-6.3, -1.05, 0.36), (6.3, -1.05, 0.36), (6.3, 1.05, 0.36), (-6.3, 1.05, 0.36)], INK, (0, 0, -1))
    for c in (-TRUCK, TRUCK):
        if fine:
            truck(k, c, fine)
        else:
            k.box('matt', c - 1.3, c + 1.3, -0.9, 0.9, 0.02, 0.42, DARK, 'b')
    if fine > 1:
        for d in TDOORS:
            folding(k, d, fine)
    oldthings(k, fine)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


def oldthings(k, fine):
    """The old tram's lamps, wipers, mirrors, bumper and what its roof carries."""
    n = 16 if fine > 1 else 8
    if fine:
        for o in (-1, 1):
            p, w = on_nose(OLD, o * 0.63, 1.02, -0.01)
            w = (w[0], w[1] * 0.35, w[2] * 0.3)
            turned(k, 'paint', p, w, [(0.15, 0.0), (0.145, 0.05), (0.125, 0.065), (0.118, 0.055)], 0xe3e5e8, n)
            f = len(k.f)
            turned(k, 'lamp', p, w, [(0.12, 0.052), (0.085, 0.075), (0.0, 0.088)], 0xf6f1e2, n)
            for q in k.f[f:]:
                q.lit = True
            for y0, y1, col in ((1.02, 1.13, 0xa3353a), (1.14, 1.24, 0xa3353a), (1.25, 1.33, 0xc98436)):         # (the lamps one over another at the corners of its tail)
                q = [on_nose(OLD, o * v, y, 0.03, 't') for v, y in ((0.86, y0), (0.97, y0), (0.97, y1), (0.86, y1))]
                k.face('red' if col != 0xc98436 else 'paint', [p for p, _ in q], col, q[0][1], lit=True)
                if fine > 1:
                    b = [on_nose(OLD, o * v, y, -0.01, 't')[0] for v, y in ((0.86, y0), (0.97, y0), (0.97, y1), (0.86, y1))]
                    for i in range(4):
                        j = (i + 1) % 4
                        m = [(q[i][0][e] + q[j][0][e]) / 2 - sum(p[e] for p, _ in q) / 4 for e in range(3)]
                        k.face('matt', [q[i][0], q[j][0], b[j], b[i]], 0x5a2326, m)
    for way, u in ((1, 6.615), (-1, 6.725)):              # (its sign in a hood that stands out over the panes)
        if fine > 1:
            block(k, 'paint', *sorted((way * 5.9, way * u)), -0.53, 0.53, 2.475, 2.75, BLUE, 0.035, 2, skip_under=False)
        elif fine:
            k.box('paint', *sorted((way * 5.9, way * u)), -0.53, 0.53, 2.475, 2.75, BLUE, '')
        x = way * (u + 0.006 if fine else 6.70)
        k.face('sign', [(x, -0.44, 2.52), (x, 0.44, 2.52), (x, 0.44, 2.71), (x, -0.44, 2.71)], 0x111114, (way, 0, 0), lit=True)
    if fine:
        for o in (-1, 1):
            if fine > 1:
                block(k, 'matt', 6.02, 6.14, *sorted((o * 1.36, o * 1.53)), 1.92, 2.22, INK, 0.035, 2, skip_under=False)
                k.tube('matt', [(5.95, o * 1.2, 2.36), (6.08, o * 1.42, 2.36), (6.08, o * 1.45, 2.2)], 0.014, STEEL, 5)
                b = [on_nose(OLD, o * 0.16 + o * 0.12 * i, 1.63 + 0.17 * i, 0.03)[0] for i in range(4)]
                k.tube('matt', b, 0.011, INK, 5)
            else:
                k.box('matt', 6.02, 6.14, *sorted((o * 1.36, o * 1.53)), 1.92, 2.22, INK, '')
        for w in (-1, 1):                                 # (the coupling under each end)
            plain(k, 'matt', *sorted((w * 6.4, w * 7.06)), -0.08, 0.08, 0.36, 0.47, INK, '')
    # the roof: frames of resistors, a box, the insulators and the long pole that rides under the wire
    for a, b, w, y in ((-3.3, -1.5, 0.5, 3.24), (2.6, 4.2, 0.5, 3.22)):
        if fine > 1:
            block(k, 'matt', a, b, -w, w, 3.10, y, 0x55555b, 0.02, 1, (0.03, 0.03))
            for u in (a + 0.12, b - 0.12):
                for o in (-1, 1):
                    k.box('matt', u - 0.03, u + 0.03, o * w - 0.03, o * w + 0.03, 2.9, 3.11, 0x77767c, 'bt')
            for i in range(8):
                u = a + 0.1 + (b - a - 0.2) * (i + 0.5) / 8
                k.box('matt', u - 0.05, u + 0.05, -w + 0.05, w - 0.05, y - 0.004, y + 0.014, 0x8a898f, 'b')
        else:
            k.box('matt', a, b, -w, w, 3.0, y, 0x6c6b71, 'b')
    if fine > 1:
        for i in range(5):                                # (the vents along its roof)
            u = -5.2 + 2.1 * i
            if not -3.5 < u < -1.3 and not 2.4 < u < 4.4:
                block(k, 'paint', u - 0.22, u + 0.22, -0.2, 0.2, 3.02, 3.13, BLUE, 0.03, 2, (0.03, 0.03))
        block(k, 'matt', 0.6, 1.6, -0.3, 0.3, 3.02, 3.2, 0x6c6b71, 0.03, 1, (0.04, 0.04))
        turned(k, 'matt', (1.1, 0, 3.18), (0, 0, 1), [(0.16, 0), (0.16, 0.06), (0.09, 0.08), (0.09, 0.22), (0.0, 0.24)], 0x5b5a60, 12, up=(1, 0, 0))
        for o in (-1, 1):
            k.tube('matt', [(1.75, o * 0.1, 3.36), (0.7, o * 0.06, 3.42)], 0.028, 0x5b5a60, 6)
        k.tube('matt', [(1.25, 0, 3.32), (0.2, 0, 3.62), (-2.4, 0, 4.34), (-5.6, 0, 5.36)], 0.034, 0x8c9296, 7)
        block(k, 'matt', -5.78, -5.5, -0.05, 0.05, 5.33, 5.47, INK, 0.015, 1, skip_under=False)
        k.tube('matt', [(-5.6, 0, 5.36), (-6.1, 0.02, 4.3), (-6.35, 0.05, 3.0)], 0.006, 0x4a4038, 3)
    elif fine:
        k.box('matt', 0.6, 1.6, -0.3, 0.3, 3.02, 3.36, 0x6c6b71, 'b')
        k.bar('matt', (1.25, 0, 3.32), (-5.6, 0, 5.4), 0.07, 0.07, 0x8c9296, 'az')
    else:
        k.bar('matt', (1.25, 0, 3.2), (-5.6, 0, 5.4), 0.09, 0.09, 0x8c9296, 'az')


# ---------------------------------------------------------------- where each look lies in the picture
def charts():
    """All of them, by hand in SIZE dots: a hundred a metre along the sides, more in front."""
    P, G = 100, 8
    y, C = 8, {}
    side = lambda s: (lambda a, b: (a, None, b))
    for name, skin, a0, a1 in (('H', HEAD, 0.42, 10.52), ('M', MID, -4.78, 4.78)):
        x = 8 if name == 'H' else 8 + 1010 + G * 2
        t = y
        for part, b0, b1, glass in (('SKIRT', 0.16, 1.16, False), ('GLASS', 1.08, 2.84, True)):
            for o in (1, -1):
                C[f'{part}{name}{"R" if o > 0 else "L"}'] = Chart(x, t, a0, a1, b0, b1, P, SIDE, 'side', glass)
                t += math.ceil((b1 - b0) * P) + G
        C[f'ROOF{name}'] = Chart(x, t, a0, a1, (2.76 - 1.215) * SLOPE, 3.40 * SLOPE, P, ROOF, 'roof')
        end = t + C[f'ROOF{name}'].h + G
    y = end
    x = 8
    for part, b0, b1, glass in (('SIDET', 0.30, 2.70, False), ('GLASST', TSILL - 0.03, THEAD + 0.03, True)):
        for o in (1, -1):
            C[f'{part}{"R" if o > 0 else "L"}'] = Chart(x, y, -7.02, 7.02, b0, b1, P, SIDE, 'side', glass)
            y += C[f'{part}{"R" if o > 0 else "L"}'].h + G
    C['ROOFT'] = Chart(x, y, -7.02, 7.02, (TEDGE - 0.02 - 1.16) * SLOPE, 3.07 * SLOPE, P, ROOF, 'roof')
    y += C['ROOFT'].h + G
    x2, y2 = 8 + 1404 + G * 2, end
    C['LFOOT'] = Chart(x2, y2, -1.26, 1.26, 0.16, SCREEN + 0.03, 240, FRONT, 'front'); y2 += C['LFOOT'].h + G
    C['LSCREEN'] = Chart(x2, y2, -1.26, 1.26, SCREEN - 0.03, EDGE + 0.03, 240, FRONT, 'front', True); y2 += C['LSCREEN'].h + G
    C['BELLOWS'] = Chart(1600, y, -GAP - 0.01, GAP + 0.01, 0.3, 3.34, 62, SIDE, 'flat')
    x3 = 8
    for name, b0, b1, glass, end_ in (('TFRONT', 0.30, 2.70, False, 'n'), ('TBACK', 0.30, 2.70, False, 't'), ('TSCREEN', TSILL - 0.03, THEAD + 0.03, True, 'n'), ('TWINDOW', TSILL - 0.03, THEAD + 0.03, True, 't')):
        if name == 'TSCREEN':
            hx, hy = x3, y
        c = Chart(x3 if not glass else hx, y if not glass else hy, -1.26, 1.26, b0, b1, 200, FRONT, 'front', glass)
        C[name] = c
        if glass:
            hy += c.h + G
        else:
            x3 += c.w + G
    return C


CH = charts()
SKIRTH, GLASSH = {1: CH['SKIRTHR'], -1: CH['SKIRTHL']}, {1: CH['GLASSHR'], -1: CH['GLASSHL']}
SKIRTM, GLASSM = {1: CH['SKIRTMR'], -1: CH['SKIRTML']}, {1: CH['GLASSMR'], -1: CH['GLASSML']}
SIDET, GLASST = {1: CH['SIDETR'], -1: CH['SIDETL']}, {1: CH['GLASSTR'], -1: CH['GLASSTL']}
ROOFH, ROOFM, ROOFT, LFOOT, LSCREEN, TFRONT, TBACK, TSCREEN, TWINDOW, BELLOWS = (CH[n] for n in ('ROOFH', 'ROOFM', 'ROOFT', 'LFOOT', 'LSCREEN', 'TFRONT', 'TBACK', 'TSCREEN', 'TWINDOW', 'BELLOWS'))
# (one white spot for whatever has only its corners' colours, one of clear glass)
SPOTS = {'paint': (SIZE - 24, SIZE - 24), 'glass': (SIZE - 56, SIZE - 24)}
SPOT = {k: (x / SIZE, y / SIZE) for k, (x, y) in SPOTS.items()}


if __name__ == '__main__':
    import trampaint
    trampaint.main(sys.argv[1:])
