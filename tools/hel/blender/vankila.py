"""Hämeenlinna's old prison beside Häme Castle (the Prison Museum), its outside (27 Dec 2026; hamelinna.py has Martin's words): a cell house of the 1870s, red brick on a foot of grey
granite, open to drive through; its hall of cells is in_vankila.py, whose doorways stand open at the same places.

What is known: the outline with its two bays, the eaves and ridges are the city's laser survey's; the rest is off photographs: three rows of small barred windows with granite sills under
brick arches, the gables stepped up in the middle between two little crowned towers with a frieze of brick arches, the pairs of tall white windows one over another in the end wall,
the white door in the granite under them, the bay to the castle with its round window, three tall windows and the arched door under a hood of brick, the grey roof, the flag pole.
What is guessed: the north west end, which no photograph shows, is the south east one's twin, and the back of the bay to the south west. The doorways are 3.1 m wide for a car, and the bay's
door stands a metre lower than it does, without its steps.
    /tmp/bv/bin/python tools/hel/blender/vankila.py          (0 0 at (2250.4, 177.9); u to the south east, v to the south west)"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hel  # noqa: E402

hel.city('hml')
from shapely.geometry import Polygon, box as rect  # noqa: E402
from hel import Kit, M, Site, dim  # noqa: E402
from parts import hold  # noqa: E402
from massing import eave, edges, eye, flat, grown, head, opening, slope, wall  # noqa: E402

hold(0.22)
O, DEG = (2250.4, 177.9), 58.8; S = Site('vankila', O, -15.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, DEG, f)
W = lambda u, v: (O[0] + T.P(u, v)[0], O[1] + T.P(u, v)[1]); G = lambda u, v: M.ground(*W(u, v))
BRICK, BRICK2, GRAN, WH, TIN, DARK, GLASS = 0xb0664e, 0xbd7558, 0xa39d97, 0xf1eee6, 0x9aa0a6, 0x2f2d33, 0x55687c
FL, BT, EV, RY = -14.35, -13.1, -1.9, 1.25                                          # (the floor inside, the granite's top, the eaves, the ridge)
ROWS = (-10.3, -7.1, -3.9); HU, V0, V1, BU, BV, CU, CV = 19.8, -6.9, 6.8, 6.5, -11.1, 3.6, 9.0       # (the cells' three rows of windows; the house, the castle's bay, the bay behind)
P = [(-HU, V0), (-BU, V0), (-BU, BV), (BU, BV), (BU, V0), (HU, V0), (HU, V1), (CU, V1), (CU, CV), (-CU, CV), (-CU, V1), (-HU, V1)]


def cell(Q, s, y, lit=None):
    """A cell's window: low, wide, barred, its head a flat arch of brick, its sill a block of granite."""
    Q.win(s, 0.95, y - 0.32, y + 0.34, panes=(4, 2), head='seg', rise=0.1, depth=0.34, frame=WH, fw=0.06, sill=None, case=0.0, lit=lit); Q.box('stone', s - 0.68, s + 0.68, 0, 0.08, y - 0.5, y - 0.32, GRAN, '')
    N = Q.dirs()[0]; Q.quad('brick', [(s - 0.5, 0.03, y + 0.36), (s + 0.5, 0.03, y + 0.36), (s + 0.58, 0.03, y + 0.6), (s - 0.58, 0.03, y + 0.6)], BRICK2, N)
