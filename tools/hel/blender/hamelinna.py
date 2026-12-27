"""Häme Castle (Hämeen linna) in Hämeenlinna, its outside (27 Dec 2026; Martin: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into"). Its inside,
the keep's halls round their court, is in_hamelinna.py, whose two doors stand open at the same places.

What is known: the outlines of the keep, the ring round it and the round gun tower are the city's laser survey's (it has the whole castle as one lump up to one height, which is why
nothing of it stood like a castle before); the ground is the terrain model's; the heights are measured off photographs across the lake against the keep's sides; the building history of
Senate Properties (Senaatti-kiinteistöt, 2010) says what is what: the keep of granite with brick over it and its two towers, the ring wall made into prison wings in the 1800s, the
bakery wing, the gun tower at the lake, the new brick building of the visitors by the north corner, the gate at the south corner where one goes in today.
What is guessed: the windows' exact places, the low block before the keep's south-west side, the ramp up to the gate (evened out for a car), the doorways made wide enough for one.
    /tmp/bv/bin/python tools/hel/blender/hamelinna.py          (in the frame of the keep: u to the south-east, v to the south-west, 0 0 in the court's middle at (2283.3, 94.0))"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hel  # noqa: E402

hel.city('hml')
from hel import Kit, M, Site, dim  # noqa: E402
from parts import hold  # noqa: E402
from massing import boulders, chimney, eave, edges, grown, mix, round_, slope, soffit, tent, wall  # noqa: E402

hold(0.25)                                      # (red brick: the evening there has little red in it, a pastel's came out grey)
O = (2283.3, 94.0); DEG = 43.5; S = Site('hamelinna', O, -8.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, DEG, f); F = T.small()
W = lambda u, v: (O[0] + T.P(u, v)[0], O[1] + T.P(u, v)[1]); G = lambda u, v: M.ground(*W(u, v)); c_, s_ = math.cos(T.a), math.sin(T.a)
L = lambda x, z: ((x - O[0]) * c_ + (z - O[1]) * s_, -(x - O[0]) * s_ + (z - O[1]) * c_)                         # (a place of the map in the keep's frame)
BRICK, BRICK2, GRAN, SHEET, TAR, WHITE, YEL, DARK = 0xb4553a, 0xbc6242, 0x86766a, 0x6f7480, 0x3d3d45, 0xe9e2d6, 0xc89a4a, 0x2c2b30
FL = -8.3; H_, C_ = 17.2, 6.7; EAVE = 9.5; RIDGE = 14.6                                       # (the floor inside; half the keep's side and half its court's; its eaves and ridge)

# ---------------------------------------------------------------- the keep: granite to a man's height over the first floor, brick above, a band of white under the eaves
SQ = [(-H_, -H_), (H_, -H_), (H_, H_), (-H_, H_)]; NAME = {(1, 0): 'se', (-1, 0): 'nw', (0, 1): 'sw', (0, -1): 'ne'}
SLITS = {'se': [(4.5, 1.4, 1.3), (8.3, 2.2, 1.0), (13.4, 1.8, 1.5), (18.2, 2.6, 1.7), (22.6, 1.7, 1.2), (27.0, 2.3, 1.2), (30.6, 1.2, 1.0)], 'ne': [(5.4, 1.6, 1.3), (10.2, 2.4, 1.2), (15.6, 1.6, 1.5), (21.4, 2.3, 1.2), (26.0, 1.4, 1.1), (30.0, 2.6, 1.3)],
         'nw': [(4.0, 0.6, 1.2), (12.0, 2.0, 1.4), (17.4, 1.3, 1.3), (22.8, 2.2, 1.2), (30.2, 0.8, 1.3)], 'sw': [(4.2, 1.0, 1.2), (8.6, 2.4, 1.2), (26.0, 1.8, 1.4), (30.4, 0.9, 1.2)]}
WINS = {'se': (6.2, 11.2, 23.2, 28.2), 'ne': (5.95, 12.4, 22.0, 28.6), 'nw': (6.17, 13.52, 20.88, 28.23), 'sw': (11.6,)}          # (the halls' own windows: in_hamelinna.py has them at the same places)
for n_, (a, b) in enumerate(edges(SQ)):
    o = (round((a[0] + b[0]) / 2 / H_), round((a[1] + b[1]) / 2 / H_)); q = NAME[o]; Q = wall(T, a, b, -0.6, G, GRAN, 'rubble', 3 + n_, foot=0.8); D = q in ('se', 'ne')
    if D:                                                                    # (its two doorways: the known one in the middle of the south-east side; the other, to the lakeside yard, for a car's way out)
        Q.cut(H_, 3.7, FL - 0.6, FL + 4.3, 'round', 1.85, 0.05, dim(GRAN, 0.8), floor=False); C = [(H_ + 1.85 * math.cos(t), FL + 2.45 + 1.85 * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
        for (s0, y0), (s1, y1) in zip(C, C[1:]): e = lambda s, y: (H_ + (s - H_) * 1.24, FL + 2.45 + (y - FL - 2.45) * 1.24); Q.quad('brick', [(s0, 0.05, y0), (s1, 0.05, y1), (*e(s1, y1)[:1], 0.05, e(s1, y1)[1]), (*e(s0, y0)[:1], 0.05, e(s0, y0)[1])], BRICK, Q.dirs()[0])
    for s in WINS[q]: Q.win(s, 0.8, *((-4.75, -3.4) if D else (-4.0, -2.85)), panes=(2, 2), head='round', rise=0.4, depth=0.5, frame=0x5a463a, sill=None, lit=True)
    if q == 'se': Q.cut(H_ - 4.6, 1.3, FL + 0.6, FL + 2.7, 'seg', 0.3, 0.18, BRICK, floor=False); N = Q.dirs()[0]; Q.quad('brick', [(H_ - 5.25, -0.17, FL + 0.6), (H_ - 3.95, -0.17, FL + 0.6), (H_ - 3.95, -0.17, FL + 2.7), (H_ - 5.25, -0.17, FL + 2.7)], BRICK2, N)
    Q.done(cap=False)
    Q = wall(T, a, b, EAVE, G, BRICK, 'brick', 13 + n_, y0=-0.6, foot=1.0)
    for i, (s, y, h) in enumerate(SLITS[q]): Q.win(s, 0.55, y, y + h, panes=(1, 2), head='round', rise=0.27, depth=0.5, frame=DARK, sill=None, lit=(i + n_) % 3 == 0)
    for i in range(9): s = 2.6 + 3.65 * i; Q.win(s, 0.62, 7.75 + 0.1 * (i % 2), 8.65, panes=(1, 1), head='round', rise=0.3, depth=0.6, frame=DARK, sill=None, lit=False)
    for s0, s1 in (((1.0, 16.0), (17.6, 24.0)) if q == 'se' else ((8.0, 15.4), (18.0, 32.4)) if q == 'ne' else ((9.0, 25.0),) if q == 'nw' else ((3.0, 8.0),)): Q.box('plaster', s0, s1, 0, 0.03, 6.75, 7.15, WHITE, 'blr')
    if q == 'ne': Q.cut(13.4, 1.1, 1.0, 3.6, 'round', 0.55, 0.45, BRICK2, floor=False)                  # (a door upstairs that once led out onto the ring wall)
    for i in range(24):                                                        # (the holes its scaffolds left)
        s = (i * 7.31 + n_ * 2.7) % 33 + 0.7; y = 0.4 + (i * 2.93 + n_) % 6.0; h = lambda ds, dy: (*(p + e * 0.02 for p, e in zip(mix(a, b, (s + ds) / 34.4), o)), y + dy); F.face('plaster', [h(0, 0), h(0.24, 0), h(0.24, 0.24), h(0, 0.24)], 0x4d3530, (*o, 0))
    Q.done(cap=False)
    # where granite and brick meet no two metres are level: stones reach up into the brick
    for i in range(22):
        s0 = 34.4 * i / 22; h = 0.25 + 1.5 * abs(math.sin(i * 1.7 + n_ * 2.1)) * abs(math.sin(i * 0.61 + n_)); p = lambda s, y: (mix(a, b, s / 34.4)[0] + o[0] * 0.05, mix(a, b, s / 34.4)[1] + o[1] * 0.05, y); T.face('rubble', [p(s0, -0.75), p(s0 + 34.4 / 22, -0.75), p(s0 + 34.4 / 22 - 0.25, -0.6 + h), p(s0 + 0.2, -0.6 + h * 0.8)], dim(GRAN, 0.97), (*o, 0.02))
    # its roof on this side, out over the wall and down to the court
    e, t = H_ + 0.9, 11.8; at = lambda p, r: (p[0] / H_ * r, p[1] / H_ * r)
    slope(T, at(a, e), at(b, e), at(a, t), at(b, t), EAVE - 0.35, RIDGE, TAR, rows=3); slope(T, at(b, C_ - 0.5), at(a, C_ - 0.5), at(b, t), at(a, t), EAVE + 0.2, RIDGE, TAR, rows=2)
    T.bar('plaster', (*at(a, t), RIDGE + 0.05), (*at(b, t), RIDGE + 0.05), 0.4, 0.2, dim(TAR, 0.85))
    for s in ((0.3, 0.66) if q in ('se', 'ne') else (0.5,)):                                    # (small dormers with a lid)
        m = mix(at(a, e - 3.0), at(b, e - 3.0), s); y = EAVE + 1.9; w = 0.9; P = lambda x, d_, h: (m[0] + (b[0] - a[0]) / 34.4 * x + o[0] * d_, m[1] + (b[1] - a[1]) / 34.4 * x + o[1] * d_, h)
        T.face('boards', [P(-w, 0, y - 0.9), P(w, 0, y - 0.9), P(w, 0, y + 0.5), P(-w, 0, y + 0.5)], dim(TAR, 1.1), (*o, 0)); T.face('plaster', [P(-w - 0.2, 0.25, y + 0.45), P(w + 0.2, 0.25, y + 0.45), P(w + 0.2, -2.2, y + 0.95), P(-w - 0.2, -2.2, y + 0.95)], TAR, (o[0], o[1], 4))
        for x in (-w, w): T.face('boards', [P(x, 0, y - 0.9), P(x, 0, y + 0.5), P(x, -2.0, y + 0.8)], TAR, (x * (b[0] - a[0]), x * (b[1] - a[1]), 0))
        F.face('glass', [P(-0.4, 0.03, y - 0.45), P(0.4, 0.03, y - 0.45), P(0.4, 0.03, y + 0.25), P(-0.4, 0.03, y + 0.25)], 0x3a4048, (*o, 0))
eave(T, grown(SQ, 0.9), EAVE - 0.3, dim(TAR, 0.8)); soffit(T, SQ, [(p[0] / H_ * (H_ + 0.9), p[1] / H_ * (H_ + 0.9)) for p in SQ], EAVE - 0.42, 0x5a463a)
# the court's walls over the vaults of the ground floor: brick, blind arches in white, the gallery's floor
CQ = [(-C_, -C_), (C_, -C_), (C_, C_), (-C_, C_)]
for n_, (b, a) in enumerate(edges(CQ)):
    Q = T.front(a, b, EAVE + 0.3, -1.0, BRICK2, part='brick', proud=0.0, yg=lambda s: -1.0, foot=0.95, seed=60 + n_); A = Q.dirs()[0]
    for i in range(7):
        s = 1.5 + 1.73 * i
        if n_ != 2 or i not in (1, 2): Q.win(s, 1.0, 2.7, 4.3, panes=(2, 3), head='round', rise=0.5, depth=0.35, frame=DARK, sill=None, lit=i % 3 == n_ % 3) if (i + n_) % 3 == 0 else (Q.cut(s, 1.0, 2.7, 4.3, 'round', 0.5, 0.12, WHITE, floor=True), Q.quad('plaster', [(s - 0.5, -0.11, 2.7), (s + 0.5, -0.11, 2.7), (s + 0.5, -0.11, 4.3), (s - 0.5, -0.11, 4.3)], WHITE, A))
    if n_ == 2: Q.cut(3.4, 1.5, -0.6, 2.4, 'round', 0.75, 0.6, dim(BRICK, 0.8)); Q.quad('boards', [(2.65, -0.55, -0.6), (4.15, -0.55, -0.6), (4.15, -0.55, 2.4), (2.65, -0.55, 2.4)], 0x4a372b, A)
    else: Q.cut(3.2, 1.2, -0.6, 1.6, 'round', 0.6, 0.5, dim(BRICK, 0.8)); Q.quad('boards', [(2.6, -0.45, -0.6), (3.8, -0.45, -0.6), (3.8, -0.45, 1.6), (2.6, -0.45, 1.6)], 0x4a372b, A)
    Q.box('brick', 0, 2 * C_, 0, 0.12, 5.0, 5.2, BRICK, ''); Q.done(cap=False)

GY, GD = -0.75, 1.5                                                           # (a gallery of wood round two of its sides, a dark iron rail on it, one stair up)
for a, b, n in (((-C_, C_), (C_, C_), (0, -1)), ((-C_, -C_), (-C_, C_), (1, 0))):
    L_ = math.dist(a, b); P = lambda s, o, y: (*(p + (q - p) * s / L_ + e * o for p, q, e in zip(a, b, n)), y)
    T.face('boards', [P(0, 0, GY), P(L_, 0, GY), P(L_, GD, GY), P(0, GD, GY)], 0x7b5b44, (0, 0, 1)); T.face('boards', [P(0, 0, GY - 0.16), P(L_, 0, GY - 0.16), P(L_, GD, GY - 0.16), P(0, GD, GY - 0.16)], 0x4e3a2d, (0, 0, -1)); T.bar('boards', P(0, GD, GY - 0.1), P(L_, GD, GY - 0.1), 0.12, 0.26, 0x5f4534)
    for i in range(6): x = L_ * (i + 0.5) / 6; T.bar('boards', P(x, 0.02, GY - 1.3), P(x, GD - 0.1, GY - 0.22), 0.14, 0.14, 0x5f4534)
    for h in (0.5, 1.02): F.bar('plaster', P(0, GD - 0.05, GY + h), P(L_, GD - 0.05, GY + h), 0.05, 0.05, DARK)
    for i in range(int(L_ / 0.32)): F.bar('plaster', P(0.16 + 0.32 * i, GD - 0.05, GY), P(0.16 + 0.32 * i, GD - 0.05, GY + 1.0), 0.03, 0.03, DARK)

# the two towers: over the west and the north corner, each under a four-sided cap with its weather vane
for (u0, v0, side, top, tip, m) in ((-H_, H_ - 7.6, 7.6, 15.0, 21.0, 1), (-H_, -H_, 7.9, 16.2, 22.8, 2)):
    P = [(u0, v0), (u0 + side, v0), (u0 + side, v0 + side), (u0, v0 + side)]; c = (u0 + side / 2, v0 + side / 2)
    for n_, (a, b) in enumerate(edges(P)):
        o = ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1]); outer = abs((a[0] + b[0]) / 2 + H_) < 0.1 or abs(abs((a[1] + b[1]) / 2) - H_) < 0.1
        Q = T.front(a, b, top, EAVE - 0.4 if outer else EAVE + 0.6, BRICK, part='brick', proud=0.02 if outer else 0.0, yg=lambda s: 0, foot=1.0, seed=70 + n_ + m * 5)
        Q.win(side * 0.5, 0.8, top - 2.4, top - 1.2, panes=(2, 2), head='round', rise=0.4, depth=0.45, frame=DARK, sill=None, lit=n_ == 1); [Q.win(side * s, 0.5, top - 4.4, top - 3.5, panes=(1, 1), depth=0.45, frame=DARK, sill=None, lit=False) for s in (0.25, 0.75)]
        if outer: Q.box('plaster', side * 0.14, side * 0.86, 0, 0.03, top - 3.2, top - 2.9, WHITE, 'blr')
        Q.done(cap=False)
    E = grown(P, 1.0); tent(T, E, c, top - 0.35, tip, TAR, rows=3, curve=0.18); eave(T, E, top - 0.3, dim(TAR, 0.8)); soffit(T, P, [(c[0] + (p[0] - c[0]) * (side / 2 + 1) / (side / 2), c[1] + (p[1] - c[1]) * (side / 2 + 1) / (side / 2)) for p in P], top - 0.42, 0x5a463a)
    T.lathe('plaster', *c, [(0.35, tip - 0.5), (0.42, tip), (0.12, tip + 0.4), (0.05, tip + 0.5), (0.04, tip + 2.3)], DARK, 8); F.bar('plaster', (c[0], c[1], tip + 1.9), (c[0] + 0.9, c[1] - 0.5, tip + 1.9), 0.03, 0.4, DARK)

# the low block before its south-west side, under a lean-to roof
B0, B1, BV = -4.4, 8.8, 22.6; P = [(B0, H_), (B1, H_), (B1, BV), (B0, BV)]
for n_, (a, b) in enumerate(edges(P)):
    if a[1] == b[1] == H_: continue
    Q = wall(T, a, b, -1.8, G, GRAN, 'rubble', 80 + n_, foot=0.82); Q.done(cap=False); s_top = [(0, 2.6), (math.dist(a, b), 2.6)] if a[1] == b[1] else [(0, 2.6), (math.dist(a, b), 5.0)] if a[1] > b[1] else [(0, 5.0), (math.dist(a, b), 2.6)]
    Q = T.front(a, b, s_top, -1.8, BRICK, part='brick', proud=0.0, yg=lambda s: 0, foot=1.0, seed=84 + n_); m = max(1, round(Q.L / 3.4)); [Q.win(Q.L * (i + 0.5) / m, 0.9, 0.0, 1.5, panes=(2, 3), head='seg', rise=0.15, depth=0.3, frame=WHITE, sill=None, lit=i == 1) for i in range(m)]; Q.done(cap=False)
slope(T, (B1 + 0.4, BV + 0.5), (B0 - 0.4, BV + 0.5), (B1 + 0.4, H_), (B0 - 0.4, H_), 2.45, 5.15, SHEET, seams=0.8); T.face('plaster', [(B0 - 0.4, BV + 0.5, 2.4), (B1 + 0.4, BV + 0.5, 2.4), (B1 + 0.4, H_, 5.1), (B0 - 0.4, H_, 5.1)], 0x5a463a, (0, 0, -1))

# ---------------------------------------------------------------- the ring: the west and the north wing, two storeys under one grey roof of sheet
A1, A2 = L(2230, 92), L(2256, 124.5); N1, N2, N3, N4 = A1, L(2242, 78), L(2261, 62), L(2275, 61); I1, I2 = L(2247, 93), L(2263.5, 117); J1, J2 = L(2250, 88), L(2275, 67)
RC, R2, RM, RE = L(2240.5, 91), L(2259.8, 120.8), L(2250, 80.5), L(2272, 64.2); EV, RD = 0.1, 4.3
def windows(Q, rows, step=3.3, frame=0xe8d9b4, lit=0.3, skip=(), w=1.0, seed=0, head='seg'):
    m = max(1, round(Q.L / step))
    for r, (y, h) in enumerate(rows):
        for i in range(m):
            if (r, i) in skip: continue
            Q.win(Q.L * (i + 0.5) / m, w, y, y + h, panes=(2, 4), head=head, rise=0.14, depth=0.24, frame=frame, sill=0x8d8378, lit=((i * 7 + r * 5 + seed) % 10) / 10 < lit)
    return m
def yarddoor(Q, s, g, w=1.5, h=2.5, col=YEL): o = Q.cut(s, w, g - 0.05, g + h, 'seg', 0.2, 0.2, dim(BRICK, 0.85), floor=False); N = Q.dirs()[0]; Q.quad('boards', [(s - w / 2, -0.19, g - 0.05), (s + w / 2, -0.19, g - 0.05), (s + w / 2, -0.19, g + h), (s - w / 2, -0.19, g + h)], col, N)
def lantern(Q, s, y): Q.box('plaster', s - 0.12, s + 0.12, 0.12, 0.4, y - 0.3, y, 0xffd9a0, '', True); Q.box('plaster', s - 0.16, s + 0.16, 0.0, 0.46, y, y + 0.08, DARK, '')
for n_, (a, b, inner) in enumerate(((A1, A2, 0), (N2, N1, 0), (N3, N2, 0), (N4, N3, 0), (I2, I1, 1), (I1, J1, 1), (J1, J2, 1), (J2, N4, 0))):
    Q = wall(T, a, b, EV, G, BRICK if not inner else BRICK2, 'brick', 90 + n_, foot=0.86); g = [Q.yg(Q.L * i / 10) for i in range(11)]
    if inner:
        m = windows(Q, [(-2.7, 1.6)], 3.1, lit=0.35, seed=n_); ys = lambda s: Q.yg(s)
        for i in range(m):
            s = Q.L * (i + 0.5) / m; y = ys(s) + 0.05
            if y + 2.6 > -2.85 or Q.L < 8: continue
            yarddoor(Q, s, y) if i % 3 == 1 else Q.win(s, 1.0, y + 0.9, y + 2.2, panes=(2, 3), head='seg', rise=0.14, depth=0.24, frame=0xe8d9b4, sill=0x8d8378, lit=(i + n_) % 4 == 0)
            if i % 3 == 1: lantern(Q, s + 1.3, y + 2.35)
    else:
        for i in range(max(1, round(Q.L / 4.2))): s = Q.L * (i + 0.5) / max(1, round(Q.L / 4.2)); Q.win(s, 0.55, -1.9, -1.3, panes=(1, 1), depth=0.3, frame=DARK, sill=None, lit=False)
        Q.box('brick', 0, Q.L, 0, 0.14, -3.2, -2.95, dim(BRICK, 0.9), '')
        if n_ == 0:
            for i in range(9): s = Q.L * (i + 0.5) / 9; Q.win(s, 0.8, -6.2, -5.2, panes=(2, 2), depth=0.3, frame=DARK, sill=None, lit=False)
    Q.box('brick', 0, Q.L, 0, 0.18, EV - 0.45, EV - 0.02, dim(BRICK, 0.92), ''); Q.done(cap=False)
over = lambda p, q, d=0.45: [(p_[0] + n[0] * d, p_[1] + n[1] * d) for n in ((-(q[1] - p[1]) / math.dist(p, q), (q[0] - p[0]) / math.dist(p, q)),) for p_ in (p, q)]
for a, b, r0, r1 in ((A1, A2, RC, R2), (N2, N1, RM, RC), (N3, N2, RE, RM), (N4, N3, RE, RE), (I2, I1, R2, RC), (I1, J1, RC, RC), (J1, J2, RC, RM), (J2, N4, RE, RE)):
    slope(T, *over(a, b), r0, r1, EV - 0.1, RD, SHEET, seams=1.0); eave(T, over(a, b), EV - 0.05, DARK, 0.16, 0.14, closed=False)
slope(T, J2, J2, RM, RE, EV, RD, SHEET)
for p, q in ((RC, R2), (RC, RM), (RM, RE)): T.bar('plaster', (*p, RD + 0.04), (*q, RD + 0.04), 0.3, 0.14, dim(SHEET, 0.8))
for p in (mix(RC, R2, 0.25), mix(RC, R2, 0.62), mix(RC, RM, 0.7), mix(RM, RE, 0.55)): chimney(T, *p, RD - 0.6, RD + 1.5, 0.8)
for t in (0.2, 0.45, 0.7, 0.92):                                               # (low dormers over the yard)
    a, b = over(I1, I2, -0.45); m = mix(mix(I1, I2, t), mix(RC, R2, t), 0.45); d = (math.cos(math.atan2(I2[1] - I1[1], I2[0] - I1[0])), math.sin(math.atan2(I2[1] - I1[1], I2[0] - I1[0]))); n = (-d[1], d[0]); n = n if (I1[0] - RC[0]) * n[0] + (I1[1] - RC[1]) * n[1] > 0 else (-n[0], -n[1]); y = EV + (RD - EV) * 0.45
    P = lambda x, o, h: (m[0] + d[0] * x + n[0] * o, m[1] + d[1] * x + n[1] * o, y + h); T.face('boards', [P(-0.8, 0.5, -0.5), P(0.8, 0.5, -0.5), P(0.8, 0.5, 0.55), P(0.4, 0.5, 0.85), P(-0.4, 0.5, 0.85), P(-0.8, 0.5, 0.55)], 0x51545c, (*n, 0)); F.face('glass', [P(-0.45, 0.53, -0.1), P(0.45, 0.53, -0.1), P(0.45, 0.53, 0.5), P(-0.45, 0.53, 0.5)], 0x8a7a50, (*n, 0), True)
    for x0, h0, x1, h1 in ((-1.0, 0.45, -0.45, 0.92), (-0.45, 0.92, 0.45, 0.92), (0.45, 0.92, 1.0, 0.45)): T.face('plaster', [P(x0, 0.75, h0), P(x1, 0.75, h1), P(x1, -1.6, h1), P(x0, -1.6, h0)], SHEET, (*[q * (x0 + x1) for q in d], 2))

# the house over the gate's west side, under a tent of a roof
GP = [A2, L(2252, 130), L(2262.5, 140), L(2268, 135.5), L(2273.5, 125), I2]; gc = L(2262.6, 128.6)
for n_, (a, b) in enumerate(edges(GP)):
    if math.dist(mix(a, b, 0.5), mix(A2, I2, 0.5)) < 1: continue
    Q = wall(T, a, b, EV + 0.4, G, BRICK2, 'brick', 110 + n_, foot=0.86); m = windows(Q, [(-2.6, 1.7), (-6.0, 1.6)], 3.2, lit=0.3, seed=n_ + 3) if Q.L > 4.5 else 0; Q.box('brick', 0, Q.L, 0, 0.18, EV - 0.1, EV + 0.38, dim(BRICK, 0.92), ''); Q.done(cap=False)
tent(T, grown(GP, 0.45), gc, EV + 0.3, RD + 1.4, SHEET, rows=3); eave(T, grown(GP, 0.45), EV + 0.35, DARK, 0.16, 0.14); chimney(T, gc[0] + 1.6, gc[1] + 1.2, RD - 0.4, RD + 2.4, 0.8)

# ---------------------------------------------------------------- the bakery wing, the round foot of the old south tower at its end: the gate is between this and the west wing
K1, K2, K3, K4 = L(2286.5, 121.3), L(2316.5, 103.2), L(2324, 117.6), L(2296.6, 135.2); BE, BR = -2.0, 3.0; ka, kb = mix(K1, K4, 0.5), mix(K2, K3, 0.5)
PORCH = 0.32
for n_, (a, b) in enumerate(edges([K1, K2, K3, K4])):
    mid = mix(a, b, 0.5); end_ = min(math.dist(mid, ka), math.dist(mid, kb)) < 1; Lw = math.dist(a, b)
    Q = wall(T, a, b, [(0, BE), (Lw / 2, BR), (Lw, BE)] if end_ else BE, G, BRICK2, 'brick', 120 + n_, foot=0.86); yard = math.dist(mid, mix(K1, K2, 0.5)) < 1
    if end_: windows(Q, [(-4.6, 1.6)], 3.6, lit=0.3, seed=n_); Q.win(Lw / 2, 1.2, -1.0, 0.8, panes=(2, 4), head='round', rise=0.5, depth=0.25, frame=0xe8d9b4, sill=0x8d8378, lit=True)
    else:
        m = max(1, round(Lw / 3.4))
        for i in range(m):
            s = Lw * (i + 0.5) / m; y = Q.yg(s)
            if yard and i in (2, 6): yarddoor(Q, s, y, 1.7, 2.6); lantern(Q, s + 1.5, y + 2.5)
            else: Q.win(s, 1.15, y + 1.4 if yard else -6.2, y + 3.2 if yard else -4.6, panes=(2, 4), head='seg', rise=0.16, depth=0.24, frame=0xe8d9b4, sill=0x8d8378, lit=i % 3 == 0)
    Q.done(cap=False)
for a, b, r0, r1 in ((K2, K1, kb, ka), (K4, K3, ka, kb)): slope(T, *over(a, b), r0, r1, BE - 0.15, BR + 0.05, SHEET, rows=3, seams=1.0); eave(T, over(a, b), BE - 0.1, DARK, 0.16, 0.14, closed=False)
T.bar('plaster', (*ka, BR + 0.1), (*kb, BR + 0.1), 0.3, 0.14, dim(SHEET, 0.8)); [chimney(T, *mix(ka, kb, t), BR - 0.6, BR + 1.7, 0.9) for t in (0.2, 0.5, 0.78)]
Z1, Z2, Z3 = L(2272.6, 136.2), L(2289.3, 126.0), L(2278, 146); K0 = L(2296.6, 135.2); ZE, ZR = -3.4, -0.2
ROUND = [Z1, L(2268.0, 143.6), L(2267.4, 146.4), L(2269, 148.9), L(2272, 150.1), L(2275.2, 150), L(2277.4, 148.4), Z3]
for n_, (a, b) in enumerate(edges([*ROUND, K0, Z2])):
    if math.dist(mix(a, b, 0.5), mix(K0, Z2, 0.5)) < 1: continue
    Q = wall(T, a, b, ZE, G, BRICK2 if n_ % 9 > 1 else BRICK, 'brick', 130 + n_, foot=0.86)
    if Q.L > 6: windows(Q, [(-6.0, 1.5)], 3.4, lit=0.3, seed=n_)
    Q.done(cap=False)
rz, r9 = mix(Z1, Z3, 0.5), mix(Z2, K0, 0.5)
for a, b, r0, r1 in ((Z2, Z1, r9, rz), (Z3, K0, rz, r9)): slope(T, *over(a, b), r0, r1, ZE - 0.1, ZR, SHEET, seams=1.0); eave(T, over(a, b), ZE - 0.05, DARK, 0.16, 0.14, closed=False)
for a, b in list(zip(ROUND, ROUND[1:])): slope(T, *over(a, b, -0.45), rz, rz, ZE - 0.1, ZR, SHEET)
a, b = K2, K1; Q = wall(T, a, b, BE, G, BRICK2, 'brick', 1); s = Q.L * PORCH; g = Q.yg(s); [T.lathe('plaster', *Q.P(s + e * 1.2, 1.5, 0)[:2], [(0.18, g - 0.3), (0.16, g + 0.3), (0.13, g + 2.6), (0.2, g + 2.75)], WHITE, 10) for e in (-1, 1)]; Q.box('plaster', s - 1.6, s + 1.6, 0, 1.8, g + 2.75, g + 3.0, WHITE, ''); Q.box('plaster', s - 1.7, s + 1.7, 0, 1.9, g + 3.0, g + 3.1, SHEET, '')          # (its white porch)

# ---------------------------------------------------------------- the round gun tower at the lake: granite, two rows of gun holes, a flat cone of dark sheet
gu, gv = L(2335.4, 112.0); R, n = 12.5, 28; GE, GT = -5.6, 0.9; ring = [(gu + R * math.cos(2 * math.pi * i / n), gv + R * math.sin(2 * math.pi * i / n)) for i in range(n)]
for i, (a, b) in enumerate(edges(ring)):
    Q = wall(T, a, b, GE, G, GRAN, 'rubble', 150 + i, foot=0.82)
    if i % 4 == 1: Q.win(Q.L / 2, 1.0, GE - 2.4, GE - 1.2, panes=(2, 2), head='round', rise=0.45, depth=0.7, frame=WHITE, sill=None, lit=i % 8 == 1)
    if i % 4 == 3: Q.win(Q.L / 2, 0.9, GE - 5.6, GE - 4.6, panes=(2, 2), head='round', rise=0.4, depth=0.7, frame=WHITE, sill=None, lit=False)
    Q.done(ends='', cap=False)
E = [(gu + (R + 0.7) * math.cos(2 * math.pi * i / n), gv + (R + 0.7) * math.sin(2 * math.pi * i / n)) for i in range(n)]; tent(T, E, (gu, gv), GE - 0.2, GT, 0x4b4f5c, rows=3); eave(T, E, GE - 0.15, 0x3a3c46, 0.2, 0.16); T.lathe('plaster', gu, gv, [(0.5, GT - 0.25), (0.45, GT + 0.4), (0.05, GT + 0.7)], DARK, 8)

# ---------------------------------------------------------------- the lake wall with its light walk on top, the new brick house of 1977 to 1988 before the north corner, the two small towers
def strip(P, top, col, part, cap, seed, lid=0.18):
    """A low house or a broad wall over four corners, a light lid on it."""
    for n_, (a, b) in enumerate(edges(P)): Q = wall(T, a, b, top, G, col, part, seed + n_, foot=0.84); Q.done(cap=False)
    E = grown(P, 0.12)
    for a, b in edges(E): T.face('plaster', [(*a, top), (*b, top), (*b, top + lid), (*a, top + lid)], cap, (-(b[1] - a[1]), b[0] - a[0], 0))
    n = max(1, round(math.dist(P[0], P[1]) / 5))
    for i in range(n): T.face('plaster', [(*mix(E[0], E[1], i / n), top + lid), (*mix(E[0], E[1], (i + 1) / n), top + lid), (*mix(E[3], E[2], (i + 1) / n), top + lid), (*mix(E[3], E[2], i / n), top + lid)], dim(cap, 0.96 + 0.05 * (i % 2)), (0, 0, 1))
V1, V2, V3, V4 = L(2284.5, 47.5), L(2314.5, 66), L(2309, 68), L(2282.2, 53.6); V5, V6 = L(2333.4, 99.8), L(2327.5, 98); NT = [L(2280, 61), V4, L(2291, 58.5), L(2286.5, 65.5)]; DT = [L(2309, 68), L(2305.5, 71.5), L(2310, 76), L(2313, 73)]
strip([V1, V2, V3, V4], -11.2, 0xa65a45, 'brick', 0xb9b4ad, 190); strip([V2, V5, V6, V3], -8.9, GRAN, 'rubble', 0xa9a49e, 195); strip([N4, V4, L(2283.2, 54.6), L(2276, 62)], -4.6, BRICK, 'brick', 0x8d8780, 200); strip(NT, -4.4, 0xb98a70, 'brick', 0xb9b4ad, 205)
for n_, (a, b) in enumerate(edges(DT)): Q = wall(T, a, b, -5.2, G, BRICK, 'brick', 210 + n_, foot=0.84); Q.win(Q.L / 2, 0.6, -7.2, -6.2, panes=(1, 2), head='round', rise=0.3, depth=0.3, frame=DARK, sill=None, lit=n_ == 1); Q.done(cap=False)
E = grown(DT, 0.4); tent(T, E, (sum(p[0] for p in DT) / 4, sum(p[1] for p in DT) / 4), -5.3, -2.6, TAR); eave(T, E, -5.25, DARK, 0.16, 0.14)

# ---------------------------------------------------------------- the ground: cobbles in the yards, rocks at the keep's foot, the ramp up to the gate
for a, b, n, r, s in (((-H_ + 1, H_ + 1.0), (B0 - 1, H_ + 1.2), 16, (0.35, 1.0), 0.8), ((B0 - 0.5, BV + 0.8), (B1, BV + 0.8), 16, (0.35, 0.9), 0.6), ((B1 + 1.2, H_ + 1.4), (H_, H_ + 0.9), 16, (0.35, 1.0), 0.9), ((H_ + 0.9, H_), (H_ + 0.8, 3.2), 18, (0.3, 0.8), 0.45),
                      ((H_ + 0.8, -3.0), (H_ + 0.9, -H_), 16, (0.3, 0.75), 0.45), ((H_, -H_ - 0.8), (3.2, -H_ - 0.7), 14, (0.3, 0.7), 0.4), ((-3.2, -H_ - 0.7), (-H_, -H_ - 0.8), 14, (0.3, 0.8), 0.4), ((-H_ - 0.8, -H_), (-H_ - 0.8, H_), 24, (0.3, 0.8), 0.45)): boulders(F, a, b, G, n, r, s, seed=round(a[0] * 7 + b[1]))
YARD = [(2272, 136), (2269, 134), (2274, 125), (2264, 116), (2248, 92), (2251, 88), (2275, 68), (2287, 66), (2292, 60), (2307, 72), (2324, 98), (2322, 112), (2316, 102), (2287, 121), (2289, 125)]
S.ground('setts', *YARD); S.ground('setts', (2263, 146), (2262.8, 140), (2268, 135.8), (2272.4, 136.6), (2268, 143.4), (2267, 147))
RA, RB = (2250.0, 167.0), (2264.9, 143.8); y0, y1 = M.ground(*RA) + 0.02, -9.45; dl = math.dist(RA, RB); d = ((RB[0] - RA[0]) / dl, (RB[1] - RA[1]) / dl); n = (-d[1], d[0]); HWR = 2.7; P = lambda s, o: (RA[0] + d[0] * s + n[0] * o, RA[1] + d[1] * s + n[1] * o); Y = lambda s: y0 + (y1 - y0) * s / dl
S.slab([P(0, -HWR), P(dl, -HWR), P(dl, HWR), P(0, HWR)], [(*P(0, -HWR), y0), (*P(dl, -HWR), y1), (*P(0, HWR), y0)]); m = 9
for i in range(m):
    s0, s1 = dl * i / m, dl * (i + 1) / m; q = lambda s, o, y: (*S.uv(P(s, o)), y); k.face('cobbles', [q(s0, -HWR, Y(s0) + 0.01), q(s1, -HWR, Y(s1) + 0.01), q(s1, HWR, Y(s1) + 0.01), q(s0, HWR, Y(s0) + 0.01)], dim(0xa7a099, 0.96 + 0.05 * (i % 2)), (0, 0, 1))
    for e in (-1, 1): g0, g1 = (M.ground(*P(s, e * (HWR + 0.3))) - 0.5 for s in (s0, s1)); k.face('rubble', [q(s0, e * HWR, min(g0, Y(s0) - 0.1)), q(s1, e * HWR, min(g1, Y(s1) - 0.1)), q(s1, e * HWR, Y(s1) + 0.02), q(s0, e * HWR, Y(s0) + 0.02)], GRAN, (n[0] * e, n[1] * e, 0))
for e in (-1, 1):                                                              # (a rail of dark iron on its high part)
    for i in range(7): s = dl * (0.32 + 0.62 * i / 6); f.bar('plaster', (*S.uv(P(s, e * (HWR - 0.12))), Y(s)), (*S.uv(P(s, e * (HWR - 0.12))), Y(s) + 1.0), 0.07, 0.07, DARK)
    for h in (0.5, 1.0): f.bar('plaster', (*S.uv(P(dl * 0.32, e * (HWR - 0.12))), Y(dl * 0.32) + h), (*S.uv(P(dl * 0.94, e * (HWR - 0.12))), Y(dl * 0.94) + h), 0.05, 0.05, DARK)
    S.wall(P(dl * 0.32, e * (HWR - 0.05)), P(dl * 0.94, e * (HWR - 0.05)), top=y1 + 1.0, both=True)

# ---------------------------------------------------------------- what a car meets (the keep's own walls are in_hamelinna.py's)
def stop(P, top=30.0): S.wall(*[W(*p) for p in round_(P)], top=top)
stop([A1, A2, *GP[1:5], I2, I1, J1, J2, N4, N3, N2]); stop([K1, K2, K3, K0, *ROUND[::-1], Z2]); stop(ring); stop([V1, V2, V3, V4], -10.4); stop([V2, V5, V6, V3], -8.0); stop([N4, V4, L(2283.2, 54.6), L(2276, 62)], -3.8); stop(NT, -3.6); stop(DT, -3)
stop([(B0, H_), (B1, H_), (B1, BV), (B0, BV)])
S.free(2289.5, 86.5, 0, 60, 40); S.free(2300, 138, 0, 34, 13)                                            # (the survey's one lump)
S.clear((2229, 91), (2242, 76), (2261, 60), (2275, 59), (2284, 46), (2316, 65), (2335, 99), (2349, 106), (2349, 119), (2340, 126), (2324, 126), (2297, 137), (2276, 152), (2266, 150), (2252, 168), (2248, 165), (2262, 141), (2251, 130))
k.shade(2.0, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
