"""The seaplane harbour's ships and quay in Blender: the steam icebreaker Suur Toll (1914) at the quay, the five navy, border
guard and fishing ships on land, and what stands between them (Martin, 22 Dec 2026: "go over all the POI points and all what has
been created by hand previously"). The hangar itself is lennusadam.py.

Where each ship lies, its deck's edge, the decks' and houses' heights, the funnels and the masts are read off the Land Board's low
laser flights of 2022 and 2023; colours and the rest from street photos and the slanted air photos of May 2024 (none in the repo).

  <python with bpy> tools/tln/blender/harbour.py      # public/data/tln/bake/harbour.bin, src/world/tln/harbourplan.json

Frame: the map's own axes, x east and z south, less each kit's middle; heights the map's own. A ship is built in its own frame
first: a metres from her stern to the bow, b metres to starboard.
"""
import json
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from mapdata import ground
from parts import Kit, ROOT, dim, mixed, normal_of, write

parts.hold(0.6)
BLACK, DARK, WHITE, CREAM, RED, WOOD = 0x2a2b31, 0x3a3d45, 0xeeefea, 0xf0dfae, 0xb95a4c, 0x9a6a45
GLASS, STEEL, YELLOW, ROPE, RUST = 0x3b4656, 0x8b95a0, 0xf0c95a, 0x7fcbb8, 0x9a5a48
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
MID = {'toll': (-6103, 1200), 'yard': (-6222, 1230)}
PLAN = {'solids': []}


def table(Q):
    def f(x):
        if x <= Q[0][0]: return Q[0][1]
        for (a, ya), (b, yb) in zip(Q, Q[1:]):
            if x <= b: return ya + (yb - ya) * (x - a) / (b - a)
        return Q[-1][1]
    return f


def noise(u, v, k, seed=0):
    u, v = u / k + seed * 17.3, v / k - seed * 9.1; i, j = math.floor(u), math.floor(v); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    h = lambda a, b: (math.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453) % 1.0
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


class Loc(Kit):
    """A frame of its own that draws into another kit: a along `f`, b to the right of it, from `o` (both on the map)."""
    def __init__(self, k, o, f=(1, 0), mid=(0, 0)):
        super().__init__(0.0, seed=5); self.f = k.f; self.o = (o[0] - mid[0], o[1] - mid[1]); l = math.hypot(*f); self.d = (f[0] / l, f[1] / l); self.w = o
    def T(self, p): (x, z), (c, s) = self.o, self.d; return (x + c * p[0] - s * p[1], z + s * p[0] + c * p[1], p[2])
    def N(self, n): c, s = self.d; return (c * n[0] - s * n[1], s * n[0] + c * n[1], n[2])
    def back(self, u, v): (x, z), (c, s) = self.o, self.d; u, v = u - x, v - z; return (u * c + v * s, v * c - u * s)
    def at(self, a, b): c, s = self.d; return (self.w[0] + c * a - s * b, self.w[1] + s * a + c * b)
    def face(self, part, pts, col, out, lit=False, uv=None):
        super().face(part, [self.T(p) for p in pts], (lambda u, v, y: col(*self.back(u, v), y)) if callable(col) else col, self.N(out), lit, uv)
    def _smooth(self, part, pts, nors, cols): super()._smooth(part, [self.T(p) for p in pts], [self.N(n) for n in nors], cols)


KIT = {n + e: Kit(0.0, seed=5) for n in MID for e in ('', '_fine')}


def solid(S, a, b, ha, hb, top):
    x, z = S.at(a, b); PLAN['solids'].append([round(x, 2), round(z, 2), round(math.atan2(-S.d[1], S.d[0]), 4), round(ha, 2), round(hb, 2), round(top, 2)])


