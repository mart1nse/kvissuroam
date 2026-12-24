"""Rõngu's school and what stands round it, after Martin's street pictures (23 Dec 2026: "detaisl these parts, use of course blender as previously"):
the school (its west block with the red corner and the stair before it, the long front, the gabled wing, the canteen), its hall with the glass
wall, the workshop with the painted walls, the brick substation, the yard's shelter and stones, the ball court. Plan and heights off the low laser flight, the fronts off the pictures straightened
on it. Set down as centre.py's:

    /path/to/python-with-bpy tools/rongu/blender/kool.py [--samples 48] [--only lääs0]

Everything is in one frame, s along the front (to the east) and r out from it (to the south); 0 is the ground floor.
"""
import math
import os

import bpy                                                        # noqa: F401  (mathutils comes with it)
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, split, unit             # noqa: E402
from places import box4, stone                                    # noqa: E402
from street import poly                                           # noqa: E402
from centre import label                                          # noqa: E402
from pilli import clip2, roof                                     # noqa: E402

T0 = (0.9961, -0.0886)
G, GS, GT = Ground('kool', (-8450.0, 13449.0), T0, 48.0), Ground('kool', (-8398.0, 13466.0), T0, 48.0), Ground('kool', (-8406.0, 13412.0), T0, 48.0)       # (a file each: src/world/rongu/marks.js)
K, KS, KT = (At(g, (-8435.0, 13450.0), T0, 48.0) for g in (G, GS, GT))
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
PLAS, PLASO, FOOT, RED, REDO, FRAME, RFRAME, SHEET, SHEETO, FELT, FELTO, ZINC, CREAM, CREAMO, RAIL = 0xe1ddd7, 0xb3ada5, 0xbdb8b1, 0xbc7863, 0xa0604f, 0xe9e8e6, 0xb5573f, 0xa9aeb6, 0x8f949c, 0x857c75, 0x6c655f, 0xa3a6ab, 0xdfd5c9, 0xb9ac9f, 0xc56a4c
gr = K.ground


def low(f, n=9, by=0.35): return min(gr(*f.at(f.len * i / (n - 1), 0.3, 0)[:2]) for i in range(n)) - by


def skin(col=PLAS, old=PLASO, seed=0, amt=0.8, foot=0.8): return plaster(col, old, seed, amt, foot, step=2.2)


def coping(k, f, a, b, ya, yb, col=ZINC, back=0.36, h=0.07, over=0.05):
    """The sheet along a wall's head, from a to b, level or climbing."""
    n = (ya - yb, 0, b - a)
    f.quad(k, 'wall', [(a, over, ya + h), (b, over, yb + h), (b, -back, yb + h), (a, -back, ya + h)], col, (n[0], 0, n[2])); f.quad(k, 'wall', [(a, over, ya - 0.05), (b, over, yb - 0.05), (b, over, yb + h), (a, over, ya + h)], shade(col, 0.95)); f.quad(k, 'wall', [(a, 0, ya - 0.05), (b, 0, yb - 0.05), (b, over, yb - 0.05), (a, over, ya - 0.05)], shade(col, 0.7), (0, 0, -1))
    f.quad(k, 'wall', [(b, -back, yb - 0.4), (a, -back, ya - 0.4), (a, -back, ya + h), (b, -back, yb + h)], shade(PLAS, 0.95), (0, -1, 0))


def seams(k, P, seed): roof(k, P, SHEET, SHEETO, seed, row=5.0, wide=0.62, step=0.0, tone=0.05, amt=0.5, waves=0.62, wave=0.03, flat=0.05)


def spout2(k, f, s, y1, y0, col=ZINC, d=0.3, r=0.05):
    """A down pipe: from the gutter out at d back to the wall and down it."""
    A = [f.at(s, d, y1), f.at(s, d, y1 - 0.12), f.at(s, 0.08, y1 - 0.5), f.at(s, 0.08, y0 + 0.25), f.at(s, 0.16, y0 + 0.12), f.at(s, 0.55, y0 + 0.04)]; tube(k, A, r, col, 6)


def globe(k, f, s, y, r=0.13): p = f.at(s, 0.13, y); turned(k, [(0.0, y - r), (r * 0.75, y - r * 0.7), (r, y), (r * 0.75, y + r * 0.7), (0.0, y + r)], 8, 0xf1ece0, p[0], p[1], to='lit')


def louvre(k, f, h, col=0x8d9094, deep=0.12, pitch=0.16):
    a, b, y0, y1 = h; T.hollow(k, f, a, b, y0, y1, 0, deep, FRAME); f.rect(k, 'wall', a, b, y0, y1, -deep, shade(col, 0.4)); n = round((y1 - y0) / pitch)
    for i in range(n): y = y0 + (y1 - y0) * i / n; f.quad(k, 'trim', [(a, -deep + 0.09, y + 0.02), (b, -deep + 0.09, y + 0.02), (b, -deep + 0.02, y + pitch * 0.8), (a, -deep + 0.02, y + pitch * 0.8)], col, (0, 1, 0.5))
    bar_on(k, f, (a + b) / 2 - 0.025, (a + b) / 2 + 0.025, y0, y1, -deep + 0.06, -deep + 0.1, FRAME)


def aside(fn, s0, r0):
    """fn builds in the school's frame; the same in one whose first way is r (from r0) and second to the west (from s0): for `split`, which cuts along the first."""
    def to(q):
        k = S.Kit(); k.parts = {p: [] for p in q.parts}; k.ground = gr; fn(k); P = lambda v: (v[1] - r0, s0 - v[0], v[2]); W = lambda o: (o[1], -o[0], o[2])
        for p, parts in k.parts.items():
            for kind, geo, col, *rest in parts:
                if kind == 'smooth': q.parts[p].append((kind, ([P(v) for v in geo[0]], geo[1], [W(o) for o in geo[2]]), col))
                elif kind == 'box': a, b, c, d, e, g = geo; q.parts[p].append((kind, (c - r0, d - r0, s0 - b, s0 - a, e, g), col, *rest))
                else: q.parts[p].append((kind, [[P(v) for v in x] for x in geo], col, W(rest[0])))
    return to


def along(at, s0, r0): return At(at.g, at.xz(s0, r0), at.n, at.y)


# ================================================================== the west block: 33 m of two storeys under one slope, its south corner red
WW, WE, WN, WS = -47.2, -30.6, -18.2, 15.0
WTOP = lambda s: 9.6 - 0.1404 * (s - WW)
BAYS = [4.05, 6.5, 8.95, 11.35, 13.75, 16.2, 18.6, 21.0, 23.45]


def west(k):
    f = Face((WW, WN), (WW, WS)); H = [(a, a + 1.72, y, y + 1.65) for a in BAYS for y in (0.75, 4.25)]; RG = [(26.55, 28.85, 0.05, 2.75), (26.55, 28.85, 3.4, 5.95)]
    F_ = [(a + 1.72, b, y, y + 1.65) for i, (a, b) in enumerate(zip(BAYS, BAYS[1:])) if i % 3 != 2 for y in (0.75, 4.25)]
    wall(k, f, 0, 26.4, [(-0.1, 9.6, skin(seed='kw'))], [*H, *F_]); wall(k, f, 26.4, f.len, [(-0.1, 9.6, skin(RED, REDO, 'kr', 0.5))], RG); wall(k, f, 0, f.len, [(low(f), -0.1, plaster(shade(PLAS, 0.96), PLASO, 'kf', 0.9, 0.5))], [])
    f.rect(k, 'trim', 0, f.len, -0.115, -0.09, 0.003, shade(PLASO, 0.7)); f.rect(k, 'trim', 6.12, 6.15, -0.1, 9.55, 0.003, shade(PLASO, 0.8)); f.rect(k, 'trim', 26.02, 26.05, -0.1, 9.55, 0.003, shade(PLASO, 0.8))
    for i, h in enumerate(H): win(k, f, h, FRAME, None, deep=0.16, us=(0.63,), seed=('kw', i), rev=shade(PLAS, 0.96), blind=(0.0, 0.32, 0.55, 0.0, 1.0)[int(rnd('kb', i) * 5)] * 0.97, sill=0xb9bcc0)
    for i, h in enumerate(F_): f.rect(k, 'wall', *h, -0.012, shade(RED, 0.98 + 0.05 * rnd('kf', i))); f.quad(k, 'trim', [(h[0], 0, h[3]), (h[1], 0, h[3]), (h[1], -0.012, h[3]), (h[0], -0.012, h[3])], REDO, (0, 0, -1))
    for h, ys in zip(RG, ((0.22, 0.76), (0.39,))): win(k, f, h, RFRAME, None, deep=0.1, us=2, ys=ys, seed=('kg', h[2]), edge=0.08, bar=0.07, rev=RED)
    coping(k, f, 0, f.len, 9.6, 9.6)
    # the red corner's south side: the name, the glass over the porch, the doors
    q = Face((WW, WS), (-38.5, WS)); UP, DR = (5.15, 8.35, 3.6, 5.98), (5.15, 8.35, 0.19, 2.5)
    wall(k, q, 0, q.len, [(0.0, 9.6, skin(RED, REDO, 'ks', 0.5, 0.0))], [UP, DR]); win(k, q, UP, RFRAME, None, deep=0.12, us=(0.32, 0.62), ys=(0.41,), seed='kup', edge=0.09, bar=0.08, rev=RED)
    win(k, q, (5.15, 6.15, 0.19, 2.5), RFRAME, None, deep=0.14, us=1, ys=(0.36,), seed='kd1', edge=0.08, bar=0.08, rev=RED); door(k, q, (6.15, 8.35, 0.19, 2.5), RFRAME, None, deep=0.14, seed='kd2', style='plain', glass=(0.14, 0.86, 0.14, 0.92), leaves=2, to='wall', frame=RED)
    label(k, q, 'RÕNGU', 1.68, 4.93, 0.3, 0xd9d6d3, 0.05, 0.04, SERIF, 1.95); label(k, q, 'KESKKOOL', 1.27, 4.36, 0.3, 0xd9d6d3, 0.05, 0.04, SERIF, 2.75); globe(k, q, 1.45, 2.35)
    coping(k, q, 0, q.len, 9.6, 9.6)
    # the east side over the yard, bays of red between its windows as on the street's
    e = Face((WE, 6.5), (WE, WN)); y1 = WTOP(WE); H = [(a, a + 1.72, y, y + 1.65) for a in (10.7, 13.15, 15.6, 19.1, 21.55) for y in (0.75, 4.25)] + [(a, a + 1.72, 4.25, 5.9) for a in (1.4, 3.85, 6.3)]; F_ = [(a + 1.72, a + 2.45, y, y + 1.65) for a in (10.7, 13.15, 19.1) for y in (0.75, 4.25)] + [(a + 1.72, a + 2.45, 4.25, 5.9) for a in (1.4, 3.85)]
    wall(k, e, 0, e.len, [(low(e), y1, skin(seed='ke'))], [*H, *F_])
    for i, h in enumerate(H): win(k, e, h, FRAME, None, deep=0.16, us=(0.37,), seed=('ke', i), rev=shade(PLAS, 0.96), sill=0xb9bcc0)
    for h in F_: e.rect(k, 'wall', *h, -0.012, RED)
    # the north end: its stair is a unit of its own
    n = Face((WE, WN), (WW, WN)); N1, N2, N3, NL, ND, NU = (2.25, 4.05, 3.52, 4.72), (7.12, 8.3, 3.7, 5.08), (10.4, 13.0, 3.85, 5.3), (13.5, 15.5, 6.95, 7.75), (6.6, 7.55, -0.12, 1.75), (5.95, 7.05, 3.36, 5.0)
    head = top(lambda s: WTOP(WE - s) - 0.02); wall(k, n, 0, n.len, [(-0.35, 9.6, skin(0xcfcbc5, 0x98938c, 'kn', 1.0))], [N1, N2, N3, NL, ND, NU], lo=head); wall(k, n, 0, n.len, [(low(n), -0.35, plaster(0xc6bdb2, 0x958d85, 'knf', 0.9, 0.4))], [])
    for i, (h, u) in enumerate(((N1, 2), (N2, 1), (N3, 2))): win(k, n, h, FRAME, None, deep=0.12, us=u, seed=('kn', i), rev=shade(PLAS, 0.9), sill=0xd5d3cf)
    louvre(k, n, NL); door(k, n, ND, 0xb9bdc0, None, deep=0.12, seed='knd', style='plain', glass=(0.12, 0.88, 0.06, 0.94), to='wall', frame=FRAME); door(k, n, NU, 0xb9bdc0, None, deep=0.12, seed='knu', style='plain', glass=(0.12, 0.88, 0.06, 0.94), to='wall', frame=FRAME, light=0.28); globe(k, n, 6.5, 5.42, 0.16); globe(k, n, 7.1, 2.15, 0.15)
    for a, b in ((0, 5.5), (5.5, 11), (11, n.len)): coping(k, n, a, b, WTOP(WE - a) - 0.04, WTOP(WE - b) - 0.04)
    # its roof: one slope to the yard, the south wing's meeting it on the slant; the parapet behind the red corner
    E_ = WE + 0.42; y = lambda s: WTOP(s) + 0.0; k.box('wall', WW, -38.5, WS - 0.36, WS - 0.34, WTOP(-38.5) - 0.1, 9.6, shade(PLAS, 0.92))
    seams(k, [(-38.5, WN, y(-38.5)), (-38.5, WS - 0.3, y(-38.5)), (WW + 0.3, WS - 0.3, y(WW + 0.3)), (WW + 0.3, WN, y(WW + 0.3))], 'kr1'); seams(k, [(E_, WN, y(E_)), (E_, 8.1, y(E_)), (-38.5, 12.6, y(-38.5)), (-38.5, WN, y(-38.5))], 'kr2')
    quad(k, 'wall', [(-38.5, 12.6, y(-38.5) - 0.02), (-38.5, 17.4, y(-38.5) - 0.02), (-38.5, 17.4, SROOF(17.4)), (-38.5, 12.6, SROOF(12.6))], shade(PLAS, 0.94), (-1, 0, 0))
    trough(k, (E_ + 0.06, WN, y(E_) - 0.04), (E_ + 0.06, 6.2, y(E_) - 0.04), ZINC, 0.07); quad(k, 'wall', [(WE, WN, y(WE) - 0.12), (WE, 6.5, y(WE) - 0.12), (E_, 6.5, y(E_) - 0.1), (E_, WN, y(E_) - 0.1)], 0xb7b3ad, (0, 0, -1)); quad(k, 'wall', [(E_, WN, y(E_) - 0.12), (E_, 8.1, y(E_) - 0.12), (E_, 8.1, y(E_) + 0.01), (E_, WN, y(E_) + 0.01)], ZINC, (1, 0, 0))
    for s in (3.2, 24.2): spout2(k, e, s, y(E_) - 0.06, gr(*e.at(s, 0.4, 0)[:2]), d=0.44)
    vent(k, -44.6, -13.9, y(-44.6), 1.3, 1.0, 1.3)


