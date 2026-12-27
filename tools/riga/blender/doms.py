"""Riga Cathedral (Rigas Doms): the brick church begun in 1211 with its pale blind arches, the west tower under the dark curved helm of 1776, the clock and the
gilded cock, the porch and the gabled transept on the square, the choir's bell of green copper, and round its garden the cloister with the museum's red front.
Plan and heights are the city's own 3D model and the laser scan of 2023 (square 5, eaves 17, nave 40.3, masonry of the tower 52, cock 96.7), the walls were read
off street photographs pulled square.

    /tmp/bv/bin/python tools/riga/blender/doms.py
"""
import math

from riga import GOLD, M, Kit, Site, dim
import parts
from fronts import arc
from shapes import reveal, ring, skin
from brickwork import COCK, GLASS, PALE, big, brickwork, ring_, small
from flatwork import gone

parts.hold(0.86)
C, O = (341.5, 268.4), (374.0, 302.0)
S = Site('doms', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, C, 10.8, f); q = t.small()       # u along the nave to the choir, v to the south, from the west portal
B, BP, BG, PLAST, CREAM = 0xb0593c, 0xc06c4c, 0xa9654d, 0xe7cfaa, 0xf0dfae
COP, NAVE, AISLE, HELM, ZINC, PIPE, DARK, SAND = 0x86a497, 0x79726c, 0x7d7b75, 0x706c70, 0xd9d8d1, 0x5e504e, 0x39343f, 0xd6cab6
FOOT, EAVE = 2.4, 16.9
W_ = brickwork(S, t, B, BP, FOOT, EAVE); ground, wall, church, eaves, foot, octagon, clock, cutout, slope_, statue = (getattr(W_, n) for n in 'ground wall church eaves foot octagon clock cutout slope statue'.split())
TAU = 2 * math.pi


def slope(e0, e1, k0, k1, r0, r1, y0, yk, y1, *o, ov=0.7, **w):
    """A roof's side (brickwork.py), and the boards under its eave."""
    slope_(e0, e1, k0, k1, r0, r1, y0, yk, y1, *o, **w); m = [(r0[i] + r1[i] - e0[i] - e1[i]) / 2 for i in (0, 1)]; h = math.hypot(*m); m = [x / h * ov for x in m]
    t.face('concrete', [(*e0, y0 - 0.03), (*e1, y0 - 0.03), (e1[0] + m[0], e1[1] + m[1], y0 - 0.03), (e0[0] + m[0], e0[1] + m[1], y0 - 0.03)], 0x6a5a58, (0, 0, -1))


def stack(a, b, *Y):
    """A tall wall as storeys, one front each (or every window would cut the wall from its foot to its top): the heights where one ends and the next begins."""
    return [wall(a, b, y1, y0, foot=0.9 if i == 0 else 1.0, seed=i) for i, (y0, y1) in enumerate(zip(Y, Y[1:]))]


# ---------------------------------------------------------------- what its walls are made of
def pat(F, s, w, y0, y1, o, col, part='glass', head='point', rise=None):
    """A flat patch in the shape of a window, o metres out."""
    rise = rise if rise is not None else (w * 0.72 if head == 'point' else w / 2); A = arc(w, rise, head)[::2]; N = F.dirs()[0]
    for (a, ya), (b, yb) in zip(A, A[1:]): F.quad(part, [(s + a, o, y0), (s + b, o, y0), (s + b, o, y1 - rise + yb), (s + a, o, y1 - rise + ya)], col, N)


def blind(F, s, w, y0, y1, head='point', rise=None, d=0.2, col=PLAST, mid=False):
    """A walled arch of pale plaster in the brick; mid: a post in it and two small arches."""
    rise = rise if rise is not None else (w * 0.72 if head == 'point' else w / 2); o = F.cut(s, w, y0, y1, head, rise, d); F.pane(o, o['s0'], o['s1'], y0, y1, d, col, 'plaster')
    if mid:
        small(F); sp = o['sp']; F.box('brick', s - 0.06, s + 0.06, -d, -d + 0.13, y0, sp, BP, 'tb')
        for g in (-1, 1): ring_(F, s + g * w / 4, sp, w / 4 - 0.1, w / 4 + 0.02, 0, math.pi, -d + 0.13, BP, 5, 'brick')
        big(F)
    return o


def loops(F, s0, s1, y0, y1, w=0.9, col=PLAST):
    """A band of pale plaster behind a row of small brick arches."""
    n = max(1, round((s1 - s0) / w)); w = (s1 - s0) / n; F.quad('plaster', [(s0, 0.02, y0), (s1, 0.02, y0), (s1, 0.02, y1), (s0, 0.02, y1)], col, F.dirs()[0]); r = w * 0.5; h = y1 - y0; small(F)
    for i in range(n): ring_(F, s0 + w * (i + 0.5), y1 - r - h * 0.08, r - 0.13, r, 0, math.pi, 0.1, B, 4, 'brick'); F.box('brick', s0 + w * i - 0.07, s0 + w * i + 0.07, 0, 0.1, y0 + h * 0.22, y1 - r - h * 0.08, B, 't')
    big(F); F.box('brick', s0, s1, 0, 0.09, y1 - 0.08, y1 + 0.08, BP, 'lr')


def peaks(F, y, h=0.62, w=0.86, s0=0.0, s1=None):
    """The row of small pale gables under an eave."""
    s1 = F.L if s1 is None else s1; n = max(1, round((s1 - s0) / w)); w = (s1 - s0) / n; N = F.dirs()[0]
    for i in range(n):
        a = s0 + w * i; m = a + w / 2; F.quad('plaster', [(a + 0.05, 0.02, y), (a + w - 0.05, 0.02, y), (a + w * 0.8, 0.02, y + h * 0.55), (a + w * 0.2, 0.02, y + h * 0.55)], PLAST, N); F.quad('plaster', [(m - w * 0.2, 0.02, y + h * 0.55), (m + w * 0.2, 0.02, y + h * 0.55), (m, 0.02, y + h)], PLAST, N)
    F.box('brick', s0, s1, 0, 0.07, y - 0.13, y, BP, 'lr'); F.box('brick', s0, s1, 0, 0.07, y + h + 0.03, y + h + 0.13, BP, 'lr')


def rose(F, s, y, R, r, col, o=0.12, part='brick', petals=6, tone=0x8397a6, n=16):
    """A round window: a ring that stands out, dark glass in six petals."""
    c = lambda d: [(s + d * math.cos(TAU * i / n), y + d * math.sin(TAU * i / n)) for i in range(n + 1)]; ring_(F, s, y, r, R, 0, TAU, o, col, n, part); reveal(F, part, c(r), 0.0, o, dim(col, 0.9)); reveal(F, part, c(R), 0.0, o, col, False); ring_(F, s, y, 0.0, r, 0, TAU, 0.015, tone, n, 'glass'); small(F)
    for i in range(petals): a = TAU * i / petals; ring_(F, s + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a), r * 0.3, r * 0.4, 0, TAU, 0.05, 0xd5cfc2, 8)
    ring_(F, s, y, r * 0.2, r * 0.3, 0, TAU, 0.05, 0xd5cfc2, 8); ring_(F, s, y, r * 0.92, r, 0, TAU, 0.05, 0xd5cfc2, n); big(F)


def teeth(F, s, w, y0, y1, col=SAND, out=0.62, o=0.07):
    """Cut stone round a window that bites into the brick, long and short."""
    small(F); n = max(2, round((y1 - y0) / 0.34)); h = (y1 - y0) / n
    for i in range(0, n, 2):
        for g in (-1, 1): a, b = sorted((s + g * (w / 2 + out - 0.02), s + g * (w / 2 + out + 0.26))); F.box('stone', a, b, 0, o, y0 + h * i, y0 + h * (i + 1), dim(col, 0.95 + 0.05 * (i % 3)), 'r' if g < 0 else 'l')
    big(F)


def beside(F, *S_, e=0.45):
    """Cuts in the wall a hand's breadth outside its openings, so that the shade in their corners stays there."""
    F.zones += [(x, x, 0, -1, 0, 'brick') for s, w in S_ for x in (s - w / 2 - e, s + w / 2 + e)]


def stonefoot(F, y, s0=0.0, s1=None, col=0xc8bdab, o=0.09):
    s1 = F.L if s1 is None else s1; N = F.dirs()[0]; F.ys.append(y + 0.22); F.box('rubble', s0, s1, 0, o, FOOT, y, col, 'btlr'); F.quad('stone', [(s0, o, y), (s1, o, y), (s1, 0, y + 0.16), (s0, 0, y + 0.16)], dim(col, 1.06), (F.n[0], F.n[1], 1))


def quoins(F, s, g, y0, y1, col=SAND):
    n = round((y1 - y0) / 0.5)
    for i in range(n): w = 0.95 if i % 2 else 0.55; a, b = sorted((s, s + g * w)); F.box('stone', a, b, 0, 0.045, y0 + 0.5 * i, y0 + 0.5 * i + 0.47, dim(col, 0.94 + 0.04 * (i * 7 % 4)), 'b')


def gablecap(F, back=-0.55, col=0xc3715a): F.copings(col, 0.14, 0.12, back, 'brick')


