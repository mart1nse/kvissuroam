"""Tallinn airport in Blender: the terminal under its ribbed blue roof, the pier with its ten gates, the parking house in
its twisted fins of rusty steel and the covered walk before the doors (Martin, 22 Dec 2026: "start blender revamp also in
tallinn ... go over all the POI points and all what has been created by hand previously").

Every length and height is read from the Land Board's low laser flights of 2022 and 2023 (within some 5 cm), what each is
made of from the slanted air photos of May 2024 and Martin's own street pictures of 30 Nov. None of those are in the repo.

  <python with bpy> tools/tln/blender/airport.py [model]     # public/data/tln/bake/airport.bin, src/world/tln/airportplan.json

What a car drives on and is stopped by stays src/world/tln/airportdeck.js's (the deck at 44.85 m, its ramps and edges); the
plan has the posts, masts and stair hoods standing on that deck. Written in the map's own x, z and heights (`At`)."""
import json
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon

import parts
from fronts import Front
from mapdata import ground
from parts import Kit, ROOT, dim, mixed, soft, write

parts.hold(0.5)                              # (the blue and the orange are what it is known by)
DECK = 44.85
BLUE, BLUED, NAVY, FELT, FELT2 = 0x46a0cc, 0x347fb4, 0x1d4a80, 0x4b4e55, 0x85888f
ORANGE, ORANGED, AMBER, STEEL, PALE, WHITE = 0xd0562a, 0xa84a2c, 0xf0a42e, 0x3a3f47, 0xd9d6ce, 0xeeece6
CONC, CONCD, RUST, RUSTD, GREEN, BLACK, GREY = 0xc9c6bd, 0x9d9a93, 0x9a5836, 0x6d3d28, 0x9cc8b4, 0x26282d, 0xaab2ba
LAMP, WARM, RED = 0xfff0d2, 0xffd9a0, 0xff4a3a


class At(Kit):
    """A Kit told of things in the map's x and z."""
    def __init__(self, o, y0, **k): super().__init__(y0, **k); self.at = o

    def face(self, part, pts, col, out, lit=False, uv=None):
        a, b = self.at
        super().face(part, [(p[0] - a, p[1] - b, p[2]) for p in pts], (lambda u, v, y: col(u + a, v + b, y)) if callable(col) else col, out, lit, uv)

    def _smooth(self, part, pts, nors, cols): a, b = self.at; super()._smooth(part, [(p[0] - a, p[1] - b, p[2]) for p in pts], nors, cols)


def spans(a, b, step):
    n = max(1, round((b - a) / step)); return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]


def wear(col, a=0.05):
    """A colour a little lighter and darker from place to place, as sheet metal and felt weather."""
    return lambda x, z, y: dim(col, 1 + a * math.sin(x * 0.31 + z * 0.53) + a * 0.7 * math.sin(x * 1.1 - z * 0.83 + y))


def sheet(k, p, col, pitch=0.28, out=(0, 0, 1)):
    """A roof's face of ribbed sheet, its ribs running up it: p its corners (x, z, y), the first two along the eaves."""
    (x0, z0, y0), (x1, z1, _) = p[0], p[1]; l = math.hypot(x1 - x0, z1 - z0); ax, az = (x1 - x0) / l, (z1 - z0) / l
    uv = [(math.hypot((q[0] - x0) * az - (q[1] - z0) * ax, q[2] - y0), ((q[0] - x0) * ax + (q[1] - z0) * az) * 0.14 / pitch) for q in p]
    k.face('boards', p, wear(col), out, uv=uv)


def prism(k, part, ring, z0, z1, col, ends=True, top=None):
    """A bar of one section (ring: (x, y) corners) from z0 to z1."""
    c = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    for (xa, ya), (xb, yb) in zip(ring, ring[1:] + ring[:1]):
        if math.hypot(xb - xa, yb - ya) < 1e-6: continue
        n = (yb - ya, xa - xb)
        if n[0] * ((xa + xb) / 2 - c[0]) + n[1] * ((ya + yb) / 2 - c[1]) < 0: n = (-n[0], -n[1])
        if n[1] < -0.9 * math.hypot(*n): continue                              # (its underside lies on something)
        k.face(part, [(xa, z0, ya), (xa, z1, ya), (xb, z1, yb), (xb, z0, yb)], top if top and n[1] > 0.5 * math.hypot(*n) else col, (n[0], 0, n[1]))
    if ends: plate(k, part, ring, z0, col, -1); plate(k, part, ring, z1, col, 1)


def plate(k, part, ring, z, col, side):
    """A flat upright face at z, its outline (x, y), looking south (side 1) or north (-1)."""
    P = Polygon(ring) if isinstance(ring, list) else ring
    for t in (t for g in getattr(P, "geoms", [P]) for t in constrained_delaunay_triangles(g).geoms): k.face(part, [(x, z, y) for x, y in t.exterior.coords[:3]], col, (0, side, 0))


def flat(k, part, ring, y, col, up=1, holes=(), cell=0):
    """A level face, its outline (x, z); cell: cut into squares of that size, so its shade shows."""
    P = Polygon(ring, holes)
    Q = [P]
    if cell:
        x0, z0, x1, z1 = P.bounds; Q = []
        for a, b in spans(x0, x1, cell):
            for c, d in spans(z0, z1, cell):
                q = P.intersection(Polygon([(a, c), (b, c), (b, d), (a, d)])); Q += [g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > 0.01]
    for q in Q:
        c = list(q.exterior.coords)[:-1]
        if len(c) == 4 and not q.interiors and abs(q.convex_hull.area - q.area) < 1e-6: k.face(part, [(x, z, y) for x, z in c], col, (0, 0, up)); continue
        for t in constrained_delaunay_triangles(q).geoms: k.face(part, [(x, z, y) for x, z in t.exterior.coords[:3]], col, (0, 0, up))


