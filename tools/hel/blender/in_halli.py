"""Inside the Old Market Hall by Helsinki's South Harbour (Gustaf Nyström, 1889), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and
naves.py; its outside is halli.py, whose four doors stand open at the same places.

What is known: the plan off the city's air photo and the laser flight (85 by 16 m, a cross house in the middle), the doors in the two ends and in the cross house, from
photographs the one long way from end to end between stalls of dark carved wood with lamps under their cornices, the brown clinker floor with its pale strips, white iron
trusses under white boards and the row of windows on both sides high up. What is guessed: how wide the way is (4.4 m here, wider than it is, for a car), which stall sells
what, the tables in the cross house. The words over the stalls are only what they sell.
u: across, v: along to the south, 0 0 in the middle of the cross house.
Run: /tmp/bv/bin/python tools/hel/blender/in_halli.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

FL, HEAD, W2, L2, CU, CV = 2.35, 5.55, 8.0, 42.85, 9.1, 5.4                               # (as in halli.py)
IN, IE, UI, VI, W, D = 7.6, 42.35, 8.6, 5.15, 2.2, 5.0                                    # (inside: half its width, half its length, the cross house's; half the way's width, the stalls' back)
MAHOG, DARK_, WHITE_, CLINK, CREAM, BRASS_ = 0x6e3a26, 0x4a2618, 0xece9e2, 0x6f4a3a, 0xcdb898, 0xc9a25a
out = [(-W2, -L2), (W2, -L2), (W2, -CV), (CU, -CV), (CU, CV), (W2, CV), (W2, L2), (-W2, L2), (-W2, CV), (-CU, CV), (-CU, -CV), (-W2, -CV)]
t = math.radians(-1.24); begin('halli', (395.9, 10322.9), (395.9 + math.cos(t), 10322.9 + math.sin(t)), out, FL, 11.6, HEAD, 13.0, city='hel'); k = kit('in')
for name, at in (('the north door', (0, -L2)), ('the south door', (0, L2)), ('the door to the street', (-CU, 0)), ('the door to the harbour', (CU, 0))): gate(door(name, at, 3.3, 2.6, HEAD), leaf=0x4b4139, thick=0.5, col=WHITE_)

# ---------------------------------------------------------------- the floor: brown clinker, a pale strip along each side of the way and one across at every truss
way = unary_union([box(-W, -L2, W, L2), box(-UI, -VI, UI, VI), box(-IN, -VI - 0.5, IN, VI + 0.5), box(-CU, -1.65, CU, 1.65)])
hall(way, col=lambda i, j: dim(CLINK, 0.9 + 0.06 * ((i * 7 + j * 5) % 4)), ceil=None, size=1.1, cy=11.6)
pale = lambda a, b, c, d: k.face('lit slabs', [(a, c, FL + 0.008), (b, c, FL + 0.008), (b, d, FL + 0.008), (a, d, FL + 0.008)], CREAM, (0, 0, 1))
for e in (-1, 1):
    for a, b in ((VI + 0.4, 24), (24, IE)): [pale(u - 0.11, u + 0.11, min(e * a, e * b), max(e * a, e * b)) for u in (-W + 0.3, W - 0.3)]
BAY = (L2 - CV) / 14; X = [CV + BAY * 2 * i for i in range(1, 7)]                           # (a truss at every second post of the outer wall)
for e in (-1, 1): [pale(-W + 0.41, W - 0.41, e * x - 0.11, e * x + 0.11) for x in X]
for a, b, c, d in ((-4.9, 4.9, -3.0, -2.78), (-4.9, 4.9, 2.78, 3.0), (-4.9, -4.68, -2.78, 2.78), (4.68, 4.9, -2.78, 2.78)): pale(a, b, c, d)


# ---------------------------------------------------------------- the two long halls: walls, windows, the roof on its trusses
def prof(u): u = abs(u); return 8.5 + (4.9 - u) * 0.265 if u < 4.6 else 6.2 + (IN - u) * 0.36
RAW = 0xd9d5cc
for e in (-1, 1):
    v0, v1 = sorted((e * VI, e * IE))
    for g in (-1, 1):
        l = Line((g * IN, v0), (g * IN, v1), (-g, 0)); L = l.L; n = 28
        face(k, 'lit boards', l, sheet(0, L, FL + 2.6, 4.9), 2.7, RAW); face(k, 'lit boards', l, sheet(0, L, 6.0, 6.25), 2.7, RAW)
        for i in range(n): a, b = L * i / n, L * (i + 1) / n; k.face('lamp', [l.P(a, -0.05, 4.9), l.P(b, -0.05, 4.9), l.P(b, -0.05, 6.0), l.P(a, -0.05, 6.0)], mixed(DUSK, DUSK2, 0.5), l.N, True); l.block(k, 'lit wood', a - 0.07, a + 0.07, -0.05, 0.05, 4.9, 6.0, 0x8b7f72, 'tb')
        # the lean-to's boards, the windows over it, the upper slope
        w = Line((g * 4.6, v0), (g * 4.6, v1), (-g, 0)); m = 7
        for i in range(m):
            a, b = L * i / m, L * (i + 1) / m; c = dim(WHITE_, 0.98 if i % 2 else 1.0); q = lambda s, o, y: w.P(s, o, y)
            k.face('lit boards', [q(a, -3.0, 6.2), q(b, -3.0, 6.2), q(b, 0, 7.3), q(a, 0, 7.3)], c, (0, 0, -1)); k.face('lit boards', [q(a, -0.3, 8.42), q(b, -0.3, 8.42), q(b, 4.6, 9.72), q(a, 4.6, 9.72)], c, (0, 0, -1))
            k.face('lamp', [q(a, 0, 7.55), q(b, 0, 7.55), q(b, 0, 8.4), q(a, 0, 8.4)], mixed(DUSK, DUSK2, 0.6), w.N, True)
        w.block(k, 'lit wood', 0, L, -0.05, 0.07, 7.25, 7.55, WHITE_, 'az'); w.block(k, 'lit wood', 0, L, -0.05, 0.07, 8.34, 8.5, WHITE_, 'az')
        for i in range(1, 28): s = L * i / 28; w.sheet(k, 'lit wood', s - 0.045, s + 0.045, 7.55, 8.36, WHITE_, 0.03)
    for x in X:
        v = e * x
        for g in (-1, 1):
            k.box('lit metal', g * 4.6 - 0.08, g * 4.6 + 0.08, v - 0.08, v + 0.08, FL, 8.45, WHITE_, 'tb'); k.bar('lit metal', (g * 4.6, v, 8.35), (0, v, 9.62), 0.12, 0.16, WHITE_, 'az'); k.bar('lit metal', (g * 4.6, v, 7.2), (g * IN, v, 6.1), 0.1, 0.14, WHITE_, 'az')
            k.bar('lit metal', (g * 4.6, v, 7.25), (g * 1.9, v, 9.05), 0.07, 0.09, WHITE_, 'az'); k.bar('lit metal', (g * 1.9, v, 9.05), (0, v, 7.6), 0.05, 0.06, WHITE_, 'az')
        k.bar('lit metal', (-4.6, v, 7.6), (4.6, v, 7.6), 0.06, 0.09, WHITE_, 'az'); k.bar('lit metal', (0, v, 7.6), (0, v, 9.6), 0.06, 0.06, WHITE_, 'az')
    # the end wall, its door, two round windows and the tall one in the gable
    l = Line((-IN, e * IE), (IN, e * IE), (0, -e)); L = l.L; shape = Polygon([(0, FL), (L, FL), (L, 6.2), (L - 3.0, 7.3), (L - 3.0, 8.45), (L / 2, 9.72), (3.0, 8.45), (3.0, 7.3), (0, 6.2)]); w = arch(L / 2, 2.0, 7.0, 8.2)
    face(k, 'lit boards', l, shape.difference(sheet(L / 2 - 1.65, L / 2 + 1.65, FL, HEAD)).difference(w), 2.4, RAW); window(k, l, w, 0.2, WHITE_, bars=(3, 4), glow=0.8); band(k, l, sheet(L / 2 - 1.65, L / 2 + 1.65, FL, HEAD), 0.2, MAHOG, thick=0.06, part='lit wood')
    for a, b in ((0, L / 2 - 1.65), (L / 2 + 1.65, L)): q = Line(l.p(a), l.p(b), l.n); both(q.a, q.b, q.n, 9)


# ---------------------------------------------------------------- the stalls
SOLD = [('KALAA', (0xe8a48a, 0xd9dde0, 0xf0c0a8, 0xb9c4ca, 0xe07f63)), ('LEIPÄÄ', (0xc98f4f, 0xe0b878, 0x9c6236, 0xd9a55e, 0xefd9a8)), ('JUUSTOA', (0xf0cf6a, 0xf5e6b0, 0xe6b54c, 0xf3efe0, 0xd98f3e)), ('MARJOJA', (0xb8384a, 0x3f4a86, 0xd8504a, 0x7a2f52, 0xe88a3a)), ('KAHVIA', (0x5b3a28, 0xe9dcc4, 0x8a5a38, 0xc9a25a, 0x3b2a22)),
        ('KEITTOA', (0xe0793a, 0xf0e4cc, 0xc9502f, 0xe9c25a, 0x7fa06a)), ('MAUSTEITA', (0xc9502f, 0xe0a030, 0x7d8a3a, 0x8c4a2a, 0xf0e0b8)), ('SUKLAATA', (0x4b2a20, 0x6e4030, 0xe9d9c4, 0xc98aa0, 0xd2a94c)), ('VIHANNEKSIA', (0x6fa04a, 0xd9503a, 0xe8b53a, 0x8fbf62, 0xb0503a)), ('PIIRAKOITA', (0xd9a55e, 0xb87a3e, 0xefd9a8, 0xc98f4f)),
        ('HUNAJAA', (0xe0a030, 0xf0c25a, 0xc97f2a, 0xf5e6b0)), ('TEETÄ', (0x7d8a3a, 0xc9d3b0, 0x5f7a5a, 0xe9dcc4, 0xb0503a)), ('LIHAA', (0xb0403a, 0xd98a80, 0x8c2f2c, 0xe9b8a8)), ('PULLAA', (0xe0b878, 0xc98f4f, 0xf3e3b3, 0xa86a3a))]
rnd.seed(1889); step = (IE - VI - 1.0) / 7; g_ = lambda k, l, a, b, o, y, h, w, cols: goods(k, l, a, b, o, y, h, w, cols)
def stall(l, a, b, what, i):
    """A stall between a and b along the way's side: its counter with what lies on it, posts, the carved cornice with a word on it and the lamps under it, shelves at its back."""
    word, cols = what; m = (a + b) / 2; Z = FL + 2.55; col = dim(MAHOG, 0.92 + 0.05 * (i % 4)); gap = (b - 1.0, b - 0.12) if i % 2 else (a + 0.12, a + 1.0); c0, c1 = (a + 0.12, gap[0]) if i % 2 else (gap[1], b - 0.12)
    l.block(k, 'lit wood', c0, c1, -0.8, 0, FL, FL + 0.92, col, 'b'); l.block(k, 'lit wood', c0, c1, -0.85, 0.05, FL + 0.92, FL + 0.99, DARK_, ''); n = max(2, round((c1 - c0) / 0.85))
    for q in range(n): s0, s1 = c0 + (c1 - c0) * (q + 0.12) / n, c0 + (c1 - c0) * (q + 0.88) / n; l.sheet(k, 'lit wood', s0, s1, FL + 0.18, FL + 0.8, dim(col, 1.28), 0.012)
    goods(k, l, c0 + 0.08, c1 - 0.08, -0.06, FL + 1.0, 0.2, 0.3, cols); goods(k, l, c0 + 0.08, c1 - 0.08, -0.42, FL + 1.12, 0.26, 0.34, cols); k.face('clear', [l.P(c0 + 0.05, 0.02, FL + 1.0), l.P(c1 - 0.05, 0.02, FL + 1.0), l.P(c1 - 0.05, -0.12, FL + 1.42), l.P(c0 + 0.05, -0.12, FL + 1.42)], 0x9fb0b0, l.N)
    l.block(k, 'lit metal', c0 + 0.03, c1 - 0.03, -0.16, -0.1, FL + 1.41, FL + 1.45, BRASS_, 'az'); l.block(k, 'lit wood', gap[0], gap[1], -0.45, -0.39, FL + 0.05, FL + 0.95, col, 'b')
    for s in (a, b): l.block(k, 'lit wood', s - 0.08, s + 0.08, -0.12, 0.06, FL, Z, DARK_, 'tb')
    l.block(k, 'lit wood', a - 0.08, b + 0.08, -0.18, 0.1, Z, Z + 0.5, col, ''); l.block(k, 'lit wood', a - 0.12, b + 0.12, -0.18, 0.22, Z + 0.5, Z + 0.6, DARK_, ''); l.block(k, 'lit wood', a - 0.1, b + 0.1, -0.18, 0.14, Z - 0.07, Z, DARK_, '')
    P = [(m - 0.95, Z + 0.6), (m + 0.95, Z + 0.6), (m + 0.4, Z + 0.84), (m, Z + 1.0), (m - 0.4, Z + 0.84)]; k.face('lit wood', [l.P(s, 0.1, y) for s, y in P], dim(col, 1.1), l.N); k.face('lit wood', [l.P(s, 0.02, y) for s, y in P], col, l.I)
    letters(k, l, m, Z + 0.12, word, 0.27, 0xf0cf8a, 0.115, 'lamp', 0, BOLD, True)
    k.face('lamp', [l.P(a + 0.2, -0.5, Z - 0.02), l.P(b - 0.2, -0.5, Z - 0.02), l.P(b - 0.2, -0.3, Z - 0.02), l.P(a + 0.2, -0.3, Z - 0.02)], 0xffdca8, (0, 0, -1), True); H.lamps.append((*l.p(m, -0.7), Z - 0.15, 0.75))
    w = Line(l.p(0, -(D - W)), l.p(l.L, -(D - W)), l.n); shelf(k, w, a + 0.1, b - 0.1, 'x', 0.36, 3, FL + 0.75, 0.5, col, ends=False) if not SHELVES.__setitem__('x', (0.38, 0.4, cols)) else 0
    w.sheet(k, 'lit wood', a, b, FL, FL + 2.75, dim(col, 0.8), 0.0); l.block(k, 'lit wood', b - 0.03, b + 0.03, -(D - W), -0.12, FL, FL + 2.5, dim(col, 0.9), 'bi')


