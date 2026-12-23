"""Tallinn's old town wall and its towers (Martin, 22 Dec 2026: "go over all the POI points and all what has been created by
hand previously", "house fronts, real color, texture, 3d depth"). The wall was OpenStreetMap's lines at 11 m everywhere
(src/world/tln/citywalls.js), the bastions' retaining walls and the parapets of Toompea's viewpoints with them; its towers were
the map's houses, painted as blocks of flats or sheet-metal halls.

    /tmp/bv/bin/python tools/tln/blender/citywall.py [area ...]       # an area's file and its line in remaster.json, some 5 s each

- Heights: the Land Board's low laser flight of 2023, read every 3 m along each line. WALLS says for each piece of marks.json what
  stands there: 'bare' a free wall with a course of slabs on top, 'walk' a wall whose timber walk stands under a roof of tiles
  (the height is the ridge's), 'par' a wall that holds up the higher ground on one side, so much over it. A piece not named is
  a tower's own round, or in a house of the castle: it stops a car as ever and is not drawn.
- What they look like: street photographs and the Land Board's and the city's slanted air photos (for the eye only, nothing of
  them is here): coursed limestone rubble; blind pointed arches at the foot of the town's side; a stone ring and small square
  openings under the eaves of a tower; steep cones of red tiles.
- Towers stand on the map houses' own outlines and heights (`mapdata.house`), which stop a car as before; TOWERS with `over` stand
  round a part of a bigger house, which stays.
"""
import json
import math
import os
import random
import sys

import numpy as np
from shapely.geometry import LineString, MultiPoint, Polygon

import mapdata as M
from parts import ROOT, Face, Kit, dim, mixed, normal_of, opening, soft, window
from place import Place

PIECES = json.load(open(os.path.join(ROOT, 'public', 'data', 'tln', 'marks.json')))['walls']
STONE, STONE2, STONE3, OCHRE = 0xb9ae9b, 0xa59b8a, 0xc6bca9, 0xb39c7a
CAP, HOLE, TILE, WOOD, OLDWOOD, IRON = 0xa9a295, 0x2b2932, 0xb25b41, 0x6a5646, 0x57483c, 0x34313f
TOWN, GARDEN = (-5700.0, 2750.0), (-5850.0, 3130.0)            # which side is the town's: the walls', and the one on the hill by the Danish King's Garden

# a piece of marks.json: what stands there, how high; arches: (every so many metres, how wide, how high) along the town's side
A_GARDEN, A_STREET, A_LOW, A_FEW = (3.5, 2.5, 2.5), (5.2, 2.7, 3.6), (5.0, 1.7, 2.0), (8.5, 2.0, 3.0)
WALLS = {
    22: ('walk', 12.0, A_FEW), 64: ('walk', 12.0), 65: ('walk', 12.0), 52: ('walk', 12.0), 66: ('bare', 11.5, A_LOW), 67: ('bare', 10.0),
    68: ('bare', 11.0), 15: ('bare', 9.4, A_LOW), 69: ('bare', 9.2), 70: ('bare', 9.2, A_LOW), 18: ('bare', 9.0, A_LOW), 71: ('bare', 8.7, A_LOW),
    57: ('par', 0.4), 73: ('bare', 7.5), 74: ('bare', 11.0), 75: ('bare', 12.0), 76: ('bare', 12.0), 77: ('bare', 11.8), 49: ('walk', 15.0, A_STREET), 78: ('walk', 15.0, A_STREET),
    14: ('walk', 12.0, A_GARDEN), 24: ('walk', 11.0, A_GARDEN), 32: ('walk', 13.0, A_GARDEN), 17: ('walk', 10.5), 38: ('bare', 5.0), 54: ('bare', 4.0), 79: ('bare', 7.0), 80: ('bare', 3.0), 81: ('bare', 3.0), 53: ('bare', 4.0),
    0: ('par', 1.1), 5: ('par', 1.1), 62: ('bare', 3.5), 16: ('bare', 5.0), 33: ('par', 1.4), 13: ('par', 0.6), 6: ('par', 1.1), 61: ('par', 1.1), 59: ('par', 1.0), 60: ('par', 1.0),
    34: ('bare', 6.4), 36: ('par', 1.0), 7: ('par', 0.4), 10: ('par', 0.5), 11: ('par', 0.6), 55: ('par', 0.4), 56: ('bare', 5.8), 63: ('bare', 11.6),
}
# a tower: the map house it is, its middle, its eaves and its point (EH2000, off the same laser); side: a square one's corners
TOWERS = {
    'nunna': (1688, -5882.5, 2721.0, 39.6, 49.9), 'sauna': (1687, -5883.3, 2685.7, 34.0, 36.9), 'kuldjala': (1572, -5872.1, 2640.2, 39.0, 48.9),
    'koismae': (1500, -5830.7, 2575.9, 38.3, 51.6), 'plate': (1528, -5742.2, 2536.4, 39.0, 50.3), 'eppingi': (1501, -5705.9, 2499.7, 38.2, 48.5), 'grusbeke': (1487, -5670.4, 2461.4, 37.2, 45.7),
    'wulfardi': (1467, -5634.1, 2418.9, 36.2, 51.0), 'stolting': (1289, -5475.5, 2398.5, 37.0, 46.8), 'hinke': (1055, -5492.0, 2467.3, 31.6, 36.8), 'bremen': (469, -5497.3, 2704.6, 24.2, 27.4),
    'munkadetagune': (578, -5466.0, 2808.1, 27.7, 38.7), 'hellemann': (493, -5452.7, 2913.2, 28.0, 37.2), 'pikkjalg': (2074, -5855.6, 2895.4, 38.6, 47.5),
    'tallitorn': (3837, -5966.6, 3123.2, 53.9, 60.3), 'neitsitorn': (3491, -5958.1, 3175.6, 54.3, 64.5), 'lyhikejalg': (3461, -5948.7, 3077.8, 53.7, 65.0),
}
WAY = 1.75                                                                                  # half the way through the tower at Pikk jalg
OVER = {'koismae': 5.95, 'stolting': 5.0, 'bremen': 5.35}                                   # (round a part of a bigger house: how wide)
SQUARE = {
    'sauna': [(-1.2, -3.6), (2.4, -2.6), (1.4, 3.1), (-2.1, 3.2)], 'pikkjalg': [(1.8, -6.5), (6.5, .2), (-.4, 6.7), (-6.6, -.9)], 'neitsitorn': [(1.6, -8.2), (8.3, -.3), (0, 7.6), (-8.5, .5)],
    'lyhikejalg': [(-3.3, -6.1), (5.5, -3.5), (4.4, 7.7), (-4.0, 4.0)], 'tallitorn': None}
AREAS = {
    'muur-nunna': ((-5866, 2655), 16.0, [22, 64, 65, 66, 67], ['nunna', 'sauna', 'kuldjala']),
    'muur-labor': ((-5750, 2520), 14.0, [68, 15, 69, 70, 18], ['koismae', 'plate', 'eppingi', 'grusbeke']),
    'muur-rand': ((-5550, 2400), 12.0, [71, 57, 73], ['wulfardi', 'stolting', 'hinke']),
    'muur-vene': ((-5485, 2705), 8.0, [74, 75, 76, 77], ['bremen']),
    'muur-viru': ((-5452, 2905), 6.0, [49, 78], ['munkadetagune', 'hellemann']),
    'muur-taani': ((-5940, 3160), 38.0, [14, 24, 32, 17, 38, 54, 79, 80, 81, 53], ['tallitorn', 'neitsitorn', 'lyhikejalg']),
    'muur-pikkjalg': ((-5920, 2880), 30.0, [0, 5, 62, 16, 33, 13], ['pikkjalg']),
    'muur-patkuli': ((-6085, 2900), 40.0, [6, 61], []),
    'muur-loss': ((-6215, 3110), 35.0, [34, 36, 59, 60, 10, 11], []),
    'muur-hirve': ((-6160, 3330), 25.0, [7], []),
    'muur-skoone': ((-5645, 2310), 10.0, [55], []),
    'muur-uus': ((-5385, 2550), 6.0, [56], []),
    'muur-harju': ((-5745, 3218), 12.0, [63], []),
}

