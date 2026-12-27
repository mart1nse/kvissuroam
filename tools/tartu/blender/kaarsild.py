"""Kaarsild, the arch bridge at the foot of the Town Hall Square (1957-59, Peeter Varep; tools/tartu/README.md): one white concrete arch between two walks, thirteen flat
hangers on a low wall, dark railings, brackets under the slab, the two raised corners at the town's end.

Measured on the 2024 laser flight (the arch's top every 2 m, both walks, the railings: 7.4 m between them) and on the slanted and straight air photos; what the photographs alone show
(the wall's height, the hangers' section, the railings' pattern) is read off them. A car drives on the map's own deck (vectors.json, 'Kaarsild': its line is the measured axis) and is
stopped by the arch in the middle, so there is a way of 3.1 m on either side. The deck's old body, with an arch at each edge, is left out in src/world/decks.js."""
import math

import numpy as np

from tartu import Kit, Site, dim, mixed
import parts

parts.hold(0.6)
WHITE, SOFFIT, WALK, STEEL, STONE = 0xf3f1ec, 0xd9d6cf, 0xcdc7bd, 0x3a3b42, 0xc9c3b8
S = Site('kaarsild', (1620.6, 2765.2), 0.0)
k, f = Kit(S.y0), Kit(S.y0)
t = S.turn(k, (1592.83, 2779.22), -26.75, f); q = t.small(); P = t.P

DECK = ([-1, 0, 2, 6, 10, 16, 22, 28, 34, 40, 46, 52, 56, 60, 62, 64.2], [2.60, 2.61, 2.6, 2.6, 2.62, 2.65, 2.68, 2.69, 2.69, 2.67, 2.64, 2.61, 2.57, 2.53, 2.46, 2.36])
TOP = ([4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 57.4],
       [4.86, 5.86, 6.73, 7.52, 8.22, 8.85, 9.41, 9.89, 10.32, 10.66, 10.89, 11.05, 11.14, 11.17, 11.14, 11.06, 10.93, 10.72, 10.42, 10.03, 9.59, 9.08, 8.5, 7.88, 7.16, 6.37, 5.52, 4.88])
deck = lambda u: float(np.interp(u, *DECK))
_p = np.polyfit(np.array(TOP[0]) - 30.4, TOP[1], 4); top = lambda u: float(np.polyval(_p, u - 30.4))
thick = lambda u: 0.82 + 0.36 * (abs(u - 30.4) / 27) ** 2                          # (deeper towards its feet)
HALF, EDGE, ARCH, WALL = 3.78, 3.66, 0.62, 0.48                                     # (half widths: slab, railing's line, arch, the wall under the hangers)
L0, L1, HIGH = -0.1, 63.9, 1.08


def run(part, sec, us, col, closed=True, ends=True):
    """A body along u: sec(u) its outline [(v, y)...] seen along u, the same number of points at each."""
    R = [sec(u) for u in us]; n = len(R[0]); mid = lambda r: (sum(p[0] for p in r) / n, sum(p[1] for p in r) / n)
    for a, b, ra, rb in zip(us, us[1:], R, R[1:]):
        m = mid(ra)
        for i in range(n if closed else n - 1):
            p0, p1, r1, r0 = ra[i], ra[(i + 1) % n], rb[(i + 1) % n], rb[i]; o = (-(p1[1] - p0[1]), p1[0] - p0[0]); s = 1 if o[0] * ((p0[0] + p1[0]) / 2 - m[0]) + o[1] * ((p0[1] + p1[1]) / 2 - m[1]) > 0 else -1
            c = col(i) if callable(col) else col
            t.face(part, [(a, *p0), (a, *p1), (b, *r1), (b, *r0)], c, (-(rb[i][1] - ra[i][1]) / (b - a) * 0.0, o[0] * s, o[1] * s))
    if ends and closed:
        for u, r, s in ((us[0], R[0], -1), (us[-1], R[-1], 1)): t.face(part, [(u, *p) for p in r], col(0) if callable(col) else col, (s, 0, 0))


