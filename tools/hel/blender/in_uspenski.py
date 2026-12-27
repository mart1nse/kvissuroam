"""Inside the Uspenski Cathedral (A. Gornostayev, 1868), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is
uspenski.py, whose bell tower and west porch stand open at the same places.

What is known, from photographs: the covered stairs with their red carpet, pale walls over a brown foot and tall narrow windows, from the bell tower's door on the square
up to a wooden door into the church; four polished granite pillars with cushion capitals, square piers with a gilt icon on each side over them, the great arches with gold
crosses on dark olive; walls and vaults painted all over on brown, over a foot of polished stone; the white drum with its twelve windows and the pale blue dome with gold stars; the white and gold wall of icons
(three rows and a gabled crown) before an apse as blue as the night; the great gilt candle chandelier; red carpets on a stone floor; an arched window over a square one in
each arm. What is guessed: the depth of the walls, the pillars' height, what stands along the walls. The doors are drawn some 3.3 m wide for a car (some 2.3 in life), and
the icons are robes and rounds of gold, nobody's face; the painted ornament is one of our own (the tile `stencil`).
u: east, v: south, 0 0 under the dome's middle.
Run: /tmp/bv/bin/python tools/hel/blender/in_uspenski.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

BRICK_, OLIVE, GILT, WHITE_, SKY, NIGHT, RED, GRAN = 0x86705f, 0x665c4a, 0xd09c3a, 0xe9e6de, 0x5fa3b4, 0x1c2a4c, 0x9c1520, 0x6a5149
FL, FOOT = 18.75, 14.9
A, E, C = 4.9, 11.5, 11.3                                                                # (the crossing's half, where an arm ends, a corner's outer walls)
out = [(3.4, 28.75), (3.4, 22.05), (2.75, 22.05), (2.75, 13.2), (8.0, 13.2), (8.0, 12.3), (12.3, 12.3), (12.6, 11.7), (15.0, 10.7), (16.0, 8.3), (15.6, 6.0), (17.5, 4.4), (19.2, 2.6), (20.1, -0.3), (19.2, -3.2), (17.5, -5.0), (15.3, -5.9), (15.7, -8.2), (14.7, -10.5), (12.4, -11.6), (8.0, -11.6), (8.0, -12.9),
       (-8.0, -12.9), (-8.0, -12.3), (-12.3, -12.3), (-12.3, -8.0), (-13.2, -8.0), (-13.2, -2.7), (-17.6, -2.7), (-17.6, 2.7), (-13.2, 2.7), (-13.2, 8.0), (-12.3, 8.0), (-12.3, 12.3), (-8.0, 12.3), (-8.0, 13.2), (-2.75, 13.2), (-2.75, 22.05), (-3.3, 22.05), (-3.3, 28.75)]
t = math.radians(-1.9); begin('uspenski', (799.1, 10072.3), (799.1 + math.cos(t), 10072.3 + math.sin(t)), out, FL, 47.0, FL + 3.75, 52.0, city='hel')
k = kit('in'); parts.hold(0.3); H.bright = 0.5; PT, SPR = FL + 6.4, FL + 12.4                                               # (the pillars' tops, where the vaults spring)
west = door('the west porch', (-17.6, 0), 3.2, 2.6, FL + 3.75)
with level(FOOT, FL + 7): tower = door('the bell tower', (0.05, 28.75), 3.4, 5.0, FOOT + 4.6)
s = west['s']; gate(west, arch(s, 3.2, FL, FL + 2.15), 0x7a4a2c, 0.8, 0xb7a493); s = tower['s']; gate(tower, arch(s, 3.4, FOOT, FOOT + 2.9), 0x7a4a2c, 0.9, 0xb7a493)
def fence(*P, top=FL + 9):
    for a, b in zip(P, P[1:]): both(a, b, (-(b[1] - a[1]), b[0] - a[0]), top)

# ---------------------------------------------------------------- the covered stairs: from the tower's door up to the church
V0, V1, HP = 27.8, 16.4, 2.3; up = lambda u, v: FOOT + (FL - FOOT) * min(1.0, max(0.0, (V0 - v) / (V0 - V1)))
hall(box(-HP, V1, HP, V0), None, ceil=None, plane=lambda u, v: FOOT + (FL - FOOT) * (V0 - v) / (V0 - V1), cy=FL + 6)
hall(box(-HP, V0, HP, 28.75), ceil=None, col=0xb3aaa0, plane=lambda u, v: FOOT, size=0.8, cy=FL + 6); hall(box(-HP, 12.7, HP, V1), ceil=None, col=0xb3aaa0, size=0.8, cy=FL + 6); hall(box(-1.7, 11.4, 1.7, 12.8), ceil=None, col=0xb3aaa0, size=0.8, cy=FL + 6)
for i in range(10): v = V0 - (i + 0.5) * (V0 - V1) / 10; H.dig.append((box(-3.1, v - 0.6, 3.1, v + 0.6), up(0, v) - 0.75))
n = 24; dv, dy = (V0 - V1) / n, (FL - FOOT) / n
for i in range(n):
    v, y = V0 - dv * i, FOOT + dy * i
    for a, b, c in ((-HP, -0.8, 0xa9a097), (-0.8, 0.8, RED), (0.8, HP, 0xa9a097)):
        k.face('lit render' if c == RED else 'lit slabs', [(a, v, y), (b, v, y), (b, v, y + dy), (a, v, y + dy)], dim(c, 0.86), (0, 1, 0)); k.face('lit render' if c == RED else 'lit slabs', [(a, v, y + dy), (b, v, y + dy), (b, v - dv, y + dy), (a, v - dv, y + dy)], c, (0, 0, 1))
k.face('lit render', [(-0.8, V1, FL + 0.01), (0.8, V1, FL + 0.01), (0.8, 11.4, FL + 0.01), (-0.8, 11.4, FL + 0.01)], RED, (0, 0, 1))
SP = 22.3
for e in (-1, 1):
    l = Line((e * HP, 28.0), (e * HP, 12.9), (-e, 0)); L = l.L; line_ = lambda d: [(0, FOOT + d), (28.0 - V0, FOOT + d), (28.0 - V1, FL + d), (L, FL + d)]
    wins = [arch(28.0 - v, 0.8, y0, y1 - 0.4) for v, y0, y1 in ((25.4, 17.6, 19.8), (20.1, 20.2, 22.0), (17.1, 20.5, 22.0), (14.2, 20.5, 22.0))]; dado = Polygon([*line_(0), *line_(1.35)[::-1]]); wall_ = Polygon([*line_(1.35), (L, SP), (0, SP)]).difference(unary_union(wins))
    face(k, 'lit render', l, dado, 2.2, 0x7a4434); face(k, 'lit render', l, wall_, 2.2, 0xdfe6e6)
    for w in wins: window(k, l, w, 0.4, 0xeef2f2, bars=(1, 3), glow=0.7)
    for (a, ya), (b, yb) in zip(line_(1.0), line_(1.0)[1:]): k.bar('lit metal', l.P(a, 0.12, ya), l.P(b, 0.12, yb), 0.06, 0.06, GILT)
    both((e * HP, 28.0), (e * HP, 12.9), (1, 0), FL + 6)
barrel(k, (0, 28.0), (0, 12.9), HP, SP, HP, 0xe9efee, n=10, step=3.0)
l = Line((-HP, 28.0), (HP, 28.0), (0, -1)); face(k, 'lit render', l, unary_union([sheet(0, 2 * HP, FOOT, SP), lune(0, 2 * HP, SP, HP, 10)]).difference(arch(HP + 0.05, 3.4, FOOT - 1, FOOT + 2.9)), 2.4, 0xdfe6e6)
l = Line((-HP, 12.9), (HP, 12.9), (0, 1)); D = arch(HP, 3.4, FL - 1, FL + 2.5); face(k, 'lit render', l, unary_union([sheet(0, 2 * HP, FL, SP), lune(0, 2 * HP, SP, HP, 10)]).difference(D), 2.4, 0xefe3c8); band(k, l, arch(HP, 3.4, FL, FL + 2.5), 0.22, 0x9a5a34, 0, 0.1, 'lit wood')
for v in (25.0, 20.6, 15.6): globes(k, 0, v, SP + 0.2, SP + 2.2, 0.17, 1, power=2.0)
fence((-HP, 12.9), (-1.7, 12.9), (-1.7, E), (-C, E)); fence((HP, 12.9), (1.7, 12.9), (1.7, E), (C, E))

# ---------------------------------------------------------------- the west porch: a small vaulted room
hall(box(-17.6, -2.0, -12.8, 2.0), ceil=None, col=0xb3aaa0, size=0.8, cy=FL + 4.6); hall(box(-12.9, -2.0, -11.4, 2.0), ceil=None, col=0xb3aaa0, size=0.8, cy=FL + 4.6)
for e in (-1, 1): l = Line((-16.8, e * 2.0), (-12.9, e * 2.0), (0, -e)); face(k, 'lit render', l, sheet(0, l.L, FL, FL + 3.3), 2.0, lambda u, v, y: 0x7a4434 if y < FL + 1.0 else 0xd9b98a); fence(l.a, l.b, (-E, e * 2.0), (-E, e * C))
barrel(k, (-16.8, 0), (-12.9, 0), 2.0, FL + 3.3, 1.4, 0xd9c49a, n=8, step=2.0); globes(k, -14.8, 0, FL + 3.7, FL + 4.6, 0.16, 1, power=1.8)
for u, n_, w, sp in ((-16.8, 1, 3.2, 2.15), (-12.9, -1, 3.94, 2.5)): l = Line((u, -2.0), (u, 2.0), (n_, 0)); face(k, 'lit render', l, unary_union([sheet(0, 4, FL, FL + 3.3), lune(0, 4, FL + 3.3, 1.4, 8)]).difference(arch(2, w, FL - 1, FL + sp)), 2.0, 0xd9b98a)

# ---------------------------------------------------------------- the church's floor and its carpets
stone = lambda i, j: (0x8f8b84, 0x7c8087, 0x99917f, 0x85817b)[(i * 7 + j * 3) % 4]
hall(unary_union([box(-C, -C, C, C), box(-E, -A, E, A), box(-A, -E, A, E)]), 'lit polished', col=stone, ceil=None, size=1.25, cy=47.0); shine((-C, -C, C, C), FL + 17, k=0.55, blur=7)
def carpet(u0, v0, u1, v1, y=FL + 0.012):
    n, m = max(1, round((u1 - u0) / 2.4)), max(1, round((v1 - v0) / 2.4)); X, Y = lambda i: u0 + (u1 - u0) * i / n, lambda j: v0 + (v1 - v0) * j / m
    for i in range(n):
        for j in range(m): k.face('lit render', [(X(i), Y(j), y), (X(i + 1), Y(j), y), (X(i + 1), Y(j + 1), y), (X(i), Y(j + 1), y)], RED, (0, 0, 1))
carpet(-E, -0.8, 7.0, 0.8); carpet(-0.8, 0.8, 0.8, E); carpet(2.2, -4.3, 6.9, -1.7); carpet(2.2, 1.7, 6.9, 4.3)

# ---------------------------------------------------------------- the four arms: i 0 south, 1 west, 2 north, 3 east (the apse)
def T(i, s, o): c, n = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]; return (s * c - o * n, s * n + o * c)
def crosses(l, half, y, rise, s, n, deep=0.0):
    """Gold crosses along an arch's underside."""
    for q in range(1, n):
        g = math.pi * q / n; c, m = math.cos(g), math.sin(g); f = 1 - (deep + 0.02) / half
        for a, b in ((0.1, 0.34), (0.34, 0.1)): k.face('lit metal', [l.P(s + x, -(half * f * math.cos(g + z * b / half)), y + rise * f * math.sin(g + z * b / half)) for x, z in ((-a, -1), (a, -1), (a, 1), (-a, 1))], GILT, (l.n[0] * c, l.n[1] * c, -m))
