"""The cathedral on Toomemägi (Tartu toomkirik): the ruin's two square towers and the walls of its nave, open to the sky, and the choir the university made into its library and
museum. A car drives in from the west under the portal, up the nave, and out between the pillars to the south, as people walk there.
Everything stands where the Land Board's laser flight of 2024 has it (towers 942 to 956.5, nave to 990, choir's apse to 1034.5; walls' tops 53 and 56, ridge 58.4), the openings,
niches, scars and roofs as its slanted photographs show them.

    /tmp/bv/bin/python tools/tartu/blender/toomkirik.py
"""
import math
import random

from tartu import IRON, M, Kit, Site, dim, mixed
import fronts
import parts
from brickwork import brickwork
from gothic import band, bow, line
from shapes import flat, reveal

parts.hold(0.8)
O = (990.0, 2850.0)
S = Site('toomkirik', O, 32.4); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0, f); q = t.small()          # u to the east, v to the south, 0 where the nave meets the museum
B, BP, DK, LIME, STONE, ROOF, COPE, FLAT, WH = 0xad5a41, 0xbd7053, 0x6a4d4a, 0xdccdbf, 0xc9bcae, 0x66757c, 0x5a6068, 0x989da2, 0xf0ece4
FOOT, TOP = 31.0, 53.0
W_ = brickwork(S, t, B, BP, FOOT, TOP); wall = W_.wall; R = random.Random(5)
NI, NO, SI, SO = -4.5, -6.5, 4.5, 6.5                      # the nave's walls, their inner and outer faces
BAYS = [-24.8, -19.2, -13.5, -7.8, -2.35]                  # the middles of its arches
TW, TE = -48.0, -33.5                                      # the towers from west to east
NT, ST = (-16.7, -4.0), (2.6, 15.3)                        # and from north to south


def through(F, G, s, w, y0, y1, rise, T, kind='point', order=0.38, deep=0.32):
    """An arch through a wall T thick, F and G its two faces: on either side an order of bricks stands back in it."""
    A, C = line(w + 2 * order, y0, y1 + order, rise + order, kind), line(w, y0, y1, rise, kind); m = min(len(A), len(C))
    for X, x in ((F, s), (G, G.L - s)):
        if X is None: continue
        X.o.append(dict(s0=x - w / 2 - order, s1=x + w / 2 + order, s=x, w=w + 2 * order, y0=y0, y1=y1 + order, sp=y1 - rise, arc=[(x + a, y1 - rise + b) for a, b in fronts.arc(w + 2 * order, rise + order, kind)], depth=deep))
        a = [(x + p, y) for p, y in A]; c = [(x + p, y) for p, y in C]; reveal(X, 'brick', a, -deep, 0, dim(B, 0.98)); band(X, 'brick', a, c, -deep, BP)
    c = [(s + p, y) for p, y in C]; reveal(F, 'brick', c, -T + deep, -deep, dim(BP, 0.97))


def niche(F, s, w, y0, y1, rise, d=0.24, kind='point', col=LIME, part='plaster', back=None):
    """A blind arch: its back plastered, or brick."""
    o = F.cut(s, w, y0, y1, kind, rise, d); F.pane(o, o['s0'], o['s1'], y0, y1, d, col, part); return o


def hole(F, s, w, y0, y1, head='round', d=0.9, rise=None, dark=0x33282a, case=True):
    """A window in a ruin: a deep opening on the dark behind it, a paler ring of bricks round it."""
    o = F.cut(s, w, y0, y1, head, (w / 2 if head == 'round' else w * 0.8 if head == 'point' else w * 0.22) if rise is None else rise, d); F.pane(o, o['s0'], o['s1'], y0, y1, d, dark, 'plaster')
    if case: F.casing(o, 0.2, BP, 0.03, 'brick')
    return o


def patch(F, s, y, w, h, col=LIME, part='plaster', o=0.03, n=9):
    """A patch with a ragged edge: old plaster that held, a mend in other bricks, a place where the face has fallen."""
    P = []
    for i in range(n): a = 2 * math.pi * i / n; r = R.uniform(0.62, 1.0); P.append((s + w / 2 * r * math.cos(a), y + h / 2 * r * math.sin(a)))
    for i in range(n): F.quad(part, [(s, o, y), (P[i][0], o, P[i][1]), (P[(i + 1) % n][0], o, P[(i + 1) % n][1])], col, F.dirs()[0])


def scar(F, s, y, h, w, n=9):
    """Where a vault was torn out of the wall: a ragged wedge of broken brick, darker towards its middle."""
    N = F.dirs()[0]
    for k_, o, part, col in ((1.0, 0.025, 'rubble', dim(B, 0.72)), (0.55, 0.04, 'rubble', dim(DK, 0.95))):
        L = [(y + h * k_ * i / n, w * k_ * (1 - i / n) * R.uniform(0.7, 1.15) + 0.05, w * k_ * (1 - i / n) * R.uniform(0.7, 1.15) + 0.05) for i in range(n + 1)]
        for (y0, a0, b0), (y1, a1, b1) in zip(L, L[1:]): F.quad(part, [(s - a0, o, y0), (s + b0, o, y0), (s + b1, o, y1), (s - a1, o, y1)], col, N)


def putlogs(F, s0, s1, y0, y1, every=3.1, up=2.6, skip=0.25):
    """The small square holes the masons' scaffolds left, in rows."""
    F.k, w = F.kf or F.k, F.k; y = y0
    while y < y1:
        s = s0 + R.uniform(0, 0.4)
        while s < s1:
            if R.random() > skip and not any(o['s0'] - 0.3 < s < o['s1'] + 0.3 and o['y0'] - 0.3 < y < o['y1'] + 0.3 for o in F.o): F.quad('plaster', [(s - 0.08, 0.01, y), (s + 0.08, 0.01, y), (s + 0.08, 0.01, y + 0.17), (s - 0.08, 0.01, y + 0.17)], 0x3a2c2c, F.dirs()[0])
            s += every + R.uniform(-0.2, 0.2)
        y += up
    F.k = w


