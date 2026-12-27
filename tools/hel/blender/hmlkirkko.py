"""Hämeenlinna Church (Louis Jean Desprez, 1792 to 1798; two arms more in 1892), its outside (27 Dec 2026; hamelinna.py has Martin's words). Its inside is in_hmlkirkko.py, whose two
doorways stand open at the same places.

What is known: the outline of the round body and its four arms, the eaves, the ridges and the dome's top are the city's laser survey's; the rest is off photographs: white plaster on a grey
stone foot, a cornice of great blocks round all of it, the west front with its two fluted columns in a deep opening and 1798 over them, the south arm's door between banded posts with a
half round window over it, the tall dark windows with round heads, the copper dome, the square belfry with its clocks, the small dome and the lantern on it.
What is guessed: the north and the east arm's windows, and the doorways' width: they are made wide enough for a car, with a slope of stone where the steps are.
    /tmp/bv/bin/python tools/hel/blender/hmlkirkko.py          (u along its long axis to the east, v to the south, 0 0 under the dome at (2630.6, 852.7))"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hel  # noqa: E402

hel.city('hml')
from hel import COPPER, GOLD, Kit, M, Site, dim, steps  # noqa: E402
from massing import round_, slope, wall  # noqa: E402

O = (2630.6, 852.7); DEG = -20.9; S = Site('hmlkirkko', O, -5.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, DEG, f)
WH, FOOT, TAR, DARK, OAK, STEP = 0xe8e1d5, 0x9c948c, 0x3b3d44, 0x34302e, 0x5a3a28, 0xa39a90
FL, LOW, EV, AP, R = -4.65, -6.6, 5.95, 8.7, 13.0                                   # (the floor inside, how deep its walls go, the eaves, the arms' ridges, the round body)
W = lambda t, u, v: (O[0] + t.P(u, v)[0], O[1] + t.P(u, v)[1]); CORN = [(0, 4.95), (0.07, 4.97), (0.09, 5.16), (0.3, 5.42), (0.36, 5.46), (0.36, 5.72), (0.5, 5.9), (0.5, EV), (0, EV + 0.06)]
g_ = lambda t: (lambda u, v: M.ground(*W(t, u, v)))


def tall(Q, s): Q.win(s, 2.0, FL + 1.55, FL + 6.7, panes=(4, 7), head='round', rise=1.0, depth=0.55, frame=DARK, sill=FOOT, case=0.0, lit=True); Q.box('plaster', s - 1.2, s + 1.2, 0, 0.1, FL + 1.35, FL + 1.55, FOOT, '')
def side(t, a, b, seed, cut=None):
    """One side of an arm: its wall on the stone foot, the line under the upper part."""
    Q = wall(t, a, b, EV - 0.02, g_(t), WH, 'plaster', seed, foot=0.93, deep=0.7); Q.box('stone', 0, Q.L, 0, 0.09, min(Q.yg(0), Q.yg(Q.L)) - 0.6, FL - 0.02, FOOT, 'b'); return Q
def crown(t, path):
    """The cornice with its row of great blocks."""
    t.mould(path, CORN, WH, closed=False); t.blocks(path, 5.1, 0.32, 0.36, 0.46, 0.34, WH, closed=False)
def gable(t, h, d, seed):
    """An arm's temple front over the cornice (it looks to +v of its own frame), and its roof back to the dome."""
    t.gable(-h - 0.1, h + 0.1, d, EV, AP, WH, p=0.5, t=0.5, back=0.4, field=WH, roof=TAR)
    for g in (-1, 1): slope(t, *(((h + 0.52, d + 0.4), (h + 0.52, 8.6)) if g > 0 else ((-h - 0.52, 8.6), (-h - 0.52, d + 0.4))), *(((0, d + 0.4), (0, 8.6)) if g > 0 else ((0, 8.6), (0, d + 0.4))), EV + 0.03, AP + 0.42, TAR, rows=2, seams=0.9)