ICON = ((0xc99a48, 0x7a2f2a, 0x33507c), (0x5f86a8, 0x3b4f78, 0x9a3a30), (0xc2a05a, 0x57613e, 0x8a5a34), (0x4f77a0, 0x7e3430, 0xb8904c))
for i in range(4):
    W = lambda s, o: T(i, s, o)
    for e in (-1, 1):
        # over the pillars: the pier, the arch to the wall, the wall up to the vault; seen from the arm and from the corner behind it
        for z, n_, top in ((A, -e, SPR), (A + 0.9, e, FL + 11.9)):
            l = Line(W(e * z, A if z == A else A + 0.9), W(e * z, E), W(n_, 0)); g = 8.4 - (A if z == A else A + 0.9); h = arch(g, 4.9, FL - 1, PT, 2.3); body = unary_union([sheet(0, l.L, PT, top), sheet(g + 2.45, l.L, FL, PT)]).difference(h)
            low = sheet(-1, 99, FL - 1, FL + 2.0); face(k, 'lit marble', l, body.intersection(low), 2.4, 0x6e5a4c); face(k, 'lit stencil', l, body.difference(low), 2.4, lambda u, v, y: dim(BRICK_, 0.96 if y < PT + 3 else 1.04)); band(k, l, arch(g, 4.9, PT, PT, 2.3), 0.34, OLIVE if z == A else dim(BRICK_, 0.85), 0, 0.05)
            if z == A:
                reveal(k, l, arch(g, 4.9, PT - 0.01, PT, 2.3), 0, 0.9, OLIVE, foot=False); q = Line(W(e * A, 10.85), W(e * (A + 0.9), 10.85), W(0, -1)); face(k, 'lit render', q, sheet(0, 0.9, FL, PT), 2.4, lambda u, v, y: 0x6e4a3c if y < FL + 1.6 else OLIVE); icon(k, l, arch(0.5, 0.66, PT + 0.5, PT + 3.1), 0, *ICON[(i + (e > 0)) % 4], 0.13); l.block(k, 'lit render', -0.1, 1.1, 0, 0.12, PT + 4.0, PT + 4.35, 0xd8c9a6, 'ib'); l.block(k, 'lit render', 0, l.L, 0, 0.14, SPR - 0.4, SPR, 0xd8c9a6, 'iaz'); l.block(k, 'lit metal', 0, l.L, 0.14, 0.16, SPR - 0.28, SPR - 0.14, GILT, 'iaz')
    a, b = W(0, A), W(0, E); barrel(k, a, b, A, SPR, A, dim(BRICK_, 1.02), n=14, step=2.2, part='lit stencil'); v = Line(a, b, (-(b[1] - a[1]), b[0] - a[0]))
    rib(k, v, 0.55, 1.1, A, SPR, A, OLIVE, 14, 0.2); crosses(v, A, SPR, A, 0.55, 12, 0.2); rib(k, v, E - A - 0.5, 0.9, A, SPR, A, OLIVE, 14, 0.18); crosses(v, A, SPR, A, 3.3, 9)
    c = Line(W(-A, A - 0.01), W(A, A - 0.01), W(0, -1)); r0 = Polygon([(A + (A - 0.25) * math.cos(math.pi * q / 24), SPR + (A - 0.25) * math.sin(math.pi * q / 24)) for q in range(25)]); r1 = Polygon([(A + (A - 0.02) * math.cos(math.pi * q / 24), SPR + (A - 0.02) * math.sin(math.pi * q / 24)) for q in range(25)])
    for q in range(1, 24):                                                                # (the pale band of old letters along each great arch: strokes, no text)
        g0, g1 = math.pi * (q - 0.32) / 24, math.pi * (q + 0.32) / 24; k.face('lit metal', [c.P(A + r * math.cos(g), 0.05, SPR + r * math.sin(g)) for r, g in ((A + 0.1, g0), (A + 0.1, g1), (A + 0.4, g1), (A + 0.4, g0))], GILT, c.N)
    l = Line(W(-A, E), W(A, E), W(0, -1)); end_ = unary_union([sheet(0, 2 * A, FL, SPR), lune(0, 2 * A, SPR, A)])
    if i < 3:
        holes = [arch(A, 2.9, 32.0, 34.2), sheet(A - 1.45, A + 1.45, 27.5, 30.6)] + [arch(A + g * x, 0.72, y0, y1) for g in (-1, 1) for x in (2.75, 3.95) for y0, y1 in ((27.6, 29.8), (21.6, 24.0))]
        if i < 2: holes.append(arch(A, (3.4, 4.0)[abs(W(0, 1)[0]) > 0.5], FL, FL + 2.5))
        low = sheet(-1, 99, FL - 1, FL + 2.0); q = end_.difference(unary_union(holes)); face(k, 'lit marble', l, q.intersection(low), 2.4, 0x6e5a4c); face(k, 'lit stencil', l, q.difference(low), 2.4, BRICK_)
        for j, w in enumerate(holes[:10]): window(k, l, w, 0.7, dim(BRICK_, 1.1), bars=(4, 5) if j < 2 else (1, 3), tone=(0x9fb4d6, 0xd9d3dc), glow=2.6 if j < 2 else 0.0); band(k, l, w, 0.26 if j < 2 else 0.14, OLIVE, 0, 0.05)
        if i < 2: reveal(k, l, holes[-1], 0, 1.4, 0xd9b98a, foot=False); band(k, l, holes[-1], 0.35, OLIVE, 0, 0.07)
        else: icon(k, l, arch(A, 1.9, FL + 1.4, FL + 3.6), 0.1, *ICON[1], 0.24, two=True); l.block(k, 'lit wood', A - 1.4, A + 1.4, 0, 0.8, FL, FL + 1.0, 0x7a4a2c, 'ib')
    else: w = arch(A, 7.6, FL, FL + 9.4, 3.6); face(k, 'lit stencil', l, end_.difference(w), 2.4, BRICK_); band(k, l, w, 0.45, OLIVE, 0, 0.08); reveal(k, l, w, 0, 1.6, OLIVE, foot=False)