# ---------------------------------------------------------------- the tower
TU, TV, TOP = (-6.7, 7.7), (-6.8, 7.6), 52.0
def tower():
    (u0, u1), (v0, v1) = TU, TV
    for n, (a, b, y) in dict(w=((u0, v0), (u0, v1), FOOT), n=((u1, v0), (u0, v0), 18.6), s=((u0, v1), (u1, v1), 18.6), e=((u1, v1), (u1, v0), 29.5)).items():
        low = n != 'e'; Y = [y, 18.7, 27.2, 36.1, 44.3, TOP] if n == 'w' else [y, 27.2, 36.1, 44.3, TOP] if low else [y, 44.3, TOP]; FS = stack(a, b, *Y); F = FS[-1]; m = F.L / 2
        for x in (-5.7, -3.8, -1.9, 0, 1.9, 3.8, 5.7):                          # (its topmost row: seven pointed arches, the bells behind two of them)
            if abs(x) == 1.9: o = F.cut(m + x, 1.3, 45.1, 49.4, 'point', 0.95, 0.55); F.pane(o, o['s0'], o['s1'], 45.1, 49.4, 0.55, DARK, 'glass'); F.casing(o, 0.16, BP, 0.05, 'brick'); F.box('stone', o['s0'] - 0.1, o['s1'] + 0.1, 0, 0.1, 44.95, 45.1, SAND, 'b')
            else: blind(F, m + x, 1.3, 45.1, 49.4, rise=0.95, d=0.18)
        F.box('plaster', 0.1, F.L - 0.1, 0, 0.03, 44.35, 44.82, PLAST, 'b'); F.box('brick', 0, F.L, 0, 0.09, 44.82, 44.95, BP, 'lr'); F.box('brick', 0, F.L, 0, 0.09, 44.2, 44.35, BP, 'lr')
        for g in range(9): x = 0.7 + (F.L - 1.4) * g / 8; F.box('brick', x - 0.17, x + 0.17, 0, 0.32, 51.1, 51.6, BP, ''); F.box('brick', x - 0.17, x + 0.17, 0, 0.16, 50.7, 51.1, B, 't')
        F = FS[-2]; halves = lambda F, *o: [loops(F, 0.35, m - 0.3, *o), loops(F, m + 0.3, F.L - 0.35, *o)]
        halves(F, 42.7, 44.1, 0.95); F.box('brick', m - 0.2, m + 0.2, 0, 0.1, 36.2 if low else 39, 44.2, B, 'b')
        for x in (-4.8, 4.8): blind(F, m + x, 1.5, 38.0, 41.2, rise=1.0, d=0.2, mid=True)
        if low:
            for x in (-2.0, 2.0): o = F.cut(m + x, 1.6, 38.0, 41.4, 'point', 1.05, 0.5); F.pane(o, o['s0'], o['s1'], 38.0, 41.4, 0.5, DARK, 'glass'); F.casing(o, 0.2, BP, 0.05, 'brick'); F.box('stone', o['s0'] - 0.1, o['s1'] + 0.1, 0, 0.1, 37.84, 38.0, SAND, 'b')
            F.string(0, F.L, 36.0, BP, 0.18, 0.09, 'brick'); F = FS[-3]; halves(F, 34.5, 35.95, 1.05)
            for x in (-1.95, 1.95):                                             # (two deep stepped arches, a slit of a window in the plaster of each)
                o = F.cut(m + x, 2.7, 28.5, 33.9, 'point', 1.9, 0.3); F.pane(o, o['s0'], o['s1'], 28.5, 33.9, 0.3, B, 'brick'); F.casing(o, 0.26, BP, 0.06, 'brick')
                pat(F, m + x, 2.0, 28.6, 33.3, -0.26, PLAST, 'plaster'); g = 1 if x < 0 else -1; pat(F, m + x + g * 0.38, 0.95, 28.7, 32.2, -0.2, DARK); F.box('brick', m + x - g * 0.18 - 0.09, m + x - g * 0.18 + 0.09, -0.26, -0.1, 28.6, 31.8, BP, 'b')
            F = FS[-4]; halves(F, 26.0, 27.0, 0.72); F.string(0, F.L, 27.12, BP, 0.18, 0.1, 'brick')
            for x in (-1.65, 1.65): o = F.cut(m + x, 1.35, 21.7, 25.2, 'round', 0.67, 0.35); F.pane(o, o['s0'], o['s1'], 21.7, 25.2, 0.35, dim(BG, 0.92), 'brick'); pat(F, m + x, 0.75, 21.8, 24.8, -0.3, DARK, head='round'); F.casing(o, 0.2, BP, 0.05, 'brick')
        if n == 'w':
            F = FS[0]; s = 6.8; rose(F, s, 15.0, 2.2, 1.4, SAND, 0.26, 'stone', 6, 0x70899c, 20); ring_(F, s, 15.0, 1.75, 1.95, 0, TAU, 0.31, dim(SAND, 1.06), 20, 'stone'); F.string(0, F.L, 18.55, SAND, 0.24, 0.14, 'stone'); portal(F, s); foot(F, 0.7)
            for v, g in ((v0, -1), (v1, 1)): t.face('brick', [(u0, v, FOOT), (u0 + 0.6, v, FOOT), (u0 + 0.6, v, 19.2), (u0, v, 19.2)], dim(B, 0.97), (0, g, 0))
        for F in FS: F.done(ends='', cap=False)
    for a, b in ((v0, VN + 0.05), (VS - 0.05, v1)): t.face('brick', [(u1, a, 18.6), (u1, b, 18.6), (u1, b, 29.6), (u1, a, 29.6)], dim(B, 0.95), (1, 0, 0))
    # the balustrade of pale zinc on its corbels, a vane at each corner
    P = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; t.mould(P, [(0, 51.55), (0.34, 51.62), (0.36, 51.95), (0.5, 52.05), (0.5, 52.3), (0.38, 52.36)], ZINC, True, 'concrete')
    for r0, r1, y0, y1 in ((0.38, -0.06, 53.3, 53.55),): t.mould(P, [(r1, y0), (r0 + 0.1, y0), (r0 + 0.1, y1), (r1, y1)], dim(ZINC, 1.04), True, 'concrete')
    t.box('concrete', u0 - 0.4, u1 + 0.4, v0 - 0.4, v1 + 0.4, 52.2, 52.34, dim(ZINC, 0.8), 'bwens')
    for (a, b) in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (d[1], -d[0]); n_ = round(L / 0.46)
        for i in range(n_ + 1):
            x, z = a[0] + d[0] * L * i / n_ + n[0] * 0.22, a[1] + d[1] * L * i / n_ + n[1] * 0.22; w = 0.24 if i % 8 == 0 else 0.1; (t if i % 8 == 0 else q).box('concrete', x - w, x + w, z - w, z + w, 52.3, 53.32, dim(ZINC, 1.0 if i % 8 else 1.06), 'bt')
        t.lathe('concrete', a[0] + (0.1 if a[0] > 0 else -0.1), a[1] + (0.1 if a[1] > 0 else -0.1), [(0.3, 53.5), (0.16, 53.75), (0.24, 54.0), (0.05, 54.3), (0.03, 55.8)], ZINC, 7)
    helm()


def portal(F, s):
    """The west door: five orders of pale stone under a pointed arch, glass over the way in. It stands open (domsin.py), 3.4 m wide where the real one is some 2.6."""
    g = 4.75; sp, ap = 8.2, 11.9; h0 = 2.78; st = 0.27; line = lambda h: [(s - h, g), *[(s + x, sp + y) for x, y in arc(2 * h, (ap - sp) * h / h0, 'point')], (s + h, g)]
    F.cut(s, 2 * h0, g, ap, 'point', ap - sp, 0.02); ring(F, 'stone', line(h0 + 0.5), line(h0), 0.12, SAND); reveal(F, 'stone', line(h0 + 0.5), 0.0, 0.12, SAND, False); ring(F, 'stone', line(h0 + 0.62), line(h0 + 0.4), 0.2, dim(SAND, 1.05)); reveal(F, 'stone', line(h0 + 0.4), 0.12, 0.2, SAND)
    for j in range(5):
        h, o = h0 - st * j, -0.24 * j; c = dim(SAND, 1.04 - 0.04 * j); reveal(F, 'stone', line(h), o - 0.24, o + (0.12 if j == 0 else 0), c)
        if j < 4: ring(F, 'stone', line(h), line(h - st), o - 0.24, dim(c, 0.96))
        if j < 4:
            for sg in (-1, 1): p = F.P(s + sg * (h - 0.12), o - 0.1, 0); F.kf.lathe('stone', p[0], p[1], [(0.13, g), (0.09, g + 0.25), (0.08, sp - 0.35), (0.14, sp - 0.05), (0.14, sp)], dim(SAND, 1.06), 6, cap=False)
    o = -1.2; h = h0 - st * 4; F.quad('stone', [(s - h0, 0, g), (s + h0, 0, g), (s + h0, o, g), (s - h0, o, g)], dim(SAND, 0.9), (0, 0, 1)); F.box('stone', s - h0 - 0.62, s + h0 + 0.62, 0, 0.3, FOOT, g, dim(SAND, 0.96), 'b'); top = sp + (ap - sp) * h / h0; N = F.dirs()[0]
    pat(F, s, 2 * h, sp + 0.12, top, o + 0.02, 0x66727c, 'glass', 'point', top - sp - 0.12); F.box('wood', s - h, s + h, o, o + 0.12, sp - 0.1, sp + 0.14, 0x5a3c30, 'lr')
    small(F)
    for i in range(-1, 2): F.box('wood', s + i * h * 0.5 - 0.03, s + i * h * 0.5 + 0.03, o, o + 0.09, sp + 0.1, top - (0.45 if i else 0.05), 0x5a3c30, 'tb')
    big(F)
    for sg in (-1, 1): F.lantern(s + sg * 4.0, 7.9)


