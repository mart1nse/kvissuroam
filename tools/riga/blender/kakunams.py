"""The Cat House (Meistaru iela 10, 1909): cream plaster with toothed sills and rows of small stones, a gable over an oriel, two round corner towers under green tents of
sheet with a black cat on the tip of each, its back up and its tail in the air; along the south side the restaurant's terrace under a brown awning, bulbs and baskets of petunias.
Plan off the city's 3D model (its house 426, ground 4.6), heights off the laser flight (eaves 24.8, the gable 29.5, the cats 30.3), the west front read off street photographs
pulled square (tools/tln/elevation.py). The words on its signs are the generic ones.

    /tmp/bv/bin/python tools/riga/blender/kakunams.py
"""
import math

from shapely.geometry import Polygon

from riga import GOLD, M, Kit, Site, dim, mixed
import parts
from brickwork import big, brickwork, ring_, small
from flatwork import disc, fill, join, letters, plate, rect, strip
from squarekit import clump, drape, leafy

parts.hold(0.9)
O = (612.0, 154.0); FOOT = 3.9; PI = math.pi
S = Site('kakunams', O, 4.6); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0, f); q = t.small()       # (u to the east, v to the south, from the house's middle)
W_ = brickwork(S, t, FOOT=FOOT); wall = W_.wall
w = lambda x, z: (x - O[0], z - O[1])
CREAM, PALE, SHADE, ROOF, OAK, IRON, GLASS, NIGHT = 0xd6c49c, 0xe2d4b2, 0xb8a884, 0x6f8f83, 0x4a332b, 0x26252a, 0x647c89, 0x434d58
RELIEF, FRAME, BLACK, PLUM = 0xa9b0b0, 0x4b362f, 0x201d1f, 0x4a2b2a
S.house(426, 612, 154, hide=True)
EAVE = 24.8

# the outline, clockwise as the map has it: the west front with its towers, the south side, the east end, the north side
NW, SW, SE, NE = (598.8, 140.2), (593.4, 166.2), (634.5, 169.6), (636.6, 146.2)


def head(F, s, wd, y1):
    """The stepped lintel over a pair's windows: a flat block with two ears."""
    F.box('plaster', s - wd / 2 - 0.14, s + wd / 2 + 0.14, 0, 0.1, y1 + 0.1, y1 + 0.42, PALE, ''); small(F); [F.box('plaster', *sorted((s + g * (wd / 2 + 0.14), s + g * (wd / 2 - 0.1))), 0, 0.1, y1 - 0.16, y1 + 0.1, PALE, 't') for g in (-1, 1)]; big(F)


def teeth(F, s0, s1, y, drop=False):
    """A sill with small teeth under it; drop: a scalloped one, longer in its middle."""
    F.box('plaster', s0, s1, 0, 0.17, y - 0.14, y, PALE, ''); n = max(3, round((s1 - s0) / 0.34)); small(F)
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n; h = 0.2 + (0.22 * math.sin(PI * (i + 0.5) / n) if drop else 0); F.box('plaster', s - 0.085, s + 0.085, 0, 0.12, y - 0.14 - h, y - 0.14, PALE, 't')
    big(F)


def pair(F, a, b, y0, y1, wd=0.68, i=0, drop=False, blind=False):
    """Two narrow windows on one toothed sill."""
    for j, s in enumerate((a, b)):
        lit = not blind and (i * 5 + j * 3 + int(y0)) % 9 == 2
        F.win(s, wd, y0, y1, (1, 2), frame=FRAME, fw=0.055, trans=0.72, depth=0.2, tone=0xb7ab72 if blind else NIGHT if (i + j) % 3 else GLASS, sill=None, curtain=not blind and (i + j) % 2 == 0, lit=lit); head(F, s, wd, y1)
    teeth(F, a - wd / 2 - 0.35, b + wd / 2 + 0.35, y0, drop)


def bow(F, s, wd, y0, y1, i=0, brow=0.2, sill=True):
    """A round-headed window under a raised brow."""
    F.win(s, wd, y0, y1, (2, 2), head='round', rise=wd * 0.32, frame=FRAME, fw=0.06, trans=0.66, depth=0.2, tone=NIGHT if i % 3 else GLASS, sill=None, curtain=i % 2 == 0, lit=i % 7 == 3); r = wd / 2
    pts = [(s + (r + 0.02) * -math.cos(PI * j / 8), y1 - wd * 0.32 + (wd * 0.32 + 0.03) * math.sin(PI * j / 8)) for j in range(9)]; out = [(s + (r + brow) * -math.cos(PI * j / 8), y1 - wd * 0.32 + (wd * 0.32 + brow + 0.05) * math.sin(PI * j / 8)) for j in range(9)]
    plate(F, 'plaster', Polygon(pts + out[::-1]), 0, 0.1, PALE)
    if sill: teeth(F, s - r - 0.3, s + r + 0.3, y0)


def dots(F, s, y0, y1):
    """An upright row of small square stones."""
    small(F); n = int((y1 - y0) / 0.25)
    for i in range(n): F.box('plaster', s - 0.055, s + 0.055, 0, 0.055, y0 + 0.25 * i, y0 + 0.25 * i + 0.13, SHADE, 'tb')
    big(F)


def sweep(F, pts, prof, col, part='plaster'):
    """A moulding along points (s, y) of a front: its profile (out, up)."""
    for (s0, y0), (s1, y1) in zip(pts, pts[1:]):
        for (o0, h0), (o1, h1) in zip(prof, prof[1:]):
            e = math.hypot(s1 - s0, y1 - y0); no, nu = h1 - h0, -(o1 - o0); F.quad(part, [(s0, o0, y0 + h0), (s1, o0, y1 + h0), (s1, o1, y1 + h1), (s0, o1, y0 + h1)], col, (F.n[0] * no, F.n[1] * no, nu + 1e-3))


