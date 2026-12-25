"""Old St Gertrude's church in Riga (Vecas svetas Gertrudes baznica, Ģertrudes iela): red brick with pale stone, 1869, its street tower with a green copper spire of 74 m, five
gables that go up in steps with a pinnacle on each, tall traceried windows, the terrace of field stones round its choir. Plan and heights are the city's own 3D model
(eaves 25.0, nave 34.3, transepts 31.1, choir's gable 39.5, tower's square 33.3, eight sides to 50.4), the fronts were read off street photographs.

    /tmp/bv/bin/python tools/riga/blender/gertrude.py
"""
import math

from riga import GOLD, M, Kit, Site, dim, granite_wall, mixed, steps
import parts
from shapes import flat
from brickwork import big, brickwork, ring_, small
from skykit import arcs

parts.hold(0.84)
O = (1398.0, -714.0)
S = Site('gertrude', O, 9.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 44.4, f); q = t.small()     # u from the choir (north-west) to the tower (south-east), v to the south-west
B, BP, ST, STD, ROOF, COP, DOOR = 0xb8643f, 0xc67a52, 0xd3c6b0, 0xbfb29c, 0x97a3ab, 0x8dbfa6, 0x6b4430
EAVE, FOOT, FL, STR, MID = 25.0, 8.0, 11.3, 16.4, 0.35
W_ = brickwork(S, t, B, BP, FOOT, EAVE); wall, church, eaves, copper, clock, octagon, cutout = (getattr(W_, n) for n in 'wall church eaves copper clock octagon cutout'.split())
w = lambda u, v: (t.P(u, v)[0] + O[0], t.P(u, v)[1] + O[1])


def finial(T, u, v, y, s=0.2, col=ST, part='stone', K=None):
    """The stone flower on a pinnacle: a knob, a cross of leaves, a tip."""
    K = K or T; K.box(part, u - s, u + s, v - s * 0.45, v + s * 0.45, y, y + s, col, ''); K.box(part, u - s * 0.45, u + s * 0.45, v - s, v + s, y, y + s, col, ''); K.box(part, u - s * 0.3, u + s * 0.3, v - s * 0.3, v + s * 0.3, y + s, y + s * 2.2, col, 'b')


def pinnacle(T, u, v, y0, y1, tip, r=0.26, col=ST, part='stone', fin=0.2):
    """A square pier with a cap and a steep spire of four sides, r half its width."""
    T.box(part, u - r, u + r, v - r, v + r, y0, y1, col, 'tb'); e = r + 0.08; T.box(part, u - e, u + e, v - e, v + e, y1, y1 + 0.14, dim(col, 0.95), ''); y = y1 + 0.14; g = 0.055
    for a, b in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
        T.face(part, [(u + a[0], v + a[1], y), (u + b[0], v + b[1], y), (u + b[0] / r * g, v + b[1] / r * g, tip), (u + a[0] / r * g, v + a[1] / r * g, tip)], col, (a[0] + b[0], a[1] + b[1], 0.3))
    if fin: finial(T, u, v, tip - 0.05, fin, col, part)


def slab_(T, w_, o, back, y0, y1, col=ST, e=0.08, part='stone'):
    """The sloping stone that ends a buttress's step: from o metres out at y0 back to `back` at y1, w_ wide."""
    T.face(part, [(-w_ / 2 - e, o + e, y0), (w_ / 2 + e, o + e, y0), (w_ / 2 + e, back, y1), (-w_ / 2 - e, back, y1)], col, (0, y1 - y0, o - back + 0.1)); T.face(part, [(-w_ / 2 - e, o + e, y0 - 0.12), (w_ / 2 + e, o + e, y0 - 0.12), (w_ / 2 + e, o + e, y0), (-w_ / 2 - e, o + e, y0)], dim(col, 0.92), (0, 1, 0))
    for x in (-1, 1): T.face('brick', [(x * w_ / 2, o, y0), (x * w_ / 2, back, y0), (x * w_ / 2, back, y1)], B, (x, 0, 0))


def stay(u, v, way, ledges, w_=1.0, tip=None, r=0.27, base=FOOT, at=None):
    """A buttress that stands out at (u, v) towards `way` degrees: ledges [(metres out, its top)...] from the lowest up; a pinnacle on it up to `tip`."""
    T = t.turn((u, v), way - 90); y = base
    for i, (o, top) in enumerate(ledges):
        back = ledges[i + 1][0] if i + 1 < len(ledges) else 0.0; h = min(1.0, (o - back) * 1.1); T.box('brick', -w_ / 2, w_ / 2, -0.4, o, y, top - h, B, 'bt'); slab_(T, w_, o, back, top - h, top); y = top - h if back == 0 else top - h
    T.box('stone', -w_ / 2 - 0.07, w_ / 2 + 0.07, 0, ledges[0][0] + 0.07, base, 12.0, 0xcabda9, 'b')
    if tip: p = at if at is not None else ledges[-1][0] * 0.4; top = ledges[-1][1]; pinnacle(T, 0, p, top - 1.0, top + (tip - top) * 0.42, tip, r)