for a in (-1, 1):
    for b in (-1, 1):
        pillar(k, a * 5.35, b * 5.35, 0.68, FL, PT - 1.3, GRAN, 'lit polished', 0x7a6a60, 18, 0.5, 0.25); k.lathe('lit polished', a * 5.35, b * 5.35, [(0.68, PT - 1.3), (0.8, PT - 1.05), (0.98, PT - 0.7)], 0x7a6a60, 18, cap=False); k.box('lit polished', a * 5.35 - 0.98, a * 5.35 + 0.98, b * 5.35 - 0.98, b * 5.35 + 0.98, PT - 0.75, PT - 0.12, 0x7a6a60, 't'); k.box('lit polished', a * 5.35 - 1.08, a * 5.35 + 1.08, b * 5.35 - 1.08, b * 5.35 + 1.08, PT - 0.14, PT + 0.02, 0x8a7a6e, 't')
        u, v = a * (A + 0.9), b * (A + 0.9)                                                # (the corner behind it: two outer walls with their windows, its vault)
        for p, q, n_ in (((u, b * C), (a * C, b * C), (0, -b)), ((a * C, v), (a * C, b * C), (-a, 0))):
            l = Line(p, q, n_); w = [arch(l.L / 2, 0.95, 21.6, 24.1), arch(l.L / 2, 0.95, 27.4, 29.7)] if a < 0 or n_[1] else []; s = unary_union([sheet(0, l.L, FL, FL + 10.2), lune(0, l.L, FL + 10.2, 1.7, 8)]) if n_[0] else sheet(0, l.L, FL, FL + 10.2)
            s = s.difference(unary_union(w)) if w else s; low = sheet(-1, 99, FL - 1, FL + 2.0); face(k, 'lit marble', l, s.intersection(low), 2.6, 0x6e5a4c); face(k, 'lit stencil', l, s.difference(low), 2.6, dim(BRICK_, 0.94))
            for x in w: window(k, l, x, 0.6, dim(BRICK_, 1.1), bars=(2, 4), tone=(0x9fb4d6, 0xd9d3dc), glow=0.9); band(k, l, x, 0.16, OLIVE, 0, 0.05)
        barrel(k, (u, (v + b * C) / 2), (a * C, (v + b * C) / 2), (C - A - 0.9) / 2, FL + 10.2, 1.7, dim(BRICK_, 0.98), n=8, step=2.7, part='lit stencil'); H.lamps.append((a * 8.5, b * 8.5, FL + 5.2, 2.2))

