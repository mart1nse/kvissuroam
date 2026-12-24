"""St John's church in Riga's Old Town (Jana baznica): the brick nave between Jana seta and Skarnu iela, its gable of about 1500 in five steps of red ribs and pale
niches, tall windows in deep splays over a foot of old limestone, the lower choir under a hipped roof of tiles, the slim white turret with its green copper cone on the ridge.
Plan and heights are the city's own 3D model (nave's eaves 23.5, ridge 38.7, gable 40, choir's ridge 31, the cone's tip 57.4), the fronts were read off street photographs.

    /tmp/bv/bin/python tools/riga/blender/jana.py
"""
import math

from riga import GOLD, IRON, M, Kit, Site, dim, mixed
import parts
from brickwork import big, brickwork, ring_, small
from skykit import arcs

parts.hold(0.84)
O = (728.0, 438.0)
S = Site('jana', O, 4.5); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 44.5, f); q = t.small()       # u from the west gable to the choir (south-east), v to the street (south-west)
B, BP, ST, LIME, WH, TILE, COP, DOOR, LEDGE = 0xad6048, 0xbd7558, 0xd6cab6, 0xcfc4b0, 0xeee7da, 0xc07a5c, 0x86bda4, 0xa0623c, 0x9a9da0
EAVE, FOOT, MID = 23.5, 3.6, 0.3
W_ = brickwork(S, t, B, BP, FOOT, EAVE); wall, church, octagon = W_.wall, W_.church, W_.octagon
U0, U1, VS, VN, RIDGE = -27.4, 8.4, 9.5, -9.4, 38.7


def foot(F, s0=0.0, s1=None, gaps=(), top=8.3):
    """The foot of old limestone, a course of brick on it, the ledge of sheet; the string of brick higher up."""
    s1 = F.L if s1 is None else s1; X = [s0] + [x for g in gaps for x in g] + [s1]
    for a, b in zip(X[::2], X[1::2]):
        F.box('ashlar', a, b, 0, 0.2, FOOT, top, LIME, 'b'); F.box('brick', a, b, 0, 0.2, top, top + 0.55, B, 'bt'); F.quad('concrete', [(a, 0.32, top + 0.5), (b, 0.32, top + 0.5), (b, 0, top + 0.78), (a, 0, top + 0.78)], LEDGE, (F.n[0], F.n[1], 1.5)); F.quad('concrete', [(a, 0.32, top + 0.42), (b, 0.32, top + 0.42), (b, 0.32, top + 0.5), (a, 0.32, top + 0.5)], dim(LEDGE, 0.9), F.dirs()[0])


