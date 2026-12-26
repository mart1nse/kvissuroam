"""The two big ships at the Old City Harbour's D terminal in Blender: Tallink's shuttle Megastar and Silja Line's Silja Europa, each at the quay she uses
(Martin, 25 Dec 2026: "add a tallink and a silja line ship to tallinn port aswell, blender realism"). The quay between them is dquay.py.

Where they lie, their outlines deck by deck, the houses, funnels, masts and the helicopters' circles are read off the Land Board's low laser flight of April
2020, when both lay here side by side; what is painted on them off its slanted air photos of 2020 and 2022, seen square on (no picture of them in the repo).
Silja Europa sailed for Tallink then and had that name along her side: here it says SILJA LINE, as it did before 2013.

  <python with bpy, shapely, scipy> tools/tln/blender/ferries.py [megastar | silja]      # public/data/tln/bake/{megastar,silja}.bin

Frame: a ship's own, from her middle: u metres towards the bow, v to starboard, y the height over the water. What only shows from near (rails, ladders,
the boats' gear) is the models `fine0` to `fine4`, by fifths of her length.
"""
import json
import math
import os
import random
import sys

import shapely
from shapely.affinity import scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from parts import Kit, dim, mixed, write
from shipskin import Paint, Tier, curve, deck, leaf, put, ribbon, rows, sheet, wall, words

parts.hold(0.3)                              # (a ship is known by her colours)
WHITE, CREAM, DARK, BLACK, STEEL = 0xf0f1ef, 0xe9e6dc, 0x3c434c, 0x26292f, 0x99a3ac
LIT = (0xf2c27e, 0xe8b06a, 0xf6d59c)
rnd = random.Random(41)


def noise(u, v, k, seed=0):
    u, v = u / k + seed * 17.3, v / k - seed * 9.1; i, j = math.floor(u), math.floor(v); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    h = lambda a, b: (math.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453) % 1.0
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def worn(s, y, c): return dim(c, 0.955 + 0.07 * noise(s, y * 2.2, 5.0, 4) - 0.05 * max(0, 1 - y / 6) * noise(s * 1.0, y, 1.4, 9))


def boards(u, v, c): return dim(c, 0.94 + 0.1 * noise(u, v, 4.0, 6))


def panes(shape_or_rows, dark, lit=0.0, deep=0.14, cheek=None, vary=0.22):
    """Panes of glass, some with a lamp on behind them (it is evening)."""
    out = []
    for b in shape_or_rows:
        b = b[1] if isinstance(b, tuple) else b
        if rnd.random() < lit: out.append(Paint(b, dim(rnd.choice(LIT), 0.62 + 0.3 * rnd.random()), 'lamp', deep, cheek, lit=True))
        else: out.append(Paint(b, dim(dark, 1 - vary / 2 + vary * rnd.random()), 'glass', deep, cheek))
    return out


def cut(shape, a0, a1, step, gap):
    """A band of glass into panes `step` long with bars `gap` wide between them."""
    n = max(1, round((a1 - a0) / step)); w = (a1 - a0) / n; got = [shape.intersection(box(a0 + w * i + gap / 2, -50, a0 + w * (i + 1) - gap / 2, 90)) for i in range(n)]
    return [g for q in got for g in shapely.get_parts(q) if g.geom_type == 'Polygon' and g.area > 0.05]


class Ship:
    def __init__(self, name, seed=5):
        self.name, self.k, self.f, self.far = name, Kit(0.0, seed), Kit(0.0, seed), None; self.bare = set()
    def both(self, T, region, base, paints, tint=worn, part='paint', ss=(), ys=(), off=0.0):
        """A side on both sides of her; paints: a list, or a function of the side (1 starboard, -1 port). (Its colours stay as they are given: in triangles of
        ten metres the shade of a corner would lie as a blot.)"""
        s0, y0 = T.lines(); n = len(self.k.f)
        for sd in (1, -1): sheet(self.k, T.place(sd, off), region, base, paints(sd) if callable(paints) else paints, [*s0, *ss], [*y0, *ys], part, tint)
        self.bare |= {id(q) for q in self.k.f[n:]}
    def rail(self, L, y, h=1.05, col=WHITE, step=2.0, rows=3, closed=False, both=False):
        """A ship's rail along the line L [(u, v)...]; y a figure or f(u, v)."""
        f = self.f; Y = y if callable(y) else (lambda u, v: y)
        for sd in ((1, -1) if both else (1,)):
            P = [(p[0], p[1] * sd) for p in L]; P = P + [P[0]] if closed else P
            for a, b in zip(P, P[1:]):
                l = math.hypot(b[0] - a[0], b[1] - a[1])
                if l < 0.05: continue
                n = max(1, round(l / step)); m = max(1, round(l / 12)); o = ((b[1] - a[1]) / l, (a[0] - b[0]) / l, 0); X = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                for i in range(m):
                    p, q = X(i / m), X((i + 1) / m)
                    for r in range(1, rows + 1): z = h * r / rows; w = 0.035 if r == rows else 0.018; f.face('sheet', [(*p, Y(*p) + z - w), (*q, Y(*q) + z - w), (*q, Y(*q) + z + w), (*p, Y(*p) + z + w)], col, o)
                for i in range(n + 1):
                    p = X(i / n); d = ((b[0] - a[0]) / l * 0.03, (b[1] - a[1]) / l * 0.03); f.face('sheet', [(p[0] - d[0], p[1] - d[1], Y(*p)), (p[0] + d[0], p[1] + d[1], Y(*p)), (p[0] + d[0], p[1] + d[1], Y(*p) + h), (p[0] - d[0], p[1] - d[1], Y(*p) + h)], col, o)
    def screen(self, L, y0, y1, step=1.5, col=WHITE, glass=0x5a7486, both=False, bar=0.14, foot=0.25, lit=0.0):
        """A wind screen: white posts with glass between them (seen from both sides)."""
        for sd in ((1, -1) if both else (1,)):
            P = [(p[0], p[1] * sd) for p in L]
            for a, b in zip(P, P[1:]):
                l = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l / step)); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); nn = (d[1], -d[0])
                for w in (1, -1):
                    o = (nn[0] * w, nn[1] * w); A = lambda s, y, e: (a[0] + d[0] * s + o[0] * e, a[1] + d[1] * s + o[1] * e, y)
                    R = box(0, y0, l, y1); G = [box(l * i / n + bar / 2, y0 + foot, l * (i + 1) / n - bar / 2, y1 - bar) for i in range(n)]
                    sheet(self.k, lambda s, y, deep=0.0: (A(s, y, 0.06 - deep), (*o, 0.0)), R, col, [Paint(g, dim(glass, 0.9 + 0.2 * rnd.random()), 'glass', 0.03) for g in G], [], [], 'paint', flat=True)
                deck(self.k, Polygon([(a[0] - nn[0] * 0.07, a[1] - nn[1] * 0.07), (b[0] - nn[0] * 0.07, b[1] - nn[1] * 0.07), (b[0] + nn[0] * 0.07, b[1] + nn[1] * 0.07), (a[0] + nn[0] * 0.07, a[1] + nn[1] * 0.07)]).buffer(0), y1, col, part='paint', step=40)
    def block(self, shape, y0, y1, col=WHITE, roof=None, win=(), rim=0.0, part='metal', roofpaints=(), roofpart='metal', least=3.0, glass=0x2f3b46):
        """A deck house over an outline in (u, v). win: rows of windows on its walls longer than `least` [(y0, y1, w, step, how many lit)...]; rim: a low edge round its roof."""
        c = shape.centroid; L = list(shape.exterior.coords)[:-1]; L = L if shape.exterior.is_ccw else L[::-1]
        L = L[::-1]; paints, s = [], 0.0                     # (its outside on the right of the way, as wall() has it)
        for a, b in zip(L, L[1:] + L[:1]):
            l = math.dist(a, b)
            for w0, w1, w, step, lit in win if l > least else ():
                n = max(1, int((l - 0.8) / step)); paints += panes([box(s + l * (i + 0.5) / n - w / 2, w0, s + l * (i + 0.5) / n + w / 2, w1) for i in range(n)], glass, lit, 0.08)
            s += l
        wall(self.k, L, y0, y1 + rim, col, paints, closed=True, part=part)
        if rim:
            i = shape.buffer(-0.18, join_style=2); deck(self.k, shape.difference(i), y1 + rim, col, step=60); wall(self.k, list(i.exterior.coords)[:-1] if not i.exterior.is_ccw else list(i.exterior.coords)[:-1][::-1], y1, y1 + rim, dim(col, 0.9), closed=True, out=None)
            shape = i
        deck(self.k, shape, y1, roof if roof is not None else dim(col, 0.97), roofpaints, roofpart, tint=boards)
    def save(self, reach=2.6, rays=18):
        fine = [Kit(0.0, 5) for _ in range(5)]
        for q in self.f.f: m = sum(p[0] for p in q.p) / len(q.p); fine[min(4, max(0, int((m + 102) / 204 * 5)))].f.append(q)
        bare = Kit(0.0, 5); bare.f = [q for q in self.k.f if id(q) in self.bare]; self.k.f = [q for q in self.k.f if id(q) not in self.bare]
        self.k.shade(reach, rays, 0.62, others=(bare,)); self.k.f += bare.f
        for q in fine: q.shade(1.2, 8, 0.4)
        for q in self.k.f:                                   # (what stands up is painted smooth; the grain of steel is for what lies)
            if q.part == 'metal' and abs(q.n[1]) < 0.75: q.part = 'paint'
        write(self.name, {'main': self.k, **{f'fine{i}': q for i, q in enumerate(fine) if q.f}})


