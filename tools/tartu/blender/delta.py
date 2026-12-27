"""The Delta centre in Blender, its ground floor hollow and its doors open (Martin, 26 Dec 2026: "tartu delta keskus. open up all
the entrances to the inside of it so you can drive through it"): the wing along the forecourt and the one along the river as one
bent house behind its lattice, open under its south end, the office block on Narva mnt, the two bridges between them, and inside the
hall under the long skylight, the foyer, the cafe, the halls through the south wing and the office block with their rooms.

Measured on the Land Board's low laser flight of 2024 (every front a line fitted to its points, 3 cm off) and its slanted air
photos, the fronts after street photographs; none of those are in the repo. The rooms inside are laid out by eye: the ways through
them, the skylights and the doors' places are the real ones, the doors are as wide as a car wants them.
The frame: u along the forecourt from the river corner to Narva mnt, v along the river to the south, y the map's height; `O` and
`YAW` below are the map's place of it. The office block has its own ways in it, `e(s, t)`: s along it to the south, t across to the street.

  <python with bpy, shapely> tools/tartu/blender/delta.py       # public/data/tartu/bake/delta.bin, src/world/tartu/deltaplan.json

The light inside is worked out here (`light`): each corner of a room asks the lamps and the sky through the glass, once straight and
once off the walls, and carries what it got in its colour, so the halls are lit on every device at no cost ('lit' parts of
src/world/tln/bake.js: drawn as they are, no lamp in the scene). The plan holds what the game needs beside the shapes
(src/world/delta.js): the floors, the walls and the posts a car stops at, and the doors."""
import json
import math
import os
import random
import sys

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tln', 'blender'))
import parts
from parts import BVHTree, Kit, ROOT, Vector, dim, mixed, soft, write

O, YAW = (1521.1, 2244.9), 0.6055
FLOOR, CEIL, HEAD = 1.24, 4.72, 4.45                     # (the ground floor, its ceiling, the doors' heads)
ROOF, TOP, LOW = 17.8, 18.2, 14.2                        # (the wings' roof, their parapet, the sunk roof of the south end)
EC, EHEAD, EROOF, ETOP = 4.5, 4.25, 19.9, 20.75          # (the office block's ceiling, doors, roof, parapet)
GAP = (88.8, 100.5)                                      # (the way through under the south wing)
DARK, DARK2, WIN, GOLD, SLAT, BLACK, PALE = 0x3f3d40, 0x4a474a, 0x4d6478, 0xc09a4e, 0xe4e3df, 0x2b2b2e, 0xb9b8b4
STONE, FELT, SOLAR, ROOFC, CAP, RIB = 0x66686c, 0x8b8e92, 0x2f3d60, 0xd9dadb, 0xc9cdd0, 0x38373b
WHITE, OAK, OAK2, SLAB, CARPET, STEEL, GREEN = 0xf1ede6, 0xc79a6b, 0xb0804f, 0xd3d1cc, 0x7f8595, 0x34363b, 0x5e7f57
for g in ('slabs', 'boards', 'render', 'wood', 'concrete'): parts.GRAIN[f'lit {g}'] = parts.GRAIN.get(g, 1.6)
parts.GRAIN['clear'] = 1.0
rnd = random.Random(26)
K = {}
def kit(name): return K.setdefault(name, Kit(0.0, 61 + len(K)))
def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))


# ---------------------------------------------------------------- lines and outlines
class Line:
    """A front from a to b (u, v); P(s, o, y): s metres along it, o out of it."""

    def __init__(self, a, b, out):
        self.a, self.b, self.L = a, b, math.dist(a, b)
        self.d = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L)
        n = (self.d[1], -self.d[0])
        self.n = n if n[0] * out[0] + n[1] * out[1] > 0 else (-n[0], -n[1])
        self.N, self.E, self.W, self.I = (*self.n, 0), (*self.d, 0), (-self.d[0], -self.d[1], 0), (-self.n[0], -self.n[1], 0)

    def P(self, s, o, y): return (self.a[0] + self.d[0] * s + self.n[0] * o, self.a[1] + self.d[1] * s + self.n[1] * o, y)
    def at(self, u, v): return (u - self.a[0]) * self.d[0] + (v - self.a[1]) * self.d[1]
    def shifted(self, o): return Line(self.P(0, o, 0)[:2], self.P(self.L, o, 0)[:2], self.n)

    def block(self, k, part, s0, s1, o0, o1, y0, y1, col, skip='', lit=False):
        """A box on the line: s0..s1 along, o0..o1 out. skip: i (its back), o (its front), a z (its ends), t b."""
        P = self.P
        if 'o' not in skip: k.face(part, [P(s0, o1, y0), P(s1, o1, y0), P(s1, o1, y1), P(s0, o1, y1)], col, self.N, lit)
        if 'i' not in skip: k.face(part, [P(s0, o0, y0), P(s1, o0, y0), P(s1, o0, y1), P(s0, o0, y1)], col, self.I, lit)
        if 'a' not in skip: k.face(part, [P(s0, o0, y0), P(s0, o1, y0), P(s0, o1, y1), P(s0, o0, y1)], col, self.W, lit)
        if 'z' not in skip: k.face(part, [P(s1, o0, y0), P(s1, o1, y0), P(s1, o1, y1), P(s1, o0, y1)], col, self.E, lit)
        if 't' not in skip: k.face(part, [P(s0, o0, y1), P(s1, o0, y1), P(s1, o1, y1), P(s0, o1, y1)], col, (0, 0, 1), lit)
        if 'b' not in skip: k.face(part, [P(s0, o0, y0), P(s1, o0, y0), P(s1, o1, y0), P(s0, o1, y0)], col, (0, 0, -1), lit)


def inset(poly, d):
    """An outline with every side d further in."""
    A = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])); w = 1 if A > 0 else -1
    L = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        l = math.dist(p, q); n = (-(q[1] - p[1]) / l * w, (q[0] - p[0]) / l * w)
        L.append(((p[0] + n[0] * d, p[1] + n[1] * d), ((q[0] - p[0]) / l, (q[1] - p[1]) / l)))
    out = []
    for (p, a), (q, b) in zip(L[-1:] + L[:-1], L):
        det = a[0] * b[1] - a[1] * b[0]; t = ((q[0] - p[0]) * b[1] - (q[1] - p[1]) * b[0]) / det
        out.append((p[0] + a[0] * t, p[1] + a[1] * t))
    return out


def sides(poly):
    A = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])); w = 1 if A > 0 else -1
    return [Line(p, q, ((q[1] - p[1]) * w, -(q[0] - p[0]) * w)) for p, q in zip(poly, poly[1:] + poly[:1])]


CHEV = [(0, 0), (120.5, 0), (93.6, 32.7), (34.8, 32.8), (10.2, 125.1), (0, 125.2)]        # (the lattice's outer face)
OFFICE = [(63.4, 40.2), (87.6, 40.2), (47.8, 88.6), (28.0, 83.3)]
E1, E2 = (-0.6343, 0.7731), (0.7731, 0.6343)
def e(s, t, *y): return (OFFICE[0][0] + E1[0] * s + E2[0] * t, OFFICE[0][1] + E1[1] * s + E2[1] * t, *y)
def cut(poly, v): return next(a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) for a, b in ((poly[3], poly[4]),))        # (the court side of the south wing at v)
CW, CG, EW, EG = inset(CHEV, 0.55), inset(CHEV, 1.05), inset(OFFICE, 0.12), inset(OFFICE, 0.95)
FORE, NARVA, COURTN, COURTS, TIP, RIVER = range(6)
G, GE = sides(CG), sides(EG)
XG = lambda v: cut(CG, v)


# ---------------------------------------------------------------- what the game needs beside the shapes
WALLS, POSTS, DOORS = [], [], []
def wall(a, b, out, top, low=None):
    """A wall a car stops at, from a to b (u, v), from the side `out` looks to, for a car below `top` (and above `low`)."""
    d = (b[0] - a[0], b[1] - a[1])
    if math.hypot(*d) < 0.05: return
    if d[1] * out[0] - d[0] * out[1] < 0: a, b = b, a
    WALLS.append([*(round(q, 2) for q in (*a, *b, top))] + ([round(low, 2)] if low is not None else []))
def both(a, b, out, top, low=None): wall(a, b, out, top, low); wall(a, b, (-out[0], -out[1]), top, low)
def post(u, v, hu, hv, top, way=(1, 0)): POSTS.append([round(q, 3) for q in (u, v, hu, hv, top, *way)])


# the doors: (front, metres along it, how wide, the ground before it, how far out its ramp reaches)
def door(name, line, s, w, g, far=2.6, head=HEAD, col=GOLD):
    D = dict(name=name, line=line, s=s, w=w, g=g, far=far, head=head, col=col); DOORS.append(D); return D


# ---------------------------------------------------------------- fronts
def panes(name, line, s0, s1, doors=(), head=HEAD, top=None, bay=1.75, foot=0.35, stone=()):
    """A ground floor of glass from s0 to s1: dark posts, a rail over the doors' height, open at its doors; what is left between
    the glass and the ceiling is a dark band. stone: stretches (s0, s1) of closed wall."""
    k, top = kit(f'shell_{name}'), top or CEIL + 0.3
    holes = sorted([(d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, 'door', d) for d in doors] + [(a, b, 'stone', None) for a, b in stone], key=lambda h: h[0])
    spans, x = [], s0
    for a, b, kind, d in holes: spans.append((x, a)); x = b
    spans.append((x, s1))
    for a, b in spans:
        if b - a < 0.06: continue
        n = max(1, round((b - a) / bay))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            kit(f'near_{name}').face('clear', [line.P(p, 0, FLOOR), line.P(q, 0, FLOOR), line.P(q, 0, head), line.P(p, 0, head)], 0x5a6f74, line.N)
            # (from afar a lit hall is this: tables and seats below, a wall with the lamps' light on it, the ceiling's edge)
            z = 0.78 + 0.3 * rnd.random()
            for y0, y1, c0, c1 in ((FLOOR, 2.3, 0x4a443d, 0x857a69), (2.3, 3.6, 0x857a69, 0x9d917c), (3.6, head, 0x8f8470, 0x787062)):
                kit(f'far_{name}').face('lit render', [line.P(p, 0, y0), line.P(q, 0, y0), line.P(q, 0, y1), line.P(p, 0, y1)], lambda u, v, y, y0=y0, c0=c0, c1=c1: dim(c0 if y < y0 + 0.01 else c1, z), line.N)
        for i in range(n + 1): s = a + (b - a) * i / n; line.block(k, 'paint', s - 0.035, s + 0.035, -0.1, 0.08, FLOOR, head, BLACK, 'tb')
        line.block(k, 'paint', a, b, -0.05, 0.05, 3.62, 3.7, BLACK, 'az'); line.block(k, 'paint', a, b, -0.07, 0.06, FLOOR, FLOOR + 0.1, BLACK, 'azb')
        line.block(k, 'concrete', a, b, 0, 0.1, foot, FLOOR + 0.02, 0x77787a, 'azib')
        wall(line.P(a, 0, 0)[:2], line.P(b, 0, 0)[:2], line.n, TOP); wall(line.P(a, 0, 0)[:2], line.P(b, 0, 0)[:2], line.I[:2], head + 1)
    line.block(k, 'paint', s0, s1, -0.09, 0.07, head, top, DARK, 'azt')
    for a, b in stone:
        n = max(1, round((b - a) / 1.2))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for y0, y1 in ((foot, 1.5), (1.5, 3.0), (3.0, head)): k.face('stone', [line.P(p, 0.02, y0), line.P(q, 0.02, y0), line.P(q, 0.02, y1), line.P(p, 0.02, y1)], dim(STONE, 0.93 + 0.14 * rnd.random() - (0.1 if y0 == foot else 0)), line.N)
        line.block(k, 'stone', a, b, -0.1, 0.02, foot, head, STONE, 'iotb')
        wall(line.P(a, 0, 0)[:2], line.P(b, 0, 0)[:2], line.n, TOP); wall(line.P(a, 0, 0)[:2], line.P(b, 0, 0)[:2], line.I[:2], head + 1)
    for d in doors: portal(k, name, d)


