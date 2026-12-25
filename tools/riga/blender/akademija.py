"""The Latvian Academy of Sciences (Zinatnu akademija, 1951 to 1961): Riga's own tall house of the Stalin years, a tower in three storeys that draw in one over the other between
bundled piers, a round drum and a mast on it, two low wings by the street and a hall behind. Plan and heights are the city's 3D model and its laser scan (ground 3.8, the wings 23.3,
the tower's first storey 58.5, the second 69.8, the third 84, the mast's tip 111.6); the fronts were read off street photographs.

    /tmp/bv/bin/python tools/riga/blender/akademija.py
"""
import math
import random

from riga import M, Kit, Site, dim, granite_wall, mixed, steps
import parts
from shapes import block, flat
from skykit import Bay, Outline, ball, lampstand, roof

parts.hold(0.62)                                   # (its warm stone is what one knows it by)
C = (1419.0, 932.0); S = Site('akademija', C, 3.8); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, C, 128.8, f); q = t.small()       # u along the street from left to right, v out towards it
W = lambda u, v: (C[0] - 0.6266 * u - 0.7793 * v, C[1] + 0.7793 * u - 0.6266 * v); rnd = random.Random(5)
WALL, SPAN, PLIN, DOOR = 0xd9b588, 0x8c6250, 0x968e8a, 0x5c3a2e
ROOF, LEDGE, GRAN = 0xa39a92, 0xe3c39a, 0xa59c98
sway = lambda y: dim(WALL, 0.97 + 0.03 * math.sin(y * 0.7))


def panel(b, g, a, c, y0, y1, s):
    """What a spandrel carries: a sunk border and a rosette, from near only."""
    m, h, w = (a + c) / 2, (y1 - y0), (c - a); d = dim(s, 1.22)
    if h < 0.9: return
    e = min(h * 0.16, 0.24); b.box('stone', a + e, c - e, -0.14, -0.08, y0 + e, y0 + e + 0.08, d, g, 'lr'); b.box('stone', a + e, c - e, -0.14, -0.08, y1 - e - 0.08, y1 - e, d, g, 'lr')
    b.box('stone', a + e, a + e + 0.08, -0.14, -0.08, y0 + e, y1 - e, d, g, 'tb'); b.box('stone', c - e - 0.08, c - e, -0.14, -0.08, y0 + e, y1 - e, d, g, 'tb'); r = min(h, w) * 0.24; z = (y0 + y1) / 2
    for i in range(4):
        x = [(m, z), (m + r * math.cos(i * math.pi / 2), z + r * math.sin(i * math.pi / 2)), (m + r * 0.5 * math.cos((i + 0.5) * math.pi / 2), z + r * 0.5 * math.sin((i + 0.5) * math.pi / 2)), (m + r * math.cos((i + 1) * math.pi / 2), z + r * math.sin((i + 1) * math.pi / 2))]
        g.face('stone', [(*b.q(x[0][0], -0.02), x[0][1]), *[(*b.q(s_, -0.12), y_) for s_, y_ in x[1:3]]], d, (*b.o, 0)); g.face('stone', [(*b.q(x[0][0], -0.02), x[0][1]), *[(*b.q(s_, -0.12), y_) for s_, y_ in x[2:4]]], dim(d, 0.9), (*b.o, 0))


LOW = [(7.8, 10.6), (12.3, 15.1), (17.0, 20.0)]; UP = [(22.45 + 3.62 * i, 24.35 + 3.62 * i) for i in range(9)]
def bay(b, floors, y0, y1, w=1.75, kind='one', part='stone', rows=(), first=True):
    """One bay with its windows: one strip, or three narrow ones side by side."""
    H = []
    for m, x in ([(0, min(w, b.s1 - b.s0 - 0.2))] if kind == 'one' else [(-1.18, 0.78), (0, 0.78), (1.18, 0.78)]):
        H.append(b.strip(m, x, floors, y0, y1, WALL, part, 0.34, SPAN, 0.14, rnd=rnd, relief=panel, cross=x > 1))
    b.fill(part, H, y0, y1, WALL, rows)


