"""The science centre AHHAA (Sadama 1), open to drive through (halls.py): in under the canopy by the rocket, from the plaza, past the café,
from the car park or from the yard, and round under the two silver domes among the exhibits. The outline is the map's, the roofs and the domes
measured on the Land Board's laser flight, the looks from its slanted air photos and street photographs; none of them is in the repository.
u: from the car park's corner along the promenade towards the plaza; v: into the house.
Run: /tmp/bv/bin/python tools/tartu/blender/ahhaa.py"""
from real import *

PANEL, DOT, WHITEP, SILVER, FRAME, RED, ORANGE, BRICK = 0xb4b8bb, 0xe9ebec, 0xe9eaea, 0xb9c0c8, 0xc9d2cf, 0xd2503f, 0xe8692c, 0xc48f7c
OUT = [(70.7, 54.6), (42.8, 61.1), (12.0, 60.7), (11.9, 50.8), (0.6, 45.8), (-1.2, 48.8), (-21.0, 38.9), (-4.8, 5.4), (0, 0), (58.7, 0), (59.1, 8.4), (69.5, 50.0)]
F, R = 1.25, 8.8; begin('ahhaa', (2148.9, 3260.2), (2107.2, 3218.9), OUT, F, 5.3, 4.9, R)
prom, main, plaza, corner, strip_, yard, bay1, bay2, bay3, back, cars, cafe_ = (front(*p) for p in ((30, 0), (58.9, 4), (64, 28), (70, 52), (57, 57.8), (27, 60.9), (12, 56), (6, 48), (-0.3, 47), (-11, 44), (-13, 22), (-2.4, 2.7)))
LOW = [(69.5, 50.0), (70.7, 54.6), (42.8, 61.1), (41.7, 56.5)]; HIGH = Polygon(OUT).difference(Polygon(LOW).buffer(0.01)).buffer(0)
roof(HIGH, R, col=0xeeefef, wallcol=0xe4e5e6, step=7); roof(LOW, 4.95, col=0xeeefef, edge=False)
D1, D2, T2, N2 = (33.4, 29.6), (15.7, 22.7), (-0.42, 0.907), (-0.907, -0.42)       # (the round dome; the half one: its middle, the way of its cut, the side it lies on)
for name, at, w, far, h in (('the canopy', (58.9, 4.2), 6.4, 4.0, 4.9), ('the plaza', (64.5, 30), 6.8, 5.6, 4.9), ('the promenade', (12, 0), 6.4, 6.0, 4.9), ('the yard', (27, 60.9), 7.0, 3.0, 4.6), ('the car park', (-12.9, 22.1), 7.0, 7.0, 4.6)): door(name, at, w, far, h)
arc = lambda c, r, a0, a1, n: [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
A2 = math.atan2(-T2[1], -T2[0]); rD, rH = 13.6, 13.8; HOLE1, HOLE2 = arc(D1, rD, 0, 2 * math.pi, 28)[:-1], arc(D2, rH, A2, A2 - math.pi, 16)

# ---------------------------------------------------------------- the halls
k = kit('in'); TILE = lambda i, j: (0xdcd8d1, 0xd6d2cb, 0xe0dcd5)[(i * 2 + j) % 3]          # (pale terrazzo in big slabs)
hall(H.poly, 'lit concrete', TILE, 0xeceae6, 3.0, csize=2.3); H.holes += [Polygon(HOLE1), Polygon(HOLE2)]; H.dig.append((H.poly.buffer(-2.9, join_style=2), F - 0.3))
Shop([(49.5, 9.6), (59.2, 9.6), (62.7, 23.4), (49.5, 23.4)], 'toys', 'AHHAA POOD', ORANGE, looks=('shop', '', 'shop', 'shop'), floor=0xd9b58c, size=0.5)
Shop([(49.5, 37.4), (66.2, 37.4), (69.3, 49.7), (49.5, 54.0)], 'dark', '', DARK, looks=('posters', '', '', ''))
Shop([(33.0, 48.6), (45.2, 48.6), (45.2, 60.4), (33.0, 60.6)], 'desk', 'LABOR', 0x4f8f8a, looks=('shop', 'plain', 'wall', 'plain'), floor=0xcfd8d6)
Shop([(12.4, 60.3), (12.4, 51.4), (21.0, 51.4), (21.0, 60.4)], 'lockers', '', 0x7fa3c4, looks=('', 'plain', 'plain', 'wall'))
Shop([(-14.9, 26.3), (2.6, 34.8), (-1.2, 48.4), (-20.6, 38.8)], 'dark', '', DARK, looks=('posters', 'wood', '', ''))
Shop([(7.4, 0.35), (7.4, 11.4), (-7.4, 11.4), (-2.3, 3.0)], 'cafe', 'CAFÉ NEWTON', 0x5b4a6e, looks=('shop', 'shop', '', ''), size=0.5, gate=6.5)
Shop([(20.6, 11.6), (38.4, 11.6), (38.4, 0.4), (20.6, 0.4)], 'dark', '', DARK, looks=('', '', '', ''))
lab = Line((33.0, 48.6), (45.2, 48.6), (0, -1)); cloak = Line((21, 51.4), (21, 60.4), (1, 0)); board(k, cloak, 4.5, 3.9, 'RIIDEHOID', 0.42, 0x34415c, 0xffe6c0, 0.03)
th = Line((49.5, 37.4), (66.2, 37.4), (0, -1)); board(k, th, 8.4, 4.35, 'TEADUSTEATER', 0.5, 0xb8463a, 0xffe6c0, 0.03)
sp = Line((-14.9, 26.3), (2.6, 34.8), (0.43, -0.9)); board(k, sp, sp.L / 2, 4.35, 'MAAILM VEES', 0.5, 0x2f5f86, 0xd9f2ff, 0.03)
# the planetarium's wall: the night with a ringed planet
pw = Line((20.6, 11.62), (38.4, 11.62), (0, 1)); night = lambda u, v, y: mixed(0x4a4668, 0x23263f, max(0, min(1, (y - F) / 3.6)))
inner(k, pw, 0, pw.L, F, H.ceil, 'lit render', night, 1.5); both(pw.a, pw.b, pw.n, H.ceil)
def disc(k, l, s, y, r, col, o=0.04, n=8, part='paint', lit=False, sq=1.0, a0=0.4):
    P = [l.P(s + r * math.cos(a0 + 2 * math.pi * i / n), o, y + r * sq * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
    for i in range(1, n - 1, 2): k.face(part, [P[0], P[i], P[i + 1]] + ([P[i + 2]] if i + 2 < n else []), col, l.N, lit)
disc(k, pw, 12.6, F + 2.1, 1.35, 0xf0c08c, 0.05, 20, 'lamp', True)
for i in range(24):
    a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24; f = lambda t, r: pw.P(12.6 + r * math.cos(t) * 0.96 + r * 0.16 * math.sin(t), 0.07 if math.sin(t) < 0 else 0.045, F + 2.1 + r * (0.3 * math.sin(t) + 0.26 * math.cos(t)))
    k.face('lamp', [f(a, 1.7), f(b, 1.7), f(b, 2.4), f(a, 2.4)], 0xe58fa0 if i % 2 else 0xf0b7a4, pw.N, True)
for i in range(46): s, y = 0.4 + 17 * rnd.random(), F + 0.4 + 3.5 * rnd.random(); disc(k, pw, s, y, 0.03 + 0.05 * rnd.random() ** 3, 0xfff6e2, 0.055, 4, 'lamp', True) if math.hypot(s - 12.6, (y - F - 2.1) * 1.4) > 2.6 else None
for a, b, n in (((38.42, 11.6), (38.42, 0.4), (1, 0)), ((20.58, 11.6), (20.58, 0.4), (-1, 0))): l = Line(a, b, n); inner(k, l, 0, l.L, F, H.ceil, 'lit render', night, 1.5); both(a, b, n, H.ceil)
letters(k, pw, 5.2, F + 2.0, 'PLANETAARIUM', 0.62, 0xfff0d8, 0.05, 'lamp', 0, BOLD, True)

# ---------------------------------------------------------------- the domes, from inside and out
def shell_(k, part, c, r, y0, h, col, n, m, inside, a0=0.0, a1=2 * math.pi, o=0.0):
    """A dome over a circle (or an arc of it): r wide at y0, h high; from outside or inside."""
    q = lambda i, j: (lambda a, t: (c[0] + r * math.cos(t) * math.cos(a), c[1] + r * math.cos(t) * math.sin(a), y0 + h * math.sin(t)))(a0 + (a1 - a0) * i / n, math.pi / 2 * j / m)
    for i in range(n):
        for j in range(m):
            P = [q(i, j), q(i + 1, j), q(i + 1, j + 1)] + ([q(i, j + 1)] if j < m - 1 else []); d = (sum(p[0] for p in P) / len(P) - c[0], sum(p[1] for p in P) / len(P) - c[1], (sum(p[2] for p in P) / len(P) - y0) * (r / h) ** 2)
            k.face(part, P, col(i, j) if callable(col) else col, tuple(-e for e in d) if inside else d)
def drum(k, part, P, y0, y1, col, inside=True, close=True, c=None):
    for a, b in zip(P, P[1:] + ([P[0]] if close else [])): l = Line(a, b, ((c[0] - a[0], c[1] - a[1]) if inside else (a[0] - c[0], a[1] - c[1]))); l.sheet(k, part, 0, l.L, y0, y1, col)
s = kit('shell'); metal = lambda i, j: dim(SILVER, (0.93 if i % 2 else 1.05) * (0.94 + 0.02 * j))
shell_(s, 'paint', D1, 15.7, 8.7, 9.2, metal, 56, 7, False); shell_(s, 'paint', D2, 16.5, 8.7, 9.0, metal, 30, 7, False, A2, A2 - math.pi)
s.lathe('metal', *D1, [(2.7, 17.4), (2.9, 18.1), (2.9, 18.35), (1.0, 18.4), (1.0, 18.2), (0, 18.2)], 0xaab0b6, 20, cap=False)
cut = Line((D2[0] + T2[0] * 16.5, D2[1] + T2[1] * 16.5), (D2[0] - T2[0] * 16.5, D2[1] - T2[1] * 16.5), (0.907, 0.42))
for i in range(18):                                                      # (the half dome's upright cut, plates between ribs)
    a, b = -math.pi / 2 + math.pi * i / 18, -math.pi / 2 + math.pi * (i + 1) / 18; f = lambda t: (16.5 + 16.45 * math.sin(t), 8.7 + 8.95 * math.cos(t))
    (s0, y0), (s1, y1) = f(a), f(b); s.face('metal', [cut.P(s0, 0, 8.7), cut.P(s1, 0, 8.7), cut.P(s1, 0, y1), cut.P(s0, 0, y0)], dim(0xb9bfc6, 0.96 + 0.08 * (i % 2)), cut.N)
    s.face('metal', [cut.P(s0, 0.28, y0 + 0.05), cut.P(s1, 0.28, y1 + 0.05), cut.P(s1, -0.3, y1 + 0.05), cut.P(s0, -0.3, y0 + 0.05)], 0xc9ced4, (0, 0, 1)); s.face('metal', [cut.P(s0, 0.28, max(8.7, y0 - 0.3)), cut.P(s1, 0.28, max(8.7, y1 - 0.3)), cut.P(s1, 0.28, y1 + 0.05), cut.P(s0, 0.28, y0 + 0.05)], 0xc9ced4, cut.N)
for a in (-0.9, 0.9):                                                    # (the mast between the domes)
    for b in (0.7, 2.3): s.bar('paint', cut.P(16.5 + a, b, 8.8), cut.P(16.5 + a, b, 19.4), 0.11, 0.11, 0x7f868d, 'az')
for i in range(5):
    y = 9.6 + 2.2 * i
    for p, q in (((-0.9, 0.7), (0.9, 0.7)), ((0.9, 0.7), (0.9, 2.3)), ((0.9, 2.3), (-0.9, 2.3)), ((-0.9, 2.3), (-0.9, 0.7))): s.bar('paint', cut.P(16.5 + p[0], p[1], y), cut.P(16.5 + q[0], q[1], y + 1.1 * (i % 2)), 0.07, 0.07, 0x7f868d, 'az')
for c, r, P in ((D1, 15.6, arc(D1, 15.6, 0, 2 * math.pi, 16)), (D2, 16.4, arc(D2, 16.4, A2, A2 - math.pi, 9) + [cut.p(0)])):
    for a, b in zip(P, P[1:]): both(a, b, ((a[0] + b[0]) / 2 - c[0] + 0.01, (a[1] + b[1]) / 2 - c[1]), 15.5, R + 0.3)
# Inside, after a photograph of the big hall: white perforated shells on ribs of glued timber, and round the big one a gallery behind a smooth grey
# parapet, show cases standing in the light along its back wall.
GREYP, GLULAM, GAL = 0xbdbec0, 0xcf9f63, 6.75
def ribs_(c, r, y0, h, n, a0=0.0, a1=2 * math.pi, m=7):
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n; f = lambda t, o: (c[0] + (r - o) * math.cos(t) * math.cos(a), c[1] + (r - o) * math.cos(t) * math.sin(a), y0 + (h - o) * math.sin(t)); w = (-math.sin(a) * 0.11, math.cos(a) * 0.11)
        for j in range(m):
            t, u = 1.42 * j / m, 1.42 * (j + 1) / m; A, B, C, D = f(t, 0.02), f(u, 0.02), f(u, 0.46), f(t, 0.46); sh = lambda P, e: [(q[0] + w[0] * e, q[1] + w[1] * e, q[2]) for q in P]
            for e in (1, -1): k.face('lit wood', sh((A, B, C, D), e), GLULAM, (w[0] * e, w[1] * e, 0))
            k.face('lit wood', [*sh((D, C), 1), *sh((C, D), -1)], GLULAM, (c[0] - D[0], c[1] - D[1], -0.4))
drum(k, 'lit render', HOLE1, H.ceil, GAL, GREYP, c=D1); BACK = arc(D1, 15.45, 0, 2 * math.pi, 28)[:-1]; RIM = arc(D1, rD + 0.05, 0, 2 * math.pi, 28)[:-1]
for i in range(28):
    a, b, c, d = RIM[i], RIM[(i + 1) % 28], BACK[(i + 1) % 28], BACK[i]; k.face('lit slabs', [(*a, 5.75), (*b, 5.75), (*c, 5.75), (*d, 5.75)], 0xc4c0ba, (0, 0, 1)); k.face('lit render', [(*a, 8.6), (*b, 8.6), (*c, 8.6), (*d, 8.6)], WHITE, (0, 0, -1))
    l = Line(d, c, (D1[0] - d[0], D1[1] - d[1])); l.sheet(k, 'lit render', 0, l.L, 5.75, 8.6, 0xe9e6e0); q = Line(a, b, (D1[0] - a[0], D1[1] - a[1])); q.block(k, 'lit render', 0, q.L, -0.2, 0.06, GAL, GAL + 0.08, 0x9fa1a4, 'az'); q.block(k, 'lit render', 0, q.L, -0.1, 0.0, 8.5, 9.3, 0xf1efeb, 'iz')
    if i % 4 != 3: l.block(k, 'lit paint', 0.35, l.L - 0.35, 0.05, 0.5, 5.75, 8.0, 0x2b2b30, 'b'); l.sheet(k, 'lamp', 0.45, l.L - 0.45, 6.0, 7.85, lambda u, v, y: mixed(0xb89a72, 0xf6e2bc, (y - 6) / 1.85), 0.51, True); goodswall_ = [l.block(k, 'lit render', x, x + 0.3, 0.51, 0.56, y, y + 0.28, rnd.choice(CLOTH), 'ib') for y in (6.35, 6.95, 7.45) for x in (0.7, 1.4, 2.1)]
    H.lamps.append((*l.p(l.L / 2, 1.0), 8.3, 1.6))
PALE_ = lambda i, j: dim(0xf0eeea, 0.975 if (i + j) % 2 else 1.02)
shell_(k, 'lit render', D1, rD, 9.3, 8.0, PALE_, 28, 7, True); ribs_(D1, rD, 9.3, 8.0, 14)
drum(k, 'lit render', HOLE2, H.ceil, 9.3, 0xeceae6, c=D2, close=False); shell_(k, 'lit render', D2, rH, 9.3, 7.6, PALE_, 16, 7, True, A2, A2 - math.pi); ribs_(D2, rH, 9.3, 7.6, 8, A2, A2 - math.pi)
ci = Line(HOLE2[0], HOLE2[-1], N2)
for i in range(16):                                                      # (inside, the cut is a wall of tall panes: the evening in them)
    a, b = -math.pi / 2 + math.pi * i / 16, -math.pi / 2 + math.pi * (i + 1) / 16; f = lambda t: (rH + rH * math.sin(t), 9.3 + 7.6 * math.cos(t)); (s0, y0), (s1, y1) = f(a), f(b)
    k.face('lit render', [ci.P(s0, 0, H.ceil), ci.P(s1, 0, H.ceil), ci.P(s1, 0, 9.3), ci.P(s0, 0, 9.3)], 0xeceae6, ci.N); k.face('lamp', [ci.P(s0, 0, 9.3), ci.P(s1, 0, 9.3), ci.P(s1, 0, y1), ci.P(s0, 0, y0)], mixed(0xf0b7a4, 0xb9a6da, i / 15), ci.N, True); ci.block(k, 'lit render', s0 - 0.06, s0 + 0.06, 0, 0.12, 9.3, max(9.32, y0), 0x4a4c60, 'ib') if i else None
for i in range(28): a = 2 * math.pi * (i + 0.5) / 28; H.lamps.append((D1[0] + 12.9 * math.cos(a), D1[1] + 12.9 * math.sin(a), 9.2, 5.5)); H.lamps.append((D1[0] + 13.0 * math.cos(a), D1[1] + 13.0 * math.sin(a), 5.2, 2.6))
for i in range(12): a = A2 - math.pi * (i + 0.5) / 12; H.lamps.append((D2[0] + 12.9 * math.cos(a), D2[1] + 12.9 * math.sin(a), 9.2, 7.0)); H.lamps.append((D2[0] + 13.0 * math.cos(a), D2[1] + 13.0 * math.sin(a), 5.2, 3.0))
for P, c, cl in ((HOLE1, D1, True), (HOLE2, D2, False)):                   # (a line of light round each opening)
    for a, b in zip(P, P[1:] + ([P[0]] if cl else [])): l = Line(a, b, (c[0] - a[0], c[1] - a[1])); l.block(k, 'lit render', 0, l.L, 0, 0.05, 5.3, 5.36, 0x8f9194, 'iaz')
for i in range(8): a = math.radians(12 + 45 * i); column(k, D1[0] + 14.6 * math.cos(a), D1[1] + 14.6 * math.sin(a), 0.32, 0xe9e4da)
for i in (1, 3, 5): a = A2 - math.pi * i / 6; column(k, D2[0] + 14.7 * math.cos(a), D2[1] + 14.7 * math.sin(a), 0.32, 0xe9e4da)

# ---------------------------------------------------------------- the exhibits
def ball(k, u, v, y, r, col, n=14, m=8, part='lit render', lit=False):
    """A ball; col: a colour or f(turn, height) of 0 to 1."""
    q = lambda i, j: (lambda a, t: (u + r * math.sin(t) * math.cos(a), v + r * math.sin(t) * math.sin(a), y - r * math.cos(t)))(2 * math.pi * i / n, math.pi * j / m)
    for i in range(n):
        for j in range(m):
            P = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]; P = P[1:] if j == 0 else P[:3] if j == m - 1 else P; M = [sum(p[e] for p in P) / len(P) for e in range(3)]
            k.face(part, P, col(i / n, (j + 0.5) / m) if callable(col) else col, (M[0] - u, M[1] - v, M[2] - y), lit)
def hung(k, u, v, y, r, *a, **o): ball(k, u, v, y, r, *a, **o); k.bar('lit render', (u, v, y + r), (u, v, 9.3 + 8.0 * math.sqrt(max(0, 1 - ((u - D1[0]) ** 2 + (v - D1[1]) ** 2) / rD ** 2))), 0.03, 0.03, 0x8a8894, 'az')
def bands(*c): return lambda t, h: c[min(len(c) - 1, int(h * len(c)))]
def earth(t, h): a = math.sin(t * 12.5 + h * 5) + math.sin(t * 25 - h * 9) * 0.6 + math.sin(h * 14) * 0.5; return 0xf4f2ee if h < 0.1 or h > 0.92 else 0x7fae7e if a > 0.55 else 0xd9c08e if a > 0.4 else 0x4f8fbd
e0 = D1
def spiky(u, v, y, r):
    """The silver ball of reflector cones that hangs under the dome."""
    n = 150
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z); d = (q * math.cos(a), q * math.sin(a), z); e = (-math.sin(a), math.cos(a), 0.0); g = (d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]); w = 0.2
        A = tuple(c + x * r * 0.55 for c, x in zip((u, v, y), d)); P = [tuple(c + x * r + m * w * math.cos(t) + o * w * math.sin(t) for c, x, m, o in zip((u, v, y), d, e, g)) for t in (0, 2.094, 4.189)]
        for j in range(3): B, C = P[j], P[(j + 1) % 3]; N = [((B[m] + C[m]) / 2 - (A[m] + d[m] * r * 0.45)) for m in range(3)]; k.face('lit metal', [A, B, C], dim(0xc6c9ce, (0.75, 1.0, 1.25)[j]), N)
        k.face('lit metal', P, dim(0x8f9298, 0.8 + 0.5 * rnd.random()), d)
    k.bar('lit render', (u, v, y + r * 0.7), (u, v, 17.2), 0.03, 0.03, 0x8a8894, 'az')