def panes(k, f, a, b, out, y0, y1, step=2.25, tone=0x4a5c6c, glow=0.6, rail=None, frame=STEEL, deep=0.08, seed=1, foot=0.12):
    """A wall of glass from a to b (x, z): each pane its own tone, the ceiling's light behind its upper part; its posts and
    rails (in f, the fine kit) stand before it."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); rnd = random.Random(seed); n = max(1, round(L / step))
    P = lambda s, o, y: (a[0] + d[0] * s + out[0] * o, a[1] + d[1] * s + out[1] * o, y); N = (out[0], out[1], 0)
    for i in range(n):
        s0, s1 = L * i / n, L * (i + 1) / n; t = dim(tone, 0.85 + 0.3 * rnd.random()); g = glow * (0.55 + 0.75 * rnd.random()); h = y1 - y0
        ys = [y0, y0 + h * 0.3, y0 + h * 0.72, y1]; cs = [mixed(t, 0xb0a190, 0.18 * g), dim(t, 0.86), mixed(t, WARM, 0.3 * g), mixed(t, WARM, min(1, 0.9 * g))]
        for j in range(3):
            Y0, Y1, c0, c1 = ys[j], ys[j + 1], cs[j], cs[j + 1]
            k.face('glass', [P(s0, 0, Y0), P(s1, 0, Y0), P(s1, 0, Y1), P(s0, 0, Y1)], lambda x, z, y, Y0=Y0, c0=c0, c1=c1: c0 if y < Y0 + 0.01 else c1, N)
    if foot: k.face('metal', [P(0, 0.03, y0 - 0.02), P(L, 0.03, y0 - 0.02), P(L, 0.03, y0 + foot), P(0, 0.03, y0 + foot)], frame, N)
    if f is None: return
    for i in range(n + 1): s = min(L - 0.03, max(0.03, L * i / n)); f.bar('metal', P(s, deep / 2, y0), P(s, deep / 2, y1), 0.06, deep, frame, 'az')
    for y in (rail or ()): f.bar('metal', P(0, deep / 2, y), P(L, deep / 2, y), deep, 0.06, frame, 'az')


# ================================================================ the terminal
FX, ZA, ZB, ZC = -2641.9, 5121.5, 5320.0, 5326.8           # (its front, its north end, where the ribbed roof ends, its south end)
HA, HB = 5139.5, 5293.0                                    # (the high part of the roof)
RIB = [5126.1 + 9 * i for i in range(22)]
FOOT, RID0, RID1, BACK = -2631.8, -2615.6, -2614.0, -2603.0
WY = lambda x: 50.0 + 0.6543 * (x - FOOT)                  # (the slope to the road, and the one to the runway)
EY = lambda x: 54.5 - 0.418 * (x - RID1)
LOW = 53.75; LW, LE = FOOT + (LOW - 50) / 0.6543, RID1 + (54.5 - LOW) / 0.418
RTOP = 63.7
WAY0, WAY1, WALLX = 5184.3, 5293.0, -2637.4                # (the arcade before the doors, its back wall)
DOORS, HEAD = [5196.0, 5222.5, 5259.5], 47.3               # (its three doors, open on the hall behind: airportin.py; how high)
ENDW, ENDH, ENDL = 7.0, 48.0, 24.0                         # (the way out of the glass room at the pier's end, down a ramp to the apron: made up)


def term(k, f):
    for a, b in spans(ZA, ZC, 5.4):                                             # (its wall under the deck, seen from the car park's lower floor)
        k.face('concrete', [(FX, a, min(ground(FX - 1, a), ground(FX - 1, b)) - 0.4), (FX, b, min(ground(FX - 1, a), ground(FX - 1, b)) - 0.4), (FX, b, DECK), (FX, a, DECK)], wear(CONCD, 0.04), (-1, 0, 0))
    # ---- the roof's bays between its ribs
    glassb = {8, 11, 12, 13, 14}                                                # (bays with a window in the slope, counted by the rib north of them)
    edges = [ZA, *RIB, ZB]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        a2, b2 = a + (0.65 if i else 0.0), b - (0.65 if i < len(edges) - 2 else 0.0)
        for z0, z1 in [(a2, HA), (HA, b2)] if a2 < HA < b2 else [(a2, HB), (HB, b2)] if a2 < HB < b2 else [(a2, b2)]:
            high = z0 >= HA - 1e-6 and z1 <= HB + 1e-6; xt = RID0 if high else LW
            cut = [FOOT, xt]
            if i - 1 in glassb: cut = [FOOT, FOOT + 0.11 * 16.2, FOOT + 0.38 * 16.2, xt]
            for j, (x0, x1) in enumerate(zip(cut, cut[1:])):
                if len(cut) == 4 and j == 1: roofglass(k, f, x0, x1, z0, z1); continue
                m = max(1, round((x1 - x0) / 5.4))
                for q in range(m):
                    xa, xb = x0 + (x1 - x0) * q / m, x0 + (x1 - x0) * (q + 1) / m
                    sheet(k, [(xa, z0, WY(xa)), (xa, z1, WY(xa)), (xb, z1, WY(xb)), (xb, z0, WY(xb))], BLUE)
            xe = RID1 if high else LE
            sheet(k, [(BACK, z1, EY(BACK)), (BACK, z0, EY(BACK)), (xe, z0, EY(xe)), (xe, z1, EY(xe))], BLUED)
            k.face('metal', [(FOOT, z0, 49.55), (FOOT, z1, 49.55), (FOOT, z1, WY(FOOT)), (FOOT, z0, WY(FOOT))], NAVY, (-1, 0, 0))
            k.face('metal', [(BACK, z0, 49.55), (BACK, z1, 49.55), (BACK, z1, EY(BACK)), (BACK, z0, EY(BACK))], NAVY, (1, 0, 0))
            f.bar('metal', (FOOT + 0.8, z0, WY(FOOT + 0.8) + 0.16), (FOOT + 0.8, z1, WY(FOOT + 0.8) + 0.16), 0.05, 0.05, 0x7fb2d6, 'az')       # (the snow guard)
    # a box of louvres at the top of one bay
    z0, z1 = RIB[6] + 0.65, RIB[7] - 0.65; xa, xb = -2619.0, RID0
    k.face('metal', [(xa, z0, WY(xa)), (xa, z1, WY(xa)), (xa, z1, WY(xa) + 1.2), (xa, z0, WY(xa) + 1.2)], 0x8f8a80, (-1, 0, 0)); sheet(k, [(xa, z0, WY(xa) + 1.2), (xa, z1, WY(xa) + 1.2), (xb, z1, WY(xa) + 1.9), (xb, z0, WY(xa) + 1.9)], 0x5a93c0)
    for i in range(6): f.bar('metal', (xa - 0.04, z0, WY(xa) + 0.12 + i * 0.18), (xa - 0.04, z1, WY(xa) + 0.12 + i * 0.18), 0.08, 0.06, 0x5d5a55, 'az')
    # ---- the ribs: deep beams that run out over the flat roof to a point
    for z in RIB:
        high = HA < z < HB; a, b = z - 0.65, z + 0.65; T = lambda x: WY(x) + 1.45; B = lambda x: EY(x) + 1.45; tip, tail = FOOT - 2.55, RID1 + (54.5 + 1.45 - 49.62) / 0.418
        mids = lambda x0, x1, n: [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        if high:
            W = mids(tip, RID0, 4); E = mids(RID1, tail, 3)
            for x0, x1 in zip(W, W[1:]): rib(k, x0, x1, a, b, T(x0), T(x1), max(49.6, WY(x0)) if x0 >= FOOT else 49.6, WY(x1), NAVY)
            for x0, x1 in zip(E, E[1:]): rib(k, x0, x1, a, b, B(x0), B(x1), max(49.6, EY(x0)) if x0 <= BACK else 49.6, EY(x1) if x1 <= BACK else 49.6, NAVY)
        else:
            top = LOW + 0.95; xw, xe = FOOT + (top - 1.45 - 50) / 0.6543, RID1 + (54.5 + 1.45 - top) / 0.418
            W = [tip, FOOT, (FOOT + xw) / 2, xw, LW, (LW + LE) / 2, LE, xe, BACK, tail]
            Y = lambda x: T(x) if x <= xw else top if x <= xe else B(x)
            U = lambda x: 49.6 if x < FOOT or x > BACK else WY(x) if x < LW else LOW if x < LE else EY(x)
            W = sorted(set(W))
            for x0, x1 in zip(W, W[1:]): rib(k, x0, x1, a, b, Y(x0), Y(x1), U(x0), U(x1), NAVY)
        if round((z - RIB[0]) / 9) % 2:                                          # (a ladder beside every other rib)
            x0, x1 = FOOT + 0.6, (RID0 if high else LW) - 0.4
            for s in (0.75, 1.15): f.bar('metal', (x0, b + s, WY(x0) + 0.1), (x1, b + s, WY(x1) + 0.1), 0.04, 0.04, 0x2f6ea6, 'az')
            n = round((x1 - x0) / 0.8)
            for i in range(n): x = x0 + (x1 - x0) * (i + 0.5) / n; f.bar('metal', (x, b + 0.75, WY(x) + 0.1), (x, b + 1.15, WY(x) + 0.1), 0.04, 0.03, 0x2f6ea6, 'az')
    # ---- the ridge: a long box standing over the slope, its red lights, a mast at its north end
    for z0, z1 in spans(HA, HB, 9):
        k.face('metal', [(RID0, z0, WY(RID0)), (RID0, z1, WY(RID0)), (RID0, z1, RTOP), (RID0, z0, RTOP)], wear(NAVY), (-1, 0, 0))
        for y0, y1 in ((EY(RID1), 59.0), (59.0, RTOP)): k.face('metal', [(RID1, z0, y0), (RID1, z1, y0), (RID1, z1, y1), (RID1, z0, y1)], wear(NAVY), (1, 0, 0))
        k.face('metal', [(RID0, z0, RTOP), (RID0, z1, RTOP), (RID1, z1, RTOP), (RID1, z0, RTOP)], 0x3c6ea6, (0, 0, 1))
    for z in (HA + 3, 5180, 5225, 5260, HB - 0.6): f.lathe('metal', -2614.8, z, [(0.05, RTOP), (0.05, RTOP + 0.7), (0.14, RTOP + 0.72), (0.14, RTOP + 0.95)], 0x5a5f66, 6); f.box('lamp', -2614.93, -2614.67, z - 0.13, z + 0.13, RTOP + 0.95, RTOP + 1.2, RED, '', True)
    f.lathe('metal', -2614.8, HA + 1.0, [(0.16, RTOP), (0.12, RTOP + 2.6), (0.05, RTOP + 2.7), (0.03, RTOP + 5.2)], GREY, 6)
    for a in (0, 2.1, 4.2): x, z = -2614.8 + 0.42 * math.cos(a), HA + 1.0 + 0.42 * math.sin(a); f.box('metal', x - 0.13, x + 0.13, z - 0.1, z + 0.1, RTOP + 0.8, RTOP + 2.5, WHITE, '')
    for z in (5171, 5243): f.lathe('metal', -2614.8, z, [(0.05, RTOP), (0.025, RTOP + 4.6)], GREY, 5)
    # ---- the high roof's two gables over the low bays
    for z, s in ((HA, -1), (HB, 1)):
        plate(k, 'metal', [(LW, LOW), (LW + 2.2, LOW), (RID0, WY(RID0) - 1.45), (RID0, WY(RID0))], z + s * 0.02, NAVY, s)
        plate(k, 'plaster', [(LW + 2.2, LOW), (LW + 4.0, LOW), (RID0, WY(RID0) - 2.65), (RID0, WY(RID0) - 1.45)], z + s * 0.02, PALE, s)
        plate(k, 'metal', [(LW + 4.0, LOW), (LE, LOW), (RID1, 54.5), (RID1, RTOP), (RID0, RTOP), (RID0, WY(RID0) - 2.65)], z + s * 0.02, dim(NAVY, 0.72), s)
    # ---- the flat roofs: the front, the low ends, the back
    flat(k, 'concrete', [(FX + 0.6, ZA + 0.4), (FOOT, ZA + 0.4), (FOOT, ZB), (FX + 0.6, ZB)], 49.6, wear(FELT, 0.07), cell=9)
    for z0, z1 in ((5164.0, 5190.0), (5262.0, 5270.0), (5293.0, 5319.0)): flat(k, 'concrete', [(FX + 0.65, z0), (-2633.8, z0), (-2633.8, z1), (FX + 0.65, z1)], 49.62, FELT2)
    for z0, z1 in ((ZA + 0.4, HA), (HB, ZB - 0.4)): flat(k, 'concrete', [(LW, z0), (LE, z0), (LE, z1), (LW, z1)], LOW, wear(FELT), cell=6)
    for x0, z0 in ((-2620.0, 5130.6), (-2620.2, 5301.6), (-2620.2, 5310.6)):     # (their glass pyramids)
        r = 1.65; k.box('metal', x0 - r - 0.1, x0 + r + 0.1, z0 - r - 0.1, z0 + r + 0.1, LOW, LOW + 0.35, GREY, 'b')
        C = [(x0 - r, z0 - r), (x0 + r, z0 - r), (x0 + r, z0 + r), (x0 - r, z0 + r)]; A = (x0, z0, LOW + 1.75)
        for (a, b), (c, d) in zip(C, C[1:] + C[:1]):
            k.face('glass', [(a, b, LOW + 0.35), (c, d, LOW + 0.35), A], lambda x, z, y: 0xc9dbe6 if y > LOW + 1 else 0x7f9db4, ((a + c) / 2 - x0, (b + d) / 2 - z0, 1))
            f.bar('metal', (a, b, LOW + 0.37), A, 0.07, 0.07, WHITE, 'az')
            for t in (0.33, 0.67): f.bar('metal', (a + (c - a) * t, b + (d - b) * t, LOW + 0.37), A, 0.04, 0.04, WHITE, 'az')
            f.bar('metal', (a, b, LOW + 0.4), (c, d, LOW + 0.4), 0.08, 0.08, WHITE, 'az')
    flat(k, 'concrete', [(BACK, ZA + 0.4), (-2594.9, ZA + 0.4), (-2594.9, ZB), (BACK, ZB)], 49.6, wear(FELT), cell=9)
    flat(k, 'concrete', [(-2594.5, 5123.5), (-2587.8, 5123.5), (-2587.8, ZB), (-2594.5, ZB)], 49.2, wear(FELT), cell=9)
    prism(k, 'metal', [(-2594.9, 49.2), (-2594.9, 50.45), (-2594.5, 50.45), (-2594.5, 49.2)], 5152, 5290, 0x2f7fc0)
    k.box('plaster', -2602.0, -2590.6, 5188.5, 5217.0, 49.2, 53.1, wear(PALE, 0.02), 'b'); flat(k, 'concrete', [(-2601.8, 5188.7), (-2590.8, 5188.7), (-2590.8, 5216.8), (-2601.8, 5216.8)], 53.12, wear(FELT))
    for x, z in ((-2598, 5193), (-2594, 5199), (-2598.4, 5209), (-2593.4, 5212.5)): f.box('metal', x - 0.7, x + 0.7, z - 0.7, z + 0.7, 53.1, 53.6, WHITE)
    for x, z, a, b, h in ((-2599, 5226, 1.6, 4.4, 2.1), (-2598.6, 5238, 1.2, 2.4, 1.5), (-2591, 5262, 1.3, 1.3, 1.1), (-2600, 5164, 1.1, 1.9, 1.3)): f.box('metal', x - a, x + a, z - b, z + b, 49.4, 49.6 + h, GREY); f.box('metal', x - a - 0.05, x + a + 0.05, z - b + 0.2, z + b - 0.2, 49.8, 49.3 + h, 0x5d646c)
    # the coolers at the south end: two long frames with five fans each
    for z0, z1 in ((5296.8, 5304.9), (5306.9, 5315.0)):
        for x in (-2615.4, -2613.4):
            for z in (z0, (z0 + z1) / 2, z1): f.bar('metal', (x, z, LOW), (x, z, 54.5), 0.12, 0.12, GREY, 'az')
        k.box('metal', -2615.6, -2613.2, z0 - 0.1, z1 + 0.1, 54.5, 55.6, 0x8c959e, '')
        for i in range(5): z = z0 + (z1 - z0) * (i + 0.5) / 5; f.lathe('metal', -2614.4, z, [(0.72, 55.6), (0.72, 55.85), (0.6, 55.85), (0.6, 55.7)], 0x2f3338, 10)
        f.tube('metal', [(-2615.9, z0, 54.2), (-2615.9, z1, 54.2)], 0.12, WHITE)
    for z in range(5130, 5318, 13): f.lathe('metal', -2637.2 + 1.3 * math.sin(z), z, [(0.13, 49.6), (0.13, 50.1), (0.22, 50.12), (0.05, 50.3)], 0x6d737b, 6)
    # ---- the parapet: dark blue over the orange band
    rim = [(FX - 0.06, 49.82), (FX + 0.1, 50.32), (FX + 0.55, 50.32), (FX + 0.55, 49.6)]
    for z0, z1 in spans(ZA, ZB, 9): prism(k, 'metal', rim, z0, z1, NAVY, ends=False, top=0x3c6ea6)
    prism(k, 'metal', [(FX - 0.06, 49.82), (FX + 0.1, 50.0), (FX + 0.55, 50.0), (FX + 0.55, 49.3)], ZB, ZC, STEEL)
    prism(k, 'metal', [(FX - 0.06, 49.82), (FX + 0.1, 50.32), (FX + 0.55, 50.32), (FX + 0.55, 49.3)], ZB - 0.4, ZB, NAVY)
    e = [5121.6 + 4.5 * i for i in range(46)] + [ZC]
    for i, (a, b) in enumerate(zip(e, e[1:])):
        cuts = [a, 5132.85, b] if a < 5132.0 < b else [a, 5311.1, b] if a < 5311.1 < b else [a, b]
        for c, d in zip(cuts, cuts[1:]):
            col = AMBER if (5130 < c and d < 5133) or c >= 5311 else dim(ORANGE, 0.95 + 0.09 * math.sin(i * 2.7))
            k.box('plaster', FX - 0.02, FX + 0.1, c + 0.02, d - 0.02, 48.12, 49.8, col, 'be'); k.face('metal', [(FX - 0.02, c + 0.02, 48.12), (FX - 0.02, d - 0.02, 48.12), (FX + 0.5, d - 0.02, 48.12), (FX + 0.5, c + 0.02, 48.12)], dim(col, 0.7), (0, 0, -1))
    k.face('metal', [(FX + 0.09, ZA, 48.12), (FX + 0.09, ZC, 48.12), (FX + 0.09, ZC, 49.85), (FX + 0.09, ZA, 49.85)], BLACK, (-1, 0, 0))
    F = Front(k, (FX, ZA), (FX, ZC), 50, 45, ORANGE, proud=0.03); Ff = Front(f, (FX, ZA), (FX, ZC), 50, 45, ORANGE, proud=0.03); s = lambda z: z - ZA
    F.sign(s(5257.3), 48.42, 'TALLINNA LENNUJAAM', 1.08, WHITE, 0.16, font=BOLD); Ff.sign(s(5297.0), 48.72, 'Departures', 0.42, WHITE, 0.05); Ff.sign(s(5151.0), 48.72, 'Arrivals', 0.42, WHITE, 0.05)
    q = [(0, .3), (.25, .9), (.1, 1.2), (.45, .2), (.7, .5), (.9, .25), (1.2, .55), (1.35, .3), (1.9, .5), (1.6, 1.15), (1.75, .1), (2.2, .4), (2.6, .3), (3.0, .62), (3.4, .45)]     # (Lennart Meri's hand)
    for (a, b), (c, d) in zip(q, q[1:]): f.bar('metal', (FX - 0.06, 5246.0 + a, 48.25 + b * 0.9), (FX - 0.06, 5246.0 + c, 48.25 + d * 0.9), 0.05, 0.05, 0x4a2a5c, 'az')
    # ---- under the band: the glass, and the arcade before the doors
    G = -2641.45
    for n, (a, b) in enumerate(((ZA + 0.3, WAY0), (WAY1, ZC))): panes(k, f, (G, a), (G, b), (-1, 0), DECK, 48.12, seed=11 + n, rail=(47.2,), glow=0.75)
    k.box('metal', G - 0.3, G + 0.2, ZA, ZA + 0.3, DECK, 48.12, STEEL)
    for z in (WAY0, WAY1): panes(k, f, (G, z), (WALLX, z), (0, 1 if z == WAY0 else -1), DECK, 48.12, seed=int(z), rail=(47.2,), glow=0.7)
    flat(k, 'metal', [(FX + 0.1, WAY0), (WALLX, WAY0), (WALLX, WAY1), (FX + 0.1, WAY1)], 48.12, 0x33363d, -1, cell=9); flat(k, 'metal', [(FX, ZA), (G, ZA), (G, WAY0), (FX, WAY0)], 48.12, 0x33363d, -1); flat(k, 'metal', [(FX, WAY1), (G, WAY1), (G, ZC), (FX, ZC)], 48.12, 0x33363d, -1)
    flat(k, 'pavers', [(FX, WAY0), (WALLX, WAY0), (WALLX, WAY1), (FX, WAY1)], DECK + 0.03, 0xb9a79c, cell=6)
    doors = DOORS; wave0, wave1 = 5264.0, 5291.5; at = WAY0
    for i, z in enumerate(doors):
        panes(k, f, (WALLX, at), (WALLX, z - 3), (-1, 0), DECK, 48.12, seed=40 + i, rail=(47.0,), glow=0.9); at = z + 3; portal(k, f, z)
    panes(k, f, (WALLX, at), (WALLX, wave0), (-1, 0), DECK, 48.12, seed=47, rail=(47.0,), glow=0.9)
    panes(k, f, (WALLX, wave1), (WALLX, WAY1), (-1, 0), DECK, 48.12, seed=48, rail=(47.0,), glow=0.9)
    # the dark panels with their orange wave
    h = lambda z: 45.55 + 0.85 * math.exp(-((z - 5270) / 7) ** 2) + 0.2 * math.sin(z * 0.35)
    for a, b in spans(wave0, wave1, 2.75):
        for c, d in spans(a + 0.02, b - 0.02, 1.4):
            k.face('plaster', [(WALLX, c, DECK), (WALLX, d, DECK), (WALLX, d, h(d)), (WALLX, c, h(c))], ORANGE, (-1, 0, 0)); k.face('plaster', [(WALLX, c, h(c)), (WALLX, d, h(d)), (WALLX, d, 48.12), (WALLX, c, 48.12)], 0x3b3a40, (-1, 0, 0))
        f.box('metal', WALLX - 0.02, WALLX + 0.02, b - 0.03, b + 0.03, DECK, 48.12, BLACK, 'be')
    W = Front(f, (WALLX, wave0), (WALLX, wave1), 48, 45, ORANGE, proud=0.0); W.sign(4.6, 46.02, 'Väljumised', 0.42, WHITE, 0.02); W.sign(6.6, 45.5, 'Departures', 0.36, 0xf3b9a0, 0.02); f.box('metal', WALLX - 0.03, WALLX, 5272.0, 5273.0, 46.1, 47.1, AMBER, 'be')
    for z in RIB:                                                                # the columns with their wide dark heads
        z += 4.5
        if not WAY0 + 1 < z < WAY1 - 1: continue
        k.box('plaster', FX + 0.25, FX + 0.95, z - 0.45, z + 0.45, DECK, 47.0, 0x54433e, 'bt')
        x0, x1 = FX + 0.25, FX + 0.95
        for sg in (-1, 1): k.face('plaster', [(x0, z + sg * 0.45, 47.0), (x1, z + sg * 0.45, 47.0), (x1, z + sg * 1.75, 48.12), (x0, z + sg * 1.75, 48.12)], 0x4a3b37, (0, sg, -1))
        for x, sg in ((x0, -1), (x1, 1)): k.face('plaster', [(x, z - 0.45, 47.0), (x, z + 0.45, 47.0), (x, z + 1.75, 48.12), (x, z - 1.75, 48.12)], 0x5e4b45, (sg, 0, 0))
    for i, z in enumerate(range(int(WAY0) + 2, int(WAY1), 3)):                       # (ceiling lights, benches, bins, bollards)
        f.box('lamp', FX + 1.9, FX + 2.2, z - 0.15, z + 0.15, 48.09, 48.12, LAMP, 't', True)
        clear = all(abs(z - d) > 5.5 for d in DOORS)
        if i % 4 == 1 and clear: f.box('wood', WALLX - 0.75, WALLX - 0.25, z - 1.1, z + 1.1, DECK + 0.4, DECK + 0.48, 0x8a5a44, ''); [f.box('metal', WALLX - 0.7, WALLX - 0.3, z + o - 0.05, z + o + 0.05, DECK, DECK + 0.4, WHITE) for o in (-0.9, 0.9)]
        if i % 4 == 3 and clear: f.lathe('metal', WALLX - 0.6, z + 1, [(0.24, DECK), (0.24, DECK + 0.8), (0.27, DECK + 0.82), (0.2, DECK + 0.95)], 0x9aa0a6, 8)
        for o in (0, 1.5):
            if all(abs(z + o - d) > 3.6 for d in DOORS): f.lathe('metal', FX - 0.12, z + o, [(0.07, DECK), (0.07, DECK + 0.85), (0.05, DECK + 0.9)], BLACK, 6)
    ends(k, f)


BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def rib(k, x0, x1, z0, z1, t0, t1, b0, b1, col):
    """A length of a roof rib: its top from t0 to t1, its sides down to b0 and b1."""
    k.face('metal', [(x0, z0, t0), (x0, z1, t0), (x1, z1, t1), (x1, z0, t1)], dim(col, 1.25), (0, 0, 1))
    for z, s in ((z0, -1), (z1, 1)): k.face('metal', [(x0, z, min(t0, b0)), (x1, z, min(t1, b1)), (x1, z, t1), (x0, z, t0)], col, (0, s, 0))


def roofglass(k, f, x0, x1, z0, z1):
    """A window lying in the slope: its raised frame, seven panes by three."""
    L = lambda x, h: WY(x) + h
    k.face('glass', [(x0, z0, L(x0, 0.14)), (x0, z1, L(x0, 0.14)), (x1, z1, L(x1, 0.14)), (x1, z0, L(x1, 0.14))], lambda x, z, y: 0x9cc4cf if x > x0 + 1 else 0x567c92, (0, 0, 1))
    for z, s in ((z0, 1), (z1, -1)): k.face('metal', [(x0, z, L(x0, 0)), (x1, z, L(x1, 0)), (x1, z, L(x1, 0.2)), (x0, z, L(x0, 0.2))], GREY, (0, s, 0))
    for x, s in ((x0, -1), (x1, 1)): k.face('metal', [(x, z0, L(x, 0)), (x, z1, L(x, 0)), (x, z1, L(x, 0.2)), (x, z0, L(x, 0.2))], GREY, (s, 0, 0))
    for i in range(8): z = z0 + 0.04 + (z1 - z0 - 0.08) * i / 7; f.bar('metal', (x0, z, L(x0, 0.18)), (x1, z, L(x1, 0.18)), 0.07, 0.06, 0xb9d3dc, 'az')
    for i in range(4): x = x0 + (x1 - x0) * i / 3; f.bar('metal', (x, z0, L(x, 0.18)), (x, z1, L(x, 0.18)), 0.07, 0.06, 0xb9d3dc, 'az')


def portal(k, f, z):
    """A glass porch before the back wall, open from side to side: a car goes in through it."""
    x0, x1, a, b, h = WALLX - 1.7, WALLX, z - 3, z + 3, 47.55
    for zz, s in ((a, -1), (b, 1)):
        panes(k, f, (x0, zz), (x1, zz), (0, s), DECK, h, 1.7, glow=0.9, seed=int(zz)); k.face('glass', [(x0, zz - s * 0.06, DECK), (x1, zz - s * 0.06, DECK), (x1, zz - s * 0.06, h), (x0, zz - s * 0.06, h)], lambda x, q, y: 0xd9c3a0 if y > 46 else 0x8f8a84, (0, -s, 0))
        k.box('metal', x0 - 0.06, x0 + 0.06, zz - 0.09, zz + 0.09, DECK, h, STEEL, 'bt')
    k.box('metal', x0 - 0.12, x1, a - 0.1, b + 0.1, h, h + 0.25, STEEL, ''); k.box('metal', x0 - 0.1, x0 + 0.1, a, b, HEAD, h, STEEL, 't'); k.face('metal', [(x0, a, h - 0.02), (x1, a, h - 0.02), (x1, b, h - 0.02), (x0, b, h - 0.02)], 0x6a6f78, (0, 0, -1))
    f.box('metal', x0 - 0.5, x0 - 0.42, b + 0.4, b + 1.4, 46.9, 47.35, AMBER, '')


def ends(k, f):
    """Its two ends, its side to the runway, the south terrace and the low house beside it."""
    S = [(FX, 50.32), (FOOT + 0.3, 50.32), (LW, LOW + 0.5), (LE, LOW + 0.5), (BACK, 50.35), (-2594.6, 50.35)]
    base = lambda x, z: ground(x, z) - 0.4
    under = lambda y, a, b: Polygon([(x, h - 1.55) for x, h in S] + [(S[-1][0], 0), (S[0][0], 0)]).intersection(Polygon([(a, y), (b, y), (b, 99), (a, 99)]))
    for z, s in ((ZA, -1), (ZB, 1)):                                              # the dark fascia following the roof, a pale one under it
        o = s * 0.05
        for (a, ya), (b, yb) in zip(S, S[1:]):
            k.face('metal', [(a, z + o, ya - 0.75), (b, z + o, yb - 0.75), (b, z + o, yb), (a, z + o, ya)], NAVY, (0, s, 0))
            k.face('metal', [(a, z + o, ya), (b, z + o, yb), (b, z - s * 0.4, yb), (a, z - s * 0.4, ya)], 0x3c6ea6, (0, 0, 1)); k.face('metal', [(a, z - s * 0.4, ya - 0.6), (b, z - s * 0.4, yb - 0.6), (b, z - s * 0.4, yb), (a, z - s * 0.4, ya)], NAVY, (0, -s, 0))
            if yb > 50.4 or ya > 50.4: k.face('plaster', [(a, z + o * 0.6, ya - 1.6), (b, z + o * 0.6, yb - 1.6), (b, z + o * 0.6, yb - 0.75), (a, z + o * 0.6, ya - 0.75)], PALE, (0, s, 0))
    # the north end: glass over a wall of concrete, to the lower ground
    for a, b in spans(-2633.9, -2603.0, 6.2):
        k.face('concrete', [(a, ZA, base(a, ZA)), (b, ZA, base(b, ZA)), (b, ZA, 44.4), (a, ZA, 44.4)], wear(CONC, 0.03), (0, -1, 0))
    k.box('metal', -2633.9, -2602.0, ZA - 0.25, ZA, 44.4, 44.9, WHITE, ''); panes(k, f, (-2602.0, ZA), (-2633.9, ZA), (0, -1), 44.9, 48.75, 2.4, seed=21, rail=(46.9,), glow=0.6)
    plate(k, 'metal', under(48.75, -2633.9, -2602.0), ZA, 0x3d4148, -1)
    panes(k, f, (LE + 0.6, ZA - 0.02), (LW - 0.6, ZA - 0.02), (0, -1), 50.3, 52.1, 2.2, seed=22, glow=0.8, foot=0)
    k.box('metal', -2602.6, -2594.9, 5117.9, ZA + 0.4, 40.9, 50.2, 0xa9adb2, 'b'); k.box('plaster', -2602.7, -2598.6, 5117.8, 5117.95, 41.1, 49.4, ORANGE, 'bs'); k.box('plaster', -2598.5, -2594.8, 5117.8, 5117.95, 41.1, 49.4, AMBER, 'bs')
    flat(k, 'concrete', [(-2602.4, 5118.1), (-2595.1, 5118.1), (-2595.1, ZA), (-2602.4, ZA)], 50.22, FELT)
    # the side to the runway
    for a, b in spans(5121.5, ZC + 2.7, 7.4):
        g0, g1 = base(-2587, a), base(-2587, b)
        k.face('concrete', [(-2587.5, a, g0), (-2587.5, b, g1), (-2587.5, b, 44.2), (-2587.5, a, 44.2)], wear(0x8d9198, 0.04), (1, 0, 0))
        k.face('metal', [(-2587.5, a, 48.3), (-2587.5, b, 48.3), (-2587.5, b, 49.6), (-2587.5, a, 49.6)], 0x4a5058, (1, 0, 0)); k.face('metal', [(-2587.5, a, 44.2), (-2587.5, b, 44.2), (-2587.5, b, 45.1), (-2587.5, a, 45.1)], 0x5b6169, (1, 0, 0))
        k.box('metal', -2587.9, -2587.45, a, b, 49.6, 49.72, GREY, 'b')
    for a, b, q in ((ZA, 5213.0, 31), (5246.4, ZC + 2.7, 32)): panes(k, f, (-2587.5, b), (-2587.5, a), (1, 0), 45.1, 48.3, 2.4, seed=q, glow=0.55, foot=0)
    for i, z in enumerate((5131, 5144, 5158, 5171, 5184, 5197, 5257, 5270, 5284, 5298, 5312)):                                                   # (its gates for the luggage)
        g = ground(-2587, z); k.box('metal', -2587.6, -2587.35, z - 1.9, z + 1.9, g, 43.7, (0x59616a, 0x6b737c, 0xb7bcc0)[i % 3], 'bw')
        for j in range(5): f.box('metal', -2587.4, -2587.3, z - 1.9, z + 1.9, g + 0.45 * (j + 1), g + 0.45 * (j + 1) + 0.04, 0x3f454c, 'w')
    k.face('metal', [(-2587.5, 5123.5, 40), (-2595.2, 5123.5, 40), (-2595.2, 5123.5, 49.7), (-2587.5, 5123.5, 49.7)], 0x6b7178, (0, -1, 0)); k.face('metal', [(-2595.1, ZA - 0.5, 40), (-2595.1, 5123.5, 40), (-2595.1, 5123.5, 50.2), (-2595.1, ZA - 0.5, 50.2)], 0x8d9198, (1, 0, 0))
    # ---- the south: a lower house of dark panels over glass, a white frame at its corner, the terrace with its glass rail
    flat(k, 'concrete', [(FX + 0.5, ZB), (-2587.8, ZB), (-2587.8, ZC - 0.3), (FX + 0.5, ZC - 0.3)], 49.3, wear(0x5b5f66, 0.05), cell=7)
    x0, x1 = -2631.5, -2587.6; k.face('metal', [(x0, ZC, 48.35), (x1, ZC, 48.35), (x1, ZC, 49.75), (x0, ZC, 49.75)], 0x434a54, (0, 1, 0)); k.box('metal', FX + 0.4, x1, ZC - 0.3, ZC + 0.02, 49.6, 49.75, 0x525a65, 'b')
    for a, b in spans(x0, x1, 2.2): f.box('metal', b - 0.03, b + 0.03, ZC, ZC + 0.05, 48.35, 49.6, 0x2c323a, 'bn')
    panes(k, f, (x0, ZC), (x1, ZC), (0, 1), 45.35, 48.35, 2.2, seed=33, rail=(47.3,), glow=0.95)
    panes(k, f, (FX + 1.0, ZC - 0.9), (x0 - 0.6, ZC - 0.9), (0, 1), 45.35, 48.9, 2.2, seed=34, glow=0.95)
    fr = [(FX - 0.02, 49.75), (-2632.4, 49.75), (-2630.6, 45.35), (-2631.5, 45.35), (-2633.0, 49.0), (FX + 0.98, 49.0), (FX + 0.98, 45.35), (FX - 0.02, 45.35)]
    plate(k, 'plaster', fr, ZC + 0.12, WHITE, 1)
    for a, b, n in (((-2632.4, 49.75), (-2630.6, 45.35), (1, 0, 0.4)), ((FX + 0.98, 49.0), (-2633.0, 49.0), (0, 0, -1)), ((-2633.0, 49.0), (-2631.5, 45.35), (-1, 0, -0.4)), ((FX - 0.02, 49.75), (-2632.4, 49.75), (0, 0, 1)), ((FX + 0.98, 45.35), (FX + 0.98, 49.0), (1, 0, 0))):
        k.face('plaster', [(a[0], ZC + 0.12, a[1]), (b[0], ZC + 0.12, b[1]), (b[0], ZC - 0.9, b[1]), (a[0], ZC - 0.9, a[1])], WHITE, n)
    k.face('plaster', [(FX - 0.02, ZC - 0.9, 45.35), (FX - 0.02, ZC + 0.12, 45.35), (FX - 0.02, ZC + 0.12, 49.75), (FX - 0.02, ZC - 0.9, 49.75)], WHITE, (-1, 0, 0))
    T0, T1 = ZC, 5331.0; flat(k, 'concrete', [(-2640.4, T0), (-2587.6, T0), (-2587.6, 5329.5), (-2610.6, 5329.5), (-2610.6, T1), (-2640.4, T1)], 45.32, PALE, cell=5)
    for a, b in spans(-2640.4, -2610.6, 5):
        k.face('plaster', [(a, T1, 44.6), (b, T1, 44.6), (b, T1, 45.4), (a, T1, 45.4)], WHITE, (0, 1, 0)); k.face('plaster', [(a, T1, 44.6), (b, T1, 44.6), (b, T0 + 0.8, 44.6), (a, T0 + 0.8, 44.6)], CONC, (0, 0, -1))
        k.face('concrete', [(a, T0 + 0.8, base(a, T0 + 1)), (b, T0 + 0.8, base(b, T0 + 1)), (b, T0 + 0.8, 44.6), (a, T0 + 0.8, 44.6)], wear(CONCD, 0.05), (0, 1, 0))
        k.face('glass', [(a + 0.05, T1 - 0.1, 45.45), (b - 0.05, T1 - 0.1, 45.45), (b - 0.05, T1 - 0.1, 46.35), (a + 0.05, T1 - 0.1, 46.35)], 0x9fc0c4, (0, 1, 0)); k.face('glass', [(a + 0.05, T1 - 0.12, 45.45), (b - 0.05, T1 - 0.12, 45.45), (b - 0.05, T1 - 0.12, 46.35), (a + 0.05, T1 - 0.12, 46.35)], 0x9fc0c4, (0, -1, 0))
        f.box('concrete', b - 0.25, b + 0.25, T1 - 0.7, T1 - 0.2, base(b, T1), 44.6, CONC, 'bt')
    f.bar('metal', (-2640.4, T1 - 0.11, 46.4), (-2610.6, T1 - 0.11, 46.4), 0.06, 0.05, GREY, 'az')
    for i, x in enumerate((-2636.5, -2632.0, -2626.5, -2621.0, -2616.0)):             # (tables, chairs, two parasols down for the winter)
        f.lathe('metal', x, 5329.2, [(0.25, 45.32), (0.04, 45.36), (0.04, 46.02), (0.42, 46.04), (0.42, 46.08)], 0x6f8f7a, 8)
        for a in range(3): q = a * 2.1 + i; u, v = x + 0.85 * math.cos(q), 5329.2 + 0.85 * math.sin(q); f.box('metal', u - 0.22, u + 0.22, v - 0.22, v + 0.22, 45.74, 45.8, 0x7fa089, ''); f.box('metal', x + 1.05 * math.cos(q) - 0.2, x + 1.05 * math.cos(q) + 0.2, 5329.2 + 1.05 * math.sin(q) - 0.05, 5329.2 + 1.05 * math.sin(q) + 0.05, 45.8, 46.25, 0x7fa089, '')
        if i % 2: f.lathe('plaster', x + 0.6, 5328.3, [(0.03, 45.32), (0.03, 46.0), (0.13, 46.05), (0.09, 47.6), (0.001, 47.8)], 0xe9c89a, 6)
    # the roof terrace behind the glass lounge, up there, and the iron stair winding down from it
    flat(k, 'concrete', [(-2630.0, ZB + 0.1), (-2609.3, ZB + 0.1), (-2609.3, 5324.6), (-2630.0, 5324.6)], 49.36, 0xe0d8c6)
    panes(k, f, (LW + 0.6, ZB + 0.03), (LE - 0.4, ZB + 0.03), (0, 1), 49.4, 52.15, 2.2, seed=36, glow=1.0, rail=(51.4,), foot=0)
    plate(k, 'metal', under(49.2, FOOT, -2594.6), ZB + 0.01, 0x3d4148, 1)
    for a, b in spans(-2630.0, -2610.0, 2.5): k.face('glass', [(a + 0.04, 5324.6, 49.4), (b - 0.04, 5324.6, 49.4), (b - 0.04, 5324.6, 50.45), (a + 0.04, 5324.6, 50.45)], 0x9fc0c4, (0, 1, 0))
    for i in range(18):
        a = i * 0.55; y = 45.4 + i * 0.24; c, s = math.cos(a), math.sin(a); u, v = -2608.0, 5328.6; f.face('metal', [(u + 0.1 * c, v + 0.1 * s, y), (u + 1.15 * c, v + 1.15 * s, y), (u + 1.15 * math.cos(a + 0.55), v + 1.15 * math.sin(a + 0.55), y)], BLACK, (0, 0, 1)); f.bar('metal', (u + 1.15 * c, v + 1.15 * s, y), (u + 1.15 * c, v + 1.15 * s, y + 1.0), 0.03, 0.03, BLACK, 'az')
    f.lathe('metal', -2608.0, 5328.6, [(0.08, 45.3), (0.08, 50.6)], BLACK, 6); f.tube('metal', [(-2608.0 + 1.15 * math.cos(i * 0.55), 5328.6 + 1.15 * math.sin(i * 0.55), 46.4 + i * 0.24) for i in range(18)], 0.03, BLACK, 4)
    # the low house for the guests of honour
    a0, a1, b0, b1 = -2610.5, -2587.7, 5329.5, 5337.0
    k.box('concrete', a0, a1, b0, b1, 40.0, 44.1, wear(CONC, 0.04), 'bt'); k.box('plaster', a0 - 0.25, a1 + 0.25, b0, b1 + 0.35, 44.1, 45.0, WHITE, ''); flat(k, 'concrete', [(a0, b0 + 0.2), (a1, b0 + 0.2), (a1, b1), (a0, b1)], 45.02, wear(FELT2, 0.05))
    panes(k, f, (a0 + 1.2, b1 + 0.02), (a0 + 9.5, b1 + 0.02), (0, 1), ground(-2605, 5338) + 0.05, 43.6, 2.0, seed=41, glow=0.8, rail=(42.7,)); panes(k, f, (a0 + 13.0, b1 + 0.02), (a1 - 1.5, b1 + 0.02), (0, 1), 41.6, 43.4, 1.6, seed=42, glow=0.4)
    V = Front(f, (a0, b1 + 0.35), (a1, b1 + 0.35), 45, 44, WHITE, proud=0.0); V.sign(13.2, 44.32, 'Tallinn Airport', 0.42, 0x2f4a6a, 0.04)
    for z in (0, 1, 2): f.bar('sheet', (-2592.0 + z * 0.35, b1 + 0.42, 44.35 + z * 0.12), (-2591.0 + z * 0.35, b1 + 0.42, 44.75 + z * 0.05), 0.03, 0.12, AMBER)


# ================================================================ the pier
PO = (-2480.0, 5230.0)
PN, PS, PW, PE = 5213.3, 5246.1, -2587.5, -2397.1           # (its eaves, its ends)
RZ = 5229.7
JOINT = [-2522.5, -2482.5, -2442.5, -2402.5]
TRI = [-2582.0, -2562.0, -2542.5, -2502.5, -2462.5, -2422.5]
PROF = [(16.4, 48.35), (13.0, 50.42), (3.4, 55.9), (0.0, 56.72)]                       # (the section: metres from the ridge, height)
HIP = -2580.6


def py(d):
    for (a, ya), (b, yb) in zip(PROF, PROF[1:]):
        if d >= b: return ya + (yb - ya) * (a - d) / (a - b)
    return PROF[-1][1]


def pier(k, f):
    side = lambda s, d: RZ + s * d
    # ---- the roof: each length between two glass joints, its three-cornered windows let into it
    cuts = [PW, *JOINT, PE]
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            a += 1.35 if i else 0; b -= 1.35 if i < 4 else 0
            for (d0, y0), (d1, y1) in zip(PROF, PROF[1:]):
                run = math.hypot(d0 - d1, y1 - y0); holes = [Polygon([(x - 2.8, 0.15), (x + 2.8, 0.15), (x, 5.95)]) for x in TRI if a < x < b] if d0 == 13.0 else []
                if i == 0:                                                       # (the west end is a hip)
                    hx = lambda d: PW + (HIP - PW) * (PROF[0][0] - d) / PROF[0][0]; R = Polygon([(hx(d0), 0), (b, 0), (b, run), (hx(d1), run)])
                else: R = Polygon([(a, 0), (b, 0), (b, run), (a, run)])
                for h in holes: R = R.difference(h)
                P = lambda x, r: (x, side(s, d0 + (d1 - d0) * r / run), y0 + (y1 - y0) * r / run)
                Q = []
                for c, e in spans(a, b, 6.6): q = R.intersection(Polygon([(c, -1), (e, -1), (e, 99), (c, 99)])); Q += [g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > 0.01]
                for q in Q:
                    c = list(q.exterior.coords)[:-1]; T = [c] if len(c) == 4 else [list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(q).geoms]
                    for t in T: k.face('boards', [P(*p) for p in t], wear(BLUE if s > 0 else BLUED), (0, s * 0.5, 1), uv=[(r, x * 0.5) for x, r in t])
                for x in (TRI if d0 == 13.0 else []):
                    if a < x < b: trilight(k, f, lambda u, r, h=0.0, P=P: (lambda p: (p[0], p[1], p[2] + h))(P(x + u, r)))
            f.bar('metal', (a, side(s, 12.7), py(12.7) + 0.2), (b, side(s, 12.7), py(12.7) + 0.2), 0.05, 0.05, 0x7fb2d6, 'az')
            x0 = a if i else a + 1
            k.face('metal', [(x0 - (1 if not i else 0), side(s, 16.4), 48.05), (b, side(s, 16.4), 48.05), (b, side(s, 16.4), 48.37), (x0 - (1 if not i else 0), side(s, 16.4), 48.37)], NAVY, (0, s, 0))
            k.face('metal', [(a, side(s, 16.4), 48.05), (b, side(s, 16.4), 48.05), (b, side(s, 15.4), 48.05), (a, side(s, 15.4), 48.05)], STEEL, (0, 0, -1))
    # the hip over the hall's end, with its two windows
    for d in (-1, 1):
        k.face('boards', [(PW, RZ, 48.35), (PW, side(d, 16.4), 48.35), (HIP, RZ, 56.72)], wear(BLUE), (-1, 0, 1), uv=[(0, 0), (0, 8.2), (10.8, 0)])
        z = RZ + d * 3.3; q = lambda u, v: (PW + u * (HIP - PW), z + v, 48.35 + u * (56.72 - 48.35) + 0.08); k.face('glass', [q(0.08, -1.5), q(0.08, 1.5), q(0.34, 1.5), q(0.34, -1.5)], 0xa9c6d2, (-1, 0, 1))
        for v in (-1.5, -0.5, 0.5, 1.5): f.bar('metal', q(0.08, v), q(0.34, v), 0.06, 0.06, WHITE, 'az')
    # ---- the grey sails across the ridge, and the little cross roofs between some of them
    cross = [-2569.6, -2554.2, -2529.2] + [j + o for j in JOINT[:3] for o in (8.4, 31.6)]
    x = -2586.5 + 4.93 * 2
    fins = []
    while x < -2526: fins.append(x); x += 4.93
    for j in JOINT[:3]: fins += [j + 5.9 + 4.7 * i for i in range(7)]
    for x in fins:
        if min(abs(x - c) for c in cross) < 1.2 or min(abs(x - c) for c in JOINT) < 3.4: continue
        T = [(RZ - 3.4, py(3.4)), (RZ + 3.4, py(3.4)), (RZ, 57.85)]
        for q, s in ((x - 0.05, -1), (x + 0.05, 1)): k.face('plaster', [(q, z, y) for z, y in T], 0xb4bcc4, (s, 0, 0))
        for s in (-1, 1): k.face('boards', [(x + 0.05, RZ + s * 3.4, py(3.4)), (x + 3.4, RZ, py(0) + 0.03), (x + 0.05, RZ, 57.8)], wear(BLUE), (0.3, s, 1), uv=[(0, 0), (4.8, 1.7), (3.6, 0)])
    for x in cross:
        for s in (-1, 1):
            tip, l, r, mid = (x, RZ + s * 4.7, 57.45), (x - 2.2, RZ + s * 3.7, py(3.7)), (x + 2.2, RZ + s * 3.7, py(3.7)), (x, RZ, 56.95)
            for e, o in ((l, -1), (r, 1)): k.face('boards', [e, tip, mid], wear(0x62acd8), (o, 0, 1), uv=[(2.3, 0), (0, 2.2), (0, 0)]); k.face('boards', [e, mid, (x + o * 1.6, RZ, 56.74)], wear(0x4a98cc), (o, 0, 1), uv=[(2.3, 0), (0, 2), (1, 2)])
            k.face('plaster', [l, r, tip], 0xb4bcc4, (0, s, 0))
    # ---- the sun panels on the south slope
    P = lambda x, r: (x, RZ + 13 - 9.6 * r / 11.05, 50.42 + 5.48 * r / 11.05 + 0.14)
    for i, x0 in enumerate([-2559.2, -2539.6, *[j + o for j in JOINT[:3] for o in (5.2, 22.6)]]):
        n = 11 if i % 2 == 0 else 9; rows = [(1.6, 1, n), (3.3, 0, n + 1), (5.0, 3, n)] if i % 3 else [(1.6, 1, n), (3.3, 0, n + 1), (5.0, 5, 7)]
        for r, a, b in rows:
            u0, u1 = x0 + a * 1.03, x0 + b * 1.03; k.face('glass', [P(u0, r), P(u1, r), P(u1, r + 1.62), P(u0, r + 1.62)], 0x24345e, (0, 0.5, 1))
            for c in range(a, b + 1): f.bar('metal', P(x0 + c * 1.03, r), P(x0 + c * 1.03, r + 1.62), 0.05, 0.03, 0xb9c6d2, 'az')
            for q in (0, 0.81, 1.62): f.bar('metal', P(u0, r + q), P(u1, r + q), 0.05, 0.03, 0xb9c6d2, 'az')
    # ---- the glass joints: tall folded skylights over each pair of gates
    for x in JOINT: joint(k, f, x)
    # ---- the walls: a dark floor for the luggage, an amber band, the glass under the eaves
    for s in (-1, 1):
        z = side(s, 15.45); zb = side(s, 14.6)
        for a, b in spans(PW, PE, 6.4):
            g = lambda x: ground(x, z + s) - 0.4
            k.face('concrete', [(a, zb, g(a)), (b, zb, g(b)), (b, zb, 43.9), (a, zb, 43.9)], wear(0x8f949a, 0.05), (0, s, 0)); k.face('metal', [(a, zb, 43.9), (b, zb, 43.9), (b, z, 43.9), (a, z, 43.9)], 0x54585f, (0, 0, -1))
            k.face('plaster', [(a, z, 43.9), (b, z, 43.9), (b, z, 45.05), (a, z, 45.05)], wear(AMBER, 0.03), (0, s, 0))
        panes(k, f, (PW, z) if s > 0 else (PE, z), (PE, z) if s > 0 else (PW, z), (0, s), 45.05, 48.05, 2.0, seed=60 + s, glow=0.9, rail=(47.2,), foot=0)
        for i, x in enumerate(range(-2580, -2400, 9)):
            if min(abs(x - j) for j in JOINT) < 3.2: continue
            gy = ground(x, zb + s); c = (0x3f464e, 0xd6d6d0, 0x3f464e, 0x6b737c)[i % 4]; k.box('metal', x - 1.6, x + 1.6, zb - 0.05, zb + 0.05, gy, gy + 2.7, c, 'b'); f.box('concrete', x + 3.9, x + 4.4, side(s, 15.0) - 0.25, side(s, 15.0) + 0.25, gy - 0.3, 43.9, CONC, 'bt')
            if i % 3 == 0: f.box('lamp', x - 0.5, x + 0.5, z + s * 0.02 - 0.03, z + s * 0.02 + 0.03, 43.72, 43.82, LAMP, '', True)
    k.face('metal', [(PE, PN + 0.9, 40), (PE, PS - 0.9, 40), (PE, PS - 0.9, 48.2), (PE, PN + 0.9, 48.2)], 0x59626c, (1, 0, 0))
    plate_x(k, 'glass', [(PN + 0.9, 48.2), (PS - 0.9, 48.2), *[(RZ + d, y) for d, y in PROF[1:]], *[(RZ - d, y) for d, y in PROF[:0:-1]]], PE, lambda x, z, y: mixed(0x4f6a7c, WARM, max(0, min(0.7, (52 - y) / 5))), 1)
    # ---- its far end: a glass room under a black roof, TALLINN over it for those who land
    R = [(PE, 5220.0, 52.2), (-2375.6, 5223.4, 50.95), (-2375.6, 5236.8, 50.95), (PE, 5240.4, 52.2)]
    k.face('concrete', R, wear(FELT), (0, 0, 1))
    for (a, b, y), (c, d, w) in zip(R, R[1:]):
        L = math.hypot(c - a, d - b); n = ((d - b) / L, -(c - a) / L); g = 40.0
        k.face('metal', [(a, b, y - 1.0), (c, d, w - 1.0), (c, d, w + 0.12), (a, b, y + 0.12)], 0x41474f, (*n, 0)); k.face('concrete', [(a, b, g), (c, d, g), (c, d, 43.9), (a, b, 43.9)], wear(0x8f949a), (*n, 0)); w0, w1 = 5230.0 - ENDW / 2, 5230.0 + ENDW / 2
        for (p, q), (r, t) in ([((a, b), (a, w0)), ((a, w1), (c, d))] if a == c else [((a, b), (c, d))]):      # (its doors to the apron stand open)
            k.face('plaster', [(p, q, 43.9), (r, t, 43.9), (r, t, 45.0), (p, q, 45.0)], AMBER, (*n, 0)); panes(k, f, (p, q), (r, t), n, 45.0, min(y, w) - 1.0, 2.0, seed=int(L), glow=0.95, rail=(47.6,), foot=0)
        if a == c: panes(k, f, (a, w0), (a, w1), n, ENDH, min(y, w) - 1.0, 2.0, seed=5, glow=0.95, foot=0); k.face('plaster', [(a, w0, 43.9), (a, w1, 43.9), (a, w1, DECK + 0.02), (a, w0, DECK + 0.02)], AMBER, (*n, 0)); apron(k, f, a, w0, w1)
        if abs(y - w) > 0.5: k.face('glass', [(a, b, min(y, w) - 1.0), (c, d, min(y, w) - 1.0), (c, d, w - 1.0), (a, b, y - 1.0)], 0x8a7a68, (*n, 0))
    L = Front(k, (-2376.4, 5236.4), (-2376.4, 5223.8), 53, 50, WHITE, proud=0.0); L.sign(L.L / 2, 51.35, 'TALLINN', 1.6, WHITE, 0.18, font=BOLD)
    for z in (5225, 5227.6, 5230.2, 5232.8, 5235.4): f.bar('metal', (-2376.5, z, 50.9), (-2376.5, z, 52.0), 0.08, 0.08, GREY, 'az'); f.bar('metal', (-2376.5, z, 51.9), (-2378.2, z, 51.05), 0.06, 0.06, GREY, 'az')
    # ---- the gates
    for i, x in enumerate(JOINT):
        for s in (-1, 1): gate(k, f, x, s, i >= 2, i)
    gate(k, f, -2562.0, 1, False, 5)
    # the covered stair down from the first of them, under a blue roof
    A, B = 5259.4, 5274.3; ya, yb = 48.35, 45.85
    k.face('boards', [(-2563.6, A, ya), (-2563.6, B, yb), (-2560.4, B, yb), (-2560.4, A, ya)], wear(BLUED), (0, 0, 1), uv=[(0, 0), (15, 0), (15, 1.6), (0, 1.6)])
    for x, o in ((-2563.5, -1), (-2560.5, 1)):
        for t in range(6):
            z0, z1 = A + (B - A) * t / 6, A + (B - A) * (t + 1) / 6; Y = lambda z, q: ya + (yb - ya) * (z - A) / (B - A) - q; g = 40.6
            k.face('metal', [(x, z0, Y(z0, 0.25)), (x, z1, Y(z1, 0.25)), (x, z1, Y(z1, 0)), (x, z0, Y(z0, 0))], BLUED, (o, 0, 0))
            lo = lambda z: max(g + 0.1, 44.6 - (z - A) * 0.29)
            k.face('glass', [(x, z0, lo(z0)), (x, z1, lo(z1)), (x, z1, Y(z1, 0.25)), (x, z0, Y(z0, 0.25))], lambda q, z, y: mixed(0x4a5c6c, WARM, 0.5 if y > 46.5 else 0.15), (o, 0, 0)); k.face('plaster', [(x, z0, g - 0.3), (x, z1, g - 0.3), (x, z1, lo(z1)), (x, z0, lo(z0))], AMBER, (o, 0, 0))
            f.bar('metal', (x, z1, lo(z1)), (x, z1, Y(z1, 0.2)), 0.08, 0.08, STEEL, 'az')
    k.face('glass', [(-2563.5, B, 40.6), (-2560.5, B, 40.6), (-2560.5, B, yb - 0.25), (-2563.5, B, yb - 0.25)], 0x9c8f80, (0, 1, 0))
    # ---- the bridges out to the aircraft: three lengths that slide into one another, on a pair of wheels
    for a, b, y0, y1 in (((-2519.6, 5257.2), (-2506.6, 5279.2), 47.7, 46.3), ((-2479.6, 5257.2), (-2473.0, 5275.0), 47.7, 46.3), ((-2439.6, 5257.4), (-2426.0, 5278.6), 47.7, 46.3), ((-2399.8, 5257.2), (-2374.4, 5261.6), 47.7, 46.5),
                         ((-2485.4, 5202.4), (-2494.5, 5177.0), 47.7, 46.3), ((-2445.4, 5202.6), (-2453.0, 5177.5), 47.7, 46.3), ((-2403.4, 5199.2), (-2417.0, 5178.0), 47.7, 46.3)): bridge(k, f, a, b, y0, y1)
    # and the walk down beside the last gate
    for t in range(4):
        x0, x1 = -2400 + 14.5 * t / 4, -2400 + 14.5 * (t + 1) / 4; Y = lambda x: 48.1 - 2.3 * (x + 2400) / 14.5; lo = lambda x: 44.6 - 3.7 * (x + 2400) / 14.5
        k.face('boards', [(x0, 5205.5, Y(x0)), (x1, 5205.5, Y(x1)), (x1, 5202.3, Y(x1)), (x0, 5202.3, Y(x0))], wear(BLUED), (0, 0, 1), uv=[(0, 0), (3.6, 0), (3.6, 1.6), (0, 1.6)])
        for z, o in ((5202.4, -1), (5205.4, 1)): k.face('glass', [(x0, z, lo(x0)), (x1, z, lo(x1)), (x1, z, Y(x1)), (x0, z, Y(x0))], lambda q, z, y: 0x6a7480 if y < 46 else 0xb9a180, (0, o, 0)); k.face('plaster', [(x0, z, 40.2), (x1, z, 40.2), (x1, z, lo(x1)), (x0, z, lo(x0))], AMBER, (0, o, 0))
    k.face('glass', [(-2385.5, 5202.4, 40.4), (-2385.5, 5205.4, 40.4), (-2385.5, 5205.4, 45.8), (-2385.5, 5202.4, 45.8)], 0x9c8f80, (1, 0, 0))


def plate_x(k, part, ring, x, col, side):
    for t in constrained_delaunay_triangles(Polygon(ring)).geoms: k.face(part, [(x, z, y) for z, y in t.exterior.coords[:3]], col, (side, 0, 0))


def trilight(k, f, Q):
    """A three-cornered window in the pier's roof, its foot on the eaves' side."""
    a, b, c = Q(-2.8, 0.15), Q(2.8, 0.15), Q(0, 5.95)
    k.face('glass', [Q(-2.8, 0.15, -0.05), Q(2.8, 0.15, -0.05), Q(0, 5.95, -0.05)], lambda x, z, y: 0xc9dbe6 if y > 52.5 else 0x4a6480, (0, 0, 1))
    for p, q in ((a, b), (b, c), (c, a)): k.bar('metal', (p[0], p[1], p[2] + 0.06), (q[0], q[1], q[2] + 0.06), 0.16, 0.16, 0xb8bfc6, 'az')
    for i in range(1, 7): u = -2.8 + 5.6 * i / 7; f.bar('metal', Q(u, 0.15, 0.03), Q(u, 0.15 + 5.8 * (1 - abs(u) / 2.8), 0.03), 0.05, 0.05, 0xd9e0e4, 'az')
    for r in (1.9, 3.7): w = 2.8 * (1 - (r - 0.15) / 5.8); f.bar('metal', Q(-w, r, 0.03), Q(w, r, 0.03), 0.05, 0.05, 0xd9e0e4, 'az')


def joint(k, f, x):
    """A folded skylight of green steel from eave to eave: a peak standing three metres and more over the ridge."""
    Y = lambda d: 48.75 + (60.2 - 48.75) * (16.0 - d) / 16.0; W = lambda d: 1.35 + 1.35 * (16 - d) / 16; D = [16.0, 13.4, 10.7, 8.0, 5.4, 2.7, 0.0]
    for s in (-1, 1):
        for e in (-1, 1):
            R = lambda d: (x + e * W(d), RZ + s * d, py(d) + 0.12); C = lambda d: (x, RZ + s * d, Y(d))
            for a, b in zip(D, D[1:]):
                k.face('glass', [R(a), R(b), C(b), C(a)], lambda q, z, y: mixed(0x6f9c98, 0xd6efe2, max(0, min(1, (y - 50) / 10))), (e, 0, 0.6))
                f.bar('metal', R(a), C(a), 0.08, 0.08, GREEN, 'az'); f.bar('metal', R(a), C(b), 0.05, 0.05, GREEN, 'az'); m = lambda p, q: tuple((u + v) / 2 for u, v in zip(p, q)); f.bar('metal', m(R(a), C(a)), m(R(b), C(b)), 0.05, 0.05, GREEN, 'az')
            k.bar('metal', R(16.0), (x + e * W(13), RZ + s * 13.0, py(13) + 0.12), 0.12, 0.12, GREEN, 'az'); k.bar('metal', (x + e * W(13), RZ + s * 13.0, py(13) + 0.12), (x + e * W(3.4), RZ + s * 3.4, py(3.4) + 0.12), 0.12, 0.12, GREEN, 'az')
        k.bar('metal', (x, RZ + s * 16, Y(16)), (x, RZ, Y(0)), 0.16, 0.16, GREEN, 'az')
        k.face('metal', [(x - W(16), RZ + s * 16, 48.3), (x + W(16), RZ + s * 16, 48.3), (x, RZ + s * 16, Y(16))], GREEN, (0, s, 0))


def apron(k, f, x, z0, z1):
    """The way down from the glass room's doors to the apron: a ramp of concrete between two parapets."""
    n = 8; Y = lambda q: DECK + 0.03 + (ground(x + ENDL, (z0 + z1) / 2) - DECK - 0.03) * (q - x) / ENDL; w = 0.25
    for i in range(n):
        a, b = x + ENDL * i / n, x + ENDL * (i + 1) / n; k.face('concrete', [(a, z0, Y(a)), (b, z0, Y(b)), (b, z1, Y(b)), (a, z1, Y(a))], dim(CONC, 0.92 + 0.05 * (i % 2)), (0, 0, 1))
        for z, s in ((z0 - w, -1), (z1 + w, 1)):
            e = z - s * w; low = min(ground(a, z), ground(b, z)) - 0.5
            k.face('concrete', [(a, z, low), (b, z, low), (b, z, Y(b) + 0.9), (a, z, Y(a) + 0.9)], wear(CONC), (0, s, 0)); k.face('concrete', [(a, e, Y(a)), (b, e, Y(b)), (b, e, Y(b) + 0.9), (a, e, Y(a) + 0.9)], CONC, (0, -s, 0)); k.face('concrete', [(a, z, Y(a) + 0.9), (b, z, Y(b) + 0.9), (b, e, Y(b) + 0.9), (a, e, Y(a) + 0.9)], PALE, (0, 0, 1))
    for z in (z0 - w / 2, z1 + w / 2): f.bar('metal', (x, z, Y(x) + 1.15), (x + ENDL, z, Y(x + ENDL) + 1.15), 0.07, 0.07, STEEL, 'az')
    for z in (z0 - w, z1 + w): k.face('concrete', [(x + ENDL, min(z, z + math.copysign(w, 5230 - z)), 40), (x + ENDL, max(z, z + math.copysign(w, 5230 - z)), 40), (x + ENDL, max(z, z + math.copysign(w, 5230 - z)), Y(x + ENDL) + 0.9), (x + ENDL, min(z, z + math.copysign(w, 5230 - z)), Y(x + ENDL) + 0.9)], CONC, (1, 0, 0))


