"""The University of Tartu's main building (Ülikooli 18, J. W. Krause, 1804 to 1809): the pale grey-blue front with its six white columns, the pink yard side with
white pillars under its own gable, the two pink wings. Its three doors to the street and the two to the yard are open or shut as they stand in life; what is
behind the open ones is ulikoolhall.py's (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into").
Outlines, roofs and heights are the Land Board's laser flight of 2024; the windows, columns, colours and doors were read off its slanted air photographs. The
steps are longer than the real ones, the two middle pedestals narrower and the open doors wider, or no car would pass.

    /tmp/bv/bin/python tools/tartu/blender/ulikool.py
"""
import math
import random

from tartu import M, Kit, Site, dim, steps
from fronts import Front
import parts
from statue import joined

parts.hold(0.8)
O = (1262.0, 2745.0); S = Site('ulikool', O, 7.0); k, f = Kit(S.y0), Kit(S.y0)
WH, BLUE, BAND, PINK, YARD, GREY, ORN, TIN, RUST, STEP, GRAN = 0xf6f4ee, 0xdbdfe5, 0xb9bec7, 0xddb8a8, 0xebbbae, 0xc4c3c4, 0xe3bd78, 0x8f98a3, 0xc58a7a, 0xb0a29b, 0xa9a39d
t = S.turn(k, (1287.7, 2779.3), -100.467, f); q = t.small()                             # u along the front from its Jakobi end, v out to the street
P = lambda u, v: (t.P(u, v)[0] + O[0], t.P(u, v)[1] + O[1]); gy = lambda u, v: M.ground(*P(u, v))
L, D, E, FL = 72.66, 21.5, 7.3, 8.5                                                     # E: what the storeys are counted from; FL: the floor one drives on
PU0, PU1, PV = 24.56, 47.95, 3.01; COLS = [PU0 + 1.5 + 20.39 * i / 5 for i in range(6)]; GAP = [(a + b) / 2 for a, b in zip(COLS, COLS[1:])]; FRONT = GAP[2]
RU0, RU1, RV = 23.7, 47.7, -23.38; BAY = [35.7 + 4.2 * i for i in (-2, -1, 0, 1, 2)]; BACK = (BAY[1], BAY[3])
Y = dict(plinth=E + 1.3, belt=E + 4.9, ent=E + 13.1, top=E + 15.1)
axes = lambda a, b, n: [a + (b - a) * (i + 0.5) / n for i in range(n)]


def storeys(F, xs, wall, ground, foot, front=True, skip=(), doors={}, ornament=ORN, plain=False, side=None):
    """A wall of the house: its foot with the cellar's windows, the banded ground floor, two storeys of windows in white cases."""
    F.yg = side or (lambda s: E - 0.2); Fk = F.kf or F.k
    F.zone(-1, Y['plinth'], foot, 'stone'); F.zone(Y['plinth'], Y['belt'], ground)
    for i, s in enumerate(xs):
        if i in doors: doors[i](F, s)
        elif i not in skip:
            F.win(s, 1.25, E + 2.1, E + 4.2, panes=(2, 3), frame=WH, fw=0.08, mull=0.1, trans=0.68, depth=0.24, case=0.15 if front else 0.1, cc=WH, cp=0.05, sill=WH, bar=0.035)
            if front and i % 2 == 0 and not plain: F.win(s, 1.0, E + 0.38, E + 0.98, panes=(2, 1), frame=0x5a5458, depth=0.2, sill=None, lit=False)
        F.win(s, 1.25, E + 6.0, E + 8.7, panes=(2, 3), frame=WH, fw=0.08, mull=0.1, trans=0.68, depth=0.2, case=0.15, cc=WH, cp=0.05, sill=WH, bar=0.035)
        F.win(s, 1.25, E + 10.4, E + 12.45, panes=(2, 2), frame=WH, fw=0.08, mull=0.1, depth=0.2, case=0.15, cc=WH, cp=0.05, sill=WH, bar=0.035)
        if ornament:                                                                     # (the plaster panel between the upper windows)
            F.box('plaster', s - 0.72, s + 0.72, 0, 0.05, E + 9.22, E + 9.8, ornament, ''); F.k, K = Fk, F.k
            for a, b in ((-0.55, -0.1), (0.1, 0.55)): F.box('plaster', s + a, s + b, 0.05, 0.085, E + 9.35, E + 9.67, WH if front else dim(ornament, 0.92), 'b')
            F.box('plaster', s - 0.05, s + 0.05, 0.05, 0.1, E + 9.3, E + 9.72, WH, 'b'); F.k = K
    stops, x, runs = sorted((o['s0'] - (0.17 if front else 0.12), o['s1'] + (0.17 if front else 0.12)) for o in F.o if o['y0'] < Y['belt'] - 1 and o['y1'] > Y['plinth'] + 0.5), 0.0, []
    for a, b in stops: runs += [(x, a)]; x = b
    n = 8; h = (Y['belt'] - Y['plinth']) / n; F.k, K = Fk, F.k
    for a, b in runs + [(x, F.L)]:                                                        # (the ground floor's courses, grooves between them)
        if b - a > 0.2:
            for i in range(n): F.box('plaster', a, b, 0, 0.045, Y['plinth'] + h * i + 0.03, Y['plinth'] + h * (i + 1) - 0.03, ground, '')
    F.k = K; F.string(0, F.L, Y['belt'], WH, 0.24, 0.12); F.string(0, F.L, Y['plinth'] - 0.06, dim(foot, 1.08), 0.12, 0.09); F.done(ends='')


