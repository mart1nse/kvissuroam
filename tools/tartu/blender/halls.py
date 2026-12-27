"""What Tartu's shopping centres and halls that a car drives into are made of (Martin, 26 Dec 2026: "make it possible to drive into
kaubamaja, kvartal, tasku, ahhaa keskus, aura center and lõunakeskus in tartu"): the Delta's own way (delta.py), as a kit that any
house can be built with. A recipe (tasku.py, aura.py ...) says the outline, the doors, the fronts, where the shops and the ways
between them lie; here are the fronts of glass with their open doors, the shops with what stands in them, galleries round a skylight,
escalators, the light inside, and the numbers the game needs beside the shapes (src/world/tartu/<name>plan.json, src/world/tartu/halls.js).

The frame: u along the house's own front, v into it or out of it as the recipe likes, y the map's height. `begin` takes the map's
points and turns them into it. What is seen is written as pieces by kind: `shell` (the house from outside), `fine` (thin bars, near only),
`sun` (panels on the roof), `far` (one lit sheet behind each pane, for a hall seen from afar), `near` (the clear glass) and `in` (the
halls, lit). The light is worked out here and stands in the corners' colours: no lamp in the scene, no picture.

Any city's (27 Dec 2026, Martin: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into"): `begin(...,
city='hel')` takes that map's ground and writes public/data/<map>/bake/halls/<name>.bin and src/world/<map>/halls/<name>.json. A place whose outside is
another recipe's (a church, a station) draws nothing but `in` and `near` here: its doorways are open in that recipe, and only the inside is this kit's."""
import json
import math
import os
import random
import sys
import time
from contextlib import contextmanager
from multiprocessing import get_context
from types import SimpleNamespace

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import walls as survey                                                  # noqa: E402  (the map's ground; before Tallinn's own `walls` could be found)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tln', 'blender'))
import bpy
import mapdata
import parts
from parts import BVHTree, Kit, ROOT, Vector, dim, mixed, soft, write

for g in ('slabs', 'boards', 'render', 'wood', 'pavers', 'flags', 'panels', 'brick', 'concrete', 'paint', 'metal'): parts.GRAIN[f'lit {g}'] = parts.GRAIN.get(g, 1.6)
parts.GRAIN['clear'] = 1.0
DARK, WIN, GOLD, BLACK, PALE, CAP, SOLAR, ROOFC = 0x3f3d40, 0x4d6478, 0xc09a4e, 0x2b2b2e, 0xb9b8b4, 0xc9cdd0, 0x2f3d60, 0xd9dadb
WHITE, OAK, OAK2, SLAB, STEEL, GREEN, PLANT = 0xf1ede6, 0xc79a6b, 0xb0804f, 0xcfc7bb, 0x34363b, 0x4f9a72, 0x5e7f57
SEATS = (0xc7899a, 0x86a3b8, 0xd6b06a, 0x8fae94, 0x9a8fb8, 0xd99a7c)
CLOTH = (0x2f3140, 0xe8e2d8, 0xb8788a, 0x6d86a6, 0xc9a25e, 0x7d9a7e, 0x8d6f95, 0x454a5c, 0xd9c4ae, 0xa3543f, 0xf3f0ea, 0x5b6472)
BOLD, HEAVY, SEMI = ('/usr/share/fonts/opentype/inter/Inter-%s.otf' % n for n in ('Bold', 'Black', 'SemiBold'))
rnd = random.Random(26)
K, H = {}, SimpleNamespace(zone='a', floor=0.0, ceil=4.0, head=3.6, halls=[], shops=[], doors=[], walls=[], posts=[], lamps=[], roofs=[], holes=[], base=[], extra=[], cuts=[], dig=[], sunk=[], cut=[], pools=[], ice=[], under=[], decks=[], hide=None, kept=False, banked=False, level=False, fat=1.0, city='tartu')      # (fat: how much broader the things on its shelves are than a small house's: one with fifty shops has twice the corners else)
def kit(kind, zone=None): n = f'{kind}_{zone or H.zone}'; return K.setdefault(n, Kit(0.0, 61 + len(K)))
def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def flat(y): return (lambda u, v: y) if not callable(y) else y          # (a height, or a plane f(u, v))
def slope(p, q, r):
    """The plane through three points (u, v, y)."""
    a, b, c = np.linalg.solve(np.array([[*x[:2], 1.0] for x in (p, q, r)]), np.array([x[2] for x in (p, q, r)])); return lambda u, v: float(a * u + b * v + c)
class Round:
    """A height that goes by the way from a middle c: a dome's (way (1, 1)), a vault's along u or v ((0, 1), (1, 0)); T: [(metres, height) ...]. In a plan as it is,
    so a car stands on the shell itself (src/world/tartu/halls.js, `level`)."""
    def __init__(self, c, way, T, dy=0.0): self.c, self.w, self.T = c, way, [(a, b + dy) for a, b in T]
    def __call__(self, u, v):
        d = math.hypot((u - self.c[0]) * self.w[0], (v - self.c[1]) * self.w[1])
        for (a, ya), (b, yb) in zip(self.T, self.T[1:]):
            if d <= b: return ya + (yb - ya) * (d - a) / (b - a)
        return self.T[-1][1]
    def less(self, d): return Round(self.c, self.w, self.T, -d)
    def out(self): return dict(c=[round(q, 2) for q in self.c], w=list(self.w), t=[[round(a, 2), round(b, 2)] for a, b in self.T])
def under(y, d): return y.less(d) if isinstance(y, Round) else (lambda u, v: y(u, v) - d) if callable(y) else y - d
def abc(y):
    if isinstance(y, Round): return y.out()
    y = flat(y); q = [round(y(0, 0), 5), round(y(1, 0) - y(0, 0), 5), round(y(0, 1) - y(0, 0), 5)]; return q if any(q[1:]) else round(q[0], 3)


# ---------------------------------------------------------------- lines and outlines
class Line:
    """A front from a to b (u, v); P(s, o, y): s metres along it, o out of it. `r`: read from outside, it runs to the right."""

    def __init__(self, a, b, out):
        self.a, self.b, self.L = tuple(a), tuple(b), math.dist(a, b)
        self.d = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L)
        n = (self.d[1], -self.d[0])
        self.n = n if n[0] * out[0] + n[1] * out[1] > 0 else (-n[0], -n[1])
        self.N, self.E, self.W, self.I = (*self.n, 0), (*self.d, 0), (-self.d[0], -self.d[1], 0), (-self.n[0], -self.n[1], 0)
        self.r = self.d[0] * self.n[1] - self.d[1] * self.n[0] > 0

    def P(self, s, o, y): return (self.a[0] + self.d[0] * s + self.n[0] * o, self.a[1] + self.d[1] * s + self.n[1] * o, y)
    def p(self, s, o=0.0): return self.P(s, o, 0)[:2]
    def at(self, u, v): return (u - self.a[0]) * self.d[0] + (v - self.a[1]) * self.d[1]
    def off(self, u, v): return (u - self.a[0]) * self.n[0] + (v - self.a[1]) * self.n[1]
    def shifted(self, o): return Line(self.p(0, o), self.p(self.L, o), self.n)

    def block(self, k, part, s0, s1, o0, o1, y0, y1, col, skip='', lit=False):
        """A box on the line: s0..s1 along, o0..o1 out. skip: i (its back), o (its front), a z (its ends), t b."""
        P = self.P
        if 'o' not in skip: k.face(part, [P(s0, o1, y0), P(s1, o1, y0), P(s1, o1, y1), P(s0, o1, y1)], col, self.N, lit)
        if 'i' not in skip: k.face(part, [P(s0, o0, y0), P(s1, o0, y0), P(s1, o0, y1), P(s0, o0, y1)], col, self.I, lit)
        if 'a' not in skip: k.face(part, [P(s0, o0, y0), P(s0, o1, y0), P(s0, o1, y1), P(s0, o0, y1)], col, self.W, lit)
        if 'z' not in skip: k.face(part, [P(s1, o0, y0), P(s1, o1, y0), P(s1, o1, y1), P(s1, o0, y1)], col, self.E, lit)
        if 't' not in skip: k.face(part, [P(s0, o0, y1), P(s1, o0, y1), P(s1, o1, y1), P(s0, o1, y1)], col, (0, 0, 1), lit)
        if 'b' not in skip: k.face(part, [P(s0, o0, y0), P(s1, o0, y0), P(s1, o1, y0), P(s0, o1, y0)], col, (0, 0, -1), lit)

    def sheet(self, k, part, s0, s1, y0, y1, col, o=0.0, lit=False, uv=None):
        k.face(part, [self.P(s0, o, y0), self.P(s1, o, y0), self.P(s1, o, y1), self.P(s0, o, y1)], col, self.N, lit, uv=uv and [uv(s0, y0), uv(s1, y0), uv(s1, y1), uv(s0, y1)])


def area(poly): return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2
def sides(poly):
    """An outline's sides, each looking out."""
    w = 1 if area(poly) > 0 else -1
    return [Line(p, q, ((q[1] - p[1]) * w, -(q[0] - p[0]) * w)) for p, q in zip(poly, poly[1:] + poly[:1])]


def inset(poly, d):
    """An outline with every side d further in (d: a figure, or one a side)."""
    w = 1 if area(poly) > 0 else -1; L = []; d = d if isinstance(d, (list, tuple)) else [d] * len(poly)
    for p, q, e in zip(poly, poly[1:] + poly[:1], d):
        l = math.dist(p, q); n = (-(q[1] - p[1]) / l * w, (q[0] - p[0]) / l * w); L.append(((p[0] + n[0] * e, p[1] + n[1] * e), ((q[0] - p[0]) / l, (q[1] - p[1]) / l)))
    out = []
    for (p, a), (q, b) in zip(L[-1:] + L[:-1], L):
        det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 0.02: out.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) if False else q); continue
        t = ((q[0] - p[0]) * b[1] - (q[1] - p[1]) * b[0]) / det; out.append((p[0] + a[0] * t, p[1] + a[1] * t))
    return out


def begin(name, a, b, out, floor, ceil, head, top, sun=310, city='tartu'):
    """The house's frame (from a to b on the map u grows) and its outline (u, v), turned so that each front reads to the right."""
    l = math.dist(a, b); ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; H.city = city; mapdata.SEC = os.path.join(ROOT, 'public', 'data', city, 'sec')
    H.name, H.o, H.yaw, H.C, H.S = name, tuple(a), math.atan2(-uz, ux), ux, -uz
    H.floor, H.ceil, H.head, H.top = floor, ceil, head, top
    P = [tuple(p) for p in out]
    if area(P) > 0: P.reverse()
    H.out, H.F = P, sides(P); H.poly = Polygon(P)
    q = math.radians(sun); dx, dz = math.sin(q), -math.cos(q); H.sun = Vector((dx * H.C - dz * H.S, 0.42 / 0.905, dx * H.S + dz * H.C)).normalized()
    H.low, H.G = P, H.F
def uv(x, z): a, b = x - H.o[0], z - H.o[1]; return (a * H.C - b * H.S, a * H.S + b * H.C)
def world(u, v): return (H.o[0] + u * H.C + v * H.S, H.o[1] - u * H.S + v * H.C)
_squares = {}
def land(u, v):
    """The map's ground there (its kerbs not counted)."""
    x, z = world(u, v)
    if H.city != 'tartu': return float(mapdata.ground(x, z))
    k = (math.floor((x + 800) / 640), math.floor((z + 800) / 640))
    if k not in _squares: _squares[k] = survey.load(k)
    return float(survey.ground(_squares[k], np.array([x]), np.array([z]))[0])
def ground_line(d):
    """The ground floor's own fronts, d further in than the walls over them (a figure, or f(side's middle) -> d)."""
    H.low = inset(H.out, [d(l.p(l.L / 2), l) for l in H.F] if callable(d) else d); H.G = sides(H.low)
def front(u, v, of=None): return min(of or H.G, key=lambda l: abs(l.off(u, v)) + max(0, -l.at(u, v), l.at(u, v) - l.L) * 2)
@contextmanager
def level(floor, ceil, head=None):
    was = H.floor, H.ceil, H.head; H.floor, H.ceil, H.head = floor, ceil, head or ceil - 0.35
    try: yield
    finally: H.floor, H.ceil, H.head = was
@contextmanager
def zone(z):
    was = H.zone; H.zone = z
    try: yield
    finally: H.zone = was


# ---------------------------------------------------------------- what a car meets
def wall(a, b, out, top, low=None):
    """A wall a car stops at, from a to b (u, v), from the side `out` looks to, for a car below `top` (and above `low`)."""
    d = (b[0] - a[0], b[1] - a[1])
    if math.hypot(*d) < 0.05: return
    if d[1] * out[0] - d[0] * out[1] < 0: a, b = b, a
    H.walls.append([*(round(q, 2) for q in (*a, *b, top))] + ([round(low, 2)] if low is not None else []))
