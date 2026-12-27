"""Inside the University of Tartu's main building (Ülikooli 18, 1809): up the steps between the columns, in by the middle door, through the lobby either side
of the great stair and out to the yard by one of its two doors; from the lobby round through the Art Museum in the Jakobi side of the house (Martin, 27 Dec
2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if possible
floor plan"). Its outside is ulikool.py's, in the same frame (u along the front from its Jakobi end, v out to the street).
Known: the doors to the street and to the yard and every window (air photographs), the storeys' heights; from the museum's own page
(muuseum.ut.ee/en/accessibility-art-museum): the lobby with the main stair behind the main door, the museum in the left wing. How its halls look is from its own
photographs (muuseum.ut.ee, visittartu.com, visitestonia.com; looked at only): halls one behind the other through white cased doorways under low gables, one
deep blue with red and gilt pavilions, one red under ochre between green posts, planks of brown oak, white ceilings with hanging tube lamps, white casts on
cream plinths, reliefs on the walls, dark show cases; the mummy chamber's yellow walls after Egypt under a barrel vault of stars. Its paint is ulikoolart.py's.
Guessed: where the walls inside stand (no plan with measures was found), the stair's own shape, which cast stands where. The mummy chamber is far smaller in life:
here a car goes through it. The aula is a storey up: not here. The open doors are 3 to 3.4 m wide, those between the halls 5, or no car would pass.
Run: /tmp/bv/bin/python tools/tartu/blender/ulikoolhall.py (after ulikool.py and ulikoolart.py)"""
import os
import random
import sys

from inside import *
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'riga', 'blender'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
from insides import art, bit, lay, paint
from ulikoolart import R as ART
from statue import Field, put

A = math.radians(-100.467); O = (1287.7, 2779.3); D, R0, R1, RV, N_ = 21.5, 23.7, 47.7, -23.38, 47.7
FL, CE, HEAD, WAY = 8.5, 12.0, 11.6, 3.0
FRONT, BACK = 36.255, (31.5, 39.9)
OUT = [(0, -D), (R0, -D), (R0, RV), (R1, RV), (R1, 0), (0, 0)]
art('ulikool'); parts.hold(0.35)
begin('ulikoolhall', O, (O[0] + math.cos(A), O[1] + math.sin(A)), OUT, FL, CE, HEAD, 20.0)
door('the main door', (FRONT, 0), 3.4, 0.9, g=FL); door('the yard door by the museum', (BACK[0], RV), WAY, 0.5, g=8.1); door('the yard door by the lift', (BACK[1], RV), WAY, 0.5, g=8.1)
DAY, EVE = 0xf2f6ff, 0xfff6e8
WH, CREAM, GREY, STONE1, STONE2, OAK_, DARK_, BRASS, INK, RED, OCHRE, BLACK_ = 0xf8f5ee, 0xefe6d2, 0xd5d6d6, 0xe4ddd0, 0xa8a39c, 0xa67c55, 0x5f4a3c, 0xc9a557, 0x3f3a3c, 0xa8443a, 0xd9a24c, 0x3a3334
k = kit('in'); TOP = 20.0; TH = 0.25; W0 = 24.0; W1 = R1 - 0.6; F0, B0, B1 = -0.9, -D + 0.9, RV + 0.9; U0 = 0.9; MID = -11.0

# ---------------------------------------------------------------- floors and ceilings
LOBBY, HALL, REAR = box(W0, RV, R1, 0), box(0, MID, W0, 0), box(0, -D, W0, MID)
hall(LOBBY, 'lit slabs', lambda i, j: STONE1 if (i + j) % 2 else STONE2, WH, size=1.2)
MC, DU, SPRING, CROWN = 12.7, 14.45, 11.9, 13.2                           # (the museum's ceiling, the wall between its two painted halls, the mummy chamber's vault)
OAKS = lambda i, j: dim(0x7d4c2c, 0.92 + 0.12 * ((j * 3) % 5) / 4)
hall(HALL, 'lit boards', OAKS, WH, size=1.3, cy=MC); hall(REAR, 'lit boards', lambda i, j: dim(OAKS(i, j), 0.8), None, size=1.3, cy=SPRING)
shine((DU, MID, W0, 0), MC, FL, 0.32, 8); shine((U0, MID, DU, 0), MC, FL, 0.32, 8); shine((W0, RV, R1, 0), CE, FL, 0.45, 6)