# ---------------------------------------------------------------- the tower's first storey, its middle drawn back over the porch and behind
FR, BK, U0, U1 = 12.1, -12.3, -13.4, 14.85
def tower():
    T = [(U0, FR, 'c'), (-5.1, FR, 'c'), (-5.1, 9.15, 'n'), (6.5, 9.15, 'n'), (6.5, FR, 'c'), (U1, FR, 'c'), (U1, BK, 'c'), (6.5, BK, 'c'), (6.5, -9.3, 'n'), (-5.1, -9.3, 'n'), (-5.1, BK, 'c'), (U0, BK, 'c')]
    f3 = [4.15]; side = lambda L: [3.0, 9.2, 15.2, 21.4]
    P = [f3, [], [3.8, 7.75], [], [4.2], side(24.4), [4.2], [], [3.85, 7.8], [], f3, side(24.4)]; O = Outline(t, T, P, 0.82, 0.62)
    Y = [6.9, 12, 17, 21.5, 30, 40, 50, 54, 58.0]; O.piers('stone', Y, sway); lo = [4.0, 6.9]
    for i, (_, L, _, _, bays) in enumerate(O.sides):
        for j in range(len(bays)):
            b = O.bay(i, j); w = b.s1 - b.s0
            if w < 0.8: b.plain('stone', 6.9, 58, WALL); continue
            if w < 1.6 or i in (1, 3, 7, 9):                                       # (the drawn back parts' own sides)
                for a_, b_ in zip(Y, Y[1:]): b.plain('stone', a_, b_, dim(WALL, 0.97))
                continue
            back = i in (2, 8); fl = (UP if i == 2 else [(18.6, 20.0)] + UP if i == 8 else LOW + UP); y0 = 6.9
            if i == 2: fl = [(18.4, 19.6)] + UP; y0 = 17.0
            if i == 8: y0 = 6.9
            tri = i in (5, 11) and j == 2
            bay(b, fl, y0, 53.9, 1.75, 'three' if tri else 'one', rows=(12, 21.5, 30, 40)); bay(b, [(55.9, 57.1)], 53.9, 58.0, 1.5, 'three' if tri else 'one')
    O.mould([(0.1, 3.4), (0.1, 6.7), (0.0, 6.9)], PLIN, 'granite'); st = lambda y, h, p: [(0, y), (p * 0.5, y + h * 0.12), (p * 0.55, y + h * 0.45), (p, y + h * 0.6), (p, y + h * 0.88), (0, y + h)]
    O.mould(st(21.0, 0.95, 0.26), LEDGE); O.mould(st(53.7, 1.5, 0.42), LEDGE); O.mould(st(57.3, 1.3, 0.46), LEDGE)
    roof(t, [(U0, FR), (-5.1, FR), (-5.1, BK), (U0, BK)], 58.2, ROOF); roof(t, [(6.5, FR), (U1, FR), (U1, BK), (6.5, BK)], 58.2, ROOF); roof(t, [(-5.1, 9.15), (6.5, 9.15), (6.5, -9.3), (-5.1, -9.3)], 58.2, ROOF)
    for u in (U0 + 0.05, -9.25, -5.15, 6.55, 10.7, U1 - 0.05):
        for v in (FR + 0.1, BK - 0.1): urn(u, v, 58.4)
    for v in (-6.1, 5.9):
        for u in (U0 - 0.1, U1 + 0.1): urn(u, v, 58.4)


def urn(u, v, y, r=0.36, h=1.9, kit=None):
    (kit or t).lathe('stone', u, v, [(r * 1.25, y), (r * 1.25, y + h * 0.16), (r * 0.7, y + h * 0.24), (r, y + h * 0.5), (r * 0.95, y + h * 0.68), (r * 0.35, y + h * 0.8), (0.0, y + h)], LEDGE, 7)


