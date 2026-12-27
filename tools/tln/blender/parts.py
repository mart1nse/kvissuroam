"""Shapes with real depth for Tallinn's hand-built places, made in Blender (Martin, 22 Dec 2026: "start blender revamp also
in tallinn", "real color, texture, 3d depth etc etc").

A model is a Kit: faces in named parts (what the game gives one grain and one material: 'plaster', 'concrete', 'metal',
'wood', 'glass'), in metres, in the place's own frame: u along, v across, y up. What Blender adds is what a flat box has not:
rounded and lathed shapes (`Kit.mesh` takes any Blender object, its modifiers and its smooth normals), openings with
reveals (`facade`), and the shade where shapes meet, asked of Blender's ray tree at every corner of every face
(`shade`) and kept in the corners' own colours: no picture, so a phone has it too.

`write` packs models into one gzipped file the game reads with src/world/tln/bake.js: 16 bits a coordinate (5 mm), quads as
four corners and two triangles, the colours as light (linear), softened as src/world/pastel.js softens a place's own.
Seeded: the same recipe gives the same file.
"""
import gzip
import json
import math
import os
import random
import struct

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'tln', 'bake')
UNIT = 200                                   # a coordinate's steps a metre
GRAIN = {'plaster': 2.4, 'concrete': 2.0, 'metal': 1.2, 'wood': 1.4, 'stone': 1.0, 'glass': 1.0, 'rust': 2.0,      # (src/world/grain.js: metres a tile)
         # (and what is laid of stones, tools/tln/blender/tiles.py: the same figures are in src/world/tiles.js)
         'rubble': 2.4, 'drystone': 2.4, 'ashlar': 2.4, 'flags': 3.0, 'setts': 1.6, 'cobbles': 2.4, 'stacked': 2.4, 'slabs': 2.4, 'pavers': 1.6, 'brick': 1.56, 'pantiles': 1.6, 'boards': 2.24, 'panels': 6.0, 'straw': 0.56, 'punched': 2.56, 'lawn': 10.0, 'panes': 8.0, 'granite': 4.4, 'mesh': 1.0, 'twine': 1.0, 'line': 1.0, 'skid': 1.0, 'glow': 1.0}       # (panes: 8 windows by 8 floors; its uv are counted in those)

# ---- colours: the pastel pass of the game, taken here once (src/world/pastel.js softRGB)
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
srgb = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
_soft = {}
HOLD = 1.0                                   # (how much of it a place takes: a palace known by its strong red takes less)


def hold(k):
    global HOLD
    HOLD = k; _soft.clear()


def soft(hexv):
    """A colour (sRGB hex) as light, r g b 0..1, its colourfulness held to a pastel's."""
    if hexv in _soft: return _soft[hexv]
    R, G, B = (lin(((hexv >> s) & 255) / 255) for s in (16, 8, 0))
    l = np.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B)
    m = np.cbrt(0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B)
    s = np.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B)
    L = 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s
    b = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s
    C = math.hypot(A, b)
    out = (R, G, B)
    if C > 0.05:
        C2, t = C + (0.05 + (C - 0.05) * 0.2 - C) * HOLD, 0.6 * min(1, (C - 0.05) / 0.06) * HOLD
        if L < 0.8: L += (0.8 - L) * t
        a, b = A * C2 / C, b * C2 / C
        l2, m2, s2 = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.291485548 * b) ** 3
        out = tuple(min(1, max(0, q)) for q in (4.0767416621 * l2 - 3.3077115913 * m2 + 0.2309699292 * s2,
              -1.2684380046 * l2 + 2.6097574011 * m2 - 0.3413193965 * s2, -0.0041960863 * l2 - 0.7034186147 * m2 + 1.707614701 * s2))
    _soft[hexv] = out
    return out


def dim(hexv, k):
    """The colour k times as bright (a joint, a stained foot)."""
    return sum(min(255, max(0, round(((hexv >> s) & 255) * k))) << s for s in (16, 8, 0))


def mixed(a, b, t):
    return sum(round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) << s for s in (16, 8, 0))


PAINT = 0xff00ff                             # a face that takes each copy's own colour (white here, times the copy's)


