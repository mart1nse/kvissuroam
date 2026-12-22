"""The villa at Veski 5 beside the Catholic church in Blender, for the page with TOOME_PREVIEW alone (?city=tartu&fin=1), set
down by src/world/tartu/landmarks.js (Martin, 22 Dec 2026: "review all the elements that have been created by hand earlier, and
use blender to convert these ... start with the toomemägi lap").

    /path/to/python-with-bpy tools/tartu/blender/veski5.py [--samples 48] [--only roof]

Measured: its roofs, eaves, tiled skirts, bay and wing from the Land Board's low laser flight of 2024 (sheet 474658), windows,
hoods, skylights, balcony and colours from its slanted air photos of 2023 and 2024; the loggia's arch, its door and the red
diamonds in the bay's panes after Martin's street views, as src/world/katoliku2.js describes them.

Frame: s from the house's back to its front (Veski), w from the side by Oru street across, in metres, as in katoliku2.js's villa
frame; in the kit u = 5.7 - w, v = s - 12, so a front is seen from the street before it. y 0 at world 30.0.
"""
import math

import street as S
from street import pipe, shade

from landmarks import PIECES, Face, bar_on, hollow, mix, mould, panes_on, pierced, plain, quad, rnd, sky

CREAM, PALE, PLINTH, TILE, HUNG = 0xeee0b6, 0xece7da, 0xa49e94, 0xc98064, 0xb2664e
WHITE, OAK, IRON, METAL, ZINC = 0xf0ede6, 0x7a4d34, 0x2b2d31, 0x596068, 0x9a9fa6
W1, B0, L = 11.35, -0.55, 12.0                                   # the far side's wall, the gable's wall at the back, the front
YE, KS, KA = 7.72, 0.985, 1.0                                    # the eaves' height, the long slopes' rise a metre, the hips'
EN, ES, EF, EB = -0.4, 11.8, 12.68, -0.58                        # the eaves: by Oru, across, front, back
MID, S0, S1 = 5.7, 5.4, 6.7                                      # the ridge's line and its ends
P = lambda s, w: (5.7 - w, s - 12.0)


def clip(poly, t0, t1):
    """What of a convex polygon [(a, t)] lies between two heights t."""
    for lim, sg in ((t0, 1), (t1, -1)):
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            i, j = (p[1] - lim) * sg >= -1e-9, (q[1] - lim) * sg >= -1e-9
            if i: out.append(p)
            if i != j: x = (lim - p[1]) / (q[1] - p[1]); out.append((p[0] + (q[0] - p[0]) * x, lim))
        poly = out
        if len(poly) < 3: return []
    return poly


def side(poly, a0, a1): return [(b, a) for a, b in clip([(b, a) for a, b in poly], a0, a1)]


def slope(k, p, q, ye, rise, poly, seed, col=TILE, step=0.33, cell=1.45):
    """A roof's slope in courses of tiles, each course a finger's breadth proud of the one over it: p to q its eave as seen from
    outside, left to right, poly its corners on the plan."""
    f = Face(p, q); c = math.sqrt(1 + rise * rise); lift = 0.035
    loc = [((u - p[0]) * f.t[0] + (v - p[1]) * f.t[1], -((u - p[0]) * f.n[0] + (v - p[1]) * f.n[1]) * c) for u, v in poly]
    n = (rise / c, 1 / c)                                    # (out, up)
    def at(a, t, h): d = -t / c + n[0] * h; return f.at(a, d, ye + t * rise / c + n[1] * h)
    lo, hi = min(t for _, t in loc), max(t for _, t in loc); i = math.floor(lo / step + 1e-6)
    while i * step < hi - 1e-4:
        t0, t1 = max(lo, i * step), min(hi, (i + 1) * step); band = clip(loc, t0, t1); i += 1
        if len(band) < 3 or t1 - t0 < 1e-3: continue
        a0, a1 = min(a for a, _ in band), max(a for a, _ in band); g = round((t0 + t1) / 2, 2)
        m = max(1, round((a1 - a0) / cell))
        for j in range(m):
            x0, x1 = a0 + (a1 - a0) * j / m, a0 + (a1 - a0) * (j + 1) / m; z = side(band, x0, x1)
            if len(z) < 3: continue
            tone = shade(col, 0.9 + 0.2 * rnd(seed, i, j)); h = lambda t: lift * (1 - (t - t0) / (t1 - t0)) + 0.004
            k.parts['wall'].append(('quads', [[at(a, t, h(t)) for a, t in z]], tone, f.out(0, n[0], n[1])))
            e = sorted(a for a, t in z if abs(t - t0) < 1e-6)
            if len(e) > 1 and e[-1] - e[0] > 0.02: f_ = [at(e[0], t0, 0), at(e[-1], t0, 0), at(e[-1], t0, lift + 0.004), at(e[0], t0, lift + 0.004)]; k.parts['wall'].append(('quads', [f_], shade(col, 0.68), f.out(0, 1, 0)))
    return at, c


