"""The Leaning House of Tartu (Barclay's house of 1793, Raekoja plats 18, the art museum) and its upright neighbour of ochre and grey-green, Raekoja plats 20.
One of the leaning house's long walls stands on the old town wall's foundation, the other on wooden piles that sank: it is built upright here, and then leaned as a whole.
Heights, plan and lean are the Land Board's laser flight of 2024; fronts read off street photographs.

    /tmp/bv/bin/python tools/tartu/blender/viltune.py
"""
import math

from tartu import IRON, M, Kit, Site, dim
import parts
from statue import Field, joined

parts.hold(0.8)
O = (1530.0, 2775.0); S = Site('viltune', O, 2.0); k, f = Kit(S.y0), Kit(S.y0)
WH, WALL, FOOT_, SHUT, ROOF, BLACK = 0xfaf7f2, 0xe9d6c8, 0xe6dace, 0xeef0f0, 0xa9b4be, 0x2f2d36
A = (1529.9, 2789.6); t = S.turn(k, A, -23.55, f); q = t.small(); P = lambda u, v: (t.P(u, v)[0] + O[0], t.P(u, v)[1] + O[1])
E, BELT, U2, U3, CAP, TOP = 1.85, 5.85, (6.7, 8.95), (10.4, 12.5), 12.5, 15.45
FR, EA, BK, WE = ((0, 0), (8.51, 0)), ((8.51, 0), (8.31, -34.3)), ((8.31, -34.3), (-5.16, -34.2)), ((-5.16, -34.2), (0, 0))


def flat(F, s, w, y0, y1, panes=(2, 3), blind=False, sill=True):
    """A window, or a blind one: white shutters in the same casing."""
    if blind:
        F.casing(dict(s0=s - w / 2, s1=s + w / 2, y0=y0, y1=y1, sp=y1, arc=None), 0.12, WH, 0.05, 'plaster', True); F.box('plaster', s - w / 2, s + w / 2, 0, 0.03, y0, y1, SHUT, ''); K, F.k = F.k, F.kf or F.k
        for x in (-w / 4, w / 4): F.box('plaster', s + x - w / 4 + 0.07, s + x + w / 4 - 0.07, 0.03, 0.045, y0 + 0.1, (y0 + y1) / 2 - 0.05, dim(SHUT, 0.95), 'b'); F.box('plaster', s + x - w / 4 + 0.07, s + x + w / 4 - 0.07, 0.03, 0.045, (y0 + y1) / 2 + 0.05, y1 - 0.1, dim(SHUT, 0.95), 'b')
        F.k = K
    else: F.win(s, w, y0, y1, panes=panes, frame=WH, fw=0.08, mull=0.1, trans=0.66, depth=0.14, case=0.12, cc=WH, cp=0.05, sill=WH, bar=0.03)
    if sill: F.box('plaster', s - w / 2 - 0.16, s + w / 2 + 0.16, 0, 0.14, y0 - 0.12, y0 - 0.02, WH, '')


def fluted(F, s0, s1):
    """A tall pillar over two storeys, its flutes and its capital."""
    for y0, y1 in ((BELT + 0.55, 7.2), (7.2, 11.2), (11.2, CAP)): F.box('plaster', s0, s1, 0, 0.14, y0, y1, WH, 'tb')
    F.box('plaster', s0 - 0.07, s1 + 0.07, 0, 0.2, BELT + 0.1, BELT + 0.6, WH, ''); K, F.k = F.k, F.kf or F.k; n = 5
    for i in range(n): c = s0 + (s1 - s0) * (i + 0.5) / n; w = (s1 - s0) / n * 0.3; F.box('plaster', c - w, c + w, 0.14, 0.165, BELT + 0.85, CAP - 0.25, dim(WH, 1.0), '')
    F.k = K; F.mould(s0 - 0.02, s1 + 0.02, CAP - 0.1, [(0.14, 0), (0.2, 0.06), (0.17, 0.2), (0.3, 0.45), (0.33, 0.7), (0.0, 0.75)], WH)