def gate(k, f, x, s, tall, n):
    """A gate: the glazed neck out from the pier, the amber tower with its stair at its end (round where it is tall)."""
    top = 51.5 if tall else 48.85; z0, z1 = (RZ + 15.4, 5259.4) if s > 0 else (RZ - 15.4, 5200.0); W = -1 if s > 0 else 1                                # (the side its tower stands to: west on the south side)
    if n == 3: W = -1
    a, b = x - 2.1, x + 2.2; lo, hi = sorted((z0, z1)); floor = 44.5; near = z0 + s * min(9.2, abs(z1 - z0) - (6.0 if tall else 4.6))      # (to the tower, not into it: glass and wall in one plane flicker)
    # the neck, white bars slanting across its glass
    for e, o in ((a, -1), (b, 1)):
        P = [(e, z0), (e, near)]; k.face('plaster', [(e, z0, floor - 0.5), (e, near, floor - 0.5), (e, near, floor + 0.3), (e, z0, floor + 0.3)], WHITE, (o, 0, 0))
        k.face('glass', [(e, z0, floor + 0.3), (e, near, floor + 0.3), (e, near, 47.7), (e, z0, 47.7)], lambda q, z, y: mixed(0x4a5c6c, WARM, 0.65 if y > 47 else 0.12), (o, 0, 0))
        k.face('plaster', [(e, z0, 47.7), (e, near, 47.7), (e, near, 48.3), (e, z0, 48.3)], WHITE, (o, 0, 0)); k.face('metal', [(e, z0, 48.3), (e, near, 48.3), (e, near, top + 0.15), (e, z0, top + 0.15)], 0x4a5058, (o, 0, 0))
        q = e + o * 0.03; f.face('plaster', [(q, z0 + s * 1.0, floor + 0.3), (q, z0 + s * 2.0, floor + 0.3), (q, z0 + s * 5.6, 47.7), (q, z0 + s * 4.6, 47.7)], WHITE, (o, 0, 0))
        for t in (0.35, 0.7, 1.0): f.box('metal', e - 0.05, e + 0.05, z0 + (near - z0) * t - 0.04, z0 + (near - z0) * t + 0.04, floor + 0.3, 47.7, STEEL, 'bt')
    k.face('metal', [(a, z0, floor - 0.5), (b, z0, floor - 0.5), (b, near, floor - 0.5), (a, near, floor - 0.5)], STEEL, (0, 0, -1)); k.face('concrete', [(a, z0, top), (b, z0, top), (b, z1, top), (a, z1, top)], wear(FELT), (0, 0, 1))
    if tall: k.face('metal', [(a, z0, 48.0), (b, z0, 48.0), (b, z0, top + 0.15), (a, z0, top + 0.15)], 0x4a5058, (0, -s, 0))
    # the tower: from the ground up
    g = ground(x, z1) - 0.4; far = x + W * (6.8 if not tall else 6.4); E = b if W < 0 else a; dz = 4.6 if not tall else 6.0; zi = z1 - s * dz; wall = wear(AMBER, 0.04)
    if tall:
        r = dz / 2; cx = far - W * r; cz = (z1 + zi) / 2; ring = [(E, zi)] + [(cx + W * r * math.sin(t), cz - s * r * math.cos(t)) for t in (math.pi * i / 10 for i in range(11))] + [(E, z1)]
    else: ring = [(E, zi), (far, zi), (far, z1), (E, z1)]
    c = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    for (p, q), (u, v) in zip(ring, ring[1:] + ring[:1]):
        l = math.hypot(u - p, v - q); nx, nz = (v - q) / l, -(u - p) / l
        if nx * ((p + u) / 2 - c[0]) + nz * ((q + v) / 2 - c[1]) < 0: nx, nz = -nx, -nz
        for y0, y1 in ((g, 43.0), (43.0, 46.0), (46.0, top - 0.55)): k.face('plaster', [(p, q, y0), (u, v, y0), (u, v, y1), (p, q, y1)], wall, (nx, nz, 0))
        k.face('metal', [(p, q, top - 0.55), (u, v, top - 0.55), (u, v, top + 0.2), (p, q, top + 0.2)], 0x4a5058, (nx, nz, 0))
        if l > 3.5 and abs(nz) > 0.9 and nz * s > 0:                                   # (its windows, to the aircraft)
            for m, w, bars in ((0.24, 0.75, 1), (0.76, 1.0, 3)) if not tall else ((0.28, 0.9, 3), (0.72, 0.9, 3)):
                mx = p + (u - p) * m; k.face('glass', [(mx - w, q + nz * 0.03, 42.3), (mx + w, q + nz * 0.03, 42.3), (mx + w, q + nz * 0.03, 47.4), (mx - w, q + nz * 0.03, 47.4)], lambda qx, z, y: mixed(0x3f4a58, WARM, 0.45 if y > 47 else 0.1), (0, nz, 0))
                for i in range(bars): y = 43.6 + i * 1.5; f.box('plaster', mx - w, mx + w, q + nz * 0.05 - 0.04, q + nz * 0.05 + 0.04, y, y + 0.35, AMBER, '')
    flat(k, 'concrete', ring, top + 0.01, wear(FELT)); f.box('metal', x - 1.4, x + 0.2, z1 - s * 1.8 - 0.6, z1 - s * 1.8 + 0.6, top, top + 0.5, BLUE)
    f.box('metal', far - W * 0.6 - 0.5, far - W * 0.6 + 0.5, zi - 0.03, zi + 0.03, g + 0.4, g + 2.6, 0x54585f, 'b')
    f.box('concrete', x - 1.6, x + 1.6, near - s * 0.8 - 0.2, near - s * 0.8 + 0.2, g, floor - 0.5, CONC, 'bt')


