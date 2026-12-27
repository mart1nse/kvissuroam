"""Inside Tartu's railway station (Vaksali 6, 1877): up the steps under the porch into the plastered middle hall, through it onto the first platform, or
through an arch into the waiting room on either side and out to the platform from there (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every
city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan"). Its outside is vaksal.py's, in the same
frame (u along the tracks towards Valga, v over them, + to the tracks).
Known: where the doors stand (the middle bay has one to the square and one to the platform, each wing two to the platform), every window, how high the storeys
are; and the middle hall as photographs of its opening in 2012 have it (postimees.ee/908286): cool grey plaster, three cream mouldings with their teeth, the fields
painted between the upper windows, the grey ceiling with its cream lines, the gilt chandelier of white globes, the arched recesses in its sides, the shutter over
a counter, the oak doors in a pale portal, the clock. No floor plan or picture of the wings was found: that each is one room, their colours, the benches, the
stoves, the buffet, and every floor, are made up. The doors are 3 m wide (1.9 and 1.3 in life), or no car would pass.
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
parts.hold(0.45)                                                        # (its own cool grey, not the town's pastel)
WALL, FIELD, LINE, CEIL, WHITISH, OAK, TEAL = 0xa7aab6, 0x858896, 0xf0e2b6, 0x8f8780, 0xecebe6, 0x9a6237, 0x9cb4ab
TIMBER, DEEP, PLANK, TA, TB, BRASS = 0x8d6748, 0x6b4b36, 0xb98f66, 0xcfc8be, 0x9a9592, 0xc6a052
k = kit('in'); TOP = 37.0; V0, V1 = -15.25, -1.75; LR = 'lit render'
MID = box(C0, -16.1, C1, -1.3).union(box(SM - 2, -16.5, SM + 2, -0.9)); HIGH = 38.7
foyer = box(C0, -17, C1, -13.2).intersection(MID); drop = lambda u, v: FL + (FP - FL) * max(0.0, (-13.2 - v) / 3.3)
check = lambda i, j: TA if (i + j) % 2 else TB
hall(foyer, 'lit slabs', check, None, size=0.6, plane=lambda u, v: FL + (FP - FL) * (-13.2 - v) / 3.3, cy=HIGH); hall(MID.difference(foyer), 'lit slabs', check, None, size=0.6, cy=HIGH)
WEST, EAST = box(U0, -15.6, C0, -1.4), box(C1, -15.6, U1, -1.4)
for q in (WEST, EAST): hall(q, 'lit boards', lambda i, j: dim(PLANK, 0.9 + 0.16 * ((i * 5 + j * 3) % 4) / 3), None, size=1.3)
shine((C0, -13.2, C1, -1.4), HIGH, k=0.5, blur=5); shine((U0, -15.4, C0 - 0.2, -1.5), 34.3, k=0.3, blur=7); shine((C1 + 0.2, -15.4, U1, -1.5), 34.3, k=0.3, blur=7)


def runs(L, holes, y):
    """What is left of a wall's length at the height y between its openings."""
    x, R = 0.0, []
    for a, b in sorted((g.bounds[0], g.bounds[2]) for g in holes if g.bounds[1] < y < g.bounds[3]) + [(L, L)]:
        if a - x > 0.1: R.append((x, a))
        x = max(x, b)
    return R


def mould(l, y, h, out, holes=(), teeth=0.0):
    """A cream moulding in two steps, a row of teeth under it where it has one."""
    for a, b in runs(l.L, holes, y + h / 2):
        l.block(k, LR, a, b, 0, out * 0.55, y, y + h * 0.5, dim(LINE, 0.95), 'iaz'); l.block(k, LR, a, b, 0, out, y + h * 0.5, y + h, LINE, 'iaz')
        if teeth:
            n = max(2, round((b - a) / (teeth * 2)))
            for i in range(n): x = a + (b - a) * (i + 0.5) / n; l.block(k, LR, x - teeth / 2, x + teeth / 2, 0, out * 0.75, y - teeth, y, LINE, 'it')


