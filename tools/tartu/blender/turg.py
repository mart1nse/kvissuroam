"""Tartu's market hall (Turuhoone, Vabaduse pst 1; Voldemar Tippel, 1937), open to drive through (halls.py): in by the wide glazed way on the river's side,
by the doorway on Vabaduse or by the goods' end, round the stalls under the gallery, down a ramp into the fish hall and out by its own door (Martin, 27 Dec
2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if possible
floor plan").
Known: the outline and heights (the Land Board's laser flight), the doors, windows, half pillars and roofs (its slanted air photographs); from a study of the
house (TalTech, digikogu.taltech.ee): 1936 to 1937, a great hall with a gallery round it, its ceiling some 9.8 m over the floor, the fish hall beside it a
little lower, dark granite plaster, a zinc roof; from photographs of the inside (visitestonia.com): the cream tiled floor with an oxblood border, slate pillars,
pale wooden boards with white names between two lines of light, crates of fruit in rows, dishes on round lit pictures under the skylight. Guessed: where exactly its pillars and stalls stand, the gallery's width, the ramp and how wide the doors are.
u: along the river's side from the Vabaduse corner to the goods' end; v: into the house, away from the river.
Run: /tmp/bv/bin/python tools/tartu/blender/turg.py"""
import sys

from inside import *
sys.path.append(os.path.join(HERE, '..', '..', 'tln', 'blender'))
from insides import art, lay, paint
from turgart import R as ART
sys.path.append(os.path.join(HERE, '..', '..', 'riga', 'blender'))
from statue import Field, put

art('turg'); parts.hold(0.3); H.bright = 0.52
L, D = 47.8, 32.45; U0, U1, V0, V1 = 2.0, 45.2, 1.66, 30.6                               # (the low storey round the house, the great hall's walls over it)
FL, CL, FF, LOW = 1.85, 11.65, 1.15, 4.75                                                # (FF: the fish hall's floor; LOW: the ceiling under the gallery and in the ways)
NICHE = [(L, 11.8), (50.4, 11.8), (50.4, 20.6), (L, 20.6)]
FISH = [(6.8, D), (6.8, 41.9), (9.9, 41.9), (9.9, 45.3), (37.7, 45.3), (37.7, 41.7), (40.6, 41.7), (40.6, D)]; MID = box(13.2, D, 35.0, 42.1)
begin('turg', (1756.8, 2992.4), (1791.2, 2959.2), [(0, 0), (0, D), *FISH, (L, D), *NICHE[::-1], (L, 0)], FL, CL, LOW - 0.15, 13.0)
NW, SW, NE, SE = front(20, 0), front(0, 10), front(50.4, 16), front(20, 45.3); FS = front(6.8, 38)
MAIN, SIDE = 23.6, 16.15                                                   # (the doors' middles: the river's side, with the way to the fish straight across from it; Vabaduse and the goods' end)
door('the river side', (MAIN, 0), 5.0, 3.6, head=FL + 2.2); door('Vabaduse', (0, SIDE), 4.0, 3.0); door('the goods end', (50.4, SIDE), 5.0, 6.0)
with level(FF, 3.45, 3.4): door('the fish hall', (6.8, 39.0), 4.2, 1.6, col=0x8b3f45)
GRAN, PILL, PALE_, FRAME, ZINC, DECK, BRICK = 0x86797a, 0x978a89, 0xe6dfd6, 0x8b3f45, 0xb4bbc4, 0x5d606b, 0xc98a68
WALLC, TILE, WOOD, INK = 0xf3ece0, 0xe7eceb, 0xb98a5c, 0x4b4144
k, s, fine = kit('in'), kit('shell'), kit('fine'); TOP = 13.0

# ---------------------------------------------------------------- outside: the low pale storey with its small dark red windows
def foot_wall(l, holes=(), wins=(), base=FL):
    """The low storey: its granite foot, pale walls, windows, a zinc edge."""
    x = 0.0
    for a, b in [*sorted(holes), (l.L, l.L)]:
        if a - x > 0.05:
            pierced(l, x, a, 1.3, 4.85, [(q - 0.95, q + 0.95, 2.75, 3.75) for q in wins if x + 1.1 < q < a - 1.1], 'plaster', PALE_, 0.16, FRAME, WIN, 0.2, 0.65, vary=0.03); skin(l, 'stone', x, a, 0.0, 1.3, 0xa79f9b, 0.04)
            for q in wins:
                if x + 1.1 < q < a - 1.1: l.block(s, 'paint', q - 0.95, q + 0.95, -0.16, -0.1, 3.4, 3.46, FRAME, 'i'); l.block(s, 'stone', q - 1.05, q + 1.05, 0, 0.08, 2.66, 2.75, 0xcfc6be, 'i')
        x = b
def over(l, a, b, y): skin(l, 'plaster', a, b, y, 4.85, PALE_, vary=0.03)
hole = lambda d, w=0.0: (d['s'] - d['w'] / 2 - w, d['s'] + d['w'] / 2 + w); DR = {d['name']: d for d in H.doors}
g0, g1 = hole(DR['the river side'], 2.6); foot_wall(NW, [(g0, g1)], [NW.at(u, 0) for u in (2.6, 6.2, 9.8, 13.4, 34.0, 37.6, 41.2, 44.8)])
glassfront(NW, g0, g1, 4.85, bay=1.3, bar=0x5a4a4c, band=0x6b5f60)
for x in (g0, g1): NW.block(s, 'plaster', x - 0.25, x + 0.25, 0, 0.35, 0.6, 4.85, PILL, 'ib')
board(s, NW, NW.at(MAIN, 0), 4.5, 'TURUHOONE', 0.4, 0x6b5f60, 0xfff3df, 0.24, 0.5, 0.12, w=7.0, tall=0.6)
a, b = hole(DR['Vabaduse']); foot_wall(SW, [(a, b)], [SW.at(0, v) for v in (1.9, 4.6, 7.3, 10.0, 12.6, 19.1, 21.7, 25.1, 27.8, 30.5)]); over(SW, a, b, DR['Vabaduse']['head']); portal(DR['Vabaduse'], FRAME)
for q in (a - 0.2, b + 0.2): SW.block(s, 'stone', q - 0.2, q + 0.2, 0, 0.14, 0.9, LOW + 0.05, GRAN, 'ib')
a, b = hole(DR['the goods end']); foot_wall(NE, [(a, b)]); over(NE, a, b, DR['the goods end']['head']); portal(DR['the goods end'], 0x7d828a); NE.block(s, 'metal', a, b, -0.45, -0.05, LOW - 0.17, LOW + 0.1, 0xb4b7bb, 'azt')
for l in H.F:
    if l in (NW, SW, NE): continue
    m = l.p(l.L / 2)
    if m[1] < D + 0.01 or (abs(m[1] - D) < 0.02): foot_wall(l, (), [l.L * (i + 0.5) / max(1, round(l.L / 3.6)) for i in range(max(1, round(l.L / 3.6)))] if l.L > 5 else ())
