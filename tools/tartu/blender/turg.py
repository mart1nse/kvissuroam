"""Tartu's market hall (Turuhoone, Vabaduse pst 1; Voldemar Tippel, 1937), open to drive through (halls.py): in by the wide glazed way on the river's side,
by the doorway on Vabaduse or by the goods' end, round the stalls under the gallery, down a ramp into the fish hall and out by its own door (Martin, 27 Dec
2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if possible
floor plan").
Known: the outline and heights (the Land Board's laser flight), the doors, windows, half pillars and roofs (its slanted air photographs); from a study of the
house (TalTech, digikogu.taltech.ee): 1936 to 1937, a great hall with a gallery round it, its ceiling some 9.8 m over the floor, the fish hall beside it a
little lower, dark granite plaster, a zinc roof. Guessed: where its pillars and stalls stand, the gallery's width, the ramp and how wide the doors are.
u: along the river's side from the Vabaduse corner to the goods' end; v: into the house, away from the river.
Run: /tmp/bv/bin/python tools/tartu/blender/turg.py"""
import sys

from inside import *
sys.path.append(os.path.join(HERE, '..', '..', 'riga', 'blender'))
from statue import Field, put

parts.hold(0.5)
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
G0, G1, J0, J1 = 6.6, 40.6, 6.3, 26.0; GX = [G0 + 34 * i / 7 for i in range(8)]; GV = [J0 + 19.7 * i / 3 for i in range(4)]       # (the gallery's edge, its pillars)
GAL, UNDER = 5.4, 5.08; ROOM, NAVE = box(A0, C0, A1, C1), box(G0, J0, G1, J1)
paving = lambda i, j: (0xd9cfc0, 0xc9bbab)[(i + j) % 2] if i % 5 else 0xb49a90
hall(ROOM, 'lit slabs', paving, None, size=1.3, cy=CL); H.halls[-1]['ceil'] = 1; tiles_ = tiles
H.halls[-1]['ceil'] = 0xf1ece3; H.halls[-1]['csize'] = 1.9
WAYS = [box(MAIN - 5.0, 0, MAIN + 5.0, C0), box(0, SIDE - 2.6, A0, SIDE + 2.6), box(A1, SIDE - 3.4, 50.4, SIDE + 3.4)]
for w in WAYS: hall(w, 'lit slabs', paving, WHITE, size=1.3, cy=LOW)
RX, RY1 = MAIN, 34.7                                                          # (the ramp down to the fish)
rp = slope((0, C1, FL), (1, C1, FL), (0, RY1, FF)); ramp = box(RX - 2.25, C1, RX + 2.25, RY1); deep = ramp.intersection(MID)
hall(ramp, 'lit pavers', 0xb9aea2, None, size=1.1, plane=rp, first=True, cy=4.85)
wet = lambda i, j: (0xcfdcdc, 0xb8cccd)[(i + j) % 2]
with level(FF, 4.85, 3.4): hall(MID.difference(ramp), 'lit slabs', wet, WHITE, size=1.0, csize=1.5); hall(box(6.8, 36.2, 13.2, 41.8), 'lit slabs', wet, WHITE, size=1.0, cy=3.45, csize=1.5); tiles(k, 'lit render', deep, 4.85, 1.5, WHITE, -1)
tiles(k, 'lit render', ramp.difference(MID), LOW, 1.4, WHITE, -1)
H.base = [([(0, 0), (L, 0), (L, D), (0, D)], FL, CL), (NICHE, FL, LOW), (FISH, FF, 3.5)]
H.dig += [(box(0.6, 0.6, L - 0.6, D), 0.95), (box(L, 12.2, 49.8, 20.2), 0.6), (Polygon(FISH).buffer(-0.4, join_style=2), 0.8)]

# ---------------------------------------------------------------- the great hall's walls: tiles to a man's height, plaster, the tall windows over the gallery
def way(l, s_, w, y1, deep, col=WHITE):
    P_ = head(s_, w, FL - 0.05, y1, 0, None); edge(k, l, P_, -deep, 0, 'lit render', col); l.block(k, 'lit wood', s_ - w / 2 - 0.22, s_ - w / 2, 0, 0.08, FL, y1 + 0.2, FRAME, 'ib'); l.block(k, 'lit wood', s_ + w / 2, s_ + w / 2 + 0.22, 0, 0.08, FL, y1 + 0.2, FRAME, 'ib'); l.block(k, 'lit wood', s_ - w / 2, s_ + w / 2, 0, 0.08, y1, y1 + 0.2, FRAME, 'iaz')
    return Polygon(P_)