for e in (-1, 1):
    for g in (-1, 1):
        v0, v1 = sorted((e * (VI + 0.45), e * (IE - 0.35))); l = Line((g * W, v0), (g * W, v1), (-g, 0))
        for i in range(7): a, b = l.L * i / 7, l.L * (i + 1) / 7; stall(l, a, b, SOLD[(i * 3 + (e > 0) * 5 + (g > 0) * 2) % len(SOLD)], i)
        both(l.a, l.b, l.n, FL + 3.2); l.block(k, 'lit wood', -0.03, 0.03, -(D - W), 0, FL, FL + 2.55, DARK_, 'b'); l.block(k, 'lit wood', l.L - 0.03, l.L + 0.03, -(D - W), 0, FL, FL + 2.55, DARK_, 'b')
        q = Line((g * D, e * (VI + 0.45)), (g * IN, e * (VI + 0.45)), (0, -e)); q.block(k, 'lit wood', 0, q.L, -0.05, 0, FL, FL + 2.75, dim(MAHOG, 0.95), 'bi')
        for s in (0, l.L): q = l.p(s), l.p(s, -(IN - W)); both(*q, (0, -1 if s == 0 else 1), FL + 3.2)
        tiles(k, 'lit boards', box(min(g * W, g * D), v0, max(g * W, g * D), v1), FL + 0.01, 2.5, 0x6a5444, 1); tiles(k, 'lit wood', box(min(g * (D - 0.05), g * IN), v0, max(g * (D - 0.05), g * IN), v1), FL + 2.75, 2.6, 0x8a7a68, 1)