def portal(k, name, d):
    """An open door: a golden frame as deep as the wall, its glass leaves slid to both sides, its threshold a ramp down to the ground."""
    line, a, b, h = d['line'], d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, d['head']
    line.block(k, 'metal', a - 0.02, a + 0.14, -0.28, 0.3, FLOOR, h - 0.02, d['col'], 'tb'); line.block(k, 'metal', b - 0.14, b + 0.02, -0.28, 0.3, FLOOR, h - 0.02, d['col'], 'tb')
    line.block(k, 'metal', a - 0.02, b + 0.02, -0.28, 0.3, h - 0.2, h + 0.02, d['col'])
    line.block(k, 'lamp', a + 0.3, b - 0.3, -0.04, 0.04, h - 0.215, h - 0.2, 0xfff1d8, 'tazio', lit=True)
    for s, w in ((a - 1.55, 1.45), (b + 0.1, 1.45)):                  # (the leaves, behind the panes beside the door)
        if s < 0.2 or s + w > line.L - 0.2: continue
        kit(f'near_{name}').face('clear', [line.P(s, -0.2, FLOOR), line.P(s + w, -0.2, FLOOR), line.P(s + w, -0.2, 3.6), line.P(s, -0.2, 3.6)], 0x5a6f74, line.N)
        for q in (s, s + w - 0.06): line.block(k, 'paint', q, q + 0.06, -0.23, -0.17, FLOOR, 3.6, BLACK, 'tb')
    A, B, r = [line.P(a, 0.0, FLOOR), line.P(b, 0.0, FLOOR)], [line.P(b, d['far'], d['g'] - 0.04), line.P(a, d['far'], d['g'] - 0.04)], 6
    for i in range(r):                                                 # (the ramp: ribbed steel at the sill, then concrete)
        p, q = i / r, (i + 1) / r
        Q = [lerp(A[0], B[1], p), lerp(A[1], B[0], p), lerp(A[1], B[0], q), lerp(A[0], B[1], q)]
        k.face('metal' if i == 0 else 'concrete', Q, 0x8d9092 if i == 0 else 0xaeaba6, (0, 0, 1))
    for s, w in ((a, line.W), (b, line.E)): k.face('concrete', [line.P(s, 0, FLOOR), line.P(s, d['far'], d['g'] - 0.04), line.P(s, d['far'], d['g'] - 0.3), line.P(s, 0, d['g'] - 0.3)], 0x8f8d89, w)
    wall(line.P(a, 0, 0)[:2], line.P(b, 0, 0)[:2], line.n, TOP, h + 0.12)


def storeys(k, line, s0, s1, floors, top, y0, col, groups, sill=0.72, high=2.62, warm=0.12, part='metal', deep=0.22):
    """The upper floors of a front: a dark skin with its windows in groups, set in it. floors: the levels; groups(floor, s): how
    long the next stretch of windows is and the wall after it."""
    P, N = line.P, line.N
    opens = []
    for f, y in enumerate(floors):
        s = s0 + 0.5 + groups(f)[1] * rnd.random()
        while s < s1 - 1.6:
            w, gap = groups(f); w = min(w, s1 - 0.5 - s)
            if w > 1.1: opens.append((s, s + w, y + sill, y + sill + high))
            s += w + gap
    ys = sorted({y0, top, *[q for o in opens for q in o[2:]]}); tone = {}
    for j in range(len(ys) - 1):                                       # (a band at a time: long faces, cut at its windows)
        ym, cuts = (ys[j] + ys[j + 1]) / 2, [s0]
        for o in sorted(o for o in opens if o[2] < ym < o[3]): cuts += [o[0], o[1]]
        cuts.append(s1)
        for a, b in zip(cuts[::2], cuts[1::2]):
            n = max(1, round((b - a) / 6))
            for i in range(n):
                p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                if q - p > 0.01: k.face(part, [P(p, 0, ys[j]), P(q, 0, ys[j]), P(q, 0, ys[j + 1]), P(p, 0, ys[j + 1])], dim(col, 0.92 + 0.16 * rnd.random()), N)
    for a, b, y, z in opens:
        for s, w in ((a, line.E), (b, line.W)): k.face(part, [P(s, 0, y), P(s, -deep, y), P(s, -deep, z), P(s, 0, z)], dim(col, 0.8), w)
        k.face(part, [P(a, 0, z), P(b, 0, z), P(b, -deep, z), P(a, -deep, z)], dim(col, 0.6), (0, 0, -1)); k.face(part, [P(a, 0, y), P(b, 0, y), P(b, -deep, y), P(a, -deep, y)], PALE, (0, 0, 1))
        n = max(1, round((b - a) / 1.3)); lit = rnd.random() < warm
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            k.face('glass', [P(p, -deep, y), P(q, -deep, y), P(q, -deep, z), P(p, -deep, z)], mixed(0xe8cf9f, 0xd8b98a, rnd.random()) if lit else dim(WIN, 0.85 + 0.3 * rnd.random()), N)
            if i: line.block(k, 'paint', p - 0.03, p + 0.03, -deep, -deep + 0.08, y, z, BLACK, 'itb')


def lattice(k, line, s0, s1, y0, y1, bands):
    """The screen before the wings: thin dark uprights, golden pierced ones here and there, often two together, and pale slats in
    bands before the floors, each of its own length."""
    s = s0 + 0.2
    while s < s1 - 0.05: line.block(k, 'paint', s - 0.02, s + 0.02, -0.12, -0.04, y0, y1, BLACK, 'itb'); s += 0.42 + 0.12 * rnd.random()
    for a, b, step in bands:
        n = max(1, int((b - a) / step))
        for i in range(n + 1):
            y, s = a + (b - a) * i / n, s0 + rnd.random() * 3
            while s < s1 - 0.6:
                l = min(s1 - s, 2.5 + 9 * rnd.random())
                line.block(k, 'paint', s, s + l, -0.04, 0.0, y - 0.03, y + 0.03, dim(SLAT, 0.9 + 0.12 * rnd.random()), 'iaz' + ('b' if y < 9 else 't')); s += l + rnd.choice((0.0, 0.0, 1.6, 3.2)) * rnd.random()


def golden(k, line, s0, s1, y0, y1):
    s = s0 + 0.35
    while s < s1 - 0.2:
        for q in ((s, s + 0.34) if rnd.random() < 0.35 else (s,)):
            a, b = y0 + (0.0 if rnd.random() < 0.8 else 4.2), y1 - (0.0 if rnd.random() < 0.7 else 4.1)
            line.block(k, 'punched', q - 0.075, q + 0.075, -0.05, 0.1, a, b, dim(GOLD, 0.86 + 0.24 * rnd.random()), 'itb')
        s += 1.1 + 1.5 * rnd.random()


STROKES = {'D': [((0, 0), (0, 1)), ((0, 1), (0.42, 1)), ((0.42, 1), (0.62, 0.78)), ((0.62, 0.78), (0.62, 0.22)), ((0.62, 0.22), (0.42, 0)), ((0.42, 0), (0, 0))],
           'E': [((0, 0), (0, 1)), ((0, 1), (0.55, 1)), ((0, 0.5), (0.48, 0.5)), ((0, 0), (0.55, 0))], 'L': [((0, 0), (0, 1)), ((0, 0), (0.55, 0))],
           'T': [((0.32, 0), (0.32, 1)), ((0, 1), (0.64, 1))], 'A': [((0, 0), (0.32, 1)), ((0.32, 1), (0.64, 0)), ((0.12, 0.36), (0.52, 0.36))]}
def letters(k, line, s, o, y, h, text, col, thick=0.12, part='paint', back=False):
    """The house's own name, in strokes (back: read with the line running the other way)."""
    for ch in text:
        for a, b in STROKES[ch]:
            q = [(-1 if back else 1) * x * h for x in (a[0], b[0])]
            k.bar(part, line.P(s + q[0], o, y + a[1] * h), line.P(s + q[1], o, y + b[1] * h), 0.05, thick * h, col) if a[0] != b[0] else line.block(k, part, s + q[0] - thick * h / 2, s + q[0] + thick * h / 2, o - 0.025, o + 0.025, y + a[1] * h, y + b[1] * h, col)
        s += (-1 if back else 1) * h * 0.95


# ---------------------------------------------------------------- the plan of the ground floor
hallL = lambda v: 11.6 + (6.2 - 11.6) * (v - 45) / (GAP[0] - 45)       # (the south wing's hall, narrowing with the house)
hallR = lambda v: 19.7 + (12.75 - 19.7) * (v - 45) / (GAP[0] - 45)
WEST, EAST_N, EAST_S = 51.6, 95.6, 85.6                                 # (the cross way's far side; where the rooms along the long hall end, north and south of it)
door('narva', G[NARVA], G[NARVA].at(*lerp(G[NARVA].a, G[NARVA].b, (15.3 - 1.05) / (31.7 - 1.05))), 7.0, 1.03)
door('entrance', G[NARVA], G[NARVA].at(*lerp(G[NARVA].a, G[NARVA].b, (24.2 - 1.05) / (31.7 - 1.05))), 5.0, 0.99)
door('forecourt', G[FORE], G[FORE].at(48.2, 0), 6.2, 1.04)
door('court', G[COURTN], G[COURTN].at(48.2, 32), 6.2, 1.15)
door('corner', G[COURTS], G[COURTS].at(XG(38.6), 38.6), 5.8, 1.13)
door('river', G[RIVER], G[RIVER].at(1, 37.2), 5.8, 0.74, 4.6)
door('north', GE[0], GE[0].at(*e(-6.68, 9.55)), 7.4, 1.13, head=EHEAD)
door('street', GE[1], GE[1].at(*e(-1.6, 17.7)), 5.6, 1.0, head=EHEAD)
door('south', GE[2], GE[2].at(*lerp(GE[2].a, GE[2].b, 0.0)) + (GE[2].L - 9.6), 7.4, 0.94, head=EHEAD)
door('yard', GE[3], GE[3].at(*e(4.0, 1.0)), 5.6, 1.12, head=EHEAD)
D = {d['name']: d for d in DOORS}
# the two ends of the way under the south wing: cross walls of glass
CROSS = [Line((1.05, GAP[0]), (XG(GAP[0]), GAP[0]), (0, 1)), Line((1.05, GAP[1]), (XG(GAP[1]), GAP[1]), (0, -1))]
D['hall'] = door('hall', CROSS[0], 8.4, 6.2, 0.98, 2.2); D['pavilion'] = door('pavilion', CROSS[1], 7.2, 6.2, 0.88, 2.2)
D['tip'] = door('tip', G[TIP], G[TIP].at(5.3, 124), 5.8, 0.8)

