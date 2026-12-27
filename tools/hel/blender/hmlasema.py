"""Hämeenlinna's railway station (Bruno Granholm, 1921), its outside (27 Dec 2026; hamelinna.py has Martin's words). Its hall is in_hmlasema.py, whose two doorways stand open at
the same places: straight through from the forecourt to the platform.

What is known: the outline with the hall's bay, the two pavilions at its south end and the low wing, the ridges and the chimneys are the city's laser survey's; the rest is off photographs:
red brick on a granite foot, a cornice of brick teeth, orange tiles on a roof that breaks half way up, rows of white dormers under curved heads, the bell shaped gable to both sides with
the half round window in three parts, the clock to the forecourt and a small round hole to the platform, round headed white windows in groups to the street and square ones to the
platform, the red canopies on white brackets, the granite steps, the pavilion's own door with its diamond windows.
What is guessed: how the low wing's windows stand. The two doors at each end of the hall are one doorway here, 3.2 m wide for a car, with a slope where the steps are.
    /tmp/bv/bin/python tools/hel/blender/hmlasema.py          (u along the tracks to the south-east, v to the forecourt, 0 0 at (3265.0, 276.0))"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hel  # noqa: E402

hel.city('hml')
from shapely.geometry import Polygon, box  # noqa: E402
from hel import Kit, M, Site, dim, steps  # noqa: E402
from parts import hold  # noqa: E402
from massing import chimney, eave, edges, flat, grown, mix, slope, wall  # noqa: E402

hold(0.2)                                       # (red brick: the evening there has little red in it, a pastel's came out grey)
O = (3265.0, 276.0); DEG = 45.2; S = Site('hmlasema', O, -16.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, DEG, f)
BRICK, BRICK2, TILE, RED, WH, GRAN, STEP, DARK, OAK = 0xc0583a, 0xcb6a48, 0xd06a3c, 0x9c3a30, 0xf2ece0, 0xa39a90, 0xaba197, 0x2f2d33, 0x5c3a2a
FL, EV, BR, RID, MID = -15.6, -10.5, -7.0, -5.0, 2.9                                 # (the hall's floor and the platform, the eaves, where the roof breaks, its ridge, the hall's middle)
W = lambda u, v: (O[0] + T.P(u, v)[0], O[1] + T.P(u, v)[1]); G = lambda u, v: M.ground(*W(u, v)); GLOW = 0xb5936a
FOOT = lambda Q: Q.box('stone', 0, Q.L, 0, 0.1, min(Q.yg(0), Q.yg(Q.L)) - 0.7, FL + 0.32, GRAN, 'b')


def side(a, b, seed, top=EV, lit=0.3): Q = wall(T, a, b, top, G, BRICK, 'brick', seed, foot=0.95, deep=0.8, lit=lit); FOOT(Q); return Q
def round_win(Q, s, w=1.3, y0=FL + 1.3, y1=FL + 3.95, lit=None):
    """A white window with a round head, a fan of brick over it."""
    Q.win(s, w, y0, y1, panes=(3, 5), head='round', rise=w * 0.42, depth=0.22, frame=WH, sill=None, case=0.0, lit=lit); Q.box('plaster', s - w / 2 - 0.1, s + w / 2 + 0.1, 0, 0.12, y0 - 0.14, y0, RED, '')
    r, y = w / 2, y1 - w * 0.42; C = [(math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)) for i in range(9)]; N = Q.dirs()[0]
    for (c0, d0), (c1, d1) in zip(C, C[1:]): Q.quad('brick', [(s + c0 * r, 0.03, y + d0 * w * 0.42), (s + c1 * r, 0.03, y + d1 * w * 0.42), (s + c1 * (r + 0.36), 0.03, y + d1 * (w * 0.42 + 0.36)), (s + c0 * (r + 0.36), 0.03, y + d0 * (w * 0.42 + 0.36))], BRICK2, N)
def square_win(Q, s, w=1.15, y0=FL + 1.0, y1=FL + 2.95): Q.win(s, w, y0, y1, panes=(3, 4), head='seg', rise=0.12, depth=0.2, frame=WH, sill=RED, case=0.0, lit=None)
def door(Q, s, w, y0, y1, col=OAK, head=None): Q.cut(s, w, y0, y1, head, 0.3 if head else 0, 0.3, dim(BRICK, 0.9)); N = Q.dirs()[0]; Q.quad('boards', [(s - w / 2, -0.29, y0), (s + w / 2, -0.29, y0), (s + w / 2, -0.29, y1), (s - w / 2, -0.29, y1)], col, N); Q.box('metal', s - 0.02, s + 0.02, -0.29, -0.26, y0, y1, DARK, '')
def diamond(Q, s, y, r=0.42):
    N = Q.dirs()[0]; P = [(-r * 0.7, 0), (0, -r), (r * 0.7, 0), (0, r)]; Q.quad('paint', [(s + x * 1.3, 0.03, y + z * 1.3) for x, z in P], WH, N); Q.quad('glass', [(s + x, 0.045, y + z) for x, z in P], 0x4a5262, N)
def canopy(t, u0, u1, v, y, deep, every=1.9, hips=(1, 1), clear=None):
    """A sheet roof on white brackets along a wall (it looks to +v of t); clear: where a doorway is, none hangs before it."""
    h = 0.62; a, b = u0 + (0.7 if hips[0] else 0), u1 - (0.7 if hips[1] else 0); slope(t, (u0, v + deep), (u1, v + deep), (a, v + 0.02), (b, v + 0.02), y, y + h, RED, rows=1, seams=0.6, long=2.4)
    t.face('boards', [(u0, v + 0.02, y - 0.03), (u1, v + 0.02, y - 0.03), (u1, v + deep, y - 0.03), (u0, v + deep, y - 0.03)], dim(WH, 0.92), (0, 0, -1)); t.box('plaster', u0 - 0.03, u1 + 0.03, v + deep - 0.05, v + deep + 0.05, y - 0.16, y + 0.04, RED, '')
    for u, e, on in ((u0, -1, hips[0]), (u1, 1, hips[1])):
        t.box('plaster', u - 0.04, u + 0.04, v, v + deep, y - 0.16, y + 0.03, RED, '')
        t.face('plaster', [(u, v + deep, y), (u, v + 0.02, y), (u - e * (0.7 if on else 0.0), v + 0.02, y + h)], RED, (e, 0, 0.6))
    n = max(1, round((u1 - u0 - 0.6) / every)); q = t.small()
    for i in range(n + 1):
        u = u0 + 0.3 + (u1 - u0 - 0.6) * i / n; low = not (clear and abs(u - clear) < 1.75)
        q.box('boards', u - 0.05, u + 0.05, v, v + deep - 0.1, y - 0.14, y - 0.03, WH, '')
        if low: q.box('boards', u - 0.05, u + 0.05, v, v + 0.1, y - 1.15, y - 0.1, WH, ''); q.tube('boards', [(u, v + 0.06, y - 1.05), (u, v + 0.5, y - 0.75), (u, v + 0.95, y - 0.42), (u, v + 1.35, y - 0.12)], 0.05, WH, 5)
def dormer(t, u, v, w=1.45, y0=-10.32, y1=-8.35, lit=False):
    """One of the white dormers: it stands on the cornice, a curved red head over it (t looks to +v there; v: its face)."""
    up = 0.36; back = lambda y: v - 0.15 - 1.4 * (min(y, BR) - EV) / (BR - EV); Q = t.front((u - w / 2, v), (u + w / 2, v), y1, y0, WH, part='plaster', proud=0.0, yg=lambda s: y0, foot=1.0, seed=round(u * 7), lit=0.0)
    Q.win(w / 2, w - 0.28, y0 + 0.16, y1 - 0.1, panes=(4, 3), depth=0.08, frame=WH, sill=None, case=0.0, lit=lit); Q.done(ends='', cap=False)
    C = [(-w / 2 - 0.16 + (w + 0.32) * i / 8, y1 + up * math.sin(math.pi * i / 8) ** 0.8) for i in range(9)]
    for e in (-1, 1): t.face('plaster', [(u + e * w / 2, v, y0), (u + e * w / 2, back(y0), y0), (u + e * w / 2, back(y1), y1), (u + e * w / 2, v, y1)], RED, (e, 0, 0))
    for (a, ya), (b, yb) in zip(C, C[1:]):
        m = (a + b) / 2; t.face('plaster', [(u + a, v + 0.2, ya + 0.06), (u + b, v + 0.2, yb + 0.06), (u + b, back(yb) - 0.25, yb + 0.06), (u + a, back(ya) - 0.25, ya + 0.06)], dim(RED, 1.08), (m, 0, 1)); t.face('plaster', [(u + a, v + 0.2, ya - 0.1), (u + b, v + 0.2, yb - 0.1), (u + b, v + 0.2, yb + 0.06), (u + a, v + 0.2, ya + 0.06)], RED, (0, 1, 0))
        t.face('plaster', [(u + a, v + 0.02, y1 - 0.1), (u + b, v + 0.02, y1 - 0.1), (u + b, v + 0.02, yb - 0.05), (u + a, v + 0.02, ya - 0.05)], dim(RED, 0.9), (0, 1, 0)); t.face('plaster', [(u + a, v + 0.2, ya - 0.1), (u + b, v + 0.2, yb - 0.1), (u + b, v, yb - 0.1), (u + a, v, ya - 0.1)], dim(RED, 0.8), (0, 0, -1))


# ---------------------------------------------------------------- the forecourt's side: five round headed windows, the hall's bay, two and three more
Q = side((-19.1, 3.2), (-2.6, 3.2), 1); [round_win(Q, u + 19.1, lit=i in (1, 3)) for i, u in enumerate((-16.4, -14.6, -11.2, -7.5, -5.7))]; Q.done(ends='', cap=False)
Q = side((8.4, 3.2), (20.8, 3.2), 2); [round_win(Q, u - 8.4, lit=i in (0, 1, 4)) for i, u in enumerate((10.5, 12.3, 15.2, 17.0, 18.8))]; Q.done(ends='', cap=False)
for u in (-13.0, -9.2, 11.4, 17.0): T.box('metal', u - 0.42, u + 0.42, 3.28, 3.33, FL - 0.42, FL + 0.08, DARK, ''); T.box('stone', u - 0.55, u + 0.55, 3.2, 3.36, FL + 0.08, FL + 0.2, GRAN, '')
for u, e in ((-2.6, 1), (8.4, -1)):                                                     # (the bay's own sides, a round hole in each)
    Q = side(*(((-2.6, 3.2), (-2.6, 5.9)) if e > 0 else ((8.4, 5.9), (8.4, 3.2))), 5 + e); N = Q.dirs()[0]; C = [(0.45 * math.cos(math.pi * i / 8), 0.45 * math.sin(math.pi * i / 8)) for i in range(16)]
    for (x0, y0), (x1, y1) in zip(C, C[1:] + C[:1]): Q.quad('glass', [(1.35, 0.03, FL + 3.0), (1.35 + x0, 0.03, FL + 3.0 + y0), (1.35 + x1, 0.03, FL + 3.0 + y1)], 0x4a4a52, N); Q.quad('brick', [(1.35 + x0, 0.05, FL + 3.0 + y0), (1.35 + x1, 0.05, FL + 3.0 + y1), (1.35 + x1 * 1.55, 0.05, FL + 3.0 + y1 * 1.55), (1.35 + x0 * 1.55, 0.05, FL + 3.0 + y0 * 1.55)], BRICK2, N)
    Q.done(ends='', cap=False)

# ---------------------------------------------------------------- the two gables: brick up to the bell's outline, the half round window, the doorway
BELL = [(5.35, EV), (5.35, -10.25), (4.95, -9.85), (4.5, -9.2), (4.22, -8.4), (4.02, -7.7), (3.72, -7.1), (3.3, -6.75), (3.0, -6.68), (3.0, -6.35), (2.75, -5.65), (2.3, -5.0), (1.65, -4.5), (0.85, -4.18), (0, -4.08)]
RIM = [*BELL, *[(-u, y) for u, y in BELL[-2::-1]]]; HW, SILL, RISE, DW, DH = 2.75, FL + 3.55, 2.85, 3.2, 2.95
half = lambda r, h, y0=SILL: Polygon([(r * math.cos(math.pi * i / 24), y0 + h * math.sin(math.pi * i / 24)) for i in range(25)])
for g, v, clock in ((0, 5.9, True), (180, -10.75, False)):
    t = T.turn((MID, 0), g); v = abs(v); lo = min(G(MID + e, (v + 0.6) * (1 if clock else -1)) for e in (-4, 0, 4)) - 0.8; wide = 5.5
    A = Polygon([(-wide, lo), (wide, lo), (wide, EV), *RIM, (-wide, EV)]).buffer(0); hole = half(HW, RISE); dr = box(-DW / 2, FL - 0.02, DW / 2, FL + DH)
    flat(t, 'brick', A.difference(hole).difference(dr), v, BRICK); t.box('stone', -wide, -DW / 2, v, v + 0.1, lo, FL + 0.32, GRAN, 'b'); t.box('stone', DW / 2, wide, v, v + 0.1, lo, FL + 0.32, GRAN, 'b')
    if not clock: [t.face('brick', [(e * wide, v, lo), (e * wide, v - 0.3, lo), (e * wide, v - 0.3, EV + 0.2), (e * wide, v, EV + 0.2)], BRICK, (e, 0, 0)) for e in (-1, 1)]
    back = Polygon([(-5.3, EV), *[p for p in RIM if p[1] > EV][::-1], (5.3, EV)]).buffer(0); flat(t, 'brick', back, v - 0.5, dim(BRICK, 0.9), -1)
    for (a, ya), (b, yb) in zip(RIM, RIM[1:]):                                              # (its red coping, a step out over the brick)
        n = (ya - yb, b - a); n = (n[0], n[1]) if n[1] * 1.0 + n[0] * (a + b) * 0.1 > 0 else (-n[0], -n[1]); L = math.hypot(*n) or 1; o = (n[0] / L * 0.1, n[1] / L * 0.1)
        t.face('plaster', [(a + o[0], v + 0.14, ya + o[1]), (b + o[0], v + 0.14, yb + o[1]), (b + o[0], v - 0.6, yb + o[1]), (a + o[0], v - 0.6, ya + o[1])], RED, (n[0], 0, n[1])); t.face('plaster', [(a - o[0] * 1.4, v + 0.14, ya - o[1] * 1.4), (b - o[0] * 1.4, v + 0.14, yb - o[1] * 1.4), (b + o[0], v + 0.14, yb + o[1]), (a + o[0], v + 0.14, ya + o[1])], dim(RED, 1.1), (0, 1, 0))
        t.face('plaster', [(a - o[0] * 1.4, v + 0.14, ya - o[1] * 1.4), (b - o[0] * 1.4, v + 0.14, yb - o[1] * 1.4), (b - o[0] * 1.4, v, yb - o[1] * 1.4), (a - o[0] * 1.4, v, ya - o[1] * 1.4)], dim(RED, 0.8), (-n[0], 0, -n[1]))
    for e in (-1, 1):                                                                       # (the scrolls at the bell's feet: a round boss)
        C = [(0.34 * math.cos(math.pi * i / 6), 0.34 * math.sin(math.pi * i / 6)) for i in range(12)]; c = (e * 4.92, -9.62)
        for (x0, y0), (x1, y1) in zip(C, C[1:] + C[:1]): t.face('plaster', [(c[0], v + 0.16, c[1]), (c[0] + x0, v + 0.12, c[1] + y0), (c[0] + x1, v + 0.12, c[1] + y1)], BRICK2, (0, 1, 0))
    # the window in three parts, and the arch of brick on end round it
    for x0, x1 in ((-HW, -1.18), (-0.92, 0.92), (1.18, HW)):
        p = hole.intersection(box(x0, SILL, x1, SILL + 4)); glass = p.buffer(-0.07); flat(t, 'plaster', p.difference(glass), v - 0.1, WH, size=9); flat(t, 'glass', glass, v - 0.16, GLOW, size=1.4, lit=True); u = t.small(); a0, b0, a1, b1 = glass.bounds; n = max(2, round((a1 - a0) / 0.44))
        for i in range(1, n):
            x = a0 + (a1 - a0) * i / n; c = glass.intersection(box(x - 0.02, SILL, x + 0.02, SILL + 4)).bounds; u.box('plaster', x - 0.02, x + 0.02, v - 0.16, v - 0.11, c[1], c[3], WH, 'tb') if c else None
        for j in range(1, 6):
            y = SILL + 0.07 + 0.46 * j; c = glass.intersection(box(-4, y - 0.02, 4, y + 0.02)).bounds; u.box('plaster', c[0], c[2], v - 0.16, v - 0.11, y - 0.02, y + 0.02, WH, 'lr') if c else None
    for x in (-1.05, 1.05): c = SILL + RISE * math.sqrt(1 - (x / HW) ** 2); t.box('brick', x - 0.13, x + 0.13, v - 0.16, v - 0.02, SILL, c, BRICK2, 'tb')
    E = [(math.cos(math.pi * i / 24), math.sin(math.pi * i / 24)) for i in range(25)]
    for (c0, s0), (c1, s1) in zip(E, E[1:]):
        t.face('brick', [(c0 * HW, v, SILL + s0 * RISE), (c1 * HW, v, SILL + s1 * RISE), (c1 * HW, v - 0.18, SILL + s1 * RISE), (c0 * HW, v - 0.18, SILL + s0 * RISE)], dim(BRICK, 0.85), (-c0 - c1, 0, -s0 - s1)); t.face('brick', [(c0 * HW, v + 0.04, SILL + s0 * RISE), (c1 * HW, v + 0.04, SILL + s1 * RISE), (c1 * (HW + 0.42), v + 0.04, SILL + s1 * (RISE + 0.42)), (c0 * (HW + 0.42), v + 0.04, SILL + s0 * (RISE + 0.42))], BRICK2, (0, 1, 0))
    t.box('plaster', -HW - 0.12, HW + 0.12, v - 0.16, v + 0.14, SILL - 0.12, SILL, RED, '')
    # the doorway through the wall
    for e in (-1, 1): t.face('brick', [(e * DW / 2, v, FL), (e * DW / 2, v - 0.5, FL), (e * DW / 2, v - 0.5, FL + DH), (e * DW / 2, v, FL + DH)], dim(BRICK, 0.85), (-e, 0, 0)); t.box('boards', e * DW / 2 - 0.06, e * DW / 2 + 0.06, v - 0.32, v - 0.18, FL, FL + DH, 0x3f6a48, '')
    t.face('brick', [(-DW / 2, v, FL + DH), (DW / 2, v, FL + DH), (DW / 2, v - 0.5, FL + DH), (-DW / 2, v - 0.5, FL + DH)], dim(BRICK, 0.8), (0, 0, -1)); t.box('boards', -DW / 2, DW / 2, v - 0.32, v - 0.18, FL + DH - 0.12, FL + DH, 0x3f6a48, 't')
    n = 28; r = 0.62 if clock else 0.36; yc = -6.35; C = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    for (x0, y0), (x1, y1) in zip(C, C[1:] + C[:1]):
        t.face('paint' if clock else 'glass', [(0, v + 0.05, yc), (x0 * r, v + 0.05, yc + y0 * r), (x1 * r, v + 0.05, yc + y1 * r)], 0xf6f2e8 if clock else 0x33333a, (0, 1, 0), clock); t.face('plaster' if clock else 'brick', [(x0 * r, v + 0.08, yc + y0 * r), (x1 * r, v + 0.08, yc + y1 * r), (x1 * (r + 0.16), v + 0.08, yc + y1 * (r + 0.16)), (x0 * (r + 0.16), v + 0.08, yc + y0 * (r + 0.16))], dim(RED, 1.05) if clock else BRICK2, (0, 1, 0))
    if clock:
        u = t.small()
        for i in range(12): a = math.pi * i / 6; u.bar('paint', (0.47 * math.sin(a), v + 0.06, yc + 0.47 * math.cos(a)), (0.56 * math.sin(a), v + 0.06, yc + 0.56 * math.cos(a)), 0.045, 0.02, DARK)
        for a, l in ((math.radians(-62), 0.32), (math.radians(84), 0.47)): t.bar('paint', (0, v + 0.075, yc), (l * math.sin(a), v + 0.075, yc + l * math.cos(a)), 0.055, 0.02, DARK)
    Q = t.front((-5.5, v), (5.5, v), FL + 4, FL, BRICK, proud=0.0, yg=lambda s: FL); Q.o = []; q = Q.k; Q.k = f
    Q.sign(5.5 - (0.6 if clock else 0), FL + 3.72, 'Rautatieasema' if clock else 'Hämeenlinna', 0.46, 0xf6f0e4, 0.05, 'lamp', 0.75, lit=True)

# ---------------------------------------------------------------- the platform's side
Q = side((20.8, -10.6), (8.4, -10.6), 11); door(Q, 20.8 - 19.4, 1.3, FL, FL + 2.55); [square_win(Q, 20.8 - u) for u in (16.8, 14.0, 12.3, 10.6)]; Q.done(ends='', cap=False)
Q = side((-2.6, -10.6), (-19.1, -10.6), 12); [square_win(Q, -2.6 - u) for u in (-4.6, -6.3, -8.0)]; door(Q, -2.6 + 10.6, 1.2, FL, FL + 2.55); [round_win(Q, -2.6 - u, 1.45, FL + 1.0, FL + 3.8, lit=True) for u in (-13.4, -15.2, -17.0)]; Q.done(ends='', cap=False)
t = T.turn(deg=180); canopy(t, -20.7, 11.9, 10.77, FL + 3.12, 2.6, 2.2, clear=-MID)
t = T.turn(deg=0); canopy(t, MID - 4.3, MID + 4.3, 5.92, FL + 3.0, 2.3, 2.0, clear=MID)
for u in (11.4, 15.4, -5.4): q = T.small(); [q.box('boards', u - 0.95, u + 0.95, -11.55 + 0.12 * i, -11.47 + 0.12 * i, FL + 0.44, FL + 0.48, RED, '') for i in range(4)]; [q.box('boards', u - 0.95, u + 0.95, -11.1 + 0.03 * i, -11.06 + 0.03 * i, FL + 0.56 + 0.14 * i, FL + 0.65 + 0.14 * i, RED, '') for i in range(3)]; [q.box('metal', u + e * 0.8 - 0.03, u + e * 0.8 + 0.03, -11.5, -11.05, FL, FL + 0.46, DARK, '') for e in (-1, 1)]

# ---------------------------------------------------------------- the pavilions at the south end, that end's wall, the link and the low wing
def pavilion(P, seed, street):
    for i, (a, b) in enumerate(zip(P, P[1:])):
        Q = side(a, b, seed + i); m = Q.L / 2
        if street and i == 2:                                                     # (its own door on steps of granite, a diamond over it, a small canopy)
            door(Q, m, 1.35, FL - 0.1, FL + 2.3); diamond(Q, m - 0.42, FL + 3.55, 0.36); diamond(Q, m + 0.42, FL + 3.55, 0.36); Q.box('plaster', m - 0.95, m + 0.95, 0, 0.03, FL + 3.1, FL + 3.22, WH, '')
            for j in range(4): Q.box('stone', 0.05, Q.L - 0.05, 0, 1.3 - 0.3 * j, FL - 1.0 + 0.225 * j, FL - 0.775 + 0.225 * j, STEP, 'b')
        elif Q.L > 1.4 and i in (1, 3): diamond(Q, m, FL + 2.0) if street else round_win(Q, m, 1.0, lit=False)
        elif not street and i == 2: round_win(Q, m, 1.35, lit=True); Q.box('plaster', m - 1.3, m + 1.3, 0.02, 0.05, FL + 4.25, FL + 4.7, WH, ''); q = Q.k; Q.k = f; Q.sign(m, FL + 4.35, 'HÄMEENLINNA', 0.26, DARK, 0.03, 'paint', 0.05); Q.k = q
        Q.done(ends='', cap=False)
PV = [[(20.8, 3.2), (20.8, 4.4), (21.9, 5.5), (24.7, 5.5), (25.8, 4.4), (25.8, 3.2)], [(25.8, -10.6), (25.8, -11.9), (24.7, -13.0), (21.9, -13.0), (20.8, -11.9), (20.8, -10.6)]]
pavilion(PV[0], 20, True); pavilion(PV[1], 30, False); canopy(T.turn(), 21.75, 24.85, 5.52, FL + 2.55, 1.35, 1.2)
Q = side((25.8, 3.2), (25.8, -10.6), 40); round_win(Q, 1.7, lit=False); round_win(Q, 12.2, lit=False); [Q.win(s, 1.25, EV + 0.35 - 3.3, EV - 0.75, panes=(3, 3), depth=0.18, frame=WH, sill=RED, case=0.0) for s in ()]; Q.done(ends='', cap=False)
LOWEV, LOWR = -11.1, -8.3
for a, b, s, wins in (((25.8, -0.3), (28.8, -0.3), 50, ()), ((28.8, 0.7), (59.1, 0.7), 51, (3, 6, 10, 13, 17, 20, 24, 27)), ((59.1, 0.7), (59.1, -8.3), 52, (2.6, 6.4)), ((59.1, -8.3), (28.8, -8.3), 53, (3, 6, 10, 13, 17, 20, 24, 27)), ((28.8, -7.2), (25.8, -7.2), 54, ()), ((28.8, -0.3), (28.8, 0.7), 55, ()), ((28.8, -8.3), (28.8, -7.2), 56, ())):
    Q = side(a, b, s, LOWEV, 0.15)
    for w in wins:
        if s == 51 and w in (13, 17): door(Q, w + 0.6 * (1 if w < 15 else -1), 2.3, FL - 0.35, FL + 2.3, 0x6a3328)
        else: round_win(Q, w, 1.15, FL + 1.1, FL + 3.4)
    Q.done(ends='', cap=False)
P = [(28.4, 1.1), (59.5, 1.1), (59.5, -8.7), (28.4, -8.7)]; R = ((33.3, -3.8), (54.6, -3.8))
for a, b, r0, r1 in ((P[0], P[1], R[0], R[1]), (P[1], P[2], R[1], R[1]), (P[2], P[3], R[1], R[0]), (P[3], P[0], R[0], R[0])): slope(T, a, b, r0, r1, LOWEV, LOWR, TILE, 'pantiles')
eave(T, P, LOWEV + 0.05, RED); T.bar('pantiles', (*R[0], LOWR + 0.03), (*R[1], LOWR + 0.03), 0.3, 0.16, dim(TILE, 0.9)); slope(T, (25.4, 0.05), (29.4, 0.05), (25.4, -3.7), (29.4, -3.7), LOWEV + 0.3, LOWEV + 1.2, TILE, 'pantiles'); slope(T, (29.4, -7.5), (25.4, -7.5), (29.4, -3.7), (25.4, -3.7), LOWEV + 0.3, LOWEV + 1.2, TILE, 'pantiles'); chimney(T, 40.0, -3.0, LOWR - 0.9, LOWR + 1.1, 0.8, BRICK, RED)

# ---------------------------------------------------------------- the north end: the porch over its steps
Q = side((-19.1, -10.6), (-19.1, 3.2), 60); [round_win(Q, s, 1.2, lit=False) for s in (1.4,)]; Q.done(ends='', cap=False)
P = [(-19.1, 0.4), (-21.7, 0.4), (-21.7, -7.8), (-19.1, -7.8)]
for i, (a, b) in enumerate((((-21.7, 0.4), (-19.1, 0.4)), ((-21.7, -7.8), (-21.7, 0.4)), ((-19.1, -7.8), (-21.7, -7.8)))):
    Q = side(a, b, 62 + i, LOWEV + 0.2)
    if i == 1: [round_win(Q, s, 1.15, lit=False) for s in (1.5, 6.7)]; door(Q, 4.1, 1.5, FL - 0.1, FL + 2.7, head='round')
    Q.done(ends='', cap=False)
E = [(-22.05, 0.75), (-19.0, 0.75), (-19.0, -8.15), (-22.05, -8.15)]; slope(T, E[3], E[0], (-19.05, -7.0), (-19.05, -0.4), LOWEV + 0.2, EV + 0.35, TILE, 'pantiles'); slope(T, E[0], E[1], (-19.05, -0.4), (-19.05, -0.4), LOWEV + 0.2, EV + 0.35, TILE, 'pantiles'); slope(T, E[2], E[3], (-19.05, -7.0), (-19.05, -7.0), LOWEV + 0.2, EV + 0.35, TILE, 'pantiles'); eave(T, [E[1], E[0], E[3], E[2]], LOWEV + 0.26, RED, closed=False)

# ---------------------------------------------------------------- the cornice of brick teeth round all of it but the gables
for path in ([(8.32, 5.9), (8.4, 5.9), (8.4, 3.2), *PV[0], *PV[1], (8.25, -10.6)], [(-2.45, -10.6), (-19.1, -10.6), (-19.1, 3.2), (-2.6, 3.2), (-2.6, 5.9), (-2.52, 5.9)]):
    T.blocks(path, EV - 0.62, 0.3, 0.17, 0.2, 0.14, BRICK2, closed=False, part='brick'); T.mould(path, [(0, EV - 0.86), (0.07, EV - 0.84), (0.07, EV - 0.74), (0, EV - 0.72)], BRICK2, closed=False, part='brick'); T.mould(path, [(0, EV - 0.34), (0.17, EV - 0.32), (0.17, EV - 0.2), (0.36, EV - 0.1), (0.4, EV + 0.02), (0, EV + 0.05)], RED, closed=False)

# ---------------------------------------------------------------- the roof that breaks half way up, round the house; the cross roof behind the gables; the pavilions' hoods; dormers, chimneys
E0 = [(-19.5, 3.6), (26.2, 3.6), (26.2, -11.0), (-19.5, -11.0)]; E1 = [(-18.1, 2.2), (24.8, 2.2), (24.8, -9.6), (-18.1, -9.6)]; R = ((-12.2, -3.7), (18.9, -3.7)); RR = [(R[0], R[1]), (R[1], R[1]), (R[1], R[0]), (R[0], R[0])]
for i in range(4): j = (i + 1) % 4; slope(T, E0[i], E0[j], E1[i], E1[j], EV, BR, TILE, 'pantiles'); slope(T, E1[i], E1[j], *RR[i], BR, RID, dim(TILE, 1.02), 'pantiles')
T.bar('pantiles', (*R[0], RID + 0.03), (*R[1], RID + 0.03), 0.3, 0.16, dim(TILE, 0.88))
for i in range(4): T.bar('pantiles', (*E1[i], BR + 0.02), (*RR[i][0], RID + 0.02), 0.26, 0.14, dim(TILE, 0.88)); T.bar('pantiles', (*E0[i], EV + 0.02), (*E1[i], BR + 0.02), 0.26, 0.14, dim(TILE, 0.88))
for e in (-1, 1): p = lambda d, v: (MID + e * d, v); a, b = (5.4, -10.2), (5.4, 5.45); L = lambda d: ((p(d, 5.45), p(d, -10.3)) if e > 0 else (p(d, -10.3), p(d, 5.45))); slope(T, *L(5.1), *L(3.55), EV, -7.4, TILE, 'pantiles'); slope(T, *L(3.55), *L(0), -7.4, RID + 0.25, dim(TILE, 1.02), 'pantiles')
T.bar('pantiles', (MID, 5.4, RID + 0.28), (MID, -10.2, RID + 0.28), 0.3, 0.16, dim(TILE, 0.88))
for q, tip in ((PV[0], (23.3, 0.6)), (PV[1], (23.3, -8.0))):
    o = 1 if q is PV[0] else -1; P0 = [(20.8, 1.2 if o > 0 else -8.6), *[p for p in q[1:5]], (25.8, 1.2 if o > 0 else -8.6)] if o > 0 else [(25.8, -8.6), *q[1:5], (20.8, -8.6)]; c = (23.3, sum(p[1] for p in P0[1:5]) / 4 - o * 1.5)
    P1 = [(c[0] + (p[0] - c[0]) * 1.13, c[1] + (p[1] - c[1]) * 1.13) for p in P0]; P2 = [(c[0] + (p[0] - c[0]) * 0.62, c[1] + (p[1] - c[1]) * 0.62) for p in P0]
    for i in range(5): slope(T, P1[i], P1[i + 1], P2[i], P2[i + 1], EV, -7.6, TILE, 'pantiles'); slope(T, P2[i], P2[i + 1], tip, tip, -7.6, -6.3, dim(TILE, 1.02), 'pantiles', rows=1)
for u in (-15.6, -12.4, -9.2, -6.0, 11.4, 14.5, 17.6): dormer(T.turn(), u, 3.38, lit=u in (-12.4, 14.5))
for u in (-16.2, -13.0, -9.8, -6.6, 11.2, 14.4, 17.6): dormer(T.turn(deg=180), -u, 10.78, lit=u in (-6.6, 11.2))
for u, v, h, w, d in ((-11.6, -3.2, -3.85, 0.75, 1.6), (3.3, -8.0, -3.6, 0.9, 0.9), (10.4, -3.2, -3.6, 1.2, 0.8), (18.3, -3.2, -3.8, 1.5, 0.75), (14.2, -5.4, -4.3, 0.6, 0.6)): chimney(T, u, v, -6.4, h, w, BRICK, RED, d)
for u, v in ((8.62, 3.36), (20.6, 3.36), (-2.82, 3.36), (-19.0, 3.36)): T.small().tube('metal', [(u, v, FL - 0.4), (u, v, EV - 0.4)], 0.055, RED, 6)
T.tube('metal', [(23.3, -3.7, -6.0), (23.3, -3.7, -0.5)], 0.045, WH, 6)

# ---------------------------------------------------------------- the granite steps before the hall, the two iron posts under the canopy; what a car meets
lo = min(G(MID + e, 8.7) for e in (-2, 0, 2)); steps(S, k, W(MID - 2.3, 5.92), W(MID + 2.3, 5.92), 2.7, lo - 0.03, FL, STEP, crest=0.6, rise=0.15)
for e in (-1, 1):
    u = MID + e * 2.6; T.box('stone', u - 0.32, u + 0.32, 5.95, 8.2, lo - 0.6, FL - 0.02, GRAN, 'b'); T.lathe('metal', u, 7.95, [(0.16, FL - 0.02), (0.16, FL + 0.12), (0.09, FL + 0.2), (0.075, FL + 2.5), (0.13, FL + 2.62), (0.13, FL + 2.75)], RED, 10); T.tube('metal', [(u, 7.95, FL + 2.7), (u, 7.95, FL + 3.0)], 0.06, RED, 6)
    S.solid(*W(u, 7.05), DEG, 0.36, 1.2, FL + 2.5)
walls = [[(MID + 1.6, 5.9), (8.4, 5.9), (8.4, 3.2), *PV[0], (25.8, -0.3), (28.8, -0.3), (28.8, 0.7), (59.1, 0.7), (59.1, -8.3), (28.8, -8.3), (28.8, -7.2), (25.8, -7.2), *PV[1], (MID + 1.6, -10.6)], [(MID - 1.6, -10.6), (-19.1, -10.6), (-19.1, -7.8), (-21.7, -7.8), (-21.7, 0.4), (-19.1, 0.4), (-19.1, 3.2), (-2.6, 3.2), (-2.6, 5.9), (MID - 1.6, 5.9)]]
for P in walls: S.wall(*[W(*p) for p in P], top=EV)
S.house(-1628, *W(3, -3.7), hide=True, r=40, reach=40); S.free(*W(19, -3.8), DEG, 41.5, 9.8)
S.clear(*[W(u, v) for u, v in ((-23, 3.8), (-3.5, 9), (9, 9), (26.5, 7.2), (60, 1.8), (60, -14), (-23, -14))])
k.shade(2.0, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