# the fish hall: low walls, dark flat roofs, its door on Vabaduse's side under the house's name
for l in H.F:
    m = l.p(l.L / 2)
    if m[1] < D + 0.1: continue
    if l is FS: a, b = hole(DR['the fish hall']); skin(l, 'plaster', 0, a, 0.3, 3.9, PALE_, vary=0.03); skin(l, 'plaster', b, l.L, 0.3, 3.9, PALE_, vary=0.03); skin(l, 'plaster', a, b, 3.4, 3.9, PALE_, vary=0.03); portal(DR['the fish hall'], FRAME)
    else: n = max(1, round(l.L / 3.4)); pierced(l, 0, l.L, 0.2, 3.9, [(l.L * (i + 0.5) / n - 0.8, l.L * (i + 0.5) / n + 0.8, 1.95, 2.95) for i in range(n)] if l.L > 6 else [], 'plaster', PALE_, 0.14, FRAME, WIN, 0.2, 0.8, vary=0.03)
low = Polygon(FISH).difference(MID); LOWY, MIDY = 3.7, 5.3; tiles(s, 'concrete', low, LOWY, 6, DECK, 1); H.roofs.append(dict(p=FISH, y=LOWY)); roof(MID, MIDY, MIDY + 0.18, DECK, 0x7c808c, s, 0.25, 7, True, 'plaster', PALE_, 'concrete')
for l in sides(FISH):
    if l.p(l.L / 2)[1] > D + 0.1: l.block(s, 'metal', 0, l.L, -0.25, 0.12, 3.82, 4.0, 0x7c808c, ''); skin(l, 'plaster', 0, l.L, LOWY, 3.82, PALE_, -0.25)
for l in sides(list(box(13.2, D, 35.0, 42.1).exterior.coords)[:-1]):
    if l.p(l.L / 2)[1] > D + 0.1: skin(l, 'plaster', 0, l.L, LOWY, MIDY + 0.18, PALE_, vary=0.03); upto(l, 0, l.L, LOWY + 0.3)
board(s, FS, FS.at(6.8, 39.0), 3.98, 'KALAHALL', 0.42, FRAME, 0xfff3df, 0.0, 0.4, 0.14)
for u, v, w, d_, hh in ((29.0, 35.0, 2.2, 1.5, 1.1), (32.6, 39.2, 1.3, 1.3, 0.8), (17.0, 34.6, 1.0, 1.0, 0.7)): s.box('metal', u, u + w, v, v + d_, MIDY, MIDY + hh, 0xb9bec3, 'b')
s.box('metal', 22.0, 29.0, 35.4, 36.0, MIDY + 0.25, MIDY + 0.8, 0xaab0b6, 'b')

# the low storey's zinc roof leaning on the great walls, its seams
E0, E1 = 4.95, 5.55
def lean(p, q, r, t, n):                                     # (p q along the edge below, t r along the wall above)
    s.face('metal', [(*p, E0), (*q, E0), (*r, E1), (*t, E1)], ZINC, (*n, 5.0)); m = max(1, round(math.dist(p, q) / 1.1))
    for i in range(1, m): a_, b_ = lerp(p, q, i / m), lerp(t, r, i / m); fine.bar('metal', (*a_, E0 + 0.02), (*b_, E1 + 0.02), 0.04, 0.05, dim(ZINC, 0.88), 'azb')
e = 0.3; lean((-e, -e), (L + e, -e), (U1, V0), (U0, V0), (0, -1)); lean((-e, D + 0.0), (-e, -e), (U0, V0), (U0, V1), (-1, 0)); lean((L + e, -e), (L + e, D), (U1, V1), (U1, V0), (1, 0)); lean((L + e, D), (-e, D), (U0, V1), (U1, V1), (0, 1))
s.face('metal', [(L, 11.5, 5.02), (L, 20.9, 5.02), (50.7, 20.9, 4.9), (50.7, 11.5, 4.9)], ZINC, (0.1, 0, 1)); H.roofs += [dict(p=[(0, 0), (L, 0), (L, D), (0, D)], y=5.2), dict(p=NICHE, y=4.95)]
for l in (Line((-e, -e), (L + e, -e), (0, -1)), Line((-e, -e), (-e, D), (-1, 0)), Line((L + e, -e), (L + e, D), (1, 0)), Line((50.7, 11.5), (50.7, 20.9), (1, 0))): l.block(s, 'metal', 0, l.L, -0.35, 0.02, 4.8, 4.96, dim(ZINC, 0.85), 't')
l = Line((0, D), (L, D), (0, 1)); skin(l, 'plaster', 0, 6.8, 3.7, 4.85, PALE_, vary=0.03); skin(l, 'plaster', 6.8, MAIN - 2.25, LOWY, 4.95, PALE_, vary=0.03); skin(l, 'plaster', MAIN + 2.25, 40.6, LOWY, 4.95, PALE_, vary=0.03)

# the great hall's walls: half pillars between tall small-paned windows, a heavy block at each corner, the plain band and the eaves over them
W0, W1, EAVE = 6.35, 11.0, 12.05
UP = [Line((U0, V0), (U1, V0), (0, -1)), Line((U0, V0), (U0, V1), (-1, 0)), Line((U1, V0), (U1, V1), (1, 0)), Line((U0, V1), (U1, V1), (0, 1))]
BAYS = {}
for l in UP:
    c, n = 2.3, 14 if l.L > 40 else 10; w = (l.L - 2 * c) / n; X = [c + w * (i + 0.5) for i in range(n)]; BAYS[id(l)] = X; hw = w / 2 - 0.42
    pierced(l, 0, l.L, 5.3, EAVE, [(x - hw, x + hw, W0, W1) for x in X], 'plaster', GRAN, 0.3, 0x6b4a4c, 0x7f97a6, 0.3, hw * 2 / 3, vary=0.03)
    for x in X:
        for y in np.arange(W0 + 0.78, W1 - 0.2, 0.78): l.block(fine, 'paint', x - hw, x + hw, -0.3, -0.24, y - 0.025, y + 0.025, 0x6b4a4c, 'iaz')
        l.block(s, 'stone', x - hw - 0.04, x + hw + 0.04, 0, 0.1, W0 - 0.12, W0, 0xb9aca8, 'i')
    for i in range(n + 1): x = c + w * i; l.block(s, 'plaster', x - 0.36, x + 0.36, 0, 0.34, 5.35, EAVE - 0.35, PILL, 'ib'); l.block(s, 'plaster', x - 0.44, x + 0.44, 0, 0.42, EAVE - 0.35, EAVE - 0.1, dim(PILL, 1.1), 'i')
    for a, b in ((0, c - 0.5), (l.L - c + 0.5, l.L)): l.block(s, 'plaster', a, b, 0, 0.26, 5.35, EAVE - 0.1, dim(GRAN, 0.97), 'ib')
    l.block(s, 'plaster', -0.3, l.L + 0.3, 0, 0.42, EAVE - 0.1, 12.5, dim(GRAN, 1.06), 'i'); l.block(s, 'metal', -0.75, l.L + 0.75, 0, 0.8, 12.5, 12.95, 0x555560, 'i')
up = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]; storey(up, 5.2)
# its roof: four slopes up to the lantern, which has a low red brick foot and a hipped roof of its own
M0, M1, N0, N1 = 10.2, 38.4, 9.8, 22.4; o = 0.8; R0, R1, B1, RT = 13.0, 14.0, 14.75, 15.9
q = [(U0 - o, V0 - o), (U1 + o, V0 - o), (U1 + o, V1 + o), (U0 - o, V1 + o)]; m = [(M0, N0), (M1, N0), (M1, N1), (M0, N1)]
r = 5.4; mm = (N0 + N1) / 2; RA, RB = (M0 + r, mm), (M1 - r, mm); me = [(M0 - 0.4, N0 - 0.4), (M1 + 0.4, N0 - 0.4), (M1 + 0.4, N1 + 0.4), (M0 - 0.4, N1 + 0.4)]
def seams(a, b, c, d, y0, y1):
    n = max(1, round(math.dist(a, b) / 1.3))
    for i in range(1, n): fine.bar('metal', (*lerp(a, b, i / n), y0 + 0.02), (*lerp(d, c, i / n), y1 + 0.02), 0.04, 0.05, dim(ZINC, 0.88), 'azb')
for i in range(4):
    j = (i + 1) % 4; n = [(0, -1), (1, 0), (0, 1), (-1, 0)][i]; c = dim(ZINC, (1.0, 0.96, 1.03, 0.98)[i]); s.face('metal', [(*q[i], R0 - 0.05), (*q[j], R0 - 0.05), (*m[j], R1), (*m[i], R1)], c, (*n, 9)); seams(q[i], q[j], m[j], m[i], R0 - 0.05, R1)
    H.roofs.append(dict(p=[q[i], q[j], m[j], m[i]], y=slope((*q[i], R0), (*q[j], R0), (*m[j], R1)))); l = Line(m[i], m[j], n); skin(l, 'brick', 0, l.L, R1 - 0.1, B1 + 0.05, BRICK, vary=0.05); l.block(s, 'metal', -0.4, l.L + 0.4, -0.3, 0.42, B1, B1 + 0.14, 0x555560, 'it')
    if l.L < 15: [l.block(s, 'glass', x, x + 1.6, 0, 0.03, R1 + 0.2, B1 - 0.1, 0x7f97a6, 'i') for x in np.arange(0.9, l.L - 1.8, 2.3)]
    T = [me[i], me[j], *((RB, RA) if i == 0 else (RB,) if i == 1 else (RA, RB) if i == 2 else (RA,))]; s.face('metal', [(*p, B1 + 0.13 if x < 2 else RT) for x, p in enumerate(T)], c, (*n, 4)); H.roofs.append(dict(p=T, y=slope((*T[0], B1), (*T[1], B1), (*T[2], RT))))
    if len(T) == 4: seams(*T, B1 + 0.13, RT)
    upto(l, 0, l.L, R1 + 0.2)
s.bar('metal', (*RA, RT), (*RB, RT), 0.12, 0.08, dim(ZINC, 0.85))
for u, v in ((4.0, 4.4), (4.0, 28.0), (43.0, 4.2), (43.0, 28.0), (15.5, 27.4), (29.5, 27.4), (15.5, 5.0), (34.0, 5.4), (6.6, 16.0), (17.8, mm), (29.6, mm)):
    y = 13.2 if v != mm else RT - 0.1; s.lathe('metal', u, v, [(0.24, y), (0.24, y + 0.8), (0.42, y + 0.82), (0.42, y + 1.05), (0.3, y + 1.15)], 0xe3e5e7, 9)
l = Line((4.6, V0), (4.6, V1), (-1, 0)); letters(s, l, l.at(4.6, SIDE), 13.42, 'TARTU TURG', 1.5, 0xfdfcf8, 0, 'lamp', 0.18, HEAVY, back=0x9a9ca0, side=0xd9d9d6)
for v in np.arange(SIDE - 5, SIDE + 5.1, 1.25): s.bar('metal', (4.62, v, 13.15), (4.62, v, 14.5), 0.05, 0.05, 0x6b6e75)

# the bronze pig before the doors, on its block of granite (Mati Karmin, 2008)
PU, PV = MAIN + 0.6, -9.4; s.box('stone', PU - 1.9, PU + 1.9, PV - 1.5, PV + 1.5, 0.7, 1.22, 0xa8867d, 'b'); s.box('stone', PU - 1.15, PU + 1.15, PV - 0.6, PV + 0.6, 1.2, 2.15, 0x9c7068, 'b'); post(PU, PV, 1.2, 0.65, 3.3)
class Here: k = s; P = staticmethod(lambda u, v: (u, v)); D = staticmethod(lambda w: w)
F = Field((-1.35, -0.5, -0.04), (1.35, 0.5, 1.25), 0.045); F.egg((0.05, 0, 0.72), (0.78, 0.36, 0.38), 0.06); F.egg((-0.5, 0, 0.74), (0.4, 0.35, 0.37), 0.08); F.egg((0.78, 0, 0.78), (0.34, 0.25, 0.27), 0.1)
F.limb([(0.95, 0, 0.74), (1.2, 0, 0.66)], [0.17, 0.11], 0.05)
for g in (-1, 1):
    F.limb([(0.85, 0.15 * g, 0.98), (1.0, 0.24 * g, 1.1), (1.08, 0.26 * g, 0.98)], [0.07, 0.06, 0.03], 0.03)
    for x in (0.5, -0.62): F.limb([(x, 0.2 * g, 0.5), (x + 0.03, 0.21 * g, 0.24), (x - 0.01, 0.21 * g, 0.03)], [0.16, 0.085, 0.075], 0.05)
F.limb([(-0.88, 0, 0.86), (-1.0, 0.05, 0.93), (-0.98, -0.04, 1.02)], [0.05, 0.035, 0.03], 0.02)
V, T = F.mesh(1500, 1); V = np.array(V); put(Here, 'plaster', 0x7a5a48, np.stack([PU + V[:, 0], PV + V[:, 1], 2.15 + V[:, 2]], 1), T, 0.05)

