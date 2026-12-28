"""Tartu's Town Hall Square: the town hall of 1789 with its clock tower and geraniums, the Kissing Students' fountain, the yellow town government house with its porch of
columns, lanterns, benches and flagpoles. Heights and roofs are the Land Board's laser flight of 2024; windows, pillars, mouldings and colours were read off street photographs.

    /tmp/bv/bin/python tools/tartu/blender/raekoda.py
"""
import math
import random

from tartu import IRON, M, Kit, Site, dim, steps
import parts
from raekodakit import BLACK, GERAN, flowers
from raekodakit import lantern as lantern_
from statue import Field, joined

parts.hold(0.8)
O = (1412.0, 2856.0); S = Site('raekoda', O, 5.0); k, f = Kit(S.y0), Kit(S.y0)
WH, PINK, RED, FR, BELT, TILE, GRAN = 0xf5f0ea, 0xefc6c6, 0xbb5a4f, 0x84363c, 0x8b7f79, 0xc07a5c, 0xb7aaa4
t = S.turn(k, (1402.65, 2873.9), -117.06, f); q = t.small()                              # u along the front as the square sees it, v out to the square
P = lambda u, v: (t.P(u, v)[0] + O[0], t.P(u, v)[1] + O[1]); gy = lambda u, v: M.ground(*P(u, v)); E = 5.5
L, D, R0, R1, RV = 36.4, 19.6, 11.4, 25.0, 0.45
PATH = [(0, 0), (R0, 0), (R0, RV), (R1, RV), (R1, 0), (L, 0), (L, -D), (0, -D)]
AXES = (3.1, 6.4, 9.6, 13.8, 18.2, 22.6, 26.8, 30.0, 33.3)


# ---------------------------------------------------------------- the town hall
Y = dict(plinth=E + 0.95, gs=E + 1.35, gt=E + 4.02, belt=E + 4.42, up=E + 5.28, s1=E + 6.1, t1=E + 8.1, s2=E + 10.8, t2=E + 12.72, ent=E + 13.1, top=E + 15.05)


def hallwall(F, axes, panels, pil, front=False, risalit=False, door=None, lo=0.0):
    """One wall of the hall: red below, white pillars with pink between them above."""
    F.yg = lambda s: E; H = F.dirs()[0]; Fk = F.kf or F.k
    F.zone(lo - 1, Y['plinth'], GRAN, 'stone'); F.zone(Y['plinth'], Y['belt'], RED)
    for a, b in panels: F.zone(Y['up'], Y['ent'] + 0.02, PINK, None, a, b)
    for i, s in enumerate(axes):
        if door != i:
            o = F.win(s, 1.2, Y['gs'], Y['gt'], panes=(2, 3), frame=FR, fw=0.08, mull=0.1, trans=0.66, depth=0.22, sill=WH, bar=0.035); g = 0.36; a, b = o['s0'], o['s1']
            for x0, x1 in ((a - g, a - 0.02), (b + 0.02, b + g)):                         # (a fluted pillar each side, their lintel, the panel under the sill)
                F.box('plaster', x0, x1, 0, 0.11, E + 0.5, Y['gt'] + 0.02, WH, 'b')
                K, F.k = F.k, Fk
                for j in range(3): c = x0 + (x1 - x0) * (j + 0.5) / 3; F.box('plaster', c - 0.035, c + 0.035, 0.11, 0.135, Y['gs'] + 0.1, Y['gt'] - 0.12, WH, 'b')
                F.k = K
            F.box('plaster', a - 0.02, b + 0.02, 0, 0.07, E + 0.5, Y['gs'] - 0.03, WH, 'b'); F.box('plaster', a - g - 0.03, b + g + 0.03, 0, 0.16, Y['gt'], Y['gt'] + 0.3, WH, ''); F.box('plaster', a - g - 0.09, b + g + 0.09, 0, 0.24, Y['gt'] + 0.3, Y['belt'] - 0.02, WH, '')
        F.win(s, 1.15, Y['s1'], Y['t1'], panes=(2, 3), frame=FR, fw=0.075, mull=0.1, trans=0.66, depth=0.2, case=0.24, cc=WH, cp=0.06, sill=WH, bar=0.035); o = F.o[-1]
        if risalit: F.hood(s - 0.95, s + 0.95, E + 8.78, 'seg', WH, 0.3); [F.box('plaster', s + x * 0.72 - 0.09, s + x * 0.72 + 0.09, 0, 0.2, E + 8.42, E + 8.82, WH, '') for x in (-1, 1)]
        F.win(s, 1.15, Y['s2'], Y['t2'], panes=(2, 3), frame=FR, fw=0.075, mull=0.1, trans=0.66, depth=0.2, case=0.24, cc=WH, cp=0.06, sill=WH, bar=0.035); F.box('plaster', s - 0.14, s + 0.14, 0, 0.1, Y['t2'] + 0.02, Y['t2'] + 0.36, WH, '')
    for a, b in panels:                                                                  # (white lines between the storeys)
        if not risalit: F.box('plaster', a, b, 0, 0.05, E + 8.75, E + 8.9, WH, 'lr'); F.box('plaster', a, b, 0, 0.05, E + 9.55, E + 9.7, WH, 'lr')
    for a, b, big in pil:
        [F.box('plaster', a, b, 0, 0.12, y0, y1, WH, 'tb') for y0, y1 in ((Y['up'], Y['up'] + 0.9), (Y['up'] + 0.9, Y['up'] + 4), (Y['up'] + 4, Y['ent'] - 1.3), (Y['ent'] - 1.3, Y['ent']))]; F.box('plaster', a - 0.05, b + 0.05, 0, 0.17, Y['up'], Y['up'] + 0.34, WH, ''); K, F.k = F.k, Fk
        if big:                                                                          # (a corner pillar's capital: a bell, two scrolls, its slab)
            y = Y['ent'] - 0.95; F.box('plaster', a - 0.03, b + 0.03, 0, 0.16, y - 0.09, y, WH, '')
            for j in range(4): c = a + (b - a) * (j + 0.5) / 4; F.box('plaster', c - 0.1, c + 0.1, 0.1, 0.2, y + 0.05, y + 0.5, dim(WH, 0.97), '')
            for c in (a + 0.06, b - 0.06): p0, p1 = F.P(c, 0.08, y + 0.66), F.P(c, 0.27, y + 0.66); F.k.tube('plaster', [p0, p1], 0.15, WH, 8)
            F.box('plaster', a - 0.1, b + 0.1, 0, 0.24, y + 0.8, Y['ent'], WH, '')
        F.k = K
    ys = [Y['plinth'] + 0.02 + i * (Y['belt'] - Y['plinth']) / 6 for i in range(7)]; stops = sorted([(o['s0'] - 0.4, o['s1'] + 0.4) for o in F.o if o['y0'] < Y['belt'] - 1]); ends, x = [], 0.0
    for a, b in stops: ends += [(x, a)]; x = b
    for a, b in ends + [(x, F.L)]:                                                        # (the ground floor's courses, grooves between them)
        if b - a > 0.15:
            for y0, y1 in zip(ys, ys[1:]): F.box('plaster', a, b, 0, 0.045, y0 + 0.03, y1 - 0.03, RED, '')
    F.done(ends='')