def half(*P): return Polygon([*P, *[(u, -v) for u, v in reversed(P) if abs(v) > 1e-6]]).buffer(0)          # (an outline from its starboard half)
def ring(u, v, r0, r1, n=48): c = Point(u, v); return c.buffer(r1, n // 4).difference(c.buffer(r0, n // 4))
def lens(x, y, r, n=2): return Point(x, y).buffer(r, n)


def ball(k, u, v, y, r, col=WHITE, n=10): k.lathe('paint', u, v, [(r * 0.45, y - r * 0.9), (r * 0.92, y - r * 0.4), (r, y), (r * 0.87, y + r * 0.5), (r * 0.5, y + r * 0.87), (0.0, y + r)], col, n, False)


def lifeboat(k, f, u, v, y, l, w, side, col=0xe5582e, hull=0xf0eee6):
    """A closed lifeboat hung in its bay: l long, w wide, her keel at y."""
    n = 10; S = lambda t: max(0.0, 1 - abs(2 * t - 1) ** 2.6)
    P = [[(-1.0, 1.05), (-0.98, 0.72), (-0.72, 0.28), (-0.2, 0.0), (0.2, 0.0), (0.72, 0.28), (0.98, 0.72), (1.0, 1.05), (0.86, 1.75), (0.45, 2.25), (-0.45, 2.25), (-0.86, 1.75)][i] for i in range(12)]
    def p(i, j): t = i / n; q = 0.12 + 0.88 * S(t) ** 0.75; b, h = P[j % 12]; return (u - l / 2 + l * t, v + b * w / 2 * q, y + (h if h > 1.05 else h + (1 - S(t)) * 0.7 * (1.05 - h)) * (1 if h <= 1.05 else 0.62 + 0.38 * S(t) ** 0.6) * 1.12)
    for i in range(n):
        for j in range(12):
            Q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; m = [sum(q[a] for q in Q) / 4 for a in range(3)]
            c = lambda q: parts.soft(dim(hull if j in (1, 2, 3, 4, 5) else col, 0.92 + 0.12 * noise(q[0], q[2], 0.9, 3)))
            nor = [(0.35 * (2 * q[0] - 2 * u) / l, (q[1] - v) / (w / 2), (q[2] - y - 1.15) / 1.3) for q in Q]
            k._smooth('paint', Q, [tuple(x / (math.sqrt(sum(z * z for z in a)) or 1) for x in a) for a in nor], [c(q) for q in Q])
    k.box('paint', u - l * 0.42, u - l * 0.24, v - w * 0.24, v + w * 0.24, y + 2.3, y + 3.0, col); k.face('glass', [(u - l * 0.415, v + side * (w * 0.24 + 0.02), y + 2.5), (u - l * 0.245, v + side * (w * 0.24 + 0.02), y + 2.5), (u - l * 0.245, v + side * (w * 0.24 + 0.02), y + 2.85), (u - l * 0.415, v + side * (w * 0.24 + 0.02), y + 2.85)], DARK, (0, side, 0))
    for a in range(6): q = u - l * 0.2 + a * l * 0.11; f.face('paint', [(q, v + side * (w * 0.47 + 0.02), y + 1.55), (q + 0.4, v + side * (w * 0.47 + 0.02), y + 1.55), (q + 0.4, v + side * (w * 0.45), y + 1.85), (q, v + side * (w * 0.45), y + 1.85)], DARK, (0, side, 0.3))
    for a in (-0.33, 0.33):                                  # the davits: arms with a wire down to her
        q = u + a * l; k.bar('metal', (q, v - side * (w * 0.62), y - 0.2), (q, v - side * (w * 0.55), y + 3.0), 0.34, 0.3, WHITE, 'a'); k.bar('metal', (q, v - side * (w * 0.55), y + 3.0), (q, v + side * 0.1, y + 3.35), 0.3, 0.3, WHITE); f.bar('metal', (q, v, y + 2.2), (q, v, y + 3.3), 0.06, 0.06, DARK, 'az')


def canisters(k, a0, n, v, y, side, pitch=1.45, r=0.42, l=1.15):
    """Life rafts in their white drums, on a rack."""
    for i in range(n):
        u = a0 + i * pitch
        for j in range(8):
            t0, t1 = 2 * math.pi * j / 8, 2 * math.pi * (j + 1) / 8; P = lambda e, t: (u + e, v + r * math.cos(t), y + r + r * math.sin(t))
            k._smooth('paint', [P(-l / 2, t0), P(l / 2, t0), P(l / 2, t1), P(-l / 2, t1)], [(0, math.cos(t), math.sin(t)) for t in (t0, t0, t1, t1)], [parts.soft(WHITE)] * 4)
        for e in (-l / 2, l / 2): k.face('paint', [(u + e, v + r * math.cos(math.pi / 4 * q), y + r + r * math.sin(math.pi / 4 * q)) for q in (0, 2, 4, 6)], dim(WHITE, 0.93), (e, 0, 0))
        k.box('metal', u - 0.4, u + 0.4, v - 0.3, v + 0.3, y - 0.25, y + 0.1, STEEL)


def ladder(f, p, q, w=0.6, col=WHITE, step=0.32, way=(1, 0)):
    n = max(2, round(math.dist(p, q) / step))
    for sd in (-1, 1): f.bar('metal', (p[0] + way[0] * sd * w / 2, p[1] + way[1] * sd * w / 2, p[2]), (q[0] + way[0] * sd * w / 2, q[1] + way[1] * sd * w / 2, q[2]), 0.06, 0.06, col, 'az')
    for i in range(n): t = (i + 0.5) / n; m = [a + (b - a) * t for a, b in zip(p, q)]; f.face('sheet', [(m[0] - way[0] * w / 2, m[1] - way[1] * w / 2, m[2]), (m[0] + way[0] * w / 2, m[1] + way[1] * w / 2, m[2]), (m[0] + way[0] * w / 2, m[1] + way[1] * w / 2, m[2] + 0.05), (m[0] - way[0] * w / 2, m[1] - way[1] * w / 2, m[2] + 0.05)], col, (-way[1], way[0], 0))


def stairs(k, f, p, q, w=1.0, col=WHITE, tread=STEEL):
    """A ship's outside stair from p up to q (its middle line)."""
    l = math.hypot(q[0] - p[0], q[1] - p[1]); d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); s = (-d[1], d[0]); n = max(3, round((q[2] - p[2]) / 0.24))
    for sd in (-1, 1):
        A, B = [(e[0] + s[0] * sd * w / 2, e[1] + s[1] * sd * w / 2, e[2]) for e in (p, q)]; k.bar('metal', A, B, 0.07, 0.24, col); f.bar('metal', (*A[:2], A[2] + 1), (*B[:2], B[2] + 1), 0.05, 0.05, col, 'az')
        for i in range(5): t = i / 4; m = [a + (b - a) * t for a, b in zip(A, B)]; f.bar('metal', tuple(m), (m[0], m[1], m[2] + 1), 0.04, 0.04, col, 'az')
    for i in range(n): t = (i + 0.5) / n; m = [a + (b - a) * t for a, b in zip(p, q)]; f.face('sheet', [(m[0] + s[0] * w / 2 - d[0] * 0.12, m[1] + s[1] * w / 2 - d[1] * 0.12, m[2]), (m[0] - s[0] * w / 2 - d[0] * 0.12, m[1] - s[1] * w / 2 - d[1] * 0.12, m[2]), (m[0] - s[0] * w / 2 + d[0] * 0.12, m[1] - s[1] * w / 2 + d[1] * 0.12, m[2]), (m[0] + s[0] * w / 2 + d[0] * 0.12, m[1] + s[1] * w / 2 + d[1] * 0.12, m[2])], tread, (0, 0, 1))


def mast(k, f, u, v, y, h, r=0.12, arms=(), col=WHITE):
    k.lathe('metal', u, v, [(r, y), (r * 0.55, y + h)], col, 6, False)
    for a, w in arms: f.bar('metal', (u, v - w / 2, y + a), (u, v + w / 2, y + a), 0.07, 0.07, col); [f.box('paint', u - 0.08, u + 0.08, v + e * w / 2 - 0.08, v + e * w / 2 + 0.08, y + a, y + a + 0.22, 0xd7dde0, '') for e in (-1, 1)]


def radar(k, u, v, y, w=3.2, turn=0.6): k.lathe('metal', u, v, [(0.16, y), (0.16, y + 0.5), (0.24, y + 0.5), (0.24, y + 0.85)], WHITE, 7); c, s = math.cos(turn) * w / 2, math.sin(turn) * w / 2; k.bar('paint', (u - c, v - s, y + 1.0), (u + c, v + s, y + 1.0), 0.22, 0.3, WHITE)


# ---------------------------------------------------------------- Megastar (2017): 212 m by 30.6, white over a blue foot, green leaves and red ribbons along her
SHUTTLE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ferries.json')))['shuttle']
BLUE, DECK, GREEN, LEAF, RED, NAVY, BAND = 0x2458ad, 0x3c6fbe, 0x4cb648, 0x6cc75c, 0xdf3b30, 0x213f8f, 0x2b343d