def panel(F, s, w_, y0, y1, o=0.0):
    """A blind window of pale stone in a gable: its frame, a pointed head, a dark slit."""
    h, p = w_ / 2, 0.55 * w_; N = F.dirs()[0]; F.quad('stone', [(s - h, o + 0.03, y0), (s + h, o + 0.03, y0), (s + h, o + 0.03, y1 - p), (s, o + 0.03, y1), (s - h, o + 0.03, y1 - p)][:4], STD, N); F.quad('stone', [(s - h, o + 0.03, y0), (s, o + 0.03, y1), (s - h, o + 0.03, y1 - p)], STD, N)
    F.box('glass', s - w_ * 0.13, s + w_ * 0.13, o, o + 0.05, y0 + (y1 - y0) * 0.16, y0 + (y1 - y0) * 0.56, 0x43424c, 'b')
    small(F)
    for a, b in ((-1, 0), (1, 0)): F.box('stone', s + a * h - 0.05, s + a * h + 0.05, o, o + 0.1, y0, y1 - p, ST, 'b')
    for g in (-1, 1): F.quad('stone', [(s + g * (h + 0.05), o + 0.1, y1 - p), (s + g * (h - 0.07), o + 0.1, y1 - p), (s, o + 0.1, y1 - 0.12), (s, o + 0.1, y1 + 0.06)], ST, N)
    ring_(F, s, y1 - p * 1.15, w_ * 0.17, w_ * 0.27, 0, 2 * math.pi, o + 0.07, ST, 8, 'stone'); big(F)


def gable(F, s0, half, levels, apex, back=0.95, y=EAVE, only=None, tips=2.6):
    """A gable in steps over a front, its middle at s0: levels [(from the middle out, its top)...] from the outermost in, the last under the pointed middle one; pinnacles at each step."""
    def rear(a, b, top): F.quad('brick', [(a, -back, y), (b, -back, y), (b, -back, top), (a, -back, top)], B, (-F.n[0], -F.n[1], 0))
    def rows():
        E = [half] + [h for h, _ in levels[1:]] + [0.0]
        for i, (h, top) in enumerate(levels): yield i, E[i], E[i + 1], top
    for i, a, b, top in rows():
        for g in (-1, 1):
            if only and g not in only: continue
            s_, e_ = sorted((s0 + g * a, s0 + g * b))
            if i < len(levels) - 1 or apex is None:
                F.box('brick', s_, e_, -back, 0, y, top, B, 'b'); rear(s_, e_, top); F.box('stone', s_ - 0.05, e_ + 0.05, -back - 0.1, 0.12, top, top + 0.2, ST, ''); m = (s_ + e_) / 2 - g * 0.16; panel(F, m, min(1.0, (e_ - s_) * 0.62), max(y + 0.3, top - 2.6), top - 0.25)
    for i, a, b, top in rows():
        for g in (-1, 1):
            if only and g not in only: continue
            T = S_at(F, s0 + g * (a - 0.24), -back / 2 + 0.2); r = 0.29 if i == 0 else 0.23; pinnacle(T, 0, 0, top - 2.2, top + 0.75, top + tips * (1.2 if i == 0 else 1.0), r, fin=0.21)
    if apex is not None:
        h, top = levels[-1]; p = top + 0.1; N = F.dirs()[0]
        F.box('brick', s0 - h, s0 + h, -back, 0, y, top, B, 'bt'); rear(s0 - h, s0 + h, top)
        for o, nn in ((0.0, N), (-back, (-N[0], -N[1], 0))): F.quad('brick', [(s0 - h, o, top), (s0 + h, o, top), (s0, o, apex)], B, nn)
        for g in (-1, 1): F.quad('stone', [(s0 + g * (h + 0.16), 0.14, top - 0.1), (s0 + g * (h + 0.16), -back - 0.1, top - 0.1), (s0, -back - 0.1, apex + 0.22), (s0, 0.14, apex + 0.22)], ST, (F.d[0] * g * 2, F.d[1] * g * 2, 0.9)); F.quad('stone', [(s0 + g * (h + 0.16), 0.14, top - 0.1), (s0, 0.14, apex + 0.22), (s0, 0.14, apex - 0.2), (s0 + g * (h - 0.06), 0.14, top - 0.1)], ST, N)
        for x in (-1, 1): panel(F, s0 + x * h * 0.44, h * 0.66, y + 0.6, top - 0.1)
        F.box('glass', s0 - 0.13, s0 + 0.13, 0, 0.04, top - 0.1, top + 1.3, 0x43424c, 'b'); finial(S_at(F, s0, -back / 2), 0, 0, apex + 0.05, 0.3)


def S_at(F, s, o):
    """A small frame of its own on a front at s metres along it and o out."""
    p = F.P(s, o, 0); a = math.degrees(math.atan2(F.d[1], F.d[0])); return type(t)(t.k, (p[0], p[1]), math.radians(a), t.fine)


