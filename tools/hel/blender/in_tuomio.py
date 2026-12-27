"""Inside Helsinki's Cathedral (C. L. Engel, 1852), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is
senate.py, whose south, west and north doors stand open at the same places.

What is known: the plan of a Greek cross, an arm behind each portico, each ending round, with a gallery on white columns; the crossing under the dome between four
massive piers; white and pale blue-grey plaster, arches with sunk panels and gold stars, the great candle chandelier, the gilt frame of the altarpiece in the east, the
golden pulpit on a pier, the pews, the organ over the western door. What is guessed: the depth of the walls, the height of the vaults, how the pews stand (an aisle is
kept in every arm and the crossing is left empty).
u: east, v: south, 0 0 under the dome's middle.
Run: /tmp/bv/bin/python tools/hel/blender/in_tuomio.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

WHITE_, PALE, BLUE, FLOOR, GILT, OAK_ = 0xf1eee8, 0xdfe3e6, 0xb9c6d2, 0xc9b99a, 0xd2a94c, 0x9c7448
HW, IN, BLK, R, C, FL = 11.6, 23.0, 16.6, 6.5, 15.4, 19.7                                       # (an arm's half width, its door wall, the block's corner; the arm inside: half its width, where it turns round)
out = [(HW, IN), (HW, BLK), (BLK, BLK), (BLK, HW), (IN, HW), (IN, -HW), (BLK, -HW), (BLK, -BLK), (HW, -BLK), (HW, -IN), (-HW, -IN), (-HW, -BLK), (-BLK, -BLK), (-BLK, -HW), (-IN, -HW), (-IN, HW), (-BLK, HW), (-BLK, BLK), (-HW, BLK), (-HW, IN)]
t = math.radians(-1.27); begin('tuomio', (377.2, 9852.2), (377.2 + math.cos(t), 9852.2 + math.sin(t)), out, FL, 42.0, FL + 5.4, 44.0, city='hel')
SPRING = FL + 9.4; k = kit('in')
D = {n: door(q, at, 3.0, 2.6, FL + 5.4, g=FL) for n, q, at in ((0, 'the south portico', (0, IN)), (1, 'the west portico', (-IN, 0)), (2, 'the north portico', (0, -IN)))}
for d in D.values(): gate(d, leaf=0xe9e6df, thick=1.05, col=WHITE_)

# ---------------------------------------------------------------- floors
stone = lambda i, j: dim(FLOOR, 0.93 + 0.05 * ((i * 5 + j * 3) % 4))
cross = unary_union([box(-R, -C, R, C), box(-C, -R, C, R), *[Point(a * C, b * C).buffer(R, 8) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))], *[box(-1.55 if a == 0 else min(a * 20, a * IN), -1.55 if b == 0 else min(b * 20, b * IN), 1.55 if a == 0 else max(a * 20, a * IN), 1.55 if b == 0 else max(b * 20, b * IN)) for a, b in ((0, 1), (-1, 0), (0, -1))]])
hall(cross, col=stone, ceil=None, size=1.3, cy=42.0)

# ---------------------------------------------------------------- the four arms: i 0 south, 1 west, 2 north, 3 east (the altar)
def T(i, s, o): c, n = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]; return (s * c - o * n, s * n + o * c)
for i in range(4):
    W = lambda s, o: T(i, s, o); mid = W(0, C); ang = 90 + 90 * i
    # its two sides: a niche between flat pillars, a window over it, a cornice
    for e in (-1, 1):
        l = Line(W(e * R, R), W(e * R, C), W(-e, 0)); L = l.L; n = arch(L / 2, 3.4, FL + 0.5, FL + 4.1); w = arch(L / 2, 2.2, FL + 6.3, FL + 7.6)
        face(k, 'lit render', l, sheet(0, L, FL, SPRING).difference(n).difference(w), 2.4, WHITE_); reveal(k, l, n, 0, 0.7, PALE); face(k, 'lit render', l, n, 2.4, BLUE, -0.7); band(k, l, n, 0.22, WHITE_); window(k, l, w, 0.6, WHITE_, bars=(3, 3), glow=1.6)
        for a in (0.55, L - 0.55): l.block(k, 'lit render', a - 0.42, a + 0.42, 0, 0.16, FL, SPRING - 0.9, WHITE_, 'ib'); l.block(k, 'lit render', a - 0.52, a + 0.52, 0, 0.26, SPRING - 1.5, SPRING - 0.8, dim(WHITE_, 0.96), 'i')
        l.block(k, 'lit render', 0, L, 0, 0.35, SPRING - 0.75, SPRING, WHITE_, 'iaz'); l.block(k, 'lit metal', 0, L, 0.35, 0.37, SPRING - 0.5, SPRING - 0.38, GILT, 'iaz'); both(l.a, l.b, l.n, SPRING)
    # the round end
    G = math.degrees(math.asin(1.6 / R)); round_ = lambda r: [*bow(*mid, r, ang - 90, ang - G, 6), *bow(*mid, r, ang - G, ang + G, 1), *bow(*mid, r, ang + G, ang + 90, 6)]          # (its middle piece as wide as the door)
    P = round_(R)
    for j, l in enumerate(P):
        open_ = j == 6 and i != 3; top = FL + 5.4
        w = arch(l.L / 2, 1.0, FL + 6.7, FL + 8.0) if j in (1, 3, 9, 11) else None; s = sheet(0, l.L, top if open_ else FL, SPRING); face(k, 'lit render', l, s.difference(w) if w else s, 2.4, WHITE_ if j % 2 == 0 else PALE)
        if w: window(k, l, w, 0.4, WHITE_, bars=(2, 3), glow=0.5)
        l.block(k, 'lit render', -0.03, l.L + 0.03, 0, 0.3, SPRING - 0.7, SPRING, WHITE_, 'iaz'); l.block(k, 'lit metal', 0, l.L, 0.3, 0.32, SPRING - 0.5, SPRING - 0.38, GILT, 'iaz')
        if not open_: both(l.a, l.b, l.n, SPRING)
    conch(k, *mid, R, SPRING, R, lambda a, b: BLUE if b < 5 else WHITE_, ang - 90, ang + 90, 13, 6)
    # the vault before it, its sunk panels
    a, b = W(0, R), W(0, C); barrel(k, a, b, R, SPRING, R, PALE, n=14, step=2.2); v = Line(a, b, (-(b[1] - a[1]), b[0] - a[0]))
    for s in (0.7, 4.4, L - 0.5): rib(k, v, s, 1.1 if s < 1 else 0.8, R, SPRING, R, WHITE_, 14, 0.3)
    for s in (2.55, 6.3):
        for q in range(1, 13):                                                            # (a gilt star in each)
            g = math.pi * (q + 0.5) / 14; o, y = -(R - 0.04) * math.cos(g), SPRING + (R - 0.04) * math.sin(g); u0, v0, _ = v.P(s, o, y); k.box('lit metal', u0 - 0.16, u0 + 0.16, v0 - 0.16, v0 + 0.16, y - 0.12, y - 0.04, GILT, 't')
    if i == 3: continue
    # the gallery on its columns, with the way to the door between the middle two
    G0, G1, r = FL + 5.55, FL + 6.05, 5.1
    for j, l in enumerate(round_(r)):
        l.block(k, 'lit render', -0.02, l.L + 0.02, -0.3, 0, G0 - 0.15, G1, WHITE_, 'iaz'); l.block(k, 'lit render', 0, l.L, -0.2, -0.08, G1, G1 + 0.85, PALE, 'azb'); l.block(k, 'lit wood', 0, l.L, -0.28, 0.02, G1 + 0.85, G1 + 0.95, OAK_, 'az')
        o = P[j]; Q = [(*l.a, G0), (*l.b, G0), (*o.b, G0), (*o.a, G0)]; k.face('lit render', Q, WHITE_, (0, 0, -1)); k.face('lit wood', [(p[0], p[1], G1) for p in Q], OAK_, (0, 0, 1))
    for g in (-76, -50, -25, 25, 50, 76): q = math.radians(ang + g); pillar(k, mid[0] + 4.95 * math.cos(q), mid[1] + 4.95 * math.sin(q), 0.27, FL, G0 - 0.1, WHITE_, cap=WHITE_, n=10, foot=0.3)
    # the pews to both sides of the aisle
    way = W(0, -1)
    for e in (-1, 1): p, q = W(e * 2.3, R + 1.6), W(e * 5.9, C - 1.2); pews(k, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), way, 0.98, OAK_, ends=0x7f5a36)
    chandelier(k, *W(0, 11.5), FL + 6.6, 0.75, SPRING + R - 0.2, 8, GILT, 1.0, 1)
    if i == 1: l = Line(W(4, C + 4.6), W(-4, C + 4.6), W(0, -1)); organ(k, l, 4.0, 6.6, G1 + 0.1, 7.2, -0.6, 0.8, 0xe6e0d2, 0xd9d6cc, 3)

# ---------------------------------------------------------------- the crossing: four piers, pendentives, the dome
for a in (-1, 1):
    for b in (-1, 1):
        for p, q, n in (((a * (R + 0.02), b * (R - 0.02)), (a * (R + 0.9), b * (R - 0.02)), (0, -b)), ((a * (R - 0.02), b * (R + 0.02)), (a * (R - 0.02), b * (R + 0.9)), (-a, 0))):
            l = Line(p, q, n); l.block(k, 'lit render', 0, l.L, 0, 0.2, FL, SPRING - 0.9, WHITE_, 'ib'); l.block(k, 'lit render', -0.1, l.L + 0.1, 0, 0.42, SPRING - 1.6, SPRING, dim(WHITE_, 0.97), 'i'); l.block(k, 'lit metal', 0, l.L, 0.42, 0.44, SPRING - 1.3, SPRING - 1.1, GILT, 'iaz')
        post(a * (R + 0.45), b * (R + 0.45), 0.65, 0.65, SPRING)
TOP = SPRING + R
pendentives(k, 0, 0, R, R, SPRING, TOP, PALE); drum(k, 0, 0, R, TOP, TOP + 1.0, lambda u, v, y: WHITE_, n=28); dome(k, 0, 0, R, TOP + 1.0, 5.2, lambda i, j: PALE if j % 2 else WHITE_, n=28, m=6, eye=0.9)
for l in bow(0, 0, R - 0.02, 0, 360, 28): l.block(k, 'lit render', -0.04, l.L + 0.04, 0, 0.35, TOP - 0.1, TOP + 0.25, WHITE_, 'iaz'); l.block(k, 'lit metal', 0, l.L, 0.35, 0.37, TOP + 0.02, TOP + 0.14, GILT, 'iaz')
drum(k, 0, 0, 0.9, TOP + 6.1, TOP + 7.2, DUSK2, n=12); dome(k, 0, 0, 0.9, TOP + 7.2, 0.3, DUSK2, n=12, m=2)
chandelier(k, 0, 0, FL + 7.2, 1.7, TOP + 7.2, 16, GILT, 2.2, 3)

# ---------------------------------------------------------------- the altar in the east, the pulpit
dais(k, Polygon([(C - 0.4, -4.9), (C - 0.4, 4.9), (C + 3.9, 4.9), (C + 5.8, 2.4), (C + 5.8, -2.4), (C + 3.9, -4.9)]), FL, FL + 0.5, 0xb9aa8d, stairs=3)
l = Line((C + 5.2, -2.6), (C + 5.2, 2.6), (-1, 0)); y = FL + 0.5; altar(k, l, 2.6, 2.6, y, 1.6)
l.block(k, 'lit render', 0.2, 5.0, 0, 0.5, y, y + 1.5, WHITE_, 'ib'); picture(k, Line(l.p(0, 0.3), l.p(l.L, 0.3), l.n), arch(2.6, 2.5, y + 1.7, y + 4.9), 0, (0x3a3436, 0x6b4a38, 0x9a7c5c, 0x54617c, 0xc9b98c), 0.3, GILT)
for s in (0.7, 4.5): u, v = l.p(s, 0.35); pillar(k, u, v, 0.26, y + 1.5, y + 6.4, GILT, 'lit metal', GILT, 10, 0.25, stop=False)
l.block(k, 'lit metal', 0.2, 5.0, 0, 0.75, y + 6.4, y + 7.0, GILT); k.face('lit metal', [l.P(0.2, 0.7, y + 7.0), l.P(5.0, 0.7, y + 7.0), l.P(2.6, 0.7, y + 8.3)], GILT, l.N)
for s, e in ((0.2, -1), (5.0, 1)): k.face('lit metal', [l.P(s, 0, y + 7.0), l.P(s, 0.7, y + 7.0), l.P(2.6, 0.7, y + 8.3), l.P(2.6, 0, y + 8.3)], dim(GILT, 1.05), (0, e, 1))
H.lamps.append((C + 3.0, 0, FL + 4.6, 4.0))
rail(k, (C - 0.9, -4.6), (C - 0.9, 4.6), col=0xe7e3da, part='lit render')
u, v = R - 0.5, -R + 0.5; k.lathe('lit metal', u, v, [(0.16, FL), (0.16, FL + 1.5), (0.5, FL + 2.2), (0.95, FL + 2.5), (0.95, FL + 3.6), (1.05, FL + 3.7)], GILT, 8); k.lathe('lit metal', u, v, [(1.2, FL + 6.0), (1.25, FL + 6.3), (0.5, FL + 6.9), (0.1, FL + 7.6)], GILT, 8); post(u, v, 0.6, 0.6, FL + 4)
end(power=1.35, zones=None, free=[])