# ---- the slab: its walks, white edges, the girder under its middle and the brackets that carry the walks
US = list(np.linspace(L0, L1, 32))
for a, b in zip(US, US[1:]):
    for s in (-1, 1):
        for v0, v1 in ((WALL, 2.0), (2.0, EDGE - 0.12)):
            tone = 1 + 0.02 * math.sin(a * 1.7 + v0 * 3 + s); t.face('concrete', [(a, s * v0, deck(a) + 0.02), (b, s * v0, deck(b) + 0.02), (b, s * v1, deck(b) + 0.02), (a, s * v1, deck(a) + 0.02)], dim(WALK, tone), (0, 0, 1))
        for (v0, y0), (v1, y1), o in (((EDGE - 0.12, 0.02), (EDGE - 0.12, 0.1), (0, -s, 0)), ((EDGE - 0.12, 0.1), (HALF, 0.1), (0, 0, 1)), ((HALF, 0.1), (HALF, -0.34), (0, s, 0)), ((HALF, -0.34), (0.8, -0.42), (0, 0, -1)), ((0.8, -0.42), (0.7, -1.02), (0, s, 0))):
            t.face('plaster', [(a, s * v0, deck(a) + y0), (b, s * v0, deck(b) + y0), (b, s * v1, deck(b) + y1), (a, s * v1, deck(a) + y1)], SOFFIT if o[2] < 0 else WHITE, o)
    t.face('plaster', [(a, -0.7, deck(a) - 1.02), (b, -0.7, deck(b) - 1.02), (b, 0.7, deck(b) - 1.02), (a, 0.7, deck(a) - 1.02)], SOFFIT, (0, 0, -1))
GAP = 4.06; HANG = [30.4 + GAP * i for i in range(-6, 7)]
for u in HANG:
    y = deck(u)
    for s in (-1, 1):
        for e in (-1, 1): t.face('plaster', [(u + e * 0.16, s * 0.7, y - 1.0), (u + e * 0.16, s * 2.2, y - 0.78), (u + e * 0.16, s * 3.6, y - 0.44), (u + e * 0.16, s * 3.6, y - 0.36), (u + e * 0.16, s * 0.7, y - 0.4)], WHITE, (e, 0, 0))
        for (v0, y0), (v1, y1) in (((0.7, -1.0), (2.2, -0.78)), ((2.2, -0.78), (3.6, -0.44))): t.face('plaster', [(u - 0.16, s * v0, y + y0), (u + 0.16, s * v0, y + y0), (u + 0.16, s * v1, y + y1), (u - 0.16, s * v1, y + y1)], SOFFIT, (0, s * 0.3, -1))

# ---- the arch: its feet are solid blocks at the bridge's ends
AR = [4.6 + (56.2 - 4.6) * i / 34 for i in range(35)]; c = 0.07
run('plaster', lambda u: [(-ARCH, top(u) - thick(u)), (ARCH, top(u) - thick(u)), (ARCH, top(u) - c), (ARCH - c, top(u)), (-ARCH + c, top(u)), (-ARCH, top(u) - c)], AR, lambda i: SOFFIT if i == 0 else WHITE, ends=False)
for e, u0, u1, a in ((-1, 0.3, 5.0, 1), (1, 61.0, 55.8, -1)):
    lo, hi = min(u0, u1), max(u0, u1)
    t.box('plaster', lo, hi, -0.78, 0.78, deck(lo) - 0.3, 4.78, WHITE); t.box('plaster', lo - 0.06, hi + 0.06, -0.84, 0.84, 4.78, 4.88, WHITE, '')
    for s in (-1, 1): q.box('metal', (lo + hi) / 2 - 0.4, (lo + hi) / 2 + 0.4, s * 0.78, s * 0.8, deck(lo) + 0.5, deck(lo) + 1.3, 0xb9b7b2)

# ---- the wall between the walks, a pier under each hanger, the hangers with the colours that light them from below (blue at the town's end, amber at the park's)
run('plaster', lambda u: [(-WALL, deck(u) - 0.1), (WALL, deck(u) - 0.1), (WALL, deck(u) + HIGH), (-WALL, deck(u) + HIGH)], list(np.linspace(4.9, 55.9, 26)), WHITE, ends=False)
for i, u in enumerate(HANG):
    y = deck(u); h = top(u) - thick(u) * 0.9; g = i / (len(HANG) - 1); glow = mixed(0x8fb4ff, 0xffc98a, min(1, max(0, (g - 0.25) * 2)))
    t.box('plaster', u - 0.42, u + 0.42, -WALL - 0.13, WALL + 0.13, y - 0.05, y + HIGH + 0.05, WHITE)
    if h - y - HIGH < 0.35: continue
    y0 = y + HIGH + 0.05; m = min(h, y0 + 1.5)
    for a, b, tint in ((y0, y0 + (m - y0) * 0.5, 0.34), (y0 + (m - y0) * 0.5, m, 0.14), (m, h, 0)):
        if b - a > 0.02: t.box('plaster', u - 0.17, u + 0.17, -0.34, 0.34, a, b, mixed(WHITE, glow, tint), 'bt')
    for s in (-1, 1): q.box('lamp', u + s * 0.31 - 0.05, u + s * 0.31 + 0.05, -0.24, 0.24, y0, y0 + 0.05, glow, lit=True)