# ---------------------------------------------------------------- the dome: the corners with their round pictures, the white drum, stars on pale blue
R, TOP = 4.8, SPR + A; pendentives(k, 0, 0, A, R, SPR, TOP + 0.1, dim(BRICK_, 0.98), part='lit stencil')
for a in range(4):
    g = math.pi / 4 + math.pi / 2 * a; c, m = math.cos(g), math.sin(g); l = Line((c * 5.45 + m * 1.2, m * 5.45 - c * 1.2), (c * 5.45 - m * 1.2, m * 5.45 + c * 1.2), (-c, -m)); y = SPR + 3.35; tilt = lambda x, h, o: (*l.p(x, o + (h - y) * 0.42), h)
    P = [(1.2 + 0.95 * math.cos(2 * math.pi * q / 14), y + 0.95 * math.sin(2 * math.pi * q / 14)) for q in range(14)]; Q = [(1.2 + 1.12 * math.cos(2 * math.pi * q / 14), y + 1.12 * math.sin(2 * math.pi * q / 14)) for q in range(14)]
    k.face('lit metal', [tilt(*p, 0.42) for p in Q], GILT, (-c, -m, -0.4))
    for p, q in zip(P, P[1:] + P[:1]): k.face('lit render', [tilt(*p, 0.46), tilt(*q, 0.46), tilt(1.2, y, 0.46)], 0x6f97b8 if p[1] > y - 0.3 else 0x8a4a4a, (-c, -m, -0.4))