MAIN = Polygon([CG[0], CG[1], CG[2], CG[3], (XG(GAP[0]), GAP[0]), (1.05, GAP[0])])
PAVILION = Polygon([(1.05, GAP[1]), (XG(GAP[1]), GAP[1]), CG[4], CG[5]])
UNDER = Polygon([(0.55, GAP[0]), (cut(CW, GAP[0]), GAP[0]), (cut(CW, GAP[1]), GAP[1]), (0.55, GAP[1])])
OFF = Polygon(EG)


# what stands closed on the ground floor: rooms and halls one does not drive into. each: its outline, what each side of it is to the
# hall ('' an outer front), and what is in it
class Block:
    def __init__(self, name, pts, looks, k, ceil, open=True): self.name, self.p, self.looks, self.k, self.ceil, self.open, self.poly = name, pts, looks, k, ceil, open, Polygon(pts)


BLOCKS = []
def rooms(name, k, near, far, n, ceil, looks, ends=('', ''), open=True):
    """A row of n rooms between two lines (each a pair of points): looks: how each room meets the hall at `near`."""
    for i in range(n):
        a, b = i / n, (i + 1) / n
        pts = [lerp(*near, a), lerp(*near, b), lerp(*far, b), lerp(*far, a)]
        BLOCKS.append(Block(name, pts, [looks[i % len(looks)], ends[1] if i == n - 1 else 'wall', '', ends[0] if i == 0 else 'wall'], k, ceil, open))


LOOKS = ('door glass', 'wood', 'glass door', 'pin', 'door glass')
rooms('north', 'in_n', ((WEST, 11.6), (EAST_N, 11.6)), ((WEST, 1.05), (EAST_N, 1.05)), 5, CEIL, LOOKS, ('wood', 'glass'))
rooms('south', 'in_n', ((WEST, 19.0), (EAST_S, 19.0)), ((WEST, 31.75), (EAST_S, 31.75)), 4, CEIL, LOOKS[1:], ('white', 'glass'))
BLOCKS.append(Block('hall one', [(1.05, 1.05), (27.0, 1.05), (27.0, 11.6), (1.05, 11.6)], ['', 'slats', 'slats', ''], 'in_n', CEIL, False))
BLOCKS.append(Block('hall two', [(12.0, 17.2), (27.0, 17.2), (27.0, 27.0), (12.0, 27.0)], ['slats', 'slats', 'slats', 'slats'], 'in_n', CEIL, False))
rooms('river', 'in_s', ((hallL(45), 45), (hallL(GAP[0]), GAP[0])), ((1.05, 45), (1.05, GAP[0])), 5, CEIL, LOOKS[2:], ('wood', ''))
rooms('dark', 'in_s', ((hallR(45), 45), (hallR(GAP[0]), GAP[0])), ((XG(45), 45), (XG(GAP[0]), GAP[0])), 5, CEIL, ('white', 'wood', 'pin', 'white', 'wood'), ('slats', ''), False)
S0, S1, T0, T1, T2, T3 = -4.6, 7.0, 0.95, 6.7, 12.4, 17.73
def edge_s(line, t):                                                     # (where the office block's slanted end stands at t)
    return next(s for s in np.arange(-20, 62, 0.01) if ((lambda p: (p[0] - line.a[0]) * line.n[0] + (p[1] - line.a[1]) * line.n[1])(e(s, t)) <= 0) == (line is GE[0])) if line is GE[0] else \
        next(s for s in np.arange(30, 62, 0.01) if (lambda p: (p[0] - line.a[0]) * line.n[0] + (p[1] - line.a[1]) * line.n[1])(e(s, t)) >= 0)
rooms('yard', 'in_e', (e(S1, T1), e(edge_s(GE[2], T1), T1)), (e(S1, T0), e(edge_s(GE[2], T0), T0)), 5, EC, LOOKS, ('wood', ''))
rooms('street', 'in_e', (e(S1, T2), e(edge_s(GE[2], T2), T2)), (e(S1, T3), e(edge_s(GE[2], T3), T3)), 5, EC, LOOKS[1:], ('gold', ''))
BLOCKS.append(Block('corner', [e(edge_s(GE[0], T2), T2), e(S0, T2), e(S0, T3), e(edge_s(GE[0], T3), T3)], ['glass door', 'white', '', ''], 'in_e', EC))
BOXES = {n: unary_union([b.poly.buffer(0.01) for b in BLOCKS if b.k == n]) for n in ('in_n', 'in_s', 'in_e')}


# ---------------------------------------------------------------- inside: floors, ceilings, walls
def tiles(k, part, poly, y, size, col, up, way=None):
    """A level face over an outline, in squares of `size` along `way` (the light of its corners is what draws it)."""
    w = way or (lambda a, b: (a, b)); c, s = w(1, 0), w(0, 1); o = w(0, 0)
    c, s = (c[0] - o[0], c[1] - o[1]), (s[0] - o[0], s[1] - o[1])
    inv = lambda u, v: ((u - o[0]) * c[0] + (v - o[1]) * c[1], (u - o[0]) * s[0] + (v - o[1]) * s[1])
    for g in getattr(poly, 'geoms', [poly]):
        if g.is_empty or g.area < 0.02: continue
        q = Polygon([inv(*p) for p in g.exterior.coords], [[inv(*p) for p in h.coords] for h in g.interiors])
        a0, b0, a1, b1 = q.bounds
        for i in range(math.floor(a0 / size), math.ceil(a1 / size)):
            for j in range(math.floor(b0 / size), math.ceil(b1 / size)):
                cell = q.intersection(box(i * size, j * size, (i + 1) * size, (j + 1) * size))
                for r in getattr(cell, 'geoms', [cell]):
                    if r.geom_type != 'Polygon' or r.area < 0.004: continue
                    pts = [(*w(*p), y) for p in r.exterior.coords[:-1]]
                    for n in range(1, len(pts) - 1, 2):
                        m = [pts[0], pts[n], pts[n + 1]] + ([pts[n + 2]] if n + 2 < len(pts) else [])
                        k.face(part, m, col, (0, 0, up))


def inner(k, line, s0, s1, y0, y1, part, col, size=1.5, rows=(1.3, 2.7), o=0.0):
    """A wall inside, in panels small enough for its light."""
    n = max(1, round((s1 - s0) / size)); ys = sorted({y0, y1, *[y for y in rows if y0 + 0.2 < y < y1 - 0.2]})
    for i in range(n):
        p, q = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        for a, b in zip(ys, ys[1:]): k.face(part, [line.P(p, o, a), line.P(q, o, a), line.P(q, o, b), line.P(p, o, b)], col, line.N)


def partition(k, a, b, out, look, ceil, room):
    """A wall between a hall (out) and a room behind it."""
    l = Line(a, b, out); L = l.L; T = 0.16; back = l.shifted(-T); back = Line(back.a, back.b, l.I[:2])
    glass, doors, x = [], [], 0.0
    kinds = {'door glass': ((0.5, 1.5, 'd'), (2.0, L - 0.6, 'g')), 'glass door': ((0.6, L - 2.2, 'g'), (L - 1.6, L - 0.6, 'd')), 'pin': ((L / 2 - 0.5, L / 2 + 0.5, 'd'),), 'wood': ((L - 2.1, L - 1.1, 'd'),), 'slats': ((L / 2 - 1.0, L / 2 + 1.0, 'd'),),
             'white': ((1.0, 2.0, 'd'),), 'glass': ((0.4, L - 0.4, 'g'),), 'wall': (), 'gold': ()}[look]
    part, col = {'wood': ('lit boards', OAK), 'slats': ('lit wood', OAK2), 'pin': ('lit render', FELT), 'gold': ('lit render', 0xe0b04a)}.get(look, ('lit concrete', BARE))
    if L < 2.6: kinds = ()
    for s0, s1, w in (*kinds, (L, L, 'e')):
        if s0 > x: inner(k, l, x, s0, FLOOR, ceil, part, col)
        if s0 > x and room: inner(k, back, x, s0, FLOOR, ceil, 'lit render', WHITE, 2.4, (2.0,))
        if w == 'g':
            k.face('clear', [l.P(s0, -T / 2, FLOOR + 0.1), l.P(s1, -T / 2, FLOOR + 0.1), l.P(s1, -T / 2, 3.5), l.P(s0, -T / 2, 3.5)], 0x5a6f74, l.N)
            for lo, hi in ((FLOOR, FLOOR + 0.1), (3.5, 3.58)): l.block(k, 'lit render', s0, s1, -T, 0, lo, hi, STEEL, 'azb')
            inner(k, l, s0, s1, 3.58, ceil, part, col)
            if room: inner(k, back, s0, s1, 3.58, ceil, 'lit render', WHITE, 2.4)
            n = max(1, round((s1 - s0) / 1.6))
            for i in range(n + 1): s = s0 + (s1 - s0) * i / n; l.block(k, 'lit render', s - 0.03, s + 0.03, -T, 0, FLOOR, 3.5, STEEL, 'tb')
        if w == 'd':
            h = FLOOR + 2.35
            k.face('lit wood', [l.P(s0, -0.05, FLOOR), l.P(s1, -0.05, FLOOR), l.P(s1, -0.05, h), l.P(s0, -0.05, h)], 0x4b4744, l.N)
            for s in (s0, s1): l.block(k, 'lit render', s - 0.04, s + 0.04, -0.05, 0.02, FLOOR, h, STEEL, 'tbi')
            l.block(k, 'lit render', s1 - 0.24, s1 - 0.18, -0.05, 0.05, FLOOR + 0.85, FLOOR + 1.25, PALE, 'i')
            inner(k, l, s0, s1, h, ceil, part, col)
            if room: inner(k, back, s0, s1, FLOOR, ceil, 'lit render', WHITE, 2.4)
        x = s1
    if look == 'slats':                                                 # (battens up the walls of the two lecture halls)
        n = round(L / 0.42)
        for i in range(n + 1):
            s = L * i / n
            if any(s0 - 0.1 < s < s1 + 0.1 for s0, s1, w in kinds): l.block(k, 'lit wood', s - 0.045, s + 0.045, 0, 0.09, FLOOR + 2.4, ceil, OAK, 'itb')
            else: l.block(k, 'lit wood', s - 0.045, s + 0.045, 0, 0.09, FLOOR, ceil, dim(OAK, 0.9 + 0.2 * rnd.random()), 'itb')
    if look in ('white', 'wood', 'pin', 'door glass', 'glass door', 'slats', 'gold'): l.block(k, 'lit render', 0, L, 0, 0.02, FLOOR, FLOOR + 0.12, STEEL, 'azbi')
    if look == 'pin' and L > 5:                                         # (a board with papers on it)
        for s0, s1 in ((0.7, L / 2 - 1.1),): 
            k.face('lit render', [l.P(s0, 0.03, 2.1), l.P(s1, 0.03, 2.1), l.P(s1, 0.03, 3.4), l.P(s0, 0.03, 3.4)], 0x6d7f8c, l.N)
            for i in range(int((s1 - s0) / 0.42)):
                p, y = s0 + 0.2 + i * 0.42, 2.25 + 0.45 * rnd.random()
                k.face('lit render', [l.P(p, 0.04, y), l.P(p + 0.3, 0.04, y), l.P(p + 0.3, 0.04, y + 0.42), l.P(p, 0.04, y + 0.42)], rnd.choice((0xf4f1ea, 0xf0dcc0, 0xcfe0ea, 0xefd0d6)), l.N)
    if look != 'wall': both(a, b, out, ceil - 0.02)


