"""Doma laukums, the square before Riga cathedral: its granite setts in fields between bands of rose ones, the old iron lamps, and the two houses that make it a square:
the Riga Bourse of 1855, a Venetian palace of terracotta with arcades and pairs of round-headed windows, and the grey stone Radio house of 1913 with its coffered niche.
Plans and heights are the city's own 3D model (ground 5.8, the Bourse's eave 26, the Radio house's gable 34), the fronts were read off street photographs pulled square.

    /tmp/bv/bin/python tools/riga/blender/domalaukums.py
"""
import math

import shapely
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

from riga import GOLD, M, Kit, Site, dim, mixed, steps
import parts
from brickwork import big, brickwork, ring_, small
from flatwork import gone, letters
from squarekit import drape

parts.hold(0.9)
O = (400.0, 205.0)
S = Site('domalaukums', O, 5.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0, f); q = t.small()       # u to the east, v to the south, from the square's middle
FOOT = 5.0; PI = math.pi
W_ = brickwork(S, t, FOOT=FOOT); wall, statue = W_.wall, W_.statue
w = lambda x, z: (x - O[0], z - O[1])
TER, STONE, OAK, GLASS, NIGHT = 0xc8733e, 0xb5aea6, 0xb1813f, 0x587482, 0x3b4048
TL, TD = dim(TER, 1.09), dim(TER, 0.93)


def flag(F, s, y, h=1.7):
    """The flag of Latvia on a slanting pole: dark red, a narrow band of white, dark red."""
    F.kf.bar('paint', F.P(s, 0.05, y), F.P(s, 1.5, y + 2.0), 0.05, 0.05, 0x5b4a3c); red = 0x8a1f33
    a, b = (lambda e, c: (F.P(s + 0.1 * math.sin(3 * c), 0.35 + 1.05 * e, 0)[0], F.P(s + 0.1 * math.sin(3 * c), 0.35 + 1.05 * e, 0)[1], y + 0.4 + 1.4 * e - h * c)), (F.d[0], F.d[1], 0)
    for c0, c1, col in ((0, 0.4, red), (0.4, 0.6, 0xf1ece4), (0.6, 1.0, red)):
        for g in (1, -1): F.kf.face('paint', [a(0, c0), a(1, c0), a(1, c1), a(0, c1)], col, (b[0] * g, b[1] * g, 0))


def arched(F, s, wd, y0, y1, d=0.32, tone=GLASS, arch=0.2, col=TL, frame=OAK, tracery=False, lit=False):
    """A round-headed window: its glass deep in the wall, a frame of oak, an arch that stands out round its head."""
    o = F.cut(s, wd, y0, y1, 'round', wd / 2, d); F.pane(o, o['s0'], o['s1'], y0, y1, d, 0xffdca0 if lit else tone, 'lamp' if lit else 'glass', lit); sp = y1 - wd / 2; b = 0.07 if wd < 1.9 else 0.1
    F.bars(o, d, d - 0.09, frame, [(s, b)] if wd < 1.9 else [(s - wd / 6, b), (s + wd / 6, b)], [(sp - (0.0 if wd > 1.9 else 0.35), b)] + ([(y0 + (sp - y0) * 0.45, 0.05)] if wd > 1.4 else []), 0.09, 'wood')
    ring_(F, s, sp, wd / 2 + 0.02, wd / 2 + arch, 0, PI, 0.09, col, 9 if wd > 1.9 else 7)
    if tracery:
        small(F); r = wd * 0.15
        for x, y in ((0, sp + wd * 0.29), (-wd * 0.27, sp + wd * 0.13), (wd * 0.27, sp + wd * 0.13)): ring_(F, s + x, y, r - 0.06, r, 0, 2 * PI, -d + 0.1, frame, 10, 'wood')
        big(F)
    return o


def roof(P, d, y0, y1, col, over=0.55, hole=None):
    """A low roof of sheet over an outline P (its walls' own order: the outside on the left): sides that rise over d metres, flat inside; hole: a yard, its floor's height."""
    G = Polygon(P); g = 1 if G.exterior.is_ccw else -1; E = []
    def at(e):
        n = len(P); L = []
        for i in range(n): a, b = P[i], P[(i + 1) % n]; l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); nn = (-u[1] * g, u[0] * g); L.append(((a[0] + nn[0] * e, a[1] + nn[1] * e), u))
        out = []
        for i in range(n):
            (p, u), (r, v) = L[i - 1], L[i]; c = u[0] * v[1] - u[1] * v[0]
            out.append(r if abs(c) < 0.05 else (lambda m: (p[0] + u[0] * m, p[1] + u[1] * m))(((r[0] - p[0]) * v[1] - (r[1] - p[1]) * v[0]) / c))
        return out
    A, B = at(-over), at(d); n = len(P)
    for i in range(n):
        j = (i + 1) % n; a, b = P[i], P[j]; nn = ((b[1] - a[1]) * g, -(b[0] - a[0]) * g); k.face('concrete', [(*S.uv(A[i]), y0), (*S.uv(A[j]), y0), (*S.uv(B[j]), y1), (*S.uv(B[i]), y1)], dim(col, 0.96 + 0.02 * (i % 3)), (nn[0], nn[1], math.hypot(*nn) * 2))
    top = Polygon(B)
    if hole:
        H, y = Polygon(hole[0]), hole[1]; top = top.difference(H); drape(S, k, H, 0x8c8f94, 'concrete', 30, y=y); c = list(H.exterior.coords)[:-1]; m = H.centroid
        for a, b in zip(c, c[1:] + c[:1]): k.face('plaster', [(*S.uv(a), y), (*S.uv(b), y), (*S.uv(b), y1), (*S.uv(a), y1)], hole[2], (m.x - (a[0] + b[0]) / 2, m.y - (a[1] + b[1]) / 2, 0))
    drape(S, k, top, col, 'concrete', 40, y=y1, tone=0.0)


def plain(P, y1, col, rows, every=3.1, wd=1.1, blind=(), foot=0.9):
    """The sides nobody comes to see: smooth walls along points P with rows of windows (y0, y1)."""
    for i, (a, b) in enumerate(zip(P, P[1:])):
        F = wall(w(*a), w(*b), y1, FOOT, col, 'plaster', foot=foot, seed=i); n = 0 if i in blind or F.L < 3.2 else round((F.L - 0.6) / every)
        for j in range(n):
            for y, e in rows: F.win(F.L * (j + 0.5) / n, wd, y, e, (2, 2), frame=0xe9e2d6, depth=0.16, case=0.0, sill=dim(col, 1.1), curtain=False)
        F.box('stone', 0, F.L, 0, 0.08, FOOT, 6.5, STONE, 'blr'); F.string(0, F.L, y1 - 0.45, dim(col, 1.06), 0.42, 0.3); F.done(ends='', cap=False)