drum(k, 0, 0, R, TOP + 0.1, 47.3, WHITE_, n=24, opens=(12, 0.95, 41.3, 45.9), deep=0.5, bars=(2, 5), tone=(0x9fb4d6, 0xe3e2ea), glow=0.35)
for l in bow(0, 0, R - 0.02, 0, 360, 24):
    for y0, y1, o, c in ((TOP - 0.05, TOP + 0.35, 0.3, WHITE_), (TOP + 1.9, TOP + 2.2, 0.16, 0xc9d3da), (TOP + 4.3, TOP + 4.55, 0.16, 0xc9d3da), (46.7, 47.2, 0.22, 0xd8c9a6)): l.block(k, 'lit render', -0.03, l.L + 0.03, 0, o, y0, y1, c, 'iaz')
    for y, c in ((TOP + 0.85, 0x7f9bb4), (TOP + 1.4, 0xc7a15a), (TOP + 3.0, 0x7f9bb4), (TOP + 3.7, 0xc7a15a)): l.sheet(k, 'lit render', l.L * 0.18, l.L * 0.82, y, y + 0.3, c, 0.02)
dome(k, 0, 0, R - 0.1, 47.2, 3.9, SKY, n=24, m=6)
for j, (g, n) in enumerate(((0.22, 16), (0.5, 16), (0.8, 12), (1.1, 8), (1.35, 5))):
    for q in range(n): a = 2 * math.pi * (q + 0.5 * (j % 2)) / n; r = (R - 0.2) * math.cos(g); u, v, y = r * math.cos(a), r * math.sin(a), 47.1 + 3.85 * math.sin(g); k.box('lit metal', u - 0.09, u + 0.09, v - 0.09, v + 0.09, y - 0.05, y, GILT, 't')
