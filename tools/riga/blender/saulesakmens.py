"""Saules akmens (the Sun Stone), the bank's glass tower on Kipsala by the Vansu bridge, Riga (2004): a tall lens in plan, a second shell of glass wrapped round its river side whose
top edge climbs from the bridge up to a point 126 m over the sea, white level lines at every floor, two dark boxes afloat over the entrance.
Plan and heights are the city's own 3D model, the fronts were read off street photographs. No firm's name on it.

    /tmp/bv/bin/python tools/riga/blender/saulesakmens.py
"""
import math

from riga import M, Kit, Site, dim, mixed
import parts
from skykit import roof, shine

parts.hold(0.8)
O = (-562.0, 300.0)
S = Site('saulesakmens', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0.0, f); q = t.small()        # u east (the river's middle), v south
WHITE, PALE, SLATE, ROOF, GLASS = 0xeef2f5, 0xcdd5dc, 0x62707c, 0xb6b8bb, 0xaab8c8
G, TOP, ROW = 3.2, 99.1, 3.55
W = [(-1.24, -27.54), (-4.76, -23.89), (-7.02, -20.94), (-9.33, -16.82), (-11.09, -12.03), (-12.1, -7.0), (-12.2, -2.0), (-11.79, 1.99), (-10.81, 6.41), (-9.45, 10.12), (-7.41, 13.75), (-4.45, 18.14), (-2.1, 20.68)]        # the lens's west side, north to south
TIP = (-2.1, 28.93)
E = [TIP, (0.16, 27.25), (3.6, 24.32), (6.8, 20.8), (8.99, 17.75), (10.9, 14.5), (12.0, 12.21), (13.13, 9.24), (14.27, 5.1), (14.95, 1.4), (15.12, -2.5), (14.95, -6.6), (14.19, -11.62), (13.45, -14.28), (12.2, -17.81), (10.83, -20.62), (8.4, -24.7)]   # the shell on the river's side, south to north
I = [(5.7, 13.6), (7.12, 10.06), (8.4, 6.3), (9.42, 2.05), (9.73, -2.13), (9.62, -6.25), (8.91, -10.47), (7.74, -14.43), (6.3, -17.75), (3.8, -21.86), (1.38, -24.82), (-1.24, -27.54)]           # the lens's own east side, seen over the shell
EDGE = [(28.93, 125.9), (15.9, 102.0), (13.6, 98.6), (0.0, 79.0), (-24.7, 44.0)]                            # how high the shell stands, by v


def lin(L, x):
    for (a, p), (b, r) in zip(L, L[1:]):
        if min(a, b) - 1e-6 <= x <= max(a, b) + 1e-6: return p + (r - p) * (x - a) / (b - a)
    return L[0][1] if abs(x - L[0][0]) < abs(x - L[-1][0]) else L[-1][1]


top = lambda v: lin(EDGE, v)
inner = lambda v: lin([(b, a) for a, b in I], v)


def glass(kind, P, y0, high, size=(1.42, ROW), col=GLASS, base=G):
    """A bent wall of coated glass through the points P (left to right as seen from outside), its top at high(point)."""
    s = 0.0
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L, 0); ha, hb = high(a), high(b); ya, yb = y0(a) if callable(y0) else y0, y0(b) if callable(y0) else y0; X = lambda s_, y: (s_ / size[0], (y - base) / size[1])
        if ha > ya + 0.02 or hb > yb + 0.02: t.face('curtain ' + kind, [(*a, ya), (*b, yb), (*b, hb), (*a, ha)], col, o, False, [X(s, ya), X(s + L, yb), X(s + L, hb), X(s, ha)])
        s += L