def way(F, s, y0, w=3.0):
    """An open way in (what is behind it: raekodahall.py), wider than the door that is there in life, or no car would pass; its white case (`casing`) and
    the real door that stands in it until a car comes near are raekodafront.py's."""
    F.cut(s, w, y0, E + 4.0, depth=0.42, reveal=WH, floor=False)


def casing(F, s, y0, w=3.0, c=0.36):
    for a, b in ((s - w / 2 - c, s - w / 2), (s + w / 2, s + w / 2 + c)): F.box('plaster', a, b, 0, 0.14, y0, E + 4.0 + c * 0.8, WH, 'b')
    F.box('plaster', s - w / 2, s + w / 2, 0, 0.14, E + 4.0, E + 4.0 + c * 0.8, WH, 'lr')


F = t.front((0, 0), (R0, 0), Y['top'] - 0.6, 4.6, WH); hallwall(F, AXES[:3], [(1.9, 4.3), (5.2, 7.55), (8.45, 10.75)], [(-0.12, 1.3, 1), (4.36, 5.14, 0), (7.61, 8.39, 0)], True)
F = t.front((R1, 0), (L, 0), Y['top'] - 0.6, 4.6, WH); hallwall(F, [x - R1 for x in AXES[6:]], [(0.65, 2.95), (3.85, 6.2), (7.1, 9.5)], [(3.01, 3.79, 0), (6.26, 7.04, 0), (10.1, 11.52, 1)], True)
F = t.front((R0, RV), (R1, RV), Y['top'] - 0.6, 4.6, WH); s = AXES[4] - R0
way(F, s, E + 1.12)
hallwall(F, [x - R0 for x in AXES[3:6]], [(1.35, 3.5), (5.35, 8.25), (10.1, 12.25)], [(-0.02, 1.3, 1), (3.56, 4.26, 0), (4.42, 5.12, 0), (8.42, 9.12, 0), (9.28, 9.98, 0), (12.3, 13.62, 1)], True, True, 1)
for a, b in (((R0, 0), (R0, RV)), ((R1, RV), (R1, 0))): x = -1 if a[0] == R0 else 1; t.face('plaster', [(*a, 4.6), (*b, 4.6), (*b, Y['belt']), (*a, Y['belt'])], RED, (x, 0, 0)); t.face('plaster', [(*a, Y['belt']), (*b, Y['belt']), (*b, Y['top'] - 0.5), (*a, Y['top'] - 0.5)], WH, (x, 0, 0))
SIDE = [2.55 + 3.62 * i for i in range(5)]
for a, b in (((0, -D), (0, 0)), ((L, 0), (L, -D))):
    F = t.front(a, b, Y['top'] - 0.6, 4.6, WH); hallwall(F, SIDE, [(s - 1.2, s + 1.2) for s in SIDE], [(0.0, 1.2, 1)] + [(s + 1.42, s + 2.2, 0) for s in SIDE[:-1]] + [(D - 1.2, D, 1)])
F = t.front((L, -D), (0, -D), Y['top'] - 0.6, 5.4, WH); B9 = [L - x for x in AXES[::-1]]; way(F, B9[3], 6.45); hallwall(F, B9, [(s - 1.2, s + 1.2) for s in B9], [(-0.12, 1.3, 1)] + [((a + b) / 2 - 0.4, (a + b) / 2 + 0.4, 0) for a, b in zip(B9, B9[1:])] + [(L - 1.3, L + 0.12, 1)], door=3)
for u, v, x, w in ((0, 0, -1, 1), (L, 0, 1, 1), (L, -D, 1, -1), (0, -D, -1, -1)):         # (the corners between two walls, each of which stands 18 cm proud of its line)
    for y0, y1, c, r in ((4.6, Y['plinth'], GRAN, 0.18), (Y['plinth'], Y['belt'], RED, 0.222), (Y['belt'], Y['ent'], WH, 0.297)): t.box('plaster', *sorted((u - 0.02 * x, u + r * x)), *sorted((v - 0.02 * w, v + r * w)), y0, y1, c, 'tb')
t.mould(PATH, [(0.0, Y['belt'] - 0.05), (0.14, Y['belt']), (0.16, Y['belt'] + 0.42), (0.34, Y['belt'] + 0.56), (0.34, Y['belt'] + 0.7), (0.02, Y['up'])], BELT, True, 'stone')
t.entablature(PATH, Y['ent'], Y['top'], WH, 0.62, True, True)
# (the roof: tiles, flatter towards the eaves, its ridge between the chimneys)
eave = lambda i: [(-0.62 + i, 0.62 - i), (L + 0.62 - i, 0.62 - i), (L + 0.62 - i, -D - 0.62 + i), (-0.62 + i, -D - 0.62 + i)]; KN = 5.6; RI = D / 2 + 0.62 - 0.05; y0, y1, y2 = Y['top'] + 0.06, Y['top'] + 0.06 + KN * 0.83, 29.85
rings = [(eave(0.0), y0), (eave(KN), y1), (eave(RI), y2)]
for (A, ya), (B, yb) in zip(rings, rings[1:]):
    for i in range(4):
        j = (i + 1) % 4; n = max(1, round(math.dist(A[i], A[j]) / 6)); o = ((0, 1), (1, 0), (0, -1), (-1, 0))[i]; Q = lambda e, V: (V[i][0] + (V[j][0] - V[i][0]) * e, V[i][1] + (V[j][1] - V[i][1]) * e)
        for m in range(n): t.face('pantiles', [(*Q(m / n, A), ya), (*Q((m + 1) / n, A), ya), (*Q((m + 1) / n, B), yb), (*Q(m / n, B), yb)], dim(TILE, 0.95 + 0.07 * ((m * 5 + i * 3) % 4) / 3), (*o, 1))
