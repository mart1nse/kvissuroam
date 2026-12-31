"""Tamme staadion's field: the crowned grass pitch, the red track with its eight lanes, both ends' jumping and throwing grounds, goals, shelters, the four 30 m masts, the scoreboard, flags and
the railing round it (the frame and where it is measured: tammekit.py; the ground's paint: src/world/tartu/tammeground.js; tools/tartu/README.md, "Tamme staadion").

    <python with bpy> tools/tartu/blender/tammeplats.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import LineString, Point, Polygon, box      # noqa: E402
from tammekit import *                                            # noqa: E402,F401,F403
from tammekit import COURT, GRASS, TARTAN, _c, _s                 # noqa: E402

R = random.Random(1932); Y0 = 29.7
S, k, f, F = site('tammeplats', 0, 0, Y0); q = F.small()
RED, REDP, GRN, GREY, SAND = 0x84382c, 0x7f463c, 0x5c8a2e, 0x918c84, 0xc9b28a
oval = lambda r: LineString([(-42.195, 0), (42.195, 0)]).buffer(r, quad_segs=24)

# ---------------------------------------------------------------- the ground
grass = box(-55, -36.4, 55.5, 36.4).intersection(oval(36.42))
red = box(-71.3, -46.4, 71.3, 46.4).union(oval(46.3))
sector = Polygon([(60.4, 26), (60.0, 0), *[(60.4 + 26 * math.sin(math.radians(a)), 26 - 26 * math.cos(math.radians(a))) for a in (6, 12, 18, 24, 30, 35)]])
pit = box(55.8, -31, 58.9, -21.6); circles = [(-57.8, 27, 1.25), (67.6, -16, 1.07), (60.4, 26, 1.07)]
holes = grass.union(sector).union(pit)
for u, w, r in circles: holes = holes.union(Point(u, w).buffer(r, quad_segs=6))
apron = box(-60, 46.4, 60, 53.2)
strip = red.union(box(-62, -49.4, 64, -46)).buffer(1.3, quad_segs=6).difference(red).difference(box(-200, 46.4, 200, 60))
lay(F, 'sport', grass, GRN, cell=3.0, kind=GRASS)
lay(F, 'sport', red.difference(holes), RED, cell=3.0, kind=TARTAN)
lay(F, 'sport', apron, REDP, cell=4.0, kind=COURT); lay(F, 'sport', box(-60, 53.2, 60, 56.1), 0x8b857d, cell=4.0, kind=COURT)
lay(F, 'sport', strip, 0xa39d92, cell=3.0, kind=COURT)
lay(F, 'sport', sector, 0x8d8a86, cell=3.0, kind=COURT); lay(F, 'sport', pit, SAND, up=0.015, cell=2.0, tone=0.05, kind=COURT)
for u, w, r in circles: lay(F, 'concrete', Point(u, w).buffer(r, quad_segs=6), 0xd6d2c9, up=0.022)

# ---------------------------------------------------------------- painted lines (the lanes and the pitch's own are in the program)
mark(F, [(-15.3, -46.2), (-15.1, -43.5), (-14.6, -40.5), (-13.8, -38.2), (-13.0, -36.6)])
for i in range(8):
    r = 36.5 + 1.22 * i
    for u in (-42.0, -41.0): mark(F, [(u, -r - 0.3), (u, -r - 0.92)])
    for u, n in ((41.7, 3), (42.75, 3)): mark(F, [(u, r + 0.12), (u, r + 1.1)], 0.05 if u < 42 else 0.22)
    mark(F, [(-70.5, r + 0.1), (-70.5, r + 0.62)], 0.3)
    for s in (1, -1): mark(F, [(s * 70.9, -s * (r + 0.1)), (s * 70.9, -s * (r + 0.62))], 0.3)
    # the staggers of the 200 and 400 m in the bends
    for a0, long in ((0, 7.04), (180, 3.52)):
        a = i * long / (r + 0.2) * 180 / math.pi * (1 if i else 0); c = -42.195 if a0 else 42.195; th = math.radians((90 if a0 == 0 else 270) - a); p = lambda e: (c + math.cos(th) * e, math.sin(th) * e); mark(F, [p(r + 0.03), p(r + 1.19)])
    for a, c, g in ((198 + i * 1.6, -42.195, 1), (222 + i * 2.1, -42.195, 1), (28 - i * 1.4, 42.195, 1), (312 + i * 1.3, 42.195, 1)):
        th = math.radians(a); mark(F, [(c + math.cos(th) * (r + 0.15), math.sin(th) * (r + 0.15)), (c + math.cos(th) * (r + 1.07), math.sin(th) * (r + 1.07))], 0.1, (0xeae4de, 0x7db4d8, 0xe2c14f, 0x79a86a)[(i + int(a)) % 4])
    # lane numbers: before the finish line, at the sprint's start and at the 200 m
    for u, w, g in ((43.4, r + 0.36, 1), (-66.7, r + 0.36, 1), (-43.6, -r - 0.36, -1)): letters(F, (u, w), (u, w + g), G(u, w) + 0.036, str(i + 1), 0.8, 0xeae4de, part='mark', flat=True)
for u in (-67.5, -57.5, -47.5): mark(F, [(u, 36.5), (u, 46.26)])
for u in (68.0,): mark(F, [(u, -36.5), (u, -46.26)])
for u, d in ((23.0, 1.6), (33.0, 2.6), (43.3, 3.4)): mark(F, [(u, 36.6), (u + d * 0.12, 39.0), (u + d * 0.35, 41.6), (u + d * 0.65, 44.0), (u + d, 46.2)])
mark(F, [(-47.6, -46.2), (-46.0, -43.6), (-43.4, -40.0), (-42.0, -36.6)])
# the west end: runways, the high jump's fan
for u in (-64.75, -63.35): mark(F, [(u, -17.2), (u, 19.0)])
for u in (-58.75, -57.35): mark(F, [(u, -23.0), (u, 4.0)]); mark(F, [(u, 10.2), (u, 23.0)])
for w, g in ((-2.0, -1), (2.0, 1)):
    mark(F, [(-78.4, w), (-65.0, w)]); mark(F, [(-63.2, w), (-59.0, w)]); mark(F, [(-57.2, w), (-55.8, w)])
    mark(F, [(-75.6, w), (-75.6, w * 7)]); mark(F, [(-71.9, w), (-71.9, w * 8), (-71.5, w * 9.4)])
mark(F, arc(-64, -17.0, 15.5, 60, 120)); mark(F, [(-55.9, -13.5), (-55.9, -9)]); mark(F, [(-55.9, 11), (-55.9, 16.5)])
# the east end: long jump's two runways, the hammer's and the shot's sectors
for u in (56.55, 57.95): mark(F, [(u, -21.4), (u, 34.0)])
mark(F, [(56.55, -13.0), (57.95, -13.0)], 0.2); mark(F, [(56.55, -10.4), (57.95, -10.4)], 0.2)
for w in (-8.5, -4.5): mark(F, [(58.2, w), (77.6, w)])
mark(F, [(60.4, 24.9), (60.02, 0.0)], 0.06, up=0.042); mark(F, [(61.0, 25.1), (60.4 + 26 * math.sin(math.radians(35)), 26 - 26 * math.cos(math.radians(35)))], 0.06, up=0.042)
for r in (15.2, 18.6): mark(F, [(60.4 + r * math.sin(math.radians(a)), 26 - r * math.cos(math.radians(a))) for a in range(0, 36, 5)], 0.06, up=0.042)
for g in (-1, 1): mark(F, [(67.0, -16 + g * 0.35), (58.0, -16 + g * 3.2)], 0.05)
mark(F, [(-40, 47.0), (40, 47.0)], 0.08, 0xd9d2c6)
# the pitch's kerb: a white rail a hand high round the inside of the track
r0 = [(p[0], p[1]) for p in oval(36.52).exterior.segmentize(3.6).coords]
for a, b in zip(r0, r0[1:]): q.bar('paint', (*a, G(*a) + 0.05), (*b, G(*b) + 0.05), 0.05, 0.05, WHITE, 'az')
for u in (55.62,): q.bar('paint', (u, -20, G(u, -20) + 0.04), (u, 34, G(u, 34) + 0.04), 0.06, 0.05, 0xd8d3c8)
P4 = [(55.75, -31.05), (58.95, -31.05), (58.95, -21.55), (55.75, -21.55), (55.75, -31.05)]
for a, b in zip(P4, P4[1:]): F.bar('paint', (*a, G(*a) + 0.045), (*b, G(*b) + 0.045), 0.1, 0.06, 0xe6e1d6)

# ---------------------------------------------------------------- goals, corner flags
goal(S, F, -52.5, 0, 180); goal(S, F, 52.5, 0, 0); goal(S, F, 28.6, 1.3, 0, deep=1.8)
for u in (-52.5, 52.5):
    for w in (-34, 34):
        y = G(u, w); F.tube('paint', [(u, w, y), (u, w, y + 1.55)], 0.018, 0xe6c23a, 5); q.face('sheet', [(u, w, y + 1.53), (u + 0.36, w + 0.03, y + 1.5), (u + 0.34, w, y + 1.2), (u, w, y + 1.2)], 0xd23a2a, (0, 1, 0))


def pad(u, w, hu, hw, h, col, side, cover=None):
    """A thick mat of foam: rounded edges, its seams, its underside in shade."""
    y = G(u, w) + 0.12; rings = [(0.0, 0.0), (0.06, -0.03), (h - 0.12, -0.03), (h - 0.03, 0.06), (h, 0.16)]
    def ring(z, i): a, b = hu - i, hw - i; e = 0.35; return [(u + x, w + v, y + z) for x, v in ((-a + e, -b), (a - e, -b), (a, -b + e), (a, b - e), (a - e, b), (-a + e, b), (-a, b - e), (-a, -b + e))]
    L = [ring(*r) for r in rings]
    for j, (A, B) in enumerate(zip(L, L[1:])):
        for i in range(8):
            m = (i + 1) % 8; ou = (A[i][0] + A[m][0]) / 2 - u, (A[i][1] + A[m][1]) / 2 - w; F.face('paint', [A[i], A[m], B[m], B[i]], side if j < 2 else col, (ou[0] / hu, ou[1] / hw, 0.3 if j > 1 else 0))
    T = L[-1]; F.face('paint', [T[0], T[1], T[4], T[5]], col, (0, 0, 1)); F.face('paint', [T[1], T[2], T[3], T[4]], col, (0, 0, 1)); F.face('paint', [T[0], T[5], T[6], T[7]], col, (0, 0, 1))
    for g in (-0.33, 0.33): q.box('paint', u - hu + 0.2, u + hu - 0.2, w + g * hw - 0.015, w + g * hw + 0.015, y + h - 0.01, y + h + 0.006, dim(col, 0.72), 'b')
    for x in (-hu + 0.3, 0, hu - 0.3): F.box('wood', u + x - 0.06, u + x + 0.06, w - hw + 0.1, w + hw - 0.1, y - 0.12, y, 0x8a7458)
    S.solid(*X(u, w), DEG, hu, hw, y + h)


BLUE = 0x4f97c9
pad(-63.95, -21.4, 3.3, 4.0, 0.72, BLUE, 0x3d7dab); pad(-63.95, -17.7, 2.7, 1.0, 0.55, BLUE, 0x3d7dab)
pad(-59.45, 7.1, 2.2, 3.0, 0.72, 0x58a5d6, 0x3d7dab)
for u in (-61.9, -57.0):                                          # high jump standards and the bar
    y = G(u, 3.75); F.lathe('metal', u, 3.75, [(0.26, y + 0.03), (0.24, y + 0.09), (0.03, y + 0.11)], STEEL, 8); F.tube('metal', [(u, 3.75, y), (u, 3.75, y + 2.4)], 0.025, WHITE, 6)
q.tube('paint', [(-61.9, 3.75, G(-60, 3.7) + 1.72), (-57.0, 3.75, G(-60, 3.7) + 1.72)], 0.016, 0xe6c23a, 6)
for g in (-1, 1):                                                 # the pole vault's: 6 m, on wheeled feet
    u, w = -64.05 + g * 2.95, -17.4; y = G(u, w); F.box('paint', u - 0.18, u + 0.18, w - 0.9, w + 0.9, y + 0.05, y + 0.2, 0x3d7dab); F.tube('metal', [(u, w, y + 0.2), (u, w, y + 5.6)], 0.045, ZINC, 6); F.bar('metal', (u, w + 0.8, y + 0.2), (u, w, y + 1.7), 0.04, 0.04, ZINC); S.post(*X(u, w), 0.1, y + 5)
q.tube('paint', [(-67.0, -17.4, G(-64, -17) + 4.4), (-61.1, -17.4, G(-64, -17) + 4.4)], 0.016, 0xe6c23a, 6)
y = G(-68.2, -5); F.box('paint', -68.6, -67.8, -7.2, -2.6, y + 0.05, y + 0.95, 0x9aa1a8); F.box('metal', -68.66, -67.74, -7.26, -2.54, y + 0.95, y + 1.0, ZINC); S.solid(*X(-68.2, -4.9), DEG, 0.45, 2.3, y + 1.0)
for w in (-2.8, -1.4): y = G(-62, w); F.box('paint', -62.6, -61.4, w - 0.45, w + 0.45, y + 0.04, y + 0.5, WHITE); F.box('wood', -62.65, -61.35, w - 0.5, w + 0.5, y + 0.5, y + 0.56, 0xb79868)


def hurdle(t, u, w, a, col=WHITE):
    H = t.turn((u, w), a); y = G(u, w)
    for g in (-0.55, 0.55): H.tube('metal', [(g, 0.55, y + 0.03), (g, 0, y + 0.03), (g, 0, y + 0.86)], 0.017, 0x9ea4ab, 5)
    H.box('paint', -0.6, 0.6, -0.02, 0.02, y + 0.84, y + 0.91, col); H.box('paint', -0.6, -0.3, -0.024, 0.024, y + 0.84, y + 0.91, 0xc4382c); H.box('paint', 0.3, 0.6, -0.024, 0.024, y + 0.84, y + 0.91, 0xc4382c)


hurdle(F, -74.0, 8.0, 0); hurdle(F, -72.6, 8.1, 3)
for u in span(-60.0, -56.0, 0.42) + span(36.2, 42.0, 0.42) + span(52.2, 54.6, 0.42): hurdle(q, u, -47.6, 90 + R.uniform(-3, 3))
for a, b in ((-55.4, -47.4), (-40.8, -34.6), (57.6, 63.4)):       # old bench stands of pipe and board by the back straight
    for i in range(3):
        w, h = -47.2 - i * 0.62, 0.42 + i * 0.36; y = G((a + b) / 2, w)
        for g in (0, 0.16): F.box('wood', a, b, w - 0.16 - g, w - 0.02 - g, y + h, y + h + 0.045, 0xa8a49a if i % 2 else 0x9d998f)
        for u in span(a + 0.3, b - 0.3, 2.0): F.tube('metal', [(u, w - 0.02, y), (u, w - 0.1, y + h)], 0.022, STEEL, 5); F.tube('metal', [(u, w - 0.34, y), (u, w - 0.24, y + h)], 0.022, STEEL, 5)
    S.solid(*X((a + b) / 2, -47.9), DEG, (b - a) / 2, 0.95, G((a + b) / 2, -48) + 1.2)


# ---------------------------------------------------------------- the trainers' shelters
def shell(a, b, w, g):
    """A long shelter of ribbed plastic on steel ribs, open to the pitch (g: which way that is), red to the seats' height."""
    y = G((a + b) / 2, w); prof = [(0.75, 0.0), (0.78, 0.5), (0.74, 1.0), (0.56, 1.5), (0.22, 1.86), (-0.22, 2.04), (-0.62, 2.0), (-0.86, 1.9)]; P = [(w - g * e, y + 0.06 + h) for e, h in prof]; n = round((b - a) / 1.55); U = [a + (b - a) * i / n for i in range(n + 1)]
    for i in range(n):
        for j, ((w0, h0), (w1, h1)) in enumerate(zip(P, P[1:])):
            o = (0, -(h1 - h0) * -g * -1, abs(w1 - w0)); F.face('poly', [(U[i], w0, h0), (U[i + 1], w0, h0), (U[i + 1], w1, h1), (U[i], w1, h1)], 0xd2402e if j == 0 else 0xe4574a if j == 1 else 0xd3dde6, o)
    for u in U: F.tube('metal', [(u, *p) for p in P], 0.028, 0xb9bec4, 5)
    for i in (0, 2, 4, 7): F.bar('metal', (a, *P[i]), (b, *P[i]), 0.05, 0.05, 0xb9bec4)
    for u in (a, b):
        for (w0, h0), (w1, h1) in zip(P, P[1:]): F.face('poly', [(u, w, y + 0.1), (u, w0, h0), (u, w1, h1)], 0xd3dde6, (-1 if u == a else 1, 0, 0))
    m = round((b - a) / 0.55)
    for i in range(m):                                            # (red seats on a beam)
        u = a + (i + 0.5) * (b - a) / m; q.box('paint', u - 0.21, u + 0.21, w - 0.5 * 0.45 - g * 0.2, w + 0.5 * 0.45 - g * 0.2, y + 0.42, y + 0.47, 0xc9412f); q.box('paint', u - 0.21, u + 0.21, w - g * 0.45 - 0.025, w - g * 0.45 + 0.025, y + 0.47, y + 0.82, 0xc9412f)
    F.box('metal', a + 0.05, b - 0.05, w - g * 0.2 - 0.05, w - g * 0.2 + 0.05, y + 0.3, y + 0.4, STEEL); F.box('concrete', a - 0.1, b + 0.1, w - 0.9, w + 0.9, y - 0.05, y + 0.06, CONC)
    S.solid(*X((a + b) / 2, w), DEG, (b - a) / 2, 0.85, y + 2.0)