# ---------------------------------------------------------------- the Riga Bourse
BA, BB, BC, BD = (357.1, 184.4), (398.3, 184.5), (403.2, 179.5), (403.1, 147.1)
def bourse():
    Y = (FOOT, 6.9, 12.3, 16.4, 26.0)
    def cellar(F, s): [F.quad('glass', [(s + x - 0.5, 0.15, 6.05), (s + x + 0.5, 0.15, 6.05), (s + x + 0.5, 0.15, 6.5), (s + x - 0.5, 0.15, 6.5)], NIGHT, F.dirs()[0]) for x in (-0.65, 0.65)]
    def pier(F, x, h=0.62, top=12.1, y=9.5):
        """A pier of the ground floor: its foot, its head, a carved roundel."""
        F.box('plaster', x - h, x + h, 0, 0.22, 7.5, top - 0.35, TD, 'bt'); F.box('plaster', x - h - 0.1, x + h + 0.1, 0, 0.32, 6.9, 7.5, TL, 'b'); F.box('plaster', x - h - 0.1, x + h + 0.1, 0, 0.32, top - 0.35, top, TL, ''); ring_(F, x, y, 0.24, 0.42, 0, 2 * PI, 0.27, TL, 10); small(F); ring_(F, x, y, 0, 0.16, 0, 2 * PI, 0.29, TL, 6); big(F)
    def relief(F, x, y, i, h=1.95):
        """A figure in high relief on its panel between two bays."""
        F.box('plaster', x - 0.62, x + 0.62, 0, 0.14, y - 0.12, y + h + 0.45, TL, 'b'); p = F.P(x, 0.2, 0); statue(i, *p[:2], y, h, F.n, dim(TER, 1.16), 'plaster', 210, to=q)
    def courses(F, y, h=0.62, p=0.42, teeth=True):
        """A heavy string course, small blocks under it."""
        small(F); [F.box('plaster', s, s + 0.16, 0, 0.24, y + h * 0.16, y + h * 0.42, TD, 't') for s in [0.1 + 0.36 * i for i in range(int(F.L / 0.36))]] if teeth else None; big(F)
    def crown(F, xs, pairs, wd=1.5):
        """The main floor: half columns on tall feet between the bays, pairs (or three) of high round-headed windows, the entablature and the bracketed cornice."""
        for x in xs:
            F.box('plaster', x - 0.5, x + 0.5, 0, 0.42, 16.4, 17.55, TL, 'b'); p = F.P(x, 0.1, 0); k.lathe('plaster', *p[:2], [(0.44, 17.55), (0.42, 17.7), (0.34, 17.8), (0.34, 19.4), (0.29, 23.0)], TER, 9, cap=False); k.lathe('plaster', *p[:2], [(0.3, 23.0), (0.36, 23.1), (0.34, 23.3), (0.52, 23.75)], TL, 8, cap=False); F.box('plaster', x - 0.5, x + 0.5, 0, 0.6, 23.72, 23.9, TL, '')
        for c, off in pairs:
            for i, x in enumerate(off): arched(F, c + x, wd, 17.6, 21.7, 0.34, 0x7f9fac, lit=(int(c * 7) + i) % 11 == 0)
            for a, b in zip(off, off[1:]): p = F.P(c + (a + b) / 2, 0.02, 0); f.lathe('plaster', *p[:2], [(0.2, 17.6), (0.13, 17.8), (0.12, 20.55), (0.22, 20.9), (0.22, 21.0)], TL, 7, cap=False)
            h = max(abs(x) for x in off) + wd / 2 + 0.2; F.box('plaster', c - h, c + h, 0, 0.08, 17.42, 17.6, TL, 'b'); F.box('plaster', c - h, c + h, 0, 0.05, 22.35, 23.15, TL, '')
        small(F); n = int(F.L / 0.72); [F.box('plaster', s - 0.12, s + 0.12, 0.3, 0.95, 24.86, 25.2, TD, 't') for s in [F.L * (i + 0.5) / n for i in range(n)]]; big(F)
    # the front to the square: seven bays and a narrow one
    G, F, H, U = (wall(w(*BA), w(*BB), y1, y0, TER, 'plaster', foot=0.95, seed=i) for i, (y0, y1) in enumerate(zip(Y, Y[1:]))); L = F.L; c = [2.62 + 5.45 * i for i in range(7)]; xs = [0.55] + [c[i] + 2.725 for i in range(7)] + [L - 0.62]; G.done(ends='', cap=False)
    for i, s in enumerate(c):
        if i in (0, 3, 6):
            o = arched(F, s, 2.4, 6.9, 11.1, 0.42, arch=0.42, tracery=True); F.box('wood', s - 1.2, s + 1.2, -0.42, -0.26, 6.9, 9.72, OAK, 'blr'); F.box('wood', s - 1.2, s + 1.2, -0.42, -0.2, 9.72, 9.92, dim(OAK, 0.9), 'lr'); small(F)
            for g in (-1, 1): F.box('wood', s + g * 0.6 - 0.44, s + g * 0.6 + 0.44, -0.26, -0.22, 7.15, 8.1, dim(OAK, 1.1), ''); F.box('wood', s + g * 0.6 - 0.44, s + g * 0.6 + 0.44, -0.26, -0.22, 8.3, 9.5, dim(OAK, 1.1), ''); F.box('paint', s + g * 0.12 - 0.03, s + g * 0.12 + 0.03, -0.26, -0.18, 8.0, 8.5, GOLD, '')
            F.quad('wood', [(s - 0.02, -0.215, 6.9), (s + 0.02, -0.215, 6.9), (s + 0.02, -0.215, 9.7), (s - 0.02, -0.215, 9.7)], dim(OAK, 0.45), F.dirs()[0]); big(F); wd = 1.75 if i == 6 else 1.45; g = W_.ground(*F.P(s, 0, 0)[:2]); a, b = F.P(s - wd, 0.22, 0), F.P(s + wd, 0.22, 0)
            steps(S, k, (a[0] + O[0], a[1] + O[1]), (b[0] + O[0], b[1] + O[1]), 1.75, g, 6.9, dim(STONE, 1.02), 0.17, 'stone', True, 0.02, 0.6)
            for sg in (-1, 1): F.box('stone', *sorted((s + sg * wd, s + sg * (wd + 0.02))), 0, 0.22, FOOT, 6.9, STONE, 'b')
        else: arched(F, s, 2.3, 7.55, 11.1, 0.4, arch=0.42, tracery=True); F.box('plaster', s - 1.45, s + 1.45, 0, 0.12, 7.38, 7.55, TL, 'b'); cellar(F, s)
        F.box('plaster', s - 0.17, s + 0.17, 0, 0.2, 11.0, 11.62, TL, '')
    s = c[6] + 4.2; arched(F, s, 0.85, 8.0, 10.2, 0.25, NIGHT, 0.14); F.quad('glass', [(s - 0.3, 0.012, 10.75), (s + 0.3, 0.012, 10.75), (s + 0.3, 0.012, 11.35), (s - 0.3, 0.012, 11.35)], NIGHT, F.dirs()[0])
    for x in xs: pier(F, x)
    F.done(ends='', cap=False); courses(H, 12.1, 0.62, 0.4)
    for i, s in enumerate(c): [arched(H, s + x, 1.15, 12.95, 14.72, 0.26, NIGHT if (i + (x > 0)) % 4 else GLASS, 0.16, lit=(i * 3 + (x > 0)) % 9 == 4) for x in (-0.87, 0.87)]; H.box('plaster', s - 1.75, s + 1.75, 0, 0.06, 15.15, 15.7, TL, '')
    arched(H, c[6] + 4.2, 0.8, 13.0, 14.6, 0.25, NIGHT, 0.14)
    for i, x in enumerate(xs[1:-1]): relief(H, x, 13.0, i)
    for x in (xs[0], xs[-1]): H.box('plaster', x - 0.5, x + 0.5, 0, 0.14, 12.7, 15.9, TL, 'b')
    H.done(ends='', cap=False); courses(U, 16.0, 0.62, 0.5); crown(U, xs, [(s, (-1.02, 1.02)) for s in c]); arched(U, c[6] + 4.2, 0.75, 19.3, 21.1, 0.25, NIGHT, 0.14); U.done(ends='', cap=False); [flag(F, s, 10.6) for s in (c[3] - 2.0, c[6] - 2.1)]
    # the cut corner: three windows over a long iron balcony, a great arch below
    G, F, H, U = (wall(w(*BB), w(*BC), y1, y0, TER, 'plaster', foot=0.95, seed=i + 5) for i, (y0, y1) in enumerate(zip(Y, Y[1:]))); L = F.L; m = L / 2; G.done(ends='', cap=False); arched(F, m, 2.5, 7.5, 11.1, 0.4, arch=0.42, tracery=True); F.box('plaster', m - 1.5, m + 1.5, 0, 0.12, 7.32, 7.5, TL, 'b'); cellar(F, m)
    for g in (-1, 1): ring_(F, m + g * 2.45, 10.6, 0.0, 0.34, 0, 2 * PI, 0.03, GLASS, 12, 'glass'); ring_(F, m + g * 2.45, 10.6, 0.34, 0.56, 0, 2 * PI, 0.1, TL, 12); F.box('plaster', *sorted((m + g * m, m + g * (m - 0.45))), 0, 0.16, 6.9, 12.1, TD, 'b'); ring_(H, m + g * 2.05, 13.95, 0.0, 0.9, 0, 2 * PI, 0.05, TD, 14); ring_(H, m + g * 2.05, 13.95, 0.74, 0.95, 0, 2 * PI, 0.1, TL, 14); small(H); ring_(H, m + g * 2.05, 13.95, 0.25, 0.42, 0, 2 * PI, 0.11, TL, 8); big(H)
    F.done(ends='', cap=False); courses(H, 12.1, 0.62, 0.4); arched(H, m, 1.3, 12.95, 14.9, 0.26, NIGHT, 0.24); H.done(ends='', cap=False); crown(U, (0.42, L - 0.42), [(m, (-2.0, 0, 2.0))], 1.55); U.done(ends='', cap=False)
    F = U; F.box('stone', 0.2, L - 0.2, 0, 1.25, 16.25, 16.5, TL, ''); F.box('plaster', 0.4, L - 0.4, 0, 0.95, 16.0, 16.25, TD, 't')
    for x in (0.9, 2.6, L - 2.6, L - 0.9): F.box('plaster', x - 0.14, x + 0.14, 0, 0.8, 15.4, 16.0, TL, 't')
    I = 0x35413f; F.box('metal', 0.22, L - 0.22, 1.15, 1.23, 17.45, 17.53, I, ''); small(F); [F.box('metal', a, a + 0.04, 1.17, 1.21, 16.5, 17.45, I, 'tb') for a in [0.25 + 0.2 * i for i in range(int((L - 0.5) / 0.2) + 1)]]; [F.box('metal', *((0.22, 0.28) if g else (L - 0.28, L - 0.22)), 0, 1.2, y, y + 0.06, I, '') for g in (0, 1) for y in (16.6, 17.45)]; F.box('metal', 0.25, L - 0.25, 1.16, 1.22, 16.95, 17.0, I, 'lr'); big(F)
    # the front to the street: five great arches of the old hall behind a flight of steps
    G, F, U = (wall(w(*BC), w(*BD), y1, y0, TER, 'plaster', foot=0.95, seed=i + 9) for i, (y0, y1) in enumerate(((FOOT, 6.9), (6.9, 16.4), (16.4, 26.0)))); L = F.L; xs = [0.5] + [3.35 + 5.35 * i for i in range(6)] + [L - 0.5]; c = [(a + b) / 2 for a, b in zip(xs[1:-1], xs[2:-1])]; G.done(ends='', cap=False)
    for i, s in enumerate(c):
        o = F.cut(s, 3.7, 6.92, 14.9, 'round', 1.85, 0.6); F.pane(o, o['s0'], o['s1'], 6.92, 14.9, 0.6, 0x5d7680, 'glass'); F.bars(o, 0.6, 0.46, OAK, [(s - 0.62, 0.12), (s + 0.62, 0.12)], [(10.6, 0.16), (13.05, 0.13)], 0.13, 'wood'); F.box('wood', s - 1.85, s + 1.85, -0.6, -0.44, 6.92, 8.15, dim(OAK, 0.94), 'blr'); ring_(F, s, 13.05, 1.87, 2.38, 0, PI, 0.12, TL, 11); F.box('plaster', s - 0.22, s + 0.22, 0, 0.3, 14.7, 15.6, TL, '')
        small(F); [F.box('wood', s + x - 0.03, s + x + 0.03, -0.6, -0.52, 8.15, 13.0, OAK, 'tb') for x in (-1.23, 0, 1.23)]; [ring_(F, s + x, y, 0.42, 0.52, 0, 2 * PI, -0.5, OAK, 12, 'wood') for x, y in ((0, 14.25), (-1.0, 13.6), (1.0, 13.6))]; [F.box('wood', s + x - 0.5, s + x + 0.5, -0.44, -0.41, 7.1, 8.0, dim(OAK, 1.08), '') for x in (-1.23, 0, 1.23)]; big(F)
        if i == 0: F.box('plaster', s - 1.95, s + 1.95, 0, 0.1, 6.9, 8.2, TER, 'b'); cellar(F, s)
    arched(F, 1.9, 0.85, 8.0, 10.2, 0.25, NIGHT, 0.14); arched(F, 1.9, 0.8, 13.0, 14.6, 0.25, NIGHT, 0.14)
    for i, x in enumerate(xs): pier(F, x, 0.62 if 0 < i < len(xs) - 1 else 0.4, 12.95, 10.6); relief(F, x, 13.35, i + 2, 1.9) if 0 < i < len(xs) - 1 else None
    F.done(ends='', cap=False); courses(U, 16.0, 0.62, 0.5); crown(U, xs, [(s, (-1.02, 1.02)) for s in c]); arched(U, 1.9, 0.75, 19.3, 21.1, 0.25, NIGHT, 0.14); U.done(ends='', cap=False)
    a, b = F.P(xs[2] - 0.7, 0.32, 0), F.P(xs[6] + 0.7, 0.32, 0); g = min(W_.ground(*a[:2]), W_.ground(*b[:2])); steps(S, k, (a[0] + O[0], a[1] + O[1]), (b[0] + O[0], b[1] + O[1]), 1.9, g, 6.9, dim(STONE, 1.02), 0.18, 'stone', True, 0.02, 0.6)
    # the mouldings go round the corners in one
    e = lambda a, b, m: (a[0] + (b[0] - a[0]) * m / math.dist(a, b), a[1] + (b[1] - a[1]) * m / math.dist(a, b)); R = [(357.1, 183.8), BA, BB, BC, BD, e(BD, (371.4, 152.8), 0.6)]; course = lambda y, h, p: [(o, y + v) for o, v in ((0, 0), (0.08, 0.02), (0.12, h * 0.3), (p * 0.8, h * 0.45), (p, h * 0.6), (p, h * 0.85), (0, h))]
    t.mould([w(*p) for p in R], [(0.14, FOOT), (0.14, 6.2), (0.14, 6.75), (0.21, 6.75), (0.21, 6.9), (0, 6.92)], STONE, False, 'stone'); t.mould([w(*p) for p in R[:4] + [e(BC, BD, 0.5)]], course(12.1, 0.62, 0.4), TL, False); t.mould([w(*p) for p in R], course(16.0, 0.62, 0.5), TL, False)
    t.mould([w(*p) for p in R], [(o, 23.85 + v) for o, v in ((0, 0), (0.42, 0), (0.42, 0.3), (0.5, 0.34), (0.5, 0.4), (0.34, 0.42), (0.34, 1.05), (0.44, 1.1), (0.5, 1.3), (1.0, 1.36), (1.05, 1.7), (1.2, 2.0), (1.2, 2.12), (0, 2.2))], TL, False)
    # its other sides, the long wing behind, the roof
    P = [BD, (371.4, 152.8), (366.7, 127.0), (360.2, 127.9), (362.1, 147.3), (364.4, 161.3), (357.1, 183.8), BA]; plain(P, 26.0, 0xd08e6c, ((7.6, 9.9), (13.0, 14.9), (18.0, 21.2)), 3.6, 1.2)
    roof([BA, BB, BC, BD, (363.3, 154.3), (364.4, 161.3)][::-1], 7.0, 26.0, 28.7, 0x8f7a74, 0.4, ([(375, 163), (393, 160), (393, 172.5), (375, 172.5)], 26.6, 0xd08e6c)); roof([(371.4, 152.8), (366.7, 127.0), (360.2, 127.9), (363.3, 154.3)], 2.4, 26.0, 28.2, 0x93807a, 0.3)