def vent(k, s, r, y, w, d, h, col=0xd8d8d7, slats=True):
    """A box on the roof with its louvres."""
    for i, f in enumerate(box4(s - w / 2, s + w / 2, r - d / 2, r + d / 2)):
        f.rect(k, 'wall', 0, f.len, y - 0.5, y + h, 0, shade(col, 0.97))
        if slats:
            for j in range(6): f.rect(k, 'trim', 0.1, f.len - 0.1, y + 0.25 + (h - 0.4) * j / 6, y + 0.25 + (h - 0.4) * (j + 0.55) / 6, 0.012, 0x7f8489)
    k.box('wall', s - w / 2 - 0.04, s + w / 2 + 0.04, r - d / 2 - 0.04, r + d / 2 + 0.04, y + h, y + h + 0.05, ZINC)


# ================================================================== the long front, a slope down to the yard behind it, the gabled wing across it
SE, SF, SB = 13.0, 17.5, 6.5
SROOF = lambda r: 6.93 + 0.259 * (r - 7.0)
RIDGE, GW, GE = 10.83, 0.43, 0.533                                 # (the wing's: its ridge at s -13.5, how it falls to the west and the east)
GROOF = lambda s: RIDGE - (GW * (-13.5 - s) if s < -13.5 else GE * (s + 13.5))


def front(k):
    f = Face((-38.5, SF), (SE, SF)); X = [4.42 + 2.815 * i for i in range(17)]; H = [(x, x + 1.93, y, y + h) for x in X for y, h in ((0.48, 1.94), (4.0, 2.0))]; F_ = [(X[i] + 1.93, X[i + 1], y, y + h) for i in (14, 15) for y, h in ((0.48, 1.94), (4.0, 2.0))]
    head = top(lambda s: max(9.62, GROOF(s - 38.5) + 0.1), 22.35, 25.0, 27.25)
    wall(k, f, 0, f.len, [(-0.98, 11.1, skin(0xd8d3cb, 0xa9a39a, 'sf', 0.9))], [*H, *F_], lo=head); wall(k, f, 0, f.len, [(low(f), -0.98, plaster(0x9b9894, 0x7f7c79, 'sff', 0.6, 0.3))], [], d=-0.04)
    for i, h in enumerate(H):
        if i % 2: win(k, f, h, FRAME, None, deep=0.24, us=1, ys=(0.68,), seed=('sf', i), rev=0xe7e4df, sill=0x9ea2a6, edge=0.08); f.block(k, 'trim', h[1] - 0.62, h[1] - 0.56, -0.24, -0.19, h[2] + 1.36, h[3], FRAME, 0.0)
        else: win(k, f, h, FRAME, None, deep=0.24, us=(0.58,), seed=('sf', i), rev=0xe7e4df, sill=0x9ea2a6, edge=0.08, blind=(0.0, 0.0, 0.3, 0.95)[int(rnd('sb', i) * 4)])
    for h in F_: f.rect(k, 'wall', *h, -0.012, RED)
    f.rect(k, 'trim', 6.88, 6.91, -0.98, 9.6, 0.003, 0x8f8a83)
    for a, b in ((0, 7.5), (7.5, 15), (15, 22.35), (22.35, 25.0), (25.0, 27.25), (27.25, 35), (35, 43), (43, f.len)): coping(k, f, a, b, head(a), head(b))
    # its two ends: the short one by the red corner with one window, the east one over the hall's low roof
    e = Face((-38.5, WS), (-38.5, SF)); h = (0.62, 1.68, 4.15, 5.95); wall(k, e, 0, e.len, [(low(e), 9.62, skin(seed='se'))], [h]); win(k, e, h, FRAME, None, deep=0.2, us=1, seed='sew', rev=0xe7e4df, sill=0x9ea2a6, edge=0.09); coping(k, e, 0, e.len, 9.62, 9.62)
    e = Face((SE, SF), (SE, 4.3)); head = top(lambda s: 9.5 if s < 10 else SROOF(SF - s) + 0.05, 10.0, 10.001); wall(k, e, 0, e.len, [(low(e), 9.6, skin(seed='see'))], [], lo=head); coping(k, e, 0, 10.0, 9.5, 9.5, back=0.5); e.quad(k, 'wall', [(10.0, -0.5, SROOF(7.5) - 0.1), (10.0, 0, SROOF(7.5) - 0.1), (10.0, 0, 9.5), (10.0, -0.5, 9.5)], PLAS, (1, 0, 0)); quad(k, 'wall', [(SE - 0.5, SF - 0.3, SROOF(SF)), (SE - 0.5, 7.5, SROOF(7.5)), (SE - 0.5, 7.5, 9.5), (SE - 0.5, SF - 0.3, 9.5)], shade(PLAS, 0.95), (-1, 0, 0))
    k.box('wall', SE - 0.9, SE + 0.15, 8.2, 8.9, 9.5, 9.95, 0xd9d8d5)
    # its back over the yards
    for a, b, r in ((-21.0, WE, SB), (5.0, -6.5, SB), (SE, 5.0, 4.3)):
        q = Face((a, r), (b, r)); ye = SROOF(r) - 0.08; H = [(1.6, 3.2, 4.0, 5.8), (3.9, 5.6, 4.0, 5.8), (6.4, 8.1, 4.0, 5.8)] if a == -21.0 else [(1.5, 3.3, 4.55, 6.1), (4.6, 6.4, 4.55, 6.1), (7.7, 9.5, 4.55, 6.1)] if a == 5.0 else [(3.0, 4.7, 4.4, 5.75)]
        wall(k, q, 0, q.len, [(3.6, ye, skin(seed=('sb', a)))], H); [win(k, q, h, FRAME, None, deep=0.16, us=2, seed=('sb', a, i), rev=PLAS, sill=0xb9bcc0) for i, h in enumerate(H)]
        trough(k, (b, r - 0.44, SROOF(r - 0.4) - 0.03), (a, r - 0.44, SROOF(r - 0.4) - 0.03), ZINC, 0.07); quad(k, 'wall', [(a, r, ye - 0.02), (b, r, ye - 0.02), (b, r - 0.4, SROOF(r - 0.4) - 0.1), (a, r - 0.4, SROOF(r - 0.4) - 0.1)], 0xb7b3ad, (0, 0, -1)); quad(k, 'wall', [(a, r - 0.4, SROOF(r - 0.4) - 0.1), (b, r - 0.4, SROOF(r - 0.4) - 0.1), (b, r - 0.4, SROOF(r - 0.4) + 0.01), (a, r - 0.4, SROOF(r - 0.4) + 0.01)], ZINC, (0, -1, 0))
    q = Face((5.0, SB), (5.0, 4.3)); wall(k, q, 0, q.len, [(3.6, SROOF(4.3), skin(seed='sbs'))], [], lo=top(lambda s: SROOF(SB - s)))
    # its roof: cut where the wing's two slopes come through it
    R1, y = SF - 0.25, SROOF; meet = lambda s: 7.0 + (GROOF(s) - 6.93) / 0.259; w1, e1 = -21.35, -6.15
    P = lambda *q: [(s, r, y(r)) for s, r in q]
    seams(k, P((WE + 0.42, SB - 0.4), (w1, SB - 0.4), (w1, meet(w1)), (WE + 0.42, meet(w1))), 'sr1'); seams(k, P((WE + 0.42, meet(w1)), (w1, meet(w1)), (-16.2, R1), (WE + 0.42, R1)), 'sr2')
    seams(k, P((-38.5, 12.6), (WE + 0.42, 8.1), (WE + 0.42, R1), (-38.5, R1)), 'sr3')
    seams(k, P((e1, SB - 0.4), (5.0, SB - 0.4), (5.0, meet(e1)), (e1, meet(e1))), 'sr4'); seams(k, P((e1, meet(e1)), (5.0, meet(e1)), (5.0, R1), (-11.25, R1)), 'sr5'); seams(k, P((5.0, 3.9), (SE - 0.45, 3.9), (SE - 0.45, R1), (5.0, R1)), 'sr6')
    for s, r in ((-35.0, 12.6), (-4.2, 11.9), (1.2, 11.0), (3.4, 12.9), (10.2, 6.6)): k.box('wall', s - 0.24, s + 0.24, r - 0.24, r + 0.24, y(r) - 0.2, y(r) + 0.85, 0xc9ccd0); k.box('wall', s - 0.32, s + 0.32, r - 0.32, r + 0.32, y(r) + 0.85, y(r) + 0.91, ZINC)


def wing(k):
    a0, a1, N0 = -21.0, -6.5, -18.5
    w = Face((a0, N0), (a0, SB)); U = [(1.2, 3.0), (4.1, 5.85), (7.95, 9.7), (10.85, 12.6), (13.65, 15.4), (16.35, 18.1), (19.6, 21.35), (22.4, 24.1)]; H = [(a, b, 4.62, 6.62) for a, b in U] + [(a, b, 0.15, 2.15) for a, b in U[:4]] + [(13.45, 14.95, 0.15, 2.15)]
    wall(k, w, 0, w.len, [(-0.35, 7.55, skin(0xe6e3de, PLASO, 'ww', 0.6))], H); wall(k, w, 0, w.len, [(low(w), -0.35, plaster(0xd0ccc6, PLASO, 'wwf', 0.7, 0.4))], [])
    for i, h in enumerate(H): win(k, w, h, FRAME, None, deep=0.2, us=(0.52,), seed=('ww', i), rev=PLAS, sill=0xb9bcc0, edge=0.085, blind=(0.0, 0.0, 0.5, 0.95)[int(rnd('wb', i) * 4)])
    e = Face((a1, SB), (a1, N0)); V = [(25 - b, 25 - a) for a, b in U]; H = [(a, b, 4.62, 6.62) for a, b in V] + [(22.2, 24.0, 0.15, 2.15)]
    wall(k, e, 0, e.len, [(-0.35, 7.1, skin(0xd9d6d1, PLASO, 'we', 0.6))], H); wall(k, e, 0, e.len, [(low(e), -0.35, plaster(0xc9c5bf, PLASO, 'wef', 0.7, 0.4))], [])
    for i, h in enumerate(H): win(k, e, h, FRAME, None, deep=0.2, us=(0.48,), seed=('we', i), rev=PLAS, sill=0xb9bcc0, edge=0.085)
    n = Face((a1, N0), (a0, N0)); ND, NW, NL = (6.95, 8.3, -0.72, 2.2), (7.35, 8.65, 4.6, 6.4), (6.45, 8.25, 7.4, 9.35); head = top(lambda s: GROOF(a1 - s) - 0.06, 7.0)
    wall(k, n, 0, n.len, [(-0.35, 10.9, skin(0xcbc7c0, 0x98938c, 'wn', 1.0))], [ND, NW, NL], lo=head); wall(k, n, 0, n.len, [(low(n), -0.35, plaster(0xb9b5ae, 0x918c86, 'wnf', 0.8, 0.3))], [ND])
    door(k, n, ND, 0xb9bdc0, None, deep=0.14, seed='wnd', style='plain', glass=(0.12, 0.88, 0.08, 0.92), leaves=2, to='wall', frame=FRAME, light=0.5); win(k, n, NW, FRAME, None, deep=0.16, us=1, ys=(0.33,), seed='wnw', rev=PLAS, sill=0xb9bcc0); louvre(k, n, NL); globe(k, n, 7.6, 2.85, 0.16); k.box('wall', *sorted((n.at(6.5, 0, 0)[0], n.at(8.8, 0, 0)[0])), N0 - 1.1, N0, gr(-14, N0 - 0.5) - 0.3, -0.74, 0xa8a39d)
    # the roof: seamed sheet, snow bars over the eaves, the parapet's gable at its south end
    R0 = N0 - 0.3; w1, e1 = a0 - 0.35, a1 + 0.35; meet = lambda s: 7.0 + (GROOF(s) - 6.93) / 0.259; g = lambda s, r: (s, r, GROOF(s)); RS = SF - 0.2
    seams(k, [g(w1, R0), g(-13.5, R0), g(-13.5, meet(w1)), g(w1, meet(w1))], 'wr1'); seams(k, [g(w1, meet(w1)), g(-13.5, meet(w1)), g(-13.5, RS), g(-16.2, RS)], 'wr2')
    seams(k, [g(-13.5, R0), g(e1, R0), g(e1, meet(e1)), g(-13.5, meet(e1))], 'wr3'); seams(k, [g(-13.5, meet(e1)), g(e1, meet(e1)), g(-11.25, RS), g(-13.5, RS)], 'wr4')
    for m, u in ((-1, GW), (1, GE)): quad(k, 'wall', [(-13.5, R0, RIDGE + 0.06), (-13.5, RS, RIDGE + 0.06), (-13.5 + 0.2 * m, RS, RIDGE + 0.05 - 0.2 * u), (-13.5 + 0.2 * m, R0, RIDGE + 0.05 - 0.2 * u)], ZINC, (m * u, 0, 1))
    for x, m, u, r1, y in ((w1, -1, a0, SB, 7.55), (e1, 1, a1, SB, 7.1)):
        ye = GROOF(x); trough(k, (x + 0.06 * m, R0, ye - 0.03), (x + 0.06 * m, r1 - 0.3, ye - 0.03), ZINC, 0.075); quad(k, 'wall', [(u, R0, y), (u, r1, y), (x, r1, ye - 0.1), (x, R0, ye - 0.1)], 0xc9c6c1, (0, 0, -1)); quad(k, 'wall', [(x, R0, ye - 0.12), (x, r1, ye - 0.12), (x, r1, ye + 0.01), (x, R0, ye + 0.01)], ZINC, (m, 0, 0))
        for d in (0.12, 0.24): q = x - 0.7 * m; yy = GROOF(q) + d; tube(k, [(q, R0 + 0.3, yy), (q, r1 - 0.8, yy)], 0.02, 0x9a9da2, 4)
        for i in range(17): r = R0 + 0.3 + (r1 - R0 - 1.1) * i / 16; k.box('trim', x - 0.7 * m - 0.015, x - 0.7 * m + 0.015, r - 0.02, r + 0.02, GROOF(x - 0.7 * m), GROOF(x - 0.7 * m) + 0.27, 0x8b8e93)
    for x, o in ((w1, -1), (e1, 1)):
        for p, q in ((x, -13.5),): A, B = (x, R0, GROOF(x)), (-13.5, R0, RIDGE); quad(k, 'wall', [(A[0], R0, A[2] - 0.2), (B[0], R0, B[2] - 0.2), (B[0], R0, B[2] + 0.03), (A[0], R0, A[2] + 0.03)], ZINC, (0, -1, 0)); quad(k, 'wall', [(A[0], R0, A[2] - 0.1), (B[0], R0, B[2] - 0.1), (B[0], N0, B[2] - 0.1), (A[0], N0, A[2] - 0.1)], 0xb7b3ad, (0, 0, -1))
    for f, ss, ye in ((w, (0.6, 13.2, 24.6), GROOF(w1)), (e, (24.4, 11.6), GROOF(e1))):
        for s in ss: over = (f is w and s > 14) or (f is e and s < 20); spout2(k, f, s, ye - 0.08, 4.0 if over else gr(*f.at(s, 0.4, 0)[:2]), d=0.36)
    vent(k, -15.4, -15.6, GROOF(-15.4), 1.6, 1.5, 1.35)


