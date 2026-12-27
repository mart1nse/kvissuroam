"""Inside the Rock Church, Temppeliaukio (Timo and Tuomo Suomalainen, 1969), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and
naves.py; its outside is temppeli.py, whose street entrance stands open in the middle.

What is known (some thirty open photographs of the inside, looked at only): a round hall blasted out of the hill, its walls the bare rock, red by the organ, pale and
streaked with rust behind the altar, black where water runs on the right, with a dry wall of the blasted stones on top; a dome of dark copper bands 24 m wide, 13 m over the
floor, lamps in threes and fours at its rim, on some hundred and eighty thin ribs of concrete with daylight between them; the way in, level with the street, under the
copper-clad gallery; dark pews with violet cushions in blocks that turn to the altar, a grey floor of ground concrete; the organ on the left wall, the choir's black steps beyond
it, the altar a little to the right on a low floor with its rail, its violet benches and a blue rug, ferns, a font hewn out of two stones. The front at the street and the edge of
the roof's glass are the city's air photo's (temppeli_plan.py). What is guessed: how the rock runs behind the gallery, how many pews.
u: along the street front to the east, v: out to the street, 0 0 under the dome's middle.
Run: /tmp/bv/bin/python tools/hel/blender/in_temppeli.py"""
import os
import random
import sys

HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE_, '..', '..', 'tartu', 'blender'), HERE_]
from naves import *                                                       # noqa: E402
from temppeli_plan import C, STREET as FL, WAY as way, glass          # noqa: E402

CON, COPPER, PEW, CUSHION, FLOOR = 0xb9b4a9, 0x4f2519, 0x5c6365, 0x9c2f70, 0x9f9d98
G, M, HW, CEIL = 30.2, 0.42, 3.7, 27.1                                                        # (the glass line; the passage's middle, half its width, its ceiling)
R0 = random.Random(1969)
roof_ = lambda a: glass(a + way)                                                          # (where the ring of glass ends; a: this frame's angle)
rock = lambda a: roof_(a) - 1.75 + 0.25 * math.sin(7 * a + 1)                               # (the hall's foot)
edge = Polygon([((roof_(a) + 2.3) * math.cos(a), (roof_(a) + 2.3) * math.sin(a)) for a in (math.radians(q) for q in range(0, 360, 12))])
out = list(unary_union([edge, box(M - HW - 3.6, 0, M + HW + 3.6, G)]).exterior.coords)[:-1]
begin('temppeli', C, (C[0] + math.cos(way), C[1] + math.sin(way)), out, FL, 38.0, CEIL, 38.0, city='hel'); k = kit('in'); parts.hold(0.3); H.bright = 0.42
d = door('the street entrance', (M, G), 2 * HW - 1.4, 2.6, CEIL, g=FL); gate(d, leaves=False, thick=0.4)

# ---------------------------------------------------------------- the floor; the way in from the street, between walls of concrete under copper
N = 36; A = [2 * math.pi * i / N for i in range(N)]; ring = [(rock(a) * math.cos(a), rock(a) * math.sin(a)) for a in A]
nave = Polygon(ring); passage = box(M - HW, 8, M + HW, G); stone = lambda i, j: dim(FLOOR, 0.96 + 0.03 * ((i * 5 + j * 3) % 3))
hall(unary_union([nave, passage]), 'lit concrete', col=stone, ceil=None, size=1.5, cy=36.0); shine((-15, -15, 15, 15), 35.0, k=0.4, blur=10)
V0 = 15.4; SKIN = lambda i, j: dim(0x7a4028, 0.9 + 0.08 * ((i * 3 + j) % 4))
for e in (-1, 1):
    l = Line((M + e * HW, V0), (M + e * HW, G), (-e, 0)); inner(k, l, 0, l.L, FL, CEIL, 'lit concrete', CON, 2.0); both(l.a, l.b, l.n, CEIL + 3)
    for s in np.arange(1.4, l.L - 0.4, 1.4): l.block(k, 'lit concrete', s - 0.02, s + 0.02, 0, 0.015, FL, CEIL, dim(CON, 0.7), 'itb')              # (the marks of its moulds)
    l.block(k, 'lit wood', 1.2, 4.6, 0, 0.35, FL + 0.42, FL + 0.5, PEW, 'ib'); l.block(k, 'lit render', 1.2, 4.6, 0.02, 0.34, FL + 0.5, FL + 0.57, CUSHION, 'ib'); l.block(k, 'lit wood', 6.0, 8.6, 0, 0.32, FL, FL + 0.95, PEW, 'ib'); l.block(k, 'lamp', 9.6, 10.6, 0.02, 0.05, FL + 1.3, FL + 2.1, 0xe9dcc4, 'i', True)
    k.face('lit concrete', [(M + e * HW, V0, FL), (M + e * (HW + 2.4), V0 - 0.1, FL), (M + e * (HW + 2.4), V0 - 0.1, CEIL), (M + e * HW, V0, CEIL)], CON, (0, -1, 0))
