"""The grounds west of Tamme staadion: the two basketball courts, the yard behind them, the tennis courts with their houses, the training grass with its strip of tartan and the
discus cage (the frame: tammekit.py; tools/tartu/README.md, "Tamme staadion"). Placed on the straight air photos and the laser flight of 2024.

    <python with bpy> tools/tartu/blender/tammelaas.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, box                         # noqa: E402
from tammekit import *                                            # noqa: E402,F401,F403
from tammekit import COURT, GRASS, TARTAN                         # noqa: E402

R = random.Random(1932); Y0 = 31.0
S, k, f, F = site('tammelaas', -110, -20, Y0); q = F.small()
LINE = 0xe6e2da
rect = lambda u0, u1, w0, w1: [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]
ground = lambda kind, u0, u1, w0, w1: S.ground(kind, *[X(*p) for p in rect(u0, u1, w0, w1)])

# ---------------------------------------------------------------- basketball: two courts of orange tiles in a dark yard
ground('tarmac', -156.5, -126.5, 38.5, 73)
lay(F, 'tarmac', box(-156, 39, -127, 72.6), 0x5d5e64, up=0.025, cell=4.0)
for w0, w1 in ((40.2, 55.2), (56.6, 71.6)):
    u0, u1, m = -155.2, -127.8, (w0 + w1) / 2; c = (u0 + u1) / 2; n = (w1 - w0) / 2 - 0.35; h = (u1 - u0) / 2 - 0.4
    lay(F, 'sport', box(u0, w0, u1, w1), 0x9a4a30, up=0.04, cell=2.4, tone=0.025, kind=COURT)
    for s in (-1, 1):                                             # the keys, black, the hoops and their arcs
        e = c + s * h; lay(F, 'sport', box(min(e, e - s * 5.6), m - 2.45, max(e, e - s * 5.6), m + 2.45), 0x34353a, up=0.05, cell=3.0, kind=COURT)
        mark(F, [(e, m - 2.45), (e - s * 5.6, m - 2.45), (e - s * 5.6, m + 2.45), (e, m + 2.45)], 0.05, LINE, up=0.06); mark(F, arc(e - s * 5.6, m, 1.8, 90 if s > 0 else -90, 270 if s > 0 else 90, 12), 0.05, LINE, up=0.06)
        a = math.degrees(math.acos((n - 0.6) / 6.6)); mark(F, [(e, m - n + 0.6), *[(e - s * (1.575 + 6.6 * math.sin(math.radians(t))), m - 6.6 * math.cos(math.radians(t))) for t in [a + (180 - 2 * a) * i / 16 for i in range(17)]], (e, m + n - 0.6)], 0.05, LINE, up=0.06)
        T = F.turn((e + s * 1.0, m), 90 if s > 0 else -90); t = T.small(); y = G(e, m)      # (the post, its arm out over the court along the turn's own depth)
        o = T.front if False else None
        P = lambda d, x, h_: (*[(e + s * 1.0 - s * d, m + x)[i] for i in (0, 1)], y + h_)
        F.box('metal', *sorted((P(0, 0, 0)[0] - 0.1, P(0, 0, 0)[0] + 0.1)), m - 0.1, m + 0.1, y - 0.1, y + 3.55, BLACK); F.bar('metal', P(0, 0, 3.45), P(2.1, 0, 3.45), 0.13, 0.13, BLACK); F.bar('metal', P(0, 0, 2.5), P(1.3, 0, 3.4), 0.08, 0.08, BLACK)
        b = 2.18; F.face('clear', [P(b, -0.9, 2.9), P(b, 0.9, 2.9), P(b, 0.9, 3.95), P(b, -0.9, 3.95)], 0xffffff, (-s, 0, 0), lit=True)
        for x0, h0, x1, h1, th in ((-0.9, 2.9, 0.9, 2.9, 0.05), (-0.9, 3.95, 0.9, 3.95, 0.05), (-0.9, 2.9, -0.9, 3.95, 0.05), (0.9, 2.9, 0.9, 3.95, 0.05), (-0.3, 3.05, 0.3, 3.05, 0.04), (-0.3, 3.5, 0.3, 3.5, 0.04), (-0.3, 3.05, -0.3, 3.5, 0.04), (0.3, 3.05, 0.3, 3.5, 0.04)): F.bar('metal', P(b + 0.01, x0, h0), P(b + 0.01, x1, h1), th, th, WHITE)
        rim = [P(b + 0.38 + 0.23 * math.cos(z * math.pi / 6), 0.23 * math.sin(z * math.pi / 6), 3.05) for z in range(13)]; q.tube('metal', rim, 0.018, 0xc6552c, 5)
        low = [P(b + 0.38 + 0.13 * math.cos(z * math.pi / 6), 0.13 * math.sin(z * math.pi / 6), 2.62) for z in range(13)]
        for z in range(12): q.bar('metal', rim[z], low[(z + 1) % 12], 0.012, 0.012, WHITE); q.bar('metal', rim[z], low[(z - 1) % 12], 0.012, 0.012, WHITE)
        S.post(*X(e + s * 1.0, m), 0.16, y + 3.4)
    mark(F, [(c - h, m - n), (c + h, m - n), (c + h, m + n), (c - h, m + n), (c - h, m - n)], 0.05, LINE, up=0.06); mark(F, [(c, m - n), (c, m + n)], 0.05, LINE, up=0.06)
    lay(F, 'sport', Polygon(arc(c, m, 1.8, 0, 360, 24)[:-1]), 0x34353a, up=0.05, cell=3.0, kind=COURT); mark(F, arc(c, m, 1.8, 0, 360, 24), 0.05, LINE, up=0.06)
for w in (41, 48.5, 56, 63.5, 71): F.tube('metal', [(-127.1, w, G(-127.1, w) - 0.1), (-127.1, w, G(-127.1, w) + 1.0)], 0.04, ZINC, 7); S.post(*X(-127.1, w), 0.08, G(-127.1, w) + 1)
for w in (44.7, 52.2, 60, 67.3):                                  # benches along the courts
    T = F.turn((-126.3, w), 90); y = G(-126.3, w)
    for v in (-0.16, 0, 0.16): T.box('wood', -0.95, 0.95, v - 0.06, v + 0.06, y + 0.42, y + 0.47, 0xa98a5e)
    for x in (-0.7, 0.7): T.box('concrete', x - 0.06, x + 0.06, -0.2, 0.2, y - 0.05, y + 0.42, CONC)

# ---------------------------------------------------------------- the yard behind them, its island and shed
for r in ((-152.5, -130, 25, 38.8), (-152.5, -143, 18, 25), (-150, -128.5, -4, 14.5)): ground('tarmac', *r)
P = [(-131.4, 0.5), (-131.4, 14.4)]; F.bar('concrete', (*P[0], G(*P[0]) + 0.25), (*P[1], G(*P[1]) + 0.25), 0.25, 0.6, CONCD); S.wall(X(*P[0]), X(*P[1]), top=G(*P[0]) + 0.55, both=True)
for i in range(6): u = -149.5 + i * 2.7; mark(F, [(u, 33.5), (u, 38.4)], 0.1, 0xd8d4cc)


def hip(t, a0, a1, b0, b1, y, eave, top, over, col, wall, part='metal', wins=()):
    """A little house under a hipped sheet roof."""
    A, B_ = (a0 - over, b0 - over), (a1 + over, b1 + over); c = (b0 + b1) / 2; r = (B_[1] - A[1]) / 2; w0, w1 = A[0] + r, B_[0] - r
    if w0 > w1: w0 = w1 = (w0 + w1) / 2
    for pts, o in (([(A[0], A[1]), (B_[0], A[1]), (w1, c), (w0, c)], (0, -1)), ([(B_[0], B_[1]), (A[0], B_[1]), (w0, c), (w1, c)], (0, 1)), ([(B_[0], A[1]), (B_[0], B_[1]), (w1, c)], (1, 0)), ([(A[0], B_[1]), (A[0], A[1]), (w0, c)], (-1, 0))):
        n = 8                                                     # (sheets with a seam between)
        e = pts[:2]; tp = pts[2:] if len(pts) == 4 else [pts[2], pts[2]]
        for i in range(n):
            g0, g1 = i / n, (i + 1) / n; m = lambda p, z, s: (p[0] + (z[0] - p[0]) * s, p[1] + (z[1] - p[1]) * s)
            p0, p1, p2, p3 = m(e[0], e[1], g0), m(e[0], e[1], g1), m(tp[1], tp[0], g1), m(tp[1], tp[0], g0); quad = [(*p0, y + eave), (*p1, y + eave), (*p2, y + top)] + ([(*p3, y + top)] if math.dist(p2, p3) > 0.02 else [])
            t.face(part, quad, dim(col, 0.95 + 0.08 * (i % 2)), (*[x * 0.4 for x in o], 0.9))
        t.face('wood', [(*e[0], y + eave - 0.16), (*e[1], y + eave - 0.16), (*e[1], y + eave + 0.02), (*e[0], y + eave + 0.02)], dim(col, 0.7), (*o, 0))
    t.face('wood', [(A[0], A[1], y + eave - 0.03), (B_[0], A[1], y + eave - 0.03), (B_[0], B_[1], y + eave - 0.03), (A[0], B_[1], y + eave - 0.03)], 0x8d7a62, (0, 0, -1), lit=True)
    for i, (p, r_) in enumerate((((a0, b0), (a1, b0)), ((a1, b0), (a1, b1)), ((a1, b1), (a0, b1)), ((a0, b1), (a0, b0)))):
        L_ = math.dist(p, r_); d = ((r_[0] - p[0]) / L_, (r_[1] - p[1]) / L_); o = (d[1], -d[0], 0); at = lambda s, h_, e=0: (p[0] + d[0] * s + o[0] * e, p[1] + d[1] * s + o[1] * e, y + h_)
        H = span(-0.3, eave, 0.2)
        for h0, h1 in zip(H, H[1:]): t.face('boards', [at(0, h0), at(L_, h0), at(L_, h1), at(0, h1)], dim(wall, R.uniform(0.92, 1.04)), o)
        for j, s0, s1, h0, h1 in wins:
            if j != i: continue
            a, b = at(s0, 0, 0.03), at(s1, 0, 0.03); window(t, a[:2], b[:2], y + h0, y + h1, max(1, round((s1 - s0) / 0.8)), 0xe5e1d6, deep=0.02)


hip(F.turn((-152.5, 15.5), 0), -2.4, 2.4, -2.0, 2.0, G(-152.5, 15.5), 2.2, 2.9, 0.3, 0x5c5f64, 0x8a7a62); S.solid(*X(-152.5, 15.5), DEG, 2.4, 2.0, G(-152.5, 15.5) + 2.6)

# ---------------------------------------------------------------- tennis: clay-red courts on green, the high fence round them
TN = (-153, -120.8, -67, -28.5); lay(F, 'sport', box(TN[0], TN[2], TN[1], TN[3]), 0x47684f, up=0.03, cell=4.0, tone=0.02, kind=COURT); ground('tarmac', *TN)
for u0, u1 in ((-152.0, -141.0), (-134.6, -123.6)):
    c, m = (u0 + u1) / 2, -48.0; lay(F, 'sport', box(u0, m - 11.9, u1, m + 11.9), 0xa8583f, up=0.042, cell=4.0, tone=0.02, kind=COURT)
    for pts in ([(c - 5.485, m - 11.885), (c + 5.485, m - 11.885), (c + 5.485, m + 11.885), (c - 5.485, m + 11.885), (c - 5.485, m - 11.885)], [(c - 4.115, m - 11.885), (c - 4.115, m + 11.885)], [(c + 4.115, m - 11.885), (c + 4.115, m + 11.885)], [(c - 4.115, m - 6.4), (c + 4.115, m - 6.4)], [(c - 4.115, m + 6.4), (c + 4.115, m + 6.4)], [(c, m - 6.4), (c, m + 6.4)]): mark(F, pts, 0.05, LINE, up=0.056)
    y = G(c, m)
    for s in (-1, 1): F.lathe('metal', c + s * 6.4, m, [(0.05, y), (0.05, y + 1.1), (0, y + 1.12)], 0x2f4a3c, 9); S.post(*X(c + s * 6.4, m), 0.08, y + 1.1)
    sheet(F, 'twine', (c - 6.35, m), (c + 6.35, m), y + 0.06, y + 0.98, 0x3a3d40); F.bar('sheet', (c - 6.35, m, y + 1.0), (c, m, y + 0.93), 0.03, 0.09, WHITE); F.bar('sheet', (c, m, y + 0.93), (c + 6.35, m, y + 1.0), 0.03, 0.09, WHITE); F.bar('sheet', (c, m, y + 0.05), (c, m, y + 0.93), 0.05, 0.02, WHITE)
    S.wall(X(c - 6.35, m), X(c + 6.35, m), top=y + 1.0, both=True)
wire(F, [(-131.6, TN[3]), (TN[0], TN[3]), (TN[0], TN[2]), (TN[1], TN[2]), (TN[1], TN[3]), (-128.2, TN[3])], 3.4, 0x3f5648, 0x35463c, 3.2, solid=S)
u, w = -137.8, -48; y = G(u, w); T = F.turn((u, w), 90)           # the umpire's chair
for a in (-0.3, 0.3):
    for b in (-0.35, 0.35): T.bar('metal', (a * 1.3, b * 1.3, y), (a, b, y + 1.8), 0.04, 0.04, 0x3b5d4b)
T.box('wood', -0.3, 0.3, -0.3, 0.3, y + 1.8, y + 1.85, 0xa98a5e); T.box('wood', -0.3, 0.3, 0.27, 0.32, y + 1.85, y + 2.4, 0xa98a5e); S.solid(*X(u, w), DEG, 0.4, 0.4, y + 2)
for w in (-55, -41):
    T = F.turn((-137.8, w), 90); y = G(-137.8, w); T.box('wood', -0.9, 0.9, -0.2, 0.2, y + 0.42, y + 0.47, 0xa98a5e)
    for x in (-0.7, 0.7): T.box('metal', x - 0.03, x + 0.03, -0.18, 0.18, y, y + 0.42, STEEL)
# its two houses: the brown one by the gate, the store behind
y = G(-148, -22); S.house(3054, *X(-148, -23.5), hide=True, r=45, reach=45); S.free(*X(-148, -23.5), DEG, 9, 6.5)
hip(F.turn((-148, -23.4), 0), -6.4, 6.4, -4.0, 4.0, y, 2.95, 4.25, 0.6, 0x5a3f36, 0x7a5644, wins=((2, 1.2, 2.8, 0.9, 2.1), (2, 4.2, 5.8, 0.9, 2.1), (2, 8.6, 11.4, 0.7, 2.2), (0, 1.5, 3.1, 0.9, 2.1), (0, 5.0, 8.0, 0.7, 2.2), (0, 9.8, 11.4, 0.9, 2.1), (1, 2.8, 4.4, 0.9, 2.1)))
T = F.turn((-148, -23.4), 0); window(T, (-0.4, 4.03), (-1.5, 4.03), y + 0.02, y + 2.1, 1, 0x5b3a2c, deep=0.02); S.solid(*X(-148, -23.4), DEG, 6.4, 4.0, y + 3.9)
y = G(-137, -69); S.house(3105, *X(-137, -68.5), hide=True, r=45, reach=45); S.free(*X(-137, -68.5), DEG, 5, 4)
hip(F.turn((-137, -69.4), 0), -3.4, 3.4, -1.7, 1.7, y, 2.4, 3.0, 0.3, 0x55605a, 0x6f7f6d, wins=((0, 1, 2.2, 0.1, 2.0), (0, 4.2, 5.8, 1.0, 1.8))); S.solid(*X(-137, -69.4), DEG, 3.4, 1.7, y + 2.7)
S.ground('pavers', *[X(*p) for p in rect(-141, -128, -28.3, -20)]); lay(F, 'pavers', box(-141, -28.2, -128, -20), 0xa19a90, up=0.03, cell=2.0); S.ground('pavers', *[X(*p) for p in rect(-140.4, -137.8, -20, -3.6)])

# ---------------------------------------------------------------- the training grass: a strip of tartan, two small goals, the discus cage
lay(F, 'sport', box(-70, -84.6, -50, -80), 0x93331f, up=0.03, cell=4.0, kind=TARTAN)
for w in (-84.5, -83.4, -82.3, -81.2, -80.1): mark(F, [(-70, w), (-50, w)], 0.05, LINE, up=0.045)
bars_ = [(-70, -79.4), (-30, -73.6)]; wire(F, bars_, 1.2, 0x5f7a66, 0x6c8a74, 3.0, solid=S)
goal(S, F, -93, -108, -90, wide=5.0, high=2.0, deep=1.4, top=0.6); goal(S, F, -47.5, -87, 0, wide=5.0, high=2.0, deep=1.4, top=0.6)
u, w = -149, -80; y = G(u, w); lay(F, 'concrete', Polygon(arc(u, w, 1.25, 0, 360, 24)[:-1]), CONC, up=0.04, cell=3.0); mark(F, arc(u, w, 1.28, 0, 360, 24), 0.06, WHITE, up=0.05)
C = [(u + 3.6 * math.cos(math.radians(t)), w + 3.6 * math.sin(math.radians(t))) for t in (55, 100, 140, 180, 220, 260, 305)]
for a in C: F.tube('metal', [(*a, y - 0.1), (*a, y + 4.3)], 0.045, 0x6c8a74, 7); S.post(*X(*a), 0.1, y + 4)
for a, b in zip(C, C[1:]): sheet(F, 'netting', a, b, y + 0.1, y + 4.1, 0x5f9a80); F.bar('metal', (*a, y + 4.15), (*b, y + 4.15), 0.04, 0.04, 0x6c8a74); S.wall(X(*a), X(*b), top=y + 1.0, both=True)

S.clear(*[X(*p) for p in rect(-157, -126, 38, 73.5)]); S.clear(*[X(*p) for p in rect(TN[0] - 1, TN[1] + 1, TN[2] - 4.6, TN[3] + 1)]); S.clear(*[X(*p) for p in rect(-156, -127, -28, -18)]); S.clear(*[X(*p) for p in rect(-156, -149, 13, 18.5)]); S.clear(*[X(*p) for p in rect(-71, -49, -86, -79)]); S.clear(*[X(*p) for p in rect(-153, -145, -84, -76)])

if __name__ == '__main__':
    k.shade(1.6, 20, 0.6, others=[f]); f.shade(0.5, 8, 0.4, others=[k]); S.save(dict(main=k, fine=f))