for i in range(4): a, b, c = rings[0][0][i], rings[1][0][i], rings[2][0][i]; t.tube('pantiles', [(*a, y0 + 0.04), (*b, y1 + 0.04), (*c, y2 + 0.04)], 0.13, dim(TILE, 0.9), 5)
t.tube('pantiles', [(*rings[2][0][0], y2 + 0.05), (*rings[2][0][1], y2 + 0.05)], 0.15, dim(TILE, 0.9), 5); t.mould([(-0.62, 0.62), (L + 0.62, 0.62), (L + 0.62, -D - 0.62), (-0.62, -D - 0.62)], [(0.0, y0 - 0.06), (0.12, y0 - 0.02), (0.14, y0 + 0.05), (0.0, y0 + 0.06)], BLACK, True, 'metal')
# (the pediment and its little roof)
PU0, PU1, PY, PT = R0 - 0.62, R1 + 0.62, Y['top'] + 0.02, 24.05; pm = (PU0 + PU1) / 2
t.gable(PU0, PU1, RV, PY, PT, WH, 0.62, 0.5, 0.3, field=PINK, blocks=True, roof=TILE)
for x in (PU0, PU1): t.face('pantiles', [(x + (0.02 if x < pm else -0.02), RV + 0.55, PY + 0.45), (pm, RV + 0.55, PT + 0.45), (pm, -5.1, PT + 0.45), (x, RV - 0.1, PY + 0.45)], dim(TILE, 1.02), (-1 if x < pm else 1, 0, 1.7))
c = (pm, RV + 0.02, 21.95); ring = lambda a, r0, r1, o0, o1, col: t.face('plaster', [(c[0] + 1.32 * r0 * math.cos(a[0]), c[1] + o0, c[2] + r0 * math.sin(a[0])), (c[0] + 1.32 * r0 * math.cos(a[1]), c[1] + o0, c[2] + r0 * math.sin(a[1])), (c[0] + 1.32 * r1(a[1]) * math.cos(a[1]), c[1] + o1, c[2] + r1(a[1]) * math.sin(a[1])), (c[0] + 1.32 * r1(a[0]) * math.cos(a[0]), c[1] + o1, c[2] + r1(a[0]) * math.sin(a[0]))], col, (math.cos((a[0] + a[1]) / 2) * (0.5 if o1 < o0 else -0.4), 1, math.sin((a[0] + a[1]) / 2) * (0.5 if o1 < o0 else -0.4)))
shell = lambda a: 0.98 * (1 + 0.1 * abs(math.sin(a * 4.5)) + 0.12 * abs(math.cos(a)) ** 6)
for i in range(36): a = (2 * math.pi * i / 36, 2 * math.pi * (i + 1) / 36); ring(a, 0.46, lambda _: 0.56, 0.05, 0.24, WH); ring(a, 0.56, lambda _: 0.66, 0.24, 0.2, WH); ring(a, 0.66, shell, 0.12 + 0.07 * (i % 2), 0.2, dim(WH, 0.94 + 0.06 * (i % 2))); ring(a, 0.98, lambda x: shell(x) + 0.09, 0.2, 0.02, WH)
t.face('glass', [(c[0] + 1.32 * 0.47 * math.cos(2 * math.pi * i / 20), c[1] + 0.045, c[2] + 0.47 * math.sin(2 * math.pi * i / 20)) for i in range(20)], 0x6a3a44, (0, 1, 0))
for a in (0, math.pi / 3, 2 * math.pi / 3): q.bar('paint', (c[0] - 0.6 * math.cos(a), c[1] + 0.08, c[2] - 0.45 * math.sin(a)), (c[0] + 0.6 * math.cos(a), c[1] + 0.08, c[2] + 0.45 * math.sin(a)), 0.035, 0.035, FR)
t.box('plaster', pm - 0.52, pm + 0.52, RV, RV + 0.26, 22.98, 23.13, WH, '')
for i in range(5): x = pm + (i - 2) * 0.23; a = (i - 2) * 0.16; t.bar('plaster', (x, RV + 0.13, 23.1), (x + a, RV + 0.13, 23.42 - 0.03 * abs(i - 2)), 0.09, 0.1, WH); q.lathe('plaster', x + a, RV + 0.13, [(0.01, 23.36 - 0.03 * abs(i - 2)), (0.07, 23.43 - 0.03 * abs(i - 2)), (0.01, 23.5 - 0.03 * abs(i - 2))], WH, 6)
# (the chimneys)
for x in (11.3, 25.8):
    V = -D / 2; t.box('plaster', x - 1.12, x + 1.12, V - 1.12, V + 1.12, 27.4, 31.2, WH, 'b'); t.mould([(x - 1.12, V + 1.12), (x + 1.12, V + 1.12), (x + 1.12, V - 1.12), (x - 1.12, V - 1.12)], [(0.0, 31.0), (0.08, 31.05), (0.12, 31.4), (0.28, 31.62), (0.3, 31.82), (0.05, 31.95)], WH); t.box('plaster', x - 1.12, x + 1.12, V - 1.12, V + 1.12, 31.4, 31.96, dim(WH, 0.92), 'b')
    t.box('metal', x - 1.16, x + 1.16, V - 1.16, V + 1.16, 27.4, 29.95, 0x7a6a64, 'bt'); t.small().box('metal', x - 0.7, x + 0.7, V - 0.7, V + 0.7, 31.94, 32.05, BLACK, 'b')
# (rain pipes)
for x, v, d in ((0.12, 0, -1), (L - 0.12, 0, 1), (R0 - 0.2, 0, -1), (R1 + 0.2, 0, 1)): t.tube('metal', [(x + (d * 0.55 if v == 0 and x in (0.12, L - 0.12) else 0), 0.72, Y['top'] - 0.05), (x + (d * 0.4 if x in (0.12, L - 0.12) else 0), 0.62, Y['top'] - 0.5), (x, 0.26, Y['ent'] - 0.45), (x, 0.24, Y['up'] + 0.15), (x, 0.44, Y['up'] - 0.25), (x, 0.44, Y['belt'] + 0.1), (x, 0.22, Y['belt'] - 0.25), (x, 0.22, E + 0.25)], 0.065, BLACK, 6); t.box('metal', x + (d * 0.55 if x in (0.12, L - 0.12) else 0) - 0.13, x + (d * 0.55 if x in (0.12, L - 0.12) else 0) + 0.13, 0.62, 0.9, Y['top'] - 0.1, Y['top'] + 0.12, BLACK, '')
# (geraniums under every window of the front)
for i, u in enumerate(AXES):
    v = RV if 3 <= i <= 5 else 0.0
    for j, y in enumerate((Y['s1'], Y['s2'])): t.small().box('wood', u - 0.72, u + 0.72, v + 0.1, v + 0.38, y - 0.4, y - 0.16, 0x6d5148, ''); flowers(t, u, v + 0.32, y - 0.14, 1.9, 0.72, 0.58, 10 * i + j, 95)
    if i != 4: t.box('plaster', u - 0.68, u + 0.68, v + 0.07, v + 0.42, E + 1.0, E + 1.32, WH, ''); flowers(t, u, v + 0.34, E + 1.4, 1.8, 0.66, 0.5, 300 + i, 80)