BELT = [(0, 0), (0.1, 0.04), (0.14, 0.4), (0.36, 0.5), (0.4, 0.72), (0.06, 0.84)]; CROWN = [(0, 0), (0.08, 0.05), (0.12, 0.5), (0.42, 0.62), (0.5, 0.8), (0.5, 0.92), (0, 0.98)]


def belt(F, pts, y=None):
    """The course under the top floor, a row of teeth below it."""
    sweep(F, pts, BELT, PALE); small(F)
    for (s0, y0), (s1, y1) in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(s1 - s0, y1 - y0) / 0.36))
        for i in range(n): e = (i + 0.5) / n; s, h = s0 + (s1 - s0) * e, y0 + (y1 - y0) * e; F.box('plaster', s - 0.09, s + 0.09, 0, 0.13, h - 0.24, h + 0.02, PALE, 't')
    big(F)


def frieze(F, s0, s1):
    """The scalloped band under the eaves and the eaves themselves."""
    sweep(F, [(s0, 23.9), (s1, 23.9)], CROWN, PALE); small(F); n = max(1, round((s1 - s0) / 0.42))
    for i in range(n): s = s0 + (s1 - s0) * (i + 0.5) / n; F.box('plaster', s - 0.13, s + 0.13, 0.1, 0.2, 23.98, 24.36, SHADE, 't')
    big(F)


def shop(F, s, wd, lit, y0=5.45, y1=8.3):
    """A shop window: a rail across it, blinds by day or a restaurant's warm room."""
    if lit: F.shop(s, wd, y0 - 0.1, y1, 1, 0x2c1f1c, 0.3, 0.1, trans=0.72)
    else: o = F.cut(s, wd, y0, y1, None, 0, 0.3); F.pane(o, o['s0'], o['s1'], y0, y1, 0.3, 0x8fa0a2, 'glass'); F.bars(o, 0.3, 0.2, FRAME, [], [(7.5, 0.09)], 0.08, 'wood')
    F.box('wood', s - wd / 2 - 0.2, s + wd / 2 + 0.2, 0, 0.12, 7.44, 7.56, FRAME, ''); F.box('stone', s - wd / 2 - 0.1, s + wd / 2 + 0.1, 0, 0.12, y0 - 0.1, y0, SHADE, 'b')
    if lit and wd > 1.5:                                                         # (lamps low over the tables behind the glass)
        for x in (-0.5, 0.45): p = F.P(s + x, -0.13, 0); f.lathe('lamp', *p[:2], [(0.02, 7.14), (0.1, 7.04), (0.11, 6.92), (0.02, 6.86)], 0xffc878, 6); f.bar('metal', (*p[:2], 7.1), (*p[:2], y1), 0.012, 0.012, IRON)


def board(F, s0, s1, words):
    """The restaurant's black board with pale letters."""
    F.box('paint', s0, s1, 0, 0.12, 8.62, 9.62, BLACK, ''); K, F.k = F.k, F.kf
    for s, y, text, h, col in words: letters(F, s, y, text, h, col, 0.135, 'paint')
    F.k = K


def cat(at, y, deg, h=1.7):
    """The black cat on a tower's tip: back up, tail in the air, cut from plump slices so it is a body from every side."""
    BODY = [(-0.52, 0.0), (-0.44, 0.0), (-0.36, 0.30), (-0.2, 0.40), (0.02, 0.42), (0.2, 0.34), (0.26, 0.0), (0.36, 0.0), (0.36, 0.42), (0.46, 0.56), (0.62, 0.56), (0.7, 0.62), (0.66, 0.76), (0.56, 0.84), (0.55, 0.97), (0.47, 0.86), (0.4, 0.87), (0.36, 0.98), (0.31, 0.82),
            (0.2, 0.78), (0.06, 0.9), (-0.14, 0.93), (-0.32, 0.8), (-0.42, 0.72), (-0.5, 0.92), (-0.5, 1.2), (-0.42, 1.42), (-0.46, 1.5), (-0.56, 1.42), (-0.64, 1.18), (-0.62, 0.86), (-0.54, 0.56), (-0.5, 0.36)]
    from flatwork import tris
    g = Polygon([(x * h / 1.5, y + v * h / 1.5) for x, v in BODY]); T = t.turn(at, deg)
    for G, a, b in ((g, 0.0, 0.07), (g.buffer(-0.035), 0.07, 0.13), (g.buffer(-0.08), 0.13, 0.17)):
        for c in getattr(G, 'geoms', [G]):
            for sg in (-1, 1):
                for tr in tris(c): T.face('paint', [(x, sg * b, v) for x, v in tr], BLACK, (0, sg, 0))
                r = list(c.exterior.coords)
                for (x0, y0), (x1, y1) in zip(r, r[1:]): nx, ny = (y1 - y0), -(x1 - x0); s_ = 1 if c.exterior.is_ccw else -1; T.face('paint', [(x0, sg * a, y0), (x1, sg * a, y1), (x1, sg * b, y1), (x0, sg * b, y0)], dim(BLACK, 1.25), (nx * s_, 0.2 * sg, ny * s_))
    t.lathe('paint', *at, [(0.05, y - 0.5), (0.05, y - 0.12), (0.17, y - 0.06), (0.17, y + 0.02), (0.02, y + 0.05)], BLACK, 7)