# ---------------------------------------------------------------- the two storeys over it, the block, the drum and the mast
def crown():
    a, b, c, d = -9.5, 10.86, 9.1, -9.3; O = Outline(t, [(a, c, 'c'), (b, c, 'c'), (b, d, 'c'), (a, d, 'c')], [[4.15, 8.15, 12.2, 16.2], [6.2, 12.2], [4.15, 8.15, 12.2, 16.2], [6.2, 12.2]], 0.78, 0.55); Y = [58.2, 64.6, 69.3]; O.piers('stone', Y, sway)
    for i in range(4):
        for j in range(len(O.sides[i][4])):
            B = O.bay(i, j); w = B.s1 - B.s0; tri = i % 2 and j == 1
            H = [B.strip(m, x, [(59.6, 61.4), (62.7, 64.3)], 0, 0, WALL, 'stone', 0.3, SPAN, 0.12, rnd=rnd, cross=x > 1) for m, x in ([(0, 1.6)] if not tri else [(-1.18, 0.78), (0, 0.78), (1.18, 0.78)])]; B.fill('stone', H, 58.2, 69.3, WALL)
            m = (B.s0 + B.s1) / 2; h = 1.75 if tri else 0.85; B.box('stone', m - h, m + h, -0.0, 0.07, 65.9, 67.6, SPAN, None, 'b'); B.box('stone', m - h - 0.14, m + h + 0.14, 0, 0.035, 65.76, 67.74, LEDGE, None, 'b')
    st = lambda y, g, p: [(0, y), (p * 0.5, y + g * 0.12), (p * 0.55, y + g * 0.45), (p, y + g * 0.6), (p, y + g * 0.88), (0, y + g)]
    O.mould(st(64.9, 0.5, 0.18), LEDGE); O.mould(st(68.3, 1.4, 0.5), LEDGE); roof(t, [(a, c), (b, c), (b, d), (a, d)], 69.4, ROOF)
    for u in (a, b):                                                                # (a small turret on each corner)
        for v in (c, d): block(t, 'stone', u, v, 1.5, 1.5, 1.35, 1.35, 69.4, 71.6, WALL, cut=0.35, topcol=LEDGE); t.lathe('stone', u, v, [(0.86, 71.6), (0.9, 71.9), (0.62, 72.1), (0.55, 72.7), (0.62, 73.0), (0.2, 73.5), (0.0, 74.3)], LEDGE, 8, cap=False)
    a, b, c, d = -4.35, 5.76, 5.07, -5.1; O = Outline(t, [(a, c, 'c'), (b, c, 'c'), (b, d, 'c'), (a, d, 'c')], [[3.35, 6.75], [3.4, 6.8], [3.35, 6.75], [3.4, 6.8]], 0.7, 0.75); O.piers('stone', [69.4, 76.5, 83.0], sway)
    for i in range(4):
        for j in range(3):
            B = O.bay(i, j); s = (B.s1 - B.s0) - 0.5; H = [B.strip(0, s, [(75.2, 79.6)], 0, 0, WALL, 'stone', 0.7, None, 0.1, rnd=None, cross=False, glass=(0x4a4542,))]; B.fill('stone', H, 69.4, 83.0, WALL)
            m = (B.s0 + B.s1) / 2; B.box('stone', m - 0.62, m + 0.62, 0, 0.07, 80.5, 81.7, SPAN, None, 'b'); B.box('stone', m - 0.7, m + 0.7, 0, 0.12, 74.4, 74.8, LEDGE, None, '')
    O.mould(st(70.6, 0.8, 0.22), LEDGE); O.mould(st(82.3, 1.5, 0.55), LEDGE); roof(t, [(a, c), (b, c), (b, d), (a, d)], 83.5, ROOF); m = 0.7
    for u in (a + 0.05, b - 0.05):
        for v in (c - 0.05, d + 0.05): urn(u, v, 83.6, 0.42, 2.3)
    # the block with its four small gables, each a niche, and the drum over it
    block(t, 'stone', m, 0, 8.6, 8.6, 7.9, 7.9, 83.5, 86.4, WALL, cut=1.1, topcol=LEDGE); block(t, 'stone', m, 0, 6.9, 6.9, 6.3, 6.3, 86.4, 90.2, WALL, cut=1.0, topcol=LEDGE)
    sq = lambda h, e: [(m - h, h - e), (m - h + e, h), (m + h - e, h), (m + h, h - e), (m + h, -h + e), (m + h - e, -h), (m - h + e, -h), (m - h, -h + e)]
    t.mould(sq(3.92, 1.1), [(0, 86.0), (0.28, 86.3), (0.28, 86.6), (0, 86.7)], LEDGE, True, 'stone'); t.mould(sq(3.12, 1.0), [(0, 89.7), (0.3, 90.1), (0.3, 90.4), (0, 90.6)], LEDGE, True, 'stone')
    for g in range(4):
        w = t.turn((m, 0), 90 * g); w.box('stone', -1.25, 1.25, 3.0, 3.75, 86.4, 89.0, WALL, 'b'); w.face('stone', [(-1.45, 3.85, 89.0), (1.45, 3.85, 89.0), (0, 3.85, 89.9)], LEDGE, (0, 1, 0)); w.face('stone', [(-1.45, 3.85, 89.0), (0, 3.85, 89.9), (0, 2.9, 89.9), (-1.45, 2.9, 89.0)], LEDGE, (-0.6, 0, 1)); w.face('stone', [(1.45, 3.85, 89.0), (0, 3.85, 89.9), (0, 2.9, 89.9), (1.45, 2.9, 89.0)], LEDGE, (0.6, 0, 1))
        w.face('stone', [(-1.45, 3.75, 89.0), (1.45, 3.75, 89.0), (1.45, 3.85, 89.0), (-1.45, 3.85, 89.0)], dim(LEDGE, 0.8), (0, 0, -1)); w.box('glass', -0.5, 0.5, 3.75, 3.78, 86.9, 88.6, 0x4a4542, 'b')
    t.lathe('stone', m, 0, [(2.75, 90.3), (2.75, 90.9), (2.5, 91.0), (2.35, 91.4), (2.3, 94.6), (2.7, 95.1), (2.75, 95.6)], WALL, 16, cap=False)
    for i in range(8):
        a_ = math.pi * (i + 0.5) / 4; ca, sa = math.cos(a_), math.sin(a_); t.k.box('stone', *(lambda p: (p[0] - 0.22, p[0] + 0.22, p[1] - 0.22, p[1] + 0.22))(t.P(m + ca * 2.42, sa * 2.42)), 91.2, 94.8, LEDGE, 'bt')
    MAST = 0x8f8a86; t.lathe('concrete', m, 0, [(3.05, 95.5), (3.05, 95.8), (2.5, 96.3), (1.75, 97.4), (1.15, 98.7), (0.78, 100.2), (0.62, 102.0), (0.5, 106.0), (0.4, 110.2), (0.12, 110.9), (0.0, 111.5)], MAST, 12); q.lathe('concrete', m, 0, [(0.8, 101.6), (0.8, 101.9), (0.66, 102.0)], dim(MAST, 1.1), 10); ball(t, m, 0, 111.2, 0.2, 0xff8d7a, n=6)


