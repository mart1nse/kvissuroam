"""Inside Tartu's railway station (Vaksali 6, 1877): up the steps under the porch into the plastered middle hall, through it onto the first platform, or
through an arch into the waiting room on either side and out to the platform from there (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every
city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan"). Its outside is vaksal.py's, in the same
frame (u along the tracks towards Valga, v over them, + to the tracks).
Known: where the doors stand (the middle bay has one to the square and one to the platform, each wing two to the platform), every window, how high the storeys
are, high ceilings and an inside of timber. No floor plan was found: that the middle is one hall as high as the house, that each wing is one room, the ticket
windows, benches, stoves, the buffet and the lamps are made up. The doors are 3 m wide (1.9 and 1.3 in life), or no car would pass.
Run: /tmp/bv/bin/python tools/tartu/blender/vaksalhall.py (after vaksal.py)"""
from inside import *

O = (530.0, 3600.0); FL, FP, WAY = 29.95, 30.35, 3.0
U0, C0, C1, U1, SM = -24.5, -9.6, -0.6, 14.3, -5.0
OUT = [(U0, -15.6), (C0, -15.6), (C0, -16.1), (SM - 2, -16.1), (SM - 2, -16.5), (SM + 2, -16.5), (SM + 2, -16.1), (C1, -16.1), (C1, -15.6), (U1, -15.6),
       (U1, -1.4), (C1, -1.4), (C1, -1.3), (SM + 2, -1.3), (SM + 2, -0.9), (SM - 2, -0.9), (SM - 2, -1.3), (C0, -1.3), (C0, -1.4), (U0, -1.4)]
begin('vaksalhall', O, (O[0] + 0.6716, O[1] + 0.7409), OUT, FL, 34.3, 33.1, 37.0)
door('the door to the square', (SM, -16.5), WAY, 0.6, g=FP); door('the middle door to the platform', (SM, -0.9), WAY, 0.6, g=29.94)
DW, DE = U0 + 14.9 / 6 * 2.5, C1 + 14.9 / 6 * 2.5
door('the west room\'s door to the platform', (DW, -1.4), WAY, 0.6, g=29.94); door('the east room\'s door to the platform', (DE, -1.4), WAY, 0.6, g=29.94)
CREAM, SAGE, TIMBER, DEEP, PLANK, TA, TB, BRASS = 0xefe6d0, 0xa3ab8c, 0x8d6748, 0x6b4b36, 0xb98f66, 0xd3c4ae, 0xb0785f, 0xc6a052
k = kit('in'); TOP = 37.0; V0, V1 = -15.25, -1.75
MID = box(C0, -16.1, C1, -1.3).union(box(SM - 2, -16.5, SM + 2, -0.9)); HIGH = 38.7
foyer = box(C0, -17, C1, -13.2).intersection(MID); drop = lambda u, v: FL + (FP - FL) * max(0.0, (-13.2 - v) / 3.3)
check = lambda i, j: TA if (i + j) % 2 else TB
hall(foyer, 'lit slabs', check, None, size=0.9, plane=lambda u, v: FL + (FP - FL) * (-13.2 - v) / 3.3, cy=HIGH); hall(MID.difference(foyer), 'lit slabs', check, None, size=0.9, cy=HIGH)
WEST, EAST = box(U0, -15.6, C0, -1.4), box(C1, -15.6, U1, -1.4)
for q in (WEST, EAST): hall(q, 'lit boards', lambda i, j: dim(PLANK, 0.9 + 0.16 * ((i * 5 + j * 3) % 4) / 3), None, size=1.3)


def panelled(l, holes, y1, lower=CREAM, upper=SAGE, high=None):
    """A wall of boards as the outside has them: a dark foot, a breast of upright boards under a ledge, a smooth wall over it, a moulding under the ceiling."""
    gone = unary_union(holes) if holes else Polygon(); L = l.L
    plate(k, l, rect(0, L, FL - 0.05, FL + 1.15).difference(gone), 'lit boards', lower, 1.4); plate(k, l, rect(0, L, FL + 1.15, y1).difference(gone), 'lit render', upper, 1.7)
    cuts = sorted((g.bounds[0], g.bounds[2]) for g in holes if g.bounds[1] < FL + 0.6); x = 0.0; run = []
    for a, b in cuts + [(L, L)]: run.append((x, a)); x = b
    for a, b in run:
        if b - a < 0.1: continue
        l.block(k, 'lit wood', a, b, 0, 0.05, FL - 0.05, FL + 0.16, DEEP, 'iazb'); l.block(k, 'lit wood', a, b, 0, 0.08, FL + 1.12, FL + 1.2, TIMBER, 'iaz')
    l.block(k, 'lit wood', 0, L, 0, 0.16, y1 - 0.2, y1, TIMBER, 'iazt'); l.block(k, 'lit wood', 0, L, 0, 0.08, y1 - 0.34, y1 - 0.2, dim(TIMBER, 1.15), 'iazt')