def front():
    F = t.front(*FR, TOP - 0.7, 0.9, WALL); F.yg = lambda s: E; F.zone(0, BELT, dim(FOOT_, 0.86)); F.zone(0, 2.25, 0xc9beb4, 'stone')
    s = 4.25; F.door(s, 1.75, 2.35, 5.0, 'seg', 0.35, col=WH, leaves=2, light=0.2, frame=WH, depth=0.3, case=0.16, cc=WH, kind='glass')
    for x, c in ((1.75, 0xd9a9c4), (6.75, 0xa9d3c6)):                                    # (the museum's two lit show cases)
        F.box('metal', x - 0.78, x + 0.78, 0, 0.1, 3.1, 5.05, 0xe9e6ea, ''); [F.box('lamp', x - 0.68, x + 0.68, 0.1, 0.11, 3.2 + 0.35 * i, 3.2 + 0.35 * (i + 1), (0xc9a0bb, 0xc3a6c0, 0xbbaec4, 0xb3b9c6, 0xadc6c4)[i if x < 3 else 4 - i], 'wetb') for i in range(5)]
        k_ = F.k; F.k = F.kf or F.k
        for i, w in enumerate((0.7, 1.0, 0.5, 0.85, 0.4)): F.box('paint', x - 0.5, x - 0.5 + w, 0.11, 0.118, 4.65 - i * 0.28, 4.75 - i * 0.28, WH, '')
        F.k = k_
    courses(F, 2.27, 6); [fluted(F, a, b) for a, b in ((-0.05, 1.1), (7.41, 8.56))]
    for x in (3.2, 5.3): F.box('plaster', x - 0.17, x + 0.17, 0, 0.06, BELT + 0.1, CAP + 0.5, WH, 'b')
    for x in (2.2, 6.3): flat(F, x, 1.3, *U2, blind=True); flat(F, x, 1.3, *U3, blind=True)
    F.door(s, 1.3, 6.35, U2[1] + 0.1, col=WH, kind='glass', leaves=2, light=0.32, frame=WH, depth=0.16, case=0.12, cc=WH); flat(F, s, 1.3, *U3)
    F.box('plaster', s - 1.25, s + 1.25, 0, 0.95, BELT + 0.12, BELT + 0.3, WH, ''); [F.box('plaster', s + x - 0.1, s + x + 0.1, 0, 0.7, BELT - 0.75, BELT + 0.12, WH, '') for x in (-1.0, 1.0)]
    R = [(s - 1.2, 0.03), (s - 1.2, 0.9), (s + 1.2, 0.9), (s + 1.2, 0.03)]
    for (a, b), (c, d) in zip(R, R[1:]):
        l = math.dist((a, b), (c, d)); n = round(l / 0.13)
        for y, w in ((BELT + 0.42, 0.03), (BELT + 0.75, 0.02), (BELT + 1.28, 0.04)): F.k.bar('paint', F.P(a, b, y), F.P(c, d, y), w, w, 0x6d6c70)
        for i in range(n + 1): (F.kf or F.k).bar('paint', F.P(a + (c - a) * i / n, b + (d - b) * i / n, BELT + 0.3), F.P(a + (c - a) * i / n, b + (d - b) * i / n, BELT + 1.28), 0.016, 0.016, 0x6d6c70)
    F.done(ends='')


def courses(F, y0, n):
    """The ground floor's broad stones with a groove between them."""
    h = (BELT - 0.25 - y0) / n; gaps = lambda a, b: sorted((o['s0'] - 0.17, o['s1'] + 0.17) for o in F.o if o['y0'] < b - 0.05 and o['y1'] > a + 0.05)
    for i in range(n):
        a, b, x = y0 + h * i + 0.03, y0 + h * (i + 1) - 0.03, 0.0
        for c, d in gaps(a, b) + [(F.L, F.L)]:
            if c - x > 0.12: F.box('plaster', x, c, 0, 0.09, a, b, FOOT_, '')
            x = max(x, d)


