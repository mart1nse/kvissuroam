"""Rigas radio un televizijas tornis (1986), 368 m, on the island of Zakusala: three pale steel legs that sweep up out of a triangular house of two storeys, run on as
the corners of a tapering crimson body, a gap with aerials half way up it, a red and white mast on top.

    /tmp/bv/bin/python tools/riga/blender/tvtornis.py     (`house` asks for the map's squares: after a bake of 4_6)

Legs and body are read off the laser scan up to 180 m (each height's own radius), the house from its roofs there, all above off street photographs. Two bakes, one over
the other (a model reaches 163 m each way): tvtornis up to 150 m, tvtornis2 above.
"""
import math

import numpy as np

from riga import Kit, Site, dim, mixed
import parts
from skykit import shine

parts.hold(0.62)
O = (2339.95, 3073.75); ANG = (-73.6, 46.4, 166.4)
WHITE, RED, RED2, PALE, CONC, DARK, ROOF = 0xe3e7e9, 0x9c2740, 0x8b2039, 0xd5d3cc, 0xc6c4bd, 0x8b8f96, 0x9d9c9a
W = 1.8                                                                                     # (half a leg's width)
OUT = ((4.0, 43.7), (10, 41.7), (14, 40.4), (20, 38.2), (26, 36.0), (32, 33.95), (38, 31.95), (44, 30.1), (50, 28.25), (56, 26.55), (62, 25.0), (68, 23.4), (74, 22.0), (80, 20.5), (86, 19.2), (92, 17.95),
       (98, 16.8), (112, 14.25), (124, 12.55), (136, 11.1), (148, 9.9), (160, 8.85), (172, 8.15), (182, 7.65), (200, 6.9), (222, 6.1))
INN = ((4.0, 40.6), (10, 36.6), (14, 33.4), (20, 29.4), (26, 26.8), (32, 25.0), (38, 23.1), (44, 21.75), (50, 20.2), (56, 18.8), (62, 17.4), (68, 16.1), (74, 14.9), (80, 13.9), (88.5, 12.6))
FACE = ((89, 10.0), (96, 9.5), (102, 8.9), (108, 8.35), (114, 7.8), (120, 7.4), (126, 7.0), (132, 6.6), (138, 6.2), (144, 5.85), (150, 5.55), (156, 5.25), (162, 5.0), (168, 4.8), (174, 4.65), (180, 4.5), (200, 4.05), (222, 3.65))
at = lambda T, y: float(np.interp(y, *zip(*T)))
P = lambda r, t, a: (r * math.cos(a) - t * math.sin(a), r * math.sin(a) + t * math.cos(a))    # (r out along the way a, t to its right hand)


def leg(k, ys, a):
    ca, sa = math.cos(a), math.sin(a)
    for y0, y1 in zip(ys, ys[1:]):
        r0, r1 = at(OUT, y0), at(OUT, y1); inner = y1 <= 88.6; i0, i1 = (at(INN, y0), at(INN, y1)) if inner else (2 * at(FACE, y0) - 3.35, 2 * at(FACE, y1) - 3.35)
        k.face('paint', [(*P(r0, -W, a), y0), (*P(r0, W, a), y0), (*P(r1, W, a), y1), (*P(r1, -W, a), y1)], WHITE, (ca, sa, 0.2))
        for t in (-W, W): k.face('paint', [(*P(i0, t, a), y0), (*P(r0, t, a), y0), (*P(r1, t, a), y1), (*P(i1, t, a), y1)], dim(WHITE, 0.96), (-sa * t, ca * t, 0))
        if inner: k.face('paint', [(*P(i0, -W, a), y0), (*P(i0, W, a), y0), (*P(i1, W, a), y1), (*P(i1, -W, a), y1)], dim(WHITE, 0.92), (-ca, -sa, -0.2))