H.lamps.append((0, 0, 44.0, 5.0)); H.lamps.append((0, 0, TOP + 0.6, 4.0))

# ---------------------------------------------------------------- the apse, as blue as the night, with its stars
AP = (13.2, 0.0); RA = 4.2
for l in bow(*AP, RA, -90, 90, 9): face(k, 'lit render', l, sheet(0, l.L, FL, FL + 9.2), 3.0, 0x7a4636)
conch(k, *AP, RA, FL + 9.2, RA, NIGHT, -90, 90, 10, 5)
for q in range(34):
    a, g = math.radians(-80 + 160 * ((q * 0.618) % 1)), 0.15 + 1.2 * ((q * 0.381) % 1); r = (RA - 0.08) * math.cos(g); u, v, y = AP[0] + r * math.cos(a), r * math.sin(a), FL + 9.2 + (RA - 0.08) * math.sin(g); k.box('lit metal', u - 0.07, u + 0.07, v - 0.07, v + 0.07, y - 0.05, y, GILT, 't')
H.lamps.append((12.8, 0, FL + 8.0, 5.0))

# ---------------------------------------------------------------- the wall of icons on its two steps
dais(k, box(6.9, -C + 0.1, 9.0, C - 0.1), FL, FL + 0.45, 0xb9b1a6, stairs=3, tread=0.3); y = FL + 0.45; carpet(7.6, -1.0, 8.7, 1.0, y + 0.012)
l = Line((8.75, C), (8.75, -C), (-1, 0)); M = C; L = l.L
def bay(s, w, y0, y1, n, head=True):
    """One painted panel between two thin columns, a gilt arch over it."""
    q = arch(s, w - 0.42, y0 + 0.12, y1 - (w - 0.42) / 2 - 0.16) if head else sheet(s - w / 2 + 0.2, s + w / 2 - 0.2, y0 + 0.12, y1 - 0.15); icon(k, l, q, 0.04, *ICON[n % 4], 0.07, two=n == 2)
    for e in (-1, 1): l.block(k, 'lit metal', s + e * w / 2 - 0.07, s + e * w / 2 + 0.07, 0, 0.16, y0, y1, GILT, 'ibt')