IN = [Line((A0, C0), (A1, C0), (0, 1)), Line((A0, C0), (A0, C1), (1, 0)), Line((A1, C0), (A1, C1), (-1, 0)), Line((A0, C1), (A1, C1), (0, -1))]
gap = [(IN[0].at(MAIN, 0), 10.0), (IN[1].at(0, SIDE), 5.2), (IN[2].at(0, SIDE), 6.8), (IN[3].at(RX, 0), 4.5)]
SKYS = (0xdfe7f6, 0xf7dcc0, 0xe4e6f2, 0xe7ecf7)
for n, (l, o_) in enumerate(zip(IN, UP)):
    c_, w_ = gap[n]; holes = [way(l, c_, w_, LOW if n < 3 else 4.3, 0.1 if n else C0 - 0.05)]; X = BAYS[id(o_)]; w = X[1] - X[0]
    for x in X: holes.append(pane(k, l, x - 0.45, w - 0.95, W0, W1, 0, None, 0.4, 'lit render', WHITE, 3, 0.93, SKYS[n], 2.6 if n != 1 else 4.4, 0x8a6a68, rosy=0.25))
    gone = unary_union(holes); plate(k, l, rect(0, l.L, FL + 0.01, FL + 1.9).difference(gone), 'lit render', TILE, 1.7); plate(k, l, rect(0, l.L, FL + 1.9, UNDER - 0.02).difference(gone), 'lit render', WALLC, 1.9); plate(k, l, rect(0, l.L, GAL + 0.02, CL - 0.02).difference(gone), 'lit render', WALLC, 2.0)
    for a, b in ((0, c_ - w_ / 2 - 0.22), (c_ + w_ / 2 + 0.22, l.L)): l.block(k, 'lit render', a, b, 0, 0.05, FL + 1.88, FL + 1.98, FRAME, 'iaz'); l.block(k, 'lit render', a, b, 0, 0.06, FL - 0.04, FL + 0.16, INK, 'iazb'); both(l.p(a), l.p(b), l.n, TOP)
    for a, b in zip(X, X[1:]): m_ = (a + b) / 2 - 0.45; l.block(k, 'lit render', m_ - 0.24, m_ + 0.24, 0, 0.12, GAL, CL - 0.5, 0xe3d9ca, 'ib')
    l.block(k, 'lit render', 0, l.L, 0, 0.3, CL - 0.5, CL - 0.3, 0xe3d9ca, 'iaz'); l.block(k, 'lit render', 0, l.L, 0, 0.16, CL - 0.3, CL, 0xe9e1d5, 'iazt')
# the ways in: their side walls
for l, y0, y1 in ((Line((0, SIDE - 2.6), (A0, SIDE - 2.6), (0, 1)), FL, LOW), (Line((0, SIDE + 2.6), (A0, SIDE + 2.6), (0, -1)), FL, LOW), (Line((A1, SIDE - 3.4), (50.4, SIDE - 3.4), (0, 1)), FL, LOW), (Line((A1, SIDE + 3.4), (50.4, SIDE + 3.4), (0, -1)), FL, LOW),
                  (Line((RX - 2.25, C1), (RX - 2.25, D + 0.25), (1, 0)), FF, 4.85), (Line((RX + 2.25, C1), (RX + 2.25, D + 0.25), (-1, 0)), FF, 4.85), (Line((MAIN - 5, 0), (MAIN - 5, C0), (1, 0)), FL, LOW), (Line((MAIN + 5, 0), (MAIN + 5, C0), (-1, 0)), FL, LOW)):
    inner(k, l, 0, l.L, y0, y1, 'lit render', TILE, 1.5, (1.9,)); both(l.p(0), l.p(l.L), l.n, TOP)
for l, d, w in ((Line((0.06, SIDE - 2.6), (0.06, SIDE + 2.6), (1, 0)), 'Vabaduse', 5.2), (Line((50.34, SIDE - 3.4), (50.34, SIDE + 3.4), (-1, 0)), 'the goods end', 6.8)):       # (the wall round each open door, from inside)
    c_, h = l.L / 2, DR[d]['w'] / 2; plate(k, l, rect(0, l.L, FL, LOW).difference(rect(c_ - h, c_ + h, FL - 1, DR[d]['head'])), 'lit render', WHITE, 1.4)
