"""Inside Tartu's town hall (Raekoja plats 1a, 1789): up the steps from the square into the vestibule, through a round arch into the room on either side
and round through a second arch, out at the back to the yard on Ülikooli (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and
make them possible to drive into. try to locate the exact door locations and if possible floor plan"). Its outside is raekoda.py's, in the same frame (u
along the front from its south corner, v out to the square).
Known: the front door, every window, the storeys' heights, that visitors were received on one side of the ground floor and that a pharmacy is in part of it.
No floor plan was found. Guessed: the back door (at the fourth axis from the north, where the row of parked cars leaves its gap), which side is whose, the
walls inside, the stair, all furniture. The doors are 3 m wide (1.75 in life), or no car would pass.
Run: /tmp/bv/bin/python tools/tartu/blender/raekodahall.py (after raekoda.py)"""
import random

from inside import *

A = math.radians(-117.06); O = (1402.65, 2873.9); L_, D, R0, R1, RV = 36.4, 19.6, 11.4, 25.0, 0.45
FL, CE, HEAD, WAY = 6.62, 10.25, 9.5, 3.0
AXES = (3.1, 6.4, 9.6, 13.8, 18.2, 22.6, 26.8, 30.0, 33.3); SIDE = [2.55 + 3.62 * i for i in range(5)]; FRONT, BACK = 18.2, 22.6
OUT = [(0, -D), (L_, -D), (L_, 0), (R1, 0), (R1, RV), (R0, RV), (R0, 0), (0, 0)]
begin('raekodahall', O, (O[0] + math.cos(A), O[1] + math.sin(A)), OUT, FL, CE, HEAD, 20.0)
door('the door to the square', (FRONT, RV), WAY, 0.9, g=FL); door('the door to the yard', (BACK, -D), WAY, 0.9, g=6.5)
DAY, EVE = 0xf2f6ff, 0xfff6e8                              # (what the panes show, paler than in a dark church: a ground floor's windows look onto lit walls)
IVORY, ROSY, SAGE, WHITE_, OAK_, DEEP, TA, TB, BRASS, INK = 0xf3ecdd, 0xe3bdb4, 0xb4bda4, 0xf8f4ea, 0xa67c55, 0x5f4334, 0xe6ddcc, 0x9a6e66, 0xc9a557, 0x4a3a34
k = kit('in'); TOP = 20.0; V0, V1 = -D + 0.9, -0.9; U0, U1 = 0.9, L_ - 0.9; TH = 0.25

# ---------------------------------------------------------------- floors and ceilings
MID, SOUTH, NORTH = box(R0, -D, R1, RV), box(0, -D, R0, 0), box(R1, -D, L_, 0)
hall(MID, 'lit slabs', lambda i, j: TA if (i + j) % 2 else TB, WHITE_, size=1.0)
hall(SOUTH, 'lit boards', lambda i, j: dim(0xc29a6c, 0.9 + 0.16 * ((i * 5 + j * 3) % 4) / 3), WHITE_, size=1.3); hall(NORTH, 'lit slabs', lambda i, j: 0xd9d2c2 if (i + j) % 2 else 0x7f8d86, None, size=0.8, cy=CE)


def walls(l, holes, low, up, cap=WHITE_, dado=1.0):
    """A plastered wall: a dark foot, a panelled breast under its ledge, colour over it, a white cornice in two steps."""
    gone = unary_union(holes) if holes else Polygon(); plate(k, l, rect(0, l.L, FL - 0.05, FL + dado).difference(gone), 'lit render', low, 1.5); plate(k, l, rect(0, l.L, FL + dado, CE).difference(gone), 'lit render', up, 1.6)
    x = 0.0
    for a, b in sorted((g.bounds[0], g.bounds[2]) for g in holes if g.bounds[1] < FL + 0.6) + [(l.L, l.L)]:
        if a - x > 0.12: l.block(k, 'lit wood', x, a, 0, 0.05, FL - 0.05, FL + 0.18, DEEP, 'iazb'); l.block(k, 'lit wood', x, a, 0, 0.07, FL + dado - 0.05, FL + dado + 0.04, cap, 'iaz')
        x = b
    l.block(k, 'lit render', 0, l.L, 0, 0.3, CE - 0.12, CE, cap, 'iazt'); l.block(k, 'lit render', 0, l.L, 0, 0.16, CE - 0.3, CE - 0.12, cap, 'iazt')