LAMPS = []                                                              # (points of light: u, v, y, how strong)
def strip(k, a, b, y, w=0.12, power=1.0, col=0xfff3df):
    """A line of light under a ceiling."""
    l = Line(a, b, (1, 0) if abs(a[0] - b[0]) < abs(a[1] - b[1]) else (0, 1)); l.block(k, 'lamp', 0, l.L, -w / 2, w / 2, y - 0.05, y, col, 't', lit=True)
    n = max(1, round(l.L / 1.3))
    for i in range(n): LAMPS.append((*l.P(l.L * (i + 0.5) / n, 0, y - 0.12), power * l.L / n))


def table(k, u, v, way, w=1.5, d=0.7, col=0xe9e2d6):
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0]))
    l.block(k, 'lit wood', 0, w, -d / 2, d / 2, FLOOR + 0.7, FLOOR + 0.74, col, 'b')
    for s in (0.08, w - 0.12): l.block(k, 'lit render', s, s + 0.04, -d / 2 + 0.05, d / 2 - 0.05, FLOOR, FLOOR + 0.7, STEEL, 'tb')
def chair(k, u, v, way, col):
    l = Line((u - way[0] * 0.22, v - way[1] * 0.22), (u + way[0] * 0.22, v + way[1] * 0.22), (-way[1], way[0]))
    l.block(k, 'lit render', 0, 0.44, -0.22, 0.22, FLOOR + 0.42, FLOOR + 0.47, col); l.block(k, 'lit render', 0, 0.44, 0.19, 0.23, FLOOR + 0.47, FLOOR + 0.86, col, 'b')
    l.block(k, 'lit render', 0.18, 0.26, -0.04, 0.04, FLOOR, FLOOR + 0.42, STEEL, 'tb')
BARE, ASH, BLACK, FELT, MESH = 0xb3b2ad, 0xd8cdb8, 0x26272a, 0x5d6b3c, 0x3a3b3e        # (concrete left bare, pale slats, black steel, the steps' green felt, the ceilings' black mesh)
SEATS = (0xc7899a, 0x86a3b8, 0xd6b06a, 0x8fae94, 0x9a8fb8, 0xd99a7c)


def furnish(b, i):
    """A room's tables in rows before its board, its lamps."""
    k, P = kit(b.k), b.p
    f = lambda a, c: lerp(lerp(P[0], P[1], a), lerp(P[3], P[2], a), c)          # (a along the hall, c from the hall to the front)
    w, d = math.dist(P[0], P[1]), math.dist(f(0.5, 0), f(0.5, 1)); way = ((f(1, 0.5)[0] - f(0, 0.5)[0]) / w, (f(1, 0.5)[1] - f(0, 0.5)[1]) / w)
    for c in ((0.3, 0.7) if d > 7 else (0.5,)): strip(k, f(0.18, c), f(0.82, c), b.ceil - 0.02, 0.14, 0.9)
    col = SEATS[i % len(SEATS)]
    for c in (np.arange(2.2, d - 0.9, 2.3) if d > 4 else [d * 0.55]):
        for a in np.arange(2.6, w - 1.2, 2.0):
            u, v = f(a / w, c / d); table(k, u, v, (-way[1], way[0]), 1.5)
            q = f((a - 0.62) / w, c / d); s = 1 if rnd.random() < 0.5 else -1
            chair(k, q[0], q[1], (way[1], -way[0]) if s > 0 else (way[1] * 0.94 + way[0] * 0.3, -way[0] * 0.94 + way[1] * 0.3), col)
    l = Line(P[0], P[3], way); a, c = 0.9, min(l.L - 0.8, 5.2)           # (its screen on the end wall)
    if c - a > 1.6: k.face('lamp', [l.P(a, 0.2, 2.25), l.P(c, 0.2, 2.25), l.P(c, 0.2, 3.75), l.P(a, 0.2, 3.75)], (lambda u, v, y: mixed(0xb8c9e6, 0xe6c2d2, (y - 2.25) / 1.5)), l.N, lit=True)


def plant(k, u, v, h=1.5, pot=0.36):
    """A plant in a pot: long leaves that rise from its middle and hang over."""
    k.lathe('lit render', u, v, [(pot * 0.72, FLOOR), (pot, FLOOR + 0.5), (pot * 0.9, FLOOR + 0.5), (0.0, FLOOR + 0.46)], 0xe6e0d6, 8, cap=False)
    for i in range(13):
        a, r, z, w = i * 2.4 + rnd.random(), h * (0.34 + 0.3 * rnd.random()), h * (0.6 + 0.45 * rnd.random()), 0.09 + 0.05 * rnd.random()
        c, s = math.cos(a), math.sin(a); col = dim(GREEN, 0.8 + 0.5 * rnd.random())
        Q = [(0.02, 0.3), (r * 0.45, z * 0.85), (r * 0.85, z * 0.95), (r * 1.15, z * 0.72)]
        for (p, y0, w0), (q, y1, w1) in zip(*(lambda t: (t, t[1:]))([(x, y, w * g) for (x, y), g in zip(Q, (0.3, 1.0, 0.8, 0.05))])):
            F = [(u + c * p - s * w0, v + s * p + c * w0, FLOOR + 0.3 + y0), (u + c * p + s * w0, v + s * p - c * w0, FLOOR + 0.3 + y0), (u + c * q + s * w1, v + s * q - c * w1, FLOOR + 0.3 + y1), (u + c * q - s * w1, v + s * q + c * w1, FLOOR + 0.3 + y1)]
            for up in (1, -1): k.face('lit render', F, col if up > 0 else dim(col, 0.7), (c * 0.01, s * 0.01, up))


def sofa(k, u, v, way, w, col):
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0]))
    l.block(k, 'lit render', 0, w, -0.42, 0.42, FLOOR + 0.12, FLOOR + 0.44, col, 'b'); l.block(k, 'lit render', 0, w, 0.26, 0.42, FLOOR + 0.44, FLOOR + 0.86, dim(col, 0.94), 'b')
    post(u, v, w / 2 + 0.05, 0.47, FLOOR + 1.0, way)


def column(k, u, v, y0, y1, part='lit concrete', col=BARE, r=0.3, foot=None):
    """A square column of bare concrete on a black foot."""
    for y, z, c, q in ((y0, y0 + 0.12, BLACK, r + 0.015), (y0 + 0.12, y0 + 1.3, col, r), (y0 + 1.3, (y0 + y1) / 2 + 0.4, col, r), ((y0 + y1) / 2 + 0.4, y1, col, r)): k.box(part if c != BLACK else 'lit render', u - q, u + q, v - q, v + q, y, z, c, 'tb')
    post(u, v, r, r, y1 - 0.1)


def fence(k, l, s0, s1, y0, y1=None, h=1.08, o=0.0, gap=0.13):
    """The house's own railing: flat black bars set askew, one leaning this way and the next that, under a dark rail."""
    y1 = y0 if y1 is None else y1; n = max(2, round((s1 - s0) / gap)); Y = lambda s: y0 + (y1 - y0) * (s - s0) / (s1 - s0)
    for i in range(n):
        a, b = s0 + (s1 - s0) * (i + 0.5) / n, 0.055 * (1 if i % 2 else -1); k.bar('lit render', l.P(a - b, o, Y(a) - 0.12), l.P(a + b, o, Y(a) + h), 0.012, 0.045, BLACK, 'az')
    k.bar('lit wood', l.P(s0, o, y0 + h + 0.02), l.P(s1, o, y1 + h + 0.02), 0.06, 0.05, 0x4a3a30, ''); k.bar('lit render', l.P(s0, o, y0 - 0.1), l.P(s1, o, y1 - 0.1), 0.03, 0.05, BLACK, 'az')


def slatted(k, l, y0, y1, floors):
    """The wall over the long hall: pale slats of uneven length upright before grey, and ribbons of windows in dark frames between them."""
    L = l.L; wins = []
    for f, y in enumerate(floors):
        s = 1.2 + 2.3 * (f % 2)
        while s < L - 4:
            w = (6.4, 3.6, 9.2, 5.0)[(f * 2 + len(wins)) % 4]; e = min(L - 0.8, s + w); wins.append((s, e, y + 0.95 + 0.12 * (len(wins) % 3), y + 2.65)); s = e + (1.5, 2.6, 1.1)[len(wins) % 3]
    inner(k, l, 0, L, y0, y1, 'lit render', 0x8e9298, 2.4, tuple(y0 + 1.45 * i for i in range(1, 9)))
    for a, b, c, d in wins:
        n = max(1, round((b - a) / 1.15)); warm = (0xe9d6c8, 0xd8d3cf, 0xf0dcc0, 0xb9bcc6)[int(a * 7) % 4]
        k.face('lamp', [l.P(a, 0.03, c), l.P(b, 0.03, c), l.P(b, 0.03, d), l.P(a, 0.03, d)], lambda u, v, y, c=c, d=d, w=warm: dim(w, 0.5 + 0.42 * (y - c) / (d - c)), l.N, lit=True)
        for q, z in ((c - 0.06, c), (d, d + 0.06)): l.block(k, 'lit render', a - 0.05, b + 0.05, 0.02, 0.14, q, z, BLACK, 'ib')
        for i in range(n + 1): x = a + (b - a) * i / n; l.block(k, 'lit render', x - 0.035, x + 0.035, 0.02, 0.12, c, d, BLACK, 'itb')
        for i in range(n):
            if (i * 3 + int(a)) % 4 == 1: x = a + (b - a) * (i + 0.5) / n; k.face('lit render', [l.P(x - 0.3, 0.05, c), l.P(x + 0.3, 0.05, c), l.P(x + 0.26, 0.05, c + 0.55), l.P(x - 0.26, 0.05, c + 0.55)], (0x5f7f86, 0x55585f)[i % 2], l.N)      # (a chair's back at the glass)
    N = round(L / 0.27); H_ = y1 - y0
    for i in range(N):
        x = (i + 0.5) * L / N; cuts = [(c - 0.1, d + 0.1) for a, b, c, d in wins if a - 0.1 < x < b + 0.1 and i % 9]; y = y0 + 0.05 + 0.22 * (i % 5); seams = [y0 + H_ * q + 0.24 * ((i + 3 * j) % 6) for j, q in enumerate((0.3, 0.62))]
        for lo, hi in zip([y, *[q + 0.03 for q in seams]], [*seams, y1 - 0.05]):
            for c, d in sorted(cuts):
                if c < hi and d > lo:
                    if c - lo > 0.15: l.block(k, 'lit wood', x - 0.045, x + 0.045, 0.0, 0.09, lo, c, dim(ASH, 0.9 + 0.2 * ((i * 7) % 5) / 5), 'itb')
                    lo = d
            if hi - lo > 0.15: l.block(k, 'lit wood', x - 0.045, x + 0.045, 0.0, 0.09, lo, hi, dim(ASH, 0.9 + 0.2 * ((i * 7) % 5) / 5), 'itb')


