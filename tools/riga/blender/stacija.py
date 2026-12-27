"""Riga's central station on Stacijas laukums: the slim clock tower of 1965 in pale stone with its glass back, the word RIGA on its head, the long hall of glass in a stone frame
with the station's name along its roof, the blank stone fronts of the shops on both sides, the striped glass wing up to Marijas iela and the white house of the old arrivals.
Plan and heights are the city's own 3D model, the fronts were read off street photographs of 2024 to 2026. Only the station's own name is on it: no shop's, no advert.

    /tmp/bv/bin/python tools/riga/blender/stacija.py
"""
import math
import random

from riga import M, Kit, Site, dim, mixed
import parts
from skykit import roof, shine

parts.hold(0.84)
O = (1290.0, 500.0)
S = Site('stacija', O, 5.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0.0, f); q = t.small(); rnd = random.Random(4)     # u east, v south; the square lies to the north
STONE, PALE, WHITE, STEEL, DARK, ROOF, GLASS, LETTER = 0xb7ada0, 0xd8d2c8, 0xf0ede6, 0x9aa3ab, 0x4a525a, 0xb0adab, 0xaab8c4, 0xe9ebec
G = 4.4
WAY = 2.8                                                                                           # the two doors a car goes in by, as wide as the real ones of the hall are


class Wall:
    """A front from a to b (its left end first, as seen from outside); s along it, e out of it."""

    def __init__(self, a, b, T=t): self.a, self.b, self.L, self.T = a, b, math.dist(a, b), T; self.d = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L); self.o = (-self.d[1], self.d[0])
    def X(self, s, e=0.0): return (self.a[0] + self.d[0] * s + self.o[0] * e, self.a[1] + self.d[1] * s + self.o[1] * e)
    def quad(self, part, s0, s1, y0, y1, col, e=0.0, T=None, out=1): (T or self.T).face(part, [(*self.X(s0, e), y0), (*self.X(s1, e), y0), (*self.X(s1, e), y1), (*self.X(s0, e), y1)], col, (self.o[0] * out, self.o[1] * out, 0))
    def level(self, part, s0, s1, e0, e1, y, col, up, T=None): (T or self.T).face(part, [(*self.X(s0, e0), y), (*self.X(s1, e0), y), (*self.X(s1, e1), y), (*self.X(s0, e1), y)], col, (0, 0, up))
    def end(self, part, s, e0, e1, y0, y1, col, g, T=None): (T or self.T).face(part, [(*self.X(s, e0), y0), (*self.X(s, e1), y0), (*self.X(s, e1), y1), (*self.X(s, e0), y1)], col, (self.d[0] * g, self.d[1] * g, 0))
    def glass(self, kind, s0, s1, y0, y1, size, col=GLASS, e=0.0): shine(self.T, kind, self.X(s0, e), self.X(s1, e), y0, y1, size, col)

    def box(self, part, s0, s1, e0, e1, y0, y1, col, T=None, skip=''):
        if 'w' not in skip: self.quad(part, s0, s1, y0, y1, col, e1, T)
        if 't' not in skip: self.level(part, s0, s1, e0, e1, y1, dim(col, 1.04), 1, T)
        if 'b' not in skip: self.level(part, s0, s1, e0, e1, y0, dim(col, 0.82), -1, T)
        if 'l' not in skip: self.end(part, s0, e0, e1, y0, y1, dim(col, 0.96), -1, T)
        if 'r' not in skip: self.end(part, s1, e0, e1, y0, y1, dim(col, 0.96), 1, T)

    def stone(self, s0, s1, y0, y1, e=0.0, col=STONE, row=0.61, base=G):
        """Long level courses, each a shade of its own."""
        y = y0
        while y < y1 - 0.05:
            z = min(y1, base + row * (math.floor((y - base) / row + 1e-6) + 1)); i = round((z - base) / row); h = random.Random(i * 7 + round(self.a[0])).choice((0.95, 0.98, 1.0, 1.02, 1.035)); self.quad('concrete', s0, s1, y, z, dim(col, h), e); y = z

    def cap(self, s0, s1, y, w=0.6, e=0.0, col=PALE, back=1.5):
        self.quad('concrete', s0, s1, y - 0.16, y, col, e + 0.06); self.level('concrete', s0, s1, e + 0.06, -w, y, col, 1); self.quad('panels', s0, s1, y - back, y, dim(STONE, 0.95), -w, None, -1)


