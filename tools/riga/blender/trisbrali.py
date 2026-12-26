"""The Three Brothers (Mazā Pils iela 17, 19 and 21), the oldest dwelling houses of Riga: the white one of about 1490 with its stepped gable of niches, set back behind two stone
posts; the yellow one of 1646 with a curved gable, iron anchors, scattered white stones and a sandstone portal; the narrow green one of about 1700. And No 15 beside them, pale
pink with grey corner stones and a red roof. Plans off the city's 3D model (its houses 583, 587, 593 and 554), ground 6.2 to 5.8, heights off the same model (the yellow gable 21.2), the
fronts read off street photographs pulled square: `Y`, `W` and `G` below take metres of that drawing and give the house's own.

    /tmp/bv/bin/python tools/riga/blender/trisbrali.py
"""
import math

from shapely.geometry import LineString, Polygon, box as sbox

from riga import GOLD, M, Kit, Site, dim, mixed
import parts
from brickwork import big, brickwork, ring_, small
from flatwork import disc, fill, lancet, letters, mirror, plate, rim, smooth, strip
from oldhouse import IRON, LEADEN, NIGHT, TILE, WHITE, oldhouse

parts.hold(0.9)
O = (342.0, 138.0); FOOT = 5.2; PI = math.pi
S = Site('trisbrali', O, 6.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0, f); q = t.small()       # (u to the east, v to the south)
W_ = brickwork(S, t, FOOT=FOOT); wall = W_.wall
w = lambda x, z: (x - O[0], z - O[1])
YELLOW, CHALK, MINT, ROSE, SAND = 0xdcc07c, 0xd9d4ca, 0xa3bba4, 0xe3c8b8, 0xb3a58a
DOOR, PLINTH = 0x3f5f50, 0x77767a
for b, x, z, r in ((583, 350.8, 138, 12), (587, 345.4, 138, 12), (593, 337.5, 140, 12), (554, 328.0, 140, 12)): S.house(b, x, z, hide=True, r=r, reach=r)
N0 = lambda F: F.dirs()[0]; back = lambda F: tuple(-e for e in N0(F))


H_ = oldhouse(k, f, t); casements, flowers, anchor, saddle = H_.casements, H_.flowers, H_.anchor, H_.saddle


def stones(F, L, col=WHITE):
    """The scattered white stones round the yellow house's windows: (s, y, lean in degrees)."""
    small(F)
    for s, y, a in L:
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); P = [(s + x * c - v * n, y + x * n + v * c) for x, v in ((-0.075, -0.13), (0.075, -0.13), (0.095, 0.13), (-0.095, 0.13))]; F.quad('plaster', [(x, 0.012, v) for x, v in P], col, N0(F))
    big(F)


def curved(F, G, col, base, edge=0.17, cap=WHITE):
    """A curved gable: its face, a white edge along it, its back and its thickness."""
    fill(F, 'plaster', G, 0.0, col, 2.0); fill(F, 'plaster', G, -0.32, dim(col, 0.9), 0, out=back(F)); rim(F, 'plaster', G, -0.38, 0.09, cap, keep=lambda s, y: y > base + 0.02)
    band = G.difference(G.buffer(-edge)).intersection(sbox(-9, base + 0.05, 99, 99)); fill(F, 'plaster', band, 0.09, cap); rim(F, 'plaster', G.buffer(-edge), 0.0, 0.09, dim(cap, 0.92), inward=True, keep=lambda s, y: y > base + 0.3)


def side(a, b, y1, col, n=0, rows=(), wd=0.9, frame=WHITE, seed=1, foot=PLINTH):
    F = wall(w(*a), w(*b), y1, FOOT, col, 'plaster', seed=seed); F.zone(FOOT, 6.75, foot, 'plaster')
    for i in range(n):
        for j, (y0, y2) in enumerate(rows): F.win(F.L * (i + 0.5) / n, wd, y0, y2, (2, 2), frame=frame, depth=0.14, case=0.1, cc=WHITE, tone=NIGHT, sill=None, curtain=(i + j) % 2 == 0, lit=(i * 3 + j + seed) % 7 == 3)
    F.done(ends='', cap=False); return F