# ---------------------------------------------------------------- inside: floors and ceilings
A0, A1, C0, C1 = U0 + 0.45, U1 - 0.45, V0 + 0.45, V1 - 0.45                              # (the hall's walls)
G0, G1, J0, J1 = 6.6, 40.6, 6.3, 26.0; GX = [G0 + 34 * i / 7 for i in range(8)]; GV = [J0 + 19.7 * i / 3 for i in range(4)]       # (the upper floor's edge, its pillars)
GAL, UNDER = 5.4, 5.08; ROOM, NAVE = box(A0, C0, A1, C1), box(G0, J0, G1, J1)
Q0, Q1, S0, S1, YS, SKY = 10.4, 38.2, 10.0, 22.2, 6.35, 13.95                            # (the light over the middle: its opening, how high the boarded slopes begin, its own ceiling)
CREAM, OXBLOOD, SLATE_, ASH, BOARDS = 0xe3d9c6, 0x6b2f2a, 0x55565b, 0xc7a273, 0xf4f1ea
STALLS = [(9.8, 20.4, 10.6, 13.2), (26.8, 37.4, 10.6, 13.2), (9.8, 20.4, 19.1, 21.7), (26.8, 37.4, 19.1, 21.7)]
RED = unary_union([*[box(a - 0.42, c - 0.42, b + 0.42, d + 0.42).difference(box(a, c, b, d)) for a, b, c, d in STALLS], NAVE.buffer(0.3, join_style=2).difference(NAVE)])
hall(ROOM, None, CREAM, None, size=1.3, cy=CL); tiles(k, 'lit glazed', ROOM.difference(RED), FL, 1.3, CREAM, 1); tiles(k, 'lit glazed', RED, FL, 1.3, OXBLOOD, 1)
WAYS = [box(MAIN - 5.0, 0, MAIN + 5.0, C0), box(0, SIDE - 2.6, A0, SIDE + 2.6), box(A1, SIDE - 3.4, 50.4, SIDE + 3.4)]
for w in WAYS: hall(w, 'lit glazed', CREAM, WHITE, size=1.3, cy=LOW)
RX, RY1 = MAIN, 34.7                                                          # (the ramp down to the fish)
rp = slope((0, C1, FL), (1, C1, FL), (0, RY1, FF)); ramp = box(RX - 2.25, C1, RX + 2.25, RY1); deep = ramp.intersection(MID)
hall(ramp, 'lit quarry', 0xb9aea2, None, size=1.1, plane=rp, first=True, cy=4.85)
WET = 0xb9c6c8
with level(FF, 4.85, 3.4): hall(MID.difference(ramp), 'lit glazed', WET, WHITE, size=1.0, csize=1.5); hall(box(6.8, 36.2, 13.2, 41.8), 'lit glazed', WET, WHITE, size=1.0, cy=3.45, csize=1.5); tiles(k, 'lit render', deep, 4.85, 1.5, WHITE, -1)
tiles(k, 'lit render', ramp.difference(MID), LOW, 1.4, WHITE, -1)
H.base = [([(0, 0), (L, 0), (L, D), (0, D)], FL, CL), (NICHE, FL, LOW), (FISH, FF, 3.5)]
H.dig += [(box(0.6, 0.6, L - 0.6, D), 0.95), (box(L, 12.2, 49.8, 20.2), 0.6), (Polygon(FISH).buffer(-0.4, join_style=2), 0.8)]
shine((A0, C0, A1, C1), CL, FL, 0.4, 7); shine((13.2, D, 35.0, 42.1), 4.85, FF, 0.5, 5)

# ---------------------------------------------------------------- the great hall's walls: white, the tall windows at its two ends, boarded slopes up to the light
def way(l, s_, w, y1, deep, col=WHITE):
    P_ = head(s_, w, FL - 0.05, y1, 0, None); edge(k, l, P_, -deep, 0, 'lit render', col); l.block(k, 'lit wood', s_ - w / 2 - 0.22, s_ - w / 2, 0, 0.08, FL, y1 + 0.2, SLATE_, 'ib'); l.block(k, 'lit wood', s_ + w / 2, s_ + w / 2 + 0.22, 0, 0.08, FL, y1 + 0.2, SLATE_, 'ib'); l.block(k, 'lit wood', s_ - w / 2, s_ + w / 2, 0, 0.08, y1, y1 + 0.2, SLATE_, 'iaz')
    return Polygon(P_)
IN = [Line((A0, C0), (A1, C0), (0, 1)), Line((A0, C0), (A0, C1), (1, 0)), Line((A1, C0), (A1, C1), (-1, 0)), Line((A0, C1), (A1, C1), (0, -1))]
gap = [(IN[0].at(MAIN, 0), 10.0), (IN[1].at(0, SIDE), 5.2), (IN[2].at(0, SIDE), 6.8), (IN[3].at(RX, 0), 4.5)]
rise = lambda v: min(CL, YS + (CL - YS) * max(0.0, min(v - J0 + 1.5, J1 + 1.5 - v)) / (S0 - J0 + 1.5))                             # (how high the boards are at v)
for n, (l, o_) in enumerate(zip(IN, UP)):
    c_, w_ = gap[n]; holes = [way(l, c_, w_, LOW if n < 3 else 4.3, 0.1 if n else C0 - 0.05)]
    if n in (1, 2):                                          # (small panes, the lowest of yellow glass)
        X = BAYS[id(o_)]; w = X[1] - X[0]; V_ = [(x - 0.45, l.p(x - 0.45)[1]) for x in X]
        for x, v in V_:
            t = rise(v) - 0.35; t = min(W1, t - 0.4 if t < W1 else t)
            if t > W0 + 1.6: holes += [pane(k, l, x, w - 0.95, W0, W0 + 0.93, 0, None, 0.4, 'lit render', WHITE, 3, 0.93, 0xe9d79a, 0.8, 0xdfe0dd, rosy=0.0), pane(k, l, x, w - 0.95, W0 + 0.98, t, 0, None, 0.4, 'lit render', WHITE, 3, 0.93, 0xe2ebfa, 2.6 if n != 1 else 4.4, 0xdfe0dd, rosy=0.12)]
        a_, b_ = sorted((l.at(0, J0 - 1.5), l.at(0, J1 + 1.5))); q_, r_ = sorted((l.at(0, S0), l.at(0, S1))); high = Polygon([(a_, GAL), (b_, GAL), (b_, YS), (r_, CL), (q_, CL), (a_, YS)])
        plate(k, l, high.difference(unary_union(holes)), 'lit render', WALLC, 2.0)
    gone = unary_union(holes); plate(k, l, rect(0, l.L, FL + 0.01, UNDER - 0.02).difference(gone), 'lit render', WALLC, 1.9)
    for a, b in ((0, c_ - w_ / 2 - 0.22), (c_ + w_ / 2 + 0.22, l.L)): l.block(k, 'lit render', a, b, 0, 0.06, FL - 0.04, FL + 0.16, SLATE_, 'iazb'); both(l.p(a), l.p(b), l.n, TOP)