def bellows(k, f, q, d, y1):
    """The folding hood a bridge puts to an aircraft: four pleats of grey canvas, a pale lip, a lit way in behind it."""
    n = (-d[1], d[0]); P = lambda s, o, y: (q[0] + d[0] * s + n[0] * o, q[1] + d[1] * s + n[1] * o, y); lo, hi = y1 - 2.75, y1 - 0.12; S = [-1.5 + 0.34 * i for i in range(9)]
    for i, (a, b) in enumerate(zip(S, S[1:])):
        g, h = (0.0, 0.16) if i % 2 else (0.16, 0.0); c = lambda x, z, y, t=i % 2: 0x6d747b if t else 0x565d64
        for o in (-1, 1): k.face('metal', [P(a, o * (1.42 + g), lo), P(b, o * (1.42 + h), lo), P(b, o * (1.42 + h), hi + h), P(a, o * (1.42 + g), hi + g)], c, (n[0] * o, n[1] * o, 0))
        k.face('metal', [P(a, -1.42 - g, hi + g), P(a, 1.42 + g, hi + g), P(b, 1.42 + h, hi + h), P(b, -1.42 - h, hi + h)], c, (0, 0, 1))
    e = S[-1]; k.face('glass', [P(e - 0.5, -1.3, lo), P(e - 0.5, 1.3, lo), P(e - 0.5, 1.3, hi), P(e - 0.5, -1.3, hi)], lambda x, z, y: WARM if y > y1 - 1 else 0x8d8478, (d[0], d[1], 0))
    for o in (-1, 1): k.bar('metal', P(e, o * 1.42, lo), P(e, o * 1.42, hi + 0.1), 0.28, 0.2, 0xc3c8cc)
    k.bar('metal', P(e, -1.5, hi), P(e, 1.5, hi), 0.2, 0.28, 0xc3c8cc); k.bar('metal', P(e, -1.5, lo), P(e, 1.5, lo), 0.2, 0.2, AMBER)