# ---------------------------------------------------------------- the Radio house
RC, RA, RB = (422.1, 191.7), (431.3, 202.0), (461.2, 215.0)
def radio():
    G_, GL_, DK = 0xc6b9a2, 0xd3c8b3, 0xa79c8b; pane = 0x5e7f92
    along = lambda s: (RA[0] + (RB[0] - RA[0]) * s / 32.6, RA[1] + (RB[1] - RA[1]) * s / 32.6); N0 = lambda F: F.dirs()[0]
    def dark(F, s, wd, y0, y1, col=NIGHT): F.quad('glass', [(s - wd / 2, 0.095, y0), (s + wd / 2, 0.095, y0), (s + wd / 2, 0.095, y1), (s - wd / 2, 0.095, y1)], col, N0(F))
    def grooves(F, y0, y1, gaps, s1=None):
        """The joints between its courses of cut stone."""
        small(F); s1 = s1 or F.L; E = [0.0] + [e for g in gaps for e in g] + [s1]
        for i in range(int((y1 - y0) / 0.52) + 1):
            y = y0 + 0.52 * i
            for a, b in zip(E[::2], E[1::2]):
                if b - a > 0.1: F.quad('stone', [(a, 0.012, y), (b, 0.012, y), (b, 0.012, y + 0.055), (a, 0.012, y + 0.055)], dim(G_, 0.72), N0(F))
        big(F)
    # the long front: nine windows a floor
    a, b = w(*RA), w(*along(25.0)); A, F, U = (wall(a, b, y1, y0, G_, 'stone', foot=0.95, seed=i) for i, (y0, y1) in enumerate(((FOOT, 8.4), (8.4, 13.5), (13.5, 27.0)))); c = [2.45 + 2.47 * i for i in range(9)]
    [dark(A, s, 1.15, 6.75, 7.75, 0x46677f if i == 7 else NIGHT) for i, s in enumerate(c)]; A.string(0, A.L, 8.2, GL_, 0.2, 0.14, 'stone'); A.done(ends='', cap=False)
    for i, s in enumerate(c): F.win(s, 1.32, 9.6, 13.0, (2, 3), frame=0x4a453f, fw=0.07, mull=0.08, depth=0.34, tone=0x4d5f6b, sill=None, curtain=False, lit=i % 5 == 3); F.box('stone', s - 0.6, s + 0.6, 0, 0.07, 9.0, 9.42, GL_, 'b'); F.box('stone', s - 0.75, s + 0.75, 0, 0.12, 9.42, 9.6, GL_, 'b')
    grooves(F, 8.75, 13.0, [(s - 0.7, s + 0.7) for s in c]); F.done(ends='', cap=False)
    for i, s in enumerate(c):
        for y0, y1 in ((15.0, 17.9), (19.8, 22.7)): U.win(s, 1.32, y0, y1, (2, 2), frame=0x3f4a55, fw=0.07, mull=0.08, depth=0.26, tone=pane, sill=None, curtain=False, lit=(i * 5 + int(y0)) % 13 == 2)
        U.box('stone', s - 0.72, s + 0.72, 0, 0.1, 14.1, 14.85, GL_, 'b'); U.box('stone', s - 0.8, s + 0.8, 0, 0.2, 19.5, 19.75, GL_, ''); U.box('stone', s - 0.6, s + 0.6, 0, 0.12, 18.95, 19.5, dim(G_, 0.96), 't'); small(U); [U.box('stone', s + x - 0.05, s + x + 0.05, 0.1, 0.15, 14.2, 14.75, DK, 'tb') for x in (-0.5, -0.25, 0, 0.25, 0.5)]; big(U)
    for i, s in enumerate([0.75, *[c[i] + 1.235 for i in range(8)], 23.7]):
        h = 0.5; U.box('stone', s - h, s + h, 0, 0.13, 13.95, 23.3, dim(G_, 1.03), 'bt'); U.box('stone', s - h - 0.05, s + h + 0.05, 0, 0.22, 23.3, 24.1, GL_, ''); small(U); [ring_(U, s + x, 23.72, 0.0, 0.17, 0, 2 * PI, 0.27, dim(GL_, 1.06), 6, 'stone') for x in (-0.33, 0.33)]; big(U)
    U.ys += [24.56, 25.3, 26.05]; U.string(0, U.L, 24.1, GL_, 0.42, 0.26, 'stone'); small(U); [U.box('stone', s, s + 0.2, 0.1, 0.42, 26.32, 26.72, GL_, 't') for s in [0.2 + 0.52 * i for i in range(48)]]; big(U)
    F_, U.k = U.k, U.kf; letters(U, 12.3, 25.0, 'L A T V I J A S   R A D I O', 0.85, 0x75614b, 0.09, 'paint'); U.k = F_; U.pipe(24.6, 6.0, 26.2, 0x7a7468); U.done(ends='', cap=False)
    # the taller part at its end, a porch on two columns
    d = ((RB[0] - RA[0]) / 32.6, (RB[1] - RA[1]) / 32.6); n = (-d[1], d[0]); a, b = along(25.0), RB; a, b = [(p[0] + n[0] * 0.45, p[1] + n[1] * 0.45) for p in (a, b)]; A, F = (wall(w(*a), w(*b), y1, y0, G_, 'stone', foot=0.95, seed=i + 4) for i, (y0, y1) in enumerate(((FOOT, 11.3), (11.3, 27.0)))); L = F.L; c = [L / 2 + x for x in (-2.2, 0, 2.2)]
    for s in (c[0] - 0.35, c[2] + 0.35): A.win(s, 0.95, 8.2, 10.2, (2, 2), frame=0x3f4a55, depth=0.26, tone=0x4d5f6b, sill=GL_, curtain=False)
    m = L / 2; o = A.cut(m, 1.9, FOOT, 10.0, None, 0, 0.8); A.pane(o, o['s0'], o['s1'], FOOT, 10.0, 0.8, 0x6b4a38, 'wood'); small(A); [A.box('wood', m + g * 0.47 - 0.36, m + g * 0.47 + 0.36, -0.8, -0.74, 6.2, 8.2, 0x7d5a45, '') for g in (-1, 1)]; A.box('glass', m - 0.85, m + 0.85, -0.8, -0.76, 8.6, 9.8, 0x4d5f6b, 'lrtb'); big(A)
    for g in (-1, 1): p = A.P(m + g * 1.38, 0.72, 0); t.column(*p[:2], 5.6, 10.2, 0.27, GL_, 'doric', 9, 'stone'); A.box('stone', m + g * 1.38 - 0.3, m + g * 1.38 + 0.3, 0, 0.2, FOOT, 10.2, dim(G_, 1.03), 'bt'); S.post(p[0] + O[0], p[1] + O[1], 0.36, 10.2)
    A.box('stone', m - 1.8, m + 1.8, 0, 1.08, 10.2, 10.8, GL_, ''); A.box('stone', m - 1.98, m + 1.98, 0, 1.28, 10.8, 11.1, dim(GL_, 1.03), ''); [A.box('stone', *e, 0, 0.1, FOOT, 6.3, DK, 'b') for e in ((0, m - 1.7), (m + 1.7, L))]; A.done(ends='', cap=False); F.string(0, L, 11.2, GL_, 0.3, 0.14, 'stone')
    for i, s in enumerate(c):
        for j, (y0, y1) in enumerate(((12.0, 14.3), (16.0, 18.05), (19.7, 21.7), (23.2, 25.1))): F.win(s, 0.85, y0, y1, (2, 2), frame=0x3f4a55, fw=0.06, depth=0.26, tone=pane, sill=None, curtain=False, lit=(i + j * 2) % 7 == 3); F.box('stone', s - 0.55, s + 0.55, 0, 0.1, y0 - 0.55, y0 - 0.1, GL_, 'b') if j < 3 else None
    for s in (c[0] - 1.1, c[0] + 1.1, c[2] - 1.1, c[2] + 1.1): F.box('stone', s - 0.42, s + 0.42, 0, 0.12, 11.6, 24.4, dim(G_, 1.03), 'bt'); F.box('stone', s - 0.5, s + 0.5, 0, 0.24, 24.4, 25.3, GL_, ''); small(F); [ring_(F, s + x, 24.85, 0.0, 0.18, 0, 2 * PI, 0.29, dim(GL_, 1.06), 6, 'stone') for x in (-0.3, 0.3)]; big(F)
    F.mould(0, L, 26.3, [(0, 0), (0.14, 0.08), (0.2, 0.3), (0.95, 0.4), (1.0, 0.7), (0, 0.95)], GL_, 'stone', True); F.done(ends='', cap=False); Z = t.turn(w(*a), math.degrees(math.atan2(d[1], d[0]))); Z.box('stone', 0.15, L - 0.2, -4.0, -0.15, 26.9, 28.8, G_, 'b'); [Z.face('stone', [(x, -0.46, y0), (x, 0, y0), (x, 0, y1), (x, -0.46, y1)], G_, (g, 0, 0)) for x, g in ((0, -1), (L, 1)) for y0, y1 in ((FOOT, 6.5), (6.5, 14.0), (14.0, 27.1))]
    CR = [(0, 0), (0.12, 0.05), (0.16, 0.5), (0.72, 0.56), (0.76, 0.85), (0.95, 1.1), (0.95, 1.3), (0, 1.45)]; e = lambda s: (RC[0] + (RA[0] - RC[0]) * s, RC[1] + (RA[1] - RC[1]) * s)
    socle = [(0.17, FOOT), (0.17, 5.9), (0.17, 6.2), (0.09, 6.28), (0.09, 6.9), (0.09, 7.6), (0.09, 8.05), (0.09, 8.3), (0, 8.3)]; j0, j1 = 0.5 - 1.5 / 13.8, 0.5 + 1.5 / 13.8
    t.mould([w(*RC), w(*e(j0))], socle, dim(G_, 0.97), False, 'stone'); t.mould([w(*e(j1)), w(*RA), w(*along(25.0))], socle, dim(G_, 0.97), False, 'stone', 3.0); t.mould([w(*RC), w(*RA), w(*along(25.0))], [(o, 13.3 + v) for o, v in ((0, 0), (0.16, 0.05), (0.2, 0.22), (0.42, 0.3), (0.45, 0.5), (0, 0.6))], GL_, False, 'stone'); t.mould([w(*e(0.7609)), w(*RA), w(*along(25.0))], [(o, 26.2 + v) for o, v in CR], GL_, False, 'stone')
    # the corner: a porch, a balcony, a niche three storeys high under a coffered half dome, a steep gable
    L = math.dist(RC, RA); deg = math.degrees(math.atan2(RA[1] - RC[1], RA[0] - RC[0])); T = S.turn(k, RC, deg, f); q_ = T.small(); m = L / 2; mk = lambda y1, y0, sd: wall((0, 0), (L, 0), y1, y0, G_, 'stone', to=T, foot=0.95, seed=sd); A, U = mk(13.3, FOOT + 0.01, 7), mk(27.3, 13.3, 8)
    o = A.cut(m, 2.8, FOOT + 0.01, 11.9, None, 0, 1.0); A.pane(o, o['s0'], o['s1'], FOOT + 0.01, 11.9, 1.0, 0x9d7a4e, 'wood'); A.box('glass', m - 1.25, m + 1.25, -1.0, -0.93, 9.95, 11.7, 0x4d5f6b, 'lrtb'); small(A); [A.box('wood', m + x - 0.03, m + x + 0.03, -1.0, -0.9, 9.95, 11.7, 0x6b5038, 'tb') for x in (-0.42, 0.42)]; [A.box('glass', m + g * 0.62 + x - 0.14, m + g * 0.62 + x + 0.14, -1.0, -0.96, y, y + 0.62, 0x4d4a44, 'lrtb') for g in (-1, 1) for x in (-0.2, 0.2) for y in (6.7, 7.5, 8.3)]; A.box('wood', m - 1.4, m + 1.4, -1.0, -0.84, 9.65, 9.95, 0x6b5038, 'lr'); big(A)
    for x in (2.0, L - 2.0): arched(A, x, 0.82, 9.2, 12.3, 0.4, 0x4d5f6b, 0.2, GL_, 0x4a453f); A.box('stone', x - 0.62, x + 0.62, 0, 0.14, 9.0, 9.2, GL_, 'b'); A.quad('glass', [(x - 0.55, 0.105, 6.4), (x + 0.55, 0.105, 6.4), (x + 0.55, 0.105, 7.5), (x - 0.55, 0.105, 7.5)], NIGHT, N0(A))
    for g in (-1, 1): p = (m + g * 2.1, 0.95); T.column(*p, 5.5, 11.9, 0.42, GL_, 'ionic', 11, 'stone'); A.box('stone', m + g * 2.1 - 0.42, m + g * 2.1 + 0.42, 0, 0.16, FOOT, 11.9, dim(G_, 1.03), 'bt'); e = T.P(*p); S.post(e[0] + O[0], e[1] + O[1], 0.55, 11.9)
    grooves(A, 8.75, 12.9, [(1.5, 2.5), (m - 2.8, m + 2.8), (L - 2.5, L - 1.5)]); A.done(ends='', cap=False)
    U.box('stone', m - 2.75, m + 2.75, 0, 1.5, 11.9, 12.75, GL_, ''); U.box('stone', m - 3.05, m + 3.05, 0, 1.85, 13.05, 13.45, dim(GL_, 1.03), ''); U.box('stone', m - 2.7, m + 2.7, 0, 1.45, 12.75, 13.05, G_, 'tb'); small(U); [U.box('stone', m - 2.7 + 0.5 * i, m - 2.5 + 0.5 * i, 1.45, 1.75, 12.8, 13.05, GL_, 't') for i in range(11)]; big(U)
    U.box('stone', m - 2.95, m + 2.95, 1.45, 1.72, 14.15, 14.35, GL_, ''); [U.box('stone', m + x - 0.2, m + x + 0.2, 1.42, 1.75, 13.45, 14.42, GL_, 'b') for x in (-2.8, 0, 2.8)]; [U.box('stone', *((m - 2.95, m - 2.7) if g else (m + 2.7, m + 2.95)), 0, 1.5, 14.15, 14.35, GL_, 'b') for g in (0, 1)]; small(U); [U.box('stone', m + x - 0.08, m + x + 0.08, 1.5, 1.66, 13.45, 14.15, G_, 'tb') for x in [g * (0.42 + 0.3 * i) for g in (-1, 1) for i in range(8)]]; big(U)
    R, sp, D = 3.1, 23.5, 1.35; U.cut(m, 2 * R, 13.85, sp + R, 'round', R, 0.02); ring_(U, m, sp, R, R + 0.45, 0, PI, 0.16, GL_, 14, 'stone'); U.box('stone', m - 0.35, m + 0.35, 0, 0.42, sp + R - 0.15, sp + R + 0.95, GL_, '')
    J = [(m - R, 0.0), (m - 1.28, -D), (m + 1.28, -D), (m + R, 0.0)]
    for i, (a, b) in enumerate(zip(J, J[1:])):
        F = wall(a, b, sp, 13.85, dim(G_, 0.97), 'stone', to=T, foot=1.0, seed=i)
        for y0, y1 in ((14.7, 17.1), (18.5, 21.6)): F.win(F.L / 2, 1.3, y0, y1, (2, 2), frame=0x3f4a55, fw=0.07, mull=0.08, depth=0.2, tone=pane, sill=GL_, curtain=False, lit=i == 1 and y0 > 18)
        F.string(0, F.L, sp - 0.35, GL_, 0.4, 0.12, 'stone'); F.done(ends='', cap=False)
    Z = [1.0, 0.94, 0.76, 0.7, 0.5, 0.44, 0.0]; na = 14; pt = lambda r, i: (m + R * r * math.cos(PI * i / na), -D * math.sqrt(max(0, 1 - r * r)) * 0.96, sp + R * r * math.sin(PI * i / na))      # (rings of the half dome, its coffers a shade darker)
    for j, (r0, r1) in enumerate(zip(Z, Z[1:])):
        for i in range(na): T.face('stone', [pt(r0, i), pt(r0, i + 1), pt(r1, i + 1), pt(r1, i)] if r1 else [pt(r0, i), pt(r0, i + 1), pt(0, 0)], dim(GL_, 0.74 if j in (1, 3) and i % 2 else 1.0), (-math.cos(PI * (i + 0.5) / na), 0.9, -math.sin(PI * (i + 0.5) / na)))
    for g in (-1, 1):
        for x in (1.0, 3.0): e = sorted((m + g * (m - x) - 0.45, m + g * (m - x) + 0.45)); U.box('stone', *e, 0, 0.13, 13.85, 24.2, dim(G_, 1.03), 'bt'); U.box('stone', e[0] - 0.05, e[1] + 0.05, 0, 0.2, 24.2, 24.5, GL_, '')
        e = sorted((m + g * m, m + g * (R + 0.5))); U.mould(*e, 26.2, [(0, 0), (0.12, 0.05), (0.16, 0.5), (0.72, 0.56), (0.76, 0.85), (0.95, 1.1), (0.95, 1.3), (0, 1.45)], GL_, 'stone', True) if g < 0 else U.mould(e[0], e[0] + 0.3, 26.2, CR, GL_, 'stone', True); U.string(*e, 24.7, GL_, 0.4, 0.2, 'stone')
    U.done(ends='', cap=False); ap = 33.7; F = wall((0, 0), (L, 0), [(0, 27.3), (m, ap), (L, 27.3)], 27.3, G_, 'stone', to=T, foot=1.0, seed=11); ring_(F, m, 29.3, 0.0, 0.82, 0, 2 * PI, 0.03, GLASS, 14, 'glass'); ring_(F, m, 29.3, 0.82, 1.15, 0, 2 * PI, 0.16, GL_, 14, 'stone')
    for g in (-1, 1): F.box('stone', *sorted((m + g * 1.25, m + g * 1.75)), 0, 0.3, 27.9, 29.5, GL_, ''); F.box('stone', *sorted((m + g * 1.75, m + g * 2.5)), 0, 0.24, 27.7, 28.4, GL_, ''); ring_(F, m + g * 1.95, 28.75, 0.0, 0.42, 0, 2 * PI, 0.26, GL_, 8, 'stone')
    F.done(ends='', cap=False); sl = (ap - 27.3) / m; T.face('plaster', [(2.27, -9.5, 27.2), (L, -9.5, 27.2), (L, -9.5, 27.9), (m, -9.5, ap + 0.6), (2.27, -9.5, 27.9 + 2.27 * sl)], 0xc9bca6, (0, -1, 0)); T.face('plaster', [(0, 0, 27.0), (2.27, -9.5, 27.0), (2.27, -9.5, 27.9 + 2.27 * sl), (0, 0, 27.9)], 0xc9bca6, (-1, -0.24, 0))
    for g in (-1, 1):
        x0, x1 = m + g * (m + 0.75), m; y0 = 27.3 - 0.75 * sl; hh = 0.62; N = (g * sl, 0, 1)
        T.face('stone', [(x0, 0.95, y0), (x1, 0.95, ap), (x1, 0.95, ap + hh), (x0, 0.95, y0 + hh)], GL_, (0, 1, 0)); T.face('stone', [(x0, 0, y0), (x1, 0, ap), (x1, 0.95, ap), (x0, 0.95, y0)], dim(GL_, 0.9), (-g * sl, 0, -1)); T.face('stone', [(x0, 0, y0), (x0, 0.95, y0), (x0, 0.95, y0 + hh), (x0, 0, y0 + hh)], GL_, (g, 0, 0)); T.face('concrete', [(x, v, 27.3 + min(x, L - x) * sl + hh) for x, v in ([(x0, 0.98), (m, 0.98), (m, -9.5), (2.27, -9.5), (0, 0), (x0, 0)] if g < 0 else [(x0, 0.98), (m, 0.98), (m, -9.5), (x0, -9.5)])], 0x9a8078, N)
        for i in range(11): e = (i + 0.6) / 11.4; x, y = x0 + (x1 - x0) * e, y0 + (ap - y0) * e; q_.box('stone', x - 0.13, x + 0.13, 0, 0.7, y - 0.34, y + 0.02, GL_, 't')
    [flag(U, m + x, 14.4, 1.5) for x in (-2.4, 2.4)]
    # what stands behind, and the roof of rust-red sheet round its yard
    P = [RB, (470.6, 206.2), (483.5, 194.1), (474.0, 182.8), (469.1, 183.8), (452.4, 175.3), (422.3, 191.3)]; plain(P, 27.0, 0xc9bca6, ((7.6, 10.0), (12.2, 14.4), (16.6, 18.8), (21.0, 23.2)), 3.0, 1.15, blind=(5,)); cs, sn = math.cos(math.radians(24)), math.sin(math.radians(24)); X = lambda u, v: (RA[0] + u * cs - v * sn, RA[1] + u * sn + v * cs)
    roof([RC, RA, RB, (470.6, 206.2), (483.5, 194.1), (474.0, 182.8), (452.4, 175.3)], 6.0, 27.35, 29.4, 0xa27a6c, 0.0, ([X(9, -20.8), X(28, -20.8), X(28, -9.4), X(9, -9.4)], 21.0, 0xc9bca6))


