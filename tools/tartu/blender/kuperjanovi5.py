"""The white house of the 1930s on the corner of Kuperjanovi and Veski in Blender (Martin, 23 Dec 2026, with a street view of June
2026: "veski end turn. the house has some reflection issues. they go over the windows"), for the page with TOOME_PREVIEW alone
(?city=tartu&fin=1), set down by src/world/tartu/landmarks.js. The house built by hand (src/world/kuperjanovi.js) stands where
this file does not come, and on the plain page.

    /path/to/python-with-bpy tools/tartu/blender/kuperjanovi5.py [--samples 48] [--only front]

Measured: walls, bays, balconies, eaves and roof from the Land Board's low laser flight of 2024 (sheet 473658), where the
windows, portholes, skylights and chimneys are from its slanted air photos of 2023 and 2024, the corner, its frames, ledges and
railings after Martin's street view.

Frame: u along Kuperjanovi from the garden to the junction, y 0 at world 31.4 (the pavement before its middle), v out to the
street, 0 the map's own wall. The house stands 0.3 m behind it (0.45 in the scan), and what stands out from it is over 3 m up.
"""
import math

import street as S
from street import pipe, shade

from landmarks import PIECES, Face, hollow, mould, panes_on, plain, quad, rnd, sky

LIME, LEDGE, DARK, DARKER, WOOD, DOOR = 0xe9e8e4, 0xf2f0ec, 0x7b7170, 0x5d5557, 0x7d4a38, 0x9a6040
ROOF, EDGE, ZINC, RAIL, SLAB = 0xa3a8b6, 0x868b9a, 0xa7a9b3, 0x9498a2, 0xd3d0cd
VF, VB, UE = -0.3, -14.35, -14.45                                # the front's wall, the yard's, the gable's
WA, WB = (15.49, -1.02), (13.07, -14.35)                         # the wall to the junction: a point of its line and its end by the yard
G1, F1, F2, TOP, ATT = 3.25, 3.5, 6.75, 10.12, 11.52             # over the shops, the two floors, the bays' top, under the eaves
CU, RB = 14.1, 2.15                                              # the round bay: its middle's u and its radius


def fillet(p, a, b, r, n):
    """The corner at p between the way in from a and the way out to b, rounded."""
    d = lambda q: ((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q)); x, y = d(a), d(b)
    h = math.acos(max(-1, min(1, x[0] * y[0] + x[1] * y[1]))) / 2; t = r / math.tan(h); m = ((x[0] + y[0]) / 2, (x[1] + y[1]) / 2); L = math.hypot(*m); c = (p[0] + m[0] / L * r / math.sin(h), p[1] + m[1] / L * r / math.sin(h))
    s, e = (p[0] + x[0] * t, p[1] + x[1] * t), (p[0] + y[0] * t, p[1] + y[1] * t)
    a0, a1 = math.atan2(s[1] - c[1], s[0] - c[0]), math.atan2(e[1] - c[1], e[0] - c[0])
    while a1 - a0 > math.pi: a1 -= 2 * math.pi
    while a1 - a0 < -math.pi: a1 += 2 * math.pi
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


wl = lambda v, o=0.0: WA[0] + (v - WA[1]) * (WA[0] - WB[0]) / (WA[1] - WB[1]) + o             # the west wall's u at v
def round_corner(o, r, n=8):
    """The house's own corner to the junction, o out of its walls."""
    v = VF + o; p = (wl(v, o * 1.02), v); return fillet(p, (0, v), (wl(-9, o * 1.02), -9), r, n)


def bay_path(o=0.0, n=0):
    """The round bay over the shops: from the front's wall round to where its side meets the wall to the junction."""
    c, r = (CU, VF - RB), RB + o; A0, A1 = math.pi / 2, math.radians(-14)
    if n: return [(c[0] + r * math.cos(A0 + (A1 - A0) * i / n), c[1] + r * math.sin(A0 + (A1 - A0) * i / n)) for i in range(n + 1)]
    return c, r, A0, A1


def window(k, f, s0, s1, y0, y1, n, seed, deep=0.14, lit=0.1, d=0.0, col=LIME, sill=True, shares=None):
    """A brown-framed window in the render, n casements across."""
    hollow(k, f, s0, s1, y0, y1, d, deep, shade(col, 0.97), sill=LEDGE)
    us = [s0 + (s1 - s0) * x for x in (shares or [i / n for i in range(n + 1)])]
    panes_on(k, f, us, [y0, y1], d - deep, WOOD, sky(seed, lit, (0xc08a68, 0xffdcae), tone=0x55648a), w=0.1, t=0.055, edge=0.085)
    if sill: f.block(k, 'wall', s0 - 0.05, s1 + 0.05, d - 0.02, d + 0.06, y0 - 0.05, y0, LEDGE, 0.01)