def tall(Q, s, w, y0, y1, lit=None, hd=None, panes=(2, 4), hood=True):
    Q.win(s, w, y0, y1, panes=panes, head=hd, rise=0.26 if hd else 0, depth=0.26, frame=WH, fw=0.07, sill=None, case=0.0, lit=lit); Q.box('stone', s - w / 2 - 0.14, s + w / 2 + 0.14, 0, 0.12, y0 - 0.2, y0, GRAN, '')
    if hd and hood:
        r = w / 2 + 0.22; A = [(s - r * math.cos(math.pi * i / 8), y1 - 0.24 + 0.5 * math.sin(math.pi * i / 8)) for i in range(9)]
        for (a, ya), (b, yb) in zip(A, A[1:]): Q.quad('brick', [(a, 0.1, ya), (b, 0.1, yb), (b, 0.1, yb + 0.17), (a, 0.1, ya + 0.17)], BRICK2, Q.dirs()[0]); Q.quad('brick', [(a, 0, ya), (b, 0, yb), (b, 0.1, yb), (a, 0.1, ya)], dim(BRICK, 0.8), (0, 0, -1)); Q.quad('brick', [(a, 0, ya + 0.17), (b, 0, yb + 0.17), (b, 0.1, yb + 0.17), (a, 0.1, ya + 0.17)], BRICK2, (0, 0, 1))
def low(Q, s, y, w=0.8, h=0.75):
    """A window of the cellar in the granite: what one sees of it is glass behind bars, a hand's breadth before the wall it is laid on."""
    Q.box('glass', s - w / 2, s + w / 2, 0.14, 0.155, y, y + h, GLASS, 'b'); k_ = Q.k; Q.k = f
    for i in range(5): x = s - w / 2 + w * i / 4; Q.box('metal', x - 0.025, x + 0.025, 0.155, 0.2, y, y + h, WH, '')
    Q.k = k_; Q.box('stone', s - w / 2 - 0.1, s + w / 2 + 0.1, 0.14, 0.2, y - 0.14, y, GRAN, ''); Q.box('stone', s - w / 2 - 0.1, s + w / 2 + 0.1, 0.14, 0.18, y + h, y + h + 0.2, dim(GRAN, 1.05), '')