def gallery(k, f):
    """The low glazed way that goes on north from the terminal along the pavement: its glass under the same orange band and
    dark edge, white panels on a concrete foot towards the car park."""
    X = lambda z: -2638.45 + (z - 5041) * 0.8 / 73.2 - 0.06; A, B = 5041.2, 5121.3; top = lambda z: 49.62 if z > 5053 else 49.2
    for i, (a, b) in enumerate(spans(A, B, 5.0)):
        lo = DECK if b > 5088 else max(ground(-2640, a), ground(-2640, b)) + 0.25; foot = min(ground(-2640, a), ground(-2640, b)) - 0.4; m = (X(a) + X(b)) / 2; t = min(top(a), top(b))
        k.face('concrete', [(m, a, foot), (m, b, foot), (m, b, lo), (m, a, lo)], wear(CONC, 0.03), (-1, 0, 0))
        panes(k, f, (m, a), (m, b), (-1, 0), lo, 47.94, 2.5, seed=60 + i, rail=(lo + 2.1,) if lo < 45 else (), glow=0.75)
        c = AMBER if i in (4, 11) else dim(ORANGE, 0.95 + 0.09 * math.sin(i * 2.7)); k.face('plaster', [(m - 0.1, a, 47.95), (m - 0.1, b, 47.95), (m - 0.1, b, t - 0.5), (m - 0.1, a, t - 0.5)], c, (-1, 0, 0))
        k.face('metal', [(m - 0.1, a, 47.95), (m - 0.1, b, 47.95), (m + 0.1, b, 47.95), (m + 0.1, a, 47.95)], ORANGED, (0, 0, -1))
        k.box('metal', m - 0.16, m + 0.3, a, b, t - 0.5, t + 0.08, NAVY, 'ab'); f.box('metal', m - 0.13, m - 0.1, a - 0.03, a + 0.03, 47.95, t - 0.5, dim(ORANGED, 0.7), '')
    for zz, xx in ((5067.7, -2631.56), (5068.9, -2633.1)):
        a, b = (5054.2, 5067.6) if xx > -2632 else (5068.9, ZA)
        for i, (p, q) in enumerate(spans(a, b, 5.25)):
            g = min(ground(xx + 0.5, p), ground(xx + 0.5, q)) - 0.4; k.face('concrete', [(xx, p, g), (xx, q, g), (xx, q, 42.6), (xx, p, 42.6)], wear(CONC, 0.03), (1, 0, 0))
            k.face('metal', [(xx, p, 42.6), (xx, q, 42.6), (xx, q, 45.7), (xx, p, 45.7)], wear(dim(PALE, 0.96 + 0.05 * (i % 2)), 0.02), (1, 0, 0)); panes(k, f, (xx, p + 0.3), (xx, q - 0.3), (1, 0), 45.7, 47.5, 1.6, seed=90 + i, glow=0.7, foot=0)
            for u, v in ((p, p + 0.3), (q - 0.3, q)): k.face('metal', [(xx, u, 45.7), (xx, v, 45.7), (xx, v, 47.5), (xx, u, 47.5)], PALE, (1, 0, 0))
            k.face('metal', [(xx, p, 47.5), (xx, q, 47.5), (xx, q, 49.1), (xx, p, 49.1)], wear(PALE, 0.02), (1, 0, 0)); f.box('metal', xx, xx + 0.04, p - 0.04, p + 0.04, 42.6, 49.1, dim(PALE, 0.7), '')
        k.box('metal', xx - 0.1, xx + 0.12, a, b, 49.05, 49.55, NAVY, 'ab')