def helm():
    """The dome of dark copper: square with bent sides, a neck, the open lantern with its pale rail, the onion of eight sides, the ball and the cock."""
    cu, cv = 0.5, 0.4; T = t.turn((cu, cv)); q_ = T.small(); s2 = math.sqrt(0.5); PR = [(9.02, 52.4), (9.05, 54.2), (9.0, 55.6), (8.82, 57.7), (8.5, 59.0), (8.1, 60.3), (7.55, 61.6), (6.9, 62.8), (6.2, 63.8), (5.9, 64.2)]
    PR = [(r * s2, y) for r, y in PR]
    def sq(L, col, seams=0, part='concrete', TT=T, soft_=True):
        for i in range(4):
            A = TT.turn((0, 0), 90 * i); G = [[(x * r, r, y) for r, y in L] for x in (-1.0, -0.5, 0.0, 0.5, 1.0)]; skin(A, part, G, dim(col, 1.0 - 0.02 * (i % 2)), (0, 1, 0.15)) if soft_ else [A.face(part, [(-a[0], a[0], a[1]), (a[0], a[0], a[1]), (b[0], b[0], b[1]), (-b[0], b[0], b[1])], col, (0, b[1] - a[1], a[0] - b[0])) for a, b in zip(L, L[1:]) if a != b]
            for j in range(seams + 1):
                e = -1 + 2 * j / (seams + 1) if seams else -1; w = 0.11 if j == 0 else 0.045
                for (r0, y0), (r1, y1) in zip(L[::2] if len(L) > 5 else L, (L[2::2] if len(L) > 5 else L[1:])):
                    if soft_ and y1 - y0 > 0.3: (q_ if j else T).turn((0, 0), 90 * i).bar('concrete', (e * r0, r0 + 0.02, y0), (e * r1, r1 + 0.02, y1), w, w, dim(col, 1.14), 'az')
    sq(PR, HELM, 9)
    a = 5.9 * s2; sq([(a, 64.2), (a + 0.12, 64.3), (a + 0.12, 64.55), (3.95, 64.8), (3.95, 67.2), (4.25, 67.35), (4.25, 67.6), (3.7, 67.62)], dim(HELM, 1.08), 0, soft_=False)
    # the open lantern: three arches a side between its corner posts, pale rail, the bell of the hours seen through it
    r, y0, y1 = 3.86, 67.6, 74.0
    T.box('concrete', -r + 0.05, r - 0.05, -r + 0.05, r - 0.05, y0 - 0.05, y0 + 0.02, dim(HELM, 0.9), 'bwens'); T.face('concrete', [(-r, -r, y1 - 0.35), (r, -r, y1 - 0.35), (r, r, y1 - 0.35), (-r, r, y1 - 0.35)], dim(HELM, 0.7), (0, 0, -1))
    T.lathe('concrete', 0, 0, [(1.5, y0), (1.5, y1 - 0.4)], dim(HELM, 0.72), 8, cap=False); T.lathe('paint', 0, 0, [(1.62, y0 + 2.2), (1.3, y0 + 2.6), (1.1, y0 + 3.6)], 0x8f7a55, 10, cap=False)
    for i in range(4):
        A = T.turn((0, 0), 90 * i); QA = A.small()
        F = A.front((r, r), (-r, r), y1, y0 + 3.4, dim(HELM, 1.12), part='concrete', proud=0.0, foot=1.0)
        for x in (1.28, r, 2 * r - 1.28): F.cut(x, 1.9, y0 + 3.39, y1 - 0.95, 'round', 0.95, 0.4)
        F.done(ends='', cap=False)
        for x in (-r, -1.28, 1.28): w = 0.36 if x == -r else 0.25; A.box('concrete', x - (0.0 if x == -r else w), x + (2 * w if x == -r else w), r - 2 * w * 0.8, r + 0.02, y0, y0 + 3.42, dim(HELM, 1.12), 'bt'); A.box('concrete', x - (0.06 if x == -r else w + 0.07), x + (2 * w + 0.07 if x == -r else w + 0.07), r - 0.5, r + 0.1, y0 + 3.3, y0 + 3.5, dim(HELM, 1.25), '')
        A.box('concrete', r - 0.72, r, r - 0.6, r + 0.02, y0, y0 + 3.42, dim(HELM, 1.12), 'bt'); A.box('concrete', -r, r, r - 0.05, r + 0.09, y0 + 1.28, y0 + 1.44, ZINC, ''); A.box('concrete', -r, r, r - 0.05, r + 0.09, y0 + 0.12, y0 + 0.26, ZINC, 'b')
        for j in range(17): x = -r + 0.2 + (2 * r - 0.4) * j / 16; QA.box('concrete', x - 0.075, x + 0.075, r - 0.03, r + 0.06, y0 + 0.24, y0 + 1.3, ZINC, 'btn')
        A.box('concrete', -r - 0.02, r + 0.02, r, r + 0.12, y1 - 0.62, y1 - 0.42, dim(HELM, 1.2), '')
    sq([(3.9, y1 - 0.1), (4.46, 74.15), (4.46, 74.42), (3.95, 74.62), (3.5, 75.5), (3.02, 76.1)], dim(HELM, 1.1), 0, soft_=False)
    def eight(L, col, seams=True):
        V = [math.radians(22.5 + 45 * i) for i in range(9)]
        for i in range(8):
            a, b = V[i], V[i + 1]; m = (a + b) / 2; G = [[(r_ * 1.04 * x, r_ * 1.04 * z, y) for r_, y in L] for x, z in ((math.cos(a), math.sin(a)), ((math.cos(a) + math.cos(b)) / 2, (math.sin(a) + math.sin(b)) / 2), (math.cos(b), math.sin(b)))]; skin(T, 'concrete', G, dim(col, 0.98 + 0.05 * (i % 2)), (math.cos(m), math.sin(m), 0.05))
            if seams:
                for (r0, y0), (r1, y1) in zip(L, L[1:]): q_.bar('concrete', (r0 * 1.05 * math.cos(a), r0 * 1.05 * math.sin(a), y0), (r1 * 1.05 * math.cos(a), r1 * 1.05 * math.sin(a), y1), 0.1, 0.1, dim(col, 1.14), 'az')
    eight([(3.75, 76.1), (3.9, 76.35), (3.85, 76.95), (3.5, 77.2), (3.3, 77.7), (3.2, 78.1)], dim(HELM, 1.12), False); eight([(3.2, 78.1), (3.52, 78.7), (3.7, 79.5), (3.66, 80.3), (3.42, 81.2), (2.95, 82.1), (2.25, 83.0), (1.6, 83.7), (1.1, 84.4), (1.02, 85.2)], HELM); eight([(1.05, 85.2), (1.3, 85.35), (1.3, 85.6), (0.95, 85.62)], ZINC, False)
    octagon(cu, cv, 0.85, 85.6, 87.6, dim(HELM, 0.75), 'concrete')
    for i in range(4): A = T.turn((0, 0), 45 + 90 * i); A.box('concrete', 0.86, 1.16, -0.15, 0.15, 85.6, 87.6, dim(HELM, 1.12), 'bt')
    eight([(1.2, 87.5), (1.62, 87.65), (1.62, 87.85), (1.05, 88.15), (0.62, 88.6), (0.26, 89.2), (0.12, 91.0)], HELM, False)
    T.lathe('paint', 0, 0, [(0.09, 90.8), (0.34, 91.1), (0.48, 91.5), (0.34, 91.9), (0.08, 92.2), (0.06, 95.0)], GOLD, 10); cutout((cu, cv), 60, [(x * 1.02, 94.9 + y * 1.02) for x, y in COCK], 0.16, GOLD)
    for d in (0, 90, 180, 270): dial(T, d)


def dial(T, d):
    """A clock on the bent side of the dome: gilt figures in two gilt rings on the dark copper itself."""
    A = T.turn((0, 0), d - 90); QA = A.small(); n = 20; y, r = 57.5, 1.9; tilt = 0.12; o = 6.36; c = lambda q0, w, e: (q0 * math.sin(w), o + e - q0 * math.cos(w) * tilt, y + q0 * math.cos(w)); W = [TAU * i / n for i in range(n + 1)]; N = (0, 1, tilt)
    for w0, w1 in zip(W, W[1:]):
        A.face('concrete', [c(0, 0, 0.0), c(r, w0, 0.0), c(r, w1, 0.0)], dim(HELM, 0.62), N); A.face('paint', [c(r - 0.1, w0, 0.05), c(r + 0.07, w0, 0.05), c(r + 0.07, w1, 0.05), c(r - 0.1, w1, 0.05)], GOLD, N); A.face('concrete', [c(r + 0.07, w0, 0.05), c(r + 0.1, w0, -0.6), c(r + 0.1, w1, -0.6), c(r + 0.07, w1, 0.05)], dim(HELM, 0.8), (math.sin((w0 + w1) / 2), 0.1, math.cos((w0 + w1) / 2)))
        QA.face('paint', [c(r * 0.56, w0, 0.04), c(r * 0.6, w0, 0.04), c(r * 0.6, w1, 0.04), c(r * 0.56, w1, 0.04)], GOLD, N)
    def mark(w, r0, r1, b0, b1, e): s = lambda r_, b: c(math.hypot(r_, b), w + math.atan2(b, r_), e); A.face('paint', [s(r0, -b0), s(r0, b0), s(r1, b1), s(r1, -b1)], GOLD, N)
    for i in range(12): mark(math.pi * i / 6, r * 0.66, r * 0.9, 0.05 if i % 3 else 0.09, 0.075 if i % 3 else 0.13, 0.06)
    mark(math.radians(305), -0.2, r * 0.5, 0.1, 0.05, 0.1); mark(math.radians(60), -0.25, r * 0.8, 0.075, 0.03, 0.13)