def both(a, b, out, top, low=None): wall(a, b, out, top, low); wall(a, b, (-out[0], -out[1]), top, low)
def post(u, v, hu, hv, top, way=(1, 0)): H.posts.append([round(q, 3) for q in (u, v, hu, hv, top, *way)])
def door(name, at, w, far=2.6, head=None, col=GOLD, line=None, g=None):
    """A way in: near the point `at` (u, v) of the ground floor's fronts, w wide, its ramp `far` metres long down to the ground g before it."""
    line = line or front(*at); s = min(line.L - w / 2 - 0.3, max(w / 2 + 0.3, line.at(*at)))
    if g is None:
        g = min(land(*line.p(s + q, far)) for q in (-w / 2, 0, w / 2)); print(f'door {name}: ground {g:.2f}, floor {H.floor:.2f}, a climb of {100 * (H.floor - g) / far:.0f} %', flush=True)
    D = dict(name=name, line=line, s=s, w=w, g=g, far=far, head=head or H.head, floor=H.floor, col=col); H.doors.append(D); return D


# ---------------------------------------------------------------- fronts
def glassfront(line, s0, s1, top, stone=(), bay=1.9, foot=0.35, bar=BLACK, band=DARK, rail=None, stand=0.0, tone=1.0, glow=(0x857a69, 0x9d917c, 0x787062)):
    """A ground floor of clear glass from s0 to s1: posts, a rail, open at the doors that lie on this line; over it a band up to `top`.
    stone: stretches (s0, s1) of closed wall, left for the recipe to fill. foot: how far down its plinth reaches."""
    k, y, h = kit('shell'), H.floor, H.head
    doors = [d for d in H.doors if d['line'] is line and s0 <= d['s'] <= s1]
    holes = sorted([(d['s'] - d['w'] / 2, d['s'] + d['w'] / 2) for d in doors] + list(stone)); spans, x = [], s0
    for a, b in holes: spans.append((x, a)); x = b
    spans.append((x, s1)); r0 = rail or y + 2.4
    for a, b in spans:
        if b - a < 0.06: continue
        n = max(1, round((b - a) / bay))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            line.sheet(kit('near'), 'clear', p, q, y, h, 0x5a6f74)
            z = (0.8 + 0.3 * rnd.random()) * tone                       # (from afar a lit hall is this: seats and goods below, a lit wall, the ceiling's edge)
            m0, m1 = y + (h - y) * 0.34, y + (h - y) * 0.74
            for y0, y1, c0, c1 in ((y, m0, 0x4a443d, glow[0]), (m0, m1, glow[0], glow[1]), (m1, h, glow[1], glow[2])):
                line.sheet(kit('far'), 'lit render', p, q, y0, y1, lambda u, v, w, y0=y0, c0=c0, c1=c1: dim(c0 if w < y0 + 0.01 else c1, z))
        for i in range(n + 1): s = a + (b - a) * i / n; line.block(k, 'paint', s - 0.035, s + 0.035, -0.1, 0.08, y, h, bar, 'tb')
        line.block(k, 'paint', a, b, -0.05, 0.05, r0, r0 + 0.08, bar, 'az'); line.block(k, 'paint', a, b, -0.07, 0.06, y, y + 0.1, bar, 'azb')
        line.block(k, 'concrete', a, b, 0, 0.1, y - foot - 0.3, y + 0.02, 0x8b8a88, 'azib')
    if top > h: line.block(k, 'paint', s0, s1, -0.09, 0.07 + stand, h, top, band, 'azt')
    for d in doors: portal(d, bar)


def portal(d, bar=BLACK):
    """An open door: a frame as deep as the wall, its glass leaves slid to both sides, its threshold a ramp down to the ground."""
    k, line, a, b, h, y = kit('shell'), d['line'], d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, d['head'], d['floor']
    line.block(k, 'metal', a - 0.02, a + 0.14, -0.28, 0.3, y, h - 0.02, d['col'], 'tb'); line.block(k, 'metal', b - 0.14, b + 0.02, -0.28, 0.3, y, h - 0.02, d['col'], 'tb')
    line.block(k, 'metal', a - 0.02, b + 0.02, -0.28, 0.3, h - 0.2, h + 0.02, d['col'])
    line.block(k, 'lamp', a + 0.3, b - 0.3, -0.04, 0.04, h - 0.215, h - 0.2, 0xfff1d8, 'tazio', lit=True)
    for s, w in ((a - 1.55, 1.45), (b + 0.1, 1.45)):                  # (the leaves, behind the panes beside the door)
        if s < 0.2 or s + w > line.L - 0.2: continue
        line.sheet(kit('near'), 'clear', s, s + w, y, y + 2.4, 0x5a6f74, -0.2)
        for q in (s, s + w - 0.06): line.block(k, 'paint', q, q + 0.06, -0.23, -0.17, y, y + 2.4, bar, 'tb')
    A, B, r, g, f = [line.P(a, 0.0, y), line.P(b, 0.0, y)], None, 6, d['g'] - 0.04, d['far']; B = [line.P(b, f, g), line.P(a, f, g)]
    for i in range(r):                                                 # (the ramp: ribbed steel at the sill, then concrete)
        p, q = i / r, (i + 1) / r
        k.face('metal' if i == 0 else 'concrete', [lerp(A[0], B[1], p), lerp(A[1], B[0], p), lerp(A[1], B[0], q), lerp(A[0], B[1], q)], 0x8d9092 if i == 0 else 0xaeaba6, (0, 0, 1))
    for s, w in ((a, line.W), (b, line.E)): k.face('concrete', [line.P(s, 0, y), line.P(s, f, g), line.P(s, f, g - 0.3), line.P(s, 0, g - 0.3)], 0x8f8d89, w)


def shade_(col, q): return dim(col, q) if not callable(col) else col
def rise(line, k, part, s0, s1, y0, top, col, o=0.0, lit=False, uv=None):
    """One sheet from y0 up to a sloping edge."""
    a, b = top(*line.p(s0)), top(*line.p(s1))
    if max(a, b) > y0 + 0.02: k.face(part, [line.P(s0, o, y0), line.P(s1, o, y0), line.P(s1, o, max(y0, b)), line.P(s0, o, max(y0, a))], col, line.N, lit)
def skin(line, part, s0, s1, y0, y1, col, o=0.0, step=6.0, rows=(), vary=0.07, k=None, lit=False):
    """A stretch of wall in plates about `step` long, each its own shade (y1: a height or a sloping edge)."""
    k = k or kit('shell'); n = max(1, round((s1 - s0) / step))
    if callable(y1):
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; z = min(y1(*line.p(a)), y1(*line.p(b))); ys = [y0, *[y for y in rows if y0 + 0.05 < y < z - 0.05]]
            for p, q in zip(ys, ys[1:]): line.sheet(k, part, a, b, p, q, shade_(col, 1 - vary + 2 * vary * rnd.random()), o, lit)
            rise(line, k, part, a, b, ys[-1], y1, shade_(col, 1 - vary + 2 * vary * rnd.random()), o, lit)
        return
    ys = [y0, *[y for y in rows if y0 + 0.05 < y < y1 - 0.05], y1]
    for i in range(n):
        for a, b in zip(ys, ys[1:]): line.sheet(k, part, s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, a, b, shade_(col, 1 - vary + 2 * vary * rnd.random()), o, lit)


def tallfront(line, s0, s1, top, sill=0.5, bay=2.2, row=1.75, bar=0xdfe2e2, wall=0xe9e8e3, band=0.55, out=0.22, glow=(0x6f8f92, 0x93b6b4, 0x86a4ab), foot=0.35):
    """A hall's front: glass in rows from a low wall up to an edge that may slope (top), open at the doors that lie on this line."""
    k, y, top = kit('shell'), H.floor, flat(top); glass = lambda u, v: top(u, v) - band
    doors = sorted((d for d in H.doors if d['line'] is line and s0 <= d['s'] <= s1), key=lambda d: d['s']); spans, x = [], s0
    for d in doors: a, b = d['s'] - d['w'] / 2, d['s'] + d['w'] / 2; spans += [(x, a, y), (a, b, d['head'])]; x = b
    spans.append((x, s1, y))
    for a, b, low in spans:
        if b - a < 0.06: continue
        z = low + (sill if low == y else 0.0); n = max(1, round((b - a) / bay))
        if low == y: line.block(k, 'concrete', a, b, -0.12, 0.12, y - foot - 0.3, z, wall, 'bz' if b < s1 else 'b'); line.block(kit('in'), 'lit render', a, b, -0.16, -0.13, y, z, WHITE, 'oazb')
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; t = min(glass(*line.p(p)), glass(*line.p(q))); w = 0.8 + 0.3 * rnd.random()
            rise(line, kit('near'), 'clear', p, q, z, glass, 0x5a6f74); m = [z, *[c for c in (y + 1.9, y + 4.6) if z + 0.1 < c < t - 0.1]]
            for j, y0 in enumerate(m):                                    # (from afar: the lit hall)
                c0, c1 = (glow[min(2, j + (y0 > y + 2))], glow[min(2, j + 1)]); f = lambda u, v, h, y0=y0, c0=c0, c1=c1: dim(c0 if h < y0 + 0.01 else c1, w)
                if j + 1 < len(m): line.sheet(kit('far'), 'lit render', p, q, y0, m[j + 1], f)
                else: rise(line, kit('far'), 'lit render', p, q, y0, glass, f)
            for h in np.arange(y + sill + row, t - 0.25, row):
                if h > z + 0.1: line.block(k, 'paint', p, q, -0.05, 0.05, h - 0.03, h + 0.03, bar, 'az')
        for i in range(n + 1): s = a + (b - a) * i / n; line.block(k, 'paint', s - 0.04, s + 0.04, -0.12, 0.07, z, glass(*line.p(s)) + 0.02, bar, 'tb')
    eaves(line, s0, s1, top, band, out, k=k)
    for d in doors: portal(d, bar)
def eaves(line, s0, s1, top, band=0.55, out=0.22, col=0xf1f0ec, back=0.35, k=None):
    """A roof's white edge along a front, sloping with it."""
    k, top = k or kit('shell'), flat(top); n = max(1, round((s1 - s0) / 12)); P = line.P
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; ya, yb = top(*line.p(a)), top(*line.p(b))
        k.face('metal', [P(a, out, ya - band), P(b, out, yb - band), P(b, out, yb), P(a, out, ya)], col, line.N); k.face('metal', [P(a, -back, ya), P(b, -back, yb), P(b, out, yb), P(a, out, ya)], col, (0, 0, 1))
        k.face('metal', [P(a, -0.05, ya - band), P(b, -0.05, yb - band), P(b, out, yb - band), P(a, out, ya - band)], dim(col, 0.8), (0, 0, -1))
    for s, w in ((s0, line.W), (s1, line.E)): y = top(*line.p(s)); k.face('metal', [P(s, -back, y - band), P(s, out, y - band), P(s, out, y), P(s, -back, y)], col, w)


def curtain(line, s0, s1, y0, y1, kind, bay=1.5, row=3.6, col=0xaab4c0, o=0.0, base=None, k=None):
    """Coated glass that mirrors the sky and the street (src/world/curtain.js): one sheet, its panes and bars are the program's."""
    n = max(1, round((s1 - s0) / bay)); w = (s1 - s0) / n; base = y0 if base is None else base; i0 = rnd.randrange(8)
    line.sheet(k or kit('shell'), 'curtain ' + kind, s0, s1, y0, y1, col, o, uv=lambda s, y: (i0 + (s - s0) / w, (y - base) / row))


def pierced(line, s0, s1, y0, y1, opens, part, col, deep=0.2, frame=BLACK, glass=WIN, warm=0.14, bay=1.3, vary=0.07, step=6.0, k=None, o=0.0):
    """A wall with windows set in it: opens [(s0, s1, y0, y1)...]."""
    k = k or kit('shell'); P, N = line.P, line.N; opens = [q for q in opens if q[0] >= s0 - 0.01 and q[1] <= s1 + 0.01]
    ys = sorted({y0, y1, *[q for w in opens for q in w[2:]]})
    for j in range(len(ys) - 1):                                       # (a band at a time: long faces, cut at its windows)
        ym, cuts = (ys[j] + ys[j + 1]) / 2, [s0]
        for w in sorted(w for w in opens if w[2] < ym < w[3]): cuts += [w[0], w[1]]
        cuts.append(s1)
        for a, b in zip(cuts[::2], cuts[1::2]):
            if b - a > 0.01: skin(line, part, a, b, ys[j], ys[j + 1], col, o, step, vary=vary, k=k)
    for a, b, y, z in opens:
        for s, w in ((a, line.E), (b, line.W)): k.face(part, [P(s, o, y), P(s, o - deep, y), P(s, o - deep, z), P(s, o, z)], dim(col, 0.8), w)
        k.face(part, [P(a, o, z), P(b, o, z), P(b, o - deep, z), P(a, o - deep, z)], dim(col, 0.6), (0, 0, -1)); k.face(part, [P(a, o, y), P(b, o, y), P(b, o - deep, y), P(a, o - deep, y)], PALE, (0, 0, 1))
        n = max(1, round((b - a) / bay)); lit = rnd.random() < warm
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            line.sheet(k, 'glass', p, q, y, z, mixed(0xe8cf9f, 0xd8b98a, rnd.random()) if lit else dim(glass, 0.85 + 0.3 * rnd.random()), o - deep)
            if i: line.block(k, 'paint', p - 0.03, p + 0.03, o - deep, o - deep + 0.08, y, z, frame, 'itb')