# ---------------------------------------------------------------- a round corner tower
def tower(corner, na, nb, lit, face, board_=None):
    """At the corner of two fronts (their ways out na and nb, in degrees): a round body that swells out of both, three wide windows a floor, an arcade of narrow ones at the top."""
    r, inn = 3.25, 2.72; A, B = math.radians(na), math.radians(nb); x, y = math.cos(A), math.sin(A); X, Y = math.cos(B), math.sin(B); d = x * Y - y * X
    c = (corner[0] - inn * (Y - y) / d, corner[1] - inn * (x - X) / d); over = math.degrees(math.acos(inn / r)); a0, a1 = na - over, nb + over; mid = (na + nb) / 2; wide = 24.0; pier = 11.0
    cuts = [a0, *[mid + e for e in (-wide * 1.5 - pier, -wide / 2 - pier, -wide / 2, wide / 2, wide / 2 + pier, wide * 1.5 + pier)], a1]; pt = lambda a, r_=r: (c[0] + r_ * math.cos(math.radians(a)), c[1] + r_ * math.sin(math.radians(a)))
    for i, (e0, e1) in enumerate(zip(cuts, cuts[1:])):
        F = wall(pt(e1), pt(e0), EAVE, FOOT, CREAM, 'plaster', seed=i); m = F.L / 2; F.zone(FOOT, 5.0, 0x9d9790, 'stone')
        if i % 2:                                                                # (a window a floor)
            j = i // 2
            if i == 3 and face == 'door': F.door(m, 1.05, 4.75, 8.3, col=OAK, leaves=2, light=0.9, frame=OAK, depth=0.3, kind='glass')
            else: shop(F, m, 1.12, lit)
            for y0, y1 in ((9.85, 11.9), (13.5, 15.5)): F.win(m, 1.05, y0, y1, (2, 2), frame=FRAME, fw=0.06, trans=0.7, depth=0.2, tone=NIGHT if (j + int(y0)) % 2 else GLASS, sill=None, curtain=j == 1, lit=(j * 3 + int(y0)) % 5 == 1); head(F, m, 1.05, y1); teeth(F, 0.02, F.L - 0.02, y0)
            bow(F, m, 1.02, 17.0, 19.3, j + 2, 0.12)
        if F.L > 0.9:
            for x in ((m - 0.34, m + 0.34) if i % 2 else (m,)): F.win(x, 0.42, 21.75, 23.55, (1, 1), head='round', rise=0.2, frame=FRAME, fw=0.045, depth=0.22, tone=NIGHT, sill=None, curtain=False)
        F.box('plaster', 0, F.L, 0, 0.16, 21.5, 21.72, PALE, 'lr'); F.done(ends='', cap=False)
    ring = lambda prof, col, part='plaster', n=5: [t.face(part, [(*pt(a0 + (a1 - a0) * i / (n * 3), r + o0), y0), (*pt(a0 + (a1 - a0) * (i + 1) / (n * 3), r + o0), y0), (*pt(a0 + (a1 - a0) * (i + 1) / (n * 3), r + o1), y1), (*pt(a0 + (a1 - a0) * i / (n * 3), r + o1), y1)], col,
        (math.cos(math.radians(a0 + (a1 - a0) * (i + 0.5) / (n * 3))) * (y1 - y0), math.sin(math.radians(a0 + (a1 - a0) * (i + 0.5) / (n * 3))) * (y1 - y0), o0 - o1 + 1e-3)) for (o0, y0), (o1, y1) in zip(prof, prof[1:]) for i in range(n * 3)]
    ring([(o, 20.3 + h) for o, h in BELT], PALE); ring([(o, 23.9 + h) for o, h in CROWN], PALE)
    n = 26
    for i in range(n): a = a0 + (a1 - a0) * (i + 0.5) / n; T = t.turn(pt(a, r - 0.02), a); T.small().box('plaster', 0, 0.16, -0.09, 0.09, 20.06, 20.32, PALE, 't'); T.small().box('plaster', 0.06, 0.2, -0.13, 0.13, 23.98, 24.36, SHADE, 't')
    # the tent: eight sides, a low skirt and a steep tip, small dormers in it, the cat on top
    N = 8; R = r + 0.42; prof = [(R, 24.86), (R * 0.8, 25.35), (R * 0.42, 26.95), (0.14, 28.6)]; vt = lambda i, r_: (c[0] + r_ * math.cos(2 * PI * i / N), c[1] + r_ * math.sin(2 * PI * i / N))
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i in range(N * 2):
            j = i + 1; r_ = lambda e, r2: r2; a, b = 2 * PI * i / (N * 2), 2 * PI * j / (N * 2); P = lambda an, r2, y: (c[0] + r2 * math.cos(an), c[1] + r2 * math.sin(an), y); mm = (a + b) / 2
            t.face('concrete', [P(a, r0, y0), P(b, r0, y0), P(b, r1, y1), P(a, r1, y1)], dim(ROOF, 0.96 + 0.05 * (i % 2)), (math.cos(mm) * (y1 - y0), math.sin(mm) * (y1 - y0), r0 - r1)); q.bar('concrete', P(a, r0 + 0.02, y0), P(a, r1 + 0.02, y1), 0.05, 0.05, dim(ROOF, 1.12), 'az')
    for g in (-1, 0, 1):
        a = mid + g * 42; T = t.turn(pt(a, R * 0.62), a); T.box('concrete', -0.75, 0.12, -0.42, 0.42, 25.5, 26.12, dim(ROOF, 0.92), 'bw'); T.small().box('glass', 0.12, 0.14, -0.3, 0.3, 25.6, 26.02, NIGHT, 'bw')
        for sg in (-1, 1): T.face('concrete', [(-0.95, 0, 26.45), (0.25, 0, 26.45), (0.25, sg * 0.55, 26.06), (-0.95, sg * 0.55, 26.06)], ROOF, (0, sg * 0.4, 1))
    cat(c, 28.7, face if isinstance(face, (int, float)) else mid + 90)
    return c


def out(a, b):
    """The way out of a front from a to b, a on the left from outside, in degrees of the plan (u east, v south)."""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1]))) % 360



UW, US, UE, UN = out(NW, SW), out(SW, SE), out(SE, NE), out(NE, NW)