def window(l, s, sky, power=3.4):
    q = pane(k, l, s, 1.2, 6.95, 9.5, 0, None, 0.45, 'lit render', WHITE_, 2, 0.85, sky, power, 0x84363c, rosy=0.12)
    for a, b in ((s - 0.74, s - 0.6), (s + 0.6, s + 0.74)): l.block(k, 'lit wood', a, b, 0, 0.06, 6.9, 9.64, WHITE_, 'ib')
    l.block(k, 'lit wood', s - 0.6, s + 0.6, 0, 0.06, 9.5, 9.64, WHITE_, 'iaz'); return q


def way(l, s, y0=FL):
    """An open door: its deep white jambs, a leaf of old oak folded back against each."""
    P = head(s, WAY, y0 - 0.05, HEAD, 0, None); edge(k, l, P, -0.9, 0, 'lit render', WHITE_)
    for g in (-1, 1):
        x = s + g * WAY / 2; l.block(k, 'lit wood', min(x, x + g * 0.2), max(x, x + g * 0.2), 0, 0.08, y0, HEAD + 0.2, WHITE_, 'ib')
        x = s + g * (WAY / 2 + 0.24); l.block(k, 'lit wood', min(x, x + g * 0.95), max(x, x + g * 0.95), 0.08, 0.14, y0 + 0.03, 9.35, OAK_, 'i')
        for y0_, y1_ in ((0.2, 1.0), (1.15, 2.5)): l.block(k, 'lit wood', min(x + g * 0.15, x + g * 0.8), max(x + g * 0.15, x + g * 0.8), 0.14, 0.17, y0 + y0_, y0 + y1_, dim(OAK_, 0.82), 'i')
    l.block(k, 'lit wood', s - WAY / 2, s + WAY / 2, 0, 0.08, HEAD, HEAD + 0.2, WHITE_, 'iaz'); return Polygon(P)


ARCH, AVS = 5.0, (-4.45, -15.0); ARC = lambda s, w=ARCH, y=9.75, r=1.7: head(s, w, FL - 0.05, y, r, 'seg')
def arches(l, through):
    """The two arches of a wall between the rooms, their stone rims with a keystone."""
    got = []
    for v in AVS:
        s = l.at(0, v); q = ARC(s); got.append(Polygon(q))
        if through: edge(k, l, q, -2 * TH, 0, 'lit render', WHITE_)
        plate(k, l, Polygon(ARC(s, ARCH + 0.44, 9.97, 1.8)).difference(Polygon([(a, b - (0.1 if b < FL + 0.1 else 0)) for a, b in q])), 'lit render', WHITE_, 1.4, 0.06); l.block(k, 'lit render', s - 0.16, s + 0.16, 0, 0.12, 9.68, 10.0, 0xd9cdb8, 'i')
    return got


for u in (R0, R1):
    ends = [V0 - 0.9] + [x for v in sorted(AVS) for x in (v - ARCH / 2, v + ARCH / 2)] + [RV]
    for a, b in zip(ends[::2], ends[1::2]): both((u, a), (u, b), (1, 0), TOP); [post(u, x, TH, 0.12, TOP) for x in (a + 0.12, b - 0.12)]