strip(k, (MAIN - 3.8, 1.05), (MAIN + 3.8, 1.05), LOW - 0.02, 0.16, 2.4); strip(k, (1.2, SIDE - 1.8), (1.2, SIDE + 1.8), LOW - 0.02, 0.16, 2.4); strip(k, (47.6, SIDE - 2.6), (47.6, SIDE + 2.6), LOW - 0.02, 0.16, 2.6); strip(k, (RX - 1.4, 31.4), (RX + 1.4, 31.4), LOW - 0.02, 0.14, 2.4)

# the gallery on its square pillars, which go on up to the beams of the ceiling
ringy = ROOM.difference(NAVE); tiles(k, 'lit render', ringy, UNDER, 1.6, 0xf1ece3, -1); tiles(k, 'lit boards', ringy, GAL, 2.2, 0xb08a64, 1); H.under.append((ringy, UNDER))
for l in (Line((G0, J0), (G1, J0), (0, 1)), Line((G0, J1), (G1, J1), (0, -1)), Line((G0, J0), (G0, J1), (1, 0)), Line((G1, J0), (G1, J1), (-1, 0))):
    n = round(l.L / 1.6)
    for i in range(n): l.sheet(k, 'lit render', l.L * i / n, l.L * (i + 1) / n, UNDER - 0.12, GAL + 0.08, 0xe3d9ca, 0.06)
    l.block(k, 'lit render', 0, l.L, -0.2, 0.06, UNDER - 0.13, UNDER - 0.12, 0xe3d9ca, 'iozat'); l.block(k, 'lit render', 0, l.L, -0.1, 0.1, GAL + 0.08, GAL + 0.12, FRAME, 'bi')
    l.block(k, 'lit wood', 0, l.L, -0.06, 0.06, GAL + 1.05, GAL + 1.13, WOOD, 'az'); m = round(l.L / 0.6)
    for i in range(m + 1): x = l.L * i / m; k.bar('lit metal', l.P(x, 0, GAL + 0.1), l.P(x, 0, GAL + 1.05), 0.03, 0.03, FRAME, 'az')
    for y in (0.42, 0.74): l.block(k, 'lit metal', 0, l.L, -0.012, 0.012, GAL + y, GAL + y + 0.024, FRAME, 'azi')
PIL = [(u, v) for u in GX for v in (J0, J1)] + [(u, v) for u in (G0, G1) for v in GV[1:-1]]
for u, v in PIL:
    pier(k, u, v, 0.25, 0.25, FL, CL - 0.45, 'lit render', 0xeae2d5, 0.06, 1.6, foot=None); k.box('lit render', u - 0.3, u + 0.3, v - 0.3, v + 0.3, FL, FL + 1.2, FRAME, 'b'); k.box('lit render', u - 0.36, u + 0.36, v - 0.36, v + 0.36, CL - 0.7, CL - 0.45, 0xe3d9ca, 't'); post(u, v, 0.3, 0.3, GAL)
for u in GX: k.box('lit render', u - 0.2, u + 0.2, C0, C1, CL - 0.45, CL, 0xe7dfd2, 'tew'[:1])
for v in (J0, J1): k.box('lit render', A0, A1, v - 0.18, v + 0.18, CL - 0.42, CL, 0xe7dfd2, 't')
for u, u_ in zip(GX, GX[1:]):
    m_ = (u + u_) / 2
    for v in (10.0, SIDE, 22.3):
        k.bar('lit metal', (m_, v, 8.6), (m_, v, CL), 0.025, 0.025, STEEL, 'az'); k.lathe('lit metal', m_, v, [(0.62, 8.05), (0.5, 8.35), (0.14, 8.6), (0.06, 8.7)], 0x5c7b78, 12); k.lathe('lamp', m_, v, [(0.0, 8.0), (0.3, 8.04), (0.3, 8.16)], 0xfff0d2, 10); H.lamps.append((m_, v, 7.9, 11.0))
for v0, v1 in ((C0 + 0.6, C0 + 9), (12, 20.4), (C1 - 9, C1 - 0.6)):
    for u in (4.6, 42.7): strip(k, (u, v0), (u, v1), UNDER - 0.01, 0.13, 1.1)
