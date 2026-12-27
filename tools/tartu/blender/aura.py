"""Aura Keskus (Turu 10), the water centre by the river, open to drive through (halls.py): in from Turu, from the slanted front with its
foyer, from the promenade or the lawn, round the big pool or straight through it: its water stands a hand deep over a floor whose sides
slope. Its roofs are planes measured on the Land Board's 3D houses, its looks from its slanted air photos and street photographs; none
of them is in the repository. u: along Turu towards the river road; v: out of the house, so it lies at -v.
Run: /tmp/bv/bin/python tools/tartu/blender/aura.py"""
from real import *

METAL, FRAME, DECK, AQUA = 0xeeeeea, 0xdfe2e2, 0x9b7a60, 0x9fd8dc
OUT = [(0, 0), (71.3, 0), (90.2, -39.5), (95, -49.6), (73.5, -49.6), (63.1, -49.6), (63.1, -51.6), (27.5, -51.6), (27.5, -48.2), (0, -48.2)]
F = 1.3; begin('aura', (2090.4, 3311.3), (2139.4, 3363.1), OUT, F, 5.0, 4.7, 7.9)
turu, slant, tip, wingb, terr, seb, nwb, end = (front(*p) for p in ((30, 0), (80, -18), (92.6, -44.5), (85, -49.6), (68, -49.6), (45, -51.6), (12, -48.2), (0, -20)))
# the roofs: the great one rises from Turu, a wedge stands up out of it over the slides, and falls again towards the promenade
R1 = lambda u, v: 7.9 - 0.117 * v
R2 = lambda u, v: 13.2 - 0.21 * (u - 57) + 0.083 * (v + 24.25)
R3 = lambda u, v: 10.74 + 0.184 * (v + 24.25)
P1, P2, P3 = [(0, 0), (71.3, 0), (82.9, -24.25), (57, -24.25), (57, -36.7), (0, -36.7)], [(57, -24.25), (68.8, -24.25), (74.8, -37), (57, -37)], [(68.8, -24.25), (82.9, -24.25), (89.0, -37), (74.8, -37)]
roof(P1, R1, edge=False); roof(P2, R2, edge=False); roof(P3, R3, edge=False)
WING = [(73.5, -37), (89.0, -37), (90.2, -39.5), (95, -49.6), (73.5, -49.6)]; roof(WING, 8.4, edge=False)
roof(box(0, -48.2, 27.5, -36.7), 6.7, col=0x8b8d90, edge=False); roof(box(27.5, -51.6, 63.1, -36.7), 8.8, col=0x8b8d90, cap=0xd6d4cd); TERR = 5.1; roof(box(63.1, -49.6, 73.5, -37), TERR, col=DECK, edge=False, part='boards', step=2.6)
turn = lambda l, s: l.at(*s)
for name, at, w, far, h in (('Turu', (21.5, 0), 6.4, 3.4, 4.9), ('the foyer', (75.5, -8.8), 6.4, 2.8, 4.9), ('the main door', (86.0, -30.7), 7.2, 2.6, 4.9), ('the lawn', (10, -48.2), 6.4, 3.2, 4.9), ('the promenade', (84, -49.6), 7.0, 3.2, 4.7)): door(name, at, w, far, h)

