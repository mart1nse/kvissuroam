"""Inside Helsinki's Central Station (Eliel Saarinen, 1919), open to drive through (27 Dec 2026, Martin: "find 5-10 places/buildkings/landmarks in every city ...
and make them possible to drive into ... train station in helsinki"): halls.py and naves.py; its outside is station.py, whose doors stand open at the same places.

What is known: the five doors under the great window on Kaivokatu; the hall behind them with its golden vault, the wide arches to both sides (the burger bar in the
east, the old ticket hall in the west), the round chandeliers, the stairs down to the metro; a way at its back into the concourse across the whole house, with a hall at
each end (the arch to Elielinaukio in the west, the porch to Rautatientori in the east) and the doors to the platforms. From photographs and plans in words; what is
guessed: the depth of the rooms between the measured walls, which shops stand where, the slope down to the eastern porch (steps in life), the way out of the ticket hall.
u: east along Kaivokatu's front from the middle of the great door; v: south, 0 at the front, the house at minus.
Run: /tmp/bv/bin/python tools/hel/blender/in_station.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

GOLDEN, CREAM, OLIVE, BROWN, STONE, TERR, BRICK = 0xe2bd76, 0xf0e4c8, 0x3f4b41, 0x5b3f2c, 0xb7b1a8, 0xa79a8c, 0x8a5a48
OUT = [(-10, 0), (10, 0), (10, -30), (32.7, -30), (32.7, -38.3), (52.8, -38.3), (52.8, -55.3), (32.7, -55.3), (32.7, -53), (-36, -53), (-36, -52.7), (-59.65, -52.7), (-59.65, -35.3), (-44.5, -35.3), (-44.5, -12.2), (-10, -12.2)]
begin('station', (-214.1, 9793.3), (-204.1, 9793.3), OUT, 4.25, 13.3, 7.2, 15.5, city='hel'); F0 = H.floor
SOUTH, WEST, EAST = front(0, 0), front(-59.65, -44), front(52.8, -46)
north = min((l for l in H.G if abs(l.a[1] + 53) < 0.1 and l.L > 50), key=lambda l: l.L)
for i, (u, w) in enumerate(((-7.9, 3.0), (-4.0, 2.8), (0.0, 3.2), (4.0, 2.8), (7.9, 3.0))): door(f'Kaivokatu {i + 1}', (u, 0), w, 2.6, 7.2, line=SOUTH)
for i in range(5):
    with level(2.62, 13.3): door(f'Rautatientori {i + 1}', (52.8, -40.2 - 3.3 * i), 2.75, 3.4, 11.8, line=EAST)
door('Elielinaukio', (-59.65, -44.0), 4.6, 2.6, 6.8, line=WEST)
for n, u in (('platforms 5 to 8', 0.1), ('platforms 9 to 11', -20.0)): door(n, (u, -53), 3.9, 2.6, 7.0, line=north)
k = kit('in')

# ---------------------------------------------------------------- the ways: floors and ceilings
grey = lambda i, j: dim(STONE, 0.94 + 0.05 * ((i * 7 + j * 3) % 3)); strips_ = lambda i, j: BRICK if i % 6 == 0 or j % 6 == 0 else grey(i, j)
HALL, BACK, OLD, LINK, WESTH, EASTH = box(-10, -29, 10, 0), box(-36, -53, 32.7, -30.6), box(-44.5, -26.8, -10, -12.2), box(-44.5, -35.3, -38.3, -26.8), box(-59.65, -52.7, -36, -35.3), box(32.7, -55.3, 52.8, -38.3)
hall(HALL, col=grey, ceil=None, size=1.5); hall(box(-3.4, -30.6, 3.4, -29), col=grey, cy=9.2); hall(BACK, col=strips_, ceil=0xe8dfca, size=1.1, csize=2.6, cy=13.3)
hall(OLD, col=lambda i, j: dim(0x55585c, 0.92 + 0.08 * ((i + j) % 2)), ceil=None, size=1.5); hall(box(-11.6, -24, -10, -15), col=grey, cy=11.9); hall(LINK, col=TERR, cy=9.0); hall(WESTH, col=lambda i, j: dim(TERR, 0.95 + 0.05 * ((i + j) % 2)), ceil=None, size=1.5)
down = lambda u, v: F0 + min(0.0, max(-1.63, (34.0 - u) * 0.1)); S0, S1 = 34.0, 50.3                          # (down to the square, which lies 1.6 m lower)
hall(box(S0, -55.3, S1, -38.3), col=grey, plane=lambda u, v: F0 + (34.0 - u) * 0.1, cy=12.6, size=1.4); hall(box(32.7, -55.3, S0, -38.3), col=grey, cy=12.6)
with level(2.62, 13.3): hall(box(S1, -55.3, 52.8, -38.3), col=grey, cy=12.6)


# ---------------------------------------------------------------- the great hall
def wainscot(l, s0, s1, h=2.3, col=OLIVE, o=0.0):
    inner(k, l, s0, s1, F0, F0 + h, 'lit slabs', col, 2.2, (1.2,), o + 0.05); l.block(k, 'lit render', s0, s1, o, o + 0.12, F0 + h, F0 + h + 0.12, dim(col, 1.3), 'iaz')
VY, VR = 13.6, 7.8
barrel(k, (0, -29), (0, -1.5), 10, VY, VR, lambda u, v, y: mixed(GOLDEN, CREAM, 0.25 + 0.35 * (y - VY) / VR), n=18, step=2.3)
bl = Line((0, -29), (0, -1.5), (1, 0))
for s in (3.2, 10.0, 17.5, 24.3): rib(k, bl, s, 1.1, 10, VY, VR, CREAM, 18, 0.35)
fr = Line((10, -1.5), (-10, -1.5), (0, -1)); W0 = arch(10, 11.4, 8.6, 13.0)                               # (the wall over the doors, its great window and the clock)
face(k, 'lit render', fr, sheet(0, 20, 7.4, VY).union(lune(0, 20, VY, VR)).difference(W0), 2.6, GOLDEN); band(k, fr, W0, 0.45, CREAM); window(k, fr, W0, 0.7, CREAM, bars=(12, 10), bar=0x4a3b2c, thick=0.12, glow=5.0)
fr.block(k, 'lit wood', 9.0, 11.0, -0.5, 0.12, 12.2, 14.2, BROWN, 'i'); dial(k, fr, 10, 13.2, 0.8, 0.16)
fr.block(k, 'lit wood', 0, 20, -0.3, 0.25, 7.2, 8.3, BROWN, 'iaz')                                            # (the oak screen with its doors, folded open)
for d in H.doors[:5]:
    a, b = 10 - d['line'].p(d['s'])[0] - d['w'] / 2, 10 - d['line'].p(d['s'])[0] + d['w'] / 2
    for s, e in ((a, -1), (b, 1)): fr.block(k, 'lit wood', s - 0.09, s + 0.09, -1.4, 0.2, F0, 7.2, BROWN, 'tb')
    m = Line(fr.p(a + 0.1, 0.2), fr.p(a + 0.1, 0.2 + d['w'] / 2 - 0.1), (-1, 0)); m2 = Line(fr.p(b - 0.1, 0.2), fr.p(b - 0.1, 0.2 + d['w'] / 2 - 0.1), (1, 0))
    for m in (m, m2):
        m.block(k, 'lit wood', 0, m.L, -0.07, 0, F0 + 0.05, F0 + 0.8, BROWN, 'b')
        for y in (F0 + 0.8, F0 + 1.6, F0 + 2.45): m.block(k, 'lit wood', 0, m.L, -0.07, 0, y, y + 0.09, BROWN, '')
        for i in range(4): s = (m.L - 0.08) * i / 3; m.block(k, 'lit wood', s, s + 0.08, -0.07, 0, F0 + 0.05, F0 + 2.5, BROWN, 'b')
        post(*m.p(m.L / 2, -0.03), m.L / 2, 0.08, F0 + 2.6, m.d)
piers = [-10] + [q for d in H.doors[:5] for q in (d['line'].p(d['s'])[0] - d['w'] / 2, d['line'].p(d['s'])[0] + d['w'] / 2)] + [10]
for a, b in sorted((min(p), max(p)) for p in zip(sorted(piers)[::2], sorted(piers)[1::2])):
    if b - a > 0.1: face(k, 'lit slabs', fr, sheet(10 - b, 10 - a, F0, 7.2), 1.5, OLIVE, 0.02); post((a + b) / 2, -0.75, (b - a) / 2, 0.75, 7.3)
for sg in (-1, 1):
    l = Line((sg * 10, -29), (sg * 10, -1.5), (-sg, 0)); A = arch(9.5, 9.0, F0, 7.4)                            # (each side: the wide arch, a ticket window in each pier)
    small = [arch(s, 1.5, 5.4, 6.9) for s in (2.4, 17.2, 20.6, 24.0)]
    face(k, 'lit render', l, sheet(0, 27.5, F0, VY).difference(unary_union([A, *small])), 2.4, GOLDEN); band(k, l, A, 0.5, CREAM); l.block(k, 'lit render', 0, 27.5, 0, 0.3, VY - 0.45, VY, CREAM, 'iaz')
    for w in small: reveal(k, l, w, 0, 0.3, OLIVE); face(k, 'lamp', l, w, 3, 0xe6b14e, -0.3, True); band(k, l, w, 0.16, OLIVE, open_foot=False); H.lamps.append((*l.p(w.centroid.x, 0.5), 6.4, 0.8))
    for a, b in ((0, 5.0), (14.0, 27.5)): wainscot(l, a, b, 1.1)
    reveal(k, l, A, 0, 1.6 if sg < 0 else 0.8, CREAM, foot=False)
    if sg > 0:                                                                                              # (the bronze screen of the burger bar and what is behind it)
        face(kit('near'), 'clear', l, A, 5, 0x5a6f74, -0.8); both(l.p(5), l.p(14), l.n, 12)
        for i in range(8): s = 5 + 9 * i / 7; l.block(k, 'lit metal', s - 0.06, s + 0.06, -0.9, -0.72, F0, 7.4 + 4.45 * math.sqrt(max(0, 1 - ((s - 9.5) / 4.5) ** 2)), 0x6b5432, 'tb')
        for y in (F0 + 3.0, 7.4, 9.2): l.block(k, 'lit metal', 5, 14, -0.9, -0.72, y, y + 0.14, 0x6b5432, 'az') if y < 8 else l.block(k, 'lit metal', 6.2, 12.8, -0.9, -0.72, y, y + 0.1, 0x6b5432, 'az')
        l.block(k, 'lit metal', 6.0, 13.0, -0.7, -0.55, F0 + 3.05, F0 + 3.95, 0x3d2f22, 'i'); letters(k, l, 9.5, F0 + 3.25, 'BURGER KING', 0.5, 0xffe3b0, -0.52, 'lamp', 0, HEAVY, True)
with level(F0, 9.5): Shop([(10.9, -15), (10.9, -24), (24, -24), (24, -15)], 'cafe', '', 0xb5653a, looks=('', 'wall', 'wall', 'wall'), floor=0x6e5a4a, wall=0xd9a870, lamp=1.3)
ba = Line((-10, -29), (10, -29), (0, 1)); D0, D1 = arch(10, 6.8, F0, 8.2, 1.0), arch(10, 9.0, 11.2, 13.4)               # (the back wall: the way to the trains, a clock and a window over it)
face(k, 'lit render', ba, sheet(0, 20, F0, VY).union(lune(0, 20, VY, VR)).difference(D0).difference(D1), 2.6, GOLDEN); band(k, ba, D0, 0.4, CREAM); window(k, ba, D1, 0.5, CREAM, bars=(8, 5), bar=0x4a3b2c, tone=(0xd8b070, 0xf0d8a0), glow=3.0)
reveal(k, ba, D0, 0, 1.6, CREAM, foot=False); ba.block(k, 'lit wood', 9.0, 11.0, 0.02, 0.2, 9.5, 11.0, BROWN, 'i'); dial(k, ba, 10, 10.25, 0.6, 0.25)
for a, b in ((0, 6.6), (13.4, 20)): wainscot(ba, a, b, 1.1)
for v in (-5.5, -11.5, -17.5, -23.5):                                                                      # (the chandeliers: a ring and two rows of glass trumpets)
    chandelier(k, 0, v, 9.4, 1.9, 19.8, 16, 0xb48a45, 1.8, 2)
    for i in range(14):
        a = 2 * math.pi * i / 14; p = (1.9 * math.cos(a), v + 1.9 * math.sin(a)); k.lathe('lamp', *p, [(0.05, 9.5), (0.09, 9.9), (0.22, 10.25)], 0xffe0a4, 6, cap=False)
# (the stairs down to the metro, between low oak walls, east of the middle)
well_ = box(4.2, -15.5, 8.4, -6.0); H.cuts.append(well_)
for i in range(18): z = F0 - 0.17 * (i + 1); k.box('lit slabs', 4.2, 8.4, -6.6 - 0.32 * i - 0.32, -6.6 - 0.32 * i, z - 0.2, z, dim(TERR, 0.9), 'wen')
k.face('lit slabs', [(4.2, -15.5, F0 - 3.2), (8.4, -15.5, F0 - 3.2), (8.4, -12.3, F0 - 3.2), (4.2, -12.3, F0 - 3.2)], TERR, (0, 0, 1)); sheet_ = lambda a, b, n: inner(k, Line(a, b, n), 0, math.dist(a, b), F0 - 3.2, F0 + 0.05, 'lit render', 0xd8cdb8, 2.0, ())
sheet_((4.2, -15.5), (4.2, -6.0), (1, 0)); sheet_((8.4, -15.5), (8.4, -6.0), (-1, 0)); sheet_((4.2, -15.5), (8.4, -15.5), (0, 1)); k.box('lamp', 5.0, 7.6, -15.46, -15.4, F0 - 1.6, F0 - 0.9, 0xf0a040, 'n', True); H.lamps.append((6.3, -13.5, F0 - 0.8, 2.0))
for a, b in (((4.1, -15.6), (4.1, -6.0)), ((8.5, -15.6), (8.5, -6.0)), ((4.1, -15.6), (8.5, -15.6))):
    l = Line(a, b, (1, 0) if a[0] == b[0] else (0, 1)); l.block(k, 'lit wood', 0, l.L, -0.12, 0.12, F0, F0 + 0.95, 0x8a5f3e, 'b'); l.block(k, 'lit wood', -0.05, l.L + 0.05, -0.18, 0.18, F0 + 0.95, F0 + 1.03, BROWN); post(*l.p(l.L / 2), l.L / 2, 0.18, F0 + 1.5, l.d)
both((4.2, -6.0), (8.4, -6.0), (0, 1), F0 + 1.5); k.box('lit metal', 4.2, 8.4, -6.03, -5.97, F0 + 0.9, F0 + 0.98, BRASS, 'we')
k.lathe('lit metal', 6.3, -5.2, [(0.2, F0), (0.05, F0 + 0.1), (0.05, F0 + 2.6)], BROWN, 6); k.box('lamp', 5.9, 6.7, -5.25, -5.15, F0 + 2.4, F0 + 3.2, 0xf08a30, '', True); post(6.3, -5.2, 0.2, 0.2, F0 + 3)
for v in (-17.0, -20.0, -23.0): bench(k, 6.6, v, (0, 1), 2.2, 0x7a5a3c, True)

# ---------------------------------------------------------------- the old ticket hall, a restaurant now
OY, OR = 8.6, 3.6; barrel(k, (-44.5, -19.5), (-11.6, -19.5), 7.3, OY, OR, CREAM, n=12, step=2.4); ol = Line((-44.5, -19.5), (-11.6, -19.5), (0, 1))
for i in range(6): s = 3.2 + 5.3 * i; rib(k, ol, s, 0.7, 7.3, OY, OR, 0xf6ecd4, 12, 0.3)
wn = Line((-44.5, -12.2), (-11.6, -12.2), (0, -1)); wins = [arch(5.85 + 5.3 * i, 2.9, 5.6, 8.0) for i in range(5)]; no = Line((-44.5, -26.8), (-11.6, -26.8), (0, 1))
big = lambda W_, l: l.difference(unary_union(W_)) if W_ else l
face(k, 'lit render', wn, big([w for w in wins], sheet(0, 32.9, F0, OY + 1.2)), 2.4, CREAM)
for w in wins: window(k, wn, w, 0.6, CREAM, bars=(4, 5), bar=0x4a3b2c, glow=1.6)
nich = [arch(5.85 + 5.3 * i, 2.9, 5.6, 8.0) for i in range(1, 5)]; pas = arch(3.1, 5.2, F0, 6.6, 1.6)
face(k, 'lit render', no, big([*nich, pas], sheet(0, 32.9, F0, OY + 1.2)), 2.4, CREAM); reveal(k, no, pas, 0, 0.6, CREAM, foot=False)
for w in nich: reveal(k, no, w, 0, 0.35, OLIVE); face(k, 'lit render', no, w, 2, lambda u, v, y: mixed(0x8a4a34, 0xd9a05a, min(1, (y - 5.6) / 4)), -0.35)
for i in range(6):
    s = 3.2 + 5.3 * i
    for l in (wn, no):
        if l is no and i == 0: continue
        pier(k, *l.p(s, 0.3), 0.42, 0.42, F0, OY, OLIVE, 'lit slabs', cap=dim(OLIVE, 1.25), size=1.7)
west_ = Line((-44.5, -26.8), (-44.5, -12.2), (1, 0)); WA = arch(7.3, 7.0, 6.2, 8.4)
face(k, 'lit render', west_, sheet(0, 14.6, F0, OY).union(lune(0, 14.6, OY, OR)).difference(WA), 2.4, CREAM); window(k, west_, WA, 0.6, CREAM, bars=(7, 6), bar=0x4a3b2c, glow=2.4); dial(k, west_, 7.3, 9.9, 0.55, -0.4)
ea = Line((-11.6, -26.8), (-11.6, -12.2), (-1, 0)); EA = arch(7.3, 9.0, F0, 7.4); face(k, 'lit render', ea, sheet(0, 14.6, F0, OY).union(lune(0, 14.6, OY, OR)).difference(EA), 2.4, CREAM); band(k, ea, EA, 0.4, 0xf6ecd4)
for a, b in ((-26.8, -24), (-15, -12.2)): both((-11.6, a), (-11.6, b), (1, 0), 13); both((-10, a), (-10, b), (1, 0), 13)
both((-10, -29), (-10, -24), (1, 0), 13); post(-10.8, -24.15, 0.8, 0.15, 12); post(-10.8, -14.85, 0.8, 0.15, 12)
counter(k, Line((-40, -25.2), (-14, -25.2), (0, 1)), 8, 24, 0x6b4a32, 0x2f3134, -0.4, 0.4, 1.1, 'lit boards', True)
for i in range(8): globes(k, -14.5 - 3.6 * i, -25.2, 7.0, 9.4, 0.18, power=1.0)
for i in range(7):
    u = -14.8 - 4.1 * i; table(k, u, -14.2, (0, 1), 1.5, 0.8, 0x9a6d45); [chair(k, u + e * 0.7, -14.2 + q, (0, e), 0x6b4a32) for e in (-1, 1) for q in (-0.38, 0.38)]; post(u, -14.2, 1.0, 0.85, F0 + 1.1)
for u in (-16.5, -24.5, -32.5, -40.5): chandelier(k, u, -19.5, 7.9, 1.2, OY + OR - 0.2, 10, 0xb48a45, 1.3)
for u, v in ((-43.4, -13.3), (-13.0, -13.3)): plant(k, u, v, 1.7)

# ---------------------------------------------------------------- the way from it to the concourse
for a, b, n in (((-44.5, -35.3), (-44.5, -26.8), (1, 0)), ((-38.3, -30.6), (-38.3, -26.8), (-1, 0))): l = Line(a, b, n); inner(k, l, 0, l.L, F0, 9.0, 'lit render', CREAM); wainscot(l, 0, l.L, 1.2, 0x8c7a66)
both((-38.3, -30.6), (-38.3, -26.8), (1, 0), 12); both((-38.3, -26.8), (-11.6, -26.8), (0, 1), 12); strip(k, (-41.4, -34.4), (-41.4, -27.6), 8.98)

# ---------------------------------------------------------------- the concourse: shops along its south side, tall windows over them, the doors to the platforms
so = Line((-38.3, -30.6), (32.7, -30.6), (0, -1)); nl = Line((-36, -53), (32.7, -53), (0, 1)); CY = 13.3
with level(F0, F0 + 3.7):
    arcade(((-10.4, -30.6), (-38.0, -30.6)), ((-10.4, -27.4), (-38.0, -27.4)), [(8, 'books', 'PIHLAJA', 0x40576b), (7, 'food', 'LEIPOMO', 0xb27a3c), (6, 'beauty', 'RUUSU', 0x9a5a6c), (7, 'phones', 'LINJA', 0x3f6a74)])
    arcade(((32.5, -30.6), (10.6, -30.6)), ((32.5, -25.2), (10.6, -25.2)), [(8, 'grocery', 'KIOSKI', 0x3d6a4c), (7, 'toys', 'MATKAMUISTO', 0xb5653a), (6, 'pharmacy', 'APTEEKKI', 0x4f8a6c)])
upper = [arch(4.6 + 5.0 * i, 2.6, 9.4, 11.6, 0.5) for i in range(14)]
gap = arch(38.3, 6.8, F0, 8.2, 1.0); face(k, 'lit render', so, sheet(0, 71, F0 + 3.7, CY).difference(unary_union(upper)).difference(gap), 2.6, CREAM)
for a, b in ((27.9, 34.9), (41.7, 48.9)): face(k, 'lit render', so, sheet(a, b, F0, F0 + 3.7), 2.6, CREAM)
band(k, so, gap, 0.4, 0xf6ecd4)
for w in upper: window(k, so, w, 0.4, CREAM, bars=(4, 4), bar=0x3f4143, glow=1.4)
both((-38.3, -30.6), (-10, -30.6), (0, 1), 13)
for a in (-6.7, 6.7): post(a, -29.8, 3.3, 0.8, 13)
holes = [arch(d['line'].p(d['s'])[0] + 36, d['w'], F0, 7.0, 0.01, 2) for d in H.doors if d['name'].startswith('platforms')]
lights = [arch(4.2 + 5.0 * i, 3.0, 9.0, 11.4, 0.4) for i in range(13)]
face(k, 'lit render', nl, sheet(0, 68.7, F0, CY).difference(unary_union([*holes, *lights])), 2.6, CREAM)
for w in lights: window(k, nl, w, 0.4, CREAM, bars=(4, 4), bar=0x3f4143, glow=1.4)
for h in holes: band(k, nl, h, 0.35, 0x6b5432)
cuts_ = sorted((h.bounds[0] - 0.4, h.bounds[2] + 0.4) for h in holes); x = 0.0
for a, b in [*cuts_, (68.7, 69)]:
    if a > x: wainscot(nl, x, min(a, 68.7), 1.2, 0x8c5a44)
    x = b
for l, L in ((so, 71.0), (nl, 68.7)):                                                                      # (flat brick pillars with a carved frieze, the beams they carry)
    l.block(k, 'lit render', 0, L, 0, 0.16, 8.25, 8.75, 0xd9c49c, 'iaz')
    for i in range(13):
        s = 1.7 + 5.0 * i + (0.4 if l is so else 0.0)
        if any(h.bounds[0] - 0.7 < s < h.bounds[2] + 0.7 for h in [gap, *holes] if (h is gap) == (l is so)): continue
        l.block(k, 'lit brick', s - 0.4, s + 0.4, 0, 0.2, 8.75 if l is so else F0, CY - 0.5, BRICK, 'itb')
for i in range(13): u = -33.7 + 5.0 * i; k.box('lit render', u - 0.3, u + 0.3, -53, -30.6, CY - 0.7, CY, 0xd9cdb2, 'tns')
for i in range(12):
    u = -31.2 + 5.0 * i
    for v in (-36, -42, -48): globes(k, u, v, 10.8, CY, 0.3, power=2.4, col=0xffedcc)
sg = Line((-10, -49.0), (10, -49.0), (0, 1)); sg.block(k, 'lit metal', 2, 18, -0.15, 0.15, 7.8, 9.6, INK); [k.bar('lit metal', sg.P(s, 0, 9.6), sg.P(s, 0, CY), 0.05, 0.05, INK) for s in (4, 16)]          # (the board of departures over the way to the platforms)
for f_ in (1, -1):
    l = Line(sg.p(0), sg.p(20), (0, f_))
    for r in range(6):
        for c, (a, b) in enumerate(((2.4, 3.6), (4.0, 9.0), (10.2, 11.4), (11.8, 17.0))): l.sheet(k, 'lamp', a, a + (b - a) * (0.55 + 0.45 * rnd.random() if c % 2 else 1), 8.0 + 0.25 * r, 8.14 + 0.25 * r, 0xf3d98a if c % 2 else 0xe9eef2, 0.17, True)
# (the kiosk of glass with its cut corners and copper roof, and round benches)
KU, KV = 18.5, -43.0; oct_ = [(KU + a, KV + b) for a, b in ((-3.6, -1.2), (-2.4, -2.4), (2.4, -2.4), (3.6, -1.2), (3.6, 1.2), (2.4, 2.4), (-2.4, 2.4), (-3.6, 1.2))]
for l in sides(oct_):
    l.block(k, 'lit boards', 0, l.L, -0.1, 0, F0, F0 + 1.0, 0x6b4a32, 'iazb'); l.sheet(kit('near'), 'clear', 0, l.L, F0 + 1.0, F0 + 2.7, 0x5a6f74); l.block(k, 'lit metal', 0, l.L, -0.1, 0.35, F0 + 2.7, F0 + 3.3, 0x5f8f7c, 'iaz'); both(l.a, l.b, l.n, F0 + 3)
    for s in (0.03, l.L - 0.03): l.block(k, 'lit wood', s - 0.05, s + 0.05, -0.1, 0.02, F0 + 1.0, F0 + 2.7, 0x6b4a32, 'tb')
P_ = Polygon(oct_); tiles(k, 'lit metal', P_.buffer(0.35, join_style=2), F0 + 3.3, 1.5, 0x5f8f7c, 1); tiles(k, 'lit render', P_, F0 + 2.75, 1.5, WHITE, -1); H.lamps.append((KU, KV, F0 + 2.5, 3.0))
counter(k, Line((KU - 2, KV), (KU + 2, KV), (0, 1)), 0, 4, 0x6b4a32, 0x2f3134, -0.5, 0.5, 1.05); goods(k, Line((KU - 2, KV), (KU + 2, KV), (0, 1)), 0.2, 3.8, 0.3, F0 + 1.1, 0.5, 0.3, SHELVES['food'][2]); goods(k, Line((KU - 2, KV), (KU + 2, KV), (0, -1)), 0.2, 3.8, 0.3, F0 + 1.1, 0.5, 0.3, SHELVES['food'][2])
letters(k, sides(oct_)[[round(l.n[1]) == 1 and l.L > 4 for l in sides(oct_)].index(True)], 2.4, F0 + 2.82, 'KATUBAARI', 0.36, 0xffe9b8, 0.37, 'lamp', 0, BOLD, True)
for u, v in ((-10.5, -38.6), (-28.5, -38.6), (9.0, -38.0), (-10.5, -48.0), (27.5, -48.0)): bench(k, u, v, (1, 0), 3.0, 0x9a6d45); bench(k, u, v + 0.6, (1, 0), 3.0, 0x9a6d45)
for u, v in ((-6.6, -32.3), (6.6, -32.3), (-36.8, -51.6), (31.5, -51.6)): plant(k, u, v, 1.9)

# ---------------------------------------------------------------- the hall under the western arch
WY = 9.6; barrel(k, (-59.65, -44.0), (-36, -44.0), 8.65, WY, 5.6, GOLDEN, n=14, step=2.4); wl = Line((-59.65, -44.0), (-36, -44.0), (0, 1))
for s in (6, 12, 18): rib(k, wl, s, 0.8, 8.65, WY, 5.6, CREAM, 14, 0.35)
wd = Line((-58.3, -52.7), (-58.3, -35.3), (1, 0)); DW, GW = arch(8.7, 4.6, F0, 6.8, 0.01, 2), arch(8.7, 8.9, 8.4, 10.3)
face(k, 'lit render', wd, sheet(0, 17.4, F0, WY).union(lune(0.05, 17.35, WY, 5.6)).difference(DW).difference(GW), 2.4, GOLDEN); window(k, wd, GW, 0.4, CREAM, bars=(10, 6), bar=0x4a3b2c, thick=0.1, glow=4.0); band(k, wd, DW, 0.4, BROWN); post(-59.0, -36.0 - 2.85, 0.7, 2.85 + 0.0, 7); post(-59.0, -49.5, 0.7, 3.2, 7)
for l in (Line((-59.65, -35.3), (-44.5, -35.3), (0, -1)), Line((-59.65, -52.7), (-36, -52.7), (0, 1))): inner(k, l, 1.3, l.L, F0, WY, 'lit render', GOLDEN); wainscot(l, 1.3, l.L, 1.3); l.block(k, 'lit render', 1.3, l.L, 0, 0.25, WY - 0.4, WY, CREAM, 'iaz')
lk = Line((-44.5, -35.3), (-36, -35.3), (0, -1)); LK = arch(3.1, 5.2, F0, 6.6, 1.6); face(k, 'lit render', lk, sheet(0, 8.5, F0, WY).difference(LK), 2.4, GOLDEN); band(k, lk, LK, 0.35, CREAM); both((-38.3, -35.3), (-36, -35.3), (0, 1), 12); both((-38.3, -35.3), (-38.3, -30.6), (1, 0), 12); inner(k, Line((-38.3, -35.3), (-38.3, -30.6), (-1, 0)), 0, 4.7, F0, 9.0, 'lit render', CREAM); both((-36, -35.3), (-36, -30.6), (1, 0), 12); inner(k, Line((-36, -35.3), (-36, -30.6), (1, 0)), 0, 4.7, F0, CY, 'lit render', CREAM)
en = Line((-36, -53), (-36, -35.3), (1, 0)); face(k, 'lit render', en, sheet(0, 17.7, WY - 0.2, CY).difference(lune(0.4, 17.6, WY, 5.55).intersection(box(0, 0, 30, CY))), 2.4, CREAM)
for u in (-52.5, -43.5): chandelier(k, u, -44.0, 9.2, 1.6, WY + 5.3, 12, 0xb48a45, 1.8, 2)

# ---------------------------------------------------------------- the eastern hall, down to the porch
EY = 12.6
for l in (Line((32.7, -38.3), (52.8, -38.3), (0, -1)), Line((32.7, -55.3), (52.8, -55.3), (0, 1))):
    inner(k, l, 0, 20.1, 2.4, EY, 'lit render', CREAM, 2.0, (1.2,)); l.block(k, 'lit render', 0, 20.1, 0, 0.25, EY - 0.5, EY, 0xd9c49c, 'iaz')
    for s in (4.5, 10.0, 15.5): l.sheet(k, 'lit render', s - 1.6, s + 1.6, 5.6, 9.2, lambda u, v, y: mixed(0x6d86a0, 0xe0b27a, (y - 5.6) / 3.6), 0.04); band(k, l, sheet(s - 1.6, s + 1.6, 5.6, 9.2), 0.18, BROWN, open_foot=False)
eg = Line((51.8, -38.3), (51.8, -55.3), (-1, 0)); OPE = [arch(1.9 + 3.3 * i, 2.75, 2.4, 11.8, 0.01, 2) for i in range(5)]
face(k, 'lit render', eg, sheet(0, 17, 2.4, EY).difference(unary_union(OPE)), 2.2, 0xcbbfa8)
for i in range(6): s0, s1 = (0 if i == 0 else 1.9 + 3.3 * (i - 1) + 1.375), (17 if i == 5 else 1.9 + 3.3 * i - 1.375); post(*eg.p((s0 + s1) / 2, -0.5), (s1 - s0) / 2, 0.5, 11.9, eg.d)
eb = Line((32.7, -55.3), (32.7, -38.3), (-1, 0)); face(k, 'lit render', eb, sheet(0, 17, 9.6, CY), 2.4, CREAM); inner(k, Line(eb.a, (32.7, -53), (1, 0)), 0, 2.3, F0, 9.6, 'lit render', CREAM); k.box('lit render', 32.5, 32.9, -53, -38.3, 9.2, 9.6, 0xd9c49c, 'we'); face(k, 'lit render', Line(eb.a, eb.b, (1, 0)), sheet(0, 17, 9.6, EY), 2.4, CREAM)
pi_ = Line((32.7, -38.3), (32.7, -30.6), (-1, 0)); inner(k, pi_, 0, 7.7, F0, CY, 'lit render', CREAM); wainscot(pi_, 0, 7.7, 1.2, 0x8c5a44)
for u in (37.5, 44.5):
    for v in (-42.5, -51.0): globes(k, u, v, 9.6, EY, 0.36, power=3.2, col=0xffedcc)

# ---------------------------------------------------------------- from afar: the lit sheets in its doors
for d in H.doors: gate(d, leaves=False, thick=1.4 if d['line'] is SOUTH else 1.0 if d['line'] is EAST else 0.9 if d['line'] is WEST else 0.35, glow=(0x6a4e34, 0xd2a468, 0xb98a50))
end(power=1.35)