def line(P, y, high=None, low=None, p=0.16, h=0.24, col=WHITE):
    """A white level line round the glass, cut where the wall ends."""
    n = len(P); N = []
    for i in range(n):
        d = [(-(b[1] - a[1]) / math.dist(a, b), (b[0] - a[0]) / math.dist(a, b)) for a, b in ([(P[i - 1], P[i])] if i else []) + ([(P[i], P[i + 1])] if i + 1 < n else [])]; x, z = sum(c[0] for c in d) / len(d), sum(c[1] for c in d) / len(d); N.append((x, z))
    for i in range(n - 1):
        a, b = P[i], P[i + 1]; s0, s1 = 0.0, 1.0
        for g, F in ((1, high), (-1, low)):
            if F is None: continue
            da, db = g * (F(a) - y), g * (F(b) - y)
            if da <= 0 and db <= 0: s1 = -1; break
            if da < 0: s0 = max(s0, da / (da - db))
            if db < 0: s1 = min(s1, da / (da - db))
        if s1 - s0 < 0.02: continue
        R = lambda s, e: (a[0] + (b[0] - a[0]) * s + e * (N[i][0] + (N[i + 1][0] - N[i][0]) * s), a[1] + (b[1] - a[1]) * s + e * (N[i][1] + (N[i + 1][1] - N[i][1]) * s)); o = (N[i][0] + N[i + 1][0], N[i][1] + N[i + 1][1], 0)
        t.face('concrete', [(*R(s0, p), y - h / 2), (*R(s1, p), y - h / 2), (*R(s1, p), y + h / 2), (*R(s0, p), y + h / 2)], col, o)
        for z, g, c in ((y - h / 2, -1, 0.82), (y + h / 2, 1, 1.0)): (t if g < 0 else q).face('concrete', [(*R(s0, 0), z), (*R(s1, 0), z), (*R(s1, p), z), (*R(s0, p), z)], dim(col, c), (0, 0, g))


def quad(part, a, b, y0, y1, col, T=t): L = math.dist(a, b); T.face(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], col, (-(b[1] - a[1]) / L, (b[0] - a[0]) / L, 0))


full = lambda p: TOP; high = lambda p: top(p[1]); foot = lambda p: max(G, top(p[1]) - 0.3)
glass('novira', W, G, full); glass('novira', E, G, high); glass('novira', I[:-2], foot, full); glass('novira', I[-3:], G, full)
Y = [G + ROW * i for i in range(1, 35)]
for y in Y:
    if y < TOP - 1.5: line(W, y); line(I[:-2], y, low=lambda p: foot(p) + 0.4); line(I[-3:], y)
    line(E, y, high=lambda p: high(p) - 0.3)
line(W, TOP + 0.2, h=0.9, p=0.32); line(I, TOP + 0.2, h=0.9, p=0.32)
# the shell's own edge: a white rib that climbs with it; the ribbon of slats between it and the lens
for a, b in zip(E, E[1:]):
    ya, yb = high(a), high(b); t.bar('concrete', (*a, ya + 0.1), (*b, yb + 0.1), 0.55, 0.5, WHITE)
R = [(13.6 - 0.0, 98.6)] + [(v, top(v)) for v in (12.21, 9.24, 5.1, 1.4, -2.5, -6.6, -11.62, -14.28, -17.81, -20.62, -21.8)]; out = lambda v: lin([(b, a) for a, b in E], v)
for (v0, y0), (v1, y1) in zip(R, R[1:]): t.face('panels', [(out(v0), v0, y0 - 0.25), (out(v1), v1, y1 - 0.25), (inner(v1), v1, y1 - 0.25), (inner(v0), v0, y0 - 0.25)], 0x8597a8, (0.1, -0.5, 1))
for i in range(44): v = 13.2 - 35.0 * i / 43; y = top(v); t.bar('concrete', (out(v), v, y), (inner(v) + 0.05, v, y), 0.16, 0.3, PALE)
# its north end: the glass that closes it, and the bay of glass hung there
N_ = [E[-1], (3.8, -21.86)]; glass('novira', N_, G, lambda p: 46.0); line(N_, 46.2, h=0.7); t.face('panels', [(*E[-1], 46), (out(-21.8), -21.8, 47.9), (3.8, -21.86, 47.9)], ROOF, (0, 0, 1))
B = [(9.4, -23.2), (9.4, -27.0), (2.4, -25.6), (2.4, -23.0)]; glass('sheet', B, 20.4, lambda p: 33.2); [line(B, 20.4 + ROW * i, p=0.1) for i in range(1, 4)]; line(B, 33.2, h=0.5, p=0.25); roof(t, B, 33.2, ROOF); roof(t, B, 20.4, 0x6d7780)
# the white flank of the south point, floor over floor, and the open lattice it ends in
F = [W[-1], TIP]; glass('sheet', F, G, lambda p: 101.2)
for i in range(1, 28): y = G + ROW * i; line(F, y, p=0.3, h=1.5 if y > 34 else 0.3)
def rise(v): return 114.0 + (125.9 - 114.0) * (v - 20.68) / 8.25
for i in range(7):
    v = 20.68 + 8.25 * i / 6; t.bar('concrete', (-2.1, v, 101.0), (-2.1, v, rise(v)), 0.3 if i in (0, 6) else 0.16, 0.2, WHITE)