# ---------------------------------------------------------------- stone
def value(x, y, seed):
    """Smooth noise 0..1 at a metre's scale."""
    def h(i, j): return ((math.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453) % 1.0)
    i, j = math.floor(x), math.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def stone(s, y, h, seed, up=99.0):
    """The limestone s metres along a wall and h over the ground: patches greyer, paler, ochre; dark with damp at its foot and where
    rain comes down from the top."""
    a, b = value(s / 5.3, y / 3.1, seed), value(s / 2.1 + 40, y / 1.7, seed + 3)
    c = mixed(STONE2, STONE, min(1, a * 1.6)) if a < 0.62 else mixed(STONE, STONE3, (a - 0.62) * 2.6)
    if b > 0.72: c = mixed(c, OCHRE, (b - 0.72) * 1.9)
    return dim(c, (0.74 + 0.26 * min(1, max(0.0, h) / 1.1) ** 0.7) * (0.86 + 0.14 * min(1, max(0.0, up) / 0.8)))


class Stones:
    """Faces with their place in the stones' picture given (metres along the wall, height), so a round wall's courses run on."""
    def __init__(self, k, o): self.k, self.o = k, o

    def quad(self, pts, cols, uv, out, nor=None, part='rubble'):
        """pts [(x, z, y)] of the map; out (x, z, y) the way it looks; nor: a normal a corner."""
        k, (ox, oz) = self.k, self.o
        p = [(a - ox, c - k.y0, b - oz) for a, b, c in pts]; n = normal_of(p)
        if n == (0.0, 0.0, 0.0): return
        m = [(q[0], q[2], q[1]) for q in nor] if nor else None; c = [soft(q) for q in cols]
        if n[0] * out[0] + n[1] * out[2] + n[2] * out[1] < 0:
            p.reverse(); c.reverse(); uv = uv[::-1]; n = tuple(-x for x in n)
            if m: m.reverse()
        k.f.append(Face(part, p, c, n, m, uv=uv))


# ---------------------------------------------------------------- the wall between the towers
DEEP = .48


class Line:
    """A piece of the wall: P(s, v, y) of a place s metres along it and v across (v > 0: the town's side)."""
    def __init__(self, pts, town):
        self.L = LineString(pts); self.len = self.L.length; m = self.L.interpolate(0.5, normalized=True); a, b = self.L.interpolate(max(0, self.len / 2 - .5)), self.L.interpolate(self.len / 2 + .5)
        n = (-(b.y - a.y), b.x - a.x); self.sg = 1 if n[0] * (town[0] - m.x) + n[1] * (town[1] - m.y) > 0 else -1
        self.cuts = [self.L.project(type(m)(*q)) for q in pts[1:-1]]

    def n(self, s):
        e = min(0.7, self.len / 3); a, b = self.L.interpolate(max(0, s - e)), self.L.interpolate(min(self.len, s + e)); dx, dz = b.x - a.x, b.y - a.y; l = math.hypot(dx, dz) or 1
        return (-dz / l * self.sg, dx / l * self.sg)

    def P(self, s, v, y):
        if s < 0 or s > self.len:
            e = min(max(s, 0), self.len); q = self.L.interpolate(e); n = self.n(e); t = (n[1] * self.sg, -n[0] * self.sg); return (q.x + n[0] * v + t[0] * (s - e), q.y + n[1] * v + t[1] * (s - e), y)
        q, n = self.L.interpolate(s), self.n(s); return (q.x + n[0] * v, q.y + n[1] * v, y)

    def ground(self, s, v): p = self.P(s, v, 0); return float(M.ground(p[0], p[1]))

    def steps(self, d, s0=0.0, s1=None):
        """Places some d metres apart, the line's own corners among them."""
        s1 = self.len if s1 is None else s1; K = [s0, *[c for c in self.cuts if s0 + .3 < c < s1 - .3], s1]; out = [s0]
        for a, b in zip(K, K[1:]):
            n = max(1, round((b - a) / d)); out += [a + (b - a) * (i + 1) / n for i in range(n)]
        return out


def pointed(w, h):
    """Half a pointed arch's outline from its spring to its point: (across from the middle, height)."""
    r = w * 0.92; hs = h - math.sqrt(r * r - (r - w / 2) ** 2); m = math.acos((r - w / 2) / r)
    return hs, [(-w / 2 + r - r * math.cos(m * i / 5), hs + r * math.sin(m * i / 5)) for i in range(6)]


def skin(S, W, side, half, top, seed, arches=None, holes=(), s0=0.0, s1=None, d=2.6):
    """One face of the wall, from under the ground up to top(s); arches [(s, w, h)] let into its foot, half a metre deep; holes
    [(s, w, over the ground, h)]: slits, a hand deep."""
    v = side * half; out3 = lambda s: (*(q * side for q in W.n(s)), 0.0)
    def strip(a, b, ya=None, yb=None):                     # from a to b, from the foot (or ya, yb) to the top
        g = [W.ground(s, side * (half + .25)) for s in (a, b)]; lo = [g[0] - .7, g[1] - .7] if ya is None else [ya, yb]; T = [top(a), top(b)]
        cut = [0.0, *([min(.9, .9 / max(1.6, T[0] - g[0]))] if ya is None else []), .55, max(.6, 1 - .6 / max(2.0, T[0] - lo[0])), 1.0]
        for u, w in zip(cut, cut[1:]):
            Y = [lo[0] + (T[0] - lo[0]) * u, lo[1] + (T[1] - lo[1]) * u, lo[1] + (T[1] - lo[1]) * w, lo[0] + (T[0] - lo[0]) * w]; q = [(a, Y[0], g[0], T[0]), (b, Y[1], g[1], T[1]), (b, Y[2], g[1], T[1]), (a, Y[3], g[0], T[0])]
            S.quad([W.P(s, v, y) for s, y, _, _ in q], [stone(s, y, y - gy, seed, t - y) for s, y, gy, t in q], [(s, y) for s, y, _, _ in q], out3((a + b) / 2))
    s1 = W.len if s1 is None else s1; at = s0
    for c, w, h in sorted(arches or []):
        if c - w / 2 < at + .3 or c + w / 2 > s1 - .3: continue
        ss = W.steps(d, at, c - w / 2)
        for a, b in zip(ss, ss[1:]): strip(a, b)
        g = W.ground(c, side * (half + .4)); hs, H = pointed(w, h); O = [(c + x, g + y) for x, y in H] + [(c - x, g + y) for x, y in H[-2::-1]]
        for (a, ya), (b, yb) in zip(O, O[1:]):
            strip(a, b, ya, yb)
            i = [(a, v, ya), (b, v, yb), (b, v - side * DEEP, yb), (a, v - side * DEEP, ya)]; m = ((a + b) / 2 - c, (ya + yb) / 2 - g - hs * .6); t = W.P(c + 1, 0, 0), W.P(c, 0, 0); e = (t[0][0] - t[1][0], t[0][1] - t[1][1])
            S.quad([W.P(*q) for q in i], [dim(STONE3, .92)] * 2 + [dim(STONE2, .66)] * 2, [(q[1], q[2] + q[0]) for q in i], (-e[0] * m[0], -e[1] * m[0], -m[1]))
            S.quad([W.P(a, v - side * DEEP, g - .7), W.P(b, v - side * DEEP, g - .7), W.P(b, v - side * DEEP, yb), W.P(a, v - side * DEEP, ya)], [dim(STONE2, .72)] * 2 + [dim(STONE2, .84)] * 2, [(a, g - .7), (b, g - .7), (b, yb), (a, ya)], out3(c))
        for s, e in ((c - w / 2, 1), (c + w / 2, -1)):
            t = W.P(c + 1, 0, 0), W.P(c, 0, 0); S.quad([W.P(s, v, g - .7), W.P(s, v - side * DEEP, g - .7), W.P(s, v - side * DEEP, g + hs), W.P(s, v, g + hs)], [dim(STONE, .8), dim(STONE2, .68), dim(STONE2, .68), dim(STONE3, .9)],
                [(v, g - .7), (v - side * DEEP, g - .7), (v - side * DEEP, g + hs), (v, g + hs)], ((t[0][0] - t[1][0]) * e, (t[0][1] - t[1][1]) * e, 0))
        at = c + w / 2
    ss = W.steps(d, at, s1)
    for a, b in zip(ss, ss[1:]): strip(a, b)
    for s, w, up, h in holes:                              # (a slit: its dark standing a finger proud of the stones, a pale stone over it)
        g = W.ground(s, side * (half + .25)); y = g + up; q = [(s - w / 2, y), (s + w / 2, y), (s + w / 2, y + h), (s - w / 2, y + h)]
        S.quad([W.P(a, v + side * .02, b) for a, b in q], [HOLE] * 4, [(0, 0), (.1, 0), (.1, .1), (0, .1)], out3(s), part='plaster')
        q = [(s - w / 2 - .14, y + h), (s + w / 2 + .14, y + h), (s + w / 2 + .14, y + h + .17), (s - w / 2 - .14, y + h + .17)]
        S.quad([W.P(a, v + side * .03, b) for a, b in q], [STONE3] * 4, [(a, b) for a, b in q], out3(s), part='stone')