spiky(34.6, 30.6, 12.2, 1.9); H.lamps += [(33.4, 29.6, 9.6, 60.0), (33.4, 29.6, 14.8, 22.0)]
def truss(c, r, y, tilt, a0, a1, n=40, w=0.34):
    """A ring of a light silver lattice girder, hung aslant."""
    f = lambda i, o, z: (lambda a: (c[0] + (r + o) * math.cos(a), c[1] + (r + o) * math.sin(a), y + z + tilt * math.cos(a - 0.8)))(a0 + (a1 - a0) * i / n); Q = ((-w / 2, 0), (w / 2, 0), (0, w * 0.85))
    for i in range(n):
        for o, z in Q: k.bar('lit metal', f(i, o, z), f(i + 1, o, z), 0.055, 0.055, 0xd4d7da, 'az')
        for (o, z), (p, q) in zip(Q, Q[1:] + Q[:1]): k.bar('lit metal', f(i, o, z), f(i + 1, p, q), 0.025, 0.025, 0xb9bcc0, 'az')
truss(D1, 6.4, 5.6, 0.9, 0, 2 * math.pi)
for a in (0.8, 2.9, 5.0): k.bar('lit render', (D1[0] + 6.4 * math.cos(a), D1[1] + 6.4 * math.sin(a), 5.9 + 0.9 * math.cos(a - 0.8)), (D1[0] + 6.4 * math.cos(a), D1[1] + 6.4 * math.sin(a), 15.6), 0.025, 0.025, 0x8a8894, 'az')
def robot(u, v, way, name='AHHAA'):
    """An orange factory robot on a black drum, its arm out over the visitors' seat."""
    l = Line((u, v), (u + way[0], v + way[1]), (-way[1], way[0])); k.lathe('lit render', u, v, [(0.62, F), (0.62, F + 1.5), (0.0, F + 1.5)], 0x2a2a2e, 18, cap=False); post(u, v, 0.75, 0.75, F + 3.6)
    for i in range(4): m = Line((u, v), (u + math.cos(i * 1.5708), v + math.sin(i * 1.5708)), (-math.sin(i * 1.5708), math.cos(i * 1.5708))); m = Line(m.p(-0.5, 0.61), m.p(0.5, 0.61), m.n); letters(k, m, 0.5, F + 0.95, name, 0.24, 0xfff6e6, 0.02, 'lit paint', 0, BOLD)
    with strong():
        O = 0xe07a22; k.lathe('lit paint', u, v, [(0.55, F + 1.5), (0.55, F + 1.72), (0.42, F + 1.8), (0.4, F + 2.1), (0.0, F + 2.15)], O, 14, cap=False)
        J = lambda x, y, o=0.0: l.P(x, o, F + y)
        for o in (-0.24, 0.24): k.bar('lit paint', J(0.1, 2.0, o), J(-0.55, 3.35, o), 0.16, 0.42, O, '')
        k.bar('lit paint', J(-0.9, 3.45), J(1.1, 3.2), 0.4, 0.44, O, ''); k.bar('lit paint', J(1.1, 3.2), J(1.55, 3.05), 0.26, 0.28, O, '')
        for x, y in ((0.1, 2.05), (-0.55, 3.35)): k.bar('lit paint', J(x, y, -0.42), J(x, y, 0.42), 0.4, 0.4, dim(O, 0.85), '')
    k.bar('lit render', J(1.55, 3.05), J(1.72, 2.98), 0.3, 0.3, 0x2f3034, ''); k.bar('lit render', J(1.75, 2.35), J(1.75, 3.35), 0.5, 0.16, 0x2f3034, ''); k.bar('lit render', J(1.75, 2.4), J(2.35, 2.4), 0.5, 0.14, 0x2f3034, '')