def bridge(k, f, a, b, y0, y1):
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); P = lambda s, o, y: (a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o, y); T = lambda s: y0 + (y1 - y0) * s / L
    k.lathe('metal', *a, [(1.75, y0 - 3.2), (1.75, y0), (1.4, y0 + 0.12), (0.2, y0 + 0.2)], GREY, 12); f.lathe('concrete', *a, [(0.35, ground(*a) - 0.3), (0.35, y0 - 3.2)], CONC, 8)
    s = 1.2; E = [L * 0.42, L * 0.72, L - 1.5]
    for i, e in enumerate(E):                                             # (each length a little smaller than the one it slides from)
        w, h0, h1 = 1.45 - i * 0.14, -2.95 + i * 0.1, 0.0 - i * 0.12
        for o in (-1, 1):
            k.face('metal', [P(s, o * w, T(s) + h0), P(e, o * w, T(e) + h0), P(e, o * w, T(e) + h0 + 0.95), P(s, o * w, T(s) + h0 + 0.95)], wear(GREY, 0.04), (n[0] * o, n[1] * o, 0)); k.face('glass', [P(s, o * w, T(s) + h0 + 0.95), P(e, o * w, T(e) + h0 + 0.95), P(e, o * w, T(e) + h1 - 0.35), P(s, o * w, T(s) + h1 - 0.35)], 0x8fb0b6, (n[0] * o, n[1] * o, 0)); k.face('metal', [P(s, o * w, T(s) + h1 - 0.35), P(e, o * w, T(e) + h1 - 0.35), P(e, o * w, T(e) + h1), P(s, o * w, T(s) + h1)], wear(GREY, 0.04), (n[0] * o, n[1] * o, 0))
            m = max(2, round((e - s) / 1.3))
            for j in range(m):
                q0, q1 = s + (e - s) * j / m, s + (e - s) * (j + 1) / m; up = j % 2
                f.bar('metal', P(q0, o * (w + 0.03), T(q0) + (h0 + 0.95 if up else h1 - 0.35)), P(q1, o * (w + 0.03), T(q1) + (h1 - 0.35 if up else h0 + 0.95)), 0.05, 0.07, WHITE, 'az')
        k.face('metal', [P(s, -w, T(s) + h1), P(s, w, T(s) + h1), P(e, w, T(e) + h1), P(e, -w, T(e) + h1)], wear(0xc3cad0, 0.05), (0, 0, 1)); k.face('metal', [P(s, -w, T(s) + h0), P(s, w, T(s) + h0), P(e, w, T(e) + h0), P(e, -w, T(e) + h0)], 0x5b636b, (0, 0, -1))
        k.face('metal', [P(e, -w, T(e) + h0), P(e, w, T(e) + h0), P(e, w, T(e) + h1), P(e, -w, T(e) + h1)], 0x8a939b, (d[0], d[1], 0)); s = e
    # the cab, its bellows, the pair of wheels on their frame
    k.box('metal', b[0] - 1.8, b[0] + 1.8, b[1] - 1.8, b[1] + 1.8, y1 - 2.9, y1 - 0.05, GREY, ''); q = P(L + 1.7, 0, 0); bellows(k, f, q, d, y1)
    for zz, s in ((b[1] - 1.81, -1), (b[1] + 1.81, 1)): k.face('glass', [(b[0] - 1.4, zz, y1 - 1.7), (b[0] + 1.4, zz, y1 - 1.7), (b[0] + 1.4, zz, y1 - 0.6), (b[0] - 1.4, zz, y1 - 0.6)], 0x5c7482, (0, s, 0))
    for xx, s in ((b[0] - 1.81, -1), (b[0] + 1.81, 1)): k.face('glass', [(xx, b[1] - 1.4, y1 - 1.7), (xx, b[1] + 1.4, y1 - 1.7), (xx, b[1] + 1.4, y1 - 0.6), (xx, b[1] - 1.4, y1 - 0.6)], 0x5c7482, (s, 0, 0))
    w = P(L * 0.66, 0, 0); g = ground(w[0], w[1]); yl = T(L * 0.66) - 2.9
    for o in (-1, 1):
        u = P(L * 0.66, o * 1.9, 0); f.box('metal', u[0] - 0.16, u[0] + 0.16, u[1] - 0.16, u[1] + 0.16, g + 0.6, yl + 3.6, WHITE, 'b'); r = 0.55; c = P(L * 0.66, o * 0.8, 0)
        for t in range(10):
            p, q = (P(L * 0.66 + r * math.cos(z), o * 0.62, g + r + r * math.sin(z)) for z in (t * math.pi / 5, (t + 1) * math.pi / 5)); p2, q2 = (P(L * 0.66 + r * math.cos(z), o * 1.0, g + r + r * math.sin(z)) for z in (t * math.pi / 5, (t + 1) * math.pi / 5)); m = (t + 0.5) * math.pi / 5
            f.face('metal', [p, q, q2, p2], BLACK, (d[0] * math.cos(m), d[1] * math.cos(m), math.sin(m))); f.face('metal', [p2, q2, P(L * 0.66, o * 1.0, g + r)], 0x33363b, (n[0] * o, n[1] * o, 0))
    u, v = P(L * 0.66, -2.0, g + 0.8), P(L * 0.66, 2.0, g + 0.8); f.bar('metal', u, v, 0.4, 0.4, WHITE); f.bar('metal', P(L * 0.66, -1.9, yl + 3.5), P(L * 0.66, 1.9, yl + 3.5), 0.25, 0.25, WHITE)