# the ceiling: boards up from over the stalls, level at the two ends, the raised light with its windows, white trusses across it
nb = 12
for v0, v1 in ((J0 - 1.5, S0), (J1 + 1.5, S1)):
    g = 1 if v1 > v0 else -1; l = Line((A0, v0), (A1, v0), (0, g)); l.sheet(k, 'lit render', 0, l.L, GAL, YS, BOARDS, 0.0); m_ = (0, g * (CL - YS), -abs(v1 - v0)); w_ = math.hypot(*m_[1:]); m_ = (0, m_[1] / w_, m_[2] / w_)
    for i in range(nb):
        a, b = A0 + (A1 - A0) * i / nb, A0 + (A1 - A0) * (i + 1) / nb; mv, my = (v0 + v1) / 2, (YS + CL) / 2
        k.face('lit boards', [(a, v0, YS), (b, v0, YS), (b, mv, my), (a, mv, my)], BOARDS, m_); k.face('lit boards', [(a, mv, my), (b, mv, my), (b, v1, CL), (a, v1, CL)], BOARDS, m_)
tiles(k, 'lit boards', unary_union([box(A0, S0, Q0, S1), box(Q1, S0, A1, S1)]), CL, 1.9, BOARDS, -1); tiles(k, 'lit render', box(Q0, S0, Q1, S1), SKY, 2.4, WHITE, -1)
TR = [float(x) for x in np.linspace(Q0 + 2.6, Q1 - 2.6, 6)]
for l, m_ in ((Line((Q0, S0), (Q1, S0), (0, 1)), 1), (Line((Q0, S1), (Q1, S1), (0, -1)), 1), (Line((Q0, S0), (Q0, S1), (1, 0)), 0), (Line((Q1, S0), (Q1, S1), (-1, 0)), 0)):
    mids = [l.at((a + b) / 2, 0) for a, b in zip(TR, TR[1:])] if m_ else [l.at(0, v) for v in (13.4, 18.8)]
    plate(k, l, rect(0, l.L, CL, SKY).difference(unary_union([pane(k, l, x, 2.9, CL + 0.55, SKY - 0.35, 0, None, 0.14, 'lit render', WHITE, 6, 0.7, 0xdce8fb, 5.0, 0xf0efeb, rosy=0.05) for x in mids])), 'lit render', WHITE, 2.4)
for u in TR:
    for y in (CL + 0.12, SKY - 0.2): k.bar('lit metal', (u, S0, y), (u, S1, y), 0.15, 0.15, 0xf1f0ec)
    Z = np.linspace(S0, S1, 9)
    for i in range(8): y0, y1 = (CL + 0.15, SKY - 0.22) if i % 2 == 0 else (SKY - 0.22, CL + 0.15); k.bar('lit metal', (u, float(Z[i]), y0), (u, float(Z[i + 1]), y1), 0.09, 0.09, 0xf1f0ec)
# the ways in: their side walls
for l, y0, y1 in ((Line((0, SIDE - 2.6), (A0, SIDE - 2.6), (0, 1)), FL, LOW), (Line((0, SIDE + 2.6), (A0, SIDE + 2.6), (0, -1)), FL, LOW), (Line((A1, SIDE - 3.4), (50.4, SIDE - 3.4), (0, 1)), FL, LOW), (Line((A1, SIDE + 3.4), (50.4, SIDE + 3.4), (0, -1)), FL, LOW),
                  (Line((RX - 2.25, C1), (RX - 2.25, D + 0.25), (1, 0)), FF, 4.85), (Line((RX + 2.25, C1), (RX + 2.25, D + 0.25), (-1, 0)), FF, 4.85), (Line((MAIN - 5, 0), (MAIN - 5, C0), (1, 0)), FL, LOW), (Line((MAIN + 5, 0), (MAIN + 5, C0), (-1, 0)), FL, LOW)):
    inner(k, l, 0, l.L, y0, y1, 'lit render', WALLC, 1.5, (1.9,)); both(l.p(0), l.p(l.L), l.n, TOP)
for l, d, w in ((Line((0.06, SIDE - 2.6), (0.06, SIDE + 2.6), (1, 0)), 'Vabaduse', 5.2), (Line((50.34, SIDE - 3.4), (50.34, SIDE + 3.4), (-1, 0)), 'the goods end', 6.8)):       # (the wall round each open door, from inside)
    c_, h = l.L / 2, DR[d]['w'] / 2; plate(k, l, rect(0, l.L, FL, LOW).difference(rect(c_ - h, c_ + h, FL - 1, DR[d]['head'])), 'lit render', WHITE, 1.4)
strip(k, (MAIN - 3.8, 1.05), (MAIN + 3.8, 1.05), LOW - 0.02, 0.16, 2.4); strip(k, (1.2, SIDE - 1.8), (1.2, SIDE + 1.8), LOW - 0.02, 0.16, 2.4); strip(k, (47.6, SIDE - 2.6), (47.6, SIDE + 2.6), LOW - 0.02, 0.16, 2.6); strip(k, (RX - 1.4, 31.4), (RX + 1.4, 31.4), LOW - 0.02, 0.14, 2.4)

# over the stalls round the hall: a low white ceiling on grey pillars, along its edge a deep fascia of pale wood between two lines of light, the sellers' names on it
ringy = ROOM.difference(NAVE); tiles(k, 'lit render', ringy, UNDER, 1.6, 0xf1efe9, -1); tiles(k, 'lit render', ringy.difference(box(A0, C0, A1, J0 - 1.5)).difference(box(A0, J1 + 1.5, A1, C1)), GAL, 2.2, 0xd9d4ca, 1); H.under.append((ringy, UNDER))
NAMES = [('KÖÖGIVILI', 'MESI', 'PUUVILI', 'JUUST'), ('MARJAD', 'TALUTURG', 'LEIB JA SAI', 'HOIDISED'), ('LIHA', 'KOHVIK'), ('LILLED', 'KALA')]
for l, nm in zip((Line((G0, J0), (G1, J0), (0, 1)), Line((G0, J1), (G1, J1), (0, -1)), Line((G0, J0), (G0, J1), (1, 0)), Line((G1, J0), (G1, J1), (-1, 0))), NAMES):
    n = round(l.L / 2.4)
    for i in range(n): a, b = l.L * i / n, l.L * (i + 1) / n; l.sheet(k, 'lit wood', a, b, 4.84, 5.72, ASH, 0.34); l.sheet(k, 'lit wood', a, b, 4.84, 5.1, ASH, 0.0) if False else None
    l.block(k, 'lit wood', 0, l.L, -0.1, 0.34, 4.8, 4.84, dim(ASH, 0.9), 'iazt'); l.block(k, 'lit wood', 0, l.L, -0.1, 0.34, 5.72, 5.76, dim(ASH, 0.9), 'iazb'); l.sheet(k, 'lit wood', 0, l.L, 4.84, UNDER, dim(ASH, 0.8), -0.1)
    for y in (4.74, 5.76): l.block(k, 'lamp', 0.1, l.L - 0.1, 0.3, 0.37, y, y + 0.06, 0xfff4e0, 'azb' if y > 5 else 'azt', lit=True)
    for i in range(round(l.L / 1.7)): p = l.p(l.L * (i + 0.5) / round(l.L / 1.7), 0.5); H.lamps += [(*p, 4.7, 1.9), (*p, 5.9, 1.5)]
    for i, w in enumerate(nm): letters(k, l, l.L * (i + 0.5) / len(nm), 5.08, w, 0.36, 0xfffdf6, 0.37, 'lamp', 0, BOLD, True)