def walls(l, holes, low, up, dado=1.0, cap=WH, foot=DARK_, part='lit render'):
    """A wall: its foot, a breast under a ledge, colour over it, a cornice in two steps."""
    gone = unary_union(holes) if holes else Polygon(); plate(k, l, rect(0, l.L, FL - 0.05, FL + dado).difference(gone), part, low, 1.6); plate(k, l, rect(0, l.L, FL + dado, CE).difference(gone), part, up, 1.7)
    x = 0.0
    for a, b in sorted((g.bounds[0], g.bounds[2]) for g in holes if g.bounds[1] < FL + 0.6) + [(l.L, l.L)]:
        if a - x > 0.12: l.block(k, 'lit wood', x, a, 0, 0.05, FL - 0.05, FL + 0.18, foot, 'iazb'); l.block(k, 'lit wood', x, a, 0, 0.07, FL + dado - 0.05, FL + dado + 0.04, cap, 'iaz')
        x = b
    l.block(k, 'lit render', 0, l.L, 0, 0.3, CE - 0.12, CE, cap, 'iazt'); l.block(k, 'lit render', 0, l.L, 0, 0.16, CE - 0.3, CE - 0.12, cap, 'iazt')


def window(l, s, sky, power=3.0):
    q = pane(k, l, s, 1.25, 9.4, 11.5, 0, None, 0.45, 'lit render', WH, 2, 0.7, sky, power, WH, rosy=0.12)
    for a, b in ((s - 0.78, s - 0.625), (s + 0.625, s + 0.78)): l.block(k, 'lit wood', a, b, 0, 0.06, 9.35, 11.62, WH, 'ib')
    l.block(k, 'lit wood', s - 0.625, s + 0.625, 0, 0.06, 11.5, 11.62, WH, 'iaz'); return q


def way(l, s, col=WH, WAY=WAY):
    """An open door: its deep white jambs, a leaf folded back against each."""
    P = head(s, WAY, FL - 0.05, HEAD, 0, None); edge(k, l, P, -0.95, 0, 'lit render', WH)
    for g in (-1, 1):
        x = s + g * WAY / 2; l.block(k, 'lit wood', min(x, x + g * 0.2), max(x, x + g * 0.2), 0, 0.08, FL, HEAD + 0.14, WH, 'ib')
        x = s + g * (WAY / 2 + 0.24); l.block(k, 'lit wood', min(x, x + g * 0.95), max(x, x + g * 0.95), 0.08, 0.14, FL + 0.03, 11.3, col, 'i')
        for y0, y1 in ((0.2, 0.95), (1.1, 2.6)): l.block(k, 'lit wood', min(x + g * 0.15, x + g * 0.8), max(x + g * 0.15, x + g * 0.8), 0.14, 0.17, FL + y0, FL + y1, dim(col, 0.88), 'i')
    l.block(k, 'lit wood', s - WAY / 2, s + WAY / 2, 0, 0.08, HEAD, HEAD + 0.14, WH, 'iaz'); return Polygon(P)


def shut(l, s, col=OAK_, w=1.5, name=None):
    """A door that stays shut, white case, a plate with its name."""
    l.block(k, 'lit wood', s - w / 2 - 0.16, s + w / 2 + 0.16, 0, 0.1, FL, FL + 2.75, WH, 'ib'); l.block(k, 'lit wood', s - w / 2, s + w / 2, 0.1, 0.12, FL, FL + 2.55, col, 'i'); l.block(k, 'lit wood', s - 0.015, s + 0.015, 0.12, 0.13, FL, FL + 2.55, dim(col, 0.6), 'i')
    for g in (-1, 1):
        for y0, y1 in ((0.2, 0.9), (1.05, 2.35)): l.block(k, 'lit wood', s + g * w / 4 - w * 0.17, s + g * w / 4 + w * 0.17, 0.12, 0.145, FL + y0, FL + y1, dim(col, 1.12), 'i')
        l.block(k, 'lit metal', s + g * 0.08 - 0.025, s + g * 0.08 + 0.025, 0.13, 0.2, FL + 1.0, FL + 1.14, BRASS, 'iaz')
    if name: letters(k, l, s, FL + 2.86, name, 0.16, INK, 0.02, 'lit render')


ARCH = lambda s, w=5.0, y=11.75, r=1.7: head(s, w, FL - 0.05, y, r, 'seg')
def arch(l, s, through, col=WH):
    """An arch between two rooms, its rim with a keystone."""
    q = ARCH(s)
    if through: edge(k, l, q, -2 * TH, 0, 'lit render', WH)
    plate(k, l, Polygon(ARCH(s, 5.4, 11.92, 1.8)).difference(Polygon([(a, b - (0.1 if b < FL + 0.1 else 0)) for a, b in q])), 'lit render', col, 1.4, 0.06); l.block(k, 'lit render', s - 0.16, s + 0.16, 0, 0.12, 11.62, 11.95, dim(col, 0.9), 'i'); return Polygon(q)


def solidwall(a, b, gaps, ax):
    """The wall between two rooms along u or v (ax 1: along v at u = a[0]), what a car meets of it."""
    x = min(a[ax], b[ax]); e = max(a[ax], b[ax]); c = a[1 - ax]; P = lambda s: (c, s) if ax else (s, c); o = (1, 0) if ax else (0, 1)
    for g0, g1 in [(g - 2.5, g + 2.5) for g in sorted(gaps)] + [(e, e)]:
        both(P(x), P(g0), o, TOP); [post(*P(s), *((TH, 0.12) if ax else (0.12, TH)), TOP) for s in (x + 0.12, g0 - 0.12)]; x = g1


