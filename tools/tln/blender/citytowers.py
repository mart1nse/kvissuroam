"""The glass towers between Rävala puiestee, Tartu maantee and Maakri, Tallinn (Martin, 22 Dec 2026: "go over all the POI
points and all what has been created by hand previously", "house fronts, real color, texture, 3d depth"): the two Tornimäe
towers, Maakri torn with the old house under it, SEB, SKYON, the Radisson, the hotel on Laikmaa, the striped flats, the
Postimees house and City Plaza. Their walls are the map's own (the laser scanned bodies, so what a car meets and lands on is where it
was); what they are clad in, their crowns and what stands on their roofs is from slanted air photos of all four sides and
street photos (none of them in the repository). SKYON is newer than the map: its body is off the low laser flight of 2023.

    /tmp/bv/bin/python tools/tln/blender/citytowers.py          (a Python 3.13 with bpy 5.3.1, shapely)

-> public/data/tln/bake/{citytowers,cityplaza}.bin and their lines in src/world/tln/remaster.json.

How a wall is made (24 Dec 2026, Martin with fifteen street pictures of the end of Tartu maantee: "its nice shiny buildings"): the coated
glass is a program of the game's (`Wall.curtain`, src/world/curtain.js): it mirrors the sky and the street pane by pane and has its bars and
their depth from there, so a wall is a triangle or two. What stands out further (ledges, copings, rails, letters, crowns) is shape. The
plainer houses keep the picture of rooms (`Wall.panes`) with long bars of their own.
"""
import math
import os
import random
import sys

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapdata as M
import parts
from parts import Kit, dim, mixed
from place import Place
from fronts import Front

parts.hold(0.55)
PALE, STEEL, DARK, ROOF, WHITE = 0xc3cbd3, 0x8b949e, 0x2f343c, 0xb3aea6, 0xe9ebec


def polys(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0.02]


def traps(P):
    """A polygon in pieces of three or four corners: cut upright at each of its corners."""
    out = []
    for p in polys(P):
        xs = sorted({round(c[0], 3) for r in [p.exterior, *p.interiors] for c in r.coords}); lo, hi = p.bounds[1] - 1, p.bounds[3] + 1
        xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 0.02]
        for a, b in zip(xs, xs[1:]):
            for q in polys(p.intersection(box(a, lo, b, hi))):
                c = list(q.simplify(0.01).exterior.coords)[:-1]
                if len(c) < 3: continue
                if len(c) <= 4: out.append(c); continue
                c = list(q.convex_hull.simplify(0.05).exterior.coords)[:-1]
                for i in range(1, len(c) - 1): out.append([c[0], c[i], c[i + 1]])
    return out


def runs(P, a, b):
    """The stretches of the line a to b that lie in P: [(t0, t1)...] in metres from a."""
    I = P.intersection(LineString([a, b])); out = []
    for g in getattr(I, 'geoms', [I]):
        if g.geom_type != 'LineString' or g.length < 0.05: continue
        t = [math.hypot(c[0] - a[0], c[1] - a[1]) for c in g.coords]; out.append((min(t), max(t)))
    return out