for i in range(7):
    for v in (4.3, 28.0): strip(k, (GX[i] + 0.7, v), (GX[i + 1] - 0.7, v), UNDER - 0.01, 0.13, 1.1)
# a stair up to the gallery in the corner by the goods' end
x0, x1, y0_, n_ = 42.6, A1 - 0.05, 27.6, 18; h_, t_ = (GAL - FL) / n_, 0.3
for i in range(n_): v = 22.0 + i * t_; k.box('lit slabs', x0, x1, v, v + t_, FL + h_ * max(0, i - 1), FL + h_ * (i + 1), 0xcfc4b6, 'b')
k.bar('lit wood', (x0 + 0.05, 22.0, FL + 1.0), (x0 + 0.05, 22 + n_ * t_, GAL + 1.0), 0.07, 0.07, WOOD); post((x0 + x1) / 2, 24.7, (x1 - x0) / 2, 2.75, GAL)

# ---------------------------------------------------------------- the stalls
FRUIT = {'apples': (0xc9584f, 0xd98a5a, 0xb9c06a), 'greens': (0x7fa35f, 0x5f8a55, 0xa9bf74), 'roots': (0xd98f52, 0xb9a184, 0xa9576f), 'citrus': (0xe6b04f, 0xeac86a, 0xdf9250), 'berries': (0x7d4a6d, 0xb5475a, 0x4f5f94), 'mixed': (0xd4695a, 0xe2b85a, 0x86a765)}
def heap(l, a, o0, o1, y, kind, w=0.62):
    """A crate leaning to whoever comes by, heaped with round things."""
    c = rnd.choice(FRUIT[kind]); l.block(k, 'lit wood', a + 0.02, a + w - 0.02, o0, o1, y, y + 0.16, OAK2 if rnd.random() < 0.6 else 0x8aa07c, 'ib')
    for i in range(3):
        for j in range(2):
            p = l.p(a + 0.12 + (w - 0.24) * (i + 0.5) / 3, o0 + (o1 - o0) * (j + 0.5) / 2); r = 0.115; z = y + 0.13 + 0.05 * rnd.random(); k.lathe('lit render', *p, [(r, z), (r * 0.8, z + 0.09), (0.0, z + 0.13)], dim(c, 0.85 + 0.3 * rnd.random()), 5, cap=False)
def awning(l, a, b, o0, o1, y0, y1, c):
    """A striped cloth on four thin posts, falling to the front."""
    n = max(2, round((b - a) / 0.55)); F_ = [WHITE, c]
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; k.face('lit cloth', [l.P(p, o0, y1), l.P(q, o0, y1), l.P(q, o1, y0), l.P(p, o1, y0)], F_[i % 2], (l.n[0] * 0.3, l.n[1] * 0.3, 1)); k.face('lit cloth', [l.P(p, o0, y1 - 0.01), l.P(q, o0, y1 - 0.01), l.P(q, o1, y0 - 0.01), l.P(p, o1, y0 - 0.01)], F_[i % 2], (0, 0, -1)); l.sheet(k, 'lit cloth', p, q, y0 - 0.24, y0, F_[i % 2], o1)
parts.GRAIN['lit cloth'] = 1.6
STRIPES = (0x9fb98b, 0xd48f86, 0x8fb0c4, 0xd9b36c, 0xb79ac0)
def island(u0, u1, v0, v1, name, kinds, c):
    """A free block of stalls: crates on both long sides, a cloth over each, the name on a board."""
    m = (v0 + v1) / 2; post((u0 + u1) / 2, m, (u1 - u0) / 2 + 0.08, (v1 - v0) / 2 + 0.05, FL + 2.6); k.box('lit boards', u0, u1, m - 0.42, m + 0.42, FL, FL + 1.35, 0xcdb79a, 'b')
    for g in (-1, 1):
        l = Line((u0, m), (u1, m), (0, g)); d = (v1 - v0) / 2
        l.block(k, 'lit boards', 0, l.L, 0.42, d, FL, FL + 0.62, 0xb79670, 'ib'); l.block(k, 'lit boards', 0, l.L, 0.42, d - 0.5, FL + 0.62, FL + 0.95, 0xb79670, 'ib'); n = int(l.L / 0.66); w = l.L / n
        for i in range(n): kd = kinds[int(i * len(kinds) / n)]; heap(l, w * i, d - 0.52, d - 0.02, FL + 0.62, kd, w); heap(l, w * i, 0.45, d - 0.55, FL + 0.95, kd, w)
        for i in range(2): a, b = l.L * i / 2 + 0.15, l.L * (i + 1) / 2 - 0.15; awning(l, a, b, 0.0, d + 0.12, FL + 2.35, FL + 2.85, c if i == 0 else STRIPES[(STRIPES.index(c) + 1) % 5])
        for i in range(3): x = (l.L - 0.1) * i / 2 + 0.05; k.bar('lit wood', l.P(x, d - 0.04, FL), l.P(x, d - 0.04, FL + 2.38), 0.06, 0.06, WOOD, 'az')
        board(k, Line(l.p(0, 0.05), l.p(l.L, 0.05), l.n), l.L / 2, FL + 2.95, name, 0.34, FRAME, 0xfff3df, 0.0, 0.3, 0.08, 'lit render')