AV, AW = (-4.7, -16.6), 4.4                                              # (the arches from the lobby, the one between the museum's two halls)
solidwall((W0, -D), (W0, 0), AV, 1); solidwall((0, MID), (W0, MID), (AW,), 0); solidwall((DU, MID), (DU, 0), AV[:1], 1)

# ---------------------------------------------------------------- the lobby: the great stair in its middle, four white columns, the cloakroom
f, b = Line((W0 + TH, F0), (W1, F0), (0, -1)), Line((W0 + TH, B1), (W1, B1), (0, 1)); w_, n_ = Line((W0 + TH, B1), (W0 + TH, F0), (1, 0)), Line((W1, B1), (W1, F0), (-1, 0))
walls(f, [way(f, f.at(FRONT, 0), 0xe9e4da, 3.4)] + [window(f, f.at(u, 0), DAY) for u in (28.1, 44.41)], GREY, CREAM); shut(f, f.at(32.18, 0), 0xe9e4da); shut(f, f.at(40.33, 0), 0xe9e4da)
walls(b, [way(b, b.at(u, 0), 0xe9e4da) for u in BACK] + [window(b, b.at(u, 0), EVE) for u in (27.3, 44.1)], GREY, CREAM)
walls(w_, [arch(w_, w_.at(0, v), True) for v in AV], GREY, CREAM); walls(n_, [], GREY, CREAM); letters(k, f, f.at(FRONT, 0), 11.79, 'TARTU ÜLIKOOL', 0.15, INK, 0.02, 'lit render')
for v in AV: letters(k, w_, w_.at(0, v) + 3.35, FL + 2.15, 'KUNSTIMUUSEUM', 0.17, INK, 0.02, 'lit render') if v > -10 else None
SU, SW, SA, SB, N = 35.7, 1.95, -10.6, -17.2, 20; h, w = (CE + 0.05 - FL) / N, (SA - SB) / N
for i in range(N):
    v1, v0, y = SA - w * i, SA - w * (i + 1), FL + h * (i + 1); k.box('lit slabs', SU - SW, SU + SW, v0, v1, FL, y, 0xddd6ca, 'b')
    k.box('lit cloth', SU - 1.1, SU + 1.1, v0, v1 + 0.02, y, y + 0.015, 0x3f5f93, 'b'); k.box('lit cloth', SU - 1.1, SU + 1.1, v1, v1 + 0.02, y - h, y, 0x385685, 'b')
    if y < CE - 1.0: [k.lathe('lit render', SU + g * (SW - 0.14), (v0 + v1) / 2, [(0.05, y), (0.035, y + 0.12), (0.075, y + 0.35), (0.035, y + 0.7), (0.05, y + 0.84)], WH, 6) for g in (-1, 1)]
hy = lambda v: FL + (SA - v) / (SA - SB) * (CE - FL) + 0.98
for g in (-1, 1):
    x = SU + g * (SW - 0.14); k.bar('lit wood', (x, SA, hy(SA)), (x, SA - 4.6, min(CE - 0.05, hy(SA - 4.6))), 0.15, 0.1, OAK_); k.box('lit render', x - 0.18, x + 0.18, SA, SA + 0.36, FL, FL + 1.25, WH, 'b'); k.box('lit render', x - 0.23, x + 0.23, SA - 0.05, SA + 0.41, FL + 1.25, FL + 1.33, WH, '')
    k.bar('lit metal', (x, SA + 0.18, FL + 1.33), (x, SA + 0.18, FL + 1.75), 0.04, 0.04, BRASS, 'az'); k.lathe('lamp', x, SA + 0.18, [(0.02, FL + 1.72), (0.13, FL + 1.8), (0.16, FL + 1.93), (0.1, FL + 2.06), (0.02, FL + 2.1)], 0xffeccb, 10); H.lamps.append((x, SA + 0.6, FL + 2.0, 2.2))