l.block(k, 'lit render', M - 4.8, M + 4.8, -0.35, 0, y, y + 6.6, WHITE_, 'b'); l.block(k, 'lit render', M - 2.6, M + 2.6, -0.35, 0, y + 6.6, y + 8.3, WHITE_, 'b')
for a, b in ((0.1, M - 4.8), (M + 4.8, L - 0.1)): l.block(k, 'lit render', a, b, -0.35, 0, y, y + 4.3, WHITE_, 'b')
for i, s in enumerate((-4.05, -2.75, -1.5, 1.5, 2.75, 4.05)): bay(M + s, 1.24, y + 0.75, y + 3.35, i)
for i in range(7): bay(M + (i - 3) * 1.33, 1.28, y + 3.75, y + 5.35, i + 1)
for i in range(3): bay(M + (i - 1) * 1.6, 1.5, y + 5.75, y + (8.1 if i == 1 else 7.5), i + 2)
for g in (-1, 1):
    for i in range(4): bay(M + g * (5.55 + 1.45 * i), 1.38, y + 0.75, y + 3.3, i + 1)
d = arch(M, 1.7, y, y + 2.3); face(k, 'lit render', l, d, 1.0, 0xa8322c, 0.05); band(k, l, d, 0.2, GILT, 0, 0.18, 'lit metal'); l.block(k, 'lit metal', M - 0.03, M + 0.03, 0.05, 0.1, y, y + 3.0, GILT, 'ib')
for i in range(3):
    for g in (-1, 1): l.block(k, 'lit metal', M + g * 0.42 - 0.28, M + g * 0.42 + 0.28, 0.05, 0.1, y + 0.25 + 0.75 * i, y + 0.85 + 0.75 * i, GILT, 'i')
for a, b, h in ((M - 4.8, M + 4.8, 3.42), (M - 4.8, M + 4.8, 5.42), (M - 4.8, M + 4.8, 6.6), (M - 2.6, M + 2.6, 8.3), (0.1, M - 4.8, 4.3), (M + 4.8, L - 0.1, 4.3), (0.1, L - 0.1, 0.6)): l.block(k, 'lit metal', a, b, 0, 0.2, y + h - 0.1, y + h + 0.12, GILT, 'i')
def gable(s, w, y0, h):
    P = [(s - w / 2, y0), (s - w / 2 * 0.55, y0 + h * 0.3), (s - w * 0.12, y0 + h * 0.62), (s, y0 + h), (s + w * 0.12, y0 + h * 0.62), (s + w / 2 * 0.55, y0 + h * 0.3), (s + w / 2, y0)]; face(k, 'lit metal', l, Polygon(P), 1.2, GILT, 0.06); face(k, 'lit render', l, disc(s, y0 + h * 0.3, h * 0.17, 10), 1.0, 0x7fa6c4, 0.09)
    for a, b in ((0.03, 0.42), (0.16, 0.06)): l.block(k, 'lit metal', s - a, s + a, 0.02, 0.08, y0 + h + (0.0 if b > 0.1 else 0.2), y0 + h + (0.0 if b > 0.1 else 0.2) + b, GILT, 'i')