# ---------------------------------------------------------------- the halls
PH, FO = Polygon([(0, 0), (60.5, 0), (78.4, -37), (0, -36.7)]), Polygon([(60.5, 0), (71.3, 0), (89.0, -37), (78.4, -37)]); under = 0.75
TILE, STONE = (lambda i, j: (0xd9d4ca, 0xd4cfc5, 0xddd8cf)[(i * 7 + j * 3) % 3]), 0xc6bcab
for part, tile, col in ((PH, 'lit pavers', TILE), (FO, 'lit slabs', STONE)):
    for p, y in ((P1, R1), (P2, R2), (P3, R3)):
        q = part.intersection(Polygon(p).buffer(0.02))
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type == 'Polygon' and g.area > 1: hall(g, tile, col, 0xe6e0d4, 1.6, cy=lambda u, v, y=y: y(u, v) - under, csize=2.4)
hall(box(0, -48.2, 27.5, -36.7), 'lit pavers', TILE, WHITE, 1.6, cy=6.0); hall(WING, 'lit slabs', STONE, WHITE, 1.6)
k = kit('in')
TERRA = 0xb0583a                                                       # (the red brick every pool there is edged with)
BIG, SMALL, FREE = [(6, -7.7), (56, -7.7), (56, -32.5), (6, -32.5)], [(13.5, -39.2), (25, -39.2), (25, -46), (13.5, -46)], [(61.4, -33.6), (59.6, -22), (64, -16.5), (69.2, -21.6), (74.4, -33.6)]
with strong(0.4): basin(BIG, 0.45, 1.8, 0x4fb9d6, lanes=10); basin(SMALL, 0.35, 1.4, 0x5cc0d2, TERRA, size=1.2); basin(FREE, 0.42, 1.5, 0x3fb6d4, TERRA, size=1.4)
H.dig.append((H.poly.buffer(-2.9, join_style=2), F - 0.3))
for i in range(1, 10):                                                  # (the ropes between the lanes, on the water)
    v = -7.7 - 1.8 - (24.8 - 3.6) * i / 10
    for j, u in enumerate(np.arange(8.2, 53.5, 1.7)): k.box('lit render', u, u + 1.6, v - 0.05, v + 0.05, F - 0.11, F - 0.01, (0xe58a78, WHITE, 0x7fb6d8)[(j + i % 2) % 3], 'b')
for i in range(10):                                                     # (starting blocks)
    v = -7.7 - 1.8 - (24.8 - 3.6) * (i + 0.5) / 10; k.box('lit render', 4.8, 5.4, v - 0.28, v + 0.28, F, F + 0.62, 0xe9edf0, 'b'); k.face('lit paint', [(4.72, v - 0.32, F + 0.64), (5.48, v - 0.32, F + 0.74), (5.48, v + 0.32, F + 0.74), (4.72, v + 0.32, F + 0.64)], 0x4f86b8, (0, 0, 1))
    k.face('lit paint', [(4.72, v - 0.32, F + 0.6), (4.72, v + 0.32, F + 0.6), (4.72, v + 0.32, F + 0.64), (4.72, v - 0.32, F + 0.64)], 0x4f86b8, (-1, 0, 0)); post(5.1, v, 0.3, 0.3, F + 0.9)
# white steel girders across the great hall under dark slots in its white ceiling, on round white columns, lines of light between them
c1 = lambda u, v: R1(u, v) - under
BEAMS = (4.5, 11, 17.4, 25.6, 32, 38.5, 45, 51.5, 57)
def pole(u, v, y, r=0.27):
    k.lathe('lit render', u, v, [(r, F), (r, F + 1.6), (r, F + 3.6), (r, y)], 0xf2f2ee, 14, cap=False)
    post(u, v, r, r, y)
for u in BEAMS:
    truss(k, (u, -0.3), (u, -36.5), c1); pole(u, -0.55, c1(u, -0.55) - 1.0)
    if u != 11: pole(u, -36.2, c1(u, -36.2) - 1.0)
for a, b in zip(BEAMS, BEAMS[1:]):
    for v0, v1 in ((-2, -12), (-14, -24), (-26, -35)): strip(k, ((a + b) / 2, v0), ((a + b) / 2, v1), 7.0, 0.16, 3.4)
strip(k, (2, -2), (2, -35), 7.0, 0.16, 2.6)
for v in (-6, -13, -20): strip(k, (59.5, v), (66 - v * 0.45, v), 7.0, 0.16, 3.0)
for v in (-28.5, -34): strip(k, (72, v), (74 - v * 0.38, v), 6.6, 0.16, 2.6)
for v in (-39.5, -45): strip(k, (1.5, v), (26, v), 5.98, 0.12, 1.9)
for v in (-39.5, -43.5, -47.4): strip(k, (75, v), (89.5 - (v + 37) * 0.4, v), H.ceil - 0.02, 0.12, 1.1)
k.box('lit render', 0.2, 27.5, -37.0, -36.4, 5.95, 6.75, 0xf2f2ee, ''); q = lambda y0, y1, u0, u1: inner(k, Line((u0, -36.65), (u1, -36.65), (0, 1)), 0, u1 - u0, y0, y1, 'lit render', 0xeef0ec, 2.2, ())