def hung(k, f, s0, s1, prof, holes, seed, col=HUNG, step=0.3):
    """A wall hung with tiles that sweeps out at its foot: prof [(out, y)] from its top down."""
    T = [0.0]
    for a, b in zip(prof, prof[1:]): T.append(T[-1] + math.dist(a, b))
    def on(t):
        for (a, b), (x, y) in zip(zip(T, T[1:]), zip(prof, prof[1:])):
            if t <= b + 1e-9: z = (t - a) / (b - a); return x[0] + (y[0] - x[0]) * z, x[1] + (y[1] - x[1]) * z
        return prof[-1]
    n = round(T[-1] / step); cutsy = sorted({*(T[-1] * i / n for i in range(n + 1)), *(prof[0][1] - y for h in holes for y in h[2:])})
    m = max(1, round((s1 - s0) / 1.45)); xs = sorted({*(s0 + (s1 - s0) * i / m for i in range(m + 1)), *(x for h in holes for x in h[:2])})
    for i, (t0, t1) in enumerate(zip(cutsy, cutsy[1:])):
        if t1 - t0 < 0.02: continue
        (d0, y0), (d1, y1) = on(t0), on(t1)
        for a, b in zip(xs, xs[1:]):
            if any(h[0] - 1e-6 < (a + b) / 2 < h[1] + 1e-6 and h[2] < (y0 + y1) / 2 < h[3] for h in holes): continue
            c = shade(col, 0.88 + 0.22 * rnd(seed, i, round(a, 1)))
            f.quad(k, 'wall', [(a, d1 + 0.035, y1), (b, d1 + 0.035, y1), (b, d0 + 0.004, y0), (a, d0 + 0.004, y0)], c, (0, max(0.2, y0 - y1), d1 - d0))
            f.quad(k, 'wall', [(a, d1, y1), (b, d1, y1), (b, d1 + 0.035, y1), (a, d1 + 0.035, y1)], shade(col, 0.6), (0, 0, -1))


def window(k, f, s0, s1, y0, y1, seed, nx=2, rails=(), lit=0.0, deep=0.16, d=0.0, col=CREAM, diamond=False):
    """A casement window in its wall: white frames, small panes, a stone sill."""
    hollow(k, f, s0, s1, y0, y1, d, deep, shade(col, 0.97), sill=PLINTH); g = d - deep
    on = rnd(seed, 'on') < lit; ys = [y0, *rails, y1]; us = [s0 + (s1 - s0) * i / nx for i in range(nx + 1)]
    p = sky(seed, 0.0, tone=0x55648a)
    panes_on(k, f, us, ys, g, WHITE, (lambda i, j: ('lit', shade(0xc99a72, 0.85 + 0.2 * rnd(seed, i, j)), shade(0xf6d3a2, 0.85 + 0.2 * rnd(seed, i, j)))) if on else p, w=0.075, t=0.05, edge=0.075)
    f.block(k, 'wall', s0 - 0.06, s1 + 0.06, d - 0.02, d + 0.07, y0 - 0.07, y0, shade(PLINTH, 1.1), 0.01)
    if diamond:                                              # (the top panes: a red diamond in white lead)
        a, b = ys[-2], ys[-1]
        for u0, u1 in zip(us, us[1:]):
            m, n, hu, hy = (u0 + u1) / 2, (a + b) / 2, (u1 - u0) / 2 - 0.06, (b - a) / 2 - 0.06
            for r, c, z in ((1.0, WHITE, 0.012), (0.72, 0xa63a3a, 0.02)): f.quad(k, 'lit' if on and c != WHITE else 'wall', [(m, g + z, n - hy * r), (m + hu * r, g + z, n), (m, g + z, n + hy * r), (m - hu * r, g + z, n)], c)