# ---------------------------------------------------------------- the nave: two walls, five arches each, open above
def nave(g):
    """One wall of it, g -1 the north one, 1 the south: its inner face looks into the nave."""
    IN, OUT, u0, u1 = g * 4.5, g * 6.5, TE, 0.0; T = 2.0
    I = wall((u0, IN), (u1, IN), TOP) if g < 0 else wall((u1, IN), (u0, IN), TOP); E = wall((u1, OUT), (u0, OUT), TOP) if g < 0 else wall((u0, OUT), (u1, OUT), TOP)
    si = (lambda u: u - u0) if g < 0 else (lambda u: u1 - u); se = lambda u: E.L - si(u)
    for i, m in enumerate(BAYS):
        w = 3.55 if i < 4 else 3.3
        through(I, E, si(m), w, FOOT, 43.95, 3.1, T)
        # the row of narrow blind arches over it, between two ledges
        for j in range(5): niche(I, si(m) + (j - 2) * 1.02, 0.56, 45.75, 47.9, 0.5, 0.2, col=dim(LIME, 0.94 + 0.03 * (j % 3)))
        # the window high up in its own wide arch
        W = 3.5 if i < 4 else 3.0; o = I.cut(si(m), W, 49.35, 52.3, 'seg', 1.0, 0.3); x = si(m); w2 = 1.6
        A = [(x - W / 2, 49.35), *o['arc'], (x + W / 2, 49.35)]; H = [(x + p, 51.75 - 0.8 + b) for p, b in fronts.arc(w2, 0.8, 'round')]; N = I.dirs()[0]
        I.quad('brick', [(x - W / 2, -0.3, 49.35), (x + W / 2, -0.3, 49.35), (x + W / 2, -0.3, 50.0), (x - W / 2, -0.3, 50.0)], dim(BP, 0.98), N)
        for a, b in ((x - W / 2, x - w2 / 2), (x + w2 / 2, x + W / 2)): I.pane(o, a, b, 50.0, 53, 0.3, dim(BP, 0.98), 'brick')
        for (a, ya), (b, yb) in zip(H, H[1:]): I.quad('brick', [(a, -0.3, ya), (b, -0.3, yb), (b, -0.3, I.headat(o, b)), (a, -0.3, I.headat(o, a))], dim(BP, 0.98), N)
        c = [(x - w2 / 2, 50.0), *H, (x + w2 / 2, 50.0)]; reveal(I, 'brick', c, -T, -0.3, dim(BP, 0.95)); I.quad('brick', [(x - w2 / 2, -0.3, 50.0), (x + w2 / 2, -0.3, 50.0), (x + w2 / 2, -T, 50.0), (x - w2 / 2, -T, 50.0)], dim(B, 0.95), (0, 0, 1))
        E.o.append(dict(s0=se(m) - w2 / 2, s1=se(m) + w2 / 2, s=se(m), w=w2, y0=50.0, y1=51.75, sp=50.95, arc=[(se(m) + p, 50.95 + b) for p, b in fronts.arc(w2, 0.8, 'round')], depth=0)); E.casing(E.o[-1], 0.24, BP, 0.04, 'brick')
    # ledges, shafts, what is left of the plaster
    for y, p in ((44.95, 0.16), (48.75, 0.18)): I.mould(0, I.L, y, [(0, 0), (p, 0.05), (p, 0.22), (0, 0.36)], BP, 'brick', False)
    for i, u in enumerate([-30.4, -22.0, -16.35, -10.65, -5.05]):
        x = si(u); lo = (37.6, 36.2, 39.0, 37.0, 38.2)[i]; hi = (52.0, 49.4, 51.2, 48.9, 50.4)[(i + (g > 0)) % 5]
        a, b = I.P(x, 0.0, 0)[:2]; k.lathe('plaster', a, b, [(0.05, lo - 0.55), (0.26, lo), (0.2, lo + 0.1), (0.2, hi), (0.05, hi + 0.12)], dim(LIME, 0.93), 8, cap=False)
    for i in range(16): patch(I, R.uniform(1, I.L - 1), R.choice((44.6, 46.8, 49.0, 52.2, 42.6)) + R.uniform(-0.5, 0.5), R.uniform(0.9, 2.2), R.uniform(0.6, 1.4), dim(LIME, R.uniform(0.9, 1.0)))
    for x in (1.2, 3.4, 5.6): niche(I, si(u0 + x if g < 0 else u0 + x), 0.56, 45.75, 47.9, 0.5, 0.2)
    niche(I, si(-31.0), 2.6, 33.2, 41.6, 2.2, 0.35, col=dim(B, 0.94), part='brick')
    putlogs(I, 0.8, I.L - 0.5, 33.6, 43, 5.65, 2.4, 0.1)
    # outside: the dark triangles over its pillars where the aisle's vaults stood, a pale line of the old roof
    for i, u in enumerate([-27.6, -22.0, -16.35, -10.65, -5.05]):
        x = se(u); N = E.dirs()[0]; scar(E, x, 45.1, R.uniform(4.1, 4.9), 0.78)
        E.box('plaster', x - 0.4, x + 0.4, 0, 0.35, FOOT, 34.7, dim(LIME, 0.88), 'b'); E.box('brick', x - 0.42, x + 0.42, 0, 0.34, 34.7, 41.6, BP, ''); E.box('plaster', x - 0.5, x + 0.5, 0, 0.42, 41.6, 42.0, STONE, '')
    for i in range(9): patch(E, R.uniform(1, E.L - 1), R.uniform(44.6, 48.6), R.uniform(0.9, 2.4), R.uniform(0.5, 1.1), dim(LIME, 0.92))
    putlogs(E, 0.8, E.L - 0.5, 45, 52, 2.9, 2.1, 0.2)
    I.done(ends='', cap=False); E.done(ends='', cap=False)
    v0, v1 = sorted((IN - g * 0.12, OUT + g * 0.12)); t.box('concrete', u0, u1, v0, v1, TOP - 0.02, TOP + 0.12, COPE, 'we'); q.box('metal', u0, u1, v0 - 0.03, v0, TOP - 0.1, TOP + 0.12, dim(COPE, 0.9), 'we'); q.box('metal', u0, u1, v1, v1 + 0.03, TOP - 0.1, TOP + 0.12, dim(COPE, 0.9), 'we')
    # what a car meets: the pillars between the arches, and the wall's first stretch by the tower
    half = 3.55 / 2; X = [(u0, BAYS[0] - half)] + [(a + half, b - half) for a, b in zip(BAYS, BAYS[1:])] + [(BAYS[-1] + 1.65, u1)]
    for a, b in X: S.solid(O[0] + (a + b) / 2, O[1] + (IN + OUT) / 2, 0, (b - a) / 2, T / 2, TOP)