# the end wall of white panels with the clock on it, and the sea painted round the children's pool
white_ = lambda u, v, y: 0xf1f1ec if y > F + 1.5 else 0x9ed0d4
def waves(u, v, y): t = min(0.999, max(0, (y - F) / 5 + 0.1 * math.sin(v * 0.8) + 0.06 * math.sin(v * 2.1 + 1))) * 3; T = [0x1f8f94, 0x3fb7b4, 0x7fd3cb, 0xc9ece4]; return mixed(T[int(t)], T[int(t) + 1], t - int(t))
w = Line((0.14, 0), (0.14, -36.7), (1, 0)); inner(k, w, 0, 36.7, F, c1, 'lit paint', white_, 1.5, (1.5, 2.8))
w.block(k, 'lit paint', 15.5, 21.5, 0.02, 0.1, 5.2, 6.9, 0x2b3a52, 'i'); letters(k, w, 18.5, 5.65, '25 : 41', 0.85, 0xffd9a0, 0.13, 'lamp', 0, HEAVY, True)
w2 = Line((0.14, -36.7), (0.14, -48.2), (1, 0)); inner(k, w2, 0, w2.L, F, 6.0, 'lit render', waves, 1.5)
w3 = Line((27.4, -36.7), (27.4, -48.2), (-1, 0)); inner(k, w3, 0, w3.L, F, 6.0, 'lit render', waves, 1.5); both(w3.a, w3.b, w3.n, 6.0)

# along the back of the pool hall: the changing rooms, the saunas, the shop for swimmers, and what lies under the terrace
c0 = 4.95; H.ceil = c0
Shop([(27.6, -36.7), (36.5, -36.7), (36.5, -51.4), (27.6, -51.4)], 'lockers', 'RIIETUSRUUMID', 0x6fb3bf, looks=('shop', 'wall', 'wall', 'wall'), floor=0xdfe3de)
Shop([(36.5, -36.7), (46.5, -36.7), (46.5, -51.4), (36.5, -51.4)], 'lockers', 'DUŠID', 0xdb9a86, looks=('shop', 'wall', 'wall', 'wall'), floor=0xdfe3de)
Shop([(46.5, -36.7), (55, -36.7), (55, -51.4), (46.5, -51.4)], 'dark', '', OAK, looks=('wood', '', '', ''))
Shop([(55, -36.7), (63.1, -36.7), (63.1, -51.4), (55, -51.4)], 'sport', 'UJUMISPOOD', 0x3f6f9a, looks=('shop', 'wall', 'wall', 'wall'))
Shop([(63.1, -37), (73.5, -37), (73.5, -49.4), (63.1, -49.4)], 'dark', '', OAK, looks=('wood', '', '', ''))
sauna = Line((46.5, -36.7), (55, -36.7), (0, 1)); board(k, sauna, 4.25, 3.9, 'SAUNAD', 0.42, 0x5b4636, 0xffdcae, 0.03); [sauna.block(k, 'lit boards', s, s + 1.0, 0.0, 0.06, F, F + 2.2, 0x8a6243, 'ib') for s in (1.2, 6.2)]; sauna.block(k, 'lamp', 2.9, 5.6, 0, 0.04, F + 0.9, F + 2.1, 0xffc690, 'i', True)
H.ceil = 5.0; q(c0, 9.2, 27.5, 63.1); q(6.0, 7.2, 0.2, 27.5)
j = Line((63.1, -36.95), (78.4, -36.95), (0, 1)); inner(k, j, 0, 10.4, c0, 5.35, 'lit render', WHITE, 2.2, ()); inner(k, j, 10.4, j.L, F, lambda u, v: min(R2(u, v), R3(u, v)) - under, 'lit render', 0xeef0ec, 2.0); both((73.5, -37), (78.4, -37), (0, 1), 7.6)
# (over the way into the wing: a wall with the house's word on it)
o = Line((78.4, -36.95), (89.0, -36.95), (0, 1)); inner(k, o, 0, o.L, 5.0, 7.65, 'lit render', 0xeef0ec, 2.0, ()); letters(k, o, 4.6, 5.45, 'aura', 1.25, 0x7fd0d6, 0.05, 'lamp', 0, BOLD, True)
# where the wedge of the roof stands up out of the hall's: its sides, seen from below
for i in range(5):
    a, b = 57 + 11.8 * i / 5, 57 + 11.8 * (i + 1) / 5; k.face('lit render', [(a, -24.25, c1(a, -24.25)), (b, -24.25, c1(b, -24.25)), (b, -24.25, max(c1(b, -24.25), R2(b, -24.25) - under)), (a, -24.25, R2(a, -24.25) - under)], WHITE, (0, -1, 0))
    a, b = -24.25 - 12.45 * i / 5, -24.25 - 12.45 * (i + 1) / 5; k.face('lit render', [(57, a, c1(57, a)), (57, b, c1(57, b)), (57, b, max(c1(57, b), R2(57, b) - under)), (57, a, R2(57, a) - under)], WHITE, (1, 0, 0))