def cased(l, s, w, y0, y1, c=0.15, col=TIMBER, foot=False):
    for a, b in ((s - w / 2 - c, s - w / 2), (s + w / 2, s + w / 2 + c)): l.block(k, 'lit wood', a, b, 0, 0.07, y0, y1 + c, col, 'ib')
    l.block(k, 'lit wood', s - w / 2, s + w / 2, 0, 0.07, y1, y1 + c, col, 'iaz')
    if foot: l.block(k, 'lit wood', s - w / 2 - c - 0.05, s + w / 2 + c + 0.05, 0, 0.14, y0 - 0.08, y0, col, 'i')


def window(l, s, w, y0, y1, sky, power): q = pane(k, l, s, w, y0, y1, 0, None, 0.28, 'lit wood', CREAM, 2, 0.85, sky, power, CREAM); cased(l, s, w, y0, y1, foot=True); return q
def way(l, s, y1, deep, y0=FL): P = head(s, WAY, y0 - 0.05, y1, 0, None); edge(k, l, P, -deep, 0, 'lit wood', CREAM); cased(l, s, WAY, y0, y1, 0.18); return Polygon(P)
def lamp_(u, v, y, up, power=6.0, r=0.2):
    """A globe of milk glass on a brass rod."""
    k.bar('lit metal', (u, v, y + r * 1.8), (u, v, up), 0.035, 0.035, BRASS, 'az'); k.lathe('lamp', u, v, [(0.03, y), (r * 0.8, y + r * 0.35), (r, y + r), (r * 0.7, y + r * 1.7), (0.05, y + r * 1.95)], 0xffedcb, 10); H.lamps.append((u, v, y - 0.1, power))
def words(l, s, y, text, h, col, o=0.05): letters(k, l, s, y, text, h, col, o, 'lit render')


# ---------------------------------------------------------------- the middle hall, as high as the house
sq = Line((C0 + 0.15, V0 - 0.5), (C1 - 0.15, V0 - 0.5), (0, 1)); pl = Line((C0 + 0.15, V1 + 0.1), (C1 - 0.15, V1 + 0.1), (0, -1))
for l, y0, sky, deep in ((sq, FP, ROSE, 0.75), (pl, FL, DUSK, 0.75)):
    m = l.at(SM, 0); W_ = [way(l, m, 33.1, deep, y0)] + [window(l, l.at(SM + g * 2.98, 0), 1.15, 31.1, 33.2, sky, 3.0) for g in (-1, 1)] + [window(l, l.at(SM + g * 2.98, 0), 1.0, 35.98, 37.72, sky, 3.5) for g in (-1, 1)] + [window(l, m, 1.15, 35.98, 37.72, sky, 3.5)]
    panelled(l, W_, HIGH); l.block(k, 'lit wood', 0, l.L, 0, 0.14, 34.6, 34.85, TIMBER, 'iaz')
    words(l, m, 33.62, 'VÄLJAPÄÄS LINNA' if l is sq else 'PERROONID', 0.3, 0xf4ead2, 0.09); l.block(k, 'lit wood', m - 1.9, m + 1.9, 0, 0.07, 33.45, 34.1, DEEP, 'i')