# ================================================================== the glazed link, the canteen with its row of windows, the low roof with the six domes
def link(k):
    f = Face((-21.3, -3.3), (WE + 0.02, -3.3)); W1, W2 = (0.25, 4.05, 0.0, 2.9), (4.45, 8.9, 0.0, 2.9); B = lambda sd: (lambda i, j: ('glass', *(((0x6e3f42, 0x8c5552) if rnd(sd, i, 'r') < 0.3 else (0x9fa398, 0xb7bbb2)) if rnd(sd, i, j) < 0.62 else (0x4b5567, 0x8c97b4))))
    wall(k, f, 0, f.len, [(low(f), 3.7, skin(0xd9d3c9, 0xaea79c, 'li', 0.9))], [W1, W2])
    for h, us, sd in ((W1, (0.33, 0.66), 'l1'), (W2, (0.33, 0.66), 'l2')):
        win(k, f, h, 0xc3c6c8, None, deep=0.12, us=us, ys=(0.36,), seed=sd, rev=shade(PLAS, 0.9), sill=0xb9bcc0, edge=0.07, bar=0.06, pane=B(sd)); n = 22
        for i in range(n):                                          # (the blinds behind the glass, upright strips)
            if rnd(sd, 'b', i) < 0.7: a = h[0] + 0.1 + (h[1] - h[0] - 0.2) * i / n; f.rect(k, 'trim', a, a + (h[1] - h[0]) / n * 0.62, h[2] + 0.1, h[3] - 0.1, -0.114, 0x7c4a4c if (i % 11) > 8 else 0xb9bbb0)
    k.box('wall', WE, -21.0, -3.75, SB, 3.86, 4.0, 0xb9b4ae); roof(k, [(WE, -3.72, 4.0), (-21.0, -3.72, 4.0), (-21.0, SB, 4.06), (WE, SB, 4.06)], FELT, FELTO, 'lr', row=1.05, wide=3.0, step=0.004); quad(k, 'wall', [(WE, -3.75, 3.86), (-21.0, -3.75, 3.86), (-21.0, -3.3, 3.7), (WE, -3.3, 3.7)], 0xc9c4bc, (0, 0, -1)); trough(k, (WE, -3.82, 3.98), (-21.0, -3.82, 3.98), ZINC, 0.07); spout2(k, f, 0.12, 3.9, gr(-21.4, -3.8), d=0.5)


CR = lambda s: 3.98 - 0.062 * abs(s - 5.6)


def canteen(k):
    w0, w1, r0, r1 = -1.8, 13.0, -24.4, 4.2
    e = Face((w1, r1), (w1, r0)); H = [(e.len - 0.6 - 2.8 * i - 2.05, e.len - 0.6 - 2.8 * i, 0.88, 2.42) for i in range(9)]
    wall(k, e, 0, e.len, [(-0.55, 3.45, skin(0xddd7ce, 0xb0a99f, 'ce', 0.7))], H); wall(k, e, 0, e.len, [(low(e), -0.55, plaster(0xbdb7af, 0x97918a, 'cef', 0.7, 0.4))], [])
    for i, h in enumerate(H): win(k, e, h, FRAME, None, deep=0.12, us=(0.64,), seed=('ce', i), rev=PLAS, sill=0xb9bcc0, blind=(0.0, 0.35, 0.5, 0.0)[int(rnd('cb', i) * 4)])
    w = Face((w0, r0), (w0, -14.5)); H = [(1.0, 3.0, 0.9, 2.4), (4.0, 6.0, 0.9, 2.4), (7.0, 9.0, 0.9, 2.4)]; wall(k, w, 0, w.len, [(low(w), 3.45, skin(0xddd7ce, 0xb0a99f, 'cw', 0.7))], H); [win(k, w, h, FRAME, None, deep=0.12, us=(0.36,), seed=('cw', i), rev=PLAS, sill=0xb9bcc0) for i, h in enumerate(H)]
    n = Face((w1, r0), (w0, r0)); D = (10.95, 11.95, -0.7, 1.5); wall(k, n, 0, n.len, [(-0.55, 3.98, skin(0xd2cbc1, 0xa39c92, 'cn', 0.9))], [D], lo=top(lambda s: CR(w1 - s) - 0.08, 7.4)); wall(k, n, 0, n.len, [(low(n), -0.55, plaster(0xb3ada5, 0x8f8982, 'cnf', 0.7, 0.4))], [D])
    door(k, n, D, 0x8e8a84, None, deep=0.14, seed='cnd', style='plain', glass=(0.14, 0.86, 0.1, 0.92), to='wall', frame=0xcfcac3); globe(k, n, 11.45, 1.9, 0.12)
    q = Face((w0, -14.5), (-6.5, -14.5)); Q = (0.8, 1.8, -0.6, 1.5), (2.4, 4.0, 0.5, 1.6); wall(k, q, 0, q.len, [(low(q), 2.62, skin(0xd2cbc1, 0xa39c92, 'cq', 0.8))], Q); door(k, q, Q[0], 0x9a968f, None, deep=0.12, seed='cqd', style='plain', to='wall', frame=FRAME); win(k, q, Q[1], FRAME, None, deep=0.12, us=2, seed='cqw', rev=PLAS)
    q = Face((w0, -13.4), (-6.5, -13.4)); q.rect(k, 'wall', 0, q.len, 2.6, 4.2, 0, 0xcfc8be); k.box('wall', -6.5, w0, -14.8, -13.4, 2.62, 2.74, 0x7d7670)
    # roofs: brown felt, a white board and a gutter along the long side; the domes on the flat one
    a, b = w0 - 0.35, w1 + 0.4; R0 = r0 - 0.35
    for x0, x1, m in ((a, 5.6, -1), (5.6, b, 1)): roof(k, [(x0, R0, CR(x0)), (x1, R0, CR(x1)), (x1, r1, CR(x1)), (x0, r1, CR(x0))], FELT, FELTO, ('cr', m), row=1.0, wide=3.0, step=0.004)
    for x, m in ((a, -1), (b, 1)):
        y = CR(x); r2 = -13.4 if m < 0 else r1; quad(k, 'wall', [(x, R0, y - 0.2), (x, r2, y - 0.2), (x, r2, y + 0.015), (x, R0, y + 0.015)], 0xcfcbc4, (m, 0, 0)); u = w0 if m < 0 else w1; quad(k, 'wall', [(u, R0, y - 0.18), (u, r2, y - 0.18), (x, r2, y - 0.18), (x, R0, y - 0.18)], 0xb9b4ac, (0, 0, -1)); trough(k, (x + 0.07 * m, R0, y - 0.02), (x + 0.07 * m, r2, y - 0.02), ZINC, 0.07)
        A, B = (x, R0, y), (5.6, R0, CR(5.6)); quad(k, 'wall', [(x, R0, y - 0.2), (5.6, R0, B[2] - 0.2), (5.6, R0, B[2] + 0.015), (x, R0, y + 0.015)], 0xc6c1ba, (0, -1, 0)); quad(k, 'wall', [(x, R0, y - 0.18), (5.6, R0, B[2] - 0.18), (5.6, r0, B[2] - 0.18), (x, r0, y - 0.18)], 0xb9b4ac, (0, 0, -1))
    for s in (0.25, 14.6, 28.2): spout2(k, e, s, CR(b) - 0.05, gr(*e.at(s, 0.4, 0)[:2]), d=0.47)
    k.box('wall', -6.5, w0 - 0.2, -13.4, SB, 4.05, 4.2, 0x7d7670); k.box('wall', w0 - 0.3, 5.0, r1 - 0.1, SB, 4.0, 4.15, 0x7d7670); roof(k, [(-6.5, -13.4, 4.21), (w0 - 0.2, -13.4, 4.21), (w0 - 0.2, SB, 4.23), (-6.5, SB, 4.23)], 0x7d7670, FELTO, 'cf', row=1.0, wide=3.0, step=0.004)
    for s in (-5.35, -3.3):
        for r in (-2.8, 0.3, 3.4):
            k.box('wall', s - 0.75, s + 0.75, r - 0.75, r + 0.75, 4.2, 4.42, 0xc9c8c4); m = 5; h = lambda a, b: 4.42 + 0.34 * (1 - a * a) * (1 - b * b); L = [-1, -0.6, 0, 0.6, 1]
            for i in range(4):
                for j in range(4): quad(k, 'wall', [(s + 0.7 * u, r + 0.7 * v, h(u, v)) for u, v in ((L[i], L[j]), (L[i + 1], L[j]), (L[i + 1], L[j + 1]), (L[i], L[j + 1]))], shade(0xe9e7dc, 0.94 + 0.06 * rnd('dm', i, j)), ((L[i] + L[i + 1]) / 2 * 0.6, (L[j] + L[j + 1]) / 2 * 0.6, 1))
    for s, r, h in ((-3.6, -7.6, 0.75), (9.4, -10.2, 0.5), (3.0, -17.0, 0.35), (8.0, 1.5, 0.45)): turned(k, [(0.16, CR(s) - 0.05 if s > w0 else 4.2), (0.16, CR(s) + h), (0.24, CR(s) + h + 0.02), (0.24, CR(s) + h + 0.12), (0.0, CR(s) + h + 0.16)], 8, 0x56585c, s, r, to='trim')


# ================================================================== the stair up to the red corner, with its railings; the steel one at the north end
def stair(k):
    a, b, Y = -48.7, -38.5, 0.19; N, C = 6, 0xb7b1a9; g = lambda r: gr((a + b) / 2, r) - 0.3; T_ = 0x9ea1a8
    fl = [(18.85, Y), (22.05, Y - 0.9)]; k.box('wall', a, b, WS, 18.85, Y - 0.12, Y, T_); run = 0.3
    for r0, y0 in fl:
        for i in range(N): k.box('wall', a + 0.28, b - 0.28, r0 + run * i, r0 + run * (i + 1), y0 - 0.15 * (i + 1) - (0.0 if i < N - 1 else 0.02), y0 - 0.15 * (i + 1) + 0.0001, shade(T_, 1.03 - 0.02 * (i % 2))); quad(k, 'wall', [(a + 0.28, r0 + run * i, y0 - 0.15 * (i + 1)), (b - 0.28, r0 + run * i, y0 - 0.15 * (i + 1)), (b - 0.28, r0 + run * i, y0 - 0.15 * i), (a + 0.28, r0 + run * i, y0 - 0.15 * i)], shade(T_, 0.82), (0, 1, 0))
    k.box('wall', a + 0.28, b - 0.28, 18.85 + run * N, 22.05, Y - 0.98, Y - 0.9, T_)
    for i in range(12): r = 15.0 + 3.8 * i / 12; k.box('trim', a + 0.28, b - 0.28, r, r + 0.008, Y, Y + 0.002, shade(T_, 0.7)) if i else None
    line = [(WS, Y), (18.85, Y), (18.85 + run * N, Y - 0.9), (22.05, Y - 0.9), (22.05 + run * N, Y - 1.8)]
    at = lambda r: next((y0 + (y1 - y0) * (r - r0) / (r1 - r0) for (r0, y0), (r1, y1) in zip(line, line[1:]) if r <= r1 + 1e-6), line[-1][1])
    for s, w, o in ((a, 0.28, -1), (b - 0.28, 0.28, 1)):               # (the concrete walls beside it, their heads following it)
        for (r0, y0), (r1, y1) in zip(line, line[1:]):
            y0 += 0.08; y1 += 0.08
            for x, m in ((s, -1), (s + w, 1)): quad(k, 'wall', [(x, r0, g(r0) - 0.2), (x, r1, g(r1) - 0.2), (x, r1, y1), (x, r0, y0)], shade(C, 1.0 if m == o else 0.93), (m, 0, 0))
            quad(k, 'wall', [(s, r0, y0), (s + w, r0, y0), (s + w, r1, y1), (s, r1, y1)], shade(C, 1.08), (0, y0 - y1, r1 - r0))
        quad(k, 'wall', [(s, line[-1][0], g(24.3) - 0.2), (s + w, line[-1][0], g(24.3) - 0.2), (s + w, line[-1][0], line[-1][1] + 0.08), (s, line[-1][0], line[-1][1] + 0.08)], C, (0, 1, 0))
        for r in (16.4, 17.8, 19.4, 20.8) if o < 0 else (): quad(k, 'trim', [(s - 0.004, r, g(r)), (s - 0.004, r + 0.03, g(r)), (s - 0.004, r + 0.03, at(r) + 0.05), (s - 0.004, r, at(r) + 0.05)], shade(C, 0.7), (-1, 0, 0))
        x = s + w / 2; P = [(r, y + 1.02) for r, y in line]
        if o > 0: P = [(17.7, Y + 1.02), *P[1:]]
        tube(k, [(x, r, y) for r, y in P], 0.03, 0xb9bcc0, 6, 'wall')
        for d in (0.86, 0.2):
            for (r0, y0), (r1, y1) in zip(P, P[1:]): beam(k, 'wall', (x, r0, y0 - 1.02 + d + 0.04), (x, r1, y1 - 1.02 + d + 0.04), 0.03, 0.035, RAIL, ends=False)
        r = P[0][0] + 0.05; i = 0
        while r < P[-1][0]:
            y = at(r); w_ = 0.05 if i % 8 == 0 else 0.018; k.box('wall' if i % 8 == 0 else 'trim', x - w_ / 2, x + w_ / 2, r - w_ / 2, r + w_ / 2, y + (0.06 if i % 8 == 0 else 0.24), y + (1.0 if i % 8 == 0 else 0.88), shade(RAIL, 0.95 + 0.08 * rnd('rl', i))); r += 0.19; i += 1
    if True:                                                       # (and one across the terrace's open side)
        x0 = a + 0.14; tube(k, [(x0, WS + 0.05, Y + 1.1), (x0, WS + 0.6, Y + 1.1)], 0.03, 0xb9bcc0, 6)
    # the porch roof on its rods
    q = Face((WW, WS), (-38.5, WS)); q.block(k, 'wall', 2.65, 8.66, 0, 2.25, 2.72, 2.86, 0x8f949b, 0.02); q.block(k, 'wall', 2.6, 8.68, 2.2, 2.3, 2.66, 2.94, 0x7f848b, 0.01); q.block(k, 'wall', 2.6, 2.7, 0, 2.3, 2.66, 2.94, 0x7f848b, 0.01)
    for s in (3.0, 5.8, 8.4): tube(k, [q.at(s, 0.02, 3.95), q.at(s, 2.1, 2.92)], 0.018, 0x5d6066, 5)
    for s in (3.9, 7.9): p = q.at(s, 1.6, 0); turned(k, [(0.0, 2.44), (0.13, 2.5), (0.16, 2.6), (0.12, 2.7), (0.0, 2.72)], 8, 0xf1ece0, p[0], p[1], to='lit')
    # a boulder on the lawn, two bins by the wall
    g0 = gr(-51.5, 19.5); turned(k, [(0.75, g0 - 0.2), (0.82, g0 + 0.25), (0.6, g0 + 0.7), (0.3, g0 + 0.92), (0.0, g0 + 0.95)], 7, 0x6f6a70, -52.6, 19.0, turn=0.5, to='stone')


