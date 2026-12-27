"""The entrance of the Estonian National Museum in Blender, and the hall behind its doors (Martin, 26 Dec 2026: "remodel the erm entrance.
it actual is not flat from the frotn ... also maek it possible to go in the main doors. do everything in blender, make sure that the erm
jump though works and looks as beofre"): under the roof's west end the glass walls run together in a deep funnel to a low front with the
doors, one dark ceiling of steel mesh falls from the roof's knife edge down to them, open to the north before the long wall begins, with
seven openings to the sky; inside, the white hall with its mesh ceiling, the KASSA cube, the stairs, the cloakroom and the way on into the
house.

Measured on the Land Board's laser flights and slanted air photos (the funnel's walls, the ceiling's fall, the openings), the inside after
Martin's own pictures, laid out by eye; none of those are in the repo. The game's roof, which a car jumps off, reaches 4 m further west than
the real one and stays as it is (src/world/ermroof.js): the funnel is drawn to its size.
The frame is src/world/erm.js's: s along the house (east +), v across it (south +), y the map's height; the file holds s from `S` on.

  <python with bpy, shapely> tools/tartu/blender/erm.py <heights.json>     # public/data/tartu/bake/{erm,ermin}.bin, src/world/tartu/ermplan.json

heights.json: the game's own ground there, {s0, v0, step, h[s][v]}, written down from a running page (tools/tartu/erm-ground.mjs): what lies
and stands before the house follows it. The light inside is worked out here and stands in the corners' colours ('lit' parts of
src/world/tln/bake.js), as in delta.py; the plan holds what a car meets: the forecourt's heights, the floors, the walls and the posts."""
import json
import math
import os
import random
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tln', 'blender'))
import parts
from parts import BVHTree, Kit, ROOT, Vector, dim, mixed, write
from mathutils.geometry import tessellate_polygon

S = -130.0                                               # (the file's own middle, along s)
S0, V0, V1 = -169.0, -38.6, 39.4                         # (the roof: src/world/ermroof.js)
WN, WS, SN = -38.0, 38.8, -146.0                         # (the long glass walls; where the north one begins)
ROOF = lambda s: 37.3 - 0.0309 * (s + 165)
CEIL = lambda s: 37.07 - 0.181 * (s - S0)                # (the canopy's ceiling, one plane)
RIM = lambda s: max(ROOF(s) - 1.2, CEIL(s))              # (the roof's underside along its sides: a knife at the west end)
KNIFE = (37.07 - 37.3 + 0.0309 * 165 + 0.181 * S0 + 1.2) / (0.181 - 0.0309)        # (where the two meet)
FLOOR, HEAD, HIGH, LOWC = 23.10, 26.45, 32.0, 26.7       # (the hall's floor, the doors' heads, the hall's ceiling, the cloakroom's)
DN, DS = (-119.6, -2.5), (-118.6, 8.0)                   # (the front with the doors, its ends)
NC, SC = (SN, WN), (-168.4, WS)                          # (where the funnel's walls begin)
OPEN = (2.9, 8.9)                                        # (the open doors, metres along the front)
SKIES = [(-147.2, -26.7), (-137.3, -16.1), (-144.5, -9.2), (-150.1, 1.3), (-128.9, 1.3), (-137.4, 11.8), (-148.7, 18.8)]
PANE, ROW, UV = 2.7, 2.025, 21.6                         # (the glass: a pane, its rows from y 18; its picture is 21.6 by 16.2 m)
WHITE, STEEL, BLACK, OAK, OAK2, GREY, PALE = 0xf1ede6, 0x34363b, 0x26272a, 0xd3ae7f, 0xc39a68, 0x8b8a88, 0xb9b8b4
STONE, MAT, MINT, LETTER, TRIM = 0x99938b, 0x4a4540, 0xbfe0d4, 0x9a9184, 0xd6dadb
for g in ('render', 'wood', 'boards', 'metal'): parts.GRAIN[f'lit {g}'] = parts.GRAIN.get(g, 1.6)
parts.GRAIN.update({'clear': 1.0, 'ermglass': UV, 'ermmeshlit': 5.12, 'ermfloor': 5.4, 'ermfloorlit': 5.4})
rnd = random.Random(26)
K = {}
def kit(name): return K.setdefault(name, Kit(0.0, 61 + len(K)))
def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))


class Line:
    """A front from a to b (s, v); P(t, o, y): t metres along it, o out of it."""

    def __init__(self, a, b, out):
        self.a, self.b, self.L = a, b, math.dist(a, b)
        self.d = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L)
        n = (self.d[1], -self.d[0])
        self.n = n if n[0] * out[0] + n[1] * out[1] > 0 else (-n[0], -n[1])
        self.N, self.E, self.W, self.I = (*self.n, 0), (*self.d, 0), (-self.d[0], -self.d[1], 0), (-self.n[0], -self.n[1], 0)

    def P(self, t, o, y): return (self.a[0] + self.d[0] * t + self.n[0] * o, self.a[1] + self.d[1] * t + self.n[1] * o, y)
    def at(self, t, o=0): return self.P(t, o, 0)[:2]

    def rect(self, k, part, t0, t1, y0, y1, col, o=0.0, lit=False, uv=None): k.face(part, [self.P(t0, o, y0), self.P(t1, o, y0), self.P(t1, o, y1), self.P(t0, o, y1)], col, self.N, lit, uv)

    def block(self, k, part, t0, t1, o0, o1, y0, y1, col, skip='', lit=False):
        """A box on the line: t0..t1 along, o0..o1 out. skip: i (its back), o (its front), a z (its ends), t b."""
        P = self.P
        if 'o' not in skip: k.face(part, [P(t0, o1, y0), P(t1, o1, y0), P(t1, o1, y1), P(t0, o1, y1)], col, self.N, lit)
        if 'i' not in skip: k.face(part, [P(t0, o0, y0), P(t1, o0, y0), P(t1, o0, y1), P(t0, o0, y1)], col, self.I, lit)
        if 'a' not in skip: k.face(part, [P(t0, o0, y0), P(t0, o1, y0), P(t0, o1, y1), P(t0, o0, y1)], col, self.W, lit)
        if 'z' not in skip: k.face(part, [P(t1, o0, y0), P(t1, o1, y0), P(t1, o1, y1), P(t1, o0, y1)], col, self.E, lit)
        if 't' not in skip: k.face(part, [P(t0, o0, y1), P(t1, o0, y1), P(t1, o1, y1), P(t0, o1, y1)], col, (0, 0, 1), lit)
        if 'b' not in skip: k.face(part, [P(t0, o0, y0), P(t1, o0, y0), P(t1, o1, y0), P(t0, o1, y0)], col, (0, 0, -1), lit)


FN, FD, FS = Line(DN, NC, (-1, 1)), Line(DN, DS, (-1, 0)), Line(DS, SC, (-1, -1))        # (the funnel: its north wall, the doors, its south wall, each from the doors out)

# ---------------------------------------------------------------- what a car meets
WALLS, POSTS = [], []
def wall(a, b, out, top, low=None):
    """A wall a car stops at, from a to b (s, v), from the side `out` looks to, for a car below `top` (and above `low`)."""
    d = (b[0] - a[0], b[1] - a[1])
    if math.hypot(*d) < 0.05: return
    if d[1] * out[0] - d[0] * out[1] < 0: a, b = b, a
    WALLS.append([*(round(q, 2) for q in (*a, *b, top))] + ([round(low, 2)] if low is not None else []))
def both(a, b, out, top, low=None): wall(a, b, out, top, low); wall(a, b, (-out[0], -out[1]), top, low)
def post(u, v, hu, hv, top, way=(1, 0)): POSTS.append([round(q, 3) for q in (u, v, hu, hv, top, *way)])


def sheet(k, part, poly, size, y, col, up, off=(0.0, 0.0), lit=False):
    """A floor or a ceiling over an outline (holes and all), in squares of `size`; y and col figures or functions of the place."""
    Y = y if callable(y) else (lambda a, b: y)
    for g in getattr(poly, 'geoms', [poly]):
        if g.is_empty or g.geom_type != 'Polygon': continue
        a0, b0, a1, b1 = g.bounds
        for i in range(math.floor((a0 - off[0]) / size), math.ceil((a1 - off[0]) / size)):
            for j in range(math.floor((b0 - off[1]) / size), math.ceil((b1 - off[1]) / size)):
                c = g.intersection(box(i * size + off[0], j * size + off[1], (i + 1) * size + off[0], (j + 1) * size + off[1]))
                for r in getattr(c, 'geoms', [c]):
                    if r.geom_type != 'Polygon' or r.area < 0.004: continue
                    rings = [[tuple(p[:2]) for p in q.coords[:-1]] for q in (r.exterior, *r.interiors)]; P = [p for q in rings for p in q]
                    if len(P) == 4: k.face(part, [(*p, Y(*p)) for p in P], col, (0, 0, up), lit); continue
                    for t in tessellate_polygon([[Vector((*p, 0)) for p in q] for q in rings]): k.face(part, [(*P[n], Y(*P[n])) for n in t], col, (0, 0, up), lit)


# ---------------------------------------------------------------- the forecourt's ground
FORE = Polygon([(-171.0, -39.6), (SN, -39.6), NC, DN, DS, SC, (-168.4, 39.4), (-171.0, 39.4)])
G = dict(s0=-174.0, v0=-42.0, step=3.0, ns=20, nv=29)
def heights(path):
    """The forecourt a car drives on, a point every 3 m: along its open edges the map's ground, from there evenly up to the hall's floor,
    never under the ground."""
    old = os.path.join(ROOT, 'src', 'world', 'tartu', 'ermplan.json')
    if not path: G['h'] = json.load(open(old))['fore']['h']; return
    d = json.load(open(path)); T = np.array(d['h'], float); st = d['step']
    def t(s, v): i, j = (s - d['s0']) / st, (v - d['v0']) / st; a, b = int(i), int(j); f, g = i - a, j - b; return (T[a][b] * (1 - g) + T[a][b + 1] * g) * (1 - f) + (T[a + 1][b] * (1 - g) + T[a + 1][b + 1] * g) * f
    ns, nv, q = G['ns'], G['nv'], G['step']; sp, vp = [G['s0'] + i * q for i in range(ns)], [G['v0'] + j * q for j in range(nv)]
    room = FORE.buffer(0.6); H, LB, edge = np.zeros((ns, nv)), np.zeros((ns, nv)), np.zeros((ns, nv), bool)
    for i, s in enumerate(sp):
        row = np.median([t(min(s, -124.0), v) for v in range(-12, 11)]) + 0.03; k = min(1, max(0, (s + 137) / 15)); base = row * (1 - k) + FLOOR * k if s < -122 else FLOOR
        for j, v in enumerate(vp):
            near = [t(s + a, v + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if room.contains(Point(s + a, v + b))] or [t(s, v)]
            edge[i][j] = s < -170 or (v < -38.5 and s < SN + 1); LB[i][j] = t(s, v) + 0.02 if edge[i][j] else max(near) + 0.035
            if s > -122: LB[i][j] = FLOOR
            H[i][j] = LB[i][j] if edge[i][j] or s > -122 else max(base, LB[i][j])
    for _ in range(60):                                                # (evened out, held over the ground)
        A = np.pad(H, 1, mode='edge'); M = (A[:-2, 1:-1] + A[2:, 1:-1] + A[1:-1, :-2] + A[1:-1, 2:]) / 4
        N = np.maximum(M, LB); fix = edge | (np.array(sp)[:, None] > -122); H = np.where(fix, H, N)
    G['h'] = [[round(float(x), 2) for x in r] for r in H]
    low = min((ground(s, v) - t(s, v), s, v) for s in np.arange(-171, -118, 1.0) for v in np.arange(-39, 39, 1.0) if FORE.contains(Point(s, v))); print('the forecourt over the ground: at least', round(low[0], 3), 'm at', low[1:])
def ground(s, v):
    i, j = (s - G['s0']) / G['step'], (v - G['v0']) / G['step']; a, b = min(max(int(i), 0), G['ns'] - 2), min(max(int(j), 0), G['nv'] - 2); f, g = i - a, j - b; H = G['h']
    return (H[a][b] * (1 - g) + H[a][b + 1] * g) * (1 - f) + (H[a + 1][b] * (1 - g) + H[a + 1][b + 1] * g) * f


# ---------------------------------------------------------------- the funnel
deep = lambda s: min(1.0, max(0.0, (s - S0) / 50.0))                     # (0 at the roof's edge, 1 at the doors)
def glass(k, line, t0, t1, top, foot=None, off=0.0, tone=1.0, base=None):
    """Printed glass from t0 to t1, its panes 2.7 m wide and 2.025 high, cut by the ceiling; darker towards the doors."""
    ts = sorted({t0, t1, *[off + PANE * i for i in range(-80, 80) if t0 < off + PANE * i < t1]})
    for a, b in zip(ts, ts[1:]):
        pa, pb = line.at(a), line.at(b); za, zb = top(pa[0]), top(pb[0]); fa, fb = (foot(*pa), foot(*pb)) if foot else (base, base)
        ya, yb = fa, fb
        for r in range(1, 12):
            y = min(18 + ROW * r, max(za, zb)); na, nb = max(fa, min(y, za)), max(fb, min(y, zb))
            if na - ya < 1e-3 and nb - yb < 1e-3: continue
            z = 0.95 + 0.09 * rnd.random()
            def col(u, v, y, z=z):
                h = CEIL(u) - y if foot else 9; f = 1 - 0.36 * deep(u) ** 1.4; f *= 0.8 + 0.2 * min(1, max(0, h) / 1.4)
                return dim(0xffffff, min(1, z * f * tone * (0.86 + 0.14 * min(1, (y - fa) / 0.9) if foot else 1)))
            q = [(a, ya), (b, yb), (b, nb), (a, na)]; q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > 1e-3]
            if len(q) > 2: k.face('ermglass', [line.P(t, 0, h) for t, h in q], col, line.N, uv=[(t - off, (h - 18) * UV / 16.2) for t, h in q])
            ya, yb = na, nb