# ---------------------------------------------------------------- No 19, the yellow one
A, B, C, D = (348.8, 129.15), (341.75, 129.55), (342.1, 146.75), (349.05, 146.75)
s_ = lambda v: (v - 3.75) * 0.75; y_ = lambda v: 5.9 + (v - 6.25) * 0.75; EAVE = y_(19.35)
F = wall(w(*A), w(*B), EAVE, FOOT, YELLOW, 'plaster', seed=2); F.zone(FOOT, 6.5, PLINTH, 'plaster'); mid = s_(8.4)
for x in (6.2, 10.65): casements(F, s_(x + 0.05), 1.78, y_(12.2), y_(14.65), 3, 3, dark=True, lit=x > 9)
for i, x in enumerate((5.1, 7.05, 9.05, 11.1)): casements(F, s_(x), 0.46, y_(16.85), y_(17.65), 1, 1, low=0.45, case=0.13)
casements(F, s_(11.2), 1.05, y_(7.95), y_(9.85), 2, 2, dark=True, box=True); casements(F, s_(5.55), 1.0, y_(7.95), y_(9.85), 2, 2, dark=True, box=True, lit=True)
for x, c in ((6.17, '1'), (8.08, '6'), (10.1, '4'), (12.4, '6')): letters(F, s_(x), y_(17.35 if c != '6' else 17.45), c, 0.34, IRON, 0.03, 'metal')
for x, y in ((4.02, 15.0), (8.3, 15.35), (12.5, 14.95), (12.0, 16.4)): anchor(F, s_(x), y_(y))
stones(F, [(s_(x), y_(y), a) for x, y, a in ((4.6, 18.1, 40), (5.2, 18.4, 0), (5.75, 18.05, -35), (6.6, 18.05, 40), (7.2, 18.5, 0), (7.75, 18.1, -35), (8.45, 18.05, 40), (9.15, 18.4, 0), (9.7, 18.1, -35), (10.5, 18.0, 40), (11.15, 18.4, 0), (11.7, 18.0, -35), (10.45, 15.85, 0), (6.2, 15.85, 0),
    (4.75, 15.3, 35), (7.85, 15.25, 40), (8.75, 15.3, -40), (12.0, 15.2, -35), (5.75, 10.75, 0), (6.8, 10.45, -30), (10.35, 10.5, 35), (11.2, 10.9, 0), (4.75, 10.4, 40), (12.25, 10.4, -35))])