shell(-15.0, -3.2, -48.0, 1); shell(3.0, 14.8, -48.0, 1)
def tent(a, b, w0, w1):
    """The two before the grandstand: a red back and sides, a white roof that sheds to the back."""
    y = G((a + b) / 2, (w0 + w1) / 2); n = 4; U = [a + (b - a) * i / n for i in range(n + 1)]; roof = [(w0 - 0.35, 2.42), (w0 + 0.4, 2.58), ((w0 + w1) / 2, 2.52), (w1 + 0.1, 2.15)]
    for u in U:
        F.tube('metal', [(u, w0, y), (u, w0, y + 2.45)], 0.03, WHITE, 6); F.tube('metal', [(u, w1, y), (u, w1, y + 2.15)], 0.03, WHITE, 6); F.tube('metal', [(u, w, y + h - 0.03) for w, h in roof], 0.025, WHITE, 5)
    for i in range(n):
        for (p, h), (r, g) in zip(roof, roof[1:]): F.face('sheet', [(U[i], p, y + h), (U[i + 1], p, y + h), (U[i + 1], r, y + g), (U[i], r, y + g)], 0xf0eee8, (0, 0, 1))
        F.face('sheet', [(U[i], w1, y + 0.1), (U[i + 1], w1, y + 0.1), (U[i + 1], w1, y + 2.15), (U[i], w1, y + 2.15)], 0xb93a2d, (0, 1, 0)); F.face('sheet', [(U[i], roof[0][0], y + 2.18), (U[i + 1], roof[0][0], y + 2.18), (U[i + 1], roof[0][0], y + 2.42), (U[i], roof[0][0], y + 2.42)], 0xb93a2d, (0, -1, 0))
    for u, g in ((a, -1), (b, 1)): F.face('sheet', [(u, w0 + 0.9, y + 0.1), (u, w1, y + 0.1), (u, w1, y + 2.15), (u, w0 + 0.9, y + 2.5)], 0xb93a2d, (g, 0, 0))
    m = round((b - a - 0.6) / 0.55)
    for i in range(m):
        u = a + 0.3 + (i + 0.5) * (b - a - 0.6) / m; q.box('paint', u - 0.21, u + 0.21, w1 - 0.85, w1 - 0.42, y + 0.42, y + 0.47, 0xd9d5cc); q.box('paint', u - 0.21, u + 0.21, w1 - 0.45, w1 - 0.4, y + 0.47, y + 0.85, 0xd9d5cc)
    F.box('metal', a + 0.3, b - 0.3, w1 - 0.68, w1 - 0.58, y + 0.3, y + 0.42, STEEL)
    S.solid(*X((a + b) / 2, (w0 + w1) / 2 + 0.4), DEG, (b - a) / 2, (w1 - w0) / 2 - 0.3, y + 2.4)