# ------------------------------------------------------------------ letters of bars, a grid of one by one
A_ = [((0, 0), (0.5, 1)), ((0.5, 1), (1, 0)), ((0.2, 0.36), (0.8, 0.36))]; BAR = [((0.2, 1.26), (0.8, 1.26))]; I_ = [((0.5, 0), (0.5, 1))]
FONT = {'A': A_, 'Ā': A_ + BAR, 'I': I_, 'Ī': I_ + BAR, 'C': [((0.95, 0.85), (0.65, 1)), ((0.65, 1), (0.3, 1)), ((0.3, 1), (0, 0.7)), ((0, 0.7), (0, 0.3)), ((0, 0.3), (0.3, 0)), ((0.3, 0), (0.65, 0)), ((0.65, 0), (0.95, 0.15))],
        'E': [((0, 0), (0, 1)), ((0, 0.95), (0.85, 0.95)), ((0, 0.5), (0.7, 0.5)), ((0, 0.05), (0.85, 0.05))], 'N': [((0, 0), (0, 1)), ((0, 1), (0.95, 0)), ((0.95, 0), (0.95, 1))], 'T': [((0.5, 0), (0.5, 1)), ((0, 0.95), (1, 0.95))],
        'R': [((0, 0), (0, 1)), ((0, 0.95), (0.65, 0.95)), ((0.65, 0.95), (0.9, 0.75)), ((0.9, 0.75), (0.65, 0.5)), ((0.65, 0.5), (0, 0.5)), ((0.45, 0.5), (0.95, 0))], 'L': [((0, 0), (0, 1)), ((0, 0.05), (0.8, 0.05))],
        'S': [((0.9, 0.88), (0.6, 1)), ((0.6, 1), (0.1, 0.9)), ((0.1, 0.9), (0.1, 0.62)), ((0.1, 0.62), (0.88, 0.4)), ((0.88, 0.4), (0.88, 0.12)), ((0.88, 0.12), (0.5, 0)), ((0.5, 0), (0.05, 0.12))], 'J': [((0.7, 1), (0.7, 0.25)), ((0.7, 0.25), (0.45, 0)), ((0.45, 0), (0.1, 0.12))],
        'G': [((0.95, 0.85), (0.65, 1)), ((0.65, 1), (0.3, 1)), ((0.3, 1), (0, 0.7)), ((0, 0.7), (0, 0.3)), ((0, 0.3), (0.3, 0)), ((0.3, 0), (0.7, 0)), ((0.7, 0), (0.95, 0.2)), ((0.95, 0.2), (0.95, 0.48)), ((0.95, 0.48), (0.55, 0.48))]}


def word(W, text, s, y, h, w, step, e, col=LETTER, th=0.2, legs=0.35):
    """Standing letters: s the first one's left edge, h high, w wide, one every `step`."""
    for c in text:
        for (x0, y0), (x1, y1) in FONT.get(c, ()):
            a, b = (*W.X(s + x0 * w, e), y + legs + y0 * h), (*W.X(s + x1 * w, e), y + legs + y1 * h); W.T.bar('concrete', a, b, th * 0.8, th, col)
        if c in FONT: [q.bar('metal', (*W.X(s + x * w, e), y), (*W.X(s + x * w, e), y + legs), 0.05, 0.05, STEEL) for x in (0.2, 0.8)]
        s += step if c != ' ' else step * 1.3


# ------------------------------------------------------------------ the clock tower
U0, U1, V0, V1, TOP = -23.4, -17.1, -9.9, -3.7, 52.4
N, E, W, Z = Wall((U1, V0), (U0, V0)), Wall((U1, V1), (U1, V0)), Wall((U0, V0), (U0, V1)), Wall((U0, V1), (U1, V1))
N.stone(0, 3.55, G, TOP); N.stone(3.95, N.L, G, TOP); N.stone(3.55, 3.95, 44.6, TOP); N.glass('sheet', 3.55, 3.95, G, 44.6, (0.4, 2.44), 0xc4dcec, -0.3); N.end('concrete', 3.55, -0.3, 0, G, 44.6, dim(STONE, 0.8), 1); N.end('concrete', 3.95, -0.3, 0, G, 44.6, dim(STONE, 0.8), -1); N.level('concrete', 3.55, 3.95, -0.3, 0, 44.6, dim(STONE, 0.7), -1)
E.stone(0, E.L, G, TOP); W.stone(0, W.L, 40, TOP); Z.stone(0, Z.L, 44, TOP); roof(t, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], TOP - 0.3, ROOF)
for F in (N, E, W, Z):
    F.box('concrete', -0.08, F.L + 0.08, -0.35, 0.08, TOP - 0.05, TOP + 0.2, PALE, None, 'b'); word(F, 'RĪGA', 0.32, TOP + 0.2, 2.05, 1.05, 1.52, -0.25, LETTER, 0.24, 0.3)
def clock(F):
    c, r, y = F.L / 2, 1.95, 49.3                                                                      # its clock: twelve marks and two hands on the bare stone
    P = lambda a, d, e=0.12: (*F.X(c + d * math.sin(a), e), y + d * math.cos(a))
    for i in range(12): a = math.pi * i / 6; F.T.bar('concrete', P(a, r - (0.62 if i % 3 == 0 else 0.4)), P(a, r), 0.13, 0.22 if i % 3 == 0 else 0.13, LETTER)
    F.T.bar('concrete', P(math.radians(304.5), -0.35, 0.2), P(math.radians(304.5), 1.0, 0.2), 0.08, 0.2, 0x3b4148); F.T.bar('concrete', P(math.radians(54), -0.4, 0.24), P(math.radians(54), 1.6, 0.24), 0.08, 0.14, 0x3b4148)