tiles(k, 'lit metal', box(M - HW, 13.0, M + HW, G), CEIL, 1.2, SKIN, -1)
for v in (17.5, 20.5, 23.5, 26.5): strip(k, (M - 2.2, v), (M + 2.2, v), CEIL - 0.02, 0.12, 0.7, 0xffe2b0)

# ---------------------------------------------------------------- the rock: broad faces and ledges of it, and the dry wall of blasted stones on its top
B, ROWS, EDGE = 90, 7, 31.45; opened = lambda p: abs(p[0] - M) < HW + 0.05 and p[1] > 0
_n = [[R0.uniform(-1, 1) for _ in range(64)] for _ in range(64)]
def noise(a, y, fa, fy, seed=0):
    x, y = (a / (2 * math.pi) % 1) * fa, y * fy + seed * 7.3; i, j = int(x), math.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); q = lambda i, j: _n[(i % fa + seed * 11) % 64][j % 64]
    return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g
top = lambda a: FL + 5.5 + 1.2 * noise(a, 0, 9, 1, 1) + 0.5 * noise(a, 0, 23, 1, 2)            # (where the rock ends and the stones begin)
turn = lambda a, b: abs((math.degrees(a) - b + 180) % 360 - 180)
def hue(a, h):
    """What the rock is of at an angle, h m up: red by the organ, pale and rusty behind the altar, black and wet on the right, pinkish grey between."""
    c = mixed(0x8f7a70, 0x75655f, 0.5 + 0.5 * noise(a, h, 14, 0.4, 3)); r = max(0.0, 1 - turn(a, 200) / 62); c = mixed(c, 0x84503f, 0.85 * r); p = max(0.0, 1 - turn(a, 272) / 34); c = mixed(c, 0xa89a88, min(1, 1.3 * p)); w = max(0.0, 1 - turn(a, 345) / 48); c = mixed(c, 0x4d4744, 0.9 * w)
    s = noise(a, h * 0.25, 44, 0.5, 4); return mixed(c, 0xa9763c, min(0.6, 2.2 * (s - 0.35)) * p) if s > 0.35 and p > 0 else mixed(c, 0xb7aca0, min(0.5, 1.8 * (s - 0.4))) if s > 0.4 else mixed(c, 0x3c3836, 0.45) if s < -0.5 else c
net = []
for i in range(B):
    a = 2 * math.pi * i / B; r = rock(a); col = []
    for j in range(ROWS):
        t = j / (ROWS - 1); y = FL + (top(a) - FL) * t; b = a + (0.42 * noise(a, y, 45, 0.9, 5) * 2 * math.pi / B if 0 < j < ROWS - 1 else 0)
        q = r + (0.0 if j == 0 else 0.16 + 0.55 * noise(a, y, 17, 0.42, 6) + 0.42 * noise(a, y, 41, 0.8, 7) + 0.25 * t); col.append((q * math.cos(b), q * math.sin(b), y + (0.42 * noise(a, y, 31, 1.1, 8) if 0 < j < ROWS - 1 else 0)))
    net.append(col)