tent(-37.9, -28.9, 48.6, 50.9); tent(29.0, 38.4, 48.6, 50.9)
for u, w, c in ((-27.6, 49.5, WHITE), (-26.4, 49.5, WHITE), (16.2, 49.5, WHITE), (17.5, 49.5, WHITE), (-58, 50.5, 0xdad6cc)): y = G(u, w); F.box('paint', u - 0.45, u + 0.45, w - 0.4, w + 0.4, y, y + 0.85, c); F.box('paint', u - 0.5, u + 0.5, w - 0.45, w + 0.45, y + 0.85, y + 0.9, 0xb93a2d)
# boards along the outside of the track, with invented words
WORDS = (('TAMME STAADION', 0xb23327, WHITE), ('TARTU · 1932', 0x2f5a86, WHITE), ('JOOKSURING 400 M', WHITE, 0x2c2d33), ('KODUMURU', 0x3d6b3f, WHITE), ('EDASI, TARTU!', 0x6b4a86, WHITE), ('KERGEJÕUSTIK', 0xe0dccf, 0xb23327))
def board(a, b, h, i):
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); T = F.turn(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.degrees(math.atan2(d[1], d[0]))); y = G((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); s, bg, fg = WORDS[i % len(WORDS)]
    T.box('paint', -L / 2 + 0.03, L / 2 - 0.03, -0.03, 0.03, y + 0.06, y + h, bg); letters(T, (0, -0.03), (L, -0.03), y + h * 0.32, s, h * 0.42, fg, o=0.005, depth=0.004, mid=True)
    for g in (-L / 2 + 0.3, L / 2 - 0.3): T.bar('metal', (g, 0.03, y + h * 0.8), (g, 0.55, y + 0.02), 0.03, 0.03, STEEL)
    S.solid(*X((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), DEG + math.degrees(math.atan2(d[1], d[0])), L / 2, 0.05, y + h)


for i in range(6): board((-26.5 + i * 6.05 + (0 if i < 3 else 6.5), 54.6), (-20.6 + i * 6.05 + (0 if i < 3 else 6.5), 54.6), 0.9, i)
y = G(67, -1.5); F.box('paint', 62, 72, -1.6, -1.45, y + 0.02, y + 0.16, 0x3a3b40); F.box('paint', 55.62, 55.76, 15, 22, y + 0.02, y + 0.22, 0x3a3b40)

# ---------------------------------------------------------------- the hammer cage
C = [(57.2, -17.6, 5.2), (60.6, -18.9, 6.4), (64.2, -20.1, 7.4), (67.6, -20.7, 7.6), (70.4, -19.2, 7.6), (71.6, -16.2, 7.6), (70.6, -13.2, 7.6), (67.6, -11.9, 7.4), (63.2, -11.2, 6.4), (59.2, -10.4, 5.2)]
for i, (u, w, h) in enumerate(C):
    du, dw = u - 65.8, w + 16; L = math.hypot(du, dw); o = (du / L, dw / L); y = G(u, w); F.tube('metal', [(u + o[0] * 1.5, w + o[1] * 1.5, y), (u + o[0] * 1.15, w + o[1] * 1.15, y + h * 0.8), (u + o[0] * 0.1, w + o[1] * 0.1, y + h + 0.15)], 0.06, 0x9ba0a4, 7)
    F.lathe('metal', u + o[0] * 1.5, w + o[1] * 1.5, [(0.2, y + 0.02), (0.2, y + 0.06)], STEEL, 8); S.post(*X(u + o[0] * 1.5, w + o[1] * 1.5), 0.12, y + h)
    if i + 1 < len(C):
        r = C[i + 1]; z = G(r[0], r[1]); m = ((u + r[0]) / 2 + o[0] * 0.18, (w + r[1]) / 2 + o[1] * 0.18); hm = (h + r[2]) / 2 - 0.35; L = math.dist((u, w), r[:2])
        for a, ya, ha, b, yb, hb in (((u, w), y, h, m, (y + z) / 2, hm), (m, (y + z) / 2, hm, r[:2], z, r[2])):
            for e, g, x0, x1 in ((0.03, 0.5, 0.32, 0.06), (0.5, 1.0, 0.06, 0.0)):
                pp = lambda p, yy, hh, t_, x: (p[0] + o[0] * x, p[1] + o[1] * x, yy + hh * t_); F.face('netting', [pp(a, ya, ha, e, x0), pp(b, yb, hb, e, x0), pp(b, yb, hb, g, x1), pp(a, ya, ha, g, x1)], 0x7fb3a4, (o[0], o[1], 0), uv=[(0, ha * e), (L / 2, hb * e), (L / 2, hb * g), (0, ha * g)])
        F.bar('metal', (u, w, y + h), (r[0], r[1], z + r[2]), 0.015, 0.015, 0x8a8f94, 'az')
        S.wall(X(u, w), X(*r[:2]), top=y + 3, both=True)

# ---------------------------------------------------------------- the railing round it all, open at the grandstand and where the path comes in
line = red.union(box(-62, -49.4, 64, -46)).buffer(1.45, quad_segs=6).exterior
gate = box(-200, 45.5, 200, 60).union(box(45.8, -60, 53.4, -40))
for part in line.difference(gate).geoms:
    p = [(u, w, G(u, w)) for u, w in part.simplify(0.02).segmentize(8.0).coords]
    if part.length < 1: continue
    rail(F, p, 1.0, 2.6, 0x6b6f75, 1, 0.024, 0.05, 0.1)
    for a, b in zip(p, p[1:]): S.wall(X(*a[:2]), X(*b[:2]), top=max(a[2], b[2]) + 1.0, both=True)


# ---------------------------------------------------------------- the four masts
def mast(u, w):
    y = G(u, w); to = math.degrees(math.atan2(-w, -u * 0.75)); T = F.turn((u, w), to - 90)      # (v points at the pitch)
    F.lathe('concrete', u, w, [(0.75, y - 0.3), (0.75, y + 0.22), (0.7, y + 0.28), (0, y + 0.28)], CONC, 12)
    F.lathe('metal', u, w, [(0.42, y + 0.28), (0.42, y + 0.34), (0.30, y + 0.36), (0.29, y + 6), (0.24, y + 14), (0.18, y + 22), (0.13, y + 28.6)], 0xb4b8bb, 10, False)
    for h in (9.8, 19.6): F.lathe('metal', u, w, [(0.3 - h * 0.006, y + h), (0.3 - h * 0.006, y + h + 0.3)], 0xa2a6aa, 10, False)
    T.box('metal', -0.35, 0.35, -0.75, -0.42, y + 0.6, y + 1.7, 0x8d9297)
    for g in (-0.17, 0.17): T.bar('metal', (g, -0.42, y + 3), (g, -0.27, y + 27.6), 0.03, 0.03, ZINC, 'az')
    for i in range(0, 60): T.bar('metal', (-0.17, -0.42 + 0.15 * i / 60, y + 3 + i * 0.41), (0.17, -0.42 + 0.15 * i / 60, y + 3 + i * 0.41), 0.022, 0.022, ZINC, 'az')
    T.box('metal', -1.3, 1.3, -0.95, -0.1, y + 26.9, y + 26.95, 0x8d9297)                          # (a stage behind the lamps)
    for g in (-1.3, 1.3): T.bar('metal', (g, -0.95, y + 26.95), (g, -0.95, y + 27.95), 0.04, 0.04, ZINC)
    T.bar('metal', (-1.3, -0.95, y + 27.95), (1.3, -0.95, y + 27.95), 0.04, 0.04, ZINC); T.bar('metal', (-1.3, -0.95, y + 27.45), (1.3, -0.95, y + 27.45), 0.03, 0.03, ZINC)
    for g in (-1.05, 1.05): T.bar('metal', (g, 0.05, y + 27.0), (g, 0.05, y + 30.2), 0.07, 0.07, 0x9ba0a4)
    for j in range(4):
        h = y + 27.35 + j * 0.86; T.bar('metal', (-1.7, 0.1, h), (1.7, 0.1, h), 0.07, 0.09, 0x9ba0a4)
        for i in range(4):
            x = -1.36 + i * 0.907; a = 0.42 + 0.03 * j; ca, sa = math.cos(a), math.sin(a)             # (a floodlight, bent down to the pitch)
            L = lambda x_, v_, z_: (x + x_, 0.32 + v_ * ca + z_ * sa * 0.9, h + 0.1 - v_ * sa + z_ * ca)
            A = [(-0.3, 0.24, -0.27), (0.3, 0.24, -0.27), (0.3, 0.24, 0.27), (-0.3, 0.24, 0.27)]; B = [(-0.16, -0.16, -0.15), (0.16, -0.16, -0.15), (0.16, -0.16, 0.15), (-0.16, -0.16, 0.15)]
            T.face('lamp', [L(x_ * 0.92, v_, z_ * 0.92) for x_, v_, z_ in A], 0xfff3d2, (0, ca, -sa), lit=True)
            for m in range(4): n = (m + 1) % 4; T.face('metal', [L(*B[m]), L(*B[n]), L(*A[n]), L(*A[m])], 0x6f747a, ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))[m])
            T.face('metal', [L(*p) for p in B], 0x5d6167, (0, -ca, sa))
    S.post(*X(u, w), 0.75, y + 29)