# ---------------------------------------------------------------- the two wings beside the tower, gable to the north and to the south
def wings():
    F = wall((-6.4, -18.65), (-6.4, -6.8), 19.0); foot(F, 0.8); church(F, 6.25, 2.1, 8.9, 14.8, 2, 'point', 1.6, 0.55, tracery=True, case=0.62, cc=SAND, cpart='stone', step=0.9); teeth(F, 6.25, 2.1, 8.9, 13.2); blind(F, 10.6, 1.7, 7.2, 9.0, 'round', 0.85, 0.18, dim(BG, 0.95)); eaves(F, 19.0, None); F.done(ends='')
    F = wall((-6.4, 7.6), (-6.4, 19.7), 19.0); foot(F, 0.8); church(F, 4.8, 2.5, 9.3, 16.0, 2, 'point', 1.9, 0.55, tracery=True, case=0.55, cc=SAND, cpart='stone', step=0.9); teeth(F, 4.8, 2.5, 9.3, 14.0, out=0.55); eaves(F, 19.0, None); F.done(ends=''); F.pipe(F.L - 0.5, 5.2, 18.9, PIPE)
    for g, a, b, r in ((-1, (7.55, -18.65), (-6.4, -18.65), 27.9), (1, (-6.4, 19.7), (7.55, 19.7), 27.4)):
        F = wall(a, b, 19.1); m = 6.95; foot(F, 0.8)
        o = F.cut(m, 4.6, 9.6, 17.3, 'point', 2.6, 0.4); F.pane(o, o['s0'], o['s1'], 9.6, 17.3, 0.4, dim(B, 0.94), 'brick'); F.casing(o, 0.3, BP, 0.06, 'brick'); F.quad('stone', [(o['s0'], 0.08, 9.5), (o['s1'], 0.08, 9.5), (o['s1'], -0.4, 9.8), (o['s0'], -0.4, 9.8)], SAND, (F.n[0], F.n[1], 1.2))
        for x in (-1.15, 1.15):
            pat(F, m + x, 1.95, 9.8, 15.1, -0.3, PLAST, 'plaster', rise=1.4); pat(F, m + x, 1.6, 9.9, 14.8, -0.27, GLASS, rise=1.2); small(F); F.box('plaster', m + x - 0.05, m + x + 0.05, -0.27, -0.2, 9.9, 14.5, 0xd8d0c0, 'tb'); [F.box('plaster', m + x - 0.78, m + x + 0.78, -0.27, -0.22, 9.9 + e, 9.95 + e, 0xc8c2b8, 'lr') for e in (0.9, 1.8, 2.7, 3.6)]; big(F)
        ring_(F, m, 15.95, 0.0, 0.62, 0, TAU, -0.28, GLASS, 12, 'glass'); ring_(F, m, 15.95, 0.62, 0.8, 0, TAU, -0.26, PLAST, 12); F.string(0, F.L, 19.0, BP, 0.2, 0.1, 'brick'); F.done(ends='lr', cap=False); F = wall(a, b, [(0, 19.8), (6.95, r), (13.95, 19.1)] if g < 0 else [(0, 19.1), (7.0, r), (13.95, 19.8)], 19.1, foot=1.0)
        for i in range(8): blind(F, m + (i - 3.5) * 0.62, 0.46, 20.0, 23.6 if 1 < i < 6 else 22.9, rise=0.4, d=0.14)
        for x, y in ((-0.7, 24.75), (0.7, 24.75), (0, 26.0)): ring_(F, m + x, y, 0.0, 0.5, 0, TAU, 0.02, PLAST, 10); ring_(F, m + x, y, 0.5, 0.64, 0, TAU, 0.06, BP, 10, 'brick')
        for x in (-3.75, 3.75): blind(F, m + x, 1.3, 20.0, 21.9, rise=0.8, d=0.16, mid=True); ring_(F, m + x * 0.93, 22.75, 0.0, 0.36, 0, TAU, 0.02, PLAST, 8)
        for x in (-5.6, 5.6): blind(F, m + x, 0.8, 19.6, 20.4, rise=0.5, d=0.14)
        gablecap(F); F.done(ends='lr')
        e0, e1 = (-18.6, -6.6) if g < 0 else (7.4, 19.65); c = COP if g < 0 else dim(COP, 0.97)
        slope((-6.85, e0), (-6.85, e1), None, None, (0.55, e0), (0.55, e1), 19.1, None, r, c); slope((7.95, e0), (7.95, e1), None, None, (0.55, e0), (0.55, e1), 19.8, None, r, dim(c, 0.95))
    F = wall((7.55, -6.5), (7.55, -18.65), 19.8, 17.2); eaves(F, 19.8, None, gut=False); F.done(ends=''); F = wall((7.55, 19.7), (7.55, 6.5), 19.8, 17.2); eaves(F, 19.8, None, gut=False); F.done(ends='')


# ---------------------------------------------------------------- the nave: roundels between pale twin arches, its roof with the small hooded airholes, the stepped gable of the east
NU0, NU1, VN, VS = 7.7, 63.4, -6.3, 6.7
def nave():
    for g, a, b in ((-1, (NU1, VN), (NU0, VN)), (1, (NU0, VS), (NU1, VS))):
        F = wall(a, b, 29.7, 24.0); s = (lambda u: NU1 - u) if g < 0 else (lambda u: u - NU0)
        for u in (11.0, 21.5, 32.0, 42.5, 53.0):
            rose(F, s(u), 27.35, 1.5, 1.14, BP, 0.09)
            for x in (-2.85, 2.85): blind(F, s(u + x), 1.25, 26.0, 28.4, rise=0.85, d=0.2, mid=True)
        peaks(F, 28.55, 0.5, 0.78); eaves(F, 29.75, None); F.done(ends='')
        for u in (16.2, 26.8, 37.2, 47.8): F.pipe(s(u), 24.9, 29.7, PIPE)
        slope((NU0, VN - 0.85 if g < 0 else VS + 0.85), (NU1, VN - 0.85 if g < 0 else VS + 0.85), (NU0, -5.5 if g < 0 else 5.9), (NU1, -5.5 if g < 0 else 5.9), (NU0, 0.25), (NU1, 0.25), 29.85, 31.7, 40.3, dim(NAVE, 1.0 if g > 0 else 0.97), 1.05)
        for u, v in [(u, 5.35) for u in (15.0, 27.0, 39.5, 52.0)] + [(u, 3.0) for u in (20.7, 35.0, 47.7)]:
            y = 31.7 + (5.9 - v) * 8.6 / 5.65; A = t.turn((u, 0.25 + g * v), 0 if g > 0 else 180); w = 0.36
            A.box('concrete', -w, w, -0.55, 0.42, y - 0.75, y + 0.75, dim(COP, 0.95), 'bn'); A.box('glass', -w * 0.6, w * 0.6, 0.42, 0.44, y - 0.2, y + 0.55, DARK, 'b')
            for P in ([(-0.5, 0.56), (0.5, 0.56)], [(0.5, 0.56), (0.5, -0.7)], [(-0.5, -0.7), (-0.5, 0.56)]):
                Q = [(x * 0.4, z * 0.4 - 0.05) for x, z in P]; A.face('concrete', [(*P[0], y + 0.72), (*P[1], y + 0.72), (*Q[1], y + 1.15), (*Q[0], y + 1.15)], COP, (P[0][0] + P[1][0], P[0][1] + P[1][1] + 0.1, 0.8)); A.face('concrete', [(*Q[0], y + 1.15), (*Q[1], y + 1.15), (0, -0.05, y + 2.1)], COP, (P[0][0] + P[1][0], P[0][1] + P[1][1] + 0.1, 0.3))
            A.small().lathe('paint', 0, -0.05, [(0.03, y + 2.05), (0.09, y + 2.2), (0.02, y + 2.4)], GOLD, 5)
    for a, b in (((NU1, VN), (58.0, VN)), ((58.0, VS), (NU1, VS))): wall(a, b, 24.0, 19.0, foot=1.0).done(ends='', cap=False)              # (over the transepts' eaves)
    t.bar('concrete', (NU0, 0.25, 40.34), (NU1, 0.25, 40.34), 0.3, 0.14, dim(NAVE, 1.1), 'az')
    # the gable over the choir: baroque steps and sweeps
    H = [(7.1, 30.0), (7.1, 31.3), (6.75, 31.7), (6.2, 32.3), (5.5, 33.3), (4.9, 34.5), (4.35, 35.3), (3.9, 35.5), (3.9, 36.7), (3.5, 37.1), (3.05, 38.0), (2.8, 38.4), (2.35, 38.5), (2.35, 40.7), (2.0, 41.4), (1.4, 42.0), (0.7, 42.35), (0, 42.45)]; m = 7.1; top = [(m - x, y) for x, y in H] + [(m + x, y) for x, y in H[-2::-1]]
    for a, b, y0 in (((63.75, 7.3), (63.75, -6.9), 18.5), ((63.1, -6.9), (63.1, 7.3), 29.0)):
        F = wall(a, b, top, y0)
        if y0 < 20:
            for y in (30.1, 31.2): F.string(0, F.L, y, BP, 0.24, 0.14, 'brick')
            F.string(m - 3.95, m + 3.95, 36.5, BP, 0.2, 0.12, 'brick'); F.string(m - 2.4, m + 2.4, 40.4, BP, 0.2, 0.12, 'brick')
            for x in (-3.55, -0.0, 3.55): F.box('brick', m + x - 0.24, m + x + 0.24, 0, 0.12, 31.45, 36.5, BP, 'b')
            for y in (32.0, 33.6): [(F.box('glass', m + x - 0.24, m + x + 0.24, 0, 0.012, y, y + 0.7, DARK, 'btlr'), F.box('plaster', m + x - 0.34, m + x + 0.34, 0, 0.05, y - 0.1, y, SAND, 'b')) for x in (-2.6, -1.4, 1.4, 2.6)]
            for x in (-1.1, 1.1): F.box('glass', m + x - 0.24, m + x + 0.24, 0, 0.012, 37.2, 38.0, DARK, 'btlr')
            o = F.cut(m, 1.3, 38.8, 40.2, 'round', 0.65, 0.2); F.pane(o, o['s0'], o['s1'], 38.8, 40.2, 0.2, PLAST, 'plaster'); rose(F, m, 26.2, 1.6, 1.2, BP, 0.1)
        F.done(ends='', cap=False)
    for (a, ya), (b, yb) in zip(top, top[1:]): d = (b - a, yb - ya); t.face('stone', [(63.05, 7.3 - a, ya), (63.85, 7.3 - a, ya), (63.85, 7.3 - b, yb), (63.05, 7.3 - b, yb)], 0xc9beb0, (0, d[1], d[0]) if (d[0] > 0.01 or yb > ya) else (0, d[1], abs(d[0]) + 0.01))
    t.lathe('metal', 63.4, 0.2, [(0.05, 42.4), (0.04, 44.4)], 0x2c2c33, 5); t.lathe('paint', 63.4, 0.2, [(0.04, 43.0), (0.17, 43.2), (0.04, 43.4)], GOLD, 7); t.box('metal', 63.37, 63.43, -0.35, 0.75, 43.8, 43.88, 0x2c2c33, ''); [t.box('stone', 63.1, 63.7, 0.2 + g * 7.0 - 0.3, 0.2 + g * 7.0 + 0.3, 31.3, 32.3, 0xc9beb0, 'b') for g in (-1, 1)]