def portal(F, s, h, y0, sp, rise, W, out, g0, g1, pin):
    """A doorway in a gabled front of stone that stands `out` before the wall: h half its door's width, sp where its arch springs; the gable from g0 to g1, W half its width; pinnacles to `pin`."""
    N = F.dirs()[0]; D = [(0.62, out), (0.4, out - 0.1), (0.36, out * 0.6), (0.16, out * 0.52), (0.12, out * 0.22), (0.0, 0.1)]; A = [arcs(h, rise, d) for d, _ in D]; n = len(A[0]); top = lambda x: g1 - (g1 - g0) * abs(x) / W
    for (P, o0), (Q, o1), c in zip(zip(A, [o for _, o in D]), zip(A[1:], [o for _, o in D[1:]]), (ST, dim(ST, 0.9), ST, dim(ST, 0.86), ST)):
        for i in range(n - 1):
            a, b, c1, d1 = P[i], P[i + 1], Q[i + 1], Q[i]; m = (-(a[0] + b[0]) / 2, 1.2 - (a[1] + b[1]) / 2 * 0.9); F.quad('stone', [(s + a[0], o0, sp + a[1]), (s + b[0], o0, sp + b[1]), (s + c1[0], o1, sp + c1[1]), (s + d1[0], o1, sp + d1[1])], c, (N[0] + F.d[0] * m[0] * 0.6, N[1] + F.d[1] * m[0] * 0.6, -0.35 if abs(a[0]) < h * 0.8 else 0))
        for g in (-1, 1): F.quad('stone', [(s + g * abs(P[0][0]), o0, y0), (s + g * abs(Q[0][0]), o1, y0), (s + g * abs(Q[0][0]), o1, sp), (s + g * abs(P[0][0]), o0, sp)], c, (N[0] - F.d[0] * g * 0.6, N[1] - F.d[1] * g * 0.6, 0))
    P = A[0]; x0 = abs(P[0][0])
    for i in range(n - 1): a, b = P[i], P[i + 1]; F.quad('stone', [(s + a[0], out, sp + a[1]), (s + b[0], out, sp + b[1]), (s + b[0], out, top(b[0])), (s + a[0], out, top(a[0]))], ST, N)
    for g in (-1, 1):
        F.quad('stone', [(s + g * x0, out, y0), (s + g * W, out, y0), (s + g * W, out, top(W)), (s + g * x0, out, top(x0))], ST, N); F.quad('stone', [(s + g * W, out, y0), (s + g * W, 0, y0), (s + g * W, 0, g0), (s + g * W, out, g0)], dim(ST, 0.95), (F.d[0] * g, F.d[1] * g, 0))
        F.quad('stone', [(s + g * (W + 0.1), out + 0.14, g0 - 0.1), (s + g * (W + 0.1), 0, g0 - 0.1), (s, 0, g1 + 0.2), (s, out + 0.14, g1 + 0.2)], mixed(ST, 0xffffff, 0.15), (F.d[0] * g * 2, F.d[1] * g * 2, 1)); F.quad('stone', [(s + g * (W + 0.1), out + 0.14, g0 - 0.1), (s, out + 0.14, g1 + 0.2), (s, out + 0.14, g1 - 0.25), (s + g * (W - 0.2), out + 0.14, g0 - 0.1)], ST, N)
        pinnacle(S_at(F, s + g * (W + 0.12), out * 0.62), 0, 0, y0, g0 + 0.3, pin, 0.27, fin=0.17)
    finial(S_at(F, s, out * 0.6), 0, 0, g1 + 0.1, 0.28)
    d = arcs(h, rise, 0.02)
    for i in range(n - 1): F.quad('glass', [(s + d[i][0], 0.1, sp), (s + d[i + 1][0], 0.1, sp), (s + d[i + 1][0], 0.1, sp + d[i + 1][1]), (s + d[i][0], 0.1, sp + d[i][1])], 0x56657a, N)
    F.box('wood', s - h, s + h, 0, 0.14, y0, sp, DOOR, 'b'); F.box('stone', s - h, s + h, 0, 0.2, sp, sp + 0.14, ST, 'lr')
    small(F); F.box('wood', s - 0.04, s + 0.04, 0.14, 0.18, y0, sp, dim(DOOR, 0.8), 'b')
    for g in (-1, 1):
        for y, e in ((y0 + 0.2, 0.9), (y0 + 1.25, sp - y0 - 1.45)): F.box('wood', s + g * h * 0.5 - h * 0.34, s + g * h * 0.5 + h * 0.34, 0.14, 0.17, y, y + e, dim(DOOR, 1.15), 'b')
        F.box('paint', s + g * 0.14 - 0.02, s + g * 0.14 + 0.02, 0.18, 0.26, y0 + 1.0, y0 + 1.3, GOLD, 'b')
    for x in (-0.33, 0.33): F.box('stone', s + x * h - 0.04, s + x * h + 0.04, 0.1, 0.17, sp + 0.14, sp + rise * 0.78, ST, 'b')
    ring_(F, s, sp + rise * 0.55, h * 0.24, h * 0.34, 0, 2 * math.pi, 0.17, ST, 10, 'stone'); ring_(F, s, g1 - (g1 - sp) * 0.34, W * 0.13, W * 0.2, 0, 2 * math.pi, out + 0.05, STD, 10, 'stone'); big(F)