# ---------------------------------------------------------------- the west front: the deep opening with its two columns, the date, the pediment with its round window
t = T.turn(deg=90); h, d = 5.65, 15.6; HW, DP, TOP = 2.95, 1.7, FL + 6.1
Q = side(t, (-h, d), (h, d), 3); Q.cut(h, 2 * HW, FL, TOP, None, 0, DP, dim(WH, 0.97), floor=False)
for y, z, o in ((TOP + 0.3, TOP + 0.55, 0.12), (FL + 8.75, FL + 8.85, 0.04)): Q.box('plaster', 0 if z < FL + 7 else h - 3.7, 2 * h if z < FL + 7 else h + 3.7, 0, o, y, z, dim(WH, 1.02), '')
Q.box('plaster', h - 3.7, h + 3.7, 0, 0.04, FL + 7.1, FL + 7.2, WH, ''); [Q.box('plaster', h + e * 3.65 - 0.05, h + e * 3.65 + 0.05, 0, 0.04, FL + 7.1, FL + 8.85, WH, '') for e in (-1, 1)]
q = Q; q.k = f
for i, c in enumerate('1798'): q.sign(h + (i - 1.5) * 1.55, FL + 7.72, c, 0.5, GOLD, 0.05, 'paint', 0.0)
q.k = k; Q.done(ends='', cap=False)
B = t.front((-HW, d - DP), (HW, d - DP), TOP, FL - 0.2, dim(WH, 0.97), part='plaster', proud=0.0, yg=lambda s: FL, foot=0.95, seed=4)          # (the wall behind the columns, its doorway)
B.cut(HW, 3.1, FL, FL + 3.75, None, 0, 0.9, dim(WH, 0.93), floor=False); N = B.dirs()[0]
for s0, s1, y0, y1, o in ((HW - 1.9, HW - 1.55, FL, FL + 3.75, 0.09), (HW + 1.55, HW + 1.9, FL, FL + 3.75, 0.09), (HW - 1.9, HW + 1.9, FL + 3.75, FL + 4.12, 0.09), (HW - 2.05, HW + 2.05, FL + 4.4, FL + 4.52, 0.3), (HW - 1.95, HW + 1.95, FL + 4.28, FL + 4.4, 0.18)): B.box('plaster', s0, s1, 0, o, y0, y1, WH, '')
B.box('boards', HW - 1.55, HW + 1.55, -0.6, -0.45, FL + 2.98, FL + 3.12, OAK, ''); B.quad('glass', [(HW - 1.55, -0.52, FL + 3.12), (HW + 1.55, -0.52, FL + 3.12), (HW + 1.55, -0.52, FL + 3.75), (HW - 1.55, -0.52, FL + 3.75)], 0x5b5146, N, True)
for i in range(1, 5): B.box('metal', HW - 1.55 + 0.62 * i - 0.02, HW - 1.55 + 0.62 * i + 0.02, -0.52, -0.48, FL + 3.12, FL + 3.75, DARK, '')
B.done(ends='', cap=False)
t.face('plaster', [(-HW, d - DP, TOP), (HW, d - DP, TOP), (HW, d, TOP), (-HW, d, TOP)], dim(WH, 0.95), (0, 0, -1)); t.face('slabs', [(-HW, d - DP - 0.9, FL + 0.005), (HW, d - DP - 0.9, FL + 0.005), (HW, d + 0.05, FL + 0.005), (-HW, d + 0.05, FL + 0.005)], STEP, (0, 0, 1))
for e in (-1, 1):                                                              # (the two columns: a smooth drum below, flutes above it, a wide capital like a basket under its plate)
    x, z = e * 2.28, d - 0.72; t.lathe('plaster', x, z, [(0.6, FL), (0.6, FL + 1.65), (0.53, FL + 1.7)], WH, 18); t.lathe('plaster', x, z, [(0.5, FL + 1.68), (0.48, FL + 3.4), (0.4, FL + 5.05)], WH, 20, cap=False); u = t.small()
    for i in range(16): a = 2 * math.pi * i / 16; c_, s_ = math.cos(a), math.sin(a); u.tube('plaster', [(x + c_ * 0.5, z + s_ * 0.5, FL + 1.72), (x + c_ * 0.48, z + s_ * 0.48, FL + 3.4), (x + c_ * 0.405, z + s_ * 0.405, FL + 5.03)], 0.034, dim(WH, 1.03), 4)
    t.lathe('plaster', x, z, [(0.45, FL + 5.03), (0.45, FL + 5.12), (0.41, FL + 5.14), (0.45, FL + 5.3), (0.66, FL + 5.56), (0.72, FL + 5.66), (0.68, FL + 5.74)], WH, 20); t.box('plaster', x - 0.74, x + 0.74, z - 0.7, z + 0.7, FL + 5.74, TOP, WH, '')
    S.solid(*W(t, x, z), 0, 0.42, 0.42, FL + 5)