post(SU, (SA + SB) / 2 + 0.2, SW, (SA - SB) / 2 + 0.25, CE - 0.3); k.box('lamp', SU - SW + 0.1, SU + SW - 0.1, SB + 0.05, SB + 2.3, CE - 0.03, CE - 0.01, 0xffe9c4, 'tlrab')
k.box('lit render', SU - SW, SU + SW, SB - 0.12, SB, FL, CE, CREAM, 'tb')                    # (the back of the stair, a round relief of the year on it)
l = Line((SU - SW, SB - 0.12), (SU + SW, SB - 0.12), (0, -1)); k.face('lit render', [l.P(SW + 0.95 * math.cos(math.pi * i / 14), 0.03, FL + 1.95 + 0.95 * math.sin(math.pi * i / 14)) for i in range(28)], 0x3f5f93, l.N); letters(k, l, SW, FL + 1.72, '1632', 0.46, WH, 0.05, 'lit render'); post(SU, SB - 0.06, SW, 0.1, CE - 0.3)
for u in (28.6, 42.8):
    for v in (-7.6, -15.2): k.lathe('lit render', u, v, [(0.46, FL), (0.46, FL + 0.12), (0.37, FL + 0.17), (0.4, FL + 0.24), (0.33, FL + 0.3), (0.335, FL + 1.4), (0.28, CE - 0.42), (0.33, CE - 0.38), (0.33, CE - 0.32), (0.3, CE - 0.3), (0.43, CE - 0.14), (0.43, CE)], WH, 16, cap=False); post(u, v, 0.32, 0.32, CE)
c = Line((W1 - 1.7, -20.2), (W1 - 1.7, -13.6), (-1, 0)); c.block(k, 'lit boards', 0, c.L, -0.3, 0.3, FL, FL + 1.0, OAK_, 'b'); c.block(k, 'lit wood', -0.05, c.L + 0.05, -0.37, 0.37, FL + 1.0, FL + 1.07, WH); post(W1 - 1.7, -16.9, 0.38, 3.35, FL + 1.3); r = random.Random(7)       # (the cloakroom)
for o in (0.35, 0.95):
    n_.block(k, 'lit metal', 3.0, 9.6, o - 0.02, o + 0.02, FL + 1.78, FL + 1.82, BRASS, 'iaztb')
    for i in range(26):
        if r.random() < 0.74: s = 3.1 + 0.25 * i; cc = (0x4f5f77, 0x8a5a4f, 0x6d7a5c, 0xb59b74, 0x6a5a72, 0x9aa7b5, 0xc9b9a4)[r.randrange(7)]; n_.block(k, 'lit cloth', s, s + 0.2, o - 0.2, o + 0.2, FL + 0.75 + 0.2 * r.random(), FL + 1.72, cc, 'iaztbo'[:5])
letters(k, n_, 6.3, FL + 2.45, 'GARDEROOB', 0.24, INK, 0.02, 'lit render'); shut(n_, n_.at(0, -8.6), name='VALVELAUD'); shut(n_, n_.at(0, -4.2))
for u, v, wv in ((26.0, F0 - 0.45, (1, 0)), (W0 + TH + 0.45, -10.6, (0, 1))): bench(k, u, v, wv, 2.6, OAK_)
for u, v in ((25.0, -22.0), (46.2, -1.8), (46.3, -21.6)): plant(k, u, v, 1.5)
for u, v in ((31.2, -5.0), (40.2, -5.0), (30.0, -12.0), (41.4, -12.0), (31.3, -19.6), (40.1, -19.6)): ring(k, u, v, 11.3, 0.85, 0xfff0d6, 22, CE); H.lamps.append((u, v, 10.8, 6.6))

# ---------------------------------------------------------------- the museum's painted halls: the blue one by the lobby, the red one behind it, white casts on their plinths
GREEN, DGREEN, GOLD = 0x5b8a72, 0x35604f, 0xd9a748


def painted(l, holes, main, side, top=MC, low=FL):
    """A painted wall: whole pieces of the picture between what is open, the main one's head over each opening and its foot under each window."""
    x = 0.0; tall = top - low; ph = ART[main][3]
    def span(a, b, i):
        if b - a < 0.05: return
        kinds = [side if (q + i) % 2 else main for q in range(9)]; n = 1
        if b - a < 1.0: kinds = ['post' if main == 'red' else side]
        else:
            while n < 9 and sum(ART[q][2] for q in kinds[:n]) / 100 < (b - a) * 0.86: n += 1
        W = sum(ART[q][2] for q in kinds[:n]); s = a
        for q in kinds[:n]: e = s + (b - a) * ART[q][2] / W; paint(l, s, e, low, top, ART[q], 0.0, k=k, step=1.3); s = e
    for i, g in enumerate(sorted(holes, key=lambda g: g.bounds[0])):
        a, y0, b, y1 = g.bounds; span(x, a, i); f = (top - y1) / tall * ph; paint(l, a, b, y1, top, bit(ART[main], 0, 0, ART[main][2], f), 0.0, k=k, step=1.3)
        if y0 > low + 0.1: f = (y0 - low) / tall * ph; paint(l, a, b, low, y0, bit(ART[main], 0, ph - f, ART[main][2], f), 0.0, k=k, step=1.3)
        x = b
    span(x, l.L, len(holes))


def cornice(l, col, bead, top=MC):
    for o, y0, y1, c in ((0.26, top - 0.1, top, col), (0.17, top - 0.19, top - 0.1, dim(col, 0.86)), (0.09, top - 0.26, top - 0.19, bead)): l.block(k, 'lit render', 0, l.L, 0, o, y0, y1, c, 'iazt')


