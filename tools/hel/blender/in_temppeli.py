"""Inside the Rock Church, Temppeliaukio (Timo and Tuomo Suomalainen, 1969), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and
naves.py; its outside is temppeli.py, whose street entrance stands open in the middle.

What is known: a round hall blasted out of the hill, its walls the bare red and grey rock with a dry wall of the blasted stones on top; a dome of copper bands 24 m
wide, 13 m over the floor, on some hundred and eighty thin ribs of concrete with daylight between them; the way in, level with the street, through a low concrete passage
under the copper-clad gallery; pews in two blocks with a broad aisle, their cushions violet; the organ on the left wall, the altar straight ahead on a low step. The front at
the street and the edge of the roof's glass are the city's air photo's (temppeli_plan.py). What is guessed: how the rock runs behind the gallery, the pews' rows.
u: along the street front to the east, v: out to the street, 0 0 under the dome's middle.
Run: /tmp/bv/bin/python tools/hel/blender/in_temppeli.py"""
import os
import random
import sys

HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE_, '..', '..', 'tartu', 'blender'), HERE_]
from naves import *                                                       # noqa: E402
from temppeli_plan import C, STREET as FL, WAY as way, glass          # noqa: E402

CON, COPPER, PEW, CUSHION, FLOOR = 0xb4afa6, 0x9a4f35, 0x26343f, 0x7a3a68, 0xaaa59c
ROCKS = (0x9d7466, 0x8a7a74, 0xa58272, 0x7f7672, 0xb08b7a, 0x94827a)
G, M, HW, CEIL = 30.2, 0.42, 3.7, 27.1                                                        # (the glass line; the passage's middle, half its width, its ceiling)
R0 = random.Random(1969)
roof_ = lambda a: glass(a + way)                                                          # (where the ring of glass ends; a: this frame's angle)
rock = lambda a: roof_(a) - 1.75 + 0.25 * math.sin(7 * a + 1)                               # (the hall's foot)
edge = Polygon([((roof_(a) + 2.3) * math.cos(a), (roof_(a) + 2.3) * math.sin(a)) for a in (math.radians(q) for q in range(0, 360, 12))])
out = list(unary_union([edge, box(M - HW - 3.6, 0, M + HW + 3.6, G)]).exterior.coords)[:-1]
begin('temppeli', C, (C[0] + math.cos(way), C[1] + math.sin(way)), out, FL, 38.0, CEIL, 38.0, city='hel'); k = kit('in')
d = door('the street entrance', (M, G), 2 * HW - 1.4, 2.6, CEIL, g=FL); gate(d, leaves=False, thick=0.4)

# ---------------------------------------------------------------- the floor; the passage from the street
N = 36; A = [2 * math.pi * i / N for i in range(N)]; ring = [(rock(a) * math.cos(a), rock(a) * math.sin(a)) for a in A]
nave = Polygon(ring); passage = box(M - HW, 8, M + HW, G); stone = lambda i, j: dim(FLOOR, 0.94 + 0.04 * ((i * 5 + j * 3) % 4))
hall(unary_union([nave, passage]), col=stone, ceil=None, size=1.5, cy=36.0)
V0 = 15.4
for e in (-1, 1):
    l = Line((M + e * HW, V0), (M + e * HW, G), (-e, 0)); inner(k, l, 0, l.L, FL, CEIL, 'lit concrete', CON, 2.0); both(l.a, l.b, l.n, CEIL + 3)
    l.block(k, 'lit wood', 1.2, 4.6, 0, 0.35, FL + 0.42, FL + 0.5, PEW, 'ib'); l.block(k, 'lit concrete', 5.6, 8.2, 0, 0.05, FL + 1.1, FL + 2.1, dim(COPPER, 0.8), 'i')
    k.face('lit concrete', [(M + e * HW, V0, FL), (M + e * (HW + 2.4), V0 - 0.1, FL), (M + e * (HW + 2.4), V0 - 0.1, CEIL), (M + e * HW, V0, CEIL)], CON, (0, -1, 0))