for i in range(14):
    y = 101.4 + 1.775 * i; v = 20.68 if y < 114 else 20.68 + (y - 114.0) * 8.25 / 11.9
    if v < 28.6: t.bar('concrete', (-2.1, v, y), (-2.1, 28.9, y), 0.2, 0.22, WHITE)
t.bar('concrete', (-2.1, 20.68, 114.0), (*TIP, 125.9), 0.4, 0.4, WHITE)
for a, b in zip(E[:5], E[1:6]):                                                       # the shell's back over the roof: a pale grid
    ya, yb = high(a), high(b)
    if yb > TOP - 1: o = (b[1] - a[1], -(b[0] - a[0]), 0); t.face('panels', [(*b, TOP), (*a, TOP), (*a, ya), (*b, max(yb, TOP + 0.02))], 0xb7c6d4, o)
for i in range(1, 7):
    y = TOP + ROW * i; v = 15.9 + (y - 102.0) * 13.03 / 23.9 if y > 102 else 15.9; t.bar('concrete', (out(v) - 0.25, v, y), (-1.9, 28.4, y), 0.16, 0.2, PALE)
# the roof and what stands on it
roof(t, [*W, TIP, *E[1:6], I[0], *I[1:-1]], TOP - 0.5, ROOF)
quad('concrete', (-2.0, 20.5), (-2.0, 11.5), TOP - 0.5, 101.2, PALE)
P = [(-4.2, -13.0), (-5.8, -8.5), (-6.1, -3.5), (-5.9, 0.5), (-5.3, 3.5), (-4.0, 7.0), (2.0, 7.0), (4.2, 2.0), (4.2, -6), (2.3, -13)]; roof(t, P, 100.3, dim(ROOF, 0.95)); [quad('panels', a, b, TOP - 0.5, 100.3, PALE) for a, b in zip(P, P[1:] + P[:1])]
for u, v in ((-2.4, -10.5), (-2.4, 4.7), (0.8, -5.0), (0.8, 2.2), (2.0, -6.8)): q.box('metal', u - 0.7, u + 0.7, v - 0.7, v + 0.7, 100.3, 101.9, 0xc6ccd0)
q.tube('metal', [(1.6, 14.8, 98.8), (1.6, 14.8, 107.3)], 0.09, 0xe6eaed, 5)

# ------------------------------------------------------------------ its foot
# the wing of glass to the west
P = [(-10.6, -13.8), (-28.47, -2.09), (-25.3, -2.09), (-22.7, 1.88), (-18.3, -1.05), (-12.2, -1.93)]; glass('novira', P, lambda p: 10.0, lambda p: 32.6, base=G)
for i in range(3, 9): line(P, G + ROW * i, high=lambda p: 32.4, p=0.12)
line(P, 32.7, h=0.6, p=0.3); roof(t, [P[0], P[1], P[2], P[3], P[4], P[5]], 32.5, ROOF)
glass('podium', P[:4], G, lambda p: 10.0, (1.5, 3.4)); glass('podium', P[3:], G, lambda p: 10.0, (1.5, 3.4))
# the low house along its south-west side
C = [(-18.47, -1.0), (-2.1, 23.38)]; glass('novira', C, G, lambda p: 16.0); quad('panels', *C, 16.0, 19.7, SLATE); line(C, 19.8, h=0.4, p=0.25); roof(t, [C[0], C[1], (-2.1, 20.68), (-7.41, 13.75), (-12.0, 0.0)], 19.6, ROOF); quad('panels', C[1], (-2.1, 20.6), G, 19.7, SLATE)