def spiral(k):
    n = Face((WE, WN), (WW, WN)); px, pd, R = 5.55, 1.5, 1.3; c = n.at(px, pd, 0); g = gr(c[0], c[1]); Z = 0xb4b8bc; top_ = 3.34; N = 20; m = lambda a, r=R: (c[0] + r * math.cos(a), c[1] + r * math.sin(a)); A1 = math.radians(52); A0 = A1 + math.radians(400)
    turned(k, [(0.06, g - 0.1), (0.06, top_ + 1.15), (0.0, top_ + 1.17)], 8, Z, c[0], c[1], to='wall'); ang = lambda i: A0 + (A1 - A0) * i / N; H = lambda i: g + (top_ - g) * (i + 1) / (N + 1)
    for i in range(N):
        a, b = ang(i), ang(i + 1.12); y = H(i); p, q = m(a), m(b); u, v = m(a, 0.07), m(b, 0.07); up = [(*u, y), (*p, y), (*q, y), (*v, y)]
        quad(k, 'wall', up, shade(Z, 0.95 + 0.06 * (i % 2)), (0, 0, 1)); quad(k, 'wall', [(x, z, y - 0.045) for x, z, y in up], shade(Z, 0.75), (0, 0, -1)); quad(k, 'trim', [(*u, y - 0.045), (*p, y - 0.045), (*p, y), (*u, y)], shade(Z, 0.85), (-math.sin(a), math.cos(a), 0)); quad(k, 'trim', [(*p, y - 0.045), (*q, y - 0.045), (*q, y), (*p, y)], Z, (math.cos(a), math.sin(a), 0))
        for j in (0.15, 0.65): e = m(ang(i + j)); k.box('trim', e[0] - 0.011, e[0] + 0.011, e[1] - 0.011, e[1] + 0.011, y, y + 1.0, Z)
    for d, r_, to in ((1.02, 0.026, 'wall'), (0.1, 0.018, 'trim')): tube(k, [(*m(ang(i * 0.5)), g + (top_ - g) * (i * 0.5 + 1) / (N + 1) + d) for i in range(1, 2 * N + 1)], r_, Z, 5, to)
    P = [n.at(5.6, 0, 0)[:2], n.at(7.15, 0, 0)[:2], n.at(7.15, 2.05, 0)[:2], n.at(5.6, 2.05, 0)[:2]]; k.box('wall', min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P), top_ - 0.06, top_, Z)
    for a, b in ((P[1], P[2]), (P[2], P[3])):
        tube(k, [(*a, top_ + 1.05), (*b, top_ + 1.05)], 0.026, Z, 5, 'wall'); L = math.dist(a, b); M = round(L / 0.12)
        for i in range(M + 1): x, z = a[0] + (b[0] - a[0]) * i / M, a[1] + (b[1] - a[1]) * i / M; k.box('trim', x - 0.011, x + 0.011, z - 0.011, z + 0.011, top_, top_ + 1.05, Z)
    # the ramp, its rails, two steps and the door's landing
    n.block(k, 'wall', 3.2, 8.15, 0, 1.45, g - 0.3, -0.14, 0xa3988d, 0.02); n.quad(k, 'wall', [(0.5, 1.45, gr(*n.at(0.5, 0.7, 0)[:2])), (3.2, 1.45, -0.14), (3.2, 0, -0.14), (0.5, 0, gr(*n.at(0.5, 0.7, 0)[:2]))], 0xada298, (-0.2, 0, 1)); n.quad(k, 'wall', [(0.5, 1.45, g - 0.2), (3.2, 1.45, g - 0.2), (3.2, 1.45, -0.14), (0.5, 1.45, gr(*n.at(0.5, 0.7, 0)[:2]))], 0x94897f)
    for i in range(2): n.block(k, 'wall', 8.15 + 0.36 * i, 8.15 + 0.36 * (i + 1), 0, 1.35, g - 0.3, -0.3 - 0.16 * i, 0xada298, 0.01)
    g1 = gr(*n.at(0.5, 1.4, 0)[:2])
    for y in (0.92, 0.5): tube(k, [n.at(0.5, 1.38, g1 + y), n.at(3.2, 1.38, -0.14 + y), n.at(4.1, 1.38, -0.14 + y)], 0.024, Z, 5, 'wall'); tube(k, [n.at(7.0, 1.38, -0.14 + y), n.at(8.1, 1.38, -0.14 + y), n.at(9.0, 1.38, g + y)], 0.024, Z, 5, 'wall')
    for s, y in ((0.5, g1), (1.85, (g1 - 0.14) / 2), (3.2, -0.14), (4.1, -0.14), (7.0, -0.14), (8.1, -0.14), (9.0, g)): p = n.at(s, 1.38, 0); post(k, 'wall', p[0], p[1], y - 0.05, y + 0.92, 0.04, Z)


