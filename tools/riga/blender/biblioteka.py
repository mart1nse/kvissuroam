"""The National Library of Latvia (Gaismas pils, the Castle of Light, 2014) by the Stone Bridge, Riga: a mountain of glass and pale panels 68 m high, its back bent up to a glass crown;
the river front in tall slots of glass between piers, the street front in bands of windows under slatted ledges, the entrance under its overhanging corner, and the terraces round it.
Plan and heights are the city's own 3D model and laser scan (tools/riga/README.md); the fronts were read off street photographs. The square's things are biblioteka_square.py.

    /tmp/bv/bin/python tools/riga/blender/biblioteka.py [draft]
"""
import math
import sys

import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox

from flatwork import geoms, tris
from riga import M, Kit, Site, dim, mixed
import parts

parts.hold(0.75)
O, DEG = (-119.0, 1170.0), 46.327
S = Site('biblioteka', O, 4.0); k, f = Kit(S.y0), Kit(S.y0)
t = S.turn(k, O, DEG, f); q = t.small()                              # u along the house to the south east, v to the street (south west); the river lies at -v
W = lambda u, v: (O[0] + u * t.c - v * t.s, O[1] + u * t.s + v * t.c)
MINT, GREY, STEEL, SILVER, WHITE, DARK, GLASS, WARM = 0xb9cfc4, 0xa6beb3, 0xacbccf, 0xdde4e8, 0xf6f7f5, 0x34393f, 0xb4c6cc, 0xffe0ad
STREET, STEP, RIVER = 18.55, -15.35, -25.4                           # the three upright planes: the street's front, the step in the roof, the river's front

# the outlines, (u, y): the broad part by the street, and the strip by the river that stands a little otherwise
NW = [(-79.9, 6.3), (-67.4, 15.0), (-58.4, 20.7), (-52.7, 24.2), (-46.3, 28.0), (-42.1, 30.5), (-27.0, 36.6), (-18.4, 40.8), (-6.4, 46.6), (4.9, 52.2), (6.5, 51.0), (18.2, 56.4)]
CROWN = [(20.7, 62.8), (20.7, 70.6), (28.8, 66.0)]
SE = [(32.9, 55.6), (45.5, 39.9), (48.1, 36.5), (51.6, 34.1), (55.9, 31.3), (65.8, 24.7), (70.6, 21.5), (85.7, 6.9)]
RNW = [(-57.1, 21.2), (-52.5, 23.2), (-42.4, 27.0), (-22.8, 33.5), (-3.0, 39.2), (6.2, 43.8), (11.1, 47.4), (19.8, 53.7), (21.8, 58.3)]
RSE = [(24.9, 56.9), (32.3, 53.5), (45.5, 39.3), (48.1, 36.5)] + SE[3:]
FLOORS = [13.9, 18.7, 23.5, 28.3, 33.1, 37.9, 42.8, 47.5, 52.4]


class Plane:
    """A flat side: o a point of it, a and b its two ways (unit lengths), n the way it looks; at(s, h, d): d metres out of it."""

    def __init__(self, o, a, b, n): self.o, self.a, self.b, self.n = (np.array(x, float) for x in (o, a, b, n))
    def at(self, s, h, d=0.0): return tuple(self.o + self.a * s + self.b * h + self.n * d)


wall = lambda v, n: Plane((0, v, 0), (1, 0, 0), (0, 0, 1), (0, n, 0))
end = lambda u, n: Plane((u, 0, 0), (0, 1, 0), (0, 0, 1), (n, 0, 0))