# ---------------------------------------------------------------- the towers
def tower(v0, v1, g):
    """g -1 the north one, 1 the south."""
    top = 55.95; F = {'w': wall((TW, v0), (TW, v1), top), 's': wall((TW, v1), (TE, v1), top), 'e': wall((TE, v1), (TE, v0), top), 'n': wall((TE, v0), (TW, v0), top)}; L = v1 - v0
    w, e = F['w'], F['e']; out, inn = (F['n'], F['s']) if g < 0 else (F['s'], F['n'])
    if g < 0:                                              # (the west face, s from the north)
        for s in (4.2, 8.8): niche(w, s, 2.3, 52.4, 55.25, 1.15, 0.35, 'round', dim(B, 0.92), 'brick')
        hole(w, 6.4, 0.95, 46.0, 48.6); hole(w, 5.6, 1.25, 40.0, 43.4); hole(w, 4.1, 0.9, 34.6, 36.2, 'seg'); hole(w, 9.3, 0.8, 34.2, 35.7, 'seg'); hole(w, 10.6, 0.55, 50.6, 51.6, 'seg')
    else:                                                  # (s from the passage)
        for s, a, y0, y1 in ((8.2, 1.05, 52.4, 54.4), (8.3, 1.25, 46.2, 49.6), (10.5, 0.75, 49.2, 50.3), (10.9, 1.2, 43.4, 45.6), (6.2, 1.0, 40.6, 42.6), (2.4, 0.6, 49.6, 50.7), (4.6, 0.5, 47.4, 48.2), (5.6, 0.5, 47.4, 48.2), (2.2, 0.55, 43.0, 44.0), (4.6, 0.5, 43.6, 44.4), (6.4, 0.95, 35.4, 37.4)): hole(w, s, a, y0, y1, 'seg' if a < 0.8 else 'round')
    if g > 0:                                              # the south tower's street side, s from the west
        for s, a, y0, y1 in ((6.4, 1.1, 49.4, 52.2), (6.4, 1.15, 44.9, 48.4), (8.9, 1.1, 46.4, 49.0), (7.2, 0.9, 39.2, 41.2), (11.7, 1.1, 35.2, 36.5), (3.0, 0.45, 47.6, 48.3), (3.2, 0.45, 41.0, 41.7), (9.8, 0.5, 42.2, 43.0), (11.4, 0.45, 43.9, 44.6), (10.2, 0.5, 37.0, 37.7)): hole(out, s, a, y0, y1, 'seg' if a < 0.7 else 'round')
    else:
        for s, a, y0, y1 in ((7.0, 1.0, 49.2, 51.4), (4.4, 0.9, 45.0, 47.2), (9.6, 1.05, 41.6, 44.2), (6.0, 0.8, 36.4, 38.0)): hole(out, s, a, y0, y1)
    # the east face over the aisle's old roof: three lancets, the middle one open; slits; the great arch that led to the aisle
    se = (lambda v: v1 - v); mid = se((v0 + v1) / 2)
    for i in (-1, 0, 1):
        if i: niche(e, mid + i * 1.75, 0.75, 51.4, 54.3, 0.65, 0.3, col=dim(B, 0.9), part='brick')
        else: hole(e, mid, 0.85, 51.7, 54.3, 'point', 0.8)
    hole(e, mid - 0.4, 0.4, 49.0, 50.0, 'seg'); hole(e, mid + 2.0 * g, 0.4, 47.4, 48.4, 'seg')
    m = se(g * 10.6); hole(e, m, 3.3, 40.2, 45.2, 'point', 1.6, 2.6, 0x2c2224); hole(e, m, 3.7, 31.8, 38.6, 'point', 1.6, 2.6, 0x2c2224)
    e.box('brick', m - 2.1, m + 2.1, 0, 0.2, 39.0, 39.4, BP, '')
    # the passage's side: broken arches high and low, plaster
    ii = (lambda u: u - TW) if g < 0 else (lambda u: TE - u); a = ii(TW + 9.3); hole(inn, a, 4.4, 41.6, 48.2, 'point', 1.7, 3.2, 0x2c2224); niche(inn, a, 5.0, 32.2, 38.4, 2.4, 0.8, col=dim(B, 0.86), part='brick'); hole(inn, ii(TW + 4.0), 1.0, 35.0, 37.4)
    for i in range(7): patch(inn, R.uniform(1.5, 13), R.uniform(35, 52), R.uniform(1.0, 2.4), R.uniform(0.8, 2.0), dim(LIME, R.uniform(0.88, 0.98)))
    for X in (w, out, e): [patch(X, R.uniform(1, X.L - 1), R.uniform(34, 51), R.uniform(0.8, 2.6), R.uniform(0.4, 1.3), mixed(B, LIME, 0.42), 'brick', 0.02) for _ in range(5)]
    for X in F.values(): putlogs(X, 1.2, X.L - 0.6, 34.4, 51.5); X.done(ends='', cap=False)
    # the roof between its low walls, their stone tops, the hut over its stair
    d = 0.55; t.box('concrete', TW + d, TE - d, v0 + d, v1 - d, 54.4, 54.6, FLAT, 'bwens')
    for a, b, c, h, o in ((TW + d, TW + d, v0 + d, v1 - d, (1, 0, 0)), (TE - d, TE - d, v0 + d, v1 - d, (-1, 0, 0)), (TW + d, TE - d, v0 + d, v0 + d, (0, 1, 0)), (TW + d, TE - d, v1 - d, v1 - d, (0, -1, 0))):
        P = [(a, c), (b, h)] if a == b else [(a, c), (b, c)]; t.face('brick', [(*P[0], 54.6), (*P[1], 54.6), (*P[1], top), (*P[0], top)], B, o)
    for a, b, c, h in ((TW - 0.1, TE + 0.1, v0 - 0.1, v0 + d + 0.08), (TW - 0.1, TE + 0.1, v1 - d - 0.08, v1 + 0.1), (TW - 0.1, TW + d + 0.08, v0 + d + 0.08, v1 - d - 0.08), (TE - d - 0.08, TE + 0.1, v0 + d + 0.08, v1 - d - 0.08)): t.box('stone', a, b, c, h, top, top + 0.17, STONE, '')
    c = v1 - 2.2 if g < 0 else v0 + 2.0; t.box('brick', TW + 3.4, TW + 6.4, c - 1.2, c + 1.2, 54.6, 56.6, BP, 'b'); t.box('stone', TW + 3.2, TW + 6.6, c - 1.4, c + 1.4, 56.6, 56.8, STONE, '')
    t.box('concrete', TE - 3.6, TE - 2.4, g * 12.2 - 0.6, g * 12.2 + 0.6, 54.6, 55.5, dim(FLAT, 0.8), 'b')
    # a lean-to of boards along the passage on iron-bound struts, as t1 shows on both sides
    a, b, y1, y0 = (v1, v1 + 1.7, 40.9, 39.5) if g < 0 else (v0, v0 - 1.7, 40.9, 39.5); WD = 0x5b4840
    t.face('boards', [(TW + 7, a, y1), (TE, a, y1), (TE, b, y0), (TW + 7, b, y0)], WD, (0, -g * 0.6, 1)); t.face('boards', [(TW + 7, a, y1 - 0.1), (TE, a, y1 - 0.1), (TE, b, y0 - 0.1), (TW + 7, b, y0 - 0.1)], dim(WD, 0.8), (0, g * 0.6, -1)); t.box('wood', TW + 7, TE, b - 0.04, b + 0.04, y0 - 0.16, y0 + 0.02, WD, '')
    for i in range(4): u = TW + 7.3 + i * 2.3; t.bar('wood', (u, a, y1 - 0.2), (u, b, y0 - 0.14), 0.14, 0.16, dim(WD, 0.9)); t.bar('wood', (u, a, y0 - 1.5), (u, b, y0 - 0.2), 0.13, 0.13, dim(WD, 0.9))
    S.solid(O[0] + (TW + TE) / 2, O[1] + (v0 + v1) / 2, 0, (TE - TW) / 2, L / 2, 56)