# ---------------------------------------------------------------- the walls: brick over granite, each side's own windows
DOORS = {}
for i, (a, b) in enumerate(edges(P)):
    Q = wall(T, a, b, EV, G, BRICK, 'brick', 60 + i, foot=0.95, deep=0.9, lit=0.1); L = Q.L; at = lambda u, v: abs(u - a[0]) + abs(v - a[1]); gate = None
    ew, ns = abs(a[1] - b[1]) < 0.01, abs(a[0] - b[0]) < 0.01; y = a[1] if ew else None; x = a[0] if ns else None
    if y == V0:                                                                       # (to the castle, beside the bay: five cells a storey; next to it on the north west two larger ones on the top)
        for j in range(5):
            u = math.copysign(7.85 + 2.6 * j, a[0]); s = at(u, V0)
            for r, c in enumerate(ROWS):
                if r == 2 and j < 2 and u < 0: tall(Q, s, 0.95, c - 0.85, c + 0.75, True, 'seg', (2, 3))
                else: cell(Q, s, c, (j * 3 + r * 2 + i) % 5 == 0)
        [low(Q, at(math.copysign(u, a[0]), V0), BT - 1.05) for u in ((9.6, 12.8, 16.0) if a[0] > 0 else ())]
    elif y == V1:                                                                     # (the back: six a storey)
        for j in range(6): [cell(Q, at(math.copysign(5.1 + 2.6 * j, a[0]), V1), c, (j * 2 + r * 3 + i) % 6 == 0) for r, c in enumerate(ROWS)]
    elif y == CV: [tall(Q, L / 2 + e * 1.6, 1.0, c - 1.0, c + 0.9, (r + e) % 2 == 0, 'seg', (2, 3)) for r, c in enumerate(ROWS) for e in (-1, 1)]
    elif y == BV:                                                                     # (the castle's bay: the arched door between two windows, three pairs, three tall ones)
        gate = L / 2
        for e in (-1, 1): tall(Q, gate + e * 4.1, 1.1, -11.9, -9.85, e > 0, 'seg'); low(Q, gate + e * 4.1, BT - 0.95, 0.7, 0.6)
        for e in (-1, 0, 1): [tall(Q, gate + e * 4.1 + d * 0.48, 0.66, -8.4, -6.55, e == 0, None, (1, 3)) for d in (-1, 1)]; tall(Q, gate + e * 4.1, 1.15, -5.6, -3.2, e != 0, 'seg')
        Q.cut(gate, 3.1, FL - 0.02, FL + 3.15, 'seg', 0.75, 0.75, BRICK2, floor=False); Q.box('brick', 0, L, 0, 0.07, -9.35, -9.15, BRICK2, '')
    elif x in (HU, -HU):                                                              # (the ends: pairs of tall windows over the door)
        gate = at(x, 0.0)
        for y0, y1, h_, l_ in ((-11.15, -9.9, None, True), (-9.35, -6.75, None, True), (-6.15, -3.7, 'seg', True)): [tall(Q, gate + e * 0.68, 0.98, y0, y1, l_, h_, (2, 4 if y1 - y0 > 2 else 2), False) for e in (-1, 1)]
        A = [(gate - 1.62 * math.cos(math.pi * j / 10), -3.95 + 1.05 * math.sin(math.pi * j / 10)) for j in range(11)]
        for (p, yp), (q, yq) in zip(A, A[1:]): Q.quad('brick', [(p, 0.09, yp), (q, 0.09, yq), (q, 0.09, yq + 0.26), (p, 0.09, yp + 0.26)], BRICK2, Q.dirs()[0]); Q.quad('brick', [(p, 0, yp), (q, 0, yq), (q, 0.09, yq), (p, 0.09, yp)], dim(BRICK, 0.8), (0, 0, -1))
        for e in (-1, 1): Q.box('brick', gate + e * 1.75 - 0.13, gate + e * 1.75 + 0.13, 0, 0.09, -11.5, -3.95, BRICK2, 'b')
        Q.cut(gate, 3.1, FL - 0.02, FL + 2.75, None, 0, 0.75, GRAN, floor=False); Q.box('stone', gate - 2.0, gate + 2.0, 0, 0.16, FL + 2.75, FL + 3.05, GRAN, '')
        [low(Q, gate + e * u, BT - 1.0, 0.75, 0.7) for e in (-1, 1) for u in (3.2, 5.3)]
        Q.k = f; Q.box('metal', gate + 1.05, gate + 1.35, 0, 0.12, -3.05, -2.75, WH, ''); Q.k = k      # (its clock)
    lo = min(Q.yg(0), Q.yg(L)) - 0.8
    for s0, s1 in ((0, gate - 1.55), (gate + 1.55, L)) if gate else ((0, L),): Q.box('ashlar', s0, s1, 0, 0.14, lo, BT, GRAN, 'b' if gate else 'blr')
    if gate: Q.box('ashlar', gate - 1.55, gate + 1.55, 0, 0.1, lo, FL - 0.03, GRAN, 'blr')
    if gate: [Q.box('ashlar', gate + min(e * 1.55, e * 2.0), gate + max(e * 1.55, e * 2.0), 0, 0.16, BT, FL + 2.75 if y != BV else FL + 2.3, GRAN, 'b') for e in (-1, 1)]
    Q.done(ends='', cap=False)

# ---------------------------------------------------------------- the brick courses under the eaves, all the way round
OUT = [p for p in P][::-1]
T.mould(OUT, [(0, EV - 0.95), (0.07, EV - 0.93), (0.07, EV - 0.82), (0, EV - 0.8)], BRICK2, part='brick'); T.blocks(OUT, EV - 0.5, 0.26, 0.18, 0.2, 0.13, BRICK2, part='brick'); T.mould(OUT, [(0, EV - 0.26), (0.16, EV - 0.24), (0.16, EV - 0.13), (0.28, EV - 0.07), (0.32, EV), (0, EV + 0.03)], BRICK2, part='brick')


