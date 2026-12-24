"""Plain town houses of any age as they are in the street photographs, round the Helsinki Thunder lap (24 Dec 2026): what thunder_*.py are written with.

The map has each of these houses as an outline and a height off the laser flight, all of them in the shared recipe's clothes (tools/tartu/houses.py). Here a
house keeps its outline (a `Block`), and each side of it is a `Side`: a wall with its windows cut into it, as deep as they are, a pane with a room
behind it in each (the shared picture `panes`), and its frames, bars, rails and gutters in the kit drawn from near only.

    B = Block(S, k, f, 216, 926, 8431)              # the map's house 216 near (926, 8431), taken out of the drawing
    for w in B.sides(): w.wall('brick', 0xb5654f, w.grid(4.2, 6, 3.6, 4.0, 1.8, 0.9), depth=0.25)
    B.roof(0x8d8a86); B.coping(0xc9c6c0)

What a car meets stays the map's own walls: nothing here is solid.
"""
import json
import math
import os
import random

import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import hel
from hel import M, Kit, Site, dim, mixed                          # noqa: F401
import citytowers as C
import parts

SHAPE = json.load(open(os.path.join(hel.ROOT, 'src', 'world', 'hel', 'thunder-shape.json'))); LAP = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in list(zip(SHAPE['L'], SHAPE['R']))[::4]]
HOLD = 0.72                                                        # (how far their colours go to the game's pastels: brick stays brick)
parts.hold(HOLD)
WHITE, PALE, STEEL, DARK, TAR = 0xf1efe9, 0xc9ccce, 0x8b949e, 0x33383f, 0x77736f
BRICK, GLASS = 0xb46a53, 0x46535f