WINN, WINS = (13.5, 24.3), (8.1, 18.9)                                   # (the lit windows: the restaurant's north, the shop's south)
WTOP = 27.6
def funnel():
    k, near = kit('shell'), kit('out')
    for line, win in ((FN, WINN), (FS, WINS)):
        for a, b in ((0, win[0]), (win[1], line.L)): glass(k, line, a, b, CEIL, ground)
        # over the windows, and the windows themselves: clear panes between slim posts, a lit room behind them
        glass(k, line, win[0], win[1], CEIL, lambda s, v: WTOP)
        window(line, win)
        for a in np.arange(0, line.L, 8.0):
            b = min(line.L, a + 8.0); p, q = line.at(a), line.at(b); wall(p, q, line.n, min(CEIL(p[0]), CEIL(q[0])) - 0.1)
        # the glass stands on a dark sill, is held at its corners by steel crosses, and ends under the ceiling in a dark rail
        n = math.ceil(line.L / PANE)
        for i in range(n):
            a, b = i * PANE, min(line.L, (i + 1) * PANE); p, q = line.at(a), line.at(b)
            k.face('concrete', [line.P(a, 0.02, ground(*p) - 0.3), line.P(b, 0.02, ground(*q) - 0.3), line.P(b, 0.02, ground(*q) + 0.12), line.P(a, 0.02, ground(*p) + 0.12)], 0x6b6a6a, line.N)
            for r in range(2, 10):
                y = 18 + ROW * r
                if not ground(*p) + 0.4 < y < CEIL(p[0]) - 0.3 or (win[0] + 0.1 < a < win[1] - 0.1 and y < WTOP): continue
                P = line.P
                for d in (-1, 1): near.face('metal', [P(a - 0.1, 0.05, y - 0.1 * d - 0.014), P(a - 0.1, 0.05, y - 0.1 * d + 0.014), P(a + 0.1, 0.05, y + 0.1 * d + 0.014), P(a + 0.1, 0.05, y + 0.1 * d - 0.014)], 0x8c9597, line.N)
    # the front corner in the south: the long wall and the funnel's meet in a steel edge
    k.box('metal', SC[0] - 0.12, SC[0] + 0.05, SC[1] - 0.1, SC[1] + 0.06, ground(*SC) - 0.3, CEIL(SC[0]), 0x9aa3a4, 'b')
    k.box('metal', NC[0] - 0.12, NC[0] + 0.05, NC[1] - 0.06, NC[1] + 0.1, ground(*NC) - 0.3, CEIL(NC[0]), 0x9aa3a4, 'b')
    # the north wall's point: glass between the ceiling and the roof, west of where the wall comes down to the ground
    tip = Line((SN, WN), (KNIFE, WN), (0, -1)); n = 8
    for i in range(n):
        a, b = tip.L * i / n, tip.L * (i + 1) / n; sa, sb = tip.at(a)[0], tip.at(b)[0]; q = [(a, CEIL(sa)), (b, CEIL(sb)), (b, ROOF(sb) - 1.2), (a, ROOF(sa) - 1.2)]
        if i == n - 1: q = [q[0], q[1], q[3]]
        k.face('ermglass', [tip.P(t, 0, h) for t, h in q], 0xffffff, tip.N, uv=[(-t, (h - 18) * UV / 16.2) for t, h in q])


def window(line, win):
    k, near, far, room = kit('shell'), kit('near'), kit('far'), kit('in'); n = round((win[1] - win[0]) / PANE); a0 = win[0]
    for i in range(n):
        a, b = a0 + PANE * i, a0 + PANE * (i + 1); p, q = line.at(a), line.at(b); fa, fb = ground(*p) + 0.12, ground(*q) + 0.12
        near.face('clear', [line.P(a, 0, fa), line.P(b, 0, fb), line.P(b, 0, WTOP), line.P(a, 0, WTOP)], 0x5a6f74, line.N)
        z = 0.9 + 0.2 * rnd.random()
        for y0, y1, c0, c1 in ((0, 24.6, 0x5d5140, 0xa58c62), (24.6, 26.6, 0xa58c62, 0xc9ad79), (26.6, WTOP, 0xc9ad79, 0x8f7a56)):
            g = lambda f, y: max(f, y) if y else f
            far.face('lit render', [line.P(a, 0, g(fa, y0)), line.P(b, 0, g(fb, y0)), line.P(b, 0, y1), line.P(a, 0, y1)], lambda u, v, y, y1=y1, c0=c0, c1=c1: dim(c1 if y > y1 - 0.01 else c0, z), line.N)
    for i in range(n + 1): t = a0 + PANE * i; line.block(k, 'paint', t - 0.045, t + 0.045, -0.14, 0.05, ground(*line.at(t)), WTOP, STEEL, 'tb')
    line.block(k, 'paint', a0, win[1], -0.1, 0.05, WTOP - 0.08, WTOP + 0.1, STEEL, 'az')
    # the room behind: 4.5 m deep, long pale curtains by the panes, tables along them
    D, f = -4.5, FLOOR + 0.02 if line is FN else 22.72
    P = line.P; T0, T1 = a0 - 0.8, win[1] + 0.8
    m = round((T1 - T0) / 2)
    for i in range(m):
        a, b = T0 + (T1 - T0) * i / m, T0 + (T1 - T0) * (i + 1) / m
        for y0, y1 in ((f, f + 1.6), (f + 1.6, f + 3.3), (f + 3.3, WTOP + 0.15)): room.face('lit render', [P(a, D, y0), P(b, D, y0), P(b, D, y1), P(a, D, y1)], mixed(WHITE, 0xd9b98a, 0.35), line.N)
        for o0, o1 in ((-0.05, -1.5), (-1.5, -3.0), (-3.0, D)):
            room.face('lit wood', [P(a, o0, f), P(b, o0, f), P(b, o1, f), P(a, o1, f)], OAK, (0, 0, 1)); room.face('lit render', [P(a, o0, WTOP + 0.15), P(b, o0, WTOP + 0.15), P(b, o1, WTOP + 0.15), P(a, o1, WTOP + 0.15)], 0xcfc3b0, (0, 0, -1))
    for t, w in ((T0, line.E), (T1, line.W)): room.face('lit render', [P(t, -0.05, f), P(t, D, f), P(t, D, WTOP + 0.15), P(t, -0.05, WTOP + 0.15)], WHITE, w)
    for i in range(n * 2):                                              # (curtains, every other half pane)
        t = a0 + PANE / 2 * i + 0.15
        if rnd.random() < 0.55:
            for q in range(4):
                x0, x1 = t + 0.2 * q, t + 0.2 * (q + 1); o0, o1 = -0.5 - 0.09 * (q % 2), -0.5 - 0.09 * ((q + 1) % 2)
                for o in (1, -1): room.face('lit render', [P(x0, o0, f + 0.05), P(x1, o1, f + 0.05), P(x1, o1, WTOP), P(x0, o0, WTOP)], 0xf3eadb, (line.n[0] * o, line.n[1] * o, 0))
    for i in range(n):
        t = a0 + PANE * (i + 0.5); table(room, *line.at(t, -2.3), line.d, f, 1.3)
        for x in (-0.45, 0.45): chair(room, *line.at(t + x, -1.65), line.d, f, SEATS[(i + (x > 0)) % 6]); chair(room, *line.at(t + x, -2.95), (-line.d[0], -line.d[1]), f, SEATS[(i + 2) % 6])
        lamp(room, *line.at(t, -2.3), WTOP + 0.13, 0.3, 1.5, 1.1)


def ceiling():
    k = kit('shell')
    area = Polygon([(S0, V0), (KNIFE, V0), (KNIFE, WN), NC, DN, DS, SC, (KNIFE, WS), (KNIFE, V1), (S0, V1)])
    # (the south wall's own strip ends at the funnel's corner: what is left of it there is the ceiling's)
    area = Polygon([(S0, V0), (KNIFE, V0), (KNIFE, WN), NC, DN, DS, SC, (SC[0], V1), (S0, V1)])
    holes = [box(s - 1.28, v - 1.6, s + 1.28, v + 1.6) for s, v in SKIES]
    def tone(u, v, y):                                                  # (the sky's light from the west and the north, and the lit windows' and doors')
        d = 1.0 - 0.62 * deep(u); d += 0.16 * max(0, 1 - abs(v + 38) / 16) * max(0, 1 - max(0, u + 150) / 14)
        w = max(0, 1 - math.dist((u, v), (-120, 3)) / 11); c = mixed(0xffffff, 0xffc987, 0.75 * w)
        return dim(c, min(1, d + 0.4 * w))
    sheet(k, 'ermmeshlit', area.difference(unary_union(holes)), 2.56, lambda s, v: CEIL(s), tone, -1)
    for (s, v), h in zip(SKIES, holes):                                 # (the openings to the sky: a shaft of steel up to the roof, bars across its top)
        a0, b0, a1, b1 = h.bounds; y = ROOF(s) - 0.12
        sky = lambda u, v, y: 0xf4f6ff
        k.face('lamp', [(a0, b0, y), (a1, b0, y), (a1, b1, y), (a0, b1, y)], sky, (0, 0, -1), True)
        for l in (Line((a0, b0), (a1, b0), (0, 1)), Line((a1, b1), (a0, b1), (0, -1)), Line((a0, b1), (a0, b0), (1, 0)), Line((a1, b0), (a1, b1), (-1, 0))):
            n = 5
            for i in range(n):                                          # (its sides take the sky's light, most of it high up; the girders cross them)
                f0, f1 = i / n, (i + 1) / n; c = lambda t, f: CEIL(l.at(t)[0]) * (1 - f) + y * f; g0, g1 = (mixed(0x8d8f9c, 0xf2f5ff, f ** 0.8) for f in (f0, f1))
                k.face('lamp', [l.P(0, 0, c(0, f0)), l.P(l.L, 0, c(l.L, f0)), l.P(l.L, 0, c(l.L, f1)), l.P(0, 0, c(0, f1))], lambda u, v, q, m=(c(0, f0) + c(0, f1)) / 2, g0=g0, g1=g1: g1 if q > m else g0, l.N, True)
            for i in range(1, 4): k.bar('paint', l.P(0, 0.05, CEIL(s) + (y - CEIL(s)) * i / 4), l.P(l.L, 0.05, CEIL(s) + (y - CEIL(s)) * i / 4), 0.07, 0.07, 0x6b6967, 'az')
            k.bar('paint', l.P(0, 0.04, CEIL(l.at(0)[0]) - 0.02), l.P(l.L, 0.04, CEIL(l.at(l.L)[0]) - 0.02), 0.1, 0.08, 0x857d78, 'az')
        for t in (-0.43, 0.43): k.bar('paint', (s + t, b0, y - 0.1), (s + t, b1, y - 0.1), 0.09, 0.16, 0x6f7480, 'az')
        k.bar('paint', (a0, v, y - 0.1), (a1, v, y - 0.1), 0.09, 0.16, 0x6f7480, 'az')
        for t in (-1, 1):                                               # (the roof's girders seen through it)
            k.bar('paint', (a0, v + 1.45 * t, CEIL(a0) + 0.5), (a1, v + 1.45 * t, y - 0.5), 0.08, 0.08, 0x7d7a7c, 'az'); k.bar('paint', (a1, v + 1.45 * t, CEIL(a1) + 0.5), (a0, v + 1.45 * t, y - 0.5), 0.08, 0.08, 0x7d7a7c, 'az')
    # the roof's edge, thin as a blade at the west end; along its sides it grows to the slab's own thickness
    top = lambda s: ROOF(s) + 0.05
    n = 12
    for i in range(n): a, b = V0 + (V1 - V0) * i / n, V0 + (V1 - V0) * (i + 1) / n; k.face('paint', [(S0, a, CEIL(S0)), (S0, b, CEIL(S0)), (S0, b, top(S0)), (S0, a, top(S0))], TRIM, (-1, 0, 0))
    for v, o in ((V0, -1), (V1, 1)): k.face('paint', [(S0, v, CEIL(S0)), (KNIFE, v, CEIL(KNIFE)), (KNIFE, v, top(KNIFE)), (S0, v, top(S0))], TRIM, (0, o, 0))
    k.face('paint', [(KNIFE, V0, ROOF(KNIFE) - 1.2), (KNIFE, WN, ROOF(KNIFE) - 1.2), (SN, WN, ROOF(SN) - 1.2), (SN, V0, ROOF(SN) - 1.2)], TRIM, (0, 0, -1))
    k.face('paint', [(SC[0], WS, RIM(SC[0])), (SC[0], V1, RIM(SC[0])), (KNIFE, V1, RIM(KNIFE)), (KNIFE, WS, RIM(KNIFE))], TRIM, (0, 0, -1))
    k.face('paint', [(KNIFE, WS, RIM(KNIFE)), (KNIFE, V1, RIM(KNIFE)), (SN, V1, RIM(SN)), (SN, WS, RIM(SN))], TRIM, (0, 0, -1))