island(9.8, 20.4, 10.6, 13.2, 'KÖÖGIVILI', ('roots', 'greens', 'mixed'), STRIPES[0]); island(26.8, 37.4, 10.6, 13.2, 'PUUVILI', ('apples', 'citrus', 'berries'), STRIPES[1])
island(9.8, 20.4, 19.1, 21.7, 'TALUTURG', ('mixed', 'roots', 'berries'), STRIPES[3]); island(26.8, 37.4, 19.1, 21.7, 'MARJAD', ('berries', 'apples', 'greens'), STRIPES[4])
def coldbar(l, a, b, name, cols, o0=1.15, o1=1.95, tint=0xd4685c, hang=True, y=None):
    """A stall along the wall: a white tiled counter with a lit glass over what lies on it, shelves and a name behind."""
    y = H.floor if y is None else y; l.block(k, 'lit render', a, b, o0, o1, y, y + 0.86, 0xf4f4f0, 'b'); l.block(k, 'lit render', a, b, o1, o1 + 0.02, y + 0.12, y + 0.2, tint, 'iaz'); l.block(k, 'lit metal', a, b, o0, o0 + 0.3, y + 0.86, y + 1.22, 0xdadcdc, 'b')
    n = round((b - a) / 0.42)
    for i in range(n):                                       # (what is sold: slabs and rows on white trays)
        p, q = a + (b - a) * (i + 0.08) / n, a + (b - a) * (i + 0.92) / n; l.block(k, 'lit render', p, q, o0 + 0.36, o1 - 0.06, y + 0.86, y + 0.9 + 0.1 * rnd.random(), dim(rnd.choice(cols), 0.88 + 0.24 * rnd.random()), 'ib')
    k.bar('lamp', l.P(a + 0.1, o0 + 0.32, y + 1.27), l.P(b - 0.1, o0 + 0.32, y + 1.27), 0.05, 0.05, 0xfff3e2); H.lamps.append((*l.p((a + b) / 2, o1 + 0.3), y + 1.5, 1.6))
    if hang:
        l.block(k, 'lit metal', a + 0.2, b - 0.2, 0.3, 0.33, y + 2.12, y + 2.15, STEEL, '')
        for x in np.arange(a + 0.4, b - 0.3, 0.36):
            if rnd.random() < 0.75: k.lathe('lit render', *l.p(x, 0.31), [(0.03, y + 1.5 + 0.2 * rnd.random()), (0.08, y + 1.75), (0.07, y + 1.95), (0.02, y + 2.12)], dim(rnd.choice(cols), 0.8), 6, cap=False)
    board(k, l, (a + b) / 2, y + 2.42, name, 0.3, tint, 0xfff6e8, 0.03, 0.3, 0.1, 'lit render', w=min(b - a - 0.4, width(name, 0.3, BOLD) + 1.4)); post(*l.p((a + b) / 2, (o0 + o1) / 2), (b - a) / 2, (o1 - o0) / 2 + 0.05, y + 1.6, l.d); both(l.p(a, o1), l.p(b, o1), l.n, y + 2.0)