# the glass between the pools and the foyer, with two wide openings
g = Line((60.5, 0), (78.4, -37), (-1, 0)); top = F + 3.0; s_ = lambda v: g.at(60.5 - v * 17.9 / 37, v)
for a, b in ((0, s_(-1.6)), (s_(-9.8), s_(-24.8)), (s_(-33.2), g.L)):
    n = max(1, round((b - a) / 2.0)); both(g.p(a), g.p(b), g.n, top)
    for i in range(n): g.sheet(kit('near'), 'clear', a + (b - a) * i / n, a + (b - a) * (i + 1) / n, F + 0.1, top, 0x5a6f74)
    for i in range(n + 1): s = a + (b - a) * i / n; g.block(k, 'lit render', s - 0.03, s + 0.03, -0.05, 0.05, F, top, 0xe8ecec, 'tb')
    g.block(k, 'lit render', a, b, -0.06, 0.06, F, F + 0.1, 0xb9c4c6, 'b'); g.block(k, 'lit render', a, b, -0.06, 0.06, top, top + 0.1, 0xe8ecec)
for s in (s_(-13.5), s_(-21)): g.sheet(k, 'lamp', s - 1.2, s + 1.2, F + 1.2, F + 2.4, lambda u, v, y: mixed(0x8fd6da, 0xf2b9c6, (y - F - 1.2) / 1.2), -0.06, True)
desk = Line(g.p(s_(-12.5), -2.0), g.p(s_(-22), -2.0), (1, 0)); counter(k, desk, 0, desk.L, OAK, WHITE, -0.45, 0.45, 1.05, solid=True); desk.sheet(k, 'lamp', 0.3, desk.L - 0.3, F + 0.1, F + 0.16, 0xffe2b8, 0.46, True)
fo = slant.shifted(-1.5); W = slant.at
for p in ((79.2, -16.7), (82.4, -23.4)): s = W(*p); bench(k, *slant.p(s, -1.3), slant.d, 2.6); plant(k, *slant.p(s - 2.1, -1.2), 1.7); plant(k, *slant.p(s + 2.1, -1.2), 1.7)
plant(k, 62.2, -0.9, 1.8); plant(k, 69.4, -0.9, 1.8)
# two slides out of a tower, winding down over the free pool
tu, tv, ty = 60.2, -35.0, 6.9
for a, b in ((-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25)): k.bar('lit render', (tu + a, tv + b, F), (tu + a, tv + b, ty + 1.1), 0.14, 0.14, 0xe9edf0, 'az')
k.box('lit boards', tu - 1.35, tu + 1.35, tv - 1.35, tv + 1.35, ty - 0.14, ty, OAK); post(tu, tv, 1.35, 1.35, ty + 1)
for y in (0.55, 1.05):
    for l in sides([(tu - 1.25, tv - 1.25), (tu + 1.25, tv - 1.25), (tu + 1.25, tv + 1.25), (tu - 1.25, tv + 1.25)])[:4]:
        if l.n[0] < 0.5: l.block(k, 'lit render', 0, l.L, -0.03, 0.03, ty + y - 0.03, ty + y + 0.03, 0x7fb6d8, 'az')
