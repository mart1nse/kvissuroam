"""Helsinki's Cathedral on its terrace, the great steps and Senate Square with the Emperor's statue (tools/hel/blender/hel.py), measured on the National Land
Survey's laser flight of 2008 (every return), the city's 5 cm air photo and its building register.

The map's 2 m ground leaves the whole terrace out (it is a building's deck to the survey): its floors, walls and steps are laid here, for the eye and for
the wheels: up the great steps, or in by the gate on Kirkkokatu.

    /tmp/bv/bin/python tools/hel/blender/senate.py
"""
import math

from hel import COPPER, GOLD, IRON, M, RED_GRANITE, STONE, TIN, WHITE, Kit, Site, dim, granite_wall, mixed, paved, rail_posts, steps

S = Site('senate', (377.2, 9852.2), 9.0)
k, f = Kit(S.y0), Kit(S.y0)
C = S.turn(k, (377.2, 9852.2), -1.27, f)
FL, EAVE, HW, OUT, IN, BLK = 19.7, 35.0, 11.6, 28.4, 23.0, 16.6                       # the porticos' floor, the eaves, an arm's half width, its columns' face, its wall, the block's corner
ENT, LEAD, W2 = 31.7, 0x7fae9c, dim(WHITE, 0.965)
CLOCK = 0x7fb0ad


def pil(F, s, w=1.15, y0=FL, y1=ENT, p=0.16):
    """A flat Corinthian pillar on a wall: foot, shaft, leaves."""
    F.box('plaster', s - w / 2 - 0.08, s + w / 2 + 0.08, 0, p + 0.09, y0, y0 + 0.55, WHITE, 'b'); F.box('plaster', s - w / 2, s + w / 2, 0, p, y0 + 0.55, y1 - 1.45, WHITE, 'bt')
    F.mould(s - w / 2, s + w / 2, y1 - 1.45, [(p, 0), (p + 0.05, 0.02), (p + 0.05, 0.1), (p + 0.02, 0.14), (p + 0.05, 0.6), (p + 0.2, 1.15), (p + 0.24, 1.2), (p + 0.24, 1.45)], WHITE)
    for i in range(3): a = s + w * (i - 1) * 0.33; F.box('plaster', a - 0.13, a + 0.13, p, p + 0.12, y1 - 1.28, y1 - 0.68, dim(WHITE, 0.93), 'b')