B0, B1, C0, C1, BT = -26.6, -17.3, -8.9, -0.7, 45.1                                                       # its back: a body of glass, three storeys of blinds at its head
for a, b, s0 in (((B1, C1), (B1, V1), 0), ((U0, C0), (B0, C0), 0), ((B0, C0), (B0, C1), 0), ((B0, C1), (B1, C1), 0)):
    F = Wall(a, b); F.glass('novira', 0, F.L, G, BT, (1.55, 2.44)); F.quad('concrete', 0, F.L, BT - 0.3, BT + 0.1, PALE, 0.08); F.level('concrete', 0, F.L, 0, 0.08, BT + 0.1, PALE, 1)
    for i in range(3):
        y = 34.6 + 3.66 * i; F.box('concrete', 0.12, F.L - 0.12, 0, 0.28, y, y + 1.75, 0x59636c)
        for j in range(4): F.quad('concrete', 0.12, F.L - 0.12, y + 0.22 + 0.42 * j, y + 0.36 + 0.42 * j, 0xb9c3ca, 0.3, q)
roof(t, [(B0, C0), (B1, C0), (B1, C1), (B0, C1)], BT, ROOF)

# ------------------------------------------------------------------ the shops' stone fronts on both sides of the tower
F = Wall((-2.7, -7.1), (-17.3, -7.1)); F.stone(0, F.L, G, 20.2); F.cap(0, F.L, 20.2)
F = Wall((-2.7, 11.6), (-2.7, -6.1)); F.glass('greenfoot', 0, F.L, G, 20.0, (1.77, 1.85), 0x9fb2b8); F.box('concrete', 0, F.L, -0.3, 0.05, 19.9, 20.2, DARK); F.box('concrete', F.L, F.L + 1.0, -0.6, 0.02, G, 20.2, STONE)
for i in range(1, 6): F.quad('concrete', F.L * i / 6 - 0.06, F.L * i / 6 + 0.06, G, 19.9, DARK, 0.06)
F = Wall((-26.6, -7.1), (-60.7, -7.1)); s0, s1, H = 1.4, 19.4, 12.4                                       # (the way in: a deep glazed mouth under the stone)
F.stone(0, s0, G, 23.8); F.stone(s1, F.L, G, 23.8); F.stone(s0, s1, H, 23.8); F.cap(0, F.L, 23.8, back=4.6); F.level('panels', s0, s1, -2.0, 0, H, 0x8b9094, -1); F.end('concrete', s1, -2.0, 0, G, H, dim(STONE, 0.9), -1); F.end('concrete', s0, -2.0, 0, G, H, dim(STONE, 0.9), 1)
for a, b in ((s0, 7.5 - WAY / 2), (7.5 + WAY / 2, s1)): F.glass('shopglass', a, b, G + 0.6, 9.2, (1.8, 3.9), GLASS, -2.0); F.quad('granite', a, b, G, G + 0.6, 0x9da1a4, -2.0)          # (its middle door stands open: stacijain.py)
F.glass('shopglass', 7.5 - WAY / 2, 7.5 + WAY / 2, 8.6, 9.2, (1.4, 0.6), GLASS, -2.0); F.glass('greenfoot', s0, s1, 10.2, H, (3.0, 2.2), GLASS, -2.0); F.box('concrete', s0, s1, -2.0, -1.55, 9.2, 10.2, DARK);
for i in range(7): x = s0 + 0.6 + 2.8 * i; q.box('lamp', *sorted((F.X(x + 0.2)[0], F.X(x + 0.5)[0])), F.X(0, -1.0)[1] - 0.15, F.X(0, -1.0)[1] + 0.15, H - 0.06, H, 0xffe8c4, 't')
[F.box('concrete', 7.5 + g * WAY / 2 - 0.12 + 0.12 * g, 7.5 + g * WAY / 2 + 0.12 + 0.12 * g, -2.0, -1.5, G, 8.6, STEEL, None, 'b') for g in (-1, 1)]; F.box('concrete', 7.5 - WAY / 2 - 0.24, 7.5 + WAY / 2 + 0.24, -2.0, -1.5, 8.3, 8.6, STEEL)
for x in (2.8, 10.0):                                                                            # its sliding doors
    F.box('concrete', x, x + 2.2, -2.0, -1.5, G, 8.6, STEEL, None, 'b'); F.glass('shopglass', x + 0.15, x + 2.05, G + 0.9, 8.3, (0.95, 3.0), GLASS, -1.48); [F.box('metal', x + 1.1 + g * 0.12 - 0.02, x + 1.1 + g * 0.12 + 0.02, -1.46, -1.4, G + 2.0, G + 3.0, 0xe2e6e8, q) for g in (-1, 1)]