class Wall:
    """One plane of a house's walls: P its outline as (metres along it, height); s runs so that it looks out over its left hand."""
    def __init__(self, k, n, d, s0, P, o):
        self.k, self.n, self.d, self.s0, self.poly, self.o = k, n, d, s0, P, o; self.t = (n[1], -n[0])
        b = P.bounds; self.L, self.y0, self.y1 = b[2], b[1], b[3]; self.N = (n[0], n[1], 0); self.T = (self.t[0], self.t[1], 0); self.W = (-self.t[0], -self.t[1], 0)
        self.mid = self.at(self.L / 2)

    def at(self, s, o=0.0):
        """That point of the wall in the world (x, z)."""
        q = s + self.s0; return (self.n[0] * (self.d + o) + self.t[0] * q, self.n[1] * (self.d + o) + self.t[1] * q)

    def P(self, s, o, y): x, z = self.at(s, o); return (x - self.o[0], z - self.o[1], y)

    def zone(self, y0=-99, y1=999, s0=-99, s1=999): return self.poly.intersection(box(s0, y0, s1, y1))

    # ---- what a stretch of it is made of
    def face(self, part, P, col, o=0.0, uv=None):
        for c in traps(P): self.k.face(part, [self.P(s, o, y) for s, y in c], col, self.N, uv=uv and [uv(s, y) for s, y in c])

    def panes(self, P, bay=1.5, row=3.4, y0=None, lo=0x8f9aac, hi=0xd5dcea, o=0.0, seed=0, h=(0.07, 0.09, PALE), v=(0.09, 0.07, PALE), step=1, part='panes'):
        """Glass: windows about `bay` wide, `row` a floor from y0 up. h, v: how proud the bars of a floor and of a window
        stand, how wide they are and their colour (None: none); step: a bar every so many windows."""
        if not polys(P): return
        n = max(1, round(self.L / bay)); b = self.L / n; y0 = self.y0 if y0 is None else y0; r = random.Random(f'{self.mid[0]:.1f} {self.mid[1]:.1f} {seed}')
        i0, j0 = r.randrange(8), r.randrange(8); y9 = self.y1; tint = lambda u, w, y: mixed(lo, hi, min(1, max(0, (y - y0) / max(20, y9 - y0))) ** 0.7)
        self.face(part, P, tint, o, lambda s, y: (i0 + s / b, j0 + (y - y0) / row))
        _, ya, _, yb = P.bounds
        if h: 
            j = math.ceil((ya - y0 + 0.05) / row)
            while y0 + j * row < yb - 0.1: self.level(P, y0 + j * row, *h, o=o); j += 1
        if v:
            for i in range(0, n + 1, step): self.upright(P, min(self.L - 0.03, max(0.03, i * b)), *v, o=o)

    def curtain(self, P, kind, bay=1.5, row=3.4, y0=None, col=0xaab4c0, o=0.0, seed=0, n=None):
        """Coated glass of that kind (src/world/curtain.js KINDS): panes about `bay` wide, `row` a floor from y0 up. A corner's uv counts panes and floors."""
        if not polys(P): return
        n = n or max(1, round(self.L / bay)); b = self.L / n; y0 = self.y0 if y0 is None else y0; r = random.Random(f'{self.mid[0]:.1f} {self.mid[1]:.1f} {seed}'); i0 = r.randrange(8)
        self.face('curtain ' + kind, P, col, o, lambda s, y: (i0 + s / b, (y - y0) / row))

    def rail(self, y, s0=None, s1=None, out=0.9, step=2.6, col=STEEL):
        """The window cleaners' rail along a roof's edge: a thin bar held out on brackets."""
        s0, s1 = 0.2 if s0 is None else s0, self.L - 0.2 if s1 is None else s1
        self.box('metal', s0, s1, out - 0.06, out + 0.06, y, y + 0.12, col, ''); n = max(1, round((s1 - s0) / step))
        for i in range(n + 1): s = s0 + (s1 - s0) * i / n; self.box('metal', s - 0.04, s + 0.04, -0.1, out, y + 0.12, y + 0.2, col, '')

    def slots(self, cells, bay, row, y0, w=1.0, h=1.0, col=0x15181d, o=0.03):
        """Single dark panes in the glass: (pane, floor) of a grid that begins at the wall's left end and y0."""
        for i, j in cells:
            Z = self.zone(y0 + (j + 0.5 - h / 2) * row, y0 + (j + 0.5 + h / 2) * row, (i + 0.5 - w / 2) * bay, (i + 0.5 + w / 2) * bay)
            if polys(Z) and Z.area > 0.6 * w * h * bay * row: self.face('glass', Z, col, o)

    def level(self, P, y, p, w, col, o=0.0, part='metal', ends=True):
        """A bar along the wall at height y, p proud and w high, wherever P has the wall."""
        for a, b in runs(P, (-1, y), (self.L + 1, y)):
            a, b = a - 1, b - 1; e = p + o if ends else 0
            if b - a < 0.25: continue
            a, b, q, k = a - e, b + e, o + p, self.k
            k.face(part, [self.P(a, q, y - w / 2), self.P(b, q, y - w / 2), self.P(b, q, y + w / 2), self.P(a, q, y + w / 2)], col, self.N)
            k.face(part, [self.P(a, o, y + w / 2), self.P(b, o, y + w / 2), self.P(b, q, y + w / 2), self.P(a, q, y + w / 2)], col, (0, 0, 1))
            k.face(part, [self.P(a, o, y - w / 2), self.P(b, o, y - w / 2), self.P(b, q, y - w / 2), self.P(a, q, y - w / 2)], dim(col, 0.7), (0, 0, -1))

    def upright(self, P, s, p, w, col, o=0.0, part='metal'):
        for a, b in runs(P, (s, -50), (s, 400)):
            a, b, q, k = a - 50, b - 50, o + p, self.k
            if b - a < 0.4: continue
            k.face(part, [self.P(s - w / 2, q, a), self.P(s + w / 2, q, a), self.P(s + w / 2, q, b), self.P(s - w / 2, q, b)], col, self.N)
            k.face(part, [self.P(s - w / 2, o, a), self.P(s - w / 2, q, a), self.P(s - w / 2, q, b), self.P(s - w / 2, o, b)], dim(col, 0.88), self.W)
            k.face(part, [self.P(s + w / 2, o, a), self.P(s + w / 2, q, a), self.P(s + w / 2, q, b), self.P(s + w / 2, o, b)], dim(col, 0.88), self.T)

    def box(self, part, s0, s1, o0, o1, y0, y1, col, skip='b'):
        P, k = self.P, self.k
        k.face(part, [P(s0, o1, y0), P(s1, o1, y0), P(s1, o1, y1), P(s0, o1, y1)], col, self.N)
        k.face(part, [P(s0, o0, y1), P(s1, o0, y1), P(s1, o1, y1), P(s0, o1, y1)], col, (0, 0, 1))
        k.face(part, [P(s0, o0, y0), P(s0, o1, y0), P(s0, o1, y1), P(s0, o0, y1)], dim(col, 0.92), self.W)
        k.face(part, [P(s1, o0, y0), P(s1, o1, y0), P(s1, o1, y1), P(s1, o0, y1)], dim(col, 0.92), self.T)
        if 'b' not in skip: k.face(part, [P(s0, o0, y0), P(s1, o0, y0), P(s1, o1, y0), P(s0, o1, y0)], dim(col, 0.75), (0, 0, -1))

    def win(self, s0, s1, y0, y1, nx=1, ny=1, frame=WHITE, glass=0x47556a, fw=0.07, p=0.05):
        """A window laid on the wall: its glass a finger proud, its frame round it."""
        P, k = self.P, self.k
        k.face('glass', [P(s0, 0.015, y0), P(s1, 0.015, y0), P(s1, 0.015, y1), P(s0, 0.015, y1)], lambda u, v, y: mixed(glass, 0x76879c, (y - y0) / (y1 - y0) * 0.5), self.N)
        for a, b, c, d in ((s0 - fw, s1 + fw, y0 - fw, y0), (s0 - fw, s1 + fw, y1, y1 + fw), (s0 - fw, s0, y0, y1), (s1, s1 + fw, y0, y1)): self.box('metal', a, b, 0, p, c, d, frame, '')
        for i in range(1, nx): s = s0 + (s1 - s0) * i / nx; self.box('metal', s - 0.025, s + 0.025, 0, p * 0.8, y0, y1, frame)
        for i in range(1, ny): y = y0 + (y1 - y0) * i / ny; self.box('metal', s0, s1, 0, p * 0.8, y - 0.025, y + 0.025, frame)

    def shops(self, P, y0, h, bay=2.6, frame=DARK, glass=0x3d4959, sill=0.35, fascia=0.7, fc=None):
        """A ground floor of tall panes: a dark foot, posts, a rail at the doors' height, a fascia over it."""
        for s0, _, s1, _ in [q.bounds for q in polys(P)]:
            if s1 - s0 < 1.2: self.face('metal', P, frame); continue
            y1 = y0 + h; n = max(1, round((s1 - s0) / bay)); b = (s1 - s0) / n; Q = P.intersection(box(s0, -99, s1, y1 - fascia)); r = random.Random(round(s0 * 7 + y0))
            self.face('glass', Q, lambda u, v, y: mixed(glass, 0x7487a0, min(1, max(0, (y - y0) / h)) * 0.6)); self.face('metal', P.intersection(box(s0, y1 - fascia, s1, 99)), fc or dim(frame, 1.25))
            self.box('metal', s0, s1, 0, 0.14, y1 - fascia, y1 - fascia + 0.12, frame, ''); self.box('metal', s0, s1, 0, 0.10, y0 - 0.6, y0 + sill, frame); self.box('metal', s0, s1, 0, 0.08, y0 + 2.45, y0 + 2.55, frame, '')
            for i in range(n + 1): s = min(s1 - 0.06, max(s0 + 0.06, s0 + i * b)); self.box('metal', s - 0.05, s + 0.05, 0, 0.12, y0 - 0.6, y1 - fascia, frame)
            for i in range(n):                                      # (a lamp-lit room behind a pane here and there)
                if r.random() < 0.4 and b > 1.4:
                    c, f = r.choice(((1, 0), (0, 2), (0, 4), (6, 5), (7, 5), (1, 6))); q = ((0.04, y0 + sill + 0.02), (0.96, y0 + sill + 0.02), (0.96, y0 + 2.45), (0.04, y0 + 2.45))      # (the lit rooms of the picture `panes`)
                    self.k.face('panes', [self.P(s0 + (i + a) * b, 0.02, y) for a, y in q], WHITE, self.N, uv=[(c + a, f + v) for a, v in ((0.06, 0.18), (0.94, 0.18), (0.94, 0.85), (0.06, 0.85))])

    def door(self, s, y0, w=1.9, h=2.35, col=0x6d7f95, frame=0xd6dade):
        self.k.face('glass', [self.P(s - w / 2, 0.03, y0), self.P(s + w / 2, 0.03, y0), self.P(s + w / 2, 0.03, y0 + h), self.P(s - w / 2, 0.03, y0 + h)], col, self.N)
        for a in (s - w / 2, s, s + w / 2): self.box('metal', a - 0.05, a + 0.05, 0.02, 0.16, y0 - 0.2, y0 + h, frame)
        self.box('metal', s - w / 2 - 0.05, s + w / 2 + 0.05, 0.02, 0.18, y0 + h, y0 + h + 0.14, frame, '')
        for q in (-0.12, 0.12): self.box('metal', s + q - 0.02, s + q + 0.02, 0.05, 0.12, y0 + 0.9, y0 + 1.5, 0xe8e8e8)

    def coping(self, col=PALE, y=0, h=0.32, out=0.12, back=0.4, only=None, part='concrete'):
        """A metal cap along the wall's top edge, following it where it slopes."""
        for p in polys(self.poly):
            c = list(p.exterior.coords)
            for (a, ya), (b, yb) in zip(c, c[1:]):
                if b < a: a, ya, b, yb = b, yb, a, ya
                if b - a < 0.5 or max(ya, yb) < y or p.contains(LineString([((a + b) / 2, (ya + yb) / 2 + 0.05), ((a + b) / 2, (ya + yb) / 2 + 0.1)])): continue
                if p.intersects(LineString([((a + b) / 2, (ya + yb) / 2 + 0.05), ((a + b) / 2, (ya + yb) / 2 + 0.3)])): continue
                if only and not only((a + b) / 2, (ya + yb) / 2): continue
                a -= out * 0.8; b += out * 0.8; P, k = self.P, self.k
                k.face(part, [P(a, out, ya - h * 0.6), P(b, out, yb - h * 0.6), P(b, out, yb + h), P(a, out, ya + h)], col, self.N)
                k.face(part, [P(a, out, ya + h), P(b, out, yb + h), P(b, -back, yb + h), P(a, -back, ya + h)], col, (0, 0, 1))
                k.face(part, [P(a, -back, ya - 0.05), P(b, -back, yb - 0.05), P(b, -back, yb + h), P(a, -back, ya + h)], dim(col, 0.85), (-self.n[0], -self.n[1], 0))
                k.face(part, [P(a, out, ya - h * 0.6), P(b, out, yb - h * 0.6), P(b, 0, yb - h * 0.6), P(a, 0, ya - h * 0.6)], dim(col, 0.7), (0, 0, -1))

    def sign(self, s, y, text, h, col=0xf1f1ee, depth=0.14, o=0.05, part='metal', font=None, space=1.0):
        """Letters standing on the wall (Front.sign's), their middle at s, their foot at y."""
        F = Front.__new__(Front); F.k, F.a, F.d, F.n, F.proud, F.L = self.k, self.P(0, 0, 0)[:2], self.t, self.n, 0.0, self.L
        F.sign(s, y, text, h, col, depth=depth, part=part, o=o, font=font, space=space)