# ---------------------------------------------------------------- the west front
F = wall(w(*NW), w(*SW), [(0, EAVE), (8.9, EAVE), (8.9, 25.9), (12.3, 28.9), (15.6, 28.9), (18.8, 25.9), (18.8, EAVE), (26.55, EAVE)], FOOT, CREAM, 'plaster', seed=3); L = F.L; m = 13.9
F.zone(FOOT, 5.0, 0x9d9790, 'stone')
for i, s in enumerate((3.95, 7.2, 10.5)): shop(F, s, 2.15, False)
for i, s in enumerate((17.15, 20.4, 23.7)): shop(F, s, 2.15, True)
board(F, 15.85, 25.3, [(17.3, 8.95, 'BĀRS', 0.3, 0xeee6d8), (20.55, 8.93, 'KAĶU NAMS', 0.36, 0xc8453c), (23.95, 8.95, 'KROGS', 0.3, 0xeee6d8)])
COLS = [(3.5, 4.75), (6.65, 7.95), (9.9, 11.2), (16.5, 17.75), (19.65, 20.95), (22.95, 24.2)]
for i, (a, b) in enumerate(COLS): pair(F, a, b, 9.82, 11.85, i=i, drop=i < 3, blind=i < 3); pair(F, a, b, 13.42, 15.45, i=i + 3)
for i, s in enumerate((4.2, 7.4, 10.65, 17.1, 20.3, 23.6)): bow(F, s, 1.38, 17.02, 19.2, i); bow(F, s, 1.0, 21.3, 22.95, i + 4, 0.34, sill=False)
for s in (2.55, 5.35, 5.9, 8.65, 9.2, 18.55, 19.05, 21.85, 22.35, 25.2): dots(F, s, 13.7, 19.9); dots(F, s, 21.45, 23.7)
F.win(m, 1.2, 9.85, 11.8, (2, 2), frame=FRAME, depth=0.2, trans=0.7, tone=NIGHT, sill=None, curtain=True); teeth(F, m - 1.0, m + 1.0, 9.85, True)
# the oriel: a bowed bay on a round corbel, three storeys, and the course that climbs over it
ow, od = 2.95, 0.72; J = [(m - ow / 2, 0.0), (m - ow / 2 + 0.55, od * 0.82), (m, od), (m + ow / 2 - 0.55, od * 0.82), (m + ow / 2, 0.0)]
for i, ((s0, o0), (s1, o1)) in enumerate(zip(J, J[1:])):
    a, b = F.P(s0, o0, 0)[:2], F.P(s1, o1, 0)[:2]; Q = t.front(a, b, 20.75, 12.95, CREAM, part='plaster', proud=0, foot=1.0, seed=i, yg=lambda s: 12.95); mm = Q.L / 2
    if i in (1, 2):
        Q.win(mm, 0.82, 13.98, 16.1, (1, 2), frame=FRAME, fw=0.055, trans=0.7, depth=0.14, tone=GLASS, sill=None, curtain=True, lit=i == 2); head(Q, mm, 0.82, 16.1); teeth(Q, 0.02, Q.L - 0.02, 13.98); Q.win(mm, 0.84, 18.15, 20.15, (1, 2), head='seg', rise=0.16, frame=FRAME, fw=0.055, trans=0.68, depth=0.14, tone=NIGHT, sill=None, curtain=True); teeth(Q, 0.02, Q.L - 0.02, 18.15)
    Q.done(ends='', cap=False)
    for j in range(5):                                                          # (its corbel, a quarter round)
        e0, e1 = PI / 2 * j / 5, PI / 2 * (j + 1) / 5; h = lambda e: (math.sin(e), 11.95 + 1.0 * (1 - math.cos(e))); (k0, y0), (k1, y1) = h(e0), h(e1); G = lambda s, o, kk: (m + (s - m) * (0.62 + 0.38 * kk), o * kk)
        F.quad('plaster', [(*G(s0, o0, k0), y0), (*G(s1, o1, k0), y0), (*G(s1, o1, k1), y1), (*G(s0, o0, k1), y1)], dim(CREAM, 0.95), (F.n[0], F.n[1], -1.2))
sweep(F, [(m - 2.6, 12.0), (m - 1.7, 12.75), (m, 12.95), (m + 1.7, 12.75), (m + 2.6, 12.0)], [(0, 0), (od * 0.5, 0.06), (od + 0.12, 0.16), (od + 0.16, 0.3), (0, 0.36)], PALE)
arch = [(m - 2.45 * math.cos(PI * i / 10), 20.35 + 1.25 * math.sin(PI * i / 10)) for i in range(11)]; belt(F, [(1.2, 20.35), *arch]); belt(F, [arch[-1], (L - 1.2, 20.35)])
fill(F, 'plaster', Polygon([(s, y + 0.1) for s, y in arch]), 0.05, SHADE); sweep(F, [(s, y - 0.4) for s, y in arch], [(0, 0), (od + 0.05, 0.05), (od + 0.1, 0.3), (0.05, 0.75)], PALE)
# its top: three narrow lights between slim shafts, a small round canopy of sheet with a finial
for i, x in enumerate((-0.98, 0, 0.98)): F.win(m + x, 0.56, 22.55, 24.45 + (0.35 if i == 1 else 0), (1, 2), head='round', rise=0.26, frame=FRAME, fw=0.05, trans=0.7, depth=0.24, tone=NIGHT, sill=None, curtain=False); ring_(F, m + x, 24.2 + (0.35 if i == 1 else 0), 0.3, 0.46, 0, PI, 0.1, PALE, 6)
for x in (-1.45, -0.49, 0.49, 1.45): p = F.P(m + x, 0.06, 0); t.lathe('plaster', *p[:2], [(0.14, 22.4), (0.1, 22.55), (0.09, 24.0), (0.16, 24.25)], PALE, 6, cap=False)
for i in range(8):
    a, b = PI * i / 8, PI * (i + 1) / 8; P = lambda e, r_, o: (m - r_ * math.cos(e), o, 24.55 + r_ * 0.86 * math.sin(e))
    F.quad('concrete', [P(a, 1.72, 0), P(b, 1.72, 0), P(b, 1.55, 0.62), P(a, 1.55, 0.62)], dim(ROOF, 0.62), (-math.cos((a + b) / 2) * F.d[0] + F.n[0] * 0.3, -math.cos((a + b) / 2) * F.d[1] + F.n[1] * 0.3, math.sin((a + b) / 2) + 0.1)); F.quad('plaster', [P(a, 1.55, 0.62), P(b, 1.55, 0.62), P(b, 1.28, 0.62), P(a, 1.28, 0.62)], dim(ROOF, 0.5), F.dirs()[0])