for i in range(20): a = i * 0.52; y = F + 0.27 * (i + 1); c, s = math.cos(a), math.sin(a); c2, s2 = math.cos(a + 0.5), math.sin(a + 0.5); r = 1.2; [k.face('lit metal', [(tu, tv, y + d), (tu + c * r, tv + s * r, y + d), (tu + c2 * r, tv + s2 * r, y + d)], 0xb9c4c6, (0, 0, n)) for d, n in ((0, 1), (-0.05, -1))]
def slide(col, turns, r, c, a0, y1, off):
    n = round(turns * 13); P = [(tu + 1.2, tv + off, ty + 0.6)]
    for i in range(n + 1): a = a0 + turns * 2 * math.pi * i / n; P.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), ty + 0.35 + (y1 - ty - 0.35) * (i + 1) / (n + 1)))
    with strong(0.25): k.tube('lit paint', P, 0.72, col, 10)
    e = P[-1]; post(e[0], e[1], 0.7, 0.7, F + 1.6)
slide(0xf07f1e, 1.35, 3.3, (65.6, -29.6), math.pi * 1.25, F + 0.35, -0.5); slide(0x1f56b8, 0.85, 2.1, (65.4, -29.9), math.pi * 1.1, F + 0.35, 0.6)
for u, v in ((65.5, -29.7),): k.lathe('lit render', u, v, [(0.16, F - 0.42), (0.16, F + 2.4), (0.16, 7.2)], 0xe9edf0, 8, cap=False); post(u, v, 0.2, 0.2, 7)
# what stands on the decks: loungers by Turu's glass, palms, the guards' high chairs
def lounger(u, v, col):
    k.box('lit render', u - 0.32, u + 0.32, v - 0.95, v + 0.35, F + 0.26, F + 0.36, col, 'b'); k.face('lit render', [(u - 0.32, v + 0.35, F + 0.36), (u + 0.32, v + 0.35, F + 0.36), (u + 0.32, v + 0.95, F + 0.86), (u - 0.32, v + 0.95, F + 0.86)], col, (0, -0.6, 1)); k.face('lit render', [(u - 0.32, v + 0.35, F + 0.3), (u + 0.32, v + 0.35, F + 0.3), (u + 0.32, v + 0.95, F + 0.8), (u - 0.32, v + 0.95, F + 0.8)], dim(col, 0.8), (0, 0.6, -1))
    for a in (-0.27, 0.22): k.box('lit render', u + a, u + a + 0.05, v - 0.9, v + 0.8, F, F + 0.26, 0xe8ecec, 'tb')
for u0 in (33.2, 39.7, 46.2):
    for i in range(4): lounger(u0 + i * 1.25, -1.75, SEATS[(i + int(u0)) % 6])
    post(u0 + 1.9, -1.7, 2.3, 0.95, F + 0.9)
for u in (30.8, 37.4, 44, 50.4, 6.8, 13.4): palm(k, u, -1.2, 3.6)
for u in (31, 52.6): palm(k, u, -35.5, 3.2)
def guard(u, v, d):
    for a in (-0.4, 0.4):
        for b in (-0.4, 0.4): k.bar('lit render', (u + a * 1.2, v + b * 1.2, F), (u + a * 0.7, v + b * 0.7, F + 1.7), 0.06, 0.06, 0xf2f4f4, 'az')
    k.box('lit render', u - 0.35, u + 0.35, v - 0.35, v + 0.35, F + 1.7, F + 1.78, 0xe58a78); k.box('lit render', u - 0.35, u + 0.35, v - 0.3 * d - 0.04, v - 0.3 * d + 0.04, F + 1.78, F + 2.4, 0xe58a78, 'b'); post(u, v, 0.5, 0.5, F + 2.4)