class Face:
    __slots__ = ('part', 'p', 'c', 'n', 'smooth', 'lit', 'uv', 'lift', 'lm')

    def __init__(self, part, p, c, n, smooth=None, lit=False, uv=None):
        self.part, self.p, self.c, self.n, self.smooth, self.lit, self.uv = part, p, c, n, smooth, lit, uv; self.lift = 0.01; self.lm = None        # (lift: where its shade is asked from; lm: its corners' places in a hall's picture of light, tools/tartu/blender/lightmap.py)


def normal_of(p):
    n = [0.0, 0.0, 0.0]
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(sum(x * x for x in n))
    return tuple(x / l for x in n) if l > 1e-7 else (0.0, 0.0, 0.0)


class Kit:
    """Faces in parts. A point is (u, y, v) inside, as the game has it (x, up, z); the calls take u, v, y in the order
    the recipes think in."""

    def __init__(self, y0=0.0, seed=7, fine=None):
        self.f, self.y0, self.rnd, self.fine = [], y0, random.Random(seed), fine or {}      # (fine: a part's stones so many times their size)
        self.atlas = False                       # (true: its faces' uv are places in one picture, 0 to 1, kept as 16 bits a figure: src/world/lines.js)

    def face(self, part, pts, col, out, lit=False, uv=None):
        """One flat face: pts [(u, v, y)...] (3 or 4, any way round), col a hex or a function (u, v, y) -> hex, out the way
        it looks (u, v, y); lit: no shade worked out for it (a lamp's glass); uv: where each corner lies in its
        stones' picture, in metres (none: along the face, level and up it)."""
        p = [(a, c - self.y0, b) for a, b, c in pts]
        n = normal_of(p)
        if n == (0.0, 0.0, 0.0): return                                        # (a face of no size)
        if n[0] * out[0] + n[1] * out[2] + n[2] * out[1] < 0: p.reverse(); pts = pts[::-1]; uv = uv and uv[::-1]; n = tuple(-x for x in n)
        c = [soft(col(*q)) if callable(col) else ((1.0, 1.0, 1.0) if col == PAINT else soft(col)) for q in pts]
        self.f.append(Face(part, p, c, n, lit=lit, uv=uv))

    def box(self, part, u0, u1, v0, v1, y0, y1, col, skip='b', lit=False):
        """A box, without the faces named in skip: w e (its u ends), n s (its v ends), b t (under, on top)."""
        u0, u1 = min(u0, u1), max(u0, u1); v0, v1 = min(v0, v1), max(v0, v1); y0, y1 = min(y0, y1), max(y0, y1)
        Q = {'w': ([(u0, v0, y0), (u0, v1, y0), (u0, v1, y1), (u0, v0, y1)], (-1, 0, 0)), 'e': ([(u1, v0, y0), (u1, v1, y0), (u1, v1, y1), (u1, v0, y1)], (1, 0, 0)),
             'n': ([(u0, v0, y0), (u1, v0, y0), (u1, v0, y1), (u0, v0, y1)], (0, -1, 0)), 's': ([(u0, v1, y0), (u1, v1, y0), (u1, v1, y1), (u0, v1, y1)], (0, 1, 0)),
             'b': ([(u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0)], (0, 0, -1)), 't': ([(u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)], (0, 0, 1))}
        for k, (pts, out) in Q.items():
            if k not in skip: self.face(part, pts, col, out, lit)

    def bar(self, part, a, b, w, h, col, skip=''):
        """A square bar from a to b ((u, v, y) each, its middle line), w wide on the level, h high across its length."""
        d = Vector((b[0] - a[0], b[1] - a[1], b[2] - a[2])); l = d.length
        if l < 1e-6: return
        d /= l
        side = Vector((-d[1], d[0], 0)) if abs(d[2]) < 0.999 else Vector((1, 0, 0))
        side.normalize(); up = side.cross(d) * -1
        if up[2] < 0 or (abs(up[2]) < 1e-6 and up[1] < 0): up = -up
        s, t = side * (w / 2), up * (h / 2)
        A, B = Vector(a), Vector(b)
        for o1, o2 in ((s, t), (-s, t), (t, s), (-t, s)):
            self.face(part, [tuple(A + o1 - o2), tuple(B + o1 - o2), tuple(B + o1 + o2), tuple(A + o1 + o2)], col, tuple(o1))
        if 'a' not in skip: self.face(part, [tuple(A - s - t), tuple(A + s - t), tuple(A + s + t), tuple(A - s + t)], col, tuple(-d))
        if 'z' not in skip: self.face(part, [tuple(B - s - t), tuple(B + s - t), tuple(B + s + t), tuple(B - s + t)], col, tuple(d))

    def tube(self, part, path, r, col, n=6):
        """A round pipe along a path of points (u, v, y), smooth, open at its ends."""
        P = [Vector(p) for p in path]
        rings = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            s = d.cross(Vector((0, 0, 1)))
            if s.length < 1e-3: s = Vector((1, 0, 0))
            s.normalize(); t = s.cross(d).normalized()
            rings.append([(p + (s * math.cos(q) + t * math.sin(q)) * r, s * math.cos(q) + t * math.sin(q)) for q in (2 * math.pi * k / n for k in range(n))])
        c = soft(col) if col != PAINT else (1.0, 1.0, 1.0)
        for i in range(len(P) - 1):
            for k in range(n):
                q = [rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]]
                self._smooth(part, [x[0] for x in q], [x[1] for x in q], [c] * 4)

    def lathe(self, part, u, v, prof, col, n=8, cap=True):
        """A round thing standing at (u, v): prof [(radius, y)...] from its foot up."""
        for i in range(len(prof) - 1):
            (r0, y0), (r1, y1) = prof[i], prof[i + 1]
            l = math.hypot(r1 - r0, y1 - y0) or 1
            nr, ny = (y1 - y0) / l, (r0 - r1) / l
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                pts = [(u + r0 * math.cos(a), v + r0 * math.sin(a), y0), (u + r0 * math.cos(b), v + r0 * math.sin(b), y0),
                       (u + r1 * math.cos(b), v + r1 * math.sin(b), y1), (u + r1 * math.cos(a), v + r1 * math.sin(a), y1)]
                nor = [(nr * math.cos(q), nr * math.sin(q), ny) for q in (a, b, b, a)]
                if r1 < 1e-4: pts, nor = pts[:3], nor[:3]
                elif r0 < 1e-4: pts, nor = [pts[0], pts[2], pts[3]], [nor[0], nor[2], nor[3]]
                self._smooth(part, pts, nor, [soft(col)] * len(pts))
        if cap and prof[-1][0] > 1e-4:
            r, y = prof[-1]
            ring = [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n), y) for k in range(n)]
            for k in range(1, n - 1): self.face(part, [ring[0], ring[k], ring[k + 1]], col, (0, 0, 1))

    def _smooth(self, part, pts, nors, cols):
        p = [(a[0], a[2] - self.y0, a[1]) for a in pts]
        m = [(a[0], a[2], a[1]) for a in nors]
        n = normal_of(p)
        if n == (0.0, 0.0, 0.0): return
        mean = [sum(q[i] for q in m) for i in range(3)]
        if sum(a * b for a, b in zip(n, mean)) < 0: p.reverse(); m.reverse(); cols = cols[::-1]; n = tuple(-x for x in n)
        self.f.append(Face(part, p, cols, n, m))

    def mesh(self, part, ob, col, at=(0, 0, 0), smooth=True):
        """A Blender object (x along u, y along -v, z up) with its modifiers, its faces and corner normals."""
        dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
        nor = me.corner_normals
        for poly in me.polygons:
            li = list(poly.loop_indices)
            pts = [me.vertices[me.loops[i].vertex_index].co for i in li]
            pts = [(p.x + at[0], -p.y + at[1], p.z + at[2]) for p in pts]
            ns = [nor[i].vector for i in li]; ns = [(q.x, -q.y, q.z) for q in ns]
            c = [soft(col(*p)) if callable(col) else ((1.0, 1.0, 1.0) if col == PAINT else soft(col)) for p in pts]
            for a in range(1, len(pts) - 1, 2):             # (fans of quads: a flat face of many corners)
                idx = [0, a, a + 1] + ([a + 2] if a + 2 < len(pts) else [])
                self._smooth(part, [pts[i] for i in idx], [ns[i] for i in idx], [c[i] for i in idx])
        ev.to_mesh_clear()

    # ------------------------------------------------ the shade where shapes meet
    def shade(self, reach=1.6, rays=40, strength=0.8, ground=None, others=()):
        """How open each corner of each face is (rays over its half of the sky, up to `reach` metres), into its colour.
        ground: a level that throws shade too (in the kit's y); others: kits standing beside it (occluders)."""
        verts, polys = [], []
        for fs in [self.f, *[o.f for o in others]]:
            for f in fs:
                o = len(verts); verts += [Vector(p) for p in f.p]; polys.append(tuple(range(o, o + len(f.p))))
        if ground is not None:
            g = ground - self.y0; o = len(verts)
            verts += [Vector((-400, g, -400)), Vector((400, g, -400)), Vector((400, g, 400)), Vector((-400, g, 400))]; polys.append((o, o + 1, o + 2, o + 3))
        tree = BVHTree.FromPolygons(verts, polys, epsilon=0.0)
        dirs = []                                               # (an even spread, more of them near the middle: a cosine's)
        for i in range(rays):
            r2 = (i + 0.5) / rays; a = i * 2.399963
            dirs.append((math.sqrt(r2) * math.cos(a), math.sqrt(r2) * math.sin(a), math.sqrt(1 - r2)))
        for f in self.f:
            if f.lit or f.part == 'glass': continue
            n = Vector(f.n); t = n.orthogonal().normalized(); b = n.cross(t)
            world = [t * d[0] + b * d[1] + n * d[2] for d in dirs]
            mid = Vector([sum(p[i] for p in f.p) / len(f.p) for i in range(3)])
            c = []
            for p, col in zip(f.p, f.c):
                P = Vector(p); to = mid - P; l = to.length
                P = P + to * (min(reach * 0.16, l * 0.25) / l if l > 1e-6 else 0) + n * f.lift
                shut = 0.0
                for d in world:
                    h = tree.ray_cast(P, d, reach)
                    if h[3] is not None: shut += 1 - h[3] / reach
                k = 1 - strength * shut / rays
                c.append(tuple(q * k for q in col))
            f.c = c
        return self