def blades(k, poly, y, gap=0.62, h=0.3, w=0.05):
    """Boards on edge hung close under the ceiling, across the way in, row by row."""
    u0, v0, u1, v1 = poly.bounds; v = v0 + gap / 2; i = 0
    while v < v1:
        g = poly.intersection(LineString([(u0, v), (u1, v)]))
        for q in getattr(g, 'geoms', [g]):
            if q.is_empty or q.length < 0.6: continue
            (a, _), (b, _) = q.coords[0], q.coords[-1]; a, b = min(a, b), max(a, b); n = max(1, round((b - a) / 3.2)); s0 = 0.5 * (i % 3)
            for j in range(n): p, e_ = a + (b - a) * j / n + (0.04 if (j + i) % 2 else 0), a + (b - a) * (j + 1) / n - 0.04; k.box('lit wood', p, e_, v - w / 2, v + w / 2, y - h - 0.08 * ((i + j) % 3), y - 0.02, OAK, 't')
        v += gap; i += 1


def slatbench_(k, u, v, w, d, way):
    """A low broad bench of pale board over upright slats."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); l.block(k, 'lit render', 0.1, w - 0.1, -d / 2 + 0.08, d / 2 - 0.08, FLOOR, FLOOR + 0.36, BLACK, 'b'); l.block(k, 'lit wood', 0, w, -d / 2, d / 2, FLOOR + 0.36, FLOOR + 0.44, 0xd9b98c)
    for m, L in ((l, w), (Line(l.b, l.a, (-l.n[0], -l.n[1])), w)):
        for i in range(round(L / 0.11)): x = 0.05 + i * 0.11; m.block(k, 'lit wood', x, x + 0.055, d / 2 - 0.08, d / 2 - 0.03, FLOOR + 0.05, FLOOR + 0.36, OAK, 'itb')
    post(u, v, w / 2, d / 2, FLOOR + 0.5, way)


def ring(k, u, v, y, r, col=0xfff0d6):
    """A round lamp hanging from the ceiling."""
    n = 28
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda t, d: (u + math.cos(t) * d, v + math.sin(t) * d)
        k.face('lamp', [(*q(a, r - 0.09), y), (*q(b, r - 0.09), y), (*q(b, r + 0.09), y), (*q(a, r + 0.09), y)], col, (0, 0, -1), lit=True)
        for d, s in ((r + 0.09, 1), (r - 0.09, -1)): k.face('lamp', [(*q(a, d), y), (*q(b, d), y), (*q(b, d), y + 0.1), (*q(a, d), y + 0.1)], col, (math.cos(a) * s, math.sin(a) * s, 0), lit=True)
        if i % 4 == 0: LAMPS.append((*q(a, r), y - 0.05, 0.9))
    for i in range(3): a = i * 2.094; k.bar('lit render', (u + math.cos(a) * r, v + math.sin(a) * r, y + 0.1), (u, v, CEIL + 0.6), 0.015, 0.015, STEEL, 'az')


# ---- the long skylight's well over the hall: four floors of galleries, and the sky at its top
WELL = (40.0, 88.0, 13.2, 17.4)
def well():
    k = kit('in_n'); u0, u1, v0, v1 = WELL; Y = [CEIL, 9.0, 13.3, 17.6]
    for l in (Line((u0, v0), (u1, v0), (0, 1)), Line((u1, v1), (u0, v1), (0, -1))): slatted(k, l, CEIL - 0.25, 17.6, Y[:-1]); strip(k, l.P(0.3, 0.12, 0)[:2], l.P(l.L - 0.3, 0.12, 0)[:2], 17.55, 0.08, 0.8)
    for l in (Line((u0, v1), (u0, v0), (1, 0)), Line((u1, v0), (u1, v1), (-1, 0))):                      # (at its ends the floors look into it over black railings, warm wood behind them)
        for f, y in enumerate(Y[:-1]):
            z = Y[f + 1]; r = 2.4; q = lambda s, o, y: l.P(s, -o, y); L = l.L
            k.face('lit render', [q(0, 0, y - 0.3), q(L, 0, y - 0.3), q(L, 0, y + 0.35), q(0, 0, y + 0.35)], WHITE, l.N); k.face('lit slabs', [q(0, 0, y + 0.35), q(L, 0, y + 0.35), q(L, r, y + 0.35), q(0, r, y + 0.35)], SLAB, (0, 0, 1)); k.face('lit render', [q(0, 0, z - 0.3), q(L, 0, z - 0.3), q(L, r, z - 0.3), q(0, r, z - 0.3)], MESH, (0, 0, -1))
            for i in range(4): a, b = L * i / 4, L * (i + 1) / 4; k.face('lit boards' if i % 2 else 'lamp', [q(a, r, y + 0.35), q(b, r, y + 0.35), q(b, r, z - 0.3), q(a, r, z - 0.3)], 0xd9a95f if i % 2 else 0x9c8a78, l.N, **({} if i % 2 else {'lit': True}))
            for x in (0, L): k.face('lit render', [q(x, 0, y + 0.35), q(x, r, y + 0.35), q(x, r, z - 0.3), q(x, 0, z - 0.3)], 0x55575c, (l.d[0] * (1 if x == 0 else -1), l.d[1] * (1 if x == 0 else -1), 0))
            fence(k, l, 0, L, y + 0.4, o=-0.06); strip(k, l.P(0.4, -1.2, 0)[:2], l.P(L - 0.4, -1.2, 0)[:2], z - 0.32, 0.1, 1.2)
    n = 40                                                             # (the glass over it on close dark ribs: the evening sky)
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        k.face('lamp', [(a, v0, 17.6), (b, v0, 17.6), (b, v1, 17.6), (a, v1, 17.6)], lambda u, v, y: mixed(0xc6cdea, 0xf0cfd6, (v - 11) / 9), (0, 0, -1), lit=True)
        k.box('lit render', a - 0.06, a + 0.06, v0, v1, 17.25, 17.6, 0x4a4e54, 'tns')
    for u in np.arange(u0 + 1, u1, 2.0): LAMPS.append((u, (v0 + v1) / 2, 17.0, 6.0))


def inside():
    n, s, o = kit('in_n'), kit('in_s'), kit('in_e')
    ew = lambda a, b: e(a, b)
    closed = {q: unary_union([b.poly for b in BLOCKS if b.k == q]) for q in BOXES}
    ways = MAIN.difference(unary_union([closed['in_n'], closed['in_s']])).buffer(0)
    nor, sou = ways.intersection(box(0, 0, 130, 45)), ways.intersection(box(0, 45, 130, 130))
    lane = unary_union([box(30, 12.6, 111, 18.0), box(45.2, 1, 51.2, 32)])     # (warm stone where one walks, oak in the foyer round it)
    stone = nor.intersection(unary_union([lane, box(51.6, 0, 130, 32)])); tiles(n, 'lit concrete', stone, FLOOR, 1.3, SLAB, 1); tiles(n, 'lit concrete', nor.difference(stone), FLOOR, 1.3, SLAB, 1)
    tiles(s, 'lit concrete', sou, FLOOR, 1.3, SLAB, 1); tiles(s, 'lit boards', PAVILION, FLOOR, 1.3, 0xd2a878, 1)
    hole = box(WELL[0], WELL[2], WELL[1], WELL[3])
    tiles(n, 'lit render', nor.difference(hole), CEIL, 1.7, lambda u, v, y: 0x8f7a5e if u < 45 else MESH, -1); tiles(s, 'lit render', sou, CEIL, 1.7, MESH, -1); tiles(s, 'lit render', PAVILION, CEIL, 1.7, 0x8f7a5e, -1)
    # over the foyer, and in the pavilion, boards on edge; elsewhere black mesh in a dark grid with the lamps behind it
    foy = nor.intersection(box(0, 0, 45, 45)).difference(hole.buffer(0.2)).buffer(-0.15); blades(n, foy, CEIL); blades(s, PAVILION.buffer(-0.3), CEIL)
    for g, k in ((nor.difference(hole).intersection(box(45, 0, 130, 45)), n), (sou, s)):
        u0, v0, u1, v1 = g.bounds
        for cut_ in [LineString([(u, v0), (u, v1)]) for u in np.arange(math.ceil(u0 / 2.4) * 2.4, u1, 2.4)] + [LineString([(u0, v), (u1, v)]) for v in np.arange(math.ceil(v0 / 2.4) * 2.4, v1, 2.4)]:
            q = g.intersection(cut_)
            for t in getattr(q, 'geoms', [q]):
                if t.geom_type == 'LineString' and t.length > 0.5: k.bar('lit render', (*t.coords[0], CEIL - 0.03), (*t.coords[-1], CEIL - 0.03), 0.09, 0.06, 0x17181a, 'azt')
    ew_ways = OFF.difference(closed['in_e']).buffer(0)
    tiles(o, 'lit slabs', ew_ways, FLOOR, 1.3, 0xb9b6b2, 1, ew); tiles(o, 'lit render', ew_ways, EC, 1.7, WHITE, -1, ew)
    tiles(s, 'lit boards', UNDER, CEIL + 0.02, 1.5, OAK2, -1)          # (the wooden underside over the way through)
    for i, b in enumerate(BLOCKS):
        k = kit(b.k); way = ew if b.k == 'in_e' else None
        if b.open: tiles(k, 'lit render', b.poly, FLOOR, 2.2, CARPET, 1, way); tiles(k, 'lit render', b.poly, b.ceil, 2.6, WHITE, -1, way); furnish(b, i)
        c = b.poly.centroid
        for j, look in enumerate(b.looks):
            p, q = b.p[j], b.p[(j + 1) % 4]; m = lerp(p, q, 0.5); out = (m[0] - c.x, m[1] - c.y)
            if look == 'wall':
                if b.open: inner(k, Line(p, q, (-out[0], -out[1])), 0, math.dist(p, q), FLOOR, b.ceil, 'lit render', WHITE, 2.4, (2.0,), 0.08)
            elif look: partition(k, p, q, out, look, b.ceil, b.open)
    well()
    # ---- the lamps of the ways
    for a, b in (((28.5, 12.5), (39.0, 12.5)), ((28.5, 18.1), (39.0, 18.1)), ((52, 12.4), (96, 12.4)), ((52, 18.2), (86, 18.2)), ((89.5, 15.3), (106, 15.3)), ((46.2, 1.8), (46.2, 11)), ((50.2, 1.8), (50.2, 11)), ((46.2, 19.6), (46.2, 31)), ((50.2, 19.6), (50.2, 31)),
                 ((3, 14.4), (26, 14.4)), ((4, 34), (32, 34)), ((4, 42.5), (30, 42.5)), ((88, 28.0), (95, 28.0)), ((97.5, 6), (112, 6)), ((89, 22.5), (99, 22.5)), ((29, 24.5), (29, 31.5))): strip(n, a, b, CEIL - 0.02)
    for t in (0.22, 0.78): strip(s, *[(lerp((hallL(v), v), (hallR(v), v), t)) for v in (45.8, 88.0)], CEIL - 0.02)
    strip(s, (3.4, 101.6), (3.4, 123.2), CEIL - 0.02); strip(s, (9.6, 101.6), (7.9, 123.2), CEIL - 0.02)
    for v in (91.2, 94.6, 98.0): strip(s, (2.0, v), (XG(v) - 1, v), CEIL, 0.1, 0.8)
    for a, b in ((e(-8.6, 8.0), e(53.2, 8.0)), (e(-10.5, 11.1), e(49.8, 11.1)), (e(1.4, 13.5), e(1.4, 17)), (e(2.5, 1.8), e(2.5, 6.0)), (e(-2.2, 13), e(-2.2, 17))): strip(o, a, b, EC - 0.02)
    for u, v, r in ((36.0, 7.0, 1.7), (6.8, 21.0, 1.9), (36.0, 25.6, 2.2), (15.5, 38.4, 2.6), (103.0, 9.5, 1.5)): ring(n, u, v, 3.95, r)
    # ---- the foyer: the broad steps one sits on, the desk, seats, plants
    for i in range(7):
        a = 27.0 + 0.78 * (7 - i); y = FLOOR + 0.42 * (i + 1)
        l = Line((a, 27.0), (a, 17.2), (1, 0)); inner(n, l, 2.9, 9.8, y - 0.42, y, 'lit render', FELT, 1.6); tiles(n, 'lit render', box(a - 0.78, 17.2, a, 24.1), y, 1.6, dim(FELT, 1.12), 1)
        for h_ in (0, 1): z = y - 0.21 * (1 - h_); x = a - 0.39 * h_; inner(n, Line((x, 27.0), (x, 24.1), (1, 0)), 0, 2.9, z - 0.21, z, 'lit slabs', 0xdedbd3, 1.5); tiles(n, 'lit slabs', box(a - 0.78, 24.1, x, 27.0), z, 1.6, 0xe6e3dc, 1)
        n.face('lit render', [(a - 0.78, 24.1, y - 0.42), (a, 24.1, y - 0.42), (a, 24.1, y), (a - 0.78, 24.1, y)], FELT, (0, 1, 0)); n.box('lit render', a - 0.02, a + 0.004, 19.0, 19.1, y - 0.24, y - 0.16, WHITE)
        for v in (17.2, 27.0): n.face('lit render', [(27, v, y - 0.42), (a, v, y - 0.42), (a, v, y), (27, v, y)], WHITE, (0, v - 22, 0))
        if i in (1, 3): 
            for q in range(3): v = 18.6 + 2.9 * q + 0.9 * rnd.random(); n.box('lit render', a - 0.62, a - 0.16, v, v + 0.5, y, y + 0.1, SEATS[(q + i) % 6])
    st = Line((27.0 + 0.78 * 7, 27.0), (27.0, 27.0), (0, 1)); fence(n, st, 0, st.L, FLOOR + 0.15, FLOOR + 2.95, 1.0, -0.06)
    A, B = (27.0 + 0.78 * 7, 17.2), (27.0 + 0.78 * 7, 27.0); both(A, B, (1, 0), 4.6); both((27, 17.2), A, (0, -1), 4.6); both((27, 27.0), B, (0, 1), 4.6)
    l = Line((37.6, 27.6), (43.2, 27.6), (0, -1)); l.block(n, 'lit concrete', 0, 5.6, -0.4, 0.4, FLOOR, FLOOR + 1.05, BARE, 'b'); l.block(n, 'lit render', -0.08, 5.68, -0.46, 0.46, FLOOR + 1.05, FLOOR + 1.12, WHITE); post(40.4, 27.6, 2.85, 0.5, 2.4)
    letters(n, Line((37.6, 31.0), (44.6, 31.0), (0, -1)), 6.2, 0.05, 3.0, 0.62, 'DELTA', 0xe0b04a, 0.16, 'lamp', back=True)
    for u, v, w, l, c in ((3.0, 15.0, (0, 1), 2.2, 0), (3.0, 19.4, (0, 1), 2.2, 2), (3.0, 25.6, (0, 1), 2.2, 4), (34.0, 3.0, (1, 0), 2.4, 1), (38.6, 3.0, (1, 0), 2.4, 5), (101.5, 4.0, (1, 0), 2.4, 3), (106.5, 4.0, (1, 0), 2.4, 0), (89.0, 30.2, (1, 0), 2.2, 2)): slatbench_(n, u, v, l, 0.9, w)
    for u, v in ((29.0, 3.0), (42.8, 3.2), (3.0, 22.5), (3.4, 31.0), (35.4, 30.2), (99.0, 3.2), (97.4, 10.2), (92.4, 30.2), (87.0, 20.4)): plant(n, u, v, 1.5 + 0.4 * rnd.random()); post(u, v, 0.36, 0.36, 2.6)
    for u, v in ((36.4, 11.0), (9.6, 31.0), (22.8, 31.0), (36.4, 20.4), (9.6, 43.4), (100.4, 11.2)): column(n, u, v, FLOOR, CEIL)
    for u in (57.0, 66.5, 81.0): slatbench_(n, u, 17.6, 2.6, 0.9, (1, 0))
    # the cafe on the river side: round tables, out of the way
    for u, v, c in ((3.2, 42.8, 0), (6.4, 43.2, 2), (3.4, 32.6, 4), (3.0, 103.5, 1), (3.2, 110.5, 3), (2.9, 117.5, 5), (11.2, 106.4, 2), (10.0, 113.2, 0)):
        k = n if v < 45 else s
        k.lathe('lit wood', u, v, [(0.42, FLOOR + 0.7), (0.44, FLOOR + 0.73), (0.0, FLOOR + 0.74)], 0xe9e2d6, 12, cap=False); k.lathe('lit render', u, v, [(0.24, FLOOR), (0.04, FLOOR + 0.04), (0.04, FLOOR + 0.7)], STEEL, 6, cap=False)
        for i in range(3): a = 0.7 + 2.09 * i + c; chair(k, u + 0.78 * math.cos(a), v + 0.78 * math.sin(a), (-math.sin(a), math.cos(a)), SEATS[c])
        post(u, v, 0.5, 0.5, 2.2)
    for u, v in ((3.0, 121.6), (12.6, 102.0)): plant(s, u, v, 1.6); post(u, v, 0.36, 0.36, 2.6)
    # the office block's own hall: a desk by its golden wall, seats, plants
    p = e(5.4, 15.4); l = Line(e(5.4, 13.8), e(5.4, 17.0), (-E1[0], -E1[1])); l.block(o, 'lit boards', 0, 3.2, -0.35, 0.35, FLOOR, FLOOR + 1.05, OAK, 'b'); l.block(o, 'lit render', -0.06, 3.26, -0.4, 0.4, FLOOR + 1.05, FLOOR + 1.12, WHITE); post(*p, 0.45, 1.65, 2.4, E1)
    for q, w in ((e(-2.6, 2.2), 1.6),): plant(o, *q, 1.6); post(*q, 0.36, 0.36, 2.6)


# ---------------------------------------------------------------- the way under the south wing, the fronts, the roofs
def outside():
    n, s, o = kit('shell_n'), kit('shell_s'), kit('shell_e')
    F = [5.0, 9.3, 13.6]
    many = lambda f: ((3.9 + 3.4 * rnd.random(), 0.7 + 1.2 * rnd.random()) if rnd.random() < 0.75 else (1.3, 0.9 + rnd.random()))
    W, X = sides(CW), sides(CHEV)
    river = [(0, GAP[0] + 3), (GAP[0] + 3, W[RIVER].L)]                # (which stretch of the long river front belongs to which piece: the corner's to the north one)
    up = CEIL + 0.3
    for i, l in enumerate(W):
        cuts = [(n, 'n', 0, l.L)] if i in (FORE, NARVA, COURTN) else [(s, 's', 0, l.L)] if i in (COURTS, TIP) else [(s, 's', 0, l.at(0.55, 40)), (n, 'n', l.at(0.55, 40), l.L)]
        for k, name, a, b in cuts:
            storeys(k, l, a, b, F, TOP, up, DARK, many)
            x = X[i]; d = (x.L - l.L) / 2; a2, b2 = (0 if a == 0 else a + d), (x.L if b == l.L else b + d)
            lattice(kit(f'net_{name}'), x, a2, b2, up - 0.1, TOP - 0.05, ((up, 6.0, 0.19), (8.5, 10.0, 0.24), (12.8, 14.2, 0.24), (16.9, 18.1, 0.24), (6.0, 8.4, 0.8), (10.2, 12.6, 0.8), (14.4, 16.8, 0.8)))
            golden(kit(f'gold_{name}'), x, a2, b2, up - 0.12, TOP)
            # the pale edge the screen stands on, the strip of ceiling over the glass
            x.block(k, 'metal', a2, b2, -0.5, 0.06, up - 0.26, up - 0.12, PALE, 'azi')
            m = max(1, round((b2 - a2) / 8))
            for q in range(m):
                g = Line(CG[i], CG[(i + 1) % 6], l.n); t0, t1 = a2 + (b2 - a2) * q / m, a2 + (b2 - a2) * (q + 1) / m
                p0, p1 = x.P(t0, -0.05, up - 0.26), x.P(t1, -0.05, up - 0.26); r0, r1 = (min(g.L, max(0, g.at(*p[:2]))) for p in (p0, p1))
                k.face('plaster', [p0, p1, g.P(r1, 0, up - 0.26), g.P(r0, 0, up - 0.26)], 0xb7b3ac, (0, 0, -1))
            # the parapet: its pale cap and its inner side
            y = ROOF if name == 'n' else LOW
            z = Line(inset(CHEV, 0.95)[i], inset(CHEV, 0.95)[(i + 1) % 6], (-l.n[0], -l.n[1])); m = max(1, round((b2 - a2) / 14))
            for q in range(m):
                t0, t1 = a2 + (b2 - a2) * q / m, a2 + (b2 - a2) * (q + 1) / m; p0, p1 = x.P(t0, 0.06, TOP), x.P(t1, 0.06, TOP); r0, r1 = (min(z.L, max(0, z.at(*p[:2]))) for p in (p0, p1)); y = ROOF if name == 'n' and x.P((t0 + t1) / 2, 0, 0)[1] < 52 else LOW
                k.face('metal', [p0, p1, z.P(r1, 0, TOP), z.P(r0, 0, TOP)], CAP, (0, 0, 1)); k.face('metal', [p0, p1, (*p1[:2], TOP - 0.14), (*p0[:2], TOP - 0.14)], CAP, l.N)
                if i != COURTS or x.P(t0, 0, 0)[1] > 52 or True: k.face('metal', [z.P(r0, 0, y), z.P(r1, 0, y), z.P(r1, 0, TOP), z.P(r0, 0, TOP)], 0xe4e5e4, z.N)
    # ground floors
    panes('n', G[FORE], 27.0 - 1.05, G[FORE].L, [D['forecourt']])
    panes('n', G[NARVA], 0, G[NARVA].L, [D['narva'], D['entrance']])
    panes('n', G[COURTN], 0, G[COURTN].L, [D['court']])
    c = G[COURTS]; z = c.at(XG(45.2), 45.2); panes('s', c, 0, z, [D['corner']])
    blind(s, c, z, c.at(XG(GAP[0]), GAP[0])); panes('s', c, c.at(XG(GAP[1]), GAP[1]), c.L)
    panes('s', G[TIP], 0, G[TIP].L, [D['tip']])
    r = G[RIVER]; at = lambda v: r.at(1.05, v)
    panes('s', r, 0, at(GAP[1])); panes('s', r, at(GAP[0]), at(40)); panes('n', r, at(40), at(11.6), [D['river']])
    for l, a, b in ((r, at(11.6), r.L), (G[FORE], 0, 25.95)): blind(n, l, a, b, False)
    panes('s', CROSS[0], 0, CROSS[0].L, [D['hall']]); panes('s', CROSS[1], 0, CROSS[1].L, [D['pavilion']])
    # the way through: its floor's edge is the map's own ground; columns, the beams over its two mouths
    for v in (91.0, 98.2):
        for u in (1.6, XG(v) - 0.7): column(s, u, v, 0.6, CEIL, 'concrete', 0x9d9b98, 0.3)
    column(s, 14.6, 94.7, 0.6, CEIL, 'concrete', 0x9d9b98, 0.3) if XG(94.7) > 18 else None
    office(o); links(); roofs()


def blind(k, line, s0, s1, doors=True):
    """The dark stone of the closed ground floors: slabs, a row of high narrow windows, dark doors here and there."""
    n = max(1, round((s1 - s0) / 1.5)); dd = {3, 11, 12, 22} if doors else {14}
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; high = i % 9 not in (0, 1) and doors
        rows = [(0.3, 1.45), (1.45, 2.6), (2.6, 3.55)] + ([(4.15, CEIL + 0.06)] if high else [(3.55, CEIL + 0.06)])
        if i in dd:
            k.face('metal', [line.P(a + 0.1, -0.06, 0.3), line.P(b - 0.1, -0.06, 0.3), line.P(b - 0.1, -0.06, 3.5), line.P(a + 0.1, -0.06, 3.5)], 0x323135, line.N)
            line.block(k, 'paint', a, a + 0.1, -0.1, 0.03, 0.3, 3.55, BLACK, 'tb'); line.block(k, 'paint', b - 0.1, b, -0.1, 0.03, 0.3, 3.55, BLACK, 'tb'); rows = rows[3:]
        for y0, y1 in rows: k.face('stone', [line.P(a, 0, y0), line.P(b, 0, y0), line.P(b, 0, y1), line.P(a, 0, y1)], dim(STONE, 0.9 + 0.2 * rnd.random() - (0.12 if y0 < 1 else 0)), line.N)
        if high:
            k.face('glass', [line.P(a, -0.12, 3.55), line.P(b, -0.12, 3.55), line.P(b, -0.12, 4.15), line.P(a, -0.12, 4.15)], 0xe9cf9c if rnd.random() < 0.4 else WIN, line.N); line.block(k, 'paint', a - 0.025, a + 0.025, -0.12, -0.03, 3.55, 4.15, BLACK, 'itb')
            k.face('stone', [line.P(a, 0, 3.55), line.P(b, 0, 3.55), line.P(b, -0.12, 3.55), line.P(a, -0.12, 3.55)], STONE, (0, 0, 1))
    wall(line.P(s0, 0, 0)[:2], line.P(s1, 0, 0)[:2], line.n, TOP)


def office(k):
    """The office block: dark sheet metal with ribs up its whole height, windows two to four bays long, its foot of glass towards
    the street and of stone to the south, the golden band with the house's name round its south corner."""
    W, F = sides(EW), [4.85, 8.6, 12.35, 16.1]; up = EC + 0.28
    for i, l in enumerate(W):
        bay = 0.96; groups = (lambda f: (rnd.choice((2, 3, 3, 4)) * bay - 0.1, rnd.choice((1, 1, 2)) * bay + 0.1)) if i in (1, 2, 3) else (lambda f: (7.4, 1.6))
        storeys(k, l, 0, l.L, F, ETOP, up, DARK2 if i else 0x35353a, groups, 0.95, 2.0, 0.16, 'punched' if i else 'boards')
        if i:                                                          # (its ribs, and a ledge at each floor)
            fine = kit('net_e')
            for q in range(round(l.L / bay) + 1): s = min(l.L, q * bay); l.block(fine if q % 3 else k, 'metal', s - 0.03, s + 0.03, 0, 0.26, up, ETOP, RIB, 'itb')
            for y in F[1:] + [ETOP - 0.2]: l.block(k, 'metal', 0, l.L, 0, 0.2, y - 0.05, y + 0.05, RIB, 'iaz')
        l.block(k, 'metal', 0, l.L, -0.1, 0.28, up - 0.12, up, PALE, 'iaz')
        g = GE[i]; m = max(1, round(l.L / 8))
        for q in range(m):
            p0, p1 = l.P(l.L * q / m, 0.28, up - 0.12), l.P(l.L * (q + 1) / m, 0.28, up - 0.12); r0, r1 = (min(g.L, max(0, g.at(*p[:2]))) for p in (p0, p1))
            k.face('plaster', [p0, p1, g.P(r1, 0, up - 0.12), g.P(r0, 0, up - 0.12)], 0xb7b3ac, (0, 0, -1))
        z = sides(inset(OFFICE, 0.5))[i]
        k.face('metal', [l.P(0, 0.1, ETOP), l.P(l.L, 0.1, ETOP), z.P(z.L, 0, ETOP), z.P(0, 0, ETOP)], CAP, (0, 0, 1)); k.face('metal', [l.P(0, 0.1, ETOP), l.P(l.L, 0.1, ETOP), l.P(l.L, 0.1, ETOP - 0.14), l.P(0, 0.1, ETOP - 0.14)], CAP, l.N)
        k.face('metal', [z.P(0, 0, EROOF), z.P(z.L, 0, EROOF), z.P(z.L, 0, ETOP), z.P(0, 0, ETOP)], 0xe4e5e4, (-l.n[0], -l.n[1], 0))
    panes('e', GE[0], 0, GE[0].L, [D['north']], EHEAD, EC + 0.2)
    panes('e', GE[1], 0, GE[1].L, [D['street']], EHEAD, EC + 0.2, 2.7)
    a = D['street']['s'] + 2.9                                          # (the golden wall beside the street door)
    GE[1].block(k, 'plaster', a, a + 5.6, 0.0, 0.5, 0.5, EHEAD, 0xd9ab4c, 'ib'); wall(GE[1].P(a, 0.5, 0)[:2], GE[1].P(a + 5.6, 0.5, 0)[:2], GE[1].n, 4.3)
    letters(k, GE[1], *((a + 1.2, 0.53, 2.7, 0.62, 'DELTA', 0x4b4038, 0.13, 'paint') if right(GE[1]) else (a + 4.6, 0.53, 2.7, 0.62, 'DELTA', 0x4b4038, 0.13, 'paint', True)))
    g = GE[2]; q = D['south']; panes('e', g, 0, g.L, [q], EHEAD, EC + 0.2, stone=((0, q['s'] - q['w'] / 2 - 0.05), (q['s'] + q['w'] / 2 + 0.05, g.L)))
    panes('e', GE[3], 0, GE[3].L, [D['yard']], EHEAD, EC + 0.2, 2.2)
    for l, a, b in ((W[1], W[1].L - 26, W[1].L + 0.42), (W[2], -0.42, W[2].L - 4.5)):
        l.block(k, 'metal', a, b, 0.28, 0.42, 17.0, 18.35, 0xb98b4a)
        r = right(l); s = (a + 2.0 if r else b - 2.0) if l is W[2] else (b - 6.5 if r else a + 24)
        letters(k, l, s, 0.45, 17.32, 0.72, 'DELTA', 0xf3e6cf, 0.13, 'paint', not r)