def ends(S, W, half, top, seed, which=(0, 1)):
    for i in which:
        s = W.len * i; g = W.ground(s, 0); a, b = W.P(0, 0, 0), W.P(min(1, W.len), 0, 0); l = math.hypot(b[0] - a[0], b[1] - a[1]); e = ((b[0] - a[0]) / l, (b[1] - a[1]) / l) if not i else W.n(s) and (-W.n(s)[1] * -W.sg, W.n(s)[0] * -W.sg)
        q = [(-half, g - .7), (half, g - .7), (half, top(s)), (-half, top(s))]
        S.quad([W.P(s, v, y) for v, y in q], [stone(v, y, y - g, seed) for v, y in q], q, (*((e[0], e[1]) if i else (-e[0], -e[1])), 0))


def cap(S, W, half, top, over=.09, th=.16):
    """The course of slabs a bare wall ends in."""
    ss = W.steps(2.6)
    for a, b in zip(ss, ss[1:]):
        for sd in (-1, 1):
            v = sd * (half + over); S.quad([W.P(a, v, top(a)), W.P(b, v, top(b)), W.P(b, v, top(b) + th), W.P(a, v, top(a) + th)], [dim(CAP, .86)] * 4, [(a, 0), (b, 0), (b, th), (a, th)], (*(q * sd for q in W.n((a + b) / 2)), 0), part='stone')
            S.quad([W.P(a, v, top(a)), W.P(b, v, top(b)), W.P(b, sd * half, top(b)), W.P(a, sd * half, top(a))], [dim(CAP, .5)] * 4, [(a, 0), (b, 0), (b, .1), (a, .1)], (0, 0, -1), part='stone')
        h = half + over; S.quad([W.P(a, -h, top(a) + th), W.P(b, -h, top(b) + th), W.P(b, h, top(b) + th), W.P(a, h, top(a) + th)], [CAP, dim(CAP, 1.06), CAP, dim(CAP, .94)], [(a, 0), (b, 0), (b, 2 * h), (a, 2 * h)], (0, 0, 1), part='stone')


def walk(S, W, half, floor, seed, s0=0.0, s1=None):
    """The covered walk on top: a breast wall towards the field with small openings, a timber gallery out over the town's side on
    brackets, its posts and rails, and a roof of tiles over both."""
    k, (ox, oz), n = S.k, S.o, W.n; s1 = W.len if s1 is None else s1; ss = W.steps(2.4, s0, s1); G = half + .78; U = lambda s, v, y: (lambda p: (p[0] - ox, p[1] - oz, p[2]))(W.P(s, v, y))
    field = lambda s: floor(s) + 1.95; ridge = lambda s: floor(s) + 3.0
    skin(S, W, -1, half, field, seed, None, [(s, .32, floor(s) + .75 - W.ground(s, -half - .25), .5) for s in ss[1:-1:2]] + [(s, .16, floor(s) * .5 + W.ground(s, -half - .25) * .5 - W.ground(s, -half - .25), .8) for s in ss[2:-1:4]], s0, s1)
    for a, b in zip(ss, ss[1:]):
        c = (*n((a + b) / 2), 0); neg = (-c[0], -c[1], 0)
        q = [(a, -half + .5, floor(a)), (b, -half + .5, floor(b)), (b, -half + .5, field(b)), (a, -half + .5, field(a))]; S.quad([W.P(*p) for p in q], [dim(STONE2, .6)] * 4, [(p[0], p[2]) for p in q], c)
        q = [(a, half, floor(a) - .02), (b, half, floor(b) - .02), (b, G, floor(b) - .02), (a, G, floor(a) - .02)]; S.quad([W.P(*p) for p in q], [dim(OLDWOOD, .55)] * 4, [(p[1], p[0]) for p in q], (0, 0, -1), part='boards')     # the gallery from under
        q = [(a, -half + .5, floor(a) + .05), (b, -half + .5, floor(b) + .05), (b, G, floor(b) + .05), (a, G, floor(a) + .05)]; S.quad([W.P(*p) for p in q], [dim(WOOD, .8)] * 4, [(p[1], p[0]) for p in q], (0, 0, 1), part='boards')
        q = [(a, G, floor(a) - .16), (b, G, floor(b) - .16), (b, G, floor(b) + .07), (a, G, floor(a) + .07)]; S.quad([W.P(*p) for p in q], [OLDWOOD] * 4, [(p[2], p[0]) for p in q], c, part='wood')
        for h0, h1 in ((.22, .4), (.52, .7), (.86, .98)):                                                                                                    # the rail's boards
            for sd, v in ((1, G + .02), (-1, G - .03)):
                q = [(a, v, floor(a) + h0), (b, v, floor(b) + h0), (b, v, floor(b) + h1), (a, v, floor(a) + h1)]; S.quad([W.P(*p) for p in q], [WOOD if sd > 0 else dim(WOOD, .6)] * 4, [(p[2], p[0]) for p in q], c if sd > 0 else neg, part='wood')
        for v0, v1, y0, y1, o in ((-half - .42, .12, field, ridge, neg), (G + .38, .12, field, ridge, c)):                                                     # the roof's two sides, and their under side
            q = [(a, v0, y0(a) - .12), (b, v0, y0(b) - .12), (b, v1, y1(b)), (a, v1, y1(a))]; l = math.hypot(v1 - v0, 1.1); w = value(a / 3, 1, seed) * .2 + .86
            S.quad([W.P(*p) for p in q], [dim(TILE, w * .92)] * 2 + [dim(TILE, w)] * 2, [(a, 0), (b, 0), (b, l), (a, l)], (o[0] * .6, o[1] * .6, 1), part='pantiles')
            S.quad([W.P(p[0], p[1], p[2] - .09) for p in q], [dim(OLDWOOD, .5)] * 4, [(a, 0), (b, 0), (b, l), (a, l)], (-o[0] * .6, -o[1] * .6, -1), part='boards')
            q = [(a, v0, y0(a) - .21), (b, v0, y0(b) - .21), (b, v0, y0(b) - .12), (a, v0, y0(a) - .12)]; S.quad([W.P(*p) for p in q], [dim(TILE, .7)] * 4, [(p[2], p[0]) for p in q], o, part='wood')
    for s in ss:
        k.bar('wood', U(s, G - .04, floor(s) - .15), U(s, G - .04, field(s) + .12), .15, .15, OLDWOOD, 'az')
        k.bar('wood', U(s, half - .05, floor(s) - .95), U(s, G - .05, floor(s) - .14), .14, .16, OLDWOOD, 'az')
        k.bar('wood', U(s, half - .02, floor(s) - .1), U(s, G + .1, floor(s) - .1), .16, .16, dim(OLDWOOD, .9), 'a')