# (the door's steps, handrails, the carved light over it, flags)
steps(S, k, P(15.2, 1.35), P(21.2, 1.35), 5.0, 5.22, E + 1.12, 0xa88c82, 0.16)
t.box('stone', 15.2, 21.2, RV - 0.4, 1.36, 5.0, E + 1.12, 0xa88c82, 'bn')
for x in (16.15, 20.25):
    a, b = (x, 1.35, E + 1.12), (x, 6.15, 5.4); q.tube('paint', [(x, 0.62, a[2] + 0.95), (x, a[1], a[2] + 0.95), (x, b[1], b[2] + 0.92), (x, b[1] + 0.2, b[2] + 0.75)], 0.03, BLACK, 5)
    for e in (0, 0.25, 0.5, 0.75, 1): y = a[2] + (b[2] - a[2]) * e; q.tube('paint', [(x, a[1] + (b[1] - a[1]) * e, y - 0.1), (x, a[1] + (b[1] - a[1]) * e, y + 0.94)], 0.022, BLACK, 5)


def flag(u, v, y, side, bands, h=1.35, l=2.1):
    """A flag on a pole that leans out over the door, hanging in folds."""
    a, b = (u, v, y), (u + side * 0.75, v + 1.35, y + 1.65); t.tube('paint', [a, b], 0.03, WH, 5); q.lathe('paint', b[0], b[1], [(0.02, b[2]), (0.06, b[2] + 0.06), (0.01, b[2] + 0.14)], 0xd9b25a, 6); s = 0.0
    C = lambda e, g: (a[0] + (b[0] - a[0]) * (0.98 - 0.62 * e) + 0.09 * math.sin(e * 9 + g * 2) * g, a[1] + (b[1] - a[1]) * (0.98 - 0.62 * e) + 0.1 * math.cos(e * 8 + g * 3) * g, a[2] + (b[2] - a[2]) * (0.98 - 0.62 * e) - l * g * (1 - 0.28 * e))
    for w, col in bands:
        for i in range(5):
            for m in range(2): e0, e1, g0, g1 = s + w * m / 2, s + w * (m + 1) / 2, i / 5, (i + 1) / 5; t.face('sheet', [C(e0, g0), C(e1, g0), C(e1, g1), C(e0, g1)], dim(col, 0.93 + 0.08 * ((i + m) % 2)), (0.2 * side, 1, 0.1))
        s += w


flag(15.75, RV + 0.1, E + 3.6, -1, ((0.34, 0x5f8fc9), (0.33, 0x34333d), (0.33, WH))); flag(20.65, RV + 0.1, E + 3.6, 1, ((0.5, WH), (0.5, 0xc64f57)))
# (the clock tower in near-black sheet)
TV = -D / 2 + 0.2; T = t.turn((18.2, TV), 0); DK, DK2 = 0x474652, 0x565564


def octo(w, c, y0, y1, col, w1=None, part='metal'):
    """A storey of the tower: a square 2w wide with its corners cut by c."""
    w1 = w1 or w; A = lambda w: [(-w + c * w, w), (w - c * w, w), (w, w - c * w), (w, -w + c * w), (w - c * w, -w), (-w + c * w, -w), (-w, -w + c * w), (-w, w - c * w)]
    for i in range(8): a, b, d, e = A(w)[i], A(w)[(i + 1) % 8], A(w1)[(i + 1) % 8], A(w1)[i]; m = (a[0] + b[0], a[1] + b[1]); T.face(part, [(*a, y0), (*b, y0), (*d, y1), (*e, y1)], dim(col, 1.0 if i % 2 == 0 else 1.12), (*m, (w - w1) * 2 / max(0.05, y1 - y0)))


octo(1.95, 0.42, 27.0, 32.5, DK); [octo(a, 0.42, y, z, DK2, b) for a, b, y, z in ((1.97, 2.2, 32.4, 32.62), (2.2, 2.2, 32.62, 32.8), (2.2, 1.8, 32.8, 32.98))]; octo(2.08, 0.42, 27.0, 29.95, DK2)
for i in range(8):                                                                       # (raised seams up its sides)
    w = 1.95; c = 0.42; V = [(-w + c * w, w), (w - c * w, w), (w, w - c * w), (w, -w + c * w), (w - c * w, -w), (-w + c * w, -w), (-w, -w + c * w), (-w, w - c * w)][i]; T.bar('metal', (*V, 27.5), (*V, 32.4), 0.09, 0.09, dim(DK2, 1.08))
for g in range(4):                                                                       # (its four white dials)
    C = T.turn((0, 0), 90 * g); K = C.small(); y = 31.12; o = 1.98; n = 24; p = lambda r, a, o_=0.0: (r * math.sin(a), o + o_, y + r * math.cos(a))
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; C.face('plaster', [p(0, 0, 0.05), p(0.9, a, 0.05), p(0.9, b, 0.05)], 0xf7f3ee, (0, 1, 0)); C.face('metal', [p(0.9, a, 0.05), p(0.9, b, 0.05), p(0.99, b, 0.1), p(0.99, a, 0.1)], DK2, (0, 1, 0)); C.face('metal', [p(0.99, a, 0.1), p(0.99, b, 0.1), p(1.04, b, -0.02), p(1.04, a, -0.02)], DK2, (math.sin(a), 0.2, math.cos(a)))
    for i in range(60):
        a = 2 * math.pi * i / 60; r0, w = (0.6, 0.032) if i % 15 == 0 else (0.66, 0.024) if i % 5 == 0 else (0.82, 0.007); u_ = (math.cos(a) * w, -math.sin(a) * w); a0, a1 = p(r0, a, 0.065), p(0.85, a, 0.065); (C if i % 5 == 0 else K).face('paint', [(a0[0] - u_[0], a0[1], a0[2] - u_[1]), (a0[0] + u_[0], a0[1], a0[2] + u_[1]), (a1[0] + u_[0], a1[1], a1[2] + u_[1]), (a1[0] - u_[0], a1[1], a1[2] - u_[1])], BLACK, (0, 1, 0))
    for a, r, w in ((math.radians(312), 0.48, 0.045), (math.radians(145), 0.76, 0.03)): u_ = (math.cos(a) * w, -math.sin(a) * w); a0, a1 = p(-0.14, a, 0.08), p(r, a, 0.08); C.face('paint', [(a0[0] - u_[0], a0[1], a0[2] - u_[1]), (a0[0] + u_[0], a0[1], a0[2] + u_[1]), (a1[0] + u_[0] * 0.3, a1[1], a1[2] + u_[1] * 0.3), (a1[0] - u_[0] * 0.3, a1[1], a1[2] - u_[1] * 0.3)], BLACK, (0, 1, 0))