# ---------------------------------------------------------------- the porch: four steep piers, three doors in their shade, a window over each
def porch():
    a, b, v = -5.7, 7.1, 13.55; N = (-5.35, -1.25, 2.72, 6.75); Y = [6.6, 11, 16.2]
    for u in N:                                                                     # (the piers: a sharp nose out to the street)
        P = [(u - 0.95, v - 1.6), (u - 0.95, v + 0.05), (u - 0.62, v + 0.05), (u - 0.62, v + 0.45), (u, v + 1.12), (u + 0.62, v + 0.45), (u + 0.62, v + 0.05), (u + 0.95, v + 0.05), (u + 0.95, v - 1.6)]
        for p, g in zip(P, P[1:]):
            for y0, y1 in zip(Y, Y[1:]): t.face('stone', [(*p, y0), (*g, y0), (*g, y1), (*p, y1)], dim(WALL, 0.98), (-(g[1] - p[1]), g[0] - p[0], 0))
    for u0, u1 in zip(N, N[1:]):
        x0, x1 = u0 + 0.95, u1 - 0.95; m = (x0 + x1) / 2; B = Bay(t, lambda s, e: (s, v - 0.35 + e), (1, 0), (0, 1), x0, x1)
        H = B.strip(0, 1.8, [(12.8, 15.7)], 0, 0, WALL, 'stone', 0.34, rnd=rnd); B.fill('stone', [H], 10.7, 16.2, WALL); B.level('stone', x0, x1, -1.6, 0, 10.7, dim(WALL, 0.8), -1)
        D = Bay(t, lambda s, e: (s, v - 1.75 + e), (1, 0), (0, 1), x0, x1); D.quad('glass', x0, x1, 0, 6.6, 10.7, 0x5a5f66)      # (glass over the leaves, dark oak round it)
        for s, w in ((x0 + 0.07, 0.14), (x1 - 0.07, 0.14), (m, 0.16)): D.box('wood', s - w / 2, s + w / 2, 0, 0.14, 6.6, 10.7, DOOR, None, 'tb')
        D.box('wood', x0, x1, 0, 0.16, 9.3, 9.6, DOOR, None, 'lr')
        for g in (-1, 1):
            c = m + g * (x1 - x0) / 4; D.box('wood', c - 0.42, c + 0.42, 0, 0.1, 6.6, 7.5, DOOR, None, 'b'); D.box('wood', c - 0.42, c + 0.42, 0, 0.1, 9.0, 9.3, DOOR, None, 't')
            for s in (-0.38, 0.38): D.box('wood', c + s - 0.06, c + s + 0.06, 0, 0.1, 7.5, 9.0, DOOR, None, 'tb')
            D.box('metal', m + g * 0.17, m + g * 0.23, 0.14, 0.22, 7.6, 8.3, 0xd9b45a, q)
    zz = [(a - 0.62, FR - 0.2), (a - 0.62, v + 0.55)]                                 # (its parapet's line, out over each pier)
    for i, u in enumerate(N):
        zz.append((u, v + 1.25))
        if i < 3: zz += [(u + 1.15, v + 0.6), (N[i + 1] - 1.15, v + 0.6)]
    zz += [(b + 0.62, v + 0.55), (b + 0.62, FR - 0.2)]
    t.mould(zz, [(-0.55, 16.1), (0.0, 16.15), (0.05, 16.5), (0.26, 16.75), (0.26, 17.0), (0.05, 17.15), (0.05, 18.5), (0.2, 18.62), (0.2, 18.9), (-0.5, 18.95), (-0.5, 18.3)], LEDGE, False, 'stone'); flat(t, zz, 18.4, ROOF, 'concrete')
    t.face('stone', [(a - 0.5, FR - 0.2, 16.15), (b + 0.5, FR - 0.2, 16.15), (b + 0.5, v + 0.55, 16.15), (a - 0.5, v + 0.55, 16.15)], dim(WALL, 0.75), (0, 0, -1))
    t.face('slabs', [(a - 0.6, FR - 0.3, 6.62), (b + 0.6, FR - 0.3, 6.62), (b + 0.6, 17.2, 6.62), (a - 0.6, 17.2, 6.62)], GRAN, (0, 0, 1))
    for u in (-6.35, 7.8): t.box('granite', u - 0.6, u + 0.6, FR, 17.2, 3.4, 6.62, PLIN, 'b')
    q.tube('paint', [(-6.45, v + 0.3, 9.0), (-7.1, v + 1.7, 11.3)], 0.04, 0xe9e4da, 5)                             # (the flag by the door)
    for i, c in enumerate((0x9d3f46, 0xf2eee6, 0x9d3f46)): h0, h1 = (0, 0.4, 0.6, 1.0)[i], (0, 0.4, 0.6, 1.0)[i + 1]; L = lambda s, h: (-6.62 - 0.4 * s, v + 0.68 + 0.85 * s, 9.6 + 1.38 * s - h * 1.0 - 0.0); [q.face('sheet', [L(0, h0), L(1, h0), L(1, h1), L(0, h1)], c, (g, 0.4 * g, 0)) for g in (1, -1)]
    # the way up to it: two flights, granite blocks and a lamp of round glasses to each side
    steps(S, k, W(-5.7, 17.2), W(7.2, 17.2), 3.0, 5.15, 6.62, GRAN); t.face('slabs', [(-9.6, 20.2, 5.15), (11.2, 20.2, 5.15), (11.2, 23.0, 5.15), (-9.6, 23.0, 5.15)], GRAN, (0, 0, 1)); steps(S, k, W(-9.6, 23.0), W(11.2, 23.0), 2.2, 3.75, 5.15, GRAN)
    S.slab([W(-6.3, FR - 0.1), W(7.7, FR - 0.1), W(7.7, 15.9), W(-6.3, 15.9)], 6.62); S.slab([W(-9.6, 17.2), W(-5.7, 17.2), W(-5.7, 20.2), W(-9.6, 20.2)], 5.15); S.slab([W(7.2, 17.2), W(11.2, 17.2), W(11.2, 20.2), W(7.2, 20.2)], 5.15); S.slab([W(-9.6, 20.6), W(11.2, 20.6), W(11.2, 21.7), W(-9.6, 21.7)], 5.15)
    for u0, u1, v0, v1, y in ((-9.6, -5.7, 14.0, 20.2, 6.4), (7.2, 11.2, 14.0, 20.2, 6.4), (-11.6, -9.6, 14.0, 25.2, 5.3), (11.2, 13.2, 14.0, 25.2, 5.3)):
        t.box('granite', u0, u1, v0, v1, 3.2, y, PLIN); t.box('stone', u0 - 0.06, u1 + 0.06, v0, v1 + 0.06, y, y + 0.22, GRAN, 'n'); p, g = W((u0 + u1) / 2, (v0 + v1) / 2), y + 0.2
        S.solid(*p, 128.8, (u1 - u0) / 2, (v1 - v0) / 2, g)
    for u in (-7.6, 9.2): t.box('granite', u - 0.7, u + 0.7, 18.2, 19.6, 6.6, 7.6, PLIN); lampstand(t, u, 18.9, 7.6, 5.2, globes=5, r=0.3)
    for u in (-5.0, -1.25, 2.72, 6.5): S.post(*W(u, v + 0.3), 0.62, 16)
    S.free(*W(0.7, 14.2), 128.8, 6.9, 1.9); S.solid(*W(0.7, 11.5), 128.8, 7.0, 0.45, 16)       # (the map's field reaches over the porch's floor: cleared as far as its doors)