def gate(S, kitseed):
    """The great pointed arch over Suur-Kloostri street between the Sauna and the Nunna tower, a small door each side of it, the walk
    going on over it. Its piers stand in the gap OpenStreetMap leaves for the street (`piers` of citywalls.js stop a car there)."""
    a, b = PIECES[65][-1], PIECES[64][0]; W = Line([a, b], TOWN); half = .95; g = W.ground(W.len / 2, 0); H = 12.0; floor = lambda s: g + H - 3.0
    w, h = W.len - 3.6, 7.4; c = W.len / 2; top = lambda s: floor(s)
    r = w * .72; m = math.acos((r - w / 2) / r); hs = h - r * math.sin(m); half_o = [(-w / 2 + r - r * math.cos(m * i / 8), hs + r * math.sin(m * i / 8)) for i in range(9)]
    O = [(c + x, g + y) for x, y in half_o] + [(c - x, g + y) for x, y in half_o[-2::-1]]
    for sd in (1, -1):
        v = sd * half; o3 = (*(q * sd for q in W.n(c)), 0)
        for s0, s1 in ((0.0, c - w / 2), (c + w / 2, W.len)):
            Y = [g - .7, g + .9, g + 4.5, top(0)]
            for y0, y1 in zip(Y, Y[1:]): q = [(s0, y0), (s1, y0), (s1, y1), (s0, y1)]; S.quad([W.P(s, v, y) for s, y in q], [stone(s, y, y - g, 5) for s, y in q], q, o3)
        for (s0, y0), (s1, y1) in zip(O, O[1:]):
            q = [(s0, y0), (s1, y1), (s1, top(0)), (s0, top(0))]; S.quad([W.P(s, v, y) for s, y in q], [stone(s, y, 3, 5, top(0) - y) for s, y in q], q, o3)
            n = lambda s, y: (lambda e: (s + (s - c) / e * .5, y + (y - g - hs * .5) / e * .5))(math.hypot(s - c, y - g - hs * .5)); q = [(s0, y0), (s1, y1), n(s1, y1), n(s0, y0)]          # the ring of dressed stones round it
            S.quad([W.P(s, v + sd * .03, y) for s, y in q], [STONE3, dim(STONE3, .9), STONE3, dim(STONE3, 1.04)], [(0, s) for s in (s0, s1, s1, s0)], o3, part='ashlar')
    e = (W.P(1, 0, 0)[0] - W.P(0, 0, 0)[0], W.P(1, 0, 0)[1] - W.P(0, 0, 0)[1])
    for (s0, y0), (s1, y1) in zip([(c - w / 2, g - .7), *O], [*O, (c + w / 2, g - .7)]):
        m = ((s0 + s1) / 2 - c, (y0 + y1) / 2 - g - hs * .5); S.quad([W.P(s0, -half, y0), W.P(s1, -half, y1), W.P(s1, half, y1), W.P(s0, half, y0)], [dim(STONE, .8), dim(STONE, .74), dim(STONE, .74), dim(STONE, .8)], [(-half, y0 + s0), (-half, y1 + s1), (half, y1 + s1), (half, y0 + s0)], (-e[0] * m[0], -e[1] * m[0], -m[1]))
    walk(S, W, half, floor, 5)