# (the belfry: eight posts under round arches, the carillon's bells inside)
from fronts import arc  # noqa: E402
w = 1.75; c = 0.42; VV = [(-w + c * w, w), (w - c * w, w), (w, w - c * w), (w, -w + c * w), (w - c * w, -w), (-w + c * w, -w), (-w, -w + c * w), (-w, w - c * w)]; BY0, BY1 = 32.95, 35.95
for i in range(8):
    a, b = VV[i], VV[(i + 1) % 8]; l = math.dist(a, b); mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; n_ = math.hypot(mx, mz); o = (mx / n_, mz / n_); g = 0.2 if i % 2 == 0 else 0.17; Q = lambda s, y, e=0.0: (a[0] + (b[0] - a[0]) * s / l - o[0] * e, a[1] + (b[1] - a[1]) * s / l - o[1] * e, y); ow = l - 2 * g; top = 35.3
    for s0, s1 in ((0, g), (l - g, l)): T.face('metal', [Q(s0, BY0), Q(s1, BY0), Q(s1, BY1), Q(s0, BY1)], DK2, (*o, 0))
    T.face('metal', [Q(0, BY0), Q(l, BY0), Q(l, BY0 + 0.55), Q(0, BY0 + 0.55)], DK, (*o, 0)); T.face('metal', [Q(0, BY0 + 0.55, 0), Q(l, BY0 + 0.55, 0), Q(l, BY0 + 0.55, 0.2), Q(0, BY0 + 0.55, 0.2)], DK2, (0, 0, 1))
    A = arc(ow, ow / 2, 'round')
    for (x0, h0), (x1, h1) in zip(A, A[1:]):
        x0, x1 = x0 + l / 2, x1 + l / 2; h0, h1 = top - ow / 2 + h0, top - ow / 2 + h1; T.face('metal', [Q(x0, h0), Q(x1, h1), Q(x1, BY1), Q(x0, BY1)], DK2, (*o, 0)); T.face('metal', [Q(x0, h0), Q(x1, h1), Q(x1, h1, 0.2), Q(x0, h0, 0.2)], DK, (0, 0, -1))
    for s in (g, l - g): d = 1 if s == g else -1; T.face('metal', [Q(s, BY0 + 0.5), Q(s, top - ow / 2), Q(s, top - ow / 2, 0.2), Q(s, BY0 + 0.5, 0.2)], DK, ((b[0] - a[0]) * d, (b[1] - a[1]) * d, 0))
T.box('wood', -1.5, 1.5, -1.5, 1.5, BY0 - 0.1, BY0 + 0.35, 0x4d4a52, 'b')
for j, y in enumerate((35.1, 34.35)):
    for i in range(8): a = 2 * math.pi * (i + 0.5 * j) / 8; r = 1.12 - 0.12 * j; h = 0.4 + 0.12 * j; T.small().lathe('paint', r * math.cos(a), r * math.sin(a), [(h * 0.5, y - h), (h * 0.36, y - h * 0.7), (h * 0.28, y - h * 0.25), (0.02, y)], 0xe9e4d6, 8)
T.small().lathe('paint', 0, 0, [(0.62, 33.6), (0.5, 33.9), (0.36, 34.5), (0.05, 34.75)], 0xd8d1bd, 10)
[octo(a, 0.42, y, z, DK2, b) for a, b, y, z in ((1.75, 1.86, 35.9, 36.05), (1.86, 2.3, 36.05, 36.32), (2.3, 2.3, 36.32, 36.5), (2.3, 1.85, 36.5, 36.62))]
for a, b, y, z in ((1.85, 1.72, 36.6, 37.05), (1.72, 1.42, 37.05, 37.6), (1.42, 1.02, 37.6, 38.1), (1.02, 0.7, 38.1, 38.5), (0.7, 0.62, 38.5, 39.1)): octo(a, 0.42, y, z, DK, b)
octo(0.78, 0.42, 39.1, 39.25, DK2); octo(0.5, 0.42, 39.25, 40.15, 0xc9c4bb, part='paint')
for i in range(8): a = math.radians(45 * i + 22.5); T.small().bar('metal', (0.55 * math.cos(a), 0.55 * math.sin(a), 39.25), (0.55 * math.cos(a), 0.55 * math.sin(a), 40.15), 0.1, 0.1, DK)
octo(0.72, 0.42, 40.12, 40.3, DK2); T.lathe('metal', 0, 0, [(0.62, 40.3), (0.74, 40.55), (0.72, 40.85), (0.5, 41.2), (0.24, 41.5), (0.12, 41.9), (0.06, 42.6), (0.045, 43.1)], DK, 10); T.lathe('paint', 0, 0, [(0.02, 42.7), (0.16, 42.86), (0.02, 43.02)], 0xd9b25a, 8)
T.bar('paint', (0, 0, 43.0), (0, 0, 44.1), 0.035, 0.035, BLACK); T.face('sheet', [(-0.1, 0, 43.45), (0.75, 0, 43.4), (0.62, 0, 43.6), (0.78, 0, 43.82), (-0.1, 0, 43.78)], 0xd9b25a, (0, 1, 0)); T.box('paint', -0.4, -0.1, -0.02, 0.02, 43.58, 43.64, 0xd9b25a, '')

# ---------------------------------------------------------------- the Kissing Students in their fountain
fu, fv = 17.0, 18.3; R = t.turn((fu, fv), 0); r_ = R.small(); RG, RUB = 0xa98a80, 0x857a76; YP = 5.12; n = 40; ring_ = lambda r, i, m=n: (r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m))
R.lathe('setts', 0, 0, [(5.45, YP), (3.5, YP + 0.02)], 0xb3a59d, n, False)
for rr, h, dr in ((5.95, YP, 0.5), (6.45, YP - 0.17, 0.5)):                               # (two rounds of red granite, cut in blocks)
    for i in range(n):
        a, b = ring_(rr, i), ring_(rr, i + 1); c_, d = ring_(rr - dr - 0.02, i), ring_(rr - dr - 0.02, i + 1); m = ring_(1, i + 0.5); col = dim(RG, 0.94 + 0.12 * ((i * 7) % 5) / 4); R.face('granite', [(*c_, h), (*d, h), (*b, h), (*a, h)], col, (0, 0, 1)); R.face('granite', [(*a, h - 0.75), (*b, h - 0.75), (*b, h), (*a, h)], dim(col, 0.9), (*m, 0))