def arm(t, i):
    """One of the four arms: its portico of six columns, its walls and its gable, looking to +v."""
    # the floor and its steps down to the terrace, on three sides
    for n in range(6):
        e = 0.36 * n; y = FL - 0.17 * n
        t.box('stone', -HW - 0.35 - e, HW + 0.35 + e, 22.6, OUT + 0.45 + e, y - (0.17 if n < 5 else 0.5), y, dim(STONE, 0.94 + 0.03 * (n % 3)), 'bn')
    for c in range(6): t.column(-10.45 + 4.18 * c, OUT - 0.86, FL, ENT, 0.72)
    # the wall behind them, with the door between two windows, tablets over them
    F = t.front((-HW, IN), (HW, IN), ENT + 0.1, FL - 0.4, WHITE, proud=0.0, yg=lambda s: FL, foot=0.93, seed=3 + i); m = F.L / 2
    if i == 3: F.door(m, 2.3, FL, FL + 5.4, col=0x9a6a46, leaves=2, light=0.24, depth=0.45, case=0.3, cc=WHITE, cp=0.1, hood='flat')          # (behind the altar)
    else: F.casing(F.cut(m, WAY, FL, FL + 5.4, depth=0.9, floor=False), 0.22, WHITE, 0.1); F.hood(m - WAY / 2 - 0.3, m + WAY / 2 + 0.3, FL + 5.62, 'flat', WHITE)          # (open: in_tuomio.py)
    for s in (-1, 1):
        F.win(m + s * 6.3, 1.5, FL + 1.5, FL + 5.0, panes=(3, 6), depth=0.4, case=0.22, cc=WHITE, cp=0.07, sill=0xcfc8bc, hood='flat')
        for e in (2.36, 4.2 * 2, 10.55): pil(F, m + s * e)
        F.box('plaster', m + s * 6.3 - 1.35, m + s * 6.3 + 1.35, 0, 0.05, FL + 7.6, FL + 9.0, W2, 'b')
        F.box('plaster', m + s * 6.3 - 1.2, m + s * 6.3 + 1.2, 0.05, 0.09, FL + 7.75, FL + 8.85, dim(STONE, 0.93), 'b')
    F.box('plaster', m - 1.5, m + 1.5, 0, 0.06, FL + 7.4, FL + 9.2, dim(STONE, 0.95), 'b'); F.done(ends='')
    # the arm's two sides, and the walls of the block between the arms
    for a, b, n in (((HW, IN), (HW, BLK), 1), ((-HW, BLK), (-HW, IN), 1), ((HW, BLK), (BLK, BLK), 0), ((-BLK, BLK), (-HW, BLK), 0)):
        F = t.front(a, b, ENT + 0.1, FL - 1.4, WHITE, proud=0.0, yg=lambda s: 18.65, foot=0.88, seed=11 + i); L = F.L
        F.win(L / 2, 1.35, FL + 1.5, FL + 5.0, panes=(3, 6), depth=0.4, case=0.2, cc=WHITE, cp=0.07, sill=0xcfc8bc, hood='flat')
        F.win(L / 2, 1.35, FL + 7.4, FL + 9.2, panes=(3, 3), depth=0.4, case=0.18, cc=WHITE, cp=0.06, sill=0xcfc8bc)
        for s in (0.62, L - 0.62): pil(F, s, 1.1)
        F.plinth(1.25, 0xb9b2a8, 0.12); F.done(ends='')
    # the ceiling behind the columns and the beam's inner face
    t.face('plaster', [(-HW, IN, ENT + 0.75), (HW, IN, ENT + 0.75), (HW, OUT, ENT + 0.75), (-HW, OUT, ENT + 0.75)], dim(WHITE, 0.9), (0, 0, -1))
    for a, b, o in (((-HW + 1.6, OUT - 1.6), (HW - 1.6, OUT - 1.6), (0, -1, 0)), ((-HW + 1.6, IN), (-HW + 1.6, OUT - 1.6), (1, 0, 0)), ((HW - 1.6, IN), (HW - 1.6, OUT - 1.6), (-1, 0, 0))):
        t.face('plaster', [(*a, ENT), (*b, ENT), (*b, ENT + 0.75), (*a, ENT + 0.75)], WHITE, o)
    t.face('plaster', [(-HW, OUT - 1.6, ENT), (HW, OUT - 1.6, ENT), (HW, OUT, ENT), (-HW, OUT, ENT)], dim(WHITE, 0.92), (0, 0, -1))
    for s in (-1, 1): t.face('plaster', [(s * HW, IN, ENT), (s * (HW - 1.6), IN, ENT), (s * (HW - 1.6), OUT, ENT), (s * HW, OUT, ENT)], dim(WHITE, 0.92), (0, 0, -1))
    # the gable and the green roof behind it
    top = 39.8; t.gable(-HW, HW, OUT, EAVE + 0.06, top, WHITE, p=0.75, t=0.6, back=0.3, field=W2, roof=LEAD)
    for s in (-1, 1):
        a = math.hypot(HW, top - EAVE); n = 9
        for j in range(n):
            v0, v1 = 11.0 + (OUT + 0.2 - 11.0) * j / n, 11.0 + (OUT + 0.2 - 11.0) * (j + 1) / n
            t.face('metal', [(0, v0, top + 0.5), (0, v1, top + 0.5), (s * (HW + 0.7), v1, EAVE + 0.35), (s * (HW + 0.7), v0, EAVE + 0.35)], dim(LEAD, 0.94 + 0.08 * (j % 3) / 2), (s * (top - EAVE), 0, HW))
            t.small().bar('metal', (0, v0, top + 0.53), (s * (HW + 0.7), v0, EAVE + 0.38), 0.05, 0.06, dim(LEAD, 1.08))
        t.face('metal', [(s * HW, 11, EAVE), (s * BLK, 11, EAVE), (s * BLK, BLK, EAVE + 0.1), (s * HW, BLK, EAVE + 0.1)], LEAD, (0, 0, 1))
    # the apostles: one on the point, one on each corner
    ZINC = 0xd9d2bd
    for u, y, n in ((0, top + 0.62, 0), (-HW - 0.2, EAVE + 0.35, 1), (HW + 0.2, EAVE + 0.35, 2)):
        t.box('plaster', u - 0.55, u + 0.55, OUT - 0.75, OUT + 0.35, y - 0.4, y + 0.55, WHITE); t.figure(u, OUT - 0.2, y + 0.55, 3.2, ZINC, seed=i * 3 + n, holds=0.95 if (i + n) % 2 else 0.0)