p = F.P(m, 0.45, 0); t.lathe('paint', *p[:2], [(0.2, 25.95), (0.24, 26.1), (0.08, 26.3), (0.13, 26.42), (0.02, 26.62)], BLACK, 6)
# the gable: slots, its coping, a carved shell on top
for s in (10.6, 11.05, 11.5, 16.3, 16.75, 17.2): F.win(s, 0.2, 24.95, 26.0, (1, 1), frame=FRAME, fw=0.02, depth=0.18, tone=NIGHT, sill=None, curtain=False); F.box('plaster', s - 0.13, s + 0.13, 0, 0.08, 24.6, 24.86, PALE, 't')
for i in range(5): s = m + (i - 2) * 0.56; F.win(s, 0.22, 27.05, 27.9, (1, 1), frame=FRAME, fw=0.02, depth=0.18, tone=NIGHT, sill=None, curtain=False)
sweep(F, [(8.8, 25.9), (12.3, 28.98), (15.6, 28.98), (18.9, 25.9)], [(0, -0.05), (0.14, -0.05), (0.14, 0.14), (-0.45, 0.14)], PALE); F.box('plaster', 12.35, 15.55, 0, 0.1, 28.35, 28.6, PALE, '')
plate(F, 'plaster', Polygon([(m + 1.42 * -math.cos(PI * i / 12) * (1 if i % 2 else 0.88), 29.0 + 1.25 * math.sin(PI * i / 12) * (1 if i % 2 else 0.9)) for i in range(13)]), -0.35, 0.16, PALE); plate(F, 'plaster', disc(m, 29.42, 0.42, 12), 0.16, 0.26, SHADE)
frieze(F, 1.2, 8.88); frieze(F, 18.82, L - 1.2)
# the portal: grey carved stone, vines up both sides, a mask over the arch, a dark door
o = F.cut(m, 1.8, 4.8, 8.45, 'round', 0.9, 0.42); F.pane(o, o['s0'], o['s1'], 4.8, 8.45, 0.42, OAK, 'wood'); F.bars(o, 0.42, 0.3, OAK, [(m, 0.1)], [(7.4, 0.12)], 0.1, 'wood'); small(F)
for g in (-1, 1): F.box('wood', m + g * 0.42 - 0.28, m + g * 0.42 + 0.28, -0.42, -0.37, 5.05, 5.85, dim(OAK, 1.3), ''); F.quad('glass', [(m + g * 0.42 - 0.26, -0.4, 6.1), (m + g * 0.42 + 0.26, -0.4, 6.1), (m + g * 0.42 + 0.26, -0.4, 7.2), (m + g * 0.42 - 0.26, -0.4, 7.2)], 0x7a5a34, F.dirs()[0])
big(F); G = Polygon([(12.05, 4.6), (12.05, 9.2), (12.2, 9.95), (12.75, 9.3), (13.4, 9.15), (m, 9.45), (2 * m - 13.4, 9.15), (2 * m - 12.75, 9.3), (2 * m - 12.2, 9.95), (2 * m - 12.05, 9.2), (2 * m - 12.05, 4.6)]).difference(Polygon([(m - 0.9, 4.0), *[(m - 0.9 * math.cos(PI * i / 10), 7.55 + 0.9 * math.sin(PI * i / 10)) for i in range(11)], (m + 0.9, 4.0)]))
plate(F, 'stone', G, 0, 0.13, RELIEF); ring_(F, m, 7.55, 0.92, 1.12, 0, PI, 0.2, dim(RELIEF, 1.08), 10, 'stone'); small(F); rnd = __import__('random').Random(5)
for g in (-1, 1):
    vine = strip([(m + g * (1.42 + 0.17 * math.sin(i * 1.3)), 4.9 + 0.5 * i) for i in range(10)], 0.09, 2); plate(F, 'stone', vine, 0.13, 0.19, dim(RELIEF, 1.1))
    for i in range(15): y = 5.0 + 0.31 * i; s = m + g * (1.42 + 0.17 * math.sin((y - 4.9) * 2.6)) + rnd.uniform(-0.16, 0.16); a = rnd.uniform(0, 3); plate(F, 'stone', Polygon([(s + 0.15 * math.cos(a + e) * (1 if j % 2 else 0.55), y + 0.15 * math.sin(a + e) * (1 if j % 2 else 0.55)) for j, e in enumerate([PI * 2 * x / 6 for x in range(6)])]), 0.13, 0.23, dim(RELIEF, 1.0 + 0.14 * rnd.random()))
p = F.P(m, 0.2, 0); f.lathe('stone', *p[:2], [(0.03, 8.62), (0.16, 8.72), (0.2, 8.95), (0.15, 9.2), (0.04, 9.32)], dim(RELIEF, 1.12), 7); [plate(F, 'stone', strip([(m + g * 0.2, 9.0), (m + g * 0.7, 9.12), (m + g * 1.1, 8.98)], 0.16, 2), 0.13, 0.24, dim(RELIEF, 1.06)) for g in (-1, 1)]; big(F)
F.lantern(18.8, 6.95, 0x2a2624); F.pipe(1.35, 4.8, 23.9, 0xcfc4ae); F.pipe(L - 1.35, 4.8, 23.9, 0xcfc4ae); F.done(ends='', cap=True)