def walls(k, PL, base, x, z, r=60):
    """A house of the map as walls: its upright triangles joined plane by plane."""
    Q, N, K = M.house(base, x, z, r); G, T = {}, []
    for q, m in zip(Q[K != 1], N[K != 1]):
        e = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(e)
        if l < 1e-3 or abs(e[1]) / l > 0.1: continue
        if e @ m < 0: e = -e
        T.append((l, tuple(np.array([e[0], e[2]]) / math.hypot(e[0], e[2])), q))
    for l, n, q in sorted(T, key=lambda t: -t[0]):                   # (the biggest triangle of a plane gives it its place: the scan's walls lean and step by some centimetres)
        for a, b, d in G:
            if a * n[0] + b * n[1] > 0.997 and np.abs(q[:, 0] * a + q[:, 2] * b - d).max() < 0.3: G[a, b, d].append(q); break
        else: G[float(n[0]), float(n[1]), float(q[:, 0].mean() * n[0] + q[:, 2].mean() * n[1])] = [q]
    out = []
    for (a, b, d), T in G.items():
        U = unary_union([Polygon([(p[0] * b - p[2] * a, p[1]) for p in t]).buffer(0.08, join_style=2) for t in T])
        for u in polys(U):
            u = u.buffer(-0.08, join_style=2).simplify(0.06)
            for q in polys(u):
                if q.area < 0.3: continue
                s0 = q.bounds[0]; out.append(Wall(k, (a, b), d, s0, Polygon([(s - s0, y) for s, y in q.exterior.coords], [[(s - s0, y) for s, y in i.coords] for i in q.interiors]), PL.o))
    return out


def roofs(k, PL, base, x, z, col=ROOF, r=60, part='concrete', skip=None):
    """The map's own roof of that house, plane by plane: col a colour or (middle x, z, height, normal) -> a colour, or (part, colour)."""
    Q, N, K = M.house(base, x, z, r)
    for q in Q[K == 1]:
        e = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(e)
        if l < 1e-3: continue
        e = e / l * (1 if e[1] > 0 else -1); m = q.mean(0); c = col(m[0], m[2], m[1], e) if callable(col) else col
        if c is None: continue
        p, c = c if isinstance(c, tuple) else (part, c)
        k.face(p, [(a[0] - PL.o[0], a[2] - PL.o[1], a[1]) for a in q], lambda u, v, y, c=c: dim(c, 0.94 + 0.07 * math.sin(u * 0.21 + v * 0.33) + 0.05 * math.sin(u * 0.9 - v * 0.7)), (float(e[0]), float(e[2]), float(e[1])))


class Deck:
    """What stands on a roof: boxes, coolers, dishes and pipes, at (x, z) of the world, turned so that their length runs along a."""
    def __init__(self, k, PL, a): self.k, self.o, self.a = k, PL.o, math.radians(a)

    def box(self, part, x, z, l, w, y0, y1, col, skip='b'):
        c, s = math.cos(self.a), math.sin(self.a); q = lambda a, b, y: (x - self.o[0] + a * c - b * s, z - self.o[1] + a * s + b * c, y); l, w = l / 2, w / 2
        for A, N in (([(-l, w), (l, w)], (-s, c)), ([(-l, -w), (l, -w)], (s, -c)), ([(l, -w), (l, w)], (c, s)), ([(-l, -w), (-l, w)], (-c, -s))):
            self.k.face(part, [q(*A[0], y0), q(*A[1], y0), q(*A[1], y1), q(*A[0], y1)], col, (*N, 0))
        self.k.face(part, [q(-l, -w, y1), q(l, -w, y1), q(l, w, y1), q(-l, w, y1)], col, (0, 0, 1))

    def cooler(self, x, z, y, n=4, two=True, col=0xd9dcdc):
        """A cooler on legs with its fans on top: n along, one or two rows."""
        l, w = n * 1.15, 2.3 if two else 1.2; self.box('metal', x, z, l, w, y + 0.35, y + 1.5, col); c, s = math.cos(self.a), math.sin(self.a)
        for i in range(n):
            for j in ((-0.58, 0.58) if two else (0,)):
                a = (i - (n - 1) / 2) * 1.15; u, v = x - self.o[0] + a * c - j * s, z - self.o[1] + a * s + j * c
                self.k.lathe('metal', u, v, [(0.48, y + 1.5), (0.48, y + 1.68), (0.4, y + 1.68), (0.4, y + 1.56)], 0x8f959b, 10, cap=True)

    def dish(self, x, z, y, r=0.8, to=2.4):
        u, v = x - self.o[0], z - self.o[1]; self.k.tube('metal', [(u, v, y), (u, v, y + 1.0)], 0.05, STEEL, 5)
        R = [[(u + math.cos(to) * (0.12 * q * q) + math.sin(to) * r * q * math.cos(a), v + math.sin(to) * (0.12 * q * q) - math.cos(to) * r * q * math.cos(a), y + 1.1 + r * q * math.sin(a) + 0.25 * q * q) for a in [2 * math.pi * i / 12 for i in range(12)]] for q in (0.01, 0.55, 1.0)]
        for a, b in zip(R, R[1:]):
            for i in range(12): self.k.face('sheet', [a[i], a[(i + 1) % 12], b[(i + 1) % 12], b[i]], 0xe3e5e4, (math.cos(to), math.sin(to), 0.4))

    def pipe(self, pts, r=0.35, col=0xc6cbcf, n=8): self.k.tube('metal', [(x - self.o[0], z - self.o[1], y) for x, z, y in pts], r, col, n)


def rail(k, PL, pts, y, h=1.1, col=STEEL, step=2.5):
    """A rail along pts (x, z) at height y."""
    P = [(x - PL.o[0], z - PL.o[1]) for x, z in pts]
    for a, b in zip(P, P[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l / step))
        for q in (h, h * 0.55): k.bar('metal', (*a, y + q), (*b, y + q), 0.05, 0.05, col)
        for i in range(n + 1): t = i / n; u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; k.bar('metal', (u, v, y), (u, v, y + h), 0.05, 0.05, col, skip='az')


PL = Place('citytowers', (-4880.0, 3330.0), 0.0)
faces = lambda w, x, z, c=0.9: w.n[0] * x + w.n[1] * z > c * math.hypot(x, z)       # (a wall that looks that way over the ground)