# ---------------------------------------------------------------- the front between the towers
def west():
    v0, v1, T = NT[1], ST[0], 2.4; top = [(0, 54.7), (0.9, 54.7), (0.9, 54.0), (2.1, 54.0), (2.1, 54.75), (3.4, 54.75), (3.4, 54.0), (4.6, 54.0), (4.6, 54.7), (v1 - v0, 54.7)]; m = (v1 - v0) / 2; U = TW + 0.25
    F = wall((U, v0), (U, v1), top); G = wall((U + T, v1), (U + T, v0), [(F.L - s, y) for s, y in top[::-1]])
    # the portal: a gable of bricks stepped down to either side, the torn orders behind it, the arch the restorers set into it, on jambs of field stones
    w, y1, rise, sp = 3.7, 38.5, 3.1, 35.4; n = 13; T_ = lambda w, sp, h: [(m + a, sp + b) for a, b in bow(w, h, n)]
    e = [(-3.02, 37.4), *[(-3.02 + 2.1 * i / n, 37.4 + 3.5 * i / n) for i in range(1, n + 1)]]; E = []
    for (a, ya), (c, yc) in zip(e, e[1:]): E += [(a, ya), (a, yc)]
    E = [(m + a, y) for a, y in E + [(-0.92, 40.9)]]; E += [(2 * m - a, y) for a, y in E[::-1]]            # (its edge, a step a course and a half)
    two = lambda A: [p for i, (p, r) in enumerate(zip(A[:n], A[1:n + 1])) for p in (p, ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2))] + [A[n], A[n]] + [p for i, (p, r) in enumerate(zip(A[n:-1], A[n + 1:])) for p in (((p[0] + r[0]) / 2, (p[1] + r[1]) / 2), r)]
    O_ = [(5.35, 36.0, 4.35, 0.42), (4.75, 35.7, 3.75, 0.72), (w + 0.42, sp, rise + 0.36, 0.95)]            # (orders: width, spring, rise, how deep)
    foot_ = lambda L, x: [(m - x, FOOT), *L, (m + x, FOOT)]
    F.o.append(dict(s0=m - 3.02, s1=m + 3.02, s=m, w=6.04, y0=FOOT, y1=40.9, sp=37.4, arc=[(a + 1e-4 * i, y) for i, (a, y) in enumerate(E)], depth=0.4))
    A = foot_(E, 3.02); d0 = 0.0; RB = (mixed(B, 0xa08a7c, 0.35), mixed(B, 0xa08a7c, 0.55), BP)
    for i, (x, s_, h, d) in enumerate(O_):
        C = foot_(two(T_(x, s_, h)), x / 2); reveal(F, 'brick', A, -d, -d0, dim((B, *RB)[i], 0.95)); band(F, ('brick', 'rubble', 'brick')[i], A, C, -d, RB[i]); A, d0 = C, d
    C = foot_(two(T_(w, sp, rise)), w / 2); reveal(F, 'brick', A, -1.05, -0.95, BP); band(F, 'brick', A, C, -1.05, dim(BP, 1.04)); L3 = foot_(T_(w, sp, rise), w / 2)
    for g in (-1, 1):                                      # (the field stones: a jamb each side, out before the brick, to the height of two men)
        c = m + g * 2.62; box = lambda K, part, a, b, o0, o1, y0, yb, col: F.box(part, a, b, o0, o1, y0, yb, col, 'b')
        a, b = sorted((m + g * (w / 2 - 0.02), m + g * 3.1)); F.box('stone', a, b, -1.7, 0.18, FOOT, 35.6, 0xb7a596, 'b'); F.box('stone', a + 0.12, b - 0.12, -1.2, 0.05, 35.6, 35.9, 0xa99788, 'b')
        F.k, z = f, F.k; N = F.dirs()[0]; way = F.d; cols = (0xb39a90, 0x9d9490, 0xc2ab98, 0x8f8a8c, 0xb08d86, 0xa9a196)
        def stone(P, X, Y, nn, r, h, col):
            """A round-faced stone in a wall: seven sides rising to a flat crown."""
            z7 = [(math.cos(2 * math.pi * j / 7 + r * 9), math.sin(2 * math.pi * j / 7 + r * 9)) for j in range(7)]; at = lambda p, q_, o: tuple(P[i_] + X[i_] * p + Y[i_] * q_ + nn[i_] * o for i_ in range(3))
            lo = [at(p * r, q_ * h, 0.0) for p, q_ in z7]; up = [at(p * r * 0.62, q_ * h * 0.62, 0.42 * r) for p, q_ in z7]
            for j in range(7):
                u_ = (z7[j][0] + z7[(j + 1) % 7][0]) / 2, (z7[j][1] + z7[(j + 1) % 7][1]) / 2; F.k.face('stone', [lo[j], lo[(j + 1) % 7], up[(j + 1) % 7], up[j]], dim(col, 0.9), tuple(X[i_] * u_[0] + Y[i_] * u_[1] + nn[i_] * 0.8 for i_ in range(3)))
            F.k.face('stone', up, col, nn)
        y = 32.55
        while y < 35.5:
            h = R.uniform(0.15, 0.25)
            for (s0, s1, face) in ((a + 0.05, b - 0.05, 'f'), (-1.6, 0.15, 'j')):
                s = s0 - R.uniform(0, 0.12)
                while s < s1 - 0.12:
                    r = min(R.uniform(0.15, 0.32), (s1 - s) / 2 + 0.03); c_ = s + r
                    if face == 'f': P, X, nn = F.P(c_, 0.17, y + R.uniform(-0.05, 0.05)), (*way, 0), (*N[:2], 0)
                    else: P, X, nn = F.P(m + g * (w / 2 - 0.01), c_, y + R.uniform(-0.05, 0.05)), (*N[:2], 0), (-g * way[0], -g * way[1], 0)
                    stone(P, X, (0, 0, 1), nn, r * 1.04, h * 1.1, dim(cols[R.randrange(6)], R.uniform(0.92, 1.06))); s += 2 * r
            y += 1.9 * h
        F.k = z
    # inside it widens under a flat arch, then over it two rows of niches, some open to the west
    x, r = 4.9, 1.0; A = line(x, FOOT, 40.0, r, 'seg'); G.o.append(dict(s0=m - x / 2, s1=m + x / 2, s=m, w=x, y0=FOOT, y1=40.0, sp=39.0, arc=[(m + a, 39.0 + b) for a, b in fronts.arc(x, r, 'seg')], depth=0.6)); a = [(m + p, y) for p, y in A]; reveal(G, 'brick', a, -0.7, 0, dim(B, 0.97))
    N = G.dirs()[0]; H = [(m + p, y1 - rise + b) for p, b in fronts.arc(w, rise, 'point')]; o = G.o[-1]
    for s0, s1 in ((m - x / 2, m - w / 2), (m + w / 2, m + x / 2)): G.pane(o, s0, s1, FOOT, 40, 0.7, dim(BP, 0.95), 'brick')
    for (s0, ya), (s1, yb) in zip(H, H[1:]): G.quad('brick', [(s0, -0.7, ya), (s1, -0.7, yb), (s1, -0.7, G.headat(o, s1)), (s0, -0.7, G.headat(o, s0))], dim(BP, 0.95), N)
    reveal(F, 'brick', L3, -T + 0.7, -1.05, dim(BP, 0.95))
    for s, y0, y, d in ((m - 0.95, 41.4, 44.0, 0.5), (m + 0.95, 41.4, 44.0, 0.5), (m - 0.95, 45.2, 47.8, 0.5), (m + 0.95, 45.2, 47.8, 0.5)):
        n = niche(G, s, 1.3, y0, y, 0.62, d, 'round', dim(B, 0.9), 'brick')
        if s > m: G.quad('lit plaster', [(s - 0.33, -d + 0.03, y0 + 0.75), (s + 0.33, -d + 0.03, y0 + 0.75), (s + 0.33, -d + 0.03, y0 + 1.7), (s - 0.33, -d + 0.03, y0 + 1.7)], 0xe6ecf2, N, True)
    # outside: the field of old plaster with its small niches between two ledges, a row of openings under the broken top
    F.zone(42.0, 47.2, LIME, 'plaster', m - 2.5, m + 2.5)
    for y in (41.6, 42.0): F.mould(m - 2.7, m + 2.7, y - 0.2, [(0, 0), (0.18, 0.04), (0.18, 0.2), (0, 0.3)], STONE, 'stone')
    for s, y0, y in ((m - 1.5, 45.0, 46.4), (m + 0.6, 45.0, 46.4), (m - 0.7, 42.7, 44.1), (m + 1.7, 42.9, 44.6)): niche(F, s, 0.72, y0, y, 0.36, 0.3, 'round', 0x5a4648)
    for s in (m - 1.3, m + 1.2): hole(F, s, 1.0, 49.4, 51.6)
    putlogs(F, 0.5, F.L - 0.4, 39.5, 53, 1.9, 2.4)
    for i in range(6): patch(G, R.uniform(0.8, 5.8), R.uniform(41, 53), R.uniform(0.8, 1.8), R.uniform(0.5, 1.2), dim(LIME, 0.93))
    F.done(ends='', cap=False); G.done(ends='', cap=False)
    for (s0, ya), (s1, yb) in zip(top, top[1:]):
        if s1 > s0: t.box('stone', U - 0.06, U + T + 0.06, v0 + s0, v0 + s1, ya - 0.02, ya + 0.14, STONE, 'b')
    # the gallery that joins the towers up there: a floor on two beams, its railing
    IR = 0x6d8296; g0, g1 = U + T, U + T + 1.5; t.box('concrete', g0, g1, v0, v1, 50.9, 51.05, dim(FLAT, 0.8), ''); t.tube('metal', [(g1, v0, 52.1), (g1, v1, 52.1)], 0.045, IR, 6)
    for y in (51.4, 51.75): q.tube('metal', [(g1, v0, y), (g1, v1, y)], 0.025, IR, 4)
    for i in range(6): q.box('metal', g1 - 0.03, g1 + 0.03, v0 + 0.3 + i * 1.2 - 0.03, v0 + 0.3 + i * 1.2 + 0.03, 51.0, 52.1, IR, '')
    c = (v0 + v1) / 2
    for g, a in ((-1, v0), (1, v1)): e = c + g * w / 2; S.solid(O[0] + U + T / 2, O[1] + (a + e) / 2, 0, T / 2, abs(a - e) / 2, 55)