# ---------------------------------------------------------------- the north side on the square: the porch, the gabled bay, the aisle, the transept with its apse
def apse(u, v, r, faces, top, tip, win, foot_=8.4, squash=1.0, wins=(1.45, 9.2, 13.0), fr=0.75):
    """A round of brick that swells out of an east wall at u: `faces` flat sides, windows in those numbered in `win`, a cap of copper."""
    n = faces; A = [math.pi / 2 - math.pi * i / n for i in range(n + 1)]; P = [(u + r * squash * math.cos(a), v + r * math.sin(a)) for a in A]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        F = wall(a, b, top); F.box('brick', 0, F.L, 0, 0.12, FOOT, foot_, B, 'btlr'); F.box('stone', 0, F.L, 0, 0.2, foot_, foot_ + 0.16, SAND, 'lr'); F.ys += [foot_ + 0.25, top - 1.7]
        if i in win: church(F, F.L / 2, wins[0], wins[1], wins[2], 2, 'round', None, 0.42, tracery=False, case=0.2, step=0.8)
        loops(F, 0, F.L, top - 1.55, top - 0.65, fr); eaves(F, top, None, gut=False, steps=False); F.done(ends='')
    t.mould(P, [(0, top - 0.6), (0.1, top - 0.56), (0.12, top - 0.32), (0.26, top - 0.28), (0.28, top - 0.02), (0.36, top), (0.36, top + 0.08), (0, top + 0.14)], BP, False, 'brick')
    L = [(1.0 + 0.4 / r, top + 0.08), (0.84, top + (tip - top) * 0.42), (0.6, top + (tip - top) * 0.74), (0.3, top + (tip - top) * 0.94), (0.02, tip)] if n > 5 else [(1.0 + 0.4 / r, top + 0.08), (0.5, top + (tip - top) * 0.58), (0.02, tip)]
    G = [[(u - 0.02 + (p[0] - u) * e, v + (p[1] - v) * e, y) for e, y in L] for p in P]; skin(t, 'concrete', G, COP, lambda i, j: (math.cos((A[i] + A[i + 1]) / 2), math.sin((A[i] + A[i + 1]) / 2), 0.5))
    for g in G: [q.bar('concrete', (*a[:2], a[2] + 0.02), (*b[:2], b[2] + 0.02), 0.06, 0.06, dim(COP, 1.08), 'az') for a, b in zip(g, g[1:])]


def porch():
    F = wall((21.8, -21.6), (7.4, -21.6), 9.9); m = 7.2; foot(F, 0.6); g = 4.95
    o = F.cut(m, 3.4, g, 9.2, 'point', 2.1, 0.7, floor=False); F.casing(o, 0.36, BP, 0.08, 'brick'); F.quad('stone', [(m - 1.7, 0, g + 0.02), (m + 1.7, 0, g + 0.02), (m + 1.7, -0.7, g + 0.02), (m - 1.7, -0.7, g + 0.02)], SAND, (0, 0, 1))
    for x in (2.75, 11.65):
        o = F.cut(x, 3.0, 5.9, 9.0, 'point', 1.9, 0.5); F.casing(o, 0.28, BP, 0.06, 'brick'); F.pane(o, o['s0'], o['s1'], 7.7, 9.0, 0.36, PLAST, 'plaster'); F.pane(o, o['s0'], o['s1'], 5.9, 7.75, 0.5, DARK, 'glass'); F.box('stone', x - 1.6, x + 1.6, 0, 0.12, 5.72, 5.9, SAND, 'b')
        for i in (-1, 0, 1): p = F.P(x + i * 1.36, -0.24, 0); f.lathe('stone', p[0], p[1], [(0.17, 5.9), (0.1, 6.05), (0.1, 7.1), (0.18, 7.3), (0.18, 7.42)], SAND, 7)
        for i in (-1, 1): ring_(F, x + i * 0.69, 7.42, 0.5, 0.74, 0, math.pi, -0.2, BP, 6, 'brick'); pat(F, x + i * 0.69, 1.02, 7.4, 7.95, -0.34, DARK, head='round', rise=0.5)
    eaves(F, 9.95, None); F.done(ends='')
    for a, b in (((7.4, -21.6), (7.4, -19.3)), ((21.8, -19.3), (21.8, -21.6))): F = wall(a, b, [(0, 9.9), (2.3, 11.9)] if a[1] < b[1] else [(0, 11.9), (2.3, 9.9)]); foot(F, 0.6); F.done(ends='')
    slope((7.1, -22.0), (22.1, -22.0), None, None, (7.4, -19.35), (21.8, -19.35), 10.02, None, 12.2, COP, 0.8)