MEAT, SMOKE, CHEESE, KRAUT, HONEY, BREAD = (0xc4605c, 0xd98983, 0xa84a4c, 0xe5b3a6), (0x8a4a3c, 0xa35f45, 0xc07a5a), (0xeccf7d, 0xf4e4b0, 0xe6b860, 0xfaf3df), (0xe3dcb0, 0xc9cf97, 0xa9b877, 0xd79a72), (0xd99a3c, 0xeab95a, 0xc27a35), (0xb07a48, 0x8a5a3a, 0xcf9a62)
a_, b_, c_, d_ = IN
for l, x0_, x1_, nm, cs, tn, hg in ((a_, 1.0, 7.4, 'LIHA', MEAT, 0xb8545a, True), (a_, 8.0, 15.0, 'SUITSULIHA', SMOKE, 0x8f5148, True), (a_, 27.6, 34.2, 'LINNULIHA', (0xf0cdb4, 0xe8b9a0, 0xf6e2d0), 0xc98f5c, False), (a_, 34.8, 41.4, 'JUUST', CHEESE, 0xc9a24a, False),
                            (d_, 0.8, 6.2, 'LEIB JA SAI', BREAD, 0x96673f, False), (d_, 6.8, 12.2, 'HAPUKAPSAS', KRAUT, 0x7f9a63, False), (d_, 12.8, 18.2, 'MESI', HONEY, 0xc98f3a, False), (d_, 24.6, 31.4, 'HOIDISED', (*FRUIT['berries'], 0xd98a5a), 0x8a5a78, False)): coldbar(l, x0_, x1_, nm, cs, tint=tn, hang=hg)
# coffee in one corner under the gallery, flowers in the other
for u, v in ((4.4, 24.0), (4.5, 27.0), (4.3, 8.2)): cafe(k, u, v, FRAME, 3)
coldbar(b_, 23.6, 27.9, 'KOHVIK', BREAD, 0.5, 1.15, 0x5c7b78, False)
for i, (u, v) in enumerate(((43.4, 4.6), (43.4, 6.4), (43.3, 8.2), (43.4, 10.0))):
    k.lathe('lit metal', u, v, [(0.24, FL), (0.3, FL + 0.55), (0.0, FL + 0.5)], 0xb9bfc4, 9, cap=False); post(u, v, 0.45, 0.6, FL + 1.3); leaves(k, u, v, FL + 0.35, 0.7, 7)
    for j in range(11): a = j * 2.4; r = 0.06 + 0.035 * j; k.lathe('lit render', u + r * math.cos(a), v + r * math.sin(a), [(0.03, FL + 0.95), (0.085, FL + 1.03 + 0.1 * rnd.random()), (0.0, FL + 1.16)], ((0xe8a0b0, 0xf3e6d0), (0xe6c25c, 0xf0dca0), (0xc98ac0, 0xe6c4e0), (0xd4695a, 0xf0b0a0))[i][j % 2], 6, cap=False)
letters(k, c_, c_.at(0, 7.2), FL + 2.45, 'LILLED', 0.34, FRAME, 0.03, 'lit render'); board(k, d_, d_.at(RX, 0), 4.78, 'KALA', 0.3, 0x4f7d92, 0xfff6e8, 0.08, 0.7, 0.08, 'lit render')
k.lathe('lit render', GX[3] + 2.43, 6.42, [(0.0, 6.28), (0.0, 6.29)], WHITE, 8)
for u in (12.0, 23.6, 35.0): cafe(k, u, C1 - 2.0, 0x8fb0c4, 2, False, GAL); cafe(k, u + 3, C0 + 2.0, 0xd9b36c, 2, False, GAL)