# ---------------------------------------------------------------- the south side: the same bays, a bowed oriel over the second door
F = wall(w(*SW), w(*SE), EAVE, FOOT, CREAM, 'plaster', seed=7); LS = F.L; F.zone(FOOT, 5.0, 0x9d9790, 'stone'); bay = [4.6, 7.9, 11.2, 14.5, 17.8, 21.1]; rest = [28.4, 31.5, 34.6, 37.7]
for i, s in enumerate(bay): shop(F, s, 2.1, True)
board(F, 2.9, 22.6, [(6.4, 8.93, 'VĪNS', 0.34, 0xeee6d8), (12.8, 8.9, 'RESTORĀNS', 0.46, 0xeee6d8), (19.4, 8.93, 'KOKTEIĻI', 0.34, 0xeee6d8)])
for i, s in enumerate(rest):
    F.win(s, 1.7, 5.9, 8.2, (2, 2), frame=FRAME, depth=0.24, trans=0.72, tone=NIGHT, sill=None, curtain=i % 2 == 0, lit=i == 1); teeth(F, s - 1.1, s + 1.1, 5.9)
for i, s in enumerate(bay + rest):
    pair(F, s - 0.63, s + 0.63, 9.82, 11.85, i=i + 2); pair(F, s - 0.63, s + 0.63, 13.42, 15.45, i=i + 6); bow(F, s, 1.38, 17.02, 19.2, i + 1); bow(F, s, 1.0, 21.3, 22.95, i + 2, 0.34, sill=False)
for a, b in zip([bay[0] - 3.3, *bay, 27.9 - 3.1, *rest], [*bay, 24.6, *rest, rest[-1] + 3.0]):
    if abs((a + b) / 2 - 24.6) < 2.4: continue
    for e in (-0.27, 0.27): dots(F, (a + b) / 2 + e, 13.7, 19.9)
m = 24.7; o = F.cut(m, 1.5, 4.7, 8.2, None, 0, 0.35); F.pane(o, o['s0'], o['s1'], 4.7, 8.2, 0.35, 0x2e211e, 'wood'); F.bars(o, 0.35, 0.24, 0x2e211e, [(m, 0.1)], [(7.3, 0.1)], 0.09, 'wood'); small(F)
for g in (-1, 1): F.quad('glass', [(m + g * 0.36 - 0.24, -0.33, 5.9), (m + g * 0.36 + 0.24, -0.33, 5.9), (m + g * 0.36 + 0.24, -0.33, 7.1), (m + g * 0.36 - 0.24, -0.33, 7.1)], 0x6d5536, F.dirs()[0])
big(F); [plate(F, 'stone', Polygon([(m + g * 0.8, 5.0), (m + g * 1.45, 5.0), (m + g * 1.5, 7.9), (m + g * 1.35, 8.75), (m + g * 0.8, 8.45)]), 0, 0.12, RELIEF) for g in (-1, 1)]
for i in range(6):                                                              # (the oriel's bow in six flat pieces)
    x0, x1 = -1.9 + 3.8 * i / 6, -1.9 + 3.8 * (i + 1) / 6; oo = lambda x: 0.85 * math.sqrt(max(0, 1 - (x / 1.9) ** 2)); a, b = F.P(m + x0, oo(x0), 0)[:2], F.P(m + x1, oo(x1), 0)[:2]; Q = t.front(a, b, 20.6, 9.35, CREAM, part='plaster', proud=0, foot=1.0, seed=i, yg=lambda s: 9.3); mm = Q.L / 2
    if i in (1, 2, 3, 4):
        for y0, y1 in ((9.95, 11.9), (13.5, 15.5), (17.2, 19.2)): Q.win(mm, 0.5, y0, y1, (1, 2), frame=FRAME, fw=0.05, trans=0.7, depth=0.12, tone=NIGHT if i % 2 else GLASS, sill=None, curtain=i in (1, 4), lit=i == 2 and y0 > 13 and y0 < 14); teeth(Q, 0.01, Q.L - 0.01, y0)
    Q.done(ends='', cap=False); N = lambda y: (F.n[0], F.n[1], y)
    F.quad('plaster', [(m + x0, 0, 8.75), (m + x1, 0, 8.75), (m + x1, oo(x1), 9.36), (m + x0, oo(x0), 9.36)], dim(CREAM, 0.94), N(-1)); F.quad('concrete', [(m + x0, 0, 21.3), (m + x1, 0, 21.3), (m + x1, oo(x1) + 0.1, 20.6), (m + x0, oo(x0) + 0.1, 20.6)], ROOF, N(1.2))
bow(F, m, 1.38, 21.5, 23.2, 4, 0.3, sill=False); belt(F, [(1.2, 20.35), (m - 2.0, 20.35)]); belt(F, [(m + 2.0, 20.35), (LS - 0.05, 20.35)]); frieze(F, 1.2, LS - 0.02); F.pipe(26.75, 4.8, 23.9, 0xcfc4ae); F.pipe(LS - 0.5, 4.8, 23.9, 0xcfc4ae); F.done(ends='', cap=False)