# ---------------------------------------------------------------- the wings, the links, the hall behind
def wing(u0, u1, v0, v1, bays, mid=None):
    L, D = u1 - u0, v1 - v0; n, m = bays; P = [L * (i + 0.5 - 0.5) / n for i in range(1, n)]; Q = [D * i / m for i in range(1, m)]; O = Outline(t, [(u0, v1, 'c'), (u1, v1, 'c'), (u1, v0, 'c'), (u0, v0, 'c')], [P, Q, P, Q], 0.8, 0.5); O.piers('stone', [6.9, 12, 17, 22.2], sway)
    for i in range(4):
        for j in range(len(O.sides[i][4])):
            bay(O.bay(i, j), LOW, 6.9, 22.2, 1.75)
    O.mould([(0.12, 3.2), (0.12, 6.7), (0.0, 6.95)], PLIN, 'granite'); O.mould([(0, 21.3), (0.12, 21.4), (0.12, 21.75), (0.42, 22.1), (0.42, 22.6), (0.22, 22.75), (0.22, 23.45), (0.32, 23.6), (0.32, 23.85), (-0.3, 23.9)], LEDGE); flat(t, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 23.4, ROOF, 'concrete')
    if mid:                                                                          # (the raised bay on its end)
        g, uu = mid; vm = (v0 + v1) / 2; w = t.turn((uu, vm), -90 if g > 0 else 90); F = 0.95
        w.box('stone', -3.4, 3.4, -3.0, F, 22.2, 26.2, WALL, 'bs'); w.box('stone', -3.4, 3.4, 0.2, F, 6.9, 22.2, WALL, 'bst'); w.box('granite', -3.5, 3.5, 0.2, F + 0.12, 3.2, 6.9, PLIN); w.mould([(-3.4, F), (3.4, F), (3.4, -3.0), (-3.4, -3.0)], [(0, 25.6), (0.3, 26.0), (0.3, 26.6), (-0.3, 26.7)], LEDGE, True, 'stone')
        B = Bay(w, lambda s, e: (s, F + e), (1, 0), (0, 1), -3.4, 3.4); H = [B.strip(0, 1.9, LOW, 0, 0, WALL, 'stone', 0.34, SPAN, 0.14, rnd=rnd, relief=panel)]; B.fill('stone', H, 6.9, 25.6, WALL, (12, 17, 22)); B.box('stone', -1.3, 1.3, 0, 0.08, 22.7, 24.7, SPAN, None, 'b')