def front():
    """The low front with the doors: a blind pane with the museum's ornament, two pairs of glass leaves standing open, print over them."""
    k, near, room = kit('shell'), kit('near'), kit('in'); l, P = FD, FD.P; a, b = OPEN
    glass(k, l, 0, l.L, CEIL, lambda s, v: HEAD + 0.12, off=-0.2, tone=0.86)
    glass(k, l, 0, a - 0.12, lambda s: HEAD, lambda s, v: FLOOR, off=-0.2)
    for x0, x1 in ((b + 0.12, l.L),):
        near.face('clear', [P(x0, 0, FLOOR), P(x1, 0, FLOOR), P(x1, 0, HEAD), P(x0, 0, HEAD)], 0x5a6f74, l.N); l.rect(k, 'concrete', x0, x1, FLOOR, HEAD, 0x77736e, -0.3)
    for t in (0.0, a - 0.06, b + 0.06, l.L): l.block(k, 'metal', t - 0.07, t + 0.07, -0.16, 0.1, FLOOR - 0.2, HEAD + 0.12, 0xa9aeb0, 'tb')
    l.block(k, 'metal', 0, l.L, -0.14, 0.12, HEAD, HEAD + 0.13, 0x8d9395, 'az')
    l.block(k, 'lamp', a + 0.2, b - 0.2, -0.05, 0.05, HEAD - 0.02, HEAD, 0xfff0d6, 'tazio', lit=True)
    # the ornament: squares on their corners, pale on the frosted pane
    m, y0, r = a / 2 - 0.05, 25.05, 0.3
    for x, y, q in ((0, 0.62, 1), (0, -0.62, 1), (-0.62, 0, 1), (0.62, 0, 1), (-0.31, 0.31, 0.62), (0.31, 0.31, 0.62), (-0.31, -0.31, 0.62), (0.31, -0.31, 0.62)):
        k.face('paint', [P(m + x - r * q, 0.02, y0 + y), P(m + x, 0.02, y0 + y - r * q), P(m + x + r * q, 0.02, y0 + y), P(m + x, 0.02, y0 + y + r * q)], 0xdde6e4, l.N)
    text(k, l, m - 1.03, 0.02, 23.95, 0.17, 'EESTI RAHVA', 0xdde6e4, part='paint'); text(k, l, m - 1.03, 0.02, 23.7, 0.17, 'MUUSEUM', 0xdde6e4, part='paint')
    # its open leaves, one to each side out before the front, one to each side in behind it
    for t, s in ((a, -1), (b, 1)):
        for o0, o1 in ((0.12, 1.42), (-0.16, -1.46)):
            q = [P(t, o0, FLOOR + 0.03), P(t + s * 0.16, o1, FLOOR + 0.03)]; leaf(q[0][:2], q[1][:2])
    # the sill, and light from the hall on the forecourt before it
    l.block(k, 'metal', a - 0.1, b + 0.1, -0.3, 0.24, FLOOR - 0.1, FLOOR + 0.012, 0x9a9c9c, 'b')
    wall(l.at(0), l.at(a - 0.05), l.n, 27.9); wall(l.at(b + 0.05), l.at(l.L), l.n, 27.9); wall(l.at(a - 0.05), l.at(b + 0.05), l.n, 27.9, HEAD + 0.05)
    g = kit('glow')
    def pool(line, t, w, far, c, n=10):
        """Light that falls out on the ground from metre t on, w wide, fading over `far` metres."""
        for i in range(n):
            for j in range(5):
                f = lambda x, z: (line.P(t + (x - 0.5) * w * (1 + 0.55 * z), 0.05 + far * z, 0)[:2])
                def q(x, z): p = f(x, z); return (*p, ground(*p) + 0.02)
                pts = [(i / n, j / 5), ((i + 1) / n, j / 5), ((i + 1) / n, (j + 1) / 5), (i / n, (j + 1) / 5)]
                if any(not FORE.buffer(0.3).contains(Point(f(*p))) for p in pts): continue
                val = {tuple(round(x, 3) for x in f(*p)): (1 - p[1]) ** 1.7 * math.sin(math.pi * min(1, max(0, p[0]))) ** 0.6 for p in pts}
                g.face('glow', [q(*p) for p in pts], lambda u, v, y, val=val: dim(c, val.get((round(u, 3), round(v, 3)), 0)), (0, 0, 1), True)
    pool(l, (a + b) / 2, b - a, 9.5, 0xb98a58); pool(FN, sum(WINN) / 2, WINN[1] - WINN[0], 6.5, 0x9a7446); pool(FS, sum(WINS) / 2, WINS[1] - WINS[0], 6.5, 0x9a7446)


def leaf(a, b, top=None):
    """An open door leaf: a pane in a slim steel frame with a tall wooden bar on both its sides."""
    k, near = kit('out'), kit('near'); l = Line(a, b, (0, 1)); y1 = (top or HEAD) - 0.05
    near.face('clear', [l.P(0.05, 0, FLOOR + 0.05), l.P(l.L, 0, FLOOR + 0.05), l.P(l.L, 0, y1), l.P(0.05, 0, y1)], 0x5a6f74, l.N)
    for t in (0.0, l.L - 0.05): l.block(k, 'metal', t, t + 0.05, -0.025, 0.025, FLOOR + 0.02, y1, 0x9ba1a3, 'tb')
    for y in (FLOOR + 0.02, y1 - 0.06): l.block(k, 'metal', 0.05, l.L - 0.05, -0.025, 0.025, y, y + 0.06, 0x9ba1a3, 'az')
    for o in (-0.09, 0.09): k.lathe('wood', *l.at(l.L - 0.16, o), [(0.028, FLOOR + 0.3), (0.028, y1 - 0.35)], OAK, 6)
    post(*l.at(l.L / 2), l.L / 2, 0.05, y1, l.d)


GLYPH = {'A': [(0, 0, .3, 1), (.3, 1, .6, 0), (.12, .36, .48, .36)], 'B': [(0, 0, 0, 1), (0, 1, .45, .95), (.45, .95, .45, .55), (0, .52, .5, .5), (.55, .45, .55, .06), (0, 0, .5, 0)], 'C': [(.6, .85, .3, 1), (.3, 1, .02, .75), (.02, .75, .02, .25), (.02, .25, .3, 0), (.3, 0, .6, .15)],
         'D': [(0, 0, 0, 1), (0, 1, .4, .95), (.4, .95, .58, .65), (.58, .65, .58, .35), (.58, .35, .4, .05), (.4, .05, 0, 0)], 'E': [(0, 0, 0, 1), (0, 1, .5, 1), (0, .52, .44, .52), (0, 0, .5, 0)], 'F': [(0, 0, 0, 1), (0, 1, .5, 1), (0, .52, .44, .52)],
         'G': [(.6, .85, .3, 1), (.3, 1, .02, .75), (.02, .75, .02, .25), (.02, .25, .3, 0), (.3, 0, .58, .12), (.58, .12, .58, .46), (.58, .46, .36, .46)], 'H': [(0, 0, 0, 1), (.55, 0, .55, 1), (0, .52, .55, .52)], 'I': [(.1, 0, .1, 1)], 'K': [(0, 0, 0, 1), (0, .42, .5, 1), (.16, .56, .55, 0)],
         'L': [(0, 0, 0, 1), (0, 0, .48, 0)], 'M': [(0, 0, 0, 1), (0, 1, .33, .3), (.33, .3, .66, 1), (.66, 1, .66, 0)], 'N': [(0, 0, 0, 1), (0, 1, .55, 0), (.55, 0, .55, 1)], 'O': [(.3, 1, .02, .72), (.02, .72, .02, .28), (.02, .28, .3, 0), (.3, 0, .6, .28), (.6, .28, .6, .72), (.6, .72, .3, 1)],
         'R': [(0, 0, 0, 1), (0, 1, .5, .95), (.5, .95, .5, .52), (0, .48, .5, .5), (.24, .48, .55, 0)], 'S': [(.52, .9, .26, 1), (.26, 1, .03, .8), (.03, .8, .5, .3), (.5, .3, .28, 0), (.28, 0, 0, .12)], 'T': [(.28, 0, .28, 1), (0, 1, .56, 1)], 'U': [(0, 1, 0, .25), (0, .25, .28, 0), (.28, 0, .55, .25), (.55, .25, .55, 1)],
         'V': [(0, 1, .29, 0), (.29, 0, .58, 1)], 'W': [(0, 1, .2, 0), (.2, 0, .4, .8), (.4, .8, .6, 0), (.6, 0, .8, 1)], ' ': []}
def text(k, line, t, o, y, h, words, col, thick=0.13, part='lit render'):
    """Lettering lying on a wall, flat strokes, read from the side the line looks to."""
    back = line.d[0] * line.n[1] - line.d[1] * line.n[0] < 0                # (which way the line runs, seen from there)
    d = -1 if back else 1
    for ch in words:
        for x0, y0, x1, y1 in GLYPH[ch]:
            dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); w = thick / 2; nx, ny = -dy / l * w, dx / l * w; ex, ey = dx / l * w * 0.8, dy / l * w * 0.8
            q = [(x0 + nx - ex, y0 + ny - ey), (x0 - nx - ex, y0 - ny - ey), (x1 - nx + ex, y1 - ny + ey), (x1 + nx + ex, y1 + ny + ey)]
            k.face(part, [line.P(t + d * a * h, o, y + b * h) for a, b in q], col, line.N)
        t += d * h * ({'I': 0.36, ' ': 0.5, 'M': 0.92, 'W': 1.05}.get(ch, 0.82))
    return t
def across(words, h): return sum(h * {'I': 0.36, ' ': 0.5, 'M': 0.92, 'W': 1.05}.get(c, 0.82) for c in words)


# ---------------------------------------------------------------- the forecourt and what stands before the house
def forecourt():
    k, near = kit('shell'), kit('out')
    def tone(u, v, y):                                                   # (shade under the roof, more of it towards the doors, a dark foot along the glass)
        d = 1 - 0.34 * deep(u) ** 0.8; w = min(FN_.distance(Point(u, v)), FS_.distance(Point(u, v)), FD_.distance(Point(u, v))); d *= 0.82 + 0.18 * min(1, w / 1.2)
        return dim(mixed(0xffffff, 0xffe2c0, 0.5 * max(0, 1 - math.dist((u, v), (-119, 3)) / 16)), d * (0.97 + 0.06 * math.sin(u * 0.7 + v * 0.31) * math.sin(v * 0.53 - u * 0.2)))
    FN_, FS_, FD_ = (LineString([l.a, l.b]) for l in (FN, FS, FD))
    sheet(k, 'ermfloor', FORE, 2.7, ground, tone, 1)
    for a, b in (((-171, -39.6), (-171, 39.4)), ((-171, -39.6), (SN, -39.6))):        # (its edge, down into the ground)
        l = Line(a, b, (-1, 0) if a[0] == b[0] else (0, -1)); n = round(l.L / 3)
        for i in range(n): p, q = l.at(l.L * i / n), l.at(l.L * (i + 1) / n); k.face('concrete', [(*p, ground(*p) - 0.35), (*q, ground(*q) - 0.35), (*q, ground(*q)), (*p, ground(*p))], 0xa9a5a0, l.N)
    for s, v in [(-161, q) for q in (-24, -12, 0, 12, 24)] + [(-150, q) for q in (-19, -7, 9, 20)] + [(-139, q) for q in (-12, 0, 6)]:        # (round lights in the floor)
        n = 12; c = [(s + 0.24 * math.cos(2 * math.pi * i / n), v + 0.24 * math.sin(2 * math.pi * i / n)) for i in range(n)]; y = ground(s, v) + 0.012
        for i in range(1, n - 1): near.face('lamp', [(*c[0], y), (*c[i], y), (*c[i + 1], y)], 0xe6dccb, (0, 0, 1), True)


