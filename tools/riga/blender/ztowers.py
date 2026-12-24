"""The Z-Towers in Pardaugava, Riga: two round towers of blue green glass (offices 130 m and flats 124 m over the sea, finished 2022 to 2024), blades of glass up every joint of
their panes, open crowns, a bent sheet of glass between them and a dark glazed house of shops round their feet.
Plan and heights are the city's own 3D model, the fronts were read off street photographs.

    /tmp/bv/bin/python tools/riga/blender/ztowers.py
"""
import math

from riga import M, Kit, Site, dim, mixed
import parts
from skykit import roof, shine

parts.hold(0.8)
O = (-1120.0, 480.0)
S = Site('ztowers', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0.0, f); q = t.small()        # u east, v south
FIN, PALE, DARK, ROOF, GLASS = 0xd3e0e3, 0xc6cfd4, 0x4c5861, 0xaeb0b3, 0xb4c2cc
G, BAND, FLAT, ROW = 3.0, 30.9, 36.2, 3.62


def wall(kind, P, y0, y1, size, col=GLASS, closed=False, T=t, off=0.0):
    """Coated glass through the points P, left to right as seen from outside; its panes are counted on round the bends."""
    s = off
    for a, b in zip(P, P[1:] + P[:1] if closed else P[1:]): shine(T, kind, a, b, y0, y1, (math.dist(a, b) if size[0] is None else size[0], size[1]), col, uv0=(s, 0)); s += 1 if size[0] is None else math.dist(a, b) / size[0]


def quad(part, a, b, y0, y1, col, T=t): L = math.dist(a, b); T.face(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], col, (-(b[1] - a[1]) / L, (b[0] - a[0]) / L, 0))


ring = lambda c, r, n, h=0.0: [(c[0] + r * math.sin(2 * math.pi * (i + h) / n), c[1] + r * math.cos(2 * math.pi * (i + h) / n)) for i in range(n)]        # (from the south eastwards: left to right as seen from outside)