# ---------------------------------------------------------------- the two Tornimäe towers and the glass house at their feet
def tornimae(k):
    """Near black glass that mirrors the sky; up the hotel's broad side a sheet of bright blue glass that stands over the roof with
    its name on it; two bands of louvres; the podium's bands of clear glass on round columns."""
    street_side = np.array((0.55, -0.84)); W = walls(k, PL, 453, -4804, 3416)
    for w in W:
        tall = w.y1 > 60; g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5; x, z = w.mid
        hotel = tall and (x + 4800) * 0.8 + (z - 3405) * 0.55 > 0                       # (the southern tower of the two)
        if w.L < 0.9: w.face('metal', w.poly, 0x343b45); continue
        front = w.n @ street_side > 0.985 and x < -4781.0 and w.y0 < 33                 # the podium's side to Rävala puiestee
        foot = 32.2 if front else g + 5.0 if street else -99
        broad = hotel and w.n[0] > 0.8 and w.n[1] > 0.5 and x > -4790 and w.L > 40        # the hotel's broad side: sheet and dark
        if tall:
            S0, S1, top = 0.0, 18.2, 117.9
            body = w.zone(foot, top) if not broad else w.zone(foot, top, S1)
            w.curtain(body, 'swiss', 1.45, 3.3, y0=g + 5.0, col=0x8c97a6)
            if broad:
                w.curtain(w.zone(g + 5.0, 122.0, S0, S1), 'sheet', 1.4, 3.3, y0=g + 5.0, o=0.4)
                for s, N, c in ((S1, w.T, 0.5), (S0, w.W, 0.6)): k.face('metal', [w.P(s, -0.1, g + 5), w.P(s, 0.4, g + 5), w.P(s, 0.4, 122.0), w.P(s, -0.1, 122.0)], dim(0x4b5a6c, c), N)
                w.box('metal', S0 - 0.1, S1 + 0.1, -0.6, 0.55, 121.9, 122.25, 0xaab6c3, ''); w.rail(122.4, S0, S1, 1.3)
                w.sign((S0 + S1) / 2, 118.0, 'swissôtel', 3.0, WHITE, o=0.5, space=1.04)
            else: w.coping(0x59636f, y=100, h=0.2)
            if hotel and w.L > 9 and not (w.n[0] > 0.4 and w.n[1] < 0):                    # the machine floors: a row of louvres a pane wide
                s0 = S1 + 0.6 if broad else 0.6
                for y in (95.2, 43.6):
                    Z = w.zone(y, y + 2.1, s0, w.L - 1.6)
                    if Z.area < 8: continue
                    w.face('metal', Z, 0x4a4c4a, 0.04); n = max(2, round((w.L - 1.6 - s0) / 1.45))
                    for i in range(n + 1): w.upright(Z, s0 + 0.05 + (w.L - 1.7 - s0) * i / n, 0.10, 0.12, 0x23272d)
                    for i in (1, 2, 3): w.level(Z, y + 0.52 * i, 0.09, 0.09, 0x6b6d69)
            if w.L > 5 and not broad: w.rail(118.6 if hotel else 118.8)
        if not tall or front:
            Z = w.zone(g + 5.0 if street else -99, 32.3)
            w.curtain(Z, 'podium', 1.9, 4.0, y0=g + 5.0, col=0x9aa5b1)
            w.level(w.zone(-99, 33.5), 32.2, 0.10, 0.5, 0x3b434d)
        if not tall: w.coping(0x59636f, y=30, h=0.2)
        if street:
            w.shops(w.zone(-99, g + 5.0), g, 5.0, 2.4, 0x23282f, fc=0x77808a)
            if w.L > 12 and not broad: w.door(w.L * 0.5, g); w.box('metal', w.L * 0.5 - 2.6, w.L * 0.5 + 2.6, 0, 1.9, g + 3.1, g + 3.35, 0xb9c1c8, '')
        if front:                                                                          # round columns before the glass of the foot
            for i in range(max(1, round(w.L / 5.6))): s = min(w.L - 0.7, 2.0 + 5.6 * i); u, v = w.at(s, 0.55); k.lathe('concrete', u + 4880, v - 3330, [(0.52, g - 0.4), (0.52, g + 4.3)], 0x8f969e, 12)
    def on(n, x, z, s, y, text, h, col=WHITE, **o):                                       # letters on the wall nearest (x, z) that looks that way
        w = min((w for w in W if w.n @ np.array(n) > 0.97), key=lambda w: abs(w.n @ np.array((x, z)) - w.d) + 0.2 * math.hypot(w.mid[0] - x, w.mid[1] - z)); w.sign((x - w.at(0)[0]) * w.t[0] + (z - w.at(0)[1]) * w.t[1] + s, y, text, h, col, depth=0.12, o=0.12, **o)
    R = (0.55, -0.84)                                                                      # the tenants of the podium, from the hotel's corner westwards
    for x, z, y, t, h, c in ((-4785.5, 3406.1, 16.9, 'Coral Travel', 0.75, 0xf0f1f2), (-4789.6, 3398.8, 16.9, 'HQ', 1.05, 0x8d97ee), (-4794.2, 3393.0, 16.9, 'eurex', 1.15, 0xeadcae), (-4800.0, 3389.0, 16.9, 'paysera', 1.05, WHITE),
                             (-4794.6, 3392.8, 12.0, 'KLIINIK 32', 0.8, 0xf3e3e3), (-4801.4, 3388.2, 12.0, 'IRIS JANVIER', 1.05, WHITE), (-4785.0, 3401.8, 28.7, 'PUMA', 1.2, WHITE), (-4799.4, 3389.4, 28.7, 'Embassy of India', 0.8, WHITE)): on(R, x, z, 0, y, t, h, c)
    on((0.58, -0.81), -4773.7, 3404.8, -1.6, 12.1, 'swissôtel', 1.0); on((0.58, -0.81), -4773.7, 3404.8, 4.0, 12.1, 'TALLINN', 0.85, 0xd8574c)
    for w in W:                                                    # (the pale strips: a bay from the podium to the top)
        for at, n in (((-4806.4, 3402.8), (0.96, 0.28)), ((-4803.4, 3437.9), (-0.43, 0.90))):
            if w.y1 > 100 and faces(w, *n, 0.995) and math.hypot(w.mid[0] - at[0], w.mid[1] - at[1]) < 7: w.box('metal', w.L * 0.5 - 0.7, w.L * 0.5 + 0.7, 0, 0.22, max(w.y0, 40), 117, 0xc3ccd4)
    roofs(k, PL, 453, -4804, 3416, lambda x, z, y, n: ROOF if y > 60 else 0x8f9296)
    d = Deck(k, PL, -24)
    for x, z in ((-4823, 3400), (-4820.5, 3399)): d.cooler(x, z, 122.1, 5)
    for x, z in ((-4817, 3404), (-4815.4, 3400)): k.lathe('metal', x + 4880, z - 3330, [(0.8, 122.1), (0.8, 123.2), (1.1, 123.6), (0.2, 124.2)], 0xd6d9da, 12)
    e = Deck(k, PL, 56)
    for x, z in ((-4797, 3436), (-4801.6, 3429.6)): e.cooler(x, z, 117.2 if x < -4800 else 121.6, 4, False)
    for x, z in ((-4786, 3418), (-4792, 3426), (-4790, 3432), (-4783, 3412)): e.box('metal', x, z, 1.1, 1.1, 121.4, 122.4, 0x8d9298); k.lathe('metal', x + 4881.6, z - 3329, [(0.25, 121.4), (0.25, 122.3), (0.45, 122.5), (0, 122.8)], 0xbfc4c8, 8)


# ---------------------------------------------------------------- Maakri torn, the old house under it and the glass house beside
def maakri(k):
    """Blue green glass; white ledges a floor on its long sides, thin dark ones on the short; a pink house of the 1890s at its foot."""
    for w in walls(k, PL, 456, -4869, 3375):
        g = M.ground(*w.at(w.L / 2, 1.0)); tall = w.y1 > 60; street = w.y0 < g + 1.5
        if w.L < 0.8: w.face('metal', w.poly, 0x59636f); continue
        old = street and (faces(w, -0.46, -0.89, 0.98) and w.mid[0] < -4878 or faces(w, 0.83, -0.55, 0.98) and w.mid[0] < -4862 or faces(w, -0.88, 0.47, 0.98) and w.mid[0] < -4890)
        lo = g if not street else 13.0 if old else g + 5.0
        if tall:
            long = abs(w.n[0]) > 0.7
            Z = w.zone(lo if street else -99); w.curtain(Z, 'maakri', 1.35, 3.5, y0=16.0, col=0x9fb0bf)
            if long:                                                 # (a thin ledge a floor round the long sides)
                for y in np.arange(16.0, w.y1 - 1, 3.5): w.level(Z, y, 0.42, 0.14, 0x9fb0c0)
            if w.L > 9: w.face('metal', w.zone(64.9, 66.5, 0.5, w.L - 0.5), 0x3a434d, 0.05)      # (the machine floor's dark band)
            w.coping(0x7d8a97, y=100, h=0.45, out=0.5); w.L > 6 and w.rail(113.4, out=1.2)
        elif not old:
            slats = street and w.y1 > 30
            w.curtain(w.zone(17.0 if slats else lo), 'slats', 1.8, 3.8, y0=17.0, col=0x9fb0bf)
            if w.y1 > 38 and w.L > 6: w.rail(w.y1 + 0.4, out=1.1)
            if slats:                                               # rust red slats between the shops and the glass
                Z = w.zone(lo, 17.0); w.face('metal', Z, lambda u, v, y: mixed(0x43241f, 0x54302a, 0.5 + 0.5 * math.sin(u * 0.8 + v * 1.1)))
                for i in range(int(w.L / 0.45)): w.upright(Z, 0.22 + 0.45 * i, 0.12, 0.10, dim(0x74443a if i / (w.L / 0.45) < 0.86 or w.L < 20 else 0x9a5738, 0.9 + 0.2 * ((i * 7) % 5) / 5))
                for i in (1, 2): w.level(Z, lo + (17.0 - lo) * i / 3, 0.02, 0.22, 0x2b1a18)
            w.coping(0x59636f, y=14)
        if old: oldhouse(w, g, tall)
        elif street: w.shops(w.zone(-99, lo), g, 5.0, 2.4, 0x33383f, fc=0x454c55)
    roofs(k, PL, 456, -4869, 3375, lambda x, z, y, n: 0xa9a49c if y > 60 else 0x85898d if y > 25 else ('boards', 0x4f5a60))
    d = Deck(k, PL, -28); Y = 112.4
    d.box('metal', -4895, 3365.5, 7, 4.2, Y, Y + 1.1, 0xa9b1b8); d.box('glass', -4895, 3365.5, 6.6, 3.8, Y + 1.1, Y + 1.5, 0x5c86a8)      # (the skylight)
    for i in range(6): d.box('metal', -4895 + (i - 2.5) * 1.17, 3365.5 - (i - 2.5) * 0.62, 0.12, 3.9, Y + 1.5, Y + 1.6, 0xd9dee2)
    for x, z, l, q, h in ((-4884, 3378, 5, 3, 2.6), (-4889.5, 3380.5, 3, 3, 2.2), (-4880.5, 3374.5, 3.4, 2.6, 2.4), (-4893, 3383, 2, 2, 1.8)): d.box('metal', x, z, l, q, Y, Y + h, 0xdadddd)
    d.pipe([(-4890, 3377, Y + 1.2), (-4886, 3379, Y + 1.4), (-4882, 3376.8, Y + 1.4)], 0.55); d.pipe([(-4887, 3374, Y + 0.7), (-4882, 3371.5, Y + 0.7)], 0.4)
    for x, z, t in ((-4900, 3362, 2.0), (-4898, 3359.4, 2.2), (-4892, 3356, 1.6), (-4886, 3361.5, 0.6), (-4901, 3367, 2.6)): d.dish(x, z, Y, 0.75, t)
    for x, z, h in ((-4890.6, 3370.6, 1.9), (-4892.4, 3371.6, 1.2)):       # (the roof garden's two bears clipped of green)
        u, v = x + 4880, z - 3330; k.lathe('lawn', u, v, [(0.3, Y), (0.62, Y + 0.3 * h), (0.58, Y + 0.55 * h), (0.34, Y + 0.68 * h), (0.42, Y + 0.84 * h), (0.3, Y + h), (0, Y + 1.04 * h)], 0x7fae5c, 9)
    e = Deck(k, PL, 33)
    for i in range(3): e.cooler(-4851 + i * 4.4, 3378 + i * 2.9, 41.3, 4)
    e.box('metal', -4849, 3390, 7, 4, 41.3, 43.6, 0x9aa1a8)