def pair(F, s, y0=12.9, y1=14.7, w_=1.4):
    """The low window under each tall one: two lights in a stone frame."""
    o = F.cut(s, w_, y0, y1, None, 0, 0.34); F.glaze(o, 0.34, 0x66788a, False, False); F.box('stone', s - 0.09, s + 0.09, -0.34, -0.06, y0, y1, ST, 'tb'); F.casing(o, 0.2, ST, 0.05, 'stone', bottom=True)


def base(F, s0=0.0, s1=None, strings=((STR, 0.24, 0.16),), gaps=()):
    """The foot of pale stone and the string over the low windows, left out where a door is."""
    s1 = F.L if s1 is None else s1; X = [s0] + [x for g in gaps for x in g] + [s1]
    for a, b in zip(X[::2], X[1::2]):
        F.box('stone', a, b, 0, 0.1, FOOT, 11.75, 0xcabda9, 'b'); F.quad('stone', [(a, 0.1, 11.75), (b, 0.1, 11.75), (b, 0, 11.95), (a, 0, 11.95)], ST, (F.n[0], F.n[1], 1))
        for y, h, p in strings: F.string(a, b, y, ST, h, p, 'stone')


TALL = dict(lights=3, case=0.3, cc=ST, cpart='stone', sill=ST, step=0.95)


# ---------------------------------------------------------------- the nave's flanks, the choir's shoulders
def flanks():
    for v, way in ((11.1, 1), (-10.4, -1)):
        def run(u0, u1, wins, stays):
            a, b = (u0, u1) if way > 0 else (u1, u0); F = wall((a, v), (b, v)); s = lambda u: (u - a) * way; base(F)
            for u in wins: church(F, s(u), 1.9, STR + 0.35, 23.7, **TALL); (pair(F, s(u)) if not (way > 0 and -12 < u < -7) else None)
            eaves(F, EAVE, None); F.done(ends=''); [stay(u, v, 90 * way, [(1.25, STR + 0.2), (1.0, 21.0), (0.7, 25.2)], 1.0, 28.6, 0.25, at=0.35) for u in stays]
        run(3.5, 19.1, (5.85, 10.6, 15.7), (8.1, 13.1)); run(-17.5, -7.0, (-14.2, -9.1), (-11.35,))
    for u, v, way in ((-17.4, 11.0, 135), (-17.4, -10.3, 225), (19.0, 11.0, 45), (19.0, -10.3, 315)): stay(u, v, way, [(1.7, STR + 0.2), (1.35, 21.0), (0.95, 25.4)], 1.0, 31.2, 0.3, at=0.4)


def transepts():
    for v, way in ((16.45, 1), (-15.85, -1)):
        a, b = (-7.0, 3.5) if way > 0 else (3.5, -7.0); F = wall((a, v), (b, v)); s0 = F.L / 2; base(F, gaps=[(s0 - 2.2, s0 + 2.2)])
        church(F, s0, 2.3, 17.9, 23.9, 4, case=0.36, cc=ST, cpart='stone', sill=ST, step=1.0); portal(F, s0, 0.95, FL, 13.6, 1.35, 1.95, 0.85, 14.0, 17.5, 18.0)
        F.done(ends=''); gable(F, s0, F.L / 2, [(5.25, 27.7), (3.3, 29.3), (1.85, 31.1)], 34.3)
        for u0, u1, g in ((-7.0, -7.0, -1), (3.5, 3.5, 1)):
            vi = 11.1 if way > 0 else -10.4; p, r = ((u0, v), (u0, vi)); p, r = (r, p) if (g < 0) == (way > 0) else (p, r); G = wall(p, r); base(G); eaves(G, EAVE, None); G.done(ends='')
            stay(u0 + (0.1 if g < 0 else -0.1), v - 0.1 * way, (135 if g < 0 else 45) * way, [(1.6, STR + 0.2), (1.25, 21.0), (0.9, 25.4)], 1.0, 31.0, 0.29, at=0.4)


# ---------------------------------------------------------------- the choir, its great gable, the roofs
A = [(-17.5, -5.15), (-21.5, -5.15), (-25.15, -1.45), (-25.15, 2.15), (-21.5, 5.85), (-17.5, 5.85)]