def blackdisc(u, v, way, w=2.5):
    """A big black drum on its side in a dark frame, to put one's head in and listen."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); y = F + w * 0.52
    for a, b, c, d in ((0, w, 0, 0.1), (0, w, w, w + 0.1), (0, 0.1, 0.1, w), (w - 0.1, w, 0.1, w)): l.block(k, 'lit render', a, b, -0.55, 0.55, F + c, F + d, 0x55565a)
    for m, q in ((l, 1), (Line(l.b, l.a, (way[1], -way[0])), -1)):
        for r0, r1, o0, o1, c in ((w * 0.44, w * 0.36, 0.5, 0.42, 0x3a3b3f), (w * 0.36, w * 0.1, 0.42, 0.12, 0x26272a), (w * 0.1, 0.0, 0.12, 0.1, 0x5f6064)):
            for i in range(22): a, b = 6.2832 * i / 22, 6.2832 * (i + 1) / 22; f = lambda t, r, o: m.P(w / 2 + r * math.cos(t), o, y + r * math.sin(t)); k.face('lit render', [f(a, r0, o0), f(b, r0, o0), f(b, r1, o1), f(a, r1, o1)] if r1 else [f(a, r0, o0), f(b, r0, o0), f(a, 0, o1)], c, m.N)
    post(u, v, w / 2, 0.55, F + 3, way)
def wheel(u, v, way, r=1.35, w=1.3):
    """The squirrel's wheel for people."""
    l = Line((u, v), (u + way[0], v + way[1]), (-way[1], way[0])); y = F + r + 0.18; f = lambda t, o, R=r: l.P(R * math.cos(t), o, y + R * math.sin(t))
    for i in range(24):
        a, b = 6.2832 * i / 24, 6.2832 * (i + 1) / 24; N = lambda z: [z * (math.cos(a) * l.d[0]), z * math.cos(a) * l.d[1], z * math.sin(a)]
        for z in (1, -1): k.face('lit render', [f(a, -w / 2), f(a, w / 2), f(b, w / 2), f(b, -w / 2)], 0x4a4b50 if i % 2 else 0x3f4045, N(z))
        for o in (-w / 2, w / 2): k.bar('lit metal', f(a, o, r + 0.03), f(b, o, r + 0.03), 0.08, 0.08, 0xb9bcc0, '')
    for x in (-0.8, 0.8): l.block(k, 'lit render', x - 0.12, x + 0.12, -w / 2 - 0.15, w / 2 + 0.15, F, F + 0.5, 0x55565a, 'b')
    post(u, v, r, w / 2, F + 2.9, way)
def jeep(u, v, way, col=0xb8322c):
    """The open red off-roader that children climb into."""
    l = Line((u - way[0] * 1.7, v - way[1] * 1.7), (u + way[0] * 1.7, v + way[1] * 1.7), (-way[1], way[0])); B = lambda a, b, o0, o1, y0, y1, c, **o: l.block(k, 'lit paint', a, b, o0, o1, F + y0, F + y1, c)
    with strong(): B(0.1, 3.3, -0.55, 0.55, 0.45, 0.75, col); B(2.1, 3.25, -0.5, 0.5, 0.75, 1.08, col); [B(a, b, o, p, 0.75, 1.0, col) for a, b in ((0.0, 0.95), (2.35, 3.4)) for o, p in ((-0.82, -0.5), (0.5, 0.82))]; [B(0.1, 2.1, o, o + 0.06, 0.6, 1.0, col) for o in (-0.62, 0.56)]; B(0.05, 0.12, -0.6, 0.6, 0.6, 1.05, col)
    for a in (0.5, 2.85):
        for o in (-0.72, 0.72): k.bar('lit render', l.P(a, o - 0.13, F + 0.4), l.P(a, o + 0.13, F + 0.4), 0.78, 0.56, 0x2a2a2d, ''); k.bar('lit render', l.P(a, o - 0.12, F + 0.4), l.P(a, o + 0.12, F + 0.4), 0.56, 0.78, 0x2a2a2d, ''); k.bar('lit paint', l.P(a, o - 0.15, F + 0.4), l.P(a, o + 0.15, F + 0.4), 0.32, 0.32, 0xe4e0d8, '')
    for o in (-0.3, 0.3): B(0.95, 1.4, o - 0.22, o + 0.22, 0.75, 0.9, 0x35353a); B(0.88, 0.96, o - 0.22, o + 0.22, 0.85, 1.35, 0x35353a)
    for o in (-0.58, 0.58): k.bar('lit render', l.P(2.1, o, F + 1.05), l.P(1.95, o, F + 1.62), 0.05, 0.05, 0x35353a, '')
    k.bar('lit render', l.P(1.95, -0.6, F + 1.62), l.P(1.95, 0.6, F + 1.62), 0.05, 0.05, 0x35353a, ''); [l.block(k, 'lamp', 3.25, 3.29, o - 0.1, o + 0.1, F + 0.8, F + 0.98, 0xfff0d0, '', True) for o in (-0.36, 0.36)]; post(u, v, 1.75, 0.85, F + 1.7, way)