def side(F, n, west):
    """A long wall: ten or eleven windows wide, blind ones between, triangles over the middle ones, white panels between the storeys."""
    F.yg = lambda s: E + 0.3; F.zone(0, BELT, dim(FOOT_, 0.86)); F.zone(0, 2.4, 0xc9beb4, 'stone'); m = (F.L - 3.4) / (n - 1); X = [1.7 + m * i for i in range(n)]; mid = (n - 1) / 2
    for i, s in enumerate(X):
        j = i if west else n - 1 - i
        if west and j in (2, 7): F.door(s, 1.25, 2.15, 5.0, col=0x6f97a3, leaves=2, light=0.25, frame=WH, depth=0.2, case=0.1, cc=WH)
        else: F.win(s, 1.15, 3.0, 5.0, panes=(2, 3), frame=0x7fa3ad if west else WH, fw=0.08, mull=0.1, trans=0.66, depth=0.18, case=0.08, cc=WH, cp=0.03, sill=WH)
        flat(F, s, 1.2, *U2, blind=(i * 5) % 7 == 1); flat(F, s, 1.2, *U3, blind=(i * 3) % 8 == 2)
        if abs(i - mid) < 1.6: F.hood(s - 0.85, s + 0.85, U2[1] + 0.32, 'tri', WH, 0.24)
        else:
            F.box('plaster', s - 0.7, s + 0.7, 0, 0.04, 9.4, 9.95, WH, ''); K, F.k = F.k, F.kf or F.k
            for x in (-0.42, 0, 0.42): p = [F.P(s + x + 0.15 * math.cos(2 * math.pi * e / 8), 0.055, 9.675 + 0.15 * math.sin(2 * math.pi * e / 8)) for e in range(9)]; F.k.tube('plaster', p, 0.026, WH, 4)
            F.k = K
    courses(F, 2.42, 6); g = 0.45
    for a, b in ((-0.05, 0.85), (F.L - 0.85, F.L + 0.05)): fluted(F, a, b)
    for i in range(1, n - 2, 3): x = (X[i] + X[i + 1]) / 2; F.box('plaster', x - g / 2, x + g / 2, 0, 0.07, BELT + 0.1, CAP + 0.5, WH, 'b')
    F.done(ends='')


a0, a1 = len(k.f), len(f.f)
front(); side(t.front(*WE, TOP - 0.7, 0.9, WALL), 10, True); side(t.front(*EA, TOP - 0.7, 0.6, WALL), 10, False)
F = t.front(*BK, TOP - 0.7, 1.0, WALL); F.zone(0, BELT, dim(FOOT_, 0.86))
for s in (2.2, 5.2, 8.2, 11.2): [flat(F, s, 1.2, *y) for y in ((3.0, 5.0), U2, U3)]
F.done(ends='')
RING = [(0, 0), (8.51, 0), (8.31, -34.3), (-5.16, -34.2)]
t.mould(RING, [(0.05, BELT - 0.22), (0.1, BELT - 0.16), (0.12, BELT - 0.02), (0.24, BELT + 0.06), (0.26, BELT + 0.14), (0.02, BELT + 0.2)], WH)
t.entablature(RING, CAP + 0.62, TOP, WH, 0.6, True, True); t.mould(RING, [(0.02, CAP + 1.18), (0.14, CAP + 1.24), (0.18, CAP + 1.34), (0.0, CAP + 1.4)], WH)
for a, b in zip(RING, RING[1:] + RING[:1]):                                              # (the frieze's three-grooved stones)
    l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (-d[1], d[0]); n = round(l / 1.22); y0, y1 = CAP + 1.42, CAP + 2.0
    for i in range(n):
        s = l * (i + 0.5) / n
        for e in (-0.14, 0, 0.14): c = (a[0] + d[0] * (s + e) + o[0] * 0.05, a[1] + d[1] * (s + e) + o[1] * 0.05); q.bar('plaster', (*c, y0), (*c, y1), 0.09, 0.09, WH)