def gable(l, s, w, y, col, line, o=0.09):
    """The low gable over a window or a doorway, a coloured strip in it."""
    for d, c, q in ((0.0, col, o), (0.07, line, o + 0.008), (0.13, col, o + 0.016)): k.face('lit wood', [l.P(s - w / 2 + d * 2.2, q, y + d * 0.35), l.P(s + w / 2 - d * 2.2, q, y + d * 0.35), l.P(s, q, y + 0.3 - d * 0.55)], c, l.N)
    for g in (-1, 1): k.bar('lit wood', l.P(s + g * (w / 2 + 0.05), o / 2, y), l.P(s, o / 2, y + 0.33), 0.05, o + 0.03, col)


def light(l, s, sky, col, line, power=3.0):
    """A tall window with its white panes, a coloured case and a gable, a black radiator under it."""
    q = pane(k, l, s, 1.25, 9.4, 11.5, 0, None, 0.45, 'lit render', WH, 2, 0.7, sky, power, WH, rosy=0.12)
    for g in (-1, 1): x = s + g * 0.625; l.block(k, 'lit wood', min(x, x + g * 0.13), max(x, x + g * 0.13), 0, 0.06, 9.35, 11.6, col, 'ib'); x = s + g * 0.69; l.block(k, 'lit wood', x - 0.022, x + 0.022, 0.06, 0.066, 9.4, 11.5, line, 'iaztb')
    l.block(k, 'lit wood', s - 0.75, s + 0.75, 0, 0.06, 11.5, 11.6, col, 'iaz'); gable(l, s, 1.5, 11.6, col, line); l.block(k, 'lit wood', s - 0.78, s + 0.78, 0, 0.12, 9.34, 9.4, WH, 'iaz')
    for i in range(12): x = s - 0.5 + i / 11; l.block(k, 'lit metal', x - 0.03, x + 0.03, 0.05, 0.17, FL + 0.12, FL + 0.76, 0x2b2a2e, 'i')
    return q


def through(l, s, col, line, deep):
    """The way from one hall into the next: square, white cased, a low gable over it, a leaf folded back to each side."""
    q = rect(s - 2.5, s + 2.5, FL - 0.05, 11.75)
    if deep: edge(k, l, [(s - 2.5, FL - 0.05), (s + 2.5, FL - 0.05), (s + 2.5, 11.75), (s - 2.5, 11.75)], -2 * TH, 0, 'lit wood', WH)
    for g in (-1, 1): x = s + g * 2.5; l.block(k, 'lit wood', min(x, x + g * 0.2), max(x, x + g * 0.2), 0, 0.08, FL, 11.93, col, 'ib'); x = s + g * 2.6; l.block(k, 'lit wood', x - 0.03, x + 0.03, 0.08, 0.088, FL + 0.1, 11.8, line, 'iaztb')
    l.block(k, 'lit wood', s - 2.5, s + 2.5, 0, 0.08, 11.75, 11.93, col, 'iaz'); l.block(k, 'lit wood', s - 2.6, s + 2.6, 0.08, 0.088, 11.81, 11.87, line, 'iaztb'); gable(l, s, 5.4, 11.93, col, line); return q


def tube(u, v, L=1.6, power=5.0):
    """A long flat lamp that hangs on two wires."""
    k.box('lit metal', u - L / 2, u + L / 2, v - 0.09, v + 0.09, 11.99, 12.04, WH, 'b'); k.box('lamp', u - L / 2 + 0.03, u + L / 2 - 0.03, v - 0.07, v + 0.07, 11.98, 11.99, 0xfffaf0, 'tlrab')
    for g in (-1, 1): k.bar('lit metal', (u + g * L * 0.36, v, 12.04), (u + g * L * 0.36, v, MC), 0.012, 0.012, 0x9a9a9a, 'az')
    H.lamps.append((u, v, 11.8, power))


U1 = W0 - TH; WX = [0.6 + 24.26 * (i + 0.5) / 7 for i in range(7)]; BX, RX = [u for u in WX if DU + 1 < u < U1 - 1], [u for u in WX if u < DU - 1]
NB, SB_ = F0, MID + TH; x0, x1 = DU + TH, DU - TH
f, b, e, p = Line((x0, NB), (U1, NB), (0, -1)), Line((x0, SB_), (U1, SB_), (0, 1)), Line((x0, SB_), (x0, NB), (1, 0)), Line((U1, SB_), (U1, NB), (-1, 0))
for l, hs in ((f, [light(f, f.at(u, 0), DAY, WH, GOLD) for u in BX]), (b, []), (e, [through(e, e.at(0, AV[0]), WH, GOLD, True)]), (p, [through(p, p.at(0, AV[0]), WH, GOLD, False)])): painted(l, hs, 'blue', 'pavilion'); cornice(l, 0xc9b088, 0xa8432e)
f, b, e, p = Line((U0, NB), (x1, NB), (0, -1)), Line((U0, SB_), (x1, SB_), (0, 1)), Line((U0, SB_), (U0, NB), (1, 0)), Line((x1, SB_), (x1, NB), (-1, 0))
hb = [through(b, b.at(AW, 0), GREEN, WH, True)]
for l, hs in ((f, [light(f, f.at(u, 0), DAY, GREEN, WH) for u in RX]), (b, hb), (e, [light(e, e.at(0, v), DAY, GREEN, WH) for v in (-7.35, -3.9)]), (p, [through(p, p.at(0, AV[0]), WH, GREEN, False)])): painted(l, hs, 'red', 'ochre' if l is b or l is p else 'post'); cornice(l, DGREEN, GREEN)
for u in (3.2, 7.4, 11.6, 17.0, 21.2): [tube(u, v) for v in (-3.0, -8.2)]