crown(t, [(-h, 11.0), (-h, d), (h, d), (h, 11.0)]); gable(t, h, d, 5); u = t.small()
E = [(0.72 * math.cos(2 * math.pi * i / 20), 6.95 + 0.72 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
for (x0, y0), (x1, y1) in zip(E, E[1:] + E[:1]): m = math.atan2(y0 + y1 - 13.9, x0 + x1); G2 = lambda x, y, r: (x * r, 6.95 + (y - 6.95) * r); t.face('glass', [(0, d + 0.02, 6.95), (x0, d + 0.02, y0), (x1, d + 0.02, y1)], 0x3a4048, (0, 1, 0)); t.face('plaster', [(x0, d + 0.09, y0), (x1, d + 0.09, y1), (G2(x1, y1, 1.24)[0], d + 0.09, G2(x1, y1, 1.24)[1]), (G2(x0, y0, 1.24)[0], d + 0.09, G2(x0, y0, 1.24)[1])], dim(WH, 1.03), (0, 1, 0))
u.box('metal', -0.02, 0.02, d + 0.03, d + 0.06, 6.23, 7.67, DARK, ''); u.box('metal', -0.72, 0.72, d + 0.03, d + 0.06, 6.93, 6.97, DARK, ''); t.cross(0, d - 0.1, AP + 0.55, 1.3, GOLD, 0.18)
for g in (-1, 1): Q = side(t, *(((h, d), (h, 11.7)) if g > 0 else ((-h, 11.7), (-h, d))), 6 + g); Q.done(ends='', cap=False)

# ---------------------------------------------------------------- the south and the north arm: a door between banded posts, a half round window, one tall window in each flank; the east arm with the sacristy
for deg, h, d, open_ in ((0, 6.95, 19.1, True), (180, 6.95, 18.65, False), (-90, 5.35, 25.85, None)):
    t = T.turn(deg=deg); Q = side(t, (-h, d), (h, d), 20 + deg // 30); N = Q.dirs()[0]; Q.box('plaster', 0, 2 * h, 0, 0.1, FL + 6.35, FL + 6.55, dim(WH, 1.02), '')
    if open_ is not None:
        w, y1 = (3.1, FL + 3.8) if open_ else (1.8, FL + 3.8)
        if open_: Q.cut(h, w, FL, y1, None, 0, 1.3, dim(WH, 0.93), floor=False); Q.box('boards', h - w / 2, h + w / 2, -0.6, -0.45, FL + 2.98, FL + 3.12, OAK, '')
        else: Q.cut(h, w, FL - 0.1, y1, None, 0, 0.35, dim(WH, 0.93), floor=False); Q.quad('boards', [(h - w / 2, -0.33, FL - 0.1), (h + w / 2, -0.33, FL - 0.1), (h + w / 2, -0.33, FL + 2.98), (h - w / 2, -0.33, FL + 2.98)], OAK, N)
        Q.quad('glass', [(h - w / 2, -0.52 if open_ else -0.31, FL + (3.12 if open_ else 2.98)), (h + w / 2, -0.52 if open_ else -0.31, FL + (3.12 if open_ else 2.98)), (h + w / 2, -0.52 if open_ else -0.31, y1), (h - w / 2, -0.52 if open_ else -0.31, y1)], 0x5b5146, N, open_)
        for e in (-1, 1):
            s = h + e * (w / 2 + 0.4); Q.box('plaster', s - 0.34, s + 0.34, 0, 0.2, FL, y1 + 0.12, WH, '')
            for i in range(5): Q.box('plaster', s - 0.42, s + 0.42, 0, 0.3, FL + 0.15 + 0.78 * i, FL + 0.6 + 0.78 * i, dim(WH, 1.02), '')
        Q.box('plaster', h - w / 2 - 0.85, h + w / 2 + 0.85, 0, 0.36, y1 + 0.12, y1 + 0.42, WH, ''); a = w / 2 + 1.05
        t.gable(-a, a, d + 0.3, y1 + 0.42, y1 + 1.35, WH, p=0.22, t=0.26, back=0.5, blocks=False, roof=TAR)
        Q.win(h, 3.3, FL + 6.85, FL + 8.5, panes=(6, 2), head='round', rise=1.65, depth=0.4, frame=DARK, sill=None, case=0.0, lit=True)
    else:
        for e in (-1, 1): Q.win(h + e * 2.4, 1.3, FL + 1.3, FL + 4.4, panes=(3, 5), head='round', rise=0.65, depth=0.4, frame=DARK, sill=FOOT, case=0.0, lit=True)
    Q.done(ends='', cap=False); crown(t, [(-h, 11.0), (-h, d), (h, d), (h, 11.0)]); gable(t, h, d, 5); t.cross(0, d - 0.1, AP + 0.55, 1.1, GOLD, 0.16)
    d0 = math.sqrt(R * R - h * h) - 0.1
    for g in (-1, 1):
        Q = side(t, *(((h, d), (h, d0)) if g > 0 else ((-h, d0), (-h, d))), 40 + g + deg // 30); Q.box('plaster', 0, Q.L, 0, 0.1, FL + 6.35, FL + 6.55, dim(WH, 1.02), '') if open_ is None else None
        tall(Q, Q.L / 2) if open_ is not None else [Q.win(s, 1.3, FL + 1.3, FL + 4.4, panes=(3, 5), head='round', rise=0.65, depth=0.4, frame=DARK, sill=FOOT, case=0.0, lit=i == 1) for i, s in enumerate((Q.L * 0.3, Q.L * 0.72))]
        Q.done(ends='', cap=False)

# ---------------------------------------------------------------- the round body between them, a window in the middle of each quarter; its low dark roof, the dome
A = [math.degrees(math.asin(x / R)) for x in (5.65, 6.95, 5.35)]
for i, (a0, a1) in enumerate(((180 + A[0], 270 - A[1]), (270 + A[1], 360 - A[2]), (A[2], 90 - A[1]), (90 + A[1], 180 - A[0]))):
    P = lambda a: (R * math.cos(math.radians(a)), R * math.sin(math.radians(a))); m = (a0 + a1) / 2; w = math.degrees(2.6 / R); K = [a1 + 1.0, *([(a1 + m + w / 2) / 2] if a1 - m > w else []), m + w / 2, m - w / 2, *([(a0 + m - w / 2) / 2] if m - a0 > w else []), a0 - 1.0]
    for a, b in zip(K, K[1:]):
        Q = side(T, P(a), P(b), round(a)); tall(Q, Q.L / 2) if abs((a + b) / 2 - m) < 0.1 else None; Q.done(ends='', cap=False)
    crown(T, [P(a) for a in K])
T.lathe('plaster', 0, 0, [(R + 0.5, EV + 0.02), (9.75, 7.55), (9.75, 7.85)], TAR, 40, cap=False)
for i in range(40): a = 2 * math.pi * i / 40; T.small().bar('plaster', ((R + 0.45) * math.cos(a), (R + 0.45) * math.sin(a), EV + 0.06), (9.78 * math.cos(a), 9.78 * math.sin(a), 7.57), 0.05, 0.07, dim(TAR, 0.86), 'b')
T.dome(0, 0, 7.85, 9.6, 5.7, COPPER, n=40, rings=9, part='metal', top=3.0); u = T.small()
for i in range(32):
    a = 2 * math.pi * i / 32; u.tube('metal', [((9.62 * math.cos(e) + 0.01) * math.cos(a), (9.62 * math.cos(e) + 0.01) * math.sin(a), 7.86 + 5.7 * math.sin(e)) for e in [math.radians(q) for q in (0, 14, 28, 42, 54, 64)]], 0.045, dim(COPPER, 0.9), 4)

# ---------------------------------------------------------------- the belfry with its four clocks, the small dome, the lantern
H, B0, B1 = 3.75, 12.0, 16.7
for deg in (0, 90, 180, 270):
    t = T.turn(deg=deg); Q = t.front((-H, H), (H, H), B1, B0, WH, part='plaster', proud=0.0, yg=lambda s: B0, foot=0.95, seed=60 + deg // 90); Q.box('plaster', 0, 2 * H, 0, 0.1, 13.25, 13.45, dim(WH, 1.02), ''); Q.done(ends='', cap=False)
    r, yc, n = 1.05, 15.0, 24; C = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for (x0, y0), (x1, y1) in zip(C, C[1:] + C[:1]): t.face('paint', [(0, H + 0.05, yc), (x0, H + 0.05, yc + y0), (x1, H + 0.05, yc + y1)], 0x27292e, (0, 1, 0)); t.face('plaster', [(x0, H + 0.07, yc + y0), (x1, H + 0.07, yc + y1), (x1 * 1.15, H + 0.07, yc + y1 * 1.15), (x0 * 1.15, H + 0.07, yc + y0 * 1.15)], WH, (0, 1, 0))
    u = t.small(); [u.bar('paint', (0.82 * math.sin(q), H + 0.08, yc + 0.82 * math.cos(q)), (0.98 * math.sin(q), H + 0.08, yc + 0.98 * math.cos(q)), 0.05, 0.05, GOLD) for q in [math.pi * i / 6 for i in range(12)]]
    for q, l in ((math.radians(305), 0.55), (math.radians(60), 0.82)): t.bar('paint', (0, H + 0.09, yc), (l * math.sin(q), H + 0.09, yc + l * math.cos(q)), 0.07, 0.04, GOLD)
sq = [(-H, H), (H, H), (H, -H), (-H, -H)]; T.mould(sq, [(0, B1 - 0.35), (0.1, B1 - 0.3), (0.12, B1 - 0.1), (0.42, B1 + 0.12), (0.46, B1 + 0.3), (0, B1 + 0.42)], WH); T.box('plaster', -H + 0.1, H - 0.1, -H + 0.1, H - 0.1, B1, B1 + 0.62, TAR)
T.lathe('metal', 0, 0, [(3.55, B1 + 0.62), (3.62, B1 + 0.85), (3.3, B1 + 0.95), (3.2, B1 + 1.5), (2.75, B1 + 2.35), (1.95, B1 + 3.1), (1.0, B1 + 3.55)], COPPER, 24, cap=False)
T.lathe('metal', 0, 0, [(1.15, 20.2), (1.15, 20.45), (0.85, 20.5), (0.85, 21.75), (1.1, 21.8), (1.12, 21.95), (0.8, 22.25), (0.35, 22.5), (0.1, 22.6)], TAR, 8, cap=False)
for i in range(8): a = 2 * math.pi * (i + 0.5) / 8; u = T.turn(deg=math.degrees(a) - 90); u.face('glass', [(-0.2, 0.8, 20.7), (0.2, 0.8, 20.7), (0.2, 0.8, 21.55), (-0.2, 0.8, 21.55)], 0x6a5a40, (0, 1, 0), i % 3 == 0)
T.cross(0, 0, 22.55, 1.6, GOLD, 0.2)

# ---------------------------------------------------------------- the steps before the two doors (a car goes up them on a slope), their rails; what a car meets
t = T.turn(deg=90); st = lambda t, w, d: (W(t, w, d), W(t, -w, d))
for t, w, d, back in ((T.turn(deg=90), 2.95, 15.62, 2.7), (T.turn(deg=0), 2.9, 19.12, 1.5)):
    lo = min(M.ground(*W(t, x, d + 2.6)) for x in (-w, 0, w)); steps(S, k, W(t, -w, d), W(t, w, d), 2.6, lo - 0.03, FL, STEP, crest=back, rise=0.15); u = t.small()
    for e in (-1, 1): u.tube('metal', [(e * (w - 0.25), d + 0.1, FL), (e * (w - 0.25), d + 0.15, FL + 0.95), (e * (w - 0.25), d + 2.3, lo + 1.0), (e * (w - 0.25), d + 2.55, lo + 0.75), (e * (w - 0.25), d + 2.5, lo)], 0.035, DARK, 6)
wd = lambda deg, P: [W(T.turn(deg=deg), *p) for p in P]; c = lambda h: math.sqrt(R * R - h * h)
def stop(P): S.wall(*P, top=EV)
for deg, h, d, o, dp in ((90, 5.65, 15.6, 2.95, 1.7), (0, 6.95, 19.1, 1.55, 0.0), (180, 6.95, 18.65, 0, 0), (-90, 5.35, 25.85, 0, 0)):          # (an arm's outside, open where its door is)
    if o: stop(wd(deg, [(-h, c(h)), (-h, d), (-o, d), *([(-o, d - dp)] if dp else [])])); stop(wd(deg, [*([(o, d - dp)] if dp else []), (o, d), (h, d), (h, c(h))]))
    else: stop(wd(deg, [(-h, c(h)), (-h, d), (h, d), (h, c(h))]))
for a0, a1 in ((180 + A[0], 270 - A[1]), (270 + A[1], 360 - A[2]), (A[2], 90 - A[1]), (90 + A[1], 180 - A[0])): stop([W(T, R * math.cos(math.radians(a1 + (a0 - a1) * i / 4)), R * math.sin(math.radians(a1 + (a0 - a1) * i / 4))) for i in range(5)])
for e in (-1, 1): S.wall(W(T.turn(deg=90), e * 1.55, 13.9), W(T.turn(deg=90), e * 2.95, 13.9), top=EV, both=True)
S.house(-519, 2633, 852, hide=True, r=30); S.free(2635.0, 851.0, DEG, 23, 21)
S.clear(*[W(T, u, v) for u, v in ((-19.5, -8), (-19.5, 8), (-9, 15), (-9, 23.5), (9, 23.5), (10, 14), (28, 8), (28, -8), (9, -13), (9, -21), (-9, -21), (-10, -13))])
k.shade(2.0, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