# ================================================================== the hall: low rooms with two porches, the high box behind them, a wall of coloured glass to the south
def hall(k):
    W_ = 0xe3e0db; WO = 0xb6b0a8; LO = 2.66; pl = lambda sd, a=0.7: skin(W_, WO, sd, a)
    N = Face((49.6, 1.0), (15.3, 1.0)); H = [(x, x + 1.3, 0.4, 1.76) for x in (1.72, 4.16, 6.6, 9.1, 11.54, 14.0)] + [(21.1, 22.4, 0.82, 1.76), (24.1, 25.5, 0.82, 1.76), (29.6, 31.4, 0.82, 1.76), (32.2, 33.8, 0.82, 1.76)]; D = (18.5, 19.4, -0.9, 1.78)
    wall(k, N, 0, N.len, [(-0.95, LO, plaster(CREAM, CREAMO, 'hn', 0.7, 0.6, step=2.2))], [*H, D]); wall(k, N, 0, N.len, [(low(N), -0.95, plaster(0xa58a7f, 0x84706a, 'hnf', 0.6, 0.2))], [])
    for i, h in enumerate(H): win(k, N, h, FRAME, None, deep=0.1, us=2, ys=(0.6 if i < 6 else 0.45,), seed=('hn', i), rev=CREAM, sill=0xc4c0ba)
    door(k, N, D, 0xaeb4bd, None, deep=0.12, seed='hnd', style='plain', glass=(0.12, 0.88, 0.42, 0.94), to='wall', frame=0x5b4a45); shed(k, [N.at(17.6, 0.9, 2.0), N.at(20.3, 0.9, 2.0), N.at(20.3, 0.0, 2.38), N.at(17.6, 0.0, 2.38)], 'eternit', 0.05, 0x9c9fa3, seed='hnp', col=0x9c9fa3)
    for s in (17.9, 20.0): tube(k, [N.at(s, 0.02, 1.35), N.at(s, 0.8, 1.98)], 0.022, 0x6d5f59, 5)
    for s in (3.55, 16.0, 27.0): spout2(k, N, s, LO + 0.08, gr(*N.at(s, 0.4, 0)[:2]), d=0.32, col=0xb1aca6)
    E = Face((49.6, 13.3), (49.6, 1.0)); wall(k, E, 0, E.len, [(low(E), LO + 0.25, pl('he'))], []); coping(k, E, 0, E.len, LO + 0.25, LO + 0.25, FRAME, 0.25)
    # the west side in steps, a porch in each: door 1 in its corner, the round window and door 2 with its steps
    A, B, C, D_, Q, R_, U = Face((15.3, 1.0), (15.3, 6.2)), Face((SE, SF), (SE, 20.0)), Face((SE, 20.0), (15.6, 20.0)), Face((15.6, 20.0), (15.6, 24.3)), Face((15.6, 24.3), (21.4, 24.3)), Face((21.4, 24.3), (21.4, 31.5)), Face((21.4, 31.5), (25.0, 31.5)); Y1 = 2.95
    hs = {'D': (0.25, 1.3, -0.85, 1.4), 'Q1': (1.1, 2.2, 0.55, 1.5), 'Q2': (3.5, 4.6, 0.55, 1.5), 'R': (5.1, 6.35, -0.62, 1.55), 'U': (1.2, 2.5, 0.7, 1.45)}
    for i, (f, H_) in enumerate(((A, []), (B, []), (C, []), (D_, [hs['D']]), (Q, [hs['Q1'], hs['Q2']]), (R_, [hs['R']]), (U, [hs['U']]))):
        wall(k, f, 0, f.len, [(low(f), Y1, pl(('hw', i)))], H_); coping(k, f, 0, f.len, Y1, Y1, FRAME, 0.25)
        for y in (0.3, 1.35, 2.2) if f is R_ else (): f.rect(k, 'trim', 0, f.len, y, y + 0.02, 0.003, shade(WO, 0.9))
    door(k, D_, hs['D'], 0x7a4f45, None, deep=0.3, seed='hd1', style='plain', glass=(0.16, 0.84, 0.35, 0.92), to='wood', frame=W_); D_.block(k, 'wall', 0.1, 1.9, 0, 0.95, 1.72, 1.86, 0xd8d4ce, 0.02)
    for h in ('Q1', 'Q2'): win(k, Q, hs[h], 0xa9877a, None, deep=0.12, us=2, seed=h, rev=W_, sill=0xc4c0ba)
    win(k, U, hs['U'], 0x8a5b4d, None, deep=0.12, us=2, seed='hu', rev=W_); door(k, R_, hs['R'], 0x74473d, None, deep=0.18, seed='hd2', style='plain', glass=(0.14, 0.86, 0.35, 0.92), leaves=2, to='wood', frame=0x8a5b4d); R_.block(k, 'wall', 4.75, 6.75, 0, 1.15, 1.72, 1.88, 0xd8d4ce, 0.02)
    n = 24; c = (2.45, 0.72); P = [(c[0] + 0.74 * math.cos(2 * math.pi * i / n), c[1] + 0.74 * math.sin(2 * math.pi * i / n)) for i in range(n)]; O = [(c[0] + 0.86 * math.cos(2 * math.pi * i / n), c[1] + 0.86 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    poly(k, [R_.at(s, 0.012, y) for s, y in P], 0x4b5063, R_.out(0, 1, 0), 'glass')
    for i in range(n): j = (i + 1) % n; R_.quad(k, 'wall', [(*P[i][:1], 0.04, P[i][1]), (P[j][0], 0.04, P[j][1]), (O[j][0], 0.04, O[j][1]), (O[i][0], 0.04, O[i][1])], 0xcfcac4); R_.quad(k, 'trim', [(P[i][0], 0.012, P[i][1]), (P[j][0], 0.012, P[j][1]), (P[j][0], 0.04, P[j][1]), (P[i][0], 0.04, P[i][1])], 0xa9a49e, (c[0] - P[i][0], 0, c[1] - P[i][1]))
    for a, b, y0, y1 in ((c[0] - 0.74, c[0] + 0.74, c[1] - 0.03, c[1] + 0.03), (c[0] - 0.03, c[0] + 0.03, c[1] - 0.74, c[1] + 0.74)): R_.block(k, 'trim', a, b, 0.012, 0.035, y0, y1, 0xcdbf96, 0.0)
    g = low(R_, by=0.3); [R_.block(k, 'wall', 4.4 - 0.3 * i, 7.1, 0, 1.2 + 0.34 * i, g, -0.64 - 0.16 * i, 0xb9b3ab, 0.01) for i in range(3)]; g = low(D_, by=0.3); D_.block(k, 'wall', 0, 4.3, 0, 1.3, g, -0.88, 0xb3a398, 0.01); k.box('wall', 13.0, 15.6, 20.0, 21.2, g, -0.9, 0xb3a398)
    for y in (0.9, 0.5): tube(k, [D_.at(0.0, 1.9, -0.95 + y), D_.at(4.3, 1.9, -0.95 + y)], 0.022, 0xdcd9d4, 5)
    for s in (0.0, 1.45, 2.9, 4.3): p = D_.at(s, 1.9, 0); post(k, 'wall', p[0], p[1], gr(*p[:2]) - 0.1, -0.05, 0.045, 0xdcd9d4)
    # the low roofs
    F1, F2 = 0x74747b, 0x5e5e65; fl = lambda P, y, sd: roof(k, [(s, r, y + 0.002 * r) for s, r in P], F1, F2, sd, row=1.0, wide=4.0, step=0.004)
    fl([(24.4, 0.8), (49.4, 0.8), (49.4, 13.3), (24.4, 13.3)], LO + 0.02, 'hf1'); fl([(15.3, 0.8), (24.4, 0.8), (24.4, 6.2), (15.3, 6.2)], LO + 0.02, 'hf2'); fl([(13.0, 6.2), (24.4, 6.2), (24.4, 20.0), (13.0, 20.0)], LO + 0.04, 'hf3'); fl([(15.6, 20.0), (24.4, 20.0), (24.4, 24.3), (15.6, 24.3)], LO + 0.04, 'hf4'); fl([(21.4, 24.3), (25.0, 24.3), (25.0, 31.5), (21.4, 31.5)], LO + 0.04, 'hf5')
    k.box('wall', 15.3, 49.6, 0.62, 0.8, LO - 0.14, LO + 0.05, 0xa7a29c); N2 = Face((15.3, 6.2), (13.0, 6.2)); wall(k, N2, 0, N2.len, [(low(N2), LO + 0.1, pl('hn2'))], [])
    # the high box, a slight ridge along it; its windows look north over the low roof
    X0, X1, Z0, Z1 = 24.4, 50.0, 13.3, 27.2; HE, HM = 5.72, 6.18; hh = lambda r: HM - (HM - HE) * abs(r - 20.25) / 6.95
    N, W, S_, E = Face((X1, Z0), (X0, Z0)), Face((X0, Z0), (X0, Z1)), Face((X0, Z1), (X1, Z1)), Face((X1, Z1), (X1, Z0)); HN = [(3.0 + 3.35 * i, 4.4 + 3.35 * i, 3.5, 4.6) for i in range(5)]
    wall(k, N, 0, N.len, [(LO, HE, skin(CREAM, CREAMO, 'gn', 0.6))], HN); [win(k, N, h, FRAME, None, deep=0.12, us=1, seed=('gn', i), rev=CREAM, sill=0xc4c0ba) for i, h in enumerate(HN)]
    tp = lambda s: hh(Z0 + s) + 0.08; wall(k, W, 0, W.len, [(LO, 6.4, pl('gw', 0.9))], [], lo=top(tp, 6.95)); wall(k, E, 0, E.len, [(low(E), 6.4, pl('ge', 0.9))], [(1.2, 2.2, -0.75, 1.35)], lo=top(lambda s: tp(E.len - s), 6.95)); door(k, E, (1.2, 2.2, -0.75, 1.35), 0x9a9da2, None, deep=0.12, seed='ged', style='plain', to='wall', frame=FRAME)
    for f in (W, E): coping(k, f, 0, 6.95, hh(Z0) + 0.06, HM + 0.06, FRAME, 0.25); coping(k, f, 6.95, f.len, HM + 0.06, hh(Z1) + 0.06, FRAME, 0.25)
    wall(k, S_, 0, S_.len, [(LO, HE, skin(0xe4dcc0, 0xc2b795, 'gs', 0.5))], [])
    for r0, r1 in ((Z0 - 0.3, 20.25), (20.25, Z1 + 0.35)): roof(k, [(X0 + 0.2, r0, hh(r0) + 0.05), (X1 - 0.2, r0, hh(r0) + 0.05), (X1 - 0.2, r1, hh(r1) + 0.05), (X0 + 0.2, r1, hh(r1) + 0.05)], F1, F2, ('gr', r0), row=1.0, wide=4.0, step=0.004)
    for r, m in ((Z0 - 0.3, -1), (Z1 + 0.35, 1)): quad(k, 'wall', [(X0, r, hh(r) - 0.12), (X1, r, hh(r) - 0.12), (X1, r, hh(r) + 0.06), (X0, r, hh(r) + 0.06)], 0xb9b6b1, (0, m, 0)); u = Z0 if m < 0 else Z1; quad(k, 'wall', [(X0, r, hh(r) - 0.12), (X1, r, hh(r) - 0.12), (X1, u, hh(r) - 0.12), (X0, u, hh(r) - 0.12)], 0xc9c5be, (0, 0, -1))
    chimney(k, 46.3, 19.2, 1.1, 0.95, 5.9, 7.0, 0xb87a5c, 0x8f7f77)
    # the fans' house between them with its steel hood
    X, Z, H_ = (26.5, 31.0), (6.5, 13.3), 5.42; f, rt, n_, lf = box4(*X, *Z); ND, NG = (2.75, 3.65, 2.8, 4.85), (0.5, 2.2, 3.35, 4.95)
    for q, hl in ((n_, [ND, NG]), (rt, []), (lf, [])): wall(k, q, 0, q.len, [(LO, H_, pl(('fv', q.len), 0.6))], hl); coping(k, q, 0, q.len, H_, H_, FRAME, 0.22)
    door(k, n_, ND, 0x9aa1b1, None, deep=0.1, seed='fvd', style='plain', glass=(0.15, 0.85, 0.5, 0.92), to='wall', frame=0x75655f); louvre(k, n_, NG, 0xb08a7c); fl([(X[0], Z[0]), (X[1], Z[0]), (X[1], Z[1]), (X[0], Z[1])], H_ - 0.02, 'fvf')
    s, r = 27.4, 7.6; turned(k, [(0.42, H_), (0.42, H_ + 0.7), (0.66, H_ + 0.8), (0.66, H_ + 1.9)], 14, 0xb3b9c2, s, r, to='wall'); m = 14; pt = lambda i, y: (s + 0.66 * math.cos(2 * math.pi * i / m), r + 0.66 * math.sin(2 * math.pi * i / m), y)
    for i in range(m):
        h = lambda j: H_ + 1.9 + 0.75 * (0.5 + 0.5 * math.cos(2 * math.pi * j / m)); a = 2 * math.pi * (i + 0.5) / m
        for w, c_ in ((1, 0xb3b9c2), (-1, 0x5f646c)): quad(k, 'wall', [pt(i, H_ + 1.9), pt(i + 1, H_ + 1.9), pt(i + 1, h(i + 1)), pt(i, h(i))], c_, (w * math.cos(a), w * math.sin(a), 0))
    poly(k, [pt(i, H_ + 1.95) for i in range(m)], 0x44484f, (0, 0, 1), 'wall')
    # the gallery before it: a wall of panes, blue, yellow and clear by turns, in a white grid
    gX = (25.0, 45.0); L = Face((gX[0], 31.5), (gX[1], 31.5)); a0, a1, b0, b1 = 0.55, 19.45, 0.62, 3.86; wall(k, L, 0, L.len, [(low(L), 4.36, pl('gl'))], [(a0, a1, b0, b1)]); M, NN = 27, 5; cw, ch = (a1 - a0) / M, (b1 - b0) / NN; T.hollow(k, L, a0, a1, b0, b1, 0, 0.1, W_); L.rect(k, 'wall', a0, a1, b0, b1, -0.1, 0xe6e4e0)
    for i in range(M):
        for j in range(NN):
            q = (i + j) % 2; a, b = a0 + cw * i + 0.05, b0 + ch * j + 0.05; t = rnd('gg', i // 3, j)
            if q: c0, c1 = ((0x5c86b8, 0x89aed4) if t < 0.42 else (0xd9bd63, 0xead68c) if t < 0.72 else (0x5f6d80, 0x9fb0c9)); L.quad(k, 'glass', [(a, -0.09, b), (a + cw - 0.1, -0.09, b), (a + cw - 0.1, -0.09, b + ch - 0.1), (a, -0.09, b + ch - 0.1)], [c0, c0, c1, c1])
            else: L.block(k, 'trim', a, a + cw - 0.1, -0.1, -0.075, b, b + ch - 0.1, 0xefeeea, 0.0)
    for f, w in ((Face((gX[0], Z1), (gX[0], 31.5)), 'gl1'), (Face((gX[1], 31.5), (gX[1], Z1)), 'gl2')): wall(k, f, 0, f.len, [(LO, 4.36, pl(w))], []); coping(k, f, 0, f.len, 4.36, 4.36, FRAME, 0.22)
    coping(k, L, 0, L.len, 4.36, 4.36, FRAME, 0.22); fl([(gX[0], Z1), (gX[1], Z1), (gX[1], 31.3), (gX[0], 31.3)], 4.36, 'hf6'); q = Face((45.0, 31.5), (49.6, 31.5)); wall(k, q, 0, q.len, [(low(q), 2.86, pl('gq'))], []); coping(k, q, 0, q.len, 2.86, 2.86, FRAME, 0.22); f = Face((49.6, 31.5), (49.6, Z1)); wall(k, f, 0, f.len, [(low(f), 2.86, pl('gq2'))], []); coping(k, f, 0, f.len, 2.86, 2.86, FRAME, 0.22); fl([(45.0, Z1), (49.4, Z1), (49.4, 31.3), (45.0, 31.3)], 2.8, 'hf7')


def substation(k):
    X, Z = (53.0, 57.2), (-18.5, -12.0); YB, YO = 0xd3ae78, 0xb08a5c; f4 = box4(*X, *Z); g = min(KS.ground(s, r) for s in X for r in Z) - 0.3
    lay = bricks(YB, YO, 'su'); DW = (2.4, 3.9, g + 0.35, 1.55); W_ = (0.6, 1.5, g + 0.35, 1.45)
    for i, f in enumerate(f4): hl = [DW, W_] if i == 3 else []; wall(k, f, 0, f.len, [(-0.45, 2.42, lay)], hl); wall(k, f, 0, f.len, [(g, -0.45, plaster(0xa19c95, 0x85807a, ('suf', i), 0.7, 0.3))], hl)
    door(k, f4[3], DW, 0x7d8388, None, deep=0.1, seed='sud', style='planks', to='wall', leaves=2, frame=0x6b7075); louvre(k, f4[3], W_, 0x7d8388)
    k.box('wall', X[0] - 0.28, X[1] + 0.28, Z[0] - 0.28, Z[1] + 0.28, 2.42, 2.58, 0x8d8984); roof(k, [(X[0] - 0.28, Z[0] - 0.28, 2.585), (X[1] + 0.28, Z[0] - 0.28, 2.585), (X[1] + 0.28, Z[1] + 0.28, 2.6), (X[0] - 0.28, Z[1] + 0.28, 2.6)], 0x5e5a58, 0x4d4a48, 'sur', row=1.0, wide=2.0, step=0.004); k.box('wall', 54.6, 55.9, -16.2, -14.9, 2.58, 3.3, 0x75716d)


# ================================================================== the workshop: white brick with green leaves and blue letters to the yard, a gable painted all over, dark red boards behind
TK = At(GT, (-8408.5, 13410.5), (0.9955, -0.0945), 47.55)            # (0: its floor)
TR = lambda s: 4.95 - 0.28 * abs(s + 1.9)                            # (its roof)
BRW, BRWO, GRW = 0xddd5c8, 0xbdb3a5, 0xa79f95


def bricks(col, old, seed): return plaster(col, old, seed, 0.6, 0.4, 'brick', step=1.6)


def painted(k, f, layers, holes, edge, d=0.006, to='wall', least=0.02):
    """A picture on a wall: layers of outlines (points, colour), the later over the earlier, cut to one flat sheet of triangles so nothing flickers; edge: the wall's own outline."""
    V, F_, C = [], [], []
    for P, c in [(edge, None), *layers, *[([(a, y0), (b, y0), (b, y1), (a, y1)], 0) for a, b, y0, y1 in holes]]:
        if sum(P[j - 1][0] * P[j][1] - P[j][0] * P[j - 1][1] for j in range(len(P))) < 0: P = P[::-1]          # (it takes them counter-clockwise only)
        i = len(V); V += [Vector(p) for p in P]; F_.append(list(range(i, len(V)))); C.append(c)
    v, _, tri, _, _, of = delaunay_2d_cdt(V, [], F_, 0, 1e-4); n = 0
    for t, o in zip(tri, of):
        if 0 not in o or not o: continue
        c = C[max(o)]
        if not c: continue
        P = [v[i] for i in t]; A = sum(P[i].x * P[(i + 1) % len(P)].y - P[(i + 1) % len(P)].x * P[i].y for i in range(len(P)))
        if abs(A) < 1e-5: continue
        f.quad(k, to, [(p.x, d, p.y) for p in (P if A > 0 else P[::-1])], [shade(c, 0.95 + 0.1 * noise('pt', p.x / 0.5, p.y / 0.4)) for p in (P if A > 0 else P[::-1])]); n += 1
    return n


def stroke(P, w, n=6):
    """A band along points, w wide (or one a point), its corners rounded by a curve through them: one outline."""
    Q = [P[0], *P, P[-1]]; W = [w] * len(P) if not isinstance(w, (list, tuple)) else w; W = [W[0], *W, W[-1]]; C = []
    for i in range(1, len(Q) - 2):
        for j in range(n):
            t = j / n; q = [0.5 * (2 * Q[i][m] + (Q[i + 1][m] - Q[i - 1][m]) * t + (2 * Q[i - 1][m] - 5 * Q[i][m] + 4 * Q[i + 1][m] - Q[i + 2][m]) * t * t + (3 * Q[i][m] - Q[i - 1][m] - 3 * Q[i + 1][m] + Q[i + 2][m]) * t ** 3) for m in (0, 1)]; C.append((*q, W[i] + (W[i + 1] - W[i]) * t))
    C.append((*Q[-1], W[-1])); L, R = [], []
    for i, (x, y, h) in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; L.append((x + nx * h / 2, y + ny * h / 2)); R.append((x - nx * h / 2, y - ny * h / 2))
    return R + L[::-1]


def blob(cx, cy, rx, ry, seed, n=14, tilt=0.0, rough=0.25):
    P = []
    for i in range(n): a = 2 * math.pi * i / n; g = 1 - rough / 2 + rough * rnd(seed, i); x, y = rx * g * math.cos(a), ry * g * math.sin(a); P.append((cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)))
    return P


def capsule(x, y, l, w, tilt, n=5):
    """A leaf as the wall has them: a bar with round ends."""
    P = [(l / 2 - w / 2 + w / 2 * math.cos(a), w / 2 * math.sin(a)) for a in (math.pi * (i / n - 0.5) for i in range(n + 1))] + [(-l / 2 + w / 2 + w / 2 * math.cos(a), w / 2 * math.sin(a)) for a in (math.pi * (i / n + 0.5) for i in range(n + 1))]
    return [(x + a * math.cos(tilt) - b * math.sin(tilt), y + a * math.sin(tilt) + b * math.cos(tilt)) for a, b in P]


def workshop(k):
    a, b, r0, r1 = -5.8, 5.1, -10.5, 9.9; g = min(TK.ground(s, r) for s in (a, b) for r in (r0, 0, r1)) - 0.35; lay = bricks(BRW, BRWO, 'tw')
    # to the yard: two gates of old boards in red frames, two windows, the painted end
    f = Face((a, r0), (a, r1)); GA, WI = [(2.85, 5.75, -0.02, 2.7), (9.6, 12.55, -0.02, 2.7)], [(15.35, 16.9, 1.92, 2.85), (17.55, 18.95, 1.92, 2.85)]; hd = TR(a) - 0.12
    wall(k, f, 0, f.len, [(0.0, hd, lay)], [*GA, *WI]); wall(k, f, 0, f.len, [(g, 0.0, plaster(GRW, 0x8b847c, 'twf', 0.7, 0.2))], [h for h in GA])
    for i, h in enumerate(GA): door(k, f, h, 0xd6c4b2, 0xb8705f, 0.13, 0.14, ('tg', i), style='planks', handle=0, leaves=2, frame=0xb8705f); [f.block(k, 'trim', *sorted((x, x + w * 0.5)), -0.115, -0.1, y, y + 0.05, 0x8d4b41, 0.0) for y in (0.35, 2.05) for x, w in ((h[0] + 0.05, 1), (h[1] - 0.05, -1))]
    for i, h in enumerate(WI): win(k, f, h, 0xa65a4b, 0xa65a4b, 0.09, 0.08, 2, seed=('tw', i), edge=0.08)
    LG, MG, DG, TL, TD = 0xb2ec96, 0x93d884, 0x68b46c, 0x5aa9ae, 0x47909a; Lc = []; E0, E1 = 12.95, f.len - 0.02
    for i in range(34): x, y = E0 + (E1 - E0) * rnd('lx', i), 0.1 + 3.4 * rnd('ly', i); Lc.append((capsule(x, y, 0.9 + 1.1 * rnd('ll', i), 0.36 + 0.16 * rnd('lw', i), (0.6 if i % 3 else 2.3) + 0.7 * rnd('lt', i)), (LG, MG, LG, 0xccf6b0, MG)[int(5 * rnd('lc', i))]))
    for i in range(26): x, y, t = E0 + 0.3 + (E1 - E0 - 0.6) * rnd('vx', i), 0.3 + 2.9 * rnd('vy', i), 0.5 + 1.2 * rnd('vt', i); Lc.append((stroke([(x, y), (x + 0.3 * math.cos(t), y + 0.3 * math.sin(t)), (x + 0.62 * math.cos(t + 0.25), y + 0.62 * math.sin(t + 0.25))], 0.035, 3), DG))
    # (letters cut from slabs, each on its own slant, white round them, sprigs in them)
    LET = {'R': [[(0, 0), (0, 1.5), (0.62, 1.5), (0.86, 1.25), (0.86, 0.95), (0.62, 0.72), (0.95, 0), (0.62, 0), (0.36, 0.62), (0.3, 0.62), (0.3, 0)]], 'O': [[(0.18, 0), (0, 0.22), (0, 1.28), (0.18, 1.5), (0.74, 1.5), (0.92, 1.28), (0.92, 0.22), (0.74, 0)]], 'N': [[(0, 0), (0, 1.5), (0.3, 1.5), (0.66, 0.75), (0.66, 1.5), (0.95, 1.5), (0.95, 0), (0.66, 0), (0.3, 0.72), (0.3, 0)]], 'G': [[(0.18, 0), (0, 0.22), (0, 1.28), (0.18, 1.5), (0.88, 1.5), (0.88, 1.2), (0.32, 1.2), (0.32, 0.32), (0.6, 0.32), (0.6, 0.55), (0.45, 0.55), (0.45, 0.82), (0.9, 0.82), (0.9, 0)]], 'U': [[(0.18, 0), (0, 0.22), (0, 1.5), (0.32, 1.5), (0.32, 0.32), (0.62, 0.32), (0.62, 1.5), (0.93, 1.5), (0.93, 0.22), (0.75, 0)]]}
    X = [(13.45, 0.6, 0.2, 1.5, 'R'), (14.5, 0.5, -0.16, 1.1, 'O'), (15.95, 0.1, 0.1, 1.1, 'N'), (17.2, 0.3, -0.12, 1.02, 'G'), (18.75, 0.12, 0.08, 1.12, 'U')]
    for x, y, t, m, c in X:
        for P in LET[c]:
            cx, cy = sum(p[0] for p in P) / len(P), 0.75; to_ = lambda p, w: (x + m * (p[0] * math.cos(t) - p[1] * math.sin(t)) + w * (1 if p[0] > cx else -1), y + m * (p[0] * math.sin(t) + p[1] * math.cos(t)) + w * (1 if p[1] > cy else -1))
            Lc.append(([to_(p, 0.075) for p in P], 0xeeece6)); Lc.append(([to_(p, 0.0) for p in P], TL if c in 'RNU' else TD))
        if c == 'O': [Lc.append((stroke([(x + q[0], y + q[1]) for q in ((0.35, 1.78), (0.6, 1.98), (0.85, 1.84), (1.12, 2.04))], w, 3), cc)) for w, cc in ((0.32, 0xeeece6), (0.19, TD))]; P = [(0.32, 0.35), (0.32, 1.15), (0.6, 1.15), (0.6, 0.35)]; Lc.append(([(x + m * (p[0] * math.cos(t) - p[1] * math.sin(t)), y + m * (p[0] * math.sin(t) + p[1] * math.cos(t))) for p in P], LG))
        if c == 'R': P = [(0.3, 0.95), (0.3, 1.2), (0.54, 1.2), (0.54, 0.95)]; Lc.append(([(x + m * (p[0] * math.cos(t) - p[1] * math.sin(t)), y + m * (p[0] * math.sin(t) + p[1] * math.cos(t))) for p in P], LG))
        for i, (p, q) in enumerate(((0.15, 0.15), (0.17, 0.6), (0.14, 1.05), (0.75, 0.3), (0.77, 0.9))):
            u = x + m * (p * math.cos(t) - q * math.sin(t)); v = y + m * (p * math.sin(t) + q * math.cos(t)); Lc.append((stroke([(u, v), (u + 0.05, v + 0.14), (u + 0.02, v + 0.3)], 0.022, 2), 0xe4e6b6)); Lc.append((blob(u + 0.02, v + 0.32, 0.05, 0.05, ('fl', x, i), 6), 0xeceebf))
    n1 = painted(k, f, Lc, WI, [(E0, 0.02), (E1, 0.02), (E1, hd - 0.02), (E0, hd - 0.02)])
    # the gable to the south: strokes of blue over black, green spills between, two long bands tumbling across it
    s = Face((a, r1), (b, r1)); D = (4.35, 5.4, 0.12, 2.12); HT = (5.0, 5.45, 3.9, 4.34); hs_ = top(lambda u: TR(a + u) - 0.1, 3.9); wall(k, s, 0, s.len, [(0.0, 5.0, lay)], [D, HT], lo=hs_); wall(k, s, 0, s.len, [(g, 0.0, plaster(GRW, 0x8b847c, 'tsf', 0.8, 0.2))], [])
    BK, NV, TQ, CY, SK, GN, LM, BR, BN, TA, OC = 0x3a4652, 0x477a90, 0x5cc0c6, 0x8de6e0, 0xa8d8f0, 0x84d65c, 0xc4f486, 0x8a6552, 0xb58c6c, 0xe2bfa4, 0xe8d088; M = []
    ED = [(0.02, 0.02), (s.len - 0.02, 0.02), (s.len - 0.02, hs_(s.len) - 0.02), (3.9, hs_(3.9) - 0.02), (0.02, hs_(0) - 0.02)]; M.append((ED, TQ))
    def dash(x, y, l, w, t, c, taper=0.5): u, v = math.cos(t), math.sin(t); M.append(([(x, y), (x + l * u, y + l * v), (x + l * u - v * w * taper, y + l * v + u * w * taper), (x - v * w + u * 0.05, y + u * w + v * 0.05)], c))
    for i in range(46):                                            # (the ground: broad brush strokes on one slant, dark ones towards the ends)
        x, y = -0.6 + s.len * rnd('hx', i), 3.2 * rnd('hy', i); dk = abs(x - 5.0) / 5.4 + 0.55 * (rnd('hd', i) - 0.5); dash(x, y, 0.9 + 1.7 * rnd('hl', i), 0.14 + 0.26 * rnd('hw', i), 0.3 + 0.2 * rnd('ht', i), BK if dk > 0.72 else NV if dk > 0.5 else CY if i % 3 else 0x74d2d4)
    def splash(x, y, rx, ry, t, i):                                # (a ragged spill, a light rim round it and drips off it)
        P = blob(x, y, rx, ry, ('sp', i), 18, t, 0.75); M.append(([(x + (p - x) * 1.13, y + (q - y) * 1.16) for p, q in P], LM)); M.append((P, GN))
        for j in range(3): dash(x + rx * (rnd('sd', i, j) * 1.6 - 0.8), y + ry * (rnd('se', i, j) * 1.4 - 0.7), 0.35 + 0.5 * rnd('sf', i, j), 0.06, 0.35 + 0.3 * rnd('sg', i, j), LM if j % 2 else 0x5fae4c)
    for i, q in enumerate(((1.4, 0.42, 1.25, 0.45, 0.15), (2.15, 2.4, 0.75, 0.55, 0.5), (3.3, 0.85, 0.5, 0.85, 0.3), (5.75, 1.75, 0.55, 0.3, 0.5), (6.7, 2.6, 0.95, 0.42, -0.4), (7.7, 1.2, 0.5, 0.8, 0.4), (9.5, 1.05, 0.85, 0.42, 0.3), (9.9, 0.35, 0.8, 0.3, 0.1))): splash(*q, i)
    for i, (x, y) in enumerate(((0.5, 1.5), (0.9, 2.3), (2.5, 0.3), (5.7, 1.0), (6.9, 0.4), (8.9, 2.0), (9.9, 1.5))):       # (hatching: a sheaf of thin strokes each)
        t = 0.95 + 0.5 * rnd('kt', i)
        for j in range(6): dash(x + 0.09 * j, y + 0.05 * rnd('kj', i, j), 0.4 + 0.5 * rnd('kl', i, j), 0.028, t, BK if i % 3 else NV, 0.3)
    for i in range(14): dash(3.3 + 5.4 * rnd('oc', i), 2.0 + 0.95 * rnd('od', i), 0.42, 0.1, 0.12 if i % 2 else 1.7, OC, 1.0)
    def band(P, w, col, dark, light, lines=3):                       # (cloth tumbling: a rough light rim, a dark line, one side in shade, folds across it)
        M.append(([(x + 0.05 * (rnd('ru', x, y) - 0.5), y + 0.05 * (rnd('rv', x, y) - 0.5)) for x, y in stroke(P, [x + 0.15 for x in w], 3)], 0xf2f5f4)); M.append((stroke(P, [x + 0.05 for x in w], 3), BK)); M.append((stroke(P, w, 3), col))
        off = lambda j, h: (lambda a, b: (P[j][0] - (b[1] - a[1]) / (math.hypot(b[0] - a[0], b[1] - a[1]) or 1) * w[j] * h, P[j][1] + (b[0] - a[0]) / (math.hypot(b[0] - a[0], b[1] - a[1]) or 1) * w[j] * h))(P[max(0, j - 1)], P[min(len(P) - 1, j + 1)])
        M.append((stroke([off(j, -0.3) for j in range(len(P))], [x * 0.3 for x in w], 3), dark)); M.append((stroke([off(j, 0.26) for j in range(len(P))], [x * 0.16 for x in w], 3), light))
        for i in range(lines): t = (i + 0.6) / lines * (len(P) - 1); j = min(len(P) - 2, int(t)); u = t - j; p = [P[j][m] + (P[j + 1][m] - P[j][m]) * u for m in (0, 1)]; e = (P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]); l = math.hypot(*e); nx, ny = -e[1] / l, e[0] / l; h = w[j] * 0.44; g_ = 0.16 + 0.2 * rnd('fo', *p); M.append((stroke([(p[0] - nx * h, p[1] - ny * h), (p[0] - nx * h * 0.4 + g_ * e[0] / l, p[1] - ny * h * 0.4 + g_ * e[1] / l), (p[0] + nx * h * 0.25 + 2 * g_ * e[0] / l, p[1] + ny * h * 0.25 + 2 * g_ * e[1] / l)], [0.05, 0.035, 0.01], 2), BK))
    def hand(x, y, t, col, m=1.0, shoe=False):                       # (a shoe, or a hand with its fingers)
        L = lambda p, q: (x + m * (p * math.cos(t) - q * math.sin(t)), y + m * (p * math.sin(t) + q * math.cos(t))); P = [(-0.2, -0.16), (0.3, -0.2), (0.62, -0.12), (0.66, 0.0), (0.3, 0.14), (-0.16, 0.2)] if shoe else [(-0.2, -0.15), (0.12, -0.2), (0.2, 0.05), (0.08, 0.2), (-0.2, 0.17)]
        if not shoe:
            for i in range(4): u = 0.17 - 0.1 * i; M.append((stroke([L(0.05, u), L(0.28, u + 0.05), L(0.46 - 0.05 * abs(i - 1), u - 0.02)], m * 0.135, 2), BK)); M.append((stroke([L(0.05, u), L(0.28, u + 0.05), L(0.44 - 0.05 * abs(i - 1), u - 0.02)], m * 0.08, 2), col))
        M.append(([L(p * 1.12, q * 1.18) for p, q in P], BK)); M.append(([L(p, q) for p, q in P], col))
    # (one runs off to the left over the door, the other comes down head first on the right)
    band([(3.5, 3.05), (3.3, 2.2), (3.75, 1.25), (3.55, 0.12)], [0.8, 0.92, 0.78, 0.66], 0x93c6e4, 0x4d84ac, 0xcdeaf6); hand(1.35, 0.62, 2.75, BN, 1.05, True); band([(3.45, 3.0), (2.75, 2.35), (2.3, 1.35), (1.55, 0.72)], [0.86, 0.98, 0.7, 0.44], SK, 0x5a93ba, 0xd6f0fa, 4)
    band([(4.05, 2.85), (4.8, 2.62), (5.75, 2.95)], [0.62, 0.72, 0.5], 0x5b8fae, 0x2f5068, 0x9cd0e6); hand(4.05, 2.72, 2.9, TA, 1.0)
    band([(8.5, 2.95), (8.15, 2.3), (7.75, 1.7)], [0.5, 0.62, 0.6], 0x5a6f96, 0x313c56, 0x93a9d0); band([(7.4, 2.9), (7.65, 2.3), (7.75, 1.75)], [0.42, 0.56, 0.5], 0x6d82a8, 0x3a4766, 0xa4b9dd, 2)
    hand(6.05, 2.42, 2.7, TA, 1.0); hand(9.75, 1.1, 0.7, TA, 1.05); band([(6.25, 2.32), (6.85, 2.05), (7.35, 1.55)], [0.26, 0.42, 0.56], BN, 0x6b4a3c, 0xdab592, 2); band([(7.85, 1.75), (7.75, 1.1), (7.95, 0.5)], [0.8, 0.98, 0.72], BN, 0x6b4a3c, 0xdab592); band([(8.0, 0.85), (8.75, 0.6), (9.5, 0.98)], [0.5, 0.42, 0.26], 0xa57d61, 0x563c33, 0xdab592, 2); hand(7.95, 0.2, -1.6, BR, 0.9)
    for i in range(9): x, y, w = 0.4 + 9.4 * rnd('wh', i), 0.7 + 1.9 * rnd('wi', i), 0.5 + 0.7 * rnd('wj', i); M.append((stroke([(x, y), (x + 0.3 * w, y + 0.25), (x + 0.1 * w, y + 0.5), (x + 0.55 * w, y + 0.8)], [0.012, 0.045, 0.035, 0.01], 4), 0xf0f6f6))
    n2 = painted(k, s, [([(x, y * 1.34) for x, y in P] if P is not ED else P, c) for P, c in M], [D, HT], ED)
    for f_, x0, x1, hd_ in ((f, E0, E1, lambda u: hd), (s, 0.0, s.len, hs_)):       # (the joints of the bricks through the paint)
        for i in range(1, 66):
            y = 0.15 * i - 0.004; xs = [x0, x1] if y < hd_((x0 + x1) / 2) and y < min(hd_(x0), hd_(x1)) else None
            if xs is None: xs = [x for x in (x0 + (x1 - x0) * j / 60 for j in range(61)) if hd_(x) > y + 0.02]; xs = [xs[0], xs[-1]] if len(xs) > 3 else None
            if xs:
                for p, q in apart(xs[0], xs[1], [(h[0], h[1]) for h in ((D, HT) if f_ is s else WI) if h[2] < y < h[3]]): f_.rect(k, 'trim', p, q, y, y + 0.008, 0.009, 0x4d5358 if f_ is s else 0x9fae9d)
    door(k, s, D, 0x8d4b41, 0x7a3f38, 0.06, 0.1, 'tsd', style='planks'); s.rect(k, 'lit', 4.72, 5.0, 1.3, 1.75, -0.07, 0xe5e3df); s.block(k, 'wall', 3.85, 5.95, 0, 0.62, 2.62, 2.74, 0x9b958d, 0.02); s.quad(k, 'wall', [(3.7, 0, 0.1), (6.0, 0, 0.1), (6.2, 1.15, -0.02), (3.5, 1.2, -0.02)], 0xaaa49c, (0, 0.1, 1)); s.quad(k, 'wall', [(3.5, 1.2, g), (6.2, 1.15, g), (6.2, 1.15, -0.02), (3.5, 1.2, -0.02)], 0x908a83)
    for x, w, p in ((3.5, -1, 3.7), (6.2, 1, 6.0)): s.quad(k, 'wall', [(x, 1.18, g), (p, 0, g), (p, 0, 0.1), (x, 1.18, -0.02)], 0x98928a, (w, 0, 0))
    T.hollow(k, s, *HT, 0, 0.1, 0x5a4a45); s.rect(k, 'wall', *HT, -0.1, 0x33302f)
    # behind: boards of dark red lying on their edges, doors in them, three climbing ladders; its other gable plain
    e = Face((b, r1), (b, r0)); he = TR(b) - 0.1; DD = [(3.0, 4.0, 0.05, 1.95), (6.3, 7.5, 0.05, 1.95), (10.0, 11.0, 0.05, 1.95)]; wall(k, e, 0.35, e.len - 0.35, [(0.0, he, lap(0x6f4442, 0x54393a, 'te', 0.17, 0.2, 'board'))], DD, d=0.02); wall(k, e, 0, 0.35, [(0.0, he, lay)], []); wall(k, e, e.len - 0.35, e.len, [(0.0, he, lay)], []); wall(k, e, 0, e.len, [(g, 0.0, plaster(GRW, 0x8b847c, 'tef', 0.8, 0.2))], [])
    for i, h in enumerate(DD): door(k, e, h, 0x774642, 0x5f3b3a, 0.08, 0.05, ('te', i), style='planks', d=0.02)
    for x in (12.2, 15.4, 18.4):
        for z in (0, 1.1): e.block(k, 'wall', x + z, x + z + 0.06, 0.05, 0.13, 0.05, he - 0.1, 0x8a96a3, 0.005)
        for j in range(11): e.block(k, 'trim', x + 0.06, x + 1.1, 0.07, 0.11, 0.2 + 0.18 * j, 0.235 + 0.18 * j, 0x9aa6b2, 0.0)
    e.block(k, 'lit', 14.0, 14.8, 0.04, 0.06, 1.2, 1.85, 0xdddcd8, 0.0)
    n = Face((b, r0), (a, r0)); wall(k, n, 0, n.len, [(0.0, 5.0, lay)], [], lo=top(lambda u: TR(b - u) - 0.1, 7.0)); wall(k, n, 0, n.len, [(g, 0.0, plaster(GRW, 0x8b847c, 'tnf', 0.8, 0.2))], [])
    gable_ = dict(over=0.55, eave=0.62, thick=0.12, trim=0x7e5a50, under=0x6d4f47, verge=0.2, seed='tr', gutter=ZINC, col=0xa39d98, old=0x7e7975, amt=0.9)
    # (its ridge runs away from the street: the roof laid in a frame turned a quarter)
    aside2(k, lambda q: gable(q, r0, r1, -b, -a, TR(b), TR(a), 1.9, 4.95, 'eternit', ends=(True, True), **gable_))
    chimney(k, -3.4, 4.6, 0.75, 0.6, 4.1, 5.5, 0xd5ccbe, 0x8f8a84, 'brick')
    for f_, x, ye in ((f, 20.15, TR(a - 0.62)), (e, 0.3, TR(b + 0.62)), (e, 20.0, TR(b + 0.62))): spout2(k, f_, x, ye - 0.06, TK.ground(*f_.at(x, 0.4, 0)[:2]), d=0.68)
    print('painted', n1, n2)


def aside2(k, fn):
    """fn builds with its first way along r and its second to the west (-s): laid into this frame."""
    q = S.Kit(); q.parts = {p: [] for p in k.parts}; fn(q); P = lambda v: (-v[1], v[0], v[2]); W = lambda o: (-o[1], o[0], o[2])
    for p, parts in q.parts.items():
        for kind, geo, col, *rest in parts:
            if kind == 'smooth': k.parts[p].append((kind, ([P(v) for v in geo[0]], geo[1], [W(o) for o in geo[2]]), col))
            elif kind == 'box': a, b, c, d, e, g = geo; k.parts[p].append((kind, (-d, -c, a, b, e, g), col, *rest))
            else: k.parts[p].append((kind, [[P(v) for v in x] for x in geo], col, W(rest[0])))


# ================================================================== the yard: the bicycles' shelter, the notices' frame, the stones on the lawns
YARD = At(G, (-8483.8, 13495.4), (0.9961, -0.0886), 47.0)              # (the shelter's middle, on the forecourt's south edge)


def shelter(k):
    """Sheets of ribbed plastic in a frame of steel, open to the forecourt."""
    a, b, r0, r1, STEEL_, PLAST = -2.5, 2.5, -1.15, 1.1, 0x8d9296, 0xb4bdc0; g = lambda s, r: YARD.ground(s, r); y = max(g(s, r) for s in (a, b) for r in (r0, r1)); H = lambda r: y + 2.15 + 0.09 * (r - r0)
    for s in (a, -0.85, 0.85, b):
        for r in (r0, r1): post(k, 'trim', s, r, g(s, r) - 0.2, H(r), 0.06, STEEL_)
        beam(k, 'trim', (s, r0, H(r0) - 0.06), (s, r1, H(r1) - 0.06), 0.05, 0.06, STEEL_)
    for f, n in ((Face((b, r1), (a, r1)), 3), (Face((a, r0), (a, r1)), 2), (Face((b, r1), (b, r0)), 2)):
        for d, o in ((0.02, 1), (-0.02, -1)): f.quad(k, 'wall', [(0.03, d, y + 0.18), (f.len - 0.03, d, y + 0.18), (f.len - 0.03, d, y + 2.05), (0.03, d, y + 2.05)], shade(PLAST, 1 if o > 0 else 0.86), (0, o, 0))
        for i in range(round(f.len / 0.2)): f.block(k, 'trim', 0.1 + i * 0.2, 0.125 + i * 0.2, 0.02, 0.035, y + 0.18, y + 2.05, shade(PLAST, 0.9), 0.0)
        for q in (0.18, 1.1, 2.03): f.block(k, 'trim', 0, f.len, 0.02, 0.055, y + q, y + q + 0.05, STEEL_, 0.0)
    R0, R1 = r0 - 0.35, r1 + 0.2; quad(k, 'wall', [(a - 0.2, R1, H(R1) + 0.05), (b + 0.2, R1, H(R1) + 0.05), (b + 0.2, R0, H(R0) + 0.05), (a - 0.2, R0, H(R0) + 0.05)], 0xa4adb0, (0, 0, 1)); quad(k, 'wall', [(a - 0.2, R0, H(R0)), (b + 0.2, R0, H(R0)), (b + 0.2, R1, H(R1)), (a - 0.2, R1, H(R1))], 0x767d80, (0, 0, -1))
    for p, q in (((a - 0.2, R0), (b + 0.2, R0)), ((b + 0.2, R0), (b + 0.2, R1)), ((b + 0.2, R1), (a - 0.2, R1)), ((a - 0.2, R1), (a - 0.2, R0))): quad(k, 'trim', [(*p, H(p[1]) - 0.01), (*q, H(q[1]) - 0.01), (*q, H(q[1]) + 0.06), (*p, H(p[1]) + 0.06)], STEEL_, (p[1] - q[1], q[0] - p[0], 0) if p[1] != q[1] else (0, -1 if p[1] == R0 else 1, 0))
    for i in range(9): x = a + 0.5 + i * 0.5; tube(k, [(x, 0.75, g(x, 0.75)), (x, 0.75, g(x, 0.75) + 0.42), (x, 0.25, g(x, 0.25) + 0.42), (x, 0.25, g(x, 0.25))], 0.018, 0x6f757a, 5)


def frame_(k):
    """A frame of orange pipes with a sheet across its top."""
    o = At(G, (-8503.6, 13506.2), (-0.12, 0.993), 47.0); g = [k.ground(s, 0) for s in (-1.5, 1.5)]
    for s, y in zip((-1.5, 1.5), g): tube(k, [(s, 0, y - 0.2), (s, 0, max(g) + 2.35)], 0.045, 0xd9824a, 8)
    f = Face((-1.5, 0.03), (1.5, 0.03)); f.block(k, 'wall', 0.03, 2.97, -0.06, 0.0, max(g) + 1.2, max(g) + 2.3, 0xe08a52, 0.01)


def rocks(*Q):
    def fn(k):
        for i, (s, r, R, col, flat) in enumerate(Q): stone(k, (s, r), k.ground(s, r), R, ('rk', s, i), col, flat)
    return fn


# ================================================================== the ball court: boards low round it, higher at its ends, nets over them
GV = Ground('valjak', (-8379.2, 13587.1), (0.1903, 0.9817), 43.5)
KV = At(GV, (-8379.2, 13587.1), (0.1903, 0.9817), 43.5)                # (s to the south, r to the west; 0 its middle)
CW, CL = 7.6, 15.7


def flat_(k, layers, edge, lift=0.03, grid=2.0, to='wall'):
    """Painted ground: outlines one over the other as `painted` has them, one sheet of triangles laid on the ground."""
    V, E_, F_, C = [], [], [], []
    for P, c in [(edge, None), *layers]:
        if sum(P[j - 1][0] * P[j][1] - P[j][0] * P[j - 1][1] for j in range(len(P))) < 0: P = P[::-1]
        i = len(V); V += [Vector(p) for p in P]; F_.append(list(range(i, len(V)))); C.append(c)
    a, b, c0, c1 = min(p[0] for p in edge), max(p[0] for p in edge), min(p[1] for p in edge), max(p[1] for p in edge)
    for i in range(1, round((c1 - c0) / grid)): r = c0 + grid * i; E_.append((len(V), len(V) + 1)); V += [Vector((a, r)), Vector((b, r))]
    for i in range(1, round((b - a) / 4)): s = a + 4 * i; E_.append((len(V), len(V) + 1)); V += [Vector((s, c0)), Vector((s, c1))]
    v, _, tri, _, _, of = delaunay_2d_cdt(V, E_, F_, 0, 1e-4)
    for t, o in zip(tri, of):
        if 0 not in o: continue
        c = C[max(o)]; P = [v[i] for i in t]; A = sum(P[i].x * P[(i + 1) % 3].y - P[(i + 1) % 3].x * P[i].y for i in range(3))
        if not c or abs(A) < 1e-5: continue
        quad(k, to, [(p.x, p.y, k.ground(p.x, p.y) + lift) for p in P], [shade(c, 0.96 + 0.08 * noise('ct', p.x / 1.7, p.y / 1.3)) for p in P], (0, 0, 1))


def arc(cx, cy, r, a0, a1, w, n=20):
    P = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]; return stroke(P, w, 1)