def splay(F, s, w0, y0, y1, w1=None, d=0.95, lights=3, blind=0.0, step=0.85):
    """A tall window deep in a splayed opening under a pointed arch: w0 wide in the wall, the glass w1 wide at its back; blind: walled up so far from its sill."""
    w1 = w1 or w0 * 0.62; r0, r1 = w0 * 0.62, w1 * 0.72; N = F.dirs()[0]; o = F.cut(s, w0, y0, y1, 'point', r0, 0.12); A = arcs(w0 / 2, r0, 0.03, 4); C = arcs(w1 / 2, r1, 0, 4); sp = y1 - r0; sq = sp + 0.15; sk = lambda x: (F.d[0] * x, F.d[1] * x); col = mixed(BP, 0xd8c4a8, 0.45)
    y_ = y0 + 0.5
    for g in (-1, 1): F.quad('plaster', [(s + g * w0 / 2, -0.1, y0), (s + g * w1 / 2, -d, y_), (s + g * w1 / 2, -d, sq), (s + g * w0 / 2, -0.1, sp)], col, (N[0] * 0.5 - sk(g)[0], N[1] * 0.5 - sk(g)[1], 0))
    for (a, b), (c, e) in zip(zip(A, A[1:]), zip(C, C[1:])): m = (a[0] + b[0]) / 2; F.quad('plaster', [(s + a[0], -0.1, sp + a[1]), (s + b[0], -0.1, sp + b[1]), (s + e[0], -d, sq + e[1]), (s + c[0], -d, sq + c[1])], dim(col, 0.95), (N[0] * 0.4 - sk(m)[0], N[1] * 0.4 - sk(m)[1], -0.6))
    F.quad('concrete', [(s - w0 / 2, 0.06, y0 - 0.04), (s + w0 / 2, 0.06, y0 - 0.04), (s + w1 / 2, -d, y_), (s - w1 / 2, -d, y_)], LEDGE, (F.n[0], F.n[1], 1.4)); g0 = y_ + blind
    if blind: F.quad('plaster', [(s - w1 / 2, -d + 0.05, y_), (s + w1 / 2, -d + 0.05, y_), (s + w1 / 2, -d + 0.05, g0), (s - w1 / 2, -d + 0.05, g0)], 0xd8cdbb, N)
    F.quad('glass', [(s - w1 / 2, -d, g0), (s + w1 / 2, -d, g0), (s + w1 / 2, -d, sq), (s - w1 / 2, -d, sq)], 0x64768a, N)
    for a, b in zip(C, C[1:]): F.quad('glass', [(s + a[0], -d, sq), (s + b[0], -d, sq), (s + b[0], -d, sq + b[1]), (s + a[0], -d, sq + a[1])], 0x5a6c80, N)
    MU = 0xc9c1b3
    for i in range(1, lights): x = s - w1 / 2 + w1 * i / lights; F.box('plaster', x - 0.055, x + 0.055, -d, -d + 0.12, g0, sq + 0.12, MU, 'tb')
    small(F); n = round((sq - g0) / step)
    for i in range(1, n + 1): y = g0 + (sq - g0) * i / n; F.box('plaster', s - w1 / 2, s + w1 / 2, -d, -d + 0.05, y - 0.02, y + 0.02, MU, 'lr')
    lw = w1 / lights
    for i in range(lights): ring_(F, s - w1 / 2 + lw * (i + 0.5), sq, lw / 2 - 0.03, lw / 2 + 0.05, 0, math.pi, -d + 0.13, MU, 5)
    ring_(F, s, sq + r1 * 0.52, w1 * 0.2, w1 * 0.27, 0, 2 * math.pi, -d + 0.13, MU, 10); big(F)


def roundel(F, s, y, w_, h_, back, r):
    """The top of a gable's step: a block w_ wide and h_ high with a round hole through it."""
    n = 8; V = [math.radians(22.5 + 45 * i) for i in range(9)]; c = y + h_ / 2; N = F.dirs()[0]
    def edge(a):
        x, z = math.cos(a), math.sin(a); m = min((w_ / 2) / max(1e-6, abs(x)), (h_ / 2) / max(1e-6, abs(z))); return s + x * m, c + z * m
    K = [math.atan2(h_, w_), math.pi - math.atan2(h_, w_), math.pi + math.atan2(h_, w_), 2 * math.pi - math.atan2(h_, w_)]
    W = sorted([v % (2 * math.pi) for v in V[:8]] + K); W.append(W[0] + 2 * math.pi)
    for a, b in zip(W, W[1:]):
        p, e = (s + r * math.cos(a), c + r * math.sin(a)), (s + r * math.cos(b), c + r * math.sin(b)); P, E = edge(a), edge(b)
        for o, nn in ((0.0, N), (-back, (-N[0], -N[1], 0))): F.quad('brick', [(p[0], o, p[1]), (P[0], o, P[1]), (E[0], o, E[1]), (e[0], o, e[1])], B, nn)
        m = (a + b) / 2; F.quad('plaster', [(p[0], 0, p[1]), (e[0], 0, e[1]), (e[0], -back, e[1]), (p[0], -back, p[1])], WH, (-F.d[0] * math.cos(m), -F.d[1] * math.cos(m), -math.sin(m)))


STEPS = [(9.9, 8.15, 27.0), (8.15, 6.3, 30.2), (6.3, 4.4, 33.4), (4.4, 2.5, 36.6), (2.5, 0.0, 39.7)]