# ---------------------------------------------------------------- what ships are made of
class Hull:
    """A ship's side from her keel to the edge: half her breadth hb(a), the edge's height top(a), the keel's keel(a); how full
    she is full(a) (1 a plain V, 3 a bilge that turns hard); rake: how far the bow and the stern draw in under the edge."""
    def __init__(self, S, F, L, hb, deck, lip, keel, full, rake=(3, 1.5), bend=0.3):
        self.S, self.F, self.L, self.hb, self.deck, self.lip, self.keel, self.full, self.rake, self.bend = S, F, L, hb, deck, lip, keel, full, rake, bend
        self.top = lambda a: deck(a) + lip(a)
    def pos(self, a, y, side=1, off=0.0):
        k, t = self.keel(a), self.top(a); q = max(0.0, min(1.0, (y - k) / (t - k))); w = self.hb(a) * (1 - (1 - q) ** self.full(a)); e = self.bend * self.L
        fore, aft = max(0, (a - (self.L - e)) / e), max(0, (e - a) / e)
        return (a - self.rake[0] * fore ** 1.7 * (1 - q) + self.rake[1] * aft ** 1.7 * (1 - q), side * (w + off), max(y, k))
    def nor(self, a, y, side):
        e = 0.08; a0, a1 = max(0, a - e), min(self.L, a + e); y0, y1 = y - e, min(self.top(a), y + e); y0 = max(self.keel(a) + 0.02, y0); y1 = max(y1, y0 + 0.03)
        p, q = self.pos(a0, y, side), self.pos(a1, y, side); r, s = self.pos(a, y0, side), self.pos(a, y1, side)
        u, v = [j - i for i, j in zip(p, q)], [j - i for i, j in zip(r, s)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); l = math.sqrt(sum(i * i for i in n)) or 1
        g = 1 if n[1] * side >= 0 else -1; return tuple(g * i / l for i in n)
    def draw(self, bands, n=34, transom=True, col=None):
        """bands: [(from, up to, colour, rows)], None the edge."""
        S = self.S; A = [self.L * (0.5 - 0.5 * math.cos(math.pi * i / n)) * 0.45 + self.L * i / n * 0.55 for i in range(n + 1)]; A[-1] = self.L - 0.02
        for side in (-1, 1):
            for a, b in zip(A, A[1:]):
                for lo, hi, c, rows in bands:
                    lv = lambda x, j: lo + ((self.top(x) if hi is None else min(hi, self.top(x))) - lo) * j / rows
                    for j in range(rows):
                        P = [(a, lv(a, j)), (b, lv(b, j)), (b, lv(b, j + 1)), (a, lv(a, j + 1))]; pts = [self.pos(x, y, side) for x, y in P]
                        if max(abs(pts[0][2] - pts[3][2]), abs(pts[1][2] - pts[2][2])) < 1e-4: continue
                        f = col or (lambda x, z, y, c: dim(c, 0.95 + 0.1 * noise(x, y * 2.2, 2.6, 4)))
                        S._smooth('metal', pts, [self.nor(x, y, side) for x, y in P], [parts.soft(f(p[0], p[1], p[2], c)) for p in pts])
            # inside the edge: the bulwark's other face, its cap
            for a, b in zip(A, A[1:]):
                ia, ib = max(0, self.hb(a) - 0.09) * side, max(0, self.hb(b) - 0.09) * side; oa, ob = self.hb(a) * side, self.hb(b) * side; c = self.inner
                S.face('metal', [(a, ia, self.deck(a)), (b, ib, self.deck(b)), (b, ib, self.top(b)), (a, ia, self.top(a))], c, (0, -side, 0))
                S.face('metal', [(a, ia, self.top(a)), (b, ib, self.top(b)), (b, ob, self.top(b)), (a, oa, self.top(a))], dim(c, 1.02), (0, 0, 1))
        for a, b in zip(A, A[1:]):                           # her deck
            S.face('metal', [(a, -self.hb(a), self.deck(a)), (b, -self.hb(b), self.deck(b)), (b, self.hb(b), self.deck(b)), (a, self.hb(a), self.deck(a))], lambda x, z, y: dim(self.floor, 0.92 + 0.13 * noise(x, z, 2.1, 6)), (0, 0, 1))
        if transom and self.hb(0) > 0.3:
            for lo, hi, c, rows in bands:
                hi = self.top(0) if hi is None else hi
                for j in range(rows):
                    y0, y1 = lo + (hi - lo) * j / rows, lo + (hi - lo) * (j + 1) / rows
                    if y1 <= self.keel(0): continue
                    p, q = self.pos(0, y0), self.pos(0, y1); S.face('metal', [(p[0], -p[1], p[2]), (p[0], p[1], p[2]), (q[0], q[1], q[2]), (q[0], -q[1], q[2])], c, (-1, 0, -0.2))
        return self
    inner, floor = 0x9aa3ab, 0x9aa3ab

    def rail(self, a0, a1, sides=(-1, 1), h=1.0, col=STEEL, top=None, step=1.7, rows=3, inset=0.16, y=None):
        n = max(1, round((a1 - a0) / step)); Y = y or self.top
        for side in sides:
            P = [(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; Q = [(a, side * max(0.02, self.hb(a) - inset), Y(a)) for a in P]
            for p in Q: self.F.bar('metal', p, (p[0], p[1], p[2] + h), 0.045, 0.045, col, 'az')
            for p, q in zip(Q, Q[1:]):
                for r in range(1, rows + 1):
                    k = h * r / rows; last = r == rows
                    self.F.bar('wood' if last and top else 'metal', (*p[:2], p[2] + k), (*q[:2], q[2] + k), 0.09 if last and top else 0.03, 0.06 if last and top else 0.03, top if last and top else col, 'az')
    def words(self, body, a, y, h, col, side=1, part='metal', off=0.03):
        """Letters painted on her side, their middle at a, their foot at y."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = h / 0.73; cu.align_x = 'CENTER'; cu.resolution_u = 2; cu.font = bpy.data.fonts.load(BOLD, check_existing=True)
        ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
        for poly in me.polygons:
            V = [me.vertices[i].co for i in poly.vertices]
            pts = [self.pos(a + side * p.x, y + p.y, side, off) for p in V]; n = self.nor(a, y + h / 2, side)
            for i in range(1, len(pts) - 1): self.F.face(part, [pts[0], pts[i], pts[i + 1]], col, n)
        ev.to_mesh_clear(); bpy.data.objects.remove(ob)
    def band(self, a, w, y0, lean, col, rows=5):
        """A slanted stripe on both sides: from a, w wide, up from y0 to the edge, leaning by `lean` a metre."""
        for sd in (-1, 1):
            for i in range(rows):
                for j in range(max(1, round(w))):
                    P = []
                    for t, u in ((i, 0), (i, 1), (i + 1, 1), (i + 1, 0)): e = a + w * (j + u) / max(1, round(w)); y = y0 + (self.top(e) - 0.1 - y0) * t / rows; P.append(self.pos(e + (y - y0) * -lean, y, sd, 0.025))
                    self.S.face('metal', P, col, self.nor(a + w / 2, y0 + (self.top(a) - y0) * (i + 0.5) / rows, sd))
    def ports(self, a0, a1, step, y, r=0.17, sides=(-1, 1), rim=None):
        n = round((a1 - a0) / step)
        for side in sides:
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n; o = self.nor(a, y, side)
                for q, c, part, off in ((r * 1.4, rim, 'metal', 0.012), (r, 0x1b1f28, 'metal', 0.025)):
                    if c is None: continue
                    P = [self.pos(a + q * math.cos(k * math.pi / 4), y + q * math.sin(k * math.pi / 4), side, off) for k in range(8)]
                    for k in range(1, 7, 2): self.F.face(part, [P[0], P[k], P[k + 1], P[k + 2]] if k < 6 else [P[0], P[k], P[k + 1]], c, o)


def prism(k, low, high, y0, y1, col, roof=None, part='metal', skip=''):
    """Walls between two outlines [(a, b)...] of as many corners, the lower at y0 and the upper at y1, and its roof."""
    m = (sum(p[0] for p in low) / len(low), sum(p[1] for p in low) / len(low)); n = len(low)
    for i in range(n):
        p, q, r, s = low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]; o = (q[1] - p[1], p[0] - q[0]); g = 1 if o[0] * ((p[0] + q[0]) / 2 - m[0]) + o[1] * ((p[1] + q[1]) / 2 - m[1]) > 0 else -1
        k.face(part, [(*p, y0), (*q, y0), (*r, y1), (*s, y1)], (lambda u, v, y: dim(col, 0.93 + 0.1 * noise(u + v, y, 1.7, 8))) if not callable(col) else col, (o[0] * g, o[1] * g, 0.02))
    if 't' not in skip:
        for i in range(1, n - 1, 2): k.face(part, [(*high[0], y1), (*high[i], y1), (*high[i + 1], y1)] + ([(*high[i + 2], y1)] if i + 2 < n else []), roof or dim(col, 0.96), (0, 0, 1))


def house(k, a0, a1, w, y0, y1, col, roof=None, front=0.0, cut=0.0, lean=0.0, b=0.0, part='metal'):
    """A deck house: its front corners cut off by `cut`, narrower there by `front`, its walls leaning in by `lean`."""
    f = lambda e: [(a0 + e, b - w / 2 + e), (a1 - cut - e, b - w / 2 + e + front * 0.3), (a1 - e, b - w / 2 + cut + front + e), (a1 - e, b + w / 2 - cut - front - e), (a1 - cut - e, b + w / 2 - e - front * 0.3), (a0 + e, b + w / 2 - e)] if cut else \
        [(a0 + e, b - w / 2 + e), (a1 - e, b - w / 2 + front + e), (a1 - e, b + w / 2 - front - e), (a0 + e, b + w / 2 - e)]
    prism(k, f(0), f(lean), y0, y1, col, roof, part); return f(0), f(lean)


def panes(k, p, q, y0, y1, n, gap=0.12, off=0.03, col=GLASS, part='glass', rim=None):
    """n panes along the wall from p to q ((a, b) each, the outside on the right of the way), a little proud of it."""
    l = math.hypot(q[0] - p[0], q[1] - p[1]); d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); o = (-d[1], d[0]); w = (l - gap * (n + 1)) / n
    for i in range(n):
        s = gap + i * (w + gap); A = lambda t, y, e=off: (p[0] + d[0] * t + o[0] * e, p[1] + d[1] * t + o[1] * e, y)
        if rim is not None: k.face('metal', [A(s - 0.06, y0 - 0.06, off * 0.5), A(s + w + 0.06, y0 - 0.06, off * 0.5), A(s + w + 0.06, y1 + 0.06, off * 0.5), A(s - 0.06, y1 + 0.06, off * 0.5)], rim, (*o, 0))
        k.face(part, [A(s, y0), A(s + w, y0), A(s + w, y1), A(s, y1)], dim(col, 0.9 + 0.25 * ((i * 3) % 4) / 4), (*o, 0))


def round_house(a, r, b=0.0, n=9, to=math.pi / 2):
    """An outline's round front: from port to starboard round (a, b)."""
    return [(a + r * math.cos(-to + 2 * to * i / n), b + r * math.sin(-to + 2 * to * i / n)) for i in range(n + 1)]


def turned(k, part, b, y, prof, col, n=12):
    """A body turned round a line along the ship at (b, y): prof [(a, radius)...]."""
    for (a0, r0), (a1, r1) in zip(prof, prof[1:]):
        l = math.hypot(a1 - a0, r1 - r0) or 1; na, nr = -(r1 - r0) / l, (a1 - a0) / l
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; P = lambda a, r, t: (a, b + r * math.cos(t), y + r * math.sin(t)); m = lambda t: (na, nr * math.cos(t), nr * math.sin(t))
            pts = [P(a0, r0, t0), P(a1, r1, t0), P(a1, r1, t1), P(a0, r0, t1)]
            k._smooth(part, pts, [m(t0), m(t0), m(t1), m(t1)], [parts.soft(dim(col, 0.9 + 0.16 * noise(q[0] * 0.8, q[2] + q[1], 0.9, 17))) for q in pts])


def dome(a, r, way, n=3): return [(a + way * r * 0.55 * math.sin(math.pi / 2 * i / n), r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]


def vent(k, a, b, y, h, r, col, mouth=RED, way=(1, 0)):
    """A ship's ventilator: a pipe with a cowl that looks forward."""
    k.lathe('metal', a, b, [(r * 1.25, y), (r, y + 0.1), (r, y + h)], col, 9, False); d = way
    k.tube('metal', [(a, b, y + h - 0.02), (a + d[0] * r * 0.4, b + d[1] * r * 0.4, y + h + r * 0.9), (a + d[0] * r * 1.5, b + d[1] * r * 1.5, y + h + r * 1.3)], r * 1.3, col, 9)
    c = (a + d[0] * r * 1.52, b + d[1] * r * 1.52, y + h + r * 1.3); s = (-d[1], d[0]); q = [(c[0] + s[0] * r * 1.28 * math.cos(i * math.pi / 4), c[1] + s[1] * r * 1.28 * math.cos(i * math.pi / 4), c[2] + r * 1.28 * math.sin(i * math.pi / 4)) for i in range(8)]
    for i in (1, 3, 5): k.face('metal', [q[0], q[i], q[i + 1], q[(i + 2) % 8]] if i < 5 else [q[0], q[5], q[6], q[7]], mouth, (*d, 0))


def pole(k, p, q, r0, r1, col, n=7, cuts=()):
    """A mast from p to q, tapering, painted by height: cuts [(up to which part, colour)...]."""
    C = cuts or [(1, col)]; t0 = 0
    for t1, c in C:
        m = max(1, round((t1 - t0) * 3))
        for i in range(m):
            a, b = t0 + (t1 - t0) * i / m, t0 + (t1 - t0) * (i + 1) / m; X = lambda t: tuple(x + (y - x) * t for x, y in zip(p, q))
            k.tube('metal', [X(a), X(b)], r0 + (r1 - r0) * (a + b) / 2, c, n)
        t0 = t1


def wire(k, p, q, sag=0.0, r=0.022, col=DARK, n=1, part='metal'):
    P = [tuple(x + (y - x) * i / n for x, y in zip(p, q)) for i in range(n + 1)]; P = [(a, b, y - sag * 4 * (i / n) * (1 - i / n)) for i, (a, b, y) in enumerate(P)]
    for a, b in zip(P, P[1:]): k.bar(part, a, b, r * 2, r * 2, col, 'az')


def ring(k, a, b, y, r, way, col=0xe98a5c, t=0.055):
    """A lifebuoy hung up to face `way`."""
    s = (-way[1], way[0]); P = [(a + s[0] * r * math.cos(q), b + s[1] * r * math.cos(q), y + r * math.sin(q)) for q in (2 * math.pi * i / 10 for i in range(11))]
    for i, (p, q) in enumerate(zip(P, P[1:])): k.bar('sheet', p, q, t * 1.6, t * 2, WHITE if i % 5 == 0 else col, 'az')


def blocks(S, H, places, g, w=1.3):
    """The timber she stands on: stacks under the keel, props at the bilge."""
    for a in places:
        y = H.keel(a) + 0.05
        for i in range(max(1, round((y - g) / 0.3))):
            y0 = g - 0.1 + (y - g + 0.1) * i / max(1, round((y - g) / 0.3)); y1 = g - 0.1 + (y - g + 0.1) * (i + 1) / max(1, round((y - g) / 0.3)) - 0.02
            S.box('wood', a - (0.55 if i % 2 else 0.7), a + (0.55 if i % 2 else 0.7), -(w if i % 2 else 0.9), w if i % 2 else 0.9, y0, y1, dim(0x6a5a4e, 0.85 + 0.2 * ((i * 5 + round(a)) % 4) / 4), '')
        for side in (-1, 1):
            b = H.hb(a) * 0.72; p = H.pos(a, H.keel(a) + (H.top(a) - H.keel(a)) * 0.28, side); S.bar('metal', (a, side * (b + 0.35), g - 0.1), (a, p[1], p[2] + 0.1), 0.2, 0.2, DARK, 'az')


# ---------------------------------------------------------------- the icebreaker
def toll():
    mid = MID['toll']; o, f = (-6141.27, 1179.98), (0.9993, 0.0373); S, F = Loc(KIT['toll'], o, f, mid), Loc(KIT['toll_fine'], o, f, mid); L = 75.3
    hb = table([(0, 0.7), (0.35, 1.9), (1, 2.75), (2, 3.45), (3, 4.0), (5.5, 5.2), (8, 6.1), (10.5, 6.75), (13, 7.25), (15.5, 7.6), (18, 7.95), (20.5, 8.12), (25.5, 8.35), (30.5, 8.45), (40.5, 8.47), (45.5, 8.4), (50.5, 8.25), (53, 8.05), (55.5, 7.85), (58, 7.5),
                (60.5, 7.1), (63, 6.6), (65.5, 5.85), (68, 4.95), (70.5, 3.65), (72.5, 2.2), (74, 1.05), (75.3, 0.12)])
    deck = table([(0, 4.62), (10, 4.28), (18, 4.15), (36, 4.22), (50, 4.6), (60, 4.92), (68, 5.32), (75.3, 5.78)])
    H = Hull(S, F, L, hb, deck, lambda a: 0.14, lambda a: -3.0 + 3.2 * max(0, (a - 62) / 13.3) ** 2 + 2.6 * max(0, (9 - a) / 9) ** 2, lambda a: 3.4 - 1.6 * max(0, (a - 45) / 30) - 1.0 * max(0, (16 - a) / 16), rake=(5.5, 4.5), bend=0.3)
    H.floor, H.inner = 0xc4695a, RED
    side = lambda x, z, y, c: dim(c, 0.9 + 0.22 * noise(x, y * 0.5, 2.4, 3) - (0.1 if int(x / 1.9) % 2 else 0) * (y > 0.5))
    H.draw([(-1.2, 0.0, 0xa8544c, 1), (0.0, 0.62, 0xb7655c, 1), (0.62, None, BLACK, 4)], n=44, col=side)
    for y in (1.7, 2.9):                                     # the plates' laps along her side
        for sd in (-1, 1):
            for i in range(36):
                a, b = 2 + 71 * i / 36, 2 + 71 * (i + 1) / 36; F.face('metal', [H.pos(a, y - 0.03, sd, 0.02), H.pos(b, y - 0.03, sd, 0.02), H.pos(b, y + 0.03, sd, 0.02), H.pos(a, y + 0.03, sd, 0.02)], 0x44464e, H.nor(a, y, sd))
    H.ports(14, 62, 2.4, 3.55, rim=0x55585f); H.ports(12, 60, 4.0, 2.3, 0.15, rim=0x55585f)
    H.words('SUUR TÕLL', 36.6, 2.12, 0.98, WHITE); H.words('SUUR TÕLL', 36.6, 2.12, 0.98, WHITE, -1)
    H.rail(1.2, 74.2, col=CREAM, top=0xc98a55, h=1.05, step=1.8)
    # the after boat deck on its posts
    a0, a1, y = 19.3, 29.6, 6.32; w = lambda a: hb(a) - 0.12
    n = 6
    for i in range(n):
        p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        for yy, up in ((y + 0.2, 1), (y, -1)): S.face('metal', [(p, -w(p), yy), (q, -w(q), yy), (q, w(q), yy), (p, w(p), yy)], (lambda x, z, h: dim(0xc0584a, 0.93 + 0.12 * noise(x, z, 1.9, 9))) if up > 0 else dim(CREAM, 0.72), (0, 0, up))
        for sd in (-1, 1): S.face('metal', [(p, sd * w(p), y - 0.22), (q, sd * w(q), y - 0.22), (q, sd * w(q), y + 0.32), (p, sd * w(p), y + 0.32)], CREAM, (0, sd, 0))
    for a in (a0, a1): S.face('metal', [(a, -w(a), y - 0.22), (a, w(a), y - 0.22), (a, w(a), y + 0.32), (a, -w(a), y + 0.32)], CREAM, (-1 if a == a0 else 1, 0, 0))
    for i in range(6):
        a = a0 + 0.2 + (a1 - a0 - 0.4) * i / 5
        for sd in (-1, 1): S.bar('metal', (a, sd * (w(a) - 0.12), deck(a)), (a, sd * (w(a) - 0.12), y - 0.2), 0.16, 0.16, CREAM, 'az'); S.box('metal', a - 0.24, a + 0.24, sd * (w(a) - 0.3), sd * (w(a) + 0.02), deck(a) + 0.1, deck(a) + 0.4, CREAM)
    H.rail(a0, a1, h=1.0, col=CREAM, top=0xc98a55, inset=0.2, y=lambda a: y + 0.2, step=1.6)
    for a in (a0, a1): F.bar('wood', (a, -w(a) + 0.2, y + 1.2), (a, w(a) - 0.2, y + 1.2), 0.09, 0.06, 0xc98a55, 'az'); [F.bar('metal', (a, b, y + 0.2), (a, b, y + 1.2), 0.045, 0.045, CREAM, 'az') for b in (-6, -4.2, -2.4, 2.4, 4.2, 6)]; F.bar('metal', (a, -w(a) + 0.2, y + 0.75), (a, w(a) - 0.2, y + 0.75), 0.03, 0.03, CREAM, 'az')
    house(S, a0 + 1.4, a1 - 0.2, 7.4, deck(24), y, dim(CREAM, 0.94))       # (the saloon under it)
    for sd in (-1, 1): panes(F, *([(a0 + 2, 3.7), (a1 - 1, 3.7)][::1] if sd > 0 else [(a1 - 1, -3.7), (a0 + 2, -3.7)]), 5.1, 5.75, 6, 0.6, rim=0xc9b27e)
    # on it: the skylights with their round panes, the cabin before the funnel, the boat, ventilators
    def skylight(a, b, l, w, y, h, rows, rim=CREAM):
        prism(S, [(a - l / 2, b - w / 2), (a + l / 2, b - w / 2), (a + l / 2, b + w / 2), (a - l / 2, b + w / 2)], [(a - l / 2 + 0.1, b - w * 0.12), (a + l / 2 - 0.1, b - w * 0.12), (a + l / 2 - 0.1, b + w * 0.12), (a - l / 2 + 0.1, b + w * 0.12)], y + h * 0.45, y + h, rim); S.box('metal', a - l / 2, a + l / 2, b - w / 2, b + w / 2, y, y + h * 0.45, rim, 'bt')
        for sd in (-1, 1):
            for i in range(rows):
                p = (a - l / 2 + l * (i + 0.5) / rows, b + sd * w * 0.31, y + h * 0.725); m = (0, sd * h * 0.55, w * 0.38); q = math.hypot(m[1], m[2]); m = (0, m[1] / q, m[2] / q); t = (0, -m[2] * sd, m[1] * sd)
                P = [tuple(p[j] + m[j] * 0.03 + (0.19 * math.cos(e) if j == 0 else 0) + t[j] * 0.19 * math.sin(e) for j in range(3)) for e in (math.pi * z / 3 for z in range(6))]
                F.face('glass', P[:4], GLASS, m); F.face('glass', [P[0], P[3], P[4], P[5]], GLASS, m)
    skylight(23, 0.3, 5.2, 1.9, y + 0.2, 1.0, 7)
    house(S, 26.2, 30.6, 3.3, y - 1.6, 8.85, CREAM, 0xe2d2a4, b=-0.4)
    for sd in (-1, 1):
        for a in (27.2, 28.6, 29.8): ring(F, a, -0.4 + sd * 1.68, 7.9, 0.2, (0, sd), 0xb79a5c, 0.03); F.lathe('glass', a, -0.4 + sd * 1.66, [(0.01, 7.9)], GLASS)
    for a, b in ((19.9, 2.2), (25.7, 1.7), (19.9, -2.2), (26, -3.0)): vent(S, a, b, y + 0.2, 1.1, 0.24, CREAM)
    B = Hull(Loc(KIT['toll'], S.at(20.6, -4.2), f, mid), Loc(KIT['toll_fine'], S.at(20.6, -4.2), f, mid), 6.6, table([(0, 0.15), (1, 0.75), (3.3, 0.95), (5.6, 0.75), (6.6, 0.05)]), table([(0, 7.2), (3.3, 7.05), (6.6, 7.2)]), lambda a: 0.35, lambda a: 6.75, lambda a: 2.0, rake=(0.5, 0.5))
    B.inner, B.floor = 0xc9a26c, 0xa9824f; B.draw([(6.75, 7.2, WHITE, 1), (7.2, None, 0xe9e3d4, 1)], n=9)
    for a in (1.2, 2.6, 4.0, 5.3): B.S.box('wood', a - 0.12, a + 0.12, -0.8, 0.8, 7.35, 7.4, 0xc9a26c, '')
    # the two funnels, leaning aft, on their casings
    for base, top in ((32.4, 31.25), (45.45, 44.3)):
        yb = 4.2; b = -0.35; r = 1.86
        house(S, base - 3.2, base + 3.6, 4.4, yb, 5.5, CREAM, 0x5a5c62, b=b)
        X = lambda h: base + (top - base) * (h - yb) / (15.8 - yb); m = 18
        for y0, y1, r0, r1, c in ((yb, 8, r * 1.02, r, CREAM), (8, 13.55, r, r, CREAM), (13.55, 13.72, r * 1.05, r * 1.05, BLACK), (13.72, 15.35, r * 1.01, r * 1.01, BLACK), (15.35, 15.5, r * 1.01, r * 1.12, BLACK), (15.5, 15.82, r * 1.12, r * 1.12, BLACK)):
            for i in range(m):
                p, q = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m; P = lambda e, y_, rr: (X(y_) + rr * math.cos(e), b + rr * math.sin(e), y_)
                cc = [parts.soft(dim(c, 0.93 + 0.12 * noise(e * 1.6, h * 0.5, 1.0, 12))) for e, h in ((p, y0), (q, y0), (q, y1), (p, y1))]
                S._smooth('metal', [P(p, y0, r0), P(q, y0, r0), P(q, y1, r1), P(p, y1, r1)], [(math.cos(e), math.sin(e), 0.05) for e in (p, q, q, p)], cc)
        tp = [(X(15.8) + r * 1.12 * math.cos(2 * math.pi * i / m), b + r * 1.12 * math.sin(2 * math.pi * i / m), 15.8) for i in range(m)]
        for i in range(1, m - 1): S.face('metal', [tp[0], tp[i], tp[i + 1]], 0x4a4d55, (0, 0, 1))
        S.lathe('metal', X(15.8) + 0.2, b, [(0.95, 15.8), (0.95, 16.0), (0.02, 16.05)], 0x3a3c42, 10, False)
        F.tube('metal', [(X(5.6) + r + 0.12, b + 0.9, 5.6), (X(15) + r + 0.1, b + 0.9, 15)], 0.09, CREAM, 6)          # (steam pipe, ladder)
        for i in range(22): h = 5.8 + i * 0.44; F.bar('metal', (X(h) - r - 0.16, b - 0.2, h), (X(h) - r - 0.16, b + 0.2, h), 0.03, 0.03, DARK, 'az')
        for e in (-0.2, 0.2): F.bar('metal', (X(5.6) - r - 0.16, b + e, 5.6), (X(15.4) - r - 0.16, b + e, 15.4), 0.03, 0.03, DARK, 'az')
    vent(S, 34.6, 2.35, 5.4, 2.3, 0.42, CREAM); vent(S, 35.6, 3.1, 4.3, 1.9, 0.25, CREAM); vent(S, 34.6, -3.0, 5.4, 2.3, 0.42, CREAM); vent(S, 48.8, 2.6, 5.4, 2.6, 0.5, CREAM); vent(S, 48.8, -3.2, 5.4, 2.6, 0.5, CREAM)
    skylight(38.6, -0.3, 2.3, 1.7, 4.25, 1.0, 3)
    # the bridge: a cream house with wood over it, two walks right across the ship, a glass hut at each end
    W, WD = 0x8a5a3c, 0x6d4630
    house(S, 48.9, 54.2, 6.0, 4.5, 6.9, CREAM, CREAM, cut=0.6); house(S, 49.4, 53.4, 4.6, 6.9, 9.1, CREAM, 0xa98a64)
    for sd in (-1, 1): panes(F, *((49.8, 2.3), (53, 2.3)) if sd > 0 else ((53, -2.3), (49.8, -2.3)), 7.7, 8.6, 3, 0.3, rim=W); panes(F, *((49.6, 3.0), (53.2, 3.0)) if sd > 0 else ((53.2, -3.0), (49.6, -3.0)), 5.4, 6.2, 3, 0.5, rim=0xc9b27e)
    def walk(a0, a1, b, y, h):
        S.box('wood', a0, a1, -b, b, y - 0.16, y, dim(W, 0.9), '')
        for a, o in ((a0, -1), (a1, 1)):
            for i in range(12):
                p, q = -b + 2 * b * i / 12, -b + 2 * b * (i + 1) / 12
                for s, e in ((o, 0.03), (-o, -0.03)): S.face('wood', [(a + o * 0.03 + e * o, p, y - 0.1), (a + o * 0.03 + e * o, q, y - 0.1), (a + o * 0.03 + e * o, q, y + h), (a + o * 0.03 + e * o, p, y + h)], dim(W, 0.86 + 0.2 * ((i * 5) % 7) / 7), (s, 0, 0))
            S.box('wood', a - 0.09, a + 0.09, -b, b, y + h, y + h + 0.07, WD, '')
        for sd in (-1, 1): S.box('wood', a0, a1, sd * b - 0.04, sd * b + 0.04, y - 0.1, y + h + 0.05, W, 'b')
    walk(51.6, 53.9, 8.0, 6.95, 1.0); walk(51.6, 53.9, 8.0, 9.12, 1.05)
    for b in (-7.8, -4.4, 4.4, 7.8):
        for a in (51.75, 53.75): S.bar('metal', (a, b, 4.5), (a, b, 9.0), 0.15, 0.15, CREAM, 'az')
    for sd in (-1, 1):                                       # the huts at the wings' ends, windows all round
        b0, b1 = sorted((sd * 6.3, sd * 8.0)); S.box('wood', 51.5, 54.0, b0, b1, 11.0, 11.12, WD, ''); S.box('glass', 51.75, 53.75, b0 + 0.12, b1 - 0.12, 10.2, 11.0, GLASS, 'bt')
        for a in (51.7, 52.4, 53.1, 53.8):
            for b in (b0 + 0.08, b1 - 0.08): F.bar('wood', (a, b, 10.1), (a, b, 11.0), 0.09, 0.09, W, 'az')
        for b in (b0 + 0.55, b0 + 1.1):
            for a in (51.7, 53.8): F.bar('wood', (a, b, 10.1), (a, b, 11.0), 0.09, 0.09, W, 'az')
    S.box('wood', 48.8, 51.6, -2.0, 1.7, 9.1, 11.2, W, 'b'); S.box('wood', 48.6, 51.8, -2.2, 1.9, 11.2, 11.32, WD, ''); panes(F, (49, 1.7), (51.5, 1.7), 10.1, 10.9, 3, 0.18, rim=WD); panes(F, (51.5, -2.0), (49, -2.0), 10.1, 10.9, 3, 0.18, rim=WD)
    for a, b in ((49, -1.8), (51.4, -1.8), (51.4, 1.5), (49, 1.5)): F.bar('metal', (a, b, 11.3), (a, b, 12.3), 0.04, 0.04, CREAM, 'az')
    F.tube('metal', [(49.9, 0.9, 11.3), (49.9, 0.9, 12.6)], 0.16, CREAM, 8); F.tube('metal', [(49.4, -0.8, 11.3), (49.4, -0.8, 13.4)], 0.03, DARK, 5); ring(F, 49.4, -0.8, 13.7, 0.35, (0, 1), DARK, 0.02)
    # the round house before it with its portholed skylight, companions, the boxes of machinery fore and aft
    low = [(54.6, 3.0), (54.6, -3.0)] + round_house(56.4, 3.0, -0.0); prism(S, low, low, 4.6, 6.35, CREAM, 0xe8d8a8); skylight(56.6, 0, 3.4, 1.8, 6.35, 0.6, 5)
    house(S, 55.2, 57.2, 2.4, 4.7, 6.1, CREAM, b=4.3); house(S, 55.2, 57.2, 2.4, 4.7, 6.1, CREAM, b=-4.3)
    for sd in (-1, 1): panes(F, (57.2, sd * 4.3 - 0.45), (57.2, sd * 4.3 + 0.45), 4.75, 5.9, 1, 0.05, col=W, part='wood')
    prism(S, [(16.6, 1.0), (18.6, 1.0), (18.6, 2.6), (16.6, 2.6)], [(18.0, 1.0), (18.6, 1.0), (18.6, 2.6), (18.0, 2.6)], 4.3, 6.2, CREAM); prism(S, [(16.6, -2.6), (18.6, -2.6), (18.6, -1.0), (16.6, -1.0)], [(18.0, -2.6), (18.6, -2.6), (18.6, -1.0), (18.0, -1.0)], 4.3, 6.2, CREAM)
    skylight(8.8, -3.1, 2.0, 1.5, 4.3, 0.9, 3); skylight(8.8, 2.9, 2.0, 1.5, 4.3, 0.9, 3); S.box('sheet', 13.0, 15.4, -0.9, 0.9, 4.25, 5.3, 0xcfd3d6); S.box('metal', 10.0, 12.2, -1.2, 1.2, 4.25, 4.4, 0x9fb0c4)
    for b in (-0.7, 0.7): F.lathe('metal', 11.1, b, [(0.55, 4.4), (0.3, 4.6), (0.3, 5.0), (0.5, 5.2)], 0xb9c4d2, 9)
    S.box('sheet', 66.1, 68.7, -1.5, 1.5, 5.2, 6.7, 0xb9bfc6); [S.lathe('metal', a, b, [(0.5, 5.3), (0.32, 5.5), (0.3, 6.1), (0.45, 6.3)], DARK, 9) for a, b in ((66.9, -2.3), (66.9, 2.3), (70, -0.7), (70, 0.7))]
    for a, b in ((24.8 - 9, 5.3), (15.8, -5.6), (35, 6.6), (40.5, -6.6), (60, 5.2), (60, -5.4), (3.2, 2.2), (3.2, -2.2)): F.lathe('metal', a, b, [(0.5, H.deck(a)), (0.5, H.deck(a) + 0.12), (0.2, H.deck(a) + 0.2), (0.22, H.deck(a) + 0.7), (0.34, H.deck(a) + 0.85)], DARK, 8)
    # the masts, their booms, stays and shrouds; the lamps' basket on the foremast
    MF, MM = ((56.9, -0.1, 4.7), (55.1, -0.1, 29.0)), ((19.0, -0.35, 4.3), (17.4, -0.35, 27.6)); on = lambda M, y: tuple(p + (q - p) * (y - M[0][2]) / (M[1][2] - M[0][2]) for p, q in zip(*M))
    pole(S, *MF, 0.36, 0.13, WHITE, 8); pole(S, *MM, 0.36, 0.13, WHITE, 8, [(0.42, WHITE), (0.68, BLACK), (1, WHITE)])
    c = on(MF, 17.4); S.lathe('wood', c[0] + 0.55, c[1], [(0.5, 16.9), (0.72, 17.9)], W, 9, False); S.lathe('wood', c[0] + 0.55, c[1], [(0.0, 16.9), (0.5, 16.92)], WD, 9, False)
    for M, y_, w_ in ((MF, 21.8, 2.1), (MM, 25.4, 1.6)): p = on(M, y_); F.bar('metal', (p[0], p[1] - w_, y_), (p[0], p[1] + w_, y_), 0.1, 0.1, WHITE, 'az')
    S.tube('wood', [on(MF, 7.4), (68.4, 0, 7.6)], 0.15, 0xb98a5a, 7); S.tube('wood', [on(MM, 7.6), (7.6, -0.3, 8.1)], 0.15, W, 7)
    for M, fwd in ((MF, 74.4), (MM, 30.5)):
        t = on(M, 18.4)
        for sd in (-1, 1):
            for i in range(4): a = M[0][0] - 2.6 + i * 1.1; F.bar('metal', t, (a, sd * (hb(a) - 0.25), H.deck(a) + (0.3 if M is MF or a < 19.3 else 2.4)), 0.035, 0.035, DARK, 'az')
    wire(F, on(MF, 28), (75, 0, 6.2)); wire(F, on(MF, 18.4), (74, 0, 6.2), r=0.03); wire(F, on(MF, 28.6), on(MM, 27.3), 1.6, n=6); wire(F, on(MF, 27), on(MM, 26), 2.6, n=6); wire(F, on(MM, 27), (0.5, -0.1, 6.0)); wire(F, on(MM, 18.2), (28.8, 2.4, 6.6), r=0.045, col=BLACK); wire(F, on(MM, 18.2), (28.8, -3.0, 6.6), r=0.045, col=BLACK)
    for x in (31.25, 44.3):
        for sd in (-1, 1): wire(F, (x, -0.35 + sd * 1.9, 13.4), (x + 7 * (1 if x > 40 else -1) * -0.6, sd * 7.9, 4.6))
    F.tube('metal', [(0.5, -0.1, 4.7), (-1.0, -0.1, 9.2)], 0.05, WHITE, 6)                      # (her flag at the stern)
    for i in range(6):
        for j, c_ in enumerate((0xf4f4f0, 0x33343a, 0x6f9fd8)):
            g_ = lambda i: (-1.0 + 0.06 * i - 0.26 * i, -0.1 + 0.12 * math.sin(i * 1.1)); p, q = g_(i), g_(i + 1); y0, y1 = 7.9 + j * 0.36 - i * 0.05, 7.9 + (j + 1) * 0.36 - i * 0.05
            F.face('sheet', [(*p, y0), (*q, y0 - 0.05), (*q, y1 - 0.05), (*p, y1)], dim(c_, 0.94 + 0.08 * math.sin(i * 1.1)), (0, 1, 0))
    for sd in (-1, 1): S.box('metal', 71.2, 72.4, sd * 2.5 - 0.2, sd * 2.5 + 0.2, 3.6, 4.9, BLACK, '')           # the anchors
    for a in (24, 37, 47.5, 60): [ring(F, a, sd * (hb(a) - 0.05), H.deck(a) + (0.75 if a > 30 else 2.85), 0.33, (0, sd)) for sd in (-1, 1)]
    # the gangway down to the quay
    G0, G1 = (35.3, 8.3, 4.5), (34.9, 14.6, 2.42)
    for e in (-0.6, 0.6): S.bar('metal', (G0[0] + e, G0[1], G0[2]), (G1[0] + e, G1[1], G1[2]), 0.09, 0.3, DARK, 'az'); F.bar('metal', (G0[0] + e, G0[1], G0[2] + 1), (G1[0] + e, G1[1], G1[2] + 1), 0.06, 0.06, DARK, 'az'); [F.bar('metal', tuple(p + (q - p) * i / 5 + (e if j == 0 else 0) for j, (p, q) in enumerate(zip(G0, G1))), tuple(p + (q - p) * i / 5 + (e if j == 0 else 1 if j == 2 else 0) for j, (p, q) in enumerate(zip(G0, G1))), 0.05, 0.05, DARK, 'az') for i in range(6)]
    S.face('wood', [(G0[0] - 0.6, G0[1], G0[2] + 0.12), (G0[0] + 0.6, G0[1], G0[2] + 0.12), (G1[0] + 0.6, G1[1], G1[2] + 0.05), (G1[0] - 0.6, G1[1], G1[2] + 0.05)], 0x8f7a68, (0, 0.3, 1))
    for a, h_ in ((12, 6), (37.5, 8.3), (62, 6)): solid(S, a, 0, 12.9 if a == 37.5 else 11.5, h_, 4.35)
    solid(S, 35.1, 12.6, 0.7, 2.1, 3.6)
    return S, H


# ---------------------------------------------------------------- the ships on land
def ship(o, b, L=None, shift=(0, 0)):
    """The two kits in a ship's own frame, from her stern's middle to her bow's."""
    f = (b[0] - o[0], b[1] - o[1]); l = math.hypot(*f); r = (-f[1] / l, f[0] / l); o = (o[0] + r[0] * shift[0], o[1] + r[1] * shift[0]); b = (b[0] + r[0] * shift[1], b[1] + r[1] * shift[1]); f = (b[0] - o[0], b[1] - o[1])
    return Loc(KIT['yard'], o, f, MID['yard']), Loc(KIT['yard_fine'], o, f, MID['yard']), math.hypot(*f), ground(o[0] + f[0] / 2, o[1] + f[1] / 2)


def gun(S, F, a, y, s, col, way=1, long=2.6, shield=True):
    S.lathe('metal', a, 0, [(0.75 * s, y), (0.7 * s, y + 0.25), (0.42 * s, y + 0.4), (0.36 * s, y + 0.8 * s)], col, 10)
    if shield: prism(S, [(a - 0.7 * s, -0.8 * s), (a + 0.55 * s, -0.8 * s), (a + 0.55 * s, 0.8 * s), (a - 0.7 * s, 0.8 * s)], [(a - 0.6 * s, -0.7 * s), (a + 0.2 * s, -0.7 * s), (a + 0.2 * s, 0.7 * s), (a - 0.6 * s, 0.7 * s)], y + 0.55 * s, y + 1.5 * s, col)
    for b in (-0.22 * s, 0.22 * s): F.tube('metal', [(a - way * 0.6 * s, b, y + 1.0 * s), (a + way * long * 0.6, b, y + 1.12 * s), (a + way * long, b, y + 1.2 * s)], 0.055, DARK, 6)
    for sd in (-1, 1): F.lathe('metal', a - way * 0.5 * s, sd * 0.5 * s, [(0.2, y + 0.5 * s), (0.2, y + 0.9 * s)], dim(col, 0.8), 7)


def lattice(S, F, a, b, y, h, w, col, top=0.35):
    """A mast on three legs with its yards, a radar and lamps."""
    L = [(a - w, b), (a + w * 0.6, b - w * 0.7), (a + w * 0.6, b + w * 0.7)]; P = lambda l, t: (l[0] + (a - l[0]) * t * (1 - top * 0.3), l[1] + (b - l[1]) * t * (1 - top * 0.3), y + h * 0.72 * t)
    for l in L: S.bar('metal', P(l, 0), P(l, 1), 0.13, 0.13, col, 'az')
    for i in range(1, 5):
        for p, q in zip(L, L[1:] + L[:1]): F.bar('metal', P(p, i / 5), P(q, i / 5), 0.05, 0.05, col, 'az'); F.bar('metal', P(p, i / 5), P(q, (i + 1) / 5), 0.04, 0.04, col, 'az')
    S.tube('metal', [(a, b, y + h * 0.7), (a, b, y + h)], 0.07, col, 6); S.box('metal', a - 0.5, a + 0.5, b - 0.5, b + 0.5, y + h * 0.71, y + h * 0.74, col, '')
    for t, l in ((0.8, 1.7), (0.9, 1.1)): S.bar('metal', (a, b - l, y + h * t), (a, b + l, y + h * t), 0.07, 0.07, col, 'az'); [F.bar('metal', (a, b + e, y + h * t), (a, b + e, y + h * t + 0.8), 0.03, 0.03, col, 'az') for e in (-l, -l * 0.55, l * 0.55, l)]
    F.box('metal', a + 0.25, a + 0.5, b - 1.0, b + 1.0, y + h * 0.6, y + h * 0.6 + 0.2, WHITE, ''); F.lathe('metal', a, b, [(0.16, y + h), (0.2, y + h + 0.15), (0.03, y + h + 0.35)], WHITE, 7, False)


def plank(S, F, a, b0, b1, y0, y1, w=1.25):
    """The museum's gangway to a ship's side: a long steel truss with a deck of planks, down from her deck to the ground."""
    n = 10; P = lambda t, e, h=0.0: (a + e, b0 + (b1 - b0) * t, y0 + (y1 - y0) * t + h)
    S.face('wood', [P(0, -w / 2), P(0, w / 2), P(1, w / 2), P(1, -w / 2)], lambda u, v, y: dim(0xa3978c, 0.88 + 0.2 * noise(u * 0.3, v * 4, 0.7, 14)), (0, 0, 1)); S.face('wood', [P(0, -w / 2, -0.1), P(0, w / 2, -0.1), P(1, w / 2, -0.1), P(1, -w / 2, -0.1)], 0x6d655f, (0, 0, -1))
    for e in (-w / 2 - 0.05, w / 2 + 0.05):
        for h in (-0.05, 1.05): S.bar('metal', P(0, e, h), P(1, e, h), 0.09, 0.11, STEEL, 'az')
        for i in range(n + 1): F.bar('metal', P(i / n, e, 0), P(i / n, e, 1.05), 0.05, 0.05, STEEL, 'az')
        for i in range(n): F.bar('metal', P(i / n, e, 1.0 * (i % 2)), P((i + 1) / n, e, 1.0 * ((i + 1) % 2)), 0.05, 0.05, STEEL, 'az')
    solid(S, a, (b0 + b1) / 2, w / 2 + 0.1, abs(b1 - b0) / 2, max(y0, y1) + 0.6)


def body(S, H, L, top):
    solid(S, L * 0.38, 0, L * 0.38, H.hb(L * 0.4) - 0.1, top); solid(S, L * 0.84, 0, L * 0.09, H.hb(L * 0.86) * 0.8, top)          # (under her bow there is room)


def minehunter():
    """M414: light grey, black under water, a high bridge with a tripod mast, winches and floats on her after deck."""
    S, F, L, g = ship((-6294.2, 1221.0), (-6260.6, 1203.0), shift=(-0.2, 0.55)); c, d = 0xaab3bd, 0xb3aeb0
    hb = table([(0, 3.35), (6, 3.75), (12, 4.05), (16, 4.2), (24, 4.15), (28.5, 4.0), (30, 3.8), (31.5, 3.55), (33, 3.2), (34.5, 2.6), (36, 1.8), (37.3, 0.9), (38.1, 0.08)]); deck = table([(0, 6.7), (12, 6.55), (24, 6.62), (30, 7.0), (38.1, 7.55)])
    H = Hull(S, F, L, hb, deck, lambda a: 0.1, lambda a: g + 0.75 + 0.9 * max(0, (8 - a) / 8) ** 1.5 + 2.2 * max(0, (a - 31) / 7) ** 2.2, lambda a: 2.6 - 1.4 * max(0, (a - 20) / 18), rake=(3.4, 0.8)); H.floor, H.inner = d, c
    H.draw([(g + 0.7, 4.72, BLACK, 3), (4.72, None, c, 4)], n=30); H.words('M414', 32.6, 5.75, 0.72, WHITE); H.words('M414', 32.6, 5.75, 0.72, WHITE, -1); H.rail(0.3, 37.2, step=1.9, col=c); H.ports(17, 28, 2.2, 5.9, 0.14)
    blocks(S, H, (7, 15, 23, 29), g); body(S, H, L, 6.6)
    house(S, 16.0, 27.6, 6.0, 6.55, 8.95, c, d, cut=0.7); lo, hi = house(S, 21.8, 27.0, 5.2, 8.95, 10.35, c, d, cut=1.1, lean=0.05)
    for p, q in ((hi[1], hi[2]), (hi[2], hi[3]), (hi[3], hi[4])): panes(S, p, q, 9.45, 10.1, 4 if p is hi[2] else 2, 0.12, rim=dim(c, 0.8))
    for sd in (-1, 1): panes(S, *((22.6, 2.55), (25.6, 2.55)) if sd > 0 else ((25.6, -2.55), (22.6, -2.55)), 9.45, 10.0, 3, 0.25, rim=dim(c, 0.8)); [ring(F, a, sd * 3.03, 8.1, 0.34, (0, sd)) for a in (19.5, 25)]
    house(S, 16.2, 19.2, 3.6, 8.95, 10.35, c, d, b=-0.4); S.box('metal', 22.2, 26.4, -2.4, 2.4, 10.35, 10.42, d); [F.bar('metal', p, q, 0.05, 0.05, c, 'az') for p, q in (((22.2, -2.4, 11.3), (26.4, -2.4, 11.3)), ((22.2, 2.4, 11.3), (26.4, 2.4, 11.3)), ((26.4, -2.4, 11.3), (26.4, 2.4, 11.3)))]
    prism(S, [(26.0, -2.3), (26.4, -2.3), (26.4, 2.3), (26.0, 2.3)], [(26.0, -2.3), (26.2, -2.3), (26.2, 2.3), (26.0, 2.3)], 10.35, 11.25, c); lattice(S, F, 21.0, 0, 8.95, 8.6, 1.3, 0xc6ccd2); S.box('metal', 19.6, 21.0, -1.6, 1.6, 8.95, 10.6, c); vent(S, 17, 2.4, 8.95, 0.9, 0.24, c); vent(S, 20.2, -2.6, 8.95, 0.9, 0.24, c)
    gun(S, F, 30.4, 7.0, 1.05, c); S.lathe('metal', 34.6, 0, [(0.5, 7.25), (0.3, 7.4), (0.3, 7.9), (0.45, 8.0)], dim(c, 0.8), 9)
    for a in (9.0, 12.6): S.box('metal', a - 0.9, a + 0.9, -1.7, 1.7, 6.6, 6.8, c, 'b'); [S.lathe('metal', a, b, [(0.02, 6.8)], c) for b in ()]; S.tube('metal', [(a, -1.35, 7.55), (a, 1.35, 7.55)], 0.62, 0x4a4f58, 12); [S.tube('metal', [(a, b, 7.55), (a, b + 0.06, 7.55)], 0.8, dim(c, 0.9), 12) for b in (-1.32, 1.26)]; [S.box('metal', a - 0.75, a + 0.75, b - 0.05, b + 0.05, 6.75, 8.35, c, '') for b in (-1.4, 1.4)]
    S.bar('metal', (4.5, 1.4, 6.6), (2.0, 1.4, 9.0), 0.22, 0.22, c, 'az'); S.lathe('metal', 4.5, 1.4, [(0.4, 6.6), (0.35, 7.3)], c, 9); S.box('metal', 1.0, 3.2, -2.6, -1.2, 6.65, 7.5, c)
    turned(S, 'sheet', 3.45, 9.55, dome(18.7, 0.3, -1)[::-1] + dome(22.6, 0.33, 1), YELLOW, 9)                # the yellow float slung on her side
    for a in (19.2, 22.2): F.bar('metal', (a, 3.45, 9.9), (a, 2.6, 10.6), 0.06, 0.06, c, 'az')
    for a in (6.4,): S.box('metal', a - 0.5, a + 0.5, -3, -2, 6.6, 7.3, c); S.box('metal', a - 0.5, a + 0.5, 2, 3, 6.6, 7.3, YELLOW)
    solid(S, 22, 0, 6, 3, 9)


def patrol():
    """The border guard's 105: blue-grey with two blue stripes, red under water, a round-fronted bridge, torpedo recesses aft of it."""
    S, F, L, g = ship((-6256.8, 1222.6), (-6224.6, 1206.4), shift=(-0.1, 0.38)); c, d, blue = 0x9fabb6, 0xa3aeb8, 0x5b86c9
    hb = table([(0, 2.8), (6, 3.0), (12, 3.07), (18, 3.12), (21, 3.05), (24, 2.9), (27, 2.75), (28.5, 2.6), (30, 2.35), (31.5, 2.03), (33, 1.6), (34.5, 1.05), (36.05, 0.06)]); deck = table([(0, 6.42), (12, 6.4), (21, 6.58), (30, 6.72), (36.05, 6.92)])
    H = Hull(S, F, L, hb, deck, lambda a: 0.07, lambda a: g + 0.8 + 1.3 * max(0, (10 - a) / 10) ** 1.3 + 2.0 * max(0, (a - 29) / 7) ** 2, lambda a: 2.5 - 1.35 * max(0, (a - 14) / 22), rake=(4.2, 0.3)); H.floor, H.inner = d, c
    H.draw([(g + 0.75, 4.35, RED, 3), (4.35, None, c, 4)], n=32); [H.band(a, w, 4.4, -0.55, blue) for a, w in ((22.6, 2.0), (25.1, 0.6))]; H.words('105', 31.0, 5.7, 0.55, WHITE); H.words('105', 31.0, 5.7, 0.55, WHITE, -1); H.rail(0.3, 34.5, step=1.9, col=c)
    blocks(S, H, (6, 14, 22), g, 1.1); body(S, H, L, 6.5)
    # the long low casing, its curved recesses, the bridge with a round front
    low = [(13.0, 2.2), (13.0, -2.2)] + round_house(18.6, 2.2, 0); up = [(13.4, 2.0), (13.4, -2.0)] + round_house(18.4, 1.95, 0); prism(S, low, up, 6.5, 8.55, c, d)
    n = len(up); [panes(S, up[i], up[i + 1], 7.75, 8.3, 1, 0.09, 0.05, rim=dim(c, 0.8)) for i in range(2, n - 1)]
    for sd in (-1, 1):
        for i in range(8):                                   # (the curved screens over the tubes)
            t, u = i / 8, (i + 1) / 8; q = lambda t: (13.2 - 4.2 * t, sd * (2.2 - 0.9 * math.sin(math.pi * t) ** 2), 8.4 - 1.5 * t ** 1.5)
            p, r = q(t), q(u); S.face('sheet', [(*p[:2], 6.45), (*r[:2], 6.45), r, p], dim(c, 0.9), (0, sd, 0))
        S.tube('metal', [(4.6, sd * 1.95, 7.05), (12.6, sd * 1.95, 7.05)], 0.33, dim(c, 0.92), 9); [S.box('metal', a - 0.12, a + 0.12, sd * 1.95 - 0.4, sd * 1.95 + 0.4, 6.4, 7.0, dim(c, 0.85)) for a in (5.6, 8.6, 11.6)]
        ring(F, 17.4, sd * 2.2, 8.0, 0.33, (0, sd))
    prism(S, *[[(16.4 + e, 1.4 - e), (16.4 + e, -1.4 + e)] + round_house(18.4, 1.35 - e, 0, 5) for e in (0, 0.04)], 8.55, 9.5, c); S.box('metal', 13.8, 15.2, -1.1, 1.1, 8.55, 9.4, c); S.lathe('metal', 14.0, 0, [(0.45, 9.4), (0.42, 10.0), (0.62, 10.15), (0.55, 10.7), (0.1, 11.0)], WHITE, 10, False)
    lattice(S, F, 15.4, 0, 8.6, 6.2, 0.9, 0x6d7682); gun(S, F, 22.4, 6.62, 1.0, c, 1, 2.4); gun(S, F, 8.4, 6.42, 0.95, c, -1, 2.2, False); prism(S, [(4.9, -0.8), (6.6, -0.8), (6.6, 0.8), (4.9, 0.8)], [(6.0, -0.8), (6.6, -0.8), (6.6, 0.8), (6.0, 0.8)], 6.4, 7.6, c)
    S.box('metal', 26.6, 27.7, -0.55, 0.55, 6.68, 6.8, WHITE); F.lathe('metal', 31.8, 0, [(0.3, 6.8), (0.2, 7.0), (0.3, 7.3)], dim(c, 0.7), 8)
    plank(S, F, 18.6, 3.15, 12.4, 6.65, 2.75)
    # the rusty pontoon on her other side, on its cradle
    turned(S, 'metal', -4.4, 4.0, dome(9.4, 0.5, -1)[::-1] + [(9.8, 0.55), (10.0, 0.92), (13.6, 0.92), (13.65, 0.96), (13.75, 0.96), (13.8, 0.92), (18.2, 0.92), (18.25, 0.96), (18.35, 0.96), (18.4, 0.92), (22.6, 0.92), (22.8, 0.55)] + dome(23.4, 0.5, 1), 0xa5604d)
    for a in (10, 14, 18, 22): S.box('wood', a - 0.3, a + 0.3, -5.2, -3.6, g - 0.05, 3.2, 0x6a5a4e, 'b'); F.bar('metal', (a, -4.4, 4.9), (a, -4.4, 5.9), 0.07, 0.07, YELLOW, 'az')
    F.bar('metal', (10, -4.4, 5.85), (22, -4.4, 5.85), 0.05, 0.05, YELLOW, 'az'); solid(S, 16, -4.4, 8.4, 0.9, 4.8)
    # mines and yellow floats laid out by her stairs
    r = random.Random(3)
    for a, b in ((9, 5.6), (10.2, 6.4), (11.2, 5.4), (12.6, 6.6), (20.6, 5.6), (21.6, 6.6), (22.6, 5.6), (22.4, 7.6), (21, 7.6)): S.lathe('sheet', a, b, [(0.02, g + 0.02), (0.3, g + 0.08), (0.46, g + 0.4), (0.3, g + 0.74), (0.02, g + 0.82)], dim(YELLOW, r.uniform(0.92, 1.05)), 9, False)
    for b in (7.0, 7.9): S.tube('metal', [(5.0, b, g + 0.4), (7.6, b, g + 0.4)], 0.36, RUST, 9); S.tube('metal', [(7.6, b, g + 0.4), (9.6, b, g + 0.42)], 0.22, YELLOW, 8)


def camouflaged():
    """The grey minelayer in patches of two greys, black under water, with a high bulwark round her bow."""
    S, F, L, g = ship((-6222.9, 1225.0), (-6192.6, 1211.0), shift=(-0.1, 0.68)); c, d, e = 0xc6ccce, 0xaeb7be, 0x73849d
    hb = table([(0, 2.5), (6, 2.75), (12, 2.95), (16, 2.95), (21, 2.82), (24, 2.7), (27, 2.4), (28.5, 2.28), (30, 2.12), (31.5, 1.6), (32.7, 0.85), (33.5, 0.06)]); deck = table([(0, 5.72), (12, 6.02), (24, 6.38), (33.5, 6.75)])
    H = Hull(S, F, L, hb, deck, table([(0, 0.08), (23, 0.08), (25.5, 0.8), (33.5, 0.95)]), lambda a: g + 0.7 + 1.2 * max(0, (8 - a) / 8) ** 1.4 + 2.2 * max(0, (a - 27) / 6.5) ** 2, lambda a: 2.5 - 1.3 * max(0, (a - 14) / 19), rake=(3.2, 0.4)); H.floor, H.inner = d, c
    cam = lambda x, z, y, q: dim(q if q == BLACK else (e if noise(x + y * 1.4, y * 2.0 + x * 0.3, 4.4, 21) > 0.5 else q), 0.96 + 0.08 * noise(x, y, 1.6, 4))
    H.draw([(g + 0.65, 4.45, BLACK, 3), (4.45, None, c, 5)], n=52, col=cam); H.words('P421', 28.2, 5.9, 0.6, WHITE); H.words('P421', 28.2, 5.9, 0.6, WHITE, -1); H.rail(0.3, 25, step=1.8, col=c); H.ports(14, 24, 2.4, 5.45, 0.13)
    blocks(S, H, (6, 14, 21), g, 1.1); body(S, H, L, 6.0)
    pat = lambda u, v, y: cam(u, v, y + 3, c)
    prism(S, *[[(8.0, -1.9), (14, -1.9), (14, 1.9), (8.0, 1.9)]] * 2, 6.0, 7.15, c, d); S.box('metal', 8.4, 9.8, -1.6, 1.6, 7.15, 7.85, c); S.box('metal', 11, 12.4, -0.7, 0.7, 7.15, 7.7, e)
    lo, hi = house(S, 14.0, 21.3, 4.6, 6.1, 8.4, c, d, cut=0.9, lean=0.05)
    for p, q in ((hi[1], hi[2]), (hi[2], hi[3]), (hi[3], hi[4])): panes(S, p, q, 7.55, 8.15, 4 if p is hi[2] else 1, 0.14, rim=dim(c, 0.8))
    for sd in (-1, 1): panes(S, *((17.4, 2.25), (20, 2.25)) if sd > 0 else ((20, -2.25), (17.4, -2.25)), 7.55, 8.1, 3, 0.2, rim=dim(c, 0.8)); [ring(F, a, sd * 2.33, 7.7, 0.34, (0, sd)) for a in (15.2,)]; vent(S, 14.8, sd * 1.8, 8.4, 0.6, 0.22, c)
    S.box('metal', 17.4, 20.0, -1.7, 1.7, 8.4, 8.5, d); prism(S, [(19.6, -1.7), (20.0, -1.7), (20.0, 1.7), (19.6, 1.7)], [(19.6, -1.7), (19.75, -1.7), (19.75, 1.7), (19.6, 1.7)], 8.4, 9.2, c)
    lattice(S, F, 16.4, 0, 8.4, 6.7, 1.0, 0x8793a2); gun(S, F, 23.6, 6.4, 0.95, c, 1, 2.2, False); gun(S, F, 4.2, 5.8, 0.95, c, -1, 2.2, False); S.box('metal', 2.0, 3.0, -1.6, 1.6, 5.78, 6.5, c)
    for a in (1.2, 2.2, 3.2):                                # rails for mines over her stern
        for b in (-1.9, 1.9): F.bar('metal', (a, b, 5.85), (a + 0.95, b, 5.9), 0.06, 0.1, DARK, 'az')
    F.lathe('metal', 28.8, 0, [(0.35, 6.55), (0.24, 6.7), (0.24, 7.1), (0.36, 7.2)], e, 8)
    plank(S, F, 19.4, 2.95, 12.6, 6.3, 2.8)
    blue = 0x5b86d6; turned(S, 'sheet', -4.6, 4.15, dome(4.4, 0.7, -1)[::-1] + [(5.0, 0.97), (8, 0.93), (11, 0.98), (14, 0.94), (18.2, 0.97), (19, 0.68)] + dome(19.4, 0.62, 1), blue)            # the long float beside her under a blue sheet
    for i in range(12): a = 5 + i * 1.2; F.tube('metal', [(a, -4.6 + 0.98 * math.cos(t), 4.15 + 0.98 * math.sin(t)) for t in (math.pi * j / 6 for j in range(7))], 0.03, dim(blue, 0.8), 4)
    for a in (6, 11, 16.5): S.box('wood', a - 0.3, a + 0.3, -5.4, -3.8, g - 0.05, 3.35, 0x6a5a4e, 'b')
    solid(S, 11.6, -4.6, 8.2, 0.95, 5.0); solid(S, 14.5, 0, 6.8, 2.2, 8.2)
    for a0, a1, b0, b1 in ((0.8, 5.8, -8.6, -8.6), (0.8, 5.8, -11.4, -11.4), (0.8, 0.8, -11.4, -8.6), (5.8, 5.8, -11.4, -8.6)): S.bar('metal', (a0, b0, g + 0.5), (a1, b1, g + 0.5), 0.2, 0.2, WHITE, '')
    for a, b in ((0.8, -8.6), (5.8, -8.6), (0.8, -11.4), (5.8, -11.4)): S.bar('metal', (a, b, g - 0.1), (a, b, g + 0.6), 0.2, 0.2, WHITE, 'a')


def cutter():
    """P401: black with a white bulwark and white houses, red under water, a dark mast with its ring aerial."""
    S, F, L, g = ship((-6188.9, 1227.7), (-6168.2, 1216.8), shift=(0.18, 0.2)); c, d = WHITE, 0xdfe4e6
    hb = table([(0, 1.9), (0.5, 2.25), (5, 2.45), (10, 2.65), (14, 2.65), (16.5, 2.5), (17.5, 2.27), (18.5, 2.08), (19.5, 1.83), (20.5, 1.48), (21.5, 1.15), (22.5, 0.75), (23.4, 0.06)]); deck = table([(0, 5.55), (8, 5.42), (16, 5.42), (23.4, 5.75)])
    H = Hull(S, F, L, hb, deck, table([(0, 0.08), (15.8, 0.08), (17.5, 0.5), (23.4, 0.62)]), lambda a: g + 0.7 + 0.9 * max(0, (6 - a) / 6) ** 1.4 + 1.6 * max(0, (a - 18.5) / 4.9) ** 2, lambda a: 2.4 - 1.2 * max(0, (a - 9) / 14), rake=(2.4, 0.3)); H.floor, H.inner = d, c
    H.draw([(g + 0.65, 4.15, 0xc75c4c, 3), (4.15, 5.42, BLACK, 3), (5.42, None, WHITE, 1)], n=30); H.words('P401', 18.4, 4.62, 0.6, WHITE); H.words('P401', 18.4, 4.62, 0.6, WHITE, -1); H.rail(0.3, 16, step=1.7, col=c); blocks(S, H, (5, 11, 16.5), g, 1.0); body(S, H, L, 5.5)
    low = [(8.6, 1.75), (8.6, -1.75)] + round_house(12.9, 1.7, 0, 7); up = [(8.8, 1.6), (8.8, -1.6)] + round_house(12.8, 1.55, 0, 7); prism(S, low, up, 5.42, 7.45, c, d); [panes(S, up[i], up[i + 1], 6.65, 7.2, 1, 0.1, 0.05, rim=0xc8ced2) for i in range(2, len(up) - 1)]
    prism(S, [(11.4, 1.3), (11.4, -1.3)] + round_house(13.0, 1.25, 0, 5), [(11.4, 1.25), (11.4, -1.25)] + round_house(12.9, 1.2, 0, 5), 7.45, 8.0, c, d); house(S, 14.2, 16.4, 2.6, 5.42, 6.42, c, d); S.box('metal', 9.0, 10.6, -0.9, 0.9, 7.45, 7.6, d)
    for sd in (-1, 1): panes(F, *((9.2, 1.75), (12.2, 1.75)) if sd > 0 else ((12.2, -1.75), (9.2, -1.75)), 6.5, 6.95, 3, 0.4, 0.06, rim=0xc8ced2)
    pole(S, (9.9, 0, 7.5), (9.3, 0, 12.6), 0.16, 0.07, BLACK, 7); [S.bar('metal', (9.7 - 0.12 * i, -w, 9.6 + i * 1.2), (9.7 - 0.12 * i, w, 9.6 + i * 1.2), 0.07, 0.07, BLACK, 'az') for i, w in ((0, 1.3), (1, 0.9))]; ring(S, 10.6, 0, 9.3, 0.62, (1, 0), WHITE, 0.035); F.box('metal', 10.1, 10.3, -0.8, 0.8, 8.9, 9.1, WHITE, '')
    for sd in (-1, 1): S.bar('metal', (10.8, sd * 0.9, 7.5), (9.7, 0, 10.2), 0.09, 0.09, BLACK, 'az')
    S.lathe('metal', 18.7, 0, [(0.95, 5.5), (0.95, 6.3), (0.8, 6.6), (0.3, 6.8)], c, 12); F.tube('metal', [(19.2, 0.15, 6.45), (20.6, 0.15, 6.6)], 0.06, DARK, 6)
    for a, b, w, h in ((4.6, 0.5, 0.9, 1.5), (5.8, -0.8, 0.8, 0.5), (7.2, 0.9, 0.9, 0.6), (3.0, -0.6, 0.7, 0.35)): S.box('metal', a - w / 2, a + w / 2, b - w / 2, b + w / 2, 5.42, 5.45 + h, c)
    S.lathe('sheet', 1.9, 0.4, [(0.55, 5.5), (0.62, 5.62), (0.5, 5.75), (0.3, 5.75)], DARK, 12, False); solid(S, 11.8, 0, 3.6, 1.7, 7.4)


def trawler():
    """The blue trawler: a turquoise deck, a white wheelhouse, a yellow mast and the net gallows over her stern."""
    S, F, L, g = ship((-6168.5, 1230.4), (-6152.4, 1222.6), shift=(0.12, 0.42)); c, d, b_ = WHITE, 0x8fd2c4, 0x4c86bd
    hb = table([(0, 1.65), (1, 1.85), (3, 2.0), (6, 2.12), (11, 2.17), (13, 2.1), (14.5, 1.95), (15.5, 1.72), (16.5, 1.35), (17.4, 0.75), (18.1, 0.06)]); deck = table([(0, 4.75), (3, 4.55), (8, 4.35), (10.6, 4.4), (10.9, 4.85), (18.1, 5.2)])
    H = Hull(S, F, L, hb, deck, table([(0, 0.5), (10.6, 0.45), (10.9, 0.4), (18.1, 0.75)]), lambda a: g + 0.45 + 0.7 * max(0, (4 - a) / 4) ** 1.4 + 1.6 * max(0, (a - 14) / 4.1) ** 2, lambda a: 2.3 - 1.0 * max(0, (a - 8) / 10), rake=(1.9, 0.6)); H.floor, H.inner = d, c
    H.draw([(g + 0.4, 3.55, 0xd08a80, 3), (3.55, None, b_, 4)], n=28); H.rail(0.4, 10, step=1.6, col=c, rows=2, h=0.6); H.rail(11.5, 17.2, step=1.3, col=c, rows=2, h=0.7); blocks(S, H, (4, 9, 13.5), g, 0.9); body(S, H, L, 5.0)
    lo, hi = house(S, 11.0, 13.9, 3.2, 4.8, 7.4, c, dim(c, 0.95), cut=0.7, lean=0.06); [panes(S, p, q, 6.45, 7.1, 3 if p is hi[2] else 1, 0.12, rim=b_) for p, q in ((hi[1], hi[2]), (hi[2], hi[3]), (hi[3], hi[4]))]; [panes(S, *((11.4, 1.57), (13, 1.57)) if sd > 0 else ((13, -1.57), (11.4, -1.57)), 6.45, 7.05, 2, 0.2, rim=b_) for sd in (-1, 1)]
    S.box('metal', 6.2, 10.9, -1.2, 1.2, 4.35, 5.4, c); house(S, 8.8, 11.0, 2.2, 5.4, 6.3, c); pole(S, (11.0, 0, 7.4), (10.7, 0, 11.7), 0.11, 0.05, YELLOW); F.lathe('metal', 10.75, 0, [(0.2, 10.6), (0.3, 10.8), (0.2, 11)], YELLOW, 8); [F.bar('metal', (10.8, -w, y), (10.8, w, y), 0.05, 0.05, YELLOW, 'az') for w, y in ((0.7, 9.6), (0.45, 10.3))]
    for sd in (-1, 1): S.bar('metal', (3.2, sd * 1.75, 4.5), (3.9, sd * 0.95, 9.2), 0.26, 0.26, YELLOW if sd > 0 else b_, 'az')           # the gallows
    S.bar('metal', (3.9, -1.0, 9.25), (3.9, 1.0, 9.25), 0.24, 0.28, b_, ''); S.lathe('metal', 5.4, 0, [(0.5, 4.5), (0.5, 4.7), (0.3, 4.8), (0.3, 5.4), (0.5, 5.5)], b_, 9); S.tube('metal', [(5.6, -0.9, 5.0), (5.6, 0.9, 5.0)], 0.42, b_, 10); S.box('metal', 7.0, 8.0, -0.4, 0.4, 5.4, 5.8, YELLOW)
    pole(S, (15.6, 0, 5.1), (15.9, 0, 8.6), 0.06, 0.03, YELLOW, 6); F.lathe('metal', 15.0, 0, [(0.3, 5.05), (0.2, 5.2), (0.32, 5.6)], c, 8); wire(F, (15.9, 0, 8.5), (10.75, 0, 11.4)); wire(F, (15.9, 0, 8.5), (18, 0, 5.9)); wire(F, (3.9, 0, 9.3), (10.7, 0, 11.4))
    for i in range(5): S.box('metal', 5.2, 6.1, 2.35 + i * 0.32, 2.67 + i * 0.32, 4.45 - i * 0.42, 4.52 - i * 0.42, STEEL, '')                  # steel stairs up her side
    for a in (5.15, 6.15): F.bar('metal', (a, 2.4, 5.5), (a, 4.0, 3.5), 0.05, 0.05, STEEL, 'az'); S.bar('metal', (a, 2.4, 4.45), (a, 4.0, 2.5), 0.06, 0.16, STEEL, 'az')
    solid(S, 5.65, 3.2, 0.6, 0.9, 4.0)


def moored():
    """The grey patrol boat that lies along the pier, her bow to the sea."""
    o, f = (-6060.9, 1175.6), (0.033, -1); S, F = Loc(KIT['toll'], o, f, MID['toll']), Loc(KIT['toll_fine'], o, f, MID['toll']); c, d, L = 0x97a5b6, 0x9facbb, 36.0
    hb = table([(0, 2.75), (6, 2.95), (12, 3.05), (21, 3.0), (27, 2.7), (30, 2.3), (33, 1.55), (34.5, 1.0), (36, 0.06)]); deck = table([(0, 1.75), (12, 1.8), (24, 2.1), (36, 2.75)])
    H = Hull(S, F, L, hb, deck, lambda a: 0.08, lambda a: -1.6 + 1.6 * max(0, (a - 29) / 7) ** 2, lambda a: 2.6 - 1.3 * max(0, (a - 14) / 22), rake=(3.6, 0.3)); H.floor, H.inner = d, c
    H.draw([(-0.6, 0.12, DARK, 1), (0.12, None, c, 4)], n=30); H.words('106', 30.6, 1.1, 0.55, WHITE); H.words('106', 30.6, 1.1, 0.55, WHITE, -1); H.rail(0.3, 34.4, step=1.9, col=c)
    prism(S, [(13.0, 2.1), (13.0, -2.1)] + round_house(18.6, 2.1, 0), [(13.4, 1.9), (13.4, -1.9)] + round_house(18.4, 1.85, 0), 1.8, 4.0, c, d); up = [(13.4, 1.9), (13.4, -1.9)] + round_house(18.4, 1.85, 0); [panes(S, up[i], up[i + 1], 3.2, 3.75, 1, 0.09, 0.05, rim=dim(c, 0.8)) for i in range(2, len(up) - 1)]
    S.box('metal', 13.8, 17.6, -1.2, 1.2, 4.0, 4.9, c); lattice(S, F, 15.4, 0, 4.0, 6.6, 0.9, 0x7f8b99); gun(S, F, 23, 2.1, 1.0, c, 1, 2.4); gun(S, F, 7.6, 1.8, 0.95, c, -1, 2.2, False); S.box('metal', 3.4, 5.2, -0.9, 0.9, 1.8, 2.7, c); vent(S, 11.4, 1.2, 1.8, 1.0, 0.24, c); vent(S, 11.4, -1.2, 1.8, 1.0, 0.24, c); ring(F, 16.4, 2.13, 3.2, 0.33, (0, 1)); ring(F, 16.4, -2.13, 3.2, 0.33, (0, -1))
    for a, b in ((1.0, 5.0), (12.0, 9.0), (33.0, 29.0)): wire(F, (a, 1.6, H.deck(a) + 0.3), (b, 4.6, TOP + 0.35), 0.3, 0.05, ROPE, 4, 'sheet')
    solid(S, 13, 0, 13, 2.9, 1.8); solid(S, 30, 0, 4.4, 1.9, 2.3)


def put(k, x, z): return Loc(KIT[k], (x, z), (1, 0), MID[k.split('_')[0]])


def yard_things():
    """Buoys on the strip by the hangar, the rusty drums, lamp masts, the playground."""
    Y, R, K, W, G = YELLOW, 0xc65a4c, 0x35363c, WHITE, 0x63a67a
    for x, z, bands, mark in ((-6176.5, 1236.5, [(R, 0.3), (Y, 0.25), (K, 0.2), (Y, 0.25)], 'c'), (-6181.5, 1239.5, [(R, 1)], 'b'), (-6177.5, 1243.5, [(K, 0.35), (Y, 0.3), (K, 0.35)], 'c'), (-6184, 1246.5, [(R, 0.5), (W, 0.5)], 'o'), (-6178.5, 1250, [(Y, 0.5), (K, 0.5)], 'c'),
                              (-6182.5, 1253.5, [(G, 1)], 'b'), (-6176, 1256.5, [(R, 0.3), (K, 0.4), (R, 0.3)], 'o'), (-6181, 1259.5, [(Y, 1)], 'x'), (-6185, 1240, [(K, 0.5), (R, 0.5)], 'c')):
        S, F = put('yard', x, z), put('yard_fine', x, z); g = ground(x, z); n = 12; H = 4.6
        S.lathe('metal', 0, 0, [(0.35, g - 0.1), (0.35, g + 0.35), (0.9, g + 0.45), (0.98, g + 0.6), (0.98, g + 1.15), (0.86, g + 1.3), (0.62, g + 1.34)], dim(R, 0.86), n, False); y = g + 1.3; r = lambda h: 0.68 - 0.42 * (h - g - 1.3) / (H - 1.3)
        for c, f in bands: q = y + (H - 1.3) * f; S.lathe('metal', 0, 0, [(r(y), y), (r((y + q) / 2), (y + q) / 2), (r(q), q)], lambda_ := c, n, False); y = q
        S.lathe('metal', 0, 0, [(0.27, y), (0.27, y + 0.1), (0.1, y + 0.14), (0.1, y + 0.4), (0.14, y + 0.42), (0.12, y + 0.72), (0.02, y + 0.78)], K, 8, False)          # its lamp, then the mark over it
        if mark == 'c': S.lathe('metal', 0, 0, [(0.32, y + 0.95), (0.02, y + 1.4)], K, 9, False); S.lathe('metal', 0, 0, [(0.32, y + 1.5), (0.02, y + 1.95)], K, 9, False)
        elif mark == 'b': S.lathe('metal', 0, 0, [(0.27, y + 0.95), (0.27, y + 1.5)], bands[-1][0], 9)
        elif mark == 'o': S.lathe('metal', 0, 0, [(0.02, y + 0.95), (0.24, y + 1.05), (0.3, y + 1.25), (0.24, y + 1.45), (0.02, y + 1.55)], bands[-1][0], 9, False)
        else: [S.bar('metal', (-0.35 * e, 0, y + 0.95), (0.35 * e, 0, y + 1.55), 0.1, 0.1, Y, '') for e in (-1, 1)]
        S.tube('metal', [(0, 0, y + 0.7), (0, 0, y + 1.7)], 0.025, K, 5)
        for e in range(4): a = e * math.pi / 2 + 0.4; F.bar('metal', (0.9 * math.cos(a), 0.9 * math.sin(a), g + 1.1), (0.92 * math.cos(a), 0.92 * math.sin(a), g + 1.5), 0.08, 0.08, DARK, 'a')
        PLAN['solids'].append([x, z, 0, 0.85, 0.85, round(g + 4.5, 2)])
    for x, z, r, h, c in ((-6280.9, 1224.1, 1.75, 2.75, 0xc07a6e), (-6276.4, 1224.3, 1.75, 2.75, 0xc07a6e), (-6272.8, 1224.5, 1.7, 2.75, 0xa0614c), (-6210.4, 1229.2, 1.25, 2.5, 0xa0614c)):
        S = put('yard', x, z); g = ground(x, z); f = lambda y: dim(c, 0.9 + 0.2 * noise(x * 3, y, 0.7, 31)); S.lathe('rust', 0, 0, [(r, g - 0.1), (r, g + h * 0.33), (r * 1.02, g + h * 0.35), (r, g + h * 0.37), (r, g + h - 0.12), (r * 0.96, g + h)], c, 18); S.lathe('rust', 0, 0, [(0.35, g + h), (0.35, g + h + 0.12)], dim(c, 0.8), 8)
        for q in range(5): a = q * 1.257; S.lathe('rust', r * 0.62 * math.cos(a), r * 0.62 * math.sin(a), [(0.3, g + h), (0.3, g + h + 0.06)], dim(c, 0.85), 8)
        PLAN['solids'].append([x, z, 0, r * 0.88, r * 0.88, round(g + h, 2)])
    # the red float with its long pole, lying along the fence
    S = put('yard', -6184.5, 1232.4); g = ground(-6181, 1232.4); S.tube('metal', [(1.2, 0, g + 0.75), (3.6, 0.1, g + 0.75)], 0.72, 0xcf7a70, 11); S.tube('metal', [(3.6, 0.1, g + 0.75), (4.1, 0.1, g + 0.7)], 0.35, 0xcf7a70, 9); S.tube('metal', [(4.1, 0.1, g + 0.7), (8.6, 0.3, g + 0.35)], 0.13, 0xcf7a70, 7); S.tube('metal', [(0, 0, g + 0.6), (1.2, 0, g + 0.75)], 0.2, 0xcf7a70, 7); PLAN['solids'].append([-6182.1, 1232.4, 0, 1.6, 0.7, round(g + 1.4, 2)])
    # the playground: a soft floor in blues with waves across it
    from shapely.geometry import LineString, Polygon, box as sbox
    Q = Polygon([(-6171.6, 1265.6), (-6165, 1264.6), (-6160.5, 1265.2), (-6157.2, 1267.8), (-6156.4, 1272.2), (-6159.4, 1276.5), (-6157.5, 1281), (-6157.2, 1286.4), (-6160.5, 1289.4), (-6167.5, 1289.6), (-6172.4, 1286.5), (-6172.6, 1272)]).buffer(1.2).buffer(-1.2, quad_segs=6).buffer(-0.8).buffer(0.8, quad_segs=6)
    S = put('yard', 0, 0); Y0 = lambda x, z: max(2.9, ground(x, z)) + 0.06
    waves = [LineString([(x, z0 + 0.9 * math.sin(x * 0.75 + z0)) for x in [-6176 + 0.5 * i for i in range(50)]]).buffer(w) for z0, w in ((1268.5, 0.5), (1273.5, 0.8), (1279, 0.45), (1284.5, 0.75))]
    from shapely.ops import unary_union
    W_ = unary_union(waves)
    for A, c, dy in ((Q.difference(W_), 0x5b9bd0, 0), (Q.intersection(W_), 0x9fd0ea, 0)):
        for i in range(10):
            for j in range(14):
                q = A.intersection(sbox(-6175 + 2 * i, 1263 + 2 * j, -6173 + 2 * i, 1265 + 2 * j))
                for m in getattr(q, 'geoms', [q]):
                    if m.geom_type != 'Polygon' or m.area < 0.01: continue
                    import shapely
                    for t in shapely.constrained_delaunay_triangles(m).geoms: S.face('floor', [(x, z, Y0(x, z)) for x, z in list(t.exterior.coords)[:3]], lambda u, v, y, c=c: dim(c, 0.93 + 0.13 * noise(u, v, 2.3, 51)), (0, 0, 1))
    rim = list(Q.exterior.coords)
    for p, q in zip(rim, rim[1:]): S.bar('concrete', (*p, Y0(*p) + 0.01), (*q, Y0(*q) + 0.01), 0.14, 0.1, 0xcfccc4, 'az')
    # the wooden play boat, the climbing frame, the black vent, two springers
    (sx, sz), (bx, bz) = (-6162.0, 1287.2), (-6170.0, 1279.4); f = (bx - sx, bz - sz); S, F = Loc(KIT['yard'], (sx, sz), f, MID['yard']), Loc(KIT['yard_fine'], (sx, sz), f, MID['yard']); L = math.hypot(*f); g = 2.95
    H = Hull(S, F, L, table([(0, 1.45), (2, 1.7), (6, 1.7), (8.5, 1.2), (10.2, 0.45), (L, 0.05)]), table([(0, g + 1.0), (6, g + 0.95), (L, g + 1.3)]), lambda a: 0.75, lambda a: g + 0.05 + 0.6 * max(0, (a - 8) / 3.2) ** 2, lambda a: 2.4 - 1.1 * max(0, (a - 5) / 6), rake=(1.0, 0.2)); H.floor, H.inner = 0xc39a68, 0xcfa876
    H.draw([(g, g + 0.55, 0xc86a58, 2), (g + 0.55, None, WHITE, 3)], n=20); house(S, 1.8, 4.4, 2.2, g + 1.0, g + 2.9, 0xd9b98a, 0xa8764c, part='wood'); S.box('wood', 1.6, 4.7, -1.25, 1.25, g + 2.9, g + 3.0, 0xa8764c, ''); [panes(F, *p, g + 1.9, g + 2.5, 2, 0.25) for p in (((1.9, 1.1), (4.3, 1.1)), ((4.3, -1.1), (1.9, -1.1)))]
    S.lathe('metal', 5.6, 0, [(0.35, g + 1.0), (0.32, g + 3.4), (0.4, g + 3.45), (0.4, g + 3.65)], R, 10); pole(S, (7.2, 0, g + 1.0), (7.1, 0, g + 5.2), 0.1, 0.05, WOOD); [wire(F, (7.1, 0, g + 4.8), (7.2 + e, sd * 1.4, g + 1.8), col=0xe6d8b8, r=0.03) for sd in (-1, 1) for e in (-0.8, 0, 0.8)]; H.rail(8.2, 10.8, col=WOOD, rows=2, h=0.6, step=0.9); solid(S, L / 2, 0, L / 2 - 0.4, 1.6, g + 1.6)
    S, F = put('yard', -6163.9, 1272.0), put('yard_fine', -6163.9, 1272.0); g = ground(-6163.9, 1272)
    for a, b in ((-1.45, -1.45), (1.45, -1.45), (1.45, 1.45), (-1.45, 1.45)): S.bar('wood', (a, b, g - 0.1), (a, b, g + 3.4), 0.2, 0.2, 0x8a5a3c, 'a')
    for p, q in (((-1.45, -1.45), (1.45, -1.45)), ((1.45, -1.45), (1.45, 1.45)), ((1.45, 1.45), (-1.45, 1.45)), ((-1.45, 1.45), (-1.45, -1.45))):
        S.bar('wood', (*p, g + 3.35), (*q, g + 3.35), 0.16, 0.16, 0xe7e2d6, 'az'); [F.bar('sheet', (*p, g + h), (*q, g + h), 0.05, 0.05, ROPE, 'az') for h in (0.7, 1.4, 2.1, 2.8)]; [F.bar('sheet', tuple(a + (b - a) * t for a, b in zip(p, q)) + (g + 0.1,), tuple(a + (b - a) * t for a, b in zip(p, q)) + (g + 3.3,), 0.05, 0.05, ROPE, 'az') for t in (0.25, 0.5, 0.75)]
    PLAN['solids'].append([-6163.9, 1272, 0, 1.5, 1.5, round(g + 3.3, 2)])
    for x, z, c in ((-6169.5, 1268.8, 0x4c6fb8), (-6167.6, 1268.2, 0xe9a9c0)): S = put('yard', x, z); g = ground(x, z); S.lathe('metal', 0, 0, [(0.25, g), (0.25, g + 0.05), (0.12, g + 0.06), (0.14, g + 0.35)], STEEL, 8); S.lathe('sheet', 0, 0, [(0.05, g + 0.35), (0.42, g + 0.5), (0.45, g + 0.75), (0.25, g + 1.05), (0.02, g + 1.12)], c, 10, False)
    x, z, r, h = -6154.6, 1284.4, 1.15, 5.5; S = put('yard', x, z); g = ground(x, z); S.lathe('metal', 0, 0, [(r + 0.1, g - 0.1), (r + 0.1, g + 0.35), (r, g + 0.36), (r, g + h - 0.3), (r + 0.12, g + h - 0.28), (r + 0.12, g + h)], DARK, 18)
    for i in range(18): a = 2 * math.pi * i / 18; put('yard_fine', x, z).bar('metal', ((r + 0.03) * math.cos(a), (r + 0.03) * math.sin(a), g + 0.4), ((r + 0.03) * math.cos(a), (r + 0.03) * math.sin(a), g + h - 0.3), 0.09, 0.09, 0x4a4e58, 'az')
    PLAN['solids'].append([x, z, 0, r, r, round(g + h, 2)])


EDGE = lambda x: 1181.3 + 0.0535 * (x + 6274)               # the quay's edge (z), from the laser
TOP = 2.36
WEST = lambda z: -6057 + (1188 - z) * 0.034                # the pier's two sides (x)
EAST = lambda z: -6044.0 if z < 1215 else -6044.0 - (z - 1215) * 0.129


def quay():
    """The quay's own edge: granite, a yellow timber along it, bollards, power posts and lifebuoys, lamp masts, the café's
    containers on their green carpet, the round pen, the flag poles, the leading marks on the east quay."""
    def cope(S, p, q, inn, wall):
        """Two metres of the edge from p to q: the granite on top (0.7 m in along `inn`), the yellow timber on it, the wall in the water."""
        c = dim(0xb7b4ad, 0.93 + 0.12 * ((round(p[0] + p[1]) * 7) % 5) / 5); I = lambda e, t: (e[0] + inn[0] * t, e[1] + inn[1] * t, TOP)
        S.face('concrete', [I(p, 0), I(q, 0), I(q, 0.7), I(p, 0.7)], c, (0, 0, 1))
        S.face('concrete', [(*p, -1.4), (*q, -1.4), (*q, TOP), (*p, TOP)], lambda u, v, y: dim(c, 0.5 + 0.45 * min(1, max(0, y + 0.3) / 2.4)), wall)
    def timber(S, p, q, inn): S.bar('metal', (p[0] + inn[0] * 0.24, p[1] + inn[1] * 0.24, TOP + 0.09), (q[0] + inn[0] * 0.24, q[1] + inn[1] * 0.24, TOP + 0.09), 0.2, 0.2, YELLOW, '')
    def bollard(S, x, z): S.lathe('metal', x, z, [(0.3, TOP), (0.3, TOP + 0.05), (0.17, TOP + 0.1), (0.16, TOP + 0.32), (0.34, TOP + 0.38), (0.36, TOP + 0.48), (0.2, TOP + 0.55)], YELLOW, 10)
    def post(S, F, x, z): S.box('metal', x - 0.35, x + 0.35, z - 0.25, z + 0.25, TOP, TOP + 1.15, WHITE); F.box('metal', x - 0.25, x + 0.25, z + 0.24, z + 0.27, TOP + 0.3, TOP + 0.95, 0xcfd3d6, 'b'); PLAN['solids'].append([round(x, 2), round(z, 2), 0, 0.36, 0.26, TOP + 1.15])
    def buoy(S, F, x, z, way): S.bar('metal', (x, z, TOP), (x, z, TOP + 1.5), 0.1, 0.1, 0xc65a4c, 'a'); ring(S, x + way[0] * 0.08, z + way[1] * 0.08, TOP + 1.1, 0.33, way)
    def stones(S, P):
        """Granite setts, a little lighter and darker from stretch to stretch."""
        S.face('setts', [(*q, TOP) for q in P], lambda u, v, y: dim(0xb9b7b1, 0.9 + 0.2 * noise(u, v, 9.0, 41)), (0, 0, 1), uv=P)
    xs = list(range(-6286, -6057, 8)) + [-6057]
    for x0, x1 in zip(xs, xs[1:]):
        k = 'toll' if x0 >= -6158 else 'yard'; S, F = put(k, 0, 0), put(k + '_fine', 0, 0); n = 4 if x1 - x0 == 8 else 3; south = 1208.6 if x1 <= -6170 else 1210.1
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; cope(S, (a, EDGE(a)), (b, EDGE(b)), (0, 1), (0, -1, 0))
            for j in range(4):
                f = lambda x, t: (x, EDGE(x) + 0.7 + (south - EDGE(x) - 0.7) * t)
                if i % 2 == 0 and i + 2 <= n: B = x0 + (x1 - x0) * (i + 2) / n; stones(S, [f(a, j / 4), f(B, j / 4), f(B, j / 4 + 0.25), f(a, j / 4 + 0.25)])
                elif i == n - 1 and n % 2: stones(S, [f(a, j / 4), f(b, j / 4), f(b, j / 4 + 0.25), f(a, j / 4 + 0.25)])
        timber(S, (x0 + 0.3, EDGE(x0 + 0.3)), (x1 - 0.3, EDGE(x1 - 0.3)), (0, 1))
        if (x0 // 8) % 2: bollard(S, x0 + 4, EDGE(x0 + 4) + 0.95)
        if (x0 // 8) % 5 == 2: post(S, F, x0 + 1.6, EDGE(x0 + 1.6) + 1.2)
        if (x0 // 8) % 7 == 3: buoy(S, F, x0 + 6.4, EDGE(x0 + 6.4) + 1.0, (0, 1))
    # the pier out from its corner, and the quay's east side
    S, F = put('toll', 0, 0), put('toll_fine', 0, 0); Z = [1119] + list(range(1124, 1240, 4)) + [1240]; C = EDGE(-6057)
    for i, (z0, z1) in enumerate(zip(Z, Z[1:])):
        cope(S, (EAST(z0), z0), (EAST(z1), z1), (-1, 0), (1, 0, 0)); timber(S, (EAST(z0), z0 + 0.15), (EAST(z1), z1 - 0.15), (-1, 0))
        w = lambda z: WEST(z) + 0.7 if z < C else -6057.0
        if z0 < C:
            e = min(z1, C); cope(S, (WEST(z0), z0), (WEST(e), e), (1, 0), (-1, 0, 0)); timber(S, (WEST(z0), z0 + 0.15), (WEST(e), e - 0.15), (1, 0))
            if i % 3 == 1: bollard(S, WEST(z0) + 0.95, z0 + 2)
        for t in (0, 0.5):
            if z0 < 1210: g = lambda z, t: (w(z) + (EAST(z) - 0.7 - w(z)) * t, z); e = min(z1, 1210.1); stones(S, [g(z0, t), g(z0, t + 0.5), g(e, t + 0.5), g(e, t)])
            elif t: stones(S, [(-6050, z0), (EAST(z0) - 0.7, z0), (EAST(z1) - 0.7, z1), (-6050, z1)])
        if i % 4 == 2: bollard(S, EAST(z0) - 0.95, z0 + 2)
        if i % 8 == 5: post(S, F, EAST(z0) - 1.3, z0 + 1); buoy(S, F, EAST(z0) - 1.1, z0 + 3, (-1, 0))
        if i % 5 == 1 and z0 < 1215:                         # a lamp and a bench
            x, z = -6050.5, z0 + 1; S.lathe('metal', x, z, [(0.12, TOP), (0.1, TOP + 0.5), (0.06, TOP + 5.6)], 0x8f98a2, 7, False); S.bar('metal', (x, z, TOP + 5.6), (x + 1.1, z, TOP + 5.75), 0.07, 0.07, 0x8f98a2, 'a'); S.box('metal', x + 0.7, x + 1.4, z - 0.14, z + 0.14, TOP + 5.68, TOP + 5.8, 0x8f98a2, ''); S.face('lamp', [(x + 0.75, z - 0.11, TOP + 5.67), (x + 1.35, z - 0.11, TOP + 5.67), (x + 1.35, z + 0.11, TOP + 5.67), (x + 0.75, z + 0.11, TOP + 5.67)], 0xfff0d2, (0, 0, -1), True)
            PLAN['solids'].append([x, z, 0, 0.14, 0.14, TOP + 4]); S.box('wood', x - 0.3, x + 0.3, z + 1.6, z + 4.4, TOP + 0.36, TOP + 0.5, 0x8f6a4a, ''); [S.box('metal', x - 0.25, x + 0.25, z + q - 0.06, z + q + 0.06, TOP, TOP + 0.36, DARK, 't') for q in (1.9, 4.1)]; PLAN['solids'].append([x, z + 3, 0, 0.3, 1.4, TOP + 0.5])
    cope(S, (WEST(1119), 1119), ((WEST(1119) + EAST(1119)) / 2, 1119), (0, 1), (0, -1, 0)); cope(S, ((WEST(1119) + EAST(1119)) / 2, 1119), (EAST(1119), 1119), (0, 1), (0, -1, 0))
    S.box('wood', -6063.4, -6057.1, 1178.2, 1181.8, 1.25, 1.6, 0xa3978c, '')                          # (the floating stage off the bow)
    # the ship's ropes to the bollards
    E = lambda x: (x, EDGE(x) + 0.95, TOP + 0.35); F = put('toll_fine', 0, 0)
    for p, q in (((-6140.6, 1181.5, 4.7), -6150), ((-6139.4, 1182.6, 4.7), -6134), ((-6127.0, 1186.8, 4.4), -6134), ((-6126.2, 1187.2, 4.4), -6118), ((-6086.5, 1189.3, 4.9), -6102), ((-6076.0, 1187.4, 5.3), -6086), ((-6074.4, 1186.8, 5.4), -6070), ((-6067.8, 1184.0, 5.8), -6070)):
        t = E(8 * round((q - 4) / 8) + 4); wire(F, p, t, 0.7, 0.05, ROPE, 6, 'sheet')
    # lamp masts: a grey pole 20 m high with a frame of floodlights
    for x, z in ((-6148.4, 1229.6), (-6084.1, 1233.0), (-6213.7, 1226.0), (-6278.7, 1222.3)):
        k = 'toll' if x > -6158 else 'yard'; S = put(k, x, z); g = ground(x, z); S.lathe('metal', 0, 0, [(0.42, g - 0.1), (0.42, g + 0.9), (0.26, g + 0.95), (0.2, g + 10), (0.12, g + 20.2)], 0xa9b0b8, 9, False); S.bar('metal', (-0.95, 0, g + 20.2), (0.95, 0, g + 20.2), 0.12, 0.12, 0xa9b0b8, '')
        for a in (-0.8, -0.27, 0.27, 0.8): S.box('metal', a - 0.2, a + 0.2, -0.35, 0.25, g + 20.25, g + 20.5, 0x9aa1a9, ''); S.face('lamp', [(a - 0.17, -0.3, g + 20.235), (a + 0.17, -0.3, g + 20.235), (a + 0.17, 0.2, g + 20.235), (a - 0.17, 0.2, g + 20.235)], 0xfff0d2, (0, 0, -1), True)
        PLAN['solids'].append([x, z, 0, 0.4, 0.4, round(g + 6, 2)])
    # the round pen of steel slats, the shed and the bins in it
    x, z, r = -6075.2, 1207.6, 5.6; S, F = put('toll', x, z), put('toll_fine', x, z); g = 2.35; n = 40
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 0.84) / n; rr = r + (0.07 if i % 2 else 0); A = [(rr * math.cos(t), rr * math.sin(t)) for t in (a, b)]; o = (math.cos((a + b) / 2), math.sin((a + b) / 2))
        for q, s in ((0.03, 1), (-0.03, -1)): S.face('metal', [(A[0][0] + o[0] * q, A[0][1] + o[1] * q, g + 0.08), (A[1][0] + o[0] * q, A[1][1] + o[1] * q, g + 0.08), (A[1][0] + o[0] * q, A[1][1] + o[1] * q, g + 3.25), (A[0][0] + o[0] * q, A[0][1] + o[1] * q, g + 3.25)], dim(0x5f6f82, 0.88 + 0.2 * ((i * 7) % 9) / 9), (o[0] * s, o[1] * s, 0))
        F.bar('metal', (r * 0.985 * math.cos(a), r * 0.985 * math.sin(a), g), (r * 0.985 * math.cos(a), r * 0.985 * math.sin(a), g + 3.1), 0.08, 0.08, DARK, 'az')
    S.box('metal', -3.6, 3.7, -0.6, 4.0, g, g + 3.05, 0xb9bec4); S.box('metal', -3.7, 3.8, -0.7, 4.1, g + 3.05, g + 3.17, 0x7f8790, ''); [S.box('sheet', a - 0.6, a + 0.6, -2.7, -1.6, g, g + 1.2, c) for a, c in ((-3.0, 0x8fae78), (-1.5, 0x8fae78), (0.3, 0x63b295), (2.2, 0x8fae78))]
    for i in range(4): a = i * math.pi / 2; PLAN['solids'].append([round(x + math.cos(a) * (r - 0.6), 2), round(z + math.sin(a) * (r - 0.6), 2), round(-a + math.pi / 2, 3), r * 0.75, 0.6, g + 3.2])
    # the café: two containers in wood on a green carpet, benches, trees in boxes
    S, F = put('toll', 0, 0), put('toll_fine', 0, 0)
    x0, x1 = -6157.4, -6135.8; S.face('lawn', [(x0, EDGE(x0) + 1.6, TOP + 0.05), (x1, EDGE(x1) + 1.6, TOP + 0.05), (x1, 1197.2, TOP + 0.05), (x0, 1197.2, TOP + 0.05)], 0xc2ecb4, (0, 0, 1))
    def container(a0, a1, b0, b1, wall, roof, open_):
        g = TOP; S.box('boards', a0, a1, b0, b1, g + 0.08, g + 2.75, wall, 'b'); S.box('metal', a0 - 0.12, a1 + 0.12, b0 - 0.12, b1 + 0.12, g + 2.75, g + 2.92, roof, ''); PLAN['solids'].append([(a0 + a1) / 2, (b0 + b1) / 2, 0, (a1 - a0) / 2, (b1 - b0) / 2, g + 2.9])
        for p, q in open_: panes(S, p, q, g + 1.0, g + 2.2, 2, 0.15, 0.04, WARM, 'lamp', rim=BLACK)
    WARM = 0xf0c9a0
    container(-6157.2, -6154.6, 1189.8, 1196.2, 0xb58c66, 0x8d959d, [((-6154.6, 1195.4), (-6154.6, 1191.6))]); container(-6151.6, -6145.4, 1191.4, 1194.0, 0xa67f5c, 0x565a62, [((-6147, 1194.0), (-6150.4, 1194.0))])
    for x, z in ((-6143.4, 1192.2), (-6143.4, 1194.6), (-6139.6, 1192.6), (-6139.6, 1195.0), (-6149, 1195.9)):
        S.box('wood', x - 0.9, x + 0.9, z - 0.35, z + 0.35, TOP + 0.72, TOP + 0.78, 0xc79a68, ''); [S.box('wood', x - 0.9, x + 0.9, z + e * 0.7 - 0.14, z + e * 0.7 + 0.14, TOP + 0.42, TOP + 0.47, 0xc79a68, '') for e in (-1, 1)]; [F.bar('wood', (x + a, z - 0.75, TOP), (x + a, z + 0.75, TOP), 0.08, 0.08, 0x9a744c, '') or F.bar('wood', (x + a, z, TOP), (x + a, z, TOP + 0.72), 0.1, 0.1, 0x9a744c, 'az') for a in (-0.7, 0.7)]
    # the flag poles in two rows
    for x in (-6138.6, -6087.9):
        for i, z in enumerate((1238.6, 1243.7, 1248.75, 1253.8, 1258.9)):
            S, F = put('toll', x, z), put('toll_fine', x, z); g = ground(x, z); S.lathe('metal', 0, 0, [(0.16, g - 0.1), (0.16, g + 0.2), (0.075, g + 0.24), (0.045, g + 11.4), (0.09, g + 11.42), (0.02, g + 11.6)], 0xeeeeec, 7, False); c = (0xe6e4f2, 0x9fc0e6, 0xf3e6a8, 0xf2f3f1, 0xc9d9ee)[i]
            m = 7; q = lambda j: (0.06 + 0.3 * j, 0.16 * math.sin(j * 0.9 + i) * min(1, j / 2))
            for j in range(m): p, s = q(j), q(j + 1); d = 0.06 * j; S.face('sheet', [(*p, g + 9.9 - d), (*s, g + 9.84 - d), (*s, g + 11.2 - d), (*p, g + 11.26 - d)], lambda u, v, y, c=c, j=j: dim(c, 0.95 + 0.09 * math.cos(j * 0.9 + i)), (0, 1, 0))
            PLAN['solids'].append([x, z, 0, 0.12, 0.12, round(g + 4, 2)])
    # the east quay: a yellow buoy lying down, a leading mark on three legs, the red and white lantern house, two mines
    S, F = put('toll', -6052.5, 1210), put('toll_fine', -6052.5, 1210); g = ground(-6052.5, 1210); S.tube('metal', [(-0.2, -1.3, g + 0.6), (0.0, 0.9, g + 0.6)], 0.58, YELLOW, 11); S.tube('metal', [(0, 0.9, g + 0.6), (0.05, 1.2, g + 0.6)], 0.4, YELLOW, 9); PLAN['solids'].append([-6052.6, 1209.9, 1.48, 1.5, 0.5, round(g + 1.1, 2)])
    S, F = put('toll', -6057, 1247), put('toll_fine', -6057, 1247); g = ground(-6057, 1247); pole(S, (0, 0, g), (0, 0, g + 9.4), 0.16, 0.11, 0x8a7a64); [S.bar('wood', (1.7 * math.cos(a), 1.7 * math.sin(a), g - 0.1), (0.1 * math.cos(a), 0.1 * math.sin(a), g + 5.2), 0.18, 0.18, 0x8a7a64, 'az') for a in (0.3, 2.4, 4.5)]
    S.lathe('metal', 0, 0, [(0.36, g + 9.4), (0.36, g + 10.1), (0.46, g + 10.12), (0.05, g + 10.55)], 0xc65a4c, 9, False); [F.bar('metal', (0.2, -0.2, g + 0.5 + i * 0.4), (0.2, 0.2, g + 0.5 + i * 0.4), 0.03, 0.03, DARK, 'az') for i in range(22)]; PLAN['solids'].append([-6057, 1247, 0, 1.2, 1.2, round(g + 5, 2)])
    S, F = put('toll', -6053, 1254), put('toll_fine', -6053, 1254); g = ground(-6053, 1254); R = 0xc65a4c; S.lathe('metal', 0, 0, [(1.75, g - 0.1), (1.7, g + 1.5), (1.86, g + 1.55), (1.86, g + 1.65)], R, 14); S.lathe('glass', 0, 0, [(1.5, g + 1.65), (1.5, g + 3.1)], 0x9cb4c4, 14, False); S.lathe('metal', 0, 0, [(1.78, g + 3.1), (1.72, g + 3.2), (1.35, g + 3.75), (0.7, g + 4.15), (0.22, g + 4.3), (0.22, g + 4.6), (0.03, g + 4.75)], R, 14, False)
    for i in range(14): a = 2 * math.pi * i / 14; S.bar('metal', (1.53 * math.cos(a), 1.53 * math.sin(a), g + 1.65), (1.53 * math.cos(a), 1.53 * math.sin(a), g + 3.1), 0.1, 0.1, WHITE, 'az')
    PLAN['solids'].append([-6053, 1254, 0, 1.6, 1.6, round(g + 3.6, 2)])
    for z in (1261, 1267):
        S, F = put('toll', -6051, z), put('toll_fine', -6051, z); g = ground(-6051, z); S.lathe('metal', 0, 0, [(0.36, g - 0.05), (0.3, g + 0.4), (0.5, g + 0.6), (0.62, g + 0.95), (0.5, g + 1.35), (0.25, g + 1.52), (0.02, g + 1.56)], 0x4a4e56, 12, False)
        for i in range(7): a = i * 0.9; e = 0.35 + 0.5 * (i % 2); p = (0.6 * math.cos(a) * math.cos(e), 0.6 * math.sin(a) * math.cos(e), g + 0.95 + 0.6 * math.sin(e)); F.bar('metal', p, (p[0] * 1.35, p[1] * 1.35, g + 0.95 + (p[2] - g - 0.95) * 1.35), 0.09, 0.09, 0x4a4e56, 'a')
        PLAN['solids'].append([-6051, z, 0, 0.6, 0.6, round(g + 1.5, 2)])


toll(); minehunter(); patrol(); camouflaged(); cutter(); trawler(); moored(); yard_things(); quay()

if __name__ == '__main__':
    for n in MID:
        a, b = KIT[n], KIT[n + '_fine']; a.shade(1.2, 32, 0.7); b.shade(0.35, 12, 0.45, others=[a])
    write('harbour', KIT)
    PLAN['at'] = MID; PLAN['top'] = TOP; PLAN['edge'] = [-6274, 1181.3, 0.0535]; PLAN['west'] = [-6057, 1188, -0.034]; PLAN['east'] = [-6044, 1215, -0.129]; r = lambda *p: [round(q, 2) for q in p]
    PLAN['quay'] = [r(-6286, EDGE(-6286)), r(-6057.25, EDGE(-6057.25)), r(WEST(1119) - 0.04, 1119), r(-6044, 1119), r(-6044, 1215), r(EAST(1240), 1240), r(-6050, 1240), r(-6050, 1210.1), r(-6170, 1210.1), r(-6170, 1208.6), r(-6286, 1208.6)]
    with open(os.path.join(ROOT, 'src', 'world', 'tln', 'harbourplan.json'), 'w') as fh: fh.write(json.dumps(PLAN, separators=(',', ':')).replace('],[', '],\n[') + '\n')
    print(len(PLAN['solids']), 'solids')