def tower(t, u, v, y0, y1, w=0.72):
    """One of the little towers: brick, corbelled out of the wall, crowned."""
    h = w / 2; t.box('brick', u - h, u + h, v - h, v + h, y0, y1 - 0.62, BRICK, ''); t.box('brick', u - h - 0.06, u + h + 0.06, v - h - 0.06, v + h + 0.06, y0 + 0.25, y0 + 0.42, BRICK2, ''); t.box('brick', u - h - 0.08, u + h + 0.08, v - h - 0.08, v + h + 0.08, y1 - 0.78, y1 - 0.62, BRICK2, ''); t.box('brick', u - h - 0.13, u + h + 0.13, v - h - 0.13, v + h + 0.13, y1 - 0.62, y1 - 0.26, BRICK, ''); q = h + 0.13
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            if x or z: t.box('brick', u + x * (q - 0.13) - 0.13, u + x * (q - 0.13) + 0.13, v + z * (q - 0.13) - 0.13, v + z * (q - 0.13) + 0.13, y1 - 0.26, y1, BRICK2)
def gablet(t, w, round_win, corners=False):
    """A gable over the eaves, looking to +v: raking courses, the raised middle with its frieze of small arches, its two towers. w: half the wall's width."""
    rake = lambda u: EV + 0.12 + (RY + 0.2 - EV) * (1 - abs(u) / (w + 0.3)); m, top = 2.05, 1.5
    z = Polygon([(-w - 0.3, EV), (w + 0.3, EV), (0, rake(0))]).difference(rect(-m, EV - 1, m, 9)); flat(t, 'brick', z, 0.06, BRICK); flat(t, 'brick', z, -0.42, BRICK, out=-1)
    mid = rect(-m, EV - 0.95, m, top); holes = eye(0, EV + 0.55, 0.5, 18) if round_win else None; wins = [] if round_win else [rect(x - 0.23, EV - 0.62, x + 0.23, EV + 0.5) for x in (-0.68, 0, 0.68)]
    arches = [head(-1.44 + 0.576 * i, 0.36, EV + 1.72 if round_win else EV + 1.25, EV + 2.15 if round_win else EV + 1.7, n=8) for i in range(6)]
    g = mid
    for h in ([holes] if round_win else wins) + arches: g = g.difference(h)
    flat(t, 'brick', g, 0.2, BRICK2, size=2.6)
    for h in arches: opening(t, h, 0.2, 0.1, dim(BRICK, 0.9), part='brick'); flat(t, 'brick', h, 0.1, dim(BRICK, 0.85))
    for h in ([holes] if round_win else wins): opening(t, h, 0.2, 0.22, BRICK, part='brick', pane=GLASS, lit=not round_win, bars=(3, 3) if round_win else (2, 3), lead=WH, thick=0.05)
    if round_win:
        for r0, r1 in ((0.5, 0.72),): ring = eye(0, EV + 0.55, r1, 18).difference(eye(0, EV + 0.55, r0, 18)); flat(t, 'brick', ring, 0.27, BRICK)
    for e in (-1, 1): t.face('brick', [(e * m, 0.2, EV - 0.95), (e * m, -0.42, EV - 0.95), (e * m, -0.42, top), (e * m, 0.2, top)], BRICK, (e, 0, 0)); t.bar('brick', (e * (w + 0.32), 0.1, rake(w + 0.3) - 0.12), (e * m, 0.1, rake(m) - 0.12), 0.3, 0.26, BRICK2); t.bar('plaster', (e * (w + 0.34), -0.16, rake(w + 0.3) + 0.06), (e * m, -0.16, rake(m) + 0.06), 0.72, 0.08, TIN); tower(t, e * 1.78, 0.02, EV - 1.35, 2.35 if round_win else 2.2)
    t.face('brick', [(-m, -0.42, EV), (m, -0.42, EV), (m, -0.42, top), (-m, -0.42, top)], BRICK, (0, -1, 0)); t.box('brick', -m - 0.05, m + 0.05, -0.46, 0.3, top, top + 0.14, BRICK2, ''); t.box('plaster', -m - 0.1, m + 0.1, -0.5, 0.34, top + 0.14, top + 0.2, TIN, '')
    t.face('brick', [(-m, 0, EV - 0.95), (m, 0, EV - 0.95), (m, 0.2, EV - 0.95), (-m, 0.2, EV - 0.95)], dim(BRICK, 0.8), (0, 0, -1))
    if corners: [tower(t, e * (w - 0.14), -0.12, EV - 0.95, EV + 1.85, 0.8) for e in (-1, 1)]