def choir():
    for i, (a, b) in enumerate(zip(A, A[1:])):
        F = wall(a, b); base(F); m = F.L / 2
        if i in (1, 2, 3): church(F, m, 2.3 if i != 2 else 1.9, STR + 0.35, 23.9, 3, case=0.34, cc=ST, cpart='stone', sill=ST, step=0.95); pair(F, m)
        else: church(F, m, 1.3, STR + 0.35, 23.0, 2, case=0.28, cc=ST, cpart='stone', sill=ST, step=0.95)
        eaves(F, EAVE, None); F.done(ends='')
    for (u, v), way in zip(A[1:5], (247.5, 202.5, 157.5, 112.5)): stay(u, v, way, [(1.75, STR + 0.2), (1.35, 21.4), (0.9, 25.3)], 0.95, 29.4, 0.27, at=0.35)
    for a, b in (((-17.5, -10.4), (-17.5, -5.15)), ((-17.5, 5.85), (-17.5, 11.1))): F = wall(a, b); base(F); F.done(ends='')
    F = wall((-17.5, -10.4), (-17.5, 11.1), top=25.05, y0=25.0); gable(F, 10.75, 10.75, [(10.75, 27.8), (8.55, 29.3), (6.6, 31.9), (4.5, 33.5), (2.5, 35.2)], 39.3, tips=2.5); F.done(ends='')
    top = (-19.6, MID, 29.5); r = (-17.5, MID, 29.5); e = 0.4; m = lambda p: (p[0] + (p[0] + 19.6) * 0.07 if p[0] < -18 else p[0], p[1] + (p[1] - MID) * 0.07)
    for i, (a, b) in enumerate(zip(A, A[1:])):
        a, b = m(a), m(b); P = [(*a, EAVE), (*b, EAVE), top] + ([r] if i in (0, 4) else []); P = P if i != 4 else [(*a, EAVE), (*b, EAVE), r, top]
        t.face('concrete', P, dim(ROOF, 0.96 + 0.02 * i), ((a[0] + b[0]) / 2 - top[0], (a[1] + b[1]) / 2 - MID, 6))


def roofs():
    RI, TR, u0, u1 = 34.3, 31.15, -17.0, 18.6; y = EAVE + 0.1; vi = lambda h, g: MID + g * (RI - h) * 11.15 / (RI - y)                      # (where the nave's slope is h high)
    for g in (-1, 1):
        e, n = MID + g * 11.15, (0, g * 9, 11); a, b, c = -7.4, 3.9, -1.75; W = vi(y, g); K = vi(TR, g); end = 16.0 if g > 0 else -15.4
        t.face('concrete', [(u0, e, y), (a, e, y), (c, K, TR), (u0, K, TR)], ROOF, n); t.face('concrete', [(b, e, y), (u1, e, y), (u1, K, TR), (c, K, TR)], ROOF, n); t.face('concrete', [(u0, K, TR), (u1, K, TR), (u1, MID, RI), (u0, MID, RI)], ROOF, n)
        for x, s in ((a, -1), (b, 1)): t.face('concrete', [(x, e, y), (x, end, y), (c, end, TR), (c, K, TR)], dim(ROOF, 0.97), (s * 6, 0, 5.6))
        for i in range(1, 24): u = u0 + (u1 - u0) * i / 24; lo = e if not a - 0.2 < u < b + 0.2 else vi(y + (TR - y) * (1 - abs(u - c) / (5.65)), g); q.bar('metal', (u, lo, RI - abs(lo - MID) * (RI - y) / 11.15 + 0.03), (u, MID, RI + 0.03), 0.05, 0.05, dim(ROOF, 1.08))
    t.box('concrete', u0, u1, MID - 0.14, MID + 0.14, RI - 0.1, RI + 0.1, dim(ROOF, 1.05), 'b')
    F = wall((18.5, 11.1), (18.5, -10.4), top=25.05, y0=25.0); F.done(ends='')


# ---------------------------------------------------------------- the tower and what stands beside it
U0, U1, V0, V1, SQ = 19.6, 27.4, -3.5, 4.2, 33.3


def arcade(F, y=32.2):
    """The small arches of stone under the tower's gallery."""
    n = round(F.L / 0.72); w_ = F.L / n; F.box('stone', 0, F.L, 0, 0.2, y + 0.75, SQ, ST, 'b'); F.string(0, F.L, SQ - 0.22, ST, 0.24, 0.32, 'stone'); small(F)
    for i in range(n): F.box('stone', w_ * i - 0.07, w_ * i + 0.07, 0, 0.18, y, y + 0.75, ST, 't'); F.quad('stone', [(w_ * i + 0.07, 0.12, y + 0.75), (w_ * (i + 0.5), 0.12, y + 0.42), (w_ * (i + 1) - 0.07, 0.12, y + 0.75)], STD, F.dirs()[0])
    big(F)