def body(k, ys, a, rows=()):
    """The crimson wall half way between two legs (its way out a): sheets in upright folds, a joint every storey; rows: where little lit windows stand."""
    ca, sa = math.cos(a), math.sin(a); half = lambda y: 0.866 * (2 * at(FACE, y) - 3.1) - 0.9
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        d0, d1, h0, h1 = at(FACE, y0), at(FACE, y1), half(y0), half(y1); n = max(3, round((h0 + h1) / 2.3)); q = lambda f, y, d, h: (*P(d, h * (2 * f - 1), a), y)
        for i in range(n):
            f0, f1 = i / n, (i + 1) / n; m = f0 + (f1 - f0) * 0.72; col = RED if j % 2 else mixed(RED, RED2, 0.5)
            k.face('paint', [q(f0, y0, d0, h0), q(m, y0, d0, h0), q(m, y1, d1, h1), q(f0, y1, d1, h1)], col, (ca, sa, 0.08)); k.face('paint', [q(m, y0, d0, h0), q(f1, y0, d0, h0), q(f1, y1, d1, h1), q(m, y1, d1, h1)], dim(col, 0.8), (ca, sa, 0.08))
    for y, n, h, col, part in rows:
        d, w = at(FACE, y) + 0.05, half(y) * 0.72
        for i in range(n): t = w * (2 * (i + 0.5) / n - 1); b = w / n * 0.62; k.face(part, [(*P(d, t - b, a), y - h), (*P(d, t + b, a), y - h), (*P(d - 0.07 * h, t + b, a), y + h), (*P(d - 0.07 * h, t - b, a), y + h)], col, (ca, sa, 0), part == 'lamp')


def tri(y, d, grow=0.0):
    """The six corners of the body's plan at a height: its three walls' ends."""
    out = []
    for g in ANG:
        a = math.radians(g + 60); h = 0.866 * (2 * d - 3.1) - 0.9; out += [(*P(d + grow, -h, a), y), (*P(d + grow, h, a), y)]
    return out


def flat(k, part, ring, col, up): c = (0, 0, ring[0][2]); [k.face(part, [ring[i], ring[(i + 1) % len(ring)], c], col, (0, 0, up)) for i in range(len(ring))]


# ---------------------------------------------------------------- the legs, the house at their feet, the body's lower part
S = Site('tvtornis', O, 6.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0.0, f)
LOW = [4.0, 7, 10, 14, 20, 26, 32, 38, 44, 50, 56, 62, 68, 74, 80, 88.5]; HIGH = [89, 95, 101, 107, 113, 119, 125, 131, 137, 143.5, 150]
for g in ANG:
    a = math.radians(g); leg(k, LOW, a); leg(k, [88.5, *HIGH[1:]], a); body(k, HIGH, a + math.pi / 3, ((104.2, 12, 0.35, 0x3a2028, 'paint'), (110.0, 11, 0.75, 0xffe9c4, 'lamp'), (145.6, 6, 0.35, 0x3a2028, 'paint')))
    x, z = O[0] + 39.9 * math.cos(a), O[1] + 39.9 * math.sin(a); S.solid(x, z, g, 3.4, W + 0.1, 24)
B0, B1 = tri(89, 10.0), tri(84.5, 4.6)
for i in range(6): j = (i + 1) % 6; m = [(B0[i][q] + B0[j][q]) / 2 for q in (0, 1)]; k.face('paint', [B0[i], B0[j], B1[j], B1[i]], DARK if i % 2 else dim(DARK, 0.85), (*m, -14))
flat(k, 'paint', B1, dim(DARK, 0.8), -1)
flat(k, 'paint', tri(150, at(FACE, 150)), DARK, 1)

# the house: its corners as the laser saw its roofs, round the tower's own middle
mv = lambda R: [(x + 0.45, z - 0.75) for x, z in R]
POD = mv([(2, -39), (19, -34.5), (33, 22.5), (21.5, 34.5), (-36.5, 19), (-40, 1.8)]); TOP = mv([(1.2, -25.2), (13, -22), (21.4, 13), (13.4, 23), (-23.6, 13), (-26.4, 1.2)]); ANNEX = mv([(-33.5, -17), (-17, -32.5), (-9.2, -25), (-25.5, -9.8)])