def porthole(k, f, s, y, r=0.27, d=0.0):
    ring = lambda q, z, m=16: [f.at(s + q * math.cos(2 * math.pi * i / m), z, y + q * math.sin(2 * math.pi * i / m)) for i in range(m)]
    A, B, C, D = ring(r + 0.13, d + 0.004), ring(r + 0.11, d + 0.045), ring(r + 0.02, d + 0.045), ring(r - 0.06, d + 0.03)
    for i in range(16):
        j, m = (i + 1) % 16, 2 * math.pi * (i + 0.5) / 16
        k.parts['wall'].append(('quads', [[A[i], A[j], B[j], B[i]]], LEDGE, f.out(math.cos(m), 1, math.sin(m)))); k.parts['wall'].append(('quads', [[B[i], B[j], C[j], C[i]]], LEDGE, f.out(0, 1, 0))); k.parts['wall'].append(('quads', [[C[i], C[j], D[j], D[i]]], WOOD, f.out(0, 1, 0)))
    k.parts['glass'].append(('quads', [D], 0x5b6a90, f.out(0, 1, 0)))


def balcony(k, pts, y, back=()):
    """A slab with an eased edge and its railing of level pipes; pts its outer edge from wall to wall, seen from outside left to right."""
    k.parts['wall'].append(('quads', [[(u, v, y) for u, v in pts]], shade(SLAB, 0.94), (0, 0, 1))); k.parts['wall'].append(('quads', [[(u, v, y - 0.2) for u, v in pts]], shade(LIME, 0.9), (0, 0, -1)))
    mould(k, pts, [(0.0, y - 0.2), (0.0, y - 0.13), (0.05, y - 0.1), (0.05, y - 0.02), (0.02, y), (0.0, y)], LEDGE)
    c = [(sum(p[0] for p in pts) / len(pts)), (sum(p[1] for p in pts) / len(pts))]
    q = [(u + (c[0] - u) * 0.035, v + (c[1] - v) * 0.09) for u, v in pts]
    for h, r in ((0.98, 0.026), (0.76, 0.014), (0.55, 0.014), (0.34, 0.014), (0.13, 0.014)): pipe(k, [(u, v, y + h) for u, v in q], r, 5 if r > 0.02 else 4, RAIL, 'wall')
    for a, b in zip(q, q[1:]):
        n = max(1, round(math.dist(a, b) / 1.05))
        for i in range(n + (b == q[-1])):
            u, v = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; pipe(k, [(u, v, y - 0.02), (u, v, y + 0.98)], 0.02, 5, RAIL, 'wall')


def glass_door(k, f, s0, s1, y0, y1, seed, deep=0.12):
    hollow(k, f, s0, s1, y0, y1, 0.0, deep, LIME, sill=SLAB)
    panes_on(k, f, [s0, s1], [y0, y0 + 0.62, y1], -deep, WOOD, lambda i, j: ('wall', shade(WOOD, 1.1), None) if j == 0 else sky(seed, 0.1, tone=0x4e5d82)(i, j), w=0.09, t=0.05, edge=0.09)


def shop(k, f, s0, s1, y0, seed, posts=2, lit=0.75, top=2.85):
    """A shop's window in the dark ground floor: a wooden frame, lit from inside."""
    hollow(k, f, s0, s1, y0, top, 0.0, 0.16, DARK, sill=shade(DARK, 1.15))
    us = [s0 + (s1 - s0) * i / posts for i in range(posts + 1)]
    on = lambda i, j: ('lit', shade(0x4a3530, 0.8 + 0.4 * rnd(seed, i)), shade(0xe2ae80, 0.75 + 0.25 * rnd(seed, i))) if rnd(seed, i, 'l') < lit else ('glass', 0x3f4860, 0x66749c)
    panes_on(k, f, us, [y0, top], -0.16, WOOD, on, w=0.08, t=0.06, edge=0.1)


def entrance(k, f, s0, s1, y0, col=DOOR, leaves=1, top=2.55, deep=0.5):
    """A door deep in the wall, a light over it."""
    hollow(k, f, s0, s1, y0, top, 0.0, deep, shade(DARK, 0.92), sill=0x9a948f)
    f.rect(k, 'wall', s0, s1, y0, top, -deep, shade(col, 0.8)); w = (s1 - s0) / leaves
    for i in range(leaves):
        a, b = s0 + w * i + 0.06, s0 + w * (i + 1) - 0.06
        for c, e in ((y0 + 0.08, y0 + 0.72), (y0 + 0.82, y0 + 1.3)): f.block(k, 'wall', a, b, -deep, -deep + 0.03, c, e, shade(col, 1.06), 0.02)
        f.rect(k, 'lit', a + 0.04, b - 0.04, y0 + 1.42, top - 0.14, -deep + 0.012, 0xc79a74)
        x = b - 0.04 if i == 0 else a + 0.04; pipe(k, [f.at(x, -deep + 0.02, y0 + 1.02), f.at(x, -deep + 0.07, y0 + 1.02), f.at(x - 0.1 * (1 if i == 0 else -1), -deep + 0.07, y0 + 1.02)], 0.012, 4, 0xc8c4c0, 'wall')


BAYS, BALC = ((-7.3, -3.95), (3.9, 7.2)), ((-10.25, -7.3), (7.2, 10.15))
GR = lambda u: 0.2 - 0.0104 * (u + 14.45)                        # the pavement along the front
FLOOR = [[(-20, VF - 0.2, 0.25), (20, VF - 0.2, -0.13), (20, 9, -0.13), (-20, 9, 0.2)], [(12, -1, -0.02), (26, -1, -0.05), (26, -18, -0.05), (12, -18, 0.0)]]
EAVE = [(0, ATT), (0.3, ATT + 0.02), (0.3, ATT + 0.1), (0.36, ATT + 0.12), (0.38, ATT + 0.24), (0.32, ATT + 0.25), (0.28, ATT + 0.2)]