PIL = [(u, v) for u in GX for v in (J0, J1)] + [(u, v) for u in (G0, G1) for v in GV[1:-1]]
for u, v in PIL: k.box('lit render', u - 0.29, u + 0.29, v - 0.29, v + 0.29, FL, UNDER, SLATE_, 'tb'); k.box('lit metal', u - 0.31, u + 0.31, v - 0.31, v + 0.31, FL, FL + 0.2, STEEL, 'b'); post(u, v, 0.3, 0.3, GAL)
for v0, v1 in ((C0 + 0.6, C0 + 9), (12, 20.4), (C1 - 9, C1 - 0.6)):
    for u in (4.6, 42.7): strip(k, (u, v0), (u, v1), UNDER - 0.01, 0.13, 1.1)
for i in range(7):
    for v in (4.3, 28.0): strip(k, (GX[i] + 0.7, v), (GX[i + 1] - 0.7, v), UNDER - 0.01, 0.13, 1.3)
for u in TR: H.lamps += [(u, 13.2, CL - 0.3, 7.0), (u, 19.0, CL - 0.3, 7.0)]; [k.lathe('lamp', u, v, [(0.0, CL - 0.08), (0.24, CL - 0.05), (0.24, CL + 0.04)], 0xfff6e6, 10) for v in (13.2, 19.0)]
# the great pictures of plates that hang down the middle of the hall
for i, u in enumerate((TR[0], TR[2], TR[3], TR[5])):
    for g in (-1, 1): l = Line((u + g * 0.02, SIDE - 1.6), (u + g * 0.02, SIDE + 1.6), (g, 0)); paint(l, 0, l.L, 8.3, 10.38, ART[f'plate{i}'], 0.0)
    for v in (SIDE - 1.45, SIDE + 1.45): k.bar('lit metal', (u, v, 10.38), (u, v, CL + 0.12), 0.02, 0.02, STEEL, 'az')
# a stair up in the corner by the goods' end
x0, x1, y0_, n_ = 42.6, A1 - 0.05, 27.6, 18; h_, t_ = (UNDER - FL) / n_, 0.3
for i in range(n_): v = 22.0 + i * t_; k.box('lit terrazzo', x0, x1, v, v + t_, FL + h_ * max(0, i - 1), FL + h_ * (i + 1), 0xb5afa6, 'b')
k.bar('lit wood', (x0 + 0.05, 22.0, FL + 1.0), (x0 + 0.05, 22 + n_ * t_, UNDER + 0.9), 0.07, 0.07, WOOD); post((x0 + x1) / 2, 24.7, (x1 - x0) / 2, 2.75, GAL)

# ---------------------------------------------------------------- the stalls: crates and cartons, heaps over them
BALL = dict(apples=0xc04a36, tomatoes=0xc8402c, greens=0x5a8440, cabbage=0xbfd09a, carrots=0xd98440, potatoes=0xb89c6e, citrus=0xe5a23c, onions=0xbb8042, beets=0x76304a, berries=0x4a3c5e, pumpkins=0xd6802f, cucumbers=0x4a7a3c)
def bay(l, a, b, d, kind, seed):
    """A seller's metre: what stands under the table, a heap that leans to whoever comes by, more behind it."""
    r = random.Random(seed); y = FL + 0.6 + 0.05 * r.random(); t = FL + 1.12 + 0.14 * r.random(); q = r.random(); m = (a + b) / 2
    if q < 0.4: n_ = r.choice(('crate', 'crate', 'crate2')); [paint(l, a + 0.02, b - 0.02, FL + z, FL + z + 0.3, ART[n_], d) for z in (0.0, 0.3)]
    elif q < 0.75: paint(l, a + 0.02, m - 0.01, FL, FL + 0.3, ART['carton'], d); paint(l, m + 0.01, b - 0.02, FL, FL + 0.3, ART['carton2'], d - 0.03); paint(l, a + 0.02, b - 0.02, FL + 0.31, FL + 0.6, ART['carton3'], d - 0.02)
    else: paint(l, a, b, FL + 0.06, FL + 0.6, ART['wood'], d - 0.02); l.block(k, 'lit wood', a + 0.3, b - 0.3, d - 0.02, d + 0.02, FL + 0.4, FL + 0.44, 0x4a3a2c, 'i')
    e = r.choice((0x24252a, 0x24252a, 0x8c6a42, 0x3a6b46)); l.block(k, 'lit render', a + 0.02, b - 0.02, d - 0.05, d, y, y + 0.13, e, 'b')
    n = l.N; slant = (n[0] * 0.5, n[1] * 0.5, 0.86); md = d - 0.62; lay(lambda p, q: l.P(a + (b - a) * p, d - 0.05 - (0.57 * q), y + 0.09 + 0.26 * q), ART[kind], b - a, 0.6, k, 1.4, out=slant)
    k2 = r.choice(list(BALL)); lay(lambda p, q: l.P(a + (b - a) * p, md - 0.06 - (md - 0.06) * q, y + 0.42 + (t - y - 0.32) * q), ART[k2], b - a, 0.7, k, 1.4, out=slant); l.block(k, 'lit render', a, b, md - 0.06, md, y + 0.3, y + 0.46, e, 'bz')
    for s_ in (a, b): k.face('lit render', [l.P(s_, d - 0.02, y), l.P(s_, d - 0.02, y + 0.1), l.P(s_, 0, t + 0.08), l.P(s_, 0, y)], e, (l.d[0] * (1 if s_ == b else -1), l.d[1] * (1 if s_ == b else -1), 0))
    big = dict(pumpkins=0.17, cabbage=0.15, berries=0.0, greens=0.0, carrots=0.0, cucumbers=0.0).get(kind, 0.085)
    if big:
        for j in range(3 if big > 0.1 else 5): z = r.random(); p = l.p(a + 0.14 + (b - a - 0.28) * r.random(), d - 0.16 - 0.4 * z); h_ = y + 0.12 + 0.22 * z; k.lathe('lit render', *p, [(big * 0.8, h_), (big, h_ + big * 0.6), (big * 0.62, h_ + big * 1.3), (0.0, h_ + big * 1.55)], dim(BALL[kind], 0.9 + 0.25 * r.random()), 7, cap=False)
    elif kind == 'greens': [leaves(k, *l.p(a + 0.25 + 0.5 * i, d - 0.35), y + 0.1, 0.34, 6) for i in range(2)]