F.quoins(0.0, 1, 6.5, EAVE - 0.1, WHITE, 0.42, 0.42); F.quoins(F.L, -1, 6.5, EAVE - 0.1, WHITE, 0.42, 0.42); F.mould(0, F.L, y_(19.05), [(0, 0), (0.05, 0.02), (0.08, 0.14), (0.2, 0.22), (0.22, 0.32), (0.0, 0.4)], WHITE)
# its portal: sandstone posts, an arch with a fan of glass, the words over it, a carved pediment, green doors
m = s_(8.35); y0, ya = 6.15, y_(10.25); o = F.cut(m, 1.32, y0, ya, 'round', 0.66, 0.4, SAND); F.pane(o, o['s0'], o['s1'], y0, y_(9.3), 0.4, DOOR, 'wood'); F.pane(o, o['s0'], o['s1'], y_(9.3), ya, 0.4, NIGHT, 'glass'); F.bars(o, 0.4, 0.3, DOOR, [], [(y_(9.3), 0.12)], 0.06, 'wood'); small(F)
F.box('wood', m - 0.04, m + 0.04, -0.4, -0.3, y0, y_(9.25), dim(DOOR, 1.15), ''); [F.box('wood', m + g * 0.33 - 0.2, m + g * 0.33 + 0.2, -0.4, -0.36, a, b, dim(DOOR, 1.16), '') for g in (-1, 1) for a, b in ((y0 + 0.15, y0 + 0.62), (y0 + 0.8, y0 + 1.95))]
for i in range(1, 8): a = PI * i / 8; F.k.bar('metal', F.P(m, -0.36, y_(9.35)), F.P(m + 0.62 * math.cos(a), -0.36, y_(9.35) + 0.62 * math.sin(a)), 0.03, 0.03, dim(DOOR, 1.3))
big(F); ring_(F, m, ya - 0.66, 0.66, 0.86, 0, PI, 0.14, dim(SAND, 1.05), 10, 'stone')
G = Polygon([(m - 1.16, y0), (m - 1.16, y_(10.75)), (m + 1.16, y_(10.75)), (m + 1.16, y0), (m + 0.66, y0), *[(m + 0.66 * math.cos(PI * i / 10), ya - 0.66 + 0.66 * math.sin(PI * i / 10)) for i in range(11)], (m - 0.66, y0)]); plate(F, 'stone', G, 0, 0.1, SAND)
for g in (-1, 1): F.box('stone', *sorted((m + g * 0.72, m + g * 1.1)), 0.1, 0.2, y0, y_(10.2), dim(SAND, 1.03), 'b'); F.box('stone', *sorted((m + g * 0.68, m + g * 1.16)), 0.1, 0.26, y_(10.2), y_(10.45), dim(SAND, 1.08), ''); F.box('stone', *sorted((m + g * 0.66, m + g * 1.18)), 0.1, 0.28, y0 - 0.1, y0 + 0.42, dim(SAND, 0.95), 'b')
F.box('stone', m - 1.2, m + 1.2, 0, 0.2, y_(10.75), y_(11.15), dim(SAND, 1.02), ''); K, F.k = F.k, F.kf; letters(F, m, y_(10.84), 'SOLI·DEO·GLORIA', 0.15, 0x6e6250, 0.21, 'paint'); F.k = K
F.box('stone', m - 1.32, m + 1.32, 0, 0.36, y_(11.15), y_(11.32), dim(SAND, 1.1), ''); ap = y_(12.45); plate(F, 'stone', Polygon([(m - 1.2, y_(11.32)), (m + 1.2, y_(11.32)), (m, ap - 0.12)]), 0, 0.12, dim(SAND, 0.96))
for g in (-1, 1): F.k.bar('stone', F.P(m + g * 1.36, 0.2, y_(11.32) + 0.05), F.P(m, 0.2, ap), 0.4, 0.14, dim(SAND, 1.1)); small(F); [ring_(F, m + g * x, y_(11.32) + y, r - 0.05, r, a, a + 4.5, 0.17, dim(SAND, 1.12), 8, 'stone') for x, y, r, a in ((0.28, 0.2, 0.16, 0), (0.66, 0.13, 0.11, 1.5))]; big(F)
F.box('stone', m - 0.95, m + 0.95, 0, 0.55, 5.7, y0, dim(SAND, 0.92), 'b'); F.box('paint', s_(5.4) - 0.24, s_(5.4) + 0.24, 0, 0.03, 6.1, 6.42, DOOR, ''); F.pipe(-0.02, 6.3, EAVE - 0.1, LEADEN)
for s, h in ((s_(12.75), 1.75),): p = F.P(s, 0.05, y_(9.0)); F.k.bar('metal', p, F.P(s - 0.1, 1.1, y_(9.0) + 1.35), 0.045, 0.045, 0x5b4a3c)
for c0, c1, col in ((0, 0.4, 0x8a1f33), (0.4, 0.6, 0xf1ece4), (0.6, 1.0, 0x8a1f33)):                         # (the flag of Latvia on it, hanging)
    for g in (1, -1): fl = lambda e, c: F.P(s_(12.75) - 0.1 * e + 0.07 * math.sin(3 * c + 2 * e), 0.4 + 0.72 * e, y_(9.0) + 0.45 + 0.9 * e - 1.05 * c); q.face('sheet', [fl(0, c0), fl(1, c0), fl(1, c1), fl(0, c1)], col, (F.d[0] * g, F.d[1] * g, 0))
F.done(ends='', cap=False)
half = [(3.72, 19.35), (3.72, 19.9), (3.85, 20.7), (4.15, 21.3), (4.6, 21.75), (4.98, 21.95), (4.95, 23.2), (5.3, 23.2), (5.45, 23.7), (5.85, 24.15), (6.5, 24.45), (7.35, 24.55), (7.35, 25.85), (7.15, 25.9), (7.15, 26.05), (7.5, 26.15), (7.75, 26.45), (8.1, 26.62), (8.4, 26.68)]
G = Polygon([(s_(a), y_(b)) for a, b in half + [(16.8 - a, b) for a, b in half[-2::-1]]]).buffer(0); curved(F, G, YELLOW, EAVE)
for x, y, wd, h in ((7.2, 19.8, 0.62, 0.62), (9.15, 19.8, 0.62, 0.62), (8.4, 22.5, 0.56, 0.6)):
    s, y = s_(x), y_(y); F.box('plaster', s - wd / 2 - 0.09, s + wd / 2 + 0.09, 0, 0.05, y - 0.08, y + h + 0.09, WHITE, ''); F.box('boards', s - wd / 2, s + wd / 2, 0.05, 0.075, y, y + h, DOOR, 'lrtb'); small(F); F.box('wood', s - 0.012, s + 0.012, 0.075, 0.09, y, y + h, dim(DOOR, 0.6), ''); big(F)