def way(w, y0, y1):
    """An open way in, wider than the door that is there in life, its white case and flat hood."""
    def cut(F, s):
        F.cut(s, w, y0, y1, depth=0.42, reveal=WH, floor=False)
        for a, b in ((s - w / 2 - 0.3, s - w / 2), (s + w / 2, s + w / 2 + 0.3)): F.box('plaster', a, b, 0, 0.12, y0, y1 + 0.28, WH, 'b')
        F.box('plaster', s - w / 2, s + w / 2, 0, 0.12, y1, y1 + 0.28, WH, 'lr'); F.box('plaster', s - w / 2 - 0.42, s + w / 2 + 0.42, 0, 0.3, y1 + 0.28, y1 + 0.42, WH, '')
    return cut


leaf = lambda F, s: F.door(s, 1.6, FL, E + 4.35, col=0xece9e2, leaves=2, light=0.26, frame=WH, depth=0.4, case=0.2, cc=WH, cp=0.06)

# ---------------------------------------------------------------- the street front: seven windows either side of the columns, the wall with its doors behind them
ground = lambda a, b: (lambda s: gy(a[0] + (b[0] - a[0]) * s / math.dist(a, b), a[1] + (b[1] - a[1]) * s / math.dist(a, b)))
wall = lambda a, b: t.front(a, b, Y['top'] - 0.6, 5.2, BLUE)
F = wall((0, 0), (PU0, 0)); storeys(F, axes(0.6, PU0 + 0.3, 7), BLUE, BAND, PINK, side=ground((0, 0), (PU0, 0)))
F = wall((PU1, 0), (L, 0)); storeys(F, axes(0.2, L - PU1 - 0.6, 7), BLUE, BAND, PINK, side=ground((PU1, 0), (L, 0)))
F = t.front((PU0, 0), (PU1, 0), Y['top'] - 0.6, 6.4, BLUE); storeys(F, [g - PU0 for g in GAP], BLUE, BAND, PINK, plain=True, doors={1: leaf, 2: way(3.4, FL, 11.6), 3: leaf}, side=lambda s: FL)
for a, b in (((0, -D), (0, 0)), ((L, 0), (L, -D))): F = wall(a, b); storeys(F, axes(0.5, D - 0.5, 6), BLUE, BAND, PINK, side=ground(a, b))
# the porch: its floor, the steps between the pedestal walls, six columns, the entablature, the gable
t.box('stone', PU0, PU1, -0.3, PV, 6.6, FL, STEP, 'bn'); S.slab([P(PU0, 0.3), P(PU1, 0.3), P(PU1, PV), P(PU0, PV)], FL)
SA, SB, RUN = COLS[1] + 0.8, COLS[4] - 0.8, 4.6; steps(S, k, P(SA, PV), P(SB, PV), RUN, gy(FRONT, PV + RUN) - 0.02, FL, STEP, 0.165)
CT, CB = Y['ent'] - 0.0, E + 2.35                                                         # (where the columns end and begin)
for a, b, y in ((COLS[0] - 0.98, COLS[1] + 0.8, 'TARTU ÜLIKOOL'), (COLS[4] - 0.8, COLS[5] + 0.98, 'UNIVERSITAS TARTUENSIS')):
    t.box('stone', a, b, 1.0, PV + 0.62, 6.3, CB - 0.14, PINK, 'bt'); t.box('stone', a - 0.07, b + 0.07, 0.93, PV + 0.7, CB - 0.14, CB, dim(PINK, 1.08), ''); t.box('stone', a - 0.05, b + 0.05, 0.97, PV + 0.68, 6.3, E + 0.45, dim(PINK, 0.86), 'b')
    W = Front(k, t.P(a, PV + 0.62), t.P(b, PV + 0.62), CB, 6.3, PINK, proud=0.0); W.sign(W.L / 2, E + 1.22, y, 0.42 if len(y) < 15 else 0.31, 0x5a4038, 0.03)
    m = P((a + b) / 2, PV / 2 + 0.8); S.solid(*m, -100.467, (b - a) / 2, (PV - 0.4) / 2, CB)