def west():
    F = wall((U0, -9.6), (U0, 10.05), top=21.7); s0 = 9.6 + MID; N = F.dirs()[0]; foot(F, gaps=[(s0 - 2.1, s0 + 2.1)]); F.mould(0, s0 - 2.4, 12.2, [(0, 0), (0.14, 0.05), (0.14, 0.25), (0, 0.42)], BP, 'brick', False); F.mould(s0 + 2.4, F.L, 12.2, [(0, 0), (0.14, 0.05), (0.14, 0.25), (0, 0.42)], BP, 'brick', False)
    splay(F, s0, 3.5, 12.6, 20.6, 2.3, 1.0, 4)
    door(F, s0); F.done(ends=''); quoins(F, 0.0, 1); quoins(F, F.L, -1)
    F = wall((U0, -9.6), (U0, 10.05), top=23.5, y0=21.7); F.box('brick', 0, F.L, 0, 0.1, 21.7, 22.0, BP, ''); F.box('plaster', 0, F.L, 0, 0.04, 22.0, 22.75, WH, 'lrtb'); F.mould(0, F.L, 22.75, [(0, 0), (0.12, 0), (0.12, 0.2), (0.24, 0.2), (0.24, 0.45), (0.12, 0.6), (0, 0.72)], B, 'brick', True); F.done(ends='lr')
    # the gable: ribs from floor to floor, in every field two pale niches under small points
    back = 0.95; Y = [23.5] + [s[2] for s in STEPS]
    for i, (a, b, top) in enumerate(STEPS):
        for g in (-1, 1):
            x0, x1 = sorted((s0 + g * a, s0 + g * b)); m, w_ = (x0 + x1) / 2, x1 - x0; hole = 1.5
            F.quad('brick', [(x0, 0, 23.5), (x1, 0, 23.5), (x1, 0, top - hole), (x0, 0, top - hole)], B, N); F.quad('brick', [(x0, -back, 23.5), (x1, -back, 23.5), (x1, -back, top - hole), (x0, -back, top - hole)], B, (-N[0], -N[1], 0)); roundel(F, m, top - hole, w_, hole, back, 0.47)
            F.quad('brick', [(x0, 0, top), (x1, 0, top), (x1, -back, top), (x0, -back, top)], B, (0, 0, 1)); xo = s0 + g * a; F.quad('brick', [(xo, 0, Y[i] if i else 23.5), (xo, -back, Y[i] if i else 23.5), (xo, -back, top), (xo, 0, top)], B, (F.d[0] * g, F.d[1] * g, 0))
            for j in range(i + 1):                                                    # (each field of this bay, a floor each)
                y0, y1 = Y[j], Y[j + 1]; hi = y1 - (1.55 if j == i else 0.3); h_ = (w_ - 0.62) / 2
                for e in (-1, 1):
                    c = m + e * (h_ / 2 + 0.09); F.quad('plaster', [(c - h_ / 2, 0.03, y0 + 0.28), (c + h_ / 2, 0.03, y0 + 0.28), (c + h_ / 2, 0.03, hi - 0.45), (c - h_ / 2, 0.03, hi - 0.45)], WH, N); F.quad('plaster', [(c - h_ / 2, 0.03, hi - 0.45), (c + h_ / 2, 0.03, hi - 0.45), (c, 0.03, hi)], WH, N)
                small(F); F.box('brick', m - 0.09, m + 0.09, 0, 0.1, y0 + 0.2, hi - 0.2, BP, 'tb'); F.box('brick', x0, x1, 0, 0.12, y0, y0 + 0.24, BP, 'lr'); big(F)
            for j, xx in ((0, s0 + g * a),):                                             # (the rib on the bay's outer side goes up over it with a small tiled cap)
                c = xx - g * 0.24; F.box('brick', c - 0.26, c + 0.26, -back - 0.05, 0.26, 23.5, top + 0.45, B, 'b'); F.quad('concrete', [(c - 0.34, 0.36, top + 0.42), (c + 0.34, 0.36, top + 0.42), (c, -back / 2, top + 0.95)], COP, (N[0], N[1], 1.2))
                F.quad('concrete', [(c - 0.34, -back - 0.12, top + 0.42), (c + 0.34, -back - 0.12, top + 0.42), (c, -back / 2, top + 0.95)], COP, (-N[0], -N[1], 1.2))
                for h in (-1, 1): F.quad('concrete', [(c + h * 0.34, 0.36, top + 0.42), (c + h * 0.34, -back - 0.12, top + 0.42), (c, -back / 2, top + 0.95)], COP, (F.d[0] * h, F.d[1] * h, 1.2))
    F.k = k; F.box('brick', s0 - 0.24, s0 + 0.24, -back - 0.05, 0.26, 23.5, 40.3, B, 'b'); p = F.P(s0, -0.35, 0); k.lathe('concrete', p[0], p[1], [(0.4, 40.3), (0.05, 40.9)], COP, 4); q.k.lathe('paint', p[0], p[1], [(0.04, 40.8), (0.04, 41.3), (0.2, 41.45), (0.2, 41.6), (0.04, 41.75), (0.03, 42.7)], GOLD, 6); q.k.box('paint', p[0] - 0.03, p[0] + 0.03, p[1] - 0.55, p[1] + 0.45, 42.4, 42.62, GOLD, '')