def links():
    for u0, u1 in ((-16.6, -13.2), (14.7, 18.4)):
        B = Bay(t, lambda s, e: (s, 10.9 + e), (1, 0), (0, 1), u0, u1); bay(B, LOW, 6.9, 21.2, 1.6); B.box('granite', u0, u1, 0, 0.1, 3.2, 6.9, PLIN, None, 'lrb'); B.box('stone', u0, u1, -0.2, 0.3, 21.0, 21.9, LEDGE, None, 'lr')
        G = Bay(t, lambda s, e: (-s, -4.2 - e), (-1, 0), (0, -1), -u1, -u0); bay(G, LOW, 6.9, 21.2, 1.6); G.box('granite', -u1, -u0, 0, 0.1, 3.2, 6.9, PLIN, None, 'lrb'); G.box('stone', -u1, -u0, -0.2, 0.3, 21.0, 21.9, LEDGE, None, 'lr'); t.face('concrete', [(u0, 11, 21.6), (u1, 11, 21.6), (u1, -4.3, 21.6), (u0, -4.3, 21.6)], ROOF, (0, 0, 1))


def hall():
    u0, u1, v0, v1 = -13.3, 15.9, -61.3, -12.3; O = Outline(t, [(u1, v1, 'n'), (u1, v0, 'c'), (u0, v0, 'c'), (u0, v1, 'n')], [[7 * i for i in range(1, 7)], [4.87 * i for i in range(1, 6)], [7 * i for i in range(1, 7)]], 0.8, 0.5, closed=False); O.piers('stone', [5.2, 12, 18.6], sway)
    for i in range(3):
        for j in range(len(O.sides[i][4])): B = O.bay(i, j); w = B.s1 - B.s0; bay(B, [(6.6, 9.0), (10.8, 16.6)], 5.2, 18.6, min(3.0, w - 0.6))
    O.mould([(0.12, 3.2), (0.12, 5.0), (0, 5.2)], PLIN, 'granite'); O.mould([(0, 18.0), (0.15, 18.2), (0.4, 18.7), (0.4, 19.2), (0.25, 19.3), (0.25, 19.9), (-0.3, 19.95)], LEDGE); flat(t, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 19.5, ROOF, 'concrete')
    t.box('stone', -9.5, 12.1, -56, -15, 19.5, 22.6, WALL, 'b'); t.mould([(-9.5, -15), (12.1, -15), (12.1, -56), (-9.5, -56)], [(0, 22.2), (0.35, 22.5), (0.35, 22.9), (-0.3, 23.0)], LEDGE, True, 'stone'); flat(t, [(-9.5, -56), (12.1, -56), (12.1, -15), (-9.5, -15)], 22.75, ROOF, 'concrete')


tower(); crown(); porch(); wing(-40.5, -16.35, -4.6, 14.15, (6, 4), (-1, -40.5)); wing(18.2, 42.1, -5.5, 14.15, (6, 5), (1, 42.1)); links(); hall()
S.house(306, 1419, 932, hide=True, r=70)
k.shade(2.6, 30, 0.72, ground=3.9); f.shade(0.8, 14, 0.5, others=[k])
S.save(dict(main=k, fine=f))