WAY = 3.0                                                                              # (how wide the three open doors stand)


def porch(t, way):
    """What a car meets of a portico: its floor, its steps as a slope one comes down by and is stopped at from below, a ramp up to the open door between the middle columns."""
    W = lambda u, v: (S.o[0] + t.P(u, v)[0], S.o[1] + t.P(u, v)[1]); q = lambda *P: [W(*p) for p in P]
    a, b, e, r = HW + 0.35, OUT + 0.45, 1.8, 5.6; g = T1 = 18.65
    S.slab(q((-a, 22.0), (a, 22.0), (a, b), (-a, b)), FL)
    for P in (((-a, b), (a, b), (a + e, b + e), (-a - e, b + e)), ((a, 22.6), (a, b), (a + e, b + e), (a + e, 22.6)), ((-a, b), (-a, 22.6), (-a - e, 22.6), (-a - e, b + e))):
        S.slab(q(*P), [(*W(*P[0]), FL), (*W(*P[1]), FL), (*W(*P[2]), T1)])
    L = [(a + e, 22.9), (a + e, b + e)]; R = [(-a - e, b + e), (-a - e, 22.9)]; w = 1.8 if way else 0.0
    for P in ([*L, (w, b + e)], [(-w, b + e), *R]): S.wall(*q(*P), top=FL - 0.25)
    for c in range(6): S.post(*W(-10.45 + 4.18 * c, OUT - 0.86), 0.74, ENT)
    if not way: return
    S.slab(q((-w, b - 0.8), (w, b - 0.8), (w, b + r), (-w, b + r)), [(*W(-w, b), FL), (*W(w, b), FL), (*W(w, b + r), T1)], FL)
    t.face('stone', [(-w, b, FL + 0.01), (w, b, FL + 0.01), (w, b + r, T1 + 0.01), (-w, b + r, T1 + 0.01)], dim(STONE, 1.02), (0, 0.18, 1))
    for s in (-1, 1): t.face('stone', [(s * w, b, FL + 0.01), (s * w, b + r, T1 + 0.01), (s * w, b, T1 - 0.1)], dim(STONE, 0.86), (s, 0, 0))


for i in range(4): arm(C.turn(deg=90 * i), i); porch(C.turn(deg=90 * i), i != 3)
for u, v in ((31.0, 14.5), (14.5, 31.0), (17.0, 17.0)): S.free(377.2, 9852.2, -1.27, u, v)          # (what a car meets of the house is in_tuomio.py's)
CROSS = [(-HW, OUT), (HW, OUT), (HW, BLK), (BLK, BLK), (BLK, HW), (OUT, HW), (OUT, -HW), (BLK, -HW), (BLK, -BLK), (HW, -BLK), (HW, -OUT), (-HW, -OUT), (-HW, -BLK), (-BLK, -BLK), (-BLK, -HW), (-OUT, -HW), (-OUT, HW), (-BLK, HW), (-BLK, BLK), (-HW, BLK)]
C.entablature(CROSS, ENT, EAVE, WHITE, p=0.8)