def oldhouse(w, g, tall):
    """The two storeys at the street: pink plaster with white bands and casings, a dark mansard with dormers over the eaves."""
    top = 13.0; col = 0xdca893; Z = w.zone(-99, g + 8.0)
    w.face('plaster', Z, lambda u, v, y: dim(col, 0.84 + 0.16 * min(1, max(0, (y - g) / 1.2)))); w.face('boards', w.zone(g + 8.0, top if tall else 99), 0x4b545c, -0.0)
    w.box('stone', 0, w.L, 0, 0.09, g - 0.6, g + 0.7, 0xa7a099); w.box('plaster', 0, w.L, 0, 0.10, g + 4.1, g + 4.35, 0xf1ebe0, ''); w.box('plaster', -0.2, w.L + 0.2, 0, 0.42, g + 7.7, g + 8.05, 0xf1ebe0, ''); w.box('plaster', 0, w.L, 0, 0.2, g + 7.35, g + 7.7, 0xe8dfd2, '')
    n = max(1, round(w.L / 3.0)); b = w.L / n
    for i in range(n):
        s = (i + 0.5) * b; k = w.k
        if i % 5 == 2: w.door(s, g + 0.1, 1.4, 2.6, 0x57473c, 0xf1ebe0)
        else: w.win(s - 0.65, s + 0.65, g + 1.1, g + 3.3, 2, 2, 0xf4efe6, p=0.08); w.box('plaster', s - 0.95, s + 0.95, 0, 0.16, g + 0.85, g + 1.0, 0xf1ebe0, '')
        w.win(s - 0.55, s + 0.55, g + 4.95, g + 6.8, 2, 2, 0xf4efe6, p=0.08); w.box('plaster', s - 0.85, s + 0.85, 0, 0.16, g + 4.7, g + 4.85, 0xf1ebe0, ''); w.box('plaster', s - 0.9, s + 0.9, 0, 0.2, g + 6.95, g + 7.12, 0xf1ebe0, '')
        for q in (-0.78, 0.78): w.box('plaster', s + q - 0.1, s + q + 0.1, 0, 0.1, g + 4.85, g + 6.95, 0xf1ebe0)
        if w.y1 - g > 9.5 and i % 2 == 0: w.box('plaster', s - 0.75, s + 0.75, 0, 0.7, g + 8.1, g + 9.9, 0xe9e2d6, ''); w.box('metal', s - 0.9, s + 0.9, 0, 0.85, g + 9.9, g + 10.05, 0x4b545c, ''); k.face('glass', [w.P(s - 0.5, 0.72, g + 8.45), w.P(s + 0.5, 0.72, g + 8.45), w.P(s + 0.5, 0.72, g + 9.65), w.P(s - 0.5, 0.72, g + 9.65)], 0x54647a, w.N)
    for q in (0.25, w.L - 0.25): w.box('plaster', q - 0.25, q + 0.25, 0, 0.07, g + 0.7, g + 7.4, 0xefe6da)