for x, y in ((5.55, 20.65), (8.15, 20.65), (10.7, 20.65), (7.2, 23.2), (9.3, 23.2)): anchor(F, s_(x), y_(y), 0.55)
stones(F, [(s_(x), y_(y), a) for x, y, a in ((6.5, 21.1, 40), (7.2, 21.45, 0), (7.75, 21.1, -35), (8.6, 21.05, 40), (9.15, 21.45, 0), (9.75, 21.1, -35))])
F.box('plaster', s_(5.2), s_(11.6), 0, 0.06, y_(22.15), y_(22.27), WHITE, ''); F.box('plaster', s_(7.2), s_(9.6), 0, 0.1, y_(24.62), y_(24.75), WHITE, ''); ring_(F, mid, y_(24.35), 0.0, 0.13, 0, 2 * PI, 0.02, NIGHT, 10); ring_(F, mid, y_(24.35), 0.13, 0.21, 0, 2 * PI, 0.05, WHITE, 10); anchor(F, mid, y_(25.4), 0.34)
p = F.P(mid, -0.15, 0); f.bar('metal', (*p[:2], y_(26.6)), (*p[:2], y_(26.6) + 1.3), 0.04, 0.04, IRON); f.lathe('paint', *p[:2], [(0.02, 21.6), (0.1, 21.72), (0.02, 21.84)], GOLD, 7); f.face('paint', [(p[0], p[1], 22.2), (p[0] + 0.5, p[1] + 0.1, 22.26), (p[0] + 0.5, p[1] + 0.1, 22.44), (p[0], p[1], 22.42)], IRON, (0, -1, 0)); f.face('paint', [(p[0], p[1], 22.2), (p[0] + 0.5, p[1] + 0.1, 22.26), (p[0] + 0.5, p[1] + 0.1, 22.44), (p[0], p[1], 22.42)], IRON, (0, 1, 0))
F = side(B, C, EAVE, dim(YELLOW, 0.97), seed=3); H = wall(w(*B), w(*C), EAVE, FOOT, YELLOW, 'plaster'); H.quoins(0.0, 1, 6.5, EAVE - 0.1, WHITE, 0.42, 0.42); H.mould(0, 3.0, y_(19.05), [(0, 0), (0.05, 0.02), (0.08, 0.14), (0.2, 0.22), (0.22, 0.32), (0.0, 0.4)], WHITE); H.pipe(0.62, 6.2, EAVE - 0.1, LEADEN); anchor(H, 1.6, 9.6, 0.5)
side(C, D, EAVE, YELLOW, 3, ((7.6, 9.4), (11.0, 12.7), (13.6, 14.9))); side(D, A, EAVE, YELLOW, seed=5); saddle(w(*A), w(*B), w(*C), w(*D), EAVE + 0.05, 20.6, TILE, 0.25, YELLOW)
u, v = w(345.6, 141.5); t.box('brick', u - 0.5, u + 0.5, v - 0.35, v + 0.35, 19.0, 22.3, 0xb4654a, 'b')

# ---------------------------------------------------------------- No 17, the white one, 3 m back
A, B, C, D = (341.8, 132.15), (334.75, 132.4), (331.3, 148.0), (342.1, 146.75); s_ = lambda v: (v - 13.9) * 0.885; y_ = lambda v: 5.95 + (v - 6.5) * 0.89; EAVE = y_(15.05); BRICK, OLD = 0xa95a41, 0x4c473f
F = wall(w(*A), w(*B), EAVE, FOOT, CHALK, 'plaster', seed=4); F.zone(FOOT, y_(7.05), 0x8d8a86, 'plaster')
def niche(F, s, wd, y0, y1, d=0.13, head='round', rise=None): o = F.cut(s, wd, y0, y1, head, rise or wd / 2, d); F.pane(o, o['s0'], o['s1'], y0, y1, d, dim(CHALK, 0.94), 'plaster'); return o
def slit(F, s, wd, y0, y1, d=0.12): F.quad('glass', [(s + x, d, y) for x, y in ((-wd / 2, y0), (wd / 2, y0), (wd / 2, y1), (-wd / 2, y1))], NIGHT, N0(F))
for x in (18.15, 20.65):                                                         # (dark windows with an iron grid)
    o = F.cut(s_(x), 0.98, y_(8.35), y_(10.0), None, 0, 0.16); F.glaze(o, 0.16, NIGHT, x > 20, False); F.bars(o, 0.16, 0.08, OLD, [(s_(x), 0.07)], [(y_(9.2), 0.05)], 0.07, 'wood'); F.sill(o['s0'] - 0.1, o['s1'] + 0.1, y_(8.35), 0xc9c4ba)