for u in COLS[2:4]:
    t.box('stone', u - 0.6, u + 0.6, 1.0, PV + 0.62, 6.3, CB - 0.14, PINK, 'bt'); t.box('stone', u - 0.64, u + 0.64, 0.93, PV + 0.68, CB - 0.14, CB, dim(PINK, 1.08), ''); S.solid(*P(u, PV / 2 + 0.8), -100.467, 0.55, (PV - 0.4) / 2, CB)
for u in COLS: t.column(u, 2.1, CB, CT, 0.62 if u not in COLS[2:4] else 0.6, WH, 'doric', 20)
for u, g in ((PU0 + 0.5, 1), (PU1 - 0.5, -1)):                                           # (flat pillars where the porch meets the house)
    t.box('plaster', u - 0.55, u + 0.55, -0.05, 0.42, FL, CT - 0.35, WH, 'b'); t.box('plaster', u - 0.65, u + 0.65, -0.05, 0.52, CT - 0.35, CT, WH, 'b')
t.box('plaster', PU0 + 0.1, PU1 - 0.1, 0.1, 2.75, CT + 0.02, CT + 0.1, 0xe9ebee, 'tlrn')      # (its ceiling)
PATH = [(-0.18, 0.18), (PU0, 0.18), (PU0, PV - 0.2), (PU1, PV - 0.2), (PU1, 0.18), (L + 0.18, 0.18), (L + 0.18, -D - 0.18), (RU1, -D - 0.18), (RU1, RV - 0.18), (RU0, RV - 0.18), (RU0, -D - 0.18), (-0.18, -D - 0.18)]
t.entablature(PATH, Y['ent'], Y['top'], WH, 0.62, True, True, frieze=BLUE)