def north():
    F = wall((23.0, -19.4), (7.55, -19.4), EAVE); F.cut(8.4, 3.4, 4.85, 9.2, 'point', 2.1, 0.1, floor=False)      # (the way in from the porch goes on through it)
    loops(F, 0, F.L, 14.6, 15.6, 0.85); eaves(F, EAVE, None); F.done(ends='')
    F = wall((49.5, -19.4), (27.2, -19.4), EAVE); s = lambda u: 49.5 - u; stonefoot(F, 6.35)
    for u in (46.4, 41.5, 35.3, 29.8): church(F, s(u), 2.55, 8.0, 14.3, 3, 'point', 1.75, 0.5, case=0.34); F.casing(F.o[-1], 0.16, B, 0.11, 'brick')
    F.ys.append(14.95); beside(F, *[(s(u), 2.55) for u in (46.4, 41.5, 35.3, 29.8)])
    for a, b in ((33.0, 32.4), (38.6, 38.2), (44.2, 43.7)): F.box('brick', s(a), s(b), 0, 0.22, 6.5, 14.9, B, 'b')
    peaks(F, 15.1, 0.62); eaves(F, EAVE, None); F.done(ends=''); [F.pipe(s(u), 5.0, EAVE - 0.1, PIPE) for u in (38.95, 27.6)]
    F = wall((27.2, -19.95), (23.0, -19.95), [(0, 17.6), (2.1, 22.7), (4.2, 17.6)]); foot(F, 0.9); church(F, 2.1, 1.5, 8.4, 13.6, 2, 'point', 1.1, 0.42, case=0.24)
    for x, y in ((1.35, 19.4), (2.1, 20.4), (2.85, 19.4)): blind(F, x, 0.5, 17.4, y, rise=0.4, d=0.14)
    F.string(0, F.L, 16.7, BP, 0.18, 0.1, 'brick'); gablecap(F); F.done(ends='lr')
    for u, g in ((22.7, -1), (27.5, 1)): t.face('concrete', [(u, -19.9, 17.3), (25.1, -19.9, 22.7), (25.1, -10.1, 22.7), (u, -19.3, 17.3)], dim(AISLE, 0.97), (g, 0, 0.5)); t.face('brick', [(22.98 if g < 0 else 27.22, -19.95, FOOT), (22.98 if g < 0 else 27.22, -19.4, FOOT), (22.98 if g < 0 else 27.22, -19.4, 17.5), (22.98 if g < 0 else 27.22, -19.95, 17.5)], B, (g, 0, 0))
    slope((7.5, -19.85), (49.1, -19.85), None, None, (7.5, VN), (49.1, VN), 17.0, None, 24.7, AISLE, 1.0)
    # the transept
    F = wall((63.7, -19.3), (49.0, -19.3), [(0, 20.5), (7.35, 28.2), (14.7, 20.5)]); s = lambda u: 63.7 - u; stonefoot(F, 8.45, o=0.14)
    for u in (57.9, 54.9): church(F, s(u), 1.55, 9.4, 17.0, 2, 'round', None, 0.5, tracery=False, case=0.3, step=1.0); F.casing(F.o[-1], 0.14, B, 0.1, 'brick')
    for x, g in ((0, 1), (14.7, -1)): quoins(F, x, g, 8.6, 13.4)
    F.string(0, F.L, 19.5, BP, 0.2, 0.1, 'brick'); small(F); [F.box('brick', 0.2 + i * 0.6, 0.45 + i * 0.6, 0, 0.09, 19.25, 19.5, BP, 't') for i in range(24)]; big(F); [ring_(F, 7.35, y, 0.0, 0.2, 0, TAU, 0.015, DARK, 8, 'glass') for y in (22.2, 25.6)]; gablecap(F); F.done(ends='lr')
    for a, b in (((49.0, -19.3), (49.0, -6.4)), ((63.7, -6.4), (63.7, -19.3))):
        F = wall(a, b, 20.5) if a[0] > 60 else wall(a, b, 20.5, 16.6)               # (the west one stands over the aisle's roof alone: the church is open under it)
        if a[0] > 60: stonefoot(F, 8.45); quoins(F, F.L, -1, 8.6, 13.4); F.cut(F.L - 7.2, 4.4, 4.85, 12.4, 'round', 2.2, 0.05, floor=False)
        eaves(F, 20.5, None); F.done(ends='')
    for u, g in ((48.6, -1), (64.1, 1)): slope((u, -19.25), (u, -6.0), None, None, (56.35, -19.25), (56.35, -6.0), 20.55, None, 28.2, dim(COP, 1.0 if g > 0 else 0.96))
    apse(63.7, -12.1, 3.0, 5, 13.3, 16.0, (2,), 7.6, 0.55, (1.2, 8.6, 12.0), 0.6)


# ---------------------------------------------------------------- the choir under its bell of copper, the apse, the south transept
def choir():
    F = wall((77.0, -6.7), (63.4, -6.7), 19.0); s = lambda u: 77.0 - u; F.string(0, F.L, 8.2, SAND, 0.2, 0.1, 'stone'); F.ys.append(8.5); stonefoot(F, 5.0); quoins(F, 0, 1, 8.5, 14.6)
    for u in (66.8, 70.3): church(F, s(u), 1.5, 12.9, 17.6, 2, 'round', None, 0.45, tracery=False, case=0.26, step=0.9)
    eaves(F, 19.0, None); F.done(ends=''); G = wall((63.4, 7.8), (77.0, 7.8), 19.0); G.string(0, G.L, 8.2, SAND, 0.2, 0.1, 'stone'); quoins(G, G.L, -1, 8.5, 14.6)
    for u in (66.8, 70.3): church(G, u - 63.4, 1.5, 12.9, 17.6, 2, 'round', None, 0.45, tracery=False, case=0.26, step=0.9)
    eaves(G, 19.0, None); G.done(ends=''); F = wall((77.0, 7.8), (77.0, -6.7), 19.0); F.cut(7.25, 8.6, 4.85, 15.0, 'round', 4.3, 0.05, floor=False)      # (open into the round end)
    for s in (0, F.L - 2.9): F.string(s, s + 2.9, 8.2, SAND, 0.2, 0.1, 'stone')
    quoins(F, 0, 1, 8.5, 14.6); quoins(F, F.L, -1, 8.5, 14.6); eaves(F, 19.0, None); F.done(ends='')
    apse(77.0, 0.55, 4.95, 7, 15.7, 18.5, (1, 3, 5), 8.0, 0.86, (1.5, 9.0, 13.9))
    mu, mv, hu, hv = 70.0, 0.55, 7.4, 7.75; L = [(1.0, 19.1), (0.9, 19.65), (0.76, 20.5), (0.6, 21.4), (0.42, 22.15), (0.25, 22.65), (0.13, 23.2), (0.05, 24.2), (0.02, 24.9)]
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        G = [[(mu + hu * (a[0] + (b[0] - a[0]) * e) * r, mv + hv * (a[1] + (b[1] - a[1]) * e) * r, y) for r, y in L] for e in (0, 0.5, 1)]; skin(t, 'concrete', G, COP, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.6))
        for e in (0, *[i / 9 for i in range(1, 9)]):
            for (r0, y0), (r1, y1) in zip(L[:7], L[1:8]): q.bar('concrete', (mu + hu * (a[0] + (b[0] - a[0]) * e) * r0, mv + hv * (a[1] + (b[1] - a[1]) * e) * r0, y0 + 0.02), (mu + hu * (a[0] + (b[0] - a[0]) * e) * r1, mv + hv * (a[1] + (b[1] - a[1]) * e) * r1, y1 + 0.02), 0.06, 0.06, dim(COP, 1.08), 'az')
    t.lathe('paint', mu, mv, [(0.12, 24.8), (0.36, 25.1), (0.42, 25.4), (0.3, 25.75), (0.07, 25.95), (0.04, 27.6)], dim(COP, 0.6), 9); q.box('metal', mu - 0.45, mu + 0.45, mv - 0.03, mv + 0.03, 26.9, 26.97, 0x2c2c33, '')
    # the south transept: its gable over the cloister's east range
    F = wall((49.5, 19.6), (63.0, 19.6), [(0, 20.6), (5.7, 28.2), (5.7, 29.0), (6.3, 29.9), (7.2, 29.9), (7.8, 29.0), (7.8, 28.2), (13.5, 20.6)], 14.0); F.string(0, F.L, 20.4, BP, 0.2, 0.1, 'brick'); gablecap(F, -0.5, 0xc9beb0); F.done(ends='lr')
    F = wall((49.5, 6.6), (49.5, 19.6), 20.6, 14.0); eaves(F, 20.6, None); F.done(ends=''); F = wall((63.0, 19.6), (63.0, 6.6), 20.6); F.cut(5.4, 3.8, 4.85, 11.6, 'round', 1.9, 0.05, floor=False); eaves(F, 20.6, None); church(F, 9.8, 1.5, 11.0, 16.6, 2, 'round', None, 0.45, tracery=False, case=0.26, step=1.0); F.done(ends='')
    for u, g in ((49.1, -1), (63.4, 1)): slope((u, 6.4), (u, 19.5), None, None, (56.25, 6.4), (56.25, 19.5), 20.65, None, 28.4, dim(AISLE, 1.02 if g > 0 else 0.98))
    apse(63.0, 14.2, 2.6, 5, 12.4, 14.8, (2,), 6.6, 0.7, (1.0, 8.0, 11.0), 0.6)


# ---------------------------------------------------------------- round the garden
def south():
    F = wall((7.5, 22.9), (48.9, 22.9), 16.6); s = lambda u: u - 7.5; foot(F, 1.0)
    for u, w, n in ((16.65, 1.95, 2), (21.6, 2.6, 3), (26.05, 2.6, 3), (31.65, 2.6, 3), (36.05, 2.6, 3), (41.5, 2.6, 3), (45.9, 2.6, 3)): church(F, s(u), w, 7.4, 13.75, n, 'point', 1.35 if n > 2 else 1.2, 0.5, case=0.28); F.casing(F.o[-1], 0.13, B, 0.1, 'brick')
    beside(F, *[(s(u), w) for u, w in ((16.65, 1.95), (21.6, 2.6), (26.05, 2.6), (31.65, 2.6), (36.05, 2.6), (41.5, 2.6), (45.9, 2.6))], e=0.4)
    for u in (18.8, 29.0, 39.0): ring_(F, s(u), 14.1, 0.0, 0.42, 0, TAU, 0.02, PLAST, 12); ring_(F, s(u), 14.1, 0.42, 0.52, 0, TAU, 0.05, BP, 12, 'brick')
    peaks(F, 15.15, 0.62); eaves(F, 16.6, None); F.done(ends=''); [F.pipe(s(u), 3.2, 16.5, PIPE) for u in (14.6, 23.85, 38.3, 48.2)]
    slope((7.5, 23.35), (49.4, 23.35), None, None, (7.5, VS), (49.4, VS), 16.7, None, 25.0, AISLE, 1.0)
    for y, r in ((8.3, 0.12), (8.7, 0.3), (9.0, 0.42), (9.25, 0.5)): t.box('stone', 34.05 - r, 34.05 + r, 22.9, 22.9 + r * 1.6, y, y + 0.32, SAND, 'n')
    statue(0, 34.05, 23.35, 9.55, 2.35, (0, 1), 0x8e8a80, 'stone', 420); t.box('stone', 33.65, 34.45, 22.9, 23.75, 12.15, 12.4, SAND, 'n'); t.lathe('stone', 34.05, 23.3, [(0.42, 12.4), (0.3, 12.8), (0.34, 12.9), (0.12, 13.9), (0.16, 14.0), (0.02, 14.6)], SAND, 6)