# ---------------------------------------------------------------- walls with openings
def opening(s0, s1, y0, y1, nx=1, ny=1, **k):
    """A window or a door in a wall: from s0 to s1 metres along it, y0 to y1; nx, ny its panes; frame, sill, glass, door:
    colours (sill None: none; door: a leaf of that colour in the lower share `panel` of it), depth: how far in it stands."""
    return dict(dict(s0=s0, s1=s1, y0=y0, y1=y1, nx=nx, ny=ny, frame=0xeceae4, fw=0.06, sill=None, glass=0x4d6478, depth=0.14, panel=0.0, door=None, hood=None), **k)


def facade(k, a, b, out, y0, y1, opens, col, part='plaster', yg=None, foot=0.86, eaves=0.95, rows=()):
    """A wall from a to b ((u, v) each), looking out (u, v), y0 to y1, with its openings cut out: reveals, frames with bars
    standing before the glass, sills proud of the wall. Its foot darker (dirt from the ground yg up), its top a little."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); du, dv = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    P = lambda s, o, y: (a[0] + du * s + out[0] * o, a[1] + dv * s + out[1] * o, y)
    N = (out[0], out[1], 0); yg = y0 if yg is None else yg
    def tint(u, v, y):
        h = y - yg
        d = foot + (1 - foot) * min(1, max(0, h / 0.8)) ** 0.6
        top = eaves + (1 - eaves) * min(1, max(0, (y1 - y) / 0.5))
        w = 1 + 0.025 * math.sin(u * 1.7 + v * 2.3 + y * 0.9) * math.sin(u * 0.41 - v * 0.73 + 1.3)
        return dim(col, d * top * w)
    ss = sorted({0.0, L, *[x for o in opens for x in (o['s0'], o['s1'])], *[L * i / max(1, round(L / 6)) for i in range(1, max(1, round(L / 6)))]})
    ys = sorted({y0, y1, *[x for o in opens for x in (o['y0'], o['y1'])], *[y for y in (yg + 0.25, yg + 0.9, y1 - 0.5, *rows, *{o['y0'] - 0.4 for o in opens if o['sill'] is not None}) if y0 + 0.05 < y < y1 - 0.05]})
    ss = [s for i, s in enumerate(ss) if i == 0 or s - ss[i - 1] > 1e-3]; ys = [y for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 1e-3]
    for i in range(len(ss) - 1):
        for j in range(len(ys) - 1):
            sm, ym = (ss[i] + ss[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(o['s0'] < sm < o['s1'] and o['y0'] < ym < o['y1'] for o in opens): continue
            k.face(part, [P(ss[i], 0, ys[j]), P(ss[i + 1], 0, ys[j]), P(ss[i + 1], 0, ys[j + 1]), P(ss[i], 0, ys[j + 1])], tint, N)
    for o in opens: window(k, P, (du, dv), out, o, dim(col, 0.97), part)


def window(k, P, d, out, o, wall, part):
    s0, s1, y0, y1, D = o['s0'], o['s1'], o['y0'], o['y1'], o['depth']
    N = (out[0], out[1], 0); W, E = (-d[0], -d[1], 0), (d[0], d[1], 0)
    # the reveal: the wall's own thickness
    k.face(part, [P(s0, 0, y0), P(s0, -D, y0), P(s0, -D, y1), P(s0, 0, y1)], wall, E)
    k.face(part, [P(s1, 0, y0), P(s1, -D, y0), P(s1, -D, y1), P(s1, 0, y1)], wall, W)
    k.face(part, [P(s0, 0, y1), P(s1, 0, y1), P(s1, -D, y1), P(s0, -D, y1)], dim(wall, 0.92), (0, 0, -1))
    k.face(part, [P(s0, 0, y0), P(s1, 0, y0), P(s1, -D, y0), P(s0, -D, y0)], wall, (0, 0, 1))
    f, fw, g = o['frame'], o['fw'], D - 0.05
    ym = y0 + (y1 - y0) * o['panel']                            # (a door's leaf under its glass)
    # the glass, 5 cm behind the frame's face
    if ym < y1 - 0.02: k.face('glass', [P(s0, -D, ym), P(s1, -D, ym), P(s1, -D, y1), P(s0, -D, y1)], o['glass'], N)
    if o['panel'] > 0: k.face('metal', [P(s0, -D + 0.02, y0), P(s1, -D + 0.02, y0), P(s1, -D + 0.02, ym), P(s0, -D + 0.02, ym)], o['door'] or f, N)
    def bar(a0, a1, b0, b1, sides):
        k.face('metal', [P(a0, -g, b0), P(a1, -g, b0), P(a1, -g, b1), P(a0, -g, b1)], f, N)
        if 'e' in sides: k.face('metal', [P(a1, -g, b0), P(a1, -D, b0), P(a1, -D, b1), P(a1, -g, b1)], f, E)
        if 'w' in sides: k.face('metal', [P(a0, -g, b0), P(a0, -D, b0), P(a0, -D, b1), P(a0, -g, b1)], f, W)
        if 't' in sides: k.face('metal', [P(a0, -g, b1), P(a1, -g, b1), P(a1, -D, b1), P(a0, -D, b1)], f, (0, 0, 1))
        if 'b' in sides: k.face('metal', [P(a0, -g, b0), P(a1, -g, b0), P(a1, -D, b0), P(a0, -D, b0)], f, (0, 0, -1))
    if fw > 0:
        bar(s0, s0 + fw, y0, y1, 'e'); bar(s1 - fw, s1, y0, y1, 'w')
        bar(s0 + fw, s1 - fw, y0, y0 + fw, 't'); bar(s0 + fw, s1 - fw, y1 - fw, y1, 'b')
        for i in range(1, o['nx']): s = s0 + (s1 - s0) * i / o['nx']; bar(s - fw / 2, s + fw / 2, y0 + fw, y1 - fw, 'we')
        for i in range(1, o['ny']): y = ym + (y1 - ym) * i / o['ny']; bar(s0 + fw, s1 - fw, y - fw * 0.4, y + fw * 0.4, 'tb')
        if o['panel'] > 0: bar(s0 + fw, s1 - fw, ym - fw * 0.5, ym + fw * 0.5, 't')
    if o['sill'] is not None:                                     # a sill of sheet metal, 7 cm proud, falling outwards
        c, e, h = o['sill'], 0.07, 0.05
        A = [P(s0 - 0.05, 0, y0 + 0.01), P(s1 + 0.05, 0, y0 + 0.01), P(s1 + 0.05, e, y0 - 0.015), P(s0 - 0.05, e, y0 - 0.015)]
        k.face('metal', A, c, (0, 0, 1))
        k.face('metal', [A[3], A[2], P(s1 + 0.05, e, y0 - h), P(s0 - 0.05, e, y0 - h)], dim(c, 0.9), N)
        k.face('metal', [P(s0 - 0.05, 0, y0 - h), P(s1 + 0.05, 0, y0 - h), P(s1 + 0.05, e, y0 - h), P(s0 - 0.05, e, y0 - h)], dim(c, 0.7), (0, 0, -1))


# ---------------------------------------------------------------- the file
def half(x):
    return int(np.float16(x).view(np.uint16))


def pack(kit):
    """A kit as the game's lists, a part at a time."""
    out = []
    for part in dict.fromkeys(f.part for f in kit.f):
        pos, nor, col, uv, idx, lm = [], [], [], [], [], []
        seen = {}
        for f in kit.f:
            if f.part != part: continue
            g = GRAIN.get('panes' if part.startswith('curtain') else part.split('~')[0], 2.0) * kit.fine.get(part, 1)
            if f.uv: T = f.uv
            elif abs(f.n[1]) > 0.96: T = [(p[0], p[2]) for p in f.p]
            else:                                                # (level along the face, and up it: a wall's courses, a roof's rows)
                h = math.hypot(f.n[0], f.n[2]); hx, hz = f.n[2] / h, -f.n[0] / h
                b = (f.n[1] * hz, f.n[2] * hx - f.n[0] * hz, -f.n[1] * hx)
                if b[1] < 0: b = tuple(-q for q in b)
                T = [(p[0] * hx + p[2] * hz, sum(x * y for x, y in zip(p, b))) for p in f.p]
            ou, ov = (0 if part.startswith('curtain') or part == 'skid' else math.floor(min(t[i] for t in T) / g) for i in (0, 1))         # (small numbers: 16 bits a figure; coated glass tells its panes apart by them, a tyre mark its way)
            if kit.atlas: T, g, ou, ov = [tuple(min(1, max(0, q)) for q in t) for t in f.uv], 1, 0, 0
            ids = []
            for i, p in enumerate(f.p):
                n = f.smooth[i] if f.smooth else f.n
                l = math.sqrt(sum(q * q for q in n)) or 1
                v = (tuple(round(q * UNIT) for q in p), tuple(round(q / l * 127) for q in n), tuple(round(min(1, max(0, q)) * 255) for q in f.c[i]),
                     (round(T[i][0] * 65535), round(T[i][1] * 65535)) if kit.atlas else (half(T[i][0] / g - ou), half(T[i][1] / g - ov)), *((tuple(round(min(1, max(0, q)) * 65535) for q in f.lm[i]),) if f.lm else ()))
                j = seen.get(v)
                if j is None: j = seen[v] = len(pos); pos.append(v[0]); nor.append(v[1]); col.append(v[2]); uv.append(v[3]); lm += v[4:]
                ids.append(j)
            for a in range(1, len(ids) - 1): idx.append((ids[0], ids[a], ids[a + 1]))
        P = np.array(pos, np.int16); I = np.array(idx, np.uint32)
        # (the triangles' way round follows their normals)
        mid = (P.min(0) / UNIT + P.max(0) / UNIT) / 2
        rad = float(np.sqrt((((P / UNIT) - mid) ** 2).sum(1)).max())
        out.append(dict(part=part, **(dict(lm=1) if lm else {}), n=len(pos), t=len(idx), at=[round(float(q), 3) for q in mid], r=round(rad, 3),
                        data=[P.astype('<i2').tobytes(), np.c_[np.array(nor, np.int8), np.zeros(len(nor), np.int8)].tobytes(),
                              np.c_[np.array(col, np.uint8), np.full(len(col), 255, np.uint8)].tobytes(), np.array(uv, '<u2').tobytes(), *([np.array(lm, '<u2').tobytes()] if lm else []),
                              I.astype('<u2' if len(pos) < 65536 else '<u4').tobytes()]))
    return out


def write(name, kits):
    """kits: {model: Kit} -> public/data/tln/bake/<name>.bin (gzipped): a head of JSON, then each part's lists."""
    head, body, off = [], [], 0
    for model, kit in kits.items():
        for q in pack(kit):
            data = q.pop('data'); q['model'] = model; q['off'] = off
            for d in data:
                d += b'\0' * (-len(d) % 4); body.append(d); off += len(d)
            head.append(q)
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + '.bin')
    with open(path, 'wb') as fh:
        with gzip.GzipFile(filename='', mode='wb', fileobj=fh, mtime=0) as z: z.write(struct.pack('<I', len(h)) + h + b''.join(body))
    for q in head: print(f"  {q['model']:14} {q['part']:9} {q['t']:6} triangles {q['n']:6} corners")
    print(name, sum(q['t'] for q in head), 'triangles', off // 1024, 'KB on the page,', os.path.getsize(path) // 1024, 'KB to fetch', flush=True)