# ---------------------------------------------------------------- its two plainer sides, towers, roof
for a, b, n0, sd in ((SE, NE, 0.3, 11), (NE, NW, 0.3, 13)):
    F = wall(w(*a), w(*b), EAVE, FOOT, CREAM, 'plaster', seed=sd); n = round((F.L - 3) / 3.25); F.zone(FOOT, 5.0, 0x9d9790, 'stone')
    for i in range(n):
        s = 1.4 + (F.L - (4.4 if b is NW else 2.8)) * (i + 0.5) / n; north = b is NW
        if north and i == n - 4: F.door(s, 2.4, 4.6, 7.9, 'seg', 0.4, OAK, 2, 0.0, FRAME, 0.4, 0.2, PALE)          # (the way into the yard)
        else: F.win(s, 1.5, 5.9, 8.2, (2, 2), frame=FRAME, depth=0.22, trans=0.72, tone=NIGHT, sill=PALE, curtain=i % 2 == 0, lit=i % 5 == 2)
        for j, (y0, y1) in enumerate(((9.85, 11.85), (13.45, 15.45), (17.05, 19.1), (21.4, 23.0))): F.win(s, 1.3, y0, y1, (2, 2), head='round' if j > 1 else None, rise=0.35, frame=FRAME, depth=0.2, trans=0.7, tone=NIGHT if (i + j) % 3 else GLASS, sill=PALE, curtain=(i + j) % 2 == 0, lit=(i * 3 + j) % 8 == 2)
    belt(F, [(0.02, 20.35), (F.L - (1.2 if b is NW else 0.02), 20.35)]); frieze(F, 0.02, F.L - (1.2 if b is NW else 0.02)); F.done(ends='', cap=False)
c1 = tower(w(*SW), US, UW if UW > US else UW + 360, True, 205); c2 = tower(w(*NW), UW, UN if UN > UW else UN + 360, False, 25)
P = [w(*p) for p in (NW, SW, SE, NE)]; G = Polygon(P); inner = G.buffer(-4.2, join_style='mitre'); hole = inner.buffer(-3.4, join_style='mitre'); I = list(inner.exterior.coords)[:-1]
def near(p, L_): return min(L_, key=lambda e: math.dist(e, p))
for a, b in zip(P, P[1:] + P[:1]):
    i, j = near(a, I), near(b, I); mx = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = math.hypot(*mx); W_.slope(a, b, None, None, i, j, 24.84, None, 28.5, ROOF, 1.1)
drape(S, k, Polygon([(x + O[0], z + O[1]) for x, z in I]), dim(ROOF, 0.96), 'concrete', 30, y=28.5, tone=0.0)
for x, z in ((602, 152), (606, 163), (616, 150), (622, 164), (629, 158)): u, v = w(x, z); t.box('brick', u - 0.55, u + 0.55, v - 0.4, v + 0.4, 27.0, 29.9, 0xb4654a, 'b'); q.box('concrete', u - 0.65, u + 0.65, v - 0.5, v + 0.5, 29.9, 30.05, 0x8a8a88, '')
# the gable's own small roof runs back into the big one
F = wall(w(*NW), w(*SW), EAVE, FOOT, CREAM); ridge = [(12.3, 28.98), (15.6, 28.98)]; back = -6.5
for (s0, y0), (s1, y1), g in (((8.9, 25.9), (12.3, 28.98), -1), ((18.8, 25.9), (15.6, 28.98), 1)): F.quad('concrete', [(s0, -0.4, y0), (s1, -0.4, y1), (s1, back, y1), (s0, -1.3, y0)], ROOF, (g * F.d[0], g * F.d[1], 1.1)); F.quad('plaster', [(s0, 0, EAVE), (s0, 0, y0), (s0, -1.3, y0), (s0, -0.1, EAVE)], CREAM, (g * F.d[0], g * F.d[1], 0))
F.quad('concrete', [(12.3, -0.4, 28.98), (15.6, -0.4, 28.98), (15.6, back, 28.98), (12.3, back, 28.98)], ROOF, (0, 0, 1))

# ---------------------------------------------------------------- the terrace along the south side, on the pavement: a deck, an awning on posts, bulbs, baskets, planters, chairs
F = wall(w(*SW), w(*SE), EAVE, FOOT, CREAM); s0, s1, D = 3.4, 22.4, 2.55; gy = lambda s, o: M.ground(F.P(s, o, 0)[0] + O[0], F.P(s, o, 0)[1] + O[1]); base = max(gy(s, o) for s in (s0, 9, 16, s1) for o in (0.2, D)) + 0.12; rnd = __import__('random').Random(9); DECK = 0x4a484c
F.box('boards', s0, s1, 0.02, D, FOOT, base, DECK, 'b'); small(F); [F.quad('wood', [(s0, D + 0.005, base - 0.03 - 0.09 * i), (s1, D + 0.005, base - 0.03 - 0.09 * i), (s1, D + 0.005, base - 0.055 - 0.09 * i), (s0, D + 0.005, base - 0.055 - 0.09 * i)], dim(DECK, 0.55), F.dirs()[0]) for i in range(2)]; big(F)
F.quad('sheet', [(s0 - 0.1, 0.1, 8.55), (s1 + 0.1, 0.1, 8.55), (s1 + 0.1, D + 0.1, base + 2.75), (s0 - 0.1, D + 0.1, base + 2.75)], PLUM, (F.n[0], F.n[1], 1.6)); F.quad('sheet', [(s0 - 0.1, 0.1, 8.5), (s1 + 0.1, 0.1, 8.5), (s1 + 0.1, D + 0.1, base + 2.7), (s0 - 0.1, D + 0.1, base + 2.7)], dim(PLUM, 0.75), (-F.n[0], -F.n[1], -1.6))
F.box('sheet', s0 - 0.1, s1 + 0.1, D + 0.06, D + 0.1, base + 2.45, base + 2.75, dim(PLUM, 0.92), 'tb'); posts = [s0 + 0.1 + (s1 - s0 - 0.2) * i / 6 for i in range(7)]
SHADY = (0x5f7f22, 0x4f7020, 0x6f8c2c); LIME, PETUNIA, RATTAN = (0x8fbf1e, 0x78ac22, 0xa6cc30), (0xd8518f, 0xe678a8, 0xc23f7c, 0x6b9150), 0x6e5238