# (its roof of pale sheet with standing seams, a small dormer to the square)
w_ = lambda v: v * 5.16 / 34.2; OV = 0.62; EV = [(-OV, OV), (8.51 + OV, OV), (8.31 + OV, -34.3 - OV), (-5.16 - OV, -34.2 - OV)]; r0, r1 = (3.9, -4.9), (1.85, -28.6); Y0, YR = TOP + 0.05, 19.0
for (a, b, c, d), o in (((EV[0], EV[1], r0, None), (0, 1)), ((EV[1], EV[2], r1, r0), (1, 0)), ((EV[2], EV[3], r1, None), (0, -1)), ((EV[3], EV[0], r0, r1), (-1, 0))):
    p = [(*a, Y0), (*b, Y0), (*c, YR)] + ([(*d, YR)] if d else []); t.face('metal', p, dim(ROOF, 1.0 if o[1] else 0.96), (o[0] * 0.8, o[1] * 0.8, 1)); l = math.dist(a, b); n = round(l / 0.75)
    top = lambda e: ((d[0] + (c[0] - d[0]) * e, d[1] + (c[1] - d[1]) * e) if d else c)
    for i in range(1, n):                                                                # (each seam runs straight up the slope, to the ridge or the hip)
        e = i / n; m = (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e); w = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); up = (w[1], -w[0]); rise = lambda g: abs((g[0] - a[0]) * up[0] + (g[1] - a[1]) * up[1]); al = lambda g: ((g[0] - a[0]) * w[0] + (g[1] - a[1]) * w[1]) / l
        lo, hi = (al(d), al(c)) if d else (al(c), al(c)); h = 1.0 if lo <= e <= hi else (e / lo if e < lo else (1 - e) / (1 - hi)); H = (rise(c) + (rise(d or c) - rise(c)) * (0 if not d else (hi - min(max(e, lo), hi)) / max(1e-6, hi - lo))) * h
        q.bar('metal', (*m, Y0 + 0.03), (m[0] + up[0] * H, m[1] + up[1] * H, Y0 + 0.03 + (YR - Y0) * h), 0.035, 0.05, dim(ROOF, 0.86))
for a, b in ((EV[0], r0), (EV[1], r0), (EV[2], r1), (EV[3], r1)): t.tube('metal', [(*a, Y0 + 0.05), (*b, YR + 0.05)], 0.07, dim(ROOF, 0.85), 5)
t.tube('metal', [(*r0, YR + 0.05), (*r1, YR + 0.05)], 0.08, dim(ROOF, 0.85), 5); t.mould(EV, [(-0.02, Y0 - 0.06), (0.1, Y0 - 0.03), (0.12, Y0 + 0.06), (0.0, Y0 + 0.07)], dim(ROOF, 0.8), True, 'metal')
t.box('metal', 3.35, 4.45, -3.6, -1.55, 16.3, 17.35, 0xc5ccd2, 'b'); t.gable(3.2, 4.6, -1.55, 17.35, 17.8, 0xc5ccd2, 0.14, 0.12, 2.0, 'metal', blocks=False); t.box('glass', 3.6, 4.2, -1.56, -1.53, 16.6, 17.2, 0x55626c, '')
for c in ((2.6, -15.0), (2.2, -23.0)): t.box('brick', c[0] - 0.45, c[0] + 0.45, c[1] - 0.7, c[1] + 0.7, 17.5, 20.2, 0xb88a78); t.box('concrete', c[0] - 0.53, c[0] + 0.53, c[1] - 0.78, c[1] + 0.78, 20.2, 20.34, 0xb9b2a8, '')
for x, v, d in ((0.02, 0.2, -1), (8.5, 0.2, 1)):                                          # (its white rain pipes at the front's corners)
    t.tube('metal', [(x + d * 0.62, v + 0.36, TOP), (x + d * 0.5, v + 0.3, TOP - 0.45), (x + d * 0.17, v + 0.02, CAP + 0.35), (x + d * 0.17, v - 0.1, CAP - 0.2), (x + d * 0.17, v - 0.1, BELT + 0.5), (x + d * 0.36, v + 0.05, BELT + 0.12), (x + d * 0.36, v + 0.05, BELT - 0.2), (x + d * 0.17, v - 0.1, BELT - 0.6), (x + d * 0.17, v - 0.1, 2.0)], 0.06, WH, 6); t.box('metal', x + d * 0.62 - 0.14, x + d * 0.62 + 0.14, v + 0.22, v + 0.5, TOP - 0.05, TOP + 0.18, WH, '')
# (and now the whole of it goes over to the west, 4.6 degrees)
LEAN, ax = math.tan(math.radians(4.6)), t.D((-1, 0, 0))
for K, i0 in ((k, a0), (f, a1)):
    for g in K.f[i0:]: g.p = [(x + ax[0] * (y + S.y0 - 1.85) * LEAN - ax[0] * 0.25, y, z + ax[1] * (y + S.y0 - 1.85) * LEAN - ax[1] * 0.25) for x, y, z in g.p]
for i, (y, w) in enumerate(((2.3, 1.5), (2.12, 1.75), (1.96, 2.0))): t.box('granite', 4.45 - w / 2 * 1.35, 4.45 + w / 2 * 1.35, 0, 0.45 + 0.34 * i, 1.2, y, dim(0xb0a49c, 1 - 0.03 * i))