# ---------------------------------------------------------------- the cross house: its gables' great windows round the doors, the roof of boards, tables in its four corners
for g in (-1, 1):
    l = Line((g * UI, -VI), (g * UI, VI), (-g, 0)); L = l.L; w = arch(L / 2, 5.4, FL, 5.7); dr = sheet(L / 2 - 1.65, L / 2 + 1.65, FL, HEAD)
    face(k, 'lit render', l, Polygon([(0, FL), (L, FL), (L, 8.8), (L / 2, 11.3), (0, 8.8)]).difference(w), 2.4, WHITE_); window(k, l, w.intersection(sheet(0, L, HEAD, 12)), 0.12, WHITE_, bars=(8, 4), glow=1.4); [window(k, l, sheet(a, b, FL + 0.45, HEAD), 0.12, WHITE_, bars=(1, 3)) for a, b in ((L / 2 - 2.7, L / 2 - 1.65), (L / 2 + 1.65, L / 2 + 2.7))]; [l.block(k, 'lit render', a, b, -0.12, 0, FL, FL + 0.45, WHITE_, 'b') for a, b in ((L / 2 - 2.7, L / 2 - 1.65), (L / 2 + 1.65, L / 2 + 2.7))]
    for s in (-1, 1): l.block(k, 'lit render', L / 2 + s * 1.97 - 0.32, L / 2 + s * 1.97 + 0.32, -0.3, 0.05, FL, 7.6, WHITE_, 'bi')
    l.block(k, 'lit render', L / 2 - 2.7, L / 2 + 2.7, -0.3, 0.05, HEAD, HEAD + 0.27, WHITE_, 'i')
    for a, b in ((0, L / 2 - 1.65), (L / 2 + 1.65, L)): both(l.p(a), l.p(b), l.n, 9)