def chair(s, o, deg_):
    """A rattan chair with a round back and a blanket over it."""
    p = F.P(s, o, 0); T = q.turn(p[:2], deg_); T.box('wood', -0.24, 0.24, -0.23, 0.23, base + 0.42, base + 0.47, RATTAN, ''); [T.bar('wood', (x, z, base), (x * 0.9, z * 0.9, base + 0.43), 0.035, 0.035, dim(RATTAN, 0.8)) for x in (-0.2, 0.2) for z in (-0.2, 0.2)]
    for i in range(4): a, b = PI * i / 4, PI * (i + 1) / 4; T.face('wood', [(-0.27 * math.cos(a), 0.05 + 0.22 * math.sin(a), base + 0.47), (-0.27 * math.cos(b), 0.05 + 0.22 * math.sin(b), base + 0.47), (-0.29 * math.cos(b), 0.05 + 0.26 * math.sin(b), base + 0.86), (-0.29 * math.cos(a), 0.05 + 0.26 * math.sin(a), base + 0.86)], RATTAN, (0, -1, 0.1)); T.face('wood', [(-0.28 * math.cos(a), 0.06 + 0.23 * math.sin(a), base + 0.47), (-0.28 * math.cos(b), 0.06 + 0.23 * math.sin(b), base + 0.47), (-0.3 * math.cos(b), 0.06 + 0.27 * math.sin(b), base + 0.86), (-0.3 * math.cos(a), 0.06 + 0.27 * math.sin(a), base + 0.86)], dim(RATTAN, 0.85), (0, 1, 0.1))
    if rnd.random() < 0.6: T.box('sheet', -0.2, 0.2, 0.2, 0.36, base + 0.5, base + 0.9, rnd.choice((0xb0474a, 0xd8cdb8, 0x6f7f9a)), 'b')


for i, s in enumerate(posts):
    F.box('paint', s - 0.045, s + 0.045, D - 0.1, D - 0.01, base, base + 2.72, 0x3a2622, 'b'); F.k.bar('paint', F.P(s, D - 0.05, base + 2.7), F.P(s, 0.06, 8.42), 0.05, 0.07, 0x3a2622)
    if i == 6: break
    a, b = s, posts[i + 1]; c = (a + b) / 2; F.box('boards', a + 0.4, b - 0.4, D - 0.4, D - 0.04, base, base + 0.7, 0x3b3f49, 'b')              # (a planter between two posts, lime green trailing over it)
    for j in range(4):
        x, y_, _ = F.P(a + 0.4 + (b - a - 0.8) * (j + 0.5) / 4, D - 0.18, 0); clump(k, (x, y_, base + 0.72), (0.34, 0.26, 0.14), SHADY, i * 7 + j, 7, 3, rough=0.5); leafy(f, (x, y_, base + 0.8), (0.42, 0.34, 0.24), 80, LIME, 0.13, i * 7 + j, hollow=0.5, droop=0.5)
        if j % 2: x, y_, _ = F.P(a + 0.4 + (b - a - 0.8) * (j + 0.5) / 4, D + 0.02, 0); leafy(f, (x, y_, base + 0.42), (0.3, 0.14, 0.34), 24, LIME, 0.11, i * 7 + j + 3, hollow=0.4, droop=0.9)
    x, y_, _ = F.P(s, D - 0.32, 0) if i else F.P(s + 0.35, D - 0.32, 0); clump(k, (x, y_, base + 2.0), (0.24, 0.24, 0.2), PETUNIA, i, 7, 4, rough=0.5); leafy(f, (x, y_, base + 2.0), (0.38, 0.38, 0.34), 110, PETUNIA, 0.09, i, hollow=0.55, droop=0.6); f.tube('metal', [(x, y_, base + 2.2), (x, y_, base + 2.72)], 0.012, IRON, 3)
    for e in (-0.8, 0.8):                                                        # (two tables under each bay: a candle in a glass, a chair at each end)
        x, y_, _ = F.P(c + e, 1.15, 0); t.lathe('wood', x, y_, [(0.36, base + 0.71), (0.36, base + 0.75)], 0x4a3428, 8); f.lathe('paint', x, y_, [(0.2, base), (0.2, base + 0.03), (0.035, base + 0.06), (0.035, base + 0.71)], IRON, 6, cap=False)
        f.lathe('lamp', x + 0.06, y_, [(0.035, base + 0.76), (0.045, base + 0.84), (0.01, base + 0.86)], 0xffc065, 5); chair(c + e - 0.36, 0.62, 170); chair(c + e + 0.02, 1.72, 350)
    for j in range(5):                                                           # (bulbs on a wire under the cloth)
        x = a + (b - a) * (j + 0.5) / 5; h = base + 2.52 - 0.12 * math.sin(PI * (j + 0.5) / 5); p = F.P(x, D - 0.02 - 0.3, 0); f.lathe('lamp', *p[:2], [(0.012, h + 0.07), (0.045, h), (0.012, h - 0.06)], 0xffd08a, 5, cap=False)
    f.tube('metal', [F.P(a + (b - a) * j / 5, D - 0.32, base + 2.6 - 0.12 * math.sin(PI * j / 5)) for j in range(6)], 0.008, IRON, 3)
W = lambda s, o: (F.P(s, o, 0)[0] + O[0], F.P(s, o, 0)[1] + O[1])
a, b = W((s0 + s1) / 2, D / 2), math.degrees(math.atan2(F.d[1], F.d[0])); S.solid(*a, b, (s1 - s0) / 2, D / 2, base + 2.7)          # (its whole deck stands on the pavement: a car stops at the planters)
S.clear(*[(F.P(s, o, 0)[0] + O[0], F.P(s, o, 0)[1] + O[1]) for s, o in ((s0 - 0.8, -0.5), (s1 + 0.8, -0.5), (s1 + 0.8, D + 6.0), (s0 - 0.8, D + 6.0))])
S.save(dict(main=k, fine=f))