def quoins(F, s, g):
    """The pale stones let into the brick up a corner, on both its sides."""
    for i in range(16):
        l = (0.95, 0.55, 0.8, 0.45)[i % 4]; y = 14.2 + i * 0.46; a, b = sorted((s, s + g * l)); F.box('stone', a - (0.03 if g > 0 else 0), b + (0.03 if g < 0 else 0), 0, 0.03, y, y + 0.44, dim(ST, 0.97 + 0.03 * (i % 3)), 'b')


def door(F, s, y0=6.35):
    """The west doorway: a pointed arch in five mouldings of pale stone, two leaves of studded oak under a glazed head."""
    N = F.dirs()[0]; h, sp, rise = 1.25, y0 + 2.75, 1.75; D = [(0.85, 0.3), (0.72, 0.3), (0.6, 0.1), (0.46, 0.14), (0.34, -0.05), (0.22, -0.02), (0.1, -0.22), (0.0, -0.3)]; A = [arcs(h, rise, d, 5) for d, _ in D]; n = len(A[0])
    F.cut(s, 2 * (h + 0.7), y0, sp + arcs(h, rise, 0.7)[5][1], 'point', arcs(h, rise, 0.7)[5][1], 0.05)
    for (P, o0), (Q, o1), c in zip(zip(A, [o for _, o in D]), zip(A[1:], [o for _, o in D[1:]]), (1, 0.9, 1.04, 0.88, 1.02, 0.86, 1)):
        for i in range(n - 1): a, b, c1, d1 = P[i], P[i + 1], Q[i + 1], Q[i]; m = (a[0] + b[0]) / 2; F.quad('stone', [(s + a[0], o0, sp + a[1]), (s + b[0], o0, sp + b[1]), (s + c1[0], o1, sp + c1[1]), (s + d1[0], o1, sp + d1[1])], dim(ST, c), (N[0] - F.d[0] * m * 0.4, N[1] - F.d[1] * m * 0.4, -0.3))
        for g in (-1, 1): F.quad('stone', [(s + g * abs(P[0][0]), o0, y0), (s + g * abs(Q[0][0]), o1, y0), (s + g * abs(Q[0][0]), o1, sp), (s + g * abs(P[0][0]), o0, sp)], dim(ST, c), (N[0] - F.d[0] * g * 0.6, N[1] - F.d[1] * g * 0.6, 0))
    for g in (-1, 1): F.box('stone', s + g * (h + 0.45) - 0.48, s + g * (h + 0.45) + 0.48, -0.2, 0.36, sp - 0.08, sp + 0.1, ST, '')
    P = A[0]
    for i in range(n - 1): a, b = P[i], P[i + 1]; m = (a[0] + b[0]) / 2; F.quad('stone', [(s + a[0], 0, sp + a[1]), (s + b[0], 0, sp + b[1]), (s + b[0], 0.3, sp + b[1]), (s + a[0], 0.3, sp + a[1])], ST, (F.d[0] * m, F.d[1] * m, 0.8))
    for g in (-1, 1): F.quad('stone', [(s + g * abs(P[0][0]), 0, y0), (s + g * abs(P[0][0]), 0.3, y0), (s + g * abs(P[0][0]), 0.3, sp), (s + g * abs(P[0][0]), 0, sp)], ST, (F.d[0] * g, F.d[1] * g, 0))
    d = arcs(h, rise, 0.03, 5); o = -0.3
    for i in range(n - 1): F.quad('glass', [(s + d[i][0], o, sp), (s + d[i + 1][0], o, sp), (s + d[i + 1][0], o, sp + d[i + 1][1]), (s + d[i][0], o, sp + d[i][1])], 0x6d7f92, N)
    F.quad('wood', [(s - h, o, y0), (s + h, o, y0), (s + h, o, sp), (s - h, o, sp)], DOOR, N); F.box('wood', s - h, s + h, o, o + 0.1, sp - 0.02, sp + 0.12, dim(DOOR, 0.8), 'lr'); small(F); F.box('wood', s - 0.05, s + 0.05, o, o + 0.06, y0, sp, dim(DOOR, 0.75), 'b')
    for x in (-0.62, 0, 0.62): F.box('wood', s + x - 0.03, s + x + 0.03, o, o + 0.06, sp, sp + rise * (0.6 if x else 0.9), dim(DOOR, 0.8), 'b')
    for g in (-1, 1):
        for i in range(3):
            for j in range(5): F.box('wood', s + g * (0.27 + 0.36 * i) - 0.13, s + g * (0.27 + 0.36 * i) + 0.13, o, o + 0.04, y0 + 0.2 + 0.5 * j, y0 + 0.58 + 0.5 * j, dim(DOOR, 1.12), 'b')
        lantern(F, s + g * 3.3, 9.9)
    big(F)