def ku_front(k):
    """Along Kuperjanovi: the shops, two floors with a box bay and a stack of balconies to each side of the middle, portholes under the eaves."""
    k.at, k.low, k.floor = (0.0, 6.0, 0.0), -1.2, FLOOR
    f = Face((UE, VF), (CU, VF)); s = lambda u: u - UE; L = f.len
    # ---- the ground floor
    shops = [(-13.75, -11.35, 2), (-10.1, -8.75, 1), (-6.95, -4.3, 3), (-2.75, -0.45, 2), (0.45, 2.75, 2), (4.25, 6.85, 3), (8.8, 10.4, 1), (11.1, 13.5, 2)]
    doors = [(-8.35, -7.3), (-3.75, -2.95), (7.35, 8.4), (3.0, 3.75)]
    H = [(s(a), s(b), GR(a) + 0.42, 2.85) for a, b, _ in shops]; D = [(s(a), s(b), GR(a) + 0.02, 2.55) for a, b in doors]
    plain(k, f, 0, L, -1.2, G1, 0, DARK, H + D, tone=0.1, seed='kg', more=(0.3,), step=3.0)
    for i, (h, (_, _, n)) in enumerate(zip(H, shops)): shop(k, f, *h[:3], ('ks', i), n, (0.8, 0.0, 0.7, 0.5, 0.9, 0.3, 0.0, 0.95)[i])
    for i, h in enumerate(D): entrance(k, f, *h[:3], DOOR if i % 2 == 0 else 0x6b5a55)
    mould(k, [f.at(0, 0, 0)[:2], f.at(L, 0, 0)[:2]], [(0.05, -1.2), (0.05, 0.28), (0.0, 0.32)], DARKER, tone=0.08)
    # ---- the two floors, cut where the bays stand
    win = [(-13.6, -11.5, 3), (-10.55, -8.5, 3), (-2.6, -0.55, 3), (0.55, 2.6, 3), (8.45, 10.5, 3), (11.4, 13.5, 3)]; slim = [(-3.75, -3.2), (3.15, 3.7)]; dr = [(-8.2, -7.48), (7.4, 8.12)]
    up = [(s(a), s(b), y + 1.05, y + 2.5, n) for y in (F1, F2) for a, b, n in win]; nar = [(s(a), s(b), y + 1.05, y + 2.5) for y in (F1, F2) for a, b in slim]; dd = [(s(a), s(b), y + 0.08, y + 2.5) for y in (F1, F2) for a, b in dr]
    H = [h[:4] for h in up] + nar + dd; e = [0, s(BAYS[0][0]), s(BAYS[0][1]), s(BAYS[1][0]), s(BAYS[1][1]), L]
    for a, b in ((e[0], e[1]), (e[2], e[3]), (e[4], e[5])): plain(k, f, a, b, G1, ATT, 0, LIME, [h for h in H if a < h[0] < b], tone=0.03, seed='kw', more=(G1 + 0.3, F2 - 0.1, TOP, ATT - 0.35))
    for i, h in enumerate(up): window(k, f, *h, ('kw', i), lit=0.14)
    for i, h in enumerate(nar): window(k, f, *h, 1, ('kn', i))
    for i, h in enumerate(dd): glass_door(k, f, *h, ('kd', i))
    # string courses: over the shops, and at the sills
    P = lambda a, b, d=0.0: [f.at(s(a), d, 0)[:2], f.at(s(b), d, 0)[:2]]
    for a, b in ((UE, -10.25), (-3.95, 3.9), (10.15, CU)):
        mould(k, P(a, b), [(0, G1 - 0.1), (0.1, G1 - 0.06), (0.13, G1 + 0.04), (0.02, G1 + 0.1), (0, G1 + 0.1)], LEDGE)
    for u in (-12.6, -9.55, -1.6, 1.6, 9.5, 12.35): porthole(k, f, s(u), 10.62)
    # ---- the box bays
    for m, (a, b) in enumerate(BAYS):
        d = 0.78; q = [f.at(s(a), 0, 0)[:2], f.at(s(a), d, 0)[:2], f.at(s(b), d, 0)[:2], f.at(s(b), 0, 0)[:2]]
        for i, (x, y) in enumerate(zip(q, q[1:])):
            g = Face(x, y); hs = [(0.62, g.len - 0.62, F + 1.05, F + 2.5) for F in (F1, F2)] if i == 1 else [(0.16, 0.62, F + 1.05, F + 2.5) for F in (F1, F2)]
            plain(k, g, 0, g.len, G1 - 0.02, TOP, 0, LIME, hs, tone=0.03, seed=('kb', m, i), more=(G1 + 0.3, F2 - 0.1), pad=0.12)
            for j, h in enumerate(hs): window(k, g, *h, 3 if i == 1 else 1, ('kb', m, i, j), lit=0.3 if i == 1 else 0.0, sill=i == 1)
        k.parts['wall'].append(('quads', [[(*p, G1 - 0.02) for p in q]], shade(LIME, 0.84), (0, 0, -1)))
        mould(k, q, [(0, G1 - 0.02), (0.05, G1 + 0.0), (0.05, G1 + 0.1), (0, G1 + 0.14)], LEDGE)
        mould(k, q, [(0, TOP - 0.06), (0.14, TOP - 0.02), (0.16, TOP + 0.12), (0.1, TOP + 0.14), (-0.05, TOP + 0.16)], EDGE)
        # its flat roof goes back under the eaves, where the attic's wall stands half a metre behind the front
        r = -0.5; f.quad(k, 'wall', [(s(a), d, TOP + 0.15), (s(b), d, TOP + 0.15), (s(b), r, TOP + 0.19), (s(a), r, TOP + 0.19)], ROOF, (0, 0, 1))
        h = (s((a + b) / 2) - 0.75, s((a + b) / 2) + 0.75, TOP + 0.36, ATT - 0.1); plain(k, f, s(a), s(b), TOP + 0.1, ATT, r, LIME, [h], seed=('ka', m), pad=0.1); window(k, f, *h, 2, ('ka', m), 0.1, 0.0, r)
        for x, o in ((s(a), 1), (s(b), -1)): f.quad(k, 'wall', [(x, 0, TOP + 0.1), (x, r, TOP + 0.1), (x, r, ATT), (x, 0, ATT)], LIME, (o, 0, 0))
    # ---- the balconies
    for a, b in BALC:
        for F in (F1, F2): balcony(k, [f.at(s(a), 0, 0)[:2], f.at(s(a), 1.15, 0)[:2], f.at(s(b), 1.15, 0)[:2], f.at(s(b), 0, 0)[:2]], F + 0.05)
    # ---- rain pipes
    for u in (-14.2, -0.02, 13.88):
        pipe(k, [f.at(s(u), z, y) for z, y in ((0.3, ATT + 0.12), (0.26, ATT - 0.05), (0.08, ATT - 0.32), (0.08, 0.35), (0.16, 0.22))], 0.05, 6, ZINC, 'wall')
        for y in (2.0, 5.4, 8.7): f.block(k, 'wall', s(u) - 0.075, s(u) + 0.075, 0, 0.1, y, y + 0.05, shade(ZINC, 0.9), 0.005)