gable(M, 1.9, y + 8.4, 1.7)
for g in (-1, 1):
    gable(M + g * 1.8, 1.3, y + 8.4, 0.9)
    for i in range(3): gable(M + g * (3.0 + 0.8 * i), 0.8, y + 6.7, 0.8)
    for i in range(6): gable(M + g * (5.4 + 0.98 * i), 0.95, y + 4.4, 0.75)
for s in (-3.0, 0, 3.0): H.lamps.append((*l.p(M + s, 2.4), y + 4.2, 4.2))
for g in (-1, 1): H.lamps.append((*l.p(M + g * 7.6, 1.8), y + 3.0, 2.0))

# ---------------------------------------------------------------- the chandelier, candle stands, desks, the gilt case, black chairs
lustre(k, 0, 0, FL + 5.9, 1.9, 50.9, 18, GILT, 2.4, 5, 0.62, 3.2, 0.42)
def stand(u, v):
    k.lathe('lit metal', u, v, [(0.26, FL), (0.06, FL + 0.12), (0.05, FL + 1.0), (0.38, FL + 1.06), (0.4, FL + 1.12), (0, FL + 1.12)], GILT, 9, cap=False); post(u, v, 0.35, 0.35, FL + 1.3)
    for i in range(7): a = 2 * math.pi * i / 7; p = (u + 0.27 * math.cos(a), v + 0.27 * math.sin(a)); k.box('lamp', p[0] - 0.02, p[0] + 0.02, p[1] - 0.02, p[1] + 0.02, FL + 1.12, FL + 1.42, WAX, 'b', True)
    H.lamps.append((u, v, FL + 1.7, 0.9))
for u, v in ((6.0, 3.9), (6.0, -3.9), (6.3, 9.6), (6.3, -9.6), (-10.4, 5.2), (-10.4, -5.2)): stand(u, v)
def desk(u, v): k.box('lit wood', u - 0.3, u + 0.3, v - 0.32, v + 0.32, FL, FL + 1.05, 0x8a5230, 'b'); k.face('lit render', [(u + 0.3, v - 0.34, FL + 1.05), (u + 0.3, v + 0.34, FL + 1.05), (u - 0.32, v + 0.34, FL + 1.3), (u - 0.32, v - 0.34, FL + 1.3)], 0xd2a94c, (0.4, 0, 1)); post(u, v, 0.35, 0.35, FL + 1.3)
for v in (-2.6, 2.6): desk(6.3, v)
for g in (-1, 1):                                                       # (brass posts with a red rope before the carpets)
    P = [(2.0, g * v) for v in (1.2, 3.0, 4.8)]
    for p in P: k.lathe('lit metal', *p, [(0.16, FL), (0.16, FL + 0.03), (0.03, FL + 0.05), (0.03, FL + 0.95), (0.05, FL + 1.0), (0.0, FL + 1.02)], GILT, 8, cap=False)
    for p, q in zip(P, P[1:]): m = (p[0], (p[1] + q[1]) / 2); k.bar('lit render', (*p, FL + 0.9), (*m, FL + 0.66), 0.04, 0.04, 0x7c1420); k.bar('lit render', (*m, FL + 0.66), (*q, FL + 0.9), 0.04, 0.04, 0x7c1420)
    post(2.0, g * 3.0, 0.08, 1.85, FL + 0.95)
k.box('lit wood', -10.9, -9.0, -10.9, -9.7, FL, FL + 0.9, 0x6a3a24, 'b'); k.box('lit metal', -10.8, -9.1, -10.8, -9.66, FL + 0.15, FL + 0.8, GILT, 'bt'); k.box('lit render', -10.85, -9.05, -10.85, -9.75, FL + 0.9, FL + 1.15, 0xb03a34, 'b'); post(-9.95, -10.3, 0.95, 0.6, FL + 1.2)
for i in range(7): chair(k, -3.2 + 1.07 * i, -10.7, (1, 0), 0x2a2a2e)
post(0, -10.8, 3.8, 0.35, FL + 1)
fence((-C, -C), (C, -C)); fence((C, C), (C, -C))
end(power=1.05, sky=(0.42, 0.46, 0.58))