tiles(k, 'lit concrete', box(M - HW, 13.0, M + HW, G), CEIL, 2.0, dim(CON, 0.92), -1)
for v in (17.5, 20.5, 23.5, 26.5): strip(k, (M - 2.2, v), (M + 2.2, v), CEIL - 0.02, 0.14, 0.9)

# ---------------------------------------------------------------- the rock: a rough net of it, and the dry wall of blasted stones on its top
B = 72; rows = [(0.0, 0.0), (1.6, 0.25), (3.2, 0.0), (4.7, 0.35), (6.0, 0.1)]; TOP = FL + 6.0; EDGE = 31.45
def rib_of(i): a = 2 * math.pi * i / B; return a, rock(a)
net = []
for i in range(B):
    a, r = rib_of(i); col = []
    for j, (h, o) in enumerate(rows): b = a + (R0.uniform(-0.02, 0.02) if 0 < j < 4 else 0); q = r + o + (R0.uniform(-0.28, 0.32) if j else 0.0); col.append((q * math.cos(b), q * math.sin(b), FL + h + (R0.uniform(-0.35, 0.35) if 0 < j < 4 else 0)))
    net.append(col)
opened = lambda p: abs(p[0] - M) < HW + 0.05 and p[1] > 0
def quad(P, c, n):
    for t in ((P[0], P[1], P[2]), (P[0], P[2], P[3])): k.face('lit stone', list(t), dim(c, R0.uniform(0.84, 1.14)), n)
for i in range(B):
    e = (i + 1) % B; a = 2 * math.pi * (i + 0.5) / B; n = (-math.cos(a), -math.sin(a), 0.1); m = net[i][0]
    for j in range(4):
        P = [net[i][j], net[e][j], net[e][j + 1], net[i][j + 1]]
        if min(p[2] for p in P) < CEIL + 0.5 and any(opened(p) for p in P): continue
        wet = 0.72 if math.sin(9 * a) * math.sin(4 * a + 1) > 0.45 else 1.0; quad(P, dim(mixed(ROCKS[R0.randrange(6)], 0xa0705f, 0.35), wet * (0.86 + 0.05 * j)), n)
    # two rows of stones up to the foot of the roof, then the ledge under the glass
    r0, r1 = rib_of(i)[1] + 0.1, rib_of(i + 1)[1] + 0.1; a0, a1 = 2 * math.pi * i / B, 2 * math.pi * (i + 1) / B; w0, w1 = roof_(a0) + 0.1, roof_(a1) + 0.1; u = lambda a, r, y: (r * math.cos(a), r * math.sin(a), y)
    ys = [TOP, TOP + 0.5, TOP + 1.05, EDGE]
    for y0, y1 in zip(ys, ys[1:]): c = 0.5 + R0.uniform(-0.2, 0.2); am, rm = a0 + (a1 - a0) * c, r0 + (r1 - r0) * c; [k.face('lit rubble', [u(p, q, y0), u(s, t, y0), u(s, t, y1), u(p, q, y1)], dim(ROCKS[R0.randrange(6)], R0.uniform(0.85, 1.2)), n) for p, q, s, t in ((a0, r0, am, rm), (am, rm, a1, r1))]
    k.face('lit rubble', [net[i][4], net[e][4], u(a1, r1, TOP), u(a0, r0, TOP)], ROCKS[1], (0, 0, 1)); k.face('lit concrete', [u(a0, r0, EDGE), u(a1, r1, EDGE), u(a1, w1, EDGE), u(a0, w0, EDGE)], CON, (0, 0, 1))
for i in range(N):
    p, q = ring[i], ring[(i + 1) % N]; a = A[i] + math.pi / N; n = (-math.cos(a), -math.sin(a)); s = LineString([p, q]).difference(box(M - HW, 0, M + HW, 40))
    if not s.is_empty and s.length > 0.2: P = list(s.coords); both(P[0], P[-1], n, 34.0)