F = Wall((-60.7, -7.1), (-60.7, -1.6)); F.stone(0, F.L, G, 23.8); F.cap(0, F.L, 23.8, back=4.6)
for a, b in (((-60.7, -1.6), (-79.5, -1.6)), ((-79.5, -1.6), (-79.5, 9.8))):                           # the glazed corner to 13. janvara iela, a steel ledge at every row of panes
    F = Wall(a, b); F.glass('drum', 0, F.L, G + 0.9, 24.4, (1.55, 2.1), 0x9cb0ba); F.quad('granite', 0, F.L, G, G + 0.9, 0x9da1a4, 0.05)
    for i in range(1, 10): y = G + 0.9 + 2.1 * i; F.quad('concrete', 0, F.L, y - 0.08, y + 0.08, 0xaab4ba, 0.38); F.level('concrete', 0, F.L, 0, 0.38, y + 0.08, 0xb9c2c7, 1); F.level('concrete', 0, F.L, 0, 0.38, y - 0.08, 0x7b858c, -1)
    F.cap(0, F.L, 24.5, col=STEEL, back=5)
t.box('concrete', -81.6, -79.4, 9.8, 10.8, G, 24.9, STONE, 'b'); F = Wall((-79.6, 10.8), (-79.6, 17.3)); F.quad('panels', 0, F.L, G, 24.0, 0x59626b); F.cap(0, F.L, 24.0, back=5)
for i in range(1, 7): F.quad('concrete', 0.3, F.L - 0.3, 8.6 + 2.1 * i, 8.72 + 2.1 * i, 0x8a949c, 0.05)
F = Wall((-79.6, 17.3), (-8.8, 17.3)); F.quad('panels', 0, F.L, 14, 23.4, PALE)
roof(t, [(-79.4, -1.6), (-60.7, -1.6), (-60.7, 17.3), (-79.4, 17.3)], 19.3, ROOF); roof(t, [(-60.7, -7.1), (-2.7, -7.1), (-2.7, 17.3), (-60.7, 17.3)], 19.2, ROOF)
t.box('panels', -76, -17.8, 10.7, 17.2, 19.2, 23.4, 0xc4c7c8, 'bs'); t.box('concrete', -51.8, -25.9, 4.3, 10.2, 19.2, 20.1, PALE); R = t; [R.face('curtain podium', [(-51.8, v, 20.1), (-25.9, v, 20.1), (-25.9, 7.25, 22.6), (-51.8, 7.25, 22.6)][::1], GLASS, (0, g, 1.2), False, [(0, 0), (14, 0), (14, 1.0), (0, 1.0)]) for v, g in ((4.3, -1), (10.2, 1))]
for u, v, a, b, h in ((-12, 2, 4, 3, 2), (-13, 12, 3, 3, 1.6), (-70, 5, 4, 2.4, 1.8), (-56, 0, 3, 3, 1.4)): q.box('metal', u - a / 2, u + a / 2, v - b / 2, v + b / 2, 19.2, 19.2 + h, 0xccd1d4)
# the restaurant's low glass house at its corner
F = Wall((0.7, -11.4), (-6.4, -11.4)); E_ = Wall((0.7, 10.4), (0.7, -11.4))
for F_ in (F, E_): F_.glass('greenfoot', 0, F_.L, G + 0.9, 8.0, (1.9, 2.7)); F_.quad('granite', 0, F_.L, G, G + 0.9, 0x9da1a4, 0.03); F_.box('concrete', -0.3, F_.L + 0.3, -0.2, 0.6, 7.9, 8.3, WHITE)
roof(t, [(0.9, 10.4), (0.9, -11.6), (-6.4, -11.6), (-6.4, -7.1), (-2.7, -7.1), (-2.7, 10.4)], 8.25, 0xe6e2da); W_ = Wall((-6.4, -11.4), (-6.4, -7.1)); W_.quad('panels', 0, W_.L, G, 8.3, PALE)

# ------------------------------------------------------------------ the hall: a stone frame round one long window
F = Wall((68.9, 11.6), (-2.7, 12.1)); s0, s1, H = 8.2, 63.0, 15.7; T_ = 21.3; d = 1.3
F.stone(0, s0, G, T_, col=0xc0b6a6); F.stone(s1, F.L, G, T_, col=0xc0b6a6); F.stone(s0, s1, H, T_, col=0xc0b6a6); F.box('concrete', -0.2, F.L + 0.2, -0.5, 0.35, T_ - 0.35, T_, PALE); F.quad('panels', 0, F.L, 19.4, T_ - 0.3, PALE, -0.5, None, -1)
F.level('panels', s0, s1, -d, 0, H, 0xc2c0bb, -1); F.end('concrete', s0, -d, 0, G, H, STONE, 1); F.end('concrete', s1, -d, 0, G, H, STONE, -1); O_ = s0 + (s1 - s0) * 1.5 / 12
for a, b in ((s0, O_ - WAY / 2), (O_ + WAY / 2, s1)): F.glass('novira', a, b, G + 0.5, H, (1.53, 2.7), GLASS, -d); F.quad('granite', a, b, G, G + 0.7, 0xa3a6a8, -d + 0.04)
F.glass('novira', O_ - WAY / 2, O_ + WAY / 2, 8.2, H, (1.4, 2.7), GLASS, -d)
for i in range(13):
    x = min(max(s0 + (s1 - s0) * i / 12, s0 + 0.12), s1 - 0.12); F.box('concrete', x - 0.12, x + 0.12, -d, -d + 0.75, G, H, 0x6d757c, None, 'tb')