def pitch(a, b):
    """A slope between two points of an outline (u, y): s is v, h goes from a to b."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], 0, d[0]) if d[0] > 0 else (d[1], 0, -d[0]); return Plane((a[0], 0, a[1]), (0, 1, 0), (d[0], 0, d[1]), n), L


def clad(P, G, col, part='panels', cell=(7.5, 4.8), wide=1.9, high=1.2, at=(0.0, 0.0), d=0.0, T=t, tone=0.03):
    """A side covered in panels lying on their long side, their joints from the shared picture (a panel is 1.5 by 3 m in it), in cells so its shade can vary."""
    for G in geoms(G):
        x0, y0, x1, y1 = G.bounds
        for i in range(math.floor((x0 - at[0]) / cell[0]), math.ceil((x1 - at[0]) / cell[0])):
            for j in range(math.floor((y0 - at[1]) / cell[1]), math.ceil((y1 - at[1]) / cell[1])):
                c = dim(col, 1 - tone + 2 * tone * (((i * 7 + j * 13) % 11) / 11))
                for g in geoms(G.intersection(sbox(at[0] + i * cell[0], at[1] + j * cell[1], at[0] + (i + 1) * cell[0], at[1] + (j + 1) * cell[1]))):
                    if g.area < 0.01: continue
                    for w in tris(g): T.face(part, [P.at(s, h, d) for s, h in w], c, P.n, uv=[((h - at[1]) / high * 1.5, (s - at[0]) / wide * 3) for s, h in w])


def pane(P, s0, s1, h0, h1, kind, nx, ny, d=0.0, col=GLASS, lit=True):
    """Coated glass in nx by ny panes."""
    X = lambda s, h: ((s - s0) / (s1 - s0) * nx, (h - h0) / (h1 - h0) * ny); C = [(s0, h0), (s1, h0), (s1, h1), (s0, h1)]; t.face('curtain ' + kind, [P.at(*c, d) for c in C], col, P.n, lit, uv=[X(*c) for c in C])


def glazed(P, C, kind, size, d=0.0, col=GLASS):
    """Coated glass in any outline C [(s, h)...], its panes `size` metres."""
    s0, h0 = min(c[0] for c in C), min(c[1] for c in C)
    for g in tris(Polygon(C)): t.face('curtain ' + kind, [P.at(*c, d) for c in g], col, P.n, True, uv=[((c[0] - s0) / size[0], (c[1] - h0) / size[1]) for c in g])


def slot(P, s0, s1, h0, h1, deep, kind, nx, ny, col=WHITE, skip='', reveal='paint'):
    """An opening let into a side: its four cheeks and the glass at the back."""
    a = lambda s, h, d: P.at(s, h, d); m = P.a; b = P.b
    for w, pts, out in (('l', [(s0, h0), (s0, h1)], m), ('r', [(s1, h0), (s1, h1)], -m), ('b', [(s0, h0), (s1, h0)], b), ('t', [(s0, h1), (s1, h1)], -b)):
        if w not in skip: t.face(reveal, [a(*pts[0], 0), a(*pts[1], 0), a(*pts[1], -deep), a(*pts[0], -deep)], col, tuple(out))
    if kind: pane(P, s0, s1, h0, h1, kind, nx, ny, -deep)


def rib(P, s0, s1, h0, h1, d0, d1, col, part='paint', T=q, skip=''):
    """A bar on a side: its face and the cheeks that are not named in skip (l r b t)."""
    T.face(part, [P.at(s0, h0, d1), P.at(s1, h0, d1), P.at(s1, h1, d1), P.at(s0, h1, d1)], col, tuple(P.n))
    for w, a, b, o in (('l', (s0, h0), (s0, h1), -P.a), ('r', (s1, h0), (s1, h1), P.a), ('b', (s0, h0), (s1, h0), -P.b), ('t', (s0, h1), (s1, h1), P.b)):
        if w not in skip: T.face(part, [P.at(*a, d0), P.at(*b, d0), P.at(*b, d1), P.at(*a, d1)], dim(col, 0.86 if w == 'b' else 0.95), tuple(o))


def trim(L, v, n, w=0.42, p=0.12, col=WHITE):
    """The white edge where a roof meets an upright front: a band on the front and a lip on the roof."""
    for a, b in zip(L, L[1:]):
        t.face('paint', [(a[0], v + n * p, a[1] - w), (b[0], v + n * p, b[1] - w), (b[0], v + n * p, b[1] + 0.06), (a[0], v + n * p, a[1] + 0.06)], col, (0, n, 0)); t.face('paint', [(a[0], v + n * p, a[1] + 0.06), (b[0], v + n * p, b[1] + 0.06), (b[0], v - n * 0.4, b[1] + 0.06), (a[0], v - n * 0.4, a[1] + 0.06)], col, (0, 0, 1) if abs(b[0] - a[0]) > 0.1 else (-1, 0, 0))


# ---------------------------------------------------------------- the street's front (south west): bands of windows, a slatted ledge over each
P = wall(STREET, 1); G = Polygon([(-79.9, -1.3), *NW, *CROWN, *SE, (85.7, -1.3)]); BAY = 7.5
ROWS = [(-57.2, 62.6), (-49.7, 62.6), (-42.2, 55.3), (-34.7, 47.5), (-27.2, 47.4), (-12.2, 40.1), (-4.7, 33.0), (10.3, 33.0), (17.7, 33.0)]        # (a ledge's reach at each floor)
bays = lambda a, b: [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for n in [max(1, round((b - a) / BAY))] for i in range(n)]
holes = []
def window(s0, s1, h0, h1, nx, ny, kind='seb', deep=0.28): holes.append((s0, s1, h0, h1, nx, ny, kind, deep))
for (a, b), y in zip(ROWS, FLOORS):
    B = bays(a, b); tall = 2 if y < 25 else 0
    if tall: window(a, B[1][1], y - 2.55, y - 0.12, 8, 2)
    window(B[tall][0], b, y - 1.42, y - 0.12, 4 * (len(B) - tall), 1)
    if y < 30:                                                                  # (a dark slit over the ledge in the lower floors)
        for s0, s1 in (B if y < 25 else B[:4]): window(s0 + 0.6, s1 - 0.5, y + 0.95, y + 1.35, 4, 1, 'windark', 0.2)
for i, (s0, s1) in enumerate(bays(-64.7, 70.3)): window(s0 + 0.55, s1 - 0.55, 8.0, 9.45, 4, 1, 'window' if i % 4 == 1 else 'seb')
for s0, s1, h0, h1, nx, ny in ((63.4, 70.8, 11.9, 13.8, 4, 2), (63.4, 68.2, 16.7, 18.6, 3, 2), (56.1, 61.8, 21.5, 23.4, 3, 2), (48.3, 51.9, 31.1, 33.0, 2, 2), (33.9, 38.4, 40.9, 42.7, 3, 2), (33.9, 36.6, 45.6, 47.3, 2, 2), (12.0, 15.6, 50.2, 52.0, 2, 2),
                              (21.4, 27.6, 62.4, 64.9, 5, 2), (23.6, 25.4, 64.9, 67.9, 1, 2), (20.9, 24.4, 60.2, 60.8, 3, 1), (25.4, 30.2, 59.2, 59.8, 4, 1), (43.0, 50.4, 1.6 - 2.6, 3.2, 5, 1)): window(s0, s1, h0, h1, nx, ny, 'windark' if h0 > 58 or h0 < 0 else 'seb')
clad(P, G.difference(shapely.unary_union([sbox(a, c, b, d) for a, b, c, d, *_ in holes])), MINT, at=(-57.2, 4.3))
for i, (a, b, c, d, nx, ny, kind, deep) in enumerate(holes):
    if nx < 9: slot(P, a, b, c, d, deep, kind, nx, ny); continue
    slot(P, a, b, c, d, deep, None, 1, 1); m = nx // 4                          # (a long band: blue glass that mirrors, and a bay here and there with its lights on)
    for j in range(m): pane(P, a + (b - a) * j / m, a + (b - a) * (j + 1) / m, c, d, 'window' if (i * 5 + j * 3) % 7 in (0, 3) else 'seb', 4, ny, -deep)
trim(NW, STREET, 1); trim([NW[-1], *CROWN, *SE], STREET, 1)
for (a, b), y in zip(ROWS, FLOORS):
    v0, v1 = STREET, STREET + 1.25; X = lambda s, w: (w, s * 1.2)              # (its slats: the boards' picture laid across)
    for A, B_ in [(s, e) for s, e in bays(a, b)]:
        t.face('boards', [(A, v0, y + 0.52), (B_, v0, y + 0.52), (B_, v1, y + 0.38), (A, v1, y + 0.38)], WHITE, (0, 0, 1), uv=[X(A, 0), X(B_, 0), X(B_, 1.3), X(A, 1.3)])
        t.face('boards', [(A, v1, y + 0.02), (B_, v1, y + 0.02), (B_, v1, y + 0.38), (A, v1, y + 0.38)], WHITE, (0, 1, 0), uv=[X(A, 0), X(B_, 0), X(B_, 0.4), X(A, 0.4)])
        t.face('boards', [(A, v0, y + 0.06), (B_, v0, y + 0.06), (B_, v1, y + 0.02), (A, v1, y + 0.02)], 0x9aa3a5, (0, 0, -1), uv=[X(A, 0), X(B_, 0), X(B_, 1.3), X(A, 1.3)])
    for s, g in ((a, -1), (b, 1)): t.face('paint', [(s, v0, y + 0.06), (s, v1, y + 0.02), (s, v1, y + 0.38), (s, v0, y + 0.52)], WHITE, (g, 0, 0))
    for s in [a, *[e for _, e in bays(a, b)]]:                                 # (at each joint a dark bracket, and the thin rod that goes down the front)
        s = min(max(s, a + 0.06), b - 0.06); q.box('paint', s - 0.05, s + 0.05, v0, v1 + 0.1, y - 0.14, y + 0.02, DARK, 'nt'); q.box('paint', s - 0.05, s + 0.05, v1 + 0.02, v1 + 0.12, y - 0.1, y + 0.75, DARK, 'n')
        q.box('paint', s - 0.03, s + 0.03, v1 - 0.03, v1 + 0.03, (y - 4.4 if y > 14 else 5.6), y, 0xd5dadb, 'bt')
for s0, _ in bays(-64.7, 70.3)[1:]: q.box('paint', s0 - 0.17, s0 + 0.17, STREET, STREET + 0.4, 8.7, 9.15, 0xc9cfd0, 'n'); q.face('lamp', [(s0 - 0.14, STREET + 0.05, 8.69), (s0 + 0.14, STREET + 0.05, 8.69), (s0 + 0.14, STREET + 0.36, 8.69), (s0 - 0.14, STREET + 0.36, 8.69)], WARM, (0, 0, -1), lit=True)

# ---------------------------------------------------------------- the river's front: tall slots between narrow piers, their heads stepping up to the crown and down again
P = wall(RIVER, -1); SLOTS = [(67.1, 15.9), (63.35, 15.9), (59.6, 20.7), (55.85, 20.7), (52.1, 25.5), (48.35, 25.5), (44.65, 30.3), (40.9, 30.3), (37.15, 40.0), (33.4, 40.0), (29.6, 48.6), (25.85, 48.6), (22.15, 48.6), (18.4, 48.6), (14.65, 40.0), (10.9, 40.0),
                              (7.15, 35.3), (3.4, 35.3), (-0.35, 35.3), (-4.1, 35.3), (-7.85, 30.3), (-11.6, 30.3), (-15.35, 30.3), (-19.05, 30.3), (-22.8, 25.5), (-26.55, 25.5), (-30.3, 25.5), (-34.05, 25.5), (-37.8, 20.7), (-41.55, 20.7)]
GATE = 33.4                                                          # (the bay a car goes out by, its glass slid away: bibliotekain.py)
WIDE, OPEN, HALL = 2.74, 9.7, 11.46                                  # (a slot's width; the foot of the glass over the open bays by the terrace; the top of the low glass hall)
G = Polygon([(-57.1, 11.2), *RNW, *RSE, (85.7, 4.6), (18.3, 4.6), (18.3, 11.2)])
clad(P, G.difference(shapely.unary_union([sbox(s, 4.0 if s > 18 else HALL, s + WIDE, y) for s, y in SLOTS])), GREY, at=(-41.55 - 0.5 * 1.0, 4.3), cell=(7.46, 4.8), wide=3.73)
trim(RNW + RSE, RIVER, -1)
for i, (s, y1) in enumerate(SLOTS):
    y0 = OPEN if s > 18 else HALL; n = max(1, round((y1 - y0) / 1.6)); slot(P, s, s + WIDE, y0, y1, 0.8, 'greenfoot', 3, n, dim(GREY, 0.88), skip='b')
    I = Plane((0, RIVER + 0.8, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); lv = [y for y in FLOORS if y0 + 1 < y < y1 - 1]
    for y in lv: rib(I, s, s + WIDE, y - 0.16, y + 0.2, 0, 0.1, 0xa9b7b4, T=t, skip='lr')
    for m in (1, 2): rib(I, s + WIDE * m / 3 - 0.035, s + WIDE * m / 3 + 0.035, y0, y1, 0, 0.14, 0x7f908e, skip='bt')
    for j in range(1, n):
        y = y0 + (y1 - y0) * j / n
        if all(abs(y - e) > 0.5 for e in lv): rib(I, s, s + WIDE, y - 0.03, y + 0.03, 0, 0.1, 0x7f908e, skip='lrb')
    for j, y in enumerate([*lv, y1]):                                # (the round lamps under each floor's ceiling, seen through the glass)
        if (i * 5 + j * 3) % 4 == 0: continue
        for e in (0.3, 0.72):
            c = s + WIDE * e; h = y - 0.75; t.face('lamp', [I.at(c + 0.3 * a, h + 0.12 * b, 0.02) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))], mixed(WARM, 0xcfc9b4, ((i + j) % 3) / 3), (0, -1, 0), lit=True)
    E = [y0, *lv, y1]
    for j, (a, b) in enumerate(zip(E, E[1:])):                       # (some of its floors stand lit at dusk: warm panes, brightest under the ceiling, the bars left dark between them)
        if not ((19 > a > 14 and i % 5 != 2) or (29 > a > 28 and i % 3 != 1) or (a > 37 and i % 2) or (a < 12 and i % 4 == 3)): continue
        b -= 0.2; a += 0.24 if a in lv else 0.05; m = max(2, round((b - a) / 1.5)); glow = lambda u, v, y, a=a, b=b: dim(mixed(0x86756a, 0xffe4c0, max(0.0, min(1.0, (y - a) / (b - a))) ** 1.3), tone); hue = i * 7 + j * 3
        for x in range(3):
            for y in range(m): tone = (0.98, 0.84, 0.92, 0.76, 0.96, 0.88)[(hue + x * 5 + y * (1 + x)) % 6]; x0, x1 = s + WIDE * x / 3 + 0.05, s + WIDE * (x + 1) / 3 - 0.05; h0, h1 = a + (b - a) * y / m + 0.035, a + (b - a) * (y + 1) / m - 0.035; t.face('lamp', [I.at(*c, 0.012) for c in ((x0, h0), (x1, h0), (x1, h1), (x0, h1))], glow, (0, -1, 0), lit=True)
    if s > 18:                                                       # (at the terrace: an open bay 2.6 m deep with three steps up to its glass)
        for w, d in ((s, 1), (s + WIDE, -1)): t.face('panels', [(w, RIVER, 4.6), (w, RIVER + 2.6, 4.6), (w, RIVER + 2.6, OPEN), (w, RIVER, OPEN)], dim(GREY, 0.9), (d, 0, 0))
        t.face('paint', [(s, RIVER, OPEN), (s + WIDE, RIVER, OPEN), (s + WIDE, RIVER + 2.6, OPEN), (s, RIVER + 2.6, OPEN)], 0x9fb0aa, (0, 0, -1)); D = Plane((0, RIVER + 2.6, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); pane(D, s, s + WIDE, 9.5 if s == GATE else 5.7, OPEN, 'podium', 2, 1)
        for j in range(0 if s == GATE else 3): t.box('stone', s, s + WIDE, RIVER + 0.35 * j + 0.1, RIVER + 2.6, 5.2 + 0.165 * j if j else 4.8, 5.2 + 0.165 * (j + 1), 0x8d9294, 'bews')
        if i % 3 == 0 and s != GATE: rib(D, s + 0.2, s + 1.4, 5.75, 8.1, 0, 0.08, 0x3f4a4c, T=q)

# the low glass hall before it, its flat roof and its corner under the great overhang
H = [(18.4, -25.7), (-42.2, -33.2), (-58.0, -35.12), (-68.0, -36.33)]; top = lambda u: HALL if u > -42.2 else HALL + (u + 42.2) * (HALL - 7.1) / 25.8
def along(a, b):
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]) if (-d[1] * 0 + d[0]) < 0 else (d[1], -d[0]); return Plane((*a, 0), (*d, 0), (0, 0, 1), (*n, 0)), L
A_, LA = along(H[0], H[1]); n = 28
for i in range(4): pane(A_, LA * i / 4, LA * (i + 1) / 4, 5.0, HALL - 0.35, 'radisson', n // 4, 2)
for i in range(n + 1): rib(A_, LA * i / n - 0.03, LA * i / n + 0.03, 5.0, HALL - 0.35, 0, 0.12, 0xb9c6c6, skip='bt')
for i in range(n):                                                   # (the hall's ceiling shines warm through the top of its glass, fainter the deeper one looks in)
    x0, x1, tone = LA * i / n + 0.06, LA * (i + 1) / n - 0.06, (0.95, 0.82, 0.9, 1.0, 0.76)[i * 3 % 5]
    for h0, h1, c0, c1 in ((HALL - 1.0, HALL - 0.42, 0xb39a84, 0xffe4c0), (HALL - 2.1, HALL - 1.0, 0x5d5c62, 0xb39a84)): t.face('lamp', [A_.at(*c, 0.015) for c in ((x0, h0), (x1, h0), (x1, h1), (x0, h1))], lambda u, v, y: dim(mixed(c0, c1, max(0.0, min(1.0, (y - h0) / (h1 - h0)))), tone), tuple(A_.n), lit=True)
rib(A_, 0, LA, HALL - 0.35, HALL + 0.12, -0.35, 0.16, WHITE, T=t, skip='l'); rib(A_, 0, LA, 5.0, 5.35, 0, 0.18, 0x9aa19f, T=t, skip='lb')
t.face('slabs', [(18.4, -25.4, HALL), (-42.2, -25.4, HALL), (-42.2, -33.0, HALL), (18.4, -25.6, HALL)], 0xd6d9d6, (0, 0, 1))
B_, LB = along(H[1], H[2]); glazed(B_, [(0, 5.0), (LB, 5.0), (LB, top(-58.0) - 0.3), (0, HALL - 0.3)], 'radisson', (2.27, 3.05)); C_, LC = along(H[2], H[3])
clad(C_, Polygon([(0, 3.2), (LC, 3.2), (LC, top(-68.0) - 0.3), (0, top(-58.0) - 0.3)]), 0xe2ddd2, 'slabs', wide=3.0, high=1.5)
for pl, L, u0, u1 in ((B_, LB, -42.2, -58.0), (C_, LC, -58.0, -68.0)): t.face('paint', [pl.at(0, top(u0) - 0.3, 0.12), pl.at(L, top(u1) - 0.3, 0.12), pl.at(L, top(u1) + 0.1, 0.12), pl.at(0, top(u0) + 0.1, 0.12)], WHITE, tuple(pl.n))

# ---------------------------------------------------------------- the roof: steel panels down both slopes, bands of windows across them
def roof(L, v0, v1, col, bands=(), rows=()):
    """bands: (u0, u1, v0, v1) glass let into the slope; rows: (u, v0, v1) a row of small windows lying in it."""
    h0 = 0.0
    for a, b in zip(L, L[1:]):
        P, l = pitch(a, b); G = sbox(v0, 0, v1, l); U = lambda u: (u - a[0]) / (b[0] - a[0]) * l
        for u0, u1, x0, x1 in bands:
            e0, e1 = max(0.0, min(U(u0), U(u1))), min(l, max(U(u0), U(u1)))
            if e1 - e0 < 0.15 or x0 >= v1 or x1 <= v0: continue
            G = G.difference(sbox(x0, e0, x1, e1)); slot(P, x0, x1, e0, e1, 0.35, 'novira', max(1, round((x1 - x0) / 1.5)), max(1, round((e1 - e0) / 1.3)), SILVER)
        for u, x0, x1 in rows:
            if a[0] <= u < b[0] and x0 >= v0 - 0.1 and x1 <= v1 + 0.1: e = min(max(U(u), 0.6), l - 0.6); pane(P, x0, x1, e - 0.5, e + 0.5, 'windark', max(1, round((x1 - x0) / 1.45)), 1, 0.03)
        clad(P, G, col, cell=((v1 - v0) / max(1, round((v1 - v0) / 8.5)), 12.0), at=(v0, 0.0), wide=1.7, high=1.2, tone=0.022); h0 += l


BANDS = [(-62.5, -60.8, -13.4, 16.7), (-46.3, -44.2, -13.4, 16.7), (-24.6, -22.5, -13.4, 16.7), (16.4, 18.0, -13.4, 16.7), (-50.6, -49.2, -23.5, -16.2), (-23.0, -21.4, -23.5, -16.2), (45.5, 46.9, -13.5, 16.7), (45.5, 46.9, -23.5, -15.5), (66.0, 67.6, -13.5, 16.7), (66.0, 67.6, -23.5, -15.5)]
ROWS2 = [(38.0, 8.0, 17.0), (38.0, -24.0, -16.5), (42.0, -24.0, -16.5), (41.5, 10.5, 17.0), (50.2, 0.5, 17.0), (50.2, -24.2, -16.0), (54.0, -14.5, -4.0), (54.0, -24.2, -16.0), (58.5, 3.0, 17.0), (61.8, -14.5, 17.0), (61.8, -24.2, -16.0), (72.5, -14.5, 17.0), (72.5, -24.2, -16.0), (76.2, -14.5, 2.0), (79.5, -14.5, 17.0), (79.5, -24.2, -16.0), (-72.2, 0.0, 6.0), (-55.0, 6.0, 16.7), (-37.0, -13.4, 4.0), (-34.5, 4.0, 16.7), (-14.0, 4.0, 16.7), (2.0, 5.0, 16.7), (11.5, -13.4, 16.7)]
roof(NW, STEP, STREET, STEEL, BANDS, ROWS2); roof(SE, STEP, STREET, SILVER, BANDS, ROWS2); roof(RNW, RIVER, STEP, STEEL, BANDS); roof([RNW[-1], *RSE], RIVER, STEP, SILVER, BANDS, ROWS2)
Pm = Polygon([(-79.9, 4.9), *NW, *SE, (85.7, 4.9)]); Pr = Polygon([(-57.1, 4.9), *RNW, *RSE, (85.7, 4.9)])
clad(wall(STEP, 1), Pr.difference(Pm).buffer(0), SILVER); D = Pm.difference(Pr).buffer(0)
clad(wall(STEP, -1), D.intersection(sbox(-57.1, 0, 90, 60)), SILVER); clad(wall(STEP, -1), D.intersection(sbox(-80, 0, -57.1, 60)), 0x8fb8ae, wide=2.6, high=1.6)
trim(NW[:3], STEP, -1); trim(NW[3:], STEP, -1, 0.3)
for v0, v1, y0 in ((RIVER, STREET, -0.6),): clad(end(85.7, 1), sbox(v0, y0, v1, 6.9), SILVER)
clad(end(-79.9, -1), sbox(STEP, 0.0, STREET, 6.3), GREY)

# the overhang at the north corner: its slope towards the square, its great fold to the river, and the white lip
A, B, C, D, E_, F_ = (-57.1, STEP, 21.2), (-57.1, RIVER, 21.2), (-68.0, -33.85, 10.3), (-68.0, STEP, 10.3), (-68.0, -36.33, 7.1), (-42.2, -33.2, HALL)
P, L = pitch((-68.0, 10.3), (-57.1, 21.2)); clad(P, Polygon([(STEP, 0), (-33.85, 0), (RIVER, L), (STEP, L)]), STEEL, wide=1.7)
n_ = np.cross(np.subtract(F_, B), np.subtract(E_, B)); n_ = n_ / np.linalg.norm(n_) * (1 if n_[2] > 0 else -1); a_ = np.subtract(F_, E_) / np.linalg.norm(np.subtract(F_, E_)); b_ = np.cross(n_, a_); b_ = b_ * (1 if b_[2] > 0 else -1); K = Plane(E_, a_, b_, n_); on = lambda p: (float(np.dot(np.subtract(p, E_), a_)), float(np.dot(np.subtract(p, E_), b_)))
glazed(K, [on(p) for p in (E_, F_, B, C)], 'sheet', (1.7, 1.7)); z = (-42.2, RIVER, HALL)
t.face('paint', [z, B, F_], WHITE, (0.35, -0.5, 0.8))
for a, b in ((B, C), (B, F_), (A, B), (C, E_)): t.bar('paint', a, b, 0.22, 0.3, WHITE)
for a, b in ((D, C), (C, E_)): t.face('paint', [(-68.05, a[1], a[2] + 0.05), (-68.05, b[1], b[2] + 0.05), (-68.05, b[1], b[2] - 0.65), (-68.05, a[1], a[2] - 0.65)], WHITE, (-1, 0, 0))
DOOR, FL, IN = -60.0, 5.5, (-20.6, -18.0)
us, vs = [-68.0, -66.6, -65.4, -64.2, -63.0, -61.8, DOOR], [STEP, *[-31.5 + 3.5 * b / 2 for b in range(9, -1, -1)], -33.85]
shine = lambda a, b, y: mixed(0x6f666a, 0xe6c9a2, max(0.0, 1 - min(math.hypot(a * t.c + b * t.s + 66.6 - 2.4 * i, -a * t.s + b * t.c + 31.5 - 3.5 * j) for i in range(3) for j in range(5)) / 1.9) * 0.75)
for x0, x1 in zip(us, us[1:]):                                      # (the ceiling over the entrance, warm round each lamp in it)
    for w0, w1 in zip(vs, vs[1:]): t.face('lamp', [(x0, w0, 9.65), (x1, w0, 9.65), (x1, max(w1, -33.85 + 0.55 * (x1 + 68) / 8), 9.65), (x0, max(w1, -33.85 + 0.55 * (x0 + 68) / 8), 9.65)], shine, (0, 0, -1), lit=True)
t.face('paint', [(-68.0, -33.85, 9.65), (-68.0, -36.2, 6.5), (DOOR, -35.3, 7.6), (DOOR, -33.3, 9.65)], 0xd9d3c6, (0, 1, -1), lit=True)
for a in range(3):
    for b in range(5): t.face('lamp', [(-66.6 + a * 2.4 + 0.16 * x, -31.5 + b * 3.5 + 0.16 * y, 9.62) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], WARM, (0, 0, -1), lit=True)
P = end(DOOR, -1); clad(P, Polygon([(-35.3, FL), (-26.9, FL), (-26.9, 9.65), (-33.3, 9.65), (-35.3, 7.6)]), 0xd9d3c6, 'slabs', wide=3.0, high=1.5)
pane(P, -26.9, STEP, 8.3, 9.65, 'podium', 6, 1); [t.face('lamp', [(DOOR - 0.03, v0 + 0.06, 8.45), (DOOR - 0.03, v0 + 1.8, 8.45), (DOOR - 0.03, v0 + 1.8, 9.55), (DOOR - 0.03, v0 + 0.06, 9.55)], lambda u, v, y: mixed(0xa08c78, 0xffe4c0, (y - 8.45) / 1.1), (-1, 0, 0), lit=True) for v0 in [-26.9 + 1.925 * i for i in range(6)]]; pane(P, -26.9, -25.6, FL, 8.3, 'podium', 1, 2); pane(P, IN[1], STEP, FL, 8.3, 'podium', 2, 2); pane(P, -22.3, IN[0], FL, 8.3, 'podium', 1, 2)
rib(P, -26.9, STEP, 8.18, 8.42, 0, 0.14, 0x9aa1a5, T=t)
for g, v in zip((-1, 1), IN): q.box('paint', DOOR - 0.1, DOOR + 0.1, v - 0.06, v + 0.06, FL, 8.3, 0x3a4046, 'bt')
for v in (-24.0,):                                                   # (a door that turns: a drum of glass with its four leaves; its neighbour stands open as a wide one, IN: bibliotekain.py)
    t.face('paint', [(DOOR, v - 1.65, FL), (DOOR, v + 1.65, FL), (DOOR, v + 1.65, 8.3), (DOOR, v - 1.65, 8.3)], 0x2b3036, (-1, 0, 0))
    for i in range(6):
        a, b = math.pi * (0.5 + i / 6), math.pi * (0.5 + (i + 1) / 6); p, r = (DOOR + 1.6 * math.cos(a), v + 1.6 * math.sin(a)), (DOOR + 1.6 * math.cos(b), v + 1.6 * math.sin(b)); o = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
        if i in (0, 1, 4, 5): t.face('curtain podium', [(*p, FL), (*r, FL), (*r, 7.95), (*p, 7.95)], GLASS, o, True, uv=[(i, 0), (i + 1, 0), (i + 1, 1), (i, 1)])
        t.face('paint', [(*p, 7.95), (*r, 7.95), (*r, 8.35), (*p, 8.35)], 0xaeb4b6, o); q.box('paint', p[0] - 0.05, p[0] + 0.05, p[1] - 0.05, p[1] + 0.05, FL, 7.95, 0x3a4046, 'bt')
    for i in range(4):
        a = math.pi * (0.25 + i / 2); t.face('sheet', [(DOOR, v, FL), (DOOR + 1.5 * math.cos(a), v + 1.5 * math.sin(a), FL), (DOOR + 1.5 * math.cos(a), v + 1.5 * math.sin(a), 7.9), (DOOR, v, 7.9)], 0x8fa3a6, (math.sin(a), math.cos(a), 0)) if math.cos(a) < 0 else None
for v, c in ((-31.6, 0xe7a13a), (-30.2, 0x4a3f86), (-28.8, 0xcf3f55)): t.box('paint', DOOR - 0.12, DOOR, v - 0.6, v + 0.6, 5.9, 9.0, c, 'e')
t.face('slabs', [(DOOR, -35.3, FL), (-68, -36.2, FL), (-68, -36.2, 6.6), (DOOR, -35.3, 7.7)], 0xd9d3c6, (0, 1, 0))

# ---------------------------------------------------------------- the crown: a sheet of glass bent up at the ridge, a glass box looking north west beside it
P, L = pitch(NW[-1], (20.7, 62.8)); glazed(P, [(STEP, 0), (STREET, 0), (STREET, L), (STEP, L)], 'drum', (1.55, 2.3))
P, L = pitch((20.7, 62.8), (25.4, 74.8)); glazed(P, [(STEP, 0), (-7.9, 0), (-7.9, L), (STEP, L)], 'drum', (1.55, 2.3))
P, L = pitch((23.2, 69.2), (25.4, 74.8)); glazed(P, [(-7.9, 0), (10.3, 0), (10.3, L), (-7.9, L)], 'drum', (1.55, 2.0))
glazed(end(20.7, -1), [(-7.9, 62.8), (STREET, 62.8), (STREET, 70.6), (-7.9, 70.6)], 'drum', (1.65, 2.6))
P, L = pitch((25.4, 74.8), (28.8, 66.0)); glazed(P, [(STEP, 0), (10.3, 0), (10.3, L), (STEP, L)], 'drum', (1.55, 2.35)); clad(P, sbox(-6.0, 4.4, 4.5, 7.6), SILVER, d=0.05, wide=1.7)
P, L = pitch((28.8, 66.0), SE[0]); clad(P, sbox(STEP, 0, STREET, L), SILVER, cell=(8.5, 12), at=(STEP, 0), wide=1.7)
for x0, x1, e in ((6.0, 17.5, 2.6), (-4.5, 4.0, 5.2), (8.5, 17.5, 8.0)): pane(P, x0, x1, e, e + 0.9, 'windark', round((x1 - x0) / 1.45), 1, 0.03)
glazed(wall(10.3, 1), [(23.2, 69.2), (28.8, 66.0), (25.4, 74.8)], 'drum', (1.6, 2.35)); glazed(wall(-7.9, -1), [(20.7, 62.8), (23.2, 69.2), (20.7, 70.6)], 'drum', (1.6, 2.35))
glazed(wall(STEP, -1), [(18.2, 56.4), (32.9, 55.6), (28.8, 66.0), (25.4, 74.8)], 'greenfoot', (1.7, 1.9), col=0x7f9c98)
t.face('panels', [(20.7, 10.3, 70.65), (28.8, 10.3, 66.05), (28.8, STREET, 66.05), (20.7, STREET, 70.65)], SILVER, (0.5, 0, 1)); t.face('panels', [(20.7, -7.9, 70.65), (23.2, -7.9, 69.25), (23.2, 10.3, 69.25), (20.7, 10.3, 70.65)], SILVER, (0.5, 0, 1))
glazed(end(31.9, 1), [(-10.9, 58.1), (-6.7, 58.1), (-6.7, 70.0), (-10.9, 70.0)], 'greenfoot', (1.4, 2.4), col=0x7f9c98)
for v, n in ((-10.9, -1), (-6.7, 1)): glazed(wall(v, n), [(31.9, 58.1), (31.9, 70.0), (28.1, 67.8)], 'drum', (1.3, 2.4))
P, L = pitch((28.1, 67.8), (31.9, 70.0)); glazed(P, [(-10.9, 0), (-6.7, 0), (-6.7, L), (-10.9, L)], 'drum', (1.4, 1.5))
R = [((18.2, STEP, 56.4), (25.4, STEP, 74.8)), ((25.4, STEP, 74.8), (25.4, 10.3, 74.8)), ((25.4, STEP, 74.8), (32.9, STEP, 55.6)), ((25.4, 10.3, 74.8), (28.8, 10.3, 66.0)), ((25.4, 10.3, 74.8), (23.2, 10.3, 69.2)), ((20.7, -7.9, 70.6), (20.7, STREET, 70.6)), ((20.7, -7.9, 62.8), (20.7, -7.9, 70.6)), ((28.8, 10.3, 66.0), (28.8, STREET, 66.0)),
     ((28.1, -10.9, 67.8), (31.9, -10.9, 70.0)), ((31.9, -10.9, 70.0), (31.9, -6.7, 70.0)), ((31.9, -6.7, 70.0), (28.1, -6.7, 67.8)), ((31.9, -10.9, 58.1), (31.9, -10.9, 70.0)), ((31.9, -6.7, 58.1), (31.9, -6.7, 70.0))]
for a, b in R: t.bar('paint', a, b, 0.2, 0.2, 0xd9e2e4)

k.lathe('metal', *S.uv(W(25.4, -5.5)), [(0.07, 74.6), (0.025, 78.8)], 0xc6cdd0, 5, False)          # (a mast as thin as a rod on the ridge)

# three lanterns in the back of the roof, their glass to the north west
for u, y0, y1 in ((-11.8, 44.0, 48.5), (-6.1, 46.8, 51.2), (-0.5, 49.5, 53.9)):
    yb = y1 - 2.45; glazed(end(u, -1), [(-15.7, y0), (0.7, y0), (0.7, y1), (-15.7, y1)], 'drum', (1.64, 1.5)); t.face('panels', [(u, -15.7, y1 + 0.02), (u + 4.05, STEP, yb), (u + 4.05, 0.7, yb), (u, 0.7, y1 + 0.02)], SILVER, (0.5, 0, 1))
    glazed(wall(0.7, 1), [(u, y0), (u + 4.05, yb), (u, y1)], 'drum', (1.35, 1.5)); a, b = (u + 1.5, -16.3, y0), (u + 4.1, -17.2, yb - 0.2); t.face('curtain drum', [(u, -15.7, y0 - 0.4), a, b, (u, -15.7, y1)], GLASS, (-0.3, -1, 0), True, uv=[(0, 0), (1, 0), (3, 1), (0, 3)]); t.face('panels', [(u, -15.7, y1), b, (u + 4.05, STEP, yb)], SILVER, (0.3, 0, 1))
    for a, b in (((u, -15.7, y0), (u, -15.7, y1)), ((u, -15.7, y1), (u, 0.7, y1)), ((u, 0.7, y0), (u, 0.7, y1)), ((u, 0.7, y1), (u + 4.05, 0.7, yb)), ((u, -15.7, y1), (u + 4.1, -17.2, yb - 0.1))): t.bar('paint', a, b, 0.22, 0.22, WHITE)

# the glass box in the slope over the entrance's square, and the house's name standing under it
u0, u1, v0, v1 = -66.8, -63.8, -14.5, 2.7; glazed(end(u0, -1), [(v0, 15.9), (v1, 15.9), (v1, 18.9), (v0, 18.9)], 'greenfoot', (2.15, 1.5)); t.face('panels', [(u0, v0, 19.12), (u1, v0, 17.7), (u1, v1, 17.7), (u0, v1, 19.12)], SILVER, (0.4, 0, 1))
rib(end(u0, -1), v0 - 0.15, v1 + 0.15, 15.3, 15.95, 0, 0.15, WHITE, T=t); rib(end(u0, -1), v0 - 0.15, v1 + 0.15, 18.85, 19.15, -0.2, 0.15, WHITE, T=t)
for v, n in ((v0, -1), (v1, 1)): t.face('paint', [(u0, v, 15.3), (u1, v, 17.3), (u1, v, 17.7), (u0, v, 19.1)], 0xcbd6d6, (0, n, 0))
O8 = [(0.3, 0), (0.7, 0), (1, 0.25), (1, 0.75), (0.7, 1), (0.3, 1), (0, 0.75), (0, 0.25), (0.3, 0)]
FONT = {'L': [[(0, 1), (0, 0), (0.85, 0)]], 'A': [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.3), (0.8, 0.3)]], 'T': [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]], 'V': [[(0, 1), (0.5, 0), (1, 1)]], 'I': [[(0.5, 0), (0.5, 1)]], 'J': [[(0.8, 1), (0.8, 0.22), (0.55, 0), (0.2, 0), (0, 0.25)]],
        'S': [[(0.95, 0.82), (0.7, 1), (0.25, 1), (0.03, 0.77), (0.25, 0.55), (0.75, 0.45), (0.97, 0.23), (0.72, 0), (0.25, 0), (0, 0.2)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]], 'C': [[(1, 0.75), (0.7, 1), (0.3, 1), (0, 0.75), (0, 0.25), (0.3, 0), (0.7, 0), (1, 0.25)]], 'O': [O8],
        'B': [[(0, 0), (0, 1), (0.7, 1), (0.9, 0.78), (0.7, 0.54), (0, 0.54)], [(0.7, 0.54), (0.97, 0.27), (0.7, 0), (0, 0)]], 'E': [[(0.85, 1), (0, 1), (0, 0), (0.85, 0)], [(0, 0.52), (0.7, 0.52)]], 'K': [[(0, 0), (0, 1)], [(0.95, 1), (0, 0.42)], [(0.35, 0.62), (1, 0)]]}
FONT['Ā'], FONT['Ē'] = FONT['A'] + [[(0.25, 1.22), (0.75, 1.22)]], FONT['E'] + [[(0.2, 1.22), (0.75, 1.22)]]
name = 'LATVIJAS NACIONĀLĀ BIBLIOTĒKA'; adv = {'I': 0.55, ' ': 0.95}; full = sum(adv.get(c, 1.0) for c in name); x = -11.7; one = 26.7 / full; hy, hh, w = 10.75, 1.45, 0.13
for c in name:
    a = adv.get(c, 1.0) * one; wide = a * 0.74 if c != 'I' else 0
    for line in FONT.get(c, []):
        for p, r in zip(line, line[1:]):
            A, B = ((x + a * 0.13 + e[0] * wide if c != 'I' else x + a / 2, hy + e[1] * hh) for e in (p, r)); l = math.dist(A, B) or 1; d = ((B[0] - A[0]) / l * w, (B[1] - A[1]) / l * w); A = (A[0] - d[0] * 0.7, A[1] - d[1] * 0.7); B = (B[0] + d[0] * 0.7, B[1] + d[1] * 0.7); o = (-d[1], d[0])
            Q = [(A[0] - o[0], A[1] - o[1]), (B[0] - o[0], B[1] - o[1]), (B[0] + o[0], B[1] + o[1]), (A[0] + o[0], A[1] + o[1])]; t.face('milk', [(-74.0, *e) for e in Q], 0xfffdf6, (-1, 0, 0), lit=True)
            for e, g, s in ((Q[0], Q[1], -1), (Q[3], Q[2], 1)): q.face('paint', [(-74.0, *e), (-74.0, *g), (-73.8, *g), (-73.8, *e)], 0xd8dbd8, (0, o[0] * s, o[1] * s))
    x += a
t.bar('paint', (-73.85, -12.2, hy - 0.22), (-73.85, 15.5, hy - 0.22), 0.16, 0.14, 0x50585e)
for i in range(15): v = -11.6 + i * 1.9; q.bar('paint', (-73.85, v, hy - 0.2), (-72.9, v, 11.2), 0.07, 0.07, 0x50585e)

import biblioteka_square as square                                   # noqa: E402

if __name__ == '__main__':
    square.build(S, k, f, t, W)
    print(f'main {sum(len(e.p) - 2 for e in k.f)} fine {sum(len(e.p) - 2 for e in f.f)} triangles')
    if 'draft' not in sys.argv: k.shade(2.6, 14, 0.5, others=[f]); f.shade(0.8, 8, 0.5, others=[k])
    S.save(dict(main=k, fine=f))