# ================================================================ the parking house and what stands on its deck
KO, KY = (-2710.0, 5215.0), 42.0
SRC = open(os.path.join(ROOT, 'src', 'world', 'tln', 'airportdeck.js')).read()
OUT = json.loads(re.search(r'export const OUT = (\[\[.*?\]\]);', SRC, re.S).group(1))
HOODS = [(-2768.5, 5182.75, 0), (-2748.1, 5214.75, 0), (-2727.75, 5246.9, 0), (-2707.4, 5279.0, 0), (-2726.6, 5168.75, 0), (-2719.25, 5180.25, 0), (-2680.25, 5116.6, 1)]
MASTS = [(-2698.6, 5136.6), (-2720.2, 5150.4), (-2743.1, 5164.75), (-2762.9, 5177.6), (-2676.75, 5124.4), (-2676.75, 5167.9), (-2700.1, 5182.5), (-2722.9, 5197.25), (-2742.4, 5209.5), (-2676.75, 5212.9), (-2700.0, 5227.6),
         (-2722.25, 5241.5), (-2676.75, 5257.9), (-2701.6, 5273.75), (-2672.75, 5306.4)]
WX0, WX1, WZ = -2666.6, -2657.5, ((5147.3, 5294.3), (5138.8, 5306.7))                    # (the covered walk: its two eaves, each eave's ends)
POSTS = [(x, z) for x, (a, b) in ((-2664.7, (5150.6, 5291.0)), (-2659.4, (5146.4, 5299.2))) for z in [a + (b - a) * i / 16 for i in range(17)]]


def wallkind(x, z):
    """(airportdeck.js edgeKind: which edges have the fins)"""
    return 'none' if x > -2643 else 'ramp' if (z < 5116 and x > -2668.2) or (z > 5325 and -2653.6 < x < -2642.2) else 'wall'


def rounded():
    """The deck's edge with its corners drawn round, points every half metre; each with its way out."""
    P = Polygon(OUT); P = P.buffer(-2.2, quad_segs=6).buffer(2.2, quad_segs=6); R = P.exterior; n = round(R.length / 0.62); out = []
    for i in range(n):
        p, q = R.interpolate(i / n, normalized=True), R.interpolate((i + 0.3) / n, normalized=True); dx, dz = q.x - p.x, q.y - p.y; l = math.hypot(dx, dz); nx, nz = dz / l, -dx / l
        if P.contains(Point(p.x + nx * 0.05, p.y + nz * 0.05)): nx, nz = -nx, -nz
        out.append((p.x, p.y, nx, nz))
    return P, out


def park(k, f):
    P, R = rounded(); walls = []; run = []
    for i, r in enumerate(R):
        if wallkind(r[0], r[1]) == 'wall': run.append(r)
        elif run: walls.append(run); run = []
    if run: walls = [run + walls[0]] + walls[1:] if walls and wallkind(*R[0][:2]) == 'wall' else walls + [run]
    inner = P.buffer(-4.2)
    # ---- the floors' edges, dark depth behind them, a row of lit tubes on each ceiling
    for w in walls:
        w = w[::3] + ([w[-1]] if (len(w) - 1) % 3 else [])
        for (x0, z0, nx, nz), (x1, z1, mx, mz) in zip(w, w[1:]):
            n = ((nx + mx) / 2, (nz + mz) / 2, 0); I = lambda x, z, a, b, d: (x - a * d, z - b * d)
            for y0, y1, c in ((44.35, 45.0, CONC), (41.5, 41.95, CONCD)): k.face('concrete', [(x0, z0, y0), (x1, z1, y0), (x1, z1, y1), (x0, z0, y1)], wear(c, 0.04), n)
            g0, g1 = ground(x0, z0) - 0.3, ground(x1, z1) - 0.3
            a, b = I(x0, z0, nx, nz, 4.0), I(x1, z1, mx, mz, 4.0)
            for y0, y1 in ((None, 41.5), (41.95, 44.35)):
                lo0, lo1 = (g0, g1) if y0 is None else (y0, y0)
                if y1 - max(lo0, lo1) < 0.4: continue
                k.face('plaster', [(*a, lo0), (*b, lo1), (*b, y1), (*a, y1)], lambda x, z, y: 0x46444a if y > 41 else 0x34333a, n); k.face('concrete', [(x0, z0, y1), (x1, z1, y1), (*b, y1), (*a, y1)], 0x4a484c, (0, 0, -1), lit=True)
                if y0: k.face('concrete', [(x0, z0, y0), (x1, z1, y0), (*b, y0), (*a, y0)], 0x7a7772, (0, 0, 1))
    for w in walls:
        for i, (x, z, nx, nz) in enumerate(w):
            if i % 13 == 6: px, pz = x - nx * 0.7, z - nz * 0.7; k.box('concrete', px - 0.2, px + 0.2, pz - 0.2, pz + 0.2, ground(x, z) - 0.3, 44.35, CONC, 'bt')
            if i % 8 == 3:
                t = (-nz, nx)
                for y in (44.3, 41.45):
                    if y - ground(x, z) < 1.6: continue
                    c = (x - nx * 2.4, z - nz * 2.4); f.bar('lamp', (c[0] - t[0] * 0.6, c[1] - t[1] * 0.6, y - 0.04), (c[0] + t[0] * 0.6, c[1] + t[1] * 0.6, y - 0.04), 0.14, 0.05, LAMP)
            if i % 4 == 0: f.bar('metal', (x - nx * 0.12, z - nz * 0.12, 45.0), (x - nx * 0.12, z - nz * 0.12, 46.05), 0.06, 0.06, RUSTD, 'az')
        for h in (45.5, 46.05):
            for a, b in zip(w[::4], w[4::4]): f.bar('metal', (a[0] - a[2] * 0.12, a[1] - a[3] * 0.12, h), (b[0] - b[2] * 0.12, b[1] - b[3] * 0.12, h), 0.05, 0.05, RUSTD, 'az')
    # ---- where each fin stands: its kind by a slow wave along the wall, its length by the ground
    fins = []
    for q, w in enumerate(walls):
        for i, (x, z, nx, nz) in enumerate(w):
            g = max(ground(x + nx * 0.3, z + nz * 0.3) + 0.25, 38.2); s = i * 0.62 + q * 40; t = math.sin(s * 0.11) + 0.5 * math.sin(s * 0.043 + 1.0); top = 46.55 + 0.18 * math.sin(s * 0.5)
            fins.append([round(x + nx * 0.14, 2), round(g, 2), round(z + nz * 0.14, 2), round(math.atan2(-nx, -nz), 3), round((top - g) / FINH, 3), 0 if t < -0.35 else 2 if t > 0.55 else 1])
    return fins


FINH = 7.0
FIN = {0: [(0, .05), (.05, .22), (.32, .62), (.5, .8), (.7, .62), (.9, .22), (1, .02)],               # (a long leaf; one drawn in at its middle; one cut in two by its waist)
       1: [(0, .04), (.08, .3), (.24, .66), (.42, .4), (.6, .74), (.86, .3), (1, .02)],
       2: [(0, .12), (.12, .66), (.26, .5), (.38, .08), (.55, .6), (.76, .5), (1, .02)]}