def tower():
    C = ((U0 + U1) / 2, (V0 + V1) / 2); m = (V1 - V0) / 2
    F = wall((U1, V1), (U1, V0), top=SQ); s = F.L / 2; base(F, strings=((15.2, 0.26, 0.16),), gaps=[(s - 2.5, s + 2.5)])
    church(F, s, 2.0, 19.9, 26.4, 3, case=0.4, cc=ST, cpart='stone', sill=ST, step=0.95); portal(F, s, 1.12, 11.2, 14.1, 1.75, 2.3, 1.05, 14.6, 19.6, 19.9)
    for x, w_ in ((-1.75, 0.34), (0, 0.6), (1.75, 0.34)): church(F, s + x, w_, 29.2, 31.5 if x == 0 else 30.7, 1, case=0.14 if x else 0.26, cc=ST, cpart='stone', sill=None, tracery=False, depth=0.3)
    F.string(0, F.L, 28.1, ST, 0.26, 0.2, 'stone'); arcade(F); F.done(ends='')
    for a, b, near in (((U0, V1), (U1, V1), 1), ((U1, V0), (U0, V0), 0)):
        F = wall(a, b, top=SQ); s = 4.9 if near else F.L - 4.9; base(F, strings=((15.2, 0.26, 0.16),)); church(F, s, 1.3, 16.6, 20.0, 2, case=0.28, cc=ST, cpart='stone', sill=ST); church(F, s, 0.7, 23.0, 25.4, 1, case=0.2, cc=ST, cpart='stone', sill=None, tracery=False)
        for x in (F.L / 2 - 1.75, F.L / 2, F.L / 2 + 1.75): church(F, x, 0.4, 29.2, 31.0, 1, case=0.16, cc=ST, cpart='stone', sill=None, tracery=False, depth=0.3)
        F.string(0, F.L, 28.1, ST, 0.26, 0.2, 'stone'); arcade(F); F.done(ends='')
    F = wall((U0, V0), (U0, V1), top=SQ, y0=28.0); arcade(F); F.done(ends=''); flat(t, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], SQ, STD, 'stone')
    for u, v, way in ((U1 - 0.1, V1 - 0.1, 45), (U1 - 0.1, V0 + 0.1, 315)): stay(u, v, way, [(2.3, 15.4), (1.9, 18.6), (1.45, 25.0), (0.85, 32.4)], 1.5, 38.6, 0.36, base=9.5, at=0.1)
    for v, way in ((V0 + 0.1, 225), (V1 - 0.1, 135)): pinnacle(t.turn((U0 + 0.1, v), way - 90), 0, 0.1, SQ - 1.5, 35.2, 38.6, 0.36)
    # the stair's turret in the corner to the south-west, a lower one across
    octagon(20.9, 6.0, 1.95, FOOT, 26.6, faces=(7, 0, 1, 2, 3)); octagon(20.9, 6.0, 2.1, 26.6, 26.95, ST, 'stone'); octagon(20.9, 6.0, 2.1, 26.95, 28.6, ROOF, 'concrete', r1=0.12); octagon(20.9, 6.0, 2.06, 15.2, 15.46, ST, 'stone', faces=(7, 0, 1, 2, 3)); octagon(20.9, 6.0, 2.06, FOOT, 11.9, 0xcabda9, 'stone', faces=(7, 0, 1, 2, 3))
    for y in (12.9, 17.6, 21.6): T = t.turn((20.9 + 1.83 * math.cos(math.radians(45)), 6.0 + 1.83 * math.sin(math.radians(45))), -45); T.box('stone', -0.32, 0.32, -0.05, 0.06, y - 0.15, y + 1.45, ST, 'b'); T.box('glass', -0.17, 0.17, 0, 0.08, y, y + 1.25, 0x4d5a68, 'b')
    F = wall((22.6, V0), (22.6, -5.4), top=22.0); base(F, strings=((15.2, 0.26, 0.16),)); church(F, 0.95, 0.8, 16.6, 19.4, 1, case=0.2, cc=ST, cpart='stone', sill=ST, tracery=False); F.done(ends=''); t.face('brick', [(19.1, -5.4, FOOT), (22.6, -5.4, FOOT), (22.6, -5.4, 22.0), (19.1, -5.4, 22.0)], B, (0, -1, 0)); t.face('concrete', [(22.75, -5.6, 21.9), (19.1, -5.6, 21.9), (19.1, V0, 24.0), (22.75, V0, 24.0)], ROOF, (0, -1, 1.2))
    t.face('brick', [(22.6, -5.4, 21.9), (22.6, V0, 21.9), (22.6, V0, 24.0)], B, (1, 0, 0))
    # the front's own gable, each side of the tower
    for a, b in (((19.1, 11.1), (19.1, V1)), ((19.1, V0), (19.1, -10.4))): F = wall(a, b); base(F, strings=((15.2, 0.26, 0.16),)); F.done(ends='')
    F = wall((19.1, 11.1), (19.1, -10.4), top=25.05, y0=25.0); gable(F, 10.75, 10.75, [(10.75, 27.8), (8.55, 29.4), (6.6, 32.0), (4.4, 32.6)], None, tips=2.4); F.done(ends='')
    belfry(C)