# ---------------------------------------------------------------- the ring of daylight between the ribs, the copper dome
RD, YD, YF = 12.2, 33.95, 31.55; n = 96
for i in range(48):
    a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48; u = lambda t, r, y: (r * math.cos(t), r * math.sin(t), y); c = (a + b) / 2; T = lambda y: mixed(DUSK2, 0xc4cce0, (y - YF) / (YD - YF))
    k.face('lamp', [u(a, RD, YD), u(b, RD, YD), u(b, roof_(b), YF), u(a, roof_(a), YF)], 0x9fabc8, (0, 0, -1), True)
for i in range(n): a = 2 * math.pi * (i + 0.5) / n; k.bar('lit render', (RD * math.cos(a), RD * math.sin(a), YD - 0.12), ((roof_(a) + 0.05) * math.cos(a), (roof_(a) + 0.05) * math.sin(a), YF - 0.02), 0.13, 0.42, 0xded9cf, 'azt')
dome(k, 0, 0, RD, YD, 3.3, lambda i, j: dim(COPPER, (0.8, 1.0, 0.86, 1.08, 0.9, 1.0, 0.82)[j] * (0.985 + 0.015 * ((i * 7 + j) % 3))), n=48, m=7, part='lit metal')
drum(k, 0, 0, RD, YD - 0.35, YD, dim(COPPER, 0.75), n=48, part='lit metal')
for a in (20, 75, 140, 200, 262, 318):
    for q in (-3, 0, 3): t = math.radians(a + q); u_, v_ = 9.6 * math.cos(t), 9.6 * math.sin(t); k.box('lamp', u_ - 0.1, u_ + 0.1, v_ - 0.1, v_ + 0.1, 35.35, 35.55, 0xffd9a0, 't', True)
    t = math.radians(a); H.lamps.append((9.0 * math.cos(t), 9.0 * math.sin(t), 34.9, 3.4))

# ---------------------------------------------------------------- the gallery over the way in, clad in copper
VG, Y0, Y1 = 10.6, CEIL, CEIL + 1.55; hw = 12.2; g = Line((-hw, VG), (hw, VG), (0, -1)); m = 14
for i in range(m):
    s0, s1 = g.L * i / m, g.L * (i + 1) / m; c = dim(COPPER, 0.95 + 0.12 * (i % 3)); k.face('lit metal', [g.P(s0, 0, Y0), g.P(s1, 0, Y0), g.P(s1, 0.75, Y1), g.P(s0, 0.75, Y1)], c, (0, -1, -0.4)); k.face('lit metal', [g.P(s0, 0.75, Y1), g.P(s1, 0.75, Y1), g.P(s1, 0.45, Y1 + 0.06), g.P(s0, 0.45, Y1 + 0.06)], dim(COPPER, 1.25), (0, 0, 1)); k.face('lit concrete', [g.P(s0, 0.45, Y1), g.P(s1, 0.45, Y1), g.P(s1, 0.45, Y0 + 0.4), g.P(s0, 0.45, Y0 + 0.4)], CON, (0, 1, 0))
up = nave.buffer(0.5).intersection(box(-30, VG, 30, 30)); tiles(k, 'lit metal', up.difference(box(M - HW, 13.0, M + HW, 30)), Y0, 2.0, dim(COPPER, 0.7), -1); tiles(k, 'lit concrete', up, Y0 + 0.4, 2.2, CON, 1)
for v in (11.6, 12.7, 13.8): w = math.sqrt(16.0 ** 2 - v ** 2) - 0.6; k.box('lit wood', -w, w, v, v + 0.4, Y0 + 0.8, Y0 + 0.88, CUSHION, 'b'); k.box('lit wood', -w, w, v + 0.42, v + 0.5, Y0 + 0.4, Y0 + 1.25, PEW, 'b')
for e in (-1, 1): pier(k, M + e * (HW + 0.3), 13.6, 0.3, 1.5, FL, CEIL, CON, 'lit concrete', foot=0.05, crown=0.05)
for u_ in (-8.6, -5.6, 6.6, 9.6): H.lamps.append((u_, 12.6, CEIL - 0.3, 0.8)); k.box('lamp', u_ - 0.12, u_ + 0.12, 12.48, 12.72, CEIL - 0.05, CEIL - 0.01, 0xffe3b8, 't', True)