# the raised middle under the great drum: half round windows over the arms' roofs, its cornice, a low roof
for i in range(4):
    t = C.turn(deg=90 * i); F = t.front((-11.2, 11.0), (11.2, 11.0), 44.2, EAVE - 0.4, WHITE, proud=0.2, foot=1.0, seed=31 + i); m = F.L / 2
    F.win(m, 6.0, 40.9, 43.6, panes=(6, 1), head='round', rise=2.6, depth=0.5, fw=0.1, case=0.3, cc=WHITE, cp=0.08, sill=0xcfc8bc, curtain=False, lit=False)
    for s in (1.0, F.L - 1.0): F.pilaster(s - 0.8, s + 0.8, EAVE, 43.7, WHITE, 0.12)
    F.done(ends='')
Q = [(-11.2, 11.2), (11.2, 11.2), (11.2, -11.2), (-11.2, -11.2)]
C.entablature(Q, 43.6, 45.2, WHITE, p=0.55)
for i in range(4): C.turn(deg=90 * i).face('metal', [(-11.7, 11.7, 45.2), (11.7, 11.7, 45.2), (8.8, 8.8, 46.3), (-8.8, 8.8, 46.3)], LEAD, (0, 1, 3))

# the four corner towers with their green domes and gold stars
for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
    t = C.turn((a * 14.0, b * 14.0)); h = 2.75
    for i in range(4):
        q = t.turn(deg=90 * i); F = q.front((-h, h), (h, h), 45.6, EAVE - 0.1, WHITE, proud=0.0, foot=1.0, seed=41 + i); m = F.L / 2
        F.win(m, 1.1, 36.3, 38.1, panes=(2, 3), depth=0.3, case=0.16, cc=WHITE, cp=0.06, sill=0xcfc8bc, curtain=False, lit=False)
        o = F.cut(m, 1.9, 40.2, 43.9, 'round', 0.95, 0.32); F.pane(o, o['s0'], o['s1'], 40.2, 43.9, 0.32, dim(WHITE, 0.9), 'plaster'); F.casing(o, 0.22, WHITE, 0.07)
        for s in (0.45, F.L - 0.45): F.pilaster(s - 0.42, s + 0.42, 39.6, 44.6, WHITE, 0.1)
        F.done(ends='')
    P = [(-h, h), (h, h), (h, -h), (-h, -h)]
    t.mould(P, [(0, 38.9), (0.1, 38.95), (0.32, 39.15), (0.32, 39.35), (0, 39.6)], WHITE); t.entablature(P, 44.6, 46.0, WHITE, p=0.42)
    t.box('metal', -h - 0.4, h + 0.4, -h - 0.4, h + 0.4, 46.0, 46.12, LEAD, 'b')
    t.lathe('plaster', 0, 0, [(2.55, 46.1), (2.55, 46.9), (2.7, 47.0), (2.7, 47.2), (2.5, 47.3)], WHITE, 20)
    t.dome(0, 0, 47.25, 2.5, 2.7, LEAD, 20, 6, 'metal')
    for r in range(3):                                                                    # (the stars)
        z = 0.24 + 0.3 * r; q, y = 2.53 * math.cos(z * math.pi / 2), 47.25 + 2.73 * math.sin(z * math.pi / 2); n = (10, 8, 5)[r]
        for j in range(n):
            g = 2 * math.pi * (j + 0.5 * r) / n; c, s = math.cos(g), math.sin(g); w = 0.13; e = (math.cos(z * math.pi / 2) * c, math.cos(z * math.pi / 2) * s, math.sin(z * math.pi / 2)); up = (-e[2] * c, -e[2] * s, math.cos(z * math.pi / 2))
            K = lambda p, u: (q * c - s * p + up[0] * u + e[0] * 0.03, q * s + c * p + up[1] * u + e[1] * 0.03, y + up[2] * u + e[2] * 0.03)
            for sg in (1, -1): t.small().face('paint', [K(-w, -w * 0.55 * sg), K(w, -w * 0.55 * sg), K(0, w * 1.1 * sg)], GOLD, e)
    t.lathe('metal', 0, 0, [(0.3, 49.9), (0.22, 50.2), (0.1, 50.4)], GOLD, 8); t.cross(0, 0, 50.3, 1.7, GOLD, 0.3)