_text = {}
def glyphs(text, h, font, space=1.0):
    key = (text, h, font, space)
    if key in _text: return _text[key]
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = h / 0.727; cu.align_x = 'CENTER'; cu.resolution_u = 2 if h < 1 else 3; cu.space_character = space
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); V = [(q.co.x, q.co.y) for q in me.vertices]; T = [list(p.vertices) for p in me.polygons]; E = set()
    for t in T: E |= set(zip(t, t[1:] + t[:1]))
    out = (V, T, [(a, b) for a, b in E if (b, a) not in E]); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); _text[key] = out
    return out


def letters(k, line, s, y, text, h, col, o=0.05, part='paint', depth=0.0, font=BOLD, lit=False, back=None, space=1.0, side=None):
    """Words on a wall or standing free, s their middle, y their foot, h a capital's height. depth: how thick; back: their back's colour."""
    V, T, E = glyphs(text, h, font, space); w = 1 if line.r else -1; q = lambda i, d: line.P(s + w * V[i][0], o + d, y + V[i][1])
    for t in T:
        for i in range(1, len(t) - 1, 2):
            f = [t[0], t[i], t[i + 1]] + ([t[i + 2]] if i + 2 < len(t) else [])
            k.face(part, [q(j, depth) for j in f], col, line.N, lit)
            if back is not None: k.face(part, [q(j, 0) for j in f], back, line.I, lit)
    if depth:
        for a, b in E:
            dx, dy = V[b][0] - V[a][0], V[b][1] - V[a][1]; k.face(part, [q(a, 0), q(b, 0), q(b, depth), q(a, depth)], side or dim(col, 0.8), (dy * line.d[0] * w, dy * line.d[1] * w, -dx), lit)
def width(text, h, font=BOLD): V = glyphs(text, h, font)[0]; return max(p[0] for p in V) - min(p[0] for p in V)


def board(k, line, s, y, text, h, col, ink, o=0.05, pad=0.35, deep=0.18, part='paint', font=BOLD, lit=True, w=None, tall=None):
    """A sign: a box on the wall with a word on it (lit: its letters shine)."""
    w = w or width(text, h, font) + 2 * pad; t = tall or h + 2 * pad * 0.7
    line.block(k, part, s - w / 2, s + w / 2, o, o + deep, y, y + t, col, 'i'); letters(k, line, s, y + (t - h) / 2, text, h, ink, o + deep + 0.02, 'lamp' if lit else 'paint', 0, font, lit)


def canopy(line, s0, s1, o1, y, thick=0.35, col=0xe9e8e4, under=0xb7b3ac, ties=0, o0=0.0, k=None):
    """A flat roof out over the pavement."""
    k = k or kit('shell'); line.block(k, 'metal', s0, s1, o0, o1, y, y + thick, col, 'ib'); n = max(1, round((s1 - s0) / 7))
    for i in range(n): k.face('concrete', [line.P(s0 + (s1 - s0) * a, o, y) for a, o in ((i / n, o0), ((i + 1) / n, o0), ((i + 1) / n, o1), (i / n, o1))], under, (0, 0, -1))
    if ties:
        m = max(1, round((s1 - s0) / ties))
        for i in range(m + 1): s = s0 + 0.2 + (s1 - s0 - 0.4) * i / m; k.bar('paint', line.P(s, o1 - 0.25, y + thick), line.P(s, 0.02, y + thick + 1.6), 0.05, 0.05, STEEL)


# ---------------------------------------------------------------- inside: floors, ceilings, walls
def tiles(k, part, poly, y, size, col, up, way=None, lit=False):
    """A face over an outline, in squares of `size` along `way` (the light of its corners is what draws it); y a height or f(u, v)."""
    w = way or (lambda a, b: (a, b)); c, s, o = w(1, 0), w(0, 1), w(0, 0); y = flat(y)
    c, s = (c[0] - o[0], c[1] - o[1]), (s[0] - o[0], s[1] - o[1])
    inv = lambda u, v: ((u - o[0]) * c[0] + (v - o[1]) * c[1], (u - o[0]) * s[0] + (v - o[1]) * s[1])
    for g in getattr(poly, 'geoms', [poly]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.02: continue
        q = Polygon([inv(*p) for p in g.exterior.coords], [[inv(*p) for p in h.coords] for h in g.interiors]); a0, b0, a1, b1 = q.bounds
        for i in range(math.floor(a0 / size), math.ceil(a1 / size)):
            for j in range(math.floor(b0 / size), math.ceil(b1 / size)):
                cell = q.intersection(box(i * size, j * size, (i + 1) * size, (j + 1) * size))
                for r in getattr(cell, 'geoms', [cell]):
                    if r.geom_type != 'Polygon' or r.area < 0.004: continue
                    pts = convexes(r)
                    for m in pts:
                        m = [(*(z := w(*p)), y(*z)) for p in m]; C = col(i, j) if callable(col) else col
                        for n in range(1, len(m) - 1, 2): k.face(part, [m[0], m[n], m[n + 1]] + ([m[n + 2]] if n + 2 < len(m) else []), C, (0, 0, up), lit)


def convexes(r):
    """A cell's piece as convex outlines (a cell cut by a corner of a room is not one)."""
    if not r.interiors and abs(r.convex_hull.area - r.area) < 1e-4: return [r.exterior.coords[:-1]]
    from shapely import constrained_delaunay_triangles
    return [t.exterior.coords[:-1] for t in constrained_delaunay_triangles(r).geoms]


def inner(k, line, s0, s1, y0, y1, part, col, size=1.6, rows=(1.4, 2.8), o=0.0):
    """A wall inside, in panels small enough for its light. rows: heights over the floor it is cut at."""
    if s1 - s0 < 0.01: return
    n = max(1, round((s1 - s0) / size))
    if callable(y1):
        skin(line, part, s0, s1, y0, y1, col, o, size, [H.floor + y for y in rows] + list(np.arange(H.floor + 4.6, 20, 2.2)), 0.0, k); return
    ys = sorted({y0, y1, *[H.floor + y for y in rows if y0 + 0.2 < H.floor + y < y1 - 0.2]})
    for i in range(n):
        for a, b in zip(ys, ys[1:]): line.sheet(k, part, s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, a, b, col, o)


def hall(poly, part='lit slabs', col=SLAB, ceil=WHITE, size=1.4, plane=None, way=None, csize=1.9, cpart='lit render', name=None, cy=None, first=False):
    """A way or a hall one drives in: its floor (plane: f(u, v), where it slopes) and the ceiling at the level's height (cy: another, or a sloping one).
    part None: nothing drawn of its floor, ceil None: of its ceiling. first: asked before what was said earlier."""
    poly = poly if hasattr(poly, 'area') else Polygon(poly)
    H.halls.insert(0 if first else len(H.halls), dict(poly=poly, part=part, col=col, ceil=ceil, y=H.ceil if cy is None else cy, floor=H.floor, plane=plane, size=size, csize=csize, way=way, cpart=cpart, zone=H.zone)); return poly
def fy(u, v):
    p = Point(u, v)
    for h in H.halls:
        if h['plane'] and h['poly'].contains(p): return h['plane'](u, v)
    return next((h['floor'] for h in H.halls if h['poly'].contains(p)), H.floor)


def basin(poly, depth=0.45, rim=1.5, col=0x9ad3da, edge=0x6fa6c6, part='lit pavers', lanes=None, size=1.5):
    """A shallow pool a car drives through: its sides slope in from the deck, the water stands a hand under it."""
    k, y = kit('in'), H.floor; P = list(poly); I = inset(P, rim); pol, low = Polygon(P), Polygon(I)
    for l, a, b in zip(sides(P), I, I[1:] + I[:1]):
        f = lambda u, v, l=l: y + depth * min(0.0, l.off(u, v)) / rim; q = hall([l.a, l.b, b, a], None, ceil=None, plane=f, first=True); tiles(k, part, q, f, size, col, 1)
    hall(low, None, ceil=None, plane=lambda u, v: y - depth, first=True)
    if lanes:                                                             # (n lanes along u, a dark line down the middle of each)
        a0, b0, a1, b1 = low.bounds; w = (b1 - b0) / lanes; lines = unary_union([box(a0 + 1.5, b0 + w * (i + 0.5) - 0.13, a1 - 1.5, b0 + w * (i + 0.5) + 0.13) for i in range(lanes)])
        tiles(k, 'lit render', lines, y - depth, 4, 0x34558f, 1); low_ = low.difference(lines)
    else: low_ = low
    tiles(k, part, low_, y - depth, size, col, 1); ring_ = pol.buffer(0.4, join_style=2).difference(pol); tiles(k, part, ring_, y, size, edge, 1)
    for t in range(math.floor(pol.bounds[0] / 3), math.ceil(pol.bounds[2] / 3)):
        for r in range(math.floor(pol.bounds[1] / 3), math.ceil(pol.bounds[3] / 3)):
            c = pol.intersection(box(t * 3, r * 3, t * 3 + 3, r * 3 + 3))
            for g in getattr(c, 'geoms', [c]):
                if g.geom_type == 'Polygon' and g.area > 0.01:
                    for m in convexes(g): k.face('pool', [(*p, y - 0.07) for p in m], 0xffffff, (0, 0, 1), uv=[(p[0] / 4, p[1] / 4) for p in m])
    H.cuts.append(pol.buffer(0.4, join_style=2)); H.dig.append((pol.buffer(1.0, join_style=2), y - depth - 0.3)); H.pools.append(dict(p=[tuple(round(q, 2) for q in p) for p in P], y=round(y - 0.07, 2))); return pol


def strip(k, a, b, y=None, w=0.12, power=1.0, col=0xfff3df):
    """A line of light under a ceiling."""
    y = H.ceil - 0.02 if y is None else y; l = Line(a, b, (1, 0) if abs(a[0] - b[0]) < abs(a[1] - b[1]) else (0, 1)); l.block(k, 'lamp', 0, l.L, -w / 2, w / 2, y - 0.05, y, col, 't', lit=True)
    n = max(1, round(l.L / 1.5))
    for i in range(n): H.lamps.append((*l.p(l.L * (i + 0.5) / n), y - 0.12, power * l.L / n))
def spots(k, poly, step=2.6, power=1.5, r=0.14, y=None):
    """Round lamps in a ceiling, in rows."""
    y = H.ceil if y is None else y; a0, b0, a1, b1 = poly.bounds; q = poly.buffer(-0.7)
    for u in np.arange(a0 + step / 2, a1, step):
        for v in np.arange(b0 + step / 2, b1, step):
            if not q.contains(Point(u, v)): continue
            k.face('lamp', [(u + r * math.cos(t), v + r * math.sin(t), y - 0.012) for t in (0.4, 1.97, 3.54, 5.11)], 0xfff3df, (0, 0, -1), lit=True); H.lamps.append((u, v, y - 0.1, power))


def ring(k, u, v, y, r, col=0xfff0d6, n=28, up=None):
    """A round lamp hanging from the ceiling."""
    q = lambda t, d: (u + math.cos(t) * d, v + math.sin(t) * d)
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        k.face('lamp', [(*q(a, r - 0.09), y), (*q(b, r - 0.09), y), (*q(b, r + 0.09), y), (*q(a, r + 0.09), y)], col, (0, 0, -1), lit=True)
        for d, s in ((r + 0.09, 1), (r - 0.09, -1)): k.face('lamp', [(*q(a, d), y), (*q(b, d), y), (*q(b, d), y + 0.1), (*q(a, d), y + 0.1)], col, (math.cos(a) * s, math.sin(a) * s, 0), lit=True)
        if i % 4 == 0: H.lamps.append((*q(a, r), y - 0.05, 0.9))
    for i in range(3): a = i * 2.094; k.bar('lit render', (*q(a, r), y + 0.1), (u, v, up or H.ceil + 0.3), 0.015, 0.015, STEEL, 'az')


def column(k, u, v, r=0.3, col=0xdad6ce, part='lit render', y0=None, y1=None):
    y0, y1 = fy(u, v) if y0 is None else y0, H.ceil if y1 is None else y1
    k.lathe(part, u, v, [(r, y0), (r, y0 + 1.2), (r, (y0 + y1) / 2), (r, y1)], col, 12, cap=False); post(u, v, r * 0.9, r * 0.9, y1 - 0.1)


def plant(k, u, v, h=1.5, pot=0.36, col=0xe6e0d6):
    """A plant in a pot: long leaves that rise from its middle and hang over."""
    f = fy(u, v); k.lathe('lit render', u, v, [(pot * 0.72, f), (pot, f + 0.5), (pot * 0.9, f + 0.5), (0.0, f + 0.46)], col, 8, cap=False); leaves(k, u, v, f + 0.3, h); post(u, v, pot, pot, f + 1.4)
def leaves(k, u, v, f, h, n=13, part='lit render'):
    for i in range(n):
        a, r, z, w = i * 2.4 + rnd.random(), h * (0.34 + 0.3 * rnd.random()), h * (0.6 + 0.45 * rnd.random()), 0.09 + 0.05 * rnd.random()
        c, s = math.cos(a), math.sin(a); col = dim(PLANT, 0.8 + 0.5 * rnd.random()); Q = [(x, y, w * g) for (x, y), g in zip([(0.02, 0.3), (r * 0.45, z * 0.85), (r * 0.85, z * 0.95), (r * 1.15, z * 0.72)], (0.3, 1.0, 0.8, 0.05))]
        for (p, y0, w0), (q, y1, w1) in zip(Q, Q[1:]):
            F = [(u + c * p - s * w0, v + s * p + c * w0, f + y0), (u + c * p + s * w0, v + s * p - c * w0, f + y0), (u + c * q + s * w1, v + s * q - c * w1, f + y1), (u + c * q - s * w1, v + s * q + c * w1, f + y1)]
            for up in (1, -1): k.face(part, F, col if up > 0 else dim(col, 0.7), (c * 0.01, s * 0.01, up))
def planter(k, line, s0, s1, w=0.9, h=0.5, col=0xe6e0d6, step=0.9, tall=1.0):
    """A long trough of plants."""
    f = fy(*line.p((s0 + s1) / 2)); line.block(k, 'lit render', s0, s1, -w / 2, w / 2, f, f + h, col, 'b')
    for s in np.arange(s0 + 0.4, s1 - 0.2, step): leaves(k, *line.p(s, 0.15 * (rnd.random() - 0.5)), f + h - 0.25, tall * (0.8 + 0.4 * rnd.random()), 9)
    post(*line.p((s0 + s1) / 2), (s1 - s0) / 2, w / 2, f + h + 0.8, line.d)


def bench(k, u, v, way, w=2.2, col=OAK, back=False):
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); f = fy(u, v)
    l.block(k, 'lit wood', 0, w, -0.24, 0.24, f + 0.4, f + 0.47, col); l.block(k, 'lit render', 0.2, 0.3, -0.2, 0.2, f, f + 0.4, STEEL, 'tb'); l.block(k, 'lit render', w - 0.3, w - 0.2, -0.2, 0.2, f, f + 0.4, STEEL, 'tb')
    if back: l.block(k, 'lit wood', 0, w, 0.2, 0.25, f + 0.55, f + 0.9, col)
    post(u, v, w / 2, 0.26, f + 0.9, way)