# ---------------------------------------------------------------- the yard side: pink, white pillars, its own gable; a door in the second bay and one in the fourth
pf = lambda a, b: t.front(a, b, Y['top'] - 0.6, 6.0, YARD)
F = pf((L, -D), (RU1, -D)); storeys(F, axes(0.6, L - RU1 - 0.3, 7), YARD, GREY, PINK, front=False, skip=(0, 1, 2, 3), ornament=0xf0d2c8, side=lambda s: 7.6)
F = pf((RU0, -D), (0, -D)); storeys(F, axes(0.3, RU0 - 0.6, 7), YARD, GREY, PINK, front=False, skip=(4, 5, 6), ornament=0xf0d2c8, side=lambda s: 7.6)
F = pf((RU1, RV), (RU0, RV)); X = [RU1 - b for b in BAY[::-1]]
yard = way(3.0, FL, 11.6)
storeys(F, X, YARD, GREY, PINK, front=False, ornament=0xf0d2c8, doors={1: yard, 3: yard}, side=lambda s: 7.9)
for x in [0.55, RU1 - RU0 - 0.55] + [(a + b) / 2 for a, b in zip(X, X[1:])]:
    t.box('plaster', RU1 - x - 0.42, RU1 - x + 0.42, RV - 0.36, RV, Y['belt'] + 0.25, Y['ent'], WH, 'b'); t.box('plaster', RU1 - x - 0.5, RU1 - x + 0.5, RV - 0.44, RV, Y['ent'] - 0.45, Y['ent'], WH, 'b'); t.box('plaster', RU1 - x - 0.48, RU1 - x + 0.48, RV - 0.42, RV, Y['belt'] + 0.25, Y['belt'] + 0.6, WH, 'b')
    t.box('plaster', RU1 - x - 0.5, RU1 - x + 0.5, RV - 0.3, RV, 7.2, Y['belt'], dim(GREY, 1.08), 'b')
for u, g in ((RU0, -1), (RU1, 1)): t.face('plaster', [(u, RV - 0.18, 6.6), (u, -D, 6.6), (u, -D, Y['belt']), (u, RV - 0.18, Y['belt'])], GREY, (g, 0, 0)); t.face('plaster', [(u, RV - 0.18, Y['belt']), (u, -D, Y['belt']), (u, -D, Y['ent']), (u, RV - 0.18, Y['ent'])], YARD, (g, 0, 0))
back = S.turn(k, P(RU1, RV - 0.18), -100.467 + 180, f)                                    # (the yard as its own street: u from the north end, v out to the yard)
for g, wd in ((back, RU1 - RU0),):
    g.gable(-0.6, wd + 0.6, 0.0, Y['top'] + 0.02, 27.15, WH, 0.62, 0.5, 0.3, field=YARD, blocks=True, roof=TIN)
    n = 14; R = 1.25; c = (wd / 2, 0.05, 23.75); A = [math.pi * i / n for i in range(n + 1)]
    for a, b_ in zip(A, A[1:]): g.face('glass', [c, (c[0] + R * math.cos(a), c[1], c[2] + R * math.sin(a)), (c[0] + R * math.cos(b_), c[1], c[2] + R * math.sin(b_))], 0x4a5361, (0, 1, 0)); g.face('plaster', [(c[0] + r * math.cos(x), 0.14, c[2] + r * math.sin(x)) for r, x in ((R, a), (R + 0.24, a), (R + 0.24, b_), (R, b_))], WH, (0, 1, 0))
    for x in (-0.62, 0, 0.62): g.box('paint', c[0] + x - 0.04, c[0] + x + 0.04, 0.05, 0.1, c[2], c[2] + math.sqrt(R * R - x * x), WH, 'b')
    g.box('plaster', c[0] - R - 0.3, c[0] + R + 0.3, 0, 0.16, c[2] - 0.18, c[2], WH, 'b')
for s in BACK:                                                                           # (their steps: longer than in life)
    y = min(gy(s + d, RV - 3.4) for d in (-1.5, 0, 1.5)); steps(S, k, P(s + 2.0, RV - 0.36), P(s - 2.0, RV - 0.36), 3.0, y - 0.02, FL, STEP, 0.15, crest=1.0); t.box('stone', s - 2.0, s + 2.0, RV - 0.37, RV + 0.3, 7.0, FL, STEP, 'bn')