KINDS = [('potatoes', 'carrots', 'beets', 'cabbage', 'greens', 'onions', 'cucumbers', 'tomatoes', 'pumpkins'), ('apples', 'citrus', 'berries', 'tomatoes', 'apples', 'citrus', 'greens', 'cucumbers', 'berries'),
         ('greens', 'pumpkins', 'onions', 'apples', 'potatoes', 'cabbage', 'carrots', 'beets', 'tomatoes'), ('berries', 'apples', 'greens', 'citrus', 'tomatoes', 'berries', 'cucumbers', 'pumpkins', 'apples')]
for i, (u0, u1, v0, v1) in enumerate(STALLS):
    m = (v0 + v1) / 2; post((u0 + u1) / 2, m, (u1 - u0) / 2 + 0.08, (v1 - v0) / 2 + 0.05, FL + 2.0); d = (v1 - v0) / 2; n = 9; w = (u1 - u0) / n
    for g in (-1, 1):
        l = Line((u0, m), (u1, m), (0, g))
        for j in range(n): bay(l, w * j, w * (j + 1), d, KINDS[i][(j + (4 if g > 0 else 0)) % 9], 100 * i + 10 * j + g)
    for u, g in ((u0, -1), (u1, 1)): l = Line((u, v0 + 0.1), (u, v1 - 0.1), (g, 0)); paint(l, 0, l.L, FL, FL + 0.62, ART['wood'], 0.01); l.sheet(k, 'lit wood', 0, l.L, FL + 0.62, FL + 1.0, ASH, 0.0)
    for u in (u0 + 2.6, u1 - 2.6):                           # (scales and jars on a small table in the middle)
        k.box('lit wood', u - 0.5, u + 0.5, m - 0.24, m + 0.24, FL + 0.9, FL + 1.42, ASH, 'b'); k.box('lit metal', u - 0.18, u + 0.18, m - 0.15, m + 0.15, FL + 1.42, FL + 1.52, 0xd5d8da, 'b'); k.bar('lit metal', (u, m, FL + 1.5), (u, m, FL + 1.95), 0.05, 0.05, STEEL, 'az'); k.box('lit metal', u - 0.14, u + 0.14, m - 0.03, m + 0.03, FL + 1.95, FL + 2.12, 0x3a3c40, '')
GRID = {'LIHA': 'meat', 'SUITSULIHA': 'smoke', 'LINNULIHA': 'meat', 'JUUST': 'cheese', 'LEIB JA SAI': 'bread', 'HAPUKAPSAS': 'cheese', 'MESI': 'honey', 'HOIDISED': 'honey', 'KOHVIK': 'bread', 'VÄRSKE KALA': 'fish', 'RÄIM  KILU  AHVEN': 'fish', 'SUITSUKALA': 'smoke'}
def coldbar(l, a, b, name, o0=1.15, o1=1.95, back='jars', y=None):
    """A stall along the wall: a steel counter, what lies in it under glass, behind it a wall of shelves (back: which) and a wooden board with its name between two lines of light."""
    y = H.floor if y is None else y; l.block(k, 'lit wood', a, b, o0, o1, y, y + 0.72, 0x6a6460, 'b'); l.block(k, 'lit metal', a, b, o0, o1 + 0.02, y + 0.72, y + 0.8, 0xc3c7c9, 'b'); l.block(k, 'lit metal', a, b, o0, o0 + 0.22, y + 0.8, y + 1.3, 0xc3c7c9, 'b')
    n = max(1, round((b - a) / 3.4)); w = (b - a) / n; c = l.N
    for i in range(n): lay(lambda p, q, i=i: l.P(a + w * (i + (p if l.r else 1 - p)), o1 - 0.05 - (o1 - o0 - 0.3) * q, y + 0.82 + 0.24 * q), ART[GRID[name]], w, 0.8, k, 1.7, out=(c[0] * 0.3, c[1] * 0.3, 0.95))
    l.sheet(k, 'clear', a, b, y + 0.8, y + 1.2, 0x9fb4b8, o1 - 0.01); l.block(k, 'lit metal', a, b, o1 - 0.3, o1, y + 1.2, y + 1.23, 0xd5d8da, ''); k.bar('lamp', l.P(a + 0.1, o0 + 0.3, y + 1.27), l.P(b - 0.1, o0 + 0.3, y + 1.27), 0.05, 0.05, 0xfff3e2); H.lamps.append((*l.p((a + b) / 2, o1 + 0.3), y + 1.5, 1.6))
    yb = y + 2.3; l.block(k, 'lit glazed', a, b, 0, 0.1, y + 0.17, yb, 0xd9dbd4, 'ib'); m = max(1, round((b - a) / 3.4)); w_ = (b - a) / m
    for i in range(m):
        if back == 'steel': l.sheet(k, 'lit metal', a + w_ * i + 0.05, a + w_ * (i + 1) - 0.05, y + 0.95, y + 1.7, 0xb9bdc0, 0.12); paint(l, a + w_ * (i + 0.5) - 0.32, a + w_ * (i + 0.5) + 0.32, y + 1.38, y + 2.22, ART['pigsheet' if i % 2 == 0 else 'sheet'], 0.14)
        else: paint(l, a + w_ * i + 0.05, a + w_ * (i + 1) - 0.05, y + 1.0, yb - 0.04, ART[back if i % 2 == 0 else 'jars'], 0.12, lit=True, tint=0xc8c0b4)
    f = min(3.05, (H.ceil if H.ceil < 6 else UNDER) - y - 0.12); l.block(k, 'lit wood', a, b, 0, 0.42, yb, y + f, ASH, 'b'); l.block(k, 'lamp', a + 0.1, b - 0.1, 0.36, 0.45, yb - 0.05, yb, 0xfff4e0, 'azt', lit=True); H.lamps += [(*l.p(a + (b - a) * (i + 0.5) / m, 0.75), yb - 0.1, 1.5) for i in range(m)]
    letters(k, l, (a + b) / 2, yb + (f - 2.3 - 0.3) / 2, name, 0.3, 0xfffdf6, 0.45, 'lamp', 0, BOLD, True); post(*l.p((a + b) / 2, (o0 + o1) / 2), (b - a) / 2, (o1 - o0) / 2 + 0.05, y + 1.6, l.d); both(l.p(a, o1), l.p(b, o1), l.n, y + 2.0)
