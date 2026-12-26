"""Riga's Town Hall (Rigas Ratsnams, 1765 and 1840s, built anew in 2003) for the recipe `ratslaukums`: its long cream front of nineteen bays with brick-red corner pavilions,
the white portico of paired columns under a balcony, the pediment with its carving, the clock tower with its grey bulb and open lantern, the wings behind it told simply.

s runs along the front from its left end (south-west) as the square sees it, o out from its wall, y the height over the sea. Measured on the city's 3D model and street photographs.
"""
import math

import figurines as fg
from flatwork import *                                           # noqa: F401,F403
from riga import *                                               # noqa: F401,F403
import parts

CREAM, WHITE_, SHADE, RED, PLINTH, FRAME, ROOF, LEAD, BLACK, GILT, BRICKY = 0xf6e6bc, 0xf9f3e2, 0xd9cdb0, 0xd18b66, 0x7d726c, 0x565a66, 0xa9b0ba, 0x93a6b6, 0x26262c, 0xf0c04c, 0xb56a4c
A, B = (462.57, 445.07), (495.80, 395.63); Q, R_ = (448.64, 436.40), (481.80, 387.0); L = math.dist(A, B); D = ((B[0] - A[0]) / L, (B[1] - A[1]) / L); N = (-D[1], D[0]); C = L / 2
W = lambda s, o: (A[0] + D[0] * s + N[0] * o, A[1] + D[1] * s + N[1] * o)
YB, Y1, YS, Y2, YA, YE = 12.55, 13.62, 19.15, 19.8, 22.55, 24.0    # (the brick-toothed band, the first floor, the belt, the second floor, the cornice's foot and its top)