for deg, at, w, r in ((-90, (HU, -0.05), 6.85, False), (90, (-HU, -0.05), 6.85, False), (180, (0, BV), BU, True)): gablet(T.turn(at, deg), w, r, r)

# ---------------------------------------------------------------- the roofs of grey sheet, the bay behind, chimneys, vents, the flag pole
e0, e1, o = V0 - 0.42, V1 + 0.42, HU - 0.35; R = -0.05
for a, b, c, d in (((-o, e0), (o, e0), (-o, R), (o, R)), ((-o, e1), (o, e1), (-o, R), (o, R))): slope(T, a, b, c, d, EV + 0.06, RY, TIN, rows=3, seams=0.62)
x = BU + 0.42
for e in (-1, 1): slope(T, (e * x, BV + 0.35), (e * x, e0), (0, BV + 0.35), (0, R), EV + 0.06, RY, TIN, rows=3, seams=0.62)
T.face('plaster', [(-CU - 0.35, CV + 0.38, EV + 0.06), (CU + 0.35, CV + 0.38, EV + 0.06), (CU + 0.35, 4.3, EV + 1.35), (-CU - 0.35, 4.3, EV + 1.35)], TIN, (0, 0.26, 1))
for e in (-1, 1): T.face('plaster', [(e * (CU + 0.35), CV + 0.38, EV + 0.06), (e * (CU + 0.35), 4.3, EV + 1.35), (e * (CU + 0.35), e1, EV + 0.06)], dim(TIN, 0.9), (e, 0, 0))
for a, b in (((-o, e0), (-x, e0)), ((x, e0), (o, e0)), ((-o, e1), (-CU - 0.35, e1)), ((CU + 0.35, e1), (o, e1)), ((-CU - 0.35, CV + 0.38), (CU + 0.35, CV + 0.38)), ((-x, BV + 0.35), (-x, e0)), ((x, BV + 0.35), (x, e0))): eave(T, [a, b], EV + 0.08, dim(TIN, 0.75), 0.18, 0.14, closed=False)
T.bar('plaster', (-o, R, RY + 0.02), (o, R, RY + 0.02), 0.22, 0.1, dim(TIN, 0.9)); T.bar('plaster', (0, BV + 0.4, RY + 0.02), (0, R, RY + 0.02), 0.22, 0.1, dim(TIN, 0.9))
T.box('brick', -0.85, 0.85, 3.6, 5.2, -0.6, 3.3, BRICK); T.box('brick', -0.95, 0.95, 3.5, 5.3, 2.3, 2.5, BRICK2, ''); T.box('brick', -1.0, 1.0, 3.45, 5.35, 3.3, 3.6, BRICK2, ''); T.box('plaster', -0.9, 0.9, 3.55, 5.25, 3.6, 3.75, DARK, '')
for u, v, h in ((-3.4, -4.9, 1.7), (11.6, 1.6, 1.0), (-11.0, 1.6, 1.0)): y = RY - abs(v - R) * 0.46; T.box('plaster', u - 0.5, u + 0.5, v - 0.5, v + 0.5, y - 0.3, y + h, DARK); T.box('plaster', u - 0.62, u + 0.62, v - 0.62, v + 0.62, y + h, y + h + 0.12, dim(DARK, 1.2), '')
for u, v in ((HU + 0.1, V0 + 0.2), (HU + 0.1, V1 - 0.2), (-HU - 0.1, V0 + 0.2), (-HU - 0.1, V1 - 0.2), (BU + 0.12, V0 - 0.14), (-BU - 0.12, V0 - 0.14), (CU + 0.12, V1 + 0.14), (-CU - 0.12, V1 + 0.14)): T.small().tube('metal', [(u, v, G(u, v) + 0.1), (u, v, EV - 0.4)], 0.07, DARK, 6)
T.lathe('plaster', HU - 0.35, 0, [(0.09, 1.2), (0.05, 7.2), (0.1, 7.25), (0.0, 7.4)], WH, 8)