m = s_(15.65); r = 0.78; sp = y_(10.05) - r; o = F.cut(m, 2 * r, 6.0, sp + r, 'round', r, 0.34, 0x9c5a45); F.pane(o, o['s0'], o['s1'], 6.0, sp + r, 0.34, 0x35564a, 'boards'); ring_(F, m, sp, r, r + 0.3, 0, PI, 0.05, BRICK, 14, 'brick'); small(F); F.box('wood', m - 0.02, m + 0.02, -0.34, -0.3, 6.0, sp + r - 0.03, 0x22382f, '')
for g in (-1, 1): F.box('brick', *sorted((m + g * r, m + g * (r + 0.3))), 0, 0.05, 6.0, sp, BRICK, 'b'); [F.box('metal', *sorted((m + g * 0.08, m + g * 0.62)), -0.34, -0.31, y, y + 0.05, IRON, '') for y in (6.6, 7.7)]
big(F)
for i in range(15): a = PI * (i + 0.5) / 15; small(F); F.k.bar('plaster', F.P(m + (r + 0.02) * math.cos(a), 0.055, sp + (r + 0.02) * math.sin(a)), F.P(m + (r + 0.29) * math.cos(a), 0.055, sp + (r + 0.29) * math.sin(a)), 0.018, 0.012, 0xc9b8a4); big(F)
o = niche(F, s_(16.8), 0.5, y_(10.15), y_(11.25)); F.pane(o, o['s0'], o['s1'], y_(10.15), y_(11.25), 0.09, BRICK, 'brick'); F.box('pantiles', s_(16.8) - 0.33, s_(16.8) + 0.33, 0, 0.12, y_(10.1), y_(10.2), TILE, ''); F.box('stone', s_(19.4) - 0.2, s_(19.4) + 0.2, 0, 0.04, y_(9.8), y_(10.45), 0x7c7a78, '')
o = F.cut(s_(15.1), 0.5, y_(12.65), y_(13.7), 'round', 0.25, 0.16); F.glaze(o, 0.16, NIGHT, False, False); F.bars(o, 0.16, 0.1, OLD, [(s_(15.1), 0.04)], [(y_(13.15), 0.04)], 0.05)
for x in (16.7, 18.2, 19.6): niche(F, s_(x), 0.76, y_(12.5), y_(14.3), 0.15); slit(F, s_(x), 0.44, y_(12.55), y_(13.25), -0.145); F.box('pantiles', s_(x) - 0.43, s_(x) + 0.43, 0, 0.12, y_(12.4), y_(12.5), TILE, '')
fill(F, 'brick', Polygon([(s_(20.0), y_(12.0)), (s_(20.72), y_(12.1)), (s_(20.75), y_(13.35)), (s_(20.05), y_(13.4))]), 0.012, 0xa8553f); F.done(ends='', cap=False)
F.quad('pantiles', [(-0.1, 0.24, EAVE - 0.03), (F.L + 0.1, 0.24, EAVE - 0.03), (F.L + 0.1, -0.12, EAVE + 0.22), (-0.1, -0.12, EAVE + 0.22)], TILE, (F.n[0], F.n[1], 1.4)); F.box('paint', -0.1, F.L + 0.1, 0.0, 0.24, EAVE - 0.08, EAVE - 0.03, dim(TILE, 0.7), '')
T0 = [(14.2, 18.15), (15.85, 18.15), (15.85, 21.0), (17.6, 21.0), (17.6, 23.35), (19.5, 23.35), (19.5, 20.7), (20.85, 20.7), (20.85, 17.65), (21.85, 17.65)]; T0 = [(s_(a), y_(b)) for a, b in T0]
E = wall(w(*A), w(*B), [(0.0, T0[0][1]), *T0, (F.L, T0[-1][1])], EAVE, CHALK, 'plaster', seed=6, foot=1.0, proud=-0.1)
for x, wd, a, b in ((15.15, 0.95, 15.4, 17.35), (16.8, 1.02, 15.9, 20.15), (18.55, 1.0, 20.75, 22.7), (20.25, 0.92, 15.9, 19.95), (21.3, 0.6, 15.4, 16.95)): niche(E, s_(x), wd, y_(a), y_(b), 0.14)
for x, a in ((16.42, 15.2), (16.98, 15.2), (18.05, 15.1), (18.6, 15.1), (19.68, 15.1), (20.2, 15.1), (17.05, 17.1), (18.15, 17.1), (18.7, 17.1), (19.72, 17.0), (18.2, 19.1), (18.72, 19.1)):
    s, y = s_(x), y_(a); G = Polygon([(s - 0.14, y), (s - 0.14, y + 0.4), *[(s - 0.14 * math.cos(PI * i / 6), y + 0.4 + 0.14 * math.sin(PI * i / 6)) for i in range(1, 6)], (s + 0.14, y + 0.4), (s + 0.14, y)]); fill(E, 'glass', G, 0.012, 0x3a3a3c); small(E); rim(E, 'plaster', G, 0, 0.05, dim(CHALK, 0.9), inward=True); big(E); E.box('plaster', s - 0.2, s + 0.2, 0, 0.09, y - 0.08, y, dim(CHALK, 1.04), '')