def fin(kind, far=False):
    """A fin of rusty steel plate, 7 m of it: a post by the wall and a folded blade standing out to the street, both sides seen.
    Its own frame: x along the wall, y up, z in towards the wall."""
    k = Kit(0.0); W = FIN[kind]
    if far:
        F = [(0, .1), (.3, .7), (.66, .7), (1, .04)]
        for a, b in zip(F, F[1:]): k.face('rust', [(0.0, 0, a[0] * FINH), (0.0, 0, b[0] * FINH), (b[1] * 0.75, -b[1] * 0.55, b[0] * FINH), (a[1] * 0.75, -a[1] * 0.55, a[0] * FINH)], mixed(RUST, RUSTD, 0.3), (0.8, 0.6, 0))
        return k
    A = lambda q: (0.0, 0.0, q[0] * FINH); B = lambda q: (q[1] * 0.5, -q[1] * 0.75, q[0] * FINH); C = lambda q: (q[1] * 0.72, -q[1] * 0.2, q[0] * FINH)
    for i, (a, b) in enumerate(zip(W, W[1:])):
        t = lambda u, v, y: mixed(RUST, RUSTD, 0.35 + 0.35 * math.sin(y * 1.9 + kind * 2)); k.face('rust', [A(a), B(a), B(b), A(b)], t, (0.83, 0.55, 0)); k.face('rust', [B(a), C(a), C(b), B(b)], lambda u, v, y: dim(RUST, 1.1), (0.9, -0.3, 0))
    k.box('metal', -0.04, 0.04, -0.03, 0.05, 0, FINH * 0.97, RUSTD, 'bts')
    return k


def hood():
    """A stair's hood on the deck: a wedge of pale concrete, its door at the high end. Its own frame: x up the slope."""
    k = Kit(0.0); S = [(-2.7, 0), (2.6, 0), (2.6, 2.75), (2.0, 3.23), (-2.7, 0.72)]
    P = [(-2.7, 0.72), (2.0, 3.23), (2.6, 2.75)]
    for (a, ya), (b, yb) in zip(P, P[1:]):
        for v0, v1 in spans(-2.0, 2.0, 1.4): k.face('concrete', [(a, v0, ya), (a, v1, ya), (b, v1, yb), (b, v0, yb)], WHITE, (0, 0, 1))
    for v, s in ((-2.0, -1), (2.0, 1)):
        for a, b in (((-2.7, 0.72), (0, 2.16)), ((0, 2.16), (2.0, 3.23)), ((2.0, 3.23), (2.6, 2.75))): k.face('concrete', [(a[0], v, 0), (b[0], v, 0), (b[0], v, b[1]), (a[0], v, a[1])], lambda u, w, y: dim(WHITE, 0.8 if y < 0.1 else 0.97), (0, s, 0))
    k.face('concrete', [(-2.7, -2, 0), (-2.7, 2, 0), (-2.7, 2, 0.72), (-2.7, -2, 0.72)], WHITE, (-1, 0, 0))
    for v0, v1, y0 in ((-2, -0.95, 0), (0.95, 2, 0), (-0.95, 0.95, 2.2)): k.face('concrete', [(2.6, v0, y0), (2.6, v1, y0), (2.6, v1, 2.75), (2.6, v0, 2.75)], WHITE, (1, 0, 0))
    k.face('metal', [(2.35, -0.95, 0), (2.35, 0.95, 0), (2.35, 0.95, 2.2), (2.35, -0.95, 2.2)], 0x8f969d, (1, 0, 0)); k.face('glass', [(2.37, -0.7, 0.9), (2.37, 0.7, 0.9), (2.37, 0.7, 2.0), (2.37, -0.7, 2.0)], lambda u, v, y: 0xffe0b0 if y > 1.5 else 0x9a8a76, (1, 0, 0)); k.box('metal', 2.36, 2.4, -0.03, 0.03, 0, 2.2, STEEL, 'bt')
    for v, s in ((-0.95, 1), (0.95, -1)): k.face('concrete', [(2.35, v, 0), (2.6, v, 0), (2.6, v, 2.2), (2.35, v, 2.2)], CONC, (0, s, 0))
    k.face('concrete', [(2.35, -0.95, 2.2), (2.6, -0.95, 2.2), (2.6, 0.95, 2.2), (2.35, 0.95, 2.2)], CONC, (0, 0, -1)); k.box('lamp', 2.61, 2.68, -0.25, 0.25, 2.32, 2.42, LAMP, '', True)
    return k


def mast():
    """A lamp mast of the parking deck, dark, its two flat heads across."""
    k = Kit(0.0); k.lathe('metal', 0, 0, [(0.2, 0), (0.2, 0.12), (0.09, 0.14), (0.07, 5), (0.05, 10.1)], BLACK, 7)
    for s in (-1, 1): k.box('metal', s * 0.12, s * 0.75, -0.16, 0.16, 10.02, 10.12, BLACK, ''); k.face('lamp', [(s * 0.16, -0.13, 10.01), (s * 0.72, -0.13, 10.01), (s * 0.72, 0.13, 10.01), (s * 0.16, 0.13, 10.01)], LAMP, (0, 0, -1), True)
    return k


def floor(k):
    """What the deck is laid of beside its lanes: pavers along the glass, slabs under the covered walk and on its island, a
    pale strip where each ends. (A finger over the deck's own surface: what a car feels is level.)"""
    D = Polygon(OUT); y = DECK + 0.036; R = lambda x0, z0, x1, z1: Polygon([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    def lay(part, P, col, y=y):
        P = P.intersection(D)
        for g in getattr(P, 'geoms', [P]): flat(k, part, list(g.exterior.coords), y, col, cell=7)
    tone = lambda c: (lambda x, z, y: dim(c, 1 + 0.05 * math.sin(x * 0.7 + z * 0.23) + 0.04 * math.sin(z * 0.61)))
    lay('pavers', R(-2646.35, 5114, FX + 0.02, 5327), tone(0xb9a79c)); lay('concrete', R(-2646.55, 5114, -2646.35, 5327), PALE)
    lay('slabs', Polygon([(-2666.3, 5139.2), (-2657.3, 5138.8), (-2657.3, 5306.8), (-2666.3, 5307)]), tone(0xb4aea6)); lay('pavers', R(-2657.3, 5137, -2655.2, 5309), tone(0xc3bab0))
    lay('concrete', R(-2655.2, 5137, -2655.0, 5309), PALE); lay('concrete', Polygon([(-2666.5, 5139.2), (-2666.3, 5139.2), (-2666.3, 5307), (-2666.5, 5307)]), PALE)


def walk(k, f):
    """The covered walk: a long roof of grey sheet cut slanting at both ends, a deep band of rust-brown panels round it."""
    (a0, a1), (b0, b1) = WZ; Y = lambda x: 48.98 + 0.107 * (x - WX0); C = [(WX0, a0), (WX0, a1), (WX1, b1), (WX1, b0)]
    n = 26
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; q = lambda A, t: A[0] + (A[1] - A[0]) * t; p = [(WX0, q(WZ[0], t0)), (WX0, q(WZ[0], t1)), (WX1, q(WZ[1], t1)), (WX1, q(WZ[1], t0))]
        k.face('boards', [(x, z, Y(x)) for x, z in p], wear(FELT2, 0.03), (0, 0, 1), uv=[((x - WX0) * 1.0, z * 0.28) for x, z in p])
        k.face('boards', [(x, z, 48.05 + 0.05 * (x - WX0)) for x, z in p], 0x57504c, (0, 0, -1), uv=[((x - WX0) * 1.0, z) for x, z in p])
        if i % 2: m = [(x + z) / 2 for x, z in ((p[0][1], p[1][1]), (p[2][1], p[3][1]))]; [f.box('lamp', x - 0.1, x + 0.1, m[j] - 0.7, m[j] + 0.7, 48.05 + 0.05 * (x - WX0) - 0.04, 48.05 + 0.05 * (x - WX0) - 0.01, LAMP, 't', True) for j, x in enumerate((-2664.0, -2660.4))]
    for (x0, z0), (x1, z1) in zip(C, C[1:] + C[:1]):                                     # (the band leans out a little to its top)
        L = math.hypot(x1 - x0, z1 - z0); d = ((x1 - x0) / L, (z1 - z0) / L); o = (d[1], -d[0])
        if o[0] * (-2662 - x0) + o[1] * (5222 - z0) > 0: o = (-o[0], -o[1])
        for i, (s0, s1) in enumerate(spans(0, L, 4.2)):
            q = lambda s, e, y: (x0 + d[0] * s + o[0] * e, z0 + d[1] * s + o[1] * e, y); X = lambda s: x0 + d[0] * s; lo = lambda s: 47.95 + 0.05 * (X(s) - WX0); hi = lambda s: Y(X(s)) + 0.28
            c = dim(0xb0643c, 0.95 + 0.09 * math.sin(i * 2.3 + x0)); k.face('plaster', [q(s0 + 0.015, 0.02, lo(s0)), q(s1 - 0.015, 0.02, lo(s1)), q(s1 - 0.015, 0.16, hi(s1)), q(s0 + 0.015, 0.16, hi(s0))], c, (*o, 0)); k.face('metal', [q(s0, 0.0, lo(s0)), q(s1, 0.0, lo(s1)), q(s1, 0.14, hi(s1)), q(s0, 0.14, hi(s0))], BLACK, (*o, 0))
            k.face('metal', [q(s0, 0.18, hi(s0) + 0.02), q(s1, 0.18, hi(s1) + 0.02), q(s1, -0.15, hi(s1) + 0.02), q(s0, -0.15, hi(s0) + 0.02)], 0x54585f, (0, 0, 1)); k.face('metal', [q(s0, -0.12, Y(X(s0)) - 0.02), q(s1, -0.12, Y(X(s1)) - 0.02), q(s1, -0.12, hi(s1)), q(s0, -0.12, hi(s0))], 0x54585f, (-o[0], -o[1], 0)); k.face('metal', [q(s0, 0.18, hi(s0) + 0.02), q(s1, 0.18, hi(s1) + 0.02), q(s1, 0.18, hi(s1) - 0.08), q(s0, 0.18, hi(s0) - 0.08)], 0x54585f, (*o, 0))
    for x, z in POSTS:                                                                   # the black posts, each a pair spreading upwards
        y = 48.03 + 0.05 * (x - WX0)
        for s in (-1, 1): k.bar('metal', (x, z + s * 0.12, DECK), (x, z + s * 0.75, y), 0.22, 0.2, BLACK, 'az')
        f.box('metal', x - 0.22, x + 0.22, z - 0.35, z + 0.35, DECK, DECK + 0.05, 0x3a3d42)
    gaps = (5180, 5225, 5270); L = sorted(z for x, z in POSTS if x < -2662)
    for a, b in zip(L, L[1:]):                                                           # glass screens on the parking side, benches between
        if any(abs(g - (a + b) / 2) < 5 for g in gaps): continue
        for o, x in ((-1, -2664.82), (1, -2664.76)): k.face('glass', [(x, a + 0.4, DECK + 0.15), (x, b - 0.4, DECK + 0.15), (x, b - 0.4, DECK + 2.35), (x, a + 0.4, DECK + 2.35)], lambda q, z, y: 0xa9bcc0 if y > 46 else 0x7f979c, (o, 0, 0))
        for y in (DECK + 0.12, DECK + 2.36): f.bar('metal', (-2664.79, a + 0.2, y), (-2664.79, b - 0.2, y), 0.08, 0.07, STEEL, 'az')
        for t in (0.35, 0.65): z = a + (b - a) * t; f.box('metal', -2664.83, -2664.75, z - 0.03, z + 0.03, DECK, DECK + 2.36, STEEL, 'bt')
        m = (a + b) / 2; f.box('wood', -2664.2, -2663.7, m - 1.0, m + 1.0, DECK + 0.42, DECK + 0.5, 0x9a6a50, ''); [f.box('metal', -2664.15, -2663.75, m + o - 0.05, m + o + 0.05, DECK, DECK + 0.42, STEEL) for o in (-0.8, 0.8)]


TO, TY, NO = (-2620.0, 5224.0), 46.0, (-2635.0, 5082.0)


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    K = {n: At(o, y) for n, o, y in (('term', TO, TY), ('term_fine', TO, TY), ('pier', PO, TY), ('pier_fine', PO, TY), ('park', KO, KY), ('park_fine', KO, KY), ('walk', TO, TY), ('walk_fine', TO, TY), ('floor', TO, TY), ('north', NO, TY), ('north_fine', NO, TY))}
    if only in (None, 'term'): term(K['term'], K['term_fine']); K['term'].shade(reach=3.0, rays=20, strength=0.7)
    if only in (None, 'north'): gallery(K['north'], K['north_fine']); K['north'].shade(reach=2.4, rays=20, strength=0.6)
    if only in (None, 'pier'): pier(K['pier'], K['pier_fine']); K['pier'].shade(reach=2.6, rays=20, strength=0.7, ground=40.6)
    fins = park(K['park'], K['park_fine']) if only in (None, 'park') else []; K['park'].shade(reach=2.0, rays=16, strength=0.6)
    if only in (None, 'floor'): floor(K['floor'])
    if only in (None, 'walk'): walk(K['walk'], K['walk_fine']); K['walk'].shade(reach=2.4, rays=20, strength=0.6, ground=DECK)
    K = {n: k for n, k in K.items() if k.f}
    K.update({f'fin{i}': fin(i) for i in FIN}); K['fin_far'] = fin(0, True); K['hood'] = hood().shade(reach=1.6, rays=24, strength=0.6, ground=0.0); K['mast'] = mast()
    write('airport' if not only else 'airport-try', K)
    if only: return
    r = lambda v: [round(float(q), 2) for q in v]
    out = dict(term=[*TO, TY], pier=[*PO, TY], north=[*NO, TY], park=[*KO, KY], hoods=[r(h) for h in HOODS], masts=[r(m) for m in MASTS], posts=[r(p) for p in POSTS], fins=[q for f in fins for q in f])
    with open(os.path.join(ROOT, 'src', 'world', 'tln', 'airportplan.json'), 'w') as fh: fh.write(json.dumps(out, separators=(',', ':')) + '\n')
    print(len(fins), 'fins', len(POSTS), 'posts')


if __name__ == '__main__': main()
