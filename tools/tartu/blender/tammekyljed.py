"""The grounds east of Tamme staadion: the artificial pitch in its green nets with its lights and goals, the service house with its terrace on posts, its walled yard, the pink paved
square, the beach volleyball courts and the children's oval (the frame: tammekit.py; tools/tartu/README.md, "Tamme staadion"). The house is measured on the laser flight of 2024, its
fronts off two pictures from the air.

    <python with bpy> tools/tartu/blender/tammekyljed.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import LineString, Point, Polygon, box      # noqa: E402
from tammekit import *                                            # noqa: E402,F401,F403
from tammekit import COURT, TURF                                  # noqa: E402

R = random.Random(1938); Y0 = 30.0
S, k, f, F = site('tammekyljed', 118, 8, Y0); q = F.small()

# ---------------------------------------------------------------- the artificial pitch
A = math.radians(14.0); L = lambda c, l: (145.5 + c * math.cos(A) - l * math.sin(A), 2 + c * math.sin(A) + l * math.cos(A))      # (across, along)
W0, W1, E = -30.2, 30.2, 51.0
lay(F, 'sport', Polygon([L(W0, -E), L(W1, -E), L(W1, E), L(W0, E)]), 0x44693f, cell=4.0, kind=TURF)
ring = [L(W0, E - 3.0), L(W0, -E), L(W1, -E), L(W1, E), L(W0 + 9.5, E)]          # (open at the corner by the paved square: the way in)
wire(F, ring, 5.0, 0x64a084, 0x7d9a88, 5.1, solid=S)
for a, b in zip(ring, ring[1:]): q.bar('metal', (*a, G(*a) + 1.1), (*b, G(*b) + 1.1), 0.05, 0.05, 0x7d9a88)
kerb = [L(W0, E - 3), L(W0, -E), L(W1, -E), L(W1, E), L(W0 + 9.5, E)]
for a, b in zip(kerb, kerb[1:]):
    P = [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for i in range(13)]
    for c, d in zip(P, P[1:]): F.bar('concrete', (*c, G(*c) + 0.03), (*d, G(*d) + 0.03), 0.12, 0.14, CONC)
goal(S, F, *L(0, 47.9), 104); goal(S, F, *L(0, -47.9), 284)
for u, w, t, wide in ((122.3, -13, 194, 5.0), (116.4, -2.5, 194, 5.0), (*L(20, 49.0), 104, 5.0), (131, 14, 100, 5.0), (*L(W1 - 1.6, -20), 14, 5.0)): goal(S, F, u, w, t, wide=wide, high=2.0, deep=1.4, top=0.6)
for c, l in ((W0 - 0.5, 37), (W0 - 0.5, 0.0), (W0 - 0.5, -36), (W1 + 0.5, 37), (W1 + 0.5, 0.0), (W1 + 0.5, -36)):      # its six masts, 16.5 m
    u, w = L(c, l); y = G(u, w); F.lathe('concrete', u, w, [(0.35, y - 0.2), (0.35, y + 0.18), (0, y + 0.18)], CONC, 10); F.lathe('metal', u, w, [(0.14, y + 0.15), (0.11, y + 8), (0.07, y + 16.4)], 0xa9aeb0, 9, False)
    T = F.turn((u, w), 14 + (90 if c > 0 else -90)); T.bar('metal', (-1.1, 0, y + 16.3), (1.1, 0, y + 16.3), 0.08, 0.08, 0x9ba0a4)
    for x in (-0.85, 0, 0.85):
        T.box('metal', x - 0.26, x + 0.26, -0.08, 0.34, y + 16.36, y + 16.6, 0x6f747a, 'b'); T.face('lamp', [(x - 0.23, -0.04, y + 16.35), (x + 0.23, -0.04, y + 16.35), (x + 0.23, 0.32, y + 16.35), (x - 0.23, 0.32, y + 16.35)], 0xfff3d2, (0, 0, -1), lit=True)
    S.post(*X(u, w), 0.18, y + 16)
for c, l in ((W0 + 1.6, 12), (W0 + 1.6, -10)):                    # two benches for the trainers
    T = F.turn(L(c, l), 104); y = G(*L(c, l))
    for h, v in ((0.44, 0.0), (0.44, 0.16), (0.72, 0.26), (0.88, 0.3)): T.box('wood', -2.2, 2.2, v - 0.06, v + 0.06, y + h, y + h + 0.04, 0xa98a5e)
    for x in (-1.9, 0, 1.9): T.bar('metal', (x, -0.05, y), (x, -0.05, y + 0.44), 0.05, 0.05, STEEL); T.bar('metal', (x, 0.2, y), (x, 0.32, y + 0.92), 0.05, 0.05, STEEL)
    S.solid(*X(*L(c, l)), DEG + 104, 2.2, 0.3, y + 0.9)
for i, (s, bg, fg) in enumerate((('TAMME MURU', 0x2f6f9c, WHITE), ('MÄNGIME!', 0xeae6da, 0xb23327), ('TARTU POISID JA TÜDRUKUD', 0x3d6b3f, WHITE))):
    a, b = L(-16 + i * 11.5, E - 0.12), L(-10 + i * 11.5 + (3 if i == 2 else 0), E - 0.12); n = math.dist(a, b); y = G(*a); T = F.turn(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 14); T.box('paint', -n / 2, n / 2, -0.03, 0.02, y + 1.15, y + 2.1, bg); letters(T, (0, -0.03), (n, -0.03), y + 1.45, s, 0.36, fg, o=0.005, depth=0.004, mid=True)

# ---------------------------------------------------------------- the service house: its own frame, a along the front, b away from the pitch
AT, TURN = (93.5, 65.1), 12.2; H = F.turn(AT, TURN); h = H.small(); _a = math.radians(TURN); B = lambda a, b: (AT[0] + a * math.cos(_a) - b * math.sin(_a), AT[1] + a * math.sin(_a) + b * math.cos(_a))
W = lambda a, b: X(*B(a, b)); D = DEG + TURN; g = lambda a, b: G(*B(a, b))
WALL, WALLD, DARK, ROOF, PANEL = 0x9a8a80, 0x7d7068, 0x4d4a4c, 0x4a474a, 0x8e9196
for base in (2714, 3390, 3851): S.house(base, *W(20 if base != 3390 else 2, 6), hide=True, r=60, reach=60)
S.free(*W(24, 6), D, 34, 13)


def clad(t, a, b, y0, y1, col, long=1.2, high=0.6, holes=(), out=None):
    """A wall of plates from a to b (its outside to the left of the way, as window's), each its own shade, thin joints between; holes [(s0, s1, y0, y1)]."""
    Lg = math.dist(a, b); d = ((b[0] - a[0]) / Lg, (b[1] - a[1]) / Lg); o = (d[1], -d[0], 0); P = lambda s, y: (a[0] + d[0] * s, a[1] + d[1] * s, y)
    su = sorted({0, Lg, *[x for z in holes for x in z[:2]]}); sy = sorted({y0, y1, *[x for z in holes for x in z[2:]]})
    for s0, s1 in zip(su, su[1:]):
        for h0, h1 in zip(sy, sy[1:]):
            if any(z[0] <= s0 + 1e-6 and s1 <= z[1] + 1e-6 and z[2] <= h0 + 1e-6 and h1 <= z[3] + 1e-6 for z in holes): continue
            for i, (x, z) in enumerate(zip(span(s0, s1, long), span(s0, s1, long)[1:])):
                Y = span(h0, h1, high)
                for y, v in zip(Y, Y[1:]): t.face('panels' if col == PANEL else 'plaster', [P(x, y), P(z, y), P(z, v), P(x, v)], dim(col, R.uniform(0.93, 1.05)), o)
    for z in holes:                                               # (the reveal, 14 cm deep)
        q_ = lambda s, y, e: (a[0] + d[0] * s - o[0] * e, a[1] + d[1] * s - o[1] * e, y); s0, s1, h0, h1 = z
        for p0, p1, n in (((s0, h0), (s1, h0), (0, 0, 1)), ((s0, h1), (s1, h1), (0, 0, -1)), ((s0, h0), (s0, h1), (*d, 0)), ((s1, h0), (s1, h1), (-d[0], -d[1], 0))): t.face('paint', [q_(*p0, 0), q_(*p1, 0), q_(*p1, 0.14), q_(*p0, 0.14)], 0x5a5653, n)


def opening(t, a, b, s0, s1, y0, y1, n=2, frame=0x4a4c50, lit=False, cross=None):
    Lg = math.dist(a, b); d = ((b[0] - a[0]) / Lg, (b[1] - a[1]) / Lg); e = 0.14; p = lambda s: (a[0] + d[0] * s - d[1] * e, a[1] + d[1] * s + d[0] * e)
    window(t, p(s0), p(s1), y0, y1, n, frame, sill=y0 > 31.6, bar=0.06, cross=cross)


def wall(t, a, b, y0, y1, col, wins, **o):
    """wins [(s0, s1, y0, y1, panes)]"""
    clad(t, a, b, y0, y1, col, holes=[w_[:4] for w_ in wins], **o)
    for w_ in wins: opening(t, a, b, *w_[:4], *w_[4:])


def flat(t, pts, y, col=ROOF, rim=0.45, edge=0xd9d8d4, tone=0.05):
    """A flat felt roof with its moss, a parapet round it with a pale sheet over."""
    for c in tris(pts, 3.0):
        moss = 0.5 + 0.5 * math.sin(c[0][0] * 0.9 + 1.7 * math.sin(c[0][1] * 0.7)); t.face('grit', [(*p, y) for p in c], mixed(col, 0x6d5a40, 0.35 * moss * R.random()), (0, 0, 1))
    n = len(pts); sg = 1 if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0 else -1
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; Lg = math.dist(a, b); d = ((b[0] - a[0]) / Lg, (b[1] - a[1]) / Lg); o = (d[1] * sg, -d[0] * sg)
        t.face('plaster', [(a[0] - o[0] * 0.25, a[1] - o[1] * 0.25, y), (b[0] - o[0] * 0.25, b[1] - o[1] * 0.25, y), (b[0] - o[0] * 0.25, b[1] - o[1] * 0.25, y + rim), (a[0] - o[0] * 0.25, a[1] - o[1] * 0.25, y + rim)], WALLD, (-o[0], -o[1], 0))
        t.bar('metal', (a[0] - o[0] * 0.1, a[1] - o[1] * 0.1, y + rim + 0.03), (b[0] - o[0] * 0.1, b[1] - o[1] * 0.1, y + rim + 0.03), 0.36, 0.07, edge)
        t.face('metal', [(*[a[e] + o[e] * 0.08 for e in (0, 1)], y + rim - 0.12), (*[b[e] + o[e] * 0.08 for e in (0, 1)], y + rim - 0.12), (*[b[e] + o[e] * 0.08 for e in (0, 1)], y + rim + 0.06), (*[a[e] + o[e] * 0.08 for e in (0, 1)], y + rim + 0.06)], edge, (*o, 0))


BA, BB, YB, YT = 12.4, 16.3, 30.8, 38.3
# the block at its head: two storeys, the lower one in the shade under the terrace
wall(H, (0, 0), (BA, 0), YB, YT + 0.45, WALL, [(1.2, 3.6, 31.25, 33.7, 2), (4.6, 7.6, 31.25, 33.7, 3), (8.8, 11.2, 31.25, 33.7, 2), (1.5, 3.9, 35.3, 37.0, 2), (5.1, 7.2, 34.55, 36.9, 2), (8.6, 11.0, 35.3, 37.0, 2)])
wall(H, (0, BB), (0, 0), YB, YT + 0.45, WALL, [(2.0, 4.4, 35.3, 37.0, 2), (7.2, 8.4, 34.55, 36.8, 1), (11.6, 14.0, 35.3, 37.0, 2), (3.0, 5.0, 32.0, 33.6, 2), (9.0, 12.0, 31.35, 33.7, 3)])
wall(H, (BA, 0), (BA, 3.6), YB, YT + 0.45, WALL, [(1.1, 2.4, 35.5, 37.0, 1), (0.9, 2.3, 31.2, 33.5, 1)])
clad(H, (BA, BB), (0, BB), YB, YT + 0.45, WALL)
flat(H, [(0, 0), (BA, 0), (BA, BB), (0, BB)], YT)
for a, b, x, z, y, c in ((3.4, 9.0, 0.35, 0.35, 0.8, 0xbfc1c0), (6.6, 6.6, 0.95, 0.3, 0.45, 0xc9cac8), (8.6, 9.5, 0.4, 0.4, 0.5, 0x8d9194), (11.3, 12.8, 0.5, 0.4, 1.2, 0x55524f)): H.box('metal', a - x, a + x, b - z, b + z, YT, YT + y, c)
H.lathe('metal', 3.4, 9.0, [(0.42, YT + 0.8), (0.42, YT + 1.15), (0, YT + 1.3)], 0xd0d2d0, 10)
# its terrace: a slab with planted strips on slim posts, a dark railing
TER = [(12.4, 0.0), (12.4, -6.4), (-0.2, -6.4), (-6.3, 4.1), (-6.2, BB), (0, BB), (0, 0)]; YTR = 34.42
for c in tris(TER, 2.0): H.face('grit', [(*p, YTR) for p in c], mixed(0xb3a17c, 0x7f8a4c, 0.6 * R.random() ** 2), (0, 0, 1)); H.face('concrete', [(*p, YTR - 0.42) for p in c][::-1], 0xa7a5a0, (0, 0, -1), lit=True)
edge = TER[:6]
for a, b in zip(edge[1:], edge[2:5]):
    Lg = math.dist(a, b); o = ((b[1] - a[1]) / Lg, -(b[0] - a[0]) / Lg); o = (-o[0], -o[1]) if (a[0] + o[0]) ** 2 + (a[1] + o[1]) ** 2 < a[0] ** 2 + a[1] ** 2 else o
    H.face('concrete', [(*a, YTR - 0.42), (*b, YTR - 0.42), (*b, YTR + 0.06), (*a, YTR + 0.06)], 0xaeb0b2, (*o, 0)); rail(H, [(*a, YTR + 0.05), (*b, YTR + 0.05)], 1.0, 1.6, 0x4a4748, 3)
    H.bar('wood', (*a, YTR + 1.06), (*b, YTR + 1.06), 0.11, 0.05, 0x6d4a35)
    S.wall(W(*a), W(*b), top=YTR + 1.05, low=YTR - 0.4, both=True)
a, b = TER[0], TER[1]; H.face('concrete', [(*a, YTR - 0.42), (*b, YTR - 0.42), (*b, YTR + 0.06), (*a, YTR + 0.06)], 0xaeb0b2, (1, 0, 0)); rail(H, [(*b, YTR + 0.05), (a[0], -0.1, YTR + 0.05)], 1.0, 1.6, 0x4a4748, 3); S.wall(W(*a), W(*b), top=YTR + 1.05, low=YTR - 0.4, both=True)
for a, b in ((11.9, -5.9), (6.0, -5.9), (0.2, -5.9), (-2.9, -0.6), (-5.7, 4.6), (-5.7, 10.2), (-5.7, 15.6)): H.box('paint', a - 0.13, a + 0.13, b - 0.13, b + 0.13, g(a, b) - 0.1, YTR - 0.42, 0xd6d7d6); S.post(*W(a, b), 0.16, YTR - 0.45)
for a, b in ((2.2, -4.6), (5.0, -3.0), (9.4, -4.4), (-4.4, 7.0), (-4.2, 12.0)):
    H.box('concrete', a - 0.8, a + 0.8, b - 0.35, b + 0.35, YTR, YTR + 0.45, 0xa39d92)
S.slab([W(*p) for p in TER], YTR); S.slab([W(*p) for p in ((0, 0), (BA, 0), (BA, BB), (0, BB))], YT)
# the long wing: windows in a row up in dark plates, a brown canopy on white posts over the lower row
G0, G1, F0, F1, YW = BA, 43.0, 3.6, 16.4, 38.9
n = 10; st = (G1 - G0) / n
up = [(st * i + 0.6, st * i + 2.45, 35.75, 37.55, 2) for i in range(n)]; dn = [(st * i + 0.45, st * i + 2.6, 31.5, 33.7, 3) for i in range(n)]; dn[3] = (st * 3 + 0.8, st * 3 + 2.2, 30.95, 33.4, 2); dn[7] = (st * 7 + 0.8, st * 7 + 2.2, 30.95, 33.4, 2)
wall(H, (G0, F0), (G1, F0), 28.0, YW, DARK, up + dn, long=1.53, high=1.0)
for i in range(n + 1): H.box('paint', G0 + st * i - 0.06, G0 + st * i + 0.06, F0 - 0.05, F0, 34.9, YW, 0x6b686a, 'b')
wall(H, (G1, F0), (G1, F1), 35.5, YW, 0xc3c4c2, [(2.2, 3.4, 37.0, 38.1, 1), (8.8, 10.0, 37.0, 38.1, 1)])
clad(H, (G1, F1), (G0, F1), 30.9, YW, DARK, long=1.53, high=1.2)
flat(H, [(G0, F0), (G1, F0), (G1, F1), (G0, F1)], YW, 0x46454a, 0.12, 0x5b5a5c)
H.box('metal', G0 - 0.1, G0 + 0.02, F0, F1, YT, YW + 0.1, 0xd9d8d4)
for i in range(4): a = G0 + 3 + i * 8; H.box('metal', a - 0.3, a + 0.3, 9.6, 10.2, YW, YW + 0.7, 0x8f9293)
H.box('wood', G0, G1, 1.35, F0, 34.5, 34.75, 0x6a4636); h.box('wood', G0, G1, 1.31, 1.36, 34.4, 34.82, 0x7c5240)
for i in range(0, n + 1): a = min(G0 + 0.15 + st * i, G1 - 0.1); H.box('paint', a - 0.07, a + 0.07, 1.5, 1.64, g(a, 1.6) - 0.1, 34.5, 0xdcdcd8); H.bar('wood', (a, 1.5, 34.45), (a, F0, 34.45), 0.09, 0.14, 0x5d3f32)
S.slab([W(*p) for p in ((G0, F0), (G1, F0), (G1, F1), (G0, F1))], YW); S.solid(*W((G0 + G1) / 2, (F0 + F1) / 2), D, (G1 - G0) / 2, (F1 - F0) / 2 - 0.05, YW - 0.35); S.solid(*W(BA / 2, BB / 2), D, BA / 2, BB / 2 - 0.05, YT - 0.35)
# the garage at the end, a storey lower at its yard
A0, A1, B0, B1, YG = 43.0, 55.4, 1.5, 14.3, 36.05
YD = lambda b: 28.1 + 1.45 * min(1, max(0, -b / 13.5))
wall(H, (A0, B0), (A1, B0), 27.9, YG + 0.2, 0x6d6766, [(0.9, 4.1, 28.15, 31.2, 1), (4.7, 7.9, 28.15, 31.2, 1), (8.9, 11.6, 28.15, 31.0, 1), *[(0.8 + i * 1.95, 2.35 + i * 1.95, 32.9, 34.5, 1) for i in range(6)]], long=1.55, high=0.75)
for s0, s1, y1 in ((0.9, 4.1, 31.2), (4.7, 7.9, 31.2), (8.9, 11.6, 31.0)):
    for i in range(7): y = 28.15 + (y1 - 28.15) * i / 7; H.box('metal', A0 + s0 + 0.03, A0 + s1 - 0.03, B0 + 0.08, B0 + 0.14, y + 0.01, y + (y1 - 28.15) / 7 - 0.015, 0x8a8e90)
clad(H, (A1, B0), (A1, B1), 28.6, YG + 0.2, 0x6d6766); clad(H, (A1, B1), (A0, B1), 30.9, YG + 0.2, 0x6d6766)
flat(H, [(A0, B0), (A1, B0), (A1, B1), (A0, B1)], YG, 0x46454a, 0.2)
S.slab([W(*p) for p in ((A0, B0), (A1, B0), (A1, B1), (A0, B1))], YG); S.solid(*W((A0 + A1) / 2, (B0 + B1) / 2), D, (A1 - A0) / 2, (B1 - B0) / 2 - 0.05, YG - 0.35)
yard = Polygon([(A0 + 0.1, -12), (A1, -12), (A1, B0), (A0 + 0.1, B0)])
for c in tris(yard, 2.0): H.face('concrete', [(*p, g(*p) + 0.03) for p in c], dim(0xaaa59b, R.uniform(0.94, 1.03)), (0, 0, 1), lit=True)
for a, sgn in ((A0, 1), (A1 + 0.15, -1)):                         # (the ground on both sides stands higher: its two walls)
    P = [(a, -11.5 + i * 13.0 / 6) for i in range(7)]
    for p, r in zip(P, P[1:]):
        t0, t1 = (max(G(*B(p_[0] - sgn * 1.6, p_[1])), YD(p_[1])) + 0.25 for p_ in (p, r)); H.face('concrete', [(p[0] + 0.11, p[1], 27.8), (r[0] + 0.11, r[1], 27.8), (r[0] + 0.11, r[1], t1), (p[0] + 0.11, p[1], t0)], CONC, (1, 0, 0)); H.face('concrete', [(p[0] - 0.11, p[1], 27.8), (r[0] - 0.11, r[1], 27.8), (r[0] - 0.11, r[1], t1), (p[0] - 0.11, p[1], t0)], CONC, (-1, 0, 0))
        H.face('concrete', [(p[0] - 0.11, p[1], t0), (p[0] + 0.11, p[1], t0), (r[0] + 0.11, r[1], t1), (r[0] - 0.11, r[1], t1)], 0xc4c0b7, (0, 0, 1)); S.wall(W(*p), W(*r), top=max(t0, t1), both=True)
    rail(H, [(p[0], p[1], max(G(*B(p[0] - sgn * 1.6, p[1])), YD(p[1])) + 0.25) for p in P[1:]], 0.9, 2.0, 0x55585f, 2)
for i, c in enumerate((0x3d5f45, 0x3d5f45, 0x77797b)): H.box('paint', 53.6, 54.6, -9.6 + i * 1.3, -8.5 + i * 1.3, g(54, -9) + 0.08, g(54, -9) + 1.2, c); H.box('paint', 53.55, 54.65, -9.65 + i * 1.3, -8.45 + i * 1.3, g(54, -9) + 1.2, g(54, -9) + 1.3, dim(c, 0.8))
S.solid(*W(54.1, -7.8), D, 0.6, 2.0, 31)
# the paved square before it, the walk along the pitch
SQ = Polygon([(97.5, 46.5), (109.5, 49.3), (107.0, 60.0), (106.4, 63.2), (92.6, 59.9), (89.6, 57.4)])
lay(F, 'pavers', SQ, 0xb98a7e, up=0.03, cell=2.0, tone=0.03); under = Polygon([B(*p) for p in ((12.4, 0), (12.4, -6.4), (-0.2, -6.4), (-6.3, 4.1), (-6.2, 16.2), (0, 16.2), (0, 0))]); lay(F, 'pavers', under.difference(SQ), 0x9f938a, up=0.03, cell=2.0)
S.ground('pavers', *[X(*p) for p in SQ.union(under).buffer(0.01).simplify(0.05).exterior.coords[:-1]]); S.ground('pavers', *[X(*p) for p in ((109.4, 49.4), (152, 58.4), (151.3, 61.8), (108.6, 52.8))]); S.ground('grass', *[X(*p) for p in ((108.6, 53.2), (135.2, 59.2), (132.3, 73), (107, 68.4), (107.2, 60))])
S.ground('tarmac', *[W(*p) for p in ((A0, -12), (A1, -12), (A1, B0), (A0, B0))])
for a in (3.5, 8.0):                                              # benches on the square
    T = F.turn((99.0 + a * 0.97, 58.4 + a * 0.235), 13); y = G(99 + a, 59)
    for v in (-0.16, 0, 0.16): T.box('wood', -0.9, 0.9, v - 0.06, v + 0.06, y + 0.42, y + 0.47, 0xa98a5e)
    for x in (-0.7, 0.7): T.box('concrete', x - 0.07, x + 0.07, -0.2, 0.2, y, y + 0.42, CONC)

# ---------------------------------------------------------------- beach volleyball, the children's oval, its shelter
SANDC = 0xa8946f
S.ground('grass', *[X(*p) for p in ((-30, -74), (0, -74), (46, -71), (62, -66), (81, -55), (95, -39), (106.5, -19), (110.4, 0), (114, -2), (127, -55), (129, -62), (118, -70), (80, -83), (40, -94), (0, -99), (-30, -99))])
for poly in (Polygon([(100.5, -40), (104, -54), (108, -59.5), (120.5, -59), (124, -56), (120, -46), (112.5, -35.5), (106, -38)]), Point(94, -55).buffer(4.8, quad_segs=5)):
    lay(F, 'sport', poly.buffer(0.6).buffer(-0.6), SANDC, up=0.035, cell=3.0, tone=0.0, kind=COURT); S.ground('gravel', *[X(*p) for p in poly.simplify(0.3).exterior.coords[:-1]])
V = F.turn((112, -48), 105)
for g_ in (-4.9, 4.9):
    p = B_ = (112 + g_ * math.cos(math.radians(105)), -48 + g_ * math.sin(math.radians(105))); y = G(*p); V.tube('metal', [(g_, 0, y), (g_, 0, y + 2.55)], 0.05, 0x3f6b9a, 7); S.post(*X(*p), 0.1, y + 2.5)
y = G(112, -48); sheet(V, 'twine', (-4.8, 0), (4.8, 0), y + 1.45, y + 2.43, 0x5a5d60)
for e in (1.45, 2.43): V.bar('sheet', (-4.8, 0, y + e), (4.8, 0, y + e), 0.02, 0.07, 0xe6c23a)
for a, b in (((-4, -8), (4, -8)), ((4, -8), (4, 8)), ((4, 8), (-4, 8)), ((-4, 8), (-4, -8))): P = [V.P(*p, 0) if False else (112 + p[0] * math.cos(math.radians(105)) - p[1] * math.sin(math.radians(105)), -48 + p[0] * math.sin(math.radians(105)) + p[1] * math.cos(math.radians(105))) for p in (a, b)]; mark(F, P, 0.06, 0x3f6b9a, up=0.05)
OV = Polygon([(16.5 + 14.5 * math.cos(t * math.pi / 14), -82 + 8.4 * math.sin(t * math.pi / 14)) for t in range(28)]); lay(F, 'sport', OV, 0x8fa27c, cell=3.0, kind=COURT); c = list(OV.exterior.coords)
for i, (a, b) in enumerate(zip(c, c[1:])):
    F.bar('wood', (*a, G(*a) + 0.09), (*b, G(*b) + 0.09), 0.1, 0.2, 0x8d7a5c)
mark(F, arc(16.5, -82, 3.0, 0, 360, 18), 0.07, 0xe9e6dc); mark(F, [(16.5, -90), (16.5, -74)], 0.07, 0xe9e6dc)
goal(S, F, 5.4, -82, 180, wide=3.0, high=2.0, deep=1.0, top=0.5); goal(S, F, 27.6, -82, 0, wide=3.0, high=2.0, deep=1.0, top=0.5)
T = F.turn((50.5, -74.2), -12); y = G(50.5, -74.2)                # the red shelter by the road
for a, b in ((-2.3, -2.6), (2.3, -2.6), (-2.3, 2.6), (2.3, 2.6), (-2.3, 0), (2.3, 0)): T.box('wood', a - 0.08, a + 0.08, b - 0.08, b + 0.08, y - 0.1, y + 2.45, 0x7a5a40)
for b in (-2.6, 2.6): T.box('wood', -2.6, 2.6, b - 0.07, b + 0.07, y + 2.4, y + 2.58, 0x7a5a40)
for s in (-1, 1):
    for i in range(6): p0, p1 = (s * (2.75 - i * 0.46), y + 2.5 + i * 0.13), (s * (2.75 - (i + 1) * 0.46), y + 2.5 + (i + 1) * 0.13); T.face('metal', [(p0[0], -3.0, p0[1]), (p0[0], 3.0, p0[1]), (p1[0], 3.0, p1[1]), (p1[0], -3.0, p1[1])], 0x7d3427, (s * 0.27, 0, 0.96)); T.face('wood', [(p0[0], -3.0, p0[1] - 0.05), (p0[0], 3.0, p0[1] - 0.05), (p1[0], 3.0, p1[1] - 0.05), (p1[0], -3.0, p1[1] - 0.05)], 0x8d7050, (0, 0, -1), lit=True)
T.bar('metal', (0, -3.05, y + 3.3), (0, 3.05, y + 3.3), 0.24, 0.05, 0x6b2c21)
T.box('wood', -1.9, -1.5, -2.2, 2.2, y + 0.42, y + 0.47, 0xa98a5e); T.box('wood', -0.5, 0.5, -1.4, 1.4, y + 0.7, y + 0.76, 0xa98a5e); T.box('wood', -0.08, 0.08, -1.2, 1.2, y, y + 0.7, 0x7a5a40); S.solid(*X(50.5, -74.2), DEG - 12, 2.4, 2.7, y + 2.4)
# play things among the trees: a climbing frame with a slide, swings
u, w = 66, -76; y = G(u, w); T = F.turn((u, w), 20)
for a in (-0.7, 0.7):
    for b in (-0.7, 0.7): T.box('wood', a - 0.05, a + 0.05, b - 0.05, b + 0.05, y - 0.1, y + 2.7, 0x9a7a50)
T.box('wood', -0.75, 0.75, -0.75, 0.75, y + 1.35, y + 1.42, 0xa98a5e)
for s in (-1, 1): T.face('metal', [(s * 0.95, -0.95, y + 2.6), (s * 0.95, 0.95, y + 2.6), (0, 0.95, y + 3.25), (0, -0.95, y + 3.25)], 0x3f7a9c, (s * 0.55, 0, 0.83))
T.face('metal', [(-0.28, 0.75, y + 1.4), (0.28, 0.75, y + 1.4), (0.28, 3.4, y + 0.25), (-0.28, 3.4, y + 0.25)], 0xc9ccce, (0, 0.4, 0.92))
for a in (-0.3, 0.3): T.bar('paint', (a, 0.75, y + 1.5), (a, 3.4, y + 0.35), 0.04, 0.16, 0xd9a43a)
for i in range(5): T.bar('wood', (-0.65, -0.95 - 0.05 * (4 - i), y + 0.28 * i + 0.1), (0.65, -0.95 - 0.05 * (4 - i), y + 0.28 * i + 0.1), 0.05, 0.05, 0x9a7a50)
S.solid(*X(u, w), DEG + 20, 0.8, 0.9, y + 2.6)
u, w = 76, -72; y = G(u, w); T = F.turn((u, w), -15); T.bar('wood', (-2.2, 0, y + 2.3), (2.2, 0, y + 2.3), 0.11, 0.11, 0x9a7a50)
for a in (-2.1, 2.1):
    for b in (-0.9, 0.9): T.bar('wood', (a, b, y - 0.05), (a, 0, y + 2.3), 0.09, 0.09, 0x9a7a50)
    S.post(*X(u + a * math.cos(math.radians(-15)), w + a * math.sin(math.radians(-15))), 0.3, y + 2.3)
for a in (-1.0, 1.0):
    for x in (-0.22, 0.22): T.bar('metal', (a + x, 0, y + 2.25), (a + x, 0, y + 0.5), 0.012, 0.012, ZINC)
    T.box('paint', a - 0.24, a + 0.24, -0.09, 0.09, y + 0.46, y + 0.5, 0x2c2d33)

# trees the flight of 2024 has here and the map's lists have not: the limes in the row along the street, the mixed ones over the playground and behind the pitch
for u, w, h_, cr, kind in ((37, 87.6, 18, 7.5, 0), (44.5, 87.3, 18.5, 7.5, 0), (52, 87.2, 19.5, 8, 0), (59.6, 87.6, 19.5, 8, 0), (66.8, 88.4, 17.5, 7, 0), (-39, 85.8, 16, 7.5, 0),
                           (37, -76, 15, 11, 7), (53, -86.3, 18, 9, 0), (71, -81, 19, 9, 0), (88, -76, 20, 8, 1), (76, -67.5, 19.5, 9, 7), (84, -65, 17, 8, 0), (161, -57, 19, 9, 0), (172, -51.5, 18, 10, 7), (175, -64.5, 17, 12, 2)): S.plant(*X(u, w), h_, cr, kind)

S.clear(*[X(*L(c, l)) for c, l in ((W0 - 1, -E - 1), (W1 + 1, -E - 1), (W1 + 1, E + 1), (W0 - 1, E + 1))]); S.clear(*[X(*p) for p in SQ.union(under).buffer(1.0).simplify(0.2).exterior.coords[:-1]])
S.clear(*[W(*p) for p in ((-7, -7), (13.5, -7), (13.5, 0.5), (42, 0.5), (42, -12.5), (56.5, -12.5), (56.5, 15), (43, 17.2), (-7, 17.2))]); S.clear(X(100, -36), X(103, -59), X(120, -59), X(112, -34)); S.clear(*[X(*p) for p in list(OV.buffer(0.6).simplify(0.3).exterior.coords)[:-1]])

if __name__ == '__main__':
    k.shade(1.8, 20, 0.6, others=[f]); f.shade(0.5, 8, 0.4, others=[k]); S.save(dict(main=k, fine=f))