S.slab([P(fu + 6.45 * math.cos(2 * math.pi * i / 20), fv + 6.45 * math.sin(2 * math.pi * i / 20)) for i in range(20)], YP - 0.17, YP - 0.17); S.slab([P(fu + 5.95 * math.cos(2 * math.pi * i / 20), fv + 5.95 * math.sin(2 * math.pi * i / 20)) for i in range(20)], YP, YP)
R.lathe('rubble', 0, 0, [(3.42, YP - 0.1), (3.4, YP + 0.52)], RUB, 32, False)
for i in range(32): a, b = ring_(3.62, i, 32), ring_(3.62, i + 1, 32); c_, d = ring_(2.95, i, 32), ring_(2.95, i + 1, 32); m = ring_(1, i + 0.5, 32); col = dim(RG, 0.9 + 0.12 * ((i * 5) % 7) / 6); R.face('granite', [(*c_, YP + 0.68), (*d, YP + 0.68), (*b, YP + 0.66), (*a, YP + 0.66)], col, (0, 0, 1)); R.face('granite', [(*a, YP + 0.5), (*b, YP + 0.5), (*b, YP + 0.66), (*a, YP + 0.66)], dim(col, 0.88), (*m, 0)); R.face('granite', [(*c_, YP + 0.3), (*d, YP + 0.3), (*d, YP + 0.68), (*c_, YP + 0.68)], dim(col, 0.8), (-m[0], -m[1], 0)); R.face('granite', [(*a, YP + 0.5), (*b, YP + 0.5), (*ring_(3.4, i + 1, 32), YP + 0.5), (*ring_(3.4, i, 32), YP + 0.5)], dim(col, 0.7), (0, 0, -1))
R.lathe('glass', 0, 0, [(2.96, YP + 0.5), (1.5, YP + 0.5), (0.0, YP + 0.5)], 0x7fb0bc, 28); WAT = 0xf1f8fb
R.lathe('granite', 0, 0, [(0.95, YP + 0.3), (0.9, YP + 0.62), (0.55, YP + 0.8), (0.42, YP + 1.2), (0.44, YP + 1.72), (0.52, YP + 1.8), (0.0, YP + 1.82)], RUB, 10)
for i in range(6):                                                                       # (granite half balls on the rim, each with its arc of water)
    a = 2 * math.pi * (i + 0.5) / 6; x, z = 3.28 * math.cos(a), 3.28 * math.sin(a); R.dome(x, z, YP + 0.66, 0.24, 0.26, 0x8d8683, 12, 4, 'granite'); e = lambda s: ((3.2 - 2.3 * s) * math.cos(a), (3.2 - 2.3 * s) * math.sin(a), YP + 0.82 + 1.5 * s - 1.85 * s * s)
    r_.tube('milk', [e(j / 7) for j in range(8)], 0.032, WAT, 5); r_.lathe('milk', *e(1.0)[:2], [(0.26, YP + 0.51), (0.12, YP + 0.62), (0.0, YP + 0.72)], WAT, 7)


def strand(T, p, w, n=5):
    """Water: a round thread along points, as thick at each as `w` says."""
    for (a, ra), (b, rb) in zip(zip(p, w), zip(p[1:], w[1:])):
        for i in range(n):
            c0, s0, c1, s1 = (g(2 * math.pi * (i + e) / n) for e in (0, 1) for g in (math.cos, math.sin)); T.face('milk', [(a[0] + ra * c0, a[1] + ra * s0, a[2]), (a[0] + ra * c1, a[1] + ra * s1, a[2]), (b[0] + rb * c1, b[1] + rb * s1, b[2]), (b[0] + rb * c0, b[1] + rb * s0, b[2])], WAT, (c0 + c1, s0 + s1, 0.2))


rnd = random.Random(4); R.lathe('milk', 0, 0, [(1.12, YP + 0.505), (0.95, YP + 0.55), (0.75, YP + 0.62), (0.6, YP + 0.64)], WAT, 14, False)
for i in range(11):                                                                      # (the foaming jets round the pedestal: strands that part as they rise, drops beside them)
    a = 2 * math.pi * i / 11 + 0.2; x, z = 0.78 * math.cos(a), 0.78 * math.sin(a); h = 0.85 + 0.85 * rnd.random()
    for j in range(4):
        b, e, g = rnd.uniform(0, 6.3), rnd.uniform(0.03, 0.13), h * (1 if j == 0 else rnd.uniform(0.45, 0.9)); p = [(x + e * m * math.cos(b), z + e * m * math.sin(b), YP + 0.52 + g * (1.5 * m - 0.5 * m * m)) for m in (0, 0.35, 0.7, 1.0)]
        strand(R if j == 0 else r_, p, (0.1, 0.08, 0.055, 0.008))
    for j in range(7): d, e, g = rnd.uniform(0.02, 0.2), rnd.uniform(0, 6.3), rnd.uniform(0.25, 1.05) * h; c_ = (x + d * math.cos(e), z + d * math.sin(e), YP + 0.55 + g); o = rnd.uniform(0.012, 0.03); r_.face('sheet', [(c_[0] - o, c_[1], c_[2]), (c_[0], c_[1] + o, c_[2] - o), (c_[0] + o, c_[1], c_[2]), (c_[0], c_[1] - o, c_[2] + o * 1.6)], WAT, (0, 0, 1))
BR = 0x7b8b82; y = YP + 1.8; G = Field((-0.62, -0.6, y - 0.03), (0.62, 0.6, y + 2.02), 0.024)
G.person((0.2, 0.02), y, 1.8, 180, arms=(((0.19, 0.07, 0.9), (0.1, 0.13, 1.04)), ((0.17, 0.13, 0.64), (0.06, 0.23, 0.6))), lean=0.035, nod=0.1, broad=1.06, feet=((0.06, 0.03), (0.055, -0.07)))
G.person((-0.21, -0.01), y, 1.68, 0, robe=0.115, hair=True, folds=8, lean=0.05, nod=-0.14, arms=(((0.15, 0.14, 0.87), (0.05, 0.29, 0.9)), ((0.15, 0.14, 0.85), (0.05, 0.29, 0.86))))
G.cast(R, 'plaster', BR, 3600, 1, 0.4); UY = y + 1.95; cu, cv = -0.02, 0.1; UMB = 0x55646f
R.tube('paint', [(-0.05, 0.22, y + 1.62), (-0.035, 0.18, y + 1.9), (cu, cv, UY + 0.42)], 0.02, 0x53595f, 5)
for i in range(8):                                                                       # (the umbrella, its cloth drawn in between eight ribs)
    a, b = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8; m = (a + b) / 2; Z = lambda r, a, z: (cu + r * math.cos(a), cv + r * math.sin(a), UY + z); o = (math.cos(m), math.sin(m))
    for (r0, z0), (r1, z1) in (((0.0, 0.42), (0.38, 0.32)), ((0.38, 0.32), (0.74, 0.06))): R.face('sheet', [Z(r0, a, z0), Z(r1, a, z1), Z(r1 * (0.93 if r1 > 0.5 else 0.97), m, z1 + 0.02), Z(r0 * 0.97, m, z0)] if r0 else [Z(0, 0, z0), Z(r1, a, z1), Z(r1 * 0.97, m, z1)], UMB, (*o, 1.6)); R.face('sheet', [Z(r0 * 0.97, m, z0), Z(r1 * (0.93 if r1 > 0.5 else 0.97), m, z1 + 0.02), Z(r1, b, z1), Z(r0, b, z0)] if r0 else [Z(0, 0, z0), Z(r1 * 0.97, m, z1), Z(r1, b, z1)], dim(UMB, 1.08), (*o, 1.6))
    r_.tube('paint', [Z(0.0, a, 0.42), Z(0.38, a, 0.315), Z(0.74, a, 0.05)], 0.011, 0x3d4850, 4)