# ---------------------------------------------------------------- the roofs: grey sheet with standing seams
def sheet(p, col=TIN, out=(0, 0, 1), seams=0.62):
    """A pane of roof, its seams as thin ridges up the slope (p: along the eaves, then along the ridge back)."""
    t.face('metal', p, col, out)
    a, b, c, d = p if len(p) == 4 else (p[0], p[1], p[2], p[2]); l = math.dist(a[:2], b[:2]); n = max(1, round(l / seams)); m = lambda x, y, e: tuple(x[i] + (y[i] - x[i]) * e for i in range(3))
    ux = tuple((b[i] - a[i]) / l for i in range(2)); lt = math.dist(d[:2], c[:2]); w = (c[0] - d[0]) * ux[0] + (c[1] - d[1]) * ux[1]; s0 = (d[0] - a[0]) * ux[0] + (d[1] - a[1]) * ux[1]; s1 = s0 + w
    for i in range(1, n):
        s = l * i / n; e = 1.0 if s0 <= s <= s1 else (s / s0 if s < s0 else (l - s) / (l - s1)); A = m(a, b, i / n)
        foot = m(a, b, 0); up = lambda e: tuple(A[j] + ((d[j] if j < 2 else d[2]) - (a[j] + (ux[j] * s0 if j < 2 else 0))) * e for j in range(3))
        if e > 0.08: q.bar('metal', (A[0], A[1], A[2] + 0.02), tuple(v + (0.02 if j == 2 else 0) for j, v in enumerate(up(min(e, 1.0) * 0.995))), 0.05, 0.05, dim(col, 0.88), '')


def hip(u0, u1, v0, v1, y0, y1, run, col, cross=False, e=0.62):
    """A hipped roof over a rectangle: along u, or along v (cross); `run` how far its ridge's ends stand in from the short sides."""
    u0, u1, v0, v1 = u0 - e, u1 + e, v0 - e, v1 + e
    if not cross:
        m = (v0 + v1) / 2; A, B = (u0 + run, m, y1), (u1 - run, m, y1)
        sheet([(u0, v1, y0), (u1, v1, y0), B, A], col, (0, 1, 1)); sheet([(u1, v0, y0), (u0, v0, y0), A, B], col, (0, -1, 1)); sheet([(u0, v0, y0), (u0, v1, y0), A], col, (-1, 0, 1)); sheet([(u1, v1, y0), (u1, v0, y0), B], col, (1, 0, 1))
        R = [(u0, v1, A), (u1, v1, B), (u0, v0, A), (u1, v0, B)]
    else:
        m = (u0 + u1) / 2; A, B = (m, v0 + run, y1), (m, v1 - run, y1)
        sheet([(u1, v1, y0), (u1, v0, y0), A, B], col, (1, 0, 1)); sheet([(u0, v0, y0), (u0, v1, y0), B, A], col, (-1, 0, 1)); sheet([(u0, v1, y0), (u1, v1, y0), B], col, (0, 1, 1)); sheet([(u1, v0, y0), (u0, v0, y0), A], col, (0, -1, 1))
        R = [(u0, v0, A), (u1, v0, A), (u0, v1, B), (u1, v1, B)]
    for x, y, T in R: t.tube('metal', [(x, y, y0 + 0.03), T], 0.07, dim(col, 0.85), 5)
    t.tube('metal', [A, B], 0.08, dim(col, 0.85), 5)


RY = Y['top'] + 0.06; hip(0, L, -D, 0, RY, 29.7, 11.0, TIN)
for u0, u1, v, vr, y1 in ((PU0 - 0.62, PU1 + 0.62, PV + 0.35, -6.6, 27.1), (RU0 - 0.62, RU1 + 0.62, RV - 0.7, -13.9, 27.2)):       # (the two gables' own roofs, run into the great one)
    m = (u0 + u1) / 2; g = 1 if v > 0 else -1; i = 0.55 if v > 0 else -D - 0.55
    for x in (u0, u1): p = [(x, v, Y['top'] + 0.45), (m, v, y1 + 0.45), (m, vr, y1 + 0.45), (x, i, Y['top'] + 0.45)]; t.face('metal', p, dim(TIN, 0.97 if x == u0 else 1.03), (-1 if x == u0 else 1, 0, 2.2))
    for j in range(1, 16):
        e = j / 16; vb = i + (vr - i) * e
        for x in (u0, u1): X_ = x + (m - x) * e; q.bar('metal', (X_, v, Y['top'] + 0.47 + (y1 - Y['top']) * e), (X_, vb, Y['top'] + 0.47 + (y1 - Y['top']) * e), 0.05, 0.05, dim(TIN, 0.88), '')
    t.tube('metal', [(m, v, y1 + 0.47), (m, vr, y1 + 0.47)], 0.08, dim(TIN, 0.85), 5)