def tower(c, R, n, top, r2, top2, skip):
    P = ring(c, R, n); foot = 4.6
    wall('radisson', P, foot + G, BAND, (None, 4.66), GLASS, True); wall('radisson', P, BAND, FLAT, (None, 5.3), 0x8f8a84, True); wall('radisson', P, FLAT, top - 4.2, (None, (top - 4.2 - FLAT) / round((top - 4.2 - FLAT) / ROW)), GLASS, True)
    wall('shopglass', ring(c, R - 0.5, n // 2), G, G + foot, (2.4, 3.4), GLASS, True)
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        t.face('concrete', [(*a, foot + G), (*b, foot + G), (c[0] + (b[0] - c[0]) * (1 - 0.8 / R), c[1] + (b[1] - c[1]) * (1 - 0.8 / R), foot + G), (c[0] + (a[0] - c[0]) * (1 - 0.8 / R), c[1] + (a[1] - c[1]) * (1 - 0.8 / R), foot + G)], DARK, (0, 0, -1))
        d = ((a[0] - c[0]) / R, (a[1] - c[1]) / R); s = (-d[1], d[0]); x = lambda e: (a[0] + d[0] * e, a[1] + d[1] * e)
        for g in (1, -1): t.face('concrete', [(*x(0), foot + G), (*x(0.34), foot + G), (*x(0.34), top), (*x(0), top)], FIN if g > 0 else dim(FIN, 0.92), (s[0] * g, s[1] * g, 0))
        q.face('concrete', [(x(0.34)[0] - s[0] * 0.035, x(0.34)[1] - s[1] * 0.035, foot + G), (x(0.34)[0] + s[0] * 0.035, x(0.34)[1] + s[1] * 0.035, foot + G), (x(0.34)[0] + s[0] * 0.035, x(0.34)[1] + s[1] * 0.035, top), (x(0.34)[0] - s[0] * 0.035, x(0.34)[1] - s[1] * 0.035, top)], FIN, (*d, 0))
        for y, h in ((top - 4.2, 0.22), (top - 2.1, 0.1), (top - 0.15, 0.2), (BAND, 0.24), (FLAT, 0.24)):              # the crown's rings, the lines over and under the engines' floor
            e = 0.06; A, B = x(e), (b[0] + (b[0] - c[0]) / R * e, b[1] + (b[1] - c[1]) / R * e); quad('concrete', A, B, y - h / 2, y + h / 2, PALE)
            if y > top - 4: quad('concrete', B, A, y - h / 2, y + h / 2, PALE)
    m = round((top - 4.2 - FLAT) / ROW)                                                # each floor's pale double line, from near only
    for i in range(1, m):
        y = FLAT + (top - 4.2 - FLAT) * i / m
        for a, b in zip(P, P[1:] + P[:1]): x = lambda p: (p[0] + (p[0] - c[0]) / R * 0.05, p[1] + (p[1] - c[1]) / R * 0.05); quad('concrete', x(a), x(b), y - 0.13, y + 0.05, dim(FIN, 0.9), q)
    for i in range(1, 5):
        for a, b in zip(P, P[1:] + P[:1]): x = lambda p: (p[0] + (p[0] - c[0]) / R * 0.05, p[1] + (p[1] - c[1]) / R * 0.05); quad('concrete', x(a), x(b), foot + G + 4.66 * i - 0.14, foot + G + 4.66 * i + 0.08, dim(FIN, 0.9), q)
    roof(t, P, top - 4.4, ROOF); Q = ring(c, r2, 24)
    for a, b in zip(Q, Q[1:] + Q[:1]): quad('panels', a, b, top - 4.4, top2 - 0.3, 0x8d979f); quad('concrete', a, b, top2 - 0.3, top2, PALE)
    roof(t, Q, top2 - 0.05, dim(ROOF, 0.95)); u, v = c
    for i, (x, z, w, h) in enumerate(((-4, 3, 2.6, 1.8), (4.5, 3.5, 2.6, 1.8), (0.5, -4, 3.2, 1.2), (-6, -5, 1.4, 1.6), (6.5, -4.5, 1.2, 1.4))): q.box('metal', u + x * r2 / 16 - w / 2, u + x * r2 / 16 + w / 2, v + z * r2 / 16 - 1.1, v + z * r2 / 16 + 1.1, top2, top2 + h, 0xdfe3e5)


A, B = (-20.45, -22.5), (14.0, 9.0)
tower(A, 15.9, 48, 124.4, 12.7, 129.0, ()); tower(B, 18.9, 56, 130.0, 15.8, 134.7, ())

# ------------------------------------------------------------------ the bent sheets between them
def bow(a, b, c, n=8):
    """A line from a to b bent towards c."""
    return [((1 - s) ** 2 * a[0] + 2 * s * (1 - s) * c[0] + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * s * (1 - s) * c[1] + s * s * b[1]) for s in (i / n for i in range(n + 1))]


N_, Z = bow((12.6, -9.6), (-4.8, -24.4), (-1.6, -13.6)), bow((-14.6, -7.4), (-4.6, 7.4), (-5.6, 0.2))
for P, y0 in ((N_, G), (Z, 19.5)):
    wall('radisson', P, y0, BAND, (2.02, 4.66)); [quad('concrete', a, b, BAND - 0.12, BAND + 0.3, PALE) for a, b in zip(P, P[1:])]
    for i, a in enumerate(P[1:-1]):
        b, c = P[i], P[i + 2]; L = math.dist(b, c); s = ((c[0] - b[0]) / L, (c[1] - b[1]) / L); d = (-s[1], s[0])
        for g in (1, -1): t.face('concrete', [(*a, y0), (a[0] + d[0] * 0.3, a[1] + d[1] * 0.3, y0), (a[0] + d[0] * 0.3, a[1] + d[1] * 0.3, BAND), (*a, BAND)], FIN if g > 0 else dim(FIN, 0.92), (s[0] * g, s[1] * g, 0))
for (a, b), (c, d) in zip(zip(N_, N_[1:]), zip(Z[::-1], Z[::-1][1:])): t.face('concrete', [(*a, BAND - 0.1), (*b, BAND - 0.1), (*d, BAND - 0.1), (*c, BAND - 0.1)], ROOF, (0, 0, 1))
# the porch before it: a dark slab, its lamps, a wall of doors
m = N_[4]; D = t.turn((m[0], m[1]), math.degrees(math.atan2(N_[5][1] - N_[3][1], N_[5][0] - N_[3][0])))
D.box('panels', -8.5, 8.5, 1.4, 6.6, 8.0, 8.6, DARK, ''); [D.small().box('lamp', u - 0.3, u + 0.3, 3.4, 4.0, 7.93, 8.0, 0xffe6c2, 't') for u in (-7, -4.2, -1.4, 1.4, 4.2, 7)]
for u in (-7.6, 7.6): D.box('concrete', u - 0.16, u + 0.16, 6.0, 6.32, G, 8.0, DARK, 'tb'); S.post(*[a + b for a, b in zip(O, D.P(u, 6.16))], 0.3, 9)
shine(D, 'shopglass', (-4.4, 0.5), (4.4, 0.5), G, 7.2, (1.1, 3.0)); D.box('concrete', -4.7, 4.7, 0.3, 0.75, 7.2, 7.6, DARK, '')

# ------------------------------------------------------------------ the glazed house round their feet
def low(P, y1, kind='podium', col=0x9aa8b2, size=(2.3, 4.05), cap=1.1):
    wall(kind, P, G, y1 - cap, size, col)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1], d[0]); X = lambda s, e: (a[0] + d[0] * s + o[0] * e, a[1] + d[1] * s + o[1] * e)
        quad('panels', X(0, 0.12), X(L, 0.12), y1 - cap, y1, DARK); quad('panels', X(L, -0.4), X(0, -0.4), y1 - 0.8, y1, dim(DARK, 1.2)); t.face('concrete', [(*X(0, 0.14), y1), (*X(L, 0.14), y1), (*X(L, -0.4), y1), (*X(0, -0.4), y1)], PALE, (0, 0, 1)); t.face('concrete', [(*X(0, 0.12), y1 - cap), (*X(L, 0.12), y1 - cap), (*X(L, 0), y1 - cap), (*X(0, 0), y1 - cap)], dim(DARK, 0.8), (0, 0, -1))
        for j in range(1, int(L / 4.6)):
            s = L * j / int(L / 4.6); [t.face('concrete', [(*X(s, 0), G), (*X(s, 0.28), G), (*X(s, 0.28), y1 - cap), (*X(s, 0), y1 - cap)], mixed(FIN, DARK, 0.45), (d[0] * g, d[1] * g, 0)) for g in (1, -1)]