def spun(u, v, lean=0.35, a=0.0, col=0xd9562a):
    """A chair like a top, to sit and turn in."""
    with strong():
        prof = [(0.12, 0.02), (0.3, 0.12), (0.2, 0.34), (0.42, 0.5), (0.5, 0.78), (0.4, 0.72), (0.12, 0.5)]; T = lambda r, y, t: (u + r * math.cos(t) + lean * y * math.cos(a), v + r * math.sin(t) + lean * y * math.sin(a), F + y - lean * r * math.cos(t - a) * 0.6 + 0.1)
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            for i in range(12): t, q = 6.2832 * i / 12, 6.2832 * (i + 1) / 12; m = 1 if (r0, y0) not in prof[4:] else -1; k.face('lit paint', [T(r0, y0, t), T(r0, y0, q), T(r1, y1, q), T(r1, y1, t)], col, (m * math.cos(t), m * math.sin(t), -0.2 if m > 0 else 0.6))
def pod(u, v, way, w=2.2):
    """A white rounded booth with a screen in it."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0]))
    for a, b, y0, y1, o in ((0, w, 0, 0.75, 0.5), (0, w, 1.75, 2.5, 0.5), (0, 0.45, 0.75, 1.75, 0.5), (w - 0.45, w, 0.75, 1.75, 0.5), (0.15, w - 0.15, 2.5, 2.62, 0.38)): l.block(k, 'lit paint', a, b, -o, o, F + y0, F + y1, 0xf0eeea)
    for m in (l, Line(l.b, l.a, (way[1], -way[0]))): m.sheet(k, 'lamp', 0.5, w - 0.5, F + 0.85, F + 1.65, lambda a, b, y: mixed(0x2f6f8f, 0x8fd0e6, (y - F - 0.85) / 0.8), 0.1, True)
    post(u, v, w / 2, 0.55, F + 2.7, way)
def benchlab(u, v, way, w=2.6):
    """A black table with instruments standing on it."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); l.block(k, 'lit render', 0.1, w - 0.1, -0.4, 0.4, F, F + 0.8, 0x2c2c30, 'b'); l.block(k, 'lit render', 0, w, -0.5, 0.5, F + 0.8, F + 0.86, 0x47474c)
    for i in range(5): a = 0.3 + i * (w - 0.6) / 4; l.block(k, 'lit paint', a - 0.1, a + 0.1, -0.15, 0.15, F + 0.86, F + 1.02 + 0.2 * rnd.random(), rnd.choice((0xf0eeea, 0xd9562a, 0x4f7f9f, 0xe0b04a)), 'b')
    post(u, v, w / 2, 0.5, F + 1.3, way)
def scope(u, v, a, col=0xb8322c):
    """A red telescope barrel on a stand."""
    k.bar('lit render', (u, v, F), (u, v, F + 1.05), 0.1, 0.1, 0x2c2c30, 'az'); c, d = math.cos(a), math.sin(a)
    with strong(): barrel(k, 'lit paint', (u - c * 0.45, v - d * 0.45, F + 1.0), (u + c * 0.45, v + d * 0.45, F + 1.3), 0.2, 0.27, col)
    barrel(k, 'lit metal', (u + c * 0.43, v + d * 0.43, F + 1.295), (u + c * 0.5, v + d * 0.5, F + 1.32), 0.29, 0.29, 0xd4d7da); post(u, v, 0.4, 0.4, F + 1.7)