def thin(l, s0, s1, y0, y1, w=0.035, corner=True, o=0.012, col=LINE):
    """A field painted on a wall: a thin cream line round it, a small white flower in each corner."""
    for q in ((s0, s1, y0, y0 + w), (s0, s1, y1 - w, y1), (s0, s0 + w, y0 + w, y1 - w), (s1 - w, s1, y0 + w, y1 - w)): l.sheet(k, LR, *q, col, o)
    if corner:
        for x, g in ((s0, 1), (s1, -1)):
            for y, h in ((y0, 1), (y1, -1)):
                c, e = x + g * 0.16, y + h * 0.16
                for a in (45, 0, 90): t = math.radians(a); X, Y = math.cos(t) * g * 0.13, math.sin(t) * h * 0.13; m = (-math.sin(t) * 0.022, math.cos(t) * 0.022); k.face(LR, [l.P(c - m[0], o, e - m[1]), l.P(c + X - m[0], o, e + Y - m[1]), l.P(c + X + m[0], o, e + Y + m[1]), l.P(c + m[0], o, e + m[1])], 0xf4f2ea, l.N)


def plaster(l, holes, y1, wall_=WALL, low=None, split=None):
    """A wall of smooth plaster on a dark foot; below `split` in the colour `low`."""
    gone = unary_union(holes) if holes else Polygon(); L = l.L; split = split or FL + 1.0
    plate(k, l, rect(0, L, FL - 0.05, split).difference(gone), LR, low or wall_, 1.7); plate(k, l, rect(0, L, split, y1).difference(gone), LR, wall_, 1.7)
    for a, b in runs(L, holes, FL + 0.3): l.block(k, 'lit wood', a, b, 0, 0.04, FL - 0.05, FL + 0.17, FIELD, 'iazb')


def window(l, s, w, y0, y1, sky, power, rise=0.0, warm=False):
    q = pane(k, l, s, w, y0, y1, rise, 'seg' if rise else None, 0.32, LR, WALL if not warm else warm, 2, 0.62, sky, power, WHITISH); d = 0.32
    for x in (s - w / 2, s + w / 2 - 0.07): l.block(k, LR, x, x + 0.07, -d, -d + 0.1, y0, y1 - rise, WHITISH, 'itb')
    l.block(k, 'lit wood', s - w / 2 - 0.06, s + w / 2 + 0.06, -0.05, 0.12, y0 - 0.06, y0, WHITISH, 'i'); return q


def radiator(l, s, w, y=None):
    y = FL if y is None else y; n = round(w / 0.075)
    for i in range(n): x = s - w / 2 + w * (i + 0.5) / n; l.block(k, LR, x - 0.024, x + 0.024, 0.05, 0.17, y + 0.14, y + 0.78, WHITISH, 'i')
    l.block(k, LR, s - w / 2, s + w / 2, 0.08, 0.13, y + 0.2, y + 0.72, dim(WHITISH, 0.8), 'i')


def way(l, s, y1, deep, y0=FL):
    """A doorway: its oak doors stand open against its sides, a row of panes over it, a pale portal round it with a globe on either side."""
    P = head(s, WAY, y0 - 0.05, y1, 0, None); edge(k, l, P, -deep, 0, LR, WHITISH); a, b = s - WAY / 2, s + WAY / 2
    for x0, x1, g in ((a, a + 0.05, 'a'), (b - 0.05, b, 'z')): l.block(k, 'lit wood', x0, x1, -deep, -0.06, y0, y1 - 0.42, OAK, g + 'b')
    for x, g in ((a + 0.051, 1), (b - 0.051, -1)):
        for i in range(2):
            o0, o1 = -deep + 0.08 + (deep - 0.22) * i / 2, -deep + 0.02 + (deep - 0.22) * (i + 1) / 2
            for y2, y3, part, col in ((y0 + 0.2, y0 + 1.0, 'lit wood', dim(OAK, 0.82)), (y0 + 1.15, y0 + 1.7, 'lit render', 0xb9c7d4), (y0 + 1.76, y0 + 2.2, 'lit render', 0xb9c7d4)): k.face(part, [l.P(x, o0, y2), l.P(x, o1, y2), l.P(x, o1, y3), l.P(x, o0, y3)], col, (l.d[0] * g, l.d[1] * g, 0))
    l.block(k, 'lit wood', a, b, -deep + 0.02, -deep + 0.12, y1 - 0.42, y1 - 0.34, OAK); l.block(k, 'lit wood', a, b, -deep + 0.02, -deep + 0.12, y1 - 0.06, y1, OAK, 'azt')
    for i in range(7): x = a + 0.03 + (WAY - 0.06) * i / 6; l.block(k, 'lit wood', x - 0.03, x + 0.03, -deep + 0.02, -deep + 0.12, y1 - 0.34, y1 - 0.06, OAK, 'tb')
    l.sheet(k, 'lamp', a, b, y1 - 0.34, y1 - 0.06, DUSK, -deep + 0.05, True)
    for x0, x1 in ((a - 0.3, a), (b, b + 0.3)): l.block(k, LR, x0, x1, 0, 0.1, y0, y1 + 0.3, WHITISH, 'ib')
    l.block(k, LR, a - 0.36, b + 0.36, 0, 0.15, y1 + 0.3, y1 + 0.4, WHITISH, 'i'); l.block(k, LR, a, b, 0, 0.1, y1, y1 + 0.3, WHITISH, 'iaz')
    for x in (a - 0.52, b + 0.52): ball(l, x, y1 + 0.02)
    return Polygon(P)