def belfry(C):
    cu, cv = C; R = 4.0; dial = brickwork(S, t.turn(C, 0), B, BP, FOOT, EAVE).clock; P = lambda a, r: (cu + r * math.cos(math.radians(a)), cv + r * math.sin(math.radians(a)))
    for i in range(8):
        a = 45 * i; F = wall(P(a + 22.5, R), P(a - 22.5, R), top=50.4, y0=SQ - 0.1); s = F.L / 2
        church(F, s, 1.5, 36.4, 40.3, 2, case=0.24, cc=ST, cpart='stone', sill=ST, step=1.0, tone=0x4c5766); church(F, s, 1.7, 41.6, 48.9, 2, case=0.28, cc=ST, cpart='stone', sill=ST, step=1.15, tone=0x4c5766)
        F.string(0, F.L, 35.7, ST, 0.2, 0.16, 'stone'); F.string(0, F.L, 40.9, ST, 0.2, 0.16, 'stone'); F.done(ends='')
        N = F.dirs()[0]; F.quad('stone', [(s - 1.25, 0.12, 48.4), (s - 0.98, 0.12, 48.4), (s, 0.12, 51.2), (s, 0.12, 51.9)], ST, N); F.quad('stone', [(s + 1.25, 0.12, 48.4), (s + 0.98, 0.12, 48.4), (s, 0.12, 51.2), (s, 0.12, 51.9)], ST, N); F.quad('brick', [(s - 0.7, 0.0, 50.4), (s + 0.7, 0.0, 50.4), (s, 0.0, 51.6)], BP, N); F.string(0, F.L, 50.1, ST, 0.3, 0.24, 'stone'); finial(S_at(F, s, 0.05), 0, 0, 51.8, 0.2)
        T = t.turn(P(a + 22.5, R - 0.1), a + 22.5 - 90)
        T.box('stone', -0.27, 0.27, -0.2, 0.66, SQ, 40.6, ST, 'bt'); slab_(T, 0.54, 0.66, 0.42, 40.6, 41.1); T.box('stone', -0.25, 0.25, -0.2, 0.42, 40.6, 47.6, B, 'bt'); slab_(T, 0.5, 0.42, 0.2, 47.6, 48.0); pinnacle(T, 0, 0.55, 40.6, 42.0, 44.2, 0.17, fin=0.13); pinnacle(T, 0, 0.12, 47.6, 50.8, 53.6, 0.24, fin=0.17)
        if i % 2 == 0: F.box('stone', s - 1.12, s + 1.12, 0, 0.16, SQ + 0.02, 35.85, ST, 'b'); dial(a, R * math.cos(math.pi / 8) - 0.05, 34.62, 1.0, 0.0, ST, 0x3a3f4a)
    T = t.turn(C, 0); cop = lambda L, **o: spire(T, L, **o)
    cop([(3.95, 50.4), (3.5, 51.0), (2.75, 55.3), (2.5, 57.3)]); cop([(2.7, 57.3), (2.7, 57.9), (2.2, 58.05)], seams=0); cop([(2.05, 58.05), (1.25, 63.6), (0.42, 69.2)])
    for i in range(8):
        a = 45 * i; L = T.turn((2.55 * math.cos(math.radians(a)), 2.55 * math.sin(math.radians(a))), a - 90); y, h, o = (55.3, 0.42, 0.25) if i % 2 == 0 else (52.0, 0.36, 0.85)
        L.box('concrete', -h, h, -0.8, o, y, y + 1.25, COP, 'bt'); L.box('glass', -h * 0.6, h * 0.6, o, o + 0.02, y + 0.15, y + 1.1, 0x34464a, 'b')
        for g in (-1, 1): L.face('concrete', [(g * (h + 0.1), o + 0.12, y + 1.2), (g * (h + 0.1), -1.0, y + 1.2), (0, -1.0, y + 2.4), (0, o + 0.12, y + 2.4)], dim(COP, 1.06), (g, 0, 0.5))
        L.face('concrete', [(-h, o, y + 1.25), (h, o, y + 1.25), (0, o, y + 2.3)], COP, (0, 1, 0))
    T.lathe('concrete', 0, 0, [(0.44, 69.1), (0.72, 69.4), (0.34, 69.8), (0.3, 70.3), (1.0, 70.8), (0.95, 71.2), (0.3, 71.4), (0.13, 72.4)], dim(COP, 0.95), 8); T.box('concrete', -0.09, 0.09, -0.09, 0.09, 72.2, 74.2, dim(COP, 0.8), 'b'); T.box('concrete', -0.09, 0.09, -0.62, 0.62, 73.1, 73.3, dim(COP, 0.8), '')


def spire(T, L, seams=1):
    """A storey of the copper spire: eight flat sides, a rib on each edge."""
    V = [math.radians(22.5 + 45 * i) for i in range(9)]
    for i in range(8):
        a, b = V[i], V[i + 1]; m = (a + b) / 2; first = len(T.k.f)
        for (r0, y0), (r1, y1) in zip(L, L[1:]): T.face('concrete', [(r0 * math.cos(a), r0 * math.sin(a), y0), (r0 * math.cos(b), r0 * math.sin(b), y0), (r1 * math.cos(b), r1 * math.sin(b), y1), (r1 * math.cos(a), r1 * math.sin(a), y1)], dim(COP, 0.95 + 0.07 * (i % 2)), (math.cos(m), math.sin(m), (r0 - r1) / (y1 - y0)))
        for g in T.k.f[first:]: g.lift = 0.3                                     # (or its corners stand in the dark of the ribs)
        if seams:
            for (r0, y0), (r1, y1) in zip(L, L[1:]): T.bar('concrete', (r0 * math.cos(a), r0 * math.sin(a), y0), (r1 * math.cos(a), r1 * math.sin(a), y1), 0.13, 0.13, dim(COP, 1.1))