for a, b, y, h in ((17.5, 18.02, 15.2, 4.4), (19.02, 19.5, 15.2, 4.4)): E.box('plaster', s_(a), s_(b), 0, 0.12, y_(y), y_(y + h), dim(CHALK, 1.02), 'b'); E.box('plaster', s_(a) - 0.05, s_(b) + 0.05, 0, 0.17, y_(y + h), y_(y + h) + 0.12, dim(CHALK, 1.05), '')
E.box('plaster', s_(17.5), s_(19.5), 0, 0.1, y_(16.65), y_(16.8), dim(CHALK, 1.05), ''); E.box('plaster', s_(17.5), s_(19.5), 0, 0.1, y_(18.75), y_(18.9), dim(CHALK, 1.05), ''); ring_(E, s_(18.55), y_(20.9), 0.0, 0.19, 0, 2 * PI, 0.02, 0x3a3a3c, 10, 'glass'); E.done(ends='', cap=False)
E_ = [(s0, s1, y) for (s0, y), (s1, y1) in zip(T0, T0[1:]) if s1 - s0 > 0.1]
for s0, s1, y in E_: E.quad('pantiles', [(s0 - 0.07, 0.12, y), (s1 + 0.07, 0.12, y), (s1 + 0.07, -0.2, y + 0.16), (s0 - 0.07, -0.2, y + 0.16)], TILE, (E.n[0], E.n[1], 1.8)); E.quad('pantiles', [(s0 - 0.07, -0.52, y), (s1 + 0.07, -0.52, y), (s1 + 0.07, -0.2, y + 0.16), (s0 - 0.07, -0.2, y + 0.16)], TILE, (-E.n[0], -E.n[1], 1.8)); E.box('paint', s0 - 0.07, s1 + 0.07, -0.52, 0.12, y - 0.05, y, dim(TILE, 0.75), 't')
G = Polygon([(s, y) for s, y in [(T0[0][0], EAVE), *T0, (T0[-1][0], EAVE)]]); fill(E, 'plaster', G, -0.42, dim(CHALK, 0.92), 0, out=back(E)); rim(E, 'plaster', G, -0.42, 0, dim(CHALK, 0.95), keep=lambda s, y: y > EAVE + 0.02)
p = E.P(s_(18.55), -0.2, 0); f.bar('metal', (*p[:2], 20.9), (*p[:2], 22.5), 0.04, 0.04, IRON); f.lathe('paint', *p[:2], [(0.02, 21.5), (0.09, 21.6), (0.02, 21.7)], IRON, 7); [f.face('paint', [(p[0], p[1], 22.1), (p[0] + 0.45, p[1], 22.14), (p[0] + 0.45, p[1], 22.3), (p[0], p[1], 22.36)], IRON, (0, g, 0)) for g in (-1, 1)]
for g in (-1, 1):                                                                # (the two carved stones of its porch, a bench behind each)
    x = m + g * 1.42; T = [(x - 0.3, 5.7), (x - 0.3, 6.95), (x - 0.22, 7.15), (x - 0.12, 7.25), (x, 7.45), (x + 0.12, 7.25), (x + 0.22, 7.15), (x + 0.3, 6.95), (x + 0.3, 5.7)]; H = F; fill(H, 'stone', Polygon(T), 1.25, 0x9a968c); fill(H, 'stone', Polygon(T), 1.03, 0x8c887e, out=back(H)); rim(H, 'stone', Polygon(T), 1.03, 1.25, 0x918d83)
    H.box('stone', x - 0.24, x + 0.24, 0.05, 1.03, 6.2, 6.42, 0x9a968c, ''); H.box('stone', x - 0.18, x + 0.18, 0.05, 0.9, 5.6, 6.2, 0x827e75, 'tb'); small(H); ring_(H, x, 6.75, 0.08, 0.16, 0, 2 * PI, 1.27, 0xa8a49a, 9, 'stone'); big(H); c = H.P(x, 1.0, 0); S.post(c[0] + O[0], c[1] + O[1], 0.3, 5.9 + 1.9)
