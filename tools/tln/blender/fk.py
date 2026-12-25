"""The kart track at Paldiski maantee (FK Keskus) in Blender (Martin, 22 Dec 2026: "go over all the POI points and all what has been
created by hand previously"): its three houses in profiled sheet, the terrace, the garage with its lean-to, the starter's hut, the pit's
rail, the black and yellow barrier between the straights, the painted kerbs, the chequered board, the paintball field's huts, chapel and
shelter; and, as copies the game lays where the old ones lay (src/world/tln/fkkart.js), the tyre piles, the field's stacks and the karts.

Read off the Land Board's 10 cm air photo and its slanted photos of May 2024 from four sides (none in the repo); the houses stand on the
map's own walls, so what a car meets is as it was. New for a car: `solids` in src/world/tln/fkplan.json (the barrier, the rail, the hut's
counter, the shelter's end, the turquoise fence).

  <python with bpy> tools/tln/blender/fk.py      # public/data/tln/bake/{fk,fkthings}.bin, src/world/tln/{remaster,fkplan}.json; half a minute
"""
import json
import math
import os
import random
import re
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from mapdata import ground
from parts import PAINT, ROOT, Kit, dim, mixed, normal_of, opening, soft, window, write
from place import Place

parts.hold(0.75)
O = (-12420.0, 6395.0)
WHITE, TRIM, DARK, STEEL, RED, ORANGE = 0xe9eae7, 0xc9d2d8, 0x2b2f36, 0x8b929a, 0xc4493f, 0xe88a4e
OLD, OLDER, BROWN, GLASS = 0xa39c90, 0x827a70, 0x5b4436, 0x43566a
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
PL = Place('fk', O, 5.0)
PLAN = []
DATA = {n: json.loads(v) for n, v in re.findall(r'export const (\w+) = (\[.*?\]);', open(os.path.join(ROOT, 'src', 'world', 'tln', 'fkdata.js')).read(), re.S)}
R = random.Random(11)


# ---------------------------------------------------------------- frames
class Loc(Kit):
    """A frame of its own that draws into another kit: a along `f`, b to the right of it, from `o` (both on the map)."""
    def __init__(self, k, o, f=(1, 0)):
        super().__init__(0.0, seed=5); self.f = k.f; self.k = k; self.o = (o[0] - O[0], o[1] - O[1]); l = math.hypot(*f); self.d = (f[0] / l, f[1] / l); self.w = o
    def T(self, p): (x, z), (c, s) = self.o, self.d; return (x + c * p[0] - s * p[1], z + s * p[0] + c * p[1], p[2])
    def N(self, n): c, s = self.d; return (c * n[0] - s * n[1], s * n[0] + c * n[1], n[2])
    def back(self, u, v): (x, z), (c, s) = self.o, self.d; u, v = u - x, v - z; return (u * c + v * s, v * c - u * s)
    def at(self, a, b): c, s = self.d; return (self.w[0] + c * a - s * b, self.w[1] + s * a + c * b)
    def g(self, a, b): return ground(*self.at(a, b))
    def sub(self, a, b, da, db): c, s = self.d; return Loc(self.k, self.at(a, b), (c * da - s * db, s * da + c * db))
    def face(self, part, pts, col, out, lit=False, uv=None):
        super().face(part, [self.T(p) for p in pts], (lambda u, v, y: col(*self.back(u, v), y)) if callable(col) else col, self.N(out), lit, uv)
    def _smooth(self, part, pts, nors, cols): super()._smooth(part, [self.T(p) for p in pts], [self.N(n) for n in nors], cols)
    def solid(self, a, b, ha, hb):
        x, z = self.at(a, b); PLAN.append([round(x, 2), round(z, 2), round(math.atan2(-self.d[1], self.d[0]), 4), round(ha, 2), round(hb, 2)])


def letters(k, body, s, y, h, col, P, n, lean=0.0, part='metal', wide=None, font=BOLD):
    """Flat letters h high, their middle at s, their foot at y; P(s, y) a point of the wall, n the way it looks."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = h / 0.73; cu.align_x = 'CENTER'; cu.resolution_u = 3; cu.shear = lean
    cu.font = bpy.data.fonts.load(font, check_existing=True); ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    w = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices); q = min(1.0, wide / w) if wide else 1.0
    for t in me.loop_triangles: k.face(part, [P(s + me.vertices[i].co.x * q, y + me.vertices[i].co.y) for i in t.vertices], col, n)
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)


# ---------------------------------------------------------------- profiled sheet
def sheet(k, p, q, out, y0, y1, y2, opens=(), col=WHITE, pitch=0.3, dep=0.035, part='plaster', foot=0.8):
    """A wall of profiled sheet from p to q ((a, b) each), looking out, from y0 to y1 at p and y2 at q: ribs dep deep, dirt at the foot,
    a little rust under the eaves; `opens` as parts.opening, cut out and framed."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); N = (*out, 0)
    P = lambda s, o, y: (p[0] + d[0] * s + out[0] * o, p[1] + d[1] * s + out[1] * o, y)
    n = max(1, round(L / pitch)); w = L / n; off = [(0.0, dep), (0.42, dep), (0.5, 0.0), (0.92, 0.0)]
    S = [((i + f) * w, o) for i in range(n) for f, o in off] + [(L, dep)]
    def oat(s):
        for (a, x), (b, z) in zip(S, S[1:]):
            if a <= s <= b: return x + (z - x) * (s - a) / max(b - a, 1e-6)
        return dep
    S = sorted(S + [(s, oat(s)) for o in opens for s in (o['s0'], o['s1'])]); mid = y0 + foot
    def tint(s, y):
        h = y - y0; k0 = 0.84 + 0.16 * min(1, max(0, h / foot)) if foot else 1.0; return dim(col, k0 * (1 + 0.02 * math.sin(s * 2.1) + 0.015 * math.sin(s * 7.7)))
    for (a, x), (b, z) in zip(S, S[1:]):
        if b - a < 1e-3: continue
        ta, tb = y1 + (y2 - y1) * a / L, y1 + (y2 - y1) * b / L; m = (a + b) / 2
        cut = sorted((o['y0'], o['y1']) for o in opens if o['s0'] < m < o['s1']); y = y0; bits = []
        for c0, c1 in cut:
            if c0 > y + 0.01: bits.append((y, c0, c0))
            y = max(y, c1)
        bits.append((y, ta, tb))
        for lo, ha, hb in bits:
            for u0, ua, ub in ((lo, mid, mid), (mid, ha, hb)) if lo < mid - 0.05 and min(ha, hb) > mid + 0.05 else ((lo, ha, hb),):
                k.face(part, [P(a, x, u0), P(b, z, u0), P(b, z, ub), P(a, x, ua)], lambda u, v, yy, a=a: tint(a, yy), N)
    for o in opens:
        window(k, P, d, out, o, col, part); e, t = 0.06, 0.05            # (a trim round the opening, over the ribs)
        for s0, s1, h0, h1 in ((o['s0'] - e, o['s0'], o['y0'], o['y1'] + e), (o['s1'], o['s1'] + e, o['y0'], o['y1'] + e), (o['s0'], o['s1'], o['y1'], o['y1'] + e)):
            c = o.get('trim', 0xf4f4f1); A = [P(s0, t, h0), P(s1, t, h0), P(s1, t, h1), P(s0, t, h1)]; k.face('metal', A, c, N)
            k.face('metal', [A[0], A[3], P(s0, 0, h1), P(s0, 0, h0)], c, (-d[0], -d[1], 0)); k.face('metal', [A[1], A[2], P(s1, 0, h1), P(s1, 0, h0)], c, (d[0], d[1], 0)); k.face('metal', [A[3], A[2], P(s1, 0, h1), P(s0, 0, h1)], c, (0, 0, 1))
    return P


def lid(k, a0, a1, b0, b1, y0, y1, col, pitch=0.3, dep=0.03, trim=TRIM, h=0.2, part='plaster', stain=0.0, under=True):
    """A roof of profiled sheet over a0..a1, b0..b1, y0 along b0 and y1 along b1, its ribs down the slope, a board round its edges."""
    n = max(1, round((a1 - a0) / pitch)); w = (a1 - a0) / n; B = [b0, *([b0 + (b1 - b0) * i / 3 for i in (1, 2)] if b1 - b0 > 4 else []), b1]; Y = lambda b: y0 + (y1 - y0) * (b - b0) / (b1 - b0)
    def tint(a, b, y): return mixed(dim(col, 1 + 0.03 * math.sin(a * 1.3 + b) + 0.02 * math.sin(a * 5.1)), 0x9a6f52, stain * max(0.0, math.sin(a * 2.7 + b * 1.1) * math.sin(a * 0.9 - b * 2.3) + 0.35))
    S = [((i + f) * w + a0, o) for i in range(n) for f, o in ((0, dep), (0.3, dep), (0.42, 0), (0.88, 0))] + [(a1, dep)]
    for (a, x), (c, z) in zip(S, S[1:]):
        for p, q in zip(B, B[1:]): k.face(part, [(a, p, Y(p) + x), (c, p, Y(p) + z), (c, q, Y(q) + z), (a, q, Y(q) + x)], tint, (0, 0, 1))
    if under: k.face(part, [(a0, b0, y0 - 0.02), (a1, b0, y0 - 0.02), (a1, b1, y1 - 0.02), (a0, b1, y1 - 0.02)], dim(col, 0.62), (0, 0, -1))
    for p, q in (((a0, b0), (a1, b0)), ((a0, b1), (a1, b1)), ((a0, b0), (a0, b1)), ((a1, b0), (a1, b1))):
        k.bar('metal', (*p, Y(p[1]) + 0.05 - h / 2), (*q, Y(q[1]) + 0.05 - h / 2), 0.05, h, trim)


def gutter(k, a0, a1, b, y, foot, out=1, down=(), col=0xb4bcc2):
    prof = [(0.0, 0.0), (0.02, -0.07), (0.07, -0.09), (0.11, -0.06), (0.12, 0.0)]
    for (p, u), (q, v) in zip(prof, prof[1:]):
        for s in (1, -1): k.face('metal', [(a0, b + out * p, y + u), (a1, b + out * p, y + u), (a1, b + out * q, y + v), (a0, b + out * q, y + v)], dim(col, 1 if s > 0 else 0.6), (0, s * out * 0.7, -s * 0.7))
    for a in down: k.tube('metal', [(a, b + out * 0.06, y - 0.07), (a, b - out * 0.1, y - 0.35), (a, b - out * 0.1, foot + 0.25), (a, b + out * 0.05, foot + 0.12)], 0.04, col, 6)


# ---------------------------------------------------------------- pictures of the place, in flat shapes
def chequer(k, P, n, s0, y0, nx, ny, sq, white=0xf1f1ee, black=0x26272c, wave=0.0, part='metal'):
    for i in range(nx):
        for j in range(ny):
            f = lambda s, y: P(s, y + wave * math.sin((s - s0) * 2.4)); a, b = s0 + i * sq, y0 + j * sq
            k.face(part, [f(a, b), f(a + sq, b), f(a + sq, b + sq), f(a, b + sq)], black if (i + j) & 1 else white, n)