class Here: k = k; P = staticmethod(lambda u, v: (u, v)); D = staticmethod(lambda w: w)       # (statue.py lays into a Turn: here the room's own frame)
def figure(h, **o):
    G = Field((-0.62 * h / 1.9, -0.62 * h / 1.9, -0.03), (0.62 * h / 1.9, 0.62 * h / 1.9, h * 1.14), 0.03); G.person((0, 0), 0.0, h, 90, **o); return G.mesh(1500, 1)
CAST = [figure(1.95, robe=0.13, hair=True, folds=9, arms=(((0.17, 0.02, 0.68), (0.13, 0.16, 0.62)), ((0.2, 0.05, 0.72), (0.24, 0.16, 0.9)))),                     # (a goddess in her folds)
        figure(2.05, arms=(((0.24, 0.0, 0.8), (0.36, 0.1, 0.8)), ((0.17, -0.02, 0.64), (0.16, 0.05, 0.47))), feet=((0.06, 0.05), (0.075, -0.07)), broad=1.1, cape=0.07),         # (a god with his cloak over the shoulders, an arm out)
        figure(1.8, arms=(((0.16, 0.05, 0.98), (0.03, 0.02, 1.02)), ((0.17, 0.02, 0.65), (0.2, 0.13, 0.5))), feet=((0.05, 0.02), (0.08, -0.05)), broad=1.0)]                          # (an athlete who binds his hair)
G = Field((-0.4, -0.35, -0.02), (0.4, 0.35, 0.95), 0.028); G.egg((0, 0, 0.12), (0.3, 0.17, 0.2), 0.05); G.limb([(0, 0, 0.2), (0, 0.02, 0.5)], [0.1, 0.075], 0.06); G.head((0, 0.03, 0.62), 0.3, 90, 0.0, beard=True, k=0.02); BUST = G.mesh(420, 1)
PLASTER = 0xfaf7f0


def stand(V_T, u, v, deg, y, w, hh, col=0xd8cdbb):
    """A cast on its plinth, looking to `deg` (0: along u, 90: to the street)."""
    V, T = V_T; a = math.radians(deg - 90); V = np.array(V); x, z = V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a), V[:, 0] * math.sin(a) + V[:, 1] * math.cos(a)
    put(Here, 'lit render', PLASTER, np.stack([x + u, z + v, V[:, 2] + y + hh], 1), T, 0.05)
    k.box('lit render', u - w, u + w, v - w, v + w, y, y + hh, col, 'b'); k.box('lit render', u - w - 0.05, u + w + 0.05, v - w - 0.05, v + w + 0.05, y, y + 0.1, dim(col, 0.85), 'b'); k.box('lit render', u - w - 0.04, u + w + 0.04, v - w - 0.04, v + w + 0.04, y + hh - 0.07, y + hh, dim(col, 1.08), ''); post(u, v, w + 0.05, w + 0.05, y + hh + 1.0)


def cast(l, s, y, w=1.9):
    """A cast of a relief on the wall, thick as such casts are."""
    h = w * 130 / 208; l.block(k, 'lit render', s - w / 2, s + w / 2, 0, 0.13, y, y + h, PLASTER, 'i'); paint(l, s - w / 2, s + w / 2, y, y + h, ART['relief'], 0.131, k=k)


def showcase(u, v, w=1.5):
    """A dark cupboard with glass doors, a glass box with small things on it."""
    k.box('lit wood', u - w / 2, u + w / 2, v - 0.3, v + 0.3, FL, FL + 1.0, 0x4a2c22, 'b'); k.box('lit wood', u - w / 2 - 0.04, u + w / 2 + 0.04, v - 0.34, v + 0.34, FL + 1.0, FL + 1.06, 0x5a3728, '')
    for g in (-1, 1):
        for i in (0, 1): m = u + (i - 0.5) * w / 2; k.box('lit render', m - w * 0.17, m + w * 0.17, v + g * 0.3 - 0.01, v + g * 0.3 + 0.01, FL + 0.38, FL + 0.9, 0x8f9a98, '')
    for i in range(5): q = u - w / 2 + 0.2 + (w - 0.4) * i / 4; k.lathe('lit render', q, v, [(0.05, FL + 1.06), (0.08, FL + 1.12), (0.03 + 0.02 * (i % 2), FL + 1.2), (0.05, FL + 1.25)], (0x9a5a3c, 0x2b2a2e, PLASTER)[i % 3], 7)
    post(u, v, w / 2 + 0.05, 0.36, FL + 1.3)