t.gable(PU0 - 0.6, PU1 + 0.6, PV - 0.2, Y['top'] + 0.02, 27.05, WH, 0.62, 0.5, 0.3, field=BLUE, blocks=True, roof=TIN)
c = ((PU0 + PU1) / 2, PV - 0.12, 24.35)
t.face('glass', [(c[0] + 0.42 * math.cos(math.pi * i / 8), c[1], c[2] + 0.42 * math.sin(math.pi * i / 8)) for i in range(16)], 0x4a5361, (0, 1, 0))
for i in range(20): a, b_ = math.pi * i / 10, math.pi * (i + 1) / 10; t.face('plaster', [(c[0] + r * math.cos(x), c[1] + 0.06, c[2] + r * math.sin(x)) for r, x in ((0.42, a), (0.62, a), (0.62, b_), (0.42, b_))], WH, (0, 1, 0))
for u in (12.4, 23.65, 48.95, 60.25):                                                    # (four great chimneys on the ridge, their glazed lids)
    t.box('plaster', u - 1.2, u + 1.2, -11.5, -9.3, 28.6, 31.75, WH, 'b'); t.box('plaster', u - 1.36, u + 1.36, -11.66, -9.14, 31.4, 31.75, WH, ''); t.box('metal', u - 1.15, u + 1.15, -11.45, -9.35, 31.75, 32.1, 0x4c525c, 'b')
    for x in (-0.38, 0.38): q.box('metal', u + x - 0.04, u + x + 0.04, -11.5, -9.3, 32.1, 32.14, 0xc9cdd2, 'b')
roofy = lambda v: RY + (29.7 - RY) * (1 - abs(v + D / 2) / (D / 2 + 0.62))
for u, v, g in ((9, -4.2, 1), (15, -4.2, 1), (21, -3.4, 1), (52, -4.2, 1), (57.5, -4.2, 1), (64, -4.2, 1), (20, -17.6, -1), (17.6, -17.6, -1), (55, -17.2, -1), (62, -16.8, -1)):       # (small round-headed vents)
    y = roofy(v); w = 0.42; A = [math.pi * i / 6 for i in range(7)]; T = lambda a, o: (u + w * math.cos(a), v + g * o, y + 0.1 + 0.55 * math.sin(a))
    for a, b_ in zip(A, A[1:]): t.face('metal', [T(a, 0.55), T(b_, 0.55), T(b_, -0.9), T(a, -0.9)], WH, (math.cos((a + b_) / 2), 0, math.sin((a + b_) / 2)))
    t.face('metal', [T(a, 0.5) for a in A], 0x3f454e, (0, g, 0))
for u, v, a in ((0.25, 0.32, 1), (PU0 - 0.35, 0.32, 1), (PU1 + 0.35, 0.32, 1), (L - 0.25, 0.32, 1), (RU0 - 0.3, -D - 0.32, 1), (RU1 + 0.3, -D - 0.32, 1)): t.tube('metal', [(u, v, Y['ent'] - 0.05), (u, v, gy(u, v) + 0.1)], 0.07, 0xc9ced5, 6)