def disc(k, P, n, s, y, r, col, m=20, part='metal'):
    pts = [(s + r * math.cos(2 * math.pi * i / m), y + r * math.sin(2 * math.pi * i / m)) for i in range(m)]
    for i in range(1, m - 1): k.face(part, [P(*pts[0]), P(*pts[i]), P(*pts[i + 1])], col, n)


def badge(k, W, n, s, y, r):
    """The track's round badge: red in a white ring, FK, a chequered flag to each side. W(o)(s, y): the wall o metres proud."""
    for way in (-1, 1): chequer(k, lambda a, b, w=way: W(0.012)(s + w * (a * 0.94) , y + a * 0.34 + b), n, r * 0.75, -r * 0.42, 4, 3, r * 0.27)
    disc(k, W(0.024), n, s, y, r, 0xf4f4f2); disc(k, W(0.036), n, s, y, r * 0.88, RED); letters(k, 'FK', s, y - r * 0.3, r * 0.66, 0xffffff, W(0.05), n, 0.2)


def thin(pts, tol):
    if len(pts) < 3: return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]; l = math.hypot(x1 - x0, y1 - y0) or 1e-9
    d, i = max((abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / l if l > 1e-6 else math.hypot(x - x0, y - y0), i) for i, (x, y) in enumerate(pts[1:-1], 1))
    return thin(pts[:i + 1], tol)[:-1] + thin(pts[i:], tol) if d > tol else [pts[0], pts[-1]]


def stroke(k, P, n, pts, w, col, part='metal'):
    for (a, b), (c, d) in zip(pts, pts[1:]):
        l = math.hypot(c - a, d - b)
        if l < 1e-4: continue
        x, y = -(d - b) / l * w / 2, (c - a) / l * w / 2; e, f = (c - a) / l * w * 0.3, (d - b) / l * w * 0.3
        k.face(part, [P(a + x - e, b + y - f), P(c + x + e, d + y + f), P(c - x + e, d - y + f), P(a - x - e, b - y - f)], col, n)


# ---------------------------------------------------------------- the long house
def longhouse():
    k = Kit(); G = 5.05; F = Loc(k, (-12421.0, 6405.4), (27.0, 2.4)); L, D, T, U = 27.1, 8.0, 8.98, 8.70
    wo = dict(frame=0xf4f4f1, sill=0xc3cad0, glass=GLASS)
    P = sheet(F, (0, 0), (L, 0), (0, -1), G - 0.25, T, T, [opening(1.4, 3.2, G + 1.05, G + 2.15, 2, 1, **wo), opening(4.5, 6.3, G + 1.05, G + 2.15, 2, 1, **wo),
        opening(7.7, 8.7, G + 0.12, G + 2.25, 1, 1, frame=0x4a4038, panel=0.35, door=0x5b4b40), opening(8.8, 9.35, G + 0.5, G + 2.25, 1, 1, frame=0x4a4038)])
    sheet(F, (0, D), (0, 0), (-1, 0), G - 0.25, U, T, [opening(1.4, 3.4, G + 0.95, G + 2.15, 2, 1, **wo), opening(4.6, 5.6, G + 0.36, G + 2.4, 1, 1, frame=0x4a4d52, panel=0.3, door=0x5a5f66), opening(6.1, 7.2, G + 1.0, G + 2.15, 1, 1, **wo)])
    sheet(F, (L, 0), (L, D), (1, 0), G - 0.25, T, U, [opening(5.2, 6.2, G + 0.1, G + 2.15, 1, 1, frame=0x6d747b, panel=1.0, door=0x8d959c)])
    sheet(F, (L, D), (0, D), (0, 1), G - 0.4, U, U, [*(opening(s, s + 0.95, G + 1.7, G + 2.4, 1, 1, **wo) for s in (3, 7, 11, 19, 23)), opening(14.4, 15.4, G + 0.05, G + 2.1, 1, 1, frame=0x6d5340, panel=1.0, door=0x7c6049)])
    lid(F, -0.3, L + 0.3, -0.45, D + 0.3, T + 0.03, U + 0.01, 0xd3dbe0, stain=0.05); gutter(F, -0.3, L + 0.3, D + 0.32, U - 0.04, G, 1, (0.2, L - 0.2))
    # the painted board of its yard side: dark green black, the track's own line, flag and letters, fading out in smoke to the west
    n = (0, -1, 0); W = lambda o: (lambda s, y: (s, -0.06 - o, y)); y0, y1, a0, a1 = G + 0.42, G + 3.2, 10.7, 26.7
    def dark(a, b, y):
        t = min(1, max(0, (a - a0) / 3.4 + 0.12 * math.sin(y * 3.1) + 0.05 * math.sin(a * 9))); return mixed(0xe4e9e8, mixed(0x24393b, 0x2a2b34, min(1, max(0, (a - 17) / 8))), t ** 0.7)
    A = [a0 + i * 0.4 for i in range(int((a1 - a0) / 0.4) + 1)]; Y = [y0, y0 + 0.7, y0 + 1.4, y0 + 2.1, y1]
    for a, c in zip(A, A[1:]):
        for p, q in zip(Y, Y[1:]): F.face('metal', [W(0)(a, p), W(0)(c, p), W(0)(c, q), W(0)(a, q)], dark, n)
    for s in (a0, a1): F.box('metal', s - 0.03, s + 0.03, -0.075, 0, y0, y1, TRIM)
    for y in (y0, y1): F.box('metal', a0, a1, -0.075, 0, y - 0.03, y + 0.03, TRIM, skip='')
    M = lambda o: (lambda s, y: (a0 + a1 - s, -0.06 - o, y))                         # (read from the yard: s runs from its east end)
    for s, c in ((0.6 + a0, WHITE), (1.6 + a0, WHITE), (2.6 + a0, 0xe3a8b4)): F.face('metal', [M(0.012)(s + x, y0 + y) for x, y in ((0, 0.25), (0.55, 0.25), (1.9, 2.45), (1.35, 2.45))], c, n)
    ring = [p for r in DATA['TRACK'] for p in r]; mx, mz = min(p[0] for p in ring), min(p[1] for p in ring); q = min(9.6 / (max(p[0] for p in ring) - mx), 2.3 / 0.9 / (max(p[1] for p in ring) - mz))
    for r in DATA['TRACK']: stroke(F, M(0.012), n, thin([(a0 + 5.3 + (x - mx) * q, y0 + 2.52 - (z - mz) * q * 0.9) for x, z in [*r, r[0]]], 0.02), 0.05, 0xdfe6e4)
    chequer(F, lambda s, y: M(0.024)(s + (y - y0 - 1.5) * 0.25, y), n, a0 + 5.4, y0 + 1.1, 7, 5, 0.23, wave=0.09); stroke(F, M(0.03), n, [(a0 + 5.0, y0 + 0.45), (a0 + 5.5, y0 + 2.35)], 0.06, 0xdfe6e4)
    letters(F, 'FK', a0 + 9.6, y0 + 0.85, 1.35, 0xffffff, M(0.036), n, 0.22); letters(F, 'KESKUS', a0 + 10.1, y0 + 0.36, 0.3, 0xffffff, M(0.036), n, 0.0)
    # the porch: brown sheet on two posts, a mat and a step of planks, a lamp, a waste bin
    lid(F, 6.6, 10.0, -1.75, -0.02, G + 2.62, G + 2.82, 0x7a5f50, pitch=0.2, dep=0.02, trim=0xe6e6e2, h=0.16)
    for a in (6.75, 9.85):
        F.box('wood', a - 0.05, a + 0.05, -1.68, -1.58, G - 0.2, G + 2.55, BROWN); F.bar('wood', (a, -1.6, G + 2.1), (a, -1.1, G + 2.6), 0.06, 0.06, BROWN)
    for i in range(8): F.box('wood', 6.8, 9.8, -1.6 + i * 0.2, -1.42 + i * 0.2, G - 0.1, G + 0.11, dim(0x6d5a4d, R.uniform(0.88, 1.1)))
    F.box('wood', 7.4, 9.2, -2.0, -1.64, G - 0.1, G + 0.03, 0x5f5047); F.box('metal', 7.7, 8.7, -0.7, -0.12, G + 0.11, G + 0.125, 0x34363c)
    F.box('metal', 9.55, 9.7, -0.16, -0.04, G + 1.95, G + 2.2, 0x3a3d45); F.face('lamp', [(9.57, -0.165, G + 1.98), (9.68, -0.165, G + 1.98), (9.68, -0.165, G + 2.12), (9.57, -0.165, G + 2.12)], 0xffe2b0, n, lit=True)
    # on the roof and the walls: vents, the dish, the coolers
    F.box('metal', 26.0, 26.7, 0.6, 1.3, T - 0.1, T + 0.32, 0x54595f); F.lathe('metal', 7.4, 0.9, [(0.1, T - 0.1), (0.1, T + 0.28), (0.19, T + 0.3), (0.17, T + 0.4), (0.0, T + 0.44)], 0x3c4147, 10)
    F.tube('metal', [(9.8, D + 0.12, U - 0.7), (9.8, D + 0.12, U + 0.75)], 0.025, STEEL, 6)
    for i in range(12):
        t0, t1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12; c = (9.8, D + 0.3, U + 0.72); X = lambda r, t, e: (c[0] + r * math.cos(t), c[1] + e + r * math.sin(t) * 0.35, c[2] + r * math.sin(t) * 0.94)
        for s in (1, -1): F.face('metal', [(c[0], c[1] - 0.1, c[2]), X(0.42, t0, 0.02), X(0.42, t1, 0.02)], 0xaeb6bc if s > 0 else 0x7d858c, (0, s, 0.3 * s))
    for a, b, w in ((20.8, D, 1), (12.6, D, 1)):
        F.box('metal', a - 0.42, a + 0.42, b + 0.05, b + 0.36, G + 0.35, G + 0.95, 0xdfe2e3); disc(F, lambda s, y: (s, b + 0.37, y), (0, 1, 0), a - 0.1, G + 0.65, 0.24, 0x565c63, 14)
    # ---- the terrace at its west end: boards over a dark skirt, its rail, sofas of pallets, tables, a parasol, a thuja
    a0, a1, b0, b1, y = -4.85, -0.12, -0.3, 8.3, G + 0.36; n = 41
    for i in range(n): b = b0 + (b1 - b0) * i / n; F.box('wood', a0, a1, b, b + 0.19, y - 0.04, y, dim(0x8b7a6c, R.uniform(0.86, 1.08)))
    for p, q in (((a0, b0), (a1, b0)), ((a0, b1), (a1, b1)), ((a0, b0), (a0, b1))): F.bar('wood', (*p, y - 0.24), (*q, y - 0.24), 0.05, 0.4, 0x4a4440)
    gap = (-1.75, -0.45)
    for p, q in (((a0, b0), (gap[0], b0)), ((a0, b0), (a0, b1)), ((a0, b1), (a1, b1))):
        l = math.hypot(q[0] - p[0], q[1] - p[1]); m = max(1, round(l / 1.45))
        for i in range(m + 1): t = i / m; F.box('wood', p[0] + (q[0] - p[0]) * t - 0.045, p[0] + (q[0] - p[0]) * t + 0.045, p[1] + (q[1] - p[1]) * t - 0.045, p[1] + (q[1] - p[1]) * t + 0.045, y, y + 1.08, 0x4b433d)
        F.bar('wood', (*p, y + 1.09), (*q, y + 1.09), 0.13, 0.045, 0x5d534b); [F.bar('wood', (*p, y + h), (*q, y + h), 0.03, 0.12, 0x544a43) for h in (0.35, 0.7)]
    for i in range(2): F.box('wood', gap[0], gap[1], b0 - 0.32 * (2 - i), b0 - 0.32 * (1 - i), G - 0.1, G + 0.12 * (i + 1), 0x7b6a5d)
    for b in (1.5, 6.2):                                          # (a sofa: two pallets, a back, cushions in the photo's orange)
        for h in (0.0, 0.15):
            for j in range(5): F.box('wood', a0 + 0.55, a0 + 1.35, b - 0.95 + j * 0.4, b - 0.66 + j * 0.4, y + h + 0.1, y + h + 0.13, dim(0xb99a78, R.uniform(0.9, 1.05)))
            for x in (a0 + 0.58, a0 + 0.92, a0 + 1.26): F.box('wood', x, x + 0.08, b - 0.95, b + 0.95, y + h, y + h + 0.1, 0x9c805f)
        F.bar('wood', (a0 + 0.55, b - 0.95, y + 0.62), (a0 + 0.55, b + 0.95, y + 0.62), 0.06, 0.66, 0xa98a68)
        for j, c in enumerate((ORANGE, 0xe4a07e, ORANGE)): F.mesh('plaster', plump(0.62, 0.6, 0.14), c, (a0 + 1.0, b - 0.63 + j * 0.63, y + 0.36)); F.mesh('plaster', plump(0.14, 0.6, 0.42), dim(c, 0.96), (a0 + 0.68, b - 0.63 + j * 0.63, y + 0.64))
        F.box('wood', a0 + 1.8, a0 + 2.4, b - 0.45, b + 0.45, y + 0.42, y + 0.46, 0xe9e7e1, skip=''); [F.box('metal', a0 + 1.85 + i * 0.45, a0 + 1.9 + i * 0.45, b - 0.4 + j * 0.75, b - 0.35 + j * 0.75, y, y + 0.42, 0x55595f) for i in (0, 1) for j in (0, 1)]
    F.lathe('plaster', a0 + 0.45, 3.85, [(0.17, y), (0.24, y + 0.4), (0.25, y + 0.42)], 0x6f7479, 12); F.lathe('lawn', a0 + 0.45, 3.85, [(0.2, y + 0.42), (0.27, y + 0.7), (0.22, y + 1.15), (0.1, y + 1.6), (0.0, y + 1.75)], 0x7f9a68, 9)
    pa, pb, h = -2.0, 6.3, y + 2.5                                 # (the parasol: white, square, its cloth hung a little)
    F.tube('metal', [(pa, pb, y), (pa, pb, h + 0.5)], 0.03, 0x9aa0a6, 8); F.box('concrete', pa - 0.3, pa + 0.3, pb - 0.3, pb + 0.3, y, y + 0.09, 0x9b9994)
    C = [(pa - 1.5, pb - 1.5), (pa + 1.5, pb - 1.5), (pa + 1.5, pb + 1.5), (pa - 1.5, pb + 1.5)]
    for i in range(4):
        p, q = C[i], C[(i + 1) % 4]; m = ((p[0] + q[0]) / 2 * 0.97 + pa * 0.03, (p[1] + q[1]) / 2 * 0.97 + pb * 0.03, h + 0.04); o = (m[0] - pa, m[1] - pb, 0)
        F.face('sheet', [(pa, pb, h + 0.5), (*p, h), m], 0xf2efe9, (o[0], o[1], 3)); F.face('sheet', [(pa, pb, h + 0.5), m, (*q, h)], 0xeeebe4, (o[0], o[1], 3)); F.face('sheet', [(*p, h), m, (m[0], m[1], h - 0.18), (*p, h - 0.22)], 0xe8c9c4, o); F.face('sheet', [m, (*q, h), (*q, h - 0.22), (m[0], m[1], h - 0.18)], 0xe8c9c4, o)
        F.tube('metal', [(pa, pb, h - 0.35), ((p[0] + pa) / 2, (p[1] + pb) / 2, h + 0.2)], 0.012, 0x9aa0a6, 4)
    return k