ARCH, AV = 5.2, -8.4
for u, g in ((C0, 1), (C1, -1)):
    a = Line((u + 0.15 * g, V0 - 0.5), (u + 0.15 * g, V1 + 0.1), (g, 0)); b = Line((u - 0.15 * g, V0), (u - 0.15 * g, V1), (-g, 0)); s = a.at(u, AV)
    q = head(s, ARCH, FL - 0.05, 33.6, 1.5, 'seg'); edge(k, a, q, -0.3, 0, 'lit wood', CREAM); panelled(a, [Polygon(q)], HIGH); a.block(k, 'lit wood', 0, a.L, 0, 0.14, 34.6, 34.85, TIMBER, 'iaz')
    r = head(b.at(u, AV), ARCH, FL - 0.05, 33.6, 1.5, 'seg'); panelled(b, [Polygon(r)], 34.3, CREAM, 0xe7dcc2 if g > 0 else 0xc8b48f)
    for ln, st in ((a, s), (b, b.at(u, AV))):
        rim = Polygon(head(st, ARCH + 0.44, FL - 0.05, 33.82, 1.6, 'seg')).difference(Polygon(head(st, ARCH, FL - 0.1, 33.6, 1.5, 'seg'))); plate(k, ln, rim, 'lit wood', TIMBER, 1.4, 0.06)
    for x, y in ((V0 - 0.5, AV - ARCH / 2), (AV + ARCH / 2, V1 + 0.1)): both((u, x), (u, y), (1, 0), TOP)
    for v in (AV - ARCH / 2 - 0.1, AV + ARCH / 2 + 0.1): post(u, v, 0.16, 0.12, TOP)
    # over the arch: the board of trains on one side, the clock on the other
    if g > 0:
        a.block(k, 'lit wood', s - 2.6, s + 2.6, 0, 0.12, 35.15, 37.75, DEEP, 'i'); words(a, s, 37.25, 'VÄLJUVAD RONGID', 0.24, 0xf4ead2, 0.14)
        for i, (h, to, p) in enumerate((('14.25', 'TALLINN', '1'), ('15.10', 'VALGA', '2'), ('15.42', 'KOIDULA', '3'), ('16.31', 'TALLINN', '1'), ('17.05', 'JÕGEVA', '2'))):
            y = 36.8 - i * 0.36
            for x, w in ((-1.85, h), (0.0, to), (2.05, p)): letters(k, a, s + x * (1 if a.r else -1), y, w, 0.2, 0xffd27a, 0.14, 'lamp', 0, BOLD, True)
    else:
        for r_, col, o in ((0.98, DEEP, 0.1), (0.86, 0xfaf4e4, 0.13)): [k.face('lit render', [a.P(s, o, 36.4)] + [a.P(s + r_ * math.cos(math.pi * (i + j) / 10), o, 36.4 + r_ * math.sin(math.pi * (i + j) / 10)) for j in (0, 1)], col, a.N) for i in range(20)]
        for i in range(12): t = math.pi * i / 6; x, y = 0.72 * math.sin(t), 0.72 * math.cos(t); a.block(k, 'lit render', s + x - 0.03, s + x + 0.03, 0.13, 0.15, 36.4 + y - 0.05, 36.4 + y + 0.05, DEEP, 'i')
        for t, l_, w in ((1.2, 0.42, 0.045), (5.0, 0.64, 0.03)): p = a.P(s, 0.16, 36.4); q_ = a.P(s + math.sin(t) * l_, 0.16, 36.4 + math.cos(t) * l_); k.bar('lit render', p, q_, w, w, DEEP)
# the ticket windows on the left as one comes in from the square, the timetable posters across from them
a = Line((C0 + 0.15, V0 - 0.5), (C0 + 0.15, V1 + 0.1), (1, 0))
for v in (-13.6, -12.1):
    s = a.at(0, v); a.block(k, 'lit wood', s - 0.62, s + 0.62, 0, 0.1, FL + 1.35, FL + 3.0, TIMBER, 'i'); a.block(k, 'lamp', s - 0.5, s + 0.5, 0.1, 0.11, FL + 1.45, FL + 2.75, 0xf1c987, 'iaztb', lit=True); a.block(k, 'lit wood', s - 0.7, s + 0.7, 0, 0.42, FL + 1.22, FL + 1.32, DEEP, 'i')
    for i in range(6): x = s - 0.42 + 0.168 * i; a.block(k, 'lit metal', x - 0.012, x + 0.012, 0.13, 0.155, FL + 1.45, FL + 2.75, BRASS, 'tb')
    H.lamps.append((*a.p(s, 0.6), FL + 2.2, 1.6))