F.box('concrete', s0, s1, -d, -d + 0.2, 8.3, 8.5, 0x6d757c, None, 'lr')
[F.box('concrete', O_ + g * WAY / 2 - 0.15 + 0.15 * g, O_ + g * WAY / 2 + 0.15 + 0.15 * g, -d, -d + 0.6, G, 8.2, 0x7d868d, None, 'b') for g in (-1, 1)]; F.box('concrete', O_ - WAY / 2 - 0.3, O_ + WAY / 2 + 0.3, -d, -d + 0.6, 7.9, 8.2, 0x7d868d)
for i in (5, 6, 10):                                                                              # the doors
    x = s0 + (s1 - s0) * (i + 0.5) / 12; F.box('concrete', x - 1.7, x + 1.7, -d, -d + 0.6, G, 8.2, 0x7d868d, None, 'b'); F.glass('shopglass', x - 1.55, x + 1.55, G + 0.9, 8.0, (0.775, 3.0), GLASS, -d + 0.62); [F.box('metal', x + g * 0.12 - 0.02, x + g * 0.12 + 0.02, -d + 0.62, -d + 0.7, G + 2.0, G + 3.0, 0xe2e6e8, q) for g in (-1, 1)]
for a, b in ((0.9, s0 - 1.1), (s1 + 1.1, F.L - 0.9)):                                                   # beside it three small windows one over another
    for y in (8.0, 11.6, 15.2): m = (a + b) / 2; F.box('concrete', m - 1.35, m + 1.35, -0.25, 0.06, y - 0.12, y + 1.72, PALE, None, 'w'); F.glass('windark', m - 1.25, m + 1.25, y, y + 1.6, (0.83, 1.6), GLASS, 0.03); q.box('concrete', *sorted((F.X(m - 1.4)[0], F.X(m + 1.4)[0])), F.X(m, 0.14)[1], F.X(m, 0)[1], y - 0.2, y - 0.1, PALE)
word(F, 'CENTRĀLĀ STACIJA RĪGA', 15.0, T_, 1.5, 0.95, 1.95, -0.1, 0x747e88, 0.2, 0.35)
roof(t, [(-8.8, 12.0), (75.0, 11.6), (75.0, 40.8), (-8.8, 41.4)], 19.6, ROOF); F = Wall((-8.8, 41.4), (75.0, 40.8)); F.quad('concrete', 0, F.L, 15.4, T_, 0xc0b6a6); F.glass('office', 2, F.L - 3, 9.8, 15.4, (1.6, 2.8)); F.quad('concrete', 0, F.L, G, 9.8, 0xc0b6a6); [F.quad('concrete', a, b, 9.8, 15.4, 0xc0b6a6) for a, b in ((0, 2), (F.L - 3, F.L))]; F.cap(0, F.L, T_, back=1.8)
for a, b in ((14.0, 24.0), (60.0, 70.6)): F.box('concrete', a, b, 0, 2.7, 15.0, 15.4, WHITE)
F = Wall((75.0, 40.8), (75.0, 11.6)); F.quad('concrete', 0, F.L, G, T_, 0xc0b6a6); F.cap(0, F.L, T_, back=1.8); t.lathe('concrete', 75.0, 38.0, [(2.7, G), (2.7, T_)], 0xc0b6a6, 12); F = Wall((-8.8, 17.3), (-8.8, 41.4)); F.quad('concrete', 0, F.L, 13, T_, 0xc0b6a6); F.cap(0, F.L, T_, back=1.8)
for u, v in ((8, 20), (24, 20), (40, 20), (56, 20), (16, 33), (48, 33)): q.box('metal', u - 1, u + 1, v - 0.8, v + 0.8, 19.6, 20.9, 0xccd1d4)

# ------------------------------------------------------------------ the shops' wing along the square to Marijas iela
F = Wall((68.7, -50.6), (68.7, 11.7)); F.stone(0, F.L, G, 19.8); F.cap(0, F.L, 19.8, back=0.6); s = 34.0                    # (the stone front, a low shop window near the hall)
F.box('concrete', s, s + 15, -0.05, 0.1, G, 8.4, DARK); F.glass('shopglass', s + 0.2, s + 14.8, G + 0.5, 8.2, (1.8, 3.6), GLASS, 0.12)
for y in (8.6, 12.0, 15.4): F.glass('windark', F.L - 5.6, F.L - 3.4, y, y + 1.4, (0.73, 1.4), GLASS, 0.03)
F = Wall((71.0, -50.6), (68.7, -50.6)); F.stone(0, F.L, G, 19.8)
def striped(F, y0=14.6, y1=23.8):
    F.glass('podium', 0, F.L, G, 14.0, (2.4, 4.6), 0xa0b2bc); F.box('concrete', -0.2, F.L + 0.2, 0, 0.9, 14.0, 14.6, 0xc3c9cd); F.glass('stripes', 0, F.L, y0, y1, (1.8, 3.0), 0xb2c0c8)
    for i in range(10): y = y0 + 0.7 + 0.92 * i; F.quad('concrete', 0, F.L, y - 0.07, y + 0.07, 0xb7c0c6, 0.4); F.level('concrete', 0, F.L, 0.1, 0.4, y + 0.07, 0xc9d0d4, 1); F.level('concrete', 0, F.L, 0.1, 0.4, y - 0.07, 0x848e96, -1)
    F.cap(0, F.L, y1 + 0.2, col=STEEL, back=0.8)