for u, w in ((-68.0, -50.8), (70.4, -49.6), (70.5, 50.6), (-67.5, 55.0)): mast(u, w)

# ---------------------------------------------------------------- the scoreboard and the flags
B = F.turn((-88.6, -34.1), math.degrees(math.atan2(-8, 9))); gy = min(G(-93, -30), G(-84, -38)); BY = 38.0; ft = B.small()
for g in (-4.6, 4.6):
    a = B.P(g, 0); u, w = -88.6 + g * math.cos(math.atan2(-8, 9)), -34.1 + g * math.sin(math.atan2(-8, 9)); y = G(u, w)
    for e in (-0.32, 0.32): B.box('metal', g - 0.1, g + 0.1, e - 0.1, e + 0.1, y - 0.2, 42.6, 0xd4d6d6)
    for i in range(9): h = y + 0.4 + i * (42.2 - y) / 9; B.bar('metal', (g, -0.3, h), (g, 0.3, h + (42.2 - y) / 9 * 0.9), 0.05, 0.05, 0xc2c5c6)
    B.box('concrete', g - 0.7, g + 0.7, -0.8, 0.8, y - 0.4, y + 0.25, CONC); S.solid(*X(u, w), DEG + math.degrees(math.atan2(-8, 9)), 0.7, 0.8, 42)