# ---------------------------------------------------------------- before it: a lantern, two benches, the bronze father and his grown-up baby son
def bench(u, v, l=2.1):
    g = M.ground(*P(u, v))
    for i in range(4): t.box('wood', u - l / 2, u + l / 2, v - 0.2 + i * 0.13, v - 0.1 + i * 0.13, g + 0.43, g + 0.47, dim(0x9a6b48, 0.95 + 0.06 * (i % 2)), '')
    for i in range(3): t.box('wood', u - l / 2, u + l / 2, v - 0.3 - i * 0.03, v - 0.27 - i * 0.03, g + 0.56 + i * 0.13, g + 0.66 + i * 0.13, dim(0x9a6b48, 0.95 + 0.06 * (i % 2)), '')
    for s in (-l * 0.42, l * 0.42): q.box('paint', u + s - 0.03, u + s + 0.03, v - 0.3, v + 0.28, g + 0.36, g + 0.42, BLACK, ''); q.box('paint', u + s - 0.03, u + s + 0.03, v + 0.22, v + 0.28, g - 0.05, g + 0.38, BLACK, ''); q.box('paint', u + s - 0.03, u + s + 0.03, v - 0.36, v - 0.28, g - 0.05, g + 0.95, BLACK, '')
    S.post(*P(u, v), 0.5, g + 1.55)


bench(1.6, 2.4); bench(6.6, 2.4)
from raekodakit import flowers, lantern  # noqa: E402
lantern(S, t, 4.4, 3.4, 1, 11)
g = M.ground(*P(8.0, 1.0)); G = Field((7.3, 0.35, g - 0.02), (9.0, 1.65, g + 1.95), 0.03); G.person((8.55, 0.95), g, 1.78, 80, arms=(((0.16, 0.02, 0.62), (0.2, 0.06, 0.5)), ((0.15, 0.0, 0.62), (0.14, 0.05, 0.48)))); G.person((7.85, 1.05), g, 1.5, 100, broad=1.15, arms=(((0.16, 0.02, 0.62), (0.16, 0.06, 0.5)), ((0.18, 0.02, 0.64), (0.26, 0.04, 0.58))))
G.cast(q, 'plaster', 0x776455, 2200, 1, 0.4); S.post(*P(8.2, 1.0), 0.6, g + 1.6)

# ---------------------------------------------------------------- Raekoja plats 20: ochre with grey-green stone, four round arches, two dark figures between its upper windows
A2, B2, C2 = (1547.5, 2781.4), (1562.5, 2775.2), (1537.2, 2756.8); OC, GG, DO, OR = 0xe6c48e, 0xa9ae9b, 0x7e8a78, 0xc98a52
h = S.turn(k, A2, math.degrees(math.atan2(B2[1] - A2[1], B2[0] - A2[0])), f); hq = h.small(); S.off(A2, B2, 16.4); S.off(C2, A2, 16.4); T2 = 16.3; E2 = 1.4


def bracketed(F):
    """What both its fronts have: grey-green stone below, belts, corner stones, the row of brackets under the eaves."""
    F.zone(0, 2.1, DO, 'stone'); F.yg = lambda s: E2; F.string(0, F.L, 6.35, GG, 0.3, 0.16); F.string(0, F.L, 7.3, GG, 0.25, 0.14); F.string(0, F.L, 11.25, GG, 0.22, 0.12); F.box('plaster', 0, F.L, 0, 0.05, 14.45, 14.75, GG, ''); K, F.k = F.k, F.kf or F.k; n = round(F.L / 0.62)
    for i in range(n): s = F.L * (i + 0.5) / n; F.box('plaster', s - 0.11, s + 0.11, 0, 0.3, 15.1, 15.55, GG, 't'); F.box('plaster', s - 0.11, s + 0.11, 0, 0.5, 15.55, 15.78, GG, '')
    F.k = K; F.box('plaster', 0, F.L, 0, 0.06, 14.95, 15.8, dim(OC, 0.94), ''); F.cornice(0, F.L, 15.78, GG, 0.52, 0.72); F.box('metal', -0.1, F.L + 0.1, -0.5, 0.8, 16.3, 16.36, 0xa35750, '')
    for s, e in ((0, 1), (F.L, -1)): F.quoins(s, e, 7.55, 14.4, GG, 0.6, 0.36, 0.05)