s = a.at(0, -12.85); a.block(k, 'lit wood', s - 1.3, s + 1.3, 0, 0.1, FL + 3.1, FL + 3.62, DEEP, 'i'); words(a, s, FL + 3.25, 'PILETID', 0.24, 0xf4ead2, 0.12); post(C0 + 0.4, -12.85, 0.3, 1.4, FL + 1.4)
e = Line((C1 - 0.15, V1 + 0.1), (C1 - 0.15, V0 - 0.5), (-1, 0))
for v, col in ((-14.2, 0xc98d74), (-12.9, 0x7f97ab), (-11.95, 0xc9ab62), (-4.4, 0x8fa283), (-3.1, 0xb98193)):
    s = e.at(0, v); e.block(k, 'lit wood', s - 0.48, s + 0.48, 0, 0.05, FL + 1.35, FL + 2.75, DEEP, 'i'); e.sheet(k, 'lit render', s - 0.42, s + 0.42, FL + 1.41, FL + 2.69, 0xf0e8d6, 0.055); e.sheet(k, 'lit render', s - 0.36, s + 0.36, FL + 2.05, FL + 2.62, col, 0.06)
    for i in range(4): e.sheet(k, 'lit render', s - 0.34, s + 0.34 - 0.12 * (i % 2), FL + 1.52 + i * 0.12, FL + 1.56 + i * 0.12, 0x6c625a, 0.06)
bench(k, C1 - 0.6, -3.7, (0, 1), 2.6, TIMBER); bench(k, C0 + 0.6, -3.7, (0, 1), 2.6, TIMBER)
beams(k, C0 + 0.15, C1 - 0.15, V0 - 0.5, V1 + 0.1, HIGH, TIMBER, 1.55, 'u', PLANK, 0.36, 0.24)
for x in (-2.2, 2.2): k.box('lit wood', SM + x - 0.14, SM + x + 0.14, V0 - 0.5, V1 + 0.1, HIGH - 0.5, HIGH - 0.02, DEEP, 't')
for v in (-12.4, -8.4, -4.4): ring(k, SM, v, 35.4, 1.05, 0xffe9c4, 24, HIGH); H.lamps.append((SM, v, 34.9, 9.0))
H.lamps += [(SM + x, v, 32.6, 3.0) for x in (-3.4, 3.4) for v in (-13.0, -3.4)]

# ---------------------------------------------------------------- the two wings: benches back to back and a stove on one side, the buffet on the other
P9, P6 = 14.9 / 9, 14.9 / 6
for a0, a1, g in ((U0, C0, -1), (C1, U1, 1)):
    i0, i1 = (a0 + 0.35, a1 - 0.15) if g < 0 else (a0 + 0.15, a1 - 0.35); up = 0xe7dcc2 if g < 0 else 0xc8b48f; f = Line((i0, V0), (i1, V0), (0, 1)); r = Line((i0, V1), (i1, V1), (0, -1)); e = Line((a0 if g < 0 else a1, V0), (a0 if g < 0 else a1, V1), (-g, 0)).shifted(0.35)
    panelled(f, [window(f, f.at(a0 + P9 * (i + 0.5), 0), 1.12, 31.2, 33.7, ROSE, 2.2) for i in range(9)], 34.3, CREAM, up)
    W_ = [way(r, r.at(a0 + P6 * 2.5, 0), 33.1, 0.4)]
    for i in (0, 1, 3, 5): W_.append(window(r, r.at(a0 + P6 * (i + 0.5), 0), 1.05, 31.2, 33.1, DUSK, 2.4))
    s = r.at(a0 + P6 * 4.5, 0); panelled(r, W_, 34.3, CREAM, up); r.block(k, 'lit wood', s - 0.62, s + 0.62, 0, 0.09, FL, 32.6, dim(TIMBER, 1.1), 'i'); cased(r, s, 1.24, FL, 32.6, 0.14, DEEP)
    for x in (-0.3, 0.3):
        for y0, y1 in ((FL + 0.2, FL + 1.1), (FL + 1.25, FL + 2.4)): r.block(k, 'lit wood', s + x - 0.23, s + x + 0.23, 0.09, 0.12, y0, y1, PLANK, 'i')
    panelled(e, [], 34.3, CREAM, up); beams(k, i0, i1, V0, V1, 34.3, TIMBER, 1.5, 'v', PLANK, 0.3, 0.22); k.box('lit wood', i0, i1, -8.55, -8.25, 33.72, 34.02, DEEP, 'lr')
    for u in np.arange(i0 + 1.9, i1, 3.6):
        for v in (-12.2, -4.6): lamp_(float(u), v, 32.7, 34.3, 7.0)


def settle(u, v0, v1, back):
    """A station bench: slats on turned iron ends, a high back."""
    l = Line((u, v0), (u, v1), (-back, 0)); L = l.L
    for i in range(4): l.block(k, 'lit wood', 0, L, 0.04 + i * 0.13, 0.15 + i * 0.13, FL + 0.42, FL + 0.46, PLANK)
    for i in range(4): l.block(k, 'lit wood', 0, L, 0.0 - i * 0.012, 0.035 - i * 0.012, FL + 0.54 + i * 0.14, FL + 0.66 + i * 0.14, PLANK)
    for s in (0.1, L / 2, L - 0.16): l.block(k, 'lit metal', s, s + 0.06, 0.0, 0.52, FL, FL + 0.42, DEEP, 'tb'); l.block(k, 'lit metal', s, s + 0.06, -0.05, 0.02, FL, FL + 1.1, DEEP, 'b')