def right(line): return line.d[0] * line.n[1] - line.d[1] * line.n[0] > 0     # (read from outside, the line runs to the right)


def links():
    """The two bridges between the wings and the office block, dark glass boxes one drives under."""
    for name, q, y0, y1 in (('n', [(75.2, 32.0), (81.2, 32.0), (77.4, 40.6), (71.4, 40.6)], 4.9, 13.6), ('s', [(21.8, 77.2), (22.6, 74.2), (31.8, 76.8), (28.4, 84.0), (20.4, 82.4)][1:], 4.9, 13.2)):
        k = kit(f'shell_{name}'); P = Polygon(q)
        for l in sides(q):
            m = l.P(l.L / 2, 0.8, 0)[:2]
            if Polygon(CHEV).buffer(0.3).contains(LineString([l.a, l.b]).centroid) or Polygon(OFFICE).buffer(0.3).contains(LineString([l.a, l.b]).centroid): continue
            n = max(1, round(l.L / 1.4))
            for y, z in ((y0 + 0.5, (y0 + y1) / 2 - 0.3), ((y0 + y1) / 2 + 0.3, y1 - 0.5)):
                for i in range(n):
                    a, b = l.L * i / n, l.L * (i + 1) / n; k.face('glass', [l.P(a, 0, y), l.P(b, 0, y), l.P(b, 0, z), l.P(a, 0, z)], dim(WIN, 0.8 + 0.3 * rnd.random()), l.N); l.block(k, 'paint', a - 0.03, a + 0.03, 0, 0.06, y, z, BLACK, 'itb')
            for y, z in ((y0, y0 + 0.5), ((y0 + y1) / 2 - 0.3, (y0 + y1) / 2 + 0.3), (y1 - 0.5, y1)): l.block(k, 'metal', 0, l.L, -0.1, 0.05, y, z, DARK, 'iaz')
        k.face('plaster', [(*p, y0) for p in q], 0x8d8b88, (0, 0, -1)); k.face('concrete', [(*p, y1) for p in q], FELT, (0, 0, 1))