def court(k):
    GR, OR, WH, YE, APR = 0x79c07c, 0xe08c66, 0xf1eee8, 0xf0d470, 0xb9b4ad; R_ = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]; L = [(R_(-CL, CL, -CW, CW), GR), (R_(-11.9, 11.9, -5.5, 5.5), OR)]
    def line(a, b, w=0.07, c=WH): L.append((R_(min(a[0], b[0]) - w / 2, max(a[0], b[0]) + w / 2, min(a[1], b[1]) - w / 2, max(a[1], b[1]) + w / 2), c))
    for q in (-1, 1): L.append((arc(q * CL, 0, 6.0, 90 if q < 0 else 90, -90 if q < 0 else 270, 0.09), YE))
    for r in (-5.45, -4.1, 4.1, 5.45): line((-11.85, r), (11.85, r))
    for s in (-11.85, 11.85): line((s, -5.45), (s, 5.45))
    for s in (-6.4, 6.4): line((s, -4.1), (s, 4.1))
    line((-6.4, 0), (6.4, 0)); line((0, -CW), (0, CW))
    for s in (-CL + 0.4, CL - 0.4): line((s, -CW), (s, CW), 0.07, YE)
    flat_(k, L + [(R_(-CL - 0.9, -CL, -CW - 0.9, CW + 0.9), APR), (R_(CL, CL + 0.9, -CW - 0.9, CW + 0.9), APR), (R_(-CL, CL, -CW - 0.9, -CW), APR), (R_(-CL, CL, CW, CW + 0.9), APR)], R_(-CL - 0.55, CL + 0.55, -CW - 0.9, CW + 0.9))
    BD, BDO, PO = 0x8a5049, 0x6f403c, 0x9ba2a8; G0 = lambda s, r: k.ground(s, r)
    # the boards: six low ones all round, on up to twice a man's waist at the corners, the ends' middles closed to the top
    def run(f, h0, spans, n0=6):
        m = max(1, round(f.len / 2.45)); X = [f.len * i / m for i in range(m + 1)]
        for i, x in enumerate(X): p = f.at(x, -0.06, 0); y = G0(p[0], p[1]); tall = any(a - 0.1 <= x <= b + 0.1 for a, b, _ in spans); post(k, 'trim', p[0], p[1], y - 0.2, y + 3.02, 0.06, PO)
        for i, (a, b) in enumerate(zip(X, X[1:])):
            q = f.at((a + b) / 2, 0, 0); y = G0(q[0], q[1]) + 0.05; t = max([h for c, d, h in spans if c < (a + b) / 2 < d], default=0)
            u, v = f.at(a + 0.012, 0, 0), f.at(b - 0.012, 0, 0); bx = [min(u[0], v[0]), max(u[0], v[0]), min(u[1], v[1]), max(u[1], v[1])]; o = 0 if bx[1] - bx[0] < 0.01 else 2; bx[o] -= 0.02; bx[o + 1] += 0.02      # (seen from both sides)
            for j in range(max(n0, t)): k.box('trim', *bx, y + 0.172 * j, y + 0.172 * j + 0.145, shade(BD if j < n0 else 0x7c4a45, 0.9 + 0.2 * rnd('cb', round(p[0]), round(p[1]), i, j)))
    e = CL + 0.08; w = CW + 0.08
    run(Face((-e, w), (e, w)), 0, [(0, 7.0, 13), (2 * e - 7.0, 2 * e, 13)]); run(Face((e, -w), (-e, -w)), 0, [(0, 7.0, 13), (2 * e - 7.0, 2 * e, 13)])
    for q in (-1, 1):
        for a, b in ((-w, -3.3), (3.3, w)): run(Face((q * e, b), (q * e, a)) if q < 0 else Face((q * e, a), (q * e, b)), 0, [(0, 9, 13)])
        # (its middle: boards to the top in and out, the goal's mouth in white pipes before them, a basket over it)
        f = Face((q * (e + 0.05), 3.3), (q * (e + 0.05), -3.3)) if q > 0 else Face((q * (e + 0.05), -3.3), (q * (e + 0.05), 3.3)); y = G0(q * e, 0) + 0.05
        for z in (-3.3, 0, 3.3): post(k, 'trim', q * e, z, y - 0.25, y + 3.05, 0.09, PO)
        for j in range(17): c = shade(BD, 0.88 + 0.22 * rnd('ce', q, j)); k.box('trim', q * e - 0.03, q * e + 0.03, -3.3, 3.3, y + 0.176 * j, y + 0.176 * j + 0.15, c)
        s = q * (CL - 0.12); tube(k, [(s, -1.55, y), (s, -1.55, y + 2.06), (s, 1.55, y + 2.06), (s, 1.55, y)], 0.045, 0xf0eee9, 6)
        s = q * (CL - 1.25); k.box('wall', s - 0.02, s + 0.02, -0.9, 0.9, y + 2.86, y + 3.86, 0xefeeea); [k.box('trim', s - q * 0.03 - 0.005, s - q * 0.03 + 0.005, a, b, y + c, y + d, 0xd07052) for a, b, c, d in ((-0.3, 0.3, 3.08, 3.12), (-0.3, 0.3, 3.5, 3.54), (-0.3, -0.26, 3.08, 3.54), (0.26, 0.3, 3.08, 3.54))]
        for z in (-0.35, 0.35): beam(k, 'trim', (q * e, z, y + 2.95), (s + q * 0.02, z, y + 3.1), 0.05, 0.05, PO); beam(k, 'trim', (q * e, z, y + 2.95), (s + q * 0.02, z, y + 3.65), 0.04, 0.04, PO)
        o = s - q * 0.42; tube(k, [(o + 0.23 * math.cos(math.radians(i * 36)), 0.23 * math.sin(math.radians(i * 36)), y + 3.05) for i in range(11)], 0.012, 0xe07a4a, 5); k.box('trim', min(s, s - q * 0.2), max(s, s - q * 0.2), -0.05, 0.05, y + 3.03, y + 3.07, 0xe07a4a)
    # four masts with two lamps each, turned to it
    for s in (-8.0, 8.0):
        for q in (-1, 1):
            r = q * 10.0; y = G0(s, r); tube(k, [(s, r, y - 0.2), (s, r, y + 4.2)], 0.07, 0xb4bac0, 8); tube(k, [(s, r, y + 4.2), (s, r, y + 8.0)], 0.05, 0xb4bac0, 6); k.box('trim', s - 0.55, s + 0.55, r - 0.03, r + 0.03, y + 7.95, y + 8.01, 0xa4abb1)
            for a in (-0.5, 0.12): quad(k, 'lit', [(s + a, r - q * 0.36, y + 7.93), (s + a + 0.38, r - q * 0.36, y + 7.93), (s + a + 0.38, r - q * 0.02, y + 7.99), (s + a, r - q * 0.02, y + 7.99)], 0xe9ebe6, (0, -q * 0.2, -1)); k.box('trim', s + a, s + a + 0.38, min(r - q * 0.36, r), max(r - q * 0.36, r), y + 8.0, y + 8.09, 0x6d7479)