blackdisc(33.0, 28.4, (0.94, 0.34)); blackdisc(34.2, 31.2, (0.94, 0.34), 1.9); spun(31.2, 29.6, 0.35, 2.0); spun(35.6, 29.4, 0.3, 0.4); post(33.4, 29.8, 2.1, 2.0, F + 3.0)
glass_ = [(25.3, 24.9), (28.1, 24.0), (29.0, 26.8), (26.2, 27.7)]; k.face('lit paint', [(*p, F + 0.012) for p in glass_], 0x6fa09c, (0, 0, 1)); [k.bar('lit metal', (*a, F + 0.015), (*b, F + 0.015), 0.08, 0.02, 0x8f9194, '') for a, b in zip(glass_, glass_[1:] + glass_[:1])]      # (the glass over the room below)
jeep(26.4, 33.6, (0.55, 0.835)); wheel(30.4, 37.4, (0.9, 0.42)); robot(43.6, 36.2, (-0.8, -0.6)); robot(26.0, 18.0, (0.4, 0.92)); scope(38.6, 33.6, 2.2); scope(37.9, 25.6, -0.8)
# the bicycle on the high wire across the dome
wa, wb = (D1[0] + 13.5 * math.cos(2.5), D1[1] + 13.5 * math.sin(2.5), 7.0), (D1[0] + 13.5 * math.cos(-0.64), D1[1] + 13.5 * math.sin(-0.64), 7.0); k.bar('lit render', wa, wb, 0.045, 0.045, STEEL, 'az')
w = Line(wa[:2], wb[:2], (0, 1)); Q = lambda x, y, o=0.0: w.P(8.2 + x * 1.35, o, 7.02 + y * 1.35)
for x in (-0.52, 0.52): k.tube('lit paint', [Q(x + 0.34 * math.cos(a), 0.34 + 0.34 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], 0.035, 0x3a3c48, 5); [k.bar('lit render', Q(x + 0.33 * math.cos(a), 0.34 + 0.33 * math.sin(a)), Q(x - 0.33 * math.cos(a), 0.34 - 0.33 * math.sin(a)), 0.015, 0.015, 0xd9d9dc, 'az') for a in (0, 0.785, 1.571, 2.356)]
for a, b in (((-0.52, 0.34), (-0.1, 0.32)), ((-0.1, 0.32), (-0.24, 0.82)), ((-0.24, 0.82), (-0.52, 0.34)), ((-0.1, 0.32), (0.36, 0.78)), ((-0.24, 0.78), (0.36, 0.8)), ((0.36, 0.95), (0.52, 0.34))): k.bar('lit paint', Q(*a), Q(*b), 0.06, 0.06, 0xd2503f, 'az')
k.bar('lit render', Q(-0.36, 0.86), Q(-0.14, 0.86), 0.16, 0.06, BLACK); k.bar('lit render', Q(0.36, 0.97, -0.28), Q(0.36, 0.97, 0.28), 0.05, 0.05, BLACK); k.bar('lit render', Q(0, 0.3), Q(0, -1.5), 0.05, 0.05, STEEL); k.box('lit paint', *(sorted((Q(0, 0)[0] - 0.3, Q(0, 0)[0] + 0.3))), Q(0, 0)[1] - 0.3, Q(0, 0)[1] + 0.3, 4.75, 5.05, 0xe8c25c, '')
def plinth(u, v, r, h=0.28, col=0xe6dfd4, n=16, top=None): k.lathe('lit render', u, v, [(r, F), (r, F + h), (0.0, F + h)], col, n, cap=False); post(u, v, r * 0.9, r * 0.9, top or F + 2.4)
def helix(u, v, h=3.7, r=0.72, turns=1.6, n=22):
    plinth(u, v, 1.15); f = lambda i, o: (u + r * math.cos(o + turns * 2 * math.pi * i / n), v + r * math.sin(o + turns * 2 * math.pi * i / n), F + 0.35 + (h - 0.35) * i / n)
    for o, c in ((0, 0xd97a8c), (math.pi, 0x6f9fc9)): k.tube('lit paint', [f(i, o) for i in range(n + 1)], 0.09, c, 5)
    for i in range(1, n, 2): a, b = f(i, 0), f(i, math.pi); m = lerp(a, b, 0.5); c, d = ((0xe8c25c, 0x86bf8a), (0xb78bc6, 0xec9a86))[i // 2 % 2]; k.bar('lit paint', a, m, 0.07, 0.07, c, 'az'); k.bar('lit paint', m, b, 0.07, 0.07, d, 'az')
def tesla(u, v):
    plinth(u, v, 0.8, 0.5, 0x4a4c5c); k.lathe('lit paint', u, v, [(0.28, F + 0.5), (0.28, F + 2.6)], 0xc97f55, 12, cap=False); k.lathe('lit metal', u, v, [(0.2, F + 2.6), (0.7, F + 2.7), (0.86, F + 2.92), (0.7, F + 3.14), (0.0, F + 3.2)], 0xd4d9de, 16, cap=False); H.lamps.append((u, v, F + 3.4, 3.0))
    for i in range(5):                                                   # (its sparks)
        a = i * 1.3 + 0.4; p = (u + 0.8 * math.cos(a), v + 0.8 * math.sin(a), F + 2.95)
        for j in range(3): q = (u + (1.1 + 0.32 * j) * math.cos(a + 0.2 * (-1) ** j), v + (1.1 + 0.32 * j) * math.sin(a + 0.2 * (-1) ** j), F + 2.95 + 0.25 * math.sin(i * 2 + j * 2)); k.bar('lamp', p, q, 0.035, 0.035, 0xc9b6ff, 'az'); p = q
    P = arc((u, v), 2.0, 0, 2 * math.pi, 14)
    for a, b in zip(P, P[1:]):
        k.bar('lit render', (*a, F), (*a, F + 2.3), 0.05, 0.05, 0x7f848c, 'az')
        for y in (0.1, 1.15, 2.3): k.bar('lit render', (*a, F + y), (*b, F + y), 0.04, 0.04, 0x7f848c, 'az')
    post(u, v, 1.95, 1.95, F + 2.6); post(u, v, 1.95, 1.95, F + 2.6, (0.7071, 0.7071))
def tornado(u, v):
    plinth(u, v, 1.0, 0.7, 0x4f8f8a); k.lathe('lit render', u, v, [(1.0, F + 3.2), (1.0, F + 3.7), (0.0, F + 3.7)], 0x4f8f8a, 16, cap=False); kit('near').lathe('clear', u, v, [(0.92, F + 0.7), (0.92, F + 3.2)], 0x6f9aa0, 14, cap=False); H.lamps.append((u, v, F + 3.0, 1.6))
    for o in (0, 2.1, 4.2): k.tube('lit render', [(u + (0.12 + 0.55 * (i / 18) ** 1.6) * math.cos(o + i * 0.55), v + (0.12 + 0.55 * (i / 18) ** 1.6) * math.sin(o + i * 0.55), F + 0.72 + 2.45 * i / 18) for i in range(19)], 0.07, 0xf2f4f6, 4)
def ballrun(u, v, way):
    l = Line((u - way[0] * 1.8, v - way[1] * 1.8), (u + way[0] * 1.8, v + way[1] * 1.8), (-way[1], way[0]))
    for a in (0, 1.8, 3.6):
        for o in (-0.6, 0.6): k.bar('lit render', l.P(a, o, F), l.P(a, o, F + 3.3), 0.06, 0.06, 0xd9dadd, 'az')
    for o in (-0.6, 0.6): k.bar('lit render', l.P(0, o, F + 3.3), l.P(3.6, o, F + 3.3), 0.06, 0.06, 0xd9dadd)
    for j, c in enumerate((0xd97a8c, 0xe8c25c, 0x74a7cf, 0x86bf8a)): k.tube('lit paint', [l.P(0.2 + 3.2 * (i / 9 if j % 2 else 1 - i / 9), 0.5 * math.sin(i * 0.8 + j), F + 3.2 - 0.72 * j - 0.62 * i / 9) for i in range(10)], 0.06, c, 4); ball(k, *l.p(0.6 + j * 0.8, 0.1), F + 2.9 - j * 0.55, 0.13, 0xf3e3b3, 8, 5)
    k.box('lit render', *sorted((l.P(0, -0.7, 0)[0], l.P(3.6, 0.7, 0)[0])), *sorted((l.P(0, -0.7, 0)[1], l.P(3.6, 0.7, 0)[1])), F, F + 0.25, 0xe6dfd4, 'b') if min(abs(way[0]), abs(way[1])) < 0.01 else None; post(u, v, 1.95, 0.8, F + 3.4, way)
def water(u, v, way, w=4.4, d=1.5):
    """A table of running water with little locks and boats."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); y = F + 0.86
    l.block(k, 'lit render', 0, w, -d / 2, d / 2, F, y - 0.18, 0x5fa3bd, 'tb')
    for s0, s1, o0, o1 in ((0, w, -d / 2, -d / 2 + 0.1), (0, w, d / 2 - 0.1, d / 2), (0, 0.1, -d / 2, d / 2), (w - 0.1, w, -d / 2, d / 2)): l.block(k, 'lit render', s0, s1, o0, o1, y - 0.18, y, 0xe9f1f2, 'b')
    k.face('lit paint', [l.P(0, -d / 2, y - 0.17), l.P(w, -d / 2, y - 0.17), l.P(w, d / 2, y - 0.17), l.P(0, d / 2, y - 0.17)], 0x78c6d6, (0, 0, 1)); k.face('pool', [l.P(0.1, -d / 2 + 0.1, y - 0.07), l.P(w - 0.1, -d / 2 + 0.1, y - 0.07), l.P(w - 0.1, d / 2 - 0.1, y - 0.07), l.P(0.1, d / 2 - 0.1, y - 0.07)], 0xffffff, (0, 0, 1), uv=[(0, 0), (w / 3, 0), (w / 3, d / 3), (0, d / 3)])
    for i, c in enumerate((0xd97a7a, 0xe8c25c, 0xb78bc6)): a = 0.8 + i * 1.35; l.block(k, 'lit paint', a, a + 0.42, -0.35 + 0.28 * i, -0.13 + 0.28 * i, y - 0.08, y + 0.05, c, 'b'); l.block(k, 'lit render', a + 0.6, a + 0.68, -d / 2 + 0.1, d / 2 - 0.1, y - 0.12, y + 0.06, 0xf2efe9, 'b')
    post(u, v, w / 2, d / 2, F + 1.4, way)
def gear(k, l, s, y, r, col, o=0.12, n=12, a0=0.0):
    f = lambda a, r, d: l.P(s + r * math.cos(a), d, y + r * math.sin(a))
    for i in range(n):
        a = a0 + 2 * math.pi * i / n; t = 2 * math.pi / n; k.face('lit paint', [f(a, r * 0.42, o), f(a + t, r * 0.42, o), f(a + t, r * 0.86, o), f(a, r * 0.86, o)], col, l.N)
        P = [f(a + t * 0.2, r * 0.84, o), f(a + t * 0.8, r * 0.84, o), f(a + t * 0.68, r * 1.05, o), f(a + t * 0.32, r * 1.05, o)]; k.face('lit paint', P, col, l.N)
    disc(k, l, s, y, r * 0.2, dim(col, 0.7), o + 0.01, 8, 'lit paint')
    for i in range(3): a = a0 + i * 2.094; k.bar('lit paint', f(a, r * 0.12, o - 0.03), f(a, r * 0.46, o - 0.03), 0.14, 0.05, dim(col, 0.88), 'az')
tesla(6.6, 40.6); pod(14.0, 42.2, (0.907, 0.42)); pod(47.2, 44.8, (0, 1)); benchlab(43.4, 10.3, (1, 0)); benchlab(2.2, 15.2, (1, 0), 3.4); water(12.8, 31.4, (0.907, 0.42)); water(17.0, 47.6, (1, 0), 4.0)
scope(0.4, 28.6, 0.6); spun(17.4, 13.6, 0.3, 1.0); post(17.4, 13.6, 0.6, 0.6, F + 1.4)
gw = Line((49.44, 37.4), (49.44, 54.0), (-1, 0)); inner(k, gw, 0, gw.L, F, H.ceil, 'lit render', lambda u, v, y: 0x4a4c55 if int(v / 1.6) % 2 else 0x44464f, 1.6); both(gw.a, gw.b, gw.n, H.ceil)                         # (gears that mesh, on the theatre's long wall)
for s0, y, r, c, a in ((3.8, 2.3, 1.15, 0xd97a7a, 0), (5.85, 3.0, 0.95, 0xe8c25c, 0.1), (7.55, 2.1, 0.95, 0x74a7cf, 0.25), (9.35, 2.95, 1.0, 0x86bf8a, 0), (11.25, 2.2, 1.0, 0xb78bc6, 0.2), (13.0, 3.0, 0.9, 0xec9a86, 0)): gear(k, gw, s0, F + y - 0.45, r, c, 0.14, 12, a)
# round lamps, rows of light over the ways, seats, plants
for a, b in (((40, 4.4), (57.5, 4.4)), ((49.5, 27.5), (63.5, 27.5)), ((49.5, 32.8), (64.5, 32.8)), ((24.2, 47.5), (24.2, 59.8)), ((30.2, 47.5), (30.2, 59.8)), ((10.5, 2.0), (10.5, 13.5)), ((14.6, 2.0), (14.6, 9.5)), ((18.2, 2.0), (18.2, 9.0)), ((-10.2, 21.0), (2.5, 27.0)), ((-8.2, 14.2), (3, 14.2)), ((4, 38.0), (12, 46.8)), ((8.5, 38.0), (18, 48.6)), ((41, 13.2), (48, 18.5)), ((46.4, 47), (48.6, 47))): strip(k, a, b, None, 0.14, 2.2)
spots(k, unary_union([box(38.6, 0.4, 58, 9), box(49.6, 23.8, 63, 37), box(21.4, 46, 32.6, 60), box(8, 0.4, 20, 9), box(0, 36, 20, 50), box(36, 44, 49, 48)]).intersection(H.poly.buffer(-0.5)), 3.4, 2.0)
desk = Line((40.5, 1.0), (45.5, 1.0), (0, 1)); counter(k, desk, 0, desk.L, 0xe8692c, WHITE, 0.6, 1.3, 1.05, 'lit render', True); inner(k, Line((38.5, 0.5), (47, 0.5), (0, 1)), 0, 8.5, F, H.ceil, 'lit render', 0xf0e3d4, 1.6); letters(k, Line((38.5, 0.5), (47, 0.5), (0, 1)), 4.4, F + 2.3, 'PILETID', 0.5, 0xffe6c0, 0.05, 'lamp', 0, BOLD, True)
for u, v, w_ in ((52.6, 24.6, (1, 0)), (57, 36.5, (1, 0)), (10.4, 47.4, (0.9, 0.42))): bench(k, u, v, w_, 2.4)
for u, v in ((48.6, 8.8), (48.6, 24.4), (63.9, 24.2), (65.2, 36.4), (21.9, 50.4), (32.1, 47.6), (19.7, 1.2), (8.4, 12.4), (3.4, 36.2), (-6.9, 13.3)): plant(k, u, v, 1.8)

# ---------------------------------------------------------------- outside: glass to the plaza, brick by the canopy, dotted plates round the car park
P0 = plaza.at(62.7, 23.4); PD = next(d for d in H.doors if d['line'] is plaza); gl = lambda l, a, b, y0=5.2, y1=R - 0.45, kind='greenfoot': curtain(l, a, b, y0, y1, kind, 1.7, 1.75, 0xb7cbc6, 0, y0)
q0 = PD['s'] - 5.0; glassfront(plaza, q0, plaza.L, 5.25, bar=FRAME, band=0xaeb9b7, foot=1.5, bay=1.7); plaza.block(s, 'concrete', 0, q0, -0.1, 0.12, -0.9, F + 0.6, 0xb1afab, 'ibz'); gl(plaza, 0, q0, F + 0.6, 5.2); plaza.block(s, 'paint', 0, q0, -0.05, 0.07, 5.1, 5.3, 0xaeb9b7, 'izb')
gl(plaza, 0, plaza.L); eaves(plaza, 0, plaza.L, R + 0.4, 0.85, 0.3, 0xe4e6e6)
corner.block(s, 'concrete', 0, corner.L, -0.1, 0.1, -0.9, F + 0.4, 0xb1afab, 'ib'); gl(corner, 0, corner.L, F + 0.4, 4.5, 'windark'); eaves(corner, 0, corner.L, 4.98, 0.5, 0.35, 0xeceded)
strip_.block(s, 'concrete', 0, strip_.L, -0.1, 0.1, -0.6, F + 0.4, 0xb1afab, 'ib'); [gl(strip_, a, b, F + 0.4, 4.5, 'windark') for a, b in ((0, 14.2), (24.0, strip_.L))]; skin(strip_, 'metal', 14.2, 24.0, F + 0.4, 4.5, WHITEP, 0, 3.3, (F + 2.0,))
strip_.block(s, 'paint', 15.8, 22.3, 0, 0.14, 0.6, 3.5, 0x4a4d54, 'ib'); [strip_.block(kit('fine'), 'paint', 15.85, 22.25, 0.14, 0.155, y, y + 0.03, 0x34373d, 'iaz') for y in np.arange(1.1, 3.4, 0.3)]; [strip_.block(s, 'paint', 15.8 + i * 0.8125, 15.8 + (i + 1) * 0.8125, 0, 0.3, 3.5, 3.72, (0xf4f3f0, RED)[i % 2], 'i') for i in range(8)]
strip_.block(s, 'paint', 14.6, 23.6, 0, 0.16, 3.8, 4.45, 0x3f78b4, 'i'); letters(s, strip_, 19.1, 3.96, 'P  AHHAA PARKLA', 0.36, 0xfaf8f2, 0.17, 'paint', 0.0, BOLD); eaves(strip_, 0, strip_.L, 4.98, 0.5, 1.1, 0xeceded)
up = Line((69.5, 50.0), (41.7, 56.5), (0.23, 0.97)); skin(up, 'metal', 0, up.L, 4.9, R + 0.4, WHITEP, step=4.2, vary=0.03); eaves(up, 0, up.L, R + 0.42, 0.3, 0.1, 0xe4e6e6); both(up.p(0), up.p(up.L), up.n, R, 5.2); e2 = Line((41.7, 56.5), (42.8, 61.1), (1, -0.25)); skin(e2, 'metal', 0, e2.L, 4.9, R + 0.4, WHITEP); both(e2.a, e2.b, e2.n, R, 5.2)
def plates(l, a, b, y0, y1, col, step=3.1): n = max(1, round((b - a) / step)); SEAM.setdefault(l, []).extend(a + (b - a) * i / n for i in range(n + 1)); skin(l, 'metal', a, b, y0, y1, col, 0, step, (F + 2.5, F + 5.0), 0.035); [l.sheet(kit('fine'), 'paint', x - 0.02, x + 0.02, y0, y1, dim(col, 0.72), 0.012) for x in np.arange(a + (b - a) / max(1, round((b - a) / step)), b - 0.5, (b - a) / max(1, round((b - a) / step)))]
SEAM = {}
def around(l, col):                                                      # (a plain wall with whatever doors lie in it)
    x = 0.0
    for d in sorted((d for d in H.doors if d['line'] is l), key=lambda d: d['s']): a, b = d['s'] - d['w'] / 2, d['s'] + d['w'] / 2; plates(l, x, a, -0.6, R + 0.4, col); skin(l, 'metal', a, b, d['head'], R + 0.4, col, 0, 3.6, (d['head'] + 0.45,), 0.03); portal(d, STEEL); x = b
    plates(l, x, l.L, -0.6, R + 0.4, col); eaves(l, 0, l.L, R + 0.42, 0.3, 0.1, 0xdfe1e2)
for l, c in ((yard, WHITEP), (bay1, WHITEP), (bay2, 0xd9dbdc), (bay3, PANEL), (back, PANEL), (cars, PANEL)): around(l, c)
dr = random.Random(5)
def speckle(l, a, b, y0, y1, keep=()):                                   # (pale round dots, big ones few, and round red windows)
    done = []
    for _ in range(900):
        r = 0.13 + 0.3 * dr.random() ** 2; x, y = a + r + (b - a - 2 * r) * dr.random(), y0 + r + (y1 - y0 - 2 * r) * dr.random()
        if any(p - r < x < q + r and yy - r < y < z + r for p, q, yy, z in keep) or any(math.hypot(x - X, y - Y) < r + S + 0.35 for X, Y, S in done): continue
        if any(math.hypot(x - X, y - Y) < r + 0.4 for X in SEAM[l] for Y in (F + 2.5, F + 5.0)): continue
        done.append((x, y, r)); disc(s, l, x, y, r, DOT, 0.035, 8 if r > 0.25 else 6)
        if len(done) > (b - a) * (y1 - y0) * 0.36: break
def porthole(l, x, y, r):
    f = lambda t, d, o: l.P(x + d * math.cos(t), o, y + d * math.sin(t))
    for i in range(16): a, b = math.pi * i / 8, math.pi * (i + 1) / 8; s.face('paint', [f(a, r, 0.1), f(b, r, 0.1), f(b, r + 0.14, 0.1), f(a, r + 0.14, 0.1)], 0x8f3238, l.N); s.face('paint', [f(a, r + 0.14, 0), f(b, r + 0.14, 0), f(b, r + 0.14, 0.1), f(a, r + 0.14, 0.1)], 0x8f3238, (l.d[0] * math.cos(a), l.d[1] * math.cos(a), math.sin(a)))
    disc(s, l, x, y, r, 0x7a2f3c, 0.05, 16, 'glass')
CD = next(d for d in H.doors if d['line'] is cars); hc = [(CD['s'] - 3.7, CD['s'] + 3.7, 0, 5.1)]
for x, y, r in ((CD['s'] - 8.1, 3.6, 0.95), (CD['s'] + 10.5, 4.6, 0.6), (CD['s'] - 14.2, 6.6, 0.45), (CD['s'] + 5.6, 6.9, 0.5)): porthole(cars, x, y, r); hc.append((x - r - 0.2, x + r + 0.2, y - r - 0.2, y + r + 0.2))
for x, y, r in ((5.0, 5.6, 0.6), (17.4, 3.2, 0.85)): porthole(back, x, y, r)
speckle(cars, 0.4, cars.L - 0.4, 0.4, R, hc); speckle(back, 0.4, back.L - 0.4, 0.4, R, [(4, 6, 4.6, 6.6), (16.2, 18.6, 2, 4.4)])
letters(s, cars, CD['s'], 5.55, 'AHHAA', 1.15, ORANGE, 0.04, 'paint', 0.14, HEAVY)
yd = next(d for d in H.doors if d['line'] is yard); letters(s, yard, yd['s'], 5.5, 'AHHAA', 1.0, ORANGE, 0.04, 'paint', 0.14, HEAVY)
for x, w_, h in ((3.4, 4.2, 4.4), (9.2, 1.1, 2.3)): bay2.block(s, 'metal', x, x + w_, 0, 0.06, F - 0.5, F - 0.5 + h, 0xa9aeb2, 'ib'); [bay2.block(kit('fine'), 'paint', x, x + w_, 0.06, 0.075, y, y + 0.03, 0x84898d, 'iaz') for y in np.arange(F, F - 0.5 + h, 0.5) if w_ > 2]
# the pipes across the loading yard, on their white bridge
pa, pb = (11.95, 57.2), (-3.0, 47.9); l = Line(pa, pb, (0.5, -0.85))
for o in (-0.8, 0.8):
    for y in (6.35, 7.75): s.bar('paint', l.P(0, o, y), l.P(l.L, o, y), 0.14, 0.14, 0xd6d9db)
    for i in range(7): s.bar('paint', l.P(l.L * i / 7, o, 6.4 + 1.3 * (i % 2)), l.P(l.L * (i + 1) / 7, o, 7.7 - 1.3 * (i % 2)), 0.08, 0.08, 0xd6d9db, 'az')
for o, r, c in ((-0.35, 0.3, 0xc3c8cc), (0.38, 0.26, 0xb3b9be)): s.tube('paint', [l.P(0, o, 6.95), l.P(l.L / 2, o, 6.95), l.P(l.L, o, 6.95)], r, c, 8)
# the promenade's side: the café, the glass by the door, the planetarium's dark panes, the old brick wall by the canopy
pd = next(d for d in H.doors if d['line'] is prom); pu = lambda u: prom.at(u, 0); a, b = sorted((pu(0), pu(20.6))); glassfront(prom, a, b, 5.25, bar=STEEL, band=0x4a4d52, foot=1.4); glassfront(cafe_, 0, cafe_.L, 5.25, bar=STEEL, band=0x4a4d52, foot=1.4)
a, b = sorted((pu(20.6), pu(44.6))); prom.block(s, 'concrete', a, b, -0.1, 0.12, -0.6, F + 0.35, 0xb1afab, 'ibaz'); gl(prom, a, b, F + 0.35, 5.2, 'windark'); prom.block(s, 'paint', a, b, -0.05, 0.07, 5.15, 5.35, 0x4a4d52, 'iazb')
a, b = sorted((pu(0), pu(44.6))); gl(prom, a, b, 5.3); gl(cafe_, 0, cafe_.L, 5.3); a, b = sorted((pu(44.6), pu(58.7)))
W_ = [sorted((pu(u), pu(u + 1.7))) for u in (46.4, 49.6, 52.8, 56.0)]; pierced(prom, a, b, -0.6, 7.7, [(p, q, y, y + h) for p, q in W_ for y, h in ((F + 0.7, 2.2), (4.9, 1.9))], 'brick', BRICK, 0.3, 0x3a3d42, DARK, 0.0, 0.85, 0.09, 2.4)
prom.block(s, 'stone', a - 0.05, b + 0.05, -0.45, 0.12, 7.7, 7.92, 0xb7aaa0, 'b'); skin(prom, 'metal', a, b, 7.9, R + 0.4, WHITEP, -0.35)
for w_ in W_:
    for y in (F + 0.7, 4.9): prom.block(s, 'stone', w_[0] - 0.12, w_[1] + 0.12, 0, 0.09, y - 0.14, y, 0xc4b8ac, 'ib')
    for y in (F + 2.9, 6.8): prom.block(s, 'brick', w_[0] - 0.14, w_[1] + 0.14, 0, 0.06, y, y + 0.3, dim(BRICK, 0.82), 'ib')
eaves(prom, 0, prom.L, R + 0.42, 0.35, 0.12, 0xdfe1e2); eaves(cafe_, 0, cafe_.L, R + 0.42, 0.35, 0.12, 0xdfe1e2)
glassfront(main, 0, main.L, 5.25, bar=STEEL, band=0x4a4d52, foot=1.4); gl(main, 0, main.L, 5.3); eaves(main, 0, main.L, R + 0.42, 0.35, 0.12, 0xdfe1e2)
# the two roofs on slanting legs: over the main door, and along the promenade over the café's terrace
def flying(u0, v0, u1, v1, y, legs, th=0.5):
    q = box(u0, v0, u1, v1); s.box('metal', u0, u1, v0, v1, y, y + th, 0xd9dcde, ''); tiles(s, 'panels', q.buffer(-0.02), y - 0.03, 2.6, 0x9da1a8, -1); panels(q.buffer(-0.5), y + th - 0.05)
    for a, b in legs: s.bar('paint', a, b, 0.24, 0.24, 0x6b7076, 'az')
    for u in np.arange(u0 + 1.6, u1 - 0.8, 3.0):
        for v in np.arange(v0 + 1.4, v1 - 0.8, 2.9): s.face('lamp', [(u + 0.16 * math.cos(t), v + 0.16 * math.sin(t), y - 0.05) for t in (0.8, 2.37, 3.94, 5.51)], 0xffe6c0, (0, 0, -1))
flying(59.6, -2.7, 73.4, 8.9, 9.5, [((71.0, v, land(71.0, v) - 0.3), (72.4, v, 9.5)) for v in (-1.9, 8.1)] + [((69.0, v, land(69.0, v) - 0.3), (67.2, v, 9.5)) for v in (-1.9, 8.1)])
for u, v in ((71.1, -1.9), (71.1, 8.1), (68.9, -1.9), (68.9, 8.1)): post(u, v, 0.18, 0.18, 6)
TE = 1.18; decks = ((-5.6, -4.9, 7.6, -0.12), (16.2, -4.9, 32.6, -0.12))
flying(-12.4, -5.6, 33.0, 0.5, 9.45, [((u + d, -4.4, TE), (u + d * 2.6, -5.0, 9.45)) for u in (-3.6, 4.6, 18.4, 25.0, 31.0) for d in (-0.6, 0.6)], 0.5)
for u0, v0, u1, v1 in decks:                                              # (the terrace: boards on a low concrete wall, a dark rail)
    q = box(u0, v0, u1, v1); tiles(s, 'boards', q, TE, 2.4, 0x8a6a50, 1)
    for l in sides([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        if l.n[1] > 0.5: continue
        l.block(s, 'concrete', 0, l.L, -0.12, 0.0, -0.6, TE + 0.02, 0x8f8d8a, 'ib'); both(l.a, l.b, l.n, TE + 1.0)
        for x in np.arange(0.05, l.L, 1.5): l.block(kit('fine'), 'paint', x, x + 0.05, -0.1, -0.05, TE, TE + 1.0, STEEL, 'b')
        for y in (0.25, 0.5, 0.75, 1.0): l.block(kit('fine') if y < 1 else s, 'paint', 0, l.L, -0.1, -0.05, TE + y - 0.03, TE + y + 0.01, STEEL, 'az')
f_ = kit('fine')
def outset(u, v, col):                                                   # (a table and stools on the terrace)
    f_.lathe('paint', u, v, [(0.42, TE + 0.72), (0.0, TE + 0.74)], 0xe6ded2, 10, cap=False); f_.lathe('paint', u, v, [(0.2, TE), (0.04, TE + 0.05), (0.04, TE + 0.72)], STEEL, 5, cap=False)
    for a in (0.5, 2.6, 4.7): x, z = u + 0.75 * math.cos(a), v + 0.75 * math.sin(a); f_.box('paint', x - 0.2, x + 0.2, z - 0.2, z + 0.2, TE + 0.42, TE + 0.47, col, 'b'); f_.box('paint', x - 0.03, x + 0.03, z - 0.03, z + 0.03, TE, TE + 0.42, STEEL, 'tb'); f_.bar('paint', (x - 0.2 * math.sin(a), z + 0.2 * math.cos(a), TE + 0.7), (x + 0.2 * math.sin(a), z - 0.2 * math.cos(a), TE + 0.7), 0.04, 0.34, col)
for i, u in enumerate((-3.4, -0.6, 2.2, 5.2, 18.0, 20.8, 23.6, 26.4, 29.4)): outset(u, -2.6 - 0.5 * (i % 2), SEATS[i % 6])
# the white lift tower, the planetarium's silver ball on its stem, the duct to the dome
s.box('metal', 38.7, 42.3, -0.4, 3.4, 8.6, 15.6, 0xeff0f0, 'b'); s.box('metal', 38.7, 42.3, -1.6, 0.1, -0.5, 15.6, 0xeff0f0, 'bt')
for i in range(8):
    a, b = math.pi * (1 + i / 8), math.pi * (1 + (i + 1) / 8); p, q = ((40.5 + 1.8 * math.cos(t), -1.6 + 1.8 * math.sin(t)) for t in (a, b)); s.face('metal', [(*p, -0.5), (*q, -0.5), (*q, 15.6), (*p, 15.6)], 0xeff0f0, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)); s.face('metal', [(40.5, -1.6, 15.6), (*p, 15.6), (*q, 15.6)], 0xd9dcde, (0, 0, 1))
s.box('metal', 38.7, 42.3, -1.6, 3.4, 15.55, 15.62, 0xd9dcde, 'b'); post(40.5, -1.4, 1.7, 1.9, 15)
for v in (-1.2, 1.0, 3.2): s.bar('paint', (38.9, v, 15.6), (38.9, v, 17.2), 0.1, 0.1, 0xd9dcde, 'az'); s.bar('paint', (42.1, v, 15.6), (42.1, v, 17.2), 0.1, 0.1, 0xd9dcde, 'az'); s.bar('paint', (38.8, v, 17.2), (42.2, v, 17.2), 0.1, 0.1, 0xd9dcde)
for y in (6.4, 9.6, 12.8): s.box('glass', 38.62, 38.69, -1.2, -0.5, y, y + 1.7, WIN, ''); s.box('glass', 42.31, 42.38, -1.2, -0.5, y, y + 1.7, WIN, '')
both((38.7, 0.2), (38.7, 3.4), (-1, 0), 15, R + 0.3); both((42.3, 0.2), (42.3, 3.4), (1, 0), 15, R + 0.3); both((38.7, 3.4), (42.3, 3.4), (0, 1), 15, R + 0.3)
ball(s, 28.3, 3.2, 15.1, 5.3, lambda t, h: dim(0x9aa3ae, 0.94 + 0.12 * ((int(t * 24) + int(h * 14)) % 2)), 24, 14, 'metal'); s.lathe('concrete', 28.3, 3.2, [(2.6, 8.6), (2.2, 10.6)], 0xd6d8d9, 16, cap=False); post(28.3, 3.2, 2.2, 2.2, 19)
l = Line((28.9, 7.0), (31.2, 17.0), (1, -0.2)); l.block(s, 'metal', 0, l.L, -1.3, 1.3, 11.6, 14.4, 0xe9ebec, 'az')
for i in range(5): l.block(s, 'glass', 1.2 + i * 1.7, 2.3 + i * 1.7, 1.3, 1.32, 12.5, 13.6, WIN, 'i'); l.block(s, 'glass', 1.2 + i * 1.7, 2.3 + i * 1.7, -1.32, -1.3, 12.5, 13.6, WIN, 'o')
# the wooden terrace on the roof, its round bench, its walk to the ball
WD = [(7.4, 5.2), (10.6, 2.2), (17.4, 2.0), (19.8, 4.6), (14.6, 7.0), (9.6, 9.4)]; tiles(s, 'boards', Polygon(WD), R + 0.14, 2.6, 0xa9764f, 1); [l.block(s, 'wood', 0, l.L, -0.1, 0, R, R + 0.14, 0x86593a, 'ib') for l in sides(WD)]; tiles(s, 'boards', Polygon([(19.3, 4.0), (23.6, 5.6), (23.1, 7.0), (18.6, 5.2)]), R + 0.13, 2.6, 0xa9764f, 1)
s.lathe('wood', 13.0, 5.0, [(1.5, R + 0.1), (1.5, R + 0.6), (1.0, R + 0.6), (1.0, R + 0.16)], 0xd9c4a6, 16, cap=False); [wall((13 + 1.4 * a, 5 + 1.4 * b), (13 + 1.4 * c, 5 + 1.4 * d), (13 + 9 * (a + c), 5 + 9 * (b + d)), R + 0.6, R - 0.2) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
# on the roof: panels in rows along the plaza and over the car park's side, a long roof light, machines
SOL = [Polygon([(53.8, 4), (57.6, 4), (67.6, 47), (55.5, 49.5), (52.6, 39), (57.5, 38), (55, 27), (50.4, 12)]), Polygon([(-18.4, 37.6), (-4.4, 8.8), (0.4, 9.8), (-1.6, 16), (-3.4, 24), (-1.8, 32), (1.0, 40), (-2.4, 45.2)])]
a5 = math.atan2(41.6, 10.4) - math.pi / 2; a6 = math.atan2(33.5, -16.2) - math.pi / 2; rot = lambda a: (lambda u, v: (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)))
for q, a in zip(SOL, (a5, a6)):
    g = rot(a); c, d = math.cos(a), math.sin(a); inv = Polygon([(p[0] * c + p[1] * d, -p[0] * d + p[1] * c) for p in q.exterior.coords]); a0, b0, a1, b1 = inv.bounds; sk = kit('sun')
    for v in np.arange(b0, b1, 1.55):
        for u in np.arange(a0, a1, 1.72):
            r = box(u, v, u + 1.66, v + 1.0)
            if inv.contains(r) and rnd.random() < 0.965: sk.face('paint', [(*g(u, v), R + 0.42), (*g(u + 1.66, v), R + 0.42), (*g(u + 1.66, v + 1.0), R + 0.16), (*g(u, v + 1.0), R + 0.16)], dim(SOLAR, 0.88 + 0.24 * rnd.random()), (0, 0, 1))
skylight([(51.2, 13.5), (54.6, 27.5), (53.0, 27.9), (49.6, 13.9)], R, 0.7, 0.45)
for u, v, w_, d, h in ((24, 52, 5.2, 2.4, 1.5), (31.5, 53.5, 1.4, 1.4, 1.2), (37, 52.5, 1.2, 1.2, 1.7), (16, 55, 1.6, 1.6, 1.0), (45, 50, 1.4, 1.4, 1.1)): s.box('metal', u, u + w_, v, v + d, R, R + h, 0xb4babf, 'b'); [s.lathe('metal', u + 0.9 + i * 1.7, v + d / 2, [(0.62, R + h), (0.62, R + h + 0.18), (0.0, R + h + 0.1)], 0x6d7379, 12, cap=False) for i in range(3) if w_ > 4]
# before the plaza's glass: the old brick wall left standing, the white board with the red word on its steel frame
o = plaza.shifted(4.6); a, b = sorted((plaza.at(61.5, 11.2), plaza.at(64.9, 22.9))); g0 = min(land(*o.p(x)) for x in (a, b)) - 0.4
ho = [(a + 1.5, a + 3.1, F + 0.0, F + 3.2), (a + 5.0, a + 6.6, F + 0.0, F + 3.2), (a + 8.5, a + 10.1, F + 0.0, F + 3.2)]
for O, w_ in ((0.3, 1), (-0.3, -1)):
    ll = o if w_ > 0 else Line(o.a, o.b, o.I[:2]); xs = [a, *[q for h in ho for q in h[:2]], b]
    for p, q in zip(xs[::2], xs[1::2]): skin(ll, 'brick', p, q, g0, 5.4, BRICK, 0.3, 1.6, (1.8, 3.6), 0.09)
    for p, q, y, z in ho: skin(ll, 'brick', p, q, z, 5.4, BRICK, 0.3, 1.6, (), 0.09); skin(ll, 'brick', p, q, g0, y, BRICK, 0.3, 1.6, (), 0.09)
for p, q, y, z in ho: s.face('brick', [o.P(p, -0.3, y), o.P(p, 0.3, y), o.P(p, 0.3, z), o.P(p, -0.3, z)], dim(BRICK, 0.8), o.E); s.face('brick', [o.P(q, -0.3, y), o.P(q, 0.3, y), o.P(q, 0.3, z), o.P(q, -0.3, z)], dim(BRICK, 0.8), o.W); s.face('brick', [o.P(p, -0.3, z), o.P(q, -0.3, z), o.P(q, 0.3, z), o.P(p, 0.3, z)], dim(BRICK, 0.6), (0, 0, -1)); s.face('stone', [o.P(p, -0.3, y), o.P(q, -0.3, y), o.P(q, 0.3, y), o.P(p, 0.3, y)], 0xb7aaa0, (0, 0, 1))
for x, w_ in ((a, o.W), (b, o.E)): s.face('brick', [o.P(x, -0.3, g0), o.P(x, 0.3, g0), o.P(x, 0.3, 5.4), o.P(x, -0.3, 5.4)], dim(BRICK, 0.9), w_)
o.block(s, 'stone', a - 0.06, b + 0.06, -0.36, 0.36, 5.4, 5.55, 0xb7aaa0, 'b'); both(o.p(a, 0.3), o.p(b, 0.3), o.n, 5.5); both(o.p(a, -0.3), o.p(b, -0.3), o.n, 5.5); both(o.p(a, -0.3), o.p(a, 0.3), o.W[:2], 5.5); both(o.p(b, -0.3), o.p(b, 0.3), o.E[:2], 5.5)
o.block(s, 'paint', a - 0.4, b + 0.4, 0.02, 0.24, 6.3, 9.2, 0xf4f3f0, ''); letters(s, o, (a + b) / 2, 6.75, 'AHHAA', 1.95, RED, 0.25, 'paint', 0.1, HEAVY, space=1.12)
for x in np.arange(a + 0.4, b, (b - a - 0.8) / 4 - 0.001): s.bar('paint', o.P(x, -0.1, 5.5), o.P(x, -0.1, 9.0), 0.12, 0.12, STEEL, 'az'); s.bar('paint', o.P(x, -0.1, 8.4), plaza.P(x, 0.1, 8.4), 0.08, 0.08, STEEL, 'az')
# the rocket on the plaza, as tall as the house
u, v = uv(2108.5, 3191.5); g = land(u, v); GREY = 0x8d9299
for y0, y1, c in ((0, 4.4, 0xdcdedf), (4.4, 6.0, GREY), (6.0, 6.3, RED), (6.3, 8.7, 0xf2f2f0), (8.7, 9.0, RED), (9.0, 11.3, 0xf2f2f0), (11.3, 11.6, RED)): s.lathe('paint', u, v, [(1.35, g + y0), (1.35, g + y1)], c, 18, cap=False)
s.lathe('paint', u, v, [(1.35, g + 11.6), (1.55, g + 12.2), (1.55, g + 14.4), (1.28, g + 15.8), (0.72, g + 17.0), (0.0, g + 17.6)], 0xf2f2f0, 18, cap=False)
for i, a in enumerate((0.55, 2.12, 3.69, 5.26)):
    x, z = u + 1.95 * math.cos(a), v + 1.95 * math.sin(a); s.lathe('paint', x, z, [(0.62, g), (0.62, g + 1.2)], 0xdcdedf, 12, cap=False); s.lathe('paint', x, z, [(0.6, g + 1.2), (0.6, g + 3.4)], GREY, 12, cap=False); s.lathe('paint', x, z, [(0.6, g + 3.4), (0.42, g + 4.3), (0.0, g + 4.9)], 0xf2f2f0, 12, cap=False)
post(u, v, 2.2, 2.2, g + 14); post(u, v, 2.2, 2.2, g + 14, (0.7071, 0.7071))
def bent(text, h, y, col, R0, face):
    """Letters round the rocket, one after another."""
    w = [width(c, h, HEAVY) * 1.12 for c in text]; x = -sum(w) / 2
    for c, q in zip(text, w): a = face - (x + q / 2) / R0; l = Line((u + R0 * math.cos(a) + 2 * math.sin(a), v + R0 * math.sin(a) - 2 * math.cos(a)), (u + R0 * math.cos(a) - 2 * math.sin(a), v + R0 * math.sin(a) + 2 * math.cos(a)), (math.cos(a), math.sin(a))); letters(s, l, 2.0, y, c, h, col, 0.05, 'paint', 0.0, HEAVY); x += q
for a in (0.0, math.pi): bent('AHHAA', 0.62, g + 9.8, RED, 1.35, a); bent('esa', 0.75, g + 12.9, 0x2f5f9a, 1.55, a)
# (the survey's house is of the old plan: its walls stand up to 14 m out by the corner, along the promenade and before the plaza)
OLD = unary_union([box(-13.4, -5.6, 60, 1), box(-13.4, 0, -4, 5), box(57.5, -4.5, 74.6, 10.5), Polygon([(58, 8), (62.4, 8), (73.6, 47), (73.6, 54.5), (66, 54.5)])])
H.hide = unary_union([H.poly.buffer(0.7, join_style=2), OLD]).buffer(0.01)
print('laid', len(H.shops), 'shops')
GLOSS['concrete'] = (0.5, 5)                                             # (its floor is sealed concrete)
H.bright, H.small, H.dots = 0.38, 1, 1024
finish(power=1.3, free=H.hide.buffer(0.4))