F = Wall((71.0, -88.0), (71.0, -50.6)); striped(F); striped(Wall((101.4, -88.0), (71.0, -88.0)))
F_ = Wall((71.2, -50.6), (71.2, -9.8)); F_.glass('stripes', 0, F_.L, 19.4, 23.8, (1.8, 3.0), 0xb2c0c8); F_.cap(0, F_.L, 24.0, col=STEEL, back=0.8)
for i in range(4): y = 20.2 + 0.92 * i; F_.quad('concrete', 0, F_.L, y - 0.07, y + 0.07, 0xb7c0c6, 0.35); F_.level('concrete', 0, F_.L, 0.1, 0.35, y - 0.07, 0x848e96, -1)
D = Wall(F.X(12.0, 0), F.X(21.0, 0)); D.stone(0, 1.2, G, 11.6, 2.6); D.stone(7.8, 9.0, G, 11.6, 2.6); D.stone(1.2, 7.8, 10.0, 11.6, 2.6); D.level('concrete', 0, 9, 0, 2.6, 11.6, PALE, 1); D.level('panels', 1.2, 7.8, 0, 2.6, 10.0, 0xc2c0bb, -1); [D.end('concrete', x, 0, 2.6, G, 11.6, STONE, g) for x, g in ((0, -1), (9.0, 1))]; [D.end('concrete', x, 0, 2.6, G, 10.0, dim(STONE, 0.9), g) for x, g in ((1.2, 1), (7.8, -1))]
D.box('concrete', 1.2, 7.8, 0, 0.4, G, 9.0, 0x7d868d, None, 'b'); D.glass('shopglass', 1.4, 7.6, G + 0.9, 8.8, (1.03, 3.4), GLASS, 0.42); q.box('lamp', *sorted((D.X(3, 1.4)[0], D.X(3, 1.8)[0])), *sorted((D.X(3.2)[1], D.X(5.8)[1])), 9.93, 10.0, 0xffe8c4, 't')
F = Wall((101.4, -9.8), (101.4, -88.0)); F.stone(0, F.L, G, 23.8, row=1.83); F.cap(0, F.L, 23.8, back=0.6); F = Wall((108.4, 17.2), (108.4, -68.9)); F.quad('concrete', 0, F.L, G, 19.8, STONE); F.cap(0, F.L, 19.8, back=0.6); F = Wall((108.4, -68.9), (101.4, -68.9)); F.stone(0, F.L, G, 19.8)
F = Wall((75.0, 17.2), (108.4, 17.2)); F.quad('concrete', 0, F.L, G, 19.8, STONE); F.cap(0, F.L, 19.8, back=0.6); F = Wall((71.2, -9.8), (101.4, -9.8)); F.quad('panels', 0, F.L, 19.3, 23.9, PALE)
roof(t, [(71, -88), (101.4, -88), (101.4, -9.8), (71, -9.8)], 23.4, ROOF); roof(t, [(68.7, -9.8), (108.4, -9.8), (108.4, 17.2), (68.7, 17.2)], 19.4, ROOF); roof(t, [(101.4, -68.9), (108.4, -68.9), (108.4, -9.8), (101.4, -9.8)], 19.4, ROOF); roof(t, [(68.7, -50.6), (71.2, -50.6), (71.2, -9.8), (68.7, -9.8)], 19.6, ROOF)
[t.face('curtain podium', [(u, -68.4, 23.5), (u, -18.0, 23.5), (84.05, -18.0, 25.2), (84.05, -68.4, 25.2)], GLASS, (g, 0, 1.6), False, [(0, 0), (26, 0), (26, 1.0), (0, 1.0)]) for u, g in ((80.9, -1), (87.2, 1))]
for u, v, a, b, h in ((94, -20, 6, 4, 2.2), (95, -40, 5, 3, 2.0), (76, -78, 3, 3, 1.6), (93, -60, 4, 6, 2.0)): t.box('panels', u - a / 2, u + a / 2, v - b / 2, v + b / 2, 23.4, 23.4 + h, 0xc4c9cc)