def goal(w, h, deep, mesh=0.0, col=0xeeece6):
    """A goal: its mouth along s, its net's frame behind it (away from +r)."""
    def fn(k):
        a, b = -w / 2, w / 2; g = lambda s, r: k.ground(s, r)
        tube(k, [(a, 0, g(a, 0) - 0.1), (a, 0, g(a, 0) + h), (b, 0, g(b, 0) + h), (b, 0, g(b, 0) - 0.1)], 0.055, col, 8)
        for s in (a, b): tube(k, [(s, 0, g(s, 0) + h), (s, -deep * 0.45, g(s, 0) + h - 0.05), (s, -deep, g(s, -deep) + 0.03), (s, 0, g(s, 0) + 0.03)], 0.03, col, 6)
        tube(k, [(a, -deep, g(a, -deep) + 0.03), (b, -deep, g(b, -deep) + 0.03)], 0.03, col, 6)
        if mesh:                                                   # (the net: cords down its back and along it)
            back = lambda s, t: (s, -deep * (0.45 * t / 0.4 if t < 0.4 else 0.45 + 0.55 * (t - 0.4) / 0.6), g(s, 0) + h - (0.05 * t / 0.4 if t < 0.4 else 0.05 + (h - 0.1) * (t - 0.4) / 0.6))
            for i in range(1, round(w / mesh)): s = a + mesh * i; tube(k, [back(s, t) for t in (0, 0.4, 0.7, 1.0)], 0.009, 0xdedcd6, 3)
            for j in range(1, round((h + deep * 0.5) / mesh)): t = j * mesh / (h + deep * 0.5); tube(k, [back(s, t) for s in (a, 0, b)], 0.009, 0xdedcd6, 3)
            for s in (a, b):
                for j in range(1, 6): r = -deep * j / 6; y = g(s, r); tube(k, [(s, r, y + 0.03), (s, r, y + (h if -r < deep * 0.45 else h * (1 + r / deep) / 0.55) - 0.05)], 0.009, 0xdedcd6, 3)
    return fn