# ---------------------------------------------------------------- the square itself
ALL = [(369.5, 217.2), (371.5, 208.0), (370.6, 198.5), (366.5, 190.6), (398.8, 188.2), (404.0, 187.2), (409.0, 189.0), (413.7, 192.5), (420.5, 194.6), (428.4, 202.6), (441.0, 208.3), (461.0, 217.0), (468.3, 220.2), (465.6, 228.0), (452.0, 246.4), (442.0, 252.6), (433.6, 253.2), (427.6, 252.9), (419.8, 246.2), (411.4, 241.2), (402.0, 234.0), (392.6, 227.3), (383.1, 223.7), (372.4, 218.4)]
BANDS = [[(395.9, 205.4), (383.4, 202.3), (377.0, 212.9), (384.2, 217.3), (399.8, 222.3), (403.9, 224.3)], [(397.3, 200.1), (395.9, 205.4), (403.7, 209.8), (408.7, 204.3)], [(384.2, 217.3), (388.1, 213.7), (400.3, 219.0)], [(408.7, 204.3), (399.8, 219.3), (399.8, 222.3)], [(420.3, 207.3), (415.3, 207.9), (403.9, 222.3), (403.9, 224.3), (415.3, 230.1), (427.6, 242.9), (431.4, 238.4)],
         [(420.3, 207.3), (427.6, 217.3), (432.0, 222.3), (432.0, 224.6), (422.0, 230.7), (418.7, 233.6)], [(427.6, 221.8), (420.3, 215.7), (412.3, 221.8), (410.3, 226.2), (415.3, 230.1), (427.6, 221.8), (432.0, 224.6)], [(420.3, 207.3), (436.0, 214.0), (442.6, 224.0)], [(436.0, 214.0), (432.0, 224.6)]]