def slate(P, y0, y1, shut=()):
    """A dark box afloat: boards of slate all round, laid level; its underside pale and lit."""
    n = len(P)
    for i in range(n):
        if i in shut: continue
        a, b = P[i], P[(i + 1) % n]; quad('panels', a, b, y0, y1, SLATE); L = math.dist(a, b); o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); m = 8
        for j in range(1, m): y = y0 + (y1 - y0) * j / m; q.face('concrete', [(a[0] + o[0] * 0.05, a[1] + o[1] * 0.05, y - 0.05), (b[0] + o[0] * 0.05, b[1] + o[1] * 0.05, y - 0.05), (b[0] + o[0] * 0.05, b[1] + o[1] * 0.05, y + 0.05), (a[0] + o[0] * 0.05, a[1] + o[1] * 0.05, y + 0.05)], dim(SLATE, 1.35), (*o, 0))
        quad('concrete', a, b, y1, y1 + 0.18, 0x7b8791)
    roof(t, P, y1 + 0.1, 0x77818a)
    for i in range(1, n - 1): t.face('concrete', [(*P[0], y0), (*P[i], y0), (*P[i + 1], y0)], 0xc9cdd0, (0, 0, -1))


BW = [(-5.2, -23.8), (-30.3, -18.28), (-22.1, -6.39), (-10.6, -13.8)]; slate(BW, 10.2, 19.7, (3,))
BE = [(17.9, -3.2), (12.5, -27.7), (1.2, -25.25), (4.0, -21.6), (14.9, -5.0)]; slate(BE, 10.2, 19.7, (2, 3))
# under them the glass halls, set back, and the doors
HW = [(-6.4, -21.6), (-25.4, -17.4), (-20.6, -8.0)]; glass('shopglass', HW, G, lambda p: 10.3, (1.6, 3.4)); HE = [(16.4, -4.4), (11.9, -25.0), (3.0, -22.9)]; glass('shopglass', HE, G, lambda p: 10.3, (1.6, 3.4)); quad('granite', (14.9, -4.4), (16.4, -4.4), G, 10.2, 0x9aa0a6)
for a, b in ((HW[0], HW[1]), (HW[1], HW[2]), (HE[0], HE[1])):
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1], d[0]); n = max(2, round(L / 6.0))
    for i in range(n + 1): x = (a[0] + d[0] * L * i / n + o[0] * 0.5, a[1] + d[1] * L * i / n + o[1] * 0.5); t.k.lathe('concrete', *t.P(*x), [(0.28, G), (0.28, 10.2)], WHITE, 8, cap=False)
    for i in range(n): x = (a[0] + d[0] * L * (i + 0.5) / n + o[0] * 1.6, a[1] + d[1] * L * (i + 0.5) / n + o[1] * 1.6); q.box('lamp', x[0] - 0.35, x[0] + 0.35, x[1] - 0.35, x[1] + 0.35, 10.1, 10.18, 0xffe6c2, 't')
a, b = HW[0], HW[1]; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); D = t.turn((a[0] + d[0] * 9.5, a[1] + d[1] * 9.5), math.degrees(math.atan2(d[1], d[0]))); D.box('concrete', -3.4, 3.4, 0, 1.9, 7.3, 7.6, WHITE, ''); D.box('concrete', -3.4, -3.15, 0, 1.9, G, 7.3, WHITE, 'b'); D.box('concrete', 3.15, 3.4, 0, 1.9, G, 7.3, WHITE, 'b')
for x in (-2.1, 0.0, 2.1): D.small().box('concrete', x - 1.02, x + 1.02, 1.5, 1.58, G, 7.3, 0x3b444c, 'b'); shine(D, 'shopglass', (x - 0.92, 1.6), (x + 0.92, 1.6), 4.4, 7.1, (0.92, 2.7)); [D.small().box('metal', x + g * 0.14 - 0.02, x + g * 0.14 + 0.02, 1.62, 1.7, 5.0, 6.2, 0xe0e4e6) for g in (-1, 1)]

try: S.house(417, -565, 300, hide=True, r=50)
except Exception as e: print('WARNING: the map has no such house now:', e)
k.shade(2.6, 14, 0.5, others=[f]); f.shade(0.8, 8, 0.5, others=[k])
S.save(dict(main=k, fine=f))