T = {}
def terrain(s, v): return T['f'](s, v)
# Where the air photo has the house's own black shadow on the grass before it. The map's paths through it stay the map's (read off the page from above).
PATHS = [Polygon([(-182, -25.4), (-182, -20.2), (-170, -15.3), (-170, -20.5)]), Polygon([(-182, -15.2), (-179.5, -12.1), (-176.5, -7.9), (-175, -5.4), (-173.5, -4.4), (-170, -4.0), (-170, 10.2), (-173.5, 5.3), (-176.5, 0.8), (-178, -0.3), (-179.5, -0.5), (-182, -0.9)])]
def ragged(line, seed, far=1.3):
    """A line's points, each a little out to one side: where one grass goes over into the next there is no straight edge."""
    r, out = random.Random(seed), []
    for a, b in zip(line, line[1:]):
        L = math.dist(a, b); n = max(1, round(L / 1.1)); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i in range(n): o, q = far * r.random() ** 1.5, lerp(a, b, (i + 0.3 * r.random()) / n); out.append((q[0] + d[1] * o, q[1] - d[0] * o))
    return out + [line[-1]]
SHADOW = Polygon(ragged([(-171, 31.5), (-180.2, 22.2), (-180.2, -51), (-175.1, -51)], 5) + [(-166.8, -39.6), (-171, -39.6)])
def outside(land):
    if not land: raise SystemExit('erm.py wants the ground (heights.json): the paths and posts before the house stand on it')
    k, near = kit('shell'), kit('out'); d = land; H = np.array(d['h'], float); st = d['step']
    def t(s, v): i, j = (s - d['s0']) / st, (v - d['v0']) / st; a, b = int(i), int(j); f, g = i - a, j - b; return (H[a][b] * (1 - g) + H[a][b + 1] * g) * (1 - f) + (H[a + 1][b] * (1 - g) + H[a + 1][b + 1] * g) * f
    T['f'] = t; lift = lambda h: (lambda s, v: max(t(s, v), t(s + 0.7, v), t(s - 0.7, v), t(s, v + 0.7), t(s, v - 0.7)) + h)
    sheet(k, 'lawn', SHADOW.difference(unary_union([p.buffer(-0.12) for p in PATHS])), 2.1, lift(0.025), lambda u, v, y: dim(0xe7dcc6, 0.95 + 0.05 * math.sin(u * 0.9 + v * 0.37) * math.sin(v * 0.71)), 1)
    # the tall round light posts with their ring of heads, by the car park and the paved way
    for s, v in ((-192.0, -57.2), (-185.3, -61.3), (-174.4, -50.6)):
        y = t(s, v); near.lathe('metal', s, v, [(0.2, y - 0.2), (0.17, y + 1.0), (0.15, y + 6.9)], 0xc9cccb, 10); near.lathe('metal', s, v, [(0.15, y + 6.9), (0.34, y + 7.05), (0.36, y + 7.35), (0.2, y + 7.6)], 0xb9bdbd, 10)
        for i in range(6): a = i * math.pi / 3; near.box('lamp', s + 0.3 * math.cos(a) - 0.09, s + 0.3 * math.cos(a) + 0.09, v + 0.3 * math.sin(a) - 0.09, v + 0.3 * math.sin(a) + 0.09, y + 6.95, y + 7.03, 0xfff0d2, '', True)
        post(s, v, 0.18, 0.18, y + 7.4)
    # bicycle hoops along the paved way
    a, b = (-173.6, -69.2), (-167.6, -61.2); l = Line(a, b, (1, 0)); n = 13
    for i in range(n):
        p = l.at(l.L * i / (n - 1)); w = l.n; y = t(*p); q = lambda o, h: (p[0] + w[0] * o, p[1] + w[1] * o, y + h)
        near.tube('metal', [q(-0.36, 0), q(-0.36, 0.72), q(-0.28, 0.8), q(0.28, 0.8), q(0.36, 0.72), q(0.36, 0)], 0.024, 0xb7bbbc, 5)
    # short round bollards where the paths meet the forecourt (they give way: nothing here stops a car that lands), an information post, bins
    for s, v in ((-173.6, -14.2), (-174.4, 1.4), (-175.2, -26.2)): y = t(s, v); near.lathe('metal', s, v, [(0.09, y - 0.1), (0.09, y + 0.92), (0.0, y + 0.95)], 0x8f9293, 8, cap=False)
    s, v = -178.6, -47.6; y = t(s, v); near.box('paint', s - 0.26, s + 0.26, v - 0.09, v + 0.09, y - 0.1, y + 1.55, 0x5b6066); near.face('paint', [(s - 0.2, v - 0.1, y + 0.9), (s + 0.2, v - 0.1, y + 0.9), (s + 0.2, v - 0.1, y + 1.45), (s - 0.2, v - 0.1, y + 1.45)], 0xd6d9da, (0, -1, 0)); post(s, v, 0.26, 0.1, y + 1.5)
    for line, x in ((FN, 25.6), (FS, 20.4), (FN, 11.8)): p = line.at(x, 0.5); y = ground(*p); near.lathe('metal', *p, [(0.2, y), (0.2, y + 0.72), (0.0, y + 0.76)], 0x7d8184, 10, cap=False); post(*p, 0.18, 0.18, y + 0.8)
    # the blue signs by the way in: people and bicycles, the taxi
    s, v = -181.6, -53.6; y = t(s, v); near.lathe('metal', s, v, [(0.035, y - 0.1), (0.035, y + 2.7)], 0xb7bbbc, 6); l = Line((s - 1, v), (s + 1, v), (0, -1)); n = 16
    for o, w in ((-0.05, 1), (-0.02, -1)):
        r = [(s + 0.32 * math.cos(2 * math.pi * i / n), v + o * 1.2, y + 2.4 + 0.32 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(1, n - 1): near.face('paint', [r[0], r[i], r[i + 1]], 0x2f62a8 if w > 0 else 0x9a9ea0, (0, -w, 0))
    for a, b in (((-0.1, 0.2), (-0.1, -0.02)), ((-0.1, 0.0), (-0.17, -0.2)), ((-0.1, 0.0), (-0.03, -0.2)), ((0.08, 0.1), (0.16, -0.08)), ((0.16, -0.08), (0.02, -0.1))): near.bar('paint', (s + a[0], v - 0.066, y + 2.4 + a[1]), (s + b[0], v - 0.066, y + 2.4 + b[1]), 0.012, 0.045, 0xf2f4f5, 'az')
    s, v = -184.6, -60.75; y = t(-185.3, -61.3) + 3.1
    near.box('paint', s - 0.35, s + 0.35, v - 0.02, v + 0.02, y, y + 0.95, 0x2f62a8); near.box('paint', s - 0.27, s + 0.27, v - 0.03, v + 0.03, y + 0.3, y + 0.86, 0xf2f4f5); near.box('paint', s - 0.2, s + 0.2, v - 0.04, v + 0.04, y + 0.42, y + 0.58, BLACK); near.box('paint', s - 0.12, s + 0.12, v - 0.04, v + 0.04, y + 0.58, y + 0.72, BLACK)
    for w in (-1, 1): text(near, Line((s - 1 * w, v + 0.032 * w), (s + 1 * w, v + 0.032 * w), (0, w)), 1 - 0.2, 0.0, y + 0.1, 0.12, 'TAKSO', 0xf2f4f5, 0.16, 'paint')


# ---------------------------------------------------------------- the hall
MAIN = unary_union([box(-113.5, -13, -101, 21), box(-101.01, -4, -73, 24), box(-97.5, 23.9, -90, 37.5), box(-73.01, -4, -56, 5), box(-56.01, -14, -44, 18)]).difference(unary_union([box(-108.5, 15, -97.5, 26), box(-91, 5, -81, 17)]))
CLOAK, LOBBY = box(-100.5, -13.5, -86, -4.35), Polygon([FD.at(0.2, 0)[:2], (-113.5, 0.2), (-113.5, 6.6), FD.at(9.3, 0)[:2]])
LOBBY = Polygon([(-119.37, 0.05), (-113.5, 0.05), (-113.5, 6.7), (-118.72, 6.7)])
SEATS = (0xc7899a, 0x86a3b8, 0xd6b06a, 0x8fae94, 0x9a8fb8, 0xd99a7c)
LAMPS = []                                                              # (points of light: s, v, y, how strong)
def table(k, u, v, way, f, w=1.5, d=0.7, col=0xe9e2d6):
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0]))
    l.block(k, 'lit wood', 0, w, -d / 2, d / 2, f + 0.7, f + 0.74, col, 'b')
    for s in (0.08, w - 0.12): l.block(k, 'lit render', s, s + 0.04, -d / 2 + 0.05, d / 2 - 0.05, f, f + 0.7, STEEL, 'tb')
def chair(k, u, v, way, f, col):
    l = Line((u - way[0] * 0.22, v - way[1] * 0.22), (u + way[0] * 0.22, v + way[1] * 0.22), (-way[1], way[0]))
    l.block(k, 'lit render', 0, 0.44, -0.22, 0.22, f + 0.42, f + 0.47, col); l.block(k, 'lit render', 0, 0.44, 0.19, 0.23, f + 0.47, f + 0.86, col, 'b'); l.block(k, 'lit render', 0.18, 0.26, -0.04, 0.04, f, f + 0.42, STEEL, 'tb')