# the great drum: its foot, sixteen columns with tall windows between them, the clock to the square, its ring, the dome, the gold cross
N, RW, RC = 16, 6.75, 7.35
C.lathe('plaster', 0, 0, [(9.1, 45.4), (9.1, 47.2), (9.3, 47.3), (9.3, 47.6), (8.3, 48.2), (8.3, 49.0), (8.45, 49.1), (8.45, 49.4), (7.0, 49.5)], WHITE, 48)
half = RW * math.tan(math.pi / N)
for i in range(N):
    t = C.turn(deg=360 / N * i); F = t.front((-half, RW), (half, RW), 58.0, 49.3, WHITE, proud=0.0, foot=1.0, seed=60 + i); m = F.L / 2
    F.win(m, 1.2, 50.6, 54.7, panes=(3, 7), depth=0.35, case=0.14, cc=WHITE, cp=0.06, sill=0xcfc8bc, curtain=False, lit=False, fw=0.07)
    if i % 4 == 0:
        q = [(1.0 * math.cos(2 * math.pi * j / 20), RW + 0.16, 56.35 + 1.0 * math.sin(2 * math.pi * j / 20)) for j in range(20)]
        for j in range(1, 19): t.face('paint', [q[0], q[j], q[j + 1]], CLOCK, (0, 1, 0))
        for j in range(20):
            a, b = q[j], q[(j + 1) % 20]; g = lambda p, r, o: (p[0] * r, RW + o, 56.35 + (p[2] - 56.35) * r)
            t.face('plaster', [g(a, 1, 0.24), g(b, 1, 0.24), g(b, 1.18, 0.24), g(a, 1.18, 0.24)], GOLD if j % 5 == 0 else WHITE, (0, 1, 0)); t.face('plaster', [g(a, 1.18, 0), g(b, 1.18, 0), g(b, 1.18, 0.24), g(a, 1.18, 0.24)], WHITE, (a[0], 0, a[2] - 56.35))
        for ang, l in ((62, 0.8), (-38, 0.6)): r = math.radians(ang); t.small().bar('paint', (0, RW + 0.19, 56.35), (l * math.sin(r), RW + 0.19, 56.35 + l * math.cos(r)), 0.05, 0.07, GOLD)
    else: F.win(m, 1.2, 55.7, 57.0, panes=(3, 2), depth=0.3, case=0.12, cc=WHITE, cp=0.05, sill=None, curtain=False, lit=False)
    F.done(ends=''); t = C.turn(deg=360 / N * (i + 0.5)); t.column(0, RC, 49.5, 58.0, 0.46, n=10)
ring = [(8.0 * math.sin(2 * math.pi * i / 48), 8.0 * math.cos(2 * math.pi * i / 48)) for i in range(48)]
C.lathe('plaster', 0, 0, [(7.9, 58.0), (7.9, 58.5), (7.98, 58.5), (7.98, 58.9), (7.85, 59.0), (7.85, 59.8), (8.0, 59.95), (8.55, 60.15), (8.6, 60.4), (8.75, 60.5), (8.75, 60.75), (7.2, 61.0), (7.2, 63.0), (7.35, 63.1), (7.7, 63.35), (7.7, 63.6), (7.0, 63.8)], WHITE, 48)
C.lathe('plaster', 0, 0, [(6.7, 58.001), (7.9, 58.0)], dim(WHITE, 0.9), 48, cap=False)
P = [(7.86 * math.sin(2 * math.pi * i / 48), 7.86 * math.cos(2 * math.pi * i / 48)) for i in range(48)]
C.blocks(P, 59.75, 0.28, 0.24, 0.24, 0.5, WHITE)
C.dome(0, 0, 63.7, 6.95, 8.6, LEAD, 32, 9, 'metal', ribs=16, rib=dim(LEAD, 1.1))
C.lathe('metal', 0, 0, [(1.0, 72.0), (1.05, 72.5), (0.6, 72.8), (0.5, 73.5), (0.75, 73.7), (0.3, 74.0)], GOLD, 12); C.cross(0, 0, 73.9, 3.3, GOLD, 0.72)