def inset(R, d):
    """The outline drawn in by d metres (its corners run clockwise seen from above, z down)."""
    n = len(R); L = []
    for i in range(n): (x0, z0), (x1, z1) = R[i], R[(i + 1) % n]; l = math.dist(R[i], R[(i + 1) % n]); nx, nz = -(z1 - z0) / l, (x1 - x0) / l; L.append(((x0 + nx * d, z0 + nz * d), ((x1 - x0) / l, (z1 - z0) / l)))
    out = []
    for i in range(n):
        (p, u), (q, w) = L[i - 1], L[i]; c = u[0] * w[1] - u[1] * w[0]; s = ((q[0] - p[0]) * w[1] - (q[1] - p[1]) * w[0]) / c; out.append((p[0] + u[0] * s, p[1] + u[1] * s))
    return out


def ring(part, R, y0, y1, col, T=k):
    for a, b in zip(R, R[1:] + R[:1]): l = math.dist(a, b); T.face(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], col, ((b[1] - a[1]) / l, -(b[0] - a[0]) / l, 0))


def rim(part, R, d, y, col, up=1):
    Q = inset(R, d)
    for i in range(len(R)): j = (i + 1) % len(R); k.face(part, [(*R[i], y), (*R[j], y), (*Q[j], y), (*Q[i], y)], col, (0, 0, up))


def roof(part, R, y, col): c = (sum(p[0] for p in R) / len(R), sum(p[1] for p in R) / len(R), y); [k.face(part, [(*a, y), (*b, y), c], col, (0, 0, 1)) for a, b in zip(R, R[1:] + R[:1])]


G = inset(POD, 2.0); IN = inset(POD, 0.35)
for a, b in zip(G, G[1:] + G[:1]): shine(t, 'shopglass', b, a, 5.2, 10.1, (2.4, 3.4), 0xb9c2c8)
rim('concrete', POD, 2.05, 10.1, dim(CONC, 0.8), -1); ring('concrete', POD, 10.1, 11.2, PALE); rim('concrete', POD, 0.36, 11.2, PALE)
for a, b in zip(IN, IN[1:] + IN[:1]): shine(t, 'shopglass', b, a, 11.2, 13.4, (1.6, 2.2), 0xb9c2c8)
rim('concrete', POD, 0.36, 13.4, dim(CONC, 0.85), -1); ring('concrete', POD, 13.4, 15.95, PALE); rim('concrete', POD, 0.4, 15.95, mixed(PALE, 0xffffff, 0.3)); ring('concrete', IN[::-1], 15.3, 15.95, CONC); roof('concrete', IN, 15.3, ROOF)
for i in (1, 3):                                                                            # the red board under the windows, on the two sides one comes from
    a, b = POD[i], POD[i + 1]; l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (u[1], -u[0]); q = lambda s, o: (a[0] + u[0] * s + n[0] * o, a[1] + u[1] * s + n[1] * o)
    k.face('paint', [(*q(l * 0.3, 0.12), 10.45), (*q(l * 0.8, 0.12), 10.45), (*q(l * 0.8, 0.12), 11.55), (*q(l * 0.3, 0.12), 11.55)], 0xc23350, (*n, 0)); k.face('paint', [(*q(l * 0.3, 0.12), 11.55), (*q(l * 0.8, 0.12), 11.55), (*q(l * 0.8, -0.05), 11.55), (*q(l * 0.3, -0.05), 11.55)], 0xc23350, (0, 0, 1))