def square():
    G = Polygon(ALL); L = unary_union([LineString(b) for b in BANDS]); band = L.buffer(0.24, cap_style='flat', join_style='mitre').intersection(G); rose, grey = 0xbf9b90, 0xa79f9a
    cells = [c for c in polygonize(unary_union([L, G.exterior])) if c.area > 3]; tones = [0xb09c95, 0xa29b98, 0xab9f98, 0x9c9796, 0xb3a098]
    for i, c in enumerate(sorted(cells, key=lambda c: -c.area)):
        r = c.minimum_rotated_rectangle.exterior.coords; e = max(zip(r, r[1:]), key=lambda p: math.dist(*p)); drape(S, k, c.difference(band), grey if i == 0 else tones[i % 5], 'setts', 3.0, 0.045, 24.0 if i == 0 else math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0])), (400, 210), seed=i)
    for j, b in enumerate(BANDS):
        for a, c in zip(b, b[1:]):
            n = max(1, round(math.dist(a, c) / 2.6)); g = LineString([a, c]).buffer(0.24, cap_style='flat')
            for i in range(n): P = [(a[0] + (c[0] - a[0]) * e, a[1] + (c[1] - a[1]) * e) for e in (i / n, (i + 1) / n)]; l = math.dist(*P); nn = (-(P[1][1] - P[0][1]) / l * 0.24, (P[1][0] - P[0][0]) / l * 0.24); Q = [(P[0][0] + nn[0], P[0][1] + nn[1]), (P[1][0] + nn[0], P[1][1] + nn[1]), (P[1][0] - nn[0], P[1][1] - nn[1]), (P[0][0] - nn[0], P[0][1] - nn[1])]; k.face('setts', [(*S.uv(p), M.ground(*p) + 0.055) for p in Q], dim(rose, 0.96 + 0.08 * ((i * 7 + j) % 5) / 4), (0, 0, 1))
    x, z = 413.9, 207.7; g = M.ground(x, z)                                            # (the plate that tells of the old town's place on the world's list)
    for r0, r1, y, col, p in ((0.0, 1.3, 0.06, 0x7c7678, 'stone'), (0.0, 0.8, 0.07, 0x9c7b54, 'paint')): k.lathe(p, x - O[0], z - O[1], [(r1, g), (r1, g + y), (0.01, g + y + 0.005)], col, 18)
    for x, z in ((363.3, 246.7), (358.4, 245.8), (373.6, 219.4), (377.3, 236.7), (397.7, 230.3), (413.0, 241.6), (426.1, 252.9), (433.4, 262.8), (433.2, 279.5), (366.5, 187.8), (382.3, 187.8), (402.6, 186.9), (407.6, 171.0), (433.5, 206.9), (450.5, 214.6)): W_.lamp(x, z, 0, 4.2)
    for x, z in ((389.5, 235.5), (394.5, 238.5), (400.5, 242.5), (404.5, 244.5), (408.5, 246.5)): S.clear((x - 0.2, z - 0.2), (x + 0.2, z - 0.2), (x + 0.2, z + 0.2), (x - 0.2, z + 0.2))
    # (five bushes of the old laser scan that the lawn by the cathedral no longer has; each by itself: a `clear` over the lawn would take the lawn from cover.py too)
    for x, z, d in ((371.1, 240.4, 285), (369.8, 243.8, 285), (369.1, 247.4, 285)): W_.bench(x, z, d)


for part in (bourse, radio, square): n0 = len(k.f), len(f.f); part(); print(part.__name__, len(k.f) - n0[0], len(f.f) - n0[1], flush=True)
if __name__ == '__main__':
    for ring in ([BA, BB, BC, BD, (371.4, 152.8), (366.7, 127.0), (360.2, 127.9), (362.1, 147.3), (364.4, 161.3)], [RC, RA, RB, (470.6, 206.2), (483.5, 194.1), (474.0, 182.8), (469.1, 183.8), (452.4, 175.3), (422.3, 191.3)]): gone(S, M, ring)       # (the map's own two houses: a car goes on meeting their walls)
    k.shade(1.6, 24, 0.7, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
    S.save(dict(main=k, fine=f))