for i in range(B):
    e = (i + 1) % B; a = 2 * math.pi * (i + 0.5) / B; n = (-math.cos(a), -math.sin(a), 0.1)
    for j in range(ROWS - 1):
        P = [net[i][j], net[e][j], net[e][j + 1], net[i][j + 1]]
        if min(p[2] for p in P) < CEIL + 0.5 and any(opened(p) for p in P): continue
        for t in ((P[0], P[1], P[2]), (P[0], P[2], P[3])) if (i + j) % 2 else ((P[0], P[1], P[3]), (P[1], P[2], P[3])): k.face('lit rock', list(t), dim(hue(a, sum(q[2] for q in t) / 3 - FL), R0.uniform(0.86, 1.12)), n)
    # the stones up to the foot of the roof, then the ledge under the glass
    a0, a1 = 2 * math.pi * i / B, 2 * math.pi * (i + 1) / B; r0, r1 = (math.hypot(*net[q][ROWS - 1][:2]) + 0.12 for q in (i, e)); w0, w1 = roof_(a0) + 0.1, roof_(a1) + 0.1; u = lambda a, r, y: (r * math.cos(a), r * math.sin(a), y); t0, t1 = net[i][-1][2], net[e][-1][2]; m0, m1 = (t0 + EDGE) / 2, (t1 + EDGE) / 2
    g = 0.14 * noise(a0, 1, 45, 1, 9), 0.14 * noise(a1, 1, 45, 1, 9); T = dim(mixed(0x9a8f86, hue(a, 6), 0.35), R0.uniform(0.94, 1.06))
    for Q in ([u(a0, r0, t0), u(a1, r1, t1), u(a1, r1 + g[1], m1), u(a0, r0 + g[0], m0)], [u(a0, r0 + g[0], m0), u(a1, r1 + g[1], m1), u(a1, r1 - 0.05, EDGE), u(a0, r0 - 0.05, EDGE)]): k.face('lit stacked', Q, T, n, False, [(a0 * 13.5, Q[0][2]), (a1 * 13.5, Q[1][2]), (a1 * 13.5, Q[2][2]), (a0 * 13.5, Q[3][2])])
    k.face('lit rock', [net[i][-1], net[e][-1], u(a1, r1, t1), u(a0, r0, t0)], hue(a, 5), (0, 0, 1)); k.face('lit concrete', [u(a0, r0 - 0.05, EDGE), u(a1, r1 - 0.05, EDGE), u(a1, w1, EDGE), u(a0, w0, EDGE)], CON, (0, 0, 1))
for i in range(N):
    p, q = ring[i], ring[(i + 1) % N]; a = A[i] + math.pi / N; n = (-math.cos(a), -math.sin(a)); s = LineString([p, q]).difference(box(M - HW, 0, M + HW, 40))
    if not s.is_empty and s.length > 0.2: P = list(s.coords); both(P[0], P[-1], n, 34.0)

# ---------------------------------------------------------------- the ring of daylight between the ribs, the copper dome
RD, YD, YF = 12.2, 33.95, 31.55; n = 150
for i in range(48):
    a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48; u = lambda t, r, y: (r * math.cos(t), r * math.sin(t), y)
    k.face('lamp', [u(a, RD, YD), u(b, RD, YD), u(b, roof_(b), YF), u(a, roof_(a), YF)], 0x7f95c4, (0, 0, -1), True)
for i in range(n): a = 2 * math.pi * (i + 0.5) / n; k.bar('lit render', (RD * math.cos(a), RD * math.sin(a), YD - 0.12), ((roof_(a) + 0.05) * math.cos(a), (roof_(a) + 0.05) * math.sin(a), YF - 0.02), 0.14, 0.5, 0xdad7cd, 'azt')
dome(k, 0, 0, RD, YD, 3.3, lambda i, j: dim(mixed(COPPER, 0x6b3222, (0.2, 0.9, 0.1, 0.7, 0.0, 0.8, 0.3, 1.0, 0.2, 0.6)[j]), 0.96 + 0.02 * ((i * 7 + j) % 4)), n=48, m=10, part='lit metal')
drum(k, 0, 0, RD, YD - 0.35, YD, dim(COPPER, 0.75), n=48, part='lit metal')
for a, m in ((20, 4), (62, 3), (110, 4), (150, 3), (205, 4), (248, 5), (292, 5), (334, 4)):
    for q in range(m): t = math.radians(a + (q - (m - 1) / 2) * 2.6); u_, v_ = 10.6 * math.cos(t), 10.6 * math.sin(t); k.lathe('lamp', u_, v_, [(0.0, 34.42), (0.13, 34.42), (0.1, 34.7)], 0xffdca6, 7, cap=False); k.lathe('lit metal', u_, v_, [(0.15, 34.4), (0.17, 34.75)], 0x2a211e, 7, cap=False)
    t = math.radians(a); H.lamps.append((10.0 * math.cos(t), 10.0 * math.sin(t), 34.3, 1.1 * m))

