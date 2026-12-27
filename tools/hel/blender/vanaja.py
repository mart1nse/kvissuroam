"""Vanaja Church (a stone church of about 1500), its outside, with the bell tower of 1895 by Josef Stenbäck and the white grave chapel in the churchyard (27 Dec 2026; hamelinna.py has
Martin's words). Its inside is in_vanaja.py, whose two doorways stand open at the same places.

What is known: the outline of the nave, the south porch and the north sacristy, their eaves and ridges are the city's laser survey's; the rest is off photographs: walls of grey and
red fieldstones in white mortar, the steep shingled roof with its ladder, the west gable with its stepped white portal, the round window, the pulpit of brick on the wall outside, the
brick peak with its white zigzag, blind roundels and long cross, the porch's brown door in its white frame, the east gable's great pointed window; the tower's granite foot with the
pointed door, its white upper storeys, gables and black spire. The survey has no tower: it stands where the air photograph shows it.
What is guessed: the windows of the long sides but one, the tower's height to a metre or two, the back of the tower. Both doorways are 3 m wide for a car (the west one is 1.3 m).
    /tmp/bv/bin/python tools/hel/blender/vanaja.py          (u along the nave to the east, v to the south, 0 0 at (4532.53, 2936.29))"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hel  # noqa: E402

hel.city('hml')
from hel import Kit, M, Site, dim  # noqa: E402
from massing import eave, eye, fieldstones, flat, head, opening, slope  # noqa: E402
from parts import hold  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

hold(0.25)
O, DEG = (4532.53, 2936.29), 9.5; S = Site('vanaja', O, -11.7); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, DEG, f)
W = lambda u, v, t=None: (O[0] + (t or T).P(u, v)[0], O[1] + (t or T).P(u, v)[1]); G = lambda u, v, t=None: M.ground(*W(u, v, t))
WH, MORTAR, BRK, SHINGLE, TAR, OAK, GLASS, GRAN = 0xf0eae0, 0xcfc7bc, 0xb4654c, 0x5b4c47, 0x2f2b2d, 0x6e4636, 0x6d7f92, 0x73777e
STONES = (0x9b9a97, 0x878a88, 0xb29a8e, 0xab8a80, 0x94938c, 0xbaa796, 0x777b7c, 0xa6a49b, 0x8e938f)
FL, EV, RY, U0, U1, V = -11.7, -4.75, 7.1, -13.7, 14.3, 6.3                             # (the floor inside, the eaves, the ridge, the nave's outline)
PU0, PU1, PV, PE, PR = -5.2, 2.2, 12.8, -9.0, -4.3                                     # (the south porch: its sides, its front, its eaves, its ridge)
SU0, SU1, SV, SE, SR = -2.7, 5.7, -12.5, -9.4, -2.9                                    # (the north sacristy)
N_ = [0]


def wall(t, v, shape, holes=(), seed=1, low=None):
    """A wall of fieldstones that looks to +v of t, `shape` less its holes."""
    s = shape.difference(unary_union([h for h in holes])) if holes else shape; flat(t, 'plaster', s, v, MORTAR, size=2.4); N_[0] += fieldstones(t.small(), s, v, STONES, seed=seed, r=(0.17, 0.62), joint=0.06)
def frame(t, v, shape, w, col=WH, p=0.07, foot=True):
    """The white band round an opening, laid on the stones."""
    y0 = shape.bounds[1]; b = shape.buffer(w, join_style=1, quad_segs=2); b = b.intersection(box(-99, y0 - (0 if foot else w), 99, 99)); r = b.difference(shape); flat(t, 'plaster', r, v + p, col, size=3.0)
    K = list(b.exterior.coords)[:-1]; c = shape.centroid
    for a, q in zip(K, K[1:] + K[:1]):
        n = (q[1] - a[1], a[0] - q[0]); m = ((a[0] + q[0]) / 2, (a[1] + q[1]) / 2)
        if n[0] * (c.x - m[0]) + n[1] * (c.y - m[1]) > 0: n = (-n[0], -n[1])
        t.face('plaster', [(a[0], v, a[1]), (q[0], v, q[1]), (q[0], v + p, q[1]), (a[0], v + p, a[1])], col, (n[0], 0, n[1]))
    return b
def low(t, u0, u1, v): return min(G(u0 + (u1 - u0) * i / 6, v + 0.4, t) for i in range(7)) - 0.9
def pointed(t, v, s, w, y0, y1, lit, holes, bars=(4, 9), band=0.3):
    g = head(s, w, y0, y1 - w * 0.8, w * 0.8, 12, True); b = frame(t, v, g, band, foot=False); opening(t, g, v + 0.07, 0.62, dim(WH, 0.97), pane=GLASS if not lit else 0xc9a06a, lit=lit, bars=bars); holes.append(b)


# ---------------------------------------------------------------- the west gable
t = T.turn(deg=90); D = -U0; pk = lambda x: RY - 0.1 - abs(x) * (RY - EV) / V; g0 = low(t, -V, V, D); BY = -0.55
gable = Polygon([(-V, g0), (-V, EV), (0, RY - 0.1), (V, EV), (V, g0)]); peak = gable.intersection(box(-9, BY, 9, 9)); H = []
door = head(0, 3.0, FL, FL + 2.25, 1.0, 14); H.append(frame(t, D, door, 0.66, p=0.06)); [frame(t, D, door, w, p=p, col=dim(WH, c)) for w, p, c in ((0.44, 0.13, 1.0), (0.22, 0.2, 1.02))]; opening(t, door, D + 0.2, 1.1, dim(WH, 0.97), foot=False)
rose = eye(0.25, -6.35, 0.62); H.append(frame(t, D, rose, 0.42, foot=False)); opening(t, rose, D + 0.07, 0.5, WH, pane=0xc9a06a, lit=True, bars=(3, 3))
small = head(-0.1, 0.8, -2.25, -1.25, 0.4); H.append(frame(t, D, small, 0.26, foot=False)); opening(t, small, D + 0.07, 0.45, WH, pane=0x3a3a44, bars=(2, 2)); slitw = box(-3.2, -8.2, -2.95, -7.6); H.append(slitw); opening(t, slitw, D, 0.4, dim(MORTAR, 0.7), pane=0x24242a, bars=(1, 1))
wall(t, D, gable.difference(peak), [h for h in H], 5)
ZIG = [(-3.7 + 0.5 * i, BY + (0.28 if i % 2 == 0 else 1.25)) for i in range(16)]; blind = [Polygon([a, b, c]) for a, b, c in zip(ZIG[::2], ZIG[1::2], ZIG[2::2])]          # (teeth of white plaster in the brick)
white = unary_union([box(-9, BY - 0.02, 9, BY + 0.3), *blind, *[eye(x, BY + 2.0, 0.2, 10) for x in (-2.55, -1.7, -0.85, 0.85, 1.7, 2.55)], box(-0.11, BY + 1.1, 0.11, RY - 1.9), box(-0.95, BY + 3.5, 0.95, BY + 3.72)]).intersection(peak.buffer(-0.02))
flat(t, 'brick', peak.difference(white), D, BRK, size=2.4); flat(t, 'plaster', white, D + 0.02, WH, size=3.0)
PUL = t.small(); x0, x1 = -3.05, -1.75                                             # (the pulpit outside: a box of brick on two stone brackets, its dark hatch, a shingled lid)
t.box('brick', x0, x1, D, D + 0.62, -6.6, -4.75, BRK, ''); t.face('paint', [(x0 + 0.25, D + 0.63, -5.75), (x1 - 0.25, D + 0.63, -5.75), (x1 - 0.25, D + 0.63, -4.95), (x0 + 0.25, D + 0.63, -4.95)], 0x26211f, (0, 1, 0)); t.box('plaster', x0 - 0.12, x1 + 0.12, D, D + 0.8, -4.75, -4.62, SHINGLE, '')
for x in (x0, x1 - 0.22): t.box('stone', x, x + 0.22, D, D + 0.5, -7.0, -6.6, STONES[2], '')
opening(t, box(x0 + 0.24, -6.58, x1 - 0.24, -6.55), D + 0.63, 0.1, BRK)

# ---------------------------------------------------------------- the east gable: the great window over the altar
e_ = T.turn(deg=-90); D2 = U1; g1 = low(e_, -V, V, D2); gable2 = Polygon([(-V, g1), (-V, EV), (0, RY - 0.1), (V, EV), (V, g1)]); peak2 = gable2.intersection(box(-9, 1.0, 9, 9)); H = []
pointed(e_, D2, 0, 2.7, FL + 2.4, FL + 8.0, True, H, (5, 11), 0.42); wall(e_, D2, gable2.difference(peak2), H, 6); flat(e_, 'brick', peak2, D2, BRK, size=2.4); flat(e_, 'plaster', unary_union([box(-0.1, 2.0, 0.1, 5.2), box(-0.8, 3.9, 0.8, 4.1), *[eye(x, 1.9, 0.19, 10) for x in (-1.9, -1.1, 1.1, 1.9)]]), D2 + 0.02, WH, size=3.0)

# ---------------------------------------------------------------- the long sides, the porch, the sacristy
g2 = low(T, U0, U1, V); H = []; pointed(T, V, -8.13, 1.5, FL + 2.3, FL + 6.0, False, H); pointed(T, V, 8.73, 1.5, FL + 2.3, FL + 6.0, True, H)
wall(T, V, box(U0, g2, U1, EV + 0.05).difference(box(PU0 + 0.2, g2, PU1 - 0.2, PE + 0.8)), H, 7)
n_ = T.turn(deg=180); g3 = low(n_, -U1, -U0, V); H = []; pointed(n_, V, 8.13, 1.5, FL + 2.3, FL + 6.0, True, H); pointed(n_, V, -8.73, 1.5, FL + 2.3, FL + 6.0, False, H); wall(n_, V, box(-U1, g3, -U0, EV + 0.05).difference(box(-SU1 + 0.2, g3, -SU0 - 0.2, SE + 1.5)), H, 8)
PM, PH = (PU0 + PU1) / 2, (PU1 - PU0) / 2; g4 = low(T, PU0, PU1, PV); PF = -12.2; pd = head(PM, 3.0, PF, PF + 2.2, 1.15, 14, True); b = frame(T, PV, pd, 0.45); opening(T, pd, PV + 0.07, 0.95, dim(WH, 0.97), foot=False)
pg = Polygon([(PU0, g4), (PU0, PE), (PM, PR - 0.05), (PU1, PE), (PU1, g4)]); top = pg.intersection(box(-9, -8.05, 9, 0)); wall(T, PV, pg.difference(top), [b], 9); flat(T, 'brick', top.difference(b), PV, BRK, size=2.4); flat(T, 'plaster', unary_union([box(PM - 0.07, -7.1, PM + 0.07, -5.3), box(PM - 0.5, -6.1, PM + 0.5, -5.96)]), PV + 0.02, WH, size=3.0)
for deg, u, seed in ((90, -PU0, 10), (-90, PU1, 11)): t = T.turn(deg=deg); a0, a1 = sorted(((V - 0.1) * (1 if deg == 90 else -1), PV * (1 if deg == 90 else -1))); H = []; s = head(9.6 * (1 if deg == 90 else -1), 0.6, -10.8, -10.2, 0.3); H.append(frame(t, u, s, 0.18, foot=False)); opening(t, s, u + 0.07, 0.4, WH, pane=0xb98f5c, lit=True, bars=(2, 2)); wall(t, u, box(a0, low(t, a0, a1, u), a1, PE + 0.05), H, seed)
g5 = low(n_, -SU1, -SU0, -SV); H = []; s = head(-1.5, 0.8, -11.1, -10.35, 0.35); H.append(frame(n_, -SV, s, 0.2, foot=False)); opening(n_, s, -SV + 0.07, 0.4, WH, pane=0x5a6675, bars=(2, 2)); wall(n_, -SV, box(-SU1, g5, -SU0, SE + 0.05), H, 12)
for deg, u, seed in ((90, -SU0, 13), (-90, SU1, 14)):
    t = T.turn(deg=deg); a0, a1 = sorted(((-V + 0.1) * (1 if deg == 90 else -1), SV * (1 if deg == 90 else -1))); H = []
    if deg == 90: s = head(-9.4, 0.8, -11.0, -10.3, 0.35); H.append(frame(t, u, s, 0.2, foot=False)); opening(t, s, u + 0.07, 0.4, WH, pane=0xb98f5c, lit=True, bars=(2, 2))
    wall(t, u, box(a0, low(t, a0, a1, u), a1, SE + 0.05), H, seed)

# ---------------------------------------------------------------- the roofs: shingles, dark boards along the gables, the ladder, the weathercock
over = 0.42; k_ = (RY - EV) / V; EY, EW = EV - over * k_, V + over; A, B = (U0 - 0.3, 0), (U1 + 0.3, 0); R = dict(part='ashlar', rows=4, long=4.6, laid=2.6)
for e in (1, -1): slope(T, (A[0], e * EW), (B[0], e * EW), A, B, EY, RY, SHINGLE, **R)
T.bar('plaster', (*A, RY + 0.03), (*B, RY + 0.03), 0.3, 0.12, TAR)
for u in (A[0], B[0]):
    for e in (1, -1): T.bar('plaster', (u, e * (EW + 0.03), EY - 0.12), (u, 0, RY - 0.1), 0.12, 0.34, TAR); T.face('plaster', [(u, e * EW, EY - 0.02), (u, 0, RY - 0.02), (u + (0.32 if u < 0 else -0.32), 0, RY - 0.02), (u + (0.32 if u < 0 else -0.32), e * EW, EY - 0.02)], TAR, (0, 0, -1))
for e in (1, -1): eave(T, [(A[0], e * EW), (B[0], e * EW)], EY + 0.02, TAR, 0.16, 0.12, closed=False); T.face('plaster', [(A[0], e * EW, EY - 0.04), (B[0], e * EW, EY - 0.04), (B[0], e * V, EV - 0.02), (A[0], e * V, EV - 0.02)], TAR, (0, -e, -1))
o2 = 0.35; q_ = (PR - PE) / PH; py, pw = PE - o2 * q_, PH + o2; vr = lambda y: (RY - y) / k_                 # (where a wing's ridge or eave runs into the nave's roof)
for e in (1, -1): slope(T, (PM + e * pw, PV + 0.3), (PM + e * pw, V - 0.1), (PM, PV + 0.3), (PM, vr(PR)), py, PR, SHINGLE, part='ashlar', rows=3, long=3.2, laid=2.6); T.bar('plaster', (PM + e * (pw + 0.03), PV + 0.3, py - 0.1), (PM, PV + 0.3, PR - 0.08), 0.1, 0.28, TAR); eave(T, [(PM + e * pw, V), (PM + e * pw, PV + 0.3)], py + 0.02, TAR, 0.14, 0.1, closed=False)
T.bar('plaster', (PM, PV + 0.3, PR + 0.03), (PM, vr(PR), PR + 0.03), 0.24, 0.1, TAR)
SM, SH = (SU0 + SU1) / 2, (SU1 - SU0) / 2 + 0.35; HP = 2.2; E = [(SM - SH, SV - 0.35), (SM + SH, SV - 0.35)]; r0, r1 = (SM, SV - 0.35 + HP), (SM, -vr(SR)); sy = SE - 0.3
slope(T, E[0], E[1], r0, r0, sy, SR, SHINGLE, part='ashlar', rows=3, long=3.0, laid=2.6)
for e in (1, -1): slope(T, (SM + e * SH, SV - 0.35), (SM + e * SH, -V + 0.1), r0, r1, sy, SR, SHINGLE, part='ashlar', rows=3, long=3.2, laid=2.6)
eave(T, [(SM - SH, -V), E[0], E[1], (SM + SH, -V)], sy + 0.02, TAR, 0.16, 0.12, closed=False); T.bar('plaster', (*r0, SR + 0.03), (*r1, SR + 0.03), 0.24, 0.1, TAR)
F = T.small(); P0, P1 = (-6.6, -(EW + 0.4), EY - 1.6), (-6.6, -0.25, RY + 0.12)
for d in (-0.24, 0.24): F.bar('wood', (P0[0] + d, P0[1], P0[2] + 0.25), (P1[0] + d, P1[1], P1[2]), 0.07, 0.07, 0x4a3b34)
for i in range(1, 40): w = i / 40; F.bar('wood', (P0[0] - 0.24, P0[1] + (P1[1] - P0[1]) * w, P0[2] + 0.25 + (P1[2] - P0[2] - 0.25) * w), (P0[0] + 0.24, P0[1] + (P1[1] - P0[1]) * w, P0[2] + 0.25 + (P1[2] - P0[2] - 0.25) * w), 0.05, 0.05, 0x4a3b34)
yl = G(-6.6, -9.0)
for d in (-0.24, 0.24): F.bar('wood', (-6.6 + d, -9.0, yl), (-6.6 + d, P0[1], P0[2] + 0.9), 0.07, 0.07, 0x4a3b34)
for i in range(1, 16): w = i / 16; F.bar('wood', (-6.84, -9.0 + (P0[1] + 9.0) * w, yl + (P0[2] + 0.9 - yl) * w), (-6.36, -9.0 + (P0[1] + 9.0) * w, yl + (P0[2] + 0.9 - yl) * w), 0.05, 0.05, 0x4a3b34)
T.tube('metal', [(A[0] + 0.3, 0, RY), (A[0] + 0.3, 0, RY + 1.7)], 0.03, TAR, 5); T.lathe('metal', A[0] + 0.3, 0, [(0.02, RY + 0.55), (0.12, RY + 0.68), (0.02, RY + 0.8)], TAR, 8); T.box('paint', A[0] + 0.3, A[0] + 0.85, -0.015, 0.015, RY + 1.2, RY + 1.6, TAR, '')
T.face('slabs', [(U0 - 0.25, -1.5, FL + 0.005), (U0 + 1.4, -1.5, FL + 0.005), (U0 + 1.4, 1.5, FL + 0.005), (U0 - 0.25, 1.5, FL + 0.005)], 0xa39a90, (0, 0, 1)); T.face('slabs', [(PM - 1.5, PV - 0.9, PF + 0.005), (PM + 1.5, PV - 0.9, PF + 0.005), (PM + 1.5, PV + 0.1, PF + 0.005), (PM - 1.5, PV + 0.1, PF + 0.005)], 0xa39a90, (0, 0, 1))
for P in ([(U0, -1.5), (U0, -V), (SU0, -V), (SU0, SV), (SU1, SV), (SU1, -V), (U1, -V), (U1, V), (PU1, V), (PU1, PV), (PM + 1.5, PV)], [(PM - 1.5, PV), (PU0, PV), (PU0, V), (U0, V), (U0, 1.5)]): S.wall(*[W(*p) for p in P][::-1], top=EV)

# ---------------------------------------------------------------- the bell tower (Josef Stenbäck, 1895): granite, white upper storeys, a black spire
OT = (4558.6, 2937.3); Z = S.turn(k, OT, DEG, f); WT = lambda u, v: (O[0] + Z.P(u, v)[0], O[1] + Z.P(u, v)[1]); GT = lambda u, v: M.ground(*WT(u, v)); B0, H1, H2, H3 = -11.75, 3.5, 3.05, 2.35
Y1, Y2, Y3, Y4, Y5 = -5.0, -2.5, -0.9, 5.4, 15.2; sq = lambda h: [(-h, h), (h, h), (h, -h), (-h, -h)]
for deg in (0, 90, 180, 270):
    t = Z.turn(deg=deg); s = box(-H1, min(GT(x, y) for x in (-H1, 0, H1) for y in (-H1, 0, H1)) - 0.8, H1, Y1); d = head(0, 1.9, B0, B0 + 3.3, 1.35, 12, True)
    if deg == 270:
        fr = frame(t, H1, d, 0.5, p=0.1); flat(t, 'ashlar', s.difference(fr), H1, GRAN); opening(t, d, H1 + 0.1, 0.55, dim(WH, 0.97), foot=False); flat(t, 'boards', d.intersection(box(-9, B0 - 1, 9, B0 + 3.15)), H1 - 0.44, 0x8a7c6c); fan = d.intersection(box(-9, B0 + 3.15, 9, 9)); flat(t, 'glass', fan, H1 - 0.44, 0x44423f); q = t.small()
        for e in (-1, 1):
            q.bar('wood', (e * 0.48 - 0.42, H1 - 0.41, B0 + 0.3), (e * 0.48 + 0.42, H1 - 0.41, B0 + 1.5), 0.09, 0.05, 0x746858); q.bar('wood', (e * 0.48 + 0.42, H1 - 0.41, B0 + 0.3), (e * 0.48 - 0.42, H1 - 0.41, B0 + 1.5), 0.09, 0.05, 0x746858); q.bar('wood', (e * 0.9, H1 - 0.41, B0 + 3.2), (e * -0.12, H1 - 0.41, B0 + 4.3), 0.07, 0.05, WH)
        q.box('wood', -0.95, 0.95, H1 - 0.44, H1 - 0.36, B0 + 3.08, B0 + 3.2, WH, ''); q.box('wood', -0.03, 0.03, H1 - 0.44, H1 - 0.38, B0, B0 + 3.1, 0x5f5446, '')
    else: flat(t, 'ashlar', s, H1, GRAN)
    g = Polygon([(-H2, Y1 + 0.35), (-H2, Y2), (0, 0.35), (H2, Y2), (H2, Y1 + 0.35)]); a = head(0, 2.7, Y1 + 0.35, Y1 + 2.1, 1.3, 12); w = head(0, 0.75, Y1 + 0.75, Y1 + 1.75, 0.6, 10, True)
    flat(t, 'plaster', g.difference(a), H2, WH); opening(t, a, H2, 0.14, dim(WH, 0.96), foot=False); flat(t, 'plaster', a.difference(w), H2 - 0.14, dim(WH, 0.98)); opening(t, w, H2 - 0.14, 0.2, WH, pane=GLASS, bars=(2, 4))
    for e in (-1, 1): t.box('plaster', e * H2 - 0.42 * (e > 0), e * H2 + 0.42 * (e < 0), H2, H2 + 0.12, Y1 + 0.35, Y2 + 0.05, WH, ''); t.bar('plaster', (e * (H2 + 0.2), H2 + 0.12, Y2 + 0.02), (0, H2 + 0.12, 0.5), 0.36, 0.22, WH); slope(t, (e * (H2 + 0.25), H2 + 0.3), (0, 0), (0, H2 + 0.3), (0, 0), Y2 - 0.1, 0.62, TAR, rows=1)
    t.cross(0, H2 + 0.1, 0.5, 0.8, TAR, 0.12)
    b = box(-H3, Y3, H3, Y4); o = head(0, 1.1, 0.7, 3.0, 0.95, 12, True); fr = frame(t, H3, o, 0.22, p=0.07, foot=False); flat(t, 'plaster', b.difference(fr), H3, WH); opening(t, o, H3 + 0.07, 0.3, WH, foot=True); flat(t, 'boards', o, H3 - 0.2, 0x8a7c6c)
    q = t.small(); [q.box('wood', -0.5, 0.5, H3 - 0.2, H3 - 0.08, 0.85 + 0.22 * i, 0.9 + 0.22 * i, 0x74685a, '') for i in range(10)]
    for e in (-1, 1): t.box('plaster', e * H3 - 0.5 * (e > 0), e * H3 + 0.5 * (e < 0), H3, H3 + 0.16, Y3 + 0.9, Y4 - 0.9, WH, ''); t.face('plaster', [(e * H3, H3 + 0.16, Y4 - 0.9), (e * (H3 - 0.5), H3 + 0.16, Y4 - 0.9), (e * (H3 - 0.5), H3, Y4 - 0.5), (e * H3, H3, Y4 - 0.5)], WH, (0, 1, 1))
    slope(t, (-H3 - 0.42, H3 + 0.42), (H3 + 0.42, H3 + 0.42), (0, 0), (0, 0), Y4 + 0.55, Y5, TAR, part='ashlar', rows=5, laid=2.2)
Z.mould(sq(H1), [(0, Y1 - 0.5), (0.1, Y1 - 0.46), (0.1, Y1 - 0.2), (0.34, Y1), (0.36, Y1 + 0.16), (0, Y1 + 0.2)], WH); Z.blocks(sq(H1), Y1 - 0.72, 0.24, 0.2, 0.34, 0.12, WH)
for deg in (0, 90, 180, 270): t = Z.turn(deg=deg); t.face('plaster', [(-H1 - 0.36, H1 + 0.36, Y1 + 0.17), (H1 + 0.36, H1 + 0.36, Y1 + 0.17), (H2, H2, Y1 + 0.75), (-H2, H2, Y1 + 0.75)], TAR, (0, 0.6, 1)); t.face('plaster', [(-H3 - 0.16, H3 + 0.16, Y3 + 0.7), (H3 + 0.16, H3 + 0.16, Y3 + 0.7), (H3, H3, Y3 + 1.0), (-H3, H3, Y3 + 1.0)], WH, (0, 1, 1)); t.face('plaster', [(-H3 - 0.16, H3 + 0.16, Y3), (H3 + 0.16, H3 + 0.16, Y3), (H3 + 0.16, H3 + 0.16, Y3 + 0.7), (-H3 - 0.16, H3 + 0.16, Y3 + 0.7)], WH, (0, 1, 0))
Z.mould(sq(H3), [(0, Y4 - 0.1), (0.1, Y4 - 0.06), (0.12, Y4 + 0.16), (0.36, Y4 + 0.3), (0.42, Y4 + 0.52), (0.42, Y4 + 0.56), (0, Y4 + 0.6)], WH); Z.blocks(sq(H3), Y4 + 0.02, 0.2, 0.16, 0.24, 0.22, WH); Z.cross(0, 0, Y5 - 0.1, 2.0, TAR, 0.18)
for x, z in ((-H2, -H2), (H2, -H2), (H2, H2), (-H2, H2)): Z.lathe('plaster', x, z, [(0.3, Y2), (0.3, Y2 + 0.5), (0.34, Y2 + 0.55), (0.05, Y2 + 1.2)], TAR, 6)
S.solid(*OT, DEG, H1, H1, Y2)

# ---------------------------------------------------------------- the white grave chapel, the wall and the gate posts along the yard
OC = (4554.2, 2964.8); C = S.turn(k, OC, DEG, f); WC = lambda u, v: (O[0] + C.P(u, v)[0], O[1] + C.P(u, v)[1]); gc = min(M.ground(*WC(x, y)) for x in (-2.5, 2.5) for y in (-2.2, 2.2)); cw = [(-2.45, 2.2), (2.45, 2.2), (2.45, -2.2), (-2.45, -2.2)]; CT = gc + 4.0
for a, b, i in zip(cw, cw[1:] + cw[:1], range(4)): Q = C.front(a, b, CT, gc - 0.8, WH, part='plaster', proud=0.0, yg=lambda s: gc, foot=0.93, seed=70 + i); (Q.win(Q.L / 2, 1.1, gc + 0.05, gc + 2.35, panes=(2, 3), depth=0.18, frame=OAK, sill=None, case=0.16, cc=WH, lit=False) if i == 3 else None); Q.done(ends='', cap=False)
C.mould(cw, [(0, CT - 0.5), (0.08, CT - 0.46), (0.08, CT - 0.3), (0.22, CT - 0.16), (0.26, CT), (0, CT + 0.04)], WH); ce = [(x * 1.13, y * 1.15) for x, y in cw]
for a, b, r, q in ((ce[0], ce[1], (-0.4, 0), (0.4, 0)), (ce[1], ce[2], (0.4, 0), (0.4, 0)), (ce[2], ce[3], (0.4, 0), (-0.4, 0)), (ce[3], ce[0], (-0.4, 0), (-0.4, 0))): slope(C, a, b, r, q, CT + 0.02, CT + 1.25, TAR, rows=1, seams=0.6)
C.lathe('metal', 0, 0, [(0.05, CT + 1.2), (0.05, CT + 1.45), (0.16, CT + 1.6), (0.02, CT + 1.78)], TAR, 8); S.house(-1194, *OC, hide=True, r=8, reach=8); S.free(*OC, DEG, 2.9, 2.7); S.solid(*OC, DEG, 2.45, 2.2, CT)
def low_wall(a, b, h=0.95, w=0.55, seed=1):
    """A low wall of the same stones along the yard, following the ground."""
    L = math.dist(a, b); n = max(1, round(L / 2.4)); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); t = S.turn(k, a, ang, f); y = [M.ground(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    top = [(L * i / n, y[i] + h) for i in range(n + 1)]; s = Polygon([(0, min(y) - 0.5), *top, (L, min(y) - 0.5)])
    for d in (t, S.turn(k, b, ang + 180, f)): P = s if d is t else Polygon([(L - x, z) for x, z in s.exterior.coords]); flat(d, 'plaster', P, w / 2, dim(MORTAR, 0.86), size=2.4); fieldstones(d.small(), P, w / 2, STONES, seed=seed + (d is t), r=(0.2, 0.42))
    for (x0, z0), (x1, z1) in zip(top, top[1:]): t.face('stone', [(x0, -w / 2 - 0.03, z0), (x1, -w / 2 - 0.03, z1), (x1, w / 2 + 0.03, z1), (x0, w / 2 + 0.03, z0)], STONES[7], (0, 0, 1)); m = ((a[0] * 2 + (b[0] - a[0]) * (x0 + x1) / L) / 2, (a[1] * 2 + (b[1] - a[1]) * (x0 + x1) / L) / 2); S.solid(*m, ang, (x1 - x0) / 2 + 0.05, w / 2, max(z0, z1))
    for x, g, q in ((0, -1, a), (L, 1, b)): t.face('stone', [(x, -w / 2, min(y) - 0.5), (x, w / 2, min(y) - 0.5), (x, w / 2, top[0][1] if x == 0 else top[-1][1]), (x, -w / 2, top[0][1] if x == 0 else top[-1][1])], STONES[1], (g, 0, 0))
low_wall((4563.4, 2932.6), (4566.0, 2917.5), seed=80)
for x, z in ((4562.6, 2943.0), (4561.9, 2946.8)): g = M.ground(x, z); q = S.turn(k, (x, z), DEG, f); q.box('brick', -0.48, 0.48, -0.48, 0.48, g - 0.5, g + 2.0, BRK, ''); q.box('stone', -0.58, 0.58, -0.58, 0.58, g + 2.0, g + 2.18, STONES[1], ''); slope(q, (-0.58, 0.58), (0.58, 0.58), (0, 0), (0, 0), g + 2.18, g + 2.6, TAR, rows=1); [slope(q.turn(deg=d), (-0.58, 0.58), (0.58, 0.58), (0, 0), (0, 0), g + 2.18, g + 2.6, TAR, rows=1) for d in (90, 180, 270)]; S.solid(x, z, DEG, 0.5, 0.5, g + 2.2)

S.house(-1171, 4532.6, 2935.9, hide=True, r=24, reach=24); S.free(*W(0.3, 0), DEG, 14.6, 6.9); S.free(*W(PM, 10), DEG, 4.3, 3.6); S.free(*W(SM, -10), DEG, 4.8, 3.4)
S.clear(*[W(u, v) for u, v in ((-17.5, -7.5), (-4, -7.5), (-4, -14), (7, -14), (7, -7.5), (16, -7.5), (16, 7.5), (4, 7.5), (4, 20), (-7, 20), (-7, 7.5), (-17.5, 7.5))]); S.clear(*[WT(u, v) for u, v in ((-4.5, -4.5), (7, -4.5), (7, 4.5), (-4.5, 4.5))]); S.clear(*[W(u, v) for u, v in ((-44, -2.6), (-17, -2.6), (-17, 2.6), (-44, 2.6))]); S.clear(*[WC(u, v) for u, v in ((-3.4, -3.2), (3.4, -3.2), (3.4, 3.2), (-3.4, 3.2))])
print(N_[0], 'stones'); k.shade(2.0, 24, 0.7, others=[f]); f.shade(0.5, 8, 0.4, others=[k])
S.save({'main': k, 'fine': f})