a_, b_, c_, d_ = IN
for l, x0_, x1_, nm, bk in ((a_, 1.0, 7.4, 'LIHA', 'steel'), (a_, 8.0, 15.0, 'SUITSULIHA', 'steel'), (a_, 27.6, 34.2, 'LINNULIHA', 'steel'), (a_, 34.8, 41.4, 'JUUST', 'jars'),
                            (d_, 0.8, 6.2, 'LEIB JA SAI', 'pumps'), (d_, 6.8, 12.2, 'HAPUKAPSAS', 'jars'), (d_, 12.8, 18.2, 'MESI', 'jars'), (d_, 24.6, 31.4, 'HOIDISED', 'pumps')): coldbar(l, x0_, x1_, nm, back=bk)
# coffee in one corner, flowers in the other
for u, v in ((4.4, 24.0), (4.5, 27.0), (4.3, 8.2)): cafe(k, u, v, ASH, 3)
coldbar(b_, 23.6, 27.9, 'KOHVIK', 0.5, 1.15)
for i, (u, v) in enumerate(((43.4, 4.6), (43.4, 6.4), (43.3, 8.2), (43.4, 10.0))):
    k.lathe('lit metal', u, v, [(0.24, FL), (0.3, FL + 0.55), (0.0, FL + 0.5)], 0x4a4d52, 9, cap=False); post(u, v, 0.45, 0.6, FL + 1.3); leaves(k, u, v, FL + 0.35, 0.7, 7)
    for j in range(11): a = j * 2.4; r = 0.06 + 0.035 * j; k.lathe('lit render', u + r * math.cos(a), v + r * math.sin(a), [(0.03, FL + 0.95), (0.085, FL + 1.03 + 0.1 * rnd.random()), (0.0, FL + 1.16)], ((0xe8a0b0, 0xf3e6d0), (0xe6c25c, 0xf0dca0), (0xb98ab8, 0xe6d4e4), (0xc9503f, 0xf0c0b0))[i][j % 2], 6, cap=False)
board(k, d_, d_.at(RX, 0), 4.72, 'KALA', 0.24, ASH, 0xfffdf6, 0.08, 0.7, 0.08, 'lit render', tall=0.34)

# ---------------------------------------------------------------- the fish hall: pale tiles, ice on the counters, the ramp's walls
with level(FF, 4.85, 3.4):
    x0, x1, y0, y1 = 13.45, 34.75, D + 0.25, 41.85; Q = [Line((x0, y0), (x1, y0), (0, 1)), Line((x1, y0), (x1, y1), (-1, 0)), Line((x0, y1), (x1, y1), (0, -1)), Line((x0, y0), (x0, y1), (1, 0))]
    op = [rect(RX - 2.25 - x0, RX + 2.25 - x0, FF - 1, LOW), Polygon(), Polygon(), rect(36.2 - y0, 41.7 - y0, FF - 1, 3.4)]
    for l, g in zip(Q, op): plate(k, l, rect(0, l.L, FF + 0.01, FF + 2.2).difference(g), 'lit glazed', 0xd5e0e0, 1.5); plate(k, l, rect(0, l.L, FF + 2.2, 4.83).difference(g), 'lit render', 0xe9ecea, 1.5)
    both(Q[0].p(0), Q[0].p(RX - 2.25 - x0), (0, 1), 5.2); both(Q[0].p(RX + 2.25 - x0), Q[0].p(Q[0].L), (0, 1), 5.2); both(Q[1].p(0), Q[1].p(Q[1].L), (1, 0), 5.2); both(Q[2].p(0), Q[2].p(Q[2].L), (0, 1), 5.2); both(Q[3].p(0), Q[3].p(36.3 - y0), (1, 0), 5.2)
    for v, g in ((36.2, 1), (41.75, -1)): l = Line((6.95, v), (x0, v), (0, g)); inner(k, l, 0, l.L, FF, 3.45, 'lit render', TILE, 1.4, (1.6,)); both(l.p(0), l.p(l.L), l.n, 3.7)
    l = Line((6.95, 36.2), (6.95, 41.75), (1, 0)); c0 = l.at(0, 39.0); plate(k, l, rect(0, l.L, FF, 3.45).difference(rect(c0 - 2.1, c0 + 2.1, FF - 1, 3.4)), 'lit render', TILE, 1.3)
    coldbar(Q[2], 13.2, 20.6, 'VÄRSKE KALA', 0.55, 1.2, 'steel'); coldbar(Q[0], 13.0, 20.6, 'RÄIM  KILU  AHVEN', 0.55, 1.2, 'steel'); coldbar(Q[0], 0.6, 7.2, 'SUITSUKALA', 0.5, 1.15, 'steel')
    for u in (16.5, 21.5): strip(k, (u, 34.6), (u, 40.4), 4.83, 0.14, 2.0)
    strip(k, (32.6, 34.4), (32.6, 40.4), 4.83, 0.14, 2.0); strip(k, (25.0, 37.4), (30.0, 37.4), 4.83, 0.14, 2.6); strip(k, (8.2, 39), (12.6, 39), 3.43, 0.14, 1.6)
    letters(k, Q[2], 5.6, FF + 2.4, 'TARTU TURG 1937', 0.42, SLATE_, 0.03, 'lit render')
for g in (-1, 1):                                            # (the ramp's two walls with a rail on them)
    u = RX + g * 2.25; B0 = D + 0.25; l = Line((u, B0), (u, RY1), (g, 0)); l2 = Line((u - g * 0.12, B0), (u - g * 0.12, RY1), (-g, 0)); f = lambda v: rp(0, v); n = 4
    for w, z in ((l, FF), (l2, None)):
        for i in range(n): a, b = w.L * i / n, w.L * (i + 1) / n; ya, yb = f(B0 + a), f(B0 + b); w_ = z; k.face('lit render', [w.P(a, 0, w_ if w_ is not None else ya), w.P(b, 0, w_ if w_ is not None else yb), w.P(b, 0, yb + 0.5), w.P(a, 0, ya + 0.5)], TILE, w.N)
    k.bar('lit wood', (u - g * 0.06, B0, f(B0) + 0.53), (u - g * 0.06, RY1, FF + 0.53), 0.18, 0.06, SLATE_); k.bar('lit metal', (u - g * 0.06, B0, f(B0) + 1.0), (u - g * 0.06, RY1, FF + 1.0), 0.05, 0.05, STEEL)
    for i in range(3): v = B0 + 0.08 + (RY1 - B0 - 0.16) * i / 2; k.bar('lit metal', (u - g * 0.06, v, f(v) + 0.5), (u - g * 0.06, v, f(v) + 1.0), 0.04, 0.04, STEEL, 'az')
    k.face('lit render', [(u, RY1, FF), (u - g * 0.12, RY1, FF), (u - g * 0.12, RY1, FF + 0.5), (u, RY1, FF + 0.5)], TILE, (0, 1, 0)); both((u - g * 0.06, D), (u - g * 0.06, RY1), (1, 0), 4.0)
finish(ground=1.1)