def plump(x, y, z, r=0.05):
    """A cushion: a Blender box, its edges rounded, its sides a little full."""
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True)
    for v in bm.verts:
        c = v.co; f = 1 + 0.0 * c.x; v.co = (c.x * x * f, c.y * y * f, c.z * z * (1.12 if abs(c.x) < 0.1 and abs(c.y) < 0.1 else 0.94))
    me = bpy.data.meshes.new('cushion'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('cushion', me); bpy.context.scene.collection.objects.link(ob); return ob


# ---------------------------------------------------------------- the kart garage with its lean-to and the red container
def garage():
    k = Kit(); G = 4.95; F = Loc(k, (-12456.2, 6414.3), (20.8, 1.6)); L, D, T, U = 20.86, 6.25, 7.55, 7.32; E = 18.3
    bay, end = (12.3, 17.7), (0.7, 3.3)
    def room(X, s0, s1, dep, h, wall=0x5d646b):                  # (a bay behind its open front: walls, floor, ceiling, a strip lamp)
        X.face('plaster', [(s0, dep, G), (s1, dep, G), (s1, dep, h), (s0, dep, h)], wall, (0, -1, 0)); X.face('plaster', [(s0, 0, G), (s0, dep, G), (s0, dep, h), (s0, 0, h)], wall, (1, 0, 0)); X.face('plaster', [(s1, 0, G), (s1, dep, G), (s1, dep, h), (s1, 0, h)], wall, (-1, 0, 0))
        X.face('concrete', [(s0, -0.05, G + 0.06), (s1, -0.05, G + 0.06), (s1, dep, G + 0.06), (s0, dep, G + 0.06)], 0x8b8a86, (0, 0, 1)); X.face('plaster', [(s0, 0, h), (s1, 0, h), (s1, dep, h), (s0, dep, h)], 0x4a5056, (0, 0, -1))
        X.box('metal', s0, s1, -0.04, 0.1, h, h + 0.12, 0xd4dadd, skip=''); [X.box('metal', s - 0.05, s + 0.05, -0.05, 0.1, G, h, 0xd4dadd) for s in (s0, s1)]
        m = (s0 + s1) / 2; X.box('metal', m - 0.65, m + 0.65, dep * 0.45, dep * 0.45 + 0.12, h - 0.09, h - 0.02, 0xdfe2e3, skip=''); X.face('lamp', [(m - 0.6, dep * 0.45 + 0.01, h - 0.095), (m + 0.6, dep * 0.45 + 0.01, h - 0.095), (m + 0.6, dep * 0.45 + 0.11, h - 0.095), (m - 0.6, dep * 0.45 + 0.11, h - 0.095)], 0xfff1d2, (0, 0, -1), lit=True)
    hole = lambda s0, s1, h: dict(s0=s0, s1=s1, y0=G - 0.3, y1=h)
    def wall(p, q, out, t0, t1, holes=(), **o):                   # (sheet with bays left open: laid in pieces)
        l = math.hypot(q[0] - p[0], q[1] - p[1]); at = lambda s: (p[0] + (q[0] - p[0]) * s / l, p[1] + (q[1] - p[1]) * s / l); t = lambda s: t0 + (t1 - t0) * s / l; s = 0
        for h in holes:
            if h['s0'] - s > 0.05: sheet(F, at(s), at(h['s0']), out, G - 0.25, t(s), t(h['s0']), **o)
            sheet(F, at(h['s0']), at(h['s1']), out, h['y1'], t(h['s0']), t(h['s1']), foot=0.0, **o); s = h['s1']
        if l - s > 0.05: sheet(F, at(s), q, out, G - 0.25, t(s), t1, **o)
    wall((0, 0), (E, 0), (0, -1), T, T, [hole(*bay, G + 2.2)]); wall((0, D), (0, 0), (-1, 0), U, T, [hole(D - end[1], D - end[0], G + 2.15)]); wall((E, D), (0, D), (0, 1), U, U)
    room(F, *bay, 3.4, G + 2.2); X = F.sub(0, D, 0, -1); room(X, D - end[1], D - end[0], 3.2, G + 2.15, 0x6a6f74)
    lid(F, -0.25, E, -0.35, D + 0.3, T + 0.03, U + 0.01, 0xc9d6dd, stain=0.12); gutter(F, -0.25, E, D + 0.32, U - 0.04, G + 0.4, 1, (0.2, 9.0))
    # the container at its east end: corrugated red steel, its doors with their bars, a rusty roof
    red = lambda a, b, y: mixed(0xa8483d, 0x7d5340, 0.25 + 0.25 * math.sin(a * 3 + y * 2) * math.sin(b * 2.3) + 0.4 * max(0, y - G - 2.0))
    for p, q, out in (((E, 0), (L, 0), (0, -1)), ((L, D), (E, D), (0, 1))): sheet(F, p, q, out, G - 0.1, T - 0.05 if out[1] < 0 else U - 0.05, T - 0.05 if out[1] < 0 else U - 0.05, col=0xa8483d, pitch=0.28, part='rust')
    F.face('rust', [(L - 0.05, 0, G - 0.1), (L - 0.05, D, G - 0.1), (L - 0.05, D, U - 0.05), (L - 0.05, 0, T - 0.05)], red, (1, 0, 0))
    for i in range(4):
        b0 = 0.12 + i * (D - 0.24) / 4; F.box('rust', L - 0.05, L, b0 + 0.05, b0 + (D - 0.24) / 4 - 0.05, G + 0.12, U - 0.25, red)
        for q in (0.35, 0.65): b = b0 + (D - 0.24) / 4 * q; F.tube('metal', [(L + 0.04, b, G + 0.05), (L + 0.04, b, U - 0.18)], 0.02, 0xc9c4bc, 5); F.box('metal', L, L + 0.07, b - 0.05, b + 0.05, G + 1.0, G + 1.06, 0xc9c4bc, skip='')
    for y0, y1 in ((G - 0.1, G + 0.08), (U - 0.2, U - 0.02)): F.box('rust', L - 0.03, L + 0.02, 0, D, y0, y1, 0x8d3f36, skip='')
    lid(F, E, L + 0.06, -0.05, D + 0.05, T - 0.02, U - 0.02, 0xb58560, pitch=0.28, trim=0x7d5340, h=0.1, stain=0.8, part='rust')
    letters(F, 'START', 0, G + 1.75, 0.32, 0xf0e6dc, lambda s, y: (E + 1.3 - s, -0.05, y), (0, -1, 0))
    # the badge and its lamp on the yard side, a round sign on the corner, the gable's own lamp
    badge(F, lambda o: (lambda s, y: (6.0 - s, -0.05 - o, y)), (0, -1, 0), 0.0, G + 1.5, 0.55); F.tube('metal', [(6.0, 0, G + 2.35), (6.0, -0.45, G + 2.45)], 0.015, DARK, 5); F.box('metal', 5.7, 6.3, -0.52, -0.4, G + 2.4, G + 2.46, DARK, skip='')
    F.box('metal', -0.1, -0.05, 0.05, 0.6, G + 1.5, G + 2.05, 0xf0c95a, skip=''); disc(F, lambda s, y: (-0.115, s, y), (-1, 0, 0), 0.325, G + 1.8, 0.17, 0xc4493f, 16); disc(F, lambda s, y: (-0.125, s, y), (-1, 0, 0), 0.325, G + 1.8, 0.12, 0xf4f4f2, 16)
    # inside the big bay: a bench of tools, shelves with tyres, a red cabinet, karts up on stands
    F.box('wood', 12.5, 14.6, 2.75, 3.35, G + 0.86, G + 0.92, 0xa98a68, skip=''); [F.box('metal', a, a + 0.06, b, b + 0.06, G, G + 0.86, 0x5a6068) for a in (12.55, 14.48) for b in (2.8, 3.25)]
    F.box('metal', 12.6, 14.5, 3.34, 3.39, G + 1.15, G + 1.85, 0xb9c4cb, skip='')
    for i in range(9): a = 12.75 + i * 0.2; h = R.uniform(0.18, 0.42); F.box('metal', a, a + 0.05, 3.3, 3.34, G + 1.72 - h, G + 1.72, R.choice((0x4d5661, 0xc4493f, 0x8b929a, 0xe88a4e)))
    F.box('metal', 14.75, 15.45, 2.85, 3.35, G + 0.1, G + 1.0, 0xc4493f); [F.box('metal', 14.8, 15.4, 2.82, 2.85, G + 0.2 + i * 0.2, G + 0.215 + i * 0.2, 0xe9d2cc) for i in range(4)]
    for h in (0.35, 0.95, 1.55):
        F.box('metal', 15.7, 17.55, 2.85, 3.35, G + h, G + h + 0.04, 0x8b929a, skip='')
        for i in range(8): X = F.sub(15.8 + i * 0.215, 3.1, 0, 1); hoop(X, 0, 0.0, G + h + 0.18, 0.14, 0.17, 8)
    for a in (15.7, 17.5): F.box('metal', a, a + 0.05, 2.85, 3.35, G, G + 1.9, 0x6d747b)
    for a in (13.4, 16.2):
        X = F.sub(a, 1.25, 0.94, 0.34); [X.bar('metal', (x, -0.35, G + 0.06), (x, 0.35, G + 0.45), 0.04, 0.04, 0xc4493f) for x in (-0.5, 0.5)]; [X.bar('metal', (x, 0.35, G + 0.06), (x, -0.35, G + 0.45), 0.04, 0.04, 0xc4493f) for x in (-0.5, 0.5)]; kart(X, G + 0.45, 0)
    # the lean-to over the yard before the bays: dark ribbed sheet on steel posts, tied by braces
    a0, a1, b0 = 11.6, 18.5, -5.9; H = G + 2.42; lid(F, a0, a1, b0, -0.05, H + 0.0, H + 0.13, 0x6a7178, pitch=0.24, dep=0.045, trim=0x565c63, h=0.12)
    for a in (a0 + 0.1, (a0 + a1) / 2, a1 - 0.1):
        F.box('metal', a - 0.05, a + 0.05, b0 + 0.08, b0 + 0.18, G - 0.25, H - 0.1, 0x7d8288); F.box('metal', a - 0.12, a + 0.12, b0 + 0.01, b0 + 0.25, G - 0.2, G + 0.06, 0x8d9195); F.bar('metal', (a, b0 + 0.13, H - 0.14), (a, -0.05, H - 0.02), 0.06, 0.12, 0x7d8288)
        F.bar('metal', (a, b0 + 0.13, G + 1.7), (a, b0 + 0.85, H - 0.14), 0.04, 0.04, 0x7d8288)
    F.bar('metal', (a0, b0 + 0.13, H - 0.1), (a1, b0 + 0.13, H - 0.1), 0.08, 0.14, 0x7d8288); F.bar('metal', (a0, -2.9, H - 0.04), (a1, -2.9, H - 0.04), 0.05, 0.08, 0x7d8288)
    for a, w in ((a0 + 0.1, 1), ((a0 + a1) / 2, -1), ((a0 + a1) / 2, 1), (a1 - 0.1, -1)): F.bar('metal', (a, b0 + 0.13, G + 1.7), (a + w * 0.7, b0 + 0.13, H - 0.14), 0.04, 0.04, 0x7d8288)
    return k


# ---------------------------------------------------------------- round things
def turned(k, u, v, prof, n, part='plaster', way=(0, 0, 1), at=None):
    """A round thing of shades: prof [(radius, height, colour or a function of the slice)...], smooth along its line; `at(r, angle, h)` places a point (none: standing at u, v)."""
    pos = at or (lambda r, t, h: (u + r * math.cos(t), v + r * math.sin(t), h)); m = len(prof); N = []
    for i in range(m):
        s = [0.0, 0.0]
        for a, b in ((i - 1, i), (i, i + 1)):
            if a < 0 or b >= m: continue
            dr, dh = prof[b][0] - prof[a][0], prof[b][1] - prof[a][1]; l = math.hypot(dr, dh) or 1; s[0] += dh / l; s[1] -= dr / l
        l = math.hypot(*s) or 1; N.append((s[0] / l, s[1] / l))
    o = pos(0, 0, 0)
    def nor(i, t): p, q = pos(N[i][0], t, N[i][1]), o; return tuple(a - b for a, b in zip(p, q))
    def tone(c, j): c = c(j) if callable(c) else c; return c if isinstance(c, tuple) else soft(c)
    for i in range(m - 1):
        for j in range(n):
            t0, t1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; (r0, h0, c0), (r1, h1, c1) = prof[i], prof[i + 1]
            Q = [(pos(r0, t0, h0), nor(i, t0), tone(c0, j)), (pos(r0, t1, h0), nor(i, t1), tone(c0, j)), (pos(r1, t1, h1), nor(i + 1, t1), tone(c1, j)), (pos(r1, t0, h1), nor(i + 1, t0), tone(c1, j))]
            if r0 < 1e-4: Q = [Q[0], Q[2], Q[3]]
            elif r1 < 1e-4: Q = Q[:3]
            k._smooth(part, [q[0] for q in Q], [q[1] for q in Q], [q[2] for q in Q])


grey = lambda g: (g, g, g)
def tread(g, h=0.72): return lambda j: grey(g if j & 1 else g * h)


def tyre(k, u, v, y, H=0.2, r=0.325, n=18, low=False):
    """A car's tyre lying down, painted (each copy's own colour), black in its throat and its treads."""
    P = [(r - 0.03, y + 0.008, grey(0.3)), (r, y + H * 0.2, tread(0.66)), (r, y + H * 0.8, tread(0.86)), (r - 0.03, y + H - 0.008, grey(0.94)), (r - 0.09, y + H + 0.004, grey(1.0)), (r - 0.145, y + H - 0.008, grey(0.62)), (r - 0.165, y + H - 0.035, grey(0.12)), (r - 0.1, y + H * 0.4, grey(0.04))]
    if low: P = [(r - 0.03, y, grey(0.3)), (r, y + H * 0.24, tread(0.66)), (r, y + H * 0.8, tread(0.86)), (r - 0.05, y + H, grey(1.0)), (r - 0.15, y + H - 0.01, grey(0.5)), (r - 0.13, y + H * 0.45, grey(0.05))]
    turned(k, u, v, P, n)


def hoop(k, a, b, y, r, w, n=14, col=0x24262b, hub=0x9aa3ab):
    """A slick kart tyre on its rim, its axle along b, its middle at (a, b, y)."""
    at = lambda q, t, h: (a + q * math.cos(t), b + h, y + q * math.sin(t)); c, d = dim(col, 1.15), dim(col, 0.7); s = r * 0.55
    turned(k, 0, 0, [(0.0, -w * 0.2, hub), (s * 0.45, -w * 0.22, dim(hub, 0.9)), (s * 0.9, -w * 0.36, dim(hub, 0.7)), (s, -w * 0.46, d), (r * 0.86, -w * 0.5, c), (r, -w * 0.36, col), (r, w * 0.36, col), (r * 0.86, w * 0.5, c), (s, w * 0.46, d), (s * 0.9, w * 0.36, dim(hub, 0.7)), (s * 0.45, w * 0.22, dim(hub, 0.9)), (0.0, w * 0.2, hub)], n, 'plaster', at=at)


def hull(k, pts, y0, y1, col, ease=0.02, part='plaster', lo=None):
    """A flat body over a convex outline [(a, b)...], its upper edge eased."""
    m = len(pts); ca, cb = sum(p[0] for p in pts) / m, sum(p[1] for p in pts) / m
    inn = [(ca + (a - ca) * (1 - ease / max(0.05, math.hypot(a - ca, b - cb))), cb + (b - cb) * (1 - ease / max(0.05, math.hypot(a - ca, b - cb)))) for a, b in pts]
    for i in range(m):
        p, q, r, s = pts[i], pts[(i + 1) % m], inn[i], inn[(i + 1) % m]; o = ((p[0] + q[0]) / 2 - ca, (p[1] + q[1]) / 2 - cb, 0)
        k.face(part, [(*p, y0), (*q, y0), (*q, y1 - ease), (*p, y1 - ease)], lo or col, o); k.face(part, [(*p, y1 - ease), (*q, y1 - ease), (*s, y1), (*r, y1)], dim(col, 1.08), (o[0], o[1], math.hypot(o[0], o[1])))
    for i in range(1, m - 1): k.face(part, [(*inn[0], y1), (*inn[i], y1), (*inn[i + 1], y1)], col, (0, 0, 1))


def bent(pts, n=3):
    """A line through the points, its corners rounded (Catmull-Rom)."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(n): t = j / n; out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out + [tuple(pts[-1])]


def kart(k, y, seed=0, fine=1, paint=(0x2c2e35, 0xeceae6, ORANGE)):
    """A rental kart, forward along a: its bumper all round, tubes, tray, seat, wheel, engine and four slicks; black, white and orange
    (paint: another track's: bumpers, panels, stripes)."""
    B, W, Oc = paint; n = 6 if fine else 4
    hull(k, [(0.62, -0.5), (0.98, -0.36), (1.04, 0.0), (0.98, 0.36), (0.62, 0.5)], y + 0.07, y + 0.24, B, 0.05)              # nose
    hull(k, [(0.55, -0.24), (0.93, -0.2), (0.97, 0.0), (0.93, 0.2), (0.55, 0.24)], y + 0.235, y + 0.262, W, 0.015); k.face('plaster', [(0.45, -0.17, y + 0.52), (0.45, 0.17, y + 0.52), (0.78, 0.19, y + 0.27), (0.78, -0.19, y + 0.27)], W, (0.5, 0, 1)); k.face('plaster', [(0.45, -0.17, y + 0.5), (0.45, 0.17, y + 0.5), (0.74, 0.19, y + 0.25), (0.74, -0.19, y + 0.25)], 0x55585e, (-0.5, 0, -1))
    letters(k, str((seed * 7 + 3) % 24 + 1), 0, 0, 0.2, 0x2a2c33, lambda s, h: (0.65 - h * 0.8, -s, y + 0.376 + h * 0.6), (0.5, 0, 1))
    for s in (-1, 1):
        hull(k, [(-0.42, s * 0.46), (-0.36, s * 0.68), (0.3, s * 0.7), (0.4, s * 0.62), (0.4, s * 0.46)], y + 0.06, y + 0.25, B, 0.04)
        k.face('plaster', [(-0.3, s * 0.665, y + 0.257), (0.3, s * 0.675, y + 0.257), (0.33, s * 0.6, y + 0.257), (-0.33, s * 0.59, y + 0.257)], Oc, (0, 0, 1)); k.face('plaster', [(-0.32, s * 0.703, y + 0.11), (0.26, s * 0.713, y + 0.11), (0.24, s * 0.713, y + 0.19), (-0.32, s * 0.703, y + 0.19)], W, (0, s, 0))
        k.tube('metal', [(0.72, s * 0.3, y + 0.085), (0.3, s * 0.34, y + 0.085), (-0.2, s * 0.33, y + 0.085), (-0.76, s * 0.31, y + 0.1)], 0.016, 0xb9bfc4, n)
        hoop(k, 0.53, s * 0.56, y + 0.13, 0.13, 0.13, 14 if fine else 8); hoop(k, -0.53, s * 0.58, y + 0.14, 0.14, 0.2, 14 if fine else 8)
        k.bar('metal', (0.53, s * 0.3, y + 0.13), (0.53, s * 0.5, y + 0.13), 0.04, 0.04, 0x7d858c); k.tube('metal', [(0.68, s * 0.12, y + 0.1), (0.7, s * 0.13, y + 0.32)], 0.012, 0xb9bfc4, 5); k.box('metal', 0.69, 0.71, s * 0.13 - 0.045, s * 0.13 + 0.045, y + 0.26, y + 0.34, 0xc4493f if s < 0 else 0x7fa58a, skip='')
    k.face('metal', [(0.72, -0.3, y + 0.075), (-0.25, -0.32, y + 0.075), (-0.25, 0.32, y + 0.075), (0.72, 0.3, y + 0.075)], 0x9aa3ab, (0, 0, 1)); k.tube('metal', [(-0.53, -0.5, y + 0.14), (-0.53, 0.5, y + 0.14)], 0.02, 0x8b929a, n)
    path = bent([(-0.42, -0.7, y + 0.15), (-0.72, -0.72, y + 0.16), (-0.9, -0.55, y + 0.17), (-0.93, 0, y + 0.17), (-0.9, 0.55, y + 0.17), (-0.72, 0.72, y + 0.16), (-0.42, 0.7, y + 0.15)], 2)
    k.tube('plaster', path, 0.075, B, 8 if fine else 5); [k.box('plaster', -1.012, -0.9, s * 0.4 - 0.12, s * 0.4 + 0.12, y + 0.13, y + 0.21, Oc, skip='') for s in (-1, 1)]
    # the seat: a bucket of two shells, its sides drawn up
    S = [((0.12, 0.13), (0.17, 0.15)), ((0.02, 0.1), (0.19, 0.19)), ((-0.18, 0.12), (0.2, 0.24)), ((-0.32, 0.26), (0.2, 0.28)), ((-0.42, 0.5), (0.19, 0.2)), ((-0.47, 0.68), (0.15, 0.06))]       # (a, y of its middle line; half width, how far the sides stand up)
    for ((a0, h0), (w0, u0)), ((a1, h1), (w1, u1)) in zip(S, S[1:]):
        dx, dy = a1 - a0, h1 - h0; l = math.hypot(dx, dy); nx, ny = dy / l, -dx / l          # (towards the driver)
        X = lambda a, h, w, u: [(a, -w, h), (a, -w * 1.12, h), (a, w, h), (a, w * 1.12, h)]
        for s in (1, -1):
            sh = 1 if s > 0 else 0.7; k.face('plaster', [(a0, -w0, y + h0), (a0, w0, y + h0), (a1, w1, y + h1), (a1, -w1, y + h1)], dim(0x3a3d45, sh), (s * nx, 0, s * ny))
            for b in (-1, 1): k.face('plaster', [(a0, b * w0, y + h0), (a0 + nx * u0 * 0.7, b * w0 * 1.14, y + h0 + ny * u0 * 0.7), (a1 + nx * u1 * 0.7, b * w1 * 1.14, y + h1 + ny * u1 * 0.7), (a1, b * w1, y + h1)], dim(0x44474f, sh), (0, -b * s, 0))
    k.mesh('plaster', plump(0.07, 0.3, 0.2), 0x33353c, (-0.52, 0, y + 0.74))
    # steering, engine, exhaust, tank
    k.tube('metal', [(0.5, 0, y + 0.12), (0.17, 0, y + 0.5)], 0.013, 0xb9bfc4, n); m = 14 if fine else 8; c = (0.16, 0, y + 0.51); t = (0.755, 0.655)
    ring = [(c[0] + 0.14 * math.sin(q) * t[1], 0.15 * math.cos(q), c[2] + 0.14 * math.sin(q) * t[0]) for q in (2 * math.pi * i / m for i in range(m + 1))]; k.tube('plaster', ring, 0.016, 0x26282d, 5); k.bar('metal', (c[0], -0.14, c[2]), (c[0], 0.14, c[2]), 0.03, 0.015, 0x55585e); k.box('plaster', c[0] - 0.04, c[0] + 0.04, -0.05, 0.05, c[2] - 0.015, c[2] + 0.02, Oc)
    hull(k, [(-0.02, 0.34), (-0.4, 0.34), (-0.4, 0.55), (-0.02, 0.55)], y + 0.12, y + 0.4, 0x9aa0a6, 0.03, 'metal'); hull(k, [(-0.08, 0.36), (-0.34, 0.36), (-0.34, 0.53), (-0.08, 0.53)], y + 0.4, y + 0.5, 0xc4493f, 0.03); k.box('plaster', -0.36, -0.06, 0.55, 0.6, y + 0.16, y + 0.34, 0x33353c, skip='')
    k.tube('metal', bent([(-0.38, 0.45, y + 0.3), (-0.62, 0.42, y + 0.33), (-0.7, 0.2, y + 0.33), (-0.7, -0.15, y + 0.33)], 2), 0.04, 0x8a8178, 7); k.box('plaster', 0.2, 0.44, -0.1, 0.1, y + 0.085, y + 0.24, 0xe8e3d6)


# ---------------------------------------------------------------- the starter's hut, its counter and the pit's rail
def hut():
    k = Kit(); G = 5.18; F = Loc(k, (-12447.8, 6392.0), (8.2, -0.8)); L, D, T, U = 8.24, 4.45, 7.93, 8.22; wo = dict(frame=0xf4f4f1, sill=0xc3cad0, glass=GLASS)
    sheet(F, (0, 0), (L, 0), (0, -1), G - 0.25, T, T); sheet(F, (0, D), (0, 0), (-1, 0), G - 0.25, U, T, [opening(0.45, 2.1, G + 1.0, G + 2.1, 1, 1, **wo), opening(2.35, 4.0, G + 1.0, G + 2.1, 1, 1, **wo)])
    sheet(F, (0, D), (L, D), (0, 1), G - 0.25, U, U, [opening(0.5, 1.9, G + 1.0, G + 2.1, 1, 1, **wo), opening(2.9, 5.3, G + 1.0, G + 2.05, 3, 1, **wo), opening(6.2, 7.2, G + 0.05, G + 2.1, 1, 1, frame=0x4a4d52, panel=0.45, door=0x5a5f66)])
    sheet(F, (L, 0), (L, D), (1, 0), G - 0.25, T, U, [opening(1.6, 2.8, G + 1.1, G + 2.0, 2, 1, **wo)])
    lid(F, -0.25, L + 0.25, -0.3, D + 0.3, T + 0.03, U + 0.02, 0xc9d6dd, stain=0.04); F.box('metal', 4.0, 4.5, 0.8, 1.3, T, T + 0.3, 0x9aa3ab)
    # its counter to the pit under a flat white roof: helmets on their shelf, a bench, the rules
    a0, a1, b1, H = 2.4, 8.35, D + 2.75, G + 2.35
    F.box('plaster', a0, a1, D + 0.05, b1, H, H + 0.2, 0xeeeeea, skip='b'); F.face('plaster', [(a0, D + 0.05, H), (a1, D + 0.05, H), (a1, b1, H), (a0, b1, H)], 0xc9ccca, (0, 0, -1)); F.box('metal', a0 - 0.03, a1 + 0.03, b1, b1 + 0.03, H - 0.03, H + 0.24, 0xd9b7b0, skip='')
    for a in (a0 + 0.08, (a0 + a1) / 2, a1 - 0.08): F.box('metal', a - 0.05, a + 0.05, b1 - 0.13, b1 - 0.03, G - 0.25, H, 0xd4dadd)
    F.box('wood', 2.6, 6.0, D + 1.7, D + 2.2, G + 0.95, G + 1.0, 0xa98a68, skip=''); F.box('wood', 2.65, 5.95, D + 2.1, D + 2.15, G, G + 0.95, 0xc9b79c); [F.box('wood', a, a + 0.05, D + 1.75, D + 2.1, G, G + 0.95, 0x9c805f) for a in (2.65, 4.3, 5.9)]
    cols = (0xe88a4e, 0xf1f1ee, 0x34363c, 0x8fb4c8, 0xc4493f, 0xf0c95a, 0xb7a0cc)
    for h in (0.55, 1.05, 1.55): F.box('wood', 2.85, 5.35, D + 0.06, D + 0.36, G + h - 0.04, G + h, 0xb99a78, skip='') if h < 1 else None
    for i in range(9):
        a, b, y = 2.75 + i * 0.36, D + 1.9 + 0.05 * math.sin(i * 2.1), G + 1.0; c = cols[(i * 3) % 7]
        turned(F, a, b, [(0.1, y, dim(c, 0.6)), (0.125, y + 0.05, c), (0.135, y + 0.13, c), (0.11, y + 0.21, c), (0.06, y + 0.25, dim(c, 1.05)), (0.0, y + 0.26, c)], 9); F.box('glass', a - 0.09, a + 0.09, b + 0.09, b + 0.135, y + 0.1, y + 0.17, 0x2a2f38)
    F.solid(4.3, D + 1.95, 1.75, 0.3); F.solid(a0 + 0.08, b1 - 0.08, 0.08, 0.08); F.solid(a1 - 0.08, b1 - 0.08, 0.08, 0.08)
    F.box('metal', 7.35, 8.05, D + 0.05, D + 0.09, G + 1.0, G + 1.95, 0xf1f1ee, skip=''); [F.box('metal', 7.42, 7.42 + w, D + 0.085, D + 0.1, G + 1.8 - i * 0.12, G + 1.84 - i * 0.12, 0xc4493f if i == 0 else 0x6d747b, skip='') for i, w in enumerate((0.5, 0.42, 0.55, 0.36, 0.5, 0.45))]
    # ---- the pit's rail along the bent row of tyres: white and dark tubes on posts, the round signs behind it. (It goes 2.6 m
    # further in the photo, up to the parked karts: a car could not get from the yard out onto the track then, as it always could)
    pts = [(-12439.0, 6398.95), (-12437.75, 6400.5)]
    for p, q in zip(pts, pts[1:]):
        X = Loc(k, p, (q[0] - p[0], q[1] - p[1])); l = math.hypot(q[0] - p[0], q[1] - p[1]); g = X.g(l / 2, 0); X.solid(l / 2, 0, l / 2, 0.08)
        for a in (0.04, l / 2, l - 0.04): X.box('metal', a - 0.03, a + 0.03, -0.03, 0.03, g - 0.25, g + 1.05, 0x3a3d45)
        for h, c in ((0.3, 0x3a3d45), (0.62, 0xeceae6), (1.0, 0x3a3d45)): X.box('metal', 0, l, -0.05, -0.02, g + h - 0.07, g + h + 0.07, c, skip='')
    for (x, z), kind in (((-12438.75, 6398.6), 0), ((-12438.0, 6399.55), 1), ((-12437.25, 6400.5), 2)):
        X = Loc(k, (x, z), (0.75, 0.66)); g = X.g(0, 0); tyre(X, 0, 0, g - 0.02, 0.2, 0.28, 14); X.tube('metal', [(0, 0, g), (0, 0, g + 1.75)], 0.025, 0xb9bfc4, 6)
        for s in (-1, 1):
            P = lambda e: (lambda a, y, s=s: (a, s * (0.03 + e), y)); n = (0, s, 0); disc(X, P(0), n, 0, g + 1.75, 0.3, 0xc4493f if kind < 2 else 0x34363c)
            if kind == 0: X.face('metal', [P(0.01)(a, g + 1.75 + h) for a, h in ((-0.2, -0.05), (0.2, -0.05), (0.2, 0.05), (-0.2, 0.05))], 0xf4f4f2, n)
            elif kind == 1: disc(X, P(0.01), n, 0, g + 1.75, 0.22, 0xf4f4f2); letters(X, '10', 0, g + 1.65, 0.2, 0x2a2c33, lambda a, y, s=s: (s * a, s * 0.05, y), n)
            else: disc(X, P(0.01), n, 0, g + 1.75, 0.24, 0xf4f4f2); letters(X, 'P', 0, g + 1.62, 0.27, 0x34363c, lambda a, y, s=s: (s * a, s * 0.05, y), n)
    return k


# ---------------------------------------------------------------- the paintball field: huts of old boards
def planked(F, p, q, y0, tops, col=OLD, opens=(), t=0.022):
    """A wall of upright boards from p to q, each its own width, shade and length; `tops` (y at p, y at q); opens [(s0, s1, y0, y1)]."""
    l = math.hypot(q[0] - p[0], q[1] - p[1]); W = F.sub(*p, (q[0] - p[0]) / l, (q[1] - p[1]) / l); s = 0.0
    while s < l - 0.03:
        w = min(R.uniform(0.13, 0.19), l - s); c = mixed(dim(col, R.uniform(0.84, 1.08)), 0xb8ab98, R.uniform(0, 0.35 if col in (OLD, OLDER) else 0.2)); top = tops[0] + (tops[1] - tops[0]) * (s + w / 2) / l; o = R.uniform(-0.006, 0.006); m = s + w / 2
        bits = [(y0, top - R.uniform(0, 0.05))]
        for s0, s1, a, b in opens:
            if s0 < m < s1: bits = [r for lo, hi in bits for r in ((lo, min(hi, a)), (max(lo, b), hi)) if r[1] - r[0] > 0.03]
        for lo, hi in bits: W.box('wood', s + 0.006, s + w - 0.006, o - t / 2, o + t / 2, lo, hi, lambda a, b, y, c=c: dim(c, 0.72 + 0.28 * min(1, max(0, (y - y0) / 0.5))), skip='b')
        s += w
    for s0, s1, a, b in opens:                                    # (a frame round it)
        for x in (s0, s1): W.box('wood', x - 0.04, x + 0.04, -0.035, 0.035, a, b, OLDER, skip='')
        for y in (a, b):
            if y > y0 + 0.05: W.box('wood', s0 - 0.06, s1 + 0.06, -0.04, 0.04, y - 0.035, y + 0.035, OLDER, skip='')


def lids(F, a0, a1, b0, b1, y0, y1, col, gone=0.06, rafters=True):
    """Roof boards down one slope from (b0, y0) to (b1, y1), some gone, over their rafters."""
    a = a0; d = math.hypot(b1 - b0, y1 - y0); nb, ny = (y0 - y1) / d, abs(b1 - b0) / d; nb = nb if b1 > b0 else -nb
    while a < a1 - 0.04:
        w = min(R.uniform(0.15, 0.22), a1 - a)
        if R.random() > gone:
            c = mixed(dim(col, R.uniform(0.8, 1.12)), 0x8a6a52, R.uniform(0, 0.35)); e = R.uniform(-0.06, 0.04); k = 1 + e / d; p, q = (b0, y0 + 0.03), (b0 + (b1 - b0) * k, y0 + 0.03 + (y1 - y0) * k); m = a + w / 2
            F.bar('wood', (m, *p), (m, *q), w - 0.015, 0.022, c)
        a += w
    if rafters:
        for t in (0.25, 0.8): F.bar('wood', (a0, b0 + (b1 - b0) * t, y0 + (y1 - y0) * t - 0.03), (a1, b0 + (b1 - b0) * t, y0 + (y1 - y0) * t - 0.03), 0.07, 0.07, OLDER)


def shacks():
    k = Kit()
    HUTS = [(-12452.5, 6348.2, 0.2, 4.2, 3.0, 2.3, 3.1), (-12425.8, 6357, 1.3, 4.0, 3.0, 2.2, 2.9), (-12456.5, 6380.5, 1.35, 5.0, 3.2, 2.4, 3.3), (-12442, 6384.2, 0.1, 3.2, 3.0, 2.1, 2.8)]
    for i, (x, z, yaw, l, d, wh, rh) in enumerate(HUTS):
        F = Loc(k, (x, z), (math.cos(yaw), -math.sin(yaw))); A, B = l / 2, d / 2; G = min(F.g(a, b) for a in (-A, A) for b in (-B, B)); y = G - 0.15; to = F.back(-12446 - O[0], 6367 - O[1]); s = 1 if to[1] > 0 else -1       # (its open side to the field)
        for a in (-A, A):
            for b in (-B, B): F.box('wood', a - 0.05, a + 0.05, b - 0.05, b + 0.05, y, G + wh, OLDER)
        planked(F, (-A, -s * B), (A, -s * B), y, (G + wh, G + wh), opens=[(l * 0.35, l * 0.62, G + 1.05, G + 1.6)])
        planked(F, (-A, s * B), (A, s * B), y, (G + wh, G + wh), opens=[(l * 0.12, l * 0.4, G - 0.2, G + 1.9), (l * 0.56, l * 0.86, G + 0.95, G + 1.65)])
        for e in (-1, 1):
            planked(F, (e * A, -B), (e * A, 0), y, (G + wh, G + rh), opens=[(B * 0.4, B * 0.9, G + 1.05, G + 1.55)] if (i + e) % 2 else ()); planked(F, (e * A, 0), (e * A, B), y, (G + rh, G + wh))
        for e in (-1, 1): lids(F, -A - 0.25, A + 0.25, 0, e * (B + 0.3), G + rh, G + wh - (rh - wh) * 0.3 / B, 0x9a8f80, 0.05 + 0.05 * i)
        F.bar('wood', (-A - 0.1, 0, G + rh - 0.02), (A + 0.1, 0, G + rh - 0.02), 0.08, 0.1, OLDER)
    # the lookout: two floors, a gallery, its roof only rafters
    F = Loc(k, (-12435.5, 6347.2), (math.cos(-0.15), -math.sin(-0.15))); A, B = 1.7, 1.6; G = min(F.g(a, b) for a in (-A, A) for b in (-B, B + 1)); y = G - 0.15; m, t = G + 2.3, G + 4.4
    for a in (-A, A):
        for b in (-B, B): F.box('wood', a - 0.06, a + 0.06, b - 0.06, b + 0.06, y, t + 0.1, OLDER)
        F.box('wood', a - 0.05, a + 0.05, B + 0.85, B + 0.95, y, m + 1.0, OLDER)
    pale = 0xc4c1b8
    planked(F, (-A, B), (A, B), y, (m, m), pale, [(0.3, 1.2, G - 0.2, G + 1.95), (1.9, 2.9, G + 0.9, G + 1.6)]); planked(F, (-A, B), (A, B), m, (t, t), pale, [(0.5, 1.3, m, m + 1.75), (2.0, 2.9, m + 0.75, m + 1.5)]); planked(F, (-A, -B), (A, -B), y, (t, t), pale, [(1.2, 2.2, m + 0.8, m + 1.5)])
    for a in (-A, A): planked(F, (a, -B), (a, B), y, (t, t), pale, [(1.0, 2.0, m + 0.75, m + 1.5), (1.1, 1.9, G + 0.9, G + 1.5)])
    for i in range(16): b = -B + i * 0.262; F.box('wood', -A - 0.05, A + 0.05, b, b + 0.24, m - 0.04, m, dim(OLD, R.uniform(0.85, 1.05)), skip='')
    for h in (0.45, 0.95): F.bar('wood', (-A, B + 0.9, m + h), (A, B + 0.9, m + h), 0.03, 0.12, pale); [F.bar('wood', (a, B, m + h), (a, B + 0.9, m + h), 0.03, 0.12, pale) for a in (-A, A)]
    F.bar('wood', (-A, 0, t + 0.62), (A, 0, t + 0.62), 0.07, 0.12, OLDER)
    for a in (-A, -A / 2, 0, A / 2, A): [F.bar('wood', (a, e * (B + 0.15), t), (a, 0, t + 0.6), 0.05, 0.1, OLDER) for e in (-1, 1)]
    for i in range(8): F.bar('wood', (A + 0.22, B - 0.5 + 0.0, G + 0.28 * (i + 0.6)), (A + 0.22, B, G + 0.28 * (i + 0.6)), 0.04, 0.04, OLDER)
    for b in (B - 0.5, B): F.bar('wood', (A + 0.35, b, y), (A + 0.1, b, m + 0.3), 0.05, 0.05, OLDER)
    # ---- the chapel: boards once painted white, a steep roof, a belfry astride it, pointed windows
    F = Loc(k, (-12447, 6364.5), (math.cos(1.05), -math.sin(1.05))); A, B = 3.0, 1.4; G = min(F.g(a, b) for a in (-A, A) for b in (-B, B)); y, e, r = G - 0.15, G + 2.6, G + 4.3; w = 0xe9e6de
    def arch(X, s0, s1, a, b, n=5):
        m = (s0 + s1) / 2; h = s1 - s0; pts = [(s0, a), (s0, b), (m - h * 0.28, b + h * 0.42), (m, b + h * 0.72), (m + h * 0.28, b + h * 0.42), (s1, b), (s1, a)]
        for i in range(1, len(pts) - 1): X.face('glass', [(p, 0.03, q) for p, q in (pts[0], pts[i], pts[i + 1])], 0x2f3540, (0, 1, 0))
        for p, q in zip(pts, pts[1:]): X.bar('wood', (p[0], 0.045, p[1]), (q[0], 0.045, q[1]), 0.05, 0.08, OLDER)
    for s in (-1, 1):
        planked(F, (-A, s * B), (A, s * B), y, (e, e), w); X = F.sub(-s * A, s * B, s, 0)              # (X: along the wall, its b out of it)
        for a in (1.1, 3.0, 4.9): arch(X, a - 0.27, a + 0.27, G + 1.0, G + 1.65)
        lids(F, -A - 0.2, A + 0.2, 0, s * (B + 0.25), r, e - 0.25, 0x8d877e, 0.02)
        for a in (-A, A): planked(F, (a, s * B), (a, 0), y, (e, r), w)
    X = F.sub(-A, -B, 0, 1); arch(X, 0.85, 1.95, G + 0.02, G + 1.75); X.bar('wood', (1.4, 0.03, G), (1.4, 0.03, G + 2.3), 0.05, 0.03, OLDER)
    F.bar('wood', (-A - 0.2, 0, r + 0.04), (A + 0.2, 0, r + 0.04), 0.14, 0.08, OLDER); c, h = -1.75, 0.55
    for b in (-h, h): planked(F, (c - h, b), (c + h, b), r - 0.75, (r + 1.05, r + 1.05), w, [(0.3, 0.8, r + 0.25, r + 0.8)])
    for a in (c - h, c + h): planked(F, (a, -h), (a, h), r - 0.75, (r + 1.05, r + 1.05), w, [(0.3, 0.8, r + 0.25, r + 0.8)])
    F.box('metal', c - 0.4, c + 0.4, -0.4, 0.4, r + 0.2, r + 0.24, 0x4a4d52, skip=''); q = h + 0.18; C = [(c - q, -q), (c + q, -q), (c + q, q), (c - q, q)]
    for i in range(4): a, b = C[i], C[(i + 1) % 4]; F.face('wood', [(*a, r + 1.02), (*b, r + 1.02), (c, 0, r + 2.0)], 0x857d73, ((a[0] + b[0]) / 2 - c, (a[1] + b[1]) / 2, 0.8))
    F.bar('wood', (c, 0, r + 1.9), (c, 0, r + 2.6), 0.05, 0.05, w); F.bar('wood', (c, -0.2, r + 2.4), (c, 0.2, r + 2.4), 0.05, 0.05, w)
    return k


def shelter():
    """The field's own long shelter by the yard: open to it under old grey sheet, a painted strip along its eaves, tables inside."""
    k = Kit(); F = Loc(k, (-12433.6, 6389.8), (10.2, -3.25)); L, D = 10.7, 8.2; G = min(F.g(a, -b) for a in (0, L) for b in (0, D)); y = G - 0.2; f, m, r = G + 2.3, G + 2.75, G + 2.55; M = 3.2          # (b runs back: -0 .. -D)
    for a in (0, L / 3, 2 * L / 3, L): F.box('wood', a - 0.07, a + 0.07, -0.12, 0.02, y, f - 0.05, BROWN); F.box('wood', a - 0.06, a + 0.06, -M - 0.06, -M + 0.06, y, m - 0.08, BROWN); F.bar('wood', (a, 0, f - 0.12), (a, -M, m - 0.12), 0.07, 0.14, BROWN)
    lid(F, -0.3, L + 0.3, -M, 0.45, m, f - 0.07, 0x9ba3a6, pitch=0.24, dep=0.03, trim=0x6c655d, h=0.12, stain=0.45); lid(F, -0.3, L + 0.3, -D - 0.3, -M, r, m, 0x8c9396, pitch=0.24, dep=0.03, trim=0x6c655d, h=0.12, stain=0.5)
    planked(F, (0, -D), (L, -D), y, (r, r), 0x8f8272); planked(F, (L, -D), (L, -M), y, (r, m), 0x8f8272); planked(F, (0, -D), (0, -M), y, (r, m), 0x8f8272, [(1.0, 2.0, G - 0.2, G + 2.0)]); planked(F, (L, -M), (L, 0), y, (m, f), 0x8f8272)
    planked(F, (0, -M), (3.4, -M), y, (m, m), 0xb5a182, [(1.2, 2.6, G + 1.0, G + 2.0)]); planked(F, (5.2, -M), (L, -M), y, (m, m), 0xb5a182, [(0.8, 2.6, G + 1.0, G + 2.0)])
    F.face('wood', [(0, 0, G + 0.03), (L, 0, G + 0.03), (L, -M, G + 0.03), (0, -M, G + 0.03)], 0x7b7268, (0, 0, 1))
    F.box('metal', 0.2, L - 0.2, 0.43, 0.46, f - 0.42, f - 0.1, 0xeef1f0, skip=''); n = (0, 1, 0); P = lambda s, h: (s, 0.475, h); letters(F, 'PAINTBALL', L / 2, f - 0.37, 0.2, 0x5b86a6, P, n)
    for i in range(3):
        for a in (0.5 + i * 0.62, L - 2.1 + i * 0.62): F.face('metal', [P(a, f - 0.4), P(a + 0.2, f - 0.4), P(a + 0.42, f - 0.12), P(a + 0.22, f - 0.12)], 0x9cc3d6, n)
    for a in (2.0, 5.6, 8.6):                                      # (tables with their benches; masks on a rail behind)
        for i in range(4): F.box('wood', a - 0.8, a + 0.8, -1.9 + i * 0.19, -1.73 + i * 0.19, G + 0.72, G + 0.76, dim(0xa9835d, R.uniform(0.9, 1.08)), skip='')
        for b in (-2.3, -0.95): F.box('wood', a - 0.8, a + 0.8, b, b + 0.26, G + 0.42, G + 0.46, dim(0xa9835d, R.uniform(0.88, 1.02)), skip='')
        for x in (a - 0.6, a + 0.6): F.bar('wood', (x, -2.2, G + 0.03), (x, -1.7, G + 0.72), 0.06, 0.1, BROWN); F.bar('wood', (x, -0.8, G + 0.03), (x, -1.3, G + 0.72), 0.06, 0.1, BROWN); F.bar('wood', (x, -2.25, G + 0.4), (x, -0.75, G + 0.4), 0.05, 0.08, BROWN)
    F.bar('wood', (5.6, -M + 0.1, G + 2.15), (L - 0.3, -M + 0.1, G + 2.15), 0.05, 0.09, BROWN)
    for i in range(9): a = 5.8 + i * 0.52; F.box('plaster', a - 0.09, a + 0.09, -M + 0.12, -M + 0.27, G + 1.86, G + 2.1, 0x3b4048, skip=''); F.box('glass', a - 0.075, a + 0.075, -M + 0.27, -M + 0.285, G + 1.97, G + 2.07, (0xe0a860, 0x8fb4c8, 0xe0a860)[i % 3])
    F.box('wood', L - 0.45, L - 0.42, -2.9, -0.5, G + 0.8, G + 2.0, 0x55695f, skip='')
    F.solid(1.6, -D / 2, 1.6, D / 2)                               # (its west end: the map's own block is under the rest)
    return k


# ---------------------------------------------------------------- along the track
def along(pts, step):
    """Points every `step` along a line: (x, z, dx, dz)."""
    out, at = [], 0.0; run = 0.0; seg = [(p, q, math.hypot(q[0] - p[0], q[1] - p[1])) for p, q in zip(pts, pts[1:])]; T = sum(s[2] for s in seg); n = max(1, round(T / step))
    for i in range(n + 1):
        s = T * i / n
        for p, q, l in seg:
            if s <= l + 1e-6: out.append((p[0] + (q[0] - p[0]) * s / l, p[1] + (q[1] - p[1]) * s / l, (q[0] - p[0]) / l, (q[1] - p[1]) / l)); break
            s -= l
    return out


def trackside():
    k = Kit()
    # the painted kerbs: low concrete, a slope up from the tarmac, a flat back, worn paint a metre a colour
    prof = [(-0.1, 0.004), (0.02, 0.03), (0.3, 0.065), (0.46, 0.06), (0.52, -0.05)]
    for run in DATA['KERBS']:
        for j in range(len(run) - 1):
            a, b = run[j], run[j + 1]; c = 0xe9e7e2 if (j >> 1) & 1 else 0xc85a50; X = lambda q, i: (q[0] + q[2] * prof[i][0] - O[0], q[1] + q[3] * prof[i][0] - O[1], ground(q[0] + q[2] * prof[i][0], q[1] + q[3] * prof[i][0]) + prof[i][1])
            for i in range(len(prof) - 1):
                w = R.uniform(0.0, 0.32) if i < 2 else R.uniform(0, 0.12); k.face('concrete', [X(a, i), X(b, i), X(b, i + 1), X(a, i + 1)], mixed(c, 0x8f8c88, w), (-a[2] * 0.2 if i < 3 else a[2], -a[3] * 0.2 if i < 3 else a[3], 1))
    # the barrier between the straights: black and yellow blocks of plastic, bolted end to end, on a painted island's nose
    line = [(-12489.7, 6397.8), (-12487.8, 6399.7), (-12485.6, 6401.6), (-12483.1, 6402.8), (-12480.0, 6403.75), (-12477.5, 6404.25), (-12473.7, 6404.7), (-12470.3, 6404.9)]
    P = along(line, 1.0)
    for i, (p, q) in enumerate(zip(P, P[1:])):
        X = Loc(k, p[:2], (q[0] - p[0], q[1] - p[1])); l = math.hypot(q[0] - p[0], q[1] - p[1]); g = [ground(*p[:2]) - 0.05, ground(*q[:2]) - 0.05]; c = 0x2d2e34 if i & 1 else 0xecc352; S = [(-0.2, 0.0), (-0.2, 0.16), (-0.1, 0.24), (-0.09, 0.5), (0.09, 0.5), (0.1, 0.24), (0.2, 0.16), (0.2, 0.0)]
        for (b0, y0), (b1, y1) in zip(S, S[1:]): X.face('plaster', [(0.01, b0, g[0] + y0), (l - 0.01, b0, g[1] + y0), (l - 0.01, b1, g[1] + y1), (0.01, b1, g[0] + y1)], lambda a, b, y, c=c, y0=min(g): dim(c, 0.72 + 0.28 * min(1, (y - y0) / 0.4)), (0, y0 - y1, abs(b1 - b0)) if b1 <= 0 or (b0, b1) == (-0.09, 0.09) else (0, y0 - y1, abs(b1 - b0)))
        for a, s in ((0.01, -1), (l - 0.01, 1)):
            h = g[0] if s < 0 else g[1]
            for i0 in range(1, len(S) - 1): X.face('plaster', [(a, S[0][0], h + S[0][1]), (a, S[i0][0], h + S[i0][1]), (a, S[i0 + 1][0], h + S[i0 + 1][1])], dim(c, 0.7), (s, 0, 0))
        X.box('metal', -0.05, 0.05, -0.02, 0.02, g[0] + 0.46, g[0] + 0.53, 0x8b929a)
    for p, q in zip(line, line[1:]): X = Loc(k, p, (q[0] - p[0], q[1] - p[1])); l = math.hypot(q[0] - p[0], q[1] - p[1]); X.solid(l / 2, 0, l / 2, 0.16)
    X = Loc(k, (-12469.9, 6404.6), (1, 0.05)); n = 6                  # (the island's nose: a low concrete ramp, red and white, two piles of tyres on it)
    for i in range(n):
        a0, a1 = i * 0.42, (i + 1) * 0.42; c = 0xe9e7e2 if i & 1 else 0xc85a50; w = lambda a: 1.05 - 0.09 * a
        for (b0, y0), (b1, y1) in (((-1, 0.0), (-0.8, 0.12)), ((-0.8, 0.12), (0.8, 0.12)), ((0.8, 0.12), (1, 0.0))): X.face('concrete', [(a, b * w(a), X.g(a, b * w(a)) + (y * (1 - a / 3.4) if y else -0.02)) for a, b, y in ((a0, b0, y0), (a1, b0, y0), (a1, b1, y1), (a0, b1, y1))], mixed(c, 0x8f8c88, R.uniform(0.05, 0.25)), (0, 0.4 * (b0 + b1) / 2, 1))
    # the chequered board on its two legs, both sides, under a red head; braces to weights behind
    p, q = (-12438.6, 6390.2), (-12434.8, 6391.1); X = Loc(k, p, (q[0] - p[0], q[1] - p[1])); l = math.hypot(q[0] - p[0], q[1] - p[1]); g = X.g(l / 2, 0); X.box('metal', 0, l, -0.03, 0.03, g + 0.45, g + 3.35, 0xf1f1ee, skip=''); m = 13; sq = (l - 0.1) / m
    for a in (0.0, l): X.box('metal', a - 0.05, a + 0.05, -0.05, 0.05, X.g(a, 0) - 0.3, g + 3.4, 0x6d7076)
    for h in (0.45, 3.35): X.box('metal', -0.05, l + 0.05, -0.05, 0.05, g + h - 0.04, g + h + 0.04, 0x6d7076, skip='')
    for a in (0.0, l): X.bar('metal', (a, -0.03, g + 2.3), (a, -1.0, g), 0.05, 0.05, 0x6d7076); X.box('concrete', a - 0.25, a + 0.25, -1.25, -0.8, g - 0.1, g + 0.2, 0xa9a59b)
    for s in (-1, 1):
        W = lambda o, s=s: (lambda a, y: (a if s > 0 else l - a, s * (0.032 + o), y)); n = (0, s, 0); chequer(X, W(0.0), n, 0.05, g + 0.5, m, 7, sq); X.face('metal', [W(0.004)(a, y) for a, y in ((0.05, g + 0.5 + 7 * sq + 0.02), (l - 0.05, g + 0.5 + 7 * sq + 0.02), (l - 0.05, g + 3.3), (0.05, g + 3.3))], RED, n)
        letters(X, 'FK KESKUS', l / 2, g + 0.5 + 7 * sq + 0.17, 0.36, 0xffffff, W(0.016), n, 0.15); disc(X, W(0.012), n, l / 2, g + 1.55, 0.62, 0xf1f1ee, 24); disc(X, W(0.022), n, l / 2, g + 1.55, 0.54, RED, 24); letters(X, 'FK', l / 2, g + 1.36, 0.42, 0xffffff, W(0.034), n, 0.2)
    # six banners on the fence by the pit: plain colours, stripes and flags (no lettering), tied at their corners, a little slack
    path = lambda x: 6393.4 + (x + 12760.8) * 0.0977 - 2.96
    for i, (c, e) in enumerate(((0xf0c95a, 0xc4493f), (0xf4f4f1, 0x5a78b0), (0xc4493f, 0xf4f4f1), (0x2b2d34, 0xf4f4f1), (0x5a78b0, 0xf0c95a), (0xf4f4f1, 0xc4493f))):
        x = -12462 - i * 6.5; X = Loc(k, (x, path(x)), (-4, path(x - 4) - path(x))); g = (X.g(0, 0) + X.g(4, 0)) / 2 + 0.25; n = (0, 1, 0); W = lambda o: (lambda a, y: (a, 0.03 * math.sin(a * 1.6 + i) * math.sin(math.pi * (y - g)) + o, y))
        for j in range(8):
            for h in range(2):
                X.face('sheet', [W(0)(j * 0.5 + a, g + h * 0.5 + b) for a, b in ((0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5))], c, n)
        if i == 3: chequer(X, W(0.012), n, 0, g, 16, 4, 0.25)
        elif i & 1: [X.face('metal', [W(0.014)(j * 0.5 + a, g + y) for a, y in ((0, y0), (0.5, y0), (0.5, y0 + 0.14), (0, y0 + 0.14))], e, n) for j in range(8) for y0 in (0.12, 0.74)]
        else: [X.face('metal', [W(0.014)(s0 + a, g + y) for a, y in ((0, 0.25), (0.4, 0.25), (0.4, 0.75), (0, 0.75))], e, n) for s0 in (0.5, 0.9, 2.7, 3.1)]
        for a in (0.03, 3.97): X.box('metal', a - 0.02, a + 0.02, -0.03, 0.0, g - 0.1, g + 1.12, 0x7d858c)
    # the turquoise sheet fence at the field's north-east, and a feather flag on the lawn
    pts = [(-12410.5, 6345.3), (-12403.6, 6341.0), (-12399.0, 6334.6)]
    for p, q in zip(pts, pts[1:]):
        X = Loc(k, p, (q[0] - p[0], q[1] - p[1])); l = math.hypot(q[0] - p[0], q[1] - p[1]); m = max(1, round(l / 2.6)); X.solid(l / 2, 0, l / 2, 0.1)
        for i in range(m):
            a0, a1 = l * i / m, l * (i + 1) / m; g = min(X.g(a0, 0), X.g(a1, 0)); t = g + 2.0
            for s in (1, -1): sheet(X, (a0, 0.02 * s) if s > 0 else (a1, -0.02), (a1, 0.02) if s > 0 else (a0, -0.02), (0, s), g - 0.15, t, t, col=0x9fc6cc if i % 3 else 0x8fb9c6, pitch=0.26, dep=0.025)
            X.box('metal', a0 - 0.04, a0 + 0.04, -0.05, 0.05, g - 0.2, t + 0.06, 0x7d858c)
    X = Loc(k, (-12396.0, 6360.0), (0.9, 0.4)); g = X.g(0, 0); X.tube('metal', bent([(0, 0, g), (0, 0, g + 2.0), (0.03, 0, g + 2.9), (0.3, 0, g + 3.4)], 3), 0.016, 0x9aa0a6, 5); X.lathe('concrete', 0, 0, [(0.22, g - 0.05), (0.2, g + 0.06)], 0x8f8c88, 10)
    Q = [(0.02, g + 0.75), (0.02, g + 2.0), (0.05, g + 2.9), (0.3, g + 3.4), (0.62, g + 3.1), (0.72, g + 2.3), (0.66, g + 1.4), (0.5, g + 0.8)]
    for i in range(1, len(Q) - 1): X.face('sheet', [(a, 0.05 * math.sin(a * 7), y) for a, y in (Q[0], Q[i], Q[i + 1])], 0xeba06a, (0, 1, 0))
    letters(X, 'FK', 0.36, g + 2.2, 0.26, 0xffffff, lambda a, y: (a, 0.05 * math.sin(a * 7) + 0.015, y), (0, 1, 0))
    return k


# ---------------------------------------------------------------- the copies: the tyres and the karts
def pile(n, seed, r=0.325, m=18, low=False, H=0.2, wild=0.012):
    k = Kit(seed=seed); q = random.Random(seed)
    for i in range(n): tyre(k, q.uniform(-wild, wild), q.uniform(-wild, wild), i * H, H, r, m, low)
    return k


def one_kart(fine):
    k = Kit(seed=2); kart(k, 0.0, 1, fine); return k.shade(0.6, 26, 0.8, ground=0.0)


if __name__ == '__main__':
    only = sys.argv[1:]; K = {}
    for name, f in dict(longhouse=longhouse, garage=garage, hut=hut, shacks=shacks, shelter=shelter, trackside=trackside).items():
        if only and name not in only: continue
        k = K[name] = f(); k.y0 = 0.0
        for q in k.f: q.p = [(a, b - 5.0, c) for a, b, c in q.p]
        gr = [Kit(5.0)]                                              # (the ground under it, a mat 1 m a square, so things meet it in shade)
        xs, zs = [p[0] for q in k.f for p in q.p], [p[2] for q in k.f for p in q.p]; h = {}
        def at(i, j): return h.setdefault((i, j), ground(i + O[0], j + O[1]))
        for i in range(int(min(xs)) - 2, int(max(xs)) + 3):
            for j in range(int(min(zs)) - 2, int(max(zs)) + 3): gr[0].face('concrete', [(i, j, at(i, j)), (i + 1, j, at(i + 1, j)), (i + 1, j + 1, at(i + 1, j + 1)), (i, j + 1, at(i, j + 1))], 0xffffff, (0, 0, 1))
        k.shade(1.4, 26, 0.82, others=gr); print(name, sum(len(q.p) - 2 for q in k.f), 'triangles', flush=True)
    T = dict(pile2=pile(2, 1), pile1=pile(1, 2), stack4=pile(4, 3, 0.32, 14, True, 0.205, 0.03), stack5=pile(5, 4, 0.32, 14, True, 0.205, 0.035), stack6=pile(6, 5, 0.32, 14, True, 0.205, 0.04), kart=one_kart(1))
    for n, k in T.items(): print(n, sum(len(q.p) - 2 for q in k.f), 'triangles')
    if not only:
        for h in ((501, -12408, 6410.6), (486, -12446, 6418.2), (511, -12443.5, 6393.7), (501, -12426.5, 6384)): PL.house(*h, WHITE, hide=True)
        PL.save(K); PL.save(T, 'fkthings')
        with open(os.path.join(ROOT, 'src', 'world', 'tln', 'fkplan.json'), 'w') as fh: fh.write('{"solids": [\n' + ',\n'.join(' ' + json.dumps(s) for s in PLAN) + '\n]}\n')