# ---------------------------------------------------------------- the terrace
G = 0xb7a497; WALL = 0xa99585; T1, T2, T3 = 18.65, 17.0, 14.5
wall = lambda pts, top, **o: granite_wall(S, k, pts, top, o.pop('col', WALL), **o)
# the floors: round the church, a step lower on its west side, the two lower landings by the pavilions
E1, W1, N1, S1 = 411.0, 337.5, 9811.0, 9892.6
paved(S, k, [(W1, N1), (E1, N1), (E1, S1), (W1, S1)], T1, 0xa8a097, 'setts', 8.0, drive=False)
S.slab([(W1 - 0.2, N1), (E1, N1), (E1, S1 - 1.4), (W1 - 0.2, S1 - 1.4)], T1); S.slab([(W1 - 0.2, S1 - 1.5), (346.2, S1 - 1.5), (346.2, S1), (W1 - 0.2, S1)], T1); S.slab([(408.8, S1 - 1.5), (E1, S1 - 1.5), (E1, S1), (408.8, S1)], T1)
paved(S, k, [(312.5, 9813.0), (W1 - 3.2, 9813.0), (W1 - 3.2, S1), (312.5, S1)], T2, 0x9f978e, 'setts', 8.0)
steps(S, k, (W1, S1), (W1, 9822.6), 3.2, T2, T1, G, crest=1.2)
S.slab([(W1 - 3.4, N1), (W1, N1), (W1, 9822.6), (W1 - 3.4, 9822.6)], T1 - 0.05); k.box('stone', W1 - 3.2 - S.o[0], W1 - S.o[0], N1 - S.o[1], 9822.6 - S.o[1], T2 - 3, T1, G)
paved(S, k, [(322.6, 9893.4), (346.0, 9893.4), (346.0, 9907.0), (322.6, 9907.0)], T3, G, 'slabs', 5.0)
paved(S, k, [(409.0, 9893.0), (435.0, 9893.0), (435.0, 9905.0), (409.0, 9905.0)], T3, G, 'slabs', 5.0)
# the great steps to the square: forty-nine of them, 63 m wide
steps(S, k, (346.0, S1), (409.0, S1), 16.6, M.ground(377, 9910.5) - 0.05, T1, 0xdac7ba, rise=0.178)
# the walls that hold it all, outside to the left
P = 0.95
wall([(322.6, S1 + 0.2), (346.0, S1 + 0.2)], T1 + 0.15, foot=lambda x, z: T3)
wall([(409.0, S1 + 0.2), (E1 + 0.2, S1 + 0.2)], T1 + 0.15, foot=lambda x, z: T3)
wall([(E1 + 0.2, S1 + 0.2), (E1 + 0.2, N1)], T1 + 0.15)
wall([(E1, N1 - 0.1), (337.0, N1 - 0.1)], T1 + 0.15)
wall([(326.4, 9812.9), (312.3, 9812.9)], T2 + 0.15); wall([(312.3, 9812.9), (312.3, 9891.4)], T2 + 0.15)
wall([(322.6, 9907.2), (345.6, 9907.2)], T3 + 0.95); wall([(409.4, 9905.2), (434.0, 9905.2)], T3 + 0.95)
for x0, x1, sg in ((345.4, 346.2, 1), (408.8, 409.6, -1)):                                   # (the steps' two cheeks: down along them in three blocks)
    for z0, z1, y in ((S1, S1 + 4.5, T1 + 0.5), (S1 + 4.5, S1 + 10.2, T3 + 0.95), (S1 + 10.2, S1 + 16.9, T3 - 2.0)): k.box('ashlar', x0 - S.o[0], x1 - S.o[0], z0 - S.o[1], z1 - S.o[1], 8.5, y, dim(RED_GRANITE, 1.04))
    m = (x0 + x1) / 2
    for z0, z1, y in ((S1, S1 + 10.2, T3 + 0.95), (S1 + 10.2, S1 + 16.9, T3 - 2.0)): S.wall((m, z0), (m, z1), top=y, half=0.4, both=True)