guard(29.4, -34.6, 1); guard(2.6, -9.5, -1)
k.lathe('lit render', 19.2, -42.6, [(0.12, F - 0.35), (0.12, F + 1.9)], 0xf2f4f4, 8, cap=False); k.lathe('lit paint', 19.2, -42.6, [(1.25, F + 1.85), (1.0, F + 2.15), (0.5, F + 2.4), (0.0, F + 2.5)], 0xec9a86, 14, cap=False); k.lathe('lit paint', 19.2, -42.6, [(0.0, F + 1.95), (1.25, F + 1.85)], 0xc97d6c, 14, cap=False); post(19.2, -42.6, 0.25, 0.25, F + 2.4)
for v in (-39.2, -46.6): palm(k, 2.0, v, 3.0)
# the round basin within the free pool: a wall of turquoise tiles under a course of red brick, open on one side
A0, RI = 2.5, [(65.5 + r_ * math.cos(a_), -29.7 + r_ * math.sin(a_)) for r_ in (2.1,) for a_ in [2.5 + i * 5.2 / 20 for i in range(21)]]
for a, b in zip(RI, RI[1:]):
    m = ((a[0] + b[0]) / 2 - 65.5, (a[1] + b[1]) / 2 + 29.7); h_ = math.hypot(*m); l = Line(a, b, (m[0] / h_, m[1] / h_)); l.block(k, 'lit pavers', 0, l.L, -0.17, 0.17, F - 0.45, F + 0.32, 0x5fbfc0, 'b')
    with strong(0.4): l.block(k, 'lit pavers', -0.02, l.L + 0.02, -0.2, 0.2, F + 0.32, F + 0.42, TERRA, 'b')
post(65.5, -29.7, 2.2, 2.2, F + 0.5)
for u in (57.8,):
    for v in (-34.6, -2.6): palm(k, u, v, 3.4)
# the café in the wing
bar_ = Line((74.6, -38.6), (74.6, -47.8), (1, 0)); counter(k, bar_, 0, bar_.L, OAK, 0x3c3e44, 1.0, 1.65, 1.08, solid=True); back = Line((73.55, -37.2), (73.55, -49.4), (1, 0)); inner(k, back, 0, back.L, F, H.ceil, 'lit boards', OAK, 1.6); both(back.a, back.b, back.n, 5)
for i, s in enumerate(np.arange(1.6, 10, 2.1)): back.sheet(k, 'lamp', s, s + 1.8, F + 2.1, F + 3.0, mixed(SEATS[i % 6], 0xfff0d8, 0.72), 0.06, True)
goods(k, back, 1.6, 10.4, 0.3, F + 1.1, 0.3, 0.45, SHELVES['food'][2])
for u, v in ((78.2, -40.2), (78.2, -43), (78.2, -45.8), (91.0, -44.6), (91.9, -47.2)): cafe(k, u, v, SEATS[int(-v) % 6])
sofa(k, 90.0, -41.9, tip.d, 2.0, SEATS[0]); plant(k, 92.8, -48.6, 1.7); plant(k, 74.6, -37.8, 1.6)

# ---------------------------------------------------------------- outside
s = kit('shell'); B2 = lambda u, v: R3(u, v) if v < -24.25 else R1(u, v); cut = slant.at(82.9, -24.25); up_ = 40.4
tallfront(turu, 0, turu.L, R1, sill=0.55); tallfront(slant, 0, cut, R1, sill=0.55); tallfront(slant, cut, up_, R3, sill=0.55)
with level(F, 4.95, 4.7):
    glassfront(slant, up_, slant.L, 4.95, bar=FRAME, band=METAL); glassfront(tip, 0, tip.L, 4.95, bar=FRAME, band=METAL); glassfront(wingb, 0, wingb.L, 4.95, bar=FRAME, band=METAL)