class Side(C.Wall):
    """One side of a house from its foot to its top. s runs along it from its left end seen from the street."""

    def __init__(self, B, a, b, y0, y1, out=True):
        # a to b with the house on the right hand seen from above with z down... whichever way they come, n looks out of the house
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
        if B.holds((a[0] + b[0]) / 2 + n[0] * 0.05, (a[1] + b[1]) / 2 + n[1] * 0.05): n = (-n[0], -n[1])
        t = (n[1], -n[0]); d = a[0] * n[0] + a[1] * n[1]; s0 = min(a[0] * t[0] + a[1] * t[1], b[0] * t[0] + b[1] * t[1])
        super().__init__(B.k, n, d, s0, Polygon([(0, y0), (L, y0), (L, y1), (0, y1)]), B.S.o); self.B, self.f = B, B.f; self.L = L
        self.deg = math.degrees(math.atan2(n[1], n[0])); self.gs = [M.ground(*self.at(L * i / 6, 0.8)) for i in range(7)]; self.g = min(self.gs)

    def seen(self, far=95):
        """Whether somebody on the lap has this side before them (its two ends or its middle, from within `far` metres)."""
        return any((x - p[0]) * self.n[0] + (z - p[1]) * self.n[1] > 1.5 and math.hypot(x - p[0], z - p[1]) < far for p in (self.mid, self.at(0), self.at(self.L)) for x, z in LAP)

    def looks(self, deg, within=25): return abs((self.deg - deg + 180) % 360 - 180) < within
    def near(self, x, z, r): return math.hypot(self.mid[0] - x, self.mid[1] - z) < r
    def yg(self, s): q = min(5.999, max(0, s / self.L * 6)); i = int(q); return self.gs[i] + (self.gs[i + 1] - self.gs[i]) * (q - i)

    # ---- where the windows are
    def grid(self, y0, rows, row, bay, w, h, sill=0.9, m=0.0, m1=None, skip=None):
        """Windows w by h, one a bay, `rows` floors of `row` from y0 up, `sill` over each floor; m, m1: what is left free at the ends."""
        m1 = m if m1 is None else m1; l = self.L - m - m1; n = max(1, round(l / bay)); b = l / n; w = min(w, b - 0.12)
        return [(m + (i + 0.5) * b - w / 2, m + (i + 0.5) * b + w / 2, y0 + j * row + sill, y0 + j * row + sill + h) for j in range(rows) for i in range(n) if l > w and not (skip and skip(i, j, n))]

    def ribbon(self, y0, rows, row, h, sill=0.9, m=0.4, m1=None):
        return [(m, self.L - (m if m1 is None else m1), y0 + j * row + sill, y0 + j * row + sill + h) for j in range(rows) if self.L > 2 * m + 0.6]

    # ---- the wall itself
    def tone(self, col, foot=0.84, top=None):
        top = top or self.y1
        return lambda u, v, y: dim(col, foot + (1 - foot) * min(1, max(0, (y - self.g) / 1.4)) - 0.05 * max(0, 1 - (top - y) / 1.2 if y < top else 1) + 0.015 * math.sin(u * 0.7 + v * 0.9))

    def wall(self, part, col, rects=(), Z=None, depth=0.2, o=0.0, reveal=None, **win):
        """The wall over its zone Z with those windows [(s0, s1, y0, y1)...] cut in, `depth` deep; what else: `pane`."""
        Z = self.poly if Z is None else Z; rects = [tuple(round(q, 3) for q in r) for r in rects]      # (to the millimetre, as `traps` cuts: a sliver left beside a window would join its column up)
        R = [r for r in rects if Z.buffer(0.02).contains(box(r[0], r[2], r[1], r[3]))]
        self.face(part, Z.difference(unary_union([box(r[0], r[2], r[1], r[3]) for r in R])) if R else Z, self.tone(col) if isinstance(col, int) else col, o)
        c = reveal or (dim(col, 0.9) if isinstance(col, int) else 0xc0bcb6)
        if R and not self.seen(): depth = 0.0; win = {**win, 'nx': 1, 'ny': 1, 'sill': None, 'cell': 2.6}          # (a side nobody on the lap sees keeps its windows, flat)
        for i, r in enumerate(R): self.hole(part, *r, c, o, depth); self.pane(*r, o - depth, seed=i, **win)
        return R

    def hole(self, part, s0, s1, y0, y1, col, o, d):
        P, k = self.P, self.k; I = o - d
        if d <= 0.01: return
        for pts, out, c in (([P(s0, o, y0), P(s0, I, y0), P(s0, I, y1), P(s0, o, y1)], self.T, 0.9), ([P(s1, o, y0), P(s1, I, y0), P(s1, I, y1), P(s1, o, y1)], self.W, 0.9),
                            ([P(s0, o, y0), P(s1, o, y0), P(s1, I, y0), P(s0, I, y0)], (0, 0, 1), 1.06), ([P(s0, o, y1), P(s1, o, y1), P(s1, I, y1), P(s0, I, y1)], (0, 0, -1), 0.7)):
            k.face(part, pts, dim(col, c), out)

    def pane(self, s0, s1, y0, y1, o, seed=0, frame=WHITE, nx=1, ny=1, fw=0.07, lo=0x9aa5b2, hi=0xd3dae4, kind='panes', cell=1.7, sill=None, glass=GLASS):
        """What fills a window: its glass with rooms behind, the frame and its bars before it (from near only), a sheet or stone sill."""
        P = self.P; r = random.Random(f'{self.mid[0]:.0f} {s0:.1f} {y0:.1f} {seed}'); N = self.N
        if kind == 'panes':                                          # (the rooms of the picture: a cell is a window with its spandrel and posts, its glass alone is taken)
            n = max(1, round((s1 - s0) / cell)); b = (s1 - s0) / n
            for i in range(n):
                c, j = r.randrange(8), r.randrange(8); q = lambda a, v: (c + 0.07 + 0.86 * a, j + 0.17 + 0.68 * v); a, e = s0 + i * b, s0 + (i + 1) * b
                self.k.face('panes', [P(a, o, y0), P(e, o, y0), P(e, o, y1), P(a, o, y1)], lambda u, v, y: mixed(hi, lo, min(1, max(0, (y - y0) / (y1 - y0))) * 0.85), N, lit=True, uv=[q(0, 0), q(1, 0), q(1, 1), q(0, 1)])
        else: self.k.face('glass', [P(s0, o, y0), P(s1, o, y0), P(s1, o, y1), P(s0, o, y1)], lambda u, v, y: mixed(glass, 0x7d8b98, (y1 - y) / (y1 - y0) * 0.5), N)
        if frame is not None:
            q = o + 0.035; g = lambda a, e, c, d: self.f.face('metal', [P(a, q, c), P(e, q, c), P(e, q, d), P(a, q, d)], frame, N)
            g(s0, s1, y0, y0 + fw); g(s0, s1, y1 - fw, y1); g(s0, s0 + fw, y0, y1); g(s1 - fw, s1, y0, y1)
            for i in range(1, nx): s = s0 + (s1 - s0) * i / nx; g(s - fw * 0.45, s + fw * 0.45, y0, y1)
            for i in range(1, ny): y = y0 + (y1 - y0) * i / ny; g(s0, s1, y - fw * 0.45, y + fw * 0.45)
        if sill is not None: self.small(lambda: self.box('metal', s0 - 0.06, s1 + 0.06, o, o + (0.26 if o < -0.05 else 0.09), y0 - 0.05, y0, sill, ''))

    def small(self, fn):
        """What fn draws goes to the kit drawn from near only."""
        k, self.k = self.k, self.f
        try: fn()
        finally: self.k = k

    def slats(self, s0, s1, y0, y1, o, n, col, w=0.55):
        """Level blades before a window or an opening, from near only: flat strips, w of each step."""
        h = (y1 - y0) / n
        for i in range(n): a = y0 + (i + 0.5 - w / 2) * h; self.f.face('metal', [self.P(s0, o, a), self.P(s1, o, a), self.P(s1, o, a + h * w), self.P(s0, o, a + h * w)], col, self.N)

    def line(self, y, h, p, col, part='plaster', s0=0.0, s1=None):
        """A band or a ledge along the wall, y its foot."""
        self.box(part, s0 - (p if s0 == 0 else 0), (self.L if s1 is None else s1) + (p if s1 is None else 0), 0, p, y, y + h, col, '')

    def pier(self, s, w, p, y0, y1, col, part='plaster'): self.box(part, s - w / 2, s + w / 2, 0, p, y0, y1, col, 'b')
    def bars(self, s0, s1, y, h=1.0, col=STEEL, o=0.05, step=0.2):
        """A French balcony before a window: two rails and thin bars, flat, from near only."""
        g = lambda a, e, c, d: self.f.face('metal', [self.P(a, o, c), self.P(e, o, c), self.P(e, o, d), self.P(a, o, d)], col, self.N); g(s0, s1, y + h - 0.05, y + h); g(s0, s1, y + 0.04, y + 0.08)
        n = max(1, round((s1 - s0) / step)); [g(s0 + (s1 - s0) * i / n - 0.01, s0 + (s1 - s0) * i / n + 0.01, y + 0.08, y + h - 0.05) for i in range(n + 1)]

    def pipe(self, s, y0, y1, col=0x8d9094): self.small(lambda: self.box('metal', s - 0.06, s + 0.06, 0.03, 0.15, y0, y1, col))

    def rail(self, s0, s1, o, y, h=1.05, col=STEEL, step=1.5, bars=0.0):
        """A rail along the wall's top or a balcony's edge, from near only; bars: thin uprights that far apart."""
        k, P = self.f, self.P
        for q in (h, h * 0.52): k.bar('metal', P(s0, o, y + q), P(s1, o, y + q), 0.045, 0.045, col)
        n = max(1, round((s1 - s0) / step))
        for i in range(n + 1): s = s0 + (s1 - s0) * i / n; k.bar('metal', P(s, o, y), P(s, o, y + h), 0.045, 0.045, col, skip='az')
        if bars:
            for i in range(int((s1 - s0) / bars)): s = s0 + (i + 0.5) * bars; k.face('metal', [P(s - 0.012, o, y + 0.1), P(s + 0.012, o, y + 0.1), P(s + 0.012, o, y + h), P(s - 0.012, o, y + h)], col, self.N)