def stove(u, v):
    """A tall stove of glazed tiles, its iron door."""
    c_ = 0x9db5a6; h = 0.55
    for y0, y1, w in ((FL, FL + 0.3, h + 0.08), (FL + 0.3, FL + 2.5, h), (FL + 2.5, FL + 2.65, h + 0.1), (FL + 2.65, FL + 3.0, h - 0.12)): k.box('lit slabs', u - w, u + w, v - w, v + w, y0, y1, c_ if w == h else dim(c_, 0.85), 'b')
    for g in (-1, 1): k.box('lit metal', u - 0.2, u + 0.2, *sorted((v + g * h, v + g * (h + 0.05))), FL + 0.55, FL + 0.95, 0x3d3a3a)
    post(u, v, 0.65, 0.65, TOP)


for u in (-22.2, -20.2, -18.2, -16.2):                                  # (the west room: benches in pairs along the windows to the square)
    settle(u - 0.03, -14.8, -11.9, 1); settle(u + 0.03, -14.8, -11.9, -1); post(u, -13.35, 0.6, 1.5, FL + 1.2)
stove(-23.4, -8.4); stove(13.2, -4.0)
l = Line((U0 + 0.35, -7.0), (U0 + 0.35, -2.2), (1, 0)); settle(U0 + 0.42, -6.9, -4.6, -1); post(U0 + 0.7, -5.75, 0.35, 1.2, FL + 1.2); plant(k, U0 + 1.0, -2.6, 1.6)
# the east room: the buffet's counter along its end wall, tables by the windows
l = Line((11.4, -14.9), (11.4, -7.0), (-1, 0)); L = l.L
l.block(k, 'lit boards', 0, L, -0.35, 0.35, FL, FL + 1.02, DEEP, 'b'); l.block(k, 'lit wood', -0.06, L + 0.06, -0.42, 0.42, FL + 1.02, FL + 1.1, PLANK); post(11.4, -10.95, 0.42, 4.05, FL + 1.3)
for i in range(7): s = 0.35 + (L - 0.7) * i / 6; l.block(k, 'lit wood', s - 0.05, s + 0.05, 0.35, 0.39, FL + 0.12, FL + 0.95, TIMBER, 'i')
for s0, s1 in ((0.6, 2.6), (4.4, 6.6)):                                  # (glass cases with buns on it)
    l.block(k, 'lit metal', s0, s1, -0.25, 0.25, FL + 1.1, FL + 1.14, BRASS); l.block(k, 'lit metal', s0, s1, -0.25, 0.25, FL + 1.52, FL + 1.56, BRASS); goods(k, l, s0 + 0.05, s1 - 0.05, 0.12, FL + 1.14, 0.14, 0.11, (0xd9a663, 0xc98a4c, 0xe9cf9a)); l.sheet(kit('near'), 'clear', s0, s1, FL + 1.14, FL + 1.52, 0x5a6f74, 0.26)
k.lathe('lit metal', 11.35, -11.2, [(0.12, FL + 1.1), (0.2, FL + 1.2), (0.24, FL + 1.55), (0.14, FL + 1.75), (0.03, FL + 1.85)], BRASS, 10)      # (a samovar)
b = Line((U1 - 0.35, -14.9), (U1 - 0.35, -6.4), (-1, 0)); shelf(k, b, 0.3, 7.6, 'drinks', 0.35, 5, FL + 0.9)
b.block(k, 'lit wood', 2.3, 5.7, 0.36, 0.42, FL + 3.25, FL + 3.85, DEEP); words(b, 4.0, FL + 3.42, 'EINELAUD', 0.3, 0xf4ead2, 0.45); H.lamps += [(12.3, v, FL + 2.7, 2.6) for v in (-13.5, -11, -8.5)]
for u in (1.4, 3.7, 6.0, 8.3): cafe(k, u, -13.6, TIMBER, 4)
plant(k, 0.3, -11.9, 1.5)
H.dig += [(H.poly.buffer(-0.3, join_style=2), FL - 0.2)]
finish(ground=29.1)