# ---------------------------------------------------------------- the gallery over the way in, clad in copper
VG, Y0, Y1 = 10.6, CEIL, CEIL + 1.55; hw = 12.2; g = Line((-hw, VG), (hw, VG), (0, -1)); m = 20
for i in range(m):
    s0, s1 = g.L * i / m, g.L * (i + 1) / m
    for j in range(4): z0, z1 = j / 4, (j + 1) / 4; k.face('lit metal', [g.P(s0, 0.75 * z0, Y0 + 1.55 * z0), g.P(s1, 0.75 * z0, Y0 + 1.55 * z0), g.P(s1, 0.75 * z1, Y0 + 1.55 * z1 - 0.02), g.P(s0, 0.75 * z1, Y0 + 1.55 * z1 - 0.02)], dim(0x9a5226, 0.86 + 0.09 * ((i * 5 + j * 3) % 4)), (0, -1, -0.4))
    k.face('lit wood', [g.P(s0, 0.8, Y1 + 0.05), g.P(s1, 0.8, Y1 + 0.05), g.P(s1, 0.4, Y1 + 0.1), g.P(s0, 0.4, Y1 + 0.1)], 0x6a5a48, (0, 0, 1)); k.face('lit concrete', [g.P(s0, 0.45, Y1), g.P(s1, 0.45, Y1), g.P(s1, 0.45, Y0 + 0.4), g.P(s0, 0.45, Y0 + 0.4)], CON, (0, 1, 0))
g.block(k, 'lit wood', 0, g.L, 0.72, 0.8, Y1 - 0.06, Y1 + 0.05, 0x2a2422, 'i')
up = nave.buffer(0.5).intersection(box(-30, VG, 30, 30)); tiles(k, 'lit metal', up.difference(box(M - HW, 13.0, M + HW, 30)), Y0, 1.2, SKIN, -1); tiles(k, 'lit concrete', up, Y0 + 0.4, 2.2, CON, 1)
def bench(p, q, look, y=FL, back=0.62):
    """A pew as they stand there: a cushion on a dark plank, a back of two boards with a rail on it, cut ends, short feet."""
    l = Line(p, q, look); L = l.L; l.block(k, 'lit wood', 0, L, -0.04, 0.44, y + 0.33, y + 0.39, PEW, 'i'); l.block(k, 'lit render', 0.05, L - 0.05, 0.0, 0.43, y + 0.39, y + 0.47, CUSHION, 'ib')
    l.block(k, 'lit wood', 0, L, -0.12, -0.05, y + 0.3, y + 0.3 + back * 0.5, PEW, 'b'); l.block(k, 'lit wood', 0, L, -0.14, -0.07, y + 0.36 + back * 0.5, y + 0.3 + back, dim(PEW, 1.12), ''); l.block(k, 'lit wood', -0.02, L + 0.02, -0.2, -0.03, y + 0.3 + back, y + 0.36 + back, dim(PEW, 1.45), '')
    for s in (0, L - 0.06): l.block(k, 'lit wood', s, s + 0.06, -0.18, 0.46, y + 0.26, y + 0.5, PEW, ''); l.block(k, 'lit wood', s, s + 0.06, -0.18, -0.04, y + 0.5, y + 0.3 + back, PEW, 'b')
    for s in ([0.35, L - 0.35] if L < 4 else [0.35, L / 2, L - 0.35]): l.block(k, 'lit wood', s - 0.09, s + 0.09, -0.02, 0.26, y, y + 0.33, 0x3a2620, 'bt')
def block(at, turned, w, rows, gap=1.05):
    """Rows of them, the front one's middle at `at`, looking `turned` degrees off the altar's way."""
    t = math.radians(turned); f = (math.sin(t), -math.cos(t)); s = (math.cos(t), math.sin(t))
    for i in range(rows): c = (at[0] - f[0] * gap * i, at[1] - f[1] * gap * i); bench((c[0] - s[0] * w / 2, c[1] - s[1] * w / 2), (c[0] + s[0] * w / 2, c[1] + s[1] * w / 2), f)
    d_ = gap * (rows - 1) / 2; post(at[0] - f[0] * (d_ - 0.12), at[1] - f[1] * (d_ - 0.12), w / 2, d_ + 0.36, FL + 0.98, s)
for v in (11.6, 12.7, 13.8): w = math.sqrt(16.0 ** 2 - v ** 2) - 0.6; bench((-w, v), (w, v), (0, -1), Y0 + 0.4)
for e in (-1, 1): pier(k, M + e * (HW + 0.3), 13.6, 0.3, 1.5, FL, CEIL, CON, 'lit concrete', foot=0.05, crown=0.05)
for u_ in (-8.6, -5.6, 6.6, 9.6): H.lamps.append((u_, 12.6, CEIL - 0.3, 0.6)); k.lathe('lamp', u_, 12.6, [(0.0, CEIL - 0.02), (0.14, CEIL - 0.02)], 0xffe3b8, 8, cap=False)