OUTG = At(GV, KV.xz(17.2, 0.0), (0.9817, -0.1903), 43.5)               # (one that stands outside its south end, turned to the lawn)
KW, KM, KC = along(K, WW, WN), along(K, -21.0, -18.5), along(K, -6.5, -24.4)
KOOL = [*split('laas', KW, aside(west, WW, WN), (-1.0, 16.6, 34.4), (-17.5, 0.8), 4.0), unit('trepp', K, stair, (-44.5, 19.8, 1.0), (-54, -37, 14, 26)), unit('keerd', K, spiral, (-36.0, -19.8, 1.5), (-41, -30, -23, -17)),
        *split('esi', K, front, (-39.5, -26.4, -13.5, -0.5, 13.6), (3.8, 18.0), 4.5), *split('tiib', KM, aside(wing, -21.0, -18.5), (-0.8, 12.6, 26.0, 36.6), (-15.2, 0.8), 5.0), unit('vahe', K, link, (-25.9, 1.4, 1.5), (-31, -20, -6, 7)),
        *split('sookla', KC, aside(canteen, -6.5, -24.4), (-0.8, 15.4, 31.5), (-20.2, 0.6), 1.5)]
YARDS = [unit('varju', YARD, shelter, (0, 0, 1.2), (-5, 5, -4, 4)), unit('teadet', At(G, (-8503.6, 13506.2), (-0.12, 0.993), 47.0), frame_, (0, 0, 1.2), (-3, 3, -2, 2)), unit('kivi', At(G, (-8436.2, 13416.0), T0, 47.0), rocks((0, 0, 0.62, 0xaaa29a, 0.95), (0.75, 0.35, 0.22, 0x9a938c, 0.8)), (0, 0, 0.4), (-2, 2, -2, 2)),
         unit('kivi2', At(G, (-8490.5, 13478.3), T0, 47.0), rocks((0, 0, 0.7, 0x77747a, 0.9)), (0, 0, 0.4), (-2, 2, -2, 2))]
VALJAK = [unit('valjak', KV, court, (0, 0, 1.5), (-20, 20, -12, 12), low=-0.4), unit('varav', OUTG, goal(3.0, 2.05, 1.15, 0.24), (0, -0.5, 1), (-3, 3, -3, 3), low=-0.4)]
SAAL = [*split('saal', KS, hall, (12.6, 24.4, 37.2, 50.4), (0.2, 34.0), 2.5), unit('alajaam', KS, substation, (55.1, -15.2, 0.8), (51, 59, -21, -10))]
TOOKODA = [unit('tookoda', TK, workshop, (-0.4, -0.3, 1.2), (-9, 9, -13, 13), low=-1.0)]
# ---------------------------------------------------------------------------------------------------- the sports field by it: read off the 2024 air photo
GS = Ground('staadion', (-8456.0, 13587.0), (0.1636, 0.9865), 43.0); FT = (0.1636, 0.9865)                                          # (the way the field runs, to the south)
LAP = [(-8481.3, 13550.0), (-8479.3, 13544.0), (-8475.0, 13538.0), (-8468.7, 13534.1), (-8461.0, 13532.7), (-8453.0, 13534.5), (-8446.3, 13539.2), (-8442.0, 13545.5), (-8440.5, 13550.0), (-8435.7, 13580.0), (-8430.9, 13610.0), (-8429.2, 13621.3),
       (-8429.3, 13626.7), (-8430.7, 13632.0), (-8433.7, 13637.3), (-8438.3, 13641.3), (-8444.0, 13643.0), (-8450.0, 13643.0), (-8456.7, 13641.3), (-8462.0, 13637.7), (-8466.7, 13632.7), (-8469.2, 13628.0), (-8472.3, 13610.0), (-8477.2, 13580.0), (-8481.3, 13550.0)]


def lap_(P, w, step=2.0, name='rada'):
    """A running track of crushed brick laid on the ground: its middle's points, its width; in units of some 24 m."""
    L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    def at(d):
        i = min(max(j for j in range(len(P)) if L[j] <= d + 1e-6), len(P) - 2); t = (d - L[i]) / (L[i + 1] - L[i]); return P[i][0] + t * (P[i + 1][0] - P[i][0]), P[i][1] + t * (P[i + 1][1] - P[i][1])
    n = round(L[-1] / step); Q = [at(L[-1] * i / n) for i in range(n + 1)]; shut = math.dist(P[0], P[-1]) < 0.1; Q = [Q[i] if 0 < i < n else Q[i] for i in range(n + 1)]; N = []
    for i in range(n + 1):
        a, b = Q[i - 1 if i else (n - 1 if shut else 0)], Q[i + 1 if i < n else (1 if shut else n)]; l = math.dist(a, b); N.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
    out, m = [], max(1, round(L[-1] / 24))
    for j in range(m):
        i0, i1 = round(n * j / m), round(n * (j + 1) / m); a, b = Q[i0], Q[i1]; l = math.dist(a, b); f = At(GS, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((b[0] - a[0]) / l, (b[1] - a[1]) / l), 43.0)
        def fn(k, f=f, i0=i0, i1=i1):
            def pt(i, u):
                x, z = Q[i][0] + N[i][0] * u, Q[i][1] + N[i][1] * u; dx, dz = x - f.O[0], z - f.O[1]; s, r = dx * f.t[0] + dz * f.t[1], -dx * f.t[1] + dz * f.t[0]
                return (s, r, k.ground(s, r) + 0.05), shade(0xcb977d, 0.93 + 0.12 * noise('rd', x / 1.3, z / 1.3) + (0.05 if abs(u) < 0.6 else 0))
            U = [-w / 2, -w / 4, 0, w / 4, w / 2]
            for i in range(i0, i1):
                for u, v in zip(U, U[1:]):
                    q = [pt(i, u), pt(i + 1, u), pt(i + 1, v), pt(i, v)]; quad(k, 'wall', [p for p, _ in q], [c for _, c in q], (0, 0, 1))
        out.append(unit(f'{name}{j}', f, fn, (0, 0, 1), (-16, 16, -9, 9), low=-2.0))
    return out


def sand(k):
    """The beach volleyball court: sand, two posts and the net."""
    flat_(k, [([(-8.9, -6.1), (8.9, -6.2), (9.0, 6.1), (-8.8, 6.2)], 0xe6d6b8)], [(-9.2, -6.5), (9.2, -6.5), (9.2, 6.5), (-9.2, 6.5)], 0.05)
    y = k.ground(0, 0)
    for r in (-5.2, 5.2): tube(k, [(0, r, y - 0.2), (0, r, y + 2.5)], 0.05, 0xd9dde0, 8)
    for h, t in ((2.4, 0.07), (1.5, 0.05)): k.box('trim', -0.01, 0.01, -5.15, 5.15, y + h - t, y + h, 0xf2efe8)
    for i in range(1, 26): r = -5.15 + 10.3 * i / 26; k.box('trim', -0.006, 0.006, r - 0.006, r + 0.006, y + 1.48, y + 2.36, 0x5a5f66)
    for j in range(1, 4): k.box('trim', -0.006, 0.006, -5.15, 5.15, y + 1.48 + 0.22 * j - 0.006, y + 1.48 + 0.22 * j + 0.006, 0x5a5f66)


def seat(k):
    """The bench by the track: two dark posts, a seat and a back of orange boards, a bin at its end."""
    y = k.ground(0, 0)
    for s in (-1.0, 1.0): post(k, 'trim', s, 0, y - 0.2, y + 1.28, 0.1, 0x4a474c); k.box('trim', s - 0.035, s + 0.035, 0.05, 0.5, y + 0.36, y + 0.42, 0x4a474c); k.box('trim', s - 0.035, s + 0.035, 0.42, 0.49, y - 0.1, y + 0.37, 0x4a474c)
    for a in (0.08, 0.22, 0.36): k.box('trim', -1.12, 1.12, a, a + 0.115, y + 0.42, y + 0.46, 0xd97f5c)
    for h in (0.66, 0.84): k.box('trim', -1.12, 1.12, 0.05, 0.09, y + h, y + h + 0.13, 0xdc8460)
    k.box('trim', -1.52, -1.2, -0.02, 0.3, y + 0.3, y + 0.82, 0xd8d6d0); post(k, 'trim', -1.36, 0.14, y - 0.2, y + 0.3, 0.06, 0x4a474c)


STAADION = [*lap_(LAP, 4.3), *lap_([(-8484.5, 13538.4), (-8482.0, 13551.5)], 2.9, name='sprint'), *lap_([(-8469.2, 13628.0), (-8468.2, 13640.0)], 2.6, name='lopp'), unit('liiv', At(GS, (-8423.95, 13538.7), (0.158, 0.9874), 43.0), sand, (0, 0, 1), (-10, 10, -7, 7), low=-2.0),
            unit('varav1', At(GS, (-8457.8, 13581.0), (FT[1], -FT[0]), 43.0), goal(5.0, 2.05, 1.3, 0.3), (0, 0, 1), (-4, 4, -4, 4), low=-2.0), unit('varav2', At(GS, (-8451.2, 13620.6), (-FT[1], FT[0]), 43.0), goal(5.0, 2.05, 1.3, 0.3), (0, 0, 1), (-4, 4, -4, 4), low=-2.0),
            unit('pink', At(GS, (-8488.4, 13581.4), (-FT[0], -FT[1]), 43.0), seat, (0, 0, 0.8), (-3, 3, -2, 2), low=-2.0)]

FILES = {'kool': KOOL + YARDS, 'valjak': VALJAK, 'staadion': STAADION, 'saal': SAAL, 'tookoda': TOOKODA}
if os.environ.get('ONLY'): FILES = {n: u for n, u in FILES.items() if n in os.environ['ONLY'].split(',')}

if __name__ == '__main__':
    for name, units in FILES.items(): S.main(units, f'lm-{name}')