for l, a, b, o in ((slant, up_, slant.L, 0.85), (tip, 0, tip.L, 0.85), (wingb, 0, wingb.L, 0.0)):      # (the wing's upper storey stands out over the glass)
    if o: l.block(s, 'metal', a, b, 0, o, 4.75, 5.2, METAL, 'i')
    else: l.sheet(s, 'metal', a, b, 4.9, 5.2, METAL, 0.02)
    curtain(l, a, b, 5.2, 7.95, 'greenfoot', 1.7, 1.38, 0xc3d6d3, o, 5.2); eaves(l, a, b, 8.45, 0.55, o + 0.22)
for l, q, e in ((slant, up_, -1), (tip, tip.L, 1)): s.face('metal', [l.P(q, 0, 5.2), l.P(q, 0.85, 5.2), l.P(q, 0.85, 7.95), l.P(q, 0, 7.95)], METAL, l.W if e < 0 else l.E)
# the plain white end to the park, the glazed low box to the lawn, the concrete one beside it with a strip of windows
a = end.at(0, -36.7); skin(end, 'metal', *sorted((end.at(0, 0), a)), 0.2, R1, METAL, step=3.0, rows=(3.4, 6.2), vary=0.03); eaves(end, *sorted((end.at(0, 0), a)), R1)
skin(end, 'concrete', *sorted((end.at(0, -48.2), a)), 0.2, 6.7, 0xdad7cf, step=3.8, vary=0.04); eaves(end, *sorted((end.at(0, -48.2), a)), 6.8, 0.4, 0.1)
tallfront(nwb, 0, nwb.L, 6.8, sill=0.12, bay=2.5, row=2.3, band=0.5)
box1 = front(63.1, -50.6); box2 = front(27.5, -50)
skin(box1, 'concrete', 0, box1.L, 0.2, 9.2, 0xdad7cf); skin(box2, 'concrete', 0, box2.L, 0.2, 9.2, 0xdad7cf)
at = lambda u: seb.at(u, -51.6); A = [sorted((at(u), at(u + 2.6))) for u in np.arange(46, 61.5, 3.0)]
pierced(seb, 0, seb.L, 0.2, 9.2, [(p, r, 5.6, 7.3) for p, r in A] + [(p, r, 2.2, 3.6) for p, r in A], 'concrete', 0xdad7cf, 0.18, DARK, bay=1.3, step=3.6, vary=0.05)
side = Line((63.1, -49.6), (63.1, -37), (1, 0)); skin(side, 'concrete', 0, side.L, TERR, 9.2, 0xdad7cf, step=3.6); both(side.a, side.b, side.n, 9.2, TERR + 0.3)
skin(terr, 'boards', 0, terr.L, 0.2, TERR, 0xb58a63, step=2.6, rows=(2.6,)); eaves(terr, 0, terr.L, TERR + 0.02, 0.35, 0.12, 0xe6e3da)
# over the low boxes and the terrace the great hall looks out: a band of glass under the eaves
hi = Line((0, -36.7), (57, -36.7), (0, -1)); hi2 = Line((57, -37), (74.8, -37), (0, -1))
with level(6.9, 8): tallfront(hi, 0, 27.5, R1, sill=0.35, foot=0.0, row=2.0)
with level(9.0, 10): tallfront(hi, 27.5, 57, R1, sill=0.3, foot=0.0, row=2.0); tallfront(hi2, 0, 6.1, R2, sill=0.3, foot=0.0, row=2.0)
with level(TERR + 0.05, 8): tallfront(hi2, 6.1, 16.5, R2, sill=0.25, foot=0.0, row=1.9)
for a, b, y in ((0, 27.5, 6.7), (27.5, 57, 8.8)): both(hi.p(a), hi.p(b), hi.n, R1(0, -36.7), y + 0.3)
both(hi2.p(0), hi2.p(6.1), hi2.n, 11, 9.1); both(hi2.p(6.1), hi2.p(16.5), hi2.n, 8.6, TERR + 0.3)
wside = Line((73.5, -49.6), (73.5, -37), (-1, 0)); curtain(wside, 0, wside.L, TERR, 7.95, 'greenfoot', 1.7, 1.38, 0xc3d6d3, 0, TERR); eaves(wside, 0, wside.L, 8.45, 0.55, 0.2); both(wside.a, wside.b, wside.n, 8.4, TERR + 0.3)
# the wedge's upright sides
s.face('glass', [(57, -24.25, R1(57, -24.25)), (57, -36.7, R1(57, -36.7)), (57, -36.7, max(R1(57, -36.7), R2(57, -36.7))), (57, -24.25, R2(57, -24.25))], 0x7f9aa4, (-1, 0, 0)); s.face('metal', [(57, -24.25, R1(0, -24.25)), (68.8, -24.25, R1(0, -24.25)), (57, -24.25, R2(57, -24.25))], METAL, (0, 1, 0))
# the terrace: its rail, two round tubs, a steel stair down to the lawn
rail = [(terr, 0, terr.L)]
for q in np.arange(0.2, terr.L, 1.9): terr.block(kit('fine'), 'paint', q, q + 0.05, -0.12, -0.07, TERR, TERR + 1.05, STEEL, 'b')
for y in (0.35, 0.7, 1.05): terr.block(kit('fine'), 'paint', 0.1, terr.L, -0.12, -0.08, TERR + y - 0.02, TERR + y + 0.02, STEEL, 'az')
both(terr.p(0, -0.1), terr.p(terr.L, -0.1), terr.n, TERR + 1.05, TERR + 0.3)
for u, v in ((66.3, -44.6), (70.2, -44.2)): s.lathe('concrete', u, v, [(1.45, TERR), (1.5, TERR + 0.95), (1.3, TERR + 0.95), (1.3, TERR + 0.8)], 0xf0eeea, 18, cap=False); s.lathe('paint', u, v, [(1.32, TERR + 0.8), (0.0, TERR + 0.81)], 0x86cfd4, 18, cap=False); post(u, v, 1.3, 1.3, TERR + 1)
# solar panels, vents, the name along the roof's edge to Turu
for q in (box(3, -34, 26, -4), box(29.5, -34, 55, -4), box(59, -22.5, 71, -4)): panels(q.intersection(Polygon(P1).buffer(-1.5)), R1)
panels(Polygon(P2).buffer(-1.2), R2); panels(Polygon(P3).buffer(-1.5), R3)
for u in (31, 37, 43): s.box('metal', u, u + 1.6, -47, -45.4, 8.8, 10.0, 0xb9bec3, 'b')
s.box('metal', 50, 56, -49, -43, 8.8, 10.4, 0xa9aeb3, 'b')
letters(s, turu, turu.at(48.5, 0), 8.25, 'AURA VEEKESKUS', 1.25, 0xf2c84b, -0.55, 'paint', 0.24, HEAVY, back=0xb8963a, space=1.08)
w = width('AURA VEEKESKUS', 1.25, HEAVY); m = turu.at(48.5, 0)
for y in (8.2, 9.3): s.bar('paint', turu.P(m - w * 0.56, -0.68, y), turu.P(m + w * 0.56, -0.68, y), 0.07, 0.07, STEEL)
canopy(slant, W(86.0, -30.7) - 5.0, W(86.0, -30.7) + 5.0, 2.6, 5.15, 0.3, METAL, ties=4.6)
# on the lawn: two white round vent towers
for u, v, r, y in ((52.4, -54.6, 1.5, 9.3), (37, -54.3, 1.5, 5.2)):
    g_ = land(u, v); s.lathe('concrete', u, v, [(r, g_ - 0.4), (r, (g_ + y) / 2), (r, y - 0.5)], 0xf1f0ec, 18, cap=False); s.lathe('metal', u, v, [(r + 0.12, y - 0.5), (r + 0.12, y - 0.15), (0.0, y)], 0xdfe2e2, 18, cap=False); post(u, v, r * 0.88, r * 0.88, y); post(u, v, r * 0.88, r * 0.88, y, (0.7071, 0.7071))
print('laid', len(H.shops), 'shops')
H.hide = unary_union([H.poly.buffer(0.7, join_style=2), box(63, -51.8, 74, -36), box(-1.3, -48.9, 0.1, 0.9)]).buffer(0.01)
H.bright, H.small, H.dots = 0.46, 1, 1024
finish(power=1.3)