def lantern(F, s, y):
    """An iron lantern on a curled arm."""
    F.box('paint', s - 0.03, s + 0.03, 0, 0.7, y - 0.9, y - 0.84, 0x34353a, ''); F.box('paint', s - 0.03, s + 0.03, 0, 0.06, y - 1.5, y - 0.6, 0x34353a, ''); p = F.P(s, 0.68, 0); K = F.k
    K.lathe('lamp', p[0], p[1], [(0.1, y - 0.7), (0.19, y - 0.2)], 0xffdca2, 6, cap=False); K.lathe('paint', p[0], p[1], [(0.23, y - 0.2), (0.12, y - 0.05), (0.03, y + 0.1)], 0x34353a, 6)


def flanks():
    X = (-21.4, -14.0, -6.6, 3.0)
    F = wall((U0, 10.0), (-9.5, 9.2)); G = wall((-9.5, 9.2), (U1, 9.3)); s = lambda u: (u - U0) * F.L / (-9.5 - U0); z = lambda u: u + 9.5
    foot(F); foot(G); D = [(0, 0), (0.14, 0.05), (0.14, 0.25), (0, 0.42)]
    for i, u in enumerate(X):
        H, x = (F, s(u)) if u < -9.5 else (G, z(u)); splay(H, x, 2.9, 9.2, 20.9, 1.75, 0.95, 3, blind=0.0 if i == 0 else 2.6)
    for H, L in ((F, [(0, s(X[0]) - 1.45), (s(X[0]) + 1.45, s(X[1]) - 1.45), (s(X[1]) + 1.45, F.L)]), (G, [(0, z(X[2]) - 1.45), (z(X[2]) + 1.45, z(X[3]) - 1.45), (z(X[3]) + 1.45, G.L)])):
        for a, b in L: H.mould(a, b, 12.1, D, BP, 'brick', False)
        H.mould(0, H.L, EAVE - 0.9, [(0, 0), (0.12, 0), (0.12, 0.22), (0.22, 0.22), (0.22, 0.5), (0.36, 0.6), (0.36, 0.9), (0, 0.92)], B, 'brick', False); H.done(ends='')
    G.pipe(1.2, 6.0, EAVE, 0x6a5f58, 0.08); quoins(F, 0.0, 1)
    small(F); lantern(F, s(-24.6), 11.0); big(F); small(G); lantern(G, z(-2.0), 11.0); big(G)
    # the side to the courts: its windows start over the roofs that lean on it
    F = wall((U1, VN), (U0, -9.6)); w_ = lambda u: U1 - u; foot(F)
    for u in X: splay(F, w_(u), 2.6, 13.4, 20.9, 1.7, 0.7, 3)
    F.mould(0, F.L, EAVE - 0.9, [(0, 0), (0.12, 0), (0.12, 0.22), (0.22, 0.22), (0.22, 0.5), (0.36, 0.6), (0.36, 0.9), (0, 0.92)], B, 'brick', False); F.done(ends='')