class Block:
    """A house: its outline (world x, z), its foot and its top. From the map's house `base` near (x, z), or from an outline of one's own."""

    def __init__(self, S, k, f, base=None, x=0, z=0, r=75, poly=None, y0=None, top=None, simp=0.6, hide=True, reach=0, part=None):
        self.S, self.k, self.f = S, k, f
        if poly is None:
            Q, N, K = M.house(base, x, z, r); G = []
            for q in Q[K == 1]:
                e = np.cross(q[1] - q[0], q[2] - q[0])
                if abs(e[1]) > 0.05 and (part is None or part(q.mean(0))): G.append(Polygon([(p[0], p[2]) for p in q]).buffer(0.06, join_style=2))
            U = unary_union(G).buffer(0.5, join_style=2).buffer(-0.56, join_style=2); poly = max(getattr(U, 'geoms', [U]), key=lambda g: g.area)
            poly = Polygon(poly.exterior, [h for h in poly.interiors if Polygon(h).area > 12]).simplify(simp)
            top = top if top is not None else round(float(max(q[:, 1].max() for q in Q[K == 1])), 2)
            if hide:
                S.house(base, x, z, hide=True, r=r, reach=reach); h = S.houses[-1]; far = max(math.hypot(a - h['x'], b - h['z']) for a, b in poly.exterior.coords)
                S.clear(*list(poly.simplify(1.2).exterior.coords)[:-1])                  # (the shop signs of the map's own house go with it: tools/hel/shops.py marks)
                if not reach and far > 42: h['reach'] = math.ceil(far) + 3                # (the game hides 45 m round a house's middle, and a long one goes on past that)
        self.poly, self.top = orient(poly, -1), top; self.y0 = y0
        if self.y0 is None: self.y0 = min(M.ground(*c) for c in self.poly.exterior.coords) - 0.7

    def holds(self, x, z): return self.poly.contains(Point(x, z))

    def sides(self, y0=None, y1=None, shortest=0.4):
        out = []
        for r in [self.poly.exterior, *self.poly.interiors]:
            c = list(r.coords)
            for a, b in zip(c, c[1:]):
                if math.hypot(b[0] - a[0], b[1] - a[1]) >= shortest: out.append(Side(self, a, b, self.y0 if y0 is None else y0, self.top if y1 is None else y1))
        return out

    def upper(self, d, y0, y1, poly=None):
        """A storey set back d metres from this one's edge (or over an outline of its own), y0 to y1."""
        p = poly if poly is not None else self.poly.buffer(-d, join_style=2); p = max(getattr(p, 'geoms', [p]), key=lambda g: g.area)
        return Block(self.S, self.k, self.f, poly=p.simplify(0.3), y0=y0, top=y1)

    def uv(self, c): return [self.S.uv(p) for p in c]

    def roof(self, col=TAR, y=None, part='concrete', poly=None, holes=()):
        """A flat roof, its tar a little uneven."""
        y = self.top if y is None else y; P = poly or self.poly
        for h in holes: P = P.difference(h)
        for c in C.traps(P): self.k.face(part, [(*self.S.uv(p), y) for p in c], lambda u, v, y: dim(col, 0.95 + 0.05 * math.sin(u * 0.19 + v * 0.31) + 0.03 * math.sin(u * 0.8 - v * 0.6)), (0, 0, 1))

    def rim(self, prof, col, part='metal', poly=None, fine=False):
        """A moulding all along the outline: prof [(out, y)...] from its foot up."""
        T = hel.Turn(self.f if fine else self.k, (0, 0), 0.0); P = orient(poly or self.poly, -1)
        for h in [P.exterior, *P.interiors]: T.mould(self.uv(list(h.coords)[:-1]), prof, col, part=part, long=14)

    def coping(self, col=PALE, h=0.3, out=0.1, back=0.35, y=None, part='metal'):
        y = self.top if y is None else y; self.rim([(0, y - h * 0.5), (out, y - h * 0.5), (out, y + h * 0.5), (-back, y + h * 0.5), (-back, y)], col, part)

    def rail(self, d=0.6, y=None, h=1.05, col=STEEL, step=2.4):
        p = self.poly.buffer(-d, join_style=2); p = max(getattr(p, 'geoms', [p]), key=lambda g: g.area); C.rail(self.f, self.S, list(p.exterior.coords), self.top if y is None else y, h, col, step)

    def skirt(self, d, y0, y1, col, part='pantiles', over=0.45):
        """A sloping roof all round: from `over` outside the wall at y0 to d inside it at y1."""
        self.rim([(0, y0 - 0.12), (over, y0 - 0.2), (over, y0), (-d, y1)], col, part)

    def deck(self, deg): return C.Deck(self.k, self.S, deg)