# ------------------------------------------------------------------ the white house of the old arrivals: bands of glass under broad white eaves
P = [(-64.0, 17.5), (-88.5, 17.5), (-88.5, 57.6), (-63.8, 57.6)]
for i, (a, b) in enumerate(zip(P, P[1:])):
    F = Wall(a, b); g1 = F.L - (11.0 if i == 1 else 6.0 if i == 0 else 12.0); g0 = 0.6 if i else 13.0
    F.quad('plaster', 0, F.L, 14.5, 17.4, WHITE); F.quad('plaster', 0, F.L, 9.6, 11.4, WHITE); F.quad('plaster', g1, F.L, G, 14.5, WHITE); F.quad('plaster', 0, g0, G, 14.5, WHITE) if g0 > 0 else None
    F.glass('window', g0, g1, 11.4, 14.5, (1.25, 3.1), GLASS, -0.18); F.level('plaster', g0, g1, -0.18, 0, 11.4, WHITE, 1); F.level('plaster', g0, g1, -0.18, 0, 14.5, dim(WHITE, 0.85), -1); F.end('plaster', g1, -0.18, 0, 11.4, 14.5, WHITE, -1); F.end('plaster', g0, -0.18, 0, 11.4, 14.5, WHITE, 1)
    F.glass('shopglass', g0, g1, G + 0.7, 9.0, (2.2, 4.0), GLASS, -0.3); F.quad('concrete', g0, g1, 9.0, 9.6, DARK, -0.2); F.quad('granite', g0, g1, G, G + 0.7, 0x9da1a4, -0.25)
EA = [(-62.4, 15.9), (-90.1, 15.9), (-90.1, 59.2), (-63.8, 59.2)]                                          # the eaves, the canopy with its round corner over the pavement
for a, b in zip(EA, EA[1:]): F = Wall(a, b); F.quad('concrete', 0, F.L, 17.2, 17.8, WHITE)
roof(t, [EA[0], EA[1], EA[2], EA[3]], 17.8, 0xd9d6cf); [t.face('plaster', [(*a, 17.2), (*b, 17.2), (*d, 17.2), (*c, 17.2)], dim(WHITE, 0.86), (0, 0, -1)) for (a, c), (b, d) in zip(zip(EA, P), zip(EA[1:], P[1:]))]
CA = [(-81.0, 17.5), (-81.0, 14.6)] + [(-86.4 + 6.2 * math.cos(a) , 20.6 - 6.4 * math.sin(a)) for a in [math.radians(75 + 15 * i) for i in range(8)]][:0] + [(-86.0, 13.4), (-88.8, 13.6), (-90.9, 14.8), (-92.1, 16.8), (-92.4, 19.4), (-92.4, 52.4), (-88.5, 52.4)]
for a, b in zip(CA, CA[1:]): F = Wall(a, b); F.quad('concrete', 0, F.L, 9.55, 10.15, WHITE)
IN = [(-81.0, 17.5), (-81.0, 17.5), (-84.5, 17.5), (-86.5, 17.5), (-88.5, 17.5), (-88.5, 17.6), (-88.5, 19.4), (-88.5, 52.4), (-88.5, 52.4)]
for (a, c), (b, d) in zip(zip(CA, IN), zip(CA[1:], IN[1:])): t.face('concrete', [(*a, 10.15), (*b, 10.15), (*d, 10.15), (*c, 10.15)], 0xd9d6cf, (0, 0, 1)); t.face('plaster', [(*a, 9.55), (*b, 9.55), (*d, 9.55), (*c, 9.55)], dim(WHITE, 0.88), (0, 0, -1))
for u, v in ((-90.6, 17.4), (-91.4, 28), (-91.4, 38), (-91.4, 48)): t.lathe('concrete', u, v, [(0.2 if v > 20 else 0.42, G), (0.2 if v > 20 else 0.42, 9.6)], WHITE, 8, cap=False); S.post(u + O[0], v + O[1], 0.3 if v > 20 else 0.5, 10)
F = Wall((-63.8, 57.6), (-63.8, 46.4)); F.quad('plaster', 0, F.L, G, 17.4, WHITE); F = Wall((-64.0, 41.0), (-64.0, 17.5)); F.quad('plaster', 0, F.L, 13, 17.8, WHITE)
F = Wall((-64, 46.8), (-8.8, 46.8)); F.quad('plaster', 0, F.L, G, 13.8, WHITE); F.glass('window', 2, F.L - 2, 9.6, 12.4, (1.25, 2.8), GLASS, 0.03); F.cap(0, F.L, 13.8, back=0.3); roof(t, [(-70, 17.4), (-8.8, 17.4), (-8.8, 46.8), (-70, 46.8)], 13.7, ROOF); F = Wall((-8.8, 46.8), (-8.8, 41.4)); F.quad('plaster', 0, F.L, G, 13.8, WHITE)
t.box('concrete', -57.7, -14.3, 26.3, 32.8, 13.7, 16.4, PALE); [t.face('curtain podium', [(-57.7, v, 16.4), (-14.3, v, 16.4), (-14.3, 29.55, 18.1), (-57.7, 29.55, 18.1)], GLASS, (0, g, 1.8), False, [(0, 0), (22, 0), (22, 1.0), (0, 1.0)]) for v, g in ((26.3, -1), (32.8, 1))]

