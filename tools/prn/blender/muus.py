"""Pärnu Museum in the old granary on Aida street, its halls one drives into. Run: <venv python> tools/prn/blender/muus.py

Its outside stays the painted one (src/world/prn/places2.js). The way in is where the paved path on the slanted air photographs ends, in the north wall near its west end;
the second door is the one painted in the middle of the south wall. Inside are the four halls of the exhibition that opened in 2026, in their order and as photographs of the
opening show them (visitparnu.com and the museum's own): the story of our origins (black, old brick and field stones, boulders under a sky of stars), the tale of two cities
(red panels, the lit model of the fortress town), the birth of the nation state (blue arches and black), the summer capital (light blue, old posters, the bathing hut on
wheels). Guessed: where in the granary each hall lies, their measures and the entrance hall. Photographs of people there are not shown: their panels are soft fields of grey."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                 # noqa: E402,F403

PALE, BLACK_, RED, BLUE, SUMMER, BRICKS, FRAME, INK = 0xf0ece2, 0x34322f, 0xa5503a, 0x4c6f9e, 0xb9dbe2, 0xb58a70, 0x565d64, 0xf3ede0
OUT = [(0, 0), (49.3, 0), (49.3, -19.1), (0, -19.1)]
Y, LOW, TOP = 4.3, 7.75, 8.05                                          # (the floor, the lobby's ceiling, the halls')
begin('muus', (2930.8, 1865.8), (2881.6, 1868.8), OUT, Y, LOW, 7.0, 15.0, city='prn')
kept(); thick(0.45)
N, W, S, E = (front(*q, H.F) for q in ((25, 0), (49.3, -10), (25, -19.1), (0, -10))); i = kit('in'); over = roof_over(285, 2906, 1877)

main = gate('main door', N, N.at(39, 0), 3.0, 2.9, 'flat', far=3.4, wood=FRAME, trim=0x6a7178, wall=PALE, inwall=PALE, band=0.16)
yard = gate('yard door', S, S.at(24.65, -19.1), 2.8, 2.8, 'flat', far=2.2, wood=FRAME, trim=0x6a7178, wall=PALE, inwall=BLACK_, band=0.16)
# ---------------------------------------------------------------- four halls round a cross of walls, one drives through them in their order
MU, MV, NU = 19.8, -9.5, 14.2                                          # (the walls between: the first hall and the second, the south halls and the north ones, the third and the fourth)
LOB, ONE, TWO, THREE, FOUR = box(33.4, -18.65, 48.85, -0.45), box(MU + 0.2, -18.65, 33.0, MV - 0.2), box(0.45, -18.65, MU - 0.2, MV - 0.2), box(0.45, MV + 0.2, NU - 0.2, -0.45), box(NU + 0.2, MV + 0.2, 33.0, -0.45)
SILL = box(32.9, -18.65, 33.5, -0.45); hall(LOB.union(SILL), 'lit polished', 0xcfc8bb, WHITE, 1.5); spots(i, box(33.6, -18.4, 48.7, -0.6), 3.6, 1.7)
for p, col, up in ((ONE, 0x4b4744, 0x2c2a2a), (TWO, 0x8a5644, 0x4a3a34), (THREE, 0x8996a8, 0x2c2d31), (FOUR, 0xd3cfa3, SUMMER)): hall(p.buffer(0.21, join_style=2).intersection(H.inside).difference(SILL), 'lit concrete', lambda a, b, col=col: dim(col, 0.97 + 0.06 * rnd.random()), up, 1.5, cy=TOP)
under(over, 'the lobby', LOB, LOW); under(over, 'the halls', box(0.45, -18.65, 33.0, -0.45), TOP)
OPS = {id(l): [] for l in H.F}
def win(l, u, v, y): o = Op(l.at(u, v), 1.3, y, y + 1.75, 'flat'); OPS[id(l)].append(o); window(l, o, PALE, frame=0x8d8f8e, across=2, rows=0.9, out=False, inwall=PALE, din=0.3)
for u in (34.6, 43.4, 46.4): win(N, u, 0, 4.95)
for u in (35.4, 38.4, 41.4, 44.4, 47.2): win(S, u, -19.1, 5.4)
for v in (-3.4, -7.2, -11.8, -15.6): win(W, 49.3, v, 5.2)
def outer(l, ops, u0, v0, u1, v1, top, col, part='lit render'): a, b = sorted((l.at(u0, v0), l.at(u1, v1))); lining(l, OPS[id(l)] + ops, Y, top, col, part, s0=a, s1=b)
outer(N, [main], 33.4, 0, 48.85, 0, LOW, PALE); outer(S, [yard], 33.4, -19.1, 48.85, -19.1, LOW, PALE); outer(W, [], 49.3, -0.45, 49.3, -18.65, LOW, PALE)
outer(S, [yard], MU + 0.2, -19.1, 33.0, -19.1, TOP, BRICKS, 'lit brick'); outer(S, [], 0.45, -19.1, MU - 0.2, -19.1, TOP, BRICKS, 'lit brick'); outer(E, [], 0, -18.65, 0, MV - 0.2, TOP, BRICKS, 'lit brick')
outer(E, [], 0, MV + 0.2, 0, -0.45, TOP, BLUE); outer(N, [], 0.45, 0, NU - 0.2, 0, TOP, BLUE); outer(N, [], NU + 0.2, 0, 33.0, 0, TOP, 0xeee6d2)
lob = Line((33.4, -18.65), (33.4, -0.45), (1, 0)); door_ = lambda s, w=4.8: Op(s, w, Y, Y + 2.9, 'flat')
party(lob, 0.4, [door_(4.55), door_(14.0)], Y, ('lit render', PALE, LOW), ('lit render', BLACK_, TOP), jamb=0x55565a)
cut1 = Line((MU + 0.2, -18.65), (MU + 0.2, MV - 0.2), (1, 0)); party(cut1, 0.4, [Op(4.1, 5.2, Y, Y + 3.0, 0.8)], Y, ('lit brick', BRICKS, TOP), ('lit brick', BRICKS, TOP), jamb=0x9a7a66)
long_s = Line((33.0, MV - 0.2), (0.45, MV - 0.2), (0, -1)); IN3 = Op(33.0 - 6.9, 5.0, Y, Y + 3.0, 1.2); long_n = party(long_s, 0.4, [IN3], Y, ('lit brick', BRICKS, TOP), ('lit render', BLUE, TOP), jamb=BLUE)
long_n.sheet(i, 'lit render', long_n.at(NU + 0.2, MV), long_n.at(33.0, MV), Y, TOP, 0xeee6d2, 0.02)
last = Line((NU + 0.2, MV + 0.2), (NU + 0.2, -0.45), (1, 0)); last3 = party(last, 0.4, [Op(4.45, 5.0, Y, Y + 3.0, 0.9)], Y, ('lit render', 0xeee6d2, TOP), ('lit render', BLUE, TOP), jamb=BLUE)
solid(6.9)
inn = lambda l, o=0.45: Line(l.p(0, -o), l.p(l.L, -o), (-l.n[0], -l.n[1])); n_, s_, e_, w_ = inn(N), inn(S), inn(E), inn(W)
def slab(l, a, b, y0, y1, col, o=0.12, part='lit render'): l.block(i, part, a, b, 0.0, o, y0, y1, col, 'i'); return o + 0.012
def title(l, s, y, t, h, col=INK, o=0.13): letters(i, l, s - width(t, h) / 2, y, t, h, col, o, 'lit render')
def at(l, u, v): return l.at(u, v)

# ---------------------------------------------------------------- 1: the story of our origins
for l, a, b, ops in ((s_, at(s_, 33, -19), at(s_, MU, -19), [Op(at(s_, 24.65, -19), 3.0, Y, Y + 3, 'flat')]), (cut1, 0, cut1.L, [Op(4.1, 5.2, Y, Y + 3.0, 0.8)]), (long_s, 0.0, 13.0, [])): q = Line(l.p(min(a, b)), l.p(max(a, b)), l.n); m = min(a, b); rubble(i, q, Y, TOP, ops=[Op(o.s - m, o.w, o.y0, o.y1, 'flat') for o in ops])
SKY = [0x2a1d3f, 0x4b2a68, 0x8a3f8c, 0xd0609a, 0xf0a07a, 0xffe0b0]
def galaxy(a, b):
    d = math.hypot((a * 0.45 - 27.3) / 3.6, (b * 0.45 + 13.6) / 2.5); t = max(0.0, 1 - d) * 5 * (0.75 + 0.25 * math.sin(a * 1.1 + 2 * math.sin(b * 0.7))) + 0.5 * rnd.random(); j = min(4, int(t)); return dim(mixed(SKY[j], SKY[j + 1], t - j), 0.9)
tiles(i, 'lamp', Polygon([(27.3 + 3.9 * math.cos(t) * (1 + 0.12 * math.sin(3 * t)), -13.6 + 2.7 * math.sin(t) * (1 + 0.1 * math.cos(2 * t))) for t in np.arange(0, 6.2, 0.314)]), TOP - 0.03, 0.45, galaxy, -1, lit=True)
for u in (25.5, 27.3, 29.1): lamp(u, -13.6, TOP - 0.4, 2.2)
def case_in(l, s, y, w, h, back_=0x26282a, things=(0xe3d6b8, 0xc9b48c, 0xf0e8d4)):
    """A lit hollow in the wall with small finds in rows."""
    l.block(i, 'lit render', s - w / 2 - 0.08, s + w / 2 + 0.08, 0.0, 0.06, y - 0.08, y + h + 0.08, INKY, 'i'); l.sheet(i, 'lit render', s - w / 2, s + w / 2, y, y + h, back_, 0.07); n, m = int(w / 0.17), int(h / 0.2)
    for a in range(n):
        for b in range(m): x, z, q = s - w / 2 + (a + 0.5) * w / n, y + (b + 0.5) * h / m, 0.045 + 0.02 * rnd.random(); i.face('lit render', [l.P(x - q * 0.6, 0.08, z), l.P(x, 0.08, z - q * 1.4), l.P(x + q * 0.6, 0.08, z), l.P(x, 0.08, z + q)], rnd.choice(things), l.N)
    lamp(*l.p(s, 0.4), y + h, 0.9)
for u in (22.0, 28.2, 31.2): case_in(long_s, at(long_s, u, MV), Y + 1.1, 1.3, 1.5)
boulder(i, 29.3, -17.3, 0.85, 0.95, 0xa5705a); boulder(i, 31.1, -17.5, 0.75, 0.75, 0xb07f66)
case(i, 25.1, -10.75, (1, 0), 2.6, 0.8, INKY); case(i, 21.4, -17.8, (1, 0), 1.6, 0.7, INKY)
bl = Line((33.0, -10.0), (33.0, -11.5), (-1, 0)); title(bl, 0.75, Y + 3.0, 'MEIE LOO', 0.24, o=0.03); title(bl, 0.75, Y + 2.65, 'LÄTE', 0.24, o=0.03); words(i, bl, 0.2, Y + 2.35, 1.1, 14)
br = Line((33.0, -16.6), (33.0, -18.5), (-1, 0)); br.sheet(i, 'lamp', 0.35, 1.55, Y + 0.7, Y + 2.7, 0x31537c, 0.03, True); br.sheet(i, 'lamp', 0.35, 1.55, Y + 0.7, Y + 1.15, 0x86b0cc, 0.035, True); i.face('lamp', [br.P(0.95 + 0.2 * math.cos(t), 0.04, Y + 2.2 + 0.2 * math.sin(t)) for t in np.arange(0, 6.2, 0.7)], 0xe9f1f4, br.N, True); [i.face('lit render', [br.P(x - 0.1, 0.04, Y + 1.1), br.P(x + 0.1, 0.04, Y + 1.1), br.P(x, 0.04, Y + 1.1 + h)], 0x14202c, br.N) for x, h in ((0.45, 0.9), (0.6, 0.6), (1.32, 1.1), (1.46, 0.75))]; lamp(32.3, -17.55, Y + 1.7, 1.2)
track(i, (21.5, -11.4), (32.0, -11.4), TOP - 0.25, 6, 1.7); track(i, (21.5, -16.9), (32.0, -16.9), TOP - 0.25, 6, 1.7)

# ---------------------------------------------------------------- 2: the tale of two cities
for l, m0, m1, ops in ((s_, at(s_, MU, -19), at(s_, 0.45, -19), []), (e_, at(e_, 0, -18.65), at(e_, 0, MV - 0.2), []), (long_s, 13.2, long_s.L, [IN3])): q = Line(l.p(min(m0, m1)), l.p(max(m0, m1)), l.n); rubble(i, q, Y, TOP, ops=[Op(o.s - min(m0, m1), o.w, o.y0, o.y1, 'flat') for o in ops], n=int(q.L * 2.2))
def redwall(l, a, b, text, y1=TOP - 0.35, plan=True):
    o = slab(l, a, b, Y, y1, RED); title(l, (a + b) / 2, y1 - 0.62, text, 0.34, o=o + 0.01); m = a + 0.25
    while m < b - 1.0: words(i, l, m, y1 - 0.95, 0.8, 11, 0xe7cdbd, o); m += 1.15
    for x in np.arange(a + 0.75, b - 0.4, 1.7): l.block(i, 'lit render', x - 0.42, x + 0.42, o, o + 0.05, Y + 0.95, Y + 1.65, INKY, 'i'); l.sheet(i, 'lamp', x - 0.36, x + 0.36, Y + 1.0, Y + 1.6, 0xd9a24e, o + 0.055, True)
    lamp(*l.p((a + b) / 2, 0.9), Y + 2.2, 1.6)
a, b = sorted((at(s_, 18.6, -19), at(s_, 12.8, -19))); redwall(s_, a, b, 'SADAMALINN PÄRNU')
a, b = sorted((at(s_, 10.9, -19), at(s_, 7.0, -19))); redwall(s_, a, b, 'KINDLUSLINN')
a, b = sorted((at(e_, 0, -11.0), at(e_, 0, -14.2))); redwall(e_, a, b, 'VANA-PÄRNU')
a, b = sorted((at(long_s, 18.9, MV), at(long_s, 11.6, MV))); o = slab(long_s, a, b, Y, TOP - 0.2, 0x8b8d90); title(long_s, b - 1.9, TOP - 0.75, 'PÄRNU', 0.36, o=o); title(long_s, b - 1.9, TOP - 1.1, 'ja tema linnaosad', 0.2, o=o)
MAP = Polygon([(0.0, 0.7), (1.2, 1.3), (2.6, 1.15), (3.8, 1.9), (4.6, 2.7), (5.2, 2.6), (5.0, 1.7), (6.2, 1.2), (6.9, 0.5), (5.4, 0.35), (3.6, 0.2), (1.6, 0.25)]); RIVER = LineString([(0.2, 1.15), (1.6, 0.85), (2.8, 0.95), (4.0, 1.35), (5.0, 1.15), (6.6, 0.8)]).buffer(0.09)
sheet(i, 'lit render', Line(long_s.p(a, 0), long_s.p(b, 0), long_s.n), affinity.translate(affinity.scale(MAP.difference(RIVER), 0.95, 0.82, origin=(0, 0)), 0.15, Y + 0.6), RED, o + 0.004, size=2)
for x in np.arange(a + 0.6, b - 0.3, 0.75): long_s.sheet(i, 'lit render', x, x + 0.02, Y + 0.95, Y + 1.7 + 0.4 * rnd.random(), 0xe7cdbd, o + 0.01)
for x, y, c in ((a + 1.3, Y + 2.35, 0xb9ab92), (a + 3.6, Y + 0.35, 0xb9ab92), (b - 0.75, Y + 1.5, 0xe6b83f), (b - 1.0, Y + 0.3, 0xe6b83f)): long_s.block(i, 'lit render', x - 0.42, x + 0.42, o, o + 0.05, y, y + 0.62, INKY, 'i'); long_s.sheet(i, 'lamp' if c == 0xe6b83f else 'lit render', x - 0.36, x + 0.36, y + 0.06, y + 0.56, c, o + 0.055, c == 0xe6b83f)
def fortress(u, v, r, h=0.82):
    """The round table with the town of the seventeenth century on it: a star of ramparts, its ditch, red roofs."""
    f = Y; i.lathe('lit render', u, v, [(r * 0.82, f), (r * 0.86, f + h * 0.55), (r, f + h - 0.06), (r, f + h + 0.1), (r - 0.12, f + h + 0.1), (r - 0.12, f + h)], 0x6f6a64, 28, cap=False); z = f + h + 0.01
    disc_ = Point(u, v).buffer(r - 0.12, 7); star = lambda q, k_: Polygon([(u + r * q * (1.0 if j % 2 == 0 else k_) * math.cos(j * math.pi / 7 + 0.2), v + r * q * (1.0 if j % 2 == 0 else k_) * math.sin(j * math.pi / 7 + 0.2)) for j in range(14)]); A, B, C = star(0.8, 0.68), star(0.7, 0.58), star(0.62, 0.5)
    tiles(i, 'lit render', disc_.difference(A), z, 1.2, lambda a, b: mixed(0x7d9255, 0x91a066, rnd.random()), 1); tiles(i, 'lit render', A.difference(B), z, 1.5, 0x47645c, 1); tiles(i, 'lit render', B.difference(C), z + 0.07, 1.5, 0x9aa66a, 1); tiles(i, 'lit render', C, z + 0.02, 1.5, 0xc9b58c, 1)
    for l in sides([tuple(p) for p in orient(B).exterior.coords[:-1]]): l.sheet(i, 'lit render', 0, l.L, z, z + 0.07, 0xa9946c)
    for a in np.arange(-0.5, 0.51, 0.115):
        for b in np.arange(-0.5, 0.51, 0.085):
            x, y = u + r * a, v + r * b
            if not C.buffer(-0.1).contains(Point(x, y)) or rnd.random() < 0.12: continue
            p, q, t = 0.085, 0.05, 0.07 + 0.05 * rnd.random(); c = mixed(0xc4553a, 0xe08355, rnd.random()); i.box('lit render', x - p, x + p, y - q, y + q, z, z + t, 0xeadfc6, 'tb')
            for e in (-1, 1): i.face('lit render', [(x - p, y + e * q * 1.2, z + t), (x + p, y + e * q * 1.2, z + t), (x + p, y, z + t + 0.07), (x - p, y, z + t + 0.07)], c, (0, e, 1))
    for x, y in ((u + 0.1 * r, v - 0.08 * r), (u - 0.22 * r, v + 0.14 * r)): i.lathe('lit render', x, y, [(0.06, z), (0.06, z + 0.24), (0.0, z + 0.5)], 0xe9e0cd, 5, cap=False)
    for j in range(3): t = 2.1 * j; lamp(u + 0.5 * math.cos(t), v + 0.5 * math.sin(t), z + 0.75, 1.6)
    post(u, v, r * 0.88, r * 0.88, f + 1.4)
fortress(3.7, -15.2, 2.35)
for u, v in ((12.0, -10.6), (17.6, -17.6)): column(i, u, v, 0.24, SMOKE, y1=TOP)
for u, w in ((16.2, 1.0), (14.0, 1.0)): case(i, u, -10.5, (1, 0), 1.7, 0.6, INKY)
track(i, (1.5, -11.6), (18.5, -11.6), TOP - 0.25, 8, 1.7); track(i, (1.5, -17.0), (18.5, -17.0), TOP - 0.25, 8, 1.7)

# ---------------------------------------------------------------- 3: the birth of the nation state
for l, a, b, t in ((last3, 0.05, 1.6, ('RAHVUS-', 'RIIGI', 'SÜND')), (last3, 6.95, last3.L - 0.05, ('MAALT', 'LINNA'))):
    a, b = max(a, 0.05), min(b, l.L - 0.05); o = slab(l, a, b, Y, TOP, BLACK_, 0.1); [title(l, (a + b) / 2, Y + 3.05 - 0.36 * j, q, 0.27, o=o + 0.01) for j, q in enumerate(t)]; words(i, l, a + 0.2, Y + 1.85, b - a - 0.4, 14, o=o)
i.lathe('lit render', 2.6, -6.6, [(0.8, Y), (0.8, Y + 0.12)], INKY, 20, cap=False); i.lathe('lamp', 2.6, -6.6, [(0.76, Y + 0.12), (0.76, Y + 2.5)], 0xf4dfae, 20, cap=False); i.lathe('lit render', 2.6, -6.6, [(0.82, Y + 2.5), (0.82, TOP)], INKY, 20, cap=False); post(2.6, -6.6, 0.75, 0.75, TOP)
for j in range(5):                                                     # (sepia sheets round the lit column: roofs and masts)
    t = j * 2 * math.pi / 5; l = Line((2.6 + 0.79 * math.cos(t - 0.32), -6.6 + 0.79 * math.sin(t - 0.32)), (2.6 + 0.79 * math.cos(t + 0.32), -6.6 + 0.79 * math.sin(t + 0.32)), (math.cos(t), math.sin(t))); l.sheet(i, 'lamp', 0.03, l.L - 0.03, Y + 0.45, Y + 2.2, 0xd9b27c, 0.0, True)
    for x in (0.1, 0.28): i.face('lamp', [l.P(x - 0.07, 0.01, Y + 0.45), l.P(x + 0.1, 0.01, Y + 0.45), l.P(x + 0.1, 0.01, Y + 1.0 + 0.4 * rnd.random()), l.P(x + 0.015, 0.01, Y + 1.5), l.P(x - 0.07, 0.01, Y + 1.0 + 0.3 * rnd.random())], 0x7a4a2c, l.N, True)
for j in range(6): t = j * 1.05; lamp(2.6 + 1.2 * math.cos(t), -6.6 + 1.2 * math.sin(t), Y + 1.4, 0.7)
a, b = sorted((at(n_, 1.0, 0), at(n_, 8.2, 0))); o = slab(n_, a, b, Y, TOP - 0.2, 0x26262a, 0.1); m = 6
for r in range(2):                                                     # (the wall of black panels: a soft grey field, a line of gold, small print)
    for j in range(m):
        x, w, y = a + 0.12 + (b - a - 0.24) * j / m, (b - a - 0.24) / m - 0.06, Y + 0.25 + 1.62 * r; n_.sheet(i, 'lit render', x, x + w, y, y + 1.54, 0x1f1f22, o)
        i.face('lit render', [n_.P(x + w * 0.55 + 0.27 * math.cos(t), o + 0.01, y + 0.92 + 0.4 * math.sin(t)) for t in np.arange(0, 6.2, 0.63)], mixed(0x8f8f92, 0xb9b6b2, rnd.random()), n_.N); n_.sheet(i, 'lit render', x + 0.08, x + w * 0.7, y + 0.33, y + 0.42, 0xcfae62, o + 0.015); words(i, n_, x + 0.08, y + 0.27, w * 0.7, 4, 0x9a9a9c, o)
a, b = sorted((at(n_, 9.0, 0), at(n_, 13.6, 0))); o = slab(n_, a, b, Y + 0.15, TOP - 0.3, 0xc3a5c4, 0.06)
for j in range(9): x, w, h = a + 0.1 + j * 0.5, 0.52, 0.5 + 0.5 * rnd.random(); c = mixed(0x8d6f96, 0xa98bb0, rnd.random()); i.face('lit render', [n_.P(x, o, Y + 1.5), n_.P(x + w, o, Y + 1.5), n_.P(x + w, o, Y + 1.5 + h), n_.P(x + w / 2, o, Y + 1.9 + h), n_.P(x, o, Y + 1.5 + h)], c, n_.N)
def pram(u, v, col=0x2d2b2e):
    for e in (-1, 1): [wheel(i, (u + d, v + e * 0.3, Y + r), r, (1, 0), 0x6f665c, 10, 5, 0.025) for d, r in ((-0.42, 0.27), (0.42, 0.33))]
    P = [(-0.6, 0.98), (-0.5, 0.55), (0.45, 0.55), (0.62, 0.98)]
    for e in (-1, 1): i.face('lit render', [(u + a, v + e * 0.27, Y + h) for a, h in P], col, (0, e, 0))
    for (a, h), (c, g) in zip(P, P[1:]): i.face('lit render', [(u + a, v - 0.27, Y + h), (u + a, v + 0.27, Y + h), (u + c, v + 0.27, Y + g), (u + c, v - 0.27, Y + g)], dim(col, 0.8), ((a + c) * 0.5, 0, -1 if h == g else 0.2))
    Q = [(0.62, 0.98), (0.72, 1.35), (0.45, 1.62), (0.05, 1.58)]
    for (a, h), (c, g) in zip(Q, Q[1:]): i.face('lit render', [(u + a, v - 0.28, Y + h), (u + a, v + 0.28, Y + h), (u + c, v + 0.28, Y + g), (u + c, v - 0.28, Y + g)], dim(col, 1.2), (g - h + 0.2, 0, 0.5))
    for e in (-1, 1): i.face('lit render', [(u + a, v + e * 0.28, Y + h) for a, h in Q], col, (0, e, 0)); i.bar('lit render', (u - 0.55, v + e * 0.25, Y + 0.95), (u - 1.0, v + e * 0.25, Y + 1.15), 0.025, 0.025, BRASS, 'az')
def handcart(u, v, col=0xa58a62):
    for e in (-1, 1): [wheel(i, (u + d, v + e * 0.42, Y + r), r, (1, 0), 0x8a7350, 10, 6, 0.04) for d, r in ((-0.55, 0.3), (0.5, 0.36))]; i.bar('lit wood', (u - 0.95, v + e * 0.36, Y + 0.95), (u + 0.95, v + e * 0.36, Y + 0.95), 0.05, 0.05, col, 'az'); [i.bar('lit wood', (u - 0.8 + 0.16 * j, v + e * 0.24, Y + 0.56), (u - 0.88 + 0.177 * j, v + e * 0.36, Y + 0.93), 0.03, 0.03, col, 'az') for j in range(11)]
    i.box('lit boards', u - 0.85, u + 0.85, v - 0.27, v + 0.27, Y + 0.5, Y + 0.57, col); i.bar('lit wood', (u - 0.85, v, Y + 0.53), (u - 1.9, v, Y + 0.12), 0.05, 0.05, col, 'az')
i.box('lit render', 9.0, 13.7, -2.0, -0.5, Y, Y + 0.14, 0xa58ea2, 'b'); Y += 0.14; pram(10.4, -1.25); handcart(12.6, -1.25); Y -= 0.14; post(11.35, -1.25, 2.3, 0.75, Y + 1.5)
for j, v in enumerate((-2.2, -4.2)): easel(i, 0.95, v, (0, 1), 1.3, 2.0, BLACK_, 0x8d99ab)
track(i, (1.4, -2.4), (13.0, -2.4), TOP - 0.25, 7, 1.5); track(i, (1.4, -7.6), (13.0, -7.6), TOP - 0.25, 6, 1.5)

# ---------------------------------------------------------------- 4: the summer capital
POSTERS = (0xd9c48c, 0x9fc3c0, 0xd99a7c, 0xe8dcc0, 0x7f9aa8, 0xb7a58c, 0xc9b9a0)
def collage(l, a, b, text, tint):
    title(l, (a + b) / 2, Y + 3.15, text, 0.36, tint, 0.03)
    for y, h, w in ((Y + 0.35, 0.75, 0.6), (Y + 1.25, 0.95, 0.75), (Y + 2.32, 0.6, 0.85)): pictures(i, l, a, b, y, h, w, 0.12, POSTERS, 0xe3dac4, 0.0, 0xf4eedf, 0.1)
a, b = sorted((at(n_, 14.6, 0), at(n_, 23.4, 0))); collage(n_, a, b, 'SUURSUGUNE SUPELLINN', 0x4f97a3)
a, b = sorted((at(n_, 23.8, 0), at(n_, 32.8, 0))); collage(n_, a, b, 'KUURORT 1838', 0xc4705a)
a, b = sorted((at(long_n, 17.5, MV), at(long_n, 24.0, MV))); collage(long_n, a, b, 'RANNARÕÕMUD', 0xc4705a)
def cabin(u, v, col=0xb29a76):
    a, b, c, d = u - 1.05, u + 1.05, v - 0.95, v + 0.95; y = Y + 0.75
    for l in sides([(a, c), (b, c), (b, d), (a, d)]): m = 7; [l.block(i, 'lit boards', l.L * j / m + 0.01, l.L * (j + 1) / m - 0.01, -0.04, 0.0, y, y + 2.0, dim(col, 0.86 + 0.24 * rnd.random()), 'itb') for j in range(m)]
    for e in (-1, 1): i.face('lit boards', [(a - 0.15, v, y + 2.6), (b + 0.15, v, y + 2.6), (b + 0.15, v + e * 1.15, y + 1.9), (a - 0.15, v + e * 1.15, y + 1.9)], dim(col, 0.75), (0, e * 0.6, 1)); [i.face('lit render', [(q, v - 0.95, y + 2.0), (q, v + 0.95, y + 2.0), (q, v, y + 2.56)], dim(col, 0.95), (1 if q > u else -1, 0, 0)) for q in (a, b)]
    l = Line((u - 0.4, d), (u + 0.4, d), (0, 1)); l.block(i, 'lit boards', 0, 0.8, 0.0, 0.05, y, y + 1.8, dim(col, 1.12), 'ib'); l.sheet(i, 'lit render', 0.22, 0.58, y + 1.15, y + 1.55, 0x6d3a30, 0.055)
    for j in range(3): i.box('lit boards', u - 0.5, u + 0.5, d + 0.05 + 0.3 * j, d + 0.32 + 0.3 * j, y - 0.22 * (j + 1), y - 0.22 * (j + 1) + 0.05, dim(col, 0.9))
    for p in (a + 0.4, b - 0.4): [wheel(i, (p, v + e * 1.05, Y + 0.5), 0.5, (1, 0), 0x6a4c39, 12, 7, 0.06) for e in (-1, 1)]
    i.box('lit boards', a, b, c, d, y - 0.12, y, dim(col, 0.7)); post(u, v, 1.15, 1.3, Y + 3)
cabin(30.9, -7.6)
u, v = 27.4, -7.8; i.lathe('lit render', u, v, [(0.62, Y), (0.62, Y + 0.3), (0.55, Y + 0.32), (0.55, Y + 2.35), (0.78, Y + 2.4), (0.72, Y + 2.62), (0.35, Y + 3.0), (0.12, Y + 3.2), (0.0, Y + 3.45)], 0x8f8672, 16, cap=False); post(u, v, 0.6, 0.6, Y + 3)   # (the advertising column)
for r, y in ((0, Y + 0.45), (1, Y + 1.4)):
    for j in range(7): t0, t1 = (j + 0.06) * 2 * math.pi / 7, (j + 0.94) * 2 * math.pi / 7; q = lambda t, y: (u + 0.57 * math.cos(t), v + 0.57 * math.sin(t), y); m = (t0 + t1) / 2; [i.face('lit render', [q(a, y), q(b, y), q(b, y + 0.85), q(a, y + 0.85)], c, (math.cos(m), math.sin(m), 0)) for c in (rnd.choice(POSTERS),) for a, b in ((t0, m), (m, t1))]
u, v = 24.9, -8.2; i.lathe('lit render', u, v, [(0.5, Y), (0.5, Y + 0.9)], 0xb9b7b2, 18, cap=False); i.lathe('lit render', u, v, [(0.5, Y + 0.9), (0.5, Y + 1.25)], 0x8f9698, 18, cap=False); i.lathe('lit render', u, v, [(0.5, Y + 1.25), (0.5, TOP)], 0xd5d5d2, 18, cap=False); post(u, v, 0.5, 0.5, TOP)      # (the round column with sand, sea and sky in grey)
def arc_(u, v, r0, r1, a0, a1, h, col, top, n=10):
    """A curved white bench with a sheet of water in its top."""
    q = lambda t, r, y: (u + r * math.cos(t), v + r * math.sin(t), y)
    for j in range(n):
        a, b = a0 + (a1 - a0) * j / n, a0 + (a1 - a0) * (j + 1) / n; m = (a + b) / 2
        for r, e in ((r1, 1), (r0, -1)): i.face('lit render', [q(a, r, Y), q(b, r, Y), q(b, r, Y + h), q(a, r, Y + h)], col, (e * math.cos(m), e * math.sin(m), 0))
        i.face('lit render', [q(a, r0, Y + h), q(b, r0, Y + h), q(b, r1, Y + h), q(a, r1, Y + h)], col, (0, 0, 1)); d = 0.14; i.face('lit render', [q(a, r0 + d, Y + h + 0.012), q(b, r0 + d, Y + h + 0.012), q(b, r1 - d, Y + h + 0.012), q(a, r1 - d, Y + h + 0.012)], top, (0, 0, 1))
    for t in (a0, a1): i.face('lit render', [q(t, r0, Y), q(t, r1, Y), q(t, r1, Y + h), q(t, r0, Y + h)], col, (math.sin(t) * (1 if t == a0 else -1), -math.cos(t) * (1 if t == a0 else -1), 0))
arc_(20.6, -9.3, 1.0, 2.1, 0.0, math.pi, 0.62, WHITE, 0x5fb4b8); post(20.6, -8.2, 2.1, 1.05, Y + 0.9); easel(i, 20.6, -8.95, (1, 0), 0.9, 1.2, WHITE, 0x8fc3dc)
def deck(u, v, col):
    for e, j in ((e, j) for e in (1, -1) for j in range(5)): p, q = j / 5, (j + 1) / 5; f = lambda t: (v + 0.6 - 1.2 * t, Y + 0.32 + 0.75 * t * t); i.face('lit render', [(u - 0.3, *f(p)), (u + 0.3, *f(p)), (u + 0.3, *f(q)), (u - 0.3, *f(q))], col if j % 2 else 0xf5efe4, (0, 0.5 * e, e)) if e > 0 else i.face('lit render', [(u - 0.3, *f(p)), (u + 0.3, *f(p)), (u + 0.3, *f(q)), (u - 0.3, *f(q))], dim(col, 0.8), (0, -0.5, -1))
    for e in (-0.33, 0.33): i.bar('lit wood', (u + e, v + 0.6, Y + 0.3), (u + e, v - 0.65, Y + 1.1), 0.04, 0.05, WOOD, 'az'); i.bar('lit wood', (u + e, v + 0.3, Y + 0.6), (u + e, v - 0.5, Y), 0.04, 0.05, WOOD, 'az')
tiles(i, 'lit render', box(16.6, -2.0, 21.4, -0.55), Y + 0.03, 1.2, 0xe3cf9f, 1)
for j, c in enumerate((0xd98f86, 0x86aeb6, 0xe2bd7f)): deck(17.4 + j * 1.4, -1.2, c)
post(19.0, -1.25, 2.4, 0.75, Y + 1.0)
a, b = sorted((at(n_, 26.0, 0), at(n_, 31.8, 0))); n_.block(i, 'lit render', a, b, 0.0, 0.55, Y, Y + 0.85, 0xf3efe6, 'ib'); n_.sheet(i, 'lit render', a + 0.1, b - 0.1, Y + 0.3, Y + 0.7, 0xdcc190, 0.555); post(28.9, -0.75, 2.9, 0.3, Y + 1.0)
track(i, (15.4, -2.6), (32.2, -2.6), TOP - 0.2, 9, 1.8, WHITE); track(i, (15.4, -7.0), (32.2, -7.0), TOP - 0.2, 9, 1.8, WHITE)

# ---------------------------------------------------------------- the entrance hall: the desk, the museum's shop, coffee; "Pärnu's story begins here"
dk = Line((47.9, -3.0), (47.9, -9.4), (-1, 0)); counter(i, dk, 0, 6.4, 0x7fa5a3, WHITE, -0.4, 0.45, 1.05, 'lit boards', solid=True)
letters(i, w_, at(w_, 49, -6.2) - width('PÄRNU MUUSEUM', 0.42) / 2, 7.1, 'PÄRNU MUUSEUM', 0.42, 0x4f6470, 0.03, 'lit render')
slab(lob, 2.0, 7.1, Y + 2.95, LOW - 0.05, 0x55585c, 0.08); title(lob, 4.55, Y + 3.07, 'PÄRNU LUGU ALGAB SIIT', 0.26, o=0.1)
for a in range(20):                                                    # (the white wall of dots that grow towards the way in)
    for b in range(11):
        s, y = 7.35 + 0.2 * a, Y + 0.35 + 0.28 * b + 0.14 * (a % 2); r = 0.105 * max(0.0, 1 - a / 21) * (0.75 + 0.25 * math.sin(b * 0.7))
        if r > 0.012: i.face('lit render', [lob.P(s + r * math.cos(t), 0.012, y + r * math.sin(t)) for t in np.arange(0, 6.2, 1.047)], 0x3b3d40, lob.N)
sl = Line((34.2, -18.2), (42.6, -18.2), (0, 1)); shelf(i, sl, 0, 3.2, 'books', 0.45, 4); shelf(i, sl, 4.6, 8.0, 'books', 0.45, 4)
for u, v in ((45.6, -16.6), (46.6, -13.4), (43.4, -14.6)): cafe(i, u, v, 0xc98f74, 3)
for u, v in ((34.5, -1.4), (48.0, -1.3), (48.1, -11.6)): plant(i, u, v, 1.7)
shine(LOB.bounds, LOW, k=0.8, blur=3)
for p in (ONE, TWO, THREE, FOUR): shine(p.bounds, TOP, k=0.7, blur=3)      # (poured floors, smooth and polished: on the photographs every case and lamp stands in them)
H.bright, H.open = 0.5, True      # (the low evening sun comes in at the windows)
finish(power=1.25)