def awning(w, s0, s1, y, out, col, part='metal', t=0.18, posts=0, pc=DARK, g=None):
    """A flat canopy over a door."""
    w.box(part, s0, s1, 0, out, y, y + t, col, '')
    for i in range(posts): s = s0 + 0.2 + (s1 - s0 - 0.4) * (i / max(1, posts - 1)); w.f.bar('metal', w.P(s, out - 0.2, (w.g if g is None else g) - 0.1), w.P(s, out - 0.2, y), 0.09, 0.09, pc, skip='az')


def flag(S, f, x, z, y, h=9.0, col=0xf2f2f0, cross=0x3b5c93, wind=0.6):
    """A flagpole with a slack flag on it."""
    u, v = S.uv((x, z)); f.tube('metal', [(u, v, y - 0.1), (u, v, y + h)], 0.05, 0xe7e8e6, 6); f.lathe('metal', u, v, [(0.09, y + h), (0.09, y + h + 0.12), (0.0, y + h + 0.18)], 0xd8c078, 6)
    c, s = math.cos(wind), math.sin(wind); n = 8; W, H = 1.8, 1.1
    for i in range(n):
        for j, (a, b) in enumerate(((0, 0.36), (0.36, 0.64), (0.64, 1.0))):
            q = lambda t, e: (u + c * W * t * 0.86 - s * 0.16 * math.sin(t * 5.2), v + s * W * t * 0.86 + c * 0.16 * math.sin(t * 5.2), y + h - 0.15 - H * (1 - e) - 0.35 * t * t)
            band = cross is not None and (j == 1 or i in (2, 3)); f.face('sheet', [q(i / n, a), q((i + 1) / n, a), q((i + 1) / n, b), q(i / n, b)], cross if band else col, (-s, c, 0.1))