R.lathe('paint', cu, cv, [(0.03, UY + 0.4), (0.012, UY + 0.55)], UMB, 5)
ringw = [P(fu + 3.55 * math.cos(-2 * math.pi * i / 18), fv + 3.55 * math.sin(-2 * math.pi * i / 18)) for i in range(19)]; S.wall(*ringw, top=YP + 1.55, half=0.25, both=True)
S.clear(*[P(fu + 6.6 * math.cos(2 * math.pi * i / 12), fv + 6.6 * math.sin(2 * math.pi * i / 12)) for i in range(12)])

# ---------------------------------------------------------------- what stands on the square
lantern = lambda *a: lantern_(S, t, *a)


def bench(u, v, deg=0.0, l=2.0):
    """Two blocks of granite and a dark seat of boards."""
    x, z = P(u, v); g = M.ground(x, z); T_ = t.turn((u, v), deg)
    for s in (-l * 0.36, l * 0.36): T_.box('granite', s - 0.19, s + 0.19, -0.27, 0.27, g - 0.2, g + 0.36, dim(GRAN, 0.97 + 0.05 * (s > 0)))
    for i in range(4): T_.box('wood', -l / 2, l / 2, -0.27 + 0.14 * i, -0.145 + 0.14 * i, g + 0.36, g + 0.44, dim(0x5f4a45, 0.95 + 0.08 * (i % 2)), '')
    S.post(x, z, 0.55, g + 1.55)


def pole(u, v):
    x, z = P(u, v); g = M.ground(x, z); t.lathe('paint', u, v, [(0.1, g - 0.1), (0.075, g + 3), (0.045, g + 8.0)], WH, 7, False); t.small().lathe('paint', u, v, [(0.02, g + 8.0), (0.08, g + 8.08), (0.01, g + 8.18)], 0xd9b25a, 6); S.post(x, z, 0.12, g + 6)


for u in (4.7, 8.2, 11.6, 25.2, 28.7, 32.2): pole(u, 4.5)
lantern(1.4, 5.3, 5, 1); lantern(35.0, 5.3, 5, 2); lantern(13.4, 5.2, 1, 3); lantern(23.4, 5.2, 1, 4); bench(6.4, 4.7); bench(30.4, 4.7)
SOUTH = [(1413.1, 2877.7), (1422.7, 2871.7), (1432, 2865.7), (1437.2, 2862.4), (1456.5, 2854.5), (1462.5, 2851.8), (1470.5, 2848.2), (1475.2, 2846.1), (1497.5, 2835.8), (1514, 2827), (1526.8, 2820.1)]
NORTH = [(1391.8, 2830.8), (1412, 2827.6), (1423.8, 2825.1), (1431.8, 2822.8), (1445.8, 2818.8), (1458.8, 2815.7), (1485.8, 2807.3), (1499.6, 2801.6), (1523.8, 2791.3)]
TERR = ((1433, 1474), (1478, 1500), (1505, 1522))


def along(line, side, first, every, fn):
    s = first; run = 0.0
    for a, b in zip(line, line[1:]):
        l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n_ = (-d[1] * side, d[0] * side)
        while s <= run + l: fn(a[0] + d[0] * (s - run), a[1] + d[1] * (s - run), n_, math.degrees(math.atan2(d[1], d[0])) + 117.06, round(s)); s += every
        run += l


UV = lambda x, z: (lambda a, b: (a * t.c + b * t.s, -a * t.s + b * t.c))(x - O[0] - t.o[0], z - O[1] - t.o[1])
along(SOUTH, -1, 6, 16, lambda x, z, n_, d, s: lantern(*UV(x + n_[0] * 3.6, z + n_[1] * 3.6), 1, s)); along(SOUTH, -1, 14, 16, lambda x, z, n_, d, s: None if math.dist((x, z), (1425.1, 2870.1)) < 5 else bench(*UV(x + n_[0] * 4.3, z + n_[1] * 4.3), d))
along(NORTH, 1, 6, 16, lambda x, z, n_, d, s: lantern(*UV(x + n_[0] * (1.9 if any(a - 1 < x < b + 1 for a, b in TERR) else 3.6), z + n_[1] * (1.9 if any(a - 1 < x < b + 1 for a, b in TERR) else 3.6)), 1, 50 + s))
for i in (0, 4):                                                                         # (two granite posts at the sides of the mouth of Rüütli; there were five, and no car got through)
    x, z = 1388.8 + 4.8 * i / 4, 2841.0 - 8.6 * i / 4; g = M.ground(x, z); u, v = UV(x, z); t.lathe('granite', u, v, [(0.22, g - 0.1), (0.17, g + 0.72), (0.19, g + 0.78), (0.15, g + 0.92), (0.0, g + 1.0)], GRAN, 9); S.post(x, z, 0.2, g + 1.55)

# ---------------------------------------------------------------- the town's government, Raekoja plats 3: pale yellow, a porch of white columns under a balcony of flowers
A3, B3 = (1437.2, 2862.4), (1413.1, 2877.7); h3 = S.turn(k, A3, math.degrees(math.atan2(B3[1] - A3[1], B3[0] - A3[0])), f); q3 = h3.small(); YEL, BLU = 0xf0d9a4, 0x9aa0b0; S.off(A3, B3, 17.0); LL = math.dist(A3, B3); g3 = 4.75
F = h3.front((0, 0), (LL, 0), 17.05, 4.2, YEL); F.yg = lambda s: g3; X = [1.62 + 3.16 * i for i in range(9)]; Fk = F.kf or F.k; F.zone(3, 6.05, BLU)
for i, s in enumerate(X):
    if i == 4: F.door(s, 1.6, 5.25, 8.65, col=0xa54a4e, leaves=2, light=0.16, frame=0x8c3f43, depth=0.5, case=0.0)
    elif i not in (3, 5): F.win(s, 1.35, 6.95, 9.0, panes=(2, 3), frame=WH, fw=0.08, mull=0.1, trans=0.66, depth=0.16, case=0.08, cc=WH, cp=0.03, sill=WH)
    if i == 4: F.door(s, 1.3, 9.85, 12.6, col=WH, kind='glass', leaves=2, light=0.2, frame=WH, depth=0.16, case=0.1, cc=WH)
    else: F.win(s, 1.35, 10.2, 12.6, panes=(2, 4), frame=WH, fw=0.08, mull=0.1, trans=0.72, depth=0.16, case=0.08, cc=WH, cp=0.03, sill=WH)
    if 3 <= i <= 5: F.hood(s - 1.05, s + 1.05, 13.0, 'tri', WH, 0.26); [F.box('plaster', s + x * 0.86 - 0.07, s + x * 0.86 + 0.07, 0, 0.15, 12.74, 13.02, WH, '') for x in (-1, 1)]
    else:
        F.box('plaster', s - 0.82, s + 0.82, 0, 0.04, 13.0, 13.62, WH, '')
        for e in (-0.48, 0, 0.48): K_ = [F.P(s + e + 0.17 * math.cos(2 * math.pi * j / 9), 0.055, 13.31 + 0.17 * math.sin(2 * math.pi * j / 9)) for j in range(10)]; Fk.tube('plaster', K_, 0.03, WH, 4)
    F.win(s, 1.3, 14.0, 15.6, panes=(2, 2), frame=WH, fw=0.08, mull=0.1, depth=0.16, case=0.08, cc=WH, cp=0.03, sill=WH)