CASTPL = 0xe9e0cd
for u, j in ((8.2, 0), (10.4, 1), (12.6, 2)): stand(CAST[j], u, MID + TH + 0.72, 90, FL, 0.42, 0.62, CASTPL)
for i in range(6):
    u = (WX[i] + WX[i + 1]) / 2
    if abs(u - DU) > 0.6: stand(BUST if i % 2 == 0 else CAST[(i // 2 + 1) % 3], u, F0 - 0.55, -90, FL, 0.24 if i % 2 == 0 else 0.4, 1.25 if i % 2 == 0 else 0.66, CASTPL)
stand(CAST[1], U0 + 0.8, -5.6, 0, FL, 0.45, 0.6, CASTPL)
stand(BUST, x0 + 0.5, -8.4, 0, FL, 0.26, 1.2, CASTPL); showcase(16.6, MID + TH + 0.45); stand(CAST[0], 18.9, MID + TH + 0.85, 90, FL, 0.5, 0.85, CASTPL); stand(CAST[2], 21.0, MID + TH + 0.85, 90, FL, 0.5, 0.85, CASTPL); stand(BUST, 22.8, MID + TH + 0.6, 100, FL, 0.26, 1.2, CASTPL)
cast(b, b.at(9.3, 0), FL + 2.35); cast(b, b.at(11.9, 0), FL + 2.35); cast(p, p.at(0, -8.9), FL + 2.3, 1.7)

# ---------------------------------------------------------------- the mummy chamber: yellow walls after Egypt under a barrel vault of stars, two coffins under glass, two upright
f, b = Line((U0, MID - TH), (U1, MID - TH), (0, -1)), Line((U0, B0), (U1, B0), (0, 1)); e, p = Line((U0, B0), (U0, MID - TH), (1, 0)), Line((U1, B0), (U1, MID - TH), (-1, 0)); SAND, LAPIS, NIGHT = 0xc9a468, 0x35507c, 0x1b2a50
for l, hs in ((f, [through(f, f.at(AW, 0), WH, GOLD, False)]), (b, [light(b, b.at(u, 0), EVE, WH, SAND, 1.6) for u in (18.6, 21.6)]), (e, []), (p, [through(p, p.at(0, AV[1]), WH, GOLD, False)])):
    painted(l, hs, 'egypt', 'egypt', SPRING); l.block(k, 'lit render', 0, l.L, 0, 0.07, SPRING - 0.05, SPRING + 0.03, GOLD, 'iaz')
VM, VH = (MID - TH + B0) / 2, (MID - TH - B0) / 2; bow = lambda t: SPRING + (CROWN - SPRING) * math.sin(math.pi * t) ** 0.8; ROWS, COLS = 8, 16
for j in range(ROWS):
    for i in range(COLS): lay(lambda p_, q, i=i, j=j: (U0 + (U1 - U0) * (i + p_) / COLS, VM - VH + 2 * VH * (j + q) / ROWS, bow((j + q) / ROWS)), ART['stars'], 1.4, 1.2, k, out=(0, 0, -1))
for l in (e, p):                                                          # (the two ends under the vault)
    for j in range(ROWS): t0, t1 = j / ROWS, (j + 1) / ROWS; k.face('lit render', [l.P(l.L * t0, 0, SPRING), l.P(l.L * t1, 0, SPRING), l.P(l.L * t1, 0, bow(t1)), l.P(l.L * t0, 0, bow(t0))], NIGHT, l.N)
for v in (VM - 2.6, VM + 2.6):                                            # (black rails with spotlights)
    k.box('lit metal', U0 + 1, U1 - 1, v - 0.025, v + 0.025, 12.3, 12.35, 0x232226, 'ab')
    for i in range(8): u = 2.6 + 2.7 * i; g = 1 if v > VM else -1; k.box('lit metal', u - 0.06, u + 0.06, v - 0.06, v + 0.06, 12.1, 12.3, 0x232226, 'b'); k.box('lamp', u - 0.045, u + 0.045, v - 0.045, v + 0.045, 12.09, 12.1, 0xffeac0, 'tlrab'); H.lamps.append((u, v + g * 0.5, 11.7, 2.2))


def upright(l, s):
    """A painted coffin that stands against the wall in a glass box."""
    l.block(k, 'lit wood', s - 0.55, s + 0.55, 0, 0.75, FL, FL + 0.3, 0x2f2a2c, 'b'); l.block(k, 'lit wood', s - 0.375, s + 0.375, 0.12, 0.42, FL + 0.3, FL + 2.3, 0x8a5f2c, 'i'); paint(l, s - 0.375, s + 0.375, FL + 0.3, FL + 2.3, ART['coffin'], 0.421, k=k, step=0.7)
    for g in (-1, 1): l.block(k, 'lit metal', s + g * 0.53 - 0.015, s + g * 0.53 + 0.015, 0.7, 0.73, FL + 0.3, FL + 2.45, 0x232226, 'ib')
    l.block(k, 'lit metal', s - 0.55, s + 0.55, 0, 0.75, FL + 2.45, FL + 2.49, 0x232226, ''); post(*l.p(s, 0.4), 0.5, 0.42, FL + 2.5)


for u in (11.4, 13.6): upright(f, f.at(u, 0))
for i, (c, m) in enumerate(((0x26232a, 'ear'), (0xb98a4a, 'beak'), (0x8a6a4c, 'ear'), (0x9c5a3a, 'hair'))):       # (the four jars: a jackal, a falcon, a baboon, a man)
    u, v, y = 16.2 + 0.42 * i, MID - TH - 0.55, FL + 1.1; k.lathe('lit render', u, v, [(0.08, y), (0.14, y + 0.12), (0.155, y + 0.28), (0.11, y + 0.38)], 0xe2d6b8, 10); k.lathe('lit render', u, v, [(0.09, y + 0.38), (0.11, y + 0.45), (0.09, y + 0.55), (0.02, y + 0.6)], c, 8)
    if m == 'ear': [k.lathe('lit render', u + g * 0.06, v, [(0.03, y + 0.55), (0.004, y + 0.68)], c, 4) for g in (-1, 1)]
    if m == 'beak': k.bar('lit render', (u, v - 0.08, y + 0.49), (u, v - 0.17, y + 0.44), 0.04, 0.04, 0x3a3334)
k.box('lit render', 15.9, 17.76, MID - TH - 0.85, MID - TH - 0.25, FL, FL + 1.1, 0x2f3d55, 'b'); post(16.83, MID - TH - 0.55, 0.95, 0.32, FL + 1.7)
for u in (9.0, 13.2):                                                    # (a coffin shaped like whoever lies in it, under glass)
    v = B0 + 1.05; k.box('lit slabs', u - 1.3, u + 1.3, v - 0.55, v + 0.55, FL, FL + 0.7, 0x2f3d55, 'b'); k.box('lit wood', u - 1.34, u + 1.34, v - 0.59, v + 0.59, FL + 0.7, FL + 0.76, BRASS, ''); post(u, v, 1.35, 0.6, FL + 1.6)
    W = [(-1.0, 0.16), (-0.82, 0.25), (-0.62, 0.2), (-0.45, 0.36), (0.1, 0.3), (0.75, 0.18), (0.95, 0.22)]
    for (x0, w0), (x1, w1) in zip(W, W[1:]):
        c_ = (SAND, LAPIS)[int((x0 + 1) * 6) % 2]
        for j in range(6): t0, t1 = math.pi * j / 6, math.pi * (j + 1) / 6; q = lambda x, w_, t_: (u + x, v + w_ * math.cos(t_), FL + 0.78 + w_ * 1.15 * math.sin(t_)); k.face('lit render', [q(x0, w0, t0), q(x1, w1, t0), q(x1, w1, t1), q(x0, w0, t1)], c_ if j not in (2, 3) else OCHRE, (0, math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)))
    k.face('lit render', [(u - 1.0, v + 0.16 * math.cos(math.pi * j / 6), FL + 0.78 + 0.184 * math.sin(math.pi * j / 6)) for j in range(7)], LAPIS, (-1, 0, 0)); k.lathe('lit render', u - 0.8, v, [(0.12, FL + 0.95), (0.1, FL + 1.07), (0.02, FL + 1.1)], 0xd9a86a, 8)
    for x in (-1.28, 1.28): [k.bar('lit metal', (u + x, v + z, FL + 0.76), (u + x, v + z, FL + 1.55), 0.03, 0.03, BRASS) for z in (-0.53, 0.53)]
    for z in (-0.53, 0.53): k.bar('lit metal', (u - 1.28, v + z, FL + 1.55), (u + 1.28, v + z, FL + 1.55), 0.03, 0.03, BRASS)
    for x in (-1.28, 1.28): k.bar('lit metal', (u + x, v - 0.53, FL + 1.55), (u + x, v + 0.53, FL + 1.55), 0.03, 0.03, BRASS)
    H.lamps.append((u, v + 0.4, FL + 2.3, 3.0))
for u in (19.6, 21.6): stand(BUST, u, MID - TH - 0.5, -90, FL, 0.24, 1.2, 0x3f4f66)
H.dig += [(H.poly.buffer(-0.3, join_style=2), FL - 0.2)]
finish(ground=7.4)