# ---------------------------------------------------------------- the vestibule: a chequered floor, the stair up to the council's hall
f = Line((R0 + TH, RV - 0.9), (R1 - TH, RV - 0.9), (0, -1)); b = Line((R0 + TH, V0), (R1 - TH, V0), (0, 1)); s_, n_ = Line((R0 + TH, V0), (R0 + TH, RV - 0.9), (1, 0)), Line((R1 - TH, V0), (R1 - TH, RV - 0.9), (-1, 0))
walls(f, [way(f, f.at(FRONT, 0))] + [window(f, f.at(AXES[i], 0), DAY) for i in (3, 5)], IVORY, ROSY); walls(b, [way(b, b.at(BACK, 0))] + [window(b, b.at(AXES[i], 0), EVE) for i in (3, 4)], IVORY, ROSY)
walls(s_, arches(s_, True), IVORY, ROSY); walls(n_, arches(n_, True), IVORY, ROSY)
for l, t in ((f, 'RAEKOJA PLATS'), (b, 'ÜLIKOOLI')): letters(k, l, l.at(FRONT if l is f else BACK, 0), 9.79, t, 0.2, INK, 0.04, 'lit render')
SA, SB, SW = -6.95, -12.5, 2.0; N = 18; h, w = (CE + 0.05 - FL) / N, (SA - SB) / N; su0, su1 = R0 + TH, R0 + TH + SW     # (the stair rises along the south wall, between its arches, and goes up through the ceiling)
for i in range(N):
    v1, v0, y = SA - w * i, SA - w * (i + 1), FL + h * (i + 1)
    k.box('lit slabs', su0, su1, v0, v1, FL, y, 0xd8cfbe, 'b'); k.box('lit cloth', su0 + 0.35, su1 - 0.35, v0, v1 + 0.02, y, y + 0.015, 0xa84a4f, 'b'); k.box('lit cloth', su0 + 0.35, su1 - 0.35, v1, v1 + 0.02, y - h, y, 0x9a4148, 'b')
    if y < CE - 1.0:
        k.lathe('lit render', su1 - 0.12, (v0 + v1) / 2, [(0.05, y), (0.035, y + 0.12), (0.075, y + 0.35), (0.035, y + 0.7), (0.05, y + 0.84)], WHITE_, 6)
hy = lambda v: FL + (SA - v) / (SA - SB) * (CE - FL) + 0.98
k.bar('lit wood', (su1 - 0.12, SA, hy(SA)), (su1 - 0.12, SA - 4.1, min(CE - 0.05, hy(SA - 4.1))), 0.13, 0.1, OAK_); k.box('lit wood', su1 - 0.24, su1, SA, SA + 0.24, FL, FL + 1.3, OAK_, 'b'); k.lathe('lit metal', su1 - 0.12, SA + 0.12, [(0.02, FL + 1.3), (0.14, FL + 1.42), (0.02, FL + 1.56)], BRASS, 8)
for x in (su0 + 0.02, su1): k.box('lit render', x, x + 0.02, SB, SB + 0.02, FL, CE, IVORY, 'tb')
post((su0 + su1) / 2, (SA + SB) / 2, SW / 2, (SA - SB) / 2 + 0.1, CE - 0.3)
k.box('lamp', su0 + 0.15, su1 - 0.15, SB + 0.1, SB + 1.9, CE - 0.03, CE - 0.01, 0xffe6bb, 'tlrab')
s = n_.at(0, -9.7)                                                       # (the town's arms over a bench, two old views of the town beside them)
arms = lambda r, o, col: [k.face('lit render', [n_.P(s + x * r, o, 8.75 + y * r) for x, y in q], col, n_.N) for q in ([(-0.5, 0.6), (0.5, 0.6), (0.5, 0.0), (-0.5, 0.0)], [(-0.5, 0.0), (0.5, 0.0), (0.33, -0.42), (-0.33, -0.42)], [(-0.33, -0.42), (0.33, -0.42), (0, -0.68)])]
arms(1.36, 0.05, BRASS); arms(1.24, 0.07, 0xb3363e)
for x, y0, y1, w_ in ((-0.26, 8.3, 8.95, 0.17), (0.26, 8.3, 8.95, 0.17), (0, 8.2, 8.72, 0.3)): n_.block(k, 'lit render', s + x - w_ / 2, s + x + w_ / 2, 0.07, 0.1, y0, y1, WHITE_, 'i')
for x in (-0.33, -0.19, 0.19, 0.33): n_.block(k, 'lit render', s + x - 0.03, s + x + 0.03, 0.07, 0.1, 8.95, 9.03, WHITE_, 'i')
k.face('lit render', [n_.P(s - 0.12, 0.09, 9.12), n_.P(s, 0.09, 9.0), n_.P(s + 0.12, 0.09, 9.12), n_.P(s, 0.09, 9.24)], 0xe9c35a, n_.N)
for x, c in ((-1.75, 0x8fa8b8), (1.75, 0xc7a98a)):
    n_.block(k, 'lit wood', s + x - 0.62, s + x + 0.62, 0, 0.06, 8.05, 9.15, BRASS, 'i'); n_.sheet(k, 'lit render', s + x - 0.54, s + x + 0.54, 8.13, 9.07, c, 0.065); n_.sheet(k, 'lit render', s + x - 0.54, s + x + 0.54, 8.13, 8.45, dim(c, 0.62), 0.068)
    for i in range(5): x_ = s + x - 0.4 + 0.2 * i; y_ = 8.6 + 0.12 * ((i * 3) % 4); n_.sheet(k, 'lit render', x_ - 0.07, x_ + 0.07, 8.4, y_, dim(c, 0.78 + 0.05 * (i % 3)), 0.07)