def arcade(F, s, g, w=3.3, col=PLAST):
    """A bay of the cloister: under a wide pointed arch three small ones on two pale columns, the walk's dark behind them, plaster in the head."""
    o = F.cut(s, w, g, g + 3.5, 'point', 2.0, 0.42); F.casing(o, 0.24, BP, 0.06, 'brick'); F.pane(o, o['s0'], o['s1'], g + 1.6, g + 3.5, 0.3, col, 'plaster'); F.pane(o, o['s0'], o['s1'], g, g + 1.65, 0.42, DARK, 'glass'); F.box('stone', s - w / 2 - 0.1, s + w / 2 + 0.1, 0, 0.12, g - 0.2, g, SAND, 'b'); e = w / 3
    for i in (-1, 0, 1): pat(F, s + i * e, e - 0.24, g + 1.3, g + 2.1, -0.28, DARK, rise=0.55); small(F); ring_(F, s + i * e, g + 1.5, e / 2 - 0.13, e / 2, 0, math.pi, -0.24, BP, 6, 'brick'); big(F)
    for i in (-1, 1): p = F.P(s + i * e / 2, -0.2, 0); f.lathe('stone', p[0], p[1], [(0.17, g), (0.1, g + 0.15), (0.095, g + 1.1), (0.19, g + 1.35), (0.19, g + 1.5)], 0xe4dccb, 6, cap=False)


def eye(F, s, w, y0, y1, tone):
    """A small round-headed light in a row of many: its glass, its arch of brick."""
    pat(F, s, w, y0, y1, 0.012, tone, head='round'); small(F); ring_(F, s, y1 - w / 2, w / 2, w / 2 + 0.09, 0, math.pi, 0.07, BP, 5, 'brick'); big(F)


def cloister():
    # the west range
    F, G, H = stack((11.9, 61.6), (13.6, 22.9), FOOT, 10.4, 14.2, 16.7); L = F.L; bay = 4.17; F.box('rubble', 0, L - 4.4, 0, 0.1, FOOT, 5.2, 0xc4b6a4, 'blr')
    for i in range(9):
        s = L - 2.6 - bay * i
        if i == 0: o = F.cut(s, 1.9, 3.1, 7.4, 'point', 1.3, 0.6); F.pane(o, o['s0'], o['s1'], 3.1, 7.4, 0.6, DARK, 'glass'); F.casing(o, 0.24, BP, 0.05, 'brick')
        else: arcade(F, s, 5.75)
        G.win(s, 1.7, 11.1, 13.8, (3, 3), 'seg' if i > 2 else 'round', 0.5 if i > 2 else 0.8, frame=0x6b5a50, fw=0.07, mull=0.08, depth=0.24, case=0.2, cc=BP, cp=0.05, sill=SAND, curtain=False)
        for j in range(5): eye(H, s + (j - 2) * 0.72, 0.5, 14.5, 15.7, 0x9fb0bd if j % 2 else 0x74828e)
        for Q, y0, y1 in ((G, 10.5, 14.2), (H, 14.3, 16.0)): Q.box('brick', s + bay / 2 - 0.13, s + bay / 2 + 0.13, 0, 0.13, y0, y1, BP, 'b')
    F.string(0, L, 10.35, BP, 0.22, 0.12, 'brick'); G.string(0, L, 14.15, BP, 0.16, 0.08, 'brick'); eaves(H, 16.7, None); F.pipe(L - 4.7, 3.0, 16.6, PIPE); [Q.done(ends='', cap=False) for Q in (F, G, H)]
    slope((12.35, 61.6), (14.05, 22.9), None, None, (4.9, 61.6), (5.6, 19.8), 16.8, None, 19.7, COP, 1.1); F = wall((5.6, 19.7), (4.9, 61.7), 19.8); F.string(0, F.L, 19.3, BP, 0.2, 0.1, 'brick'); F.done(ends='')
    # the east range: the same walk, a cream front of 1700 and more over it, and the great tiled roof
    F = wall((48.9, 22.9), (48.9, 67.6), 10.3); s_ = [2.9 + 4.3 * i for i in range(10)]; o = F.cut(1.6, 1.2, 3.1, 6.3, 'round', 0.6, 0.5); F.pane(o, o['s0'], o['s1'], 3.1, 6.3, 0.5, DARK, 'glass'); F.casing(o, 0.2, BP, 0.05, 'brick')
    for i in range(9): arcade(F, 5.2 + 4.3 * i, 5.2)
    F.done(ends='', cap=False); G = wall((48.9, 22.9), (48.9, 67.6), 16.7, 10.3, CREAM, 'plaster'); G.string(0, G.L, 10.2, 0xf6f1e6, 0.4, 0.14, 'plaster')
    for i in range(11): G.pilaster(4.3 * i - (0.45 if i else 0), 4.3 * i + 0.45, 10.6, 15.9, 0xf6f1e6, 0.08)
    for i in range(20):
        s = 1.1 + 2.15 * i + (0.0 if i % 2 else 0.12)
        if s < G.L - 0.8: G.win(s, 1.05, 11.1, 12.95, (2, 3), frame=0x5b5a50, depth=0.14, case=0.14, cc=0xf6f1e6, sill=0xe8e2d4); G.win(s, 1.05, 13.9, 15.1, (2, 2), frame=0x5b5a50, depth=0.14, case=0.14, cc=0xf6f1e6, sill=0xe8e2d4)
    G.cornice(0, G.L, 15.9, 0xf6f1e6, 0.75, 0.4); G.gutter(0, G.L, 16.75, PIPE, 0.5); G.done(ends='')
    tile = 0xd08254
    for g in (-1, 1): e = 48.45 if g < 0 else 66.9; t.face('pantiles', [(e, 20.0, 16.8), (e, 46.5, 16.8), (57.3, 46.5, 26.2), (57.3, 20.0, 26.2)], dim(tile, 1.0 if g < 0 else 0.95), (g, 0, 0.9)); slope((e, 47.2), (e, 67.9), None, None, (57.3, 47.2), (57.3, 67.9), 16.8, None, 23.1, dim(COP, 1.0 if g < 0 else 0.95), 1.2)
    t.bar('pantiles', (57.3, 20.0, 26.25), (57.3, 46.5, 26.25), 0.34, 0.2, dim(tile, 0.94), 'az')
    F = wall((48.6, 47.2), (66.8, 47.2), [(0, 17.0), (8.7, 27.0), (18.2, 17.0)], 14.0, 0xd8c8b6, 'plaster'); F.copings(tile, 0.14, 0.12, -0.7, 'plaster'); F.done(ends=''); F = wall((66.8, 46.5), (48.6, 46.5), [(0, 17.0), (9.5, 27.0), (18.2, 17.0)], 14.0, 0xd8c8b6, 'plaster'); F.done(ends='')
    F = wall((66.5, 67.6), (66.5, 19.6), 17.3, FOOT, 0xeadfc6, 'plaster'); F.plinth(0.9, 0xb5aca2)
    for i in range(15):
        s = 1.9 + 3.15 * i
        for y0, y1 in ((4.9, 7.0), (8.6, 10.6), (12.2, 14.2)): F.win(s, 1.15, y0, y1, (2, 3), frame=0xf1eee6, depth=0.16, case=0.15, cc=0xf6f1e6)
    F.cornice(0, F.L, 16.5, 0xf6f1e6, 0.8, 0.4); F.done(ends='')
    F = wall((48.9, 67.6), (66.5, 67.6), [(0, 16.7), (8.4, 23.1), (17.6, 17.3)], FOOT, 0xeadfc6, 'plaster'); F.done(ends=''); F = wall((66.5, 19.6), (63.0, 19.6), 17.3, FOOT, 0xeadfc6, 'plaster'); F.done(ends='')