# ---------------------------------------------------------------- SEB's head office, Tornimäe 2
def seb(k):
    """Square panes of blue glass cut on the slant, a white ribbed roof falling along it, a crown of dark steel beams."""
    for w in walls(k, PL, 269, -4840, 3296):
        g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5; lo = g + 6.6 if street else -99
        if w.L < 0.8: w.face('metal', w.poly, 0x59636f); continue
        w.curtain(w.zone(lo), 'seb', 1.55, 1.75, y0=g + 6.6, col=0x9fb0c2)
        n = max(1, round(w.L / 1.55)); b = w.L / n; m = int((w.y1 - g - 6.6) / 1.75)
        if w.L > 25:                                                # single dark panes, in a stair up one half and a pillar down the other
            q = round(n * 0.70); w.slots([(q + (1 if j % 4 > 1 else 0) + j // 9, j) for j in range(1, m, 3)] + [(3 + j // 3, j) for j in range(6, m - 4, 4)] + [(4 + j // 3, j + 1) for j in range(6, m - 4, 4)], b, 1.75, g + 6.6)
        if street:                                                   # the foot: tall dark glass between posts, set back behind them
            w.shops(w.zone(-99, lo), g, 6.6, 3.1, 0x2c3137, fc=0x3a424c, sill=0.8)
            if w.L > 30:
                for i in range(1, round(w.L / 6.2)): s = i * 6.2; w.box('concrete', s - 0.35, s + 0.35, 0.2, 0.9, g - 0.5, g + 6.0, 0xa7adb2)
                w.box('metal', 0.5, w.L - 0.5, 0, 1.2, g + 6.0, g + 6.45, 0x7a8590, '')
        w.coping(0xd2d9df, y=20, h=0.2, out=0.15)
        if faces(w, -0.40, 0.92, 0.99) and w.L > 40: w.sign(w.L * 0.36, g + 9.2, 'S|E|B', 2.7, WHITE); w.door(w.L * 0.36, g, 3.2, 2.8)
        if faces(w, -0.70, -0.72, 0.99) and w.L > 30: w.sign(w.L - 8.5, 74, 'S|E|B', 3.2, WHITE)
        if faces(w, 0.40, 0.92, 0.95) and w.y0 > 40 and w.L > 3 and w.mid[0] < -4838: w.sign(w.L / 2, 77, 'S|E|B', 2.4, WHITE)
    def lay(x, z, y, n): return ('boards', 0xdfe5e8) if n[1] < 0.97 else 0xbdb29c if y > 40 else ROOF
    roofs(k, PL, 269, -4840, 3296, lay)
    B = lambda a, b, w=0.75: k.bar('metal', (a[0] + 4880, a[1] - 3330, a[2]), (b[0] + 4880, b[1] - 3330, b[2]), w, w, 0x3b3f46)
    A, C, T = (-4863.4, 3302.4), (-4851.9, 3307.3), 101.5                # the crown
    B((*A, 84), (*A, T)); B((*C, 84), (*C, T)); B((*A, T), (*C, T)); B((*A, T), (-4845.6, 3285.2, 84.4)); B((*C, T), (-4836.4, 3295.6, 84.4)); B((*A, 92.5), (*C, 92.5), 0.4)
    d = Deck(k, PL, 23)
    for i in range(4):
        for j in range(2): d.cooler(-4847 + i * 6 + j * 1.2, 3309.6 + i * 2.4 - j * 3.4, 49.0, 4)
    for i in range(3): d.cooler(-4821 + i * 0.4, 3300 + i * 5, 49.0, 3)
    u, v = -4833 + 4880, 3304 - 3330; Q = [(u - 3.6, v - 2.4, 49.2), (u + 3.4, v - 2.6, 49.2), (u + 0.4, v + 3.8, 49.2)]            # (the skylight, a flat pyramid of glass)
    for i in range(3): a, b = Q[i], Q[(i + 1) % 3]; k.face('glass', [a, b, (u, v - 0.5, 52)], 0x6f93b4, ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - v + 0.5, 1)); k.bar('metal', a, (u, v - 0.5, 52), 0.14, 0.14, WHITE); k.bar('metal', a, b, 0.2, 0.3, WHITE)
    for x, z in ((-4826.2, 3293.4), (-4825.0, 3292.8)): d.pipe([(x, z, 49), (x, z, 78)], 0.28, 0x6e7780)


# ---------------------------------------------------------------- SKYON, Maakri 30 (newer than the map: off the laser flight of 2023)
SKY = dict(o=(-4912.1, 3415.7), a=math.radians(64.75), l=26.4, w=16.5, top=99.4)
SHARD = (0x3f5684, 0x35466c, 0x4f6d92, 0x9a4c7f, 0x7d3f6c, 0x5c90a2, 0x2c3442, 0x343d4d, 0x8393a4, 0xaab5c0)


def shard(col):
    """A pane's own colour as `curtain shard` wants it (the glass shows a fifth of it under its mirror)."""
    f = lambda v: (lambda x: 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)(min(1.0, 4.6 * ((v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4)))
    return sum(round(255 * f(col >> i & 255)) << i for i in (16, 8, 0))


def skyon(k):
    """Every floor's panes cut across into triangles of blue, plum, teal and dark glass; on the side to the west they lean out."""
    c, s = math.cos(SKY['a']), math.sin(SKY['a']); X = lambda u, v: (SKY['o'][0] + u * c - v * s + 4880, SKY['o'][1] + u * s + v * c - 3330); r = random.Random(30); pane = [0]
    def ids(): i = pane[0] = pane[0] + 1; return (i % 61 + 0.5, i // 61 + 0.5)                    # (a triangle is a pane of its own: one mirror, one lean)
    def side(u0, v0, u1, v1, y0, y1, out, lean, bay=3.0, row=3.45, gap=()):
        a, b = X(u0, v0), X(u1, v1); L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / bay)); m = max(1, round((y1 - y0) / row)); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        N = (out[0] * c - out[1] * s, out[0] * s + out[1] * c); P = lambda q, o, y: (a[0] + d[0] * q + N[0] * o, a[1] + d[1] * q + N[1] * o, y); bw, rh = L / n, (y1 - y0) / m
        J = [[(q * bw + (r.uniform(-0.28, 0.28) * bw if 0 < q < n else 0), y0 + p * rh) for q in range(n + 1)] for p in range(m + 1)]
        O = [[(r.uniform(0.05, 0.5) if lean else 0) if 0 < q < n else 0 for q in range(n + 1)] for p in range(m + 1)]
        for p in range(m):
            for q in range(n):
                V = [(*J[p][q], O[p][q]), (*J[p][q + 1], O[p][q + 1]), (*J[p + 1][q + 1], O[p + 1][q + 1]), (*J[p + 1][q], O[p + 1][q])]
                for T in ((V[:3], [V[0], V[2], V[3]]) if r.random() < 0.5 else ([V[0], V[1], V[3]], V[1:])):
                    col = shard(r.choice(SHARD)); tri = [P(t[0], t[2], t[1]) for t in T]; A, B = ([q[i] - tri[0][i] for i in range(3)] for q in tri[1:]); m3 = (A[1] * B[2] - A[2] * B[1], A[2] * B[0] - A[0] * B[2], A[0] * B[1] - A[1] * B[0]); h = math.hypot(*m3) or 1.0; h = -h if m3[0] * N[0] + m3[1] * N[1] < 0 else h
                    k.face('curtain shard', tri, col, tuple(q / h for q in m3), lit=True, uv=[ids()] * 3)
                    k.bar('metal', P(T[0][0], T[0][2] + 0.02, T[0][1]), P(T[2][0], T[2][2] + 0.02, T[2][1]), 0.07, 0.07, 0xc9ced4 if lean else 0x99a2ad, skip='az')
        for p in range(m + 1):
            for q in range(n): k.bar('metal', P(J[p][q][0], O[p][q] + 0.02, J[p][q][1]), P(J[p][q + 1][0], O[p][q + 1] + 0.02, J[p][q + 1][1]), 0.07, 0.07, 0xc9ced4 if lean else 0x99a2ad, skip='az')
        for q in (0, L): k.bar('metal', P(q, 0.03, y0), P(q, 0.03, y1), 0.16, 0.16, 0xa9b1ba, skip='az')
    l, w, top = SKY['l'], SKY['w'], SKY['top']
    for a in ((0, 0, l, 0, 21.3, top, (0, -1), False), (l, 0, l, w, 21.3, top, (1, 0), False), (l, w, 0, w, 11, top, (0, 1), True), (0, w, 0, 0, 21.3, top, (-1, 0), False)): side(*a)
    f = lambda u, v, y: (*X(u, v), y)
    k.face('concrete', [f(0, 0, top - 0.9), f(l, 0, top - 0.9), f(l, w, top - 0.9), f(0, w, top - 0.9)], 0xd9dbdb, (0, 0, 1))
    for (u0, v0), (u1, v1) in (((0, 0), (l, 0)), ((l, 0), (l, w)), ((l, w), (0, w)), ((0, w), (0, 0))): k.bar('concrete', f(u0, v0, top - 0.1), f(u1, v1, top - 0.1), 0.4, 1.7, 0xdfe2e3)
    d = Deck(k, PL, 64.75); W = lambda u, v: (X(u, v)[0] - 4880, X(u, v)[1] + 3330)
    for i in range(3): d.cooler(*W(5 + i * 7.5, 2.6), top - 0.9, 5, False); d.cooler(*W(5 + i * 7.5, w - 2.6), top - 0.9, 5, False)
    for i in range(6): d.box('metal', *W(4 + i * 3.4, w / 2), 0.9, 7.5, top + 0.2, top + 1.0, 0xc3c9cd)
    for u, out in ((0.4, (-1, 0)), (l - 0.4, (1, 0))):                  # its name on a frame at both ends
        N = (out[0] * c, out[0] * s); t = (N[1], -N[0]); m = X(u, w / 2); F = Front.__new__(Front); F.k, F.a, F.d, F.n, F.proud, F.L = k, m, t, N, 0.0, 10
        F.sign(0, top + 1.2, 'SKYON', 2.2, WHITE, depth=0.2, o=0.3, space=1.15)
        for q in (-5.2, -2.6, 0, 2.6, 5.2): k.bar('metal', F.P(q, 0.15, top), F.P(q, 0.15, top + 3.6), 0.1, 0.1, STEEL, skip='a')
        for y in (top + 1.3, top + 3.2): k.bar('metal', F.P(-5.4, 0.15, y), F.P(5.4, 0.15, y), 0.08, 0.08, STEEL)
    # its foot: the map's own block there, five storeys, shops and the bank at the street, the terrace with a rail over them
    for w in walls(k, PL, 451, -4913, 3428, 30):
        if w.mid[0] > -4896: continue                                                # (the house beside it has the same number: the map's own, not drawn again here)
        if w.y1 < 15: w.face('plaster', w.poly, 0xc9b9a6); continue
        g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5
        if w.L < 1.2: w.face('metal', w.poly, 0x4a5361); continue
        if faces(w, 0, 1, 0.3) and w.mid[1] > 3436: w.face('concrete', w.poly, lambda u, v, y: mixed(0xcfd2d3, 0xe6e8e8, (y - 4) / 18)); w.coping(0xdfe2e3, y=15); continue
        n = max(1, round(w.L / 3)); b = w.L / n; r2 = random.Random(round(w.L * 10)); y0 = g + 5.2 if street else w.y0
        for y in np.arange(y0, w.y1 - 1.5, (w.y1 - y0) / max(1, round((w.y1 - y0) / 3.6))):
            h = (w.y1 - y0) / max(1, round((w.y1 - y0) / 3.6))
            for i in range(n):
                q = [(i * b, y), ((i + 1) * b, y), ((i + 1) * b, y + h), (i * b, y + h)]
                for T in ((q[:3], [q[0], q[2], q[3]]) if r2.random() < 0.5 else ([q[0], q[1], q[3]], q[1:])):
                    Z = Polygon(T).intersection(w.poly); col = shard(r2.choice(SHARD)); q0 = ids(); w.face('curtain shard', Z, col, uv=lambda s, y, q0=q0: q0); A, B = T[0], T[2]
                    if Z.area > 3: k.bar('metal', w.P(A[0], 0.03, A[1]), w.P(B[0], 0.03, B[1]), 0.06, 0.06, 0x99a2ad, skip='az')
            w.level(w.poly, y, 0.08, 0.1, 0x99a2ad)
        for i in range(n + 1): w.upright(w.zone(y0), min(w.L - 0.04, max(0.04, i * b)), 0.08, 0.07, 0x99a2ad)
        if street:
            w.shops(w.zone(-99, y0), g, 5.2, 2.6, 0x2f343c, fc=0x3a414b)
            if w.L > 20: w.sign(w.L * 0.5, w.y1 - 1.9, 'coop Pank', 1.5, WHITE, o=0.3); w.door(w.L * 0.5, g)
        w.coping(0x59616c, y=15)
    roofs(k, PL, 451, -4913, 3428, lambda x, z, y, n: (0x9b968e if y > 15 else ('pantiles', 0xb0705c)) if x < -4896 else None, r=30)
    m = X(l / 2, SKY['w'] / 2); PL.block(m[0] - 4880, m[1] + 3330, SKY['a'], l, SKY['w'], 12, top - 0.9)


# ---------------------------------------------------------------- Radisson Collection, Rävala pst 3
def radisson(k):
    """White slabs with dark bands to the south and west, a sheet of green blue glass to the east and north, the round crown over it."""
    W = walls(k, PL, 506, -4975, 3352); SIGNS = [max((w for w in W if w.n @ np.array(n) > 0.98 and w.y1 > 75 and w.L > 7), key=lambda w: w.y1 * 0.4 + w.L) for n in ((1.0, -0.08), (-0.08, -1.0))]
    for w in W:
        g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5; lo = g + 4.6 if street else -99; tall = w.y1 > 45
        if w.L < 0.8: w.face('metal', w.poly, 0xaab1b8); continue
        if not tall:
            w.panes(w.zone(lo), 1.6, 3.6, y0=g + 4.6, lo=0x76889a, hi=0xa9bccb, h=(0.12, 0.7, 0x8e979f), v=(0.08, 0.07, 0x5b646e)); w.coping(0xa3a9ae, y=10)
        else:
            white = w.n[0] < -0.4 or w.n[1] > 0.6 or w.L < 5
            if white:
                Z = w.zone(lo); w.face('concrete', Z, lambda u, v, y: mixed(0xcdd1d3, 0xe9ebea, min(1, y / 70)))
                if w.L > 3:
                    y = 33.0 if w.y0 > 20 else g + 8.0
                    while y < w.y1 - 2.5:                            # dark bands of windows, a pane set back behind sills
                        for a, b in runs(Z, (-1, y + 0.7), (w.L + 1, y + 0.7)):
                            a, b = a - 1 + 0.5, b - 1 - 0.5
                            if b - a > 1.5: w.face('panes', box(a, y, b, y + 1.5), 0x8595a8, 0.02, lambda s, h, y=y: (round(y * 1.3) % 8 + s / 1.5, 0.2 + round(y) % 8 + (h - y) / 2.3)); w.box('metal', a, b, 0, 0.16, y - 0.14, y, 0xf0f1f0, ''); w.box('metal', a, b, 0, 0.16, y + 1.5, y + 1.6, 0xd9dcdd, '')
                        y += 3.4
                    for s in (0.25, w.L - 0.25): w.upright(Z, s, 0.18, 0.5, 0xf0f1f0, part='concrete')
            else: w.curtain(w.zone(lo), 'radisson', 1.5, 3.4, y0=g + 4.6, col=0x9fb8be)
            w.coping(0xe3e6e7, y=30)
            if w in SIGNS: w.box('metal', w.L / 2 - min(5.4, w.L * 0.45), w.L / 2 + min(5.4, w.L * 0.45), 0, 0.2, w.y1 - 5.2, w.y1 - 1.2, 0xd9d3c4, ''); q = min(1.1, w.L * 0.09); w.sign(w.L / 2, w.y1 - 2.9, 'RADISSON', q, DARK, o=0.2); w.sign(w.L / 2, w.y1 - 4.4, 'COLLECTION', q * 0.55, DARK, o=0.2)
        if street: w.shops(w.zone(-99, lo), g, 4.6, 2.4, 0x3a4048, fc=0x6d757d)
        if street and w.L > 14: w.door(w.L * 0.4, g); w.box('metal', w.L * 0.4 - 3, w.L * 0.4 + 3, 0, 2.2, g + 3.0, g + 3.3, 0xc9cfd4, '')
    roofs(k, PL, 506, -4975, 3352, lambda x, z, y, n: 0xa58f80 if 8 < y < 40 else ROOF)
    d = Deck(k, PL, 4)
    for x, z, y in ((-4999, 3352, 90), (-4995, 3338, 84)): pass


# ---------------------------------------------------------------- the hotel at Ants Laikmaa 5
def laikmaa(k):
    """A slab of white fins: bands of dark windows between them, blue glass at one end."""
    for w in walls(k, PL, 465, -4959, 3215):
        g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5; lo = g + 4.8 if street else -99
        if w.L < 0.8: w.face('metal', w.poly, 0xc3c9ce); continue
        if w.y1 > 45 and w.L > 8: w.panes(w.zone(lo), 1.5, 3.3, y0=g + 4.8, lo=0x8c9cb0, hi=0xc6d5e6, h=(0.16, 1.25, 0xe3e6e7), v=(0.32, 0.12, 0xeceeee))
        else: w.panes(w.zone(lo), 1.6, 3.5, y0=g + 4.8, lo=0x8596a6, hi=0xb9c9d6, h=(0.12, 0.5, 0xc3c9ce), v=(0.10, 0.08, 0xb0b8c0))
        w.coping(0xdfe3e5, y=10)
        if street: w.shops(w.zone(-99, lo), g, 4.8, 2.5, 0x3a4048, fc=0x6d757d)
    roofs(k, PL, 465, -4959, 3215, 0xa79a90)
    d = Deck(k, PL, -5)
    d.cooler(-4958, 3216, 84.6, 7); d.cooler(-4969, 3218, 84.6, 4); d.box('metal', -4951, 3222, 4, 3, 84.6, 87, 0xb5bcc2)


# ---------------------------------------------------------------- up the street: striped flats, the newspaper's house, the round tower
PQ = Place('cityplaza', (-4860.0, 3530.0), 0.0)          # (a file of its own: a model's corners reach 160 m from its point)


def flats(k):
    """Maakri 36: pale teal panels, a storey high, narrow windows that jump from side to side as they go up."""
    r = random.Random(36)
    for w in walls(k, PQ, 482, -4898, 3508):
        g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5; tall = w.y1 > 40; lo = g + 4.2 if street else w.y0
        if w.L < 1.2 or w.y1 - w.y0 < 4: w.face('plaster', w.poly, 0xb9bfc0); continue
        if street: w.shops(w.zone(-99, lo), g, 4.2, 2.6, 0x3a4048, fc=0x6d757d)
        side = w.n[0] < -0.5; tone = ((0xa9c9c4, 0x9cbfbb, 0xb6d2cd) if side else (0xd9dcdb, 0xcfd3d3, 0xe2e4e2) if abs(w.n[1]) > 0.7 else (0xb4b9bd, 0x8d949b, 0xc9cdce)); n = max(1, round(w.L / 1.2)); b = w.L / n; m = max(1, round((w.y1 - 1 - lo) / 3.0)); f = (w.y1 - 1 - lo) / m
        w.face('plaster', w.zone(w.y1 - 1), tone[0])
        for i in range(n):
            c = tone[(i * 7 + i // 3) % 3]
            for a, h in runs(w.zone(lo, w.y1 - 1), ((i + 0.5) * b, -50), ((i + 0.5) * b, 400)): w.face('plaster', box(i * b, a - 50, (i + 1) * b, h - 50), lambda u, v, y, c=c: mixed(dim(c, 0.93), c, min(1, (y - lo) / 30)))
        for j in range(m + 1): w.level(w.zone(lo, w.y1), lo + j * f, 0.025, 0.05, 0x8b9294, ends=False)
        for q in range(0, n - 1, 4):
            for j in range(m):
                a = (q + r.choice((0.2, 0.2, 1.2, 1.2, 2.2))) * b; y = lo + j * f
                if a + 1.6 * b > w.L - 0.2: continue
                k.face('panes', [w.P(a, 0.02, y + 0.35), w.P(a + 1.55 * b, 0.02, y + 0.35), w.P(a + 1.55 * b, 0.02, y + 2.6), w.P(a, 0.02, y + 2.6)], 0x8fa0b2, w.N, uv=[(u0 + r.randrange(8), v0 + r.randrange(8)) if 0 else (u0 + (q * 3 + j * 5) % 8, v0 + (j * 3 + q) % 8) for u0, v0 in ((0.05, 0.16), (0.95, 0.16), (0.95, 0.84), (0.05, 0.84))])
                for e in (a, a + 1.55 * b): w.box('metal', e - 0.05, e + 0.05, 0, 0.09, y + 0.3, y + 2.65, 0x565e66)
                w.box('metal', a, a + 1.55 * b, 0, 0.12, y + 0.24, y + 0.35, 0xd9dddd, ''); w.box('metal', a, a + 1.55 * b, 0, 0.09, y + 2.6, y + 2.68, 0x565e66, '')
        w.coping(0xd5d8d8, y=12)
    roofs(k, PQ, 482, -4898, 3508, lambda x, z, y, n: 0xa58f86)
    d = Deck(k, PQ, 0)
    for x, z, y in ((-4901, 3521, 68.2), (-4898, 3527, 68.2)): d.cooler(x, z, y, 4)
    for x, z in ((-4904, 3503), (-4903, 3512)): d.box('metal', x, z, 2.2, 1.4, 68.2, 69.6, 0xc3c9cd)


def postimees(k):
    """Maakri 23A: grey plaster in smooth sheets, bands of windows round the curved front, two storeys of glass over it all."""
    W = walls(k, PQ, 462, -4837, 3455); best = max((w for w in W if w.n @ np.array((0.54, -0.84)) > 0.97 and w.y1 > 50), key=lambda w: w.poly.area)
    for w in W:
        g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5; lo = g + 4.6 if street else -99; tall = w.y1 > 45
        if w.L < 0.8: w.face('plaster', w.poly, 0x6f7275); continue
        Z = w.zone(lo, 43.6)
        if tall:
            w.panes(w.zone(max(lo, 43.6)), 1.5, 3.6, y0=43.6, lo=0x8fa4b0, hi=0xc3d6de, h=(0.10, 0.12, 0xb9c1c7), v=(0.08, 0.07, 0xa3adb5))
            for a, b in runs(w.poly, (-1, 43.6), (w.L + 1, 43.6)): w.box('metal', a - 1, b - 1, 0, 0.3, 43.4, 43.75, 0xc9ced1, '')
        w.face('plaster', Z, lambda u, v, y: mixed(0x77797c, 0x909295, min(1, (y - 3) / 40)))
        y = (g + 5.8) if street else w.y0 + 1.2; front = w.n[1] < -0.6 or w.n[0] > 0.9
        while y < min(43.0, w.y1) - 2.2 and w.L > 2:
            for a, b in runs(Z, (-1, y + 0.8), (w.L + 1, y + 0.8)):
                a, b = a - 1, b - 1; e = 0.05 if front else 1.4
                if b - a - 2 * e < 1.2: continue
                w.face('panes', box(a + e, y, b - e, y + 1.75), 0x93a5b3, 0.02, lambda s, h, y=y: (s / 1.4, 0.18 + round(y) % 8 + (h - y) / 2.6))
                w.box('metal', a + e, b - e, 0, 0.14, y - 0.12, y, 0xc3c8cb, ''); w.box('metal', a + e, b - e, 0, 0.10, y + 1.75, y + 1.83, 0x55595e, '')
                for i in range(1, round((b - a - 2 * e) / 1.4)): w.box('metal', a + e + i * 1.4 - 0.035, a + e + i * 1.4 + 0.035, 0, 0.09, y, y + 1.75, 0x9fa6ab)
            y += 3.4
        if street: w.shops(w.zone(-99, lo), g, 4.6, 2.6, 0x2f343a, fc=0x565b61); w.L > 12 and w.door(w.L * 0.5, g)
        w.coping(0xb4b9bc, y=10)
    roofs(k, PQ, 462, -4837, 3455, lambda x, z, y, n: ROOF if y > 40 else 0x86888b)
    w = best; best.sign(w.L * 0.5, w.y1 + 0.7, 'postimees', 1.7, 0xc8342e, o=0.3, depth=0.25)
    for i in range(6): s = w.L * 0.5 - 5 + 2 * i; k.bar('metal', w.P(s, 0.1, w.y1), w.P(s, 0.25, w.y1 + 1.6), 0.07, 0.07, STEEL, skip='a')
    d = Deck(k, PQ, 18)
    for x, z in ((-4838, 3454), (-4832, 3453)): d.cooler(x, z, 53.0, 4)


def plaza(k):
    """City Plaza, Tartu mnt 2: a round tower of dark glass, a thin blade a floor all round it, a slot up each side."""
    for w in walls(k, PQ, 642, -4850, 3593):
        g = M.ground(*w.at(w.L / 2, 1.0)); street = w.y0 < g + 1.5; lo = g + 5.0 if street else -99
        if w.y1 - w.y0 < 3: w.face('metal', w.poly, 0x4d5661); continue
        slot = abs(w.n @ np.array((0.89, 0.45))) > 0.99 and w.L > 5; flat = w.L > 3.5
        w.curtain(w.zone(lo), 'plaza', 1.05 if not flat else 1.4, 3.4, y0=g + 5.0, col=0x98a6b4)
        if slot:
            for y in np.arange(g + 5.0, w.y1, 3.4): w.level(w.zone(lo), y, 0.03, 0.5, 0x4a5562)
        if street: w.shops(w.zone(-99, lo), g, 5.0, 2.2, 0x2f343a, fc=0x47505a)
        w.coping(0x8f9aa5, y=10, h=0.4, out=0.3)
    roofs(k, PQ, 642, -4850, 3593, 0x9a968f)
    d = Deck(k, PQ, 26.6); top = 59.9
    for x, z in ((-4856, 3588), (-4852, 3601), (-4844, 3597)): d.cooler(x, z, top, 4)
    n = (0.45, -0.89); t = (n[1], -n[0]); m = (-4841.5 + 4860, 3578.8 - 3530); F = Front.__new__(Front); F.k, F.a, F.d, F.n, F.proud, F.L = k, m, t, n, 0.0, 12
    F.sign(0, 62.6, 'Luminor', 2.6, WHITE, depth=0.22, o=0.3)
    for s in np.linspace(-6.4, 6.4, 7): k.bar('metal', F.P(s, 0.15, top), F.P(s, 0.15, 65.8), 0.12, 0.12, STEEL, skip='a'); k.bar('metal', F.P(s, 0.1, 65), F.P(s, -2.6, top + 0.1), 0.1, 0.1, STEEL)
    for y in (62.4, 65.6): k.bar('metal', F.P(-6.6, 0.15, y), F.P(6.6, 0.15, y), 0.1, 0.1, STEEL)


# ---------------------------------------------------------------- everything into its file
if __name__ == '__main__':
    only = sys.argv[1:]
    for place, F, H in ((PL, dict(tornimae=tornimae, maakri=maakri, seb=seb, skyon=skyon, radisson=radisson, laikmaa=laikmaa), ((453, -4804, 3416), (456, -4869, 3375), (269, -4840, 3296), (506, -4975, 3352), (465, -4959, 3215))),
                        (PQ, dict(flats=flats, postimees=postimees, plaza=plaza), ((482, -4898, 3508), (462, -4837, 3455), (642, -4850, 3593)))):
        K = {}
        for name, f in F.items():
            if only and name not in only: continue
            k = K[name] = Kit(0.0, seed=3); f(k)
            for q in k.f: q.lit = q.lit or q.part == 'panes' or q.part.startswith('curtain')
            print(name, sum(len(q.p) - 2 for q in k.f), 'triangles', flush=True)
        for h in H: place.house(*h, None, hide=True, reach={453: 72}.get(h[0], 0))
        if place is PL: place.houses.append(dict(base=451, x=-4915.3, z=3427.7, wall=place.last, reach=26, hide=1))      # (SKYON's foot alone: its neighbour bears the same number)
        if place is PQ: place.houses.insert(2, dict(base=462, x=-4875.0, z=3491.0, wall=place.last, hide=1))      # (the colour survey's second point on that house, as tartumnt.py's Stockmann has)
        if not only: place.save(K)