def finish(S, k, f, name=None, rays=20, reach=1.6, strength=0.75, **models):
    """The shade where shapes meet, then the file; prints what it weighs."""
    K = {'main': k, 'fine': f, **models}
    for n, q in K.items():
        if q.f: q.shade(reach if n == 'main' else 0.7, rays if n == 'main' else 8, strength if n == 'main' else 0.6, others=[o for m, o in K.items() if m != n and m == 'main'])
    K = {n: q for n, q in K.items() if q.f}; print(S.name, {n: sum(len(g.p) - 2 for g in q.f) for n, q in K.items()}, 'triangles', flush=True); S.save(K)


# ---- what stands about: chimneys, masts, barrel roofs, painted walls
def stack(k, u, v, prof, col, part='brick', n=18, bands=(), top=0x3a3431):
    """A round chimney: prof [(r, y)...] from its foot up, its bricks laid round it; bands: iron hoops (y, colour)."""
    c = lambda i, r, y: (u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n), y); f = col if callable(col) else (lambda u, v, y: col)
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; w = 2 * math.pi * prof[0][0] / n
            k.face(part, [c(i, r0, y0), c(i + 1, r0, y0), c(i + 1, r1, y1), c(i, r1, y1)], f, (math.cos(a), math.sin(a), 0.01), uv=[(i * w, y0), ((i + 1) * w, y0), ((i + 1) * w, y1), (i * w, y1)])
    r, y = prof[-1]; k.lathe('metal', u, v, [(r, y - 0.5), (r + 0.18, y - 0.45), (r + 0.18, y), (r - 0.35, y + 0.02), (r - 0.4, y - 2.0)], top, n, cap=False)
    R = lambda y: next((r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1), prof[-1][0])
    for y, h in bands: k.lathe('metal', u, v, [(R(y) + 0.01, y - 0.09), (R(y) + 0.05, y - 0.07), (R(y) + 0.05, y + 0.07), (R(y) + 0.01, y + 0.09)], h, n, cap=False)


def mast(S, k, f, x, z, h, y=None, w=1.1, col=0xb9b2a4, crown=True, paint=0.0):
    """A lattice mast with a ring of floodlights round its head."""
    u, v = S.uv((x, z)); y = M.ground(x, z) if y is None else y; q = lambda i, t: (u + (w - (w - 0.7) * t) / 2 * (1 if i in (1, 2) else -1), v + (w - (w - 0.7) * t) / 2 * (1 if i > 1 else -1), y + h * t); n = max(6, round(h / 1.7))
    k.box('concrete', u - w, u + w, v - w, v + w, y - 0.5, y + 0.45, 0xb5afa6)
    for i in range(4): k.bar('metal', q(i, 0), q(i, 1), 0.13, 0.13, col, skip='az')
    for j in range(n):
        for i in range(4):
            a, b = (i, i + 1) if j % 2 else (i + 1, i); k.bar('metal', q(a % 4, j / n), q(b % 4, (j + 1) / n), 0.06, 0.06, col, skip='az')
            f.bar('metal', q(i, j / n), q((i + 1) % 4, j / n), 0.05, 0.05, col, skip='az')
    if crown:
        k.lathe('metal', u, v, [(0.3, y + h - 0.7), (2.1, y + h - 0.1), (2.1, y + h), (0.0, y + h)], dim(col, 0.8), 10, cap=False); C.rail(f, S, [(x + 2.1 * math.cos(i * math.pi / 5), z + 2.1 * math.sin(i * math.pi / 5)) for i in range(10)], y + h, 1.1, col, 2)
        for i in range(8): a = i * math.pi / 4; e = (math.cos(a), math.sin(a)); k.bar('metal', (u + e[0] * 2.2, v + e[1] * 2.2, y + h + 0.5), (u + e[0] * 2.55, v + e[1] * 2.55, y + h + 0.35), 0.6, 0.5, 0xd9d7cf)