def museum():
    """The south range of 1888 to 1891: red brick, the stepped portal between buttresses to Herder's square, round-headed windows, a row of small arches under the eaves, turrets."""
    u0, u1, v0, v1 = 4.9, 37.9, 61.6, 80.0; y = 19.2; win = dict(frame=0x6b5a50, fw=0.08, mull=0.08, depth=0.3, cc=BP, cp=0.06, sill=SAND, curtain=False)
    def row(F, s0, s1, n):                                                          # (F: the uppermost storey)
        w = (s1 - s0) / n
        for i in range(n):
            s = s0 + w * (i + 0.5)
            if i % 4 == 3: pat(F, s, w * 0.6, 15.2, 17.1, 0.012, dim(BP, 0.86), 'brick', 'round'); small(F); ring_(F, s, 17.1 - w * 0.3, w * 0.3, w * 0.3 + 0.1, 0, math.pi, 0.07, BP, 5, 'brick'); big(F)
            else: eye(F, s, w * 0.6, 15.2, 17.1, (0x6d7a86, 0x8796a3, 0xffd59a)[(i * 5) % 7 % 3]); small(F); F.quad('wood', [(s - 0.03, 0.03, 15.2), (s + 0.03, 0.03, 15.2), (s + 0.03, 0.03, 17.0), (s - 0.03, 0.03, 17.0)], 0x6b5a50, F.dirs()[0]); F.box('wood', s - w * 0.3, s + w * 0.3, 0.012, 0.04, 16.2, 16.27, 0x6b5a50, 'lr'); big(F)
            F.box('stone', s + w / 2 - 0.1, s + w / 2 + 0.1, 0, 0.14, 15.2, 16.6, BP, 'b')
        F.string(0, F.L, 14.85, BP, 0.24, 0.12, 'brick'); loops(F, 0.6, F.L - 0.6, 17.5, 18.4, 0.62, dim(BP, 1.06)); eaves(F, y, None)
    F, G, H = stack((u0, v0), (u0, v1), FOOT, 9.6, 14.85, y); foot(F, 0.9); row(H, 1.0, 17.4, 11); G.string(0, G.L, 9.6, BP, 0.3, 0.16, 'brick'); s = 5.6; g = ground(u0, v0 + s) + 0.45
    for x in (s, s + 5.0, s + 9.6): G.win(x, 2.0, 10.4, 14.3, (2, 3), 'round', 1.0, case=0.3, **win)
    G.win(1.6, 0.9, 11.0, 13.6, (1, 3), 'round', 0.45, case=0.18, **win)
    line = lambda h: [(s - h, g), *[(s + x, 6.0 + y_) for x, y_ in arc(2 * h, h * 1.02, 'round')], (s + h, g)]; F.cut(s, 4.2, g, 6.0 + 2.1 * 1.02, 'round', 2.1 * 1.02, 0.02); N = F.dirs()[0]; X = 0.55      # (the porch stands out X from the wall)
    for sg in (-1, 1): a, b = sorted((s + sg * 2.1, s + sg * 2.95)); F.box('brick', a, b, 0, X, FOOT, 8.9, B, 'bt'); F.box('brick', s + sg * 2.95 - 0.32, s + sg * 2.95 + 0.32, 0, X + 0.45, FOOT, 9.6, B, 'b'); F.box('stone', s + sg * 2.95 - 0.4, s + sg * 2.95 + 0.4, 0, X + 0.53, 9.6, 9.85, BP, ''); p = F.P(s + sg * 2.95, 0.5, 0); statue(2 + (sg > 0), *_uv(p), 9.85, 1.25, _dir(F), BP, 'brick', 230)
    A = line(2.1); [F.quad('brick', [(a[0], X, a[1]), (b[0], X, b[1]), (b[0], X, 8.9), (a[0], X, 8.9)], B, N) for a, b in zip(A[1:-1], A[2:-1])]; F.box('stone', s - 3.3, s + 3.3, 0, X + 0.14, 8.9, 9.2, BP, 'b'); reveal(F, 'brick', A, 0.0, X, BP)
    for j in range(4):
        h, o = 2.1 - 0.22 * j, X - 0.24 * j; ring(F, 'brick', line(h), line(h - 0.22), o - 0.24, dim(BP, 1.04 - 0.03 * j)); reveal(F, 'brick', line(h - 0.22), o - 0.48, o - 0.24, dim(BP, 0.97 - 0.03 * j))
    pat(F, s, 2.44, g, 6.0 + 1.22, X - 1.22, 0x3a2c2c, 'wood', 'round'); F.quad('stone', [(s - 2.1, X, g), (s + 2.1, X, g), (s + 2.1, X - 1.2, g), (s - 2.1, X - 1.2, g)], SAND, (0, 0, 1)); pat(F, s, 2.1, 6.1, 7.1, X - 1.19, 0x71828e, 'glass', 'round', 1.0); [F.box('wood', s + i * 0.6 - 0.24, s + i * 0.6 + 0.24, X - 1.22, X - 1.14, g + 0.2, 5.8, 0x6e4836, 'b') for i in (-1.5, -0.5, 0.5, 1.5)]
    for i in range(3): F.box('stone', s - 2.7 - i * 0.3, s + 2.7 + i * 0.3, 0, X + 0.5 + i * 0.32, FOOT, g - 0.15 * i, SAND, 'b')
    blind(F, 14.6, 3.0, 4.6, 7.9, 'point', 1.7, 0.25, dim(B, 0.92)); F.lantern(s + 4.1, 7.6); [Q.done(ends='', cap=False) for Q in (F, G, H)]
    F, G, H = stack((u0, v1), (u1, v1), FOOT, 9.6, 14.85, y); foot(F, 0.9); row(H, 1.0, F.L - 0.6, 20); G.string(0, G.L, 9.6, BP, 0.3, 0.16, 'brick')
    for i in range(6):
        for x in (-1.05, 1.05): s = 3.4 + 5.2 * i + x; G.win(s, 1.35, 10.5, 14.0, (2, 3), 'round', 0.67, case=0.22, **win); F.win(s, 1.35, 5.6, 8.4, (2, 3), 'seg', 0.3, case=0.18, **win)
    [Q.done(ends='', cap=False) for Q in (F, G, H)]; [F.pipe(s, 4.4, y - 0.1, PIPE) for s in (11.0, 21.4)]
    F = wall((u1, v1), (u1, v0), [(0, 19.2), (3.5, 25.0), (18.4, 16.7)]); F.done(ends=''); E, G = stack((u1, v0), (11.9, v0), FOOT, 10.4, 16.7); foot(E, 0.8)
    for i in range(6): arcade(E, 2.6 + 4.2 * i, 5.4); G.win(2.6 + 4.2 * i, 1.7, 11.1, 13.8, (3, 3), 'round', 0.8, case=0.2, **win)
    E.string(0, G.L, 10.35, BP, 0.22, 0.12, 'brick'); peaks(G, 15.1, 0.6); eaves(G, 16.7, None); E.done(ends='', cap=False); G.done(ends='')
    r = 76.4; slope((u0 + 0.2, v1 + 0.4), (u1, v1 + 0.4), None, None, (u0 + 4.5, r), (u1, r), y + 0.1, None, 25.0, dim(COP, 1.02), 1.1); slope((u0 + 0.2, v0 - 0.4), (u1, v0 - 0.4), None, None, (u0 + 4.5, r), (u1, r), 16.8, None, 25.0, dim(COP, 0.96), 1.1); t.face('concrete', [(u0 - 0.05, v0 - 0.4, y + 0.1), (u0 - 0.05, v1 + 0.4, y + 0.1), (u0 + 4.5, r, 25.0)], COP, (-1, 0, 0.8))
    for u, v in [(u0 + 0.6, v0 + 2.2 + 4.0 * i) for i in range(4)] + [(u0 + 5.5 + 5.6 * i, v1 - 0.9) for i in range(6)]:   # (the pointed hoods along its eaves)
        t.lathe('concrete', u, v, [(0.55, y - 0.2), (0.55, y + 1.0), (0.72, y + 1.05), (0.34, y + 2.0), (0.03, y + 3.4)], dim(COP, 0.92), 6)
    for u, v in ((u0, v1), (u0, v0)): octagon(u, v, 0.75, 14.6, 20.2); octagon(u, v, 0.2, 13.0, 14.6, BP, r1=0.75); octagon(u, v, 0.92, 20.2, 20.5, BP); t.lathe('concrete', u, v, [(0.95, 20.5), (0.4, 22.2), (0.03, 24.2)], COP, 8)
    # its low part in the garden
    F = wall((35.9, 57.2), (30.5, 57.2), 6.4); F.done(ends=''); F = wall((30.5, 57.2), (30.5, 61.6), 6.4); F.done(ends=''); F = wall((35.9, 61.6), (35.9, 57.2), 6.4); F.done(ends=''); t.box('concrete', 30.2, 36.2, 56.9, 61.6, 6.4, 6.6, COP, 'b')


def _uv(p):                                                                      # (a front's own point, in the church's frame again)
    x, z = p[0] - t.o[0], p[1] - t.o[1]; return x * t.c + z * t.s, -x * t.s + z * t.c


def _dir(F): return F.n[0] * t.c + F.n[1] * t.s, -F.n[0] * t.s + F.n[1] * t.c


def around():
    for (x, z), d in zip(((371.9, 332.6), (344.6, 319.6), (376.2, 305.8), (361.6, 303.1), (344.2, 322.0)), (10, 100, 11, 11, 100)): W_.bench(x, z, d)


for part in (tower, wings, nave, porch, north, choir, south, cloister, museum, around): n0 = len(k.f), len(f.f); part(); print(part.__name__, len(k.f) - n0[0], len(f.f) - n0[1], flush=True)


if __name__ == '__main__':
    W = lambda u, v: (t.P(u, v)[0] + S.o[0], t.P(u, v)[1] + S.o[1]); S.free(*W(14.6, -23.45), 10.8, 7.7, 2.55); S.wall(W(21.9, -21.6), W(16.4, -21.6), top=11.5); S.wall(W(12.8, -21.6), W(7.3, -21.6), top=11.5)       # (the city's model has a lean-to before the porch that is not there: a car goes up to the arches)
    for ring_uv in ([(-7.2, -22.6), (83.2, -22.6), (83.2, 23.4), (-7.2, 23.4)], [(4.2, 19), (67.3, 19), (67.3, 68.3), (48, 68.3), (48, 56), (38.4, 56), (38.4, 80.8), (4.2, 80.8)]):
        gone(S, M, [(t.P(*p)[0] + S.o[0], t.P(*p)[1] + S.o[1]) for p in ring_uv])       # (the map's own cathedral and cloister: a car goes on meeting their walls)
if __name__ == '__main__':
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 24, 0.7, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
    S.save(dict(main=k, fine=f))