# ---------------------------------------------------------------- what is left of the aisles
def pier(u, v, w, d, y1, col=B, cap=STONE, ragged=0.5):
    """A stump of wall, its top broken in steps under a skin of stone."""
    hw, hd = w / 2, d / 2; P = [(u - hw, v - hd), (u - hw, v + hd), (u + hw, v + hd), (u + hw, v - hd)]
    for a, b in zip(P, P[1:] + P[:1]):
        F = wall(a, b, y1); putlogs(F, 0.5, F.L - 0.3, 34, y1 - 0.8, 1.6, 2.3)
        if F.L > 1.4: patch(F, F.L * R.uniform(0.3, 0.7), R.uniform(33.5, y1 - 0.8), R.uniform(0.6, 1.3), R.uniform(0.5, 1.2), DK if R.random() < 0.4 else mixed(B, LIME, 0.4), 'brick', 0.02)
        F.done(ends='', cap=False)
    t.box('stone', u - hw - 0.08, u + hw + 0.08, v - hd - 0.08, v + hd + 0.08, y1, y1 + 0.14, cap, 'b')
    if ragged:
        t.box('brick', u - hw * 0.75, u + hw * 0.7, v - hd * 0.6, v + hd * 0.3, y1 + 0.14, y1 + 0.14 + ragged, col, 'b'); t.box('stone', u - hw * 0.8, u + hw * 0.75, v - hd * 0.65, v + hd * 0.35, y1 + 0.14 + ragged, y1 + 0.24 + ragged, cap, 'b')
    S.solid(O[0] + u, O[1] + v, 0, hw, hd, y1)


def flyer(u, w, va, ya, vb, yb, th=0.75, n=9, sag=1.6):
    """A flying buttress: from (va, ya) on the wall down to (vb, yb) on its pier, a quarter's bow under it, a pale skin on its back."""
    hw = w / 2; up = [(va + (vb - va) * i / n, ya + (yb - ya) * i / n + sag * math.sin(math.pi / 2 * i / n) * (1 - i / n) * 2) for i in range(n + 1)]; lo = [(v, y - th - 0.5 * (1 - math.sin(math.pi * min(1, i / n)))) for i, (v, y) in enumerate(up)]
    for (a, b), (c, d) in zip(zip(up, up[1:]), zip(lo, lo[1:])):
        for g in (-1, 1): t.face('brick', [(u + g * hw, *c), (u + g * hw, *d), (u + g * hw, *b), (u + g * hw, *a)], BP, (g, 0, 0))
        dv, dy = b[0] - a[0], b[1] - a[1]; s = 1 if dv > 0 else -1; t.face('stone', [(u - hw - 0.06, *a), (u + hw + 0.06, *a), (u + hw + 0.06, *b), (u - hw - 0.06, *b)], STONE, (0, -dy * s, abs(dv))); dv, dy = d[0] - c[0], d[1] - c[1]; t.face('brick', [(u - hw, *c), (u + hw, *c), (u + hw, *d), (u - hw, *d)], dim(B, 0.85), (0, dy * s, -abs(dv)))