# ---------------------------------------------------------------- the terrace, the steps to the side door, the small porch
def ground():
    P = lambda L: [w(*p) for p in L]; c = 0xab9d94
    L = [(-9.9, -13.25), (-17.86, -13.2), (-28.2, -3.05), (-28.15, 3.9), (-18.45, 13.45), (-16.7, 11.6)]; granite_wall(S, k, P(L), FL + 0.35, c, part='rubble', t=0.45, coping=0.2, over=0.05, inner=FL, cc=0xc2b5a8)
    t.face('slabs', [(*p, FL) for p in ((-10, -13.2), (-10, -10), (-17.8, -10), (-17.8, -13.2))], 0xb7aaa0, (0, 0, 1)); flat(t, [L[1], L[2], L[3], L[4], (-16.6, 11.3), (-16.6, -11)], FL, 0xb7aaa0, 'slabs')
    L = [(3.75, -18.65), (-9.8, -18.65), (-9.85, -13.25)]; granite_wall(S, k, P(L), FL + 0.35, c, part='rubble', t=0.45, coping=0.2, over=0.05, inner=FL, cc=0xc2b5a8); t.face('slabs', [(*p, FL) for p in ((3.75, -18.6), (-9.8, -18.6), (-9.8, -13.2), (3.75, -13.2))], 0xb7aaa0, (0, 0, 1)); steps(S, k, w(3.75, -16.2), w(3.75, -18.4), 2.2, float(M.ground(*w(6, -17.4))), FL, 0xbdb0a4, drive=False)
    # to the south-west door: a landing on a wall of field stones, the way up along the wall
    a, b, v0, v1 = -4.0, 0.6, 16.4, 19.2; g = float(M.ground(*w(-7.4, 18))); granite_wall(S, k, P([(a, v1), (b, v1), (b, v0 + 0.1)]), FL + 0.75, c, part='rubble', t=0.45, coping=0.2, over=0.05, inner=FL, cc=0xc2b5a8)
    t.face('slabs', [(*p, FL) for p in ((a, v0), (b, v0), (b, v1), (a, v1))], 0xb7aaa0, (0, 0, 1)); S.slab(P([(a, v0), (b, v0), (b, v1), (a, v1)]), FL); steps(S, k, w(a, v0 + 0.75), w(a, v1 - 0.1), 2.7, g, FL, 0xbdb0a4, crest=0.4)
    for u in (a - 0.2, a - 1.4, a - 2.6): y = FL - (a - u) / 2.7 * (FL - g); q.bar('paint', (u, v1 - 0.12, y - 0.05), (u, v1 - 0.12, y + 0.95), 0.045, 0.045, 0x3a3f4a)
    q.bar('paint', (a, v1 - 0.12, FL + 0.95), (a - 2.75, v1 - 0.12, g + 0.92), 0.05, 0.05, 0x3a3f4a)
    # the small porch in the corner
    T = t.turn((-7.6, 12.0), 45); L, h, e, r = 4.7, 1.5, 12.6, 14.2; gy = 9.2                                # (its v goes out to the west, its door at v = L)
    for x in (-h, h): T.face('plaster', [(x, 0, gy - 0.6), (x, L, gy - 0.6), (x, L, e), (x, 0, e)], 0xd9cfc0, (x, 0, 0)); T.box('plaster', x - 0.18, x + 0.18, L - 0.2, L + 0.18, gy - 0.6, e, 0xe9e2d6, 'b')
    T.face('plaster', [(-h, L, e), (h, L, e), (0, L, r - 0.1)], 0xe9e2d6, (0, 1, 0)); T.box('plaster', -h, h, L - 0.1, L + 0.1, e - 0.35, e, 0xe9e2d6, 'b'); T.box('wood', -h + 0.18, h - 0.18, L - 0.4, L - 0.32, gy - 0.6, e, 0x4a3a34, 'b')
    for g_ in (-1, 1): T.face('concrete', [(g_ * (h + 0.35), -0.3, e - 0.12), (g_ * (h + 0.35), L + 0.4, e - 0.12), (0, L + 0.4, r + 0.12), (0, -0.3, r + 0.12)], ROOF, (g_ * 1.0, 0, 1.2)); T.face('wood', [(g_ * (h + 0.35), L + 0.4, e - 0.12), (0, L + 0.4, r + 0.12), (0, L + 0.4, r - 0.08), (g_ * (h + 0.35), L + 0.4, e - 0.32)], 0x8c7f78, (0, 1, 0))


flanks(); transepts(); choir(); roofs(); tower(); ground()
if __name__ == '__main__':
    try: S.house(887, 1398, -714, hide=True, r=60)
    except Exception as e: print('WARNING, the map\'s house was not found:', e)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k])
    S.save(dict(main=k, fine=f))