for a, b in zip(POD, POD[1:] + POD[:1]):                                                    # its columns, every 6 m under the overhang; joints in the board over the windows
    l = math.dist(a, b); m = max(1, round(l / 6.2)); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (u[1], -u[0])
    for i in range(m + 1):
        s = 0.8 + (l - 1.6) * i / m; c = (a[0] + u[0] * s - n[0] * 0.75, a[1] + u[1] * s - n[1] * 0.75); k.lathe('concrete', *c, [(0.24, 5.0), (0.24, 10.1)], PALE, 8, False)
        for j, y0, y1 in ((0, 10.12, 11.18), (0, 13.42, 15.9)): c = (a[0] + u[0] * s, a[1] + u[1] * s); f.face('concrete', [(c[0] - u[0] * 0.03 + n[0] * 0.012, c[1] - u[1] * 0.03 + n[1] * 0.012, y0), (c[0] + u[0] * 0.03 + n[0] * 0.012, c[1] + u[1] * 0.03 + n[1] * 0.012, y0), (c[0] + u[0] * 0.03 + n[0] * 0.012, c[1] + u[1] * 0.03 + n[1] * 0.012, y1), (c[0] - u[0] * 0.03 + n[0] * 0.012, c[1] - u[1] * 0.03 + n[1] * 0.012, y1)], dim(CONC, 0.72), (*n, 0))
ring('concrete', TOP, 15.3, 20.0, mixed(PALE, 0xffffff, 0.15)); rim('concrete', TOP, 0.4, 20.0, mixed(PALE, 0xffffff, 0.3)); ring('concrete', inset(TOP, 0.4)[::-1], 19.0, 20.0, CONC); roof('concrete', inset(TOP, 0.4), 19.0, ROOF)
for a, b in zip(TOP, TOP[1:] + TOP[:1]):
    l = math.dist(a, b)
    if l > 14: u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (u[1], -u[0]); q = lambda s: (a[0] + u[0] * s + n[0] * 0.05, a[1] + u[1] * s + n[1] * 0.05); shine(t, 'shopglass', q(l - 4), q(4), 16.6, 17.9, (1.5, 1.3), 0xb9c2c8)
ring('concrete', ANNEX, 5.0, 10.6, CONC); roof('concrete', ANNEX, 10.6, ROOF)
a, b = ANNEX[0], ANNEX[1]; l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (u[1], -u[0])
for s in (4, 9, 14, 19): q = lambda d: (a[0] + u[0] * d + n[0] * 0.04, a[1] + u[1] * d + n[1] * 0.04); k.face('paint', [(*q(s - 1.6), 5.4), (*q(s + 1.6), 5.4), (*q(s + 1.6), 9.0), (*q(s - 1.6), 9.0)], 0xa9b1b4, (*n, 0))

wd = lambda R: [(O[0] + x, O[1] + z) for x, z in R]
S.house(576, 2336, 3071, hide=True, r=70); S.free(2336, 3071, 0, 44, 46); S.drop(576, 2290, 3025, 2380, 3115)
g = wd(inset(POD, 0.9)); S.wall(*g, g[0], top=20.0, both=True); g = wd(ANNEX); S.wall(*g, g[0], top=10.6, both=True)
S.clear(*wd(inset(POD, -4.0))); S.clear(*wd(inset(ANNEX, -1.5)))
for g_ in ANG: a = math.radians(g_); S.clear(*wd([P(36, -4, a), P(46, -4, a), P(46, 4, a), P(36, 4, a)]))
k.shade(2.5, 24, 0.45); S.save(dict(main=k, fine=f))