# ---------------------------------------------------------------- the fish hall: pale tiles, ice on the counters, the ramp's walls
with level(FF, 4.85, 3.4):
    x0, x1, y0, y1 = 13.45, 34.75, D + 0.25, 41.85; Q = [Line((x0, y0), (x1, y0), (0, 1)), Line((x1, y0), (x1, y1), (-1, 0)), Line((x0, y1), (x1, y1), (0, -1)), Line((x0, y0), (x0, y1), (1, 0))]
    op = [rect(RX - 2.25 - x0, RX + 2.25 - x0, FF - 1, LOW), Polygon(), Polygon(), rect(36.2 - y0, 41.7 - y0, FF - 1, 3.4)]
    for l, g in zip(Q, op): plate(k, l, rect(0, l.L, FF + 0.01, FF + 2.2).difference(g), 'lit render', TILE, 1.5); plate(k, l, rect(0, l.L, FF + 2.2, 4.83).difference(g), 'lit render', 0x9dbfc6, 1.5)
    both(Q[0].p(0), Q[0].p(RX - 2.25 - x0), (0, 1), 5.2); both(Q[0].p(RX + 2.25 - x0), Q[0].p(Q[0].L), (0, 1), 5.2); both(Q[1].p(0), Q[1].p(Q[1].L), (1, 0), 5.2); both(Q[2].p(0), Q[2].p(Q[2].L), (0, 1), 5.2); both(Q[3].p(0), Q[3].p(36.3 - y0), (1, 0), 5.2)
    for v, g in ((36.2, 1), (41.75, -1)): l = Line((6.95, v), (x0, v), (0, g)); inner(k, l, 0, l.L, FF, 3.45, 'lit render', TILE, 1.4, (1.6,)); both(l.p(0), l.p(l.L), l.n, 3.7)
    l = Line((6.95, 36.2), (6.95, 41.75), (1, 0)); c0 = l.at(0, 39.0); plate(k, l, rect(0, l.L, FF, 3.45).difference(rect(c0 - 2.1, c0 + 2.1, FF - 1, 3.4)), 'lit render', TILE, 1.3)
    ICE = (0xeef5f8, 0xdfeaf0, 0xc2ced6, 0x9fb0bc, 0xe8a58c); coldbar(Q[2], 13.2, 20.6, 'VÄRSKE KALA', ICE, 0.55, 1.2, 0x4f7d92, False); coldbar(Q[0], 13.0, 20.6, 'RÄIM  KILU  AHVEN', ICE, 0.55, 1.2, 0x4f7d92, False); coldbar(Q[0], 0.6, 7.2, 'SUITSUKALA', (0xc79a55, 0xa9743f, 0xddb878), 0.5, 1.15, 0x4f7d92, True)
    for u in (16.5, 21.5): strip(k, (u, 34.6), (u, 40.4), 4.83, 0.14, 2.0)
    strip(k, (32.6, 34.4), (32.6, 40.4), 4.83, 0.14, 2.0); strip(k, (25.0, 37.4), (30.0, 37.4), 4.83, 0.14, 2.6); strip(k, (8.2, 39), (12.6, 39), 3.43, 0.14, 1.6)
    board(k, Q[2], 5.6, FF + 1.75, 'TARTU TURG 1937', 0.4, 0x4f7d92, 0xfff6e8, 0.0, 0.4, 0.08, 'lit render')
for g in (-1, 1):                                            # (the ramp's two walls with a rail on them)
    u = RX + g * 2.25; B0 = D + 0.25; l = Line((u, B0), (u, RY1), (g, 0)); l2 = Line((u - g * 0.12, B0), (u - g * 0.12, RY1), (-g, 0)); f = lambda v: rp(0, v); n = 4
    for w, z in ((l, FF), (l2, None)):
        for i in range(n): a, b = w.L * i / n, w.L * (i + 1) / n; ya, yb = f(B0 + a), f(B0 + b); w_ = z; k.face('lit render', [w.P(a, 0, w_ if w_ is not None else ya), w.P(b, 0, w_ if w_ is not None else yb), w.P(b, 0, yb + 0.5), w.P(a, 0, ya + 0.5)], TILE, w.N)
    k.bar('lit wood', (u - g * 0.06, B0, f(B0) + 0.53), (u - g * 0.06, RY1, FF + 0.53), 0.18, 0.06, FRAME); k.bar('lit metal', (u - g * 0.06, B0, f(B0) + 1.0), (u - g * 0.06, RY1, FF + 1.0), 0.05, 0.05, STEEL)
    for i in range(3): v = B0 + 0.08 + (RY1 - B0 - 0.16) * i / 2; k.bar('lit metal', (u - g * 0.06, v, f(v) + 0.5), (u - g * 0.06, v, f(v) + 1.0), 0.04, 0.04, STEEL, 'az')
    k.face('lit render', [(u, RY1, FF), (u - g * 0.12, RY1, FF), (u - g * 0.12, RY1, FF + 0.5), (u, RY1, FF + 0.5)], TILE, (0, 1, 0)); both((u - g * 0.06, D), (u - g * 0.06, RY1), (1, 0), 4.0)
finish(ground=1.1)