def cityWall(S, i):
    kind, H, *arch = WALLS[i]; pts = PIECES[i]; harju = i in (14, 24, 32, 17, 38, 54, 79, 80, 81, 53); W = Line(pts, GARDEN if harju else TOWN)
    if W.len < 1.2: return
    seed = i * 7 + 1; rnd = random.Random(i)
    if kind == 'par':                                                             # it holds up the higher side: so much over that ground
        half = .5; ss = W.steps(3.0); up = [max(W.ground(s, v) for v in (-1.3, 0, 1.3)) + H for s in ss]
        up = [sorted(up[max(0, j - 1):j + 2])[len(up[max(0, j - 1):j + 2]) // 2] for j in range(len(up))]; top = lambda s: float(np.interp(s, ss, up))
        for sd in (-1, 1): skin(S, W, sd, half, top, seed)
        cap(S, W, half, top, .06, .13); ends(S, W, half, top, seed); return
    half = .95; ss = W.steps(4.0); g = [W.ground(s, 0) for s in ss]; g = [float(np.mean(g[max(0, j - 2):j + 3])) for j in range(len(g))]       # (a wall's top runs evener than the ground)
    rough = 0 if kind == 'walk' else .22; base = lambda s: float(np.interp(s, ss, g)) + H
    if kind == 'walk':
        end = 17.0 if i == 17 else None                                           # (past the Maiden Tower the walk ends and the wall goes on as a ruin)
        floor = lambda s: base(s) - 3.0; e = end or W.len
        A = [(s, arch[0][1], arch[0][2]) for s in np.arange(arch[0][0] * .6, e - arch[0][1] * .6, arch[0][0])] if arch else None
        skin(S, W, 1, half, floor, seed, A, s0=0, s1=e); walk(S, W, half, floor, seed, 0, e); ends(S, W, half, floor, seed)
        if not end: return
        R = Line([W.L.interpolate(end + q * (W.len - end)).coords[0] for q in (0, .33, .66, 1)], GARDEN); top = lambda s: float(M.ground(*R.P(s, 0, 0)[:2])) + 8.6 - s * .12 + (value(s / 2.2, 3, 9) - .5) * 1.5
        for sd in (-1, 1): skin(S, R, sd, half, top, seed + 1, d=1.6)
        cap(S, R, half, top); ends(S, R, half, top, seed); return
    top = lambda s: base(s) + (value(s / 4.1, 2, seed) - .5) * rough
    A = [(s + rnd.uniform(-.3, .3), arch[0][1] * rnd.uniform(.9, 1.1), arch[0][2] * rnd.uniform(.9, 1.1)) for s in np.arange(arch[0][0] * .6, W.len - arch[0][1] * .6, arch[0][0])] if arch else None
    skin(S, W, 1, half, top, seed, A); skin(S, W, -1, half, top, seed + 1, None, [(s, .16, 3.4 + rnd.uniform(-.4, .4), .8) for s in np.arange(5, W.len - 2, 9.5)] if H > 8 else ())
    cap(S, W, half, top); ends(S, W, half, top, seed)


# ---------------------------------------------------------------- the towers
def outline(name):
    base, x, z, *_ = TOWERS[name]
    if name in OVER: r = OVER[name]; return (x, z), [(x + r * math.cos(a), z + r * math.sin(a)) for a in (2 * math.pi * i / 24 for i in range(24))]
    Q, _, _ = M.house(base, x, z, 25); P = Q.reshape(-1, 3); lo = P[P[:, 1] < P[:, 1].min() + .3]; h = MultiPoint(lo[:, [0, 2]]).convex_hull; c = h.centroid
    if name in SQUARE:
        C = [(c.x + a, c.y + b) for a, b in SQUARE[name]] if SQUARE[name] else list(h.minimum_rotated_rectangle.exterior.coords)[:4]
        return (c.x, c.y), C
    out = []
    for i in range(24):                                                            # (a horseshoe keeps its flat back)
        a = 2 * math.pi * i / 24; q = h.exterior.intersection(LineString([(c.x, c.y), (c.x + 20 * math.cos(a), c.y + 20 * math.sin(a))])); out.append((q.x, q.y) if q.geom_type == 'Point' else (c.x + math.cos(a), c.y + math.sin(a)))
    return (c.x, c.y), out


def grown(C, d):
    q = Polygon(C).buffer(d, join_style=2, mitre_limit=3) if d >= 0 else Polygon(C).buffer(d, join_style=2); q = list(q.exterior.coords)[:-1]
    out = []
    for x, z in C: out.append(min(q, key=lambda p: math.hypot(p[0] - x, p[1] - z)))
    return out


def tower(S, name, PL):
    base, x, z, E, top = TOWERS[name]; (cx, cz), C = outline(name); k, (ox, oz) = S.k, S.o; n = len(C); sq = n == 4; seed = sum(map(ord, name)); rnd = random.Random(seed)
    if name not in OVER: PL.house(base, x, z, STONE, hide=True, r=25, reach=14)
    if Polygon(C).exterior.is_ccw: C = C[::-1]
    if not sq: C = grown(C, .02)
    g = min(float(M.ground(px + (px - cx) * .08, pz + (pz - cz) * .08)) for px, pz in C); plaster = name in ('pikkjalg', 'lyhikejalg'); part = 'plaster' if plaster else 'rubble'
    foot = lambda y: 1 + (.055 if not sq else .02) * max(0, 1 - (y - g) / 5) ** 2                   # (a little battered at its foot)
    col = (lambda s, y: dim(0xc3beb6, (.78 + .22 * min(1, max(0, y - g) / 2)) * (.94 + .1 * value(s / 3, y / 4, seed)))) if plaster else (lambda s, y: stone(s, y, y - g, seed, E - y))
    ring = E - 2.4; run = 0.0; mouths = []
    for i in range(n):
        a, b = C[i], C[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1]); N = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
        if N[0] * ((a[0] + b[0]) / 2 - cx) + N[1] * ((a[1] + b[1]) / 2 - cz) < 0: N = (-N[0], -N[1])
        smooth = lambda p: (lambda q: (q[0] / math.hypot(*q), q[1] / math.hypot(*q), 0))((p[0] - cx, p[1] - cz))
        def P(t, y, out=0.0): f = foot(y); q = (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L); return (cx + (q[0] - cx) * f + N[0] * out, cz + (q[1] - cz) * f + N[1] * out, y)
        # its openings: (from, to, foot, top, how deep, what: a shutterless hole or a small window)
        H = []
        if sq:
            m = L / 2
            if name == 'neitsitorn':
                glazed = N[0] > .3 and N[1] < -.3
                if glazed: H = [(1.1, L - 1.1, g + 5.0, E - 1.9, .3, 'glass')]
                else: H = [(m + d - .3, m + d + .3, y, y + .75, .4, 'hole') for y, D in ((E - 1.5, (-3.2, 0, 3.2)), (E - 6.5, (-2.4, 2.4)), (E - 11, (0,))) for d in D]
            elif name == 'pikkjalg':
                H = [(m + d - .3, m + d + .3, y, y + 1.0, .25, 'pane') for y in (E - 2.2, E - 5.4, E - 8.0) for d in ((0,) if y > E - 3 else (-1.6, 1.6))]
                if abs(N[0] * -.6 + N[1] * .8) > .6: H.append((m - WAY, m + WAY, g - 1.0, float(M.ground(*[(p + q) / 2 + n for p, q, n in zip(a, b, N)])) + 4.1, 0, 'way'))
            elif name == 'lyhikejalg': H = [(m + d - .35, m + d + .35, y, y + 1.0, .25, 'pane') for y, D in ((E - 2.0, (-2.2, 2.2)), (E - 6.0, (0,)), (E - 10, (0,))) for d in D]
            elif name == 'tallitorn': H = [(m - .32, m + .32, E - 1.6, E - .75, .35, 'hole')]
            else: H = [(m - .4, m + .4, E - 1.75, E - .7, .4, 'hole'), *([(m - .4, m + .4, E - 6.2, E - 5.1, .4, 'hole')] if L > 5 else [])]
        elif L > .8:
            w = min(.62, L - .35) / 2; m = L / 2
            if (i + seed) % 3 == 0: H.append((m - w, m + w, E - 1.55, E - .75, .45, 'hole'))
            for j, y in enumerate((E - 6.2, E - 10.5, g + 4.2)):
                if y > g + 3 and (i * 5 + j * 7 + seed) % 11 == 0: H.append((m - .13, m + .13, y, y + 1.0, .35, 'hole'))
        ys = sorted({g - 1.0, g + .9, ring, E, *[y for h in H for y in h[2:4]], *[g + .9 + (ring - g - .9) * q for q in (.28, .55, .8)]}); ys = [y for j, y in enumerate(ys) if j == 0 or y - ys[j - 1] > .02]
        wide = [L * j / max(1, round(L / 2.6)) for j in range(max(1, round(L / 2.6)) + 1)]
        for y0, y1 in zip(ys, ys[1:]):
            ts = sorted({*wide, *[t for h in H if h[2] < (y0 + y1) / 2 < h[3] for t in h[:2]]}); ts = [t for j, t in enumerate(ts) if j == 0 or t - ts[j - 1] > .02]
            for t0, t1 in zip(ts, ts[1:]):
                if any(h[0] - .01 < (t0 + t1) / 2 < h[1] + .01 and h[2] < (y0 + y1) / 2 < h[3] for h in H): continue
                q = [(t0, y0), (t1, y0), (t1, y1), (t0, y1)]; pts = [P(t, y) for t, y in q]
                S.quad(pts, [col(run + t, y) for t, y in q], [(run + t, y) for t, y in q], (*N, 0), None if sq else [smooth(p) for p in pts], part)
        for t0, t1, y0, y1, D, what in H:
            if what == 'way':                                                                # the street goes through under this one: its arch, a rim of dressed stone round it
                O = [((t0 + t1) / 2 - WAY * math.cos(math.pi * q / 12), y1 - WAY + WAY * math.sin(math.pi * q / 12)) for q in range(13)]; mouths.append([P(t0, y0), *[P(*q) for q in O], P(t1, y0)])
                for q, v in zip(O, O[1:]):
                    S.quad([P(*q), P(*v), P(v[0], y1), P(q[0], y1)], [col(run + t, y) for t, y in (q, v, v, q)], [(run + t, y) for t, y in (q, v, (v[0], y1), (q[0], y1))], (*N, 0), part=part)
                for q, v in zip([(t0, y0), *O], [*O, (t1, y0)]):
                    e = lambda w: (lambda c: (w[0] + (w[0] - c[0]) * .16, w[1] + (w[1] - c[1]) * .16))(((t0 + t1) / 2, min(w[1], y1 - WAY))); S.quad([P(*q, .05), P(*v, .05), P(*e(v), .05), P(*e(q), .05)], [STONE3, dim(STONE3, .93), STONE3, dim(STONE3, .97)], [(0, q[0] + q[1]), (0, v[0] + v[1]), (.3, v[0] + v[1]), (.3, q[0] + q[1])], (*N, 0), part='ashlar')
                continue
            for q, o in (([(t0, y0), (t0, y1)], (b[0] - a[0], b[1] - a[1], 0)), ([(t1, y0), (t1, y1)], (a[0] - b[0], a[1] - b[1], 0)), ([(t0, y0), (t1, y0)], (0, 0, 1)), ([(t0, y1), (t1, y1)], (0, 0, -1))):
                S.quad([P(*q[0]), P(*q[1]), P(*q[1], -D), P(*q[0], -D)], [dim(STONE3 if not plaster else 0xc9c4bb, .85)] * 2 + [dim(STONE2, .55)] * 2, [(0, 0), (1, 0), (1, D), (0, D)], o, part=part)
            q = [(t0, y0), (t1, y0), (t1, y1), (t0, y1)]
            if what == 'glass':
                S.quad([P(t, y, -D) for t, y in q], [0x46525f, 0x46525f, 0x5d6b7a, 0x5d6b7a], q, (*N, 0), part='glass')
                m = lambda t, y: (lambda p: (p[0] - ox, p[1] - oz, p[2]))(P(t, y, -D + .06)); nx, ny = 5, 7
                for j in range(nx + 1): t = t0 + (t1 - t0) * j / nx; k.bar('wood', m(t, y0), m(t, y1), .13, .13, OLDWOOD, 'az')
                for j in range(ny + 1): y = y0 + (y1 - y0) * j / ny; k.bar('wood', m(t0, y), m(t1, y), .13, .13, OLDWOOD, 'az')
            elif what == 'pane':
                S.quad([P(t, y, -.14) for t, y in q], [0x4d5a68] * 4, q, (*N, 0), part='glass'); f = .07
                m = lambda t, y: (lambda p: (p[0] - ox, p[1] - oz, p[2]))(P(t, y, -.11))
                for p0, p1 in (((t0 + f / 2, y0), (t0 + f / 2, y1)), ((t1 - f / 2, y0), (t1 - f / 2, y1)), ((t0, y0 + f / 2), (t1, y0 + f / 2)), ((t0, y1 - f / 2), (t1, y1 - f / 2)), ((t0, (y0 + y1) / 2), (t1, (y0 + y1) / 2))): k.bar('plaster', m(*p0), m(*p1), f, f, 0xdedad0, 'az')
            else: S.quad([P(t, y, -D) for t, y in q], [HOLE] * 4, [(0, 0), (.1, 0), (.1, .1), (0, .1)], (*N, 0), part='plaster')
            if what in ('hole', 'pane') and not plaster and t1 - t0 > .4:                      # the pale stone over a window
                q = [(t0 - .12, y1), (t1 + .12, y1), (t1 + .12, y1 + .2), (t0 - .12, y1 + .2)]; S.quad([P(t, y, .025) for t, y in q], [STONE3] * 4, q, (*N, 0), part='stone')
        if not plaster and name != 'tallitorn':                                               # the stone ring under the top storey
            o, h = .13, .24; r0, r1 = [(cx + (p[0] - cx), cz + (p[1] - cz)) for p in (a, b)]; O = grown(C, o); a1, b1 = O[i], O[(i + 1) % n]; nn = lambda p: None if sq else smooth(p)
            for (p0, y0), (p1, y1), oo in (((r0, r1), ring - .12), ((a1, b1), ring), -.8), (((a1, b1), ring), ((a1, b1), ring + h), 0), (((a1, b1), ring + h), ((r0, r1), ring + h + .08), .8):
                S.quad([(*p0[0], y0), (*p0[1], y0), (*p1[1], y1), (*p1[0], y1)], [STONE3 if oo >= 0 else dim(STONE2, .6)] * 4, [(run, y0), (run + L, y0), (run + L, y1), (run, y1)], (N[0], N[1], oo), part='stone')
        run += L
    if len(mouths) == 2:                                                                     # the way through between them, whitewashed under its vault
        A0, B0 = mouths[0], mouths[1][::-1]; m = [tuple((p + q) / 2 for p, q in zip(A0[7], B0[7]))][0]
        for (a, b), (c, e) in zip(zip(A0, A0[1:]), zip(B0, B0[1:])):
            q = [a, b, e, c]; o = tuple(m[i] - sum(p[i] for p in q) / 4 for i in range(3)); S.quad(q, [dim(0xc3beb6, .7)] * 4, [(0, p[2]) if i in (0, 1) else (8, p[2]) for i, p in enumerate(q)], (o[0], o[1], o[2] - 2.2), part='plaster')
    # the roof: a cone (or four sides) of tiles, its foot kicked out over the eaves
    A = (cx if name in OVER or sq else cx * .5 + x * .5, cz if name in OVER or sq else cz * .5 + z * .5, top); e0, e1 = grown(C, .42), grown(C, -.35); y0, y1 = E - .1, E + .75; steps = [(e0, y0), (e1, y1)]
    for q in ((.36, .7, 1.0) if not sq else (1.0,)): steps.append(([(p[0] + (A[0] - p[0]) * q, p[1] + (A[1] - p[1]) * q) for p in e1], y1 + (top - y1) * q))
    slope = 0.0
    for (R0, h0), (R1, h1) in zip(steps, steps[1:]):
        u = 0.0; d = math.hypot(math.hypot(R0[0][0] - R1[0][0], R0[0][1] - R1[0][1]), h1 - h0)
        for i in range(n):
            a, b, c, e = R0[i], R0[(i + 1) % n], R1[(i + 1) % n], R1[i]; L = math.hypot(b[0] - a[0], b[1] - a[1]); l1 = math.hypot(c[0] - e[0], c[1] - e[1]); m = ((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cz); t = math.hypot(*m); rise = (h1 - h0) / max(.1, t - math.hypot((c[0] + e[0]) / 2 - cx, (c[1] + e[1]) / 2 - cz)); out = (m[0] / t * rise, m[1] / t * rise, 1)
            sm = None if sq else [(lambda q, l: (q[0] / l * rise / math.hypot(rise, 1), q[1] / l * rise / math.hypot(rise, 1), 1 / math.hypot(rise, 1)))((p[0] - cx, p[1] - cz), math.hypot(p[0] - cx, p[1] - cz) or 1) for p in ((a, b, c, e) if h1 < top - .01 else (a, b, m and ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)))]
            w = [.84 + .24 * value(i * 1.7 + q, h / 2.5, seed) for q, h in ((0, h0), (1.7, h0), (1.7, h1), (0, h1))]; mid = u + L / 2; uv = [(u, slope), (u + L, slope), (mid + l1 / 2, slope + d), (mid - l1 / 2, slope + d)]
            pts = [(*a, h0), (*b, h0), (*c, h1), (*e, h1)]; cols = [dim(TILE, q) for q in w]
            if h1 > top - .01: pts, cols, uv, sm = pts[:3], cols[:3], [uv[0], uv[1], (mid, slope + d)], sm and sm[:3]
            S.quad(pts, cols, uv, out, sm, 'pantiles')
            if R0 is e0:
                p, q = C[i], C[(i + 1) % n]; S.quad([(*a, h0 - .02), (*b, h0 - .02), (*q, E - .02), (*p, E - .02)], [dim(OLDWOOD, .6)] * 4, [(0, 0), (0, L), (.5, L), (.5, 0)], (0, 0, -1), part='boards')
                S.quad([(*a, h0 - .1), (*b, h0 - .1), (*b, h0), (*a, h0)], [dim(TILE, .66)] * 4, [(0, u), (0, u + L), (.1, u + L), (.1, u)], (m[0], m[1], 0), part='wood')
            u += L
        slope += d
    if sq:                                                                                    # the hips under round tiles
        for i in range(4): k.tube('pantiles', [(e1[i][0] - ox, e1[i][1] - oz, y1 + .03), (A[0] - ox, A[1] - oz, top + .02)], .12, dim(TILE, .92), 6)
    k.lathe('metal', A[0] - ox, A[1] - oz, [(.13, top - .15), (.05, top + .5), (.05, top + 1.0), (.15, top + 1.14), (.05, top + 1.28), (.03, top + 2.3)], IRON, 6)
    if name in ('nunna', 'kuldjala', 'neitsitorn', 'hellemann', 'wulfardi'): k.box('metal', A[0] - ox, A[0] - ox + .62, A[1] - oz - .012, A[1] - oz + .012, top + 1.85, top + 2.2, IRON, '')


def pane(S, P, N, s, y, w, h, arch=False, bars=True):
    """A window in a stone wall: P(s, out, y) a place on it; its white frame, dark glass and bars, as sheets one before another."""
    def sheet(d, a, b, y0, y1, col, part='plaster'): S.quad([P(a, d, y0), P(b, d, y0), P(b, d, y1), P(a, d, y1)], [col] * 4, [(a, y0), (b, y0), (b, y1), (a, y1)], (*N, 0), part=part)
    f = .1; sheet(.05, s - w / 2 - f, s + w / 2 + f, y - h / 2 - f, y + h / 2 + f, 0xd6d0c4); sheet(.07, s - w / 2, s + w / 2, y - h / 2, y + h / 2, 0x3f4955, 'glass'); t = y + h / 2
    if arch:
        for a, b in ((-1, -.5), (-.5, 0), (0, .5), (.5, 1)):
            q = [(s + a * w / 2, t), (s + b * w / 2, t), (s + b * w / 2, t + math.sqrt(1 - b * b) * w / 2), (s + a * w / 2, t + math.sqrt(1 - a * a) * w / 2)]
            S.quad([P(u, .05, v + (.1 if v > t else 0)) for u, v in q], [0xd6d0c4] * 4, q, (*N, 0), part='plaster'); S.quad([P(s + (u - s) * .92, .07, v) for u, v in q], [0x3f4955] * 4, q, (*N, 0), part='glass')
    if bars:
        n = max(2, round(w / .5)); r = max(2, round(h / .65))
        for i in range(1, n): sheet(.09, s - w / 2 + w * i / n - .025, s - w / 2 + w * i / n + .025, y - h / 2, t, 0xd6d0c4)
        for i in range(1, r): sheet(.09, s - w / 2, s + w / 2, y - h / 2 + h * i / r - .025, y - h / 2 + h * i / r + .025, 0xd6d0c4)


# The castle on the hill (the map's house 3307): its walls to the north and the west and its round towers are the old limestone. The windows
# off the slanted air photos: (metres along, middle's height, wide, high, arched?)
CASTLE = [
    ([(-6131.3, 3044.9), (-6176.9, 3045.4)], 61.0, 59.6, [*[(q, 53.7, .75, .75) for q in (19.4, 24.9, 27.4, 29.6, 44.2)], *[(q + d, y, .7, .75) for q in (35.6, 40.5) for d in (-.45, .45) for y in (53.8, 50.0)], (20.9, 56.8, 1.0, .8), (19.4, 50.0, 1.0, 1.0), (24.9, 49.8, .7, .75), (27.4, 48.3, .7, .75), (29.6, 50, .7, .75), *[(q, 46.6, .7, .7) for q in (24.9, 29.6, 35.8, 40.5)]], []),
    ([(-6181.7, 3049.0), (-6187.7, 3073.3)], 60.0, 60.0, [(4.2, 46.4, .7, .9), (5.2, 46.4, .7, .9), (1.8, 53.5, .4, .9), (13.5, 53.0, .5, .8)], []),
    ([(-6187.7, 3073.3), (-6188.1, 3073.3), (-6190.6, 3086.0), (-6190.9, 3089.6), (-6191.5, 3096.0), (-6193.9, 3117.6), (-6193.2, 3123.6)], 62.5, 62.6, [*[(q, y, .8, .95) for q in (8.6, 12.1, 27.9, 33.7, 37.1) for y in (54.4, 49.6, 45.0)], (23.9, 54.4, .8, .95), (42.8, 52.2, 1.7, 1.5, True), (42.8, 47.4, 1.7, 1.7)], [15.0, 36.0]),
    ([(-6193.2, 3123.6), (-6183.5, 3174.4)], 60.1, 61.3, [(8.5, 50.8, 1.4, 2.4), (18.4, 52.2, 1.6, 2.3, True), (24.4, 52.5, 1.6, 2.3, True), (23.5, 46.0, 1.0, 1.0), (45.0, 51.0, .8, .9), (49.0, 51.0, .8, .9), (31.5, 52.0, 2.0, 1.6, True), (36.2, 50.4, 1.1, 1.8, True)], []),
    ([(-6190.9, 3089.5), (-6199.6, 3088.6)], 52.0, 52.0, [(4.6, 49.2, 1.0, 1.0)], []), ([(-6199.6, 3088.6), (-6200.2, 3095.1)], 52.0, 52.0, [(3.3, 49.4, 2.4, .9), (3.3, 45.2, .8, .9)], []), ([(-6200.2, 3095.1), (-6191.5, 3096.0)], 52.0, 52.0, [(4.2, 49.2, 1.0, 1.0)], []),
]
ROUND = [('landskrone', -6126.25, 3046.0, 5.13, 71.0), ('pilsticker', -6179.8, 3046.75, 2.72, 66.7), ('hermann', -6180.75, 3179.75, 5.34, 83.7)]


def castle(S):
    for i, (pts, t0, t1, win, pipes) in enumerate(CASTLE):
        W = Line(pts, (pts[0][0] - 60, pts[0][1] - 60) if i != 6 else (pts[0][0] - 10, pts[0][1] + 60)); top = lambda s: t0 + (t1 - t0) * s / W.len; half = .05
        skin(S, W, 1, half, top, 40 + i); P = lambda s, d, y: W.P(s, half + d, y)
        for q in win:
            if len(q) > 4 and q[0] in (31.5, 36.2): pane(S, P, W.n(q[0]), *q[:4], True, False)
            else: pane(S, P, W.n(q[0]), *q)
        for q in pipes: g = W.ground(q, .4); a, b = W.P(q, .16, g), W.P(q, .16, top(q)); S.k.bar('metal', (a[0] - S.o[0], a[1] - S.o[1], a[2]), (b[0] - S.o[0], b[1] - S.o[1], b[2]), .13, .13, 0x4a4650, 'az')
        if i > 3: continue
        ss = W.steps(2.6)
        for a, b in zip(ss, ss[1:]):                                  # the breast wall's slabs, and its loopholes
            n = (*W.n((a + b) / 2), 0)
            for v0, y0, v1, y1, o in ((.16, 0, .16, .14, n), (.16, .14, -.75, .14, (0, 0, 1)), (-.75, .14, -.75, -1.2, (-n[0], -n[1], 0)), (.05, 0, .16, 0, (0, 0, -1))):
                q = [(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)]; S.quad([W.P(s, v, top(s) + y) for s, v, y in q], [dim(CAP, 1.0 if o[2] >= 0 else .5)] * 4, [(s, v + y) for s, v, y in q], o, part='stone')
        if i > 1:
            for s in np.arange(1.8, W.len - 1, 3.3): S.quad([W.P(a, half + .02, top(s) + y) for a, y in ((s - .16, -1.0), (s + .16, -1.0), (s + .16, -.1), (s - .16, -.1))], [HOLE] * 4, [(0, 0), (.1, 0), (.1, .1), (0, .1)], (*W.n(s), 0), part='plaster')
    for name, x, z, r, T in ROUND:
        n = 28 if r > 4 else 18; g = min(float(M.ground(x + math.cos(a) * (r + .5), z + math.sin(a) * (r + .5))) for a in np.arange(0, 6.28, .4)); big = name == 'hermann'
        R = lambda y: (5.34 + .7 * max(0, min(1, (41.0 - y) / max(.5, 41.0 - g))) if y < 41 else 5.34 - .24 * min(1, (y - 41) / 40.2)) if big and y < 81.3 else r
        ys = [g - .7, g + 1.0, *([41.0] if big else []), *np.linspace(max(g + 4, 44), 81.2 if big else T - 1.9, 6), *([81.25, 81.65] if big else [T - 1.88, T - 1.6]), T - .75]; seed = len(name) * 3
        C = [2 * math.pi * i / n for i in range(n + 1)]; p = lambda a, y, d=0.0: (x + math.cos(a) * (R(y) + d), z + math.sin(a) * (R(y) + d), y); o = lambda a: (math.cos(a), math.sin(a), 0)
        out = lambda y: .16 if y > (81.6 if big else T - 1.7) else 0.0
        for a, b in zip(C, C[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                q = [(a, y0), (b, y0), (b, y1), (a, y1)]; S.quad([p(t, y, out(y)) for t, y in q], [stone(t * r, y, y - g, seed, T - y) for t, y in q], [(t * r, y) for t, y in q], o((a + b) / 2), [o(t) for t, _ in q])
        m = 10 if r > 4 else 8; y0 = T - .77                         # the ragged crown: a merlon and a gap by turns
        for i in range(m):
            a, b = 2 * math.pi * i / m, 2 * math.pi * (i + (.62 if not big else .8)) / m; mid = (a + b) / 2; ts = [a, mid, b]; D = .16
            for u, v in zip(ts, ts[1:]):
                q = [(u, y0), (v, y0), (v, T), (u, T)]; S.quad([p(t, y, D) for t, y in q], [stone(t * r, y, 9, seed) for t, y in q], [(t * r, y) for t, y in q], o((u + v) / 2)); w = o((u + v) / 2); S.quad([p(t, y, D - .6) for t, y in q], [dim(STONE2, .9)] * 4, [(t * r, y) for t, y in q], (-w[0], -w[1], 0))
                S.quad([p(u, T, D), p(v, T, D), p(v, T, D - .6), p(u, T, D - .6)], [CAP] * 4, [(u * r, 0), (v * r, 0), (v * r, .6), (u * r, .6)], (0, 0, 1), part='stone')
            for t, sg in ((a, -1), (b, 1)): S.quad([p(t, y0, D), p(t, T, D), p(t, T, D - .6), p(t, y0, D - .6)], [dim(STONE, .9)] * 4, [(0, y0), (0, T), (.6, T), (.6, y0)], (-math.sin(t) * sg, math.cos(t) * sg, 0))
        for a, b in zip(C, C[1:]): S.quad([p(a, y0, .16), p(b, y0, .16), p(b, y0, -.44), p(a, y0, -.44)], [CAP] * 4, [(a * r, 0), (b * r, 0), (b * r, .6), (a * r, .6)], (0, 0, 1), part='stone')
        slit = [(math.pi / 2 - a, y, w / 2, h) for a, y, w, h in ((-1.9, 50, .35, 1.3), (-.6, 55, .35, 1.3), (.7, 52, .35, 1.3), (2.4, 57, .35, 1.3), (-1.3, 64, .5, 1.4), (.2, 67, .5, 1.4), (-2.6, 70, .5, 1.4), (-.5, 74, .5, 1.4), (1.8, 71, .5, 1.4))] if big else [(a, y, .12, .9) for a, y in ((-2.4, T - 4.5), (-1.2, T - 9), (3.0, T - 7), (.4, T - 5), (-1.9, T - 14))]
        for a, y, w, h in slit: d = w / R(y); S.quad([p(a - d, y - h / 2, .03), p(a + d, y - h / 2, .03), p(a + d, y + h / 2, .03), p(a - d, y + h / 2, .03)], [HOLE] * 4, [(0, 0), (.1, 0), (.1, .1), (0, .1)], o(a), part='plaster')


def viru(S, PL):
    """The broken wall south of the Viru gate's southern tower (src/world/tln/gates.js has the towers): rough stone with a torn top."""
    base, x, z = 675, -5426.0, 3029.8; Q, _, K = M.house(base, x, z, 20); P = Q.reshape(-1, 3); lo = P[P[:, 1] < P[:, 1].min() + .3]; h = MultiPoint(lo[:, [0, 2]]).convex_hull; c = h.centroid; R = Q[K == 1].reshape(-1, 3); PL.house(base, x, z, STONE, hide=True, r=20, reach=14)
    L = h.exterior.length; n = 40; C = [h.exterior.interpolate(L * i / n).coords[0] for i in range(n)]
    up = [float(R[np.hypot(R[:, 0] - p[0], R[:, 2] - p[1]).argmin(), 1]) + (value(i * .8, 2, 4) - .5) * 1.6 for i, p in enumerate(C)]; mid = (c.x, c.y, float(np.mean(up)) - .9)
    for i in range(n):
        a, b = C[i], C[(i + 1) % n]; ya, yb = up[i], up[(i + 1) % n]; g = [float(M.ground(*p)) for p in (a, b)]; o = ((a[0] + b[0]) / 2 - c.x, (a[1] + b[1]) / 2 - c.y, 0); s = L * i / n
        for t0, t1 in ((0, .16), (.16, .6), (.6, 1)):
            q = [(a, s, g[0] - .8 + (ya - g[0] + .8) * t0, g[0]), (b, s + L / n, g[1] - .8 + (yb - g[1] + .8) * t0, g[1]), (b, s + L / n, g[1] - .8 + (yb - g[1] + .8) * t1, g[1]), (a, s, g[0] - .8 + (ya - g[0] + .8) * t1, g[0])]
            S.quad([(*p, y) for p, _, y, _ in q], [stone(w, y, y - gy, 77) for _, w, y, gy in q], [(w, y) for _, w, y, _ in q], o)
        S.quad([(*a, ya), (*b, yb), mid], [CAP, dim(CAP, .9), dim(CAP, .7)], [(a[0], a[1]), (b[0], b[1]), (c.x, c.y)], (0, 0, 1), part='stone')


if __name__ == '__main__':
    for name in sys.argv[1:] or AREAS:
        o, y0, walls, towers = AREAS[name]; PL = Place(name, o, y0); w, t = Kit(y0, seed=3), Kit(y0, seed=4)
        for i in walls: cityWall(Stones(w, o), i)
        if name == 'muur-nunna': gate(Stones(w, o), 5)
        for q in towers: tower(Stones(t, o), q, PL)
        if name == 'muur-viru': viru(Stones(t, o), PL)
        if name == 'muur-loss': castle(Stones(t, o))
        for k in (w, t): k.shade(1.5, 24, .7)
        PL.save({m: k for m, k in (('wall', w), ('towers', t)) if k.f})