# ---------------------------------------------------------------- the two pink wings to the yard and what joins them to the house
def wing(u0, u1, v0, v1, top, ridge, run, col, n, m, base):
    """Two storeys of windows, a grey ground floor, a white cornice, a hipped roof along v."""
    for a, b, c, vis in (((u0, v0), (u0, v1), n, 1), ((u1, v1), (u1, v0), n, 1), ((u1, v0), (u0, v0), m, 1), ((u0, v1), (u1, v1), m, 0)):
        F = t.front(a, b, top - 0.3, 6.0, YARD); h = top - 7.8; g0, g1, u_, u2 = 7.8 + h * 0.19, 7.8 + h * 0.39, 7.8 + h * 0.58, 7.8 + h * 0.82; F.yg = lambda s: base; mid = 7.8 + h * 0.475; F.zone(-1, 8.5, PINK, 'stone'); F.zone(8.5, mid, 0xd3cfce)
        for s in axes(0.5, F.L - 0.5, c):
            F.win(s, 1.2, g0, g1, panes=(2, 3), frame=WH, fw=0.08, mull=0.1, trans=0.68, depth=0.18, case=0.12, cc=WH, cp=0.05, sill=WH)
            if vis: F.win(s, 1.2, u_, u2, panes=(2, 3), frame=WH, fw=0.08, mull=0.1, trans=0.68, depth=0.18, case=0.12, cc=WH, cp=0.05, sill=WH)
        F.string(0, F.L, mid, WH, 0.22, 0.11); F.done(ends='')
    t.mould([(u0 - 0.18, v1 + 0.18), (u1 + 0.18, v1 + 0.18), (u1 + 0.18, v0 - 0.18), (u0 - 0.18, v0 - 0.18)], [(0, top - 0.75), (0.08, top - 0.7), (0.1, top - 0.42), (0.34, top - 0.2), (0.4, top), (0, top + 0.05)], WH)
    hip(u0, u1, v0, v1, top + 0.04, ridge, run, col, True, 0.5)


wing(-3.32, 13.0, -60.65, -26.75, 18.25, 20.9, 8.6, TIN, 9, 4, 8.0); wing(58.36, 75.45, -61.55, -27.84, 17.95, 20.6, 8.2, RUST, 9, 4, 7.3)
for u0, u1, v0, v1, top, ridge, col in ((1.17, 9.2, -26.7, -D, 17.0, 18.1, TIN), (9.2, 12.95, -26.9, -24.15, 11.7, 12.5, TIN), (58.42, 71.47, -27.8, -D, 16.7, 17.8, RUST)):
    for a, b in (((u0, v0), (u0, v1)), ((u1, v1), (u1, v0))):
        F = t.front(a, b, top, 6.0, YARD); n = max(1, round(F.L / 3.2)); F.zone(-1, 8.5, PINK, 'stone')
        for s in axes(0.3, F.L - 0.3, n):
            if F.L > 2.5: [F.win(s, 1.1, y, y + 1.9, panes=(2, 3), frame=WH, depth=0.18, case=0.1, cc=WH, cp=0.05, sill=WH) for y in ((9.6, 13.6) if top > 14 else (9.3,))]
        F.done(ends='')
    m = (u0 + u1) / 2
    for x, g in ((u0 - 0.3, -1), (u1 + 0.3, 1)): t.face('metal', [(x, v0, top), (x, v1, top), (m, v1, ridge), (m, v0, ridge)], col, (g, 0, 4))
r = random.Random(4)
for u0, y, rows, base in ((4.84, 20.7, 7, WH), (66.9, 20.4, 9, 0xd9a08e)):                # (the wings' chimneys, a row along each ridge)
    for i in range(rows):
        v = -34.0 - 23.0 * i / (rows - 1) - r.random(); x = u0 + (0.6 if i % 2 else -0.7) * (1 + r.random()); t.box('plaster' if base == WH else 'brick', x - 0.4, x + 0.4, v - 0.55, v + 0.55, y - 1.2, y + 0.9, base, 'b'); t.box('plaster', x - 0.48, x + 0.48, v - 0.63, v + 0.63, y + 0.78, y + 0.95, 0xe9e4dc, ''); q.box('metal', x - 0.3, x + 0.3, v - 0.42, v + 0.42, y + 0.95, y + 1.0, 0x3c3c42, 'b')

if __name__ == '__main__':
    S.house(519, 1255.0, 2750.0, hide=True, r=55)
    S.free(*P(FRONT, 1.9), -100.467, COLS[3] - FRONT - 0.5, 3.2)                          # (the survey's house has walls round the porch: none between the middle columns)
    S.clear(P(20, 14), P(52, 14), P(52, 0), P(20, 0)); S.clear(P(22, -21), P(50, -21), P(50, -33), P(22, -33))
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k]); joined(k, f)
    S.save(dict(main=k, fine=f))