def upper(F, s, y0, y1, w=1.05, hood='flat'): F.win(s, w, y0, y1, panes=(2, 3), frame=0x6f4a3a, fw=0.08, mull=0.1, trans=0.68, depth=0.18, case=0.2, cc=GG, cp=0.07, sill=GG); F.hood(s - w / 2 - 0.32, s + w / 2 + 0.32, y1 + 0.28, hood, GG, 0.22); [F.box('plaster', s + x * (w / 2 + 0.12) - 0.08, s + x * (w / 2 + 0.12) + 0.08, 0, 0.16, y1 + 0.02, y1 + 0.3, GG, '') for x in (-1, 1)]


F = h.front((0, 0), (16.23, 0), T2, 0.6, OC); L2 = F.L; AX = [2.5, 6.25, 10.0, 13.75]
for i, s in enumerate(AX):
    F.door(s, 2.1, 1.75, 5.3, 'round', 1.05, col=OR if i in (0, 3) else 0x4c4748, leaves=2, light=0.36, frame=OR if i in (0, 3) else 0x4c4748, depth=0.45, case=0.32, cc=GG, cp=0.1, kind='plank' if i in (0, 3) else 'glass'); F.box('plaster', s - 0.2, s + 0.2, 0, 0.24, 5.25, 5.85, GG, '')
    for x in (-1.5, 1.5): F.box('plaster', s + x - 0.3, s + x + 0.3, 0, 0.09, 2.1, 4.25, GG, 'b'); F.box('plaster', s + x - 0.36, s + x + 0.36, 0, 0.14, 4.1, 4.32, GG, '')
    F.box('stone', s - 1.2, s + 1.2, 0, 0.5, E2 - 0.4, 1.72, 0xa9a39c, 'b'); upper(F, s, 7.75, 9.95, 1.1, 'seg' if i in (0, 3) else 'flat')
    if i in (0, 3): upper(F, s, 11.9, 13.9, 1.1)
    else:                                                                                # (a figure on its bracket)
        F.box('plaster', s - 0.75, s + 0.75, 0, 0.05, 11.7, 14.3, dim(OC, 0.93), ''); h.lathe('plaster', s, 0.42, [(0.12, 11.35), (0.3, 11.75), (0.52, 11.95), (0.56, 12.12), (0.0, 12.14)], DO, 10)
        u, v = s, 0.4; G = Field((u - 0.55, v - 0.45, 12.1), (u + 0.55, v + 0.5, 14.35), 0.032); G.person((u, v), 12.12, 2.0, 90, robe=0.12 if i == 1 else 0.13, hair=i == 2, folds=8, turn=18 if i == 1 else -20, arms=(((0.18, 0.05, 0.64), (0.1, 0.16, 0.7)), ((0.19, 0.03, 0.62), (0.16, 0.14, 0.48)))); G.cast(hq, 'plaster', 0x5c625c, 1100, 1, 0.4)
F.sign(8.1, 6.72, 'KUNSTISALONG', 0.4, 0x6f4a3a); bracketed(F); F.done(ends='')
F = h.front((-0.0, -26.67), (0, 0), T2, 0.6, OC); xs = [1.7 + 2.35 * i for i in range(11)]
for i, s in enumerate(xs):
    if s > F.L - 1: continue
    F.win(s, 1.15, 3.2, 5.4, panes=(2, 3), frame=0x6f4a3a, fw=0.08, mull=0.1, trans=0.68, depth=0.2, case=0.14, cc=GG, cp=0.06, sill=GG)
    if i % 4 == 2: F.win(s, 1.2, 7.7, 10.2, panes=(2, 3), head='round', rise=0.6, frame=0x6f4a3a, fw=0.08, mull=0.1, depth=0.2, case=0.2, cc=GG, cp=0.07, sill=GG)
    else: upper(F, s, 7.75, 9.95)
    upper(F, s, 11.9, 13.9)
bracketed(F); F.done(ends='')

if __name__ == '__main__':
    S.house(166, 1524.0, 2772.0, hide=True, r=30)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k]); joined(k, f)
    S.save(dict(main=k, fine=f))