def ku_corner(k):
    """The round bay with its two rows of narrow windows, and the wall to the junction behind its balconies."""
    k.at, k.low, k.floor = (14.0, 6.0, -7.0), -1.2, FLOOR
    # ---- the ground floor round the corner: a shop's windows, a wall of plaster, doors
    turn = round_corner(0.0, 1.55, 24); turn = [turn[0], turn[2], *turn[13:]]                     # (a shop's window stands across its first half)
    path = [(CU, VF), *turn, (wl(VB), VB)]; W0 = path[-2]
    for i, (a, b) in enumerate(zip(path[:-2], path[1:-1])):
        g = Face(a, b)
        if g.len < 0.02: continue
        h = [(0.04, g.len - 0.04, 0.45, 2.85)] if i == 2 else []
        plain(k, g, 0, g.len, -1.2, G1, 0, DARK, h, tone=0, seed=('cg', i), more=(0.3,), pad=0.04)
        if h: shop(k, g, *h[0][:3], 'cs', 1, 1.0)
    f = Face(W0, path[-1]); L = f.len
    end = bay_path(n=1)[-1]; back = (wl(end[1] - 0.05), end[1] - 0.05); s0 = math.dist(W0, back)                                     # (metres along it where the bay's side meets it)
    H = [(0.2, 2.1, 0.5, 2.85, 2), (s0 + 6.75, s0 + 8.7, 0.55, 2.8, 2)]; D = [(s0 + 4.75, s0 + 6.15, 0.02, 2.5, 2), (s0 + 9.3, s0 + 10.2, 0.02, 2.45, 1)]
    plain(k, f, 0, L, -1.2, G1, 0, DARK, [h[:4] for h in H + D], tone=0.1, seed='wg', more=(0.3,), step=3.0)
    for i, h in enumerate(H): shop(k, f, *h[:3], ('ws', i), h[4], 0.6 if i else 0.0, h[3])
    for h in D: entrance(k, f, *h[:3], DOOR, h[4], h[3], 0.3)
    f.block(k, 'wall', s0 + 1.7, s0 + 3.7, 0, 0.02, 0.55, 2.75, shade(DARK, 1.12), 0.01)                  # (an old window, plastered shut)
    mould(k, path, [(0.05, -1.2), (0.05, 0.24), (0.0, 0.28)], DARKER, tone=0.08)
    # ---- the bay: pillars and windows by turns round it
    c, r, A0, A1 = bay_path(); ang = lambda d: A0 - d / r; T = (A0 - A1) * r; ww = 0.54; n = 5; gap = (T - 0.3 - n * ww) / n
    cut = [0.0, 0.3 + gap * 0.5]
    for i in range(n): cut += [cut[-1] + ww, cut[-1] + ww + gap]
    cut[-1] = T; pts = [(c[0] + r * math.cos(ang(d)), c[1] + r * math.sin(ang(d))) for d in cut]
    way = []                                                    # (its line in even steps, for what runs round it)
    for d0, d1 in zip(cut, cut[1:]): m = max(1, round((d1 - d0) / 0.19)); way += [d0 + (d1 - d0) * i / m for i in range(m)]
    way = [(c[0] + r * math.cos(ang(d)), c[1] + r * math.sin(ang(d))) for d in [*way, T]]
    lo = [F + 1.02 for F in (F1, F2)]; hi = [F + 2.62 for F in (F1, F2)]
    for i, (a, b) in enumerate(zip(way, way[1:])):               # (the smooth bands under, between and over the windows)
        g = Face(a, b)
        for y0, y1 in ((G1 - 0.02, lo[0]), (hi[0], lo[1]), (hi[1], TOP)): plain(k, g, 0, g.len, y0, y1, 0, LIME, tone=0, more=(y0 + 0.25, y1 - 0.25))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        g = Face(a, b)
        for j, (y0, y1) in enumerate(zip(lo, hi)):
            if i % 2 == 0:
                g.rect(k, 'wall', 0, g.len, y0, y1, 0, shade(LEDGE, 0.99)); continue
            panes_on(k, g, [0, g.len], [y0, y1], -0.13, WOOD, sky(('cw', i, j), 0.12, (0xc08a68, 0xffdcae), tone=0x55648a), t=0.06, edge=0.085)
            for x, o in ((0, 1), (g.len, -1)): g.quad(k, 'wall', [(x, 0, y0), (x, -0.14, y0), (x, -0.14, y1), (x, 0, y1)], shade(LEDGE, 0.96), (o, 0, 0))
    run = [*way, back]
    for y0, y1 in zip(lo, hi):                                   # (sill and head: a ledge right round)
        mould(k, run, [(-0.15, y0 + 0.015), (0.0, y0 + 0.01), (0.09, y0 - 0.01), (0.1, y0 - 0.09), (0.0, y0 - 0.12)][::-1], LEDGE); mould(k, run, [(-0.15, y1), (0.0, y1 - 0.0), (0.09, y1 + 0.01), (0.1, y1 + 0.09), (0.0, y1 + 0.13)], LEDGE)
    mould(k, run, [(0, G1 - 0.02), (0.05, G1), (0.05, G1 + 0.1), (0, G1 + 0.14)], LEDGE)
    mould(k, run, [(0, TOP - 0.05), (0.2, TOP - 0.01), (0.22, TOP + 0.07), (0.16, TOP + 0.09), (0.0, TOP + 0.1)], LEDGE)
    k.parts['wall'].append(('quads', [[(*p, G1 - 0.02) for p in [*run, (c[0], c[1])]]], shade(LIME, 0.84), (0, 0, -1))); k.parts['wall'].append(('quads', [[(*p, TOP + 0.095) for p in [*run, (c[0], c[1])]]], ROOF, (0, 0, 1)))
    # its side, with the doors onto the balconies
    g = Face(end, back); hs = [(0.1, min(0.78, g.len - 0.12), F + 0.1, F + 2.5) for F in (F1, F2)]
    plain(k, g, 0, g.len, G1 - 0.02, TOP, 0, LIME, hs, seed='cs', more=(G1 + 0.3,), pad=0.05)
    for i, h in enumerate(hs): glass_door(k, g, *h, ('cd', i))
    # ---- the house's own round corner over the bay, and the wall to the junction
    up = [(CU, VF), *round_corner(0.0, 1.55, 12)]
    for i, (a, b) in enumerate(zip(up, up[1:])):
        g = Face(a, b)
        if g.len > 0.02: plain(k, g, 0, g.len, TOP, ATT, 0, LIME, tone=0, more=(ATT - 0.35,))
    wide = [(s0 + 4.75, s0 + 6.75, y + 1.05, y + 2.5, 3) for y in (F1, F2)]; nar = [(s0 + 8.6, s0 + 9.5, y + 1.05, y + 2.5, 1) for y in (F1, F2)]
    plain(k, f, 0, L, TOP - 0.05, ATT, 0, LIME, tone=0.03, seed='wu', more=(ATT - 0.35,)); plain(k, f, s0, L, G1, TOP - 0.05, 0, LIME, [h[:4] for h in wide + nar], tone=0.03, seed='ww', more=(G1 + 0.3,))
    for i, h in enumerate(wide + nar): window(k, f, *h, ('ww', i), lit=0.12)
    Q = lambda a, b: [f.at(a, 0, 0)[:2], f.at(b, 0, 0)[:2]]
    mould(k, Q(s0 + 4.3, L), [(0, G1 - 0.1), (0.1, G1 - 0.06), (0.13, G1 + 0.04), (0.02, G1 + 0.1), (0, G1 + 0.1)], LEDGE)
    for F in (F1, F2): mould(k, Q(s0 + 4.45, L), [(0, F + 0.88), (0.05, F + 0.9), (0.05, F + 0.98), (0, F + 1.0)], LEDGE)
    porthole(k, f, s0 + 1.9, 10.6, 0.29); f.block(k, 'wall', s0 + 2.95, s0 + 3.2, 0, 0.08, 10.66, 10.92, LEDGE, 0.015)
    # ---- its balconies, from the bay's side to the rain pipe
    for F in (F1, F2):
        a, b = end, f.at(s0 + 4.12, 1.12, 0)[:2]
        balcony(k, [back, (a[0] - 0.02, a[1] - 0.06), b, f.at(s0 + 4.12, 0, 0)[:2]], F + 0.05)
    for x in (s0 + 4.42, L - 0.25):
        pipe(k, [f.at(x, z, y) for z, y in ((0.3, ATT + 0.12), (0.26, ATT - 0.05), (0.08, ATT - 0.32), (0.08, 0.35), (0.16, 0.2))], 0.055, 6, ZINC, 'wall')
        for y in (2.0, 5.4, 8.7): f.block(k, 'wall', x - 0.08, x + 0.08, 0, 0.1, y, y + 0.05, shade(ZINC, 0.9), 0.005)