def aisles():
    # south: the room by the tower, a stump, the pier with its whole bow
    pier(-27.9, 13.0, 1.7, 4.2, 40.4, ragged=0.9); flyer(-27.9, 0.85, 6.5, 47.6, 11.4, 41.0)
    pier(-22.3, 13.0, 1.6, 4.2, 36.7, ragged=0.0); pier(-10.9, 13.1, 1.7, 4.0, 40.5, ragged=0.9); flyer(-10.9, 0.85, 6.5, 47.6, 11.6, 41.1)
    # north, in the shade: four piers with their bows, a low wall between them, the room of the old boiler, the lean-to by the tower
    for u, y1 in ((-22.3, 40.2), (-16.6, 40.0), (-10.9, 40.3), (-5.3, 40.0)): pier(u, -15.0, 1.45, 2.4, y1, ragged=0.6); flyer(u, 0.8, -6.5, 47.4, -14.2, y1 + 0.5)
    F = wall((0, -16.0), (-27.0, -16.0), 35.0)
    for s in (4.0, 9.5, 15.0, 20.5): niche(F, s, 1.6, 32.8, 34.6, 0.8, 0.25, 'point', dim(B, 0.88), 'brick')
    F.done(ends='', cap=False); G = wall((-27.0, -15.1), (0, -15.1), 35.0); G.done(ends='', cap=False); t.box('stone', -27, 0, -16.1, -15.0, 35.0, 35.14, STONE, 'b'); S.solid(O[0] - 13.5, O[1] - 15.55, 0, 13.5, 0.45, 35.0)
    t.box('brick', -11.8, -3.4, -17.6, -10.6, FOOT, 38.4, B, 'bt'); X = [(-12.1, -17.9, 38.4), (-3.1, -17.9, 38.4), (-3.1, -10.4, 40.7), (-12.1, -10.4, 40.7)]; t.face('concrete', X, ROOF, (0, -0.3, 1)); t.face('concrete', [(a, b, y - 0.14) for a, b, y in X], dim(ROOF, 0.8), (0, 0.3, -1)); t.box('concrete', -12.1, -3.1, -17.95, -17.85, 38.2, 38.42, dim(ROOF, 0.9), ''); t.face('brick', [(-11.8, -10.6, 38.4), (-3.4, -10.6, 38.4), (-3.4, -10.6, 40.6), (-11.8, -10.6, 40.6)], B, (0, 1, 0))
    for g, u in ((-1, -11.8), (1, -3.4)): t.face('brick', [(u, -17.6, 38.4), (u, -10.6, 38.4), (u, -10.6, 40.6)], B, (g, 0, 0))
    H = wall((-3.4, -17.62), (-11.8, -17.62), 38.3); H.door(2.2, 1.3, 32.2, 34.6, 'seg', 0.25, 0x7a5a48, 1, kind='plank'); H.win(5.6, 1.1, 34.2, 36.0, (2, 2), 'seg', 0.2, frame=WH); H.done(ends='', cap=False); S.solid(O[0] - 7.6, O[1] - 14.1, 0, 4.2, 3.5, 38.4)
    N = wall((-27.0, -16.0), (TE, -16.0), 43.0); niche(N, 3.2, 2.4, 34.5, 39.0, 1.8, 0.3, 'point', dim(B, 0.88), 'brick'); N.done(ends='', cap=False)
    E = wall((-27.0, -6.5), (-27.0, -16.0), [(0, 49.5), (9.5, 43.0)]); hole(E, 5.0, 3.0, 32.0, 38.6, 'point', 1.3, 2.4, 0x2c2224); E.done(ends='', cap=False); W_.slope((-26.8, -16.3), (TE, -16.3), None, None, (-26.8, -6.5), (TE, -6.5), 42.9, None, 49.6, ROOF, 0.8); S.solid(O[0] - 30.25, O[1] - 11.25, 0, 3.25, 4.75, 45)