class Fr:
    """A frame on the ground: s along e from its point, t to the side n of it; P(s, t, y)."""

    def __init__(self, S, at, e, n): self.S, self.at, self.e, self.n = S, at, e, n
    def xz(self, s, t): return self.at[0] + self.e[0] * s + self.n[0] * t, self.at[1] + self.e[1] * s + self.n[1] * t
    def P(self, s, t, y): return (*self.S.uv(self.xz(s, t)), y)
    def poly(self, s0, s1, t0, t1): return Polygon([self.xz(s0, t0), self.xz(s1, t0), self.xz(s1, t1), self.xz(s0, t1)])
    def way(self, s, t, y=0.0): return (self.e[0] * s + self.n[0] * t, self.e[1] * s + self.n[1] * t, y)


def arch(w, h, y, n=12, s=0.0):
    """The points of a flat arch w wide and h high standing on y, from s on."""
    R = (w * w / 4 + h * h) / (2 * h); A = math.asin(min(1, w / 2 / R)) if h < w / 2 else math.pi / 2
    return [(s + w / 2 + R * math.sin(-A + 2 * A * i / n), y + R * math.cos(-A + 2 * A * i / n) - R * math.cos(A)) for i in range(n + 1)]


def over(k, F, prof, s0, s1, col, part='metal', along='s'):
    """A roof of one profile [(across, y)...] drawn out from s0 to s1 (along: which way of the frame it goes)."""
    for (a, y0), (b, y1) in zip(prof, prof[1:]):
        P = (lambda s, t, y: F.P(s, t, y)) if along == 's' else (lambda s, t, y: F.P(t, s, y)); o = F.way(0, y0 - y1, b - a) if along == 's' else F.way(y0 - y1, 0, b - a)
        k.face(part, [P(s0, a, y0), P(s1, a, y0), P(s1, b, y1), P(s0, b, y1)], col, o if b >= a else tuple(-q for q in o))


SPRAY = (0xe2574f, 0xf0a23c, 0xf3d54e, 0x62b36a, 0x3f9fc0, 0x3a5fb0, 0x9b5cb8, 0xee7fae, 0xf4f1ea, 0x2f2d33, 0x7ad0c4)