def sofa(k, u, v, way, w, col):
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); f = fy(u, v)
    l.block(k, 'lit render', 0, w, -0.42, 0.42, f + 0.12, f + 0.44, col, 'b'); l.block(k, 'lit render', 0, w, 0.26, 0.42, f + 0.44, f + 0.86, dim(col, 0.94), 'b'); post(u, v, w / 2 + 0.05, 0.47, f + 1.0, way)
def table(k, u, v, way, w=1.5, d=0.7, col=0xe9e2d6, h=0.74, f=None):
    f = H.floor if f is None else f; l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0]))
    l.block(k, 'lit wood', 0, w, -d / 2, d / 2, f + h - 0.04, f + h, col, 'b')
    for s in (0.08, w - 0.12): l.block(k, 'lit render', s, s + 0.04, -d / 2 + 0.05, d / 2 - 0.05, f, f + h - 0.04, STEEL, 'tb')
def chair(k, u, v, way, col, f=None):
    f = H.floor if f is None else f; l = Line((u - way[0] * 0.22, v - way[1] * 0.22), (u + way[0] * 0.22, v + way[1] * 0.22), (-way[1], way[0]))
    l.block(k, 'lit render', 0, 0.44, -0.22, 0.22, f + 0.42, f + 0.47, col, 'bo'); l.block(k, 'lit render', 0, 0.44, 0.19, 0.23, f + 0.42, f + 0.86, col, 'baz'); l.block(k, 'lit render', 0.18, 0.26, -0.04, 0.04, f, f + 0.42, STEEL, 'tbaz')
def cafe(k, u, v, col, n=3, solid=True, f=None):
    """A round table and its chairs."""
    f = H.floor if f is None else f; k.lathe('lit wood', u, v, [(0.42, f + 0.7), (0.44, f + 0.73), (0.0, f + 0.74)], 0xe9e2d6, 10, cap=False); k.lathe('lit render', u, v, [(0.24, f), (0.04, f + 0.04), (0.04, f + 0.7)], STEEL, 5, cap=False)
    t = rnd.random() * 6
    for i in range(n): a = t + 2 * math.pi * i / n; chair(k, u + 0.78 * math.cos(a), v + 0.78 * math.sin(a), (-math.sin(a), math.cos(a)), col, f)
    if solid: post(u, v, 0.5, 0.5, f + 1.0)


# ---------------------------------------------------------------- shops
def goods(k, line, s0, s1, o, y, h, w, cols, front=True):
    """A row of things on a shelf: their fronts and a little of their tops."""
    s = s0; w *= 1.75 * H.fat                                                    # (seen through a shop's glass, from a car: a hand's breadth is a pixel)
    while s < s1 - w * 0.5:
        e = min(s1, s + w * (0.8 + 0.5 * rnd.random())); t = y + h * (0.6 + 0.4 * rnd.random()); c = dim(rnd.choice(cols), 0.86 + 0.24 * rnd.random())
        if rnd.random() < 0.94: line.sheet(k, 'lit render', s + 0.01, e - 0.01, y, t, c, o); k.face('lit render', [line.P(s + 0.01, o, t), line.P(e - 0.01, o, t), line.P(e - 0.01, o - 0.18, t), line.P(s + 0.01, o - 0.18, t)], c, (0, 0, 1)) if t < H.floor + 0.95 else None
        s = e
SHELVES = {'books': (0.34, 0.42, (0x8d5b52, 0x55708f, 0xcfa85d, 0x6e8c6c, 0xd8cfc0, 0x7b5f86, 0xb8653f, 0x35404f)), 'food': (0.42, 0.36, (0xd98a5b, 0xe4c45f, 0x86ad6a, 0xc75f5a, 0xf0ead9, 0x7fa9c4, 0xb58ab0)), 'shoes': (0.38, 0.52, (0x30303a, 0x9a6b4a, 0xe9e4db, 0xb4616d, 0x5f7690, 0xcbb28f)),
           'beauty': (0.3, 0.34, (0xf0d9df, 0xe7e2ee, 0xc98aa0, 0xd9c08e, 0xffffff, 0xa9b8d6)), 'pharmacy': (0.3, 0.38, (0xffffff, 0xdfeee6, 0x9fcfb2, 0xe7dccb, 0xc9dcee)), 'toys': (0.42, 0.5, (0xd97a7a, 0xe8c25c, 0x74a7cf, 0x86bf8a, 0xb78bc6, 0xf0ead9)),
           'home': (0.42, 0.55, (0xe9dfd0, 0xb79a7c, 0x8fa391, 0x9aa6b5, 0xd6b8a8, 0x5e5a58)), 'phones': (0.3, 0.6, (0xf4f4f6, 0x2c2e36, 0xc9d3e2)), 'sport': (0.45, 0.5, (0xc75f5a, 0x35404f, 0xe8c25c, 0x74a7cf, 0xf2efe9, 0x86bf8a)), 'clothes': (0.34, 0.5, CLOTH)}
def shelf(k, line, s0, s1, kind, o=0.4, rows=5, y=None, step=0.42, back=0xe9e4da, ends=True):
    """Shelves along a line, `o` deep, with what the shop sells on them."""
    y = H.floor if y is None else y; h, w, cols = SHELVES.get(kind, SHELVES['home']); t = y + 0.16 + rows * step
    n = max(1, round((s1 - s0) / 2.2))
    for i in range(n): line.sheet(k, 'lit render', s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, y, t, dim(back, 0.8), 0.03)
    for r in range(rows + 1): z = y + 0.12 + r * step; k.face('lit wood', [line.P(s0, o, z), line.P(s1, o, z), line.P(s1, o, z + 0.04), line.P(s0, o, z + 0.04)], back, line.N); k.face('lit wood', [line.P(s0, 0, z + 0.04), line.P(s1, 0, z + 0.04), line.P(s1, o, z + 0.04), line.P(s0, o, z + 0.04)], back, (0, 0, 1)) if z < H.floor + 1.4 else k.face('lit wood', [line.P(s0, 0, z), line.P(s1, 0, z), line.P(s1, o, z), line.P(s0, o, z)], back, (0, 0, -1))
    for r in range(rows): goods(k, line, s0 + 0.05, s1 - 0.05, o - 0.06, y + 0.16 + r * step, min(h, step - 0.08), w, cols)
    if ends: line.block(k, 'lit wood', s0 - 0.03, s0, 0, o, y, t, back, 'ib'); line.block(k, 'lit wood', s1, s1 + 0.03, 0, o, y, t, back, 'ib')
def gondola(k, a, b, kind, rows=4):
    """A free row of shelves, both sides."""
    d = (b[0] - a[0], b[1] - a[1]); n = (d[1], -d[0])
    for w in (n, (-n[0], -n[1])): l = Line(a, b, w); shelf(k, l, 0, l.L, kind, 0.42, rows, ends=True); k.face('lit wood', [l.P(0, 0, H.floor + 0.16 + rows * 0.42), l.P(l.L, 0, H.floor + 0.16 + rows * 0.42), l.P(l.L, 0.42, H.floor + 0.16 + rows * 0.42), l.P(0, 0.42, H.floor + 0.16 + rows * 0.42)], 0xe9e4da, (0, 0, 1))
def rack(k, u, v, way, w, cols=None, high=1.55):
    """A rail of clothes."""
    cols = cols or rnd.sample(CLOTH, 4); f = H.floor; l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0]))
    for s in (0.02, w - 0.05): l.block(k, 'lit render', s, s + 0.05, -0.25, 0.25, f, f + 0.04, STEEL, 'bio'); l.block(k, 'lit render', s, s + 0.04, -0.02, 0.02, f + 0.04, f + high + 0.05, STEEL, 'tbaz')
    l.block(k, 'lit render', 0, w, -0.02, 0.02, f + high + 0.01, f + high + 0.05, STEEL, 'baz'); n = max(3, round((w - 0.2) / 0.27 / H.fat)); c = rnd.choice(cols)
    for i in range(n):
        a, b = 0.1 + (w - 0.2) * i / n, 0.1 + (w - 0.2) * (i + 0.9) / n; y0 = f + 0.55 + 0.35 * rnd.random(); y1 = f + high - 0.1
        if rnd.random() < 0.4: c = rnd.choice(cols)
        e = dim(c, 0.85 + 0.3 * rnd.random())
        for o in (0.23, -0.23): k.face('lit render', [l.P(a, o, y0), l.P(b, o, y0), l.P(b, o * 0.14, f + high), l.P(a, o * 0.14, f + high)], e, l.N if o > 0 else l.I)
def counter(k, line, s0, s1, col=OAK, top=WHITE, o0=-0.35, o1=0.35, h=1.0, part='lit boards', solid=False):
    f = fy(*line.p((s0 + s1) / 2)) if solid else H.floor
    line.block(k, part, s0, s1, o0, o1, f, f + h, col, 'b'); line.block(k, 'lit render', s0 - 0.05, s1 + 0.05, o0 - 0.05, o1 + 0.05, f + h, f + h + 0.06, top)
    if solid: post(*line.p((s0 + s1) / 2, (o0 + o1) / 2), (s1 - s0) / 2, (o1 - o0) / 2, f + h + 0.3, line.d)
def stack(k, u, v, way, w, d, kind):
    """A low table with goods in piles."""
    table(k, u, v, way, w, d, 0xe4d9c8); l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); h, q, cols = SHELVES.get(kind, SHELVES['home']); f = H.floor + 0.74
    for a in np.arange(0.1, w - 0.4 * H.fat, 0.52 * H.fat):
        for o in (-d / 4, d / 4): z = 0.06 + 0.2 * rnd.random(); l.block(k, 'lit render', a, a + 0.42 * H.fat, o - 0.14, o + 0.14, f, f + z, rnd.choice(cols), 'bi' if o > 0 else 'bo')