side(B, C, EAVE, CHALK, 3, ((8.0, 9.6), (11.2, 12.6)), seed=7); side(C, D, EAVE, CHALK, 3, ((8.0, 9.6), (11.2, 12.6)), seed=8); saddle(w(341.8, 132.6), w(334.9, 132.9), w(331.5, 147.9), w(342.1, 146.7), EAVE + 0.05, 18.9, TILE, 0.0, CHALK); u, v = w(334.5, 141); t.box('brick', u - 0.4, u + 0.4, v - 0.4, v + 0.4, 15.0, 20.6, 0xa85c45, 'b')

# ---------------------------------------------------------------- No 21, the narrow green one
A, B, C, D = (351.75, 128.9), (348.8, 129.15), (349.15, 148.95), (352.6, 148.95); EAVE = 15.1
F = wall(w(*A), w(*B), EAVE, FOOT, MINT, 'plaster', seed=9); F.zone(FOOT, 6.55, PLINTH, 'plaster'); L = F.L; m = 1.02
o = F.cut(m, 0.98, 6.1, 8.75, 'round', 0.49, 0.4, WHITE); F.pane(o, o['s0'], o['s1'], 6.1, 8.2, 0.4, 0x3a4a42, 'wood'); F.pane(o, o['s0'], o['s1'], 8.2, 8.75, 0.4, NIGHT, 'glass'); F.bars(o, 0.4, 0.32, 0x3a4a42, [], [(8.2, 0.09)], 0.06, 'wood'); ring_(F, m, 8.26, 0.49, 0.72, 0, PI, 0.09, WHITE, 9); small(F); [F.box('wood', m - 0.3, m + 0.3, -0.4, -0.36, a, b, dim(0x3a4a42, 1.25), '') for a, b in ((6.3, 6.95), (7.1, 8.0))]; big(F)
for g in (-1, 1): F.box('plaster', *sorted((m + g * 0.49, m + g * 0.72)), 0, 0.09, 6.55, 8.2, WHITE, 'b'); F.box('plaster', *sorted((m + g * 0.47, m + g * 0.78)), 0, 0.14, 8.16, 8.3, WHITE, '')
F.box('stone', m - 0.11, m + 0.11, 0, 0.18, 8.7, 9.08, 0x8f8a80, ''); F.box('stone', m - 0.62, m + 0.62, 0, 0.4, 5.6, 6.1, 0x9c978c, 'b')
casements(F, 1.36, 1.2, 10.1, 11.95, 2, 3, case=0.1, low=0.3); casements(F, 1.02, 0.66, 13.1, 14.75, 1, 3, case=0.09, low=0.3, lit=True); casements(F, 2.08, 0.66, 13.1, 14.75, 1, 3, case=0.09, low=0.3); F.box('paint', 2.18, 2.42, 0, 0.03, 8.4, 8.72, 0x2f3f66, ''); F.done(ends='', cap=False)
half = [(-1.48, 15.1), (-1.5, 15.4), (-1.36, 15.75), (-1.08, 16.0), (-0.97, 16.45), (-0.95, 17.0), (-0.84, 17.55), (-0.6, 17.95), (-0.52, 18.3), (-0.52, 19.0), (-0.66, 19.06), (-0.66, 19.2), (-0.46, 19.28), (-0.36, 19.55), (-0.16, 19.75), (0, 19.8)]
G = Polygon([(L / 2 + a, b) for a, b in half + [(-a, b) for a, b in half[-2::-1]]]).buffer(0); curved(F, G, MINT, EAVE, 0.12, dim(MINT, 1.12)); casements_ = F.box('plaster', L / 2 - 0.42, L / 2 + 0.42, 0, 0.04, 15.95, 17.2, WHITE, ''); F.quad('glass', [(L / 2 + x, 0.045, y) for x, y in ((-0.32, 16.05), (0.32, 16.05), (0.32, 17.1), (-0.32, 17.1))], NIGHT, N0(F)); small(F)
[F.box('metal', L / 2 + x - 0.02, L / 2 + x + 0.02, 0.045, 0.06, 16.05, 17.1, WHITE, 'tb') for x in (-0.16, 0, 0.16)]; [F.box('metal', L / 2 - 0.32, L / 2 + 0.32, 0.045, 0.06, y - 0.02, y + 0.02, WHITE, 'lr') for y in (16.4, 16.75)]; big(F); ring_(F, L / 2, 18.25, 0, 0.12, 0, 2 * PI, 0.02, 0x8d968c, 9); ring_(F, L / 2, 18.25, 0.12, 0.19, 0, 2 * PI, 0.05, WHITE, 9)
F.box('stone', -0.12, 0.12, -0.1, 0.16, 14.82, 15.12, 0x9c978c, '')
side(D, A, EAVE, dim(MINT, 0.97), 2, ((10.2, 11.7), (13.0, 14.4)), 0.8, seed=11); H = wall(w(*D), w(*A), EAVE, FOOT, MINT, 'plaster'); H.quoins(H.L, -1, 6.6, 9.3, WHITE, 0.4, 0.42); side(C, D, EAVE, MINT, 1, ((7.6, 9.4), (11.0, 12.7))); saddle(w(*A), w(*B), w(*C), w(*D), EAVE + 0.05, 18.4, TILE, 0.0, MINT)