def stair(n=12, o=0.0): return [(4.45 - (2.45 + o) * math.cos(math.pi * i / n), VB - (2.15 + o) * math.sin(math.pi * i / n)) for i in range(n + 1)][::-1]


def ku_yard(k):
    """The side to the yard with its round stair, and the blind gable by the garden."""
    k.at, k.low = (0.0, 6.0, -14.0), -1.2; k.floor = [[(-22, 2, 0.1), (22, 2, 0.0), (22, -30, 0.0), (-22, -30, 0.1)]]
    f = Face((WB[0], VB), (UE, VB)); L = f.len; s = lambda u: WB[0] - u
    small = [9.9, 8.15, -3.35, -4.85, -10.9, -12.3];
    W = [(s(u) - 0.42, s(u) + 0.42, y + 1.3, y + 2.4, 1) for y in (0.0, F1, F2) for u in small]
    W += [(s(0.55), s(-0.85), y + 1.05, y + 2.4, 2) for y in (F1, F2)] + [(s(-13.0) + 0.05, s(-14.0), y + 1.05, y + 2.4, 1) for y in (F1, F2)] + [(s(-7.3), s(-8.7), y + 1.3, y + 2.3, 2) for y in (0.0, F1 - 1.4, F2 - 1.4)]
    D = [(s(1.55), s(0.8), y + 0.08, y + 2.4) for y in (F1, F2)]; H = [h[:4] for h in W] + D
    a, b = s(6.9), s(2.0)
    for p, q in ((0, a), (b, L)): plain(k, f, p, q, -1.2, ATT, 0, LIME, [h for h in H if p < h[0] < q], tone=0.05, seed='yw', more=(0.4, ATT - 0.35))
    for i, h in enumerate(W): window(k, f, *h, ('yw', i), lit=0.18)
    for i, h in enumerate(D): glass_door(k, f, *h, ('yd', i))
    w = stair()
    for i, (p, q) in enumerate(zip(w, w[1:])):
        g = Face(p, q); hs = [(0.06, g.len - 0.06, y, y + 0.95) for y in (1.9, 5.1, 8.3)] if i in (3, 6, 9) else []
        plain(k, g, 0, g.len, -1.2, ATT + 0.55, 0, LIME, hs, tone=0, more=(0.4, ATT), pad=0.05)
        for j, h in enumerate(hs): window(k, g, *h, 1, ('ys', i, j), 0.1, 0.5, sill=False)
    mould(k, w, [(0, ATT + 0.5), (0.24, ATT + 0.52), (0.28, ATT + 0.7), (0.2, ATT + 0.72)], EDGE)
    for a, b in ((-1.0, 1.95), (-14.1, -11.0)):
        for F in (F1, F2): balcony(k, [f.at(s(b), 0, 0)[:2], f.at(s(b), 0.9, 0)[:2], f.at(s(a), 0.9, 0)[:2], f.at(s(a), 0, 0)[:2]], F + 0.05)
    g = Face((UE, VB), (UE, VF)); plain(k, g, 0, g.len, -1.2, ATT + 0.4, 0, shade(LIME, 0.97), tone=0.07, seed='yg', more=(0.4, 3.6, 7.0), step=2.5)
    for p in ([f.at(0, 0, 0)[:2], f.at(s(6.9), 0, 0)[:2]], [f.at(s(2.0), 0, 0)[:2], f.at(L, 0, 0)[:2]], [g.at(0, 0, 0)[:2], g.at(g.len, 0, 0)[:2]]): mould(k, p, [(0.04, -1.2), (0.04, 0.34), (0.0, 0.38)], shade(DARK, 1.2), tone=0.08)
    for u in (12.8, -6.1): pipe(k, [f.at(s(u), z, y) for z, y in ((0.26, ATT + 0.1), (0.08, ATT - 0.3), (0.08, 0.3))], 0.05, 6, ZINC, 'wall')