def tag(k, line, s, y, w, h, col, o=0.03): line.sheet(k, 'lit render', s, s + w, y, y + h, col, o)


class Shop:
    """A shop one looks into but does not drive into. pts: its front's two ends on the way before it, then the far side's (the second end's first).
    looks: what each side is: 'shop' (glass, an entrance between its gates, its name over it), 'plain' a wall to the way, 'wall' a wall
    only seen from inside, '' none (an outer front of glass)."""

    def __init__(self, pts, kind, name, col, ink=0xfff6e6, looks=('shop', 'wall', 'wall', 'wall'), size=0.42, font=BOLD, floor=None, wall=WHITE, gate=None, lamp=1.0, air=1.0):
        self.p, self.kind, self.name, self.col, self.ink, self.looks, self.size, self.font, self.floor, self.wall, self.gate, self.lamp, self.air = pts, kind, name, col, ink, looks, size, font, floor, wall, gate, lamp, air      # (air: how far apart its things stand, 1 as usual)
        self.y, self.c, self.zone, self.poly = H.floor, H.ceil, H.zone, Polygon(pts); H.shops.append(self)


def arcade(near, far, shops, ends=('wall', 'wall'), back='wall', **o):
    """A row of shops between two lines (each a pair of points): shops [(how wide in parts, kind, name, colour, ...)]."""
    t = sum(s[0] for s in shops); x = 0
    for i, (w, kind, name, col, *more) in enumerate(shops):
        a, b = x / t, (x + w) / t; x += w; q = {**o, **(more[0] if more else {})}
        q.setdefault('looks', ('shop', ends[1] if i == len(shops) - 1 else 'wall', back, ends[0] if i == 0 else 'wall'))
        Shop([lerp(*near, a), lerp(*near, b), lerp(*far, b), lerp(*far, a)], kind, name, col, **q)


def shopfront(k, l, s, turn=(False, False)):
    """The way's side of a shop: glass in thin dark frames, its entrance with the two gates, the band with its name."""
    L, f, c, T = l.L, s.y, s.c, 0.12; b0, b1 = (0.05 * bool(q) for q in turn)      # (turn: the next side is a front too, their bands meet at the corner)
    sign = min(c - 0.02, f + 3.55); g = f + 2.75
    e = s.gate if s.gate is not None else (L / 2 if L < 9 else L * (0.35 + 0.3 * rnd.random())); w = 1.5 if L > 5 else 1.0; e = min(L - w - 0.5, max(w + 0.5, e)) if L > 4 else L / 2
    for a, b in ((0.0, e - w), (e + w, L)):
        if b - a < 0.3: continue
        l.sheet(kit('near'), 'clear', a, b, f + 0.12, g, 0x5a6f74, -T / 2); l.block(k, 'lit render', a, b, -T, 0, f, f + 0.12, STEEL, 'azb'); n = max(1, round((b - a) / 1.9))
        for i in range(n + 1): x = a + (b - a) * i / n; l.block(k, 'lit render', x - 0.025, x + 0.025, -T, 0, f + 0.12, g, STEEL, 'tb')
    for x in (e - 0.62, e + 0.56): l.block(k, 'lit render', x, x + 0.06, -0.75, -0.2, f, f + 1.5, 0xe8e8ea, 'b')
    l.block(k, 'lit paint', -b0, L + b1, -T, 0.05, g, sign, s.col, 'iazt' if sign < c - 0.1 else 'iaz', False)
    if s.name:
        h = s.size; w = width(s.name, h, s.font)
        if w > L - 0.8: h *= (L - 0.8) / w
        letters(k, l, L / 2 if L < 12 else e, g + (sign - g - h) / 2 + 0.02, s.name, h, s.ink, 0.075, 'lamp', 0, s.font, True)
    if sign < c - 0.03: inner(k, l, 0, L, sign, c, 'lit render', WHITE, 2.4)
    inner(k, Line(l.a, l.b, l.I[:2]), 0, L, g, c, 'lit render', WHITE, 2.4, (), T); both(l.a, l.b, l.n, c - 0.02)