def roofs():
    y = EAVE; u0, u1 = U0 + 0.9, U1 + 0.1
    for g, e, n in ((1, 9.95, (0, 15, 9.6)), (-1, -9.95, (0, -15, 9.6))):
        P = [(u0, e + (0.35 if g > 0 else 0), y - 0.05), (u1, e - (0.25 if g > 0 else 0), y - 0.05), (u1, MID, RIDGE), (u0, MID, RIDGE)]; t.face('pantiles', P, dim(TILE, 1 if g > 0 else 0.96), n)
        t.face('pantiles', [P[0], P[1], (P[1][0], P[1][1], y - 0.2), (P[0][0], P[0][1], y - 0.2)], dim(TILE, 0.8), (0, g, 0))
    t.bar('pantiles', (u0, MID, RIDGE), (u1, MID, RIDGE), 0.34, 0.24, dim(TILE, 0.94), 'az')
    for g, u, yy in ((1, 0.8, 27.6), (1, -14, 28.6), (-1, -10, 28.2)):                    # (dormers)
        v = MID + g * (RIDGE - yy) * 9.65 / (RIDGE - y); T = t.turn((u, v), 0 if g > 0 else 180); d = 1.5; T.box('wood', -0.75, 0.75, -d, 0.1, yy - 0.6, yy + 1.3, 0x8d6250, 'b'); T.box('glass', -0.42, 0.42, 0.1, 0.13, yy + 0.2, yy + 1.1, 0x3f4b58, 'b'); T.face('wood', [(-0.75, 0.1, yy + 1.3), (0.75, 0.1, yy + 1.3), (0, 0.1, yy + 2.1)], 0x8d6250, (0, 1, 0))
        for h in (-1, 1): T.face('pantiles', [(h * 0.95, 0.3, yy + 1.15), (h * 0.95, -d - 0.3, yy + 1.15), (0, -d - 0.6, yy + 2.25), (0, 0.3, yy + 2.25)], TILE, (h, 0, 0.9))
    # the east gable over the choir
    F = wall((U1, 9.3), (U1, VN), [(0, EAVE), (9.3 - MID, RIDGE + 0.4), (9.3 - VN, EAVE)], 4.4); F.copings(dim(TILE, 0.95), 0.18, 0.2, -0.6, 'pantiles'); F.done(ends='')


def choir():
    """The lower choir: old brick over limestone, pointed windows, the tiles hipped to the east."""
    e, C = 16.9, [(U1, 9.35), (36.9, 10.1), (38.6, -4.0), (37.6, -9.6), (U1, -8.6)]; F = wall(C[0], C[1], top=e); foot(F, top=7.9); D = [(0, 0), (0.12, 0.04), (0.12, 0.22), (0, 0.36)]; X = (4.4, 10.6, 16.8, 23.4)
    for x in X: splay(F, x, 2.0, 8.9, 14.9, 1.3, 0.6, 2)
    F.mould(0, F.L, e - 0.55, [(0, 0), (0.12, 0), (0.12, 0.2), (0.28, 0.3), (0.28, 0.55), (0, 0.56)], B, 'brick', False); F.done(ends='')
    for a, b, n in ((C[1], C[2], 2), (C[2], C[3], 1), (C[3], C[4], 3)):
        F = wall(a, b, top=e); foot(F, top=7.4)
        for i in range(n): splay(F, F.L * (i + 0.5) / n, 2.0, 8.9, 14.9, 1.3, 0.6, 2)
        F.mould(0, F.L, e - 0.55, [(0, 0), (0.12, 0), (0.12, 0.2), (0.28, 0.3), (0.28, 0.55), (0, 0.56)], B, 'brick', False); F.done(ends='')
    r0, r1, c = (U1, MID, 31.0), (26.2, MID, 31.0), dim(TILE, 1.02); o = lambda p, k_=0.045: (p[0] + (p[0] - 23) * k_, p[1] + (p[1] - MID) * k_, e - 0.05); P = [o(C[0], 0.04), o(C[1]), o(C[2]), o(C[3]), o(C[4], 0.04)]; P[0] = (U1, P[0][1], e - 0.05); P[4] = (U1, P[4][1], e - 0.05)
    t.face('pantiles', [P[0], P[1], r1, r0], c, (0, 14, 9.6)); t.face('pantiles', [P[1], P[2], r1], dim(c, 0.97), (12, 1, 12)); t.face('pantiles', [P[2], P[3], r1], dim(c, 0.96), (12, -2, 12)); t.face('pantiles', [P[3], P[4], r0, r1], dim(c, 0.95), (0, -14, 9.6)); t.bar('pantiles', r0, r1, 0.34, 0.24, dim(TILE, 0.94), 'az')
    for i in range(4): a, b = C[i], C[i + 1]; t.face('wood', [(*P[i][:2], e - 0.08), (*P[i + 1][:2], e - 0.08), (*b, e - 0.08), (*a, e - 0.08)], 0x7a5a4c, (0, 0, -1))      # (the eaves from below)
    for p in (P[1], P[3]): t.bar('pantiles', r1, p, 0.3, 0.2, dim(TILE, 0.94), 'az')