def oval(k, f, c, y, a, b):
    """A small upright oval window in a render frame."""
    e = lambda r, d: [f.at(c + (a + r) * math.cos(2 * math.pi * i / 12), d, y + (b + r) * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    A, B = e(0.09, 0.04), e(0, 0.04)
    for i in range(12): j = (i + 1) % 12; k.parts['wall'].append(('quads', [[A[i], A[j], B[j], B[i]]], shade(CREAM, 1.06), f.out(0, 1, 0)))
    k.parts['glass'].append(('quads', [e(0, 0.01)], 0x46536e, f.out(0, 1, 0))); f.rect(k, 'wall', c - 0.015, c + 0.015, y - b, y + b, 0.02, WHITE); f.rect(k, 'wall', c - a, c + a, y - 0.015, y + 0.015, 0.021, WHITE)


HUNGP = [(0.02, 7.5), (0.02, 5.2), (0.1, 4.8), (0.32, 4.35), (0.85, 3.88)]
DORM = (7.6, 3.6, 1.15)                                          # the windows in the tiled wall by Oru, each under a hood of the roof
YARD = [[(-14, 5, 0.02), (14, 5, -0.12), (14, 0, -0.12), (-14, 0, 0.05)], [(-14, 0, 0.05), (14, 0, -0.12), (14, -15, -0.85), (-14, -15, -0.6)]]


def body():
    """The house as a block, for the shade it throws on what stands before it."""
    c = [P(B0, 0), P(B0, W1), P(L, W1), P(L, 0)]
    return [[(*c[i], -2), (*c[(i + 1) % 4], -2), (*c[(i + 1) % 4], 7.6), (*c[i], 7.6)] for i in range(4)]


def vs_house(k):
    k.at, k.low = (0.0, 4.0, -5.0), -1.5
    e = [P(EB, EN), P(EB, ES), P(EF, ES), P(EF, EN)]; k.floor = YARD + [[(*q, YE - 0.05) for q in e]]                 # (the eaves over the walls)
    foot = lambda f, a, b: mould(k, [f.at(a, 0, 0)[:2], f.at(b, 0, 0)[:2]], [(0.05, -1.5), (0.05, 0.36), (0.0, 0.42)], PLINTH, tone=0.1)
    # ---- the front: a wall under the pent roof, over the bay the loggia's arch
    f = Face(P(L, W1), P(L, 0)); C = W1 - 3.2; bay0 = C - 2.85
    holes = [(1.75, 2.95, 1.0, 2.75), (2.1, 3.1, 5.15, 6.6)]
    plain(k, f, 0, bay0, -1.5, YE, 0, CREAM, holes, tone=0.05, seed='vf', more=(0.5, 7.3))
    window(k, f, *holes[0], 'v0', 3, (2.15,), 0.7); window(k, f, *holes[1], 'v1', 2, (6.1,), 0.3)
    foot(f, 0, bay0); plain(k, f, C + 2.85, f.len, -1.5, 3.5, 0, CREAM, seed='vk', more=(0.5,)); foot(f, C + 2.85, f.len)
    r, lo, sp = 1.5, 4.2, 5.55
    pierced(k, f, bay0, f.len, 3.4, YE, 0, CREAM, [(C, lo + 0.1, sp, r)], more=(7.3,), tone=0.05, seed='vl', trim=0.2, pad=0.16)
    A = [(C + r * math.cos(math.pi - math.pi * i / 10), sp + r * math.sin(math.pi * i / 10)) for i in range(11)]; A = [(C - r, lo), *A, (C + r, lo)]; G = -1.15
    for (x0, y0), (x1, y1) in zip(A, A[1:]):
        f.quad(k, 'wall', [(x0, 0.05, y0), (x1, 0.05, y1), (x1, G, y1), (x0, G, y0)], PALE, (C - (x0 + x1) / 2, 0, sp - max(sp, (y0 + y1) / 2)))
    B = [(C - r - 0.17, lo), *[(C + (r + 0.17) * math.cos(math.pi - math.pi * i / 10), sp + (r + 0.17) * math.sin(math.pi * i / 10)) for i in range(11)], (C + r + 0.17, lo)]
    for (p, q), (g, h) in zip(zip(A, A[1:]), zip(B, B[1:])):
        f.quad(k, 'wall', [(p[0], 0.05, p[1]), (q[0], 0.05, q[1]), (h[0], 0.05, h[1]), (g[0], 0.05, g[1])], shade(CREAM, 1.06))
        f.quad(k, 'wall', [(g[0], 0, g[1]), (h[0], 0, h[1]), (h[0], 0.05, h[1]), (g[0], 0.05, g[1])], shade(CREAM, 0.95), ((g[0] + h[0]) / 2 - C, 0, max(0, (g[1] + h[1]) / 2 - sp)))
    door, win = (C - 0.95, C + 0.0, lo + 0.05, 6.35), (C + 0.35, C + 1.15, 5.0, 6.35)
    plain(k, f, C - r, C + r, lo, sp, G, PALE, [door, win], seed='vb'); D = [(x, y) for x, y in A if y >= sp - 1e-6]
    for (x0, y0), (x1, y1) in zip(D, D[1:]):                 # (its back wall under the arch, over the door and the window)
        b = 6.35 if door[0] < (x0 + x1) / 2 < win[1] else sp
        if max(y0, y1) > b: f.quad(k, 'wall', [(x0, G, b), (x1, G, b), (x1, G, max(b, y1)), (x0, G, max(b, y0))], PALE)
    for a, b in ((door[1], win[0]),): f.rect(k, 'wall', a, b, sp, 6.35, G, PALE)
    p = sky('vd', 0.0, tone=0x55648a)
    panes_on(k, f, [door[0], (door[0] + door[1]) / 2, door[1]], [door[2], 4.95, 5.75, door[3]], G - 0.06, OAK, lambda i, j: ('wall', OAK, None) if j == 0 else ('lit', 0xc2936c, 0xf0cc9a), w=0.09, t=0.06, edge=0.1)
    panes_on(k, f, [win[0], (win[0] + win[1]) / 2, win[1]], [win[2], 5.9, win[3]], G - 0.06, OAK, lambda i, j: ('lit', 0xc2936c, 0xf0cc9a), w=0.07, t=0.06, edge=0.08)
    f.quad(k, 'wall', [(C - r, 0.05, lo), (C + r, 0.05, lo), (C + r, G, lo), (C - r, G, lo)], 0x9c958c, (0, 0, 1))
    # ---- the round bay: five windows between narrow piers, its metal roof, the balcony on it
    H, O = 2.85, 2.35; c0 = f.at(C, 0, 0); pts = [(c0[0] + H * math.sin(t), c0[1] + O * math.cos(t)) for t in (math.pi * (i / 400 - 0.5) for i in range(401))]
    D = [0.0]
    for a, b in zip(pts, pts[1:]): D.append(D[-1] + math.dist(a, b))
    ww = 1.08; pier = (D[-1] - 5 * ww) / 6; at = lambda d: pts[min(range(401), key=lambda i: abs(D[i] - d))]
    T = [0.0]
    for i in range(5): T += [T[-1] + pier, T[-1] + pier + ww]
    T.append(D[-1]); path = [at(d) for d in T]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        g = Face(a, b)
        if i % 2 == 0: plain(k, g, 0, g.len, -1.5, 3.55, 0, CREAM, tone=0.03, seed=('bp', i), more=(0.5, 3.2)); continue
        h = (0.05, g.len - 0.05, 0.98, 2.98); plain(k, g, 0, g.len, -1.5, 3.55, 0, CREAM, [h], tone=0.03, seed=('bw', i), more=(0.5,), pad=0.03); window(k, g, *h, ('bay', i), 2, (2.1,), 0.75, diamond=True)
    mould(k, path, [(0.05, -1.5), (0.05, 0.36), (0.0, 0.42)], PLINTH); mould(k, path, [(0, 0.8), (0.05, 0.83), (0.05, 0.9), (0, 0.93)], shade(CREAM, 1.05))
    mould(k, path, [(0, 3.2), (0.06, 3.26), (0.1, 3.4), (0.24, 3.5), (0.24, 3.56)], shade(CREAM, 1.05)); mould(k, path, [(0.24, 3.55), (0.36, 3.56), (0.38, 3.64), (0.33, 3.66), (-0.5, 4.3), (-0.62, 4.32), (-0.62, 4.16)], METAL, tone=0.08)
    small = [(c0[0] + (u - c0[0]) * 0.8, c0[1] + (v - c0[1]) * 0.76) for u, v in path]
    k.parts['wall'].append(('quads', [[(u, v, 4.18) for u, v in small]], 0x958e86, (0, 0, 1)))
    R = [(u, v) for u, v in small]
    for y, q in ((5.2, 0.028), (4.42, 0.016)): pipe(k, [(u, v, y) for u, v in R], q, 5, IRON, 'wall')
    for a, b in zip(R, R[1:]):
        n = max(1, round(math.dist(a, b) / 0.13))
        for i in range(n):
            u, v = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; w = 0.022 if i == 0 else 0.009
            pipe(k, [(u, v, 4.16 if i == 0 else 4.42), (u, v, 5.2)], w, 4 if i == 0 else 3, IRON, 'wall')
    # ---- the side by Oru: door, two ovals and two windows under the tiled wall
    f = Face(P(L, 0), P(B0, 0)); x = lambda s: L - s
    holes = [(x(8.5) - 0.5, x(8.5) + 0.5, -0.06, 2.2), (x(4.4) - 0.45, x(4.4) + 0.45, 1.15, 2.6), (x(1.6) - 0.45, x(1.6) + 0.45, 1.15, 2.6)]
    plain(k, f, 0, f.len, -1.5, 4.5, 0, CREAM, holes, tone=0.05, seed='vn', more=(0.5, 3.6)); d = holes[0]
    for i, h in enumerate(holes[1:]): window(k, f, *h, ('n', i), 2, (2.05,), 0.4)
    hollow(k, f, *d, 0, 0.14, CREAM, sill=PLINTH); f.rect(k, 'wall', *d, -0.14, OAK)
    for i, (a, b) in enumerate(((0.12, 0.95), (1.07, 1.98))): f.block(k, 'lit' if False else 'wall', d[0] + 0.12, d[1] - 0.12, -0.14, -0.1, d[2] + a, d[2] + b, shade(OAK, 1.12 - 0.06 * i), 0.025)
    pipe(k, [f.at(d[0] + 0.1, -0.1, 0.98), f.at(d[0] + 0.1, -0.05, 1.0), f.at(d[0] + 0.21, -0.05, 1.0)], 0.013, 5, 0xc9b27a, 'wall')
    for a, b in ((0, d[0]), (d[1], f.len)): foot(f, a, b)
    f.block(k, 'stone', d[0] - 0.35, d[1] + 0.35, 0.0, 1.0, -1.2, -0.22, 0xaaa59c, 0.02); f.block(k, 'stone', d[0] - 0.15, d[1] + 0.15, 0.0, 0.55, -0.3, -0.06, 0xaaa59c, 0.02)
    for q in (9.75, 6.75): oval(k, f, x(q), 2.75, 0.2, 0.31)
    pipe(k, [f.at(0.12, z, y) for z, y in ((0.75, 3.8), (0.6, 3.6), (0.08, 3.2), (0.08, 0.0))], 0.045, 6, shade(CREAM, 0.95), 'wall')
    # ---- the back: the blind gable wall, the recess beside it with a window over the flat-roofed scullery
    f = Face(P(B0, 0), P(B0, 6.4)); plain(k, f, 0, f.len, -1.5, 7.6, 0, shade(CREAM, 0.94), tone=0.06, seed='vg', more=(0.4,))
    top = lambda a: 11.32 - abs(a - 3.25) * (KS if a < 3.25 else 1.0)
    X = [0, 0.9, 2.1, 3.25, 4.4, 5.6, f.len]
    for a, b in zip(X, X[1:]): f.quad(k, 'wall', [(a, 0, 7.6), (b, 0, 7.6), (b, 0, max(7.62, top(b))), (a, 0, max(7.62, top(a)))], shade(CREAM, 0.94))
    g = Face(P(B0, 6.4), P(0.1, 6.4)); g.rect(k, 'wall', 0, g.len, 4.0, 8.1, 0, shade(CREAM, 0.94))
    f = Face(P(0.1, 6.4), P(0.1, W1)); h = (1.85, 2.85, 5.25, 6.65); plain(k, f, 0, f.len, 3.9, YE + 0.2, 0, shade(CREAM, 0.97), [h], tone=0.05, seed='vr'); window(k, f, *h, 'back', 2, (6.15,), 1.0)
    f = Face(P(B0, 6.4), P(B0, W1)); plain(k, f, 0, f.len, -1.5, 3.8, 0, shade(CREAM, 0.95), tone=0.05, seed='vs'); f.block(k, 'wall', -0.05, f.len + 0.15, -0.65, 0.22, 3.75, 4.15, 0x4a4a50, 0.02)
    # ---- the side across: a wing under a roof of its own, a skirt of tiles round it at the first floor
    f = Face(P(B0, W1), P(L, W1)); a, b = 6.6 - B0, 10.4 - B0
    H2 = [(1.9, 2.9, 1.1, 2.6), (4.2, 5.2, 1.1, 2.6)]
    plain(k, f, 0, a, -1.5, 4.5, 0, CREAM, H2, tone=0.05, seed='ve', more=(0.5,)); plain(k, f, b, f.len, -1.5, 4.5, 0, CREAM, tone=0.05, seed='vh')
    for i, h in enumerate(H2): window(k, f, *h, ('e', i), 2, (2.1,), 0.5)
    q = [P(6.6, W1), P(6.6, 12.9), P(10.4, 12.9), P(10.4, W1)]
    for i, (m, n) in enumerate(zip(q, q[1:])):
        g = Face(m, n); hs = [(1.3, 2.5, 1.0, 2.6), (1.3, 2.5, 5.2, 6.6)] if i == 1 else []
        plain(k, g, 0, g.len, -1.5, 7.4, 0, CREAM, hs, tone=0.05, seed=('wg', i), more=(0.5,))
        for j, h in enumerate(hs): window(k, g, *h, ('wg', j), 3, (h[2] + 1.05,), 0.6)
    mould(k, q, [(0.0, 3.95), (0.52, 3.98), (0.54, 4.06), (0.28, 4.3), (0.0, 4.55)], TILE, tone=0.12)


def vs_roof(k):
    """The tiled roofs: the hipped main one, its gable to the back, the wing's, the pent roof along the front; the walls hung with
    tiles under them."""
    k.at, k.low = (0.0, 8.0, -5.0), -9.0; k.floor = body()
    N0, N1 = P(EF, EN), P(-0.75, EN); hipf = lambda w: EF - (w - EN) * KS / KA
    slope(k, N0, N1, YE, KS, [P(EF, EN), P(-0.75, EN), P(-0.75, 3.25), P(hipf(3.25), 3.25)], 'n')
    slope(k, N0, N1, YE, KS, [P(hipf(3.25), 3.25), P(3.0, 3.25), P(S0, MID), P(S1, MID)], 'n')
    for s in DORM: slope(k, N0, N1, YE, KS, [P(s + 0.95, EN - 0.72), P(s - 0.95, EN - 0.72), P(s - 0.95, EN), P(s + 0.95, EN)], ('hd', s))
    slope(k, P(EB, ES), P(EF, ES), YE, KS, [P(EB, ES), P(EF, ES), P(S1, MID), P(S0, MID)], 's')
    slope(k, P(EF, ES), P(EF, EN), YE, KA, [P(EF, ES), P(EF, EN), P(S1, MID)], 'f')
    slope(k, P(EB, 6.4), P(EB, ES), YE, KA, [P(-0.2, 6.45), P(EB, 6.8), P(EB, ES), P(S0, MID), P(3.0, 3.25)], 'b')
    g0 = 11.32 - (6.75 - 3.25)
    slope(k, P(-0.75, 6.75), P(3.0, 6.75), g0, 1.0, [P(-0.75, 6.75), P(-0.5, 6.75), P(3.0, 3.25), P(-0.75, 3.25)], 'g')
    # ridges, hips, the verge along the gable
    top = lambda s, w, y: (*P(s, w), y)
    yr = YE + (MID - EN) * KS; yg = YE + (3.25 - EN) * KS
    for a, b in ((top(S0, MID, yr), top(S1, MID, yr)), (top(S1, MID, yr), top(EF, EN, YE)), (top(S1, MID, yr), top(EF, ES, YE)), (top(S0, MID, yr), top(EB, ES, YE)), (top(S0, MID, yr), top(3.0, 3.25, yg)), (top(-0.75, 3.25, yg), top(3.0, 3.25, yg))):
        n = max(2, round(math.dist(a, b) / 2.2)); pipe(k, [tuple(x + (y - x) * i / n + (0.07 if j == 2 else 0) for j, (x, y) in enumerate(zip(a, b))) for i in range(n + 1)], 0.1, 6, shade(TILE, 1.06), 'wall', True)
    for a, b in ((top(-0.8, EN, YE), top(-0.8, 3.25, yg)), (top(-0.8, 3.25, yg), top(-0.8, 6.75, g0))):
        quad(k, 'wall', [a, b, (*b[:2], b[2] - 0.24), (*a[:2], a[2] - 0.24)], shade(TILE, 0.85), (0, -1, 0)); quad(k, 'wall', [(*a[:2], a[2] + 0.05), (*b[:2], b[2] + 0.05), (b[0], b[1] + 0.2, b[2] + 0.05), (a[0], a[1] + 0.2, a[2] + 0.05)], shade(TILE, 1.08), (0, 0, 1)); quad(k, 'wall', [a, b, (*b[:2], b[2] + 0.05), (*a[:2], a[2] + 0.05)], TILE, (0, -1, 0))
    # soffits and gutters
    e = [P(-0.75, EN), P(-0.75, 6.7), P(EB, 6.7), P(EB, ES), P(EF, ES), P(EF, EN)]
    k.parts['wall'].append(('quads', [[(*q, YE - 0.06) for q in e]], shade(CREAM, 0.82), (0, 0, -1)))
    xs = [EF] + [z for s in DORM for z in (s + 0.95, s - 0.95)] + [-0.75]
    gut = [(0.0, YE - 0.1), (0.1, YE - 0.1), (0.13, YE + 0.0), (0.09, YE + 0.0), (0.06, YE - 0.05)]
    for a, b in zip(xs[::2], xs[1::2]):
        if a - b > 0.25: mould(k, [P(a, EN), P(b, EN)], gut, ZINC)
    mould(k, [P(EB, ES), P(6.2, ES)], gut, ZINC); mould(k, [P(10.8, ES), P(EF, ES), P(EF, EN)], gut, ZINC); mould(k, [P(EB, 6.8), P(EB, ES)], gut, ZINC)
    # the walls hung with tiles, by Oru and across, sweeping out at their feet
    f = Face(P(L + 0.02, 0), P(B0, 0)); x = lambda s: L + 0.02 - s
    hung(k, f, 0, f.len, HUNGP, [(x(s) - 0.65, x(s) + 0.65, 5.35, 7.5) for s in DORM], 'hn')
    g = Face(P(B0, W1), P(L + 0.02, W1)); xg = lambda s: s - B0
    hung(k, g, 0, xg(6.6), HUNGP, [(2.4, 3.4, 5.4, 6.8)], 'hs'); hung(k, g, xg(10.4), g.len, HUNGP, [], 'ht')
    window(k, g, 2.4, 3.4, 5.4, 6.8, 'hw', 2, (6.3,), 0.5, col=HUNG)
    for h, a, b in ((f, 0, f.len), (g, 0, xg(6.6)), (g, xg(10.4), g.len)):
        h.quad(k, 'wall', [(a, 0, 3.84), (b, 0, 3.84), (b, 0.86, 3.86), (a, 0.86, 3.86)], shade(CREAM, 0.8), (0, 0, -1))
        for s, o in ((a, -1), (b, 1)):                       # (its ends, closed)
            k.parts['wall'].append(('quads', [[h.at(s, 0, 3.86), h.at(s, 0.85, 3.86), h.at(s, 0.32, 4.35), h.at(s, 0.1, 4.8), h.at(s, 0, 5.2)]], shade(CREAM, 0.95), h.out(o, 0, 0)))
        mould(k, [h.at(a, 0, 0)[:2], h.at(b, 0, 0)[:2]], [(0.84, 3.76), (0.94, 3.76), (0.97, 3.86), (0.93, 3.86), (0.9, 3.81)], ZINC)
    # the windows by Oru: a small box each under its hood
    for i, s in enumerate(DORM):
        c = x(s); d = 0.62; o = 0.06
        for e_ in (-1, 1):
            a = c + e_ * 0.65; f.quad(k, 'wall', [(a, 0, 5.35), (a, d, 5.35), (a, d, 7.3), (a, 0, 7.5)], shade(HUNG, 0.92), (e_, 0, 0))
            m = (c + e_ * 0.95, EN); yl = YE - 0.72 * KS; f.quad(k, 'wall', [(c + e_ * 0.95, 1.12, yl - 0.14), (c + e_ * 0.95, 1.12, yl + 0.04), (c + e_ * 0.95, 0.4, YE + 0.04), (c + e_ * 0.95, 0.4, YE - 0.14)], shade(TILE, 0.8), (e_, 0, 0))
        f.quad(k, 'wall', [(c - 0.95, 0.0, 7.36), (c + 0.95, 0.0, 7.36), (c + 0.95, 1.12, YE - 0.72 * KS - 0.1), (c - 0.95, 1.12, YE - 0.72 * KS - 0.1)], shade(CREAM, 0.8), (0, 0, -1))
        f.rect(k, 'wall', c - 0.95, c + 0.95, YE - 0.72 * KS - 0.12, YE - 0.72 * KS + 0.03, 1.12, shade(TILE, 0.75))
        f.quad(k, 'wall', [(c - 0.65, 0, 5.35), (c + 0.65, 0, 5.35), (c + 0.65, d, 5.35), (c - 0.65, d, 5.35)], shade(HUNG, 0.7), (0, 0, -1))
        plain(k, f, c - 0.65, c + 0.65, 5.35, 7.32, d, WHITE, [(c - 0.5, c + 0.5, 5.55, 6.8)], seed=('dm', i), pad=0.05); window(k, f, c - 0.5, c + 0.5, 5.55, 6.8, ('dm', i), 2, (6.02, 6.42), 0.6, 0.09, d, WHITE)
    # the pent roof along the front as far as the bay, and round the corner of the tiled wall
    p, q = P(12.78, 11.95), P(12.78, 6.12); slope(k, p, q, 4.02, 0.92, [p, q, P(12.0, 6.12), P(12.0, 11.95)], 'pt'); h = Face(p, q)
    h.quad(k, 'wall', [(0, 0, 3.96), (h.len, 0, 3.96), (h.len, -0.78, 3.96), (0, -0.78, 3.96)], shade(CREAM, 0.8), (0, 0, -1)); mould(k, [p, q], [(0, 3.92), (0.1, 3.92), (0.13, 4.02), (0.09, 4.02), (0.06, 3.97)], ZINC)
    for s, o in ((0, -1), (h.len, 1)): k.parts['wall'].append(('quads', [[h.at(s, 0, 3.96), h.at(s, 0, 4.06), h.at(s, -0.78, 4.78), h.at(s, -0.78, 3.96)]], shade(CREAM, 0.95), h.out(o, 0, 0)))
    # the wing's roof
    y2, r2 = 7.36, 0.8; F = P(6.2, 13.3), P(10.8, 13.3); ap = P(8.5, 11.0); yp = y2 + 2.3 * r2; back = ES - (yp - YE) / KS
    slope(k, *F, y2, r2, [*F, ap], 'w0'); slope(k, P(6.2, 11.5), F[0], y2, r2, [P(6.2, 12.0), F[0], ap, P(8.5, back)], 'w1'); slope(k, F[1], P(10.8, 11.5), y2, r2, [F[1], P(10.8, 12.0), P(8.5, back), ap], 'w2')
    for a, b in (((*F[0], y2), (*ap, yp)), ((*F[1], y2), (*ap, yp)), ((*ap, yp), (*P(8.5, back), yp))): pipe(k, [(a[0], a[1], a[2] + 0.06), (b[0], b[1], b[2] + 0.06)], 0.09, 6, shade(TILE, 1.06), 'wall', True)
    k.parts['wall'].append(('quads', [[(*z, y2 - 0.05) for z in (P(6.2, 11.4), F[0], F[1], P(10.8, 11.4))]], shade(CREAM, 0.82), (0, 0, -1))); mould(k, [P(6.2, 11.9), *F, P(10.8, 11.9)], [(0.0, y2 - 0.1), (0.1, y2 - 0.1), (0.13, y2), (0.09, y2), (0.06, y2 - 0.05)], ZINC)
    # roof windows
    def light(p, q, ye, rise, s, w, wd, ln):
        f = Face(p, q); c = math.sqrt(1 + rise * rise); u, v = P(s, w); a = (u - p[0]) * f.t[0] + (v - p[1]) * f.t[1]; h0 = -((u - p[0]) * f.n[0] + (v - p[1]) * f.n[1])
        at = lambda x, t, z: f.at(a + x, -h0 - t / c + z * rise / c, ye + (h0 + t / c) * rise + z / c)
        n = f.out(0, rise, 1); R = [(-wd / 2, 0), (wd / 2, 0), (wd / 2, ln), (-wd / 2, ln)]
        k.parts['glass'].append(('quads', [[at(x, t, 0.1) for x, t in R]], 0x4a587a, n))
        I = [(x + (0.07 if x > 0 else -0.07), t + (0.07 if t > 0 else -0.07)) for x, t in R]
        for i in range(4):
            j = (i + 1) % 4; o = [(0, -1), (1, 0), (0, 1), (-1, 0)][i]
            k.parts['wall'].append(('quads', [[at(*I[i], 0.12), at(*I[j], 0.12), at(*R[j], 0.12), at(*R[i], 0.12)]], 0x5d6067, n)); k.parts['wall'].append(('quads', [[at(*I[i], 0), at(*I[j], 0), at(*I[j], 0.12), at(*I[i], 0.12)]], 0x4c4f55, f.out(o[0], -o[1], 0.2)))
    for s in (7.4, 3.3, 0.9): light(N0, N1, YE, KS, s, 1.5, 0.75, 1.15)
    for s, w in ((8.7, 8.9), (7.4, 8.9), (3.4, 9.7)): light(P(EB, ES), P(EF, ES), YE, KS, s, w, 0.75, 1.15)
    light(P(EB, 6.4), P(EB, ES), YE, KA, 1.0, 8.6, 0.75, 1.15); light(P(EB, 6.4), P(EB, ES), YE, KA, 4.0, 5.75, 0.55, 0.8)
    # the eyebrow window in the front slope
    f = Face(P(11.05, MID + 1), P(11.05, MID - 1)); y0 = YE + (EF - 11.05) * KA - 0.05; a = [(1 - 0.72 * math.cos(math.pi * i / 8), y0 + 0.8 * math.sin(math.pi * i / 8)) for i in range(9)]
    k.parts['glass'].append(('quads', [[f.at(x, -0.06, y) for x, y in a]], 0x3f4c69, f.out(0, 1, 0))); b = [(1 - 0.84 * math.cos(math.pi * i / 8), y0 + 0.92 * math.sin(math.pi * i / 8)) for i in range(9)]
    for i in range(8):
        o = ((b[i][0] + b[i + 1][0]) / 2 - 1, 0, (b[i][1] + b[i + 1][1]) / 2 - y0)
        f.quad(k, 'wall', [(a[i][0], 0.03, a[i][1]), (a[i + 1][0], 0.03, a[i + 1][1]), (b[i + 1][0], 0.03, b[i + 1][1]), (b[i][0], 0.03, b[i][1])], shade(METAL, 1.1))
        back = lambda z: -(z[1] - y0) / KA - 0.12
        f.quad(k, 'wall', [(b[i][0], 0.03, b[i][1]), (b[i + 1][0], 0.03, b[i + 1][1]), (b[i + 1][0], back(b[i + 1]), b[i + 1][1]), (b[i][0], back(b[i]), b[i][1])], METAL, o)
    f.rect(k, 'wall', 0.985, 1.015, y0, y0 + 0.8, -0.04, WHITE); f.rect(k, 'wall', 0.35, 1.65, y0 + 0.32, y0 + 0.35, -0.04, WHITE)
    # the chimney
    (u0, v0), (u1, v1) = P(5.5, 6.15), P(6.5, 5.3); k.box('brick', u0, u1, v0, v1, yr - 0.7, 14.85, 0xa8604a); k.box('wall', u0 - 0.07, u1 + 0.07, v0 - 0.07, v1 + 0.07, 14.85, 14.99, 0x8f8a86)
    for z in (0.28, 0.72): m = v0 + (v1 - v0) * z; k.box('wall', (u0 + u1) / 2 - 0.13, (u0 + u1) / 2 + 0.13, m - 0.13, m + 0.13, 14.99, 15.2, 0x8a4a38)


FILES = {'veski5': [(n, [n], fn, PIECES) for n, fn in (('house', vs_house), ('roof', vs_roof))]}

if __name__ == '__main__':
    for name, units in FILES.items(): S.main(units, f'lm-{name}')