def furnish(k, s):
    """What a shop has in it. f(a, c): a metres along its front, c metres in."""
    P = s.p; W, D = math.dist(P[0], P[1]), math.dist(lerp(P[0], P[1], 0.5), lerp(P[3], P[2], 0.5)); f = lambda a, c: lerp(lerp(P[0], P[1], a / W), lerp(P[3], P[2], a / W), c / D)
    way = tuple((q - p) / W for p, q in zip(P[0], P[1])); deep = tuple((q - p) / D for p, q in zip(lerp(P[0], P[1], 0.5), lerp(P[3], P[2], 0.5))); kind = s.kind
    for c in np.arange(min(1.8, D * 0.4), D - 0.6, 3.2 if D > 7 else 2.6): strip(k, f(W * 0.12, c), f(W * 0.88, c), s.c - 0.02, 0.12, 0.95 * s.lamp)
    back, left, right_ = Line(f(0, D - 0.1), f(W, D - 0.1), (-deep[0], -deep[1])), Line(f(0.1, 0), f(0.1, D), way), Line(f(W - 0.1, 0), f(W - 0.1, D), (-way[0], -way[1])); shut = [bool(q) for q in s.looks]
    if kind in ('clothes', 'sport'):
        for l, ok in ((left, shut[3]), (right_, shut[1])):
            if ok and D > 3: shelf(k, l, 1.6, D - 1.0, 'clothes', 0.4, 2, H.floor + 1.5, 0.45, ends=False); [rack(k, *l.p(q, 0.3), l.d, 1.9) for q in np.arange(2.7, D - 1.4, 2.1)]
        for c in np.arange(2.2, D - 1.6, 2.7 * s.air):
            for a in np.arange(2.4, W - 1.8, 3.0 * s.air): rack(k, *f(a + 0.3 * rnd.random(), c), way if rnd.random() < 0.6 else deep, 1.6 + 0.4 * rnd.random()) if rnd.random() < 0.78 else stack(k, *f(a, c), way, 1.5, 0.8, 'clothes')
        if shut[2] and W > 4: counter(k, back, W * 0.5 - 1.2, W * 0.5 + 1.2, WHITE, OAK, 1.4, 2.0); shelf(k, back, 0.5, W * 0.5 - 1.8, 'shoes' if kind == 'sport' else 'clothes', 0.4, 4); shelf(k, back, W * 0.5 + 1.8, W - 0.5, 'shoes' if kind == 'sport' else 'clothes', 0.4, 4); back.sheet(k, 'lamp', W * 0.5 - 1.4, W * 0.5 + 1.4, H.floor + 1.5, H.floor + 2.9, lambda u, v, y: mixed(0xf3d9c8, 0xc9cfe8, (y - H.floor - 1.5) / 1.4), 0.05, True)
    elif kind in ('food', 'grocery'):
        if D > 9:
            for a in np.arange(2.0, W - 1.4, 2.6): l = Line(f(a, 1.7), f(a, 3.9), way); counter(k, l, 0, 2.2, 0xd8d4cc, 0x3c3e44, -0.4, 0.4, 0.86, 'lit render')      # (the tills)
        for a in np.arange(1.9, W - 1.2, 2.7): gondola(k, f(a, 5.4 if D > 9 else 2.0), f(a, D - 2.2), 'food')
        for l, ok, q in ((back, shut[2], W), (left, shut[3], D), (right_, shut[1], D)):
            if ok: shelf(k, l, 0.6 if l is back else 5.0 if D > 9 else 1.6, q - 0.6, 'food', 0.6, 5)
        if shut[2]: back.block(k, 'lit paint', 0, W, 0.02, 0.1, H.floor + 2.4, H.floor + 3.0, mixed(s.col, WHITE, 0.3), 'ib')
    elif kind in ('books', 'shoes', 'beauty', 'toys', 'home', 'pharmacy'):
        for l, ok, q in ((back, shut[2], W), (left, shut[3], D), (right_, shut[1], D)):
            if ok and q > 3: shelf(k, l, 0.6 if l is back else 1.5, q - 0.6, kind, 0.38, 5, step=0.46)
        for c in np.arange(2.4, D - 1.8, 2.6):
            for a in np.arange(2.2, W - 1.6, 2.9): stack(k, *f(a, c), way, 1.7, 0.9, kind) if rnd.random() < 0.6 else gondola(k, f(a - 0.9, c), f(a + 0.9, c), kind, 3)
        if kind == 'pharmacy' and W > 4: counter(k, back, 0.8, W - 0.8, WHITE, 0xbfe0cc, 1.6, 2.2, 1.05, 'lit render')
    elif kind == 'cafe':
        if shut[2]:
            counter(k, back, 0.8, W - 0.8, OAK, 0x3c3e44, 1.3, 1.95, 1.08)
            for i, a in enumerate(np.arange(1.0, W - 2.0, 1.9)): back.sheet(k, 'lamp', a, a + 1.7, H.floor + 2.1, H.floor + 2.95, mixed(s.col, 0xfff0d8, 0.72), 0.06, True)
            goods(k, back, 1.0, W - 1.0, 1.9, H.floor + 1.14, 0.3, 0.45, SHELVES['food'][2])
        for c in np.arange(1.6, D - 3.0, 2.3 * s.air):
            for a in np.arange(1.5, W - 1.0, 2.3 * s.air): cafe(k, *f(a + 0.3 * rnd.random(), c), SEATS[int(abs(a * 3 + c)) % 6], 3, False)
    elif kind == 'phones':
        for c in np.arange(2.2, D - 1.6, 2.4):
            for a in np.arange(1.8, W - 1.2, 2.6): q = f(a, c); table(k, *q, way, 1.8, 0.8, 0xefe6d8, 0.95); goods(k, Line(f(a - 0.8, c - 0.1), f(a + 0.8, c - 0.1), (-deep[0], -deep[1])), 0, 1.6, 0, H.floor + 0.95, 0.16, 0.34, SHELVES['phones'][2])
        for l, ok, q in ((back, shut[2], W), (left, shut[3], D), (right_, shut[1], D)):
            if ok: [l.sheet(k, 'lamp', x, x + 1.5, H.floor + 1.2, H.floor + 2.5, mixed(s.col, 0xf0f4ff, 0.35 + 0.5 * rnd.random()), 0.05, True) for x in np.arange(0.9, q - 1.9, 1.9)]
    elif kind == 'lockers':
        for c in np.arange(1.6, D - 1.2, 2.6):
            for w in (1, -1):
                l = Line(f(1.4, c), f(W - 1.4, c), (deep[0] * w, deep[1] * w)); n = int(l.L // 0.62)
                for i in range(n): l.block(k, 'lit paint', i * 0.62 + 0.02, i * 0.62 + 0.6, 0, 0.5, H.floor + 0.1, H.floor + 2.1, (s.col, WHITE, mixed(s.col, 0xf0c8d4, 0.55))[(i + int(c * 3)) % 3], 'ibaz')
    elif kind == 'desk':
        for c in np.arange(2.0, D - 1.4, 2.4):
            for a in np.arange(1.6, W - 1.2, 2.8): q = f(a, c); table(k, *q, way, 1.6, 0.8); chair(k, *f(a, c + 0.75), way, SEATS[1]); chair(k, *f(a, c - 0.75), (-way[0], -way[1]), SEATS[3])
        if shut[2]: shelf(k, back, 0.6, W - 0.6, 'books', 0.36, 5)
    if kind not in ('dark',):                                             # (its window: figures' stands without figures, a poster or two)
        for a in (0.9, W - 0.9):
            if W > 5: q = f(a, 0.75); l = Line(f(a - 0.45, 0.6), f(a + 0.45, 0.6), (-deep[0], -deep[1])); l.block(k, 'lit render', 0, 0.9, -0.3, 0.3, H.floor, H.floor + 0.28, WHITE, 'b'); [l.sheet(k, 'lit render', 0.1, 0.8, H.floor + 0.6, H.floor + 1.9, dim(rnd.choice(CLOTH[1:6]) if kind in ('clothes', 'sport') else mixed(s.col, WHITE, 0.5), 1.0), o) for o in (0.0,)]


def shops():
    """The shops' walls, floors, ceilings and what is in them."""
    for s in H.shops:
        with level(s.y, s.c), zone(s.zone):
            k = kit('in'); c = s.poly.centroid
            tiles(k, 'lit boards' if s.kind in ('clothes', 'books', 'home', 'cafe') else 'lit slabs' if s.kind in ('food', 'grocery', 'sport') else 'lit render', s.poly, s.y, 2.2 * H.fat ** 0.5, s.floor or (0xd8b48a if s.kind in ('clothes', 'books', 'home', 'cafe') else 0xdedad3), 1)
            if s.kind != 'dark': tiles(k, 'lit render', s.poly, s.c, 2.8 * H.fat ** 0.5, WHITE, -1)
            for j, look in enumerate(s.looks):
                p, q = s.p[j], s.p[(j + 1) % 4]; m = lerp(p, q, 0.5); out = (m[0] - c.x, m[1] - c.y); l = Line(p, q, out); b = Line(p, q, (-out[0], -out[1]))
                if look == 'shop': shopfront(k, l, s, (s.looks[j - 1] == 'shop', s.looks[(j + 1) % 4] == 'shop'))
                elif look:
                    inner(k, b, 0, b.L, s.y, s.c, 'lit render', s.wall, 2.4, (2.0,), 0.08)
                    if look != 'wall': plainwall(k, l, look, s)
            if s.kind != 'dark': furnish(k, s)


def plainwall(k, l, look, s=None, y0=None, y1=None, solid=True):
    """A closed wall to a way: 'plain' white, 'wood' boards, 'brick', 'posters' a white one with lit pictures on it, 'dark'."""
    y0, y1 = H.floor if y0 is None else y0, H.ceil if y1 is None else y1
    part, col = {'wood': ('lit boards', OAK), 'brick': ('lit brick', 0xb9705a), 'dark': ('lit render', 0x4b4950), 'gold': ('lit render', 0xe0b04a)}.get(look, ('lit render', WHITE))
    inner(k, l, 0, l.L, y0, y1, part, col); l.block(k, 'lit render', 0, l.L, 0, 0.02, y0, y0 + 0.12, STEEL, 'azbi')
    if look == 'posters':
        n = int((l.L - 1.0) // 3.2)
        for i in range(n):
            a = l.L / 2 + (i - (n - 1) / 2) * 3.2 - 0.95; c, d = rnd.sample((0xf0c8a4, 0xc9b0dc, 0x9fc4dc, 0xf0b3bd, 0xf3e3b3, 0xb3d6c2), 2)
            l.block(k, 'lit render', a - 0.06, a + 1.96, 0, 0.07, y0 + 0.9, y0 + 2.86, STEEL, 'i'); l.sheet(k, 'lamp', a, a + 1.9, y0 + 0.96, y0 + 2.8, lambda u, v, y, c=c, d=d: mixed(c, d, (y - y0 - 0.96) / 1.84), 0.08, True)
    if solid: both(l.a, l.b, l.n, y1 - 0.02)


# ---------------------------------------------------------------- galleries round a skylight, escalators
def well(poly, floors, top, deep=3.4, sky=True, rail='glass', cols=None, power=5.0, ribs=2.4, names=()):
    """A hole in the ceiling with the upper floors' galleries round it: floors: their levels, top: the skylight's (or a white ceiling's)."""
    k, P = kit('in'), poly.exterior.coords[:-1]; H.holes.append(poly); poly_l = list(P); S = [Line(l.a, l.b, l.I[:2]) for l in sides(poly_l)]; Y = [*floors, top]; names = list(names); cols = cols or (0xe7b9a5, 0xb9c6de, 0xe7d6ab, 0xb6d0be, 0xcdbcdc, 0xe0a8b0)
    fascia = lambda l, y0, y1: inner(k, l, 0, l.L, y0, y1, 'lit render', WHITE, 2.4, ())
    for l in S:                                                            # (l looks into the hole)
        fascia(l, H.ceil, floors[0] + 0.12)
        for f, y in enumerate(floors):
            z = Y[f + 1] - (0.55 if f + 2 < len(Y) else 0.0); n = max(1, round(l.L / 3.6)); y1 = y + 0.12
            if f: fascia(l, z0, y1)
            l.sheet(kit('near'), 'clear', 0, l.L, y1, y1 + 1.0, 0x5a6f74); l.block(k, 'lit render', 0, l.L, -0.04, 0.04, y1 + 1.0, y1 + 1.06, 0x8d9097, 'az')
            for i in range(n):                                             # (the shops up there: a lit front each, its band of colour)
                a, b = l.L * i / n, l.L * (i + 1) / n; c = cols[(i * 5 + f * 2 + len(names)) % len(cols)]
                l.sheet(k, 'lit render', a, b, y1, y1 + 2.5, lambda u, v, w, c=c: dim(c, 0.72 if w < y1 + 0.1 else 1.05), -deep); l.block(k, 'lit paint', a, b, -deep, -deep + 0.12, y1 + 2.5, min(z, y1 + 3.1), dim(c, 0.62), 'iaz')
                if y1 + 3.1 < z: l.sheet(k, 'lit render', a, b, y1 + 3.1, z, WHITE, -deep)
                k.face('lit render', [l.P(a, 0, z), l.P(b, 0, z), l.P(b, -deep, z), l.P(a, -deep, z)], WHITE, (0, 0, -1)); k.face('lit slabs', [l.P(a, 0, y1), l.P(b, 0, y1), l.P(b, -deep, y1), l.P(a, -deep, y1)], SLAB, (0, 0, 1))
                if names and l.L > 6 and i % 2 == 0: t = names.pop(0); letters(k, l, (a + b) / 2, y1 + 2.62, t, min(0.34, 3.0 / max(1, width(t, 1.0))), 0xfff6e6, -deep + 0.14, 'lamp', 0, BOLD, True)
            for a, b in ((-deep, 0), (l.L, l.L + deep)): l.sheet(k, 'lit render', a, b, y1, z, WHITE, -deep)       # (the hole's corners: the walls meet there)
            k.face('lit render', [l.P(a, 0, z), l.P(b, 0, z), l.P(b, -deep, z), l.P(a, -deep, z)], WHITE, (0, 0, -1)); k.face('lit slabs', [l.P(a, 0, y1), l.P(b, 0, y1), l.P(b, -deep, y1), l.P(a, -deep, y1)], SLAB, (0, 0, 1))
            if l.L > 5: strip(k, l.p(0.5, -1.4), l.p(l.L - 0.5, -1.4), z - 0.02, 0.1, 0.8)
            z0 = z
    over = poly.buffer(deep, join_style=2); a0, b0, a1, b1 = over.bounds
    if sky:                                                                # (the glass over it: the evening sky between its ribs)
        tiles(k, 'lamp', over, top, ribs, lambda i, j: mixed(0xc6cdea, 0xf0cfd6, 0.5 + 0.5 * math.sin(j * 0.9 + i * 0.3)), -1, lit=True)
        for u in np.arange(math.ceil(a0 / ribs) * ribs, a1, ribs):
            q = over.intersection(LineString([(u, b0 - 1), (u, b1 + 1)]))
            for g in getattr(q, 'geoms', [q]):
                if g.length > 0.2: (x, v0), (_, v1) = g.coords[0], g.coords[-1]; k.box('lit render', x - 0.05, x + 0.05, v0, v1, top - 0.28, top - 0.01, WHITE, 'tns')
    else: tiles(k, 'lit render', over, top, 2.4, WHITE, -1); spots(k, over, 3.2, 2.0, y=top)
    a0, b0, a1, b1 = poly.bounds
    for u in np.arange(a0 + 1.2, a1, 2.4):
        for v in np.arange(b0 + 1.2, b1, 2.4):
            if poly.contains(Point(u, v)): H.lamps.append((u, v, top - 0.6, power))


def escalator(k, a, b, y0, y1, w=1.05, col=0x6c7078):
    """Moving stairs from a up to b (u, v), standing still: steps, a glass side with its black rail, the box under them."""
    l = Line(a, b, (b[1] - a[1], a[0] - b[0])); L = l.L; n = max(6, round((y1 - y0) / 0.24)); up = lambda s: y0 + (y1 - y0) * min(1, max(0, (s - 1.0) / (L - 2.0)))
    for i in range(n): s0, s1 = 1.0 + (L - 2.0) * i / n, 1.0 + (L - 2.0) * (i + 1) / n; z = y0 + (y1 - y0) * (i + 1) / n; k.face('lit metal', [l.P(s0, -w / 2, z), l.P(s1, -w / 2, z), l.P(s1, w / 2, z), l.P(s0, w / 2, z)], col, (0, 0, 1)); k.face('lit metal', [l.P(s0, -w / 2, z - (y1 - y0) / n), l.P(s0, w / 2, z - (y1 - y0) / n), l.P(s0, w / 2, z), l.P(s0, -w / 2, z)], dim(col, 0.8), l.W)
    for s0, s1, z in ((0, 1.0, y0 + 0.03), (L - 1.0, L, y1 + 0.03)): k.face('lit metal', [l.P(s0, -w / 2, z), l.P(s1, -w / 2, z), l.P(s1, w / 2, z), l.P(s0, w / 2, z)], 0x9a9da3, (0, 0, 1))
    for o, N in ((w / 2, l.N), (-w / 2, l.I)):
        for i in range(6):
            s0, s1 = L * i / 6, L * (i + 1) / 6; e = o * 1.22; foot = lambda s: max(y0, up(s) - 0.95)
            k.face('lit render', [l.P(s0, e, foot(s0)), l.P(s1, e, foot(s1)), l.P(s1, e, up(s1) + 0.25), l.P(s0, e, up(s0) + 0.25)], 0xdfe0e2, N); k.face('lit render', [l.P(s0, o, up(s0) + 0.25), l.P(s1, o, up(s1) + 0.25), l.P(s1, e, up(s1) + 0.25), l.P(s0, e, up(s0) + 0.25)], 0xb9bcc2, (0, 0, 1))
            kit('near').face('clear', [l.P(s0, o * 1.1, up(s0) + 0.25), l.P(s1, o * 1.1, up(s1) + 0.25), l.P(s1, o * 1.1, up(s1) + 0.95), l.P(s0, o * 1.1, up(s0) + 0.95)], 0x5a6f74, N); k.bar('lit render', l.P(s0, o * 1.1, up(s0) + 0.98), l.P(s1, o * 1.1, up(s1) + 0.98), 0.09, 0.07, BLACK, 'az')
    k.face('lit render', [l.P(1.9, -w * 0.61, y0), l.P(1.9, w * 0.61, y0), l.P(L, w * 0.61, y1 - 0.95), l.P(L, -w * 0.61, y1 - 0.95)], 0xcfd1d4, (l.d[0] * 0.5, l.d[1] * 0.5, -1)); post(*l.p(L * 0.36), L * 0.36, w * 0.65, y0 + 2.6, l.d)


# ---------------------------------------------------------------- roofs
def roof(poly, y, top=None, col=ROOFC, cap=CAP, k=None, thick=0.35, step=9, edge=True, wallpart='metal', wallcol=0xe4e5e4, part='concrete'):
    """A roof over an outline (points or a polygon), flat or a plane, its parapet's cap and inner side (`top`: how high, or as a height); a car may stand on it."""
    k = k or kit('shell'); poly = poly if hasattr(poly, 'area') else Polygon(poly); P = list(poly.exterior.coords[:-1]); f = flat(y); up = 0.4 if top is None else top - y if not callable(y) else top; g = lambda p: (*p[:2], f(*p[:2]) + up + p[2])
    In = poly.buffer(-thick, join_style=2) if edge else poly; tiles(k, part, In, y, step, col, 1); H.roofs.append(dict(p=P, y=y))
    if edge:
        for l in sides(P):
            n = max(1, round(l.L / 14)); q = lambda s, o, d=0.0: g((*l.p(s, o), d))
            for i in range(n):
                a, b = l.L * i / n, l.L * (i + 1) / n; a2, b2 = a + (thick if i == 0 else 0), b - (thick if i == n - 1 else 0)
                if b2 - a2 < 0.05: continue
                k.face('metal', [q(a, 0.05), q(b, 0.05), q(b2, -thick), q(a2, -thick)], cap, (0, 0, 1)); k.face('metal', [q(a, 0.05), q(b, 0.05), q(b, 0.05, -0.14), q(a, 0.05, -0.14)], cap, l.N); k.face(wallpart, [q(a2, -thick, -up), q(b2, -thick, -up), q(b2, -thick), q(a2, -thick)], wallcol, l.I)


def panels(poly, y, step=(1.72, 1.55), way=None):
    """Solar panels in rows, wherever a whole one fits."""
    k = kit('sun'); w = way or (lambda u, v: (u, v)); f = flat(y); a0, b0, a1, b1 = poly.bounds
    from shapely.prepared import prep
    q = prep(poly)
    for v in np.arange(b0, b1, step[1]):
        for u in np.arange(a0, a1, step[0]):
            p = [w(u, v), w(u + step[0] - 0.06, v), w(u + step[0] - 0.06, v + step[1] * 0.64), w(u, v + step[1] * 0.64)]
            if q.contains(Polygon(p)): k.face('paint', [(*p[0], f(*p[0]) + 0.42), (*p[1], f(*p[1]) + 0.42), (*p[2], f(*p[2]) + 0.16), (*p[3], f(*p[3]) + 0.16)], dim(SOLAR, 0.88 + 0.24 * rnd.random()), (0, 0, 1))


def skylight(q, y, rise=1.0, foot=0.5, col=0x6f8fa6, bay=1.6, ridge=0.5, k=None):
    """A long roof light: glass sloping up from both long sides (q: a b along one side, c d back along the other)."""
    k = k or kit('shell'); a, b, c, d = q; m0, m1 = lerp(a, d, ridge), lerp(b, c, ridge); o = Polygon(q).centroid
    for p0, p1 in ((a, b), (d, c)):
        w = max(1, round(math.dist(p0, p1) / bay))
        for i in range(w):
            A, B, C, E = lerp(p0, p1, i / w), lerp(p0, p1, (i + 1) / w), lerp(m0, m1, (i + 1) / w), lerp(m0, m1, i / w)
            k.face('glass', [(*A, y + foot), (*B, y + foot), (*C, y + foot + rise), (*E, y + foot + rise)], dim(col, 0.9 + 0.25 * rnd.random()), (A[0] - E[0], A[1] - E[1], 2)); k.face('metal', [(*A, y), (*B, y), (*B, y + foot), (*A, y + foot)], CAP, (A[0] - E[0], A[1] - E[1], 0))
    for p, r, m in ((a, d, m0), (b, c, m1)): k.face('metal', [(*p, y), (*r, y), (*r, y + foot), (*m, y + foot + rise)], CAP, (p[0] - o.x, p[1] - o.y, 0)); k.face('metal', [(*p, y), (*m, y + foot + rise), (*p, y + foot)], CAP, (p[0] - o.x, p[1] - o.y, 0))
def plantroom(u0, v0, u1, v1, y, h, col=0xaeb2b4, part='metal', k=None): (k or kit('shell')).box(part, u0, u1, v0, v1, y, y + h, col)


# ---------------------------------------------------------------- the light inside
LAMP, SKY, GLOW = (1.0, 0.915, 0.79), (0.62, 0.6, 0.8), (1.0, 0.72, 0.45)
_L = {}
def _first(keys):
    tree, cell, suns, sun, corners = (_L[q] for q in ('tree', 'cell', 'suns', 'sun', 'corners')); out = {}
    for key in keys:
        P = corners[key]; n = Vector(key[3:]).normalized(); got = [0.0, 0.0, 0.0]
        for p in P[:2]:
            i, j = int(p.x // 9), int(p.z // 9); s = 0.0
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for q, w in cell.get((i + a, j + b), ()):
                        d = q - p; r2 = d.length_squared
                        if r2 > 90 and w < 3: continue
                        d /= math.sqrt(r2); c = d.dot(n)
                        if c <= 0.02: continue
                        if tree.ray_cast(p, d, math.sqrt(r2) - 0.06)[3] is None: s += w * c * max(0.12, abs(d.y)) / (r2 + 0.5)
            z = sum(1 for d in suns if d.dot(n) > 0.02 and tree.ray_cast(p, d, 60)[3] is None) / 3 * max(0, sun.dot(n))
            for c in range(3): got[c] += (s * 1.55 * LAMP[c] + z * 0.9 * GLOW[c]) / min(2, len(P))
        out[key] = got
    return out
def _second(keys):
    tree, corners, gave, dirs, first = (_L[q] for q in ('tree', 'corners', 'gave', 'dirs', 'first')); out = {}
    for key in keys:
        n = Vector(key[3:]).normalized(); t = n.orthogonal().normalized(); b = n.cross(t); s = [0.0, 0.0, 0.0]; p = corners[key][0]
        for d in dirs:
            h = tree.ray_cast(p, t * d[0] + b * d[1] + n * d[2], 45); g = SKY if h[3] is None else gave[h[2]] or (0.05, 0.05, 0.06)
            for c in range(3): s[c] += g[c]
        out[key] = tuple(first[key][c] + 1.25 * s[c] / len(dirs) + 0.035 for c in range(3))
    return out
def _spread(f, keys):
    n = 4; parts_ = [keys[i::n * 6] for i in range(n * 6)]; out = {}
    with get_context('fork').Pool(n) as pool:
        for r in pool.imap_unordered(f, parts_): out.update(r)
    return out
def light(power=1.3):
    """What each corner of the lit parts gets: from the lamps near it, from the low sun and the sky through the glass, and from the
    walls round it that got some (one round of that)."""
    kits = [k for n, k in K.items() if n.startswith('in_')]; faces = [f for k in kits for f in k.f if f.part.startswith('lit') and not (f.lit and f.part.startswith('lit art'))]
    solid = [f for f in [*(f for k in kits for f in k.f), *(f for n, k in K.items() if n.startswith('shell_') for f in k.f)] if f.part not in ('clear', 'glass', 'lamp', 'pool')]
    verts, polys = [], []
    for f in solid: n = len(verts); verts += [Vector(p) for p in f.p]; polys.append(tuple(range(n, n + len(f.p))))
    tree = BVHTree.FromPolygons(verts, polys, epsilon=0.0); index = {id(f): i for i, f in enumerate(solid)}; cell = {}
    for u, v, y, w in H.lamps: cell.setdefault((int(u // 9), int(v // 9)), []).append((Vector((u, y, v)), w))
    dirs = [(math.sqrt((i + 0.5) / 26) * math.cos(i * 2.399963), math.sqrt((i + 0.5) / 26) * math.sin(i * 2.399963), math.sqrt(1 - (i + 0.5) / 26)) for i in range(26)]
    corners = {}; keyed = lambda p, n: (*(round(q, 2) for q in p), *(round(q, 1) for q in n))        # (a corner of level or upright faces side by side is worked out once)
    for f in faces:
        n = Vector(f.n); mid = sum((Vector(p) for p in f.p), Vector()) / len(f.p)
        for p in f.p:
            to = mid - Vector(p); l = to.length; corners.setdefault(keyed(p, f.n), []).append(Vector(p) + (to * (min(0.12, l * 0.3) / l) if l > 1e-6 else to) + n * 0.02)
    _L.update(tree=tree, cell=cell, sun=H.sun, suns=[(H.sun + Vector((math.cos(a), math.sin(a * 1.7), math.sin(a))) * 0.05).normalized() for a in (0, 2.1, 4.2)], corners=corners, dirs=dirs)
    keys = list(corners); first = _L['first'] = _spread(_first, keys); gave = _L['gave'] = [None] * len(solid)
    for f in faces: L = [first[keyed(p, f.n)] for p in f.p]; gave[index[id(f)]] = tuple(sum(l[c] for l in L) / len(L) * sum(q[c] for q in f.c) / len(f.c) for c in range(3))
    done = _spread(_second, keys)
    for f in faces: f.c = [tuple(min(1.0, a * power * q) for a, q in zip(col, done[keyed(p, f.n)])) for p, col in zip(f.p, f.c)]
    v = sorted(sum(q) / 3 for f in faces for q in f.c); print('light:', len(corners), 'corners; a tenth, half, nine tenths:', *(round(v[int(len(v) * q)], 2) for q in (0.1, 0.5, 0.9)), flush=True)


# ---------------------------------------------------------------- the end of a recipe
def lay_halls():
    """The ways' floors and ceilings: all of a hall that no shop stands on; and the walls round the ground floor, open at its doors."""
    shut = unary_union([s.poly.buffer(0.01) for s in H.shops] + [Polygon(p).buffer(0.01) if not hasattr(p, 'area') else p for p in H.extra]) if H.shops or H.extra else Polygon()
    holes = unary_union(H.holes) if H.holes else Polygon(); cuts = unary_union(H.cuts) if H.cuts else Polygon()
    for h in H.halls:
        h['open'] = h['poly'].difference(shut).buffer(0); k = kit('in', h['zone'])
        if h['part']: tiles(k, h['part'], h['open'].difference(cuts), h['plane'] or h['floor'], h['size'], h['col'], 1, h['way'])
        if h['ceil'] is not None: tiles(k, h['cpart'], h['open'].difference(holes), h['y'], h['csize'], h['ceil'], -1, h['way'])
    for l in H.G:
        ds = sorted((d for d in H.doors if d['line'] is l), key=lambda d: d['s']); x = 0.0
        for d in ds:
            a, b = d['s'] - d['w'] / 2, d['s'] + d['w'] / 2; upto(l, x, a); x = b; wall(l.p(a), l.p(b), l.n, roof_at(*l.p(d['s'], -0.8)), d['head'] + 0.12)
        upto(l, x, l.L)


def roof_at(u, v): return max((flat(r['y'])(u, v) for r in H.roofs if Polygon(r['p']).contains(Point(u, v))), default=H.top)
def upto(l, a, b, low=None):
    """A wall both ways from a to b of a line, each stretch as high as the roof behind it."""
    if b - a < 0.05: return
    n = max(1, round((b - a) / 2.5)); s = [a + (b - a) * i / n for i in range(n + 1)]; y = [roof_at(*l.p((p + q) / 2, -0.8)) for p, q in zip(s, s[1:])]; i = 0
    for j in range(1, n + 1):
        if j == n or abs(y[j] - y[i]) > 0.45: both(l.p(s[i]), l.p(s[j]), l.n, min(y[i:j]), low); i = j
def storey(poly, y0, k=None):
    """The walls of an upper block that stands back on a lower roof (y0), for a car up there."""
    for l in sides(list(poly)): upto(l, 0, l.L, y0 + 0.3)


def finish(ground=None, zones=None, shade=True, power=1.3, free=None, t0=time.time()):
    """Lays what is left, lights it, writes the two files and the plan. zones: {letter: (u, v, y, r)} the ball round each zone's halls (none: one for all)."""
    if ground is None: ground = float(np.median([land(*l.p(s, 0.6)) for l in H.G for s in np.arange(0.5, l.L, 4.0)]))
    lay_halls(); shops(); print('shapes', round(time.time() - t0, 1), 's', flush=True); light(power); print('lit', round(time.time() - t0, 1), 's', flush=True)
    if shade:
        for n, k in K.items():
            if n.startswith('shell'): k.shade(1.8, 12, 0.7, ground=ground)
    home = H.city == 'tartu'; parts.OUT = os.path.join(ROOT, 'public', 'data', H.city, 'bake', *([] if home else ['halls'])); os.makedirs(parts.OUT, exist_ok=True); M = {}
    # (a corner's place is 16 bits in steps of 5 mm, 160 m each way: a longer house has its shapes set out from its middle)
    us, vs = ([p[i] for k in K.values() for f in k.f for p in f.p] for i in (0, 2)); H.mid = (round((min(us) + max(us)) / 2), round((min(vs) + max(vs)) / 2)) if max(map(abs, (min(us), max(us), min(vs), max(vs)))) > 160 else None
    if H.mid:
        for k in K.values():
            for f in k.f: f.p = [(p[0] - H.mid[0], p[1], p[2] - H.mid[1]) for p in f.p]
    for name, k in K.items():
        kind, z = name.split('_'); m = M.setdefault(name if kind in ('far', 'near', 'in') and zones else kind, Kit(0.0, 7))
        for f in k.f:
            if f.part == 'plaster': f.part = 'concrete'
            if kind == 'in' and f.part.startswith('lit'):                  # (to fetch: light in steps of a sixtieth, and no grain on what is smaller than a chair)
                f.c = [tuple(round(q * 63.75) / 63.75 for q in c) for c in f.c]
                if f.part == 'lit render' and max(math.dist(p, f.p[0]) for p in f.p) < 1.0: f.uv = [(0.0, 0.0)] * len(f.p)
            m.f.append(f)
    out = {n: m for n, m in M.items() if n.split('_')[0] not in ('in', 'near')}; H.shell = any(m.f for m in out.values())
    if H.shell: write(H.name, out)
    write(H.name + 'in', {n: m for n, m in M.items() if n.split('_')[0] in ('near', 'in')})
    count = {}
    for n, m in M.items(): count[n] = sum(len(f.p) - 2 for f in m.f)
    print('triangles', count, flush=True); plan(zones, free)


def strips(poly, step=3.0):
    """Boxes [u, v, half u, half v] that cover an outline."""
    a0, b0, a1, b1 = poly.bounds; out = []
    for v in np.arange(b0, b1, step):
        c = poly.intersection(box(a0 - 1, v, a1 + 1, min(b1, v + step)))
        for g in getattr(c, 'geoms', [c]):
            if g.is_empty or g.area < 0.5: continue
            q = g.bounds
            if out and abs(out[-1][0] - q[0]) < 0.3 and abs(out[-1][2] - q[2]) < 0.3 and abs(out[-1][3] - q[1]) < 0.01: out[-1] = (min(out[-1][0], q[0]), out[-1][1], max(out[-1][2], q[2]), q[3])
            else: out.append(q)
    return [[round((a + c) / 2, 2), round((b + d) / 2, 2), round((c - a) / 2, 2), round((d - b) / 2, 2)] for a, b, c, d in out]


def sunk(floors):
    """The nodes of the map's 2 m ground that stand up through a floor once the digs are made, each brought down as far as that takes: [[i, j, height]],
    x = 2 i, z = 2 j. Where floors lie over one another the lowest counts. (tools/tln/groundcheck.py looks at the result.)"""
    from shapely import contains_xy
    C, S = math.cos(H.yaw), math.sin(H.yaw); node, down = {}, {}; D = [(p, *q) for p, *q in H.dig]
    def g(i, j):
        if (i, j) not in node:
            x, z = i * 2.0, j * 2.0; h = float(mapdata.ground(x, z)); a, b = x - H.o[0], z - H.o[1]; u, v = a * C - b * S, a * S + b * C
            for p, y, *up in D:
                if ((up and up[0]) or h > y) and contains_xy(p, u, v): h = y
            node[i, j] = h
        return node[i, j]
    best = {}
    for f in floors:
        p = Polygon(f['p']).buffer(-0.03); y = f['y'] if isinstance(f['y'], list) else [f['y'], 0, 0]
        if p.is_empty: continue
        a0, b0, a1, b1 = p.bounds; U, V = np.meshgrid(np.arange(a0 + 0.02, a1, 0.2), np.arange(b0 + 0.02, b1, 0.2)); ok = contains_xy(p, U, V)
        for u, v in zip(U[ok], V[ok]): k = (round(u / 0.2), round(v / 0.2)); h = y[0] + y[1] * u + y[2] * v; best[k] = min(best.get(k, (0, 0, 999)), (u, v, h), key=lambda q: q[2])
    for turn in range(40):
        left = 0
        for u, v, y in best.values():
            x, z = world(u, v); i, j = math.floor(x / 2), math.floor(z / 2); s, t = x / 2 - i, z / 2 - j; bad = False
            for Q in (((i, j, (1 - s) * (1 - t)), (i + 1, j, s * (1 - t)), (i, j + 1, (1 - s) * t), (i + 1, j + 1, s * t)),      # (what a wheel feels, then what is drawn: two triangles, cut from the second corner to the third)
                      ((i, j, 1 - s - t), (i + 1, j, s), (i, j + 1, t)) if s + t <= 1 else ((i + 1, j + 1, s + t - 1), (i, j + 1, 1 - s), (i + 1, j, 1 - t))):
                h = sum(g(a, b) * w for a, b, w in Q)
                if h < y + 0.01 - 0.04: continue
                bad = True
                for a, b, w in Q:
                    at = g(a, b)
                    if at > y - 0.12 and (w > 0.02 or (at - y) * w > 0.0005): node[a, b] = down[a, b] = max(y - 0.12, at - (h - y + 0.06) * (1.6 if w > 0.02 and turn < 25 else 1.6 / max(w, 1e-4)))
            left += bad
        if not left: break
    print('sunk:', len(down), 'nodes,', left, 'left'); return [[i, j, round(y, 2)] for (i, j), y in sorted(down.items())]


def phonecut(floors, down):
    """Where the ground as a phone draws it (every second node of the map's, triangles of 4 m) stands up through a floor beside a wall although no node of 2 m
    does: the floors there as four-cornered pieces, which halls.js has cut out of the drawn ground on such a page (src/world/groundcut.js), sharp along the
    wall, the ground outside it as it is. [u, v of the four corners, height or plane]; none at most houses."""
    from shapely import contains_xy
    C, S = math.cos(H.yaw), math.sin(H.yaw); D = [(p, *q) for p, *q in H.dig]; node = {}; out = []
    def g(i, j):
        if (i, j) not in node:
            x, z = i * 2.0, j * 2.0; h = down.get((i, j)); a, b = x - H.o[0], z - H.o[1]; u, v = a * C - b * S, a * S + b * C
            if h is None:
                h = float(mapdata.ground(x, z))
                for p, y, *up in D:
                    if ((up and up[0]) or h > y) and contains_xy(p, u, v): h = y
            node[i, j] = h
        return node[i, j]
    for f in floors:
        p = Polygon(f['p']).buffer(0); y = f['y'] if isinstance(f['y'], list) else [f['y'], 0, 0]
        for part in getattr(p, 'geoms', [p]):
            us = sorted({round(q[0], 2) for q in part.simplify(0.02).exterior.coords}); us = [a for k, a in enumerate(us) if not k or a - us[k - 1] > 0.05]
            for a, b in zip(us, us[1:]):
                for s in getattr(part.intersection(box(a, part.bounds[1] - 1, b, part.bounds[3] + 1)), 'geoms', None) or [part.intersection(box(a, part.bounds[1] - 1, b, part.bounds[3] + 1))]:
                    if s.area < 0.05: continue
                    U, V = np.meshgrid(np.linspace(a + 0.01, b - 0.01, 2 + int((b - a) / 0.35)), np.arange(s.bounds[1] + 0.01, s.bounds[3], 0.35)); ok = contains_xy(s, U, V); hit = []
                    for u, v in zip(U[ok], V[ok]):
                        x, z = world(u, v); i, j = math.floor(x / 4) * 2, math.floor(z / 4) * 2; m, t = x / 4 - i / 2, z / 4 - j / 2
                        h = g(i, j) * (1 - m - t) + g(i + 2, j) * m + g(i, j + 2) * t if m + t <= 1 else g(i + 2, j + 2) * (m + t - 1) + g(i, j + 2) * (1 - m) + g(i + 2, j) * (1 - t)
                        if h > y[0] + y[1] * u + y[2] * v - 0.03: hit.append((u, v))
                    if not hit: continue
                    lo = [min((q[1] for q in s.exterior.coords if abs(q[0] - e) < 0.02), default=None) for e in (a, b)]; hi = [max((q[1] for q in s.exterior.coords if abs(q[0] - e) < 0.02), default=None) for e in (a, b)]
                    if None in lo or None in hi: continue
                    v0, v1 = min(q[1] for q in hit) - 1.5, max(q[1] for q in hit) + 1.5; q = [(a, max(lo[0], v0)), (b, max(lo[1], v0)), (b, min(hi[1], v1)), (a, min(hi[0], v1))]
                    if q[3][1] - q[0][1] > 0.1 and q[2][1] - q[1][1] > 0.1: out.append([round(n, 2) for c in q for n in c] + [f['y']])
    print('cut on phones:', len(out), 'pieces'); return out
def rims(g, y):
    """Where the ground outside stands higher than a kept house's floor: strips inside along those walls, [four corners, height], in which the drawn ground is
    cut level (src/world/groundcut.js), or it would come in under the wall as a slope one square of the map wide."""
    out = []
    for q in getattr(g, 'geoms', [g]):
        P = list(orient(q.simplify(0.1)).exterior.coords)                  # (the floor lies to the left of each side)
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b); d = ((b[0] - a[0]) / max(L, 1e-6), (b[1] - a[1]) / max(L, 1e-6)); n = (-d[1], d[0])
            if L < 0.8 or max(land(a[0] + d[0] * s - n[0] * o, a[1] + d[1] * s - n[1] * o) for s in np.arange(0, L + 1, 1.0) for o in (0.3, 2.0)) < y - 0.07: continue
            p = lambda s, o: (a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o); room = q.buffer(0.02)
            for deep, e in ((w, e) for w in (4.2, 3.0, 2.0, 1.2, 0.6) for e in (0.0, 0.3, 0.8, 1.6)):
                if L > 2 * e + 0.5 and room.contains(Polygon([p(e, 0), p(L - e, 0), p(L - e, deep), p(e, deep)])):
                    out.append([[[round(x, 2) for x in p(*c)] for c in ((e, 0), (L - e, 0), (L - e, deep), (e, deep))], round(y - 0.08, 2)])
                    for t, g in ((0, -1), (L, 1)):                         # (and on past a corner where the floor goes round it)
                        c = [(t, 0.05), (t + g * 2.5, 0.05), (t + g * 2.5, 2.5), (t, 2.5)]
                        if room.contains(Polygon([p(*x) for x in c])): out.append([[[round(x, 2) for x in p(*q)] for q in c], round(y - 0.08, 2)])
                    break
    return out


def plan(zones, free):
    P = lambda pts: [[round(p[0], 2), round(p[1], 2)] for p in pts]; ring_ = lambda g: P(g.exterior.coords[:-1]); floors, ceils = [], []
    for h in H.halls:
        f = h['plane']; y = [round(q, 5) for q in ((f(0, 0), f(1, 0) - f(0, 0), f(0, 1) - f(0, 0)) if f else (h['floor'], 0, 0))]; floors.append(dict(p=ring_(h['poly']), y=y if any(y[1:]) else y[0])); ceils.append(dict(p=ring_(h['poly']), y=abc(under(h['y'], 0.1)))) if h['ceil'] is not None or h.get('cam') else None
    for p, f, c in H.base or [(H.low, H.floor, H.ceil)]: floors.append(dict(p=P(p), y=f)); ceils.append(dict(p=P(p), y=abc(under(c, 0.1))))      # (under the shops too)
    floors = [f for i, f in enumerate(floors) if f not in floors[:i]]      # (a street is laid twice: once for its floor, once for its ceiling's height)
    for g, y in H.under: ceils.append(dict(p=ring_(g), y=abc(y)))      # (outside, under a deck or a roof one drives beneath)
    d = [dict(name=q['name'], a=P([q['line'].p(q['s'] - q['w'] / 2 - 0.1)])[0], d=[round(x, 5) for x in q['line'].d], n=[round(x, 5) for x in q['line'].n], w=round(q['w'] + 0.2, 2), far=q['far'], y=q['floor'], g=round(q['g'] - 0.04, 3)) for q in H.doors]
    # (a house that stays as it is drawn: the doorways to cut into its walls, each [x, z, the way it looks, how wide, its foot and its top])
    cuts = [[P(q), round(y, 2)] for q, y in H.cut]                         # (H.cut: a recipe's own level ground, [its corners, height])
    if H.kept or H.banked:                                                 # (the map's ground goes under every level floor, right to the walls; banked: a house set into a bank; sunk: ramps up from such a floor, whose ground goes with it)
        for y in sorted({h['floor'] for h in H.halls if not h['plane']}):
            g = unary_union([h['poly'].buffer(0.2) for h in H.halls if not h['plane'] and h['floor'] == y] + [q.buffer(0.2) for q, f in H.sunk if f == y]).buffer(-0.25)
            H.dig += [(q.simplify(0.1), y - 0.08) for q in getattr(g, 'geoms', [g]) if q.area > 6]; cuts += rims(g.buffer(0.25), y)
    ways = [[round(q, 3) for q in (*world(*l.p(o.s)), l.n[0] * H.C + l.n[1] * H.S, -l.n[0] * H.S + l.n[1] * H.C, o.w, q['floor'] - 0.05, o.y1)] for q in H.doors for l, o in ((q['line'], q['op']),)] if H.kept else []
    a0, b0, a1, b1 = H.poly.bounds; c = ((a0 + a1) / 2, (b0 + b1) / 2); r = math.hypot(a1 - a0, b1 - b0) / 2; balls = {z: [round(q, 1) for q in (u, y, v, s)] for z, (u, v, y, s) in (zones or {}).items()} or {'': [round(q, 1) for q in (c[0], H.floor + 4, c[1], r)]}
    hide = P((H.hide or H.poly.buffer(0.7, join_style=2)).exterior.coords[:-1])
    out = dict(name=H.name, **({} if H.city == 'tartu' else dict(dir='bake/halls')), **({} if H.shell else dict(inside=1)), o=H.o, yaw=round(H.yaw, 6), c=[round(q, 1) for q in world(*c)], r=round(r, 1), hide=hide, floors=floors, ceils=ceils, **(dict(decks=[dict(p=P(q['p']), y=abc(q['y'])) for q in H.decks]) if H.decks else {}), roofs=[dict(p=P(q['p']), y=abc(q['y'])) for q in H.roofs], doors=d, **(dict(ways=ways) if ways else {}), **(dict(cuts=cuts) if cuts else {}), balls=balls, free=strips(free or H.poly.buffer(1, join_style=2)), walls=H.walls, posts=H.posts, **(dict(dig=[dict(p=ring_(g), y=round(y, 2), **(dict(up=1) if up else {})) for g, y, *up in H.dig]) if H.dig else {}), **(dict(pools=H.pools) if H.pools else {}), **(dict(mid=H.mid) if H.mid else {}), **(dict(hill=H.hill) if getattr(H, 'hill', None) else {}), **(dict(ice=[P(list(g.simplify(0.2).exterior.coords[:-1])) for g in H.ice]) if H.ice else {}))
    if H.level:
        if (N := sunk(floors)): out['sunk'] = N
        if (N := phonecut(floors, {(i, j): y for i, j, y in N})): out['phonecut'] = N
    f = os.path.join(ROOT, 'src', 'world', *(['tartu', f'{H.name}plan.json'] if H.city == 'tartu' else [H.city, 'halls', f'{H.name}.json'])); os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'w') as fh: fh.write(json.dumps(out, separators=(',', ':')) + '\n')
    print('plan:', len(H.walls), 'walls', len(H.posts), 'posts', len(H.doors), 'doors', len(out['free']), 'boxes')