# ---------------------------------------------------------------- the pews, the organ, the choir's black steps, the altar
block((-5.4, -2.2), 4, 6.2, 9); block((5.2, -2.6), -8, 4.9, 9); block((10.0, -4.4), -34, 3.6, 7, 1.12)
def chair(u, v, a):
    t = math.radians(a); l = Line((u - 0.24 * math.cos(t), v - 0.24 * math.sin(t)), (u + 0.24 * math.cos(t), v + 0.24 * math.sin(t)), (math.sin(t), -math.cos(t))); l.block(k, 'lit render', 0, 0.48, -0.2, 0.24, FL + 0.42, FL + 0.48, 0xb3355f, 'b'); l.block(k, 'lit render', 0.02, 0.46, -0.24, -0.19, FL + 0.6, FL + 0.84, 0xb3355f, '')
    for s in (0.02, 0.44): l.block(k, 'lit metal', s, s + 0.025, -0.23, -0.2, FL, FL + 0.84, INK, 'b'); l.block(k, 'lit metal', s, s + 0.025, 0.2, 0.23, FL, FL + 0.42, INK, 'b')
for i in range(8): chair(-8.0 + 0.62 * i, -3.6, 4)
post(-5.8, -3.6, 2.5, 0.3, FL + 0.85); l = Line((-14.7, 1.6), (-13.2, -6.2), (1, 0.19)); L = l.L; OAK, PIPE = 0x8a5230, 0xc47d3e
# (its cases of oak, each with a wave of copper pipes in it, over the player's desk)
for s0, w, y0, h in ((0.3, 2.2, 1.7, 6.2), (2.7, 1.55, 2.2, 5.3), (4.35, 1.55, 2.4, 5.0), (6.0, 1.55, 2.6, 4.7)):
    l.block(k, 'lit wood', s0, s0 + w, -0.9, 0.35, FL + y0, FL + y0 + 0.16, OAK, 'i'); [l.block(k, 'lit wood', s, s + 0.07, -0.9, 0.42, FL + y0, FL + y0 + h - (0 if q else 0.45), OAK, 'ib') for q, s in ((0, s0), (1, s0 + w - 0.07))]; l.block(k, 'lit wood', s0, s0 + w, -0.9, -0.7, FL + y0, FL + y0 + h - 0.5, dim(OAK, 0.45), 'i')
    n = round(w / 0.2)
    for j in range(n): t = (j + 0.5) / n; a = s0 + 0.09 + (w - 0.18) * t; k.lathe('lit metal', *l.p(a, 0.12), [(0.025, FL + y0 + 0.16), (0.08, FL + y0 + 0.6), (0.08, FL + y0 + h * (0.62 + 0.28 * t * t))], dim(PIPE, 0.92 + 0.05 * (j % 3)), 6, cap=False)
    k.face('lit wood', [l.P(s0, 0.42, FL + y0 + h - 0.45), l.P(s0 + w, 0.42, FL + y0 + h), l.P(s0 + w, -0.9, FL + y0 + h), l.P(s0, -0.9, FL + y0 + h - 0.45)], dim(OAK, 1.1), (0, 0, 1)); k.face('lit wood', [l.P(s0, 0.42, FL + y0 + h - 0.8), l.P(s0 + w, 0.42, FL + y0 + h - 0.35), l.P(s0 + w, 0.42, FL + y0 + h), l.P(s0, 0.42, FL + y0 + h - 0.45)], OAK, l.N)