bench(k, R1 - TH - 0.42, -9.7, (0, 1), 3.4, OAK_)
for v in (-3.6, -9.3, -15.0): ring(k, FRONT + 0.6, v, 9.55, 0.95, 0xffe9c4, 24, CE); H.lamps.append((FRONT + 0.6, v, 9.0, 8.0))

# ---------------------------------------------------------------- south: the visitors' room, its counter at the end wall, a model of the town's square
def room(u0, u1, g, low, up):
    """Its four walls: g -1 the south room, +1 the north one."""
    e = Line((U0 if g < 0 else U1, V0), (U0 if g < 0 else U1, V1), (-g, 0)); p = Line((R0 - TH if g < 0 else R1 + TH, V0), (R0 - TH if g < 0 else R1 + TH, V1), (g, 0)); F, B = Line((u0, V1), (u1, V1), (0, -1)), Line((u0, V0), (u1, V0), (0, 1)); ax = AXES[:3] if g < 0 else AXES[6:]
    walls(F, [window(F, F.at(a, 0), DAY) for a in ax], low, up); walls(B, [window(B, B.at(a, 0), EVE) for a in ax], low, up); walls(p, arches(p, False), low, up)
    return e, p


e, p = room(U0, R0 - TH, -1, WHITE_, SAGE); walls(e, [window(e, e.at(0, a - D), EVE) for a in SIDE], WHITE_, SAGE)
c = Line((U0 + 1.7, -12.4), (U0 + 1.7, -7.2), (1, 0)); c.block(k, 'lit boards', 0, c.L, -0.35, 0.35, FL, FL + 1.05, OAK_, 'b'); c.block(k, 'lit wood', -0.05, c.L + 0.05, -0.42, 0.42, FL + 1.05, FL + 1.12, WHITE_); post(U0 + 1.7, -9.8, 0.42, 2.65, FL + 1.3)
letters(k, c, c.L / 2, FL + 0.42, 'KÜLASTUSKESKUS', 0.34, WHITE_, 0.38, 'lit render')
for i in range(4): x = 0.7 + 1.25 * i; goods(k, c, x, x + 0.6, 0.15, FL + 1.12, 0.2, 0.05, (0xd98a72, 0x7fa3b5, 0xe3c27a, 0x9bb08a))
for v in (-18.0, -1.6): plant(k, 1.6, v, 1.5)
s = p.at(0, -9.72)                                                       # (the town's map on the wall between the arches, the river across it)
p.block(k, 'lit wood', s - 2.1, s + 2.1, 0, 0.07, 7.75, 9.75, DEEP, 'i'); p.sheet(k, 'lit render', s - 2.0, s + 2.0, 7.85, 9.65, 0xefe6cf, 0.075)
r = random.Random(3)
for i in range(10):
    for j in range(5):
        x, y = s - 1.85 + 0.37 * i, 7.95 + 0.33 * j; river = abs((x - s) * 0.55 + (y - 8.75) - 0.25 * math.sin(x * 2)) < 0.24
        if not river: p.sheet(k, 'lit render', x + 0.02, x + 0.28 + 0.06 * r.random(), y + 0.02, y + 0.22 + 0.08 * r.random(), (0xe3b9a0, 0xb9c9a4, 0xe9d3a6, 0xd8c6c0)[r.randrange(4)], 0.08)