# its railings: granite posts with two bars, a car stops at them from the terrace too
for a, b, y in (((E1 + 0.0, S1), (E1 + 0.0, N1), T1 + 0.15), ((E1, N1 + 0.1), (338.0, N1 + 0.1), T1 + 0.15), ((312.5, 9813.0), (312.5, 9891.2), T2 + 0.15), ((324.0, S1), (345.6, S1), T1 + 0.15), ((410.0, S1), (E1, S1), T1 + 0.15)):
    rail_posts(S, f, a, b, y); S.wall(b, a, top=y + 0.95, low=y - 0.6)
    k.bar('metal', (*S.uv(a), y + 0.8), (*S.uv(b), y + 0.8), 0.05, 0.05, IRON)
# the gate on Kirkkokatu: a slope in between two walls
Y0 = M.ground(331.4, 9804.5)
paved(S, k, [(326.6, 9805.0), (336.4, 9805.0), (336.4, 9806.0), (326.6, 9806.0)], Y0 + 0.02, 0x9f978e, 'setts', drive=False)
A, B = S.uv((326.6, 9805.0)), S.uv((336.4, 9822.6)); gy = lambda v: Y0 + (T2 - Y0) * (v - A[1]) / (B[1] - A[1])
for i in range(6):
    v0, v1 = A[1] + (B[1] - A[1]) * i / 6, A[1] + (B[1] - A[1]) * (i + 1) / 6; k.face('setts', [(A[0], v0, gy(v0)), (B[0], v0, gy(v0)), (B[0], v1, gy(v1)), (A[0], v1, gy(v1))], 0x9f978e, (0, 0, 1))
S.slab([(326.6, 9804.0), (336.4, 9804.0), (336.4, 9822.7), (326.6, 9822.7)], [(326.6, 9805.0, Y0), (336.4, 9805.0, Y0), (326.6, 9822.6, T2)])
for x in (326.4, 336.6):
    for z in (9806.2, 9811.6): u, v = S.uv((x, z)); k.box('stone', u - 0.5, u + 0.5, v - 0.5, v + 0.5, Y0 - 0.6, T2 + 1.7, G); k.box('stone', u - 0.6, u + 0.6, v - 0.6, v + 0.6, T2 + 1.7, T2 + 1.95, dim(G, 1.08), ''); S.post(x, z, 0.5, T2 + 1.9)
    wall([(x, 9806.0), (x, 9813.0)] if x < 330 else [(x, 9813.0), (x, 9806.0)], T2 + 0.5)
    S.wall(*([(x, 9813.0), (x, 9806.0)] if x < 330 else [(x, 9806.0), (x, 9813.0)]), top=T2 + 0.5, half=0.25)

# ---------------------------------------------------------------- the two pavilions, white houses on a tall foot of stone
def pavilion(u0, z0, z1, foot, seed):
    t = S.turn(k, ((2 * u0 + 10.0) / 2, (z0 + z1) / 2), -1.0, f); w, d = 5.0, (z1 - z0) / 2; low = 8.8; F1, TOP = foot, 28.4
    for i, (a, b) in enumerate((((-w, d), (w, d)), ((w, d), (w, -d)), ((w, -d), (-w, -d)), ((-w, -d), (-w, d)))):
        q = t.front(a, b, F1, low, WALL, part='ashlar', proud=0.18, seed=seed + i); q.win(q.L / 2, 1.1, F1 - 4.6, F1 - 2.7, head='round', rise=0.5, depth=0.5, panes=(2, 2), sill=None) if i == 0 else None; q.done(ends='')
        F = t.front(a, b, TOP, F1, WHITE, proud=0.0, foot=0.94, seed=seed + 7 + i); m = F.L / 2; n = 3
        for j in range(n):
            s = F.L * (j + 0.5) / n; F.win(s, 1.35, F1 + 1.5, F1 + 5.2, panes=(3, 5), head='round', rise=0.65, depth=0.35, case=0.18, cc=WHITE, cp=0.06, sill=0xcfc8bc)
        for j in range(n + 1): s = min(F.L - 0.5, max(0.5, F.L * j / n)); F.pilaster(s - 0.45, s + 0.45, F1 + 0.4, TOP - 1.2, WHITE, 0.13)
        F.band(0, F.L, F1, 0.4, 0.2, STONE); F.done(ends='')
    P = [(-w, d), (w, d), (w, -d), (-w, -d)]; t.mould(P, [(0, F1 - 0.35), (0.25, F1 - 0.3), (0.32, F1 - 0.05), (0.2, F1 + 0.02)], STONE, part='stone'); t.entablature(P, TOP - 1.3, TOP, WHITE, p=0.5)
    t.gable(-w, w, d, TOP + 0.05, TOP + 1.9, WHITE, p=0.5, t=0.36, back=0.3, field=W2, roof=LEAD); t.turn(deg=180).gable(-w, w, d, TOP + 0.05, TOP + 1.9, WHITE, p=0.5, t=0.36, back=0.3, field=W2, roof=LEAD)
    for s in (-1, 1): t.face('metal', [(0, -d - 0.2, TOP + 2.24), (0, d + 0.2, TOP + 2.24), (s * (w + 0.5), d + 0.2, TOP + 0.2), (s * (w + 0.5), -d - 0.2, TOP + 0.2)], LEAD, (s * 0.35, 0, 1))