for y in (6.75, 7.3, 7.85, 8.4, 8.95):                                                    # (grooves of the ground floor)
    gaps = sorted((o['s0'] - 0.1, o['s1'] + 0.1) for o in F.o if o['y0'] < y < o['y1']); x = 0.0
    for a, b in gaps + [(LL, LL)]:
        if a - x > 0.1: F.box('plaster', x, a, 0, 0.012, y, y + 0.05, dim(YEL, 0.82), '')
        x = b
F.string(0, LL, 9.35, WH, 0.2, 0.13); F.cornice(0, LL, 16.35, WH, 0.72, 0.5); F.pipe(0.15, g3, 16.4, WH); F.pipe(LL - 0.15, g3, 16.4, WH); F.box('metal', 0, LL, -0.4, 0.52, 17.05, 17.12, 0x6d5a55, ''); F.done(ends='lr')
c0 = X[4]; PW = 3.95; PD = 2.35; Y3 = g3 + 0.5                                            # (the porch)
h3.box('stone', c0 - 2.0, c0 + 2.0, 0, 2.5, g3 - 0.5, Y3, 0xa88c82)
for i in range(2): h3.box('stone', c0 - 2.35, c0 + 2.35, 2.5, 2.5 + 0.36 * (2 - i), g3 - 0.5, g3 + 0.17 * (i + 1), dim(0xa88c82, 0.96 + 0.05 * i))
for x in (-3.55, -2.45, 2.45, 3.55): h3.column(c0 + x, 2.0, g3 - 0.1, 8.75, 0.32, WH, 'doric', 16); S.post(*[a + b for a, b in zip(h3.P(c0 + x, 2.0), O)], 0.36, 8.7)
h3.box('plaster', c0 - PW, c0 + PW, 1.72, 2.28, 8.75, 9.02, WH, ''); h3.box('plaster', c0 - PW, c0 - PW + 0.5, 0, 1.72, 8.75, 9.02, WH, ''); h3.box('plaster', c0 + PW - 0.5, c0 + PW, 0, 1.72, 8.75, 9.02, WH, '')
for i in range(11): x = c0 - PW - 0.1 + (2 * PW + 0.2) * (i + 0.5) / 11; h3.box('plaster', x - 0.11, x + 0.11, 0.1, 2.72, 9.02, 9.26, WH, '')
h3.box('plaster', c0 - PW - 0.35, c0 + PW + 0.35, 0, 2.85, 9.26, 9.44, WH, ''); h3.mould([(c0 - PW - 0.35, 0), (c0 - PW - 0.35, 2.85), (c0 + PW + 0.35, 2.85), (c0 + PW + 0.35, 0)], [(0.0, 9.24), (0.06, 9.3), (0.08, 9.42), (0.0, 9.46)], WH, False)
RL = [(c0 - PW - 0.2, 0.05), (c0 - PW - 0.2, 2.68), (c0 + PW + 0.2, 2.68), (c0 + PW + 0.2, 0.05)]
for a, b in zip(RL, RL[1:]):
    l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); Q = lambda s, y: (a[0] + d[0] * s, a[1] + d[1] * s, y)
    for y in (9.52, 10.36): h3.bar('paint', Q(0, y), Q(l, y), 0.04, 0.04, BLACK)
    for i in range(max(2, round(l / 0.42)) + 1): s = l * i / max(2, round(l / 0.42)); q3.bar('paint', Q(s, 9.45), Q(s, 10.36), 0.022, 0.022, BLACK); (q3.tube('paint', [Q(min(l, s + 0.21 + 0.13 * math.cos(2 * math.pi * j / 7)), 9.95 + 0.15 * math.sin(2 * math.pi * j / 7)) for j in range(8)], 0.012, BLACK, 4) if s < l - 0.3 else None)
    for i in range(max(1, round(l / 1.35))): m = max(1, round(l / 1.35)); s = l * (i + 0.5) / m; p = Q(s, 0); T_ = h3.turn((p[0] + d[1] * -0.12, p[1] + d[0] * 0.12), math.degrees(math.atan2(d[1], d[0]))); flowers(T_, 0, 0, 10.3, l / m * 1.12, 0.55, 0.46, 500 + i, 80, (0xc96a86, 0xd98aa2, 0xb95470, 0xe7a9ba))
save_t, t_q = (t, q), None
t, q = h3, q3; flag(c0 - 0.35, 2.75, 10.1, -1, ((0.34, 0x5f8fc9), (0.33, 0x34333d), (0.33, WH)), 1.35, 1.9); flag(c0 + 0.35, 2.75, 10.1, 1, ((0.5, WH), (0.5, 0xc64f57)), 1.35, 1.9); t, q = save_t
DW, DC = 13.2, 0x6f5145                                                                   # (the long dormer of brown boards, six windows)
h3.box('boards', c0 - DW / 2, c0 + DW / 2, -5.4, -1.5, 17.0, 20.0, DC, 'bt'); h3.face('metal', [(c0 - DW / 2 - 0.4, -1.0, 20.05), (c0 + DW / 2 + 0.4, -1.0, 20.05), (c0 + DW / 2 + 0.4, -6.4, 20.75), (c0 - DW / 2 - 0.4, -6.4, 20.75)], 0x5b4f52, (0, 0.13, 1)); h3.box('wood', c0 - DW / 2 - 0.4, c0 + DW / 2 + 0.4, -1.5, -0.98, 19.86, 20.04, DC, '')
F = h3.front((c0 - DW / 2, -1.48), (c0 + DW / 2, -1.48), 19.95, 17.6, DC, part='boards')
for i in range(6): F.win(DW * (i + 0.5) / 6, 1.55, 18.25, 19.7, panes=(2, 3), frame=WH, fw=0.08, mull=0.1, depth=0.12, case=0.08, cc=0x8a6555, cp=0.04, sill=WH)
F.done(ends='')

if __name__ == '__main__':
    S.house(542, 1386.9, 2860.5, hide=True, r=30)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k]); joined(k, f)
    S.save(dict(main=k, fine=f))