def megastar():
    S = Ship('megastar'); k, f = S.k, S.f
    H = Tier({-0.7: [(-105, 15.0), (-60, 15.35), (0, 15.4), (30, 15.4), (45, 15.1), (58, 14.0), (70, 11.9), (80, 9.0), (88, 6.2), (95, 3.5), (100.5, 1.1), (102.2, 0)],
              2.7: [(-105, 15.3), (-60, 15.45), (0, 15.45), (40, 15.45), (55, 15.0), (68, 13.8), (78, 11.6), (88, 8.4), (96, 5.2), (102, 2.1), (104.3, 0)],
              8.5: [(-105, 15.3), (-60, 15.45), (0, 15.45), (60, 15.4), (72, 15.0), (80, 14.1), (88, 12.4), (94, 10.7), (98, 9.3), (102, 7.4), (105, 5.1), (106.8, 2.7), (107.4, 0)],
              13.6: [(-105, 15.3), (-60, 15.4), (0, 15.4), (66, 15.3), (76, 15.0), (84, 14.2), (88, 13.1), (92, 11.5), (96, 9.3), (100, 6.9), (103, 4.6), (105, 2.3), (105.7, 0)]}, (-60, 50), (6, 11, 26))
    U = Tier({13.6: [(-105, 15.3), (-60, 15.4), (0, 15.4), (66, 15.3), (76, 15.0), (82, 14.4), (86, 13.2), (89, 11.0), (90.8, 7.6), (91.6, 3.8), (91.8, 0)],
              17.2: [(-105, 15.3), (-60, 15.4), (0, 15.4), (66, 15.3), (74, 15.0), (80, 14.3), (84, 13.0), (86.8, 10.6), (88.4, 7.4), (89.2, 3.7), (89.4, 0)],
              20.2: [(-105, 15.3), (-60, 15.35), (0, 15.35), (66, 15.2), (74, 14.7), (79, 13.7), (83, 11.9), (85.6, 9.3), (87.1, 6.1), (87.9, 3), (88, 0)],
              23.4: [(-105, 15.2), (-60, 15.25), (0, 15.25), (66, 15.1), (73, 14.4), (77.5, 13.2), (81.5, 11.2), (84, 8.7), (85.5, 5.6), (86.1, 2.8), (86.2, 0)]}, (-60, 50), (6, 11, 18))
    # what is painted along her
    foot = box(-120, -2, 120, 2.7); swoosh = ribbon([(-76.6, 11.45, 0.1), (-80.0, 12.9, 1.0), (-81.2, 14.2, 1.7), (-79.4, 15.5, 1.5), (-75.5, 16.05, 1.0), (-60, 15.35, 0.6), (-40, 14.1, 0.5), (-20, 12.6, 0.42), (0, 10.85, 0.36), (15, 9.2, 0.32), (30, 7.4, 0.3), (46, 6.2, 0.3), (60, 6.3, 0.26), (74, 7.2, 0.2), (84, 8.4, 0.1)], 0)
    sweep = ribbon([(-40, 4.35, 0.12), (-28, 4.05, 0.5), (-14, 4.6, 0.8), (0, 5.9, 0.95), (15, 8.5, 1.05), (30, 11.4, 1.0), (45, 13.1, 0.85), (58, 13.55, 0.75), (70, 13.25, 0.6), (80, 12.6, 0.4), (92, 11.4, 0.12)], 0)
    long = leaf([(-74.9, 13.5), (-73, 14.2), (-63, 14.05), (-50, 13.35), (-33, 12.1), (-15, 10.75), (3.3, 9.0), (-8, 7.5), (-23.6, 6.6), (-19.5, 7.9), (-17.6, 8.85), (-24, 9.7), (-40, 11.35), (-55, 12.2), (-63, 12.45), (-65.7, 12.0), (-66.2, 10.6), (-70.8, 11.6), (-74.2, 12.8), (-74.9, 13.5)])
    big = leaf([(17, 10.3), (21.5, 12.6), (23.5, 15.4), (22, 18.3), (17, 19.9), (9, 20), (3.5, 18.4), (2, 16.6), (4, 14.4), (9.5, 12.0), (17, 10.3)]); bigdark = big.intersection(Polygon([(17, 9), (13.2, 14.5), (10.5, 22), (26, 22), (26, 9)]))
    small = leaf([(13.3, 5.0), (15, 6.6), (18, 7.2), (22.5, 6.5), (26.8, 5.0), (23, 3.95), (18, 3.95), (13.3, 5.0)]); smalldark = small.intersection(Polygon([(13, 3), (17.5, 7.6), (28, 7.6), (19.6, 5.2), (17, 3)]))
    slim = leaf([(31, 8.9), (40, 10.6), (52, 11.4), (64, 11.4), (76, 10.9), (88, 10.2), (93, 9.4), (82, 8.6), (70, 8.0), (58, 7.3), (46, 7.3), (38, 8.0), (31, 8.9)]); slimdark = slim.intersection(Polygon([(30, 9), (55, 9.0), (95, 9.6), (95, 6), (30, 6)]))
    bow = leaf([(86, 12.6), (92, 11.9), (99, 10.6), (108.5, 9.4), (112, 8.9), (112, 6.2), (106, 7.4), (98, 9.0), (91, 11.2), (86, 12.6)]); blade = leaf([(83.5, 13.65), (86.5, 14.6), (92.5, 18.0), (90.2, 15.6), (88, 14.0), (83.5, 13.65)])
    wedge = Polygon([(-104.9, 2.7), (-101.9, 7.4), (-97.6, 5.3), (-92.2, 3.3), (-90, 2.7)])
    word = words('TALLINK', 3.35, 'ExtraBoldItalic', 22.4); hand = unary_union([Polygon(a, [h for h in b]) for a, b in SHUTTLE]).buffer(0.07).buffer(-0.02); hand = translate(hand, -hand.bounds[0], -5.0)
    name = words('Megastar', 0.95, 'BoldItalic'); home = words('TALLINN', 0.5, 'Medium'); lng = words('Powered by LNG', 0.85, 'Medium', 10.4)
    def livery(sd):
        L = [Paint(foot, BLUE), Paint(wedge, GREEN), Paint(big, LEAF), Paint(bigdark, GREEN), Paint(small, LEAF), Paint(smalldark, GREEN), Paint(slim, LEAF), Paint(slimdark, GREEN), Paint(long, GREEN), Paint(bow, GREEN), Paint(blade, GREEN), Paint(swoosh, RED), Paint(sweep, RED)]
        L += [Paint(put(word, -77.2 if sd > 0 else -52.5, 5.4, sd), NAVY), Paint(put(hand, -53.0 if sd > 0 else -78.5, 4.7, sd), RED), Paint(put(name, -95.8, 6.9, sd), 0x7d8a9a), Paint(put(home, -95, 5.7, sd), 0x7d8a9a), Paint(put(lng, 27, 14.6, sd), 0x93a0ad)]
        L += [Paint(box(a - 0.75, 9.3, a + 0.75, 10.3), 0x20262d, 'metal', 0.5, CREAM) for a in (-97.2, -94.6, -82, -79.2, -76)] + [Paint(box(a - 0.35, 14.3, a + 0.35, 14.95), 0x20262d, 'metal', 0.2) for a in (47, 53.4, 56.6)] + [Paint(box(a - 0.8, y, a + 0.8, y + 0.6), 0x20262d, 'metal', 0.5, GREEN) for a, y in ((76, 9.6), (80, 9.5), (84.5, 9.4), (93.5, 10.6), (97.5, 9.8), (102, 9.1))]
        L += [Paint(box(-89.6, 11.6, -86.8, 13.4), CREAM, 'metal', 0.05), Paint(box(-86.4, 11.6, -83.6, 13.4), CREAM, 'metal', 0.05), Paint(box(6.3, 14.3, 8.5, 15.7), CREAM, 'metal', 0.05), Paint(box(-65.5, 7.2, -64.2, 8.0), CREAM, 'metal', 0.05)] + [Paint(ring(a, 3.9, 0.28, 0.4, 12), 0x8b97a5) for a in (-75.4, -72.3)]
        for a, y, h in ((-97, 9.3, 3.2), (-94.4, 9.3, 2.6), (-81.8, 9.3, 2.2), (-79.4, 9.3, 3.0), (-75.8, 9.3, 1.6), (80.1, 9.5, 1.7), (84.4, 9.4, 1.3), (47.1, 14.3, 1.4), (56.5, 14.3, 2.0)): L.insert(0, Paint(Polygon([(a - 0.14, y), (a + 0.14, y), (a + 0.05, y - h), (a - 0.03, y - h)]), 0xd3cfc4))
        return L
    low = unary_union([Polygon([(-91.6, 13.6), (-89.6, 16.2), (-87.2, 17.6), (-84, 18.0), (-34.2, 18.0), (-34.2, 19.7), (-87.2, 19.7), (-90.2, 17.0), (-92.2, 13.6)]), box(-16.2, 18.0, -2.2, 19.7), box(0.6, 18.0, 42, 19.7), box(44.6, 18.0, 130, 19.7)])
    high = box(-73, 21.05, 75, 22.75)
    def decks(sd):
        L = livery(sd) + [Paint(low, BAND, 'glass', 0.1), Paint(high, BAND, 'glass', 0.1)]
        for a0, a1 in ((4, 40), (52, 76)): L += panes([box(a - 0.8, 18.25, a + 0.8, 19.45) for a in (a0 + 1.2 + 2.43 * i for i in range(int((a1 - a0) / 2.43)))], 0x3a4650, 0.55, 0.13)
        L += panes([box(a - 0.75, 21.3, a + 0.75, 22.5) for a in (-72 + 2.43 * i for i in range(61))], 0x3a4650, 0.42, 0.13) + panes([box(a - 0.9, 18.25, a + 0.9, 19.45) for a in (78 + 2.4 * i for i in range(13))], 0x3a4650, 0.5, 0.13)
        L += [Paint(box(-33.5, 14.2, -17, 18.0), 0, hole=True, deep=3.0, cheek=WHITE), Paint(box(-15.4, 14.2, -3, 16.6), 0, hole=True, deep=2.0, cheek=WHITE), Paint(box(-50, 20.5, -40, 23.05), 0, hole=True, deep=2.4, cheek=WHITE)]
        return L
    aft = Polygon([(-105, -0.7), (-104.85, 2.5), (-97.6, 13.6), (115, 13.6), (115, -0.7)]); up = Polygon([(-91.9, 13.6), (-86.9, 20.45), (-74.7, 20.45), (-73.6, 23.4), (115, 23.4), (115, 13.6)])
    seams = [-80, -58, -46.5, -30, -10, 12, 27, 45]
    S.both(H, aft, WHITE, livery, ys=(5.6, 11)); S.both(U, up, WHITE, decks, ys=(15.6, 18.8, 21.9))
    for sd in (1, -1):                                       # the plates' seams, the belt over her foot
        for a in seams:
            for y0, y1 in ((3, 8.4), (8.4, 13.4)): f.face('metal', [H.place(sd, 0.02)(a + e, y)[0] for y, e in ((y0, -0.03), (y0, 0.03), (y1, 0.03), (y1, -0.03))], 0xc9cdcd, (0, sd, 0))
        L = [H.at(s, 2.6) for s in list(range(-104, 62, 12)) + [66, 72]]
        for a, b in zip(L, L[1:]): k.bar('metal', (a[0], sd * (a[1] + 0.12), 2.62), (b[0], sd * (b[1] + 0.12), 2.62), 0.34, 0.42, dim(BLUE, 0.9), 'az')
        # the bays in her side: their back, floor and roof come with the reveal; the boats, the rafts
        for a0, a1, y0, y1, d, c in ((-33.5, -17, 14.2, 18.0, 3.0, 0xdfe3e4), (-15.4, -3, 14.2, 16.6, 2.0, 0xdfe3e4), (-50, -40, 20.5, 23.05, 2.4, 0xdfe3e4)):
            v = sd * (15.4 - d); wall(k, [(a0, v), (a1, v)], y0, y1, c, [Paint(box(q, y0, q + 0.9, y0 + 2.0), 0x6d7f92, 'metal', 0.1) for q in (2.0, a1 - a0 - 3)], out=(0, 0)); deck(k, box(a0, min(v, sd * 15.1), a1, max(v, sd * 15.1)), y0 + 0.02, DECK, step=20)
        lifeboat(k, f, -29.6, sd * 14.0, 14.7, 6.4, 2.5, sd); lifeboat(k, f, -21.8, sd * 14.0, 14.8, 7.6, 2.6, sd); canisters(k, -13.9, 7, sd * 14.4, 14.7, sd); canisters(k, 20.0, 3, sd * 13.9, 23.75, sd); canisters(k, -37.8, 2, sd * 13.9, 23.75, sd)
        for a in (-25.4,): k.box('metal', a - 0.25, a + 0.25, sd * 14.9, sd * 15.3, 14.2, 18.0, WHITE)
        S.rail([(-33.3, sd * 15.25), (-17.2, sd * 15.25)], 14.22); S.rail([(-49.8, sd * 15.1), (-40.2, sd * 15.1)], 20.5); S.rail([(-15.2, sd * 15.3), (-3.2, sd * 15.3)], 14.22)
        stairs(k, f, (-49, sd * 13.7, 20.5), (-43.5, sd * 13.7, 23.3), 0.9)
    # her stern: the sides' ends, the ramps stood up, the mooring deck
    for sd in (1, -1):
        wall(k, [(-101.0, sd * 14.9), (-88, sd * 14.9)], 8.3, lambda u, v: max(8.3, min(13.6, 2.5 + (u + 104.85) * 1.531)), 0xdcdfdf, out=(-95, sd * 30))
        k.face('metal', [(-104.85, sd * 15.3, 2.5), (-97.6, sd * 15.3, 13.6), (-97.6, sd * 14.9, 13.6), (-104.85, sd * 14.9, 2.5)], WHITE, (-1, 0, 0.6)); deck(k, box(-97.6, min(sd * 14.9, sd * 15.3), -88, max(sd * 14.9, sd * 15.3)), 13.6, WHITE)
        q = [(-104.75, sd * 14.9, 2.5), (-104.75, sd * 12.2, 2.5), (-101, sd * 12.2, 8.3), (-101, sd * 14.9, 8.3)]; k.face('metal', q, WHITE, (-1, 0, 0.6))
        # a ramp: blue outside, its deck brown, ribs, posts at its edges
        a, b = sd * 0.9, sd * 11.8; lo, hi = (-104.4, 2.9), (-99.6, 14.6)
        for off, col, w in ((0.0, dim(BLUE, 0.95), -1), (0.55, 0x8b7866, 1)):
            k.face('metal', [(lo[0] + off, a, lo[1]), (lo[0] + off, b, lo[1]), (hi[0] + off, b, hi[1]), (hi[0] + off, a, hi[1])], col, (w, 0, -0.4 * w))
        k.face('metal', [(hi[0], a, hi[1]), (hi[0], b, hi[1]), (hi[0] + 0.55, b, hi[1]), (hi[0] + 0.55, a, hi[1])], BLUE, (0, 0, 1))
        for v in (a, b): k.face('metal', [(lo[0], v, lo[1]), (lo[0] + 0.55, v, lo[1]), (hi[0] + 0.55, v, hi[1]), (hi[0], v, hi[1])], BLUE, (0, 1 if v == max(a, b) else -1, 0))
        for i in range(6): v = a + (b - a) * (i + 0.5) / 6; k.bar('metal', (lo[0] - 0.1, v, lo[1]), (hi[0] - 0.1, v, hi[1]), 0.22, 0.2, dim(BLUE, 0.85), 'az')
        for i in range(5): t = (i + 0.7) / 5.4; u, y = lo[0] + (hi[0] - lo[0]) * t, lo[1] + (hi[1] - lo[1]) * t; k.bar('metal', (u - 0.1, a, y), (u - 0.1, b, y), 0.24, 0.24, dim(BLUE, 0.85), 'az')
    k.face('metal', [(-104.9, -15.2, -0.7), (-104.9, 15.2, -0.7), (-104.8, 15.2, 2.6), (-104.8, -15.2, 2.6)], BLUE, (-1, 0, 0)); k.box('metal', -104.8, -100.5, -12.2, 12.2, 2.3, 2.6, STEEL); k.face('metal', [(-101.2, -12.2, 2.6), (-101.2, 12.2, 2.6), (-101.2, 12.2, 8.3), (-101.2, -12.2, 8.3)], 0x3a424b, (-1, 0, 0))
    deck(k, box(-101.2, -14.9, -87.6, 14.9), 8.3, DECK, step=12)
    for v in (-10, -6.5, 6.5, 10): k.box('metal', -96.6, -93.8, v - 0.9, v + 0.9, 8.3, 9.6, 0xb9c2c8); k.lathe('metal', -91.8, v, [(0.45, 8.3), (0.45, 9.1), (0.6, 9.2)], STEEL, 8)
    wall(k, [(-87.6, -14.9), (-87.6, 14.9)], 8.3, 20.4, WHITE, panes([box(3 + 2.4 * i, 17.4, 4.9 + 2.4 * i, 19.6) for i in range(10)], 0x3a4650, 0.4) + [Paint(box(13.4, 8.3, 16.4, 11.6), 0x7c8b9b, deep=0.2), Paint(box(3, 8.3, 4, 10.4), 0x6d7f92, deep=0.1), Paint(box(25.8, 8.3, 26.8, 10.4), 0x6d7f92, deep=0.1)], out=(0, 0), ys=(14,))
    # the terrace aft: its glass canopies, screens, benches
    deck(k, box(-87.6, -15.2, -73.6, 15.2), 20.42, DECK, [Paint(box(-86.5, -14, -77, -2), 0x9aa3ab), Paint(box(-86.5, 2, -77, 14), 0x9aa3ab)], step=7, tint=boards)
    for sd in (1, -1):
        A = box(-87.8, min(sd * 1.2, sd * 15.0), -74.5, max(sd * 1.2, sd * 15.0)); h = lambda u, v: 23.1 + (u + 87.8) * 0.098
        G = [box(-85.4 + 2.2 * i, sd * 7.6 - 3.5 + 1.42 * j, -83.35 + 2.2 * i, sd * 7.6 - 3.5 + 1.27 + 1.42 * j) for i in range(4) for j in range(5)]
        deck(k, A, lambda u, v: h(u, v) + 0.55, WHITE, [Paint(g, dim(0x46606a, 0.85 + 0.3 * rnd.random()), 'glass', 0.12) for g in G], step=20); deck(k, A, h, dim(WHITE, 0.85), up=False, step=20)
        wall(k, list(A.exterior.coords)[:-1], h, lambda u, v: h(u, v) + 0.55, WHITE, out=(-81, sd * 8), closed=True, step=20)
        for u in (-87.2, -83, -79, -75): [k.box('metal', u - 0.12, u + 0.12, v - 0.12, v + 0.12, 20.4, h(u, 0), WHITE, 'bt') for v in (sd * 1.6, sd * 14.7)]
        S.screen([(-87.2, sd * 15.05), (-74.4, sd * 15.05)], 20.4, 22.7, 1.6); S.screen([(-87.3, sd * 1.4), (-87.3, sd * 14.9)], 20.4, 21.8, 1.6)
        for i in range(3): k.box('wood', -85 + 3.6 * i, -82.8 + 3.6 * i, sd * 12.0, sd * 12.6, 20.8, 20.9, 0xb58a63); k.box('metal', -84.8 + 3.6 * i, -83 + 3.6 * i, sd * 12.1, sd * 12.5, 20.42, 20.8, DARK, 'bt')
    S.screen([(-73.4, 15.0), (-51.5, 15.0)], 23.4, 25.6, 1.7, both=True)
    # the long deck over the cabins, blue from side to side
    side = [tuple(U.at(s, 23.4)) for s in [-73.6, *[q for q in U.s if q > -73.6]]]; whole = half(*side)
    deck(k, whole, 23.38, DECK, step=14, tint=boards); wall(k, [(-73.6, -15.2), (-73.6, 15.2)], 20.42, 23.4, WHITE, panes(cut(box(1.5, 20.8, 28.9, 22.9), 1.5, 28.9, 1.6, 0.14), 0x3a4650, 0.4), out=(0, 0))
    S.rail([p for p in side if -51 < p[0] < 77], 23.4, both=True)
    S.block(Polygon([(-70.5, -5), (-70.5, 8.2), (-51, 8.2), (-51, -5)]), 23.38, 27.7, WHITE, win=((25.0, 25.9, 0.7, 4.8, 0.3),), rim=0.18); S.block(box(-63, -7.4, -55, -4.9), 23.38, 26.2, WHITE); k.box('metal', -60.2, -58.4, 0.4, 2.2, 27.7, 29.3, WHITE); deck(k, box(-56.5, 3, -54, 6), 27.72, DARK, [Paint(box(-56.4 + 0.8 * i, 3.1, -55.8 + 0.8 * i, 5.9), 0x51626c, 'glass') for i in range(3)])
    for i in range(6): k.box('wood', -72.6, -72.0, -13 + 2.5 * i, -11.4 + 2.5 * i, 23.8, 23.9, 0xb58a63); k.box('metal', -72.5, -72.1, -12.9 + 2.5 * i, -11.5 + 2.5 * i, 23.4, 23.8, DARK, 'bt')
    row = ((24.45, 25.35, 0.75, 2.9, 0.4),); L1 = Polygon([(-51, 10.8), (44, 10.8), (45.5, 12.7), (76.4, 12.7), (76.4, -12.7), (45.5, -12.7), (44, -10.8), (-51, -10.8)])
    S.block(L1, 23.38, 26.3, WHITE, DECK, win=row); L2 = Polygon([(-8, 4.7), (9, 4.7), (16, 10.6), (74, 10.6), (74, -10.6), (16, -10.6), (9, -4.7), (-8, -4.7)])
    H_ = unary_union([box(28.7, -1.5, 29.3, 1.5), box(30.7, -1.5, 31.3, 1.5), box(29.2, -0.3, 30.8, 0.3)]); dash = unary_union([Polygon([(30, 0), (30 + 20 * math.cos(a), 20 * math.sin(a)), (30 + 20 * math.cos(a + 0.09), 20 * math.sin(a + 0.09))]) for a in (2 * math.pi * i / 36 for i in range(36))]).intersection(ring(30, 0, 12.3, 12.6)).intersection(box(17, -10.4, 43, 10.4))
    S.block(L2, 26.3, 29.1, WHITE, DECK, win=((27.3, 28.15, 0.75, 2.9, 0.4),), roofpaints=[Paint(ring(30, 0, 4.8, 5.0), 0xf0c878), Paint(ring(30, 0, 9.7, 9.95), 0xf0c878), Paint(dash, WHITE), Paint(H_, WHITE), Paint(translate(words('19,5', 0.8, 'Medium'), 29, 8.9), 0xf0c878), Paint(translate(words('9,75', 0.7, 'Medium'), 29, 5.4), 0xf0c878)])
    S.rail([(-51, 10.7), (44, 10.7), (45.5, 12.6), (76.2, 12.6)], 26.3, both=True); S.rail([(-8, 4.6), (9, 4.6), (16, 10.5), (74, 10.5)], 29.1, both=True); S.rail([(74, -10.5), (74, 10.5)], 29.1); S.rail([(-51, -10.7), (-51, 10.7)], 26.3); S.screen([(-9, 10.75), (15, 10.75)], 26.3, 28.2, 1.7, both=True)
    # the funnel: white louvred cheeks under a green bow, a red arch over each, the pipes between
    top = curve([(-39.6, 33.6), (-34, 34.0), (-26, 33.6), (-18, 32.0), (-11.5, 29.4), (-7.6, 26.3)], 1.0); prof = Polygon([(-41, 26.3), *[tuple(p) for p in top]]); inner = Polygon([(p[0], p[1] - 0) for p in curve([(-41, 24), (-37.5, 31.4), (-32, 31.9), (-25, 31.3), (-18.5, 29.6), (-13.5, 27.6), (-11.5, 26.0)], 1.0)] + [(-11.5, 20), (-41, 20)]).buffer(0)
    louv = [Paint(inner.intersection(box(-45, y, 0, y + 0.22)), 0x59636b, 'metal', 0.1) for y in (26.9 + 0.46 * i for i in range(11))]
    logo = [(Polygon([(-34.2, 31.4), (-32.4, 31.4), (-33.6, 28.0), (-35.4, 28.0)]), RED), (Polygon([(-35.6, 28.0), (-33.8, 28.0), (-34.5, 26.9), (-36.3, 26.9)]).buffer(0), RED), (Polygon([(-32.2, 29.6), (-30.6, 29.6), (-29.6, 31.4), (-31.3, 31.4)]), BLUE), (Polygon([(-32.0, 29.4), (-30.9, 28.2), (-28.9, 30.3), (-30.2, 30.9)]), BLUE)]
    for sd in (1, -1):
        sheet(k, lambda u, y, d=0.0, sd=sd: ((u, sd * (4.55 - d - (y - 26.3) * 0.05), y), (0, sd, 0.05)), prof, GREEN, [Paint(inner, WHITE)] + louv + [Paint(a, c) for a, c in logo], [-35, -30, -25, -20, -15], [29, 32], 'metal', worn)
        arch = curve([(-40.6, 34.4), (-34, 34.75), (-26, 34.3), (-17.5, 32.6), (-10.5, 29.7), (-5.6, 26.6)], 1.6)
        for a, b in zip(arch, arch[1:]): k.bar('paint', (a[0], sd * 4.3, a[1]), (b[0], sd * 4.3, b[1]), 0.75, 0.75, RED, '' if a is arch[0] else 'az')
    for a, b in zip(top, top[1:]): k.face('metal', [(a[0], -3.95, a[1] - 0.9), (a[0], 3.95, a[1] - 0.9), (b[0], 3.95, b[1] - 0.9), (b[0], -3.95, b[1] - 0.9)], 0x59626c, (0.3, 0, 1))
    for i, a in enumerate(top[::2]): f.bar('metal', (a[0], -3.9, a[1] - 0.75), (a[0], 3.9, a[1] - 0.75), 0.14, 0.16, 0x4a525b, 'az')
    k.face('metal', [(-41, -4.55, 26.3), (-41, 4.55, 26.3), (-39.6, 4.2, 33.6), (-39.6, -4.2, 33.6)], dim(GREEN, 0.9), (-1, 0, 0.1))
    for i, (u, v) in enumerate(((-34.6, -1.5), (-34.6, 1.5), (-31.6, -1.6), (-31.6, 1.6), (-28.6, -1.3), (-28.6, 1.3))):
        x = lambda y, u=u: u - (y - 33) * 0.28; k.tube('metal', [(x(32.2), v, 32.2), (x(36.9), v, 36.9)], 0.72, 0x7c858d, 10); k.tube('metal', [(x(36.9), v, 36.9), (x(38.2), v, 38.2)], 0.76, BLACK, 10); q = [(x(38.15) + 0.7 * math.cos(math.pi / 3 * j), v + 0.7 * math.sin(math.pi / 3 * j), 38.15) for j in range(6)]; k.face('metal', q[:4], 0x15171a, (0, 0, 1)); k.face('metal', [q[0], q[3], q[4], q[5]], 0x15171a, (0, 0, 1))
    # the white fin she wears her antennas on, the little houses, the bridge's own roof
    P = [(-3.4, 26.3), (-1.0, 26.3), (-6.4, 38.0), (-7.9, 38.4)]
    for e, o in ((-2.8, -1), (-2.2, 1)): k.face('paint', [(u, e, y) for u, y in P], WHITE, (0, o, 0))
    for (a, b), n in (((P[0], P[3]), (-1, 0, 0.3)), ((P[1], P[2]), (1, 0, 0.4)), ((P[3], P[2]), (0, 0, 1))): k.face('paint', [(a[0], -2.8, a[1]), (b[0], -2.8, b[1]), (b[0], -2.2, b[1]), (a[0], -2.2, a[1])], WHITE, n)
    for v in (-4.2, -0.8): k.bar('metal', (-5.4, -2.5, 31.5), (-9.0, v, 26.3), 0.2, 0.2, WHITE, 'az')
    S.block(box(7.2, -2, 12.2, 2), 29.1, 31.3, WHITE, win=((29.8, 30.6, 0.7, 2.0, 0.5),)); ball(k, 13.6, 3.8, 30.6, 0.7); k.lathe('metal', 13.6, 3.8, [(0.12, 29.1), (0.12, 30.1)], WHITE, 6)
    for i in range(11): [f.box('metal', -6.5 + 1.5 * i, -6.3 + 1.5 * i, v, v + 0.2, 26.3, 27.0, 0xb8c2c9) for v in (6.4, -6.6)]
    S.block(Polygon([(45, 2.8), (63.5, 2.8), (63.5, 6.9), (68.6, 6.9), (68.6, -6.9), (63.5, -6.9), (63.5, -2.5), (45, -2.5)]), 29.1, 31.5, WHITE, win=((29.9, 30.7, 0.7, 2.6, 0.3),)); S.block(box(43.5, -5.4, 48.5, 5.4), 29.1, 31.2, WHITE); S.block(box(50, -1.8, 60, 2.0), 31.5, 32.8, WHITE)
    for sd in (1, -1):
        A = curve([(47.5, 33.9), (52, 34.5), (57, 34.2), (62, 33.0), (66.6, 31.4)], 1.8)
        for a, b in zip(A, A[1:]): k.bar('paint', (a[0], sd * 2.3, a[1]), (b[0], sd * 2.3, b[1]), 0.65, 0.55, mixed(RED, 0xffffff, 0.35), '' if a is A[0] else 'az')
        for a in (50, 56, 61): k.bar('metal', (a, sd * 2.3, 31.4), (a, sd * 2.3, float(__import__('numpy').interp(a, A[:, 0], A[:, 1]))), 0.18, 0.18, WHITE, 'az')
        q = words('MEGASTAR', 1.35, 'ExtraBold', 10.5); q = put(q, 40.5 if sd > 0 else 40.5, 30.3, sd)
        for g in shapely.get_parts(q):
            for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g.simplify(0.03))): k.face('sheet', [(x, sd * 10.45, y) for x, y in list(t.exterior.coords)[:3]], WHITE if sd < 0 else LEAF, (0, sd, 0))
        for i in range(8): f.bar('metal', (41 + 1.4 * i, sd * 10.4, 29.1), (41 + 1.4 * i, sd * 10.4, 30.4), 0.05, 0.05, WHITE, 'az')
    for u, v in ((46, 1.2), (49, -1.2)): mast(k, f, u, v, 31.2, 7.0, 0.16, ((3.6, 3.4), (5.2, 2.2)))
    for a, b in (((46, 1.2), (49, -1.2)),): [f.bar('metal', (*a, 33 + 1.2 * i), (*b, 33.6 + 1.2 * i), 0.06, 0.06, WHITE, 'az') for i in range(4)]
    radar(k, 54, 0.1, 32.8); radar(k, 58.4, 0.1, 32.8, 2.4, -0.4); [(ball(k, 72.6, v, 31.6, 0.75), k.lathe('metal', 72.6, v, [(0.14, 29.1), (0.14, 31)], WHITE, 6)) for v in (-9.2, 9.2)]
    # the bridge under its white brim, the wings, the slope of her bow
    B = Tier({23.4: [(76.4, 13.4), (79.5, 12.2), (82.6, 10.2), (84.8, 7.4), (85.9, 3.8), (86.1, 0)], 24.2: [(76.4, 13.5), (79.6, 12.4), (82.8, 10.4), (85.1, 7.6), (86.2, 3.9), (86.4, 0)], 26.2: [(76.4, 14.0), (80.2, 12.9), (84.0, 11.0), (86.6, 8.1), (87.8, 4.1), (88.0, 0)]}, (), (16,))
    L = float(B.s[-1] - B.s[0]); s0 = float(B.s[0]); S.both(B, box(s0, 23.4, s0 + L, 26.2), WHITE, lambda sd: panes(cut(box(s0 + 0.6, 24.2, s0 + L, 25.9), s0 + 0.6, s0 + L + 0.6, 1.35, 0.13), 0x26323c, 0.12, 0.1))
    brim = half((73.8, 12.7), (76.4, 18.3), (82.6, 18.3), (85.0, 12.2), (87.4, 8.8), (88.9, 4.4), (89.1, 0)); deck(k, brim, 26.75, WHITE, step=9, tint=boards); deck(k, brim, 26.15, dim(WHITE, 0.8), up=False, step=9)
    E = list(brim.exterior.coords); wall(k, E[:-1], 26.15, 26.75, WHITE, out=(80, 0), closed=True, step=9)
    for sd in (1, -1):
        W = [(77.4, 13), (77.4, 17.9), (81.6, 17.9), (82.4, 11)]
        wall(k, [(u, sd * v) for u, v in W], 24.0, 26.15, WHITE, panes(cut(box(0.4, 24.8, 4.6, 26.0), 0.4, 4.6, 1.4, 0.13) + cut(box(5.2, 24.8, 8.9, 26.0), 5.2, 8.9, 1.25, 0.13) + cut(box(9.4, 24.8, 15.6, 26.0), 9.4, 15.6, 1.25, 0.13), 0x26323c, 0.0), out=(79.5, sd * 14)); deck(k, Polygon([(u, sd * v) for u, v in W]), 24.0, dim(WHITE, 0.8), up=False, step=20)
        k.bar('metal', (79.4, sd * 15.8, 24.0), (79.4, sd * 14.0, 21.4), 0.4, 0.4, WHITE, 'az')
    fore = half(*[tuple(H.at(s, 13.6)) for s in H.s if s >= 74 and H.at(s, 13.6)[0] < 105.8]); rim_ = [tuple(H.at(s, 13.6)) for s in H.s if s > 88]
    ramp = box(94.5, -4.4, 101, 4.4); h = lambda u, v: 13.4 - 0.05 * max(0, u - 92)
    deck(k, fore, h, WHITE, [Paint(ramp, 0x8f8a80), Paint(unary_union([box(94.5, -4.4 + 1.1 * i - 0.05, 101, -4.4 + 1.1 * i + 0.05) for i in range(9)]), 0x6f6b64)], step=4, tint=boards)
    S.rail(rim_, 13.6, 0.9, both=True); k.box('metal', 92.6, 93.0, -8.5, 8.5, 13.3, 14.4, WHITE)
    for v in (-6.6, 6.6): k.box('metal', 96, 98.4, v - 0.8, v + 0.8, 13.0, 14.2, 0xb9c2c8); k.lathe('metal', 100, v * 0.75, [(0.35, 12.9), (0.35, 13.7), (0.5, 13.8)], STEEL, 8)
    mast(k, f, 103.4, 0, 12.8, 5.2, 0.14, ((4.2, 1.2),))
    S.save()