for i in range(12): x = s - 2.0 + 4.0 * i / 12; y = lambda x: max(7.87, min(9.5, 8.75 - (x - s) * 0.55 + 0.25 * math.sin(x * 2))); k.face('lit render', [p.P(x, 0.085, y(x) - 0.08), p.P(x + 1 / 3, 0.085, y(x + 1 / 3) - 0.08), p.P(x + 1 / 3, 0.085, y(x + 1 / 3) + 0.09), p.P(x, 0.085, y(x) + 0.09)], 0x7fb0d0, p.N)
bench(k, R0 - TH - 0.45, -9.72, (0, 1), 3.2, OAK_)
for v in (-4.6, -9.8, -15.0): ring(k, 6.2, v, 9.65, 0.75, 0xfff0d6, 20, CE); H.lamps.append((6.2, v, 9.1, 7.5))

# ---------------------------------------------------------------- north: the pharmacy, shelves of jars and drawers behind its counter
e, p = room(R1 + TH, U1, 1, 0xd9cbb0, 0xe9dcc0); walls(e, [], 0xd9cbb0, 0xe9dcc0); s0, s1 = 1.2, e.L - 1.2; WOOD = 0x74503a
e.block(k, 'lit boards', s0, s1, 0, 0.5, FL, FL + 1.1, WOOD, 'ib'); e.block(k, 'lit wood', s0 - 0.05, s1 + 0.05, 0, 0.55, FL + 1.1, FL + 1.16, dim(WOOD, 1.25), 'i'); n = 9; post(U1 - 0.27, (V0 + V1) / 2, 0.3, (s1 - s0) / 2, CE - 0.4)
for i in range(n):
    a, b_ = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; m = (a + b_) / 2
    for j in range(3): [e.block(k, 'lit wood', m + g * 0.4 - 0.36, m + g * 0.4 + 0.36, 0.5, 0.53, FL + 0.1 + 0.33 * j, FL + 0.38 + 0.33 * j, dim(WOOD, 1.18), 'i') for g in (-1, 1)]; [e.block(k, 'lit metal', m + g * 0.4 - 0.05, m + g * 0.4 + 0.05, 0.53, 0.56, FL + 0.22 + 0.33 * j, FL + 0.26 + 0.33 * j, BRASS, 'i') for g in (-1, 1)]
    e.block(k, 'lit wood', a - 0.05, a + 0.05, 0, 0.36, FL + 1.16, 9.55, dim(WOOD, 1.1), 'i')
    for j in range(4):
        y = FL + 1.2 + 0.44 * j
        if j: e.block(k, 'lit wood', a, b_, 0, 0.34, y - 0.04, y, dim(WOOD, 1.15), 'iaz')
        m_ = 6
        for q in range(m_): x = a + (b_ - a) * (q + 0.5) / m_; c_ = (0xf4efe2, 0x7d97a8, 0xb9835f, 0xf4efe2, 0x8da583)[(i * 7 + j * 3 + q) % 5]; hh = 0.2 + 0.07 * ((i + j * 2 + q) % 3); e.block(k, 'lit render', x - 0.08, x + 0.08, 0.1, 0.26, y, y + hh, c_, 'ib'); e.block(k, 'lit render', x - 0.05, x + 0.05, 0.12, 0.23, y + hh, y + hh + 0.05, dim(c_, 0.7), 'ib')