# ---------------------------------------------------------------- the castle's door: its hood of brick on two corbels, a lamp; the board beside it; the slab under each way in
t = T.turn((0, BV), 180); big, less = head(0, 4.3, FL + 2.35, FL + 2.75, 1.25, 14), head(0, 3.5, FL + 2.35, FL + 2.6, 0.95, 14); ring = big.difference(less.union(rect(-1.75, 0, 1.75, FL + 2.36)))
flat(t, 'brick', ring, 0.6, BRICK2); opening(t, less, 0.6, 0.6, dim(BRICK, 0.9), part='brick', foot=False); K = list(big.exterior.coords)[:-1]
for a, b in zip(K, K[1:] + K[:1]):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if min(a[1], b[1]) > FL + 2.4 or a[0] == b[0]: t.face('brick' if a[0] == b[0] else 'plaster', [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0.64, b[1]), (a[0], 0.64, a[1])], BRICK if a[0] == b[0] else dim(TIN, 0.9), (m[0], 0, m[1] - FL - 1.5))
for e in (-1, 1): t.box('brick', e * 1.95 - 0.2, e * 1.95 + 0.2, 0, 0.55, FL + 2.1, FL + 2.36, BRICK2, ''); t.box('brick', e * 1.95 - 0.17, e * 1.95 + 0.17, 0, 0.32, FL + 1.8, FL + 2.1, BRICK, '')
B = t.small(); B.box('paint', 2.35, 3.25, 0.16, 0.22, FL + 0.75, FL + 2.0, DARK, ''); hold(0.6); B.box('paint', 2.42, 3.18, 0.22, 0.225, FL + 1.55, FL + 1.93, 0xd9a03a, ''); hold(0.22)
for j in range(4): B.box('paint', 2.45, 2.45 + (0.68, 0.6, 0.66, 0.42)[j], 0.22, 0.226, FL + 1.4 - 0.13 * j, FL + 1.44 - 0.13 * j, 0xd8d4cc, '')
for q, (deg, at) in enumerate(((180, (0, BV)), (-90, (HU, 0)), (90, (-HU, 0)))): t = T.turn(at, deg); t.face('slabs', [(-1.55, -0.8, FL + 0.005), (1.55, -0.8, FL + 0.005), (1.55, 0.2, FL + 0.005), (-1.55, 0.2, FL + 0.005)], GRAN, (0, 0, 1))
for at, deg in (((HU, 0), -90), ((-HU, 0), 90)):                                      # (a lamp in a cage beside each end's door)
    t = T.turn(at, deg)
    for e in (-1, 1): t.small().bar('metal', (e * 2.35, 0.05, -11.2), (e * 2.35, 0.5, -11.2), 0.05, 0.05, DARK); t.lathe('lamp', e * 2.35, 0.5, [(0.0, -11.62), (0.12, -11.56), (0.15, -11.4), (0.1, -11.25), (0.0, -11.23)], 0xffe2b0, 8)

# ---------------------------------------------------------------- what a car meets, what goes
S.house(-1502, *O, hide=True, r=26, reach=26); S.free(*W(0, -1.05), DEG, HU + 0.7, 10.8)
for way in ([(HU, 1.55), (HU, V1), (CU, V1), (CU, CV), (-CU, CV), (-CU, V1), (-HU, V1), (-HU, 1.55)], [(-HU, -1.55), (-HU, V0), (-BU, V0), (-BU, BV), (-1.55, BV)], [(1.55, BV), (BU, BV), (BU, V0), (HU, V0), (HU, -1.55)]): S.wall(*[W(*p) for p in way], top=EV)
S.clear(*[W(*p) for p in grown(P, 0.8)]); S.clear(*[W(u, v) for u, v in ((HU, -3.5), (HU + 14, -4.5), (HU + 14, 4.5), (HU, 3.5))]); S.clear(*[W(u, v) for u, v in ((-HU, 3), (-HU - 9, 3.5), (-HU - 9, -3.5), (-HU, -3))]); S.clear(*[W(u, v) for u, v in ((-3, BV), (-4, BV - 11), (4, BV - 11), (3, BV))])
k.shade(2.0, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