B.box('paint', -5.2, 5.2, -0.42, 0.22, BY, 42.6, 0xdfe0de); B.box('paint', -5.0, 5.0, 0.2, 0.26, BY + 0.2, 42.4, 0x1f2126)
fr = lambda x, y, s, h, c, lamp=True: letters(B, (x, 0.26), (x - 1, 0.26), y, s, h, c, o=0.012, depth=0.006, part='lamp' if lamp else 'paint', font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
fr(3.3, 41.65, 'TAMME STAADION', 0.5, 0xf1ece0, False); fr(-2.7, 40.75, 'KODU', 0.42, 0xf1ece0, False); fr(4.3, 40.75, 'KÜLALINE', 0.42, 0xf1ece0, False)
fr(-2.9, 39.0, '2', 1.25, 0xff7a3c); fr(4.0, 39.0, '1', 1.25, 0xff7a3c); fr(1.75, 40.3, '19:32', 0.85, 0xffc24a); fr(1.05, 38.75, '2 . 4 5', 0.42, 0xff7a3c)
for i, c in enumerate(((0x2f6fb5, 0x26262b, 0xefece6), (0xb93428, 0xefece6, 0xb93428), (0x2f6fb5, 0x26262b, 0xefece6), (0xe8e4da, 0xb93428, 0xe8e4da), (0x2f6fb5, 0x26262b, 0xefece6), (0xb93428, 0xefece6, 0xb93428))):
    u, w = 84.5 + 7.0 * i / 5, 41 - 14.0 * i / 5; y = G(u, w); F.lathe('concrete', u, w, [(0.28, y - 0.2), (0.28, y + 0.12), (0, y + 0.12)], CONC, 8); F.lathe('paint', u, w, [(0.075, y + 0.1), (0.06, y + 5), (0.04, y + 10)], WHITE, 8, False); F.lathe('paint', u, w, [(0.0, y + 9.98), (0.08, y + 10.05), (0.0, y + 10.15)], 0xd9b24a, 8)
    n = 5; T = F.turn((u, w), 20); P = lambda a, b: (0.05 + 1.9 * a / n, 0.1 * math.sin(a * 1.3), y + 9.85 - 1.2 * b)
    for j in range(3):
        for a in range(n): T.face('sheet', [P(a, j / 3), P(a + 1, j / 3), P(a + 1, (j + 1) / 3), P(a, (j + 1) / 3)], c[j], (0, 1, 0))
    S.post(*X(u, w), 0.12, y + 10)

# ---------------------------------------------------------------- the road round it all, its pale line, the crossing before the service house
RING = [(-20, -70), (0, -70), (45, -67), (60, -62), (78, -52), (92, -36), (103, -18), (107, 0), (106, 15), (101, 33), (92, 48), (85, 55), (70, 67), (55, 74), (40, 78)]
RINGW = [(-20, -70), (-55, -72), (-68, -69), (-83, -62), (-97, -52), (-110, -38), (-119, -25), (-125, -10), (-127, 5), (-124, 32), (-116, 43), (-105, 55), (-90, 66), (-75, 73), (-62, 78)]


def smooth(p, n=6):
    """An even curve through the points."""
    out = []; q = [p[0], *p, p[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i / n; out.append(tuple(0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    return out + [p[-1]]


for r in (RING, RINGW):
    p = smooth(r); S.ground('tarmac', *[X(*e) for e in LineString(p).buffer(3.1, cap_style='flat', quad_segs=4).simplify(0.06).exterior.coords[:-1]]); mark(F, p, 0.1, 0xd8d4cc)
S.ground('tarmac', *[X(*e) for e in ((47.4, -68), (51.6, -68), (51.6, -46.5), (47.4, -46.5))]); S.ground('tarmac', *[X(*e) for e in ((58, 51.2), (82, 51.2), (86, 53), (81, 56.2), (58, 56.2))])
S.ground('tarmac', *[X(*e) for e in ((40, 80), (60, 71.5), (80, 63), (85.5, 66), (82, 83.5), (40, 83.5))])
for i in range(11):                                               # (its bars lie along the road)
    m_ = i / 10; a = (81.2 + 11.6 * m_, 53.6 + 4.6 * m_); mark(F, [(a[0] + 1.35, a[1] - 1.75), (a[0] - 1.35, a[1] + 1.75)], 0.5, 0xe2dfd8)
for i in range(8): u = 63.4 + i * 2.65; mark(F, [(u, 78.6 - i * 1.5), (u + 2.3, 83.0 - i * 1.5)], 0.1, 0xd8d4cc)

# ---------------------------------------------------------------- what the wheels feel, what gives way
S.ground('tarmac', *[X(*p) for p in red.union(apron).union(box(-60, 53, 60, 56)).simplify(0.05).exterior.coords[:-1]]); S.ground('grass', *[X(*p) for p in grass.simplify(0.05).exterior.coords[:-1]])
S.clear(*[X(*p) for p in red.union(apron).union(box(-62, -51, 64, -46)).buffer(2.5, quad_segs=4).simplify(0.3).exterior.coords[:-1]])
S.clear(X(-96, -28), X(-90, -42), X(-80, -40), X(-86, -26))
S.clear(*[X(*p) for p in ((-97, -40), (-84, -40), (-84, -20), (-97, -20))])      # (the flight's scoreboard passed for a tree)

if __name__ == '__main__':
    k.shade(1.6, 20, 0.6, others=[f]); f.shade(0.5, 8, 0.4, others=[k]); S.save(dict(main=k, fine=f))