# ---------------------------------------------------------------- the museum: the hall behind the nave, the choir
def sash(F, s, w, y0, y1, rows=5, cols=4, d=0.55, splay=0.42, rise=None):
    """One of the library's great windows: white wood with small panes, deep in a white splay."""
    rise = w * 0.42 if rise is None else rise; o = F.cut(s, w, y0, y1, 'point', rise, 0.1, WH); N = F.dirs()[0]; h = w / 2; i_ = h - splay; r2 = rise * i_ / h; sp = y1 - rise; A = [(-h, y0), *[(a, sp + b) for a, b in fronts.arc(w, rise, 'point')], (h, y0)]; C = [(-i_, y0 + 0.5), *[(a, sp + b) for a, b in fronts.arc(2 * i_, r2, 'point')], (i_, y0 + 0.5)]
    for (a, b), (c, e) in zip(zip(A, A[1:]), zip(C, C[1:])):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (y0 + sp) / 2; my = my if my > (sp - y0) / 2 else 0; l = math.hypot(mx, my) or 1; F.quad('plaster', [(s + a[0], -0.1, a[1]), (s + b[0], -0.1, b[1]), (s + e[0], -d, e[1]), (s + c[0], -d, c[1])], dim(WH, 0.98), (N[0] * 0.6 - F.d[0] * mx / l, N[1] * 0.6 - F.d[1] * mx / l, -my / l))
    F.quad('plaster', [(s - h, -0.1, y0), (s + h, -0.1, y0), (s + i_, -d, y0 + 0.5), (s - i_, -d, y0 + 0.5)], dim(WH, 0.95), (N[0], N[1], 1.2)); F.box('concrete', s - h - 0.08, s + h + 0.08, 0, 0.12, y0 - 0.1, y0, COPE, '')
    g = dict(s0=s - i_, s1=s + i_, s=s, w=2 * i_, y0=y0 + 0.5, y1=sp + r2, sp=sp, arc=[(s + a, sp + b) for a, b in fronts.arc(2 * i_, r2, 'point')], depth=d); F.glaze(g, d, 0x5b6b7c, False, False)
    n = rows; F.bars(g, d, d - 0.09, WH, [(s, 0.13)] + [(s - i_ + 2 * i_ * j / cols, 0.045) for j in range(1, cols) if j * 2 != cols], [(g['y0'] + (sp - g['y0']) * j / n, 0.13 if j in (n, n // 2) else 0.045) for j in range(1, n + 1)], 0.1, 'plaster')


def dormer(e, u, v, y, w=1.5, slope=0.6, part='concrete'):
    """A small half-round eyebrow in the roof, its white light; e (du, dv): the way it looks."""
    n = 6; p = (-e[1], e[0]); r = w / 2; F = lambda a, o, h: (u + p[0] * a + e[0] * o, v + p[1] * a + e[1] * o, y + h)
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n; A, C = (r * math.cos(a), r * 1.15 * math.sin(a)), (r * math.cos(b), r * 1.15 * math.sin(b)); m = (a + b) / 2
        t.face(part, [F(A[0], 0.12, A[1]), F(C[0], 0.12, C[1]), F(C[0], -C[1] / slope, C[1]), F(A[0], -A[1] / slope, A[1])], dim(ROOF, 1.05), (p[0] * math.cos(m) + e[0] * 0.1, p[1] * math.cos(m) + e[1] * 0.1, math.sin(m)))
        t.face('paint', [F(0, 0, 0), F(A[0] * 0.96, 0.0, A[1] * 0.96), F(C[0] * 0.96, 0.0, C[1] * 0.96)], WH, (*e, 0)); q.face('glass', [F(A[0] * 0.2, 0.03, A[1] * 0.2 + 0.05), F(A[0] * 0.74, 0.03, A[1] * 0.74 + 0.05), F(C[0] * 0.74, 0.03, C[1] * 0.74 + 0.05), F(C[0] * 0.2, 0.03, C[1] * 0.2 + 0.05)], 0x55657a, (*e, 0))


def stack(u, v, y0, y1, w=0.75, d=0.95): t.box('brick', u - d / 2, u + d / 2, v - w / 2, v + w / 2, y0, y1, BP, 'bt'); t.box('brick', u - d / 2 - 0.07, u + d / 2 + 0.07, v - w / 2 - 0.07, v + w / 2 + 0.07, y1 - 0.32, y1 - 0.14, B, ''); t.box('metal', u - d / 2 - 0.05, u + d / 2 + 0.05, v - w / 2 - 0.05, v + w / 2 + 0.05, y1 - 0.02, y1 + 0.05, COPE, '')


def museum():
    # the hall: its west wall closes the nave, three rows of windows in white
    U = 0.0; W = wall((U, NI), (U, SI), 54.2, foot=0.88); A = [(4.5 + p, y) for p, y in line(5.0, FOOT, 38.7, 3.4)]; C = [(4.5 + p, y) for p, y in line(4.5, FOOT, 38.45, 3.2)]
    band(W, 'brick', A, C, 0.05, BP); W.win(4.5, 2.7, 33.2, 37.2, (6, 4), 'point', 2.0, frame=WH, case=0.34, cc=dim(B, 0.95)); W.box('concrete', 3.0, 6.0, 0, 0.16, 33.1, 33.2, COPE, 'b')
    for s in (2.35, 6.65): W.win(s, 1.35, 39.6, 43.6, (4, 5), 'point', 1.05, frame=WH, case=0.22, cc=BP)
    for i in range(5): W.win(4.5 + (i - 2) * 1.12, 0.5, 45.9, 47.6, (2, 3), 'point', 0.42, frame=WH, case=0.13, cc=BP)
    for s in (2.35, 6.65): W.win(s, 1.5, 49.3, 52.2, (4, 4), 'round', 0.75, frame=WH, case=0.24, cc=BP)
    for y in (39.05, 45.4): W.mould(0, W.L, y, [(0, 0), (0.1, 0.03), (0.1, 0.16), (0, 0.24)], COPE, 'concrete', False)
    W.done(ends='', cap=False)
    for g in (-1, 1):                                      # (the walls over the aisles: a pair of round-headed lights and small arches under the eaves)
        F = wall((0, 6.5), (13.2, 6.5), 54.2, y0=47.0) if g > 0 else wall((13.2, -6.5), (0, -6.5), 54.2, y0=47.0)
        for s in (4.0, 9.6): F.win(s, 1.3, 50.0, 52.3, (4, 3), 'round', 0.65, frame=WH, case=0.22, cc=BP)
        W_.eaves(F, 54.2, 'arches', gut=True); F.done(ends='', cap=False)
        A = wall((0, 15.9), (13.2, 15.9), 42.3) if g > 0 else wall((13.2, -16.1), (0, -16.1), 42.3)
        for s in (2.4, 6.6, 10.8) if g < 0 else (2.4, 10.8): sash(A, s, 1.9, 34.4, 40.4, 5, 2, 0.4, 0.22, 0.9)
        if g > 0: A.door(6.6, 1.7, 32.3, 35.0, 'point', 0.7, 0x6d4a3a, 2, light=0.2, kind='plank', case=0.24, cc=BP); A.win(6.6, 1.3, 36.6, 39.2, (2, 4), 'point', 0.8, frame=WH, case=0.18, cc=BP)
        W_.eaves(A, 42.3, 'arches'); A.done(ends='', cap=False)
        v = 15.9 if g > 0 else 16.1;  Z = wall((0, -v), (0, -6.5), [(0, 42.3), (v - 6.5, 48.6)]) if g < 0 else wall((0, 6.5), (0, v), [(0, 48.6), (v - 6.5, 42.3)])
        for y0, y1 in ((33.9, 37.4), (39.2, 42.8)): Z.win(1.9 if g > 0 else Z.L - 1.9, 1.15, y0, y1, (2, 6), 'point', 0.85, frame=WH, case=0.2, cc=BP)
        Z.done(ends='', cap=False)
        W_.slope((0.0, g * (v + 0.4)), (13.6, g * (v + 0.4)), None, None, (0.0, g * 6.5), (13.6, g * 6.5), 42.2, None, 48.7, ROOF, 0.85)
        for u in (4.0, 9.8): dormer((0, g), u, g * (v - 3.5), 44.6, 1.7, 0.68)
        stack(6.9, g * 9.0, 46.5, 49.4)
    # its roof, hipped to the west, and the turret on the ridge
    e = 7.0
    for g in (-1, 1): W_.slope((-0.4, g * e), (13.6, g * e), None, None, (3.9, 0), (13.6, 0), 54.15, None, 58.75, ROOF, 0.85)
    W_.slope((-0.4, -e), (-0.4, e), None, None, (3.9, 0), (3.9, 0), 54.15, None, 58.75, dim(ROOF, 1.03), 1.2)
    W_.octagon(13.3, 0, 0.75, 57.8, 59.6, BP); W_.octagon(13.3, 0, 0.92, 59.6, 59.8, B); W_.octagon(13.3, 0, 0.9, 59.8, 62.4, COPE, 'concrete', r1=0.04); q.lathe('metal', 13.3, 0, [(0.03, 62.3), (0.03, 63.1)], IRON, 5); stack(7.6, 3.4, 56, 59.3)
    # the choir and its apse of five sides
    P = [(13.4, 13.6), (31.6, 13.7), (38.9, 11.2), (43.6, 6.6), (44.4, 0.4), (43.6, -6.3), (39.4, -10.6), (33.8, -13.0), (13.2, -13.0)]; EV = 50.4
    for i, (a, b) in enumerate(zip(P, P[1:])):
        F = wall(a, b, EV, foot=0.88); n = 3 if i in (0, 7) else 1
        for j in range(n):
            s = F.L * (j + 0.5) / n; w = min(3.7, F.L * 0.62 / n * (1.05 if n > 1 else 1)); sash(F, s, w, 38.9, 48.0, 6, 4, 0.7, 0.45); sash(F, s, w * 0.92, 33.8, 37.6, 3, 4, 0.6, 0.4, 0.9)
        W_.eaves(F, EV, 'arches'); F.mould(0, F.L, 38.1, [(0, 0), (0.1, 0.03), (0.1, 0.2), (0, 0.32)], BP, 'brick', False); F.plinth(0.7, 0xb3a89c, 0.09); F.done(ends='', cap=False); S.wall(*[(O[0] + p[0], O[1] + p[1]) for p in (a, b)], top=EV)
        if n > 1:
            for j in range(1, n): W_.buttress(F, F.L * j / n, 1.15, 1.7, 44.6, 48.0, 0.9, COPE)
    for i, p in enumerate(P[1:-1], 1):                     # (a buttress at each corner of the apse, along the way out)
        a, c = P[i - 1], P[i + 1]; d = lambda x, y: ((y[0] - x[0]) / math.dist(x, y), (y[1] - x[1]) / math.dist(x, y)); n0, n1 = d(a, p), d(p, c); o = (-(n0[1] + n1[1]), n0[0] + n1[0]); l = math.hypot(*o); o = (o[0] / l, o[1] / l)
        F = wall((p[0] - o[1] * -0.6 - o[0] * 0.25, p[1] + o[0] * -0.6 - o[1] * 0.25), (p[0] + o[1] * -0.6 - o[0] * 0.25, p[1] - o[0] * -0.6 - o[1] * 0.25), EV); W_.buttress(F, 0.6, 1.2, 1.9, 44.6, 48.2, 1.15, COPE); S.solid(O[0] + p[0] + o[0] * 0.8, O[1] + p[1] + o[1] * 0.8, math.degrees(math.atan2(o[1], o[0])), 0.95, 0.6, 46)
    for i in (0, 7):                                       # (and the ones along its two sides)
        a, b = P[i], P[i + 1]; L = math.dist(a, b); x = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for j in (1, 2): s = L * j / 3; S.solid(O[0] + a[0] + x[0] * s - x[1] * 0.85, O[1] + a[1] + x[1] * s + x[0] * 0.85, math.degrees(math.atan2(x[1], x[0])), 0.58, 0.85, 46)
    # its roof: two long sides, the apse's sides up to one point, dormers and stacks
    ro = 0.5; K = (32.6, 0.0); C = (22, 0); E = []
    for i, p in enumerate(P): l = math.dist(p, (min(p[0], 33), 0)) or 1; c = (min(p[0], 33), 0); E.append((p[0] + (p[0] - c[0]) / l * ro, p[1] + (p[1] - c[1]) / l * ro))
    E[0] = (13.2, E[0][1]); E[-1] = (13.2, E[-1][1])
    for i, (a, b) in enumerate(zip(E, E[1:])):
        if i in (0, 7): r = ((13.2, 0), K) if i == 0 else (K, (13.2, 0)); W_.slope(a, b, None, None, *r, EV - 0.05, None, 58.35, ROOF, 0.9)
        else: W_.slope(a, b, None, None, K, K, EV - 0.05, None, 58.35, dim(ROOF, 1.0 + 0.03 * (i % 2)), 1.1)
    t.face('brick', [(13.2, E[-1][1], EV), (13.2, E[0][1], EV), (13.2, 0, 58.3)], B, (-1, 0, 0))
    for g, y in ((-1, E[-1][1]), (1, E[0][1])): W_.wall((13.2, min(0, y) if g < 0 else 6.5), (13.2, -6.5 if g < 0 else y), EV, y0=42.0).done(ends='', cap=False)
    dormer((0.99, 0.1), 39.0, 0.6, 54.1, 1.5, 0.66); dormer((0.62, 0.78), 36.6, 5.4, 54.2, 1.4, 0.62); dormer((0.62, -0.78), 36.6, -5.4, 54.2, 1.4, 0.62)
    for u, v, y in ((24.6, 6.0, 58.6), (26.2, -5.6, 58.6), (37.4, -1.6, 58.4)): stack(u, v, 53.5, y)
    for g, v in ((-1, -16.1), (1, 15.9)): S.solid(O[0] + 6.6, O[1] + (g * 6.5 + v) / 2, 0, 6.6, (abs(v) - 6.5) / 2, 42)
    S.solid(O[0] + 6.6, O[1], 0, 6.6, 6.5, 54); S.solid(O[0] + 13.8, O[1], 0, 0.6, 13.0, 50)


# ---------------------------------------------------------------- the ground, boards
def sand():
    """Trodden sand where the photograph from above has roofs and walls: the nave, the passage, the aisles."""
    for u0, u1, v0, v1 in ((-51.5, TE, NT[1], ST[0]), (TE - 0.5, 0, -15.0, SO + 0.5), (-26.6, 0.6, SO, 15.4)): S.ground('gravel', *[(O[0] + a, O[1] + b) for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])


def board(x, z, deg, w=0.9, h=1.3, col=0x5a4a44):
    """A board that tells of the place on two posts."""
    u, v = x - O[0], z - O[1]; g = M.ground(x, z); T = t.turn((u, v), deg)
    for s in (-w / 2, w / 2): T.box('metal', s - 0.03, s + 0.03, -0.03, 0.03, g - 0.2, g + 0.75 + h, col, '')
    T.box('paint', -w / 2, w / 2, -0.02, 0.03, g + 0.75, g + 0.7 + h, 0xe9e2d6, ''); T.small().box('paint', -w / 2 + 0.06, w / 2 - 0.06, 0.03, 0.036, g + 1.35, g + 0.62 + h, 0xb98a78, 'b')
    for i in range(4): T.small().box('paint', -w / 2 + 0.08, w / 2 - 0.1 - 0.1 * (i % 2), 0.03, 0.035, g + 0.85 + i * 0.11, g + 0.89 + i * 0.11, 0x6c6468, 'b')
    S.post(x, z, 0.4, g + 1.9)


for g in (-1, 1): nave(g)
tower(*NT, -1); tower(*ST, 1); west(); aisles(); museum(); sand()
board(938.5, 2856.5, 90); board(975.0, 2870.5, 0)
for x, z in ((964.0, 2872.0), (984.0, 2873.0), (1010.0, 2872.5)): W_.bench(x, z, 180)
S.house(3194, 965, 2850, hide=True, r=70); S.house(3205, 1012, 2850, hide=True, r=70)
S.free(966.5, 2849.8, 0, 26.5, 18.5); S.free(1012.5, 2850, 0, 24, 18.5)
S.drop(3194, 938, 2828, 994, 2870); S.drop(3205, 986, 2828, 1040, 2870)
S.save(dict(main=k, fine=f))