for e in (-1, 1):
    l = Line((-UI, e * VI), (UI, e * VI), (0, -e)); o = UI
    way_ = Polygon([(o - IN, FL), (o + IN, FL), (o + IN, 6.2), (o + 4.6, 7.3), (o + 4.6, 8.45), (o, 9.72), (o - 4.6, 8.45), (o - 4.6, 7.3), (o - IN, 6.2)]); face(k, 'lit render', l, sheet(0, l.L, FL, 8.8).difference(way_), 2.4, WHITE_)
    for g in (-1, 1): a, b = sorted((o + g * IN, o + g * UI)); both(l.p(a), l.p(b), l.n, 8)
    q = Line((-UI, e * VI), (UI, e * VI), (0, e)); face(k, 'lit boards', q, Polygon([(o - 3.8, 8.7), (o + 3.8, 8.7), (o, 9.74)]), 2.4, WHITE_)          # (over the cross house's eaves, where the hall's roof is higher)
    for i in range(6): a, b = -UI + 2 * UI * i / 6, -UI + 2 * UI * (i + 1) / 6; k.face('lit boards', [(a, e * VI, 8.8), (b, e * VI, 8.8), (b, 0, 11.3), (a, 0, 11.3)], dim(WHITE_, 0.97 if i % 2 else 1.0), (0, 0, -1))
    for u in (-5.7, -2.9, 0, 2.9, 5.7): k.bar('lit metal', (u, e * VI, 8.7), (u, 0, 11.15), 0.12, 0.18, WHITE_, 'az')
for u in (-5.7, 5.7): k.bar('lit metal', (u, -VI, 8.7), (u, VI, 8.7), 0.07, 0.1, WHITE_, 'az'); globes(k, u, 0, 7.3, 11.1, 0.3, 1, power=2.6)
globes(k, 0, 0, 7.0, 11.2, 0.34, 3, 0.7, power=3.2)
for g in (-1, 1):
    for e in (-1, 1):
        for i, (u, v) in enumerate(((4.6, 4.3), (7.0, 4.3))): cafe(k, g * u, e * v, 0x7a4a34, 3)
        plant(k, g * 8.0, e * 2.4, 1.5, 0.34, 0x6e3a26)
for e in (-1, 1):
    for x in (*X, 39.8): globes(k, 0, e * (x - BAY), 6.3, 9.6, 0.24, 1, power=1.5)
end(power=1.35, sky=(0.5, 0.54, 0.66))