H1 = [(-31.5, -34.0), (-36.4, -30.0), (-40.8, -25.4), (-43.4, -20.6), (-44.2, -15.6), (-43.6, -11.2), (-41.8, -7.6), (-25.2, 13.3)]; low(H1, 20.0)
low([(-25.2, 13.3), (-33.0, 19.8), (-28.8, 25.1)], 22.2, 'office', 0xa8b0b6, (2.4, 3.8)); low([(-16.9, 15.6), (-19.5, 12.1)], 22.2, 'office', 0xa8b0b6, (2.4, 3.8)); roof(t, [(-25.2, 13.3), (-33, 19.8), (-28.8, 25.1), (-16.9, 15.6), (-19.6, 11.9)], 21.6, ROOF)
H2 = [(-28.8, 25.1), (-17.2, 39.5), (-13.3, 42.5), (-8.3, 44.5), (-2.7, 45.1), (2.8, 44.2), (7.7, 41.9), (10.8, 39.4)]; low(H2, 15.6); low([(10.8, 39.4), (15.4, 33.0), (18.4, 27.4)], 20.0)
roof(t, [(-31.5, -34), *H1[1:], (-19.5, 12.1), (-14.1, 7.9), (-6, 0), (-10, -12), (-24, -34)], 19.3, ROOF); roof(t, [(-14.1, 7.9), (10.8, 39.4), (15.4, 33.0), (18.4, 27.4), (14, 9)], 19.3, ROOF); roof(t, [(-14.1, 7.9), (-19.5, 12.1), *H2], 15.0, dim(ROOF, 1.05)); [(quad('panels', a, b, 15.0, y, dim(DARK, 1.35)), quad('concrete', a, b, y, y + 0.25, PALE)) for a, b, y in (((-14.1, 7.9), (10.8, 39.4), 19.6), ((-19.5, 12.1), (-14.1, 7.9), 19.6), ((-28.8, 25.1), (-16.9, 15.6), 21.9), ((-19.5, 12.1), (-25.2, 13.3), 21.9))]
for u, v, a, b, h in ((-36, -16, 5, 3, 2.2), (-31, -4, 3, 4, 1.8), (-6, 30, 6, 3, 2.4), (2, 34, 2, 2, 1.6)): q.box('metal', u - a / 2, u + a / 2, v - b / 2, v + b / 2, (19.3 if v < 10 else 15.0), (19.3 if v < 10 else 15.0) + h, 0xd3d8db)

try: S.house(221, -1125, 482, hide=True, r=60)
except Exception as e: print('WARNING: the map has no such house now:', e)
k.shade(2.6, 14, 0.5, others=[f]); f.shade(0.8, 8, 0.5, others=[k])
S.save(dict(main=k, fine=f))