def mural(k, P, N, s0, s1, y0, y1, seed=1, o=0.02, base=None, part='paint', near=None):
    """A wall painted all over, piece beside piece: a ground of two colours, fat round letters of no alphabet with their outline and a light in them (they go to
    `near`, a kit drawn from near only, if there is one)."""
    far = k; k = near or k; r = random.Random(f'mural {seed}'); s = s0; H = y1 - y0
    while s < s1 - 0.5:
        w = min(s1 - s, r.uniform(2.6, 5.2) * max(1, H / 2.4)); w = s1 - s if s1 - s - w < 1.6 else w; a, b, c, d = r.sample(SPRAY, 4); a = base or a
        far.face(part, [P(s, o, y0), P(s + w, o, y0), P(s + w, o, y1), P(s, o, y1)], lambda u, v, y: mixed(a, b, 0.35 * (y1 - y) / H), N)
        n = max(3, round(w / (H * 0.42))); lw = (w - 0.3) / n; dark = 0x2b2930 if d != 0x2f2d33 else 0xf2efe8
        for i in range(n):
            cs, cy = s + 0.15 + (i + 0.5) * lw, y0 + H * (0.5 + r.uniform(-0.05, 0.05)); hw, hh = lw * 0.52, H * r.uniform(0.34, 0.42); t = r.uniform(-0.2, 0.2); m = 12
            ring = [(cs + (hw * abs(math.cos(g)) ** 0.55 * (1 if math.cos(g) > 0 else -1)) * (1 + 0.18 * math.sin(3 * g + i)) + t * hh * math.sin(g), cy + hh * abs(math.sin(g)) ** 0.6 * (1 if math.sin(g) > 0 else -1) * (1 + 0.1 * math.cos(2 * g + i * 2))) for g in [2 * math.pi * j / m + 0.13 for j in range(m)]]
            fit = lambda q: (min(s + w - 0.02, max(s + 0.02, q[0])), min(y1 - 0.02, max(y0 + 0.02, q[1]))); C0 = (cs, cy)
            for z, (e, h) in enumerate(((1.0, dark), (0.8, c if i % 2 else d))):
                R = [fit((cs + (q[0] - cs) * e, cy + (q[1] - cy) * e)) for q in ring]
                for g in range(m): k.face(part, [P(*C0[:1], o + 0.02 * (z + 1), C0[1]), P(R[g][0], o + 0.02 * (z + 1), R[g][1]), P(R[(g + 1) % m][0], o + 0.02 * (z + 1), R[(g + 1) % m][1])], (lambda u, v, y, h=h: mixed(h, 0xffffff, 0.35 * max(0, (y - cy) / hh))) if z else h, N)
            if r.random() < 0.8: q = r.uniform(-0.3, 0.15) * hw; k.face(part, [P(cs + q, o + 0.06, cy + hh * 0.1), P(cs + q + 0.09 * H, o + 0.06, cy + hh * 0.1), P(cs + q + 0.12 * H, o + 0.06, cy + hh * 0.5), P(cs + q + 0.04 * H, o + 0.06, cy + hh * 0.5)], 0xfbf9f4, N)
            if r.random() < 0.6: q = r.uniform(-0.2, 0.3) * hw; k.face(part, [P(cs + q, o + 0.06, cy - hh * 0.45), P(cs + q + 0.1 * H, o + 0.06, cy - hh * 0.4), P(cs + q + 0.06 * H, o + 0.06, cy - hh * 0.05)], dark, N)
        s += w


def pylon(S, k, f, x, z, h, deg, col=0x6e5f56, w=6.4, arms=((0.72, 4.6), (0.82, 5.6), (0.92, 4.2))):
    """A power line's lattice tower with its arms and their green glass insulators."""
    u, v = S.uv((x, z)); y = M.ground(x, z); a = math.radians(deg); e, o = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); W = lambda t: w / 2 * (1 - t) ** 1.25 + 0.55
    q = lambda i, t: (u + W(t) * ((1 if i in (1, 2) else -1) * e[0] + (1 if i > 1 else -1) * o[0]), v + W(t) * ((1 if i in (1, 2) else -1) * e[1] + (1 if i > 1 else -1) * o[1]), y + h * t); T = [0, 0.16, 0.3, 0.42, 0.52, 0.61, 0.69, 0.76, 0.83, 0.9, 1.0]
    for i in range(4):
        for t0, t1 in zip(T[::2], T[2::2]): k.bar('metal', q(i, t0), q(i, t1), 0.2, 0.2, col, skip='az')
        k.box('concrete', *[g for c in (q(i, 0)[0], q(i, 0)[1]) for g in (c - 0.5, c + 0.5)], y - 0.6, y + 0.3, 0xb5afa6)
        for j, (t0, t1) in enumerate(zip(T, T[1:])):
            for a_, b_ in ((i, (i + 1) % 4), ((i + 1) % 4, i)): (k if j < 6 else f).bar('metal', q(a_, t0), q(b_, t1), 0.09, 0.09, col, skip='az')
    for t, l in arms:
        for s in (-1, 1):
            p = (u + s * l * e[0], v + s * l * e[1], y + h * t)
            for i in ((1, 2) if s > 0 else (0, 3)): k.bar('metal', q(i, t), p, 0.1, 0.1, col, skip='z'); k.bar('metal', q(i, t + 0.05), p, 0.08, 0.08, col, skip='z')
            f.lathe('metal', p[0], p[1], [(0.0, p[2] - 1.9), (0.16, p[2] - 1.85), (0.1, p[2] - 1.4), (0.18, p[2] - 1.35), (0.1, p[2] - 0.8), (0.17, p[2] - 0.75), (0.05, p[2])], 0x4d9a90, 7)