RG = (-10.2, 7.9, -7.25, 13.32)                                   # the ridge: from, to, its v and its height
def up_at(u, v):
    """The roof's height at a place."""
    a = 11.76 + (VF + 0.34 - v) * 0.222; b = 11.76 + (v - VB + 0.34) * 0.226; c = 12.35 + (u - UE) * 0.23; e = 11.76 + (wl(v) + 0.34 - u) * 0.235
    return min(a, b, c, e, RG[3])


def ku_roof(k):
    """The low hipped roof of sheet metal with its seams, the eaves, skylights, chimneys, the stair's cone, the gable's parapet."""
    k.at, k.low = (0.4, 12.0, -7.5), -9.0; k.floor = [[(-14, -1, 11), (14, -1, 11), (13, -14, 11), (-14, -14, 11)]]
    f = Face((UE, VF), (CU, VF)); s = lambda u: u - UE
    # the eaves: along the front, back at the bays, round the corner, down to the yard, along it to the gable
    p = [(UE, VF)]
    for a, b in BAYS: p += [(a, VF), (a, VF - 0.5), (b, VF - 0.5), (b, VF)]
    p += [*round_corner(0.0, 1.55, 10), WB]; mould(k, p, EAVE, EDGE)
    st = stair(); mould(k, [WB, (6.9, VB)], EAVE, EDGE); mould(k, [(2.0, VB), (UE, VB)], EAVE, EDGE)
    # its four slopes, in strips a sheet wide with a seam between them
    u0, u1, vr, yr = RG; E = lambda o: VF + 0.34 - (0.5 if any(a < o < b for a, b in BAYS) else 0)
    step = 0.62; n = round((u1 + 6.6 - u0 - 0.0) / step)
    def sheet(a, b, seed, seam, out):
        """a, b: the sheet's two long edges, each (eave, top)."""
        t = shade(ROOF, 0.96 + 0.08 * rnd('kr', seed)); k.parts['wall'].append(('quads', [[a[0], b[0], b[1], a[1]] if math.dist(a[1], b[1]) > 0.02 else [a[0], b[0], a[1]]], t, out))
        if seam:
            c, d = b; w = 0.022; q = lambda z, o, h: (z[0] + o[0], z[1] + o[1], z[2] + h); L = math.dist(c[:2], d[:2]) or 1; x = ((d[1] - c[1]) / L * w, -(d[0] - c[0]) / L * w)
            for g in (1, -1): k.parts['wall'].append(('quads', [[q(c, (x[0] * g, x[1] * g), 0.0), q(d, (x[0] * g, x[1] * g), 0.0), q(d, (0, 0), 0.045), q(c, (0, 0), 0.045)]], shade(ROOF, 0.9), (x[0] * g / w, x[1] * g / w, 0.6)))
    def slope(edge, top, a, b, seed, out, cutsat=()):
        m = max(1, round(abs(b - a) / step)); X = sorted({round(a + (b - a) * i / m, 4) for i in range(m + 1)} | {round(c, 4) for c in cutsat}, reverse=b < a)
        for i, (x, y) in enumerate(zip(X, X[1:])):
            z = (x + y) / 2; sheet((edge(x, z), top(x)), (edge(y, z), top(y)), (seed, i), True, out)
    CW = round_corner(0.34, 1.6, 6); uw = CW[0][0]
    north = lambda x: (x, vr, yr) if u0 <= x <= u1 else ((x, vr + (u0 - x) / (u0 - UE) * (VF + 0.34 - vr), yr - (u0 - x) / (u0 - UE) * (yr - 11.84)) if x < u0 else (x, vr + (x - u1) / (uw + 0.0 - u1) * (VF + 0.34 - vr), yr - (x - u1) / (uw - u1) * (yr - 11.76)))
    south = lambda x: (x, vr, yr) if u0 <= x <= u1 else ((x, vr + (u0 - x) / (u0 - UE) * (VB - 0.34 - vr), yr - (u0 - x) / (u0 - UE) * (yr - 11.84)) if x < u0 else (x, vr + (x - u1) / (WB[0] + 0.3 - u1) * (VB - 0.34 - vr), yr - (x - u1) / (WB[0] + 0.3 - u1) * (yr - 11.76)))
    eN = lambda x, z: (x, E(z), 11.76 + (VF + 0.34 - E(z)) * 0.21)
    slope(eN, north, UE, uw, 'n', (0, 0.2, 1), [c for q in BAYS for c in q]); slope(lambda x, z: (x, VB - 0.34, 11.76), south, WB[0] + 0.3, UE, 's', (0, -0.2, 1))
    # towards the junction: from the round corner down to the yard, all to the ridge's end; the garden's side the same way up to its parapet
    ring = [*CW, (wl(-5) + 0.35, -5.0), (wl(-8) + 0.35, -8.0), (wl(-11) + 0.35, -11.0), (WB[0] + 0.3, VB - 0.34)]
    fine = []
    for a, b in zip(ring, ring[1:]): m = max(1, round(math.dist(a, b) / step)); fine += [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m)]
    fine.append(ring[-1])
    for i, (a, b) in enumerate(zip(fine, fine[1:])): sheet(((*a, 11.76), (u1, vr, yr)), ((*b, 11.76), (u1, vr, yr)), ('w', i), False, (1, 0, 4))
    for i in range(1, len(fine) - 1, 1):                        # (seams across the hip run up the slope, not to its tip)
        a = fine[i]; t = 0.98 * max(0.0, 1 - abs((a[1] - vr) / ((VF - vr) if a[1] > vr else (vr - VB)))); b = (a[0] + (u1 - a[0]) * t, a[1])
        if t > 0.08:
            y = 11.76 + (yr - 11.76) * t
            for g in (1, -1): k.parts['wall'].append(('quads', [[(a[0], a[1] + 0.022 * g, 11.76), (b[0], b[1] + 0.022 * g, y), (b[0], b[1], y + 0.045), (a[0], a[1], 11.805)]], shade(ROOF, 0.9), (0, g, 0.6)))
    m = 20
    for i in range(m):
        a, b = VB - 0.34 + (VF + 0.34 - VB + 0.34) * i / m, VB - 0.34 + (VF + 0.34 - VB + 0.34) * (i + 1) / m; sheet(((UE, a, 11.84), (u0, vr, yr)), ((UE, b, 11.84), (u0, vr, yr)), ('e', i), False, (-1, 0, 4))
    for a, b in (((u0, vr, yr), (u1, vr, yr)), ((u1, vr, yr), (CW[2][0], CW[2][1], 11.78)), ((u1, vr, yr), (WB[0] + 0.3, VB - 0.34, 11.78)), ((u0, vr, yr), (UE, VF + 0.34, 11.86)), ((u0, vr, yr), (UE, VB - 0.34, 11.86))): pipe(k, [(*a[:2], a[2] + 0.02), (*b[:2], b[2] + 0.02)], 0.05, 5, shade(ROOF, 0.95), 'wall')
    # the parapet by the garden, stepped where its chimneys stand
    g = Face((UE, VB - 0.3), (UE, VF + 0.3)); T = 11.95
    for a, b, h in ((0, 3.2, 12.35), (3.2, 5.6, 13.15), (5.6, 8.4, 12.75), (8.4, 10.9, 13.15), (10.9, g.len, 12.35)): g.block(k, 'wall', a, b, -0.36, 0.02, 11.6, h, LIME, 0.01); g.block(k, 'wall', a - 0.03, b + 0.03, -0.4, 0.06, h, h + 0.06, EDGE, 0.01); g.quad(k, 'wall', [(a, -0.36, 11.7), (b, -0.36, 11.7), (b, -0.36, h), (a, -0.36, h)], LIME, (0, -1, 0)); g.quad(k, 'wall', [(a - 0.03, -0.4, h + 0.06), (b + 0.03, -0.4, h + 0.06), (b + 0.03, 0.06, h + 0.06), (a - 0.03, 0.06, h + 0.06)], EDGE, (0, 0, 1))
    # the stair's half cone, and the ridge that joins it to the roof
    c = (4.45, VB + 0.2, 13.3); w = stair(12, 0.26)
    for i, (a, b) in enumerate(zip(w, w[1:])): k.parts['wall'].append(('quads', [[(*a, 12.22), (*b, 12.22), c]], shade(ROOF, 0.95 + 0.1 * rnd('kc', i)), ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1], 3))); pipe(k, [(*b, 12.23), c], 0.018, 3, shade(ROOF, 0.9), 'wall')
    t = (4.45, -8.2, 13.3)
    for sg in (-1, 1): k.parts['wall'].append(('quads', [[c, t, (4.45 + sg * 2.7, VB + 0.2, 12.22)]], shade(ROOF, 0.97), (sg, 0, 2.5)))
    # chimneys, and skylights lying in the slopes
    for u, v, a, b, h in ((-5.3, -7.0, 1.0, 0.75, 14.2), (4.0, -7.35, 1.9, 1.0, 14.3), (9.0, -6.9, 0.8, 1.2, 14.0), (-7.5, -10.1, 1.0, 0.9, 13.6), (8.6, -13.4, 1.0, 0.5, 12.8), (-3.9, -10.3, 0.7, 0.7, 13.5)):
        g = Face((u - a / 2, v + b / 2), (u + a / 2, v + b / 2)); y = up_at(u, v) - 0.4; q = [(u - a / 2, v + b / 2), (u + a / 2, v + b / 2), (u + a / 2, v - b / 2), (u - a / 2, v - b / 2)]
        mould(k, q, [(0, y), (0, h - 0.12), (0.06, h - 0.1), (0.06, h), (0, h + 0.02)], 0xd8d5d2, True); k.parts['wall'].append(('quads', [[(*p, h + 0.02) for p in q]], 0x57555c, (0, 0, 1)))
    for u, v, w, l in ((-9.9, -2.3, 1, 2), (-2.8, -2.2, 1, 2), (0.3, -2.2, 1, 2), (8.0, -2.4, 2, 2), (3.0, -4.5, 1, 1), (11.6, -5.4, 1, 1), (12.0, -6.7, 1, 1), (12.2, -8.0, 1, 1), (-1.0, -10.5, 2, 1), (-11.0, -11.6, 2, 2), (0.0, -12.2, 2, 2), (9.0, -11.8, 2, 2), (7.6, -8.9, 2, 1), (-4.4, -11.2, 1, 2)):
        for i in range(w):
            for j in range(l):
                a, b = u + (i - (w - 1) / 2) * 0.98, v + (j - (l - 1) / 2) * 1.3; x, z = 0.43, 0.56; pt = lambda p, q, h: (a + p * x, b + q * z, up_at(a + p * x, b + q * z) + h)
                q = [(-1, 1), (1, 1), (1, -1), (-1, -1)]; k.parts['glass'].append(('quads', [[pt(p * 0.86, r * 0.88, 0.1) for p, r in q]], 0x55658c, (0, 0, 1)))
                for (p, r), (m_, n_) in zip(q, q[1:] + q[:1]): k.parts['wall'].append(('quads', [[pt(p, r, 0.0), pt(m_, n_, 0.0), pt(m_, n_, 0.12), pt(p, r, 0.12)]], 0x4c4b55, (p + m_, r + n_, 0))); k.parts['wall'].append(('quads', [[pt(p, r, 0.12), pt(m_, n_, 0.12), pt(m_ * 0.86, n_ * 0.88, 0.11), pt(p * 0.86, r * 0.88, 0.11)]], 0x5b5a66, (0, 0, 1)))


UNITS = [('front', ['front'], ku_front, PIECES), ('corner', ['corner'], ku_corner, PIECES), ('yard', ['yard'], ku_yard, PIECES), ('roof', ['roof'], ku_roof, PIECES)]
if __name__ == '__main__': S.main(UNITS, 'lm-kuperjanovi5')