def roofs():
    """Pale roofs with the sun panels in rows, the skylights, the plant behind its screens."""
    n, s, o = kit('shell_n'), kit('shell_s'), kit('shell_e'); inner_c, inner_o = Polygon(inset(CHEV, 0.95)), Polygon(inset(OFFICE, 0.5))
    tiles(n, 'concrete', inner_c.intersection(box(-1, -1, 130, 52)), ROOF, 9, ROOFC, 1); tiles(s, 'concrete', inner_c.intersection(box(-1, 52, 130, 130)), LOW, 9, ROOFC, 1); tiles(o, 'concrete', inner_o, EROOF, 9, ROOFC, 1, lambda a, b: e(a, b))
    x = inner_c.intersection(LineString([(-5, 52), (60, 52)])).coords; s.face('metal', [(*x[0], LOW), (*x[-1], LOW), (*x[-1], ROOF), (*x[0], ROOF)], 0xe4e5e4, (0, 1, 0))
    lights = [[(28.4, 13.0), (88.9, 13.0), (88.9, 17.5), (28.4, 17.5)], [(8.0, 13.6), (20.0, 13.6), (20.0, 18.0), (8.0, 18.0)], [(15.5, 31.0), (21.5, 31.0), (15.6, 50.5), (13.4, 50.5)]]
    for q in lights:                                                   # (glass, sloping up from both long sides)
        a, b, c, d = q; m0, m1 = lerp(a, d, 0.35), lerp(b, c, 0.35); w = max(1, round(math.dist(a, b) / 1.6)); L2 = ((a, b, m0, m1), (d, c, m0, m1)); L2 = L2 if q is not lights[2] else ((a, d, lerp(a, b, 0.4), lerp(d, c, 0.4)), (b, c, lerp(a, b, 0.4), lerp(d, c, 0.4)))
        for p0, p1, r0, r1 in L2:
            w = max(1, round(math.dist(p0, p1) / 1.6))
            for i in range(w):
                A, B, C, E = lerp(p0, p1, i / w), lerp(p0, p1, (i + 1) / w), lerp(r0, r1, (i + 1) / w), lerp(r0, r1, i / w)
                n.face('glass', [(*A, ROOF + 0.5), (*B, ROOF + 0.5), (*C, ROOF + 1.5), (*E, ROOF + 1.5)], dim(0x6f8fa6, 0.9 + 0.25 * rnd.random()), (A[0] - E[0], A[1] - E[1], 2)); n.face('metal', [(*A, ROOF), (*B, ROOF), (*B, ROOF + 0.5), (*A, ROOF + 0.5)], CAP, (A[0] - E[0], A[1] - E[1], 0))
        ends = ((a, d, m0), (b, c, m1)) if q is not lights[2] else ((a, b, lerp(a, b, 0.4)), (d, c, lerp(d, c, 0.4)))
        for p, r, m in ends: c0 = Polygon(q).centroid; n.face('metal', [(*p, ROOF), (*r, ROOF), (*r, ROOF + 0.5), (*m, ROOF + 1.5)], CAP, (p[0] - c0.x, p[1] - c0.y, 0)); n.face('metal', [(*p, ROOF), (*m, ROOF + 1.5), (*p, ROOF + 0.5)], CAP, (p[0] - c0.x, p[1] - c0.y, 0))
    keep = unary_union([Polygon(q).buffer(0.9) for q in lights] + [box(98, 0, 100, 40), box(-5, 50.5, 60, 70), box(63.6, 0, 65.4, 40)])
    def panels(k, poly, y, way, u0, u1, v0, v1):
        r = kit(k)
        for v in np.arange(v0, v1, 1.55):
            for u in np.arange(u0, u1, 1.72):
                q = [way(u, v), way(u + 1.66, v), way(u + 1.66, v + 1.0), way(u, v + 1.0)]
                if not poly.contains(Polygon(q)): continue
                r.face('paint', [(*q[0], y + 0.42), (*q[1], y + 0.42), (*q[2], y + 0.16), (*q[3], y + 0.16)], dim(SOLAR, 0.88 + 0.24 * rnd.random()), (0, 0, 1))
    flat = lambda u, v: (u, v)
    panels('sun_n', inner_c.buffer(-1.1).intersection(box(-1, -1, 130, 50)).difference(keep), ROOF, flat, 1, 119, 1.6, 50)
    panels('sun_s', inner_c.buffer(-0.9).intersection(box(-1, 72, 130, 130)), LOW, flat, 1, 40, 72, 124)
    panels('sun_e', inner_o.buffer(-1.4).difference(unary_union([Polygon([e(18, 6), e(22, 6), e(22, 12), e(18, 12)])])), EROOF, lambda a, b: e(a, b), -14, 56, 1, 18)
    for k, b, y, h in ((n, (98.3, 3, 99.7, 11), ROOF, 0.9), (n, (98.3, 19, 99.7, 28), ROOF, 0.9), (s, (9.0, 54.5, 20.0, 62.0), LOW, 2.6), (s, (4.0, 64.0, 9.0, 68.5), LOW, 1.9), (n, (22.6, 33, 25.2, 47), ROOF, 1.1)):
        k.box('metal', b[0], b[2], b[1], b[3], y, y + h, 0xaeb2b4)
    for a, b, h in ((18.4, 6.4, 1.3), (40.0, 8.0, 0.9)): l = Line(e(a, b), e(a + 3.2, b), E2); l.block(o, 'metal', 0, l.L, 0, 4.6, EROOF, EROOF + h, 0xaeb2b4, 'b')