# ---------------------------------------------------------------- Silja Europa (1993): 202 m by 32.6, white over a blue foot, glass strips from her bow round her stern, in Silja Line's colours
SFOOT, SBLUE, SPALE, SGLASS, SGREEN, SGREY = 0x1f519f, 0x2460b4, 0x79a6d6, 0x28527c, 0x2f8a50, 0xa3a9ae
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'


def silja():
    S = Ship('silja'); k, f = S.k, S.f
    def tier(aft, fwd, n=(10, 6, 26), b=16.3):
        """aft: {y: from her middle astern to -86}, fwd: {y: from 50 to her middle ahead}, between them straight, b (or the line's own) wide."""
        return Tier({y: [*aft[y], (-60, aft[y][-1][1]), (0, (aft[y][-1][1] + fwd[y][0][1]) / 2), *fwd[y]] for y in aft}, (-60, 50), n, zero=0.0)
    def tail(e, b): return [(e, 0), (e + 0.25, b * 0.36), (e + 1.3, b * 0.64), (e + 3.4, b * 0.84), (e + 7.0, b * 0.96), (e + 13, b)]
    def quarter(e, b=16.3): return [(e, 0), (e, 6), (e + 0.1, 10.2), (e + 1.0, 13.4), (e + 3.4, 15.5), (e + 8.5, b)]
    H = tier({-0.7: quarter(-94.6), 2.7: quarter(-94.8), 9: quarter(-95), 14.3: quarter(-95.2), 15.4: quarter(-95.2)},
             {-0.7: [(50, 15.8), (60, 14.2), (69, 11.3), (76, 7.9), (82, 4.4), (86.6, 1.2), (87.6, 0)], 2.7: [(50, 16.0), (62, 14.7), (71, 12.0), (78, 8.8), (84, 5.3), (89, 1.7), (90.2, 0)],
              9: [(50, 16.3), (63, 15.8), (73, 14.0), (80, 11.5), (86, 8.2), (91, 4.8), (94.8, 1.5), (95.6, 0)], 14.3: [(50, 16.3), (66, 16.3), (75, 16.1), (82, 15.0), (87, 13.0), (91, 10.6), (95, 7.8), (98.4, 5.0), (100.6, 2.0), (101.1, 0)],
              15.4: [(50, 16.3), (66, 16.3), (75, 16.2), (82, 15.3), (87, 13.4), (91, 11.0), (95, 8.2), (98.7, 5.3), (101.1, 2.1), (101.7, 0)]})
    end = 57.0; stern = float(H.s[0]) - 5; bow = float(H.s[-1]) + 5
    # ---- her side up to the boat deck
    letters = words('SILJA LINE', 5.5, 'ExtraBoldItalic', 57.5, 0.06); small = words('SILJA  EUROPA', 0.95, SERIF, 10.5); port = words('TALLINN', 0.55, SERIF, 3.6)
    raft, boats = (-1.4, end - 0.6), (-50.2, -2.2)
    def hull(sd):
        L = [Paint(box(stern, -2, bow, 2.75), SFOOT), Paint(put(letters, -38.4, 4.5, sd), SFOOT), Paint(put(small, 66, 12.4, sd), 0x56657a), Paint(put(small, -79.5, 12.7, sd), 0x56657a)]
        L += [Paint(box(raft[0], 11.65, raft[1], 14.15), 0, hole=True, deep=3.0, cheek=WHITE), Paint(box(boats[0], 11.65, boats[1], 14.4), 0, hole=True, deep=3.0, cheek=WHITE)]
        L += [Paint(b, 0x20262d, 'metal', 0.03) for a, b in rows(-49, 56, 2.33, 10.75, 11.3, 0.34)] + [Paint(lens(a, y, 0.24), 0x20262d, 'metal', 0.02) for y, a0, a1 in ((9.4, -84, -42), (9.4, 24, 60), (7.2, -84, -46), (7.2, 30, 58)) for a in (a0 + 2.9 * i for i in range(int((a1 - a0) / 2.9) + 1))]
        L += [Paint(box(a - 0.95, 9.8, a + 0.95, 10.55), 0x1c2229, 'metal', 0.5, CREAM) for a in (64, 67.2, 70.4, 73.6, 76.8, 80, 83.2)] + [Paint(box(a - 0.6, 8.5, a + 0.6, 9.4), 0x1c2229, 'metal', 0.5, CREAM) for a in (68, 76, 78.4, 85)]
        L += [Paint(box(a - 1.0, 10.9, a + 1.0, 11.4), 0x1c2229, 'metal', 0.4, CREAM) for a in (-92, -95.6, -98.9)] + [Paint(box(a - 0.5, 9.2, a + 0.5, 10.4), 0x234a86, 'metal', 0.4, CREAM) for a in (-95.4, -98.4)] + [Paint(lens(-92.6, 9.8, 0.5, 3), 0x234a86, 'metal', 0.3)]
        L += [Paint(shapely.difference(box(88, 3.4, bow, 10.6), box(88.12, 3.52, bow, 10.48)), 0xc3c9ce)]             # (her bow visor's edge)
        d = float(H.s[0]); L += [Paint(box(d - 1, 3.0, d + 8.6, 13.9), 0, hole=True, deep=0.9, cheek=WHITE)]            # (the stern doors' recess)
        return [Paint(Polygon([(a - 0.13, y), (a + 0.13, y), (a + 0.05, y - h), (a - 0.03, y - h)]), 0xd3cfc4) for a, y, h in ((68.2, 8.5, 1.6), (76.2, 8.5, 2.2), (85.2, 8.5, 1.3), (-95.2, 9.2, 2.2), (-92, 10.9, 1.4), (12, 11.6, 1.6), (44, 11.6, 1.2))] + L
    side = unary_union([box(stern, -0.7, 62, 14.3), box(61.9, -0.7, bow, 15.4)]); S.both(H, side, WHITE, hull, ys=(6, 11.65))
    # ---- the two glass strips, the ledge between them
    J = tier({14.3: quarter(-95.2), 17.3: tail(-100.8, 17.5)}, {14.3: [(50, 16.3), (end, 16.3), (62, 16.3), (70, 16.3)], 17.3: [(50, 17.1), (end, 16.8), (62, 16.6), (70, 16.4)]}, (10, 4, 3))
    E = tier({17.3: tail(-101.2, 17.8), 18.15: tail(-101.2, 17.8)}, {y: [(50, 17.35), (end, 17.1), (62, 16.9), (70, 16.7)] for y in (17.3, 18.15)}, (10, 4, 3))
    G = tier({18.15: tail(-100.9, 17.5), 21.1: tail(-99.6, 16.4), 22.2: tail(-99.6, 16.35)}, {18.15: [(50, 17.1), (end, 16.85), (62, 16.6), (70, 16.4)], 21.1: [(50, 16.1), (end, 15.9), (62, 15.8), (70, 15.7)], 22.2: [(50, 16.05), (end, 15.9), (62, 15.8), (70, 15.7)]}, (10, 4, 3))
    def strip(s0, s1, y0, y1, dark, lit=0.0, lean=0.0): return [Paint(box(s0, y0, s1, y1), SPALE, 'paint')] + panes([Polygon([(a, y0 + 0.05), (b, y0 + 0.05), (b + lean, y1 - 0.05), (a + lean, y1 - 0.05)]) for a, b in ((s0 + 1.25 * i + 0.09, s0 + 1.25 * (i + 1) - 0.07) for i in range(int((s1 - s0) / 1.25)))], dark, lit, 0.03)
    s0 = float(J.s[0]); lower = Polygon([(s0, 14.3), (end - 0.5, 14.3), (end + 2.4, 17.3), (s0, 17.3)])
    S.both(J, lower, WHITE, lambda sd: [Paint(box(end - 4, 14.5, end + 3, 17.1), SBLUE)] + strip(float(J.s[0]), -52, 14.7, 17.1, 0x22436e, 0.06) + strip(-0.6, end - 4, 14.7, 17.1, 0x22436e, 0.06) + [Paint(box(boats[0], 14.3, boats[1], 17.1), 0, hole=True, deep=2.6, cheek=WHITE)])
    s1 = float(E.s[0]); S.both(E, box(s1, 17.3, end + 2.6, 18.15), WHITE, ())
    s2 = float(G.s[0]); S.both(G, unary_union([Polygon([(s2, 18.15), (end - 0.6, 18.15), (end + 2.6, 21.1), (s2, 21.1)]), box(s2, 21.1, -84, 22.2)]), WHITE, lambda sd: [Paint(Polygon([(end - 4, 18.3), (end - 0.4, 18.3), (end + 2.3, 21.0), (end - 4, 21.0)]), SBLUE)] + strip(s2, end - 4, 18.3, 21.0, SGLASS, 0.14))
    back = box(-120, -30, end + 2.6, 30)
    deck(k, E.outline(18.1).difference(G.outline(18.2)).intersection(back), 18.15, WHITE, step=12); deck(k, E.outline(17.5).difference(J.outline(17.2)).intersection(back), 17.3, dim(WHITE, 0.8), up=False, step=12)
    # ---- the terraces of her bow
    F = Tier({14.3: [(end, 16.1), (66, 16.05), (75, 15.6), (81, 14.0), (85.5, 11.0), (88.6, 6.8), (90, 3), (90.3, 0)], 17.2: [(end, 16.1), (66, 16.0), (74, 15.4), (80, 13.8), (84.6, 10.8), (87.6, 6.7), (89.1, 3), (89.4, 0)],
              20.6: [(end, 15.9), (66, 15.7), (73, 14.9), (78, 13.4), (82.4, 10.6), (85.4, 6.6), (87, 3), (87.3, 0)], 21.9: [(end, 15.9), (66, 15.7), (73, 14.9), (78, 13.4), (82.4, 10.6), (85.4, 6.6), (87, 3), (87.3, 0)]}, (), (22,), zero=60)
    fs, fe = float(F.s[0]), float(F.s[-1]); S.both(F, box(fs, 14.3, fe, 21.9), WHITE, lambda sd: strip(fs + 3.4, fe, 14.8, 16.95, 0x234f86, 0.12) + [Paint(Polygon([(fs + 2.6, 18.05), (fs + 5, 18.05), (fs + 5, 20.5), (fs + 0.2, 20.5)]), SBLUE)] + strip(fs + 4.9, fe, 18.05, 20.5, 0x234f86, 0.16), ys=(17.2,))
    for y, w in ((17.15, 0.9), (20.75, 0.5)):
        o = F.outline(y).intersection(box(end + 1, -30, 120, 30)); O = o.buffer(w, join_style='round', quad_segs=2).intersection(box(end + 1, -30, 120, 30)).simplify(0.05); deck(k, O.difference(o), y + 0.32, WHITE, step=30); deck(k, O.difference(o), y, dim(WHITE, 0.78), up=False, step=30); q = [p for p in list(O.exterior.coords)[:-1]]; wall(k, q, y, y + 0.32, WHITE, out=(66, 0), closed=True, step=30)
    fore = H.outline(14.35).intersection(box(60, -30, 120, 30)).buffer(-0.12); deck(k, fore, 14.32, SGREEN, step=5, tint=boards)
    rim = [tuple(H.at(s, 15.4)) for s in H.s if s > 61]; loop = [(u, -v + 0.15 * (v > 0.2)) for u, v in rim] + [(u, v - 0.15 * (v > 0.2)) for u, v in rim[-2::-1]]; wall(k, loop, 14.32, 15.4, dim(WHITE, 0.94), step=30)
    top = Polygon([(u, v) for u, v in rim] + [(u, v - 0.16) for u, v in rim[::-1]]).buffer(0); [deck(k, Polygon([(u, sd * v) for u, v in top.exterior.coords]).buffer(0), 15.41, WHITE, step=40) for sd in (1, -1) if top.geom_type == 'Polygon']
    S.rail(rim, 15.4, 0.8, both=True)
    for sd in (1, -1):
        for u, v in ((93.4, 4.2), (90.8, 8.2)): k.box('metal', u - 1.1, u + 1.1, sd * v - 0.7, sd * v + 0.7, 14.32, 15.5, 0xc3cacf); k.lathe('metal', u + 2.6, sd * v * 0.7, [(0.34, 14.3), (0.34, 15.0), (0.48, 15.1)], STEEL, 8)
    mast(k, f, 98.2, 0, 14.3, 5.4, 0.14, ((4.4, 1.4),))
    # ---- the cabins over the strips, the wall under her bridge
    C = Tier({21.1: [(-84, 15.9), (-60, 15.95), (0, 15.95), (50, 15.85), (60, 15.5), (68, 14.6), (74, 12.8), (78.6, 9.8), (81.6, 6.0), (82.9, 2.6), (83.1, 0)],
              24.4: [(-84, 15.4), (-60, 15.45), (0, 15.45), (50, 15.35), (60, 15.0), (67.4, 14.1), (73, 12.3), (77.4, 9.4), (80.4, 5.8), (81.6, 2.5), (81.8, 0)],
              28.0: [(-84, 14.9), (-60, 14.95), (0, 14.95), (50, 14.85), (59, 14.4), (65.6, 13.2), (70.6, 11.0), (74.2, 8.0), (76.6, 4.8), (77.6, 2), (77.8, 0)]}, (-60, 50), (2, 4, 18))
    cs, ce = float(C.s[0]), float(C.s[-1])
    def cabins(sd):
        L = []
        for y in (22.9, 25.7): L += panes([b for a, b in rows(-82, 62, 2.32, y, y + 1.25, 0.42)], 0x27313b, 0.34, 0.05)
        for i, a in enumerate(ce - 1.6 - 3.1 * i for i in range(9)): L += panes([shapely.affinity.scale(lens(a, 23.0, 0.62, 3), 1.25, 0.8)], 0x2a3b4c, 0.4, 0.06)
        return L
    S.both(C, box(cs, 21.1, ce, 28.0), WHITE, cabins, ys=(26,))
    walk = F.outline(21.5).buffer(-0.1).difference(C.outline(21.5)).intersection(box(66, -30, 120, 30)); [deck(k, q, 21.35, SGREEN, step=30) for q in shapely.get_parts(walk) if q.area > 1]
    S.rail([tuple(F.at(s, 21.9)) for s in F.s if s > 70], 21.9, 0.6, both=True)
    # ---- her bridge, from side to side and past it
    W = [(70.2, -19.6), (76.2, -19.6), (76.9, -9.8), (79.6, -8.0), (82.6, -5.2), (82.9, 0), (82.6, 5.2), (79.6, 8.0), (76.9, 9.8), (76.2, 19.6), (70.2, 19.6)]
    B = Polygon(W); deck(k, B.buffer(0.25, join_style='mitre'), 24.45, dim(WHITE, 0.8), up=False, step=8); ln = sum(math.dist(a, b) for a, b in zip(W, W[1:] + W[:1])) - math.dist(W[-1], W[0])
    gl = []; d = 0.0
    for a, b in zip(W, W[1:]):
        l = math.dist(a, b); m = max(1, round(l / 1.35)); gl += [box(d + l * i / m + 0.08, 25.35, d + l * (i + 1) / m - 0.08, 26.7) for i in range(m)]; d += l
    wall(k, W, 24.45, 26.95, WHITE, [Paint(box(0, 24.75, ln, 25.3), SBLUE), Paint(box(0, 25.3, ln, 26.75), 0x1f4a86)] + panes(gl, 0x20344c, 0.1, 0.04), out=(74, 0), lean=-0.1); wall(k, [W[-1], W[0]], 24.45, 26.95, WHITE, [Paint(box(0.4, 25.3, 4.6, 26.6), 0x20344c, 'glass'), Paint(box(34.6, 25.3, 38.8, 26.6), 0x20344c, 'glass')], out=(74, 0))
    R = [(69.6, -20.2), (76.8, -20.2), (77.6, -10.4), (80.2, -8.6), (83.5, -5.6), (83.9, 0), (83.5, 5.6), (80.2, 8.6), (77.6, 10.4), (76.8, 20.2), (69.6, 20.2)]; deck(k, Polygon(R), 27.6, WHITE, step=8, tint=boards); deck(k, Polygon(R), 26.95, dim(WHITE, 0.8), up=False, step=9); wall(k, R, 26.95, 27.6, WHITE, out=(74, 0), closed=True, step=30)
    S.rail([(70.3, -19.9), (76.4, -19.9), (77.2, -10.2), (79.9, -8.4), (83.1, -5.4), (83.4, 0), (83.1, 5.4), (79.9, 8.4), (77.2, 10.2), (76.4, 19.9), (70.3, 19.9)], 24.5, 0.8)
    for sd in (1, -1): k.bar('metal', (73.2, sd * 18.4, 24.4), (73.2, sd * 14.4, 21.9), 0.35, 0.5, WHITE, 'az'); ball(k, 73.4, sd * 17.6, 28.7, 0.45); k.lathe('metal', 73.4, sd * 17.6, [(0.1, 27.6), (0.1, 28.4)], WHITE, 6); f.bar('metal', (71.4, sd * 19.4, 27.6), (71.4, sd * 19.4, 30.6), 0.06, 0.06, WHITE)
    mast(k, f, 81.6, 0, 27.6, 3.6, 0.1, ((2.2, 1.2),))
    # ---- the row of blue bays, the blue ring ahead of them, the white brim over both
    D = Tier({y: [(-84, b), (-60, b), (0, b), (50, b - 0.1), (58, b - 0.7), (64, b - 2.4), (68.6, b - 5.2), (71.8, b - 8.6), (73.4, b - 11.8), (73.8, 0)] for y, b in ((28.0, 14.9), (30.0, 14.7))}, (-60, 50), (2, 4, 16)); ds, de = float(D.s[0]), float(D.s[-1])
    ring_ = [Paint(box(52, 28.05, de, 29.7), SPALE)] + panes([Polygon([(a + 0.08, 28.1), (a + 1.5, 28.1), (a + 1.9, 29.65), (a + 0.48, 29.65)]) for a in (52 + 1.55 * i for i in range(int((de - 52) / 1.55)))], SBLUE, 0.1, 0.03)
    S.both(D, box(ds, 28.0, de, 30.0), WHITE, lambda sd: ring_ + [Paint(box(-83.6 + 3.4 * i, 28.3, -80.6 + 3.4 * i, 29.95), 0x23303f, 'glass', 0.03) for i in range(40)])
    for sd in (1, -1):
        for i in range(40):
            a = -83.6 + 3.4 * i; P = [(a + 0.2, 14.78), (a + 1.5, 15.42), (a + 2.9, 14.78)]
            for (p, q), c, w in (((P[0], P[1]), dim(SBLUE, 1.12 if sd > 0 else 0.95), 'paint'), ((P[1], P[2]), dim(SBLUE, 0.9), 'paint')): k.face(w, [(p[0], sd * p[1], 28.95), (q[0], sd * q[1], 28.95), (q[0], sd * q[1], 30.0), (p[0], sd * p[1], 30.0)], c, (1 if q is P[2] else -1, sd * 2, 0))
            k.face('paint', [(u, sd * v, 28.95) for u, v in P], dim(SBLUE, 0.6), (0, 0, -1))
    K = Tier({y: [(-84, 15.45), (-60, 15.45), (0, 15.45), (50, 15.35), (58.4, 14.6), (64.8, 12.9), (69.6, 9.9), (72.8, 6.3), (74.4, 3), (74.8, 0)] for y in (30.0, 30.75)}, (-60, 50), (2, 3, 16)); ks, ke = float(K.s[0]), float(K.s[-1])
    S.both(K, box(ks, 30.0, ke, 30.75), WHITE, ()); deck(k, K.outline(30.4).difference(D.outline(29.9)), 30.0, dim(WHITE, 0.8), up=False, step=30)
    sun = Polygon([(33, -11.4), (52, -11.2), (58.5, -9.4), (62, -6), (63.4, 0), (62, 6), (58.5, 9.4), (52, 11.2), (33, 11.4)]); slabs = [Paint(box(u, -12, u + 0.1, 12), 0x8d9399) for u in range(36, 64, 4)] + [Paint(box(33, v, 64, v + 0.1), 0x8d9399) for v in range(-10, 12, 4)]
    deck(k, K.outline(30.4), 30.75, WHITE, [Paint(sun, SGREY)] + [Paint(q.shape.intersection(sun), q.col) for q in slabs] + [Paint(box(-84.2, -15.2, -57, 15.2), SGREY)], step=16, tint=boards)
    S.screen([(33, 11.4), (52, 11.2), (58.5, 9.4), (62, 6), (63.4, 0)], 30.75, 32.5, 1.5, both=True); S.rail([tuple(K.at(s, 30.4)) for s in K.s if s > 20], 30.75, 1.0, both=True)
    for i in range(7): k.box('wood', 41 + 2.4 * i, 42.8 + 2.4 * i, 8.6, 9.3, 31.15, 31.25, 0xb58a63); k.box('metal', 41.2 + 2.4 * i, 42.6 + 2.4 * i, 8.7, 9.2, 30.75, 31.15, DARK, 'bt')
    # ---- the promenade deck's house, its roof
    P = Tier({30.75: [(-68, 14.4), (0, 14.4), (30, 14.4)], 33.3: [(-68, 14.1), (0, 14.1), (30, 14.1)]}, (), (3,), straight=False)
    S.both(P, box(float(P.s[0]), 30.75, float(P.s[-1]), 33.3), WHITE, lambda sd: [Paint(box(-67, 31.15, 28.6, 32.95), 0xdfe5ea)] + panes([Polygon([(a, 31.2), (a + 1.1, 31.2), (a + 1.35, 32.9), (a + 0.25, 32.9)]) for a in (-66.8 + 1.36 * i for i in range(70))], 0x2a3a48, 0.26, 0.03))
    for u, o in ((30, 1), (-68, -1)): wall(k, [(u, -14.4), (u, 14.4)], 30.75, 33.3, WHITE, panes(cut(box(2, 31.0, 27, 32.9), 2, 27, 1.9, 0.18), 0x2a3a48, 0.4, 0.05), out=(-20, 0))
    roof = Polygon([(-70.5, -9), (-69.5, -11.6), (-66, -12.4), (-64.8, -14.9), (30.6, -14.9), (30.6, 14.9), (-64.8, 14.9), (-66, 12.4), (-69.5, 11.6), (-70.5, 9), (-71.5, 4.5), (-70.6, 0), (-71.5, -4.5)]); deck(k, roof, 33.45, WHITE, [Paint(box(-73, -15, -57, 15), SGREY)], step=14, tint=boards); deck(k, roof, 33.2, dim(WHITE, 0.8), up=False, step=30); wall(k, list(roof.exterior.coords)[:-1], 33.2, 33.45, WHITE, out=(-20, 0), closed=True, step=40)
    S.rail([(-57, 14.7), (-64.6, 14.7), (-65.8, 12.2), (-69.3, 11.4), (-70.3, 9), (-71.3, 4.5), (-70.4, 0)], 33.45, both=True); S.rail([(-56, 14.7), (30.4, 14.7), (30.4, 6.4)], 33.45, 0.9, both=True, step=3.0)
    for sd in (1, -1): stairs(k, f, (-76.5, sd * 10.2, 30.75), (-70.6, sd * 10.2, 33.45), 1.2)
    # her name on the fascia over it
    label = words('SILJA  EUROPA', 1.15, SERIF, 15.0)
    for sd in (1, -1):
        q = lambda s, y, d=0.0, sd=sd: ((s, sd * (14.35 - d - (y - 33.45) * 0.45), y), (0, sd * 0.9, 0.4)); body = Polygon([(-55, 33.45), (-25, 33.45), (-27.6, 35.3), (-52.4, 35.3)]); blue = Polygon([(-51.2, 33.6), (-30.2, 33.6), (-32.4, 35.15), (-49.0, 35.15)])
        sheet(k, q, body, WHITE, [Paint(blue, SBLUE), Paint(put(label, -48.2, 33.85, sd), WHITE)], (), (), 'paint', worn); b2 = [q(*c[:2])[0] for c in list(body.exterior.coords)[:-1]]
        for a, b in zip(b2, b2[1:] + b2[:1]): k.face('metal', [a, b, (b[0], b[1] - sd * 2.6, b[2]), (a[0], a[1] - sd * 2.6, a[2])], WHITE, (a[0] + b[0] + 80, 0, a[2] + b[2] - 68.6))
    # ---- the house ahead with the green top, its rounded nose; the mast; the domes; the long glazed vault
    green = Polygon([(8, -4), (10, -6), (29, -6), (33, -4.2), (33, 4.2), (29, 6), (10, 6), (8, 4)])
    N = Tier({30.75: [(8, 7.4), (26, 7.4), (38, 6.4), (45, 5.0), (49.4, 3.2), (51.4, 1.4), (51.8, 0)], 32.0: [(8, 7.2), (26, 7.2), (37, 6.1), (43.4, 4.7), (47.6, 3.0), (49.4, 1.3), (49.8, 0)], 36.9: [(8, 6.4), (24, 6.4), (31, 5.2), (35.6, 3.8), (38.6, 2.3), (39.8, 1), (40, 0)]}, (), (18,), zero=8)
    ns, ne = float(N.s[0]), float(N.s[-1]); S.both(N, box(ns, 30.75, ne, 36.9), WHITE, lambda sd: strip(ns + 27, ne, 30.9, 32.0, SBLUE, 0.2) + panes([b for a, b in rows(ns + 2, ns + 24, 4.4, 34.6, 35.5, 0.8)], 0x27313b, 0.3, 0.04)); wall(k, [(8, -7.4), (8, 7.4)], 33.3, 36.9, WHITE, out=(20, 0))
    deck(k, N.outline(36.9), 36.9, WHITE, [Paint(green, SGREEN)], step=9, tint=boards); S.rail([tuple(N.at(s, 36.9)) for s in N.s], 36.9, 1.0, both=True)
    top, foot = 50.0, 36.9; q0, q1 = [(-1.7, -1.4), (1.5, -1.4), (1.5, 1.4), (-1.7, 1.4)], [(-0.2, -0.35), (0.45, -0.35), (0.45, 0.35), (-0.2, 0.35)]
    for i in range(4): a, b, c, d = q0[i], q0[(i + 1) % 4], q1[(i + 1) % 4], q1[i]; k.face('paint', [(35 + a[0], a[1], foot), (35 + b[0], b[1], foot), (35 + c[0], c[1], top), (35 + d[0], d[1], top)], WHITE, (a[0] + b[0], a[1] + b[1], 0.3))
    for y, w in ((40.2, 2.6), (43.4, 2.2), (46.6, 1.8), (49.4, 1.2)): k.bar('metal', (35.2, -w, y), (35.2, w, y), 0.22, 0.22, WHITE)
    radar(k, 37.4, 0, 42.0); radar(k, 37.0, 0, 45.4, 2.4, -0.4); f.bar('metal', (35.1, 0, 50), (35.1, 0, 53), 0.08, 0.08, WHITE)
    for sd in (1, -1): mast(k, f, 31, sd * 5.4, 36.9, 8.6, 0.12, ((3.4, 1.4), (5.4, 1.4), (7.4, 1.0))); ball(k, 12.5, sd * 3, 40.4, 1.15, n=12); k.lathe('metal', 12.5, sd * 3, [(0.55, 36.9), (0.4, 39.4)], WHITE, 8)
    for u in (22.4, 27.0): k.lathe('metal', u, 3.6, [(1.35, 36.9), (1.35, 37.3), (0.0, 37.8)], 0xe8edf0, 8, False)
    for sd in (1, -1):
        L = [(4.6, 33.45, WHITE), (4.4, 34.1, SGLASS), (4.0, 35.6, WHITE), (3.3, 36.4, WHITE), (1.9, 37.0, WHITE), (0.0, 37.2, WHITE)]
        for (v0, y0, c), (v1, y1, _) in zip(L, L[1:]):
            n = 18 if c == SGLASS else 3
            for i in range(n):
                a, b = -17 + 25 * i / n, -17 + 25 * (i + 1) / n; g = c == SGLASS
                if g: k.bar('metal', (a, sd * v0, y0), (a, sd * v1, y1), 0.14, 0.12, WHITE, 'az')
                k.face('glass' if g else 'paint', [(a, sd * v0, y0), (b, sd * v0, y0), (b, sd * v1, y1), (a, sd * v1, y1)], dim(c, 0.9 + 0.2 * rnd.random()) if g else c, (0, sd * (y1 - y0), v0 - v1))
    for u, o in ((-17, -1),): k.face('paint', [(u, -4.6, 33.45), (u, 4.6, 33.45), (u, 4.0, 35.6), (u, 1.9, 37.0), (u, -1.9, 37.0), (u, -4.0, 35.6)], WHITE, (o, 0, 0))
    # ---- the funnel on its green deck
    house = Polygon([(-57, -5.5), (-55.6, -8.2), (-21, -8.2), (-17, -5), (-17, 5), (-21, 8.2), (-55.6, 8.2), (-57, 5.5), (-55, 2.8), (-54.2, 0), (-55, -2.8)]); S.block(house, 33.45, 36.95, WHITE, SGREEN, win=((34.6, 35.7, 0.9, 1.5, 0.3),), rim=0.12); S.rail([(-54.2, 0), (-55, 2.8), (-57, 5.5), (-55.6, 8.1), (-21, 8.1), (-17, 5)], 36.95, both=True, step=2.6)
    def oval(ua, uf, w): return [(ua, 0), (ua + 0.35, w * 0.62), (ua + 1.7, w), (ua + (uf - ua) * 0.45, w), (uf - (uf - ua) * 0.22, w * 0.86), (uf - (uf - ua) * 0.05, w * 0.5), (uf, 0)]
    Q = Tier({36.95: oval(-50, -19, 3.7), 38.2: oval(-48.6, -20.2, 3.55), 42: oval(-46, -25.4, 3.2), 46.5: oval(-44.2, -31, 2.8), 51: oval(-42.6, -35.6, 2.5)}, (), (18,), zero=-40); qs, qe = float(Q.s[0]), float(Q.s[-1])
    def funnel(sd):
        L = [Paint(box(qe - 11 if y < 49 else qe - 15, y, qe, y + 0.27), 0x16263f) for y in (38.6 + 0.52 * i for i in range(23))] + [Paint(box(qs, y, qs + 4.6, y + 0.27), 0x16263f) for y in (39.5 + 0.52 * i for i in range(22)) if not 43.6 < y < 45]
        L += [Paint(box(qs, y, qe, y + 0.3), WHITE) for y in (47.4, 48.3, 49.2)]
        seal = ribbon([(0, 0.1), (3.2, 0.1), (4.8, 1.0), (5.8, 2.7), (6.8, 3.6), (8.2, 3.5), (9.0, 2.5), (8.3, 1.7), (7.4, 1.6), (7.9, 0.5), (9.4, 0.1), (11.6, 0.1)], 0.42)
        return L + [Paint(put(seal, -45.0, 38.6, sd), WHITE), Paint(put(ribbon([(6.9, 2.6), (7.6, 2.8), (8.1, 2.5)], 0.3), -45.0 + (0 if sd > 0 else 11.8 - 8.3), 38.6, sd), WHITE)]
    S.both(Q, box(qs, 36.95, qe, 51), SBLUE, funnel); deck(k, Q.outline(50.9), 51, 0x2c3440, step=20)
    for i in range(4):
        for v in (-1.15, 1.15): k.tube('metal', [(-41.3 + 1.35 * i, v, 50.6), (-41.7 + 1.35 * i, v, 54.0 - 0.15 * i)], 0.6, BLACK, 9); q = [(-41.7 + 1.35 * i + 0.55 * math.cos(math.pi / 3 * j), v + 0.55 * math.sin(math.pi / 3 * j), 54.0 - 0.15 * i) for j in range(6)]; k.face('metal', q[:4], 0x101214, (0, 0, 1)); k.face('metal', [q[0], q[3], q[4], q[5]], 0x101214, (0, 0, 1))
    # ---- her stern: decks round one over another, the helipad on the top one, the two doors below
    def round_(e, b, u=-83.5): return half(*[p for p in curve(tail(e, b), 1.6) if p[0] < u - 0.4], (u, b))
    for y0, y1, e, b, col, wa, wb in ((23.8, 24.8, -97.9, 15.75, SGREEN, 21.3, 23.8), (26.5, 27.6, -96.6, 15.5, SGREEN, 24.0, 26.5), (29.6, 30.75, -94.6, 15.45, SGREY, 26.7, 29.6)):
        q = round_(e, b); L = [p for p in q.exterior.coords[:-1] if p[0] < -83.6]; O = [tuple(p) for p in curve(tail(e, b), 1.6) if p[0] < -83.9] + [(-83.5, b)]; O = [(u, -v) for u, v in O[::-1]] + O[1:]
        wall(k, O, y0, y1, WHITE, out=(-83.6, 0), step=30); deck(k, q, y0, dim(WHITE, 0.78), up=False, step=9)
        if col != SGREY: inner = [(u + 0.12 * (u < -84), v * 0.99) for u, v in O]; wall(k, inner[::-1], y0 + 0.1, y1, dim(WHITE, 0.9), step=30)
        deck(k, q, y0 + 0.12 if col != SGREY else y1, col, step=6, tint=boards); S.rail(O, y1, 0.95, step=1.7)
        g = round_(e + 3.4 if col != SGREY else -89.2, 14.7); O2 = [p for p in list(g.exterior.coords)[:-1] if p[0] < -83.6]; O2 = [tuple(p) for p in curve(tail(e + 3.4 if col != SGREY else -89.4, 14.7), 1.6) if p[0] < -83.9] + [(-83.5, 14.7)]; O2 = [(u, -v) for u, v in O2[::-1]] + O2[1:]; l2 = sum(math.dist(a, b_) for a, b_ in zip(O2, O2[1:]))
        wall(k, O2, wa, wb, 0xd9dddf, [Paint(box(0, wa + 0.5, l2, wb - 0.3), SPALE)] + panes(cut(box(0.3, wa + 0.55, l2 - 0.3, wb - 0.35), 0.3, l2 - 0.3, 1.6, 0.16), 0x2a4a6c, 0.2, 0.03), out=(-83.6, 0), step=30)
    deck(k, G.outline(21.4).intersection(box(-120, -30, -83.5, 30)), 21.3, SGREEN, step=7, tint=boards); gl = [tuple(G.at(s, 22.2)) for s in G.s if s < -84]; wall(k, [(u + 0.12, v - 0.1 * (v > 0.2)) for u, v in gl[::-1]] + [(u + 0.12, -v + 0.1 * (v > 0.2)) for u, v in gl[1:]], 21.3, 22.2, dim(WHITE, 0.9), step=30); S.rail(gl, 22.2, 0.95, both=True, step=1.7)
    HH = unary_union([box(-86.3, -2.0, -82.7, -1.1), box(-86.3, 1.1, -82.7, 2.0), box(-85.0, -1.2, -84.0, 1.2)]); pad = Point(-84.5, 0).buffer(8.6, 10); deck(k, pad, 31.1, 0xd8dbd8, [Paint(ring(-84.5, 0, 7.7, 8.1), 0xf0c23c), Paint(Point(-84.5, 0).buffer(3.5, 8), SGREEN), Paint(HH, WHITE)], step=6, tint=boards); wall(k, list(pad.exterior.coords)[:-1], 30.75, 31.1, WHITE, out=(-84.5, 0), closed=True, step=30)
    k.bar('metal', (-95.6, 0, 24.6), (-98.2, 0, 27.6), 0.09, 0.09, WHITE, 'az'); k.face('sheet', [(-97.5, 0.02, 26.9), (-98.2, 0.02, 27.6), (-99.6, 0.02, 26.7), (-98.9, 0.02, 26.0)], 0xf2f2f0, (0, 1, 0)); k.face('sheet', [(-97.7, 0.03, 27.12), (-98.2, 0.03, 27.6), (-99.6, 0.03, 26.7), (-99.1, 0.03, 26.22)], 0x2a62b0, (0, 1, 0))
    e = -94.1
    for sd in (1, -1):                                       # the stern doors: blue, ribbed, their chains' white post between them
        a, b = sd * 0.55, sd * 8.5; k.face('paint', [(e, a, 3.0), (e, b, 3.0), (e, b, 11.6), (e, a, 11.6)], SFOOT, (-1, 0, 0)); k.face('paint', [(e, a, 11.6), (e, b, 11.6), (e, b, 13.9), (e, a, 13.9)], 0xd4d8da, (-1, 0, 0))
        for i in range(5): y = 3.3 + 2.0 * i; k.bar('paint', (e - 0.1, a, y), (e - 0.1, b, y), 0.24, 0.3, dim(SFOOT, 1.15), 'az')
        for i in range(9): v = a + (b - a) * (i + 0.5) / 9; k.bar('paint', (e - 0.06, v, 3.2), (e - 0.06, v, 11.4), 0.1, 0.14, dim(SFOOT, 0.88), 'az')
        k.box('metal', e - 0.5, e, min(sd * 5.6, sd * 8.0), max(sd * 5.6, sd * 8.0), 12.0, 12.1, STEEL); S.rail([(e - 0.5, sd * 5.6), (e - 0.5, sd * 8.0)], 12.1, 0.95, step=1.2)
        # the boat deck: its back wall and floor, the posts, boats, rafts
        for (a0, a1), y1 in ((raft, 14.15), (boats, 17.1)):
            v = sd * 13.3; wall(k, [(a0, v), (a1, v)], 11.65, y1, 0xe4e7e7, [Paint(box(x, 11.7, x + 0.95, 13.7), 0x7c8d9c, 'metal', 0.1) for x in (4 + 11.5 * i for i in range(int((a1 - a0 - 5) / 11.5) + 1))] + panes([box(x, 12.5, x + 0.9, 13.5) for x in (7 + 11.5 * i for i in range(int((a1 - a0 - 8) / 11.5) + 1))], 0x27313b, 0.4, 0.05), out=(0, 0)); deck(k, box(a0, min(v, sd * 16.2), a1, max(v, sd * 16.2)), 11.68, SGREEN, step=12, tint=boards)
        deck(k, box(boats[0], min(sd * 13.2, sd * 17.3), boats[1], max(sd * 13.2, sd * 17.3)), 17.15, 0xdfe2e3, up=False, step=12)
        for a0, o in ((boats[0], 1), (boats[1], -1)): k.face('paint', [(a0, sd * 13.2, 11.65), (a0, sd * 16.25, 11.65), (a0, sd * 16.35, 14.3), (a0, sd * 17.2, 17.15), (a0, sd * 13.2, 17.15)], WHITE, (o, 0, 0))
        for a0 in (-49.6, -37.4, -25.8, -13.6): k.box('paint', a0 - 0.35, a0 + 0.35, sd * 15.6, sd * 16.25, 11.65, 14.3, WHITE); k.bar('paint', (a0, sd * 15.95, 14.3), (a0, sd * 17.0, 17.25), 0.7, 0.55, WHITE, 'az')
        for u, l in ((-43.5, 9.4), (-31.6, 9.4), (-19.7, 9.4)): lifeboat(k, f, u, sd * 15.7, 13.0, l, 3.4, sd, 0xe2542c)
        lifeboat(k, f, -8.0, sd * 15.3, 13.2, 6.6, 2.5, sd, 0xe2542c)
        for u in (4.5, 15.5, 27, 38.5, 50): canisters(k, u, 4, sd * 15.0, 11.75, sd)
        for a0 in range(6, 56, 6): k.box('paint', a0 - 0.16, a0 + 0.16, sd * 15.9, sd * 16.2, 11.65, 14.2, WHITE, 'bt')
        S.rail([(raft[0], sd * 16.2), (raft[1], sd * 16.2)], 11.68, step=2.4); S.rail([(boats[0], sd * 16.2), (boats[1], sd * 16.2)], 11.68, step=2.4)
    k.box('paint', e - 0.5, e + 0.3, -0.55, 0.55, 3.0, 13.9, WHITE); deck(k, Polygon([(-94.9, -12.5), (-94.9, 12.5), (-97.2, 11), (-98.2, 7), (-98.2, -7), (-97.2, -11)]), 2.5, SFOOT, step=30); wall(k, [(-94.9, -12.5), (-97.2, -11), (-98.2, -7), (-98.2, 7), (-97.2, 11), (-94.9, 12.5)], -0.7, 2.5, SFOOT, out=(-90, 0), step=30)
    S.save()


if __name__ == '__main__':
    want = sys.argv[1:] or ['megastar', 'silja']
    if 'megastar' in want: megastar()
    if 'silja' in want: silja()