# ---------------------------------------------------------------- the gap with its aerials, the upper body, the mast
S = Site('tvtornis2', O, 262.0); k = Kit(S.y0); UP = [164, 170, 176, 182, 189, 196, 203, 210, 216, 222]
for g in ANG: a = math.radians(g); leg(k, [150, 157, 164, 172, 182, 192, 202, 212, 222], a); body(k, UP, a + math.pi / 3)
flat(k, 'paint', tri(164, at(FACE, 164)), DARK, -1)
for y in (151.6, 157.6, 162.6): R = tri(y, 4.2); [k.tube('paint', [R[i], R[(i + 1) % 6]], 0.16, WHITE, 5) for i in range(6)]
for i in range(6): lo, hi = tri(150, 4.2), tri(164, 4.2); k.tube('paint', [lo[i], hi[(i + 1) % 6 if i % 2 == 0 else i - 1]], 0.13, WHITE, 5)
k.lathe('paint', 0, 0, [(1.7, 150), (1.7, 164)], CONC, 10, False)
for i, (g, y, r) in enumerate(((-13.6, 153.8, 1.5), (-13.6, 160.2, 1.2), (106.4, 154.2, 1.4), (106.4, 160.0, 1.4), (-133.6, 153.6, 1.3), (-133.6, 160.4, 1.5))):       # (dishes: a drum with a pale face)
    a = math.radians(g); c = P(4.6, (-1.7, 1.6, 1.8, -1.7, -1.5, 1.9)[i], a); w = (math.cos(a), math.sin(a)); n = 12; R = lambda d, q: [(c[0] + w[0] * d - w[1] * q * math.cos(2 * math.pi * j / n), c[1] + w[1] * d + w[0] * q * math.cos(2 * math.pi * j / n), y + q * math.sin(2 * math.pi * j / n)) for j in range(n)]
    A, B = R(0, r * 0.9), R(0.9, r)
    for j in range(n): m = (j + 1) % n; v = 2 * math.pi * (j + 0.5) / n; k.face('paint', [A[j], A[m], B[m], B[j]], 0xc9ccd0, (-w[1] * math.cos(v), w[0] * math.cos(v), math.sin(v))); k.face('paint', [B[j], B[m], (c[0] + w[0] * 0.75, c[1] + w[1] * 0.75, y)], 0xeef0f1, (*w, 0))
# the white collar the mast stands on, and the mast: (radius, height) by colour, drums where the aerials are
C0, C1 = [(p[0] * 1.34, p[1] * 1.34, 221.4) for p in tri(0, 3.65)], [(p[0] * 1.34, p[1] * 1.34, 223.0) for p in tri(0, 3.65)]
for i in range(6): j = (i + 1) % 6; k.face('paint', [C0[i], C0[j], C1[j], C1[i]], WHITE, (C0[i][0] + C0[j][0], C0[i][1] + C0[j][1], 0))
flat(k, 'paint', C1, WHITE, 1); flat(k, 'paint', C0, dim(WHITE, 0.8), -1)
for prof, col, n in (([(2.3, 223), (2.2, 228)], RED, 12), ([(2.0, 228), (1.9, 251)], WHITE, 12), ([(2.0, 250.6), (2.75, 251.2), (2.75, 257), (2.35, 257.4), (2.35, 258.2), (2.7, 258.6), (2.7, 263.6), (1.6, 264.4)], RED, 14), ([(1.6, 264), (1.45, 293)], WHITE, 10),
                     ([(1.5, 292.6), (2.1, 293.2), (2.1, 298.4), (1.3, 299)], RED, 12), ([(1.25, 298.6), (1.05, 319)], WHITE, 10), ([(1.1, 318.6), (1.75, 319.2), (1.75, 324.6), (0.9, 325.2)], RED, 12), ([(0.85, 325), (0.7, 342)], WHITE, 8), ([(0.8, 341.6), (1.2, 342), (1.2, 344), (0.5, 344.4)], RED, 10), ([(0.42, 344), (0.3, 356), (0.12, 370.6)], 0x8a4a56, 6)):
    k.lathe('paint', 0, 0, prof, col, n)
for y, r in ((228.4, 2.4), (264.6, 1.9), (299.2, 1.6), (325.4, 1.2), (344.6, 0.8)):          # (red lights for the aeroplanes, three round the mast)
    for g in ANG: c = P(r, 0, math.radians(g + 60)); k.box('lamp', c[0] - 0.22, c[0] + 0.22, c[1] - 0.22, c[1] + 0.22, y, y + 0.5, 0xff4a4a, '', True)
k.shade(2.0, 20, 0.4); S.save(dict(main=k))