def turret():
    """The white turret astride the ridge, and the round stair beside the choir."""
    u, v, R = 7.5, -0.4, 1.78; T = t.turn((u, v), 0); P = lambda a, r: (u + r * math.cos(math.radians(a)), v + r * math.sin(math.radians(a))); y1 = 43.6
    for i in range(8):
        a = 45 * i; F = t.front(P(a + 22.5, R), P(a - 22.5, R), y1, 33.0, WH, part='plaster', proud=0.0); s = F.L / 2; N = F.dirs()[0]
        o = F.cut(s, 0.7, 38.4, 41.8, 'point', 0.6, 0.22); F.glaze(o, 0.22, 0x3c4854, False, False); F.string(0, F.L, 37.6, WH, 0.2, 0.12); F.done(ends='')
        F.quad('plaster', [(0, 0.02, y1), (F.L, 0.02, y1), (s, 0.02, 45.4)], WH, N); F.quad('concrete', [(-0.05, 0.12, y1 - 0.1), (s, 0.12, 45.6), (s, 0.12, 45.3), (0.12, 0.12, y1 - 0.1)], COP, N); F.quad('concrete', [(F.L + 0.05, 0.12, y1 - 0.1), (s, 0.12, 45.6), (s, 0.12, 45.3), (F.L - 0.12, 0.12, y1 - 0.1)], COP, N)
        for x in (-0.05, F.L + 0.05): F.quad('concrete', [(x, 0.14, y1 - 0.08), (s, 0.14, 45.62), (s, -1.0, 46.6)], dim(COP, 1.04), (N[0], N[1], 1.0))
    V = [math.radians(22.5 + 45 * i) for i in range(9)]; r0, r1, ya, yb = 1.8, 0.09, 43.5, 57.2; first = len(k.f)
    for i in range(8): a, b = V[i], V[i + 1]; m = (a + b) / 2; T.face('concrete', [(r0 * math.cos(a), r0 * math.sin(a), ya), (r0 * math.cos(b), r0 * math.sin(b), ya), (r1 * math.cos(b), r1 * math.sin(b), yb), (r1 * math.cos(a), r1 * math.sin(a), yb)], dim(COP, 0.95 + 0.07 * (i % 2)), (math.cos(m), math.sin(m), 0.12))
    for g in k.f[first:]: g.lift = 0.3
    fine = T.small()
    for i in range(8):                                                                       # (the small leaves up the cone's ribs)
        a = V[i]
        for j in range(1, 13): h = j / 13.5; r = r0 + (r1 - r0) * h; fine.box('concrete', *sorted((r * math.cos(a) - 0.09, r * math.cos(a) + 0.09)), *sorted((r * math.sin(a) - 0.09, r * math.sin(a) + 0.09)), ya + (yb - ya) * h, ya + (yb - ya) * h + 0.24, dim(COP, 1.08), 'b')
    T.lathe('concrete', 0, 0, [(0.09, 57.0), (0.3, 57.3), (0.09, 57.6), (0.06, 58.7)], dim(COP, 0.95), 6); T.box('concrete', -0.05, 0.05, -0.35, 0.35, 58.2, 58.32, dim(COP, 0.9), '')
    octagon(7.2, -8.6, 1.42, 4.4, 28.8, faces=(0, 3, 4, 5, 6, 7)); octagon(7.2, -8.6, 1.58, 28.8, 29.3, ST, 'stone'); octagon(7.2, -8.6, 1.7, 29.3, 31.0, TILE, 'pantiles', r1=0.08)


west(); flanks(); roofs(); choir(); turret()
if __name__ == '__main__':
    try: S.house(524, 729, 438.6, hide=True, r=60)
    except Exception as e: print('WARNING, the map\'s house was not found:', e)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k])
    S.save(dict(main=k, fine=f))