# ---------------------------------------------------------------- the pews, the organ with the choir's steps, the altar
def block(u0, u1, v0, v1):
    pews(k, u0, u1, v0, v1, (0, -1), 1.02, PEW, ends=0x3b4a55)
    for i in range(max(1, int((v1 - v0) / 1.02))): b = v1 - (i + 0.5) * (v1 - v0) / max(1, int((v1 - v0) / 1.02)); k.box('lit render', u0 + 0.12, u1 - 0.12, b - 0.24, b + 0.1, FL + 0.46, FL + 0.55, CUSHION, 'b')
block(-8.7, -2.3, -2.6, 6.6); block(2.5, 9.0, -3.6, 6.6)
l = Line((-14.6, 1.2), (-13.2, -6.2), (1, 0.19)); organ(k, l, l.L / 2, 6.0, FL + 1.5, 5.2, -0.9, 1.1, 0x9a7442, 0xc98f4a, 2); l.block(k, 'lit wood', 0.2, l.L - 0.2, -0.9, 0.1, FL, FL + 1.55, 0x3a332e, 'ib'); post(*l.p(l.L / 2, -0.4), l.L / 2, 0.7, FL + 3, l.d)
on = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
for i in range(3): dais(k, Polygon([on(14.0, a) for a in range(222, 249, 6)] + [on(13.0 - i, a) for a in range(246, 221, -6)]), FL + 0.6 - 0.3 * i, FL + 0.9 - 0.3 * i, 0x3f3a37, 'lit wood', 1, stop=i == 2)
dais(k, Polygon([(-2.6, -14.0), (-2.4, -11.6), (0.5, -10.7), (4.4, -11.2), (6.4, -12.6), (6.2, -13.4)]), FL, FL + 0.3, 0xb7b1a6, 'lit concrete', 1)
k.box('lit granite', 1.0, 3.6, -13.0, -12.0, FL + 1.12, FL + 1.3, 0x8f8580, ''); [k.box('lit granite', a, a + 0.3, -12.8, -12.2, FL + 0.3, FL + 1.12, 0x7d7470, 'b') for a in (1.4, 2.9)]
k.box('lit metal', -0.6, -0.5, -12.9, -12.8, FL + 0.3, FL + 2.6, 0xb9975a, 'b'); k.box('lit metal', -1.05, -0.05, -12.9, -12.8, FL + 2.0, FL + 2.1, 0xb9975a, '')
k.box('lit wood', 4.6, 5.3, -11.9, -11.5, FL + 0.3, FL + 1.45, 0x8a2f3a, 'b'); rail(k, (-1.4, -10.9), (0.5, -10.3), 0.6, PEW, 0.6); rail(k, (3.0, -10.6), (4.6, -10.8), 0.6, PEW, 0.6)
for a, b in (((-1.4, -10.6), (0.5, -10.0)), ((3.0, -10.3), (4.6, -10.5))): q = Line(a, b, (0, 1)); q.block(k, 'lit render', 0, q.L, 0, 0.4, FL + 0.1, FL + 0.28, CUSHION, 'b')
for p in ((-2.9, -10.9), (6.9, -11.6), (-12.4, 8.6), (12.6, 8.4)): plant(k, *p, 1.1, 0.4, 0x8f8a82)
H.lamps += [(2.0, -11.0, FL + 5.0, 3.5), (-11.8, -2.5, FL + 5.4, 2.6)]
H.dig.append((Polygon([(-6.0, G - 1.4), (-6.0, 33.0), (-18.5, 43.3), (-16.0, 46.5), (0, 41), (9.6, 39.5), (7.4, 34.6), (5.4, 33.2), (5.4, G - 1.4)]), FL - 0.1))          # (the street's level before the doors and in to them, which the map's hill lies over)
end(power=1.5, sky=(0.62, 0.68, 0.86))