def ball(l, s, y, power=1.6):
    """A small white globe on the wall."""
    u, v = l.p(s, 0.17); l.block(k, 'lit metal', s - 0.03, s + 0.03, 0, 0.17, y - 0.17, y - 0.12, BRASS, 'i'); n = len(k.f); k.lathe('lamp', u, v, [(0.03, y - 0.13), (0.09, y - 0.07), (0.115, y), (0.08, y + 0.08), (0.02, y + 0.115)], 0xfff1d8, 8)
    for f in k.f[n:]: f.lit = True
    H.lamps.append((*l.p(s, 0.4), y, power))


def framed(poly_, y, a, b, col=CEIL, rim=True):
    """A flat ceiling with cream lines on it: a field in the middle, a long one along each side, their ends cut slantwise."""
    tiles(k, LR, poly_, y, 2.0, col, -1); u0, v0, u1, v1 = poly_.bounds; w = 0.045; z = y - 0.012
    def loop(P):
        n = len(P)
        for i in range(n):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]; d = math.hypot(x1 - x0, y1 - y0); e = (-(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2); m = max(1, round(d / 3))
            for j in range(m):
                q, r = [(x0 + (x1 - x0) * t / m, y0 + (y1 - y0) * t / m) for t in (j, j + 1)]; k.face(LR, [(q[0] - e[0], q[1] - e[1], z), (r[0] - e[0], r[1] - e[1], z), (r[0] + e[0], r[1] + e[1], z), (q[0] + e[0], q[1] + e[1], z)], LINE, (0, 0, -1))
    c = b + 0.22; loop([(u0 + c, v0 + c), (u1 - c, v0 + c), (u1 - c, v1 - c), (u0 + c, v1 - c)])
    if rim:
        g = 0.12
        for P in ([(u0 + a + g, v0 + a), (u1 - a - g, v0 + a), (u1 - b - g, v0 + b), (u0 + b + g, v0 + b)], [(u0 + a, v0 + a + g), (u0 + b, v0 + b + g), (u0 + b, v1 - b - g), (u0 + a, v1 - a - g)]):
            loop(P); loop([(u0 + u1 - x, v0 + v1 - y_) for x, y_ in P])


def lustre5(u, v, y, r, up, n=5, power=26.0):
    """The gilt chandelier of white glass globes on its long white rod."""
    k.bar(LR, (u, v, y + 1.0), (u, v, up), 0.05, 0.05, WHITISH, 'az'); k.lathe('lit metal', u, v, [(0.02, y - 0.42), (0.1, y - 0.3), (0.05, y - 0.2), (0.17, y - 0.06), (0.2, y + 0.06), (0.07, y + 0.22), (0.12, y + 0.42), (0.05, y + 0.6), (0.09, y + 0.85), (0.16, y + 0.95), (0.02, y + 1.05)], BRASS, 10)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; c, s = math.cos(a), math.sin(a); P = [(u + c * q, v + s * q, y + h) for q, h in ((0.1, 0.05), (r * 0.35, -0.2), (r * 0.7, -0.22), (r * 0.95, -0.05), (r, 0.14))]
        for p0, p1 in zip(P, P[1:]): k.bar('lit metal', p0, p1, 0.05, 0.05, BRASS, 'az')
        k.bar('lit metal', (u + c * 0.08, v + s * 0.08, y + 0.4), (u + c * r * 0.6, v + s * r * 0.6, y - 0.1), 0.03, 0.03, BRASS, 'az'); k.lathe('lit metal', u + c * r, v + s * r, [(0.05, y + 0.1), (0.15, y + 0.2), (0.14, y + 0.27)], BRASS, 9)
        m = len(k.f); k.lathe('lamp', u + c * r, v + s * r, [(0.12, y + 0.26), (0.23, y + 0.38), (0.27, y + 0.52), (0.21, y + 0.68), (0.08, y + 0.77)], 0xfff1d8, 11)
        for f in k.f[m:]: f.lit = True
    H.lamps.append((u, v, y - 0.75, power * 0.5)); H.lamps.append((u, v, y + 1.25, power * 0.5))


def words(l, s, y, text, h, col, o=0.05): letters(k, l, s, y, text, h, col, o, 'lit render')
def lamp_(u, v, y, up, power=6.0, r=0.2):
    """A globe of milk glass on a brass rod."""
    k.bar('lit metal', (u, v, y + r * 1.8), (u, v, up), 0.035, 0.035, BRASS, 'az'); k.lathe('lamp', u, v, [(0.03, y), (r * 0.8, y + r * 0.35), (r, y + r), (r * 0.7, y + r * 1.7), (0.05, y + r * 1.95)], 0xffedcb, 10); H.lamps.append((u, v, y - 0.1, power))
def clock(l, s, y, r):
    for r_, col, o in ((r, 0x3a3634, 0.05), (r * 0.9, 0xfaf8f0, 0.07)): [k.face(LR, [l.P(s, o, y)] + [l.P(s + r_ * math.cos(math.pi * (i + j) / 10), o, y + r_ * math.sin(math.pi * (i + j) / 10)) for j in (0, 1)], col, l.N) for i in range(20)]
    for i in range(12): t = math.pi * i / 6; a, b = r * 0.7, r * 0.84; q = [l.P(s + math.sin(t) * x + math.cos(t) * e, 0.08, y + math.cos(t) * x - math.sin(t) * e) for x, e in ((a, -r * 0.03), (b, -r * 0.03), (b, r * 0.03), (a, r * 0.03))]; k.face(LR, q, 0x2c2a2a, l.N)
    for t, l_, w in ((5.55, r * 0.45, 0.03), (5.0, r * 0.68, 0.02)): k.bar(LR, l.P(s, 0.09, y), l.P(s + math.sin(t) * l_, 0.09, y + math.cos(t) * l_), w, w, 0x2c2a2a)


# ---------------------------------------------------------------- the middle hall, as high as the house (as the photographs of its opening in 2012 show it)
YA, YB, YC, YD = 33.68, 34.42, 35.55, 38.12                             # (the three cream mouldings over one another, the cornice under the ceiling)
sq = Line((C0 + 0.15, V0 - 0.5), (C1 - 0.15, V0 - 0.5), (0, 1)); pl = Line((C0 + 0.15, V1 + 0.1), (C1 - 0.15, V1 + 0.1), (0, -1))
for l, y0, sky, deep in ((sq, FP, ROSE, 0.75), (pl, FL, DUSK, 0.75)):
    m = l.at(SM, 0); W_ = [way(l, m, 33.1, deep, y0)] + [window(l, l.at(SM + g * 2.98, 0), 1.1, 31.1, 33.2, sky, 3.0, 0.14) for g in (-1, 1)] + [window(l, l.at(SM + g * 2.98, 0), 1.0, 35.98, 37.72, sky, 3.5) for g in (-1, 1)] + [window(l, m, 1.0, 35.98, 37.72, sky, 3.5)]
    plaster(l, W_, HIGH); L = l.L
    for g in (-1, 1): radiator(l, l.at(SM + g * 2.98, 0), 1.0, y0); thin(l, m + g * 1.49 - 0.68, m + g * 1.49 + 0.68, 36.02, 37.78)
    for q in (-2.95, 0, 2.95): l.sheet(k, LR, m + q - 0.95, m + q + 0.95, 34.82, 35.36, dim(FIELD, 1.06), 0.006); thin(l, m + q - 0.95, m + q + 0.95, 34.82, 35.36, 0.022, False, 0.012, 0xd9d4c4)
    clock(l, m, 34.03, 0.24)
ARCH, AV = 5.2, -8.4
for u, g in ((C0, 1), (C1, -1)):
    a = Line((u + 0.15 * g, V0 - 0.5), (u + 0.15 * g, V1 + 0.1), (g, 0)); b = Line((u - 0.15 * g, V0), (u - 0.15 * g, V1), (-g, 0)); s = a.at(u, AV); L = a.L
    q = head(s, ARCH, FL - 0.05, 33.5, 1.0, 'seg'); edge(k, a, q, -0.3, 0, LR, FIELD); cut = [Polygon(q)]; tint = TEAL if g > 0 else 0xd8c9a2
    for v in (-13.6, -3.55):                                             # (an arched recess on either side of the opening: a shutter and its counter, or a window)
        c, w = a.at(u, v), 2.0; P = head(c, w, FL + 1.0, 32.85, 0.45, 'seg'); cut.append(Polygon(P)); edge(k, a, P, -0.13, 0, LR, FIELD, foot=True); y0 = FL + 1.0
        if g > 0:
            for i in range(30):
                y = y0 + i * 0.075
                for y2, y3, col, o in ((y, y + 0.05, 0xb9b4b0, -0.115), (y + 0.05, y + 0.075, 0x8b8784, -0.125)): plate(k, a, Polygon(P).intersection(rect(0, L, y2, y3)), LR, col, 2.2, o)
            a.block(k, 'lit wood', c - 1.12, c + 1.12, -0.1, 0.34, y0 - 0.07, y0, 0x4f3524, 'i'); post(u + 0.32 * g, v, 0.17, 1.12, y0)
            for x in (-0.95, 0.95): a.block(k, 'lit wood', c + x - 0.04, c + x + 0.04, 0, 0.26, y0 - 0.32, y0 - 0.07, 0x4f3524, 'it')
        else:
            y_ = lambda _, y: mixed(mixed(DUSK, ROSE, 0.4), 0xffffff, 0.15 + 0.1 * (y - y0)); plate(k, a, Polygon(P), 'lamp', y_, 3.0, -0.12, True, 2.0); H.lamps.append((*a.p(c, 0.4), 32.0, 3.0))
            for x in (-w / 2 + 0.05, 0, w / 2 - 0.05, -w / 4, w / 4): a.block(k, LR, c + x - 0.04, c + x + 0.04, -0.12, -0.04, y0, 32.42 if abs(x) > 0.6 else 32.8, WHITISH, 'itb')
            for y in (y0 + 0.02, y0 + 1.3): a.block(k, LR, c - w / 2, c + w / 2, -0.12, -0.03, y - 0.04, y + 0.05, WHITISH, 'iaz')
            a.block(k, 'lit wood', c - 1.08, c + 1.08, -0.1, 0.12, y0 - 0.06, y0, WHITISH, 'i'); radiator(a, c, 1.5)
    R = unary_union(cut); plaster(a, cut, HIGH, WALL); plate(k, a, rect(0, L, FL + 0.17, YA).difference(R), LR, FIELD, 1.7, 0.008)
    for P, w, y1, r in [(s, ARCH, 33.5, 1.0)] + [(a.at(u, v), 2.0, 32.85, 0.45) for v in (-13.6, -3.55)]:
        o, i = Polygon(head(P, w + 0.18, FL + 0.17, y1 + 0.09, r + 0.02, 'seg')), Polygon(head(P, w + 0.1, FL, y1 + 0.05, r + 0.01, 'seg')); plate(k, a, o.difference(i), LR, LINE, 1.6, 0.014)
    for x in (0.28, s - ARCH / 2 - 0.5, s + ARCH / 2 + 0.5, L - 0.28):   # (the flat pale pilasters between them)
        a.block(k, LR, x - 0.27, x + 0.27, 0, 0.07, FL, YA, WALL, 'ib'); a.block(k, LR, x - 0.33, x + 0.33, 0, 0.11, YA - 0.2, YA, WALL, 'i')
    for x in (s - ARCH / 2 - 0.5, s + ARCH / 2 + 0.5): ball(a, x, 33.05, 2.0)
    for i in range(3): x0, x1 = 0.35 + (L - 0.7) * i / 3 + 0.12, 0.35 + (L - 0.7) * (i + 1) / 3 - 0.12; thin(a, x0, x1, 36.02, 37.85); a.sheet(k, LR, x0 + 0.5, x1 - 0.5, 34.82, 35.36, dim(FIELD, 1.06), 0.006); thin(a, x0 + 0.5, x1 - 0.5, 34.82, 35.36, 0.022, False, 0.012, 0xd9d4c4)
    r = head(b.at(u, AV), ARCH, FL - 0.05, 33.5, 1.0, 'seg'); plaster(b, [Polygon(r)], 34.3, tint); plate(k, b, Polygon(head(b.at(u, AV), ARCH + 0.18, FL + 0.17, 33.59, 1.02, 'seg')).difference(Polygon(head(b.at(u, AV), ARCH + 0.06, FL, 33.53, 1.0, 'seg'))), LR, LINE, 1.6, 0.012)
    mould(b, 34.02, 0.28, 0.2, (), 0.1)
    for x, y in ((V0 - 0.5, AV - ARCH / 2), (AV + ARCH / 2, V1 + 0.1)): both((u, x), (u, y), (1, 0), TOP)
    for v in (AV - ARCH / 2 - 0.1, AV + ARCH / 2 + 0.1): post(u, v, 0.16, 0.12, TOP)
    for y, h, o, t in ((YA, 0.12, 0.1, 0), (YB, 0.2, 0.16, 0.075), (YC, 0.24, 0.16, 0), (YD, 0.5, 0.42, 0.17)): mould(a, y, h, o, (), t)
for l in (sq, pl):
    for y, h, o, t in ((YA, 0.12, 0.1, 0), (YB, 0.2, 0.16, 0.075), (YC, 0.24, 0.16, 0), (YD, 0.5, 0.42, 0.17)): mould(l, y, h, o, (), t)
framed(box(C0 + 0.15, V0 - 0.5, C1 - 0.15, V1 + 0.1), HIGH, 0.75, 1.5)
lustre5(SM, AV, 35.6, 0.95, HIGH); H.lamps += [(SM, v, 34.6, 5.0) for v in (-13.0, -4.0)]
bench(k, C1 - 0.6, -12.0, (0, 1), 1.0, TIMBER)

# ---------------------------------------------------------------- the two wings (no picture of them was found: the middle hall's plaster, lines and windows again, lower)
P9, P6 = 14.9 / 9, 14.9 / 6
for a0, a1, g in ((U0, C0, -1), (C1, U1, 1)):
    i0, i1 = (a0 + 0.35, a1 - 0.15) if g < 0 else (a0 + 0.15, a1 - 0.35); up = TEAL if g < 0 else 0xd8c9a2; f = Line((i0, V0), (i1, V0), (0, 1)); r = Line((i0, V1), (i1, V1), (0, -1)); e = Line((a0 if g < 0 else a1, V0), (a0 if g < 0 else a1, V1), (-g, 0)).shifted(0.35)
    plaster(f, [window(f, f.at(a0 + P9 * (i + 0.5), 0), 1.1, 31.2, 33.5, ROSE, 2.2, 0.14, up) for i in range(9)], 34.3, up)
    for i in range(0, 9, 2): radiator(f, f.at(a0 + P9 * (i + 0.5), 0), 0.95)
    W_ = [way(r, r.at(a0 + P6 * 2.5, 0), 33.1, 0.4)]
    for i in (0, 1, 3, 5): W_.append(window(r, r.at(a0 + P6 * (i + 0.5), 0), 1.05, 31.2, 33.1, DUSK, 2.4, 0.14, up)); radiator(r, r.at(a0 + P6 * (i + 0.5), 0), 0.95)
    s = r.at(a0 + P6 * 4.5, 0); plaster(r, W_, 34.3, up); r.block(k, 'lit wood', s - 0.62, s + 0.62, 0, 0.07, FL, 32.6, OAK, 'i')
    for x in (-0.7, 0.7): r.block(k, LR, s + x - 0.08, s + x + 0.08, 0, 0.1, FL, 32.7, WHITISH, 'ib')
    r.block(k, LR, s - 0.82, s + 0.82, 0, 0.13, 32.6, 32.78, WHITISH, 'i')
    for x in (-0.3, 0.3):
        for y0, y1, col in ((FL + 0.2, FL + 1.1, dim(OAK, 0.85)), (FL + 1.25, FL + 2.4, dim(OAK, 0.85))): r.block(k, 'lit wood', s + x - 0.23, s + x + 0.23, 0.07, 0.09, y0, y1, col, 'i')
    plaster(e, [], 34.3, up); [thin(e, 0.4 + (e.L - 0.8) * i / 3 + 0.15, 0.4 + (e.L - 0.8) * (i + 1) / 3 - 0.15, 31.2, 33.4) for i in range(3)]
    for l in (f, r, e): mould(l, 34.02, 0.28, 0.2, (), 0.1)
    framed(box(i0, V0, i1, V1), 34.3, 0.55, 1.15, 0xe4ded0)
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
for u in (1.4, 3.7, 6.0, 8.3): cafe(k, u, -13.0, TIMBER, 4)
plant(k, 0.3, -11.9, 1.5)
H.dig += [(H.poly.buffer(-0.3, join_style=2), FL - 0.2)]
finish(ground=29.1)