e.block(k, 'lit wood', s1, s1 + 0.1, 0, 0.36, FL + 1.16, 9.55, WOOD, 'i'); e.block(k, 'lit wood', s0 - 0.1, s1 + 0.1, 0, 0.45, 9.35, 9.8, WOOD, 'i'); letters(k, e, e.L / 2, 9.47, 'RAEAPTEEK', 0.24, 0xf1d9a0, 0.47, 'lit render')
e.sheet(k, 'lit render', s0, s1, FL + 1.16, 9.35, dim(WOOD, 0.7), 0.02)
c = Line((U1 - 1.75, -13.0), (U1 - 1.75, -6.6), (-1, 0)); c.block(k, 'lit boards', 0, c.L, -0.3, 0.3, FL, FL + 1.0, WOOD, 'b'); c.block(k, 'lit slabs', -0.05, c.L + 0.05, -0.37, 0.37, FL + 1.0, FL + 1.07, 0xeae4d8); post(U1 - 1.75, -9.8, 0.38, 3.25, FL + 1.3)
for i in range(6): c.block(k, 'lit wood', 0.3 + 1.0 * i, 1.1 + 1.0 * i, 0.3, 0.34, FL + 0.18, FL + 0.86, dim(WOOD, 1.22), 'i')
q = c.p(1.4); k.lathe('lit metal', *q, [(0.16, FL + 1.07), (0.03, FL + 1.12), (0.025, FL + 1.6), (0.05, FL + 1.66)], BRASS, 8); k.bar('lit metal', (*c.p(1.1), FL + 1.58), (*c.p(1.7), FL + 1.58), 0.025, 0.025, BRASS)
for x in (1.1, 1.7): k.lathe('lit metal', *c.p(x), [(0.02, FL + 1.25), (0.14, FL + 1.3), (0.15, FL + 1.33)], BRASS, 10); k.bar('lit metal', (*c.p(x), FL + 1.3), (*c.p(x), FL + 1.58), 0.01, 0.01, BRASS)
goods(k, c, 3.6, 5.6, 0.1, FL + 1.07, 0.16, 0.12, (0xf4efe2, 0x8da583, 0xb9835f)); beams(k, R1 + TH, U1, V0, V1, CE, 0x9a7657, 1.7, 'v', 0xe6d3b2, 0.24, 0.22)
s = p.at(0, -9.72); p.block(k, 'lit wood', s - 1.5, s + 1.5, 0, 0.42, FL, FL + 2.6, WOOD, 'ib')
for i in range(3): p.block(k, 'lamp', s - 1.38 + 0.94 * i, s - 0.5 + 0.94 * i, 0.42, 0.425, FL + 0.5, FL + 2.4, 0xeccb94, 'iaztb', lit=True)
post(R1 + TH + 0.22, -9.72, 0.22, 1.5, FL + 2.6)
for v in (-4.6, -9.8, -15.0): k.bar('lit metal', (30.2, v, 9.3), (30.2, v, CE), 0.03, 0.03, BRASS, 'az'); k.lathe('lamp', 30.2, v, [(0.03, 8.95), (0.2, 9.05), (0.24, 9.2), (0.15, 9.36), (0.05, 9.4)], 0xffedcb, 10); H.lamps.append((30.2, v, 8.85, 8.5))
H.lamps += [(U1 - 1.0, v, 9.0, 2.6) for v in (-14.5, -9.8, -5.0)]
H.dig += [(H.poly.buffer(-0.3, join_style=2), FL - 0.2)]
finish(ground=5.6)