pavilion(312.5, 9891.6, 9907.1, 18.2, 200); pavilion(433.7, 9889.6, 9904.9, 18.2, 220)
S.house(1073, 377, 9852, WHITE, hide=True); S.house(1005, 317.5, 9899, WHITE, hide=True); S.house(871, 438.6, 9897, WHITE, hide=True)

# ---------------------------------------------------------------- the square: Alexander II on his red granite, four figures round him, the chains, the lamps
u, v = S.uv((378.6, 9948.3)); y = M.ground(378.6, 9948.3); RED, BR = 0xa8705f, 0x5d6b62
t = S.turn(k, (378.6, 9948.3), 0, f)
for n, (w, h0, h1) in enumerate(((3.3, 0, 0.35), (2.9, 0.35, 0.7), (2.3, 0.7, 1.7))): t.box('stone', -w, w, -w, w, y + h0 - (0.9 if n == 0 else 0), y + h1, dim(RED, 1.0 + 0.04 * n))
P = [(-1.45, 1.45), (1.45, 1.45), (1.45, -1.45), (-1.45, -1.45)]
t.mould(P, [(0.35, y + 1.7), (0.35, y + 1.95), (0.1, y + 2.2), (0, y + 2.3), (0, y + 5.0), (0.12, y + 5.1), (0.34, y + 5.35), (0.34, y + 5.6), (-0.3, y + 5.7)], RED, part='stone'); t.box('stone', -1.2, 1.2, -1.2, 1.2, y + 5.6, y + 6.0, RED)
t.figure(0, 0, y + 6.0, 3.3, BR, seed=1, part='metal')
for n in range(4): q = t.turn(deg=90 * n); q.figure(-0.55, 2.05, y + 1.7, 2.3, BR, seed=n, part='metal', holds=0.8 if n == 1 else 0); q.figure(0.6, 2.0, y + 1.7, 1.9, dim(BR, 1.1), seed=n + 1, part='metal')
S.post(378.6, 9948.3, 3.3, y + 2.0)
foot = [min(M.ground(378.6 + (7.6 + e) * math.cos(math.pi * n / 8), 9948.3 + (7.6 + e) * math.sin(math.pi * n / 8)) for e in (-0.2, 0, 0.2)) for n in range(17)]      # (each post on its own ground: the statue's own is a metre higher)
for n in range(16):
    y, y1 = foot[n], foot[(n + 1) % 16]; a = 2 * math.pi * n / 16; b = 2 * math.pi * (n + 1) / 16; r = 7.6; p, q = (r * math.cos(a), r * math.sin(a)), (r * math.cos(b), r * math.sin(b))
    t.lathe('stone', *p, [(0.2, y - 0.2), (0.17, y + 0.6), (0.2, y + 0.66), (0.12, y + 0.8)], G, 8); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    t.small().tube('metal', [(*p, y + 0.6), (*m, (y + y1) / 2 + 0.36), (*q, y1 + 0.6)], 0.022, IRON, 4)

k.shade(2.2, 30, 0.7, others=[f]); f.shade(0.8, 16, 0.6, others=[k])
S.save({'main': k, 'fine': f})