def lamp(k, u, v, y, r=0.3, power=1.0, wide=1.25, turn=0.0):
    """A square light behind the mesh: its bright middle, and its light lying on the mesh round it, going to nothing."""
    c, s = math.cos(turn), math.sin(turn); q = lambda r, y: [(u + (a * c - b * s) * r, v + (a * s + b * c) * r, y) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    k.face('lamp', q(r * 0.8, y - 0.012), 0xfff1d2, (0, 0, -1), True)
    rings = ((r * 0.8, 0xc79a5e), (r * 1.6, 0x7d5c36), (r * 1.6 + (wide - r * 1.6) * 0.45, 0x332414), (wide, 0))
    for (r0, c0), (r1, c1) in zip(rings, rings[1:]):
        A, B, m = q(r0, y - 0.01), q(r1, y - 0.01), (r0 + r1) / 2
        for i in range(4):
            j = (i + 1) % 4; f = lambda a, b, y, c0=c0, c1=c1, m=m: c0 if max(abs((a - u) * c + (b - v) * s), abs(-(a - u) * s + (b - v) * c)) < m else c1
            k.face('glow', [A[i], A[j], B[j], B[i]], f, (0, 0, -1), True)
    LAMPS.append((u, v, y - 0.15, power))


def room(a, b, out, y1, col=WHITE, holes=(), y0=FLOOR, part='lit render', solid=True, size=2.0, rows=(0.9, 2.4, 4.2, 6.2, 7.6, 8.4), top=None):
    """A wall of a room from a to b (s, v), its openings (t0, t1, y0, y1) cut out of it; a car stops at it but where one is open to the floor."""
    k, l = kit('in'), Line(a, b, out)
    ts = sorted({0.0, l.L, *[t for h in holes for t in h[:2]], *[l.L * i / max(1, round(l.L / size)) for i in range(1, max(1, round(l.L / size)))]}); ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > 0.02]
    ys = sorted({y0, y1, *[y for h in holes for y in h[2:]], *[y0 + r for r in rows if y0 + r < y1 - 0.3]}); ys = [y for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 0.02]
    for t0, t1 in zip(ts, ts[1:]):
        for z0, z1 in zip(ys, ys[1:]):
            if any(h[0] < (t0 + t1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes): continue
            l.rect(k, part, t0, t1, z0, z1, col)
    free = [h for h in holes if h[2] <= y0 + 0.05]; x = 0.0
    for h in sorted(free): wall(l.at(x), l.at(h[0]), out, top or y1 - 0.1) if solid else None; wall(l.at(h[0]), l.at(h[1]), out, top or y1 - 0.1, h[3] + 0.05); l.block(k, 'lit render', x, h[0], 0, 0.015, y0, y0 + 0.07, 0x5b554e, 'azbi'); x = h[1]
    if solid: wall(l.at(x), l.at(l.L), out, top or y1 - 0.1)
    l.block(k, 'lit render', x, l.L, 0, 0.015, y0, y0 + 0.07, 0x5b554e, 'azbi')
    if y1 == HIGH and l.L > 3:                                           # (spots along its top: their light runs down the wall)
        n = max(1, round(l.L / 4))
        for i in range(n): t = l.L * (i + 0.5) / n; LAMPS.append((*l.at(t, 0.75), HIGH - 0.45, 0.3)); u, v = l.at(t, 0.75); k.face('lamp', [(u - 0.07, v - 0.07, HIGH - 0.02), (u + 0.07, v - 0.07, HIGH - 0.02), (u + 0.07, v + 0.07, HIGH - 0.02), (u - 0.07, v + 0.07, HIGH - 0.02)], 0xfff4dc, (0, 0, -1), True)
    return l


def door(l, t, w=1.0, h=2.15, col=0xd9d1c4, sign=False):
    """A door flush in a wall, a thin dark joint round it; the green sign over a way out."""
    k = kit('in'); l.rect(k, 'lit render', t - 0.025, t + w + 0.025, FLOOR + 0.07, FLOOR + h + 0.025, 0x6f675d, 0.006); l.rect(k, 'lit wood' if col == OAK else 'lit render', t, t + w, FLOOR + 0.07, FLOOR + h, col, 0.014)
    l.block(k, 'lit render', t + w - 0.2, t + w - 0.06, 0.02, 0.06, FLOOR + 1.0, FLOOR + 1.03, 0x7d7a76, 'i')
    if sign: l.block(k, 'lamp', t + w / 2 - 0.17, t + w / 2 + 0.17, 0.0, 0.05, FLOOR + h + 0.18, FLOOR + h + 0.35, 0x7fd6a8, 'i', True); l.rect(k, 'lamp', t + w / 2 - 0.1, t + w / 2 + 0.08, FLOOR + h + 0.24, FLOOR + h + 0.29, 0xf2fff8, 0.056, True)


def boulder(u, v, a, b, h, turn=0.0, col=STONE):
    """A seat like a big worn pebble."""
    k = kit('in'); n, m = 14, 7; c, s = math.cos(turn), math.sin(turn)
    def p(i, j):
        t, f = 2 * math.pi * i / n, math.pi * (j / m - 0.5); r = math.cos(f) ** 0.55 if 0 < j < m else 0.0; x, y = a * r * math.cos(t), b * r * math.sin(t); z = h * (0.46 + 0.54 * math.copysign(abs(math.sin(f)) ** 0.85, f))
        return (u + x * c - y * s, v + x * s + y * c, FLOOR + max(0.0, z))
    for j in range(m):
        for i in range(n):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; mid = [sum(x[e] for x in q) / 4 for e in range(3)]; q = [x for e, x in enumerate(q) if math.dist(x, q[e - 1]) > 1e-3]
            if len(q) > 2: k.face('lit render', q, col, (mid[0] - u, mid[1] - v, mid[2] - FLOOR - h * 0.45))
    post(u, v, a * 0.92, b * 0.92, FLOOR + h, (c, s))


def shelves(l, t0, t1, o, y0, y1, step=0.42):
    """Wooden shelves with things and books in rows on a wall."""
    k = kit('in'); l.rect(k, 'lit wood', t0, t1, y0, y1, dim(OAK2, 0.9), o)
    y = y0 + 0.1
    while y < y1 - 0.2:
        l.block(k, 'lit wood', t0, t1, o, o + 0.32, y, y + 0.04, OAK, 'iazb'); t = t0 + 0.05
        while t < t1 - 0.3:
            w = 0.3 + 0.9 * rnd.random(); w = min(w, t1 - 0.05 - t); h = step * (0.45 + 0.35 * rnd.random())
            if rnd.random() < 0.6: l.block(k, 'lit render', t, t + w, o + 0.02, o + 0.22, y + 0.04, y + 0.04 + h, mixed(rnd.choice(SEATS + (0xe4dccb, 0x8f7f6b, 0xd8c7a6)), 0xb9a88c, 0.45), 'ib')
            t += w + 0.06 + 0.2 * rnd.random()
        y += step
    for t in np.arange(t0, t1 + 0.01, 1.35): l.block(k, 'lit wood', t - 0.03, t + 0.03, o, o + 0.34, y0, y1, OAK, 'ib')


def panes(l, t0, t1, y0, y1, step, cols, o=0.0, bar=BLACK):
    """Dark or evening panes that stand for what lies behind them: cols from the foot up, (height, colour)."""
    k = kit('in'); n = max(1, round((t1 - t0) / step))
    for i in range(n):
        a, b, z = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n, 0.92 + 0.16 * rnd.random()
        for (h0, c0), (h1, c1) in zip(cols, cols[1:]): k.face('lamp', [l.P(a, o, y0 + (y1 - y0) * h0), l.P(b, o, y0 + (y1 - y0) * h0), l.P(b, o, y0 + (y1 - y0) * h1), l.P(a, o, y0 + (y1 - y0) * h1)], lambda u, v, y, m=y0 + (y1 - y0) * (h0 + h1) / 2, c0=c0, c1=c1: dim(c1 if y > m else c0, z), l.N, True)
    for i in range(n + 1): t = t0 + (t1 - t0) * i / n; l.block(k, 'lit render', t - 0.04, t + 0.04, o, o + 0.12, y0, y1, bar, 'itb')
    for h in (3.2, 6.2):
        if y0 + h < y1: l.block(k, 'lit render', t0, t1, o, o + 0.08, y0 + h - 0.04, y0 + h + 0.04, bar, 'iaz')


def lobby():
    """Between the two rows of doors: concrete walls, ribbed mats, the mesh with its lights low over them; and the inner doors, black glass over them."""
    k = kit('in'); y1 = HEAD + 0.2
    for v, o in ((0.05, 1), (6.7, -1)): l = room((-119.3 if v < 1 else -118.7, v), (-113.5, v), (0, o), y1, 0xb7b0a6)
    sheet(k, 'ermmeshlit', LOBBY, 2.56, y1, 0xffffff, -1)
    for u, v in ((-117.4, 2.0), (-117.4, 4.8), (-115.0, 2.0), (-115.0, 4.8)): lamp(k, u, v, y1, 0.2, 0.7, 0.8)
    for i in range(59):                                                   # (the ribbed mat)
        a, b = -119.0 + i * 0.16, -119.0 + (i + 1) * 0.16
        k.face('lit render', [(a, 0.5, FLOOR + 0.012), (b, 0.5, FLOOR + 0.012), (b, 6.3, FLOOR + 0.012), (a, 6.3, FLOOR + 0.012)], 0x8a847c if i % 2 else 0x6f6962, (0, 0, 1))
    for i in range(3): v = 0.4 + 2.05 * i; k.face('lit render', [(-109.3, v, FLOOR + 0.014), (-106.9, v, FLOOR + 0.014), (-106.9, v + 1.95, FLOOR + 0.014), (-109.3, v + 1.95, FLOOR + 0.014)], dim(MAT, 0.94 + 0.05 * i), (0, 0, 1))
    l = Line((-113.5, 0.05), (-113.5, 6.7), (1, 0))
    panes(l, 0, l.L, HEAD + 0.12, HIGH, 2.2, ((0, 0x3b3530), (0.25, 0x211f20), (0.7, 0x17161a), (1, 0x2b2622)))
    for t in np.arange(0.9, 6.0, 1.9):                                    # (the hall's lamps in the black glass)
        for y in (28.6, 30.1, 31.2): l.rect(k, 'lamp', t, t + 0.34, y, y + 0.1, 0xa88657, 0.02, True)
    for t in (0.0, l.L): l.block(k, 'lit render', t - 0.08, t + 0.08, -0.1, 0.1, FLOOR, HEAD + 0.12, 0x8d9395, 'tb')
    l.block(k, 'lit render', 0, l.L, -0.12, 0.12, HEAD, HEAD + 0.14, 0x9aa0a2, 'az')
    back = Line((-113.5, 0.05), (-113.5, 6.7), (-1, 0)); back.rect(k, 'lit render', 0, l.L, HEAD + 0.1, y1, 0x3a3532)
    both(l.at(0), l.at(l.L), (1, 0), HIGH - 0.1, HEAD + 0.05)
    for v, s in ((0.3, -1), (6.45, 1)):
        for o0, o1 in ((-113.38, -112.1),): leaf((o0, v), (o1, v + 0.1 * s))


def hall():
    k = kit('in')
    lobby()
    # ---- the outer walls of the hall, one after the other round it
    room((-113.5, -13), (-113.5, 0.05), (1, 0), HIGH); g = room((-113.5, 6.7), (-113.5, 21), (1, 0), HIGH); g.block(k, 'lamp', 0.5, 0.84, 0, 0.05, 26.6, 26.77, 0x7fd6a8, 'i', True); door(g, 9.0)
    n0 = room((-113.5, -13), (-101, -13), (0, 1), HIGH)
    n0.block(k, 'lit wood', 1.2, 3.3, 0.02, 0.6, FLOOR, FLOOR + 0.62, OAK, 'bi'); post(-111.2, -12.68, 1.05, 0.3, FLOOR + 0.6)        # (a wooden chest under a screen)
    n0.rect(k, 'lamp', 1.6, 2.9, 24.6, 25.35, lambda u, v, y: mixed(0x7fa6d8, 0xd8b6c6, (y - 24.6) / 0.75), 0.05, True); n0.block(k, 'lit render', 1.55, 2.95, 0, 0.045, 24.55, 25.4, BLACK, 'i')
    w = room((-101, -13), (-101, -4), (-1, 0), HIGH)
    h = 0.62; text(k, w, w.L - 1.6 if w.d[0] * w.n[1] - w.d[1] * w.n[0] < 0 else 1.6, 0.012, 27.5, h, 'EESTI RAHVA', LETTER); text(k, w, w.L - 1.6 if w.d[0] * w.n[1] - w.d[1] * w.n[0] < 0 else 1.6, 0.012, 26.55, h, 'MUUSEUM', LETTER)
    text(k, w, w.L - 1.6 if w.d[0] * w.n[1] - w.d[1] * w.n[0] < 0 else 1.6, 0.012, 26.1, 0.22, 'ESTONIAN NATIONAL MUSEUM', LETTER)
    # the cloakroom's wall with its wide low opening, and on to the crossing hall
    c = room((-101, -4), (-56, -4), (0, 1), HIGH, holes=[(2.0, 13.0, FLOOR, 26.4)])
    for y, s in ((26.2, 'HURDA SAAL'), (25.78, 'GARDEROOB'), (25.36, 'WC'), ): text(k, c, 14.1, 0.012, y, 0.26, s, LETTER)
    text(k, c, 15.2, 0.012, 25.36, 0.26, 'LIFT', LETTER)
    cloakroom()
    for a, b, o in (((-56, -4), (-56, -14), (1, 0)), ((-56, -14), (-44, -14), (0, 1)), ((-44, 18), (-56, 18), (0, -1)), ((-56, 18), (-56, 5), (1, 0)), ((-73, 21), (-73, 24), (-1, 0))): room(a, b, o, HIGH)
    q = room((-73, 5), (-56, 5), (0, -1), HIGH); door(q, 4.0, sign=True); door(q, 11.0, 1.8, 2.3, OAK)
    door(c, 20.0, sign=True); door(c, 33.0, 1.8, 2.3, OAK)
    exhibition()
    # the court of glass in the south and the way past it to the evening outside
    patio()
    room((-97.5, 26), (-97.5, 37.5), (1, 0), HIGH)
    g = Line((-97.5, 37.5), (-90, 37.5), (0, -1)); panes(g, 0, g.L, FLOOR, HIGH, 1.5, ((0, 0x73806a), (0.13, 0x8b9478), (0.2, 0xd9b9a4), (0.45, 0xc3b4c6), (1, 0x8d9bbd))); wall(g.a, g.b, g.n, HIGH - 0.1)
    cube(); kassa(); library(); shop()
    # ---- the floor, polished concrete, and the mesh over it with its lights
    floor = unary_union([MAIN, CLOAK, box(-100, -4.4, -88, -3.9), LOBBY, box(-73.1, 5, -66, 21), box(-113.5, 20.9, -108.5, 25)])
    sheet(k, 'ermfloorlit', floor, 1.8, FLOOR, 0xffffff, 1)
    sheet(k, 'ermmeshlit', unary_union([MAIN, box(-73.1, 5, -66, 21), box(-113.5, 20.9, -108.5, 25)]), 2.56, HIGH, 0xffffff, -1)
    inside = MAIN.buffer(-0.75); i = 0
    for u in np.arange(-112.0, -44, 3.0):
        i += 1
        for v in np.arange(-13.0 + (1.6 if i % 2 else 0), 38, 3.2):
            if inside.contains(Point(u, v)): lamp(k, u, v, HIGH, 0.3, 1.0)
    for u, v, wx, wy in ((-104.5, -6, 2.6, 0.24), (-96.0, 2.4, 0.24, 2.6), (-86, 20.5, 2.6, 0.24), (-77.2, 12.8, 0.24, 2.6), (-66, 0.6, 2.6, 0.24), (-50, 6, 0.24, 2.6)):        # (the long white tubes)
        k.face('lamp', [(u - wx / 2, v - wy / 2, HIGH - 0.03), (u + wx / 2, v - wy / 2, HIGH - 0.03), (u + wx / 2, v + wy / 2, HIGH - 0.03), (u - wx / 2, v + wy / 2, HIGH - 0.03)], 0xeef3ff, (0, 0, -1), True); LAMPS.append((u, v, HIGH - 0.2, 1.0))
    # ---- spotlights on their rigs before the crossing hall
    for u in (-71.0, -67.6, -64.2, -60.8):
        for v in (-0.14, 0.14): k.bar('lit render', (u + v, -3.8, 30.6), (u + v, 4.8, 30.6), 0.05, 0.05, BLACK, 'az')
        for v in np.arange(-3.4, 4.8, 0.8): k.bar('lit render', (u - 0.14, v, 30.6), (u + 0.14, v + 0.4, 30.6), 0.03, 0.03, BLACK, 'az')
        for v in (-2.8, -1.0, 0.8, 2.6, 4.0): k.lathe('lit render', u + 0.14, v, [(0.1, 30.12), (0.13, 30.5)], BLACK, 6); k.face('lamp', [(u + 0.05, v - 0.09, 30.11), (u + 0.23, v - 0.09, 30.11), (u + 0.23, v + 0.09, 30.11), (u + 0.05, v + 0.09, 30.11)], 0xffe9c4, (0, 0, -1), True)
        for v in (-3.0, 3.8): k.bar('lit render', (u, v, 30.6), (u, v, HIGH), 0.03, 0.03, BLACK, 'az')
    # ---- the seats like pebbles, and what stands by the doors: the table under its cloth, a bust with flowers, a bin
    for q in ((-84.6, -2.9, 0.95, 0.62, 0.44, 0.2), (-82.6, -2.5, 0.72, 0.55, 0.42, 1.1), (-105.6, 13.8, 0.7, 0.55, 0.44, 0.3), (-103.4, 13.9, 1.15, 0.58, 0.46, 0.0), (-101.4, 13.9, 0.6, 0.5, 0.4, 0.8), (-75.0, 19.2, 0.95, 0.6, 0.44, 1.5), (-75.0, 16.4, 0.7, 0.55, 0.42, 1.2),
              (-52.8, -11.4, 1.2, 0.8, 0.5, 0.4), (-49.6, -12.2, 0.8, 0.6, 0.42, 0.0), (-53.4, 15.0, 1.1, 0.7, 0.46, 2.4), (-50.2, 16.0, 0.8, 0.62, 0.44, 0.2)): boulder(*q)
    k.lathe('lit render', -111.2, -2.6, [(0.52, FLOOR), (0.36, FLOOR + 0.35), (0.34, FLOOR + 0.8), (0.55, FLOOR + 1.08)], 0x5a4236, 12); post(-111.2, -2.6, 0.45, 0.45, FLOOR + 1.1)
    k.box('lit render', -113.4, -112.9, -5.4, -4.9, FLOOR, FLOOR + 1.3, 0xe6dfd2, 'bw'); post(-113.15, -5.15, 0.25, 0.25, FLOOR + 1.9)
    k.lathe('lit render', -113.12, -5.15, [(0.17, FLOOR + 1.3), (0.12, FLOOR + 1.42), (0.07, FLOOR + 1.5), (0.09, FLOOR + 1.58), (0.135, FLOOR + 1.72), (0.12, FLOOR + 1.85), (0.0, FLOOR + 1.92)], 0x5d5148, 9)
    k.box('lit render', -113.4, -113.05, -6.4, -6.05, FLOOR, FLOOR + 0.8, 0xe6dfd2, 'bw')
    for i in range(14): a, r = i * 2.4, 0.05 + 0.13 * rnd.random(); k.box('lit render', -113.22 + r * math.cos(a) - 0.035, -113.22 + r * math.cos(a) + 0.035, -6.22 + r * math.sin(a) - 0.035, -6.22 + r * math.sin(a) + 0.035, FLOOR + 0.98 + 0.16 * rnd.random(), FLOOR + 1.2, 0xe8c65a if i % 3 else 0x7f9b62, 'b')
    k.lathe('lit render', -92.6, 4.2, [(0.2, FLOOR), (0.2, FLOOR + 0.8), (0.0, FLOOR + 0.82)], 0xb7a68c, 10, cap=False); post(-92.6, 4.2, 0.19, 0.19, FLOOR + 0.8)


def glazing(l, step=1.7, rows=(3.1, 6.1)):
    """A wall of clear panes from floor to ceiling in thin dark frames; nobody drives through it."""
    k, n = kit('in'), max(1, round(l.L / step))
    for i in range(n): a, b = l.L * i / n, l.L * (i + 1) / n; kit('near').face('clear', [l.P(a, 0, FLOOR), l.P(b, 0, FLOOR), l.P(b, 0, HIGH), l.P(a, 0, HIGH)], 0x5a6f74, l.N)
    for i in range(n + 1): t = l.L * i / n; l.block(k, 'lit render', t - 0.035, t + 0.035, -0.16, 0.05, FLOOR, HIGH, BLACK, 'tb')
    for y in (FLOOR + 0.05, *[FLOOR + h for h in rows]): l.block(k, 'lit render', 0, l.L, -0.06, 0.05, y - 0.04, y + 0.04, BLACK, 'az')
    wall(l.a, l.b, l.n, HIGH - 0.1)


def patio():
    """The court of glass in the hall, open to the sky, with moss, pebbles and boulders in it (after photographs in the museum's own book of its house)."""
    k = kit('in'); u0, u1, v0, v1 = -90.0, -73.0, 24.0, 37.5
    glazing(Line((u0, v0), (u1, v0), (0, -1))); glazing(Line((u0, v1), (u0, v0), (-1, 0)))
    for a, b, o in (((u1, v0), (u1, v1), (-1, 0)), ((u0, v1), (u1, v1), (0, -1))):         # (pale concrete round it, a band of windows in the far wall)
        l = Line(a, b, o); n = round(l.L / 2.2)
        for i in range(n):
            for y0, y1 in ((FLOOR, 24.0), (24.0, 26.4), (26.4, 29.2), (29.2, HIGH)): l.rect(k, 'lit render', l.L * i / n, l.L * (i + 1) / n, y0, y1, 0xd9d8d2)
        if o[1]: panes(l, 1.2, l.L - 1.2, 25.2, 27.9, 1.6, ((0, 0x5f7f78), (0.35, 0x93b0a6), (1, 0xc9d8d6)), 0.02)
    sky = lambda u, v, y: mixed(0xdfe3f0, 0xf3d9cf, (v - v0) / (v1 - v0))
    for i in range(6): a, b = u0 + (u1 - u0) * i / 6, u0 + (u1 - u0) * (i + 1) / 6; k.face('lamp', [(a, v0 + 0.1, HIGH - 0.02), (b, v0 + 0.1, HIGH - 0.02), (b, v1, HIGH - 0.02), (a, v1, HIGH - 0.02)], sky, (0, 0, -1), True)
    for u in np.arange(u0 + 1.7, u1, 3.4):
        for v in (26.4, 30.6, 34.8): LAMPS.append((float(u), v, HIGH - 0.3, 7.0))
    n, m = 26, 20; H = lambda u, v: FLOOR + 0.05 + max(0.0, 0.5 * math.sin(u * 0.55 + 1.1) * math.sin(v * 0.62 + 0.4) + 0.12 * math.sin(u * 1.9 + v)) * min(1.0, (u - u0) / 1.5, (u1 - u) / 1.5, (v - v0) / 1.5, (v1 - v) / 1.5)
    MOSS, PEB = (0x74854f, 0x8a9558, 0x667a4c, 0x9aa066), (0xa9a49b, 0x9b968e, 0xb5b0a6)
    for i in range(n):
        for j in range(m):
            a, b, c, d = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n, v0 + (v1 - v0) * j / m, v0 + (v1 - v0) * (j + 1) / m; h = H((a + b) / 2, (c + d) / 2) - FLOOR; col = MOSS[(i * 5 + j * 3) % 4] if h > 0.12 else PEB[(i + j * 2) % 3]
            for q in ([(a, c), (b, c), (b, d)], [(a, c), (b, d), (a, d)]): k.face('lit render', [(*p, H(*p)) for p in q], col, (0, 0, 1))
    was = len(POSTS)
    for q in ((-86.4, 27.4, 1.25, 0.9, 1.2, 0.4), (-84.4, 26.6, 0.6, 0.5, 0.55, 1.2), (-79.0, 29.6, 1.6, 1.1, 1.4, 2.2), (-76.6, 27.2, 0.8, 0.6, 0.7, 0.2), (-83.2, 33.2, 1.0, 0.8, 0.95, 1.7)): boulder(*q, 0x8d877f)
    del POSTS[was:]                                                       # (nobody comes near them behind the glass)
    for i in range(70):                                                   # (long grass between the stones)
        u, v = u0 + 1.2 + (u1 - u0 - 2.4) * rnd.random(), v0 + 1.0 + (v1 - v0 - 2) * rnd.random(); y = H(u, v)
        for j in range(5): a = rnd.random() * 6.28; g = (u + 0.28 * math.cos(a), v + 0.28 * math.sin(a), y + 0.35 + 0.4 * rnd.random()); [k.face('lit render', [(u - 0.03 * math.sin(a), v + 0.03 * math.cos(a), y), (u + 0.03 * math.sin(a), v - 0.03 * math.cos(a), y), g], (0x8f9a5a, 0xb3a66a)[j % 2], (math.cos(a) * z, math.sin(a) * z, 0.4)) for z in (1, -1)]


def exhibition():
    """Behind the glass at the end of the way: the permanent exhibition's long hall, its great wall of golden brown cork in waves, and figures' glass
    cylinders standing in their light. Only to be looked at."""
    k = kit('in'); e = Line((-44, -14), (-44, 18), (-1, 0)); glazing(e, 2.4, (3.2, 6.2)); X = -14.0
    for a, b, n in (((-44, -14), (X, -14), (0, 1)), ((X, -14), (X, 18), (-1, 0))): l = Line(a, b, n); [l.rect(k, 'lit render', l.L * i / 9, l.L * (i + 1) / 9, y0, y1, 0xe8e4db) for i in range(9) for y0, y1 in ((FLOOR, 25.2), (25.2, 28.2), (28.2, HIGH))]
    floor = box(-44, -14, X, 18); sheet(k, 'ermfloorlit', floor, 2.6, FLOOR, 0xffffff, 1); sheet(k, 'ermmeshlit', floor, 2.56, HIGH, 0xffffff, -1)
    # the wave: ribs of cork one over the other, each following the line of its own height
    bulge = lambda u, h: 13.2 + 2.1 * math.sin(u * 0.24 + 0.5) * (1 - h) - 2.6 * h * math.sin(u * 0.16 + 1.0) + 1.2 * h; n, m = 22, 44; CORK = (0xb98a50, 0xc79a5c, 0xad7f49)
    for j in range(m):
        h0, h1 = j / m, (j + 1) / m; y0, y1 = FLOOR + 0.1 + (HIGH - FLOOR - 0.1) * h0, FLOOR + 0.1 + (HIGH - FLOOR - 0.1) * h1
        for i in range(n):
            a, b = -43.6 + (X + 43.6) * i / n, -43.6 + (X + 43.6) * (i + 1) / n; f = lambda u, h, o: bulge(u, h) - o; c = CORK[(j * 7) % 3]
            k.face('lit render', [(a, f(a, h0, 0.11), y0), (b, f(b, h0, 0.11), y0), (b, f(b, h1, 0.0), y1), (a, f(a, h1, 0.0), y1)], c, (0, -1, 0.35)); k.face('lit render', [(a, f(a, h0, 0.0), y0), (b, f(b, h0, 0.0), y0), (b, f(b, h0, 0.11), y0), (a, f(a, h0, 0.11), y0)], dim(c, 0.6), (0, -0.2, -1))
    for u in np.arange(-42, X, 3.2): LAMPS.append((float(u), 9.6, HIGH - 0.5, 2.6)); k.face('lamp', [(u - 0.7, 9.2, HIGH - 0.03), (u + 0.7, 9.2, HIGH - 0.03), (u + 0.7, 9.6, HIGH - 0.03), (u - 0.7, 9.6, HIGH - 0.03)], 0xeef0f4, (0, 0, -1), True)
    for u in np.arange(-41, X, 4.4): lamp(k, float(u), -9.0, HIGH, 0.3, 1.1); lamp(k, float(u) + 2.2, 0.5, HIGH, 0.3, 1.1)
    for i, (u, v) in enumerate(((-39.5, -5.6), (-35.6, 1.6), (-34.4, -7.6), (-30.2, -2.0), (-27.4, 5.4), (-25.0, -8.0), (-21.0, 0.0))):        # (a folk costume on a stand in each cylinder of glass)
        k.lathe('lit render', u, v, [(1.0, FLOOR), (1.0, FLOOR + 0.22), (0.0, FLOOR + 0.22)], 0xf2f0ea, 18); n_ = 14
        for q in range(n_): a, b = 6.2832 * q / n_, 6.2832 * (q + 1) / n_; kit('near').face('clear', [(u + 0.95 * math.cos(t), v + 0.95 * math.sin(t), y) for t, y in ((a, FLOOR + 0.22), (b, FLOOR + 0.22), (b, FLOOR + 3.0), (a, FLOOR + 3.0))], 0x5a6f74, (math.cos(a), math.sin(a), 0))
        k.lathe('lit render', u, v, [(0.98, FLOOR + 3.0), (0.98, FLOOR + 3.1), (0.0, FLOOR + 3.1)], BLACK, 18); LAMPS.append((u, v, FLOOR + 2.9, 1.3)); skirt, top = (0xa8433c, 0x3f5a78, 0x8c3b45, 0x4f6b4a)[i % 4], (0xf0ebe0, 0x2f3038)[i % 3 == 1]
        k.lathe('lit render', u, v, [(0.38, FLOOR + 0.4), (0.33, FLOOR + 0.8), (0.17, FLOOR + 1.28)], skirt, 14, cap=False); k.lathe('lit render', u, v, [(0.17, FLOOR + 1.28), (0.22, FLOOR + 1.5), (0.2, FLOOR + 1.66), (0.05, FLOOR + 1.74), (0.05, FLOOR + 1.84)], top, 12, cap=False); k.lathe('lit render', u, v, [(0.04, FLOOR + 0.22), (0.04, FLOOR + 0.42)], BLACK, 6, cap=False)


def cloakroom():
    """Behind the low opening: grey walls, slanted dark panels with glass in them, a glass rail."""
    k = kit('in'); C = 0xa7a8a3
    head, a, b, y = 26.4, -99.0, -88.0, -4.0
    k.face('lit render', [(a, -4, head), (b, -4, head), (b, -4.35, head), (a, -4.35, head)], WHITE, (0, 0, -1))
    for s, o in ((a, 1), (b, -1)): k.face('lit render', [(s, -4, FLOOR), (s, -4.35, FLOOR), (s, -4.35, head), (s, -4, head)], WHITE, (o, 0, 0))
    room((-100.5, -13.5), (-86, -13.5), (0, 1), LOWC, WHITE); room((-100.5, -13.5), (-100.5, -4.35), (1, 0), LOWC, C); room((-86, -13.5), (-86, -4.35), (-1, 0), LOWC, C)
    f = Line((-100.5, -4.35), (-86, -4.35), (0, -1)); f.rect(k, 'lit render', 0, f.L, head, LOWC, C); f.rect(k, 'lit render', 0, 1.5, FLOOR, head, C); f.rect(k, 'lit render', 12.5, f.L, FLOOR, head, C); wall(f.at(0), f.at(1.5), f.n, LOWC); wall(f.at(12.5), f.at(f.L), f.n, LOWC); wall(f.at(1.5), f.at(12.5), f.n, LOWC, head + 0.05)
    sheet(k, 'lit render', CLOAK, 2.0, LOWC, 0x8e8f8c, -1)
    l = Line((-100.5, -13.5), (-86, -13.5), (0, 1))
    for t in (3.0, 6.4, 9.8):                                            # (the slanted dark frames)
        q = lambda x, z, o: l.P(t + x + 0.34 * (z - 23.4) / 2.6, o, z)
        k.face('lit render', [q(0, 23.4, 0.03), q(0.95, 23.4, 0.03), q(0.95, 26.0, 0.03), q(0, 26.0, 0.03)], 0x232327, l.N); k.face('lamp', [q(0.2, 23.7, 0.04), q(0.75, 23.7, 0.04), q(0.75, 25.7, 0.04), q(0.2, 25.7, 0.04)], lambda u, v, y: mixed(0x57575c, 0x8c8a88, (y - 23.7) / 2), l.N, True)
    for u, v in ((-98, -6.4), (-94.4, -6.4), (-90.8, -6.4), (-87.6, -6.4), (-98, -10.4), (-94.4, -10.4), (-90.8, -10.4)): lamp(k, u, v, LOWC, 0.12, 0.62, 0.7)
    g = Line((-88.6, -13.4), (-88.6, -9.4), (-1, 0)); g.block(k, 'lit render', 0, g.L, -0.03, 0.03, FLOOR + 1.02, FLOOR + 1.07, 0x9aa0a2); kit('near').face('clear', [g.P(0, 0, FLOOR), g.P(g.L, 0, FLOOR), g.P(g.L, 0, FLOOR + 1.0), g.P(0, 0, FLOOR + 1.0)], 0x5a6f74, g.N); post(-88.6, -11.4, 0.04, 2.0, FLOOR + 1.05)
    k.face('lit render', [(-98.6, -5.0, FLOOR + 0.012), (-90.6, -5.0, FLOOR + 0.012), (-90.6, -6.5, FLOOR + 0.012), (-98.6, -6.5, FLOOR + 0.012)], 0x3d3a37, (0, 0, 1))


def cube():
    """The white cube right of the doors: the house's plan in dark glass on it, the stairs up its side, a high dark window."""
    k = kit('in'); room((-108.5, 15), (-108.5, 21), (-1, 0), HIGH); l = room((-108.5, 15), (-97.5, 15), (0, -1), HIGH); door(l, 9.6 if l.d[0] > 0 else 0.4, sign=True)
    for j, y in enumerate(np.arange(24.5, 26.0, 0.17)):                 # (the plan: strips of dark glass of all lengths)
        x = 2.2 + 1.6 * abs(math.sin(j * 1.7))
        while x < 8.8 - 1.2 * abs(math.cos(j * 2.1)):
            w = 0.3 + 1.7 * rnd.random()
            if rnd.random() < 0.74: l.rect(k, 'lit render', x, min(x + w, 9.1), y, y + 0.13, mixed(0x35353b, 0x77736f, rnd.random() ** 2), 0.02)
            x += w + 0.07
    e = room((-97.5, 15), (-97.5, 26), (1, 0), HIGH); e.rect(k, 'lit render', 2.3, 5.1, 27.6, 30.8, BLACK, 0.02); e.rect(k, 'lamp', 2.45, 4.95, 27.75, 30.65, lambda u, v, y: mixed(0x2c2c31, 0x5a5047, (y - 27.75) / 2.9), 0.03, True)
    # the stairs, up along the cube to a landing with a door
    n, y0, v0, run, rise, s0, s1 = 24, FLOOR, 16.4, 0.31, 0.185, -97.5, -95.5
    for i in range(n):
        v, y = v0 + run * i, y0 + rise * (i + 1)
        k.face('lit render', [(s0, v, y), (s1, v, y), (s1, v + run, y), (s0, v + run, y)], 0xcfc6b8, (0, 0, 1)); k.face('lit render', [(s0, v, y - rise), (s1, v, y - rise), (s1, v, y), (s0, v, y)], 0x9d958a, (0, -1, 0))
    v1, y1 = v0 + run * n, y0 + rise * n
    k.face('lit render', [(s1, v0, y0), (s1, v1, y0), (s1, v1, y1), (s1, v0, y0 + 0.02)], 0xe5ddd0, (1, 0, 0))
    k.box('lit render', s0, s1, v1, 26.0, y1 - 0.16, y1, 0xcfc6b8, 'wns'); k.face('lit render', [(s1, v1, y0), (s1, 26, y0), (s1, 26, y1), (s1, v1, y1)], 0xe5ddd0, (1, 0, 0)); k.face('lit render', [(s0, 26, y0), (s1, 26, y0), (s1, 26, HIGH), (s0, 26, HIGH)], WHITE, (0, 1, 0)); k.face('lit render', [(s0, 26, y1), (s1, 26, y1), (s1, 26, HIGH), (s0, 26, HIGH)], WHITE, (0, -1, 0))
    k.face('lit render', [(s0 + 0.5, 25.98, y1), (s1 - 0.4, 25.98, y1), (s1 - 0.4, 25.98, y1 + 2.2), (s0 + 0.5, 25.98, y1 + 2.2)], 0x6f6a66, (0, -1, 0)); k.face('lit render', [(s1, 25.6, y1), (s1, 26, y1), (s1, 26, HIGH), (s1, 25.6, HIGH)], WHITE, (1, 0, 0))
    P = lambda i, h: (s1 - 0.03, v0 + run * i, y0 + rise * i + h)
    for i in range(0, n, 4): kit('near').face('clear', [P(i, 0.1), P(i + 4, 0.1), P(i + 4, 1.05), P(i, 1.05)], 0x5a6f74, (1, 0, 0))
    k.bar('lit wood', P(0, 1.08), P(n, 1.08), 0.05, 0.06, OAK); k.bar('lit wood', (s0 + 0.08, v0, y0 + 1.0), (s0 + 0.08, v1, y1 + 1.0), 0.05, 0.06, OAK); k.bar('lit wood', P(n, 1.08), (s1 - 0.03, 26.0, y1 + 1.08), 0.05, 0.06, OAK)
    post(-96.5, 21.2, 1.0, 4.8, y1)


def kassa():
    """The tickets' white cube in the middle, its desk in a wide pale green niche."""
    k = kit('in'); a, b, c, d = -91.0, -81.0, 5.0, 17.0; W = Line((a, c), (a, d), (-1, 0))
    t0, t1, y0, y1, deep_ = 1.2, 8.6, 24.15, 26.35, 2.3
    room((a, c), (a, d), (-1, 0), HIGH, holes=[(t0, t1, y0, y1)]); room((a, c), (b, c), (0, -1), HIGH); room((b, c), (b, d), (1, 0), HIGH); room((a, d), (b, d), (0, 1), HIGH)
    P = lambda t, o, y: W.P(t, -o, y)
    for i in range(4):
        p, q = t0 + (t1 - t0) * i / 4, t0 + (t1 - t0) * (i + 1) / 4
        k.face('lit render', [P(p, deep_, y0), P(q, deep_, y0), P(q, deep_, y1), P(p, deep_, y1)], MINT, W.N)
        for o0, o1 in ((0, 1.1), (1.1, deep_)): k.face('lit render', [P(p, o0, y1), P(q, o0, y1), P(q, o1, y1), P(p, o1, y1)], dim(MINT, 0.96), (0, 0, -1)); k.face('lit render', [P(p, o0, y0), P(q, o0, y0), P(q, o1, y0), P(p, o1, y0)], 0xefe9de, (0, 0, 1))
    for t, w in ((t0, W.E), (t1, W.W)): k.face('lit render', [P(t, 0, y0), P(t, deep_, y0), P(t, deep_, y1), P(t, 0, y1)], MINT, w)
    for t in (2.3, 4.0, 5.7, 7.4): LAMPS.append((*W.at(t, -0.9), y1 - 0.12, 0.42)); k.face('lamp', [P(t - 0.09, 0.8, y1 - 0.01), P(t + 0.09, 0.8, y1 - 0.01), P(t + 0.09, 0.98, y1 - 0.01), P(t - 0.09, 0.98, y1 - 0.01)], 0xfff1d8, (0, 0, -1), True)
    for t, w in ((2.0, 0.46), (3.7, 0.46), (5.4, 0.46), (7.3, 0.4)):      # (the tills, their screens to the desk)
        l = Line(W.at(t, -0.7), W.at(t + w, -0.7), (-1, 0)); l.block(k, 'lit render', 0, w, -0.03, 0.03, y0 + 0.14, y0 + 0.46, BLACK, ''); l.block(k, 'lit render', w / 2 - 0.03, w / 2 + 0.03, -0.03, 0.03, y0, y0 + 0.14, BLACK, 'tb')
    k.face('lit render', [P(3.6, deep_ - 0.05, 24.95), P(5.2, deep_ - 0.05, 24.95), P(5.2, deep_ - 0.05, 25.95), P(3.6, deep_ - 0.05, 25.95)], BLACK, W.N); k.face('lamp', [P(3.66, deep_ - 0.06, 25.0), P(5.14, deep_ - 0.06, 25.0), P(5.14, deep_ - 0.06, 25.9), P(3.66, deep_ - 0.06, 25.9)], lambda u, v, y: mixed(0x6f8fd0, 0xe0b9cf, (y - 25) / 0.9), W.N, True)
    back = W.d[0] * W.n[1] - W.d[1] * W.n[0] < 0; at = lambda t, words, h: t + (across(words, h) if back else 0)
    text(k, W, at(t0 + 0.1, 'KASSA INFO', 0.3), 0.012, 26.62, 0.3, 'KASSA INFO', 0x857d72)
    for i, words in enumerate(('KOGU MAJA', 'UURALI KAJA', 'KOHTUMISED', 'HURDA SAAL')):         # (small print over the desk: a heading and lines under it)
        t = t0 + 3.1 + 1.35 * i
        for j in range(5): W.rect(k, 'lit render', t, t + 0.35 + 0.6 * rnd.random() * (1 if j else 1.2), 27.35 - 0.13 * j, 27.35 - 0.13 * j + (0.075 if j == 0 else 0.045), 0x8f877b, 0.012)
    k.face('lit render', [(a - 2.0, 6.4, FLOOR + 0.012), (a - 0.7, 6.4, FLOOR + 0.012), (a - 0.7, 13.4, FLOOR + 0.012), (a - 2.0, 13.4, FLOOR + 0.012)], 0x6a635b, (0, 0, 1))


def library():
    """Behind tall panes across from the cube: wooden shelves two floors high."""
    k = kit('in'); l = Line((-73, 5), (-73, 21), (-1, 0)); near = kit('near'); n = 8
    for i in range(n): a, b = l.L * i / n, l.L * (i + 1) / n; near.face('clear', [l.P(a, 0, FLOOR), l.P(b, 0, FLOOR), l.P(b, 0, HIGH), l.P(a, 0, HIGH)], 0x5a6f74, l.N)
    for i in range(n + 1): t = l.L * i / n; l.block(k, 'lit render', t - 0.04, t + 0.04, -0.1, 0.06, FLOOR, HIGH, BLACK, 'tb')
    for y in (26.3, 29.2): l.block(k, 'lit render', 0, l.L, -0.06, 0.05, y - 0.04, y + 0.04, BLACK, 'az')
    wall(l.a, l.b, l.n, HIGH - 0.1); r = Line((-66, 5.04), (-66, 20.96), (-1, 0))
    for i in range(8): a, b = 1.99 * i, 1.99 * (i + 1); [r.rect(k, 'lit render', a, b, y0, y1, WHITE) for y0, y1 in ((FLOOR, 25), (25, 27.5), (27.5, 30), (30, HIGH))]
    shelves(r, 0.8, 15.2, 0.05, FLOOR, 26.4); shelves(r, 0.8, 15.2, 0.05, 27.2, 30.4); r.block(k, 'lit wood', 0, 15.92, 0, 1.7, 26.75, 26.95, OAK, 'iaz'); r.block(k, 'lit render', 0, 15.92, 1.64, 1.7, 27.9, 27.96, 0x9aa0a2, 'iaz')
    for v, o in ((5, 1), (21, -1)): [k.face('lit render', [(-73, v, y0), (-66, v, y0), (-66, v, y1), (-73, v, y1)], WHITE, (0, o, 0)) for y0, y1 in ((FLOOR, 26), (26, 29), (29, HIGH))]
    for v, r_ in ((9.0, 1.15), (16.2, 1.45)):                             # (its round tables, white tops on upright boards)
        k.lathe('lit render', -70.4, v, [(r_, FLOOR + 0.68), (r_, FLOOR + 0.74), (0.0, FLOOR + 0.745)], 0xf0ede6, 22); k.lathe('lit render', -70.4, v, [(0.0, FLOOR + 0.66), (r_, FLOOR + 0.68)], 0x8a8176, 22, cap=False)
        for q in range(9): a = 6.2832 * q / 9; k.bar('lit wood', (-70.4 + 0.45 * math.cos(a), v + 0.45 * math.sin(a), FLOOR + 0.34), (-70.4 + (r_ - 0.08) * math.cos(a), v + (r_ - 0.08) * math.sin(a), FLOOR + 0.34), 0.04, 0.68, OAK)
    for v in (7.2, 10.4, 13.6, 16.8, 19.4): lamp(k, -70.4, v, HIGH, 0.3, 1.0)


def shop():
    """Through the gap between the doors' wall and the cube: the museum's shop, wooden shelves in warm light."""
    k = kit('in'); l = Line((-113.5, 21), (-108.5, 21), (0, -1)); y1 = HIGH
    for i in range(3): a, b = l.L * i / 3, l.L * (i + 1) / 3; kit('near').face('clear', [l.P(a, 0, FLOOR), l.P(b, 0, FLOOR), l.P(b, 0, y1), l.P(a, 0, y1)], 0x5a6f74, l.N)
    for i in range(4): t = l.L * i / 3; l.block(k, 'lit render', t - 0.035, t + 0.035, -0.08, 0.05, FLOOR, y1, BLACK, 'tb')
    for y in (26.3, 29.2): l.block(k, 'lit render', 0, l.L, -0.06, 0.05, y - 0.04, y + 0.04, BLACK, 'az')
    wall(l.a, l.b, l.n, HIGH - 0.1); r = Line((-113.5, 25), (-108.5, 25), (0, -1))
    for a, b in ((0, 2.5), (2.5, 5)): [r.rect(k, 'lit render', a, b, y0, z1, WHITE) for y0, z1 in ((FLOOR, 25.5), (25.5, 28.5), (28.5, HIGH))]
    shelves(r, 0.2, 4.8, 0.05, FLOOR, 25.9, 0.5)
    for u, o in ((-113.5, 1), (-108.5, -1)): [k.face('lit render', [(u, 21, y0), (u, 25, y0), (u, 25, z1), (u, 21, z1)], WHITE, (o, 0, 0)) for y0, z1 in ((FLOOR, 26), (26, 29), (29, HIGH))]
    table(k, -111, 22.9, (1, 0), FLOOR, 2.2, 0.9, OAK); lamp(k, -112.2, 23, HIGH, 0.3, 1.0); lamp(k, -109.8, 23, HIGH, 0.3, 1.0)


# ---------------------------------------------------------------- the light inside (as delta.py's: the lamps, once off the walls round a corner, the evening through what is open)
LAMP, SKY = (1.0, 0.905, 0.765), (0.62, 0.6, 0.8)
def light(name, power):
    k = kit(name); is_lit = lambda f: not f.lit and (f.part.startswith('lit') or f.part.endswith('lit')); faces = [f for f in k.f if is_lit(f)]
    solid = [f for f in [*k.f, *(f for f in kit('shell').f if f.part not in ('ermfloor',))] if f.part not in ('clear', 'glass', 'lamp', 'glow')]
    verts, polys = [], []
    for f in solid: n = len(verts); verts += [Vector(p) for p in f.p]; polys.append(tuple(range(n, n + len(f.p))))
    tree = BVHTree.FromPolygons(verts, polys, epsilon=0.0); index = {id(f): i for i, f in enumerate(solid)}
    C, R2 = 11.0, 260; cell = {}
    for u, v, y, w in LAMPS: cell.setdefault((int(u // C), int(v // C)), []).append((Vector((u, y, v)), w))
    dirs = [(math.sqrt((i + 0.5) / 24) * math.cos(i * 2.399963), math.sqrt((i + 0.5) / 24) * math.sin(i * 2.399963), math.sqrt(1 - (i + 0.5) / 24)) for i in range(24)]
    corners = {}
    def key_of(p, n): return (*(round(q, 2) for q in p), *(round(q, 1) for q in n))
    for f in faces:
        n = Vector(f.n); mid = sum((Vector(p) for p in f.p), Vector()) / len(f.p)
        for p in f.p:
            to = mid - Vector(p); l = to.length
            corners.setdefault(key_of(p, f.n), []).append(Vector(p) + (to * (min(0.14, l * 0.3) / l) if l > 1e-6 else to) + n * 0.03)
    first = {}
    for key, P in corners.items():
        n = Vector(key[3:]).normalized(); s = 0.0
        for p in P[:2]:
            i, j = int(p.x // C), int(p.z // C)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for q, w in cell.get((i + a, j + b), ()):
                        d = q - p; r2 = d.length_squared
                        if r2 > R2: continue
                        d /= math.sqrt(r2); c = d.dot(n)
                        if c <= 0.02 or w * c / (r2 + 0.5) < 0.0006: continue
                        if tree.ray_cast(p, d, math.sqrt(r2) - 0.3)[3] is None: s += w * c * max(0.2, abs(d.y)) / (r2 + 0.5) / min(2, len(P))
        first[key] = tuple(s * 3.0 * q for q in LAMP)
    of = lambda f: [first[key_of(p, f.n)] for p in f.p]
    gave = [None] * len(solid)
    for f in faces: L = of(f); gave[index[id(f)]] = tuple(sum(l[c] for l in L) / len(L) * sum(q[c] for q in f.c) / len(f.c) * (0.3 if f.part == 'ermmeshlit' else 0.6 if f.part == 'ermfloorlit' else 1) for c in range(3))
    done = {}
    for key, P in corners.items():
        n = Vector(key[3:]).normalized(); t = n.orthogonal().normalized(); b = n.cross(t); s = [0.0, 0.0, 0.0]; p = P[0]
        for d in dirs:
            h = tree.ray_cast(p, t * d[0] + b * d[1] + n * d[2], 45); g = SKY if h[3] is None else gave[h[2]] or (0.06, 0.055, 0.05)
            for c in range(3): s[c] += g[c]
        done[key] = tuple(first[key][c] + 1.3 * s[c] / len(dirs) + 0.03 for c in range(3))
    for f in faces:
        z = power * (0.75 if f.part == 'ermmeshlit' else 1); c = []
        for p, col in zip(f.p, f.c): L = done[key_of(p, f.n)]; c.append(tuple(min(1.0, 1 - math.exp(-a * z * q * 1.25) if a * z * q > 0.55 else a * z * q * 0.95) for a, q in zip(col, L)))
        f.c = c
    v = sorted(sum(q) / 3 for f in faces for q in f.c); print('light', name, len(corners), 'corners', len(LAMPS), 'lamps; a tenth, half, nine tenths:', *(round(v[int(len(v) * q)], 2) for q in (0.1, 0.5, 0.9)), flush=True)


def far():
    """What stands for the lit hall from afar: one warm sheet in the inner doors."""
    k = kit('far'); l = Line((-113.6, 0.05), (-113.6, 6.7), (-1, 0))
    for y0, y1, c0, c1 in ((FLOOR, 24.4, 0xa08a68, 0xbfa67d), (24.4, 25.6, 0xbfa67d, 0xa98f69), (25.6, HEAD, 0xa98f69, 0x5b4a38)):
        for a, b in ((0, 2.2), (2.2, 4.4), (4.4, l.L)): l.rect(k, 'lit render', a, b, y0, y1, lambda u, v, y, y1=y1, c0=c0, c1=c1: c1 if y > y1 - 0.01 else c0)
    kit('far').face('lit render', [(-119.2, 0.05, FLOOR + 0.02), (-113.6, 0.05, FLOOR + 0.02), (-113.6, 6.7, FLOOR + 0.02), (-118.7, 6.7, FLOOR + 0.02)], 0x6b5d4a, (0, 0, 1))


def plan():
    P = lambda g: [[round(p[0], 2), round(p[1], 2)] for p in g.exterior.coords[:-1]]
    floor = unary_union([MAIN.buffer(0.02), CLOAK, box(-100, -4.5, -88, -3.9), LOBBY.buffer(0.02), box(-91, 5, -81, 17), box(-108.5, 15, -97.5, 26)]).simplify(0.05)
    assert floor.geom_type == 'Polygon'
    d = dict(ceil=[37.07, S0, 0.181], floor=FLOOR, high=HIGH - 0.15, knife=round(KNIFE, 2), sn=SN, fore=dict(p=P(FORE), **{k: G[k] for k in ('s0', 'v0', 'step', 'ns', 'nv', 'h')}),
             hall=P(floor), low=[[*P(LOBBY.buffer(0.3))], HEAD + 0.1, P(CLOAK), LOWC - 0.1], walls=WALLS, posts=POSTS, s=S)
    with open(os.path.join(ROOT, 'src', 'world', 'tartu', 'ermplan.json'), 'w') as fh: fh.write(json.dumps(d, separators=(',', ':')) + '\n')
    print('plan:', len(WALLS), 'walls', len(POSTS), 'posts')


if __name__ == '__main__':
    import time
    t0 = time.time(); path = next((a for a in sys.argv[1:] if a.endswith('.json')), None); heights(path)
    funnel(); ceiling(); front(); forecourt(); outside(json.load(open(path)) if path else None); hall(); far(); print('shapes', round(time.time() - t0, 1), 's', flush=True)
    light('in', 1.3); print('lit', round(time.time() - t0, 1), 's', flush=True)
    kit('out').shade(0.9, 10, 0.5)
    for k in K.values():
        for f in k.f: f.p = [(p[0] - S, p[1], p[2]) for p in f.p]
    parts.OUT = os.path.join(ROOT, 'public', 'data', 'tartu', 'bake')
    write('erm', {n: K[n] for n in ('shell', 'far', 'out', 'glow')}); write('ermin', {n: K[n] for n in ('near', 'in')}); plan()