# ---------------------------------------------------------------- the light inside
SUN = Vector((-0.27, 0.42, -0.86)).normalized()                         # (the evening's, over the forecourt; u, y, v)
LAMP, SKY, GLOW = (1.0, 0.915, 0.79), (0.62, 0.6, 0.8), (1.0, 0.72, 0.45)
def light(names, power=1.0):
    """What each corner of the lit parts gets: from the lamps near it, from the low sun and the sky through the glass, and from the
    walls round it that got some (one round of that)."""
    kits = [kit(n) for n in names]; faces = [f for k in kits for f in k.f if f.part.startswith('lit')]
    solid = [f for f in [*(f for k in kits for f in k.f), *(f for q in 'nse' for f in kit(f'shell_{q}').f)] if f.part not in ('clear', 'glass', 'lamp')]
    verts, polys = [], []
    for f in solid: n = len(verts); verts += [Vector(p) for p in f.p]; polys.append(tuple(range(n, n + len(f.p))))
    tree = BVHTree.FromPolygons(verts, polys, epsilon=0.0); index = {id(f): i for i, f in enumerate(solid)}
    cell = {}
    for u, v, y, w in LAMPS: cell.setdefault((int(u // 9), int(v // 9)), []).append((Vector((u, y, v)), w))
    dirs = [(math.sqrt((i + 0.5) / 26) * math.cos(i * 2.399963), math.sqrt((i + 0.5) / 26) * math.sin(i * 2.399963), math.sqrt(1 - (i + 0.5) / 26)) for i in range(26)]
    suns = [(SUN + Vector((math.cos(a), math.sin(a * 1.7), math.sin(a))) * 0.05).normalized() for a in (0, 2.1, 4.2)]
    corners = {}                                                        # (a corner of level or upright faces side by side is worked out once)
    for f in faces:
        n = Vector(f.n); mid = sum((Vector(p) for p in f.p), Vector()) / len(f.p)
        for p in f.p:
            key = (*(round(q, 2) for q in p), *(round(q, 1) for q in f.n)); to = mid - Vector(p); l = to.length
            corners.setdefault(key, []).append(Vector(p) + (to * (min(0.12, l * 0.3) / l) if l > 1e-6 else to) + n * 0.02)
    first = {}
    for key, P in corners.items():
        n = Vector(key[3:]).normalized(); got = [0.0, 0.0, 0.0]
        for p in P[:2]:
            i, j = int(p.x // 9), int(p.z // 9); s = 0.0
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for q, w in cell.get((i + a, j + b), ()):
                        d = q - p; r2 = d.length_squared
                        if r2 > 90 and w < 3: continue
                        d /= math.sqrt(r2); c = d.dot(n)
                        if c <= 0.02: continue
                        h = tree.ray_cast(p, d, math.sqrt(r2) - 0.06)
                        if h[3] is None: s += w * c * max(0.12, abs(d.y)) / (r2 + 0.5)
            z = sum(1 for d in suns if d.dot(n) > 0.02 and tree.ray_cast(p, d, 60)[3] is None) / 3 * max(0, SUN.dot(n))
            for c in range(3): got[c] += (s * 1.55 * LAMP[c] + z * 0.9 * GLOW[c]) / min(2, len(P))
        first[key] = got
    def of(f): return [first[(*(round(q, 2) for q in p), *(round(q, 1) for q in f.n))] for p in f.p]
    gave = [None] * len(solid)
    for f in faces: L = of(f); gave[index[id(f)]] = tuple(sum(l[c] for l in L) / len(L) * sum(q[c] for q in f.c) / len(f.c) for c in range(3))
    done = {}
    for key, P in corners.items():
        n = Vector(key[3:]).normalized(); t = n.orthogonal().normalized(); b = n.cross(t); s = [0.0, 0.0, 0.0]; p = P[0]
        for d in dirs:
            h = tree.ray_cast(p, t * d[0] + b * d[1] + n * d[2], 45)
            if h[3] is None: g = SKY
            else: g = gave[h[2]] or (0.05, 0.05, 0.06)
            for c in range(3): s[c] += g[c]
        done[key] = tuple(first[key][c] + 1.25 * s[c] / len(dirs) + 0.035 for c in range(3))
    for f in faces:
        c = []
        for p, col in zip(f.p, f.c):
            L = done[(*(round(q, 2) for q in p), *(round(q, 1) for q in f.n))]; c.append(tuple(min(1.0, a * power * q) for a, q in zip(col, L)))
        f.c = c
    v = sorted(sum(q) / 3 for f in faces for q in f.c); print('light', names, len(corners), 'corners; a tenth, half, nine tenths:', *(round(v[int(len(v) * q)], 2) for q in (0.1, 0.5, 0.9)), flush=True)


def plan():
    P = lambda pts: [[round(p[0], 2), round(p[1], 2)] for p in pts]
    d = [dict(name=q['name'], a=P([q['line'].P(q['s'] - q['w'] / 2 - 0.1, 0, 0)])[0], d=[round(x, 5) for x in q['line'].d], n=[round(x, 5) for x in q['line'].n], w=round(q['w'] + 0.2, 2), far=q['far'], g=round(q['g'] - 0.04, 3)) for q in DOORS]
    out = dict(o=O, yaw=YAW, floor=FLOOR, ceil=CEIL - 0.1, eceil=EC - 0.1, main=P(MAIN.exterior.coords[:-1]), pavilion=P(PAVILION.exterior.coords[:-1]), under=P(UNDER.exterior.coords[:-1]), office=P(EG),
               roofs=[dict(p=P(CHEV), y=ROOF, sunk=[52, LOW]), dict(p=P(OFFICE), y=EROOF)], doors=d, walls=WALLS, posts=POSTS)
    with open(os.path.join(ROOT, 'src', 'world', 'tartu', 'deltaplan.json'), 'w') as fh: fh.write(json.dumps(out, separators=(',', ':')) + '\n')
    print('plan:', len(WALLS), 'walls', len(POSTS), 'posts', len(DOORS), 'doors')


if __name__ == '__main__':
    import time
    t = time.time(); outside(); inside(); print('shapes', round(time.time() - t, 1), 's', flush=True)
    light(['in_n', 'in_s'], 1.3); light(['in_e'], 1.3); print('lit', round(time.time() - t, 1), 's', flush=True)
    for q in 'nse': kit(f'shell_{q}').shade(1.8, 12, 0.7, ground=1.0)
    parts.OUT = os.path.join(ROOT, 'public', 'data', 'tartu', 'bake')
    # one piece a kind of surface for the whole house: it is seen whole or not at all. The screen's thousands of bars stay a piece a wing
    M = {}
    for name, k in K.items():
        m = M.setdefault(name if name.startswith('net') else name[:-2], Kit(0.0, 7))
        for f in k.f:
            if f.part == 'plaster': f.part = 'concrete'
            m.f.append(f)
    write('delta', {n: m for n, m in M.items() if n not in ('in', 'near')}); write('deltain', {n: M[n] for n in ('near', 'in')}); plan()