# ------------------------------------------------------------------ on the square: the stone dial, flags, the terrace's tents
gy = lambda u, v: float(M.ground(u + O[0], v + O[1]))
c = (47.0, -47.5); RINGS = [(0, 1.5, 0xc2b8aa), (1.5, 1.9, 0x716c6a), (1.9, 2.8, 0xa3968a), (2.8, 3.4, 0xe0ddd6), (3.4, 4.2, 0x93877c), (4.2, 4.8, 0xe0ddd6), (4.8, 5.2, 0x716c6a)]
for r0, r1, col in RINGS:
    for i in range(24): a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24; R = [(c[0] + r * math.cos(x), c[1] + r * math.sin(x)) for r, x in ((r0, a), (r1, a), (r1, b), (r0, b))]; t.face('setts' if r1 - r0 > 0.7 else 'slabs', [(*p, gy(*p) + 0.065) for p in (R if r0 else R[1:])], col, (0, 0, 1))
for i, C3 in enumerate(((0x641020, 0xf4f2ee, 0x641020), (0x641020, 0xf4f2ee, 0x641020), (0x2c4fa0, 0x2c4fa0, 0x2c4fa0), (0x3f7fd0, 0x3f7fd0, 0xf2d23c))):
    u, v = -10.6 + 2.5 * i, -31.0 - 0.4 * i; y = gy(u, v); t.tube('concrete', [(u, v, y - 0.1), (u, v, y + 8.4)], 0.06, 0xe6eaec, 5); S.post(u + O[0], v + O[1], 0.12, y + 8)
    for (w0, w1), col in zip(((0.06, 0.54), (0.54, 0.76), (0.76, 1.24)) if i < 2 else ((0.06, 0.65), (0.65, 0.65), (0.65, 1.24)), C3):      # (banners: a flag hung on its side has its stripes upright)
        if w1 <= w0: continue
        e = lambda w: 0.16 * math.sin(2.4 * w); R = [(u - w0, v + e(w0), y + 8.2), (u - w0, v + e(w0), y + 5.1), (u - w1, v + e(w1), y + 5.1), (u - w1, v + e(w1), y + 8.2)]; [t.face('paint', R, dim(col, 1.05 if w0 < 0.1 else 0.96), (0, g, 0.1), g < 0) for g in (1, -1)]
for i in range(5):                                                                                  # cream tents over the tables
    u, v = 6.4 + 4.3 * i, 6.6; h = 2.1; y = 5.75
    for g in (0, 1, 2, 3): a, b = [(u + h * x, v + h * z) for x, z in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))[g]]; m = ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - v); [t.face('paint', [(*a, y + 2.5), (*b, y + 2.5), (u, v, y + 4.0)], dim(0xeee6d6, 1.0 if s_ > 0 else 0.8), (m[0] * s_, m[1] * s_, 1.6 * s_)) for s_ in (1, -1)]
    q.tube('metal', [(u, v, y - 0.1), (u, v, y + 3.9)], 0.05, 0xb9bec2, 5); q.box('wood', u - 0.55, u + 0.55, v - 0.45, v + 0.45, y + 0.7, y + 0.76, 0xb08c68, ''); q.box('metal', u - 0.05, u + 0.05, v - 0.05, v + 0.05, y, y + 0.7, 0x6d757c)
    for g in (-1, 1): q.box('wood', u + g * 0.95 - 0.22, u + g * 0.95 + 0.22, v - 0.22, v + 0.22, y + 0.42, y + 0.48, 0xa27c5a, ''); q.box('wood', u + g * 1.17 - 0.03, u + g * 1.17 + 0.03, v - 0.22, v + 0.22, y + 0.48, y + 0.95, 0xa27c5a)
for a, b in (((25.8, 4.0), (4.0, 4.0)), ((25.8, 9.4), (25.8, 4.0)), ((4.0, 4.0), (4.0, 9.4))): F = Wall(a, b); F.box('wood', 0, F.L, -0.12, 0.0, 5.6, 6.7, 0xa58a6c, None, 'b'); F.quad('wood', 0, F.L, 5.6, 6.7, 0x9a8064, -0.12, None, -1); S.wall(tuple(x + y for x, y in zip(a, O)), tuple(x + y for x, y in zip(b, O)), top=6.7)

for base, x, z in ((522, 1250, 503), (492, 1240, 537), (581, 1322, 530), (450, 1378, 465), (511, 1200, 533)):
    try: S.house(base, x, z, hide=True, r=60)
    except Exception as e: print('WARNING: the map has no such house now:', base, e)
S.free(1199.6, 533, 0.0, 1.9, 19.0)
S.solid(O[0] - 2.85, O[1] - 9.25, 0.0, 3.55, 2.15, 8.3); S.solid(O[0] - 1.0, O[1] + 1.6, 0.0, 1.7, 8.7, 8.3)       # the restaurant's glass house
for s0 in (0.6, 8.4): S.solid(*(a + b for a, b in zip(D.X(s0, 1.3), O)), 0.0, 1.3, 0.6, 11.6)                       # the stone portal's two piers
k.shade(2.6, 14, 0.55, others=[f]); f.shade(0.8, 8, 0.5, others=[k]); [clock(F) for F in (N, E, W, Z)]                     # (the clocks after the shade, or each mark leaves a blot on the stone)
S.save(dict(main=k, fine=f))