# ---- the railings: posts, a hand rail, bars in pairs, and between two posts a narrow frame with its cross
for s in (-1, 1):
    n = 30; us = [0.1 + 60.8 * i / n for i in range(n + 1)]
    for u in us: t.box('metal', u - 0.035, u + 0.035, s * EDGE - 0.035, s * EDGE + 0.035, deck(u) + 0.08, deck(u) + 1.12, STEEL)
    for a, b in zip(us, us[1:]):
        r = lambda y, w, kit=q: kit.bar('metal', (a, s * EDGE, deck(a) + y), (b, s * EDGE, deck(b) + y), w, w, STEEL)
        r(1.13, 0.085, t); r(0.2, 0.045, t); r(0.97, 0.032); r(0.84, 0.032); r(0.46, 0.032); r(0.33, 0.032)
        m, y = (a + b) / 2, deck((a + b) / 2)
        for e in (-0.13, 0.13): q.box('metal', m + e - 0.018, m + e + 0.018, s * EDGE - 0.018, s * EDGE + 0.018, y + 0.2, y + 1.1, STEEL)
        for e in (-1, 1): q.bar('metal', (m - 0.12 * e, s * EDGE, y + 0.47), (m + 0.12 * e, s * EDGE, y + 0.83), 0.026, 0.026, STEEL)
    for u, c in ((26.0, 0xc8463e), (34.8, 0x4f9a78)):                              # (the boats' marks: red and green boards on its side)
        q.box('paint', u - 0.42, u + 0.42, s * (HALF + 0.02), s * (HALF + 0.06), deck(u) - 0.28, deck(u) + 0.62, c, '')

# ---- its ends: the abutments, the white end blocks towards the park, the town's two raised corners behind their white walls
t.box('concrete', -2.0, 2.6, -HALF, HALF, -4.2, deck(1) - 0.36, STONE); t.box('concrete', 59.4, 63.4, -HALF, HALF, -4.2, deck(61) - 0.36, STONE)
for s in (-1, 1):
    t.box('plaster', 61.2, 63.2, s * 4.0 - 0.3, s * 4.0 + 0.3, 1.4, 3.75, WHITE); t.box('plaster', 61.14, 63.26, s * 4.0 - 0.36, s * 4.0 + 0.36, 3.75, 3.85, WHITE, '')
    A, B, U0, U1 = 3.2, 8.7, -7.8, 0.6; fl = lambda u: 2.2 + (u - U0) * 0.047
    for i in range(3):
        for j in range(2):
            u0, u1 = U0 + (U1 - U0) * i / 3, U0 + (U1 - U0) * (i + 1) / 3; v0, v1 = s * (A + (B - A) * j / 2), s * (A + (B - A) * (j + 1) / 2)
            t.face('slabs', [(u0, v0, fl(u0)), (u1, v0, fl(u1)), (u1, v1, fl(u1)), (u0, v1, fl(u0))], dim(WALK, 0.99 + 0.02 * ((i + j) % 2)), (0, 0, 1))
    t.box('plaster', U0, U1 + 0.4, s * B, s * (B + 0.4), -3.2, 3.36, WHITE); t.box('plaster', U1, U1 + 0.4, s * A, s * B, -3.2, 3.36, WHITE)
    t.box('plaster', U0 - 0.06, U1 + 0.46, s * (B - 0.06), s * (B + 0.46), 3.36, 3.46, dim(WHITE, 0.97), ''); t.box('plaster', U1 - 0.06, U1 + 0.46, s * (A - 0.1), s * (B - 0.06), 3.36, 3.46, dim(WHITE, 0.97), '')
    t.box('concrete', U0, U0 + 0.3, s * A, s * B, 1.0, fl(U0), STONE)

# ---- what a car meets
X = lambda u, v: (1592.83 + 0.89298 * u + 0.45010 * v, 2779.22 - 0.45010 * u + 0.89298 * v)
S.solid(*X(30.6, 0), -26.75, 30.3, 0.66, 3.9)
for u in (2.65, 58.4): S.solid(*X(u, 0), -26.75, 2.6, 0.8, 4.9)
for s in (-1, 1):
    S.solid(*X(62.2, s * 4.0), -26.75, 1.0, 0.34, 3.85); fl = lambda u: 2.2 + (u + 7.8) * 0.047
    S.slab([X(-7.8, s * 3.2), X(0.6, s * 3.2), X(0.6, s * 8.7), X(-7.8, s * 8.7)], [(*X(-7.8, 0), fl(-7.8)), (*X(0.6, 0), fl(0.6)), (*X(-7.8, 8.7), fl(-7.8))])
    S.solid(*X(-3.4, s * 8.9), -26.75, 4.4, 0.2, 3.4); S.solid(*X(0.8, s * 6.3), -26.75, 0.2, 2.5, 3.4)
    S.clear(X(-8, s * 3.6), X(1, s * 3.6), X(1, s * 9.2), X(-8, s * 9.2))

if __name__ == '__main__':
    k.shade(1.8, 20, 0.55, others=[f]); f.shade(0.6, 10, 0.45, others=[k])
    S.save(dict(main=k, fine=f))