def build(S, k, f, ground):
    T = S.turn(k, S.O if hasattr(S, 'O') else (0, 0), 0, f); uv = S.uv; G0 = 5.75; T = S.turn(k, (0, 0), 0, f)
    from hel import Turn
    T = Turn(k, (0, 0), 0.0, f)

    def front(p0, p1, top=YE - 0.05, y0=G0 - 0.7, col=CREAM, part='plaster', **o): F = T.front(uv(p0), uv(p1), top, y0, col, part=part, proud=0.0, **o); return F, twin(F, f)
    joint = dict(col=dim(CREAM, 0.83))

    def bands(F, q, s0, s1):                                     # (the belts every part of the front has)
        F.mould(s0, s1, 12.42, [(0.0, 0), (0.1, 0.02), (0.12, 0.12), (0.08, 0.16), (0.08, 0.62), (0.2, 0.7), (0.24, 0.84), (0.44, 0.94), (0.46, 1.1), (0.0, 1.2)], WHITE_)
        n = max(1, round((s1 - s0) / 0.66)); [q.box('brick', s0 + (s1 - s0) * (i + 0.5) / n - 0.17, s0 + (s1 - s0) * (i + 0.5) / n + 0.17, 0.08, 0.1, 12.62, 13.0, BRICKY, 'blrt') for i in range(n)]
        F.mould(s0, s1, YS, [(0.0, 0), (0.06, 0.02), (0.08, 0.2), (0.22, 0.32), (0.34, 0.4), (0.36, 0.54), (0.0, 0.64)], WHITE_)
        F.mould(s0, s1, YA, [(0.0, 0), (0.06, 0.02), (0.06, 0.28), (0.12, 0.34), (0.12, 0.72), (0.3, 0.86), (0.6, 0.98), (0.64, 1.2), (0.72, 1.26), (0.74, 1.44), (0.0, 1.52)], WHITE_)
        F.box('granite', s0, s1, 0, 0.1, G0 - 0.7, 7.32, PLINTH, 'b'); F.mould(s0, s1, 7.3, [(0.0, 0), (0.14, 0.02), (0.14, 0.14), (0.0, 0.24)], WHITE_)

    def grooves(q, holes, s0, s1, y0=7.62, y1=12.4, h=0.52):     # (the ground floor's stone courses)
        G = join(*[rect(s0, y0 + h * i, s1, y0 + h * i + 0.045) for i in range(1, int((y1 - y0) / h) + 1)]); fill(q, 'plaster', G.difference(join(*[g.buffer(0.3) for g in holes])) if holes else G, 0.012, joint['col'])

    def cellar(F, q, s): F.quad('glass', [(s - 0.55, 0.105, 6.05), (s + 0.55, 0.105, 6.05), (s + 0.55, 0.105, 6.95), (s - 0.55, 0.105, 6.95)], 0x3b4048, F.dirs()[0]); q.bars(dict(s0=s - .55, s1=s + .55, s=s, w=1.1, y0=6.05, y1=6.95, sp=6.95, arc=None), -0.105, -0.13, FRAME, [(s, 0.05)], [], 0.06)

    def key(q, s, y, o=0.12): plate(q, 'plaster', Polygon([(s - 0.12, y - 0.2), (s + 0.12, y - 0.2), (s + 0.19, y + 0.26), (s - 0.19, y + 0.26)]), 0.0, o, WHITE_)

    def round_(F, q, s, w, y0, y1, case=0.24, brick=False):
        F.win(s, w, y0, y1, (2, 3), 'round', w / 2, FRAME, 0.07, 0.1, 0.62, 0.24, case, WHITE_, 0.07, None if brick else WHITE_, curtain=None); key(q, s, y1 + 0.08)
        if brick: F.box('plaster', s - w / 2 - 0.3, s + w / 2 + 0.3, 0, 0.1, y0 - 0.55, y0, WHITE_, 'b'); [q.box('plaster', s - w / 2 + 0.14 + 0.27 * i, s - w / 2 + 0.26 + 0.27 * i, 0.1, 0.105, y0 - 0.46, y0 - 0.1, SHADE, 'blrt') for i in range(5)]

    def flatwin(F, q, s, w=1.22, y0=19.95, y1=21.75, case=0.2, **o): F.win(s, w, y0, y1, (2, 2), None, 0, FRAME, 0.07, 0.1, 0.68, 0.2, case, WHITE_, 0.06, None, **o); F.box('plaster', s - 0.12, s + 0.12, 0, 0.13, y1 + 0.02, y1 + 0.32, WHITE_, 'b')

    def corner(F, q, s0, s1, xs, wall=True):                     # (a pavilion's bays: white archivolts on brick-red panels between white quoins)
        m = 0.92; P = lambda y0, y1: rect(s0 + m, y0, s1 - m, y1)
        OPEN = [arched(s, 1.42, 8.0, 10.7, 11.41) for s in xs], [arched(s, 1.42, 14.2, 16.95, 17.66) for s in xs], [rect(s - 0.61, 19.95, s + 0.61, 21.75) for s in xs]
        for (y0, y1), O in zip(((7.7, 12.2), (13.9, 18.95), (20.05, 22.4)), OPEN): fill(F, 'brick', P(y0, y1).difference(join(*O)), 0.03, RED, 1.9); plate(q, 'plaster', P(y0 - 0.0, y1).difference(P(y0, y1).buffer(-0.09)), 0.0, 0.07, WHITE_)
        for s in xs:
            round_(F, q, s, 1.42, 8.0, 11.41, brick=True); round_(F, q, s, 1.42, 14.2, 17.66, brick=True); flatwin(F, q, s, case=0.24); F.box('plaster', s - 0.8, s + 0.8, 0, 0.09, 19.8, 19.98, WHITE_, 'b'); cellar(F, q, s)
        ed = [s0 + m, *[e for s in xs for e in (s - 0.95, s + 0.95)], s1 - m]
        for y in (10.62, 16.87):
            for a, b in zip(ed[::2], ed[1::2]): b > a + 0.05 and F.box('plaster', a, b, 0, 0.09, y, y + 0.17, WHITE_, '')
        for e, d in ((s0, 1), (s1, -1)): [q.box('plaster', *sorted((e, e + d * (0.86 if j % 2 else 0.66))), 0, 0.05, y0 + 0.5 * j + 0.025, y0 + 0.5 * j + 0.475, WHITE_, 'b') for y0, n in ((7.62, 9), (13.75, 10), (20.0, 5)) for j in range(n)]

    def wing(F, q, s0, s1, xs):
        O = [arched(s, 1.36, 8.0, 10.75, 11.4) for s in xs]
        for s in xs: round_(F, q, s, 1.36, 8.0, 11.4, 0.2); cellar(F, q, s); F.win(s, 1.42, 14.05, 17.55, (2, 3), 'seg', 0.42, FRAME, 0.07, 0.1, 0.62, 0.24, 0.22, WHITE_, 0.08, WHITE_); key(q, s, 17.62); flatwin(F, q, s)
        grooves(q, O, s0 + 0.02, s1 - 0.02); st = [(a + b) / 2 for a, b in zip([xs[0] - 3.1, *xs], [*xs, xs[-1] + 3.1])]
        for m in st:
            m = min(max(m, s0 + 0.42), s1 - 0.42); F.box('plaster', m - 0.36, m + 0.36, 0, 0.08, 13.75, 18.5, WHITE_, 'b'); F.box('plaster', m - 0.44, m + 0.44, 0, 0.13, 18.5, 18.72, WHITE_, ''); plate(q, 'plaster', rect(m - 0.36, 20.05, m + 0.36, 22.35).difference(rect(m - 0.28, 20.13, m + 0.28, 22.27)), 0.0, 0.04, WHITE_)

    # ---- the long front: pavilion, wing, middle, wing, pavilion
    p1, w1, PR = 7.75, 24.3, 0.32; mid0, mid1 = w1, L - w1
    for m in (0, 1):
        F, q = front(W(0, PR), W(p1, PR)) if not m else front(W(L - p1, PR), W(L, PR)); xs = (2.78, 5.9); xs = xs if not m else tuple(p1 - x for x in xs[::-1]); corner(F, q, 0, p1, xs); bands(F, q, -0.0, p1); F.done((7.5, 13.0, 19.3), 'lr', False)
        F, q = front(W(p1, 0), W(w1, 0)) if not m else front(W(L - w1, 0), W(L - p1, 0)); xs = [2.18 + 3.05 * i for i in range(5)]; xs = xs if not m else [w1 - p1 - x for x in xs[::-1]]; wing(F, q, 0, w1 - p1, xs); bands(F, q, 0, w1 - p1); F.pipe(0.12 if m else w1 - p1 - 0.12, G0, 22.4, WHITE_); F.done((7.5, 13.0, 19.3), '', False)
    F, q = front(W(mid0, PR), W(mid1, PR)); w = F.L; c = w / 2; XS = (c - 3.2, c, c + 3.2); bands(F, q, 0, w); FC = F
    for s in XS:
        F.door(s, 1.75, 6.62, 11.6, 'round', 0.87, 0x5a3b2e, 2, 0.26, 0x4a352c, 0.5, 0.26, WHITE_, 0.09); key(q, s, 11.7)
        F.win(s, 1.36, 14.15, 17.2, (2, 3), 'round', 0.68, FRAME, 0.07, 0.1, 0.6, 0.26, 0.22, WHITE_, 0.08, WHITE_); key(q, s, 17.3); flatwin(F, q, s)
    fill(F, 'brick', rect(1.15, 13.95, w - 1.15, 18.35).difference(join(*[arched(s, 1.36, 14.15, 16.52, 17.2) for s in XS])), 0.025, RED, 1.9); fill(F, 'brick', join(*[rect(s - 1.12, 20.05, s + 1.12, 22.4).difference(rect(s - 0.61, 19.95, s + 0.61, 21.75)) for s in XS]), 0.025, RED)
    hs = lambda s, y0, y1, r=0.17: (F.k.lathe('plaster', *F.P(s, 0.1, 0)[:2], [(r * 1.45, y0), (r * 1.45, y0 + 0.14), (r * 1.05, y0 + 0.24), (r, y0 + 0.5), (r * 0.86, y1 - 0.34), (r * 1.25, y1 - 0.26), (r * 1.3, y1 - 0.12), (r * 1.7, y1 - 0.02), (r * 1.7, y1)], WHITE_, 8))
    for s in (c - 5.1, c - 4.62, c - 1.6, c + 1.6, c + 4.62, c + 5.1): F.box('plaster', s - 0.27, s + 0.27, 0, 0.36, 13.7, 14.1, WHITE_, 'b'); hs(s, 14.1, 18.3)
    F.box('plaster', 0.5, w - 0.5, 0, 0.3, 18.3, 18.55, WHITE_, ''); F.box('plaster', 0.55, w - 0.55, 0, 0.24, 18.55, 19.15, CREAM, 'bt'); letters(q, c, 18.72, 'RĪGAS DOME', 0.3, dim(CREAM, 0.62), 0.25)
    for s in (0.32, w - 0.32): [q.box('plaster', s - 0.3, s + 0.3, 0, 0.06, y0 + 0.5 * j + 0.025, y0 + 0.5 * j + 0.475, WHITE_, 'b') for y0, n in ((7.62, 9), (13.75, 9), (20.0, 5)) for j in range(n)]
    for s in (0.95, c - 1.6, c + 1.6, w - 0.95): F.box('plaster', s - 0.28, s + 0.28, 0, 0.09, 19.85, 22.3, WHITE_, 'b'); F.box('plaster', s - 0.34, s + 0.34, 0, 0.14, 22.3, 22.55, WHITE_, '')
    F.done((7.5, 13.0, 19.3), 'lr', False)

    # ---- the pediment: its field, the carved arms between leaves, the rakes, the statue on its top
    y0, ap = YE + 0.02, 27.35; tr = Polygon([(-0.75, y0), (w + 0.75, y0), (c, ap)]); fill(F, 'plaster', tr, 0.02, CREAM, 0); inn = Polygon([(1.6, y0 + 0.28), (w - 1.6, y0 + 0.28), (c, ap - 0.72)]); fill(F, 'brick', inn, 0.045, RED); plate(q, 'plaster', inn.buffer(0.09).difference(inn), 0.02, 0.1, WHITE_)
    [F.slope('plaster', a, ya, b, yb, t, p, WHITE_, -2.2) for (a, ya, b, yb) in ((-0.82, y0 - 0.02, c, ap), (c, ap, w + 0.82, y0 - 0.02)) for t, p in ((0.16, 0.5), (0.34, 0.78))]
    g = Polygon([(c - 0.62, 26.25), (c + 0.62, 26.25), (c + 0.55, 25.25), (c, 24.45), (c - 0.55, 25.25)]); plate(F, 'plaster', g, 0.045, 0.22, WHITE_); plate(q, 'plaster', join(rect(c - 0.36, 25.3, c + 0.36, 25.5), rect(c - 0.36, 25.5, c - 0.2, 26.0), rect(c + 0.2, 25.5, c + 0.36, 26.0), rect(c - 0.09, 25.5, c + 0.09, 25.85)), 0.22, 0.3, SHADE); F.box('plaster', c - 0.4, c + 0.4, 0.045, 0.28, 26.25, 26.5, WHITE_, '')
    for e in (-1, 1):
        curl = [strip([(c + e * x, y) for x, y in pts], t) for pts, t in (([(0.75, 24.7), (1.3, 25.6), (1.85, 25.55), (1.95, 25.1), (1.6, 24.95)], 0.2), ([(1.2, 24.65), (2.2, 24.7), (2.7, 25.1), (3.0, 24.85), (2.75, 24.62)], 0.17), ([(2.4, 24.6), (3.3, 24.62), (3.9, 24.75), (4.2, 24.6)], 0.13), ([(0.8, 25.4), (1.05, 26.0), (0.75, 26.2)], 0.14))]
        leaf = [disc(c + e * x, y, r, 7) for x, y, r in ((1.62, 25.1, 0.2), (2.78, 24.75, 0.17), (2.15, 25.3, 0.15), (3.5, 24.8, 0.12))]; plate(F, 'plaster', join(*curl, *leaf).intersection(inn.buffer(-0.02)), 0.045, 0.19, WHITE_, fine=q)
    P0 = uv(W(C, PR - 0.35)); T.box('plaster', P0[0] - 0.42, P0[0] + 0.42, P0[1] - 0.42, P0[1] + 0.42, ap - 0.3, ap + 0.5, WHITE_)
    lady = fg.man('robe', (((-.28, .02, 1.16), (-.3, .2, 1.05)), ((.32, .0, 1.48), (.36, .06, 1.86))), head='crown', look=.2, n=900, seed=3.); fg.stand(k, 'plaster', lady, *P0, ap + 0.5, 2.05, N, WHITE_); a, b = fg.at(*P0, ap + 0.5, 2.05, N, (.36, .06, 1.75)), fg.at(*P0, ap + 0.5, 2.05, N, (.42, .06, 2.5)); f.bar('metal', a, b, 0.05, 0.03, GILT)

    # ---- the portico: pairs of columns on tall pedestals, the toothed beam, the balcony and its flags
    X0, X1, OP, OB = C - 6.15, C + 6.15, 4.15, PR; y6 = 6.6; e0, e1 = X0, X1; FP, qp = front(W(e0, OP), W(e1, OP), 13.6, G0 - 0.7, WHITE_); wp = FP.L
    cols = [0.62, 1.52, wp / 2 - 1.62, wp / 2 + 1.62, wp - 1.52, wp - 0.62]; ped = [(0.1, 2.02), (wp / 2 - 2.1, wp / 2 - 1.14), (wp / 2 + 1.14, wp / 2 + 2.1), (wp - 2.02, wp - 0.1)]; at = lambda s, o: uv(W(e0 + s, o))
    for a, b in ped:
        FP.box('plaster', a, b, -1.0, -0.06, G0 - 0.7, 7.75, WHITE_, 'b'); FP.box('plaster', a, b, -1.0, -1.0, G0 - 0.7, 7.75, WHITE_, 'wlrtb'); FP.quad('plaster', [(a, -1.0, G0 - 0.7), (b, -1.0, G0 - 0.7), (b, -1.0, 7.75), (a, -1.0, 7.75)], WHITE_, (-N[0], -N[1], 0))
        FP.box('plaster', a - 0.08, b + 0.08, -1.08, 0.02, 7.75, 7.95, WHITE_, ''); FP.box('plaster', a - 0.06, b + 0.06, -1.06, 0.0, G0 - 0.7, 6.15, WHITE_, 'b')
        if b - a > 1.5: qp.box('metal', a + 0.58, b - 0.58, -0.06, -0.03, 6.75, 7.45, 0x7fb3a2, '')
        S.wall(*[W(e0 + s, OP + o) for s, o in ((a, -1.05), (b, -1.05), (b, 0.02), (a, 0.02), (a, -1.05))], top=11.0)
    for s in cols: T.column(*at(s, OP - 0.52), 7.95, 12.42, 0.31, WHITE_, 'doric', 12)
    for s in (0.62, wp - 0.62): FC.box('plaster', *sorted((e0 + s - mid0 - 0.32, e0 + s - mid0 + 0.32)), 0, 0.3, 6.0, 12.42, WHITE_, 'b')
    pt = [at(0.18, PR), at(0.18, OP - 0.1), at(wp - 0.18, OP - 0.1), at(wp - 0.18, PR)]
    FP.box('plaster', 0.18, wp - 0.18, -0.94, -0.1, 12.42, 13.05, WHITE_, 't')
    for a, b in ((0.18, 1.02), (wp - 1.02, wp - 0.18)): FP.box('plaster', a, b, -(OP - PR), -0.94, 12.42, 13.05, WHITE_, 'wt')
    T.mould(pt, [(0.0, 13.0), (0.16, 13.06), (0.36, 13.18), (0.38, 13.36), (0.0, 13.46)], WHITE_, closed=False); FP.quad('plaster', [(0.18, -(OP - PR), 12.95), (wp - 0.18, -(OP - PR), 12.95), (wp - 0.18, -0.1, 12.95), (0.18, -0.1, 12.95)], WHITE_, (0, 0, -1)); FP.quad('flags', [(-0.15, -(OP - PR), 13.45), (wp + 0.15, -(OP - PR), 13.45), (wp + 0.15, 0.2, 13.45), (-0.15, 0.2, 13.45)], 0xcfc6b2, (0, 0, 1))
    sides_ = [(FP, qp, 0.18, wp - 0.18)]; FL, ql = front(W(e0 + 0.18, PR), W(e0 + 0.18, OP - 0.1), 13.6, 12.4, WHITE_); FR, qr = front(W(e1 - 0.18, OP - 0.1), W(e1 - 0.18, PR), 13.6, 12.4, WHITE_)
    for Z, z, o in ((FP, qp, -0.1), (FL, ql, 0.0), (FR, qr, 0.0)):
        n = round(Z.L / 0.62); [z.box('brick', Z.L * (i + 0.5) / n - 0.16, Z.L * (i + 0.5) / n + 0.16, o, o + 0.02, 12.56, 12.94, BRICKY, 'blrt') for i in range(n)]
        s0, s1 = (0.2, Z.L - 0.2) if Z is FP else (0.0, Z.L); posts = [s0 + 0.2, *([Z.L / 2 - 1.62, Z.L / 2 + 1.62] if Z is FP else []), s1 - 0.2]
        for p in posts: Z.box('plaster', p - 0.2, p + 0.2, o - 0.36, o + 0.04, 13.4, 14.5, WHITE_, 'b')
        Z.box('plaster', s0, s1, o - 0.32, o, 13.42, 13.6, WHITE_, 'b'); Z.box('plaster', s0 - 0.04, s1 + 0.04, o - 0.36, o + 0.06, 14.32, 14.5, WHITE_, '')
        for a, b in zip(posts, posts[1:]):
            m = max(1, round((b - a - 0.4) / 0.27)); [z.k.lathe('plaster', *z.P(a + 0.2 + (b - a - 0.4) * (i + 0.5) / m, o - 0.16, 0)[:2], [(0.05, 13.6), (0.1, 13.8), (0.045, 14.05), (0.075, 14.32)], WHITE_, 5, False) for i in range(m)]
    # (its floor and the steps between the pedestals; a car can climb them)
    fl = [W(e0 + 0.1, PR), W(e1 - 0.1, PR), W(e1 - 0.1, OP - 1.0), W(e0 + 0.1, OP - 1.0)]; paved(S, k, fl, y6, 0xb9b2a8, 'flags', 3.0); S.slab(fl, y6); y5 = ground(*W(C, OP + 1.2)) + 0.02
    for a, b in ((2.02, wp / 2 - 2.1), (wp / 2 - 1.14, wp / 2 + 1.14), (wp / 2 + 2.1, wp - 2.02)): steps(S, k, W(e0 + a, OP - 1.0), W(e0 + b, OP - 1.0), 1.55, y5, y6, 0xaaa49c)
    for (u, v), g in (((0.1, 0.0), -1), ((wp - 0.1, 0.0), 1)): FP.box('stone', u - 0.12, u + 0.12, -(OP - PR), -1.0, G0 - 0.7, y6, 0xb9b2a8, 'w')
    for i, cs in enumerate(((0x9b2335, 0xf6f3ee, 0x9b2335), (0x2f6fc4, 0xf2cf3e), (0x2b4a9c, 0x2b4a9c), (0xf4f4f4, 0x4a93d8))):     # (Latvia's flag, Ukraine's, Europe's, the city's)
        s = wp / 2 - 1.2 + 1.35 * i; a, b = FP.P(s, -0.02, 14.4), FP.P(s + 0.12, 0.95, 16.7); k.bar('metal', a, b, 0.05, 0.05, 0xd9d6cf); u = lambda t, h: tuple(a[j] + (b[j] - a[j]) * t for j in (0, 1, 2)); n = len(cs)
        for j, col in enumerate(cs):
            sh = ((0.0, 0.4), (0.4, 0.6), (0.6, 1.0)) if n == 3 else tuple((e / n, (e + 1) / n) for e in range(n)); t0, t1 = (0.98 - 0.5 * h for h in sh[j]); drop = lambda t, x: (lambda p: (p[0] + D[0] * x * 0.8 + N[0] * x * 0.16, p[1] + D[1] * x * 0.8 + N[1] * x * 0.16, p[2] - x * 0.62))(u(t, 0))
            for x0, x1 in ((0.0, 0.55), (0.55, 1.1)): k.face('sheet', [drop(t0, x0), drop(t0, x1), drop(t1, x1), drop(t1, x0)], col, (*N, 0.2))

    # ---- both ends of the main house
    FS, qs = front(W(0, -16.4), W(0, PR)); w = FS.L; xs = [w / 2 + 3.05 * i for i in (-2, -1, 0, 1, 2)]
    for i, s in enumerate(xs):
        if i == 2:
            for (y0, y1), O in zip(((7.7, 12.2), (13.9, 18.95), (20.05, 22.4)), (arched(s, 1.42, 8.0, 10.7, 11.41), arched(s, 1.42, 14.2, 16.95, 17.66), rect(s - 0.61, 19.95, s + 0.61, 21.75))): fill(FS, 'brick', rect(s - 1.42, y0, s + 1.42, y1).difference(O), 0.03, RED, 1.9)
            for e in (-1, 1): [FS.box('plaster', *sorted((s + e * 1.42, s + e * 1.62)), 0, 0.1, y0, y1, WHITE_, 'b') for y0, y1 in ((7.6, 12.4), (13.75, 19.1), (19.9, 22.5))]
        round_(FS, qs, s, 1.36, 8.0, 11.4, 0.2, i == 2); cellar(FS, qs, s); round_(FS, qs, s, 1.36, 14.1, 17.6, 0.2, i == 2); flatwin(FS, qs, s)
    grooves(qs, [arched(s, 1.36, 8.0, 10.75, 11.4) for s in xs] + [rect(xs[2] - 1.32, 7, xs[2] + 1.32, 13)], 0.7, w - 0.9); bands(FS, qs, 0, w)
    for e, d in ((0, 1), (w, -1)): [qs.box('plaster', *sorted((e, e + d * (0.86 if j % 2 else 0.66))), 0, 0.05, y0 + 0.5 * j + 0.025, y0 + 0.5 * j + 0.475, WHITE_, 'b') for y0, n in ((7.62, 9), (13.75, 10), (20.0, 5)) for j in range(n)]
    FS.done((7.5, 13.0, 19.3), '', False)
    FN, qn = front(W(L, PR), W(L, -16.4)); w = FN.L; xs = [2.4 + 3.05 * i for i in range(5)]
    for i, s in enumerate(xs): round_(FN, qn, s, 1.36, 8.0, 11.4, 0.2); cellar(FN, qn, s); round_(FN, qn, s, 1.36, 14.1, 17.6, 0.2); flatwin(FN, qn, s)
    grooves(qn, [arched(s, 1.36, 8.0, 10.75, 11.4) for s in xs], 0.9, w - 0.1); bands(FN, qn, 0, w); [qn.box('plaster', 0, 0.86 if j % 2 else 0.66, 0, 0.05, y0 + 0.5 * j + 0.025, y0 + 0.5 * j + 0.475, WHITE_, 'b') for y0, n in ((7.62, 9), (13.75, 10), (20.0, 5)) for j in range(n)]; FN.done((7.5, 13.0, 19.3), '', False)
    FB, qb = front(W(L, -16.4), W(0, -16.4), 24.0, G0 - 0.7, CREAM); w = FB.L
    for i in range(18):                                          # (its back, over the wings: plain windows)
        s = 2.2 + (w - 4.4) * i / 17; [FB.quad('glass', [(s - 0.6, 0.02, y0), (s + 0.6, 0.02, y0), (s + 0.6, 0.02, y1), (s - 0.6, 0.02, y1)], 0x4b5768, FB.dirs()[0]) for y0, y1 in ((8.1, 11.2), (14.2, 17.3), (20.0, 21.8))]
    FB.mould(0, w, 23.2, [(0.0, 0), (0.2, 0.3), (0.3, 0.8), (0.0, 0.85)], WHITE_); FB.done((13.0,), '', False)

    # ---- the roof: a curve of grey sheets with rows of roof lights, flat behind, its ends of glass
    up = lambda s, o, y: (*uv(W(s, o)), y); prof = [(0.05, 24.02), (-0.6, 24.35), (-1.67, 26.0), (-2.97, 27.0), (-4.5, 28.0), (-7.2, 29.05), (-9.2, 29.95), (-15.6, 30.1), (-16.4, 29.3), (-16.4, 24.0)]; r0, r1 = 5.4, L - 5.6; tw = (C - 3.0, C + 3.0)
    for a, b in ((r0, tw[0]), (tw[0], tw[1]), (tw[1], r1)):
        n = max(1, round((b - a) / 5.5))
        for (o0, y0), (o1, y1) in zip(prof, prof[1:]):
            for i in range(n): s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; T.face('metal' if False else 'boards', [up(s0, o0, y0), up(s1, o0, y0), up(s1, o1, y1), up(s0, o1, y1)], ROOF, (N[0] * (y1 - y0) if o0 != o1 else -N[0], N[1] * (y1 - y0) if o0 != o1 else -N[1], abs(o1 - o0) + 0.01), uv=None)
    for s, e in ((r0, -1), (r1, 1)): T.face('panes', [up(s, o, y) for o, y in prof[::-1]], 0x5a6878, (e * D[0], e * D[1], 0)); T.face('flags', [up(s, 0.2, 23.6), up(0 if e < 0 else L, 0.2, 23.6), up(0 if e < 0 else L, -16.4, 23.6), up(s, -16.4, 23.6)], 0x8f8f94, (0, 0, 1))
    for F_, w_ in ((FS, FS.L), (FN, FN.L)): F_.box('plaster', 0, w_, -0.4, 0.0, 23.5, YE + 0.05, WHITE_, 'blr')
    t = T.small(); nr = 22
    for i in range(nr + 1): s = r0 + (r1 - r0) * i / nr; abs(s - C) > 6.4 and t.tube('metal', [up(s, o - 0.05, y + 0.06) for o, y in prof[1:8]], 0.05, dim(ROOF, 0.86), 3)
    for a, b in ((r0, C - 6.2), (C + 6.2, r1)):                  # (the snow's rail along the eave)
        for y in (0.28, 0.45): t.tube('metal', [up(a, -0.75, 24.5 + y), up(b, -0.75, 24.5 + y)], 0.02, BLACK, 3)
        for i in range(13): s = a + (b - a) * i / 12; t.bar('metal', up(s, -0.7, 24.45), up(s, -0.8, 24.98), 0.03, 0.03, BLACK)
        for i in range(3): s = a + (b - a) * (0.2 + 0.3 * i); t.lathe('metal', *uv(W(s, -3.6)), [(0.13, 27.2), (0.13, 28.6), (0.17, 28.6), (0.17, 28.75)], 0x5a5e66, 6)
    # (the pediment's own roof, back into it)
    ridge = up(C, -7.4, ap + 0.32); [T.face('boards', [up(C + e * 6.2, PR + 0.4, y0 - 0.0 + 24.05 - y0), up(C, PR + 0.4, ap + 0.34), ridge, up(C + e * 6.2, -0.9, 24.6)], ROOF, (e * D[0], e * D[1], 1.6)) for e in (-1, 1)]

    # ---- the clock tower
    TC = W(C, -8.07); t_ = Turn(k, uv(TC), math.atan2(D[1], D[0]), f); ts = t_.small()                                     # (u along the front, v out to the square... turned so that all four sides are alike)
    sq = lambda h: [(-h, h), (h, h), (h, -h), (-h, -h)]

    def sides4(h, top, y0, col=CREAM):
        for i in range(4): r = t_.turn((0, 0), 90 * i); F = r.front((-h, h), (h, h), top, y0, col, part='plaster', proud=0.0); yield i, F, twin(F, f)
    for i, F, q in sides4(2.7, 30.5, 25.0): F.mould(-0.0, 5.4, 30.2, [(0.0, 0), (0.1, 0.06), (0.3, 0.2), (0.62, 0.36), (0.66, 0.6), (0.0, 0.66)], WHITE_); plate(q, 'plaster', rect(1.3, 28.6, 4.1, 29.8).difference(rect(1.42, 28.72, 3.98, 29.68)), 0, 0.05, WHITE_); F.done((), '', False)
    t_.face('flags', [(*p, 30.84) for p in sq(3.3)], 0xb9b2a8, (0, 0, 1))
    for i in range(4):                                           # (the balcony's rail of iron scrolls)
        r = ts.turn((0, 0), 90 * i); r.bar('metal', (-3.2, 3.2, 31.95), (3.2, 3.2, 31.95), 0.07, 0.06, BLACK); r.bar('metal', (-3.2, 3.2, 30.98), (3.2, 3.2, 30.98), 0.05, 0.04, BLACK); r.bar('metal', (-3.2, 3.2, 31.68), (3.2, 3.2, 31.68), 0.03, 0.03, BLACK)
        for j in range(11): x = -3.2 + 0.64 * j; r.bar('metal', (x, 3.2, 30.84), (x, 3.2, 31.95), 0.045, 0.045, BLACK)
        for j in range(10): x = -2.88 + 0.64 * j; r.tube('metal', [(x + 0.2 * math.cos(a) * (1 - a / 14), 3.2, 31.33 + 0.27 * math.sin(a) * (1 - a / 14)) for a in [math.pi / 3 * m for m in range(9)]], 0.02, BLACK, 3)
    h = 2.42
    for i, F, q in sides4(h, 36.0, 30.8):
        m = h; F.win(m, 1.55, 31.05, 34.6, (2, 3), 'round', 0.77, FRAME, 0.07, 0.1, 0.62, 0.3, 0.2, WHITE_, 0.08, None, lit=False, curtain=False); key(q, m, 34.68)
        for s in (0.26, 0.86, 2 * h - 0.86, 2 * h - 0.26): F.box('plaster', s - 0.22, s + 0.22, 0, 0.12, 30.84, 31.5, WHITE_, 'b'); F.box('plaster', s - 0.17, s + 0.17, 0, 0.1, 31.5, 34.95, WHITE_, 'bt'); F.box('plaster', s - 0.23, s + 0.23, 0, 0.18, 34.95, 35.2, WHITE_, '')
        F.mould(0, 2 * h, 35.2, [(0.0, 0), (0.14, 0.02), (0.16, 0.36), (0.3, 0.46), (0.5, 0.58), (0.52, 0.74), (0.0, 0.82)], WHITE_); F.done((), '', False)
        g = Polygon([(-0.2, 35.95), (2 * h + 0.2, 35.95), (h, 37.15)]); fill(F, 'plaster', g, 0.1, CREAM); [F.slope('plaster', a, ya, b, yb, 0.2, 0.55, WHITE_, -0.6) for a, ya, b, yb in ((-0.5, 35.92, h, 37.15), (h, 37.15, 2 * h + 0.5, 35.92))]
    t_.face('metal', [(*p, 36.0) for p in sq(2.9)], ROOF, (0, 0, 1)); h = 2.12
    for i, F, q in sides4(h, 40.3, 35.9):                        # (the clocks: a dark red dial in a gilded ring under an arched cornice)
        m = h; F.box('plaster', 0, 2 * h, 0, 0.1, 36.0, 37.35, WHITE_, 'b'); F.mould(-0.1, 2 * h + 0.1, 37.35, [(0.0, 0), (0.2, 0.05), (0.22, 0.2), (0.0, 0.26)], WHITE_)
        for s in (0.32, 2 * h - 0.32): F.box('plaster', s - 0.3, s + 0.3, 0, 0.12, 37.6, 40.1, WHITE_, 'b'); F.box('plaster', s - 0.36, s + 0.36, 0, 0.2, 40.1, 40.35, WHITE_, '')
        y = 38.95; plate(F, 'paint', disc(m, y, 0.98, 20), 0.0, 0.1, GILT); fill(F, 'paint', disc(m, y, 0.86, 20), 0.11, 0x6a2c2a)
        for j in range(12): a = math.pi / 6 * j; F.quad('paint', [(m + r * math.sin(a) + e * math.cos(a), 0.12, y + r * math.cos(a) - e * math.sin(a)) for r, e in ((0.62, -0.035), (0.62, 0.035), (0.8, 0.05), (0.8, -0.05))], GILT, F.dirs()[0])
        for a, l, w_ in ((-math.pi / 3 + 0.08, 0.46, 0.045), (math.pi / 3 * 0.9, 0.68, 0.03)): F.quad('paint', [(m + r * math.sin(a) + e * math.cos(a), 0.135, y + r * math.cos(a) - e * math.sin(a)) for r, e in ((-0.12, -w_), (-0.12, w_), (l, w_ * 0.5), (l, -w_ * 0.5))], GILT, F.dirs()[0])
        arch = [(m + 1.28 * math.cos(a), 40.12 + 0.78 * math.sin(a)) for a in [math.pi * j / 8 for j in range(9)]]; o_ = [(m + 1.52 * math.cos(a), 40.12 + 1.0 * math.sin(a)) for a in [math.pi * j / 8 for j in range(9)]]
        fill(F, 'plaster', Polygon([(m - 1.5, 39.9), *arch[::-1], (m + 1.5, 39.9)]), 0.03, CREAM); g = Polygon([*o_, *arch[::-1]]); fill(F, 'plaster', g, 0.34, WHITE_); rim(F, 'plaster', g, -0.5, 0.34, WHITE_)
        for a, b in ((-0.1, m - 1.4), (m + 1.4, 2 * h + 0.1)): F.mould(a, b, 40.3, [(0.0, 0), (0.12, 0.05), (0.32, 0.16), (0.34, 0.32), (0.0, 0.36)], WHITE_)
        F.done((), '', False)
    N16 = 16; bulb = [(2.3, 40.6), (2.42, 41.05), (2.66, 41.4), (2.72, 41.75), (2.6, 42.1), (2.25, 42.45), (1.75, 42.72), (1.42, 42.9), (1.36, 43.05)]
    t_.lathe('metal', 0, 0, bulb, LEAD, N16, False); k_ = dim(LEAD, 0.85)
    for j in range(N16): a = 2 * math.pi * (j + 0.5) / N16; ts.tube('metal', [((r + 0.02) * math.cos(a), (r + 0.02) * math.sin(a), y) for r, y in bulb[1:-1]], 0.05, k_, 3)
    t_.lathe('plaster', 0, 0, [(1.42, 43.0), (1.46, 43.2), (1.2, 43.26)], CREAM, 8, True)
    for i in range(4):                                           # (the open lantern: a round arch each way, balusters in its foot)
        r = t_.turn((0, 0), 90 * i); F = r.front((-1.06, 1.06), (1.06, 1.06), 46, 43, CREAM, part='plaster', proud=0.0); q = twin(F, f); o_ = arched(1.06, 1.12, 43.6, 44.8, 45.36, 10); g = rect(0, 43.15, 2.12, 45.6).difference(o_); fill(F, 'plaster', g, 0.0, CREAM); fill(F, 'plaster', g, -0.26, CREAM, out=tuple(-x for x in F.dirs()[0])); rim(F, 'plaster', o_, -0.26, 0.0, CREAM, True)
        for s in (0.24, 1.88): F.box('plaster', s - 0.17, s + 0.17, 0, 0.09, 43.2, 45.5, WHITE_, 'b')
        F.box('plaster', 0.5, 1.62, -0.2, -0.05, 44.02, 44.12, WHITE_, 'lr'); [q.box('plaster', 0.62 + 0.2 * j, 0.7 + 0.2 * j, -0.16, -0.08, 43.6, 44.02, WHITE_, 'bt') for j in range(5)]; F.mould(-0.12, 2.24, 43.6 - 0.12, [(0.0, 0), (0.14, 0.03), (0.14, 0.1), (0.0, 0.13)], WHITE_)
    t_.lathe('plaster', 0, 0, [(0.9, 45.5), (1.24, 45.52), (1.3, 45.62), (1.5, 45.7), (1.52, 45.84), (1.1, 45.9)], WHITE_, 8, False)
    t_.lathe('metal', 0, 0, [(1.2, 45.84), (1.44, 46.0), (1.5, 46.2), (1.3, 46.42), (0.85, 46.6), (0.4, 46.76), (0.22, 46.95), (0.2, 47.1)], LEAD, 12); t_.lathe('paint', 0, 0, [(0.02, 47.05), (0.24, 47.16), (0.32, 47.38), (0.24, 47.6), (0.05, 47.72), (0.05, 47.95)], GILT, 10)
    t_.lathe('metal', 0, 0, [(0.045, 47.7), (0.03, 49.75)], BLACK, 5); t_.lathe('paint', 0, 0, [(0.01, 48.2), (0.12, 48.3), (0.01, 48.4)], GILT, 6)
    F = t_.front((-0.75, 0.0), (0.75, 0.0), 50, 48, GILT, part='sheet', proud=0.0); fill(F, 'sheet', join(Polygon([(0.05, 48.85), (0.4, 48.72), (0.62, 48.78), (0.72, 48.66), (1.05, 48.78), (1.45, 48.68), (1.3, 48.95), (1.5, 49.1), (1.1, 49.12), (0.95, 49.4), (0.78, 49.12), (0.4, 49.1)])), 0.0, GILT)

    # ---- the wings behind: grey stone panels and big panes, dark eaves, a tall block of glass
    PAN, DK = 0xcfc8bd, 0x33363d

    def blockhouse(ring, top, col=PAN, rows=((7.0, 9.4), (10.4, 12.8), (13.8, 16.2), (17.2, 19.6)), roof=0x868d96, part='panels', only=None, step=3.1, w=1.7, eave=0.5):
        n = len(ring)
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]; Z, z = front(a, b, top, G0 - 0.8, col, part); T.face(part, [Z.P(0, 0, G0 - 0.8), Z.P(Z.L, 0, G0 - 0.8), Z.P(Z.L, 0, top), Z.P(0, 0, top)], col, Z.dirs()[0])
            if only is not None and i not in only: continue
            m = max(1, int((Z.L - 0.8) / step))
            for j in range(m):
                s = Z.L * (j + 0.5) / m
                for y0, y1 in rows:
                    if y1 > top - 0.5: continue
                    Z.quad('glass', [(s - w / 2, 0.02, y0), (s + w / 2, 0.02, y0), (s + w / 2, 0.02, y1), (s - w / 2, 0.02, y1)], lambda u, v, y, y1=y1: 0x4b5768 if y < y1 - 0.1 else 0x64728a, Z.dirs()[0]); z.box('metal', s - w / 2 - 0.05, s - w / 2 + 0.03, 0, 0.09, y0, y1, DK, 'bwt'); z.box('metal', s + w / 2 - 0.03, s + w / 2 + 0.05, 0, 0.09, y0, y1, DK, 'bwt'); z.box('metal', s - 0.03, s + 0.03, 0, 0.07, y0, y1, DK, 'bwtlr')
                    z.box('metal', s - w / 2, s + w / 2, 0, 0.1, y0 - 0.06, y0, DK, 'bwlr')
        if roof is not None: fill_top(ring, top, roof, eave)

    def fill_top(ring, y, col, eave):
        g = Polygon([uv(p) for p in ring]); g2 = g.buffer(eave, join_style='mitre')
        for q_ in tris(shapely.geometry.polygon.orient(g2)): T.face('boards', [(*p, y + 0.35) for p in q_], col, (0, 0, 1))
        c_ = list(g2.exterior.coords)[:-1]
        for a, b in zip(c_, c_[1:] + c_[:1]):
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); o = (b[1] - a[1], a[0] - b[0]); l = math.hypot(*o) or 1; o = (o[0] / l, o[1] / l)
            if g2.contains(Point(m[0] + o[0] * 0.05, m[1] + o[1] * 0.05)): o = (-o[0], -o[1])
            T.face('metal', [(*a, y - 0.05), (*b, y - 0.05), (*b, y + 0.35), (*a, y + 0.35)], DK, (*o, 0))
    west = [(421.2, 409.7), (431.5, 421.9), (444.5, 430.8), (448.8, 426.4), (441.2, 418.5), (435.0, 412.0), (428.4, 402.4)]
    blockhouse(west, 23.2, only=(0, 1, 2, 6), eave=0.9); blockhouse([(448.64, 436.4), (452.8, 430.2), (448.9, 426.5), (444.5, 430.8)], 9.4, 0xa9adb4, rows=((6.3, 8.6),), only=(3, 0), roof=0x868d96, eave=0.2)
    low = [(426.5, 401.7), (428.4, 402.4), (434.0, 400.6), (440.0, 394.5), (448.9, 385.8), (459.4, 375.7), (458.1, 372.4), (453.2, 370.0), (448.4, 372.1), (442.7, 378.3), (431.7, 393.6)]; blockhouse(low, 12.0, 0xe4ddcf, rows=((6.4, 8.4), (9.2, 11.0)), only=(5, 6, 7, 8, 9, 10), eave=0.25)
    blockhouse([(428.4, 402.4), (435.0, 412.0), (441.2, 418.5), (461.8, 398.7), (449.0, 385.9), (440.0, 394.5), (434.0, 400.6)], 16.0, 0xd7d2c8, only=(), eave=0.0)
    blockhouse([(441.2, 418.5), (448.8, 426.4), (452.9, 429.6), (467.7, 408.2), (478.0, 393.0), (472.7, 389.5), (462.2, 399.6), (461.0, 399.4)], 24.0, 0x9fb0bf, part='panes', only=(), roof=0x8fa4b4, eave=0.03)      # (its edge stands off the glass: two faces in one plane flicker)
    tall = [(462.2, 399.6), (472.7, 389.5), (459.4, 375.7), (448.9, 385.8)]; blockhouse(tall, 31.2, 0xb9c0c6, rows=((7, 9.4), (10.6, 13), (14.2, 16.6), (17.8, 20.2), (21.4, 23.8), (25, 27.4), (28, 30)), only=(1, 2, 3), roof=None, w=2.3)
    lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); bow = [(0.0, 31.2), (0.12, 32.5), (0.3, 33.8), (0.5, 34.6), (0.62, 35.0), (1.0, 35.0), (1.0, 31.2)]
    for (t0, y0), (t1, y1) in zip(bow, bow[1:]):
        a, b, c_, d_ = lerp(tall[1], tall[0], t0), lerp(tall[2], tall[3], t0), lerp(tall[2], tall[3], t1), lerp(tall[1], tall[0], t1); e = (tall[1][0] - tall[0][0], tall[1][1] - tall[0][1]); l = math.hypot(*e); g = -1 if t0 == t1 else 1; T.face('boards', [(*uv(a), y0), (*uv(b), y0), (*uv(c_), y1), (*uv(d_), y1)], ROOF, (g * e[0] / l * abs(y1 - y0), g * e[1] / l * abs(y1 - y0), abs(t1 - t0) * l + 0.01))
    for p, q_ in ((tall[1], tall[0]), (tall[2], tall[3])): o = (tall[1][0] - tall[2][0], tall[1][1] - tall[2][1]); g = 1 if p is tall[1] else -1; T.face('panels', [(*uv(lerp(p, q_, t_0)), y) for t_0, y in bow], 0xb9c0c6, (g * o[0], g * o[1], 0))

    RING = [W(0, PR), W(L, PR), W(L, -16.4), (477.9, 392.6), (472.7, 389.5), (460.6, 376.8), (458.1, 372.4), (453.2, 370.0), (448.4, 372.1), (442.7, 378.3), (431.7, 393.6), (426.5, 401.7), (421.2, 409.7), (431.5, 421.9), (444.5, 430.8), W(0, -16.4)]
    S.wall(*(RING + RING[:1])[::-1], top=16.0)
    return RING
