"""Inside Kallio Church (Lars Sonck, 1912), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is kallio.py, whose
great arch in the north stands open at the same place.

What is known, from photographs: the one round arch at the end of the avenue of limes, two oak doors in it under a plastered field with two blue lamps; the long nave under
one round vault with white ribs dotted along their edges, the high windows cut up into it, the galleries along both sides with their arches; the tall chancel arch with its
green pattern, the blue vault and the tall windows behind the altar, the low wall with its red-brown wooden relief and the green that climbs beside it; the white pulpit
with its canopy at the left, the small modern organ at the right; the dark iron chandeliers in rings one under another along the middle; dark pews, a dark red carpet on a
pale stone floor. What is guessed: the porch's inside, the galleries' height and their columns' places, how the organ over the entrance looks, the depth of the walls. The
post between the two doors is left out and the middle aisle is 3.4 m wide for a car.
u: east, v: south, 0 0 under the middle of the roof.
Run: /tmp/bv/bin/python tools/hel/blender/in_kallio.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

CREAM, VAULT, WHITE_, YELL, BLUE, SKY, OAK_, DARK, RED, GREEN, OLIVE, IRON = 0xe3d8c6, 0xd9c8ae, 0xf0ece2, 0xe2d0a4, 0xaebcc2, 0xa3b3ba, 0x9a5c30, 0x55301f, 0x4d141c, 0x5f7a62, 0xcfc9a6, 0x332a28
def ladder(l, shape, off, o, step, cols, half, high, foot=0.4):
    """Small painted fields one after another along a round arch, off metres outside its edge: down both legs and round the top."""
    a0, b0, a1, b1 = shape.bounds; c, r = (a0 + a1) / 2, (a1 - a0) / 2 + off; y1 = b1 - (a1 - a0) / 2; n = max(3, round(math.pi * r / step)); m = int((y1 - b0 - foot) / step)
    P = [(c + g * r, y1 - step * (i + 0.5), math.pi / 2 * (1 - g)) for g in (-1, 1) for i in range(m)] + [(c + r * math.cos(math.pi * (i + 0.5) / n), y1 + r * math.sin(math.pi * (i + 0.5) / n), math.pi * (i + 0.5) / n) for i in range(n)]
    for i, (s, y, t) in enumerate(P):
        x, z = math.cos(t), math.sin(t); k.face('lit render', [l.P(s + a * x - b * z, o, y + a * z + b * x) for a, b in ((-half, -high), (half, -high), (half, high), (-half, high))], cols[i % len(cols)], l.N)
FL, HN, HA, SP, RISE, GY = 30.35, 8.6, 12.9, 39.6, 8.2, 35.2                              # (floor; half the nave, out to an aisle's wall; the vault's foot and rise; the galleries' floor)
half = [(0, 27.1), (3.45, 26.2), (6.0, 23.6), (6.9, 20.2), (6.0, 18.6), (14.6, 18.6), (14.6, 19.2), (25.6, 19.2), (25.6, 7.2), (14.6, 7.2), (14.6, 8.4), (6.0, 8.4), (6.0, 6.2), (9.4, 6.2), (9.4, 4.7), (13.6, 4.7), (13.6, -19.6), (11.5, -19.6), (11.5, -22.4), (11.2, -23.8), (10.2, -24.9), (8.7, -25.3), (5.1, -25.3), (5.1, -29.1)]
out = half + [(-u if u != 25.6 else -24.0, v) for u, v in half[::-1][:-1]]
begin('kallio', (268.0, 8302.0), (269.0, 8302.0), out, FL, 47.6, FL + 2.75, 50.0, city='hel')
k = kit('in'); parts.hold(0.3); H.bright = 0.58; north = door('the great arch', (0, -29.1), 3.7, 2.6, FL + 2.72); gate(north, None, OAK_, 0.95, 0xb8b3aa)
def fence(*P, top=FL + 7):
    for g in (-1, 1):
        for a, b in zip(P, P[1:]): both((g * a[0], a[1]), (g * b[0], b[1]), (-(b[1] - a[1]) * g, b[0] - a[0]), top)

# ---------------------------------------------------------------- the porch: a low room before the church
PORCH = box(-4.4, -28.2, 4.4, -21.9); stone = lambda i, j: (0xb9b3a8, 0xaca69c, 0xc3bdb1)[(i * 5 + j * 3) % 3]
hall(unary_union([PORCH, box(-1.85, -29.1, 1.85, -28.1)]), col=stone, ceil=0xe9e0d0, size=0.9, cy=FL + 4.3); hall(box(-1.8, -21.95, 1.8, -21.0), col=stone, ceil=None, size=0.9, cy=FL + 4)
for g in (-1, 1): l = Line((g * 4.4, -28.2), (g * 4.4, -21.9), (-g, 0)); face(k, 'lit render', l, sheet(0, l.L, FL + 1.25, FL + 4.3), 2.4, CREAM); l.block(k, 'lit wood', 0, l.L, 0, 0.08, FL, FL + 1.25, dim(OAK_, 0.8), 'iaz')
for v, n, w, h in ((-28.2, 1, 3.7, 2.72), (-21.9, -1, 3.6, 2.9)):
    l = Line((-4.4, v), (4.4, v), (0, n)); d = arch(4.4, w, FL - 1, FL + h - 0.8, 0.8) if n < 0 else sheet(4.4 - w / 2, 4.4 + w / 2, FL - 1, FL + h); face(k, 'lit render', l, sheet(0, 8.8, FL, FL + 4.3).difference(d), 2.4, CREAM)
    if n < 0: band(k, l, arch(4.4, w, FL, FL + h - 0.8, 0.8), 0.25, dim(OAK_, 0.9), 0, 0.1, 'lit wood'); reveal(k, l, d, 0, 0.9, CREAM, foot=False)
globes(k, 0, -25.0, FL + 3.4, FL + 4.3, 0.24, 1, power=2.6)
for g in (-1, 1): globes(k, g * 3.0, -26.4, FL + 3.4, FL + 4.3, 0.18, 1, power=1.4)

# ---------------------------------------------------------------- the nave's floor, the middle carpet between its pale edges
floor_ = lambda i, j: (0xb7b0a4, 0xbfb8ab, 0xb0a99d)[(i * 3 + j) % 3]
hall(box(-HN, -21.0, HN, 6.2), col=floor_, ceil=None, size=1.2, cy=47.0, part='lit limestone')
for g in (-1, 1): hall(box(min(g * HN, g * HA), -19.0, max(g * HN, g * HA), 4.1), col=floor_, ceil=0xe9e0d0, size=1.2, cy=GY - 0.45, part='lit limestone')
for i in range(11): v0, v1 = -20.6 + 2.25 * i, -20.6 + 2.25 * (i + 1); k.face('lit render', [(-1.0, v0, FL + 0.012), (1.0, v0, FL + 0.012), (1.0, v1, FL + 0.012), (-1.0, v1, FL + 0.012)], RED, (0, 0, 1))

# ---------------------------------------------------------------- the sides: columns, the gallery's white front, its arches, the high windows
N, M_ = 6, 23.1 / 6; WIN = [21.0 + v for v in (3.35, -0.95, -5.4, -9.9, -14.35, -18.6)]; HOLE = [arch(s, 3.1, SP, 43.9, 1.55) for s in WIN]; GLASS_ = [arch(s, 2.2, 40.7, 43.9, 1.1) for s in WIN]; L = 27.2
lunettes(k, (0, -21.0), (0, 6.2), HN, SP, RISE, VAULT, (HOLE, HOLE), n=8, step=1.9, cheek=CREAM)
v_ = Line((0, -21.0), (0, 6.2), (-1, 0))
RIBS = [(a + b) / 2 for a, b in zip(WIN, WIN[1:])]
for s in RIBS:
    rib(k, v_, s, 0.62, HN, SP, RISE, WHITE_, 16, 0.2)
    for e in (-0.5, 0.5):
        for q in range(1, 30): g = math.pi * q / 30; f = 0.985; a = 0.075; k.face('lit render', [v_.P(s + e + x * a, -HN * f * math.cos(g + z * a / HN), SP + RISE * f * math.sin(g + z * a / HN)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0x6f7f72, (math.cos(g), 0, -math.sin(g)))
for g in (-1, 1):
    l = Line((g * HN, -21.0), (g * HN, 6.2), (-g, 0)); arches = [arch(2.0 + M_ * (i + 0.5), 3.0 if i % 2 == 0 else 1.7, 36.2, 37.3 if i % 2 == 0 else 37.7, 1.35 if i % 2 == 0 else 0.85) for i in range(N)]
    face(k, 'lit render', l, unary_union([sheet(0, L, 36.15, SP), *HOLE]).difference(unary_union(arches + GLASS_)), 2.3, CREAM); face(k, 'lit render', l, unary_union([sheet(0, 2.0, FL, 36.15), sheet(25.1, L, FL, 36.15)]), 2.3, CREAM)
    for w in GLASS_: window(k, l, w, 0.45, WHITE_, bars=(3, 4), tone=(0x93a7c4, 0xd3d0dc), glow=1.7); band(k, l, w, 0.16, WHITE_, 0, 0.05)
    for a in arches: band(k, l, a, 0.34, YELL, 0, 0.07); reveal(k, l, a, 0, 0.5, YELL); ladder(l, a, 0.17, 0.075, 0.36, (0x8c4a38, 0x5f7a62), 0.1, 0.13)
    for i in range(int(23.1 / 0.55)): s = 2.0 + 0.55 * (i + 0.5); l.block(k, 'lit render', s - 0.13, s + 0.13, -0.06, 0.13, GY - 0.72, GY - 0.45, WHITE_, 'iaz'); l.block(k, 'lit render', s - 0.06, s + 0.06, -0.02, 0.1, GY - 0.86, GY - 0.72, WHITE_, 'iaz')
    l.block(k, 'lit render', 0, L, 0, 0.16, SP - 0.32, SP - 0.05, WHITE_, 'iaz')
    l.block(k, 'lit render', 2.0, 25.1, -0.3, 0.12, GY - 0.45, 36.15, WHITE_, 'iaz'); l.block(k, 'lit wood', 2.0, 25.1, -0.34, 0.17, 36.15, 36.24, DARK, 'iaz'); l.block(k, 'lit render', 2.0, 25.1, 0.12, 0.16, GY - 0.1, GY + 0.05, YELL, 'iaz')
    for i in range(2, N): pillar(k, g * HN, -19.0 + M_ * i, 0.3, FL, GY - 0.45, YELL, cap=WHITE_, n=12, foot=0.35)
    # the gallery behind its arches
    o = Line((g * HA, -19.0), (g * HA, 4.1), (-g, 0)); o.sheet(k, 'lit render', 0, o.L, GY, 37.4, BLUE)
    for i in range(N): a, b = -19.0 + M_ * i, -19.0 + M_ * (i + 1); k.face('lit render', [(g * HA, a, 37.4), (g * HA, b, 37.4), (g * (HN + 0.5), b, 39.5), (g * (HN + 0.5), a, 39.5)], BLUE, (0, 0, -1)); H.lamps.append((g * 10.6, (a + b) / 2, 36.6, 0.9))
    # the aisle's outer wall, its small windows in pairs
    pairs = [sheet(s + e * 0.75 - 0.5, s + e * 0.75 + 0.5, 32.2, 34.3) for s in [1.45 + 4.05 * i for i in range(6)] for e in (-1, 1) if 0.7 < s + e * 0.75 < 22.4]
    face(k, 'lit render', o, sheet(0, o.L, FL, GY - 0.45).difference(unary_union(pairs)), 2.3, CREAM)
    for w in pairs: window(k, o, w, 0.4, WHITE_, bars=(2, 3), tone=(0x93a7c4, 0xd3d0dc), glow=0.35)
    for v, n in ((-19.0, 1), (4.1, -1)): q = Line((g * HN, v), (g * HA, v), (0, n)); face(k, 'lit render', q, sheet(0, q.L, FL, GY - 0.45), 2.3, CREAM); q.sheet(k, 'lit render', 0, q.L, GY, 39.0, BLUE)
    for v in (-17.1, -9.4, -1.7): globes(k, g * 10.75, v, FL + 3.3, GY - 0.45, 0.2, 1, power=1.5)
fence((1.85, -29.0), (1.85, -28.2), (4.4, -28.2), (4.4, -21.9), (1.8, -21.9), (1.8, -21.0), (HN, -21.0), (HN, -19.0), (HA, -19.0), (HA, 4.1), (HN, 4.1), (HN, 5.2))

# ---------------------------------------------------------------- the north end: the door under the organ's gallery, five tall windows over it
l = Line((-HN, -21.0), (HN, -21.0), (0, 1)); d = arch(HN, 3.6, FL - 1, FL + 2.1, 0.8); tall = [sheet(HN + (i - 2) * 1.75 - 0.6, HN + (i - 2) * 1.75 + 0.6, 40.7, (45.7, 46.7, 47.0, 46.7, 45.7)[i]) for i in range(5)]
end_ = lambda y: unary_union([sheet(0, 2 * HN, y, SP), Polygon([(HN - HN * math.cos(math.pi * q / 24), SP + RISE * math.sin(math.pi * q / 24)) for q in range(25)])])
face(k, 'lit render', l, end_(FL).difference(unary_union([d, *tall])), 2.4, CREAM); band(k, l, arch(HN, 3.6, FL, FL + 2.1, 0.8), 0.25, dim(OAK_, 0.9), 0, 0.1, 'lit wood')
for w in tall: window(k, l, w, 0.5, WHITE_, bars=(2, 6), tone=(0x93a7c4, 0xd3d0dc), glow=2.0)
q = Line((-HN, -16.4), (HN, -16.4), (0, 1)); q.block(k, 'lit render', 0, 2 * HN, -0.3, 0.1, GY - 0.45, 36.15, WHITE_, 'iaz'); q.block(k, 'lit wood', 0, 2 * HN, -0.34, 0.15, 36.15, 36.24, DARK, 'iaz'); q.block(k, 'lit render', 0, 2 * HN, 0.1, 0.14, GY - 0.1, GY + 0.05, YELL, 'iaz')
for i in range(8): a, b = -HN + 2.15 * i, -HN + 2.15 * (i + 1); k.face('lit render', [(a, -21.0, GY - 0.45), (b, -21.0, GY - 0.45), (b, -16.4, GY - 0.45), (a, -16.4, GY - 0.45)], 0xe9e0d0, (0, 0, -1)); k.face('lit wood', [(a, -21.0, GY), (b, -21.0, GY), (b, -16.4, GY), (a, -16.4, GY)], OAK_, (0, 0, 1))
for g in (-1, 1): pillar(k, g * 3.3, -19.5, 0.28, FL, GY - 0.45, YELL, cap=WHITE_, n=12); organ(k, l, HN + g * 5.9, 3.4, GY, 6.6, 0.1, 1.2, 0x7d4a2a, 0xd9d6cc, 2); globes(k, g * 3.2, -18.8, FL + 3.4, GY - 0.45, 0.2, 1, power=1.6)
organ(k, l, HN, 5.6, GY, 4.6, 0.1, 1.2, 0x7d4a2a, 0xd9d6cc, 3); H.lamps.append((0, -17.0, GY + 3.2, 4.0))

# ---------------------------------------------------------------- the chancel: its steps, the arch with the green pattern, the blue vault, the windows, the altar
FC, CH, CS, AP = FL + 0.6, 4.65, 39.1, 20.2; marble = lambda i, j: (0xd2ccc0, 0xc8c1b5)[(i + j) % 2]
for i in range(4):
    v = 4.6 + 0.34 * i; y = FL + 0.15 * i; inner(k, Line((-HN, v), (HN, v), (0, -1)), 0, 2 * HN, y, y + 0.15, 'lit limestone', 0xc9c3b7, 2.4, ()); tiles(k, 'lit limestone', box(-HN, v, HN, v + 0.34 if i < 3 else 6.2), y + 0.15, 1.6, marble, 1)
both((-HN, 4.6), (HN, 4.6), (0, -1), FL + 3)
tiles(k, 'lit limestone', unary_union([box(-CH, 6.2, CH, AP)] + [Polygon([(5.8 * math.cos(math.pi * q / 14), AP + 5.8 * math.sin(math.pi * q / 14)) for q in range(15)])]), FC, 1.6, marble, 1)
l = Line((HN, 6.2), (-HN, 6.2), (0, -1)); w = arch(HN, 2 * CH, FC, CS, CH, 18); face(k, 'lit render', l, end_(FC).difference(w), 2.4, CREAM); band(k, l, w, 1.0, GREEN, 0, 0.05); band(k, l, w, 0.3, dim(GREEN, 1.25), 0.05, 0.04)
ladder(l, w, 0.52, 0.065, 0.42, (OLIVE,), 0.14, 0.15); ladder(l, w, 0.82, 0.065, 0.21, (OLIVE, 0xb7bb94), 0.08, 0.07); ladder(l, w, 0.15, 0.1, 0.5, (0x8c4a38, OLIVE), 0.06, 0.12)
reveal(k, l, w, 0, 0.3, dim(GREEN, 1.1), foot=False); q = Line((HN, 6.5), (-HN, 6.5), (0, -1)); reveal(k, q, w, 0, 0.45, 0x96604a, foot=False); q = Line((HN, 6.95), (-HN, 6.95), (0, -1)); reveal(k, q, w, 0, 0.25, dim(GREEN, 1.1), foot=False)
barrel(k, (0, 7.2), (0, AP), CH, CS, CH, SKY, n=14, step=2.6); c = Line((0, 7.2), (0, AP), (-1, 0))
for s in (4.2, 8.6, 12.6): rib(k, c, s, 0.4, CH, CS, CH, WHITE_, 14, 0.14)
for g in (-1, 1): l = Line((g * CH, 7.2), (g * CH, AP), (-g, 0)); face(k, 'lit render', l, sheet(0, l.L, FC, CS), 2.6, lambda u, v, y: WHITE_ if y < FC + 4.0 else SKY); l.block(k, 'lit render', 0, l.L, 0, 0.12, CS - 0.25, CS, WHITE_, 'iaz')
RA, AT = 5.8, 43.4
for j, l in enumerate(bow(0, AP, RA, 0, 180, 11)):
    w = arch(l.L / 2, 1.1, 37.4, 42.2) if 0 < j < 10 else None; s = sheet(0, l.L, FC, AT); face(k, 'lit render', l, s.difference(w) if w else s, 2.6, lambda u, v, y: WHITE_ if y < 36.6 else SKY)
    if w: window(k, l, w, 0.35, WHITE_, bars=(2, 7), tone=(0xc9c4c8, 0xf0e4d2), glow=2.4)
    l.block(k, 'lit render', -0.03, l.L + 0.03, 0, 0.14, 36.4, 36.7, WHITE_, 'iaz')
conch(k, 0, AP, RA, AT, 4.6, SKY, 0, 180, 11, 5)
face(k, 'lit render', Line((RA, AP), (-RA, AP), (0, 1)), unary_union([sheet(0, 2 * RA, FC, AT), lune(0, 2 * RA, AT, 4.6, 14)]).difference(arch(RA, 2 * CH, FC - 1, CS, CH, 14)), 3.0, SKY)
W_ = Line((3.9, 17.6), (-3.9, 17.6), (0, -1)); W_.block(k, 'lit render', 0, 7.8, -0.3, 0, FC, FC + 3.3, 0xece2d2); y = FC + 0.3
for i in range(2): Q = Line((3.6 - 0.35 * i, 14.2 + 0.35 * i), (-3.6 + 0.35 * i, 14.2 + 0.35 * i), (0, -1)); Q.block(k, 'lit limestone', 0, Q.L, -3.4 + 0.35 * i, 0, FC, FC + 0.15 * (i + 1), 0xcfc8bc, 'ib')
for i in range(12):                                                                       # (the wooden relief: tall and short blocks of red-brown wood)
    for j in range(4): s = 3.9 + (i - 5.5) * 0.31; W_.block(k, 'lit wood', s - 0.14, s + 0.14, 0, 0.08 + 0.05 * ((i * 7 + j * 5) % 4), FC + 1.55 + 0.32 * j, FC + 1.84 + 0.32 * j, (0xa2492e, 0x8c3c26, 0xb45a38)[(i * 3 + j) % 3], 'i')
W_.block(k, 'lit wood', 3.9 - 1.5, 3.9 + 1.5, 1.3, 2.2, y + 0.86, y + 0.98, DARK); W_.block(k, 'lit wood', 3.9 - 1.1, 3.9 + 1.1, 1.5, 2.0, y, y + 0.86, DARK, 'b')
for s in (-1.2, -0.4, 0.4, 1.2): W_.block(k, 'lit metal', 3.9 + s - 0.04, 3.9 + s + 0.04, 1.71, 1.79, y + 0.98, y + 1.2, BRASS, 'b'); W_.block(k, 'lamp', 3.9 + s - 0.03, 3.9 + s + 0.03, 1.72, 1.78, y + 1.2, y + 1.44, WAX, 'b', True)
for g in (-1, 1):
    for i in range(6): halls.leaves(k, g * (3.15 + 0.12 * (i % 2)), 17.25, FC + 0.2 + 0.55 * i, 0.95, 11)
    k.lathe('lit render', g * 3.2, 17.1, [(0.3, FC), (0.42, FC + 0.55), (0.0, FC + 0.5)], 0xb5603a, 10, cap=False)
H.lamps.append((0, 13.0, FC + 6.4, 5.0)); H.lamps.append((0, 20.5, FC + 7.0, 5.0)); H.lamps.append((0, 15.4, FC + 3.0, 1.6))

# ---------------------------------------------------------------- the pulpit, the small organ, the font, the pews, the chandeliers
u, v = 6.75, 5.15; k.lathe('lit render', u, v, [(0.0, FC + 1.2), (0.62, FC + 1.2), (0.62, FC + 1.34), (0.76, FC + 1.34), (0.76, FC + 1.48), (0.9, FC + 1.48), (0.9, FC + 3.1), (0.8, FC + 3.12), (0.8, FC + 2.2)], WHITE_, 20, cap=False)
k.lathe('lit wood', u, v, [(0.92, FC + 3.06), (0.98, FC + 3.1), (0.98, FC + 3.2), (0.86, FC + 3.22)], 0x4a1f1c, 20, cap=False); k.lathe('lit render', u, v, [(0.0, FC + 5.0), (1.0, FC + 5.0), (1.3, FC + 5.25), (1.36, FC + 5.5), (1.1, FC + 5.62), (0.4, FC + 5.8), (0.2, FC + 6.3), (0, FC + 6.32)], WHITE_, 20, cap=False)
k.lathe('lit metal', u, v, [(0, FC + 6.3), (0.16, FC + 6.4), (0.2, FC + 6.52), (0.16, FC + 6.64), (0, FC + 6.74)], BRASS, 10, cap=False); k.box('lit render', u - 0.45, u + 0.45, v + 0.6, 6.2, FC + 1.34, FC + 3.1, WHITE_); k.box('lit render', u - 0.5, u + 0.5, v + 0.7, 6.2, FC + 5.1, FC + 5.5, WHITE_)
H.lamps.append((u - 0.3, v - 1.0, FC + 4.4, 1.4))
l = Line((-5.6, 6.2), (-8.4, 6.2), (0, -1)); l.block(k, 'lit render', 0.1, 2.7, 0, 0.9, FC + 0.1, FC + 6.8, 0xc9ccd0, 'ib')
for i, (a, b, h) in enumerate(((0.2, 0.9, 5.6), (1.0, 1.8, 6.4), (1.9, 2.6, 5.2))):
    l.block(k, 'lit render', a, b, 0.9, 0.93, FC + 1.9, FC + h, 0x4a4e56, 'i')
    for j in range(5): s = a + (b - a) * (j + 0.5) / 5; l.block(k, 'lit metal', s - 0.05, s + 0.05, 0.93, 1.03, FC + 2.0, FC + h - 0.15 * abs(j - 2) - 0.1, 0xdcdcd8, 'ibt')
l.block(k, 'lit wood', 0.8, 2.0, 0.9, 1.4, FC + 0.6, FC + 1.0, 0x7d4a2a); k.lathe('lit render', 3.6, 5.6, [(0.3, FC), (0.16, FC + 0.4), (0.45, FC + 0.9), (0.45, FC + 1.0), (0.0, FC + 0.94)], 0xcfc8bc, 16, cap=False)
for g in (-1, 1): pews(k, min(g * 1.7, g * 7.7), max(g * 1.7, g * 7.7), -12.8, -0.2, (0, 1), 0.98, DARK, ends=0x3c2218)
for v in (-13.0, -5.4, 2.2): chandelier(k, 0, v, FL + 9.4, 1.9, SP + RISE - 0.1, 28, IRON, 1.5, 4, step=-0.62)
for a, b in ((-20.8, -7.4), (-7.4, 6.0)): shine([-HN, a, HN, b], 45.0, k=0.3, blur=9)
end(power=1.0, sky=(0.46, 0.5, 0.6))