# ---------------------------------------------------------------- No 15, pale pink, with grey corner stones, window boxes and a hipped red roof
P = [(334.7, 132.35), (334.3, 129.6), (327.2, 129.2), (321.55, 149.85), (328.9, 152.1), (334.6, 132.75)]; EAVE = 15.7
for i, (a, b) in enumerate(((P[1], P[2]), (P[2], P[3]), (P[0], P[1]), (P[3], P[4]), (P[4], P[5]))):
    F = wall(w(*a), w(*b), EAVE, FOOT, ROSE, 'plaster', seed=20 + i); F.zone(FOOT, 6.5, 0x7f8187, 'plaster'); n = {0: 2, 1: 6, 2: 0, 3: 2, 4: 5}[i]
    for j in range(n):
        s = F.L * (j + 0.5) / n + (0 if n != 2 or i else (0.25 if j == 0 else -0.25))
        for y0, y1, wd in ((6.95, 8.95, 1.15), (10.55, 12.45, 1.1), (13.65, 15.0, 1.05)): F.win(s, wd, y0, y1, (2, 3), frame=0x4a4d4a, depth=0.14, case=0.14, cc=WHITE, tone=NIGHT, sill=WHITE, curtain=(j + int(y0)) % 2 == 0, lit=(i * 2 + j * 3 + int(y0)) % 5 == 1)
        if i < 2: flowers(F, s, 1.1, 6.95)
    if i < 3:
        for e, g in ((0.0, 1), (F.L, -1)):
            if i == 2 and g > 0: continue
            F.quoins(e, g, 6.5, 14.6, 0xb7b0a6, 0.5, 0.4)
    F.cornice(0, F.L, EAVE - 0.4, WHITE, 0.4, 0.25, ends=False); F.done(ends='', cap=False)
    if i == 0:                                                                   # (a string of small flags along its front)
        small(F)
        for j in range(13): s = F.L * (j + 0.5) / 13; y = 10.0 - 0.32 * math.sin(PI * ((s / F.L * 2) % 1)); [F.quad('sheet', [(s - 0.1, 0.12, y), (s + 0.1, 0.12, y), (s, 0.12, y - 0.24)], (0xe8e2d6, 0xc9544a, 0xe3b85a, 0x6f8fae)[j % 4], tuple(g * e for e in N0(F))) for g in (-1, 1)]
        big(F)
W2 = [w(*p) for p in (P[1], P[2], P[3], P[4])]; r0, r1 = w(329.6, 133.6), w(326.2, 146.6)
for a, b, c, d in ((W2[0], W2[1], r0, r0), (W2[1], W2[2], r1, r0), (W2[2], W2[3], r1, r1), (W2[3], W2[0], r0, r1)):
    e = ((b[0] - a[0]), (b[1] - a[1])); l = math.hypot(*e); n = (-e[1] / l, e[0] / l); y = EAVE - 0.05; h = 18.9 - EAVE; run = abs((c[0] - a[0]) * n[0] + (c[1] - a[1]) * n[1]); A2, B2 = (a[0] + n[0] * 0.3, a[1] + n[1] * 0.3), (b[0] + n[0] * 0.3, b[1] + n[1] * 0.3)
    t.face('pantiles', [(*A2, y), (*B2, y), (*c, 18.9)] + ([] if c == d else [(*d, 18.9)]), TILE, (n[0] * h, n[1] * h, run)); t.bar('metal', (*A2, y), (*B2, y), 0.09, 0.09, LEADEN)
for a, b in ((W2[0], r0), (W2[1], r0), (W2[2], r1), (W2[3], r1)): t.bar('paint', (*a, EAVE + 0.02), (*b, 18.95), 0.2, 0.1, dim(TILE, 0.9))
t.bar('paint', (*r0, 18.95), (*r1, 18.95), 0.22, 0.12, dim(TILE, 0.9)); u, v = w(331.8, 140); t.box('brick', u - 0.4, u + 0.4, v - 0.4, v + 0.4, 16.0, 20.3, 0xb4654a, 'b')
S.save(dict(main=k, fine=f))