l.block(k, 'lit wood', 0.2, L - 0.2, -0.9, 0.2, FL, FL + 1.6, 0x2e2724, 'ib'); l.block(k, 'lit wood', 2.9, 5.2, 0.2, 0.75, FL, FL + 1.15, OAK, 'ib'); l.block(k, 'lit render', 3.0, 5.1, 0.35, 0.8, FL + 0.78, FL + 0.83, 0xece4d2, 'i'); post(*l.p(L / 2, -0.1), L / 2, 0.95, FL + 3, l.d)
on = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
for i in range(4): dais(k, Polygon([on(14.2, a) for a in range(212, 250, 6)] + [on(12.9 - 0.85 * i, a) for a in range(247, 211, -6)]), FL + 0.84 - 0.28 * i, FL + 1.12 - 0.28 * i, 0x2f2a28, 'lit wood', 1, stop=i == 3)
AL = Polygon([(-3.4, -14.0), (-3.0, -11.4), (-0.2, -9.9), (4.6, -10.2), (7.4, -12.0), (7.0, -13.4)]); dais(k, AL, FL, FL + 0.45, 0xb0aba0, 'lit concrete', 3); y = FL + 0.45
k.box('lit granite', 0.9, 4.1, -13.1, -12.2, y + 0.86, y + 0.98, 0x4a3f3a, ''); k.box('lit rock', 2.1, 2.9, -12.95, -12.35, y, y + 0.86, 0x6d5148, 'bt'); k.box('lit render', 1.7, 3.3, -12.19, -12.17, y + 0.36, y + 0.96, 0x7f8c3a, ''); [k.box('lamp', s, s + 0.07, -12.7, -12.63, y + 0.98, y + 1.4, 0xf4ead2, 'b', True) for s in (3.4, 3.6)]
k.box('lit metal', 2.3, 2.36, -12.7, -12.64, y + 0.98, y + 1.45, 0x2a2422, 'b'); k.box('lit metal', 2.16, 2.5, -12.7, -12.64, y + 1.24, y + 1.3, 0x2a2422, ''); k.lathe('lit render', 1.35, -12.7, [(0.1, y + 0.98), (0.13, y + 1.12), (0.08, y + 1.25)], 0xd9d4c8, 7); leaves(k, 1.35, -12.7, y + 1.2, 0.5, 9)
RL = [(-1.9, -11.9), (-0.1, -11.0), (4.4, -11.2), (5.9, -12.1)]
for p, q in zip(RL, RL[1:]):
    r = Line(p, q, (0, 1)); r.block(k, 'lit wood', -0.05, r.L + 0.05, -0.12, 0.1, y + 0.9, y + 0.97, PEW, ''); r.block(k, 'lit render', -0.08, r.L + 0.08, 0.12, 0.5, y + 0.14, y + 0.27, CUSHION, 'b'); r.block(k, 'lit wood', 0.1, r.L - 0.1, 0.2, 0.42, y + 0.06, y + 0.14, PEW, 'b')
    for s in np.linspace(0.15, r.L - 0.15, max(2, round(r.L / 1.2))): r.block(k, 'lit metal', s - 0.02, s + 0.02, -0.03, 0.01, y, y + 0.9, INK, 'bt')
k.box('lit render', 1.3, 3.0, -10.6, -9.95, FL + 0.46, FL + 0.475, 0x2b2f86, 'b'); k.box('lit render', 1.5, 3.4, -11.95, -11.6, y + 0.12, y + 0.24, CUSHION, 'b')
k.box('lit concrete', -4.6, -3.5, -11.5, -10.7, FL, FL + 1.15, CON, 'b'); leaves(k, -4.05, -11.1, FL + 1.0, 0.7, 13); k.box('lit concrete', -6.4, -3.9, -13.9, -13.2, FL + 2.9, FL + 4.9, 0xa89c86, ''); post(-4.05, -11.1, 0.6, 0.45, FL + 1.2)
for p, q, h in ((7.6, -8.6, 1.0), (7.95, -8.75, 1.12)): k.lathe('lit rock', p, q, [(0.24, FL), (0.27, FL + 0.5), (0.21, FL + h)], 0x84594b, 6)
post(7.8, -8.7, 0.5, 0.35, FL + 1.1)
for p, h in (((-2.9, -10.4), 0.8), ((6.6, -10.9), 0.9), ((-12.4, 8.6), 1.1), ((12.4, 8.2), 1.1)): k.lathe('lit concrete', *p, [(0.34, FL), (0.42, FL + 0.4), (0.0, FL + 0.38)], 0x8f8a82, 8, cap=False); leaves(k, *p, FL + 0.3, h, 19); post(*p, 0.4, 0.4, FL + 1.2)
H.lamps += [(2.4, -11.0, FL + 6.0, 3.2), (-11.6, -2.5, FL + 6.4, 2.2), (-5.5, -11.0, FL + 5.5, 1.6)]
H.dig.append((Polygon([(-6.0, G - 1.4), (-6.0, 33.0), (-18.5, 43.3), (-16.0, 46.5), (0, 41), (9.6, 39.5), (7.4, 34.6), (5.4, 33.2), (5.4, G - 1.4)]), FL - 0.1))          # (the street's level before the doors and in to them, which the map's hill lies over)
end(power=1.5, sky=(0.62, 0.68, 0.86))
